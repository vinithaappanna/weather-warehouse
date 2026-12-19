"""Fetch hourly weather from Open-Meteo (free, no API key) and flatten to rows."""
from __future__ import annotations

import datetime as dt
import math
import time

import requests

from .config import HOURLY_VARIABLES, City

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
EXPECTED_UNITS = {"time": "iso8601", "temperature_2m": "°C", "precipitation": "mm", "wind_speed_10m": "km/h"}


class IngestError(RuntimeError):
    pass


def fetch_city_hourly(city: City, past_days: int = 7, forecast_days: int = 1,
                      session=None, max_attempts: int = 3,
                      backoff_s: float = 2.0) -> list[dict]:
    """Return one flat dict per hour for a city.

    Open-Meteo occasionally drops connections (TLS handshake timeouts), so
    transient network errors are retried with backoff before giving up.
    Non-200 responses are not retried: they are the API answering.
    """
    http = session or requests.Session()
    params = {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "hourly": ",".join(HOURLY_VARIABLES),
        "past_days": past_days,
        "forecast_days": forecast_days,
        "timezone": city.timezone,
        "timeformat": "iso8601",
        "temperature_unit": "celsius",
        "precipitation_unit": "mm",
        "wind_speed_unit": "kmh",
    }
    last_exc: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            resp = http.get(FORECAST_URL, params=params, timeout=30)
            break
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < max_attempts:
                time.sleep(backoff_s * attempt)
    else:
        raise IngestError(
            f"Open-Meteo unreachable for {city.name} after {max_attempts} "
            f"attempts: {last_exc}") from last_exc
    if resp.status_code != 200:
        raise IngestError(f"Open-Meteo returned {resp.status_code} for {city.name}")
    try:
        payload = resp.json()
    except ValueError as exc:
        raise IngestError("Open-Meteo returned invalid JSON") from exc
    rows = flatten_payload(city, payload, ingested_at=dt.datetime.now(dt.timezone.utc))
    if not rows:
        raise IngestError("Open-Meteo returned no hourly rows")
    return rows


def flatten_payload(city: City, payload: dict, ingested_at: dt.datetime) -> list[dict]:
    """Flatten hourly rows only when timestamps and supplied arrays align."""
    if not isinstance(payload, dict):
        raise IngestError("Open-Meteo response is not an object")
    if "timezone" in payload and payload["timezone"] != city.timezone:
        raise IngestError("Open-Meteo response timezone differs from the requested city timezone")
    if "hourly_units" in payload:
        units = payload["hourly_units"]
        if not isinstance(units, dict):
            raise IngestError("Open-Meteo hourly units metadata is not an object")
        for var, expected in EXPECTED_UNITS.items():
            if var in units and units[var] != expected:
                raise IngestError(f"Open-Meteo hourly {var} unit differs from expected {expected}")
    hourly = payload.get("hourly", {})
    if not isinstance(hourly, dict):
        raise IngestError("Open-Meteo hourly data is not an object")
    times = hourly.get("time", [])
    if not isinstance(times, list):
        raise IngestError("Open-Meteo hourly time is not an array")
    series = {}
    for var in HOURLY_VARIABLES:
        values = hourly.get(var)
        if values is not None and not isinstance(values, list):
            raise IngestError(f"Open-Meteo hourly {var} is not an array")
        if values is not None and len(values) != len(times):
            raise IngestError(f"Open-Meteo hourly {var} array length {len(values)} does not match time array length {len(times)}")
        series[var] = values
    rows: list[dict] = []
    seen: set[dt.datetime] = set()
    for i, raw_time in enumerate(times):
        try:
            hour = dt.datetime.strptime(raw_time, "%Y-%m-%dT%H:%M")
        except (TypeError, ValueError) as exc:
            raise IngestError(f"Open-Meteo hourly timestamp is invalid at position {i + 1}") from exc
        if hour.minute or hour.isoformat(timespec="minutes") != raw_time:
            raise IngestError(f"Open-Meteo hourly timestamp is not a whole hour at position {i + 1}")
        if hour in seen:
            raise IngestError(f"Open-Meteo repeated a city-local hour at position {i + 1}")
        seen.add(hour)
        row = {
            "city": city.name,
            "hour": hour,
            "ingested_at": ingested_at,
        }
        for var, values in series.items():
            value = values[i] if values is not None else None
            if value is not None and (type(value) not in (float, int) or (type(value) is float and not math.isfinite(value))):
                raise IngestError(f"Open-Meteo hourly {var} is not a finite number at position {i + 1}")
            row[var] = value
        rows.append(row)
    return rows


def fetch_all(cities, fetch=None) -> tuple[list[dict], list[str]]:
    """Fetch every city, tolerating per-city failures. Returns (rows, failures):
    one unreachable city must not discard the others' fresh data. Failures are
    returned as messages so the caller can fail the quality gate; the failed
    city logs no successful fetch, so source-fetch freshness keeps flagging it
    once its last good fetch is too old."""
    fetch = fetch or fetch_city_hourly
    rows: list[dict] = []
    failures: list[str] = []
    for city in cities:
        try:
            rows.extend(fetch(city))
        except IngestError as exc:
            failures.append(f"fetch failed for {city.name}: {exc}")
    return rows, failures
