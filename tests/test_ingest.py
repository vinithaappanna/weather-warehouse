import datetime as dt
import json

import pytest

from weatherwh import ingest
from weatherwh.config import City

NEWARK = City("Newark", 40.7357, -74.1724)

PAYLOAD = {
    "hourly": {
        "time": ["2026-11-14T00:00", "2026-11-14T01:00", "2026-11-14T02:00"],
        "temperature_2m": [8.1, 7.6, 7.2],
        "precipitation": [0.0, 0.0, 0.2],
        "wind_speed_10m": [11.0, 9.5, 8.8],
    }
}

INGESTED = dt.datetime(2026, 11, 15, 12, 0, tzinfo=dt.timezone.utc)


def test_flatten_payload_shapes_rows():
    rows = ingest.flatten_payload(NEWARK, PAYLOAD, INGESTED)
    assert len(rows) == 3
    first = rows[0]
    assert first["city"] == "Newark"
    assert first["hour"] == dt.datetime(2026, 11, 14, 0, 0)
    assert first["temperature_2m"] == 8.1
    assert first["ingested_at"] == INGESTED


def test_flatten_payload_tolerates_missing_variable():
    payload = {"hourly": {"time": ["2026-11-14T00:00"], "temperature_2m": [5.0]}}
    rows = ingest.flatten_payload(NEWARK, payload, INGESTED)
    assert rows[0]["precipitation"] is None
    assert rows[0]["wind_speed_10m"] is None


def test_flatten_payload_empty():
    assert ingest.flatten_payload(NEWARK, {}, INGESTED) == []


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params))
        return self.response


def test_fetch_city_hourly_sends_expected_params():
    session = FakeSession(FakeResponse(200, PAYLOAD))
    rows = ingest.fetch_city_hourly(NEWARK, session=session)
    params = session.calls[0][1]
    assert params["latitude"] == NEWARK.latitude
    assert "temperature_2m" in params["hourly"]
    assert params["timezone"] == "America/New_York"
    assert (params["temperature_unit"], params["precipitation_unit"], params["wind_speed_unit"],
            params["timeformat"]) == ("celsius", "mm", "kmh", "iso8601")
    assert len(rows) == 3


def test_fetch_city_hourly_raises_on_error():
    session = FakeSession(FakeResponse(429, {}))
    with pytest.raises(ingest.IngestError):
        ingest.fetch_city_hourly(NEWARK, session=session)


class FlakySession:
    def __init__(self, fail_times, response):
        self.fail_times = fail_times
        self.response = response
        self.n = 0

    def get(self, url, params=None, timeout=None):
        self.n += 1
        if self.n <= self.fail_times:
            import requests
            raise requests.ConnectionError("handshake timeout")
        return self.response


def test_fetch_retries_transient_network_errors():
    session = FlakySession(2, FakeResponse(200, PAYLOAD))
    rows = ingest.fetch_city_hourly(NEWARK, session=session, backoff_s=0)
    assert session.n == 3 and len(rows) == 3


def test_fetch_gives_up_after_max_attempts():
    session = FlakySession(5, FakeResponse(200, PAYLOAD))
    with pytest.raises(ingest.IngestError):
        ingest.fetch_city_hourly(NEWARK, session=session, max_attempts=3, backoff_s=0)
    assert session.n == 3


def test_fetch_all_keeps_good_cities_and_reports_failures():
    from types import SimpleNamespace as NS
    from weatherwh.ingest import IngestError, fetch_all
    cities = [NS(name="A"), NS(name="B"), NS(name="C")]
    def fake(city):
        if city.name == "B":
            raise IngestError("Open-Meteo unreachable for B after 3 attempts: timeout")
        return [{"city": city.name, "hour": 1}]
    rows, failures = fetch_all(cities, fetch=fake)
    assert [r["city"] for r in rows] == ["A", "C"]
    assert len(failures) == 1 and failures[0].startswith("fetch failed for B")
    assert fetch_all([], fetch=fake) == ([], [])
    # non-ingest bugs are not swallowed
    import pytest
    with pytest.raises(KeyError):
        fetch_all(cities, fetch=lambda c: (_ for _ in ()).throw(KeyError("bug")))


@pytest.mark.parametrize("payload, message", [
    ({"hourly": {"time": []}}, "returned no hourly rows"),
    ([], "response is not an object"),
    ({"hourly": {"time": ["2026-11-14T00:00", "2026-11-14T01:00"], "temperature_2m": [4.0]}},
     "temperature_2m array length 1 does not match time array length 2"),
    ({"hourly": {"time": ["2026-11-14T00:00"], "temperature_2m": [4.0, 5.0]}},
     "temperature_2m array length 2 does not match time array length 1"),
    ({"hourly": {"time": ["2026-11-14T00:00"], "temperature_2m": []}},
     "temperature_2m array length 0 does not match time array length 1"),
    ({"hourly": []}, "hourly data is not an object"),
    ({"hourly": {"time": "2026-11-14T00:00"}}, "hourly time is not an array"),
    ({"hourly": {"time": [None]}}, "timestamp is invalid at position 1"),
    ({"hourly": {"time": [], "temperature_2m": 1}}, "temperature_2m is not an array"),
])
def test_malformed_success_payload_is_a_city_fetch_failure(payload, message):
    from types import SimpleNamespace

    def fetch(city):
        if city.name == NEWARK.name:
            return ingest.fetch_city_hourly(city, session=FakeSession(FakeResponse(200, payload)))
        return [{"city": city.name}]

    rows, failures = ingest.fetch_all([NEWARK, SimpleNamespace(name="Other")], fetch=fetch)
    assert rows == [{"city": "Other"}]
    assert len(failures) == 1 and failures[0].startswith("fetch failed for Newark:") and message in failures[0]


def test_fetch_rejects_non_json_success_response():
    class NonJson(FakeResponse):
        def json(self):
            raise json.JSONDecodeError("expected JSON", "", 0)

    with pytest.raises(ingest.IngestError, match="invalid JSON"):
        ingest.fetch_city_hourly(NEWARK, session=FakeSession(NonJson(200, None)))


@pytest.mark.parametrize("value", [True, "8.0", float("inf"), float("nan"), {}])
def test_flatten_payload_rejects_non_numeric_or_nonfinite_values(value):
    payload = {"hourly": {"time": ["2026-11-14T00:00"], "temperature_2m": [value]}}
    with pytest.raises(ingest.IngestError, match="temperature_2m is not a finite number at position 1"):
        ingest.flatten_payload(NEWARK, payload, INGESTED)


def test_flatten_payload_rejects_non_hourly_timestamp_but_allows_null_reading():
    payload = {"hourly": {"time": ["2026-11-14T00:30"], "temperature_2m": [None]}}
    with pytest.raises(ingest.IngestError, match="not a whole hour at position 1"):
        ingest.flatten_payload(NEWARK, payload, INGESTED)
    payload["hourly"]["time"] = ["2026-11-14T00:00"]
    assert ingest.flatten_payload(NEWARK, payload, INGESTED)[0]["temperature_2m"] is None


def test_city_fetch_refuses_duplicate_local_storage_keys():
    payload = {"hourly": {"time": ["2026-11-01T01:00", "2026-11-01T01:00"],
                          "temperature_2m": [5.0, 6.0]}}
    session = FakeSession(FakeResponse(200, payload))
    with pytest.raises(ingest.IngestError, match="repeated a city-local hour at position 2"):
        ingest.fetch_city_hourly(NEWARK, session=session)


@pytest.mark.parametrize('meta, message', [
    ({'timezone': 'UTC'}, 'timezone differs'),
    ({'hourly_units': None}, 'units metadata is not an object'),
    ({'hourly_units': {'wind_speed_10m': 'mp/h'}}, 'wind_speed_10m unit differs from expected km/h'),
    ({'hourly_units': {'temperature_2m': '°F'}}, 'temperature_2m unit differs from expected °C'),
])
def test_fetch_rejects_mismatched_timestamp_or_measurement_metadata(meta, message):
    session = FakeSession(FakeResponse(200, {**PAYLOAD, **meta}))
    with pytest.raises(ingest.IngestError, match=message):
        ingest.fetch_city_hourly(NEWARK, session=session)
