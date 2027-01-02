import datetime as dt

from weatherwh import extremes, warehouse


def _con(days):
    con = warehouse.connect(":memory:")
    start = dt.datetime(2027, 1, 1)
    warehouse.refresh(con, [{"city": "A", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": 8.0, "precipitation": 0.0, "wind_speed_10m": 5.0} for d in days])
    return con


NOW = dt.datetime(2027, 1, 12, 12, tzinfo=dt.timezone.utc)      # 11 days ended


def test_pace_needed_per_remaining_day():
    con = _con(range(11))                                         # 110 degree days
    out = extremes.hdd_pace(con, "a", "2027-01", 310, now_utc=NOW)
    assert (out["heating_dd"], out["days_counted"], out["days_left"], out["needed_per_day_left"]) == (110.0, 11, 20, 10.0)
    assert extremes.hdd_pace(con, "A", "2027-01", 100, now_utc=NOW)["passed"]
    con.close()


def test_gap_bad_month_and_unknown_city_are_refused():
    con = _con([0, 1, 2])
    assert "3 of 11" in extremes.hdd_pace(con, "A", "2027-01", 310, now_utc=NOW)["error"]
    assert "YYYY-MM" in extremes.hdd_pace(con, "A", "January", 310, now_utc=NOW)["error"]
    assert "no completed days" in extremes.hdd_pace(con, "B", "2027-01", 310, now_utc=NOW)["error"]
    con.close()
