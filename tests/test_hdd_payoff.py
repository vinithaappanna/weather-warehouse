import datetime as dt

from weatherwh import extremes, warehouse


def _con(days):
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 12, 1)
    warehouse.refresh(con, [{"city": "A", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": 8.0, "precipitation": 0.0, "wind_speed_10m": 5.0} for d in days])
    return con


NOW = dt.datetime(2027, 1, 3, tzinfo=dt.timezone.utc)


def test_call_put_and_cap_on_a_full_month():
    con = _con(range(31))                                    # 31 days x 10 = 310 degree days
    pay = lambda **kw: extremes.hdd_payoff(con, "a", "2026-12", per_degree_day=20, now_utc=NOW, **kw)
    assert pay(strike=300)["hypothetical_payoff"] == 200.0
    assert pay(strike=400)["hypothetical_payoff"] == 0.0
    assert pay(strike=400, put=True)["hypothetical_payoff"] == 1800.0
    assert pay(strike=0, cap=1000)["hypothetical_payoff"] == 1000
    con.close()


def test_missing_day_or_unknown_month_is_refused():
    con = _con(range(30))
    assert "30 of 31" in extremes.hdd_payoff(con, "A", "2026-12", 300, 20, now_utc=NOW)["error"]
    assert "no completed days" in extremes.hdd_payoff(con, "A", "2026-10", 300, 20, now_utc=NOW)["error"]
    con.close()
