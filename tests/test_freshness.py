import datetime as dt

from weatherwh import extremes, warehouse
from weatherwh.config import CITIES

NOW = dt.datetime(2027, 1, 5, 12, tzinfo=dt.timezone.utc)


def _con(last_days):
    con = warehouse.connect(":memory:")
    warehouse.refresh(con, [{"city": city, "hour": dt.datetime(2027, 1, day, 12), "ingested_at": NOW.replace(tzinfo=None),
                             "temperature_2m": 1.0, "precipitation": 0.0, "wind_speed_10m": 1.0}
                            for city, day in last_days.items()])
    return con


def test_lag_counts_missing_ended_days_and_today_does_not_count():
    names = [c.name for c in CITIES]
    con = _con({n: 4 for n in names})
    assert extremes.freshness(con, now_utc=NOW)["passed"]
    con.close()
    con = _con({**{n: 4 for n in names}, names[0]: 2, names[1]: 5})       # day 5 is still in progress
    out = extremes.freshness(con, now_utc=NOW)
    assert not out["passed"] and out["cities"][0]["lag_days"] == 2
    assert out["cities"][1]["lag_days"] is None                          # only an unfinished day
    assert not extremes.freshness(con, max_lag_days=2, now_utc=NOW)["passed"]
    con.close()
