import datetime as dt

from weatherwh import dashboard, extremes, warehouse

T0 = dt.datetime(2026, 11, 1)


def load(con, spec):
    """spec: (city, day_offset, precip_per_hour, wind) one row per day-hour 0."""
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 10.0, "precipitation": p, "wind_speed_10m": w}
            for c, d, p, w in spec]
    warehouse.refresh(con, rows)


def test_severe_days_flags_rain_wind_or_both_and_orders_newest_first():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 12.0, 10.0), ("A", 1, 0.0, 70.0), ("B", 1, 15.0, 80.0), ("B", 2, 1.0, 5.0)])
    out = extremes.severe_days(con)
    assert [(a["city"], a["reasons"]) for a in out] == [
        ("A", "strong wind"), ("B", "heavy rain + strong wind"), ("A", "heavy rain")]
    assert out[0]["day"] > out[-1]["day"]
    con.close()


def test_thresholds_are_inclusive_and_configurable():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 10.0, 50.0)])
    assert len(extremes.severe_days(con)) == 1
    assert extremes.severe_days(con, rain_mm=11, wind_kmh=51) == []
    con.close()


def test_precip_by_city_counts_wet_days():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 2.0, 0.0), ("A", 1, 0.5, 0.0), ("B", 0, 5.0, 0.0)])
    assert extremes.precip_by_city(con) == [("B", 5.0, 1), ("A", 2.5, 1)]
    con.close()


def test_dashboard_sections_with_and_without_severe_days():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 0.0, 5.0)])
    md = dashboard.render_markdown(con)
    assert "## Severe-weather days" in md and "None in the current window." in md
    assert "## Precipitation" in md
    con.close()


def test_day_status_uses_city_local_boundary():
    # 2026-11-19 03:00 UTC is still Nov 18 in Chicago (21:00 CST) and San Francisco (19:00 PST)
    now = dt.datetime(2026, 11, 19, 3, 0, tzinfo=dt.timezone.utc)
    assert extremes.city_today("Chicago", now) == dt.date(2026, 11, 18)
    assert extremes.day_status("Chicago", dt.date(2026, 11, 18), now).startswith("in progress")
    assert extremes.day_status("Chicago", dt.date(2026, 11, 17), now) == "complete"
    # Newark is already past midnight? No: 22:00 EST, still Nov 18
    assert extremes.city_today("Newark", now) == dt.date(2026, 11, 18)
    assert extremes.city_today("Unknown City", now) == dt.date(2026, 11, 19)  # UTC fallback


def test_severe_days_carry_status_and_dashboard_labels_illustrative():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 12.0, 10.0)])
    row = extremes.severe_days(con)[0]
    assert row["status"] == "complete"  # 2026-11-01 is long past
    md = dashboard.render_markdown(con)
    assert "not official weather alerts" in md and "model output" in md
    con.close()


def test_reloading_refreshes_forecast_hours_without_new_rows():
    con = warehouse.connect(":memory:")
    base = dict(city="A", hour=T0, ingested_at=T0, temperature_2m=10.0,
                precipitation=5.0, wind_speed_10m=3.0)
    assert warehouse.load_raw(con, [base]) == 1
    later = dict(base, precipitation=0.2, ingested_at=T0 + dt.timedelta(hours=6))
    assert warehouse.load_raw(con, [later]) == 0  # not a new row...
    row = con.execute("SELECT precipitation, ingested_at FROM raw_weather_hourly").fetchall()
    assert row == [(0.2, T0 + dt.timedelta(hours=6))]  # ...but values refreshed
    assert warehouse.load_raw(con, [later]) == 0  # identical reload: still one row
    assert con.execute("SELECT count(*) FROM raw_weather_hourly").fetchall()[0][0] == 1
    con.close()


def _row(city, hour, precip=0.0):
    return dict(city=city, hour=hour, ingested_at=hour, temperature_2m=10.0,
                precipitation=precip, wind_speed_10m=3.0)


def test_empty_fetch_fails_freshness_even_with_cached_rows():
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    now = dt.datetime(2026, 11, 18, 12, 0)
    good = [_row("A", T0)]
    warehouse.record_fetch(con, good, ["A"], now=now - dt.timedelta(hours=10))
    warehouse.refresh(con, good)  # cached rows exist
    # a later run fetches nothing (empty payload): rows stay cached, fetch is logged as empty
    warehouse.record_fetch(con, [], ["A"], now=now)
    issues = quality.check_fresh_fetch(con, now=now, expected=["A"])
    assert issues and "10.0h old" in issues[0]
    # a genuine non-empty fetch clears it
    warehouse.record_fetch(con, good, ["A"], now=now)
    assert quality.check_fresh_fetch(con, now=now, expected=["A"]) == []
    con.close()


def test_missing_city_fetch_flagged_and_latest_hour_is_separate():
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    now = dt.datetime(2026, 11, 18, 12, 0)
    rows = [_row("A", T0), _row("A", T0 + dt.timedelta(hours=30))]
    warehouse.record_fetch(con, rows, ["A", "B"], now=now)
    warehouse.refresh(con, rows)
    assert quality.check_fresh_fetch(con, now=now, expected=["A", "B"]) == [
        "no successful fetch recorded for B"]
    # latest available hour (forecast horizon) is independent of fetch time
    assert quality.latest_available_hour(con)["A"] == T0 + dt.timedelta(hours=30)
    con.close()


def test_revised_hour_flows_to_every_mart_and_dashboard():
    con = warehouse.connect(":memory:")
    first = [_row("A", T0, 40.0)]
    warehouse.refresh(con, first)
    assert "A" in dashboard.render_markdown(con) and extremes.severe_days(con)
    revised = [dict(_row("A", T0, 1.0), ingested_at=T0 + dt.timedelta(hours=6))]
    warehouse.refresh(con, revised)
    assert con.execute("SELECT total_precip_mm FROM mart_daily_city").fetchall() == [(1.0,)]
    assert extremes.severe_days(con) == []
    assert "40" not in "".join(l for l in dashboard.render_markdown(con).splitlines() if "| A |" in l)
    con.close()


def test_plot_precip_renders_and_handles_empty(tmp_path):
    con = warehouse.connect(":memory:")
    assert dashboard.plot_precip(_empty(), tmp_path / "e.png") is False
    load(con, [("A", 1, 3.0, 5.0), ("A", 2, 0.0, 5.0), ("B", 2, 12.0, 5.0)])
    now = dt.datetime(2026, 11, 2, 15, tzinfo=dt.timezone.utc)   # Nov 2 in progress
    assert dashboard.plot_precip(con, tmp_path / "p.png", now_utc=now) is True
    assert (tmp_path / "p.png").stat().st_size > 1000
    con.close()


def _empty():
    con = warehouse.connect(":memory:")
    warehouse.refresh(con, [])
    return con


def test_plot_wind_renders_with_threshold_and_embeds_in_dashboard(tmp_path):
    con = warehouse.connect(":memory:")
    assert dashboard.plot_wind(_empty(), tmp_path / "e.png") is False
    load(con, [("A", 1, 0.0, 20.0), ("A", 2, 0.0, 70.0), ("B", 2, 0.0, 10.0)])
    now = dt.datetime(2026, 11, 2, 15, tzinfo=dt.timezone.utc)
    assert dashboard.plot_wind(con, tmp_path / "w.png", now_utc=now) is True
    assert (tmp_path / "w.png").stat().st_size > 1000
    assert "wind_by_city.png" in dashboard.render_markdown(con)
    con.close()


def test_plot_temp_range_renders_and_embeds(tmp_path):
    con = warehouse.connect(":memory:")
    assert dashboard.plot_temp_range(_empty(), tmp_path / "e.png") is False
    load(con, [("A", 1, 0.0, 20.0), ("A", 2, 0.0, 70.0), ("B", 2, 0.0, 10.0)])
    now = dt.datetime(2026, 11, 2, 15, tzinfo=dt.timezone.utc)
    assert dashboard.plot_temp_range(con, tmp_path / "t.png", now_utc=now) is True
    assert (tmp_path / "t.png").stat().st_size > 1000
    assert "temp_range_by_city.png" in dashboard.render_markdown(con)
    con.close()


def test_daily_leaders_uses_latest_day_complete_everywhere():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 1.0, 20.0), ("B", 0, 5.0, 10.0), ("A", 1, 0.0, 99.0), ("B", 1, 0.0, 99.0)])
    now = dt.datetime(2026, 11, 2, 15, tzinfo=dt.timezone.utc)      # day offset 1 is in progress
    out = dashboard.daily_leaders(con, now_utc=now)
    assert out["day"] == T0.date()
    assert out["wettest"]["city"] == "B" and out["windiest"]["city"] == "A"
    assert out["windiest"]["value"] == 20.0
    # nothing complete when "now" is before every day ends
    assert dashboard.daily_leaders(con, now_utc=dt.datetime(2026, 11, 1, 6, tzinfo=dt.timezone.utc)) is None


def test_source_freshness_counts_failures_since_last_success():
    con = warehouse.connect(":memory:")
    assert dashboard.source_freshness(con) == []
    load(con, [("A", 0, 0.0, 5.0), ("B", 0, 0.0, 5.0)])
    t = dt.datetime(2026, 11, 2, 12)
    warehouse.record_fetch(con, [{"city": "A", "hour": t}, {"city": "B", "hour": t}], ["A", "B"], now=t)
    # next fetch: A returns nothing (failed/empty), B succeeds again; C never succeeds
    warehouse.record_fetch(con, [{"city": "B", "hour": t}], ["A", "B", "C"], now=t + dt.timedelta(hours=3))
    out = {f["city"]: f for f in dashboard.source_freshness(con, now=t + dt.timedelta(hours=5))}
    assert out["A"]["last_success"] == t and out["A"]["age_hours"] == 5.0 and out["A"]["failed_since"] == 1
    assert out["B"]["age_hours"] == 2.0 and out["B"]["failed_since"] == 0
    assert out["C"]["last_success"] is None and out["C"]["age_hours"] is None and out["C"]["failed_since"] == 1
    assert out["A"]["last_success_rows"] == 1 and out["C"]["last_success_rows"] is None
    assert "Rows returned" in dashboard.render_markdown(con)


def test_dry_streaks_current_and_longest_complete_days_only():
    con = warehouse.connect(":memory:")
    # A: dry, dry, wet, dry, dry; B: wet, dry
    load(con, [("A", 0, 0.0, 5.0), ("A", 1, 0.5, 5.0), ("A", 2, 3.0, 5.0),
               ("A", 3, 0.0, 5.0), ("A", 4, 0.2, 5.0),
               ("B", 3, 2.0, 5.0), ("B", 4, 0.0, 5.0)])
    now = dt.datetime(2026, 11, 5, 12, tzinfo=dt.timezone.utc)   # day offset 4 is in progress
    out = {d["city"]: d for d in dashboard.dry_streaks(con, now_utc=now)}
    assert out["A"] == {"city": "A", "current_dry_days": 1, "longest_dry_days": 2}   # 11-04 dry, 11-03 wet
    assert out["B"]["longest_dry_days"] == 0
    # with a later "now" day 4 completes: A's current streak is 2
    later = dt.datetime(2026, 11, 6, 12, tzinfo=dt.timezone.utc)
    out2 = {d["city"]: d for d in dashboard.dry_streaks(con, now_utc=later)}
    assert out2["A"]["current_dry_days"] == 2 and out2["B"]["current_dry_days"] == 1
    assert "Dry-day streaks" in dashboard.render_markdown(con)


def test_plot_rain_totals_completed_days_only(tmp_path):
    con = warehouse.connect(":memory:")
    assert dashboard.plot_rain_totals(_empty(), tmp_path / "e.png") is False
    load(con, [("A", 0, 2.0, 5.0), ("A", 1, 1.0, 5.0), ("B", 0, 0.5, 5.0)])
    now = dt.datetime(2026, 11, 2, 12, tzinfo=dt.timezone.utc)   # day offset 1 in progress: excluded
    assert dashboard.plot_rain_totals(con, tmp_path / "r.png", now_utc=now) is True
    assert (tmp_path / "r.png").stat().st_size > 1000
    assert "rain_totals.png" in dashboard.render_markdown(con)


def test_temperature_records_complete_days_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in [(0, 8.0), (1, 15.0), (2, 3.0), (3, 30.0)]]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)   # day offset 3 in progress: excluded
    out = dashboard.temperature_records(con, now_utc=now)
    assert out == [{"city": "A", "warmest_day": dt.date(2026, 11, 2), "warmest_c": 15.0,
                    "coldest_day": dt.date(2026, 11, 3), "coldest_c": 3.0, "days": 3}]
    assert "Warmest and coldest completed days" in dashboard.render_markdown(con)
    assert dashboard.temperature_records(_empty()) == []
    con.close()


def test_week_over_week_temp_windows_and_omission():
    con = warehouse.connect(":memory:")
    temps = [10.0] * 3 + [14.0] * 3          # days=3: previous 10, latest 14
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in enumerate(temps)]
    rows += [{"city": "B", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
              "temperature_2m": 5.0, "precipitation": 0.0, "wind_speed_10m": 5.0} for d in range(4)]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 10, 12, tzinfo=dt.timezone.utc)   # all days complete
    out = dashboard.week_over_week_temp(con, now_utc=now, days=3)
    assert out == [{"city": "A", "current_c": 14.0, "previous_c": 10.0, "change_c": 4.0, "current_hdd": 12.0, "previous_hdd": 24.0, "min_hours_per_day": 1,
                    "current_dates": ("2026-11-04", "2026-11-06"),
                    "previous_dates": ("2026-11-01", "2026-11-03")}]  # B too short
    assert dashboard.week_over_week_temp(_empty()) == []
    con.close()


def test_degree_days_base_completed_days_and_render():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in [(0, 8.0), (1, 20.0), (2, 18.0), (3, 40.0)]]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)   # day offset 3 in progress: excluded
    assert dashboard.degree_days(con, now_utc=now) == [{"city": "A", "days": 3, "hdd": 10.0, "cdd": 2.0}]
    assert dashboard.degree_days(con, now_utc=now, base_c=10.0) == [{"city": "A", "days": 3, "hdd": 2.0, "cdd": 18.0}]
    assert "Degree days (base 18 C)" in dashboard.render_markdown(con)
    assert dashboard.degree_days(_empty()) == []
    con.close()


def test_wettest_days_order_skips_dry_and_in_progress():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 1.0, 5.0), ("A", 1, 0.0, 5.0), ("B", 0, 3.0, 5.0), ("B", 2, 9.0, 5.0)])
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)   # offset 2 in progress
    out = dashboard.wettest_days(con, now_utc=now)
    assert [(w["city"], w["precip_mm"]) for w in out] == [("B", 3.0), ("A", 1.0)]
    assert all(w["precip_mm"] > 0 for w in out) and dashboard.wettest_days(con, now_utc=now, n=1)[0]["city"] == "B"
    assert dashboard.wettest_days(_empty()) == []
    con.close()


def test_windiest_days_order_and_in_progress_excluded():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 0.0, 30.0), ("B", 0, 0.0, 60.0), ("A", 2, 0.0, 99.0)])
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)   # offset 2 in progress
    out = dashboard.windiest_days(con, now_utc=now)
    assert [(w["city"], w["max_wind_kmh"]) for w in out] == [("B", 60.0), ("A", 30.0)]
    assert dashboard.windiest_days(con, now_utc=now, n=1)[0]["city"] == "B"
    assert dashboard.windiest_days(_empty()) == []
    con.close()


def test_temperature_volatility_adjacent_days_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in [(0, 10.0), (1, 14.0), (2, 13.0), (5, 30.0)]]      # day 5 not adjacent to day 2
    rows += [{"city": "B", "hour": T0, "ingested_at": T0, "temperature_2m": 5.0,
              "precipitation": 0.0, "wind_speed_10m": 5.0}]                 # single day: omitted
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 10, 12, tzinfo=dt.timezone.utc)
    out = dashboard.temperature_volatility(con, now_utc=now)
    assert out == [{"city": "A", "pairs": 2, "mean_change_c": 2.5, "max_change_c": 4.0,
                    "max_change_day": dt.date(2026, 11, 2)}]
    assert dashboard.temperature_volatility(_empty()) == []
    con.close()


def test_frost_days_threshold_inclusive_completed_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in [(0, 0.0), (1, 5.0), (2, -3.0), (3, -20.0)]]       # day 3 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    assert dashboard.frost_days(con, now_utc=now) == [
        {"city": "A", "days": 3, "frost_days": 2, "share": 0.6667, "coldest_c": -3.0, "coldest_day": dt.date(2026, 11, 3)}]
    assert dashboard.frost_days(con, now_utc=now, freeze_c=-5.0)[0]["frost_days"] == 0
    assert dashboard.frost_days(_empty()) == []
    con.close()


def test_city_temp_correlation_pairs_and_skips():
    con = warehouse.connect(":memory:")
    rows = []
    for d in range(6):
        for city, t in [("A", float(d)), ("B", 2.0 * d + 1), ("C", float(-d)), ("D", 5.0)]:
            rows.append({"city": city, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
                         "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 20, 12, tzinfo=dt.timezone.utc)
    got = {(r["city_a"], r["city_b"]): r["r"] for r in dashboard.city_temp_correlation(con, now_utc=now)}
    assert got == {("A", "B"): 1.0, ("A", "C"): -1.0, ("B", "C"): -1.0}   # D constant, skipped
    assert dashboard.city_temp_correlation(con, now_utc=now, min_days=7) == []
    assert dashboard.city_temp_correlation(_empty()) == []
    con.close()


def test_data_coverage_counts_short_days_and_skips_in_progress():
    con = warehouse.connect(":memory:")
    rows = []
    for d in range(3):                       # day 0 full, day 1 has 20 hours, day 2 in progress
        for h in range(24 if d == 0 else 20 if d == 1 else 5):
            rows.append({"city": "A", "hour": T0 + dt.timedelta(days=d, hours=h), "ingested_at": T0,
                         "temperature_2m": 1.0, "precipitation": 0.0, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 3, tzinfo=dt.timezone.utc)
    assert dashboard.data_coverage(con, now_utc=now) == [{"city": "A", "days": 2, "first_date": "2026-11-01",
            "last_date": "2026-11-02", "missing_days": 0, "short_days": 1, "missing_hours": 4}]
    assert dashboard.data_coverage(_empty()) == []
    con.close()


def test_diurnal_range_mean_widest_and_completed_only():
    con = warehouse.connect(":memory:")
    rows = []
    for d, (lo, hi) in enumerate([(0.0, 10.0), (2.0, 6.0), (-5.0, 30.0)]):   # day 2 in progress
        for h, t in ((0, lo), (12, hi)):
            rows.append({"city": "A", "hour": T0 + dt.timedelta(days=d, hours=h), "ingested_at": T0,
                         "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 6, tzinfo=dt.timezone.utc)
    assert dashboard.diurnal_range(con, now_utc=now) == [
        {"city": "A", "days": 2, "mean_range_c": 7.0, "widest_c": 10.0, "widest_day": dt.date(2026, 11, 1)}]
    assert dashboard.diurnal_range(_empty()) == []
    con.close()


def test_breezy_days_threshold_inclusive_completed_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 5.0, "precipitation": 0.0, "wind_speed_10m": w}
            for d, w in [(0, 30.0), (1, 29.9), (2, 45.0), (3, 90.0)]]       # day 3 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    assert dashboard.breezy_days(con, now_utc=now, threshold_kmh=30.0) == [
        {"city": "A", "days": 3, "breezy_days": 2, "share": 0.6667, "peak_kmh": 45.0, "peak_day": dt.date(2026, 11, 3)}]
    assert dashboard.breezy_days(con, now_utc=now, threshold_kmh=50.0)[0]["breezy_days"] == 0
    assert dashboard.breezy_days(_empty()) == []
    con.close()


def test_temperature_slope_exact_line_min_days_and_completed_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 10.0 - 0.5 * d if d < 8 else 99.0, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d in range(9)]                                              # day 8 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 9, 6, tzinfo=dt.timezone.utc)
    assert dashboard.temperature_slope(con, now_utc=now) == [
        {"city": "A", "days": 8, "slope_c_per_day": -0.5, "fitted_change_c": -3.5}]
    assert dashboard.temperature_slope(con, now_utc=now, min_days=9) == []
    assert dashboard.temperature_slope(_empty()) == []
    con.close()


def test_wet_day_intensity_threshold_inclusive_zero_wet_and_completed_only():
    con = warehouse.connect(":memory:")
    rows = []
    for city, rain in (("A", [1.0, 0.9, 3.0, 50.0]), ("B", [0.0, 0.2, 0.0, 9.0])):     # day 3 in progress
        for d, mm in enumerate(rain):
            rows.append({"city": city, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
                         "temperature_2m": 5.0, "precipitation": mm, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    assert dashboard.wet_day_intensity(con, now_utc=now) == [
        {"city": "A", "days": 3, "wet_days": 2, "share": 0.6667, "mean_wet_mm": 2.0},
        {"city": "B", "days": 3, "wet_days": 0, "share": 0.0, "mean_wet_mm": 0.0}]
    assert dashboard.wet_day_intensity(_empty()) == []
    con.close()


def test_wind_summary_mean_p90_nearest_rank_completed_only():
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 5.0, "precipitation": 0.0, "wind_speed_10m": float(w)}
            for d, w in enumerate(list(range(10, 110, 10)) + [500])]        # last day in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 11, 6, tzinfo=dt.timezone.utc)
    assert dashboard.wind_summary(con, now_utc=now) == [
        {"city": "A", "days": 10, "mean_peak_kmh": 55.0, "p90_peak_kmh": 90.0}]
    assert dashboard.wind_summary(_empty()) == []
    con.close()


def test_longest_dry_streaks_breaks_on_rain_gap_and_in_progress_days():
    con = warehouse.connect(":memory:")
    # A: dry d0-d2, rain d3, dry d4. B: dry d0, missing d1, dry d2-d3. C: wet only.
    load(con, [("A", 0, 0, 5), ("A", 1, 0, 5), ("A", 2, 0.05, 5), ("A", 3, 2.0, 5), ("A", 4, 0, 5),
               ("B", 0, 0, 5), ("B", 2, 0, 5), ("B", 3, 0, 5), ("C", 0, 1.0, 5)])
    out = extremes.longest_dry_streaks(con, now_utc=dt.datetime(2026, 11, 5, 12, tzinfo=dt.timezone.utc))
    assert [(r["city"], r["days"]) for r in out] == [("A", 3), ("B", 2)]
    assert out[0]["start"] == dt.date(2026, 11, 1) and out[0]["end"] == dt.date(2026, 11, 3)
    # Nov 3 still in progress at this moment, so A's run is cut to 2 days
    early = extremes.longest_dry_streaks(con, now_utc=dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc))
    assert [(r["city"], r["days"]) for r in early] == [("A", 2), ("B", 1)]
    con.close()


def test_cli_dry_streak_cutoff_matches_dashboard():
    con = warehouse.connect(":memory:")
    # 0.5 mm days are dry under the shared 1 mm cutoff; 1.0 mm is wet
    load(con, [("A", 0, 0.5, 5), ("A", 1, 0.5, 5), ("A", 2, 1.0, 5), ("A", 3, 0.0, 5)])
    now = dt.datetime(2026, 11, 10, tzinfo=dt.timezone.utc)
    cli_run = extremes.longest_dry_streaks(con, now_utc=now)[0]["days"]
    dash = dashboard.dry_streaks(con, now_utc=now)[0]["longest_dry_days"]
    assert cli_run == dash == 2 and extremes.DRY_DAY_MM == 1.0
    con.close()


def test_dry_streak_never_spans_a_missing_day_and_cli_matches_dashboard():
    con = warehouse.connect(":memory:")
    # A: dry d0, d1, (d2 missing), d3, d4, d5 -> longest 3, current 3. B: dry d0, d2 (gap) -> 1.
    load(con, [("A", 0, 0, 5), ("A", 1, 0, 5), ("A", 3, 0, 5), ("A", 4, 0, 5), ("A", 5, 0, 5),
               ("B", 0, 0, 5), ("B", 2, 0, 5)])
    now = dt.datetime(2026, 11, 10, tzinfo=dt.timezone.utc)
    dash = {r["city"]: r for r in dashboard.dry_streaks(con, now_utc=now)}
    cli = {r["city"]: r["days"] for r in extremes.longest_dry_streaks(con, now_utc=now)}
    assert dash["A"]["longest_dry_days"] == cli["A"] == 3 and dash["A"]["current_dry_days"] == 3
    assert dash["B"]["longest_dry_days"] == cli["B"] == 1 and dash["B"]["current_dry_days"] == 1
    con.close()


def test_biggest_temp_swings_skips_gaps_and_in_progress_days(capsys):
    from weatherwh import cli
    con = warehouse.connect(":memory:")
    spec = [("A", 0, 10.0), ("A", 1, 14.0), ("A", 2, 13.0), ("A", 4, 30.0), ("B", 0, 5.0), ("B", 1, 2.0)]
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0} for c, d, t in spec]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 20, tzinfo=dt.timezone.utc)
    out = extremes.biggest_temp_swings(con, now_utc=now)
    # A d3->d4 pair is not consecutive (d3 missing), so the 30.0 jump never counts
    assert [(r["city"], r["change_c"]) for r in out] == [("A", 4.0), ("B", -3.0), ("A", -1.0)]
    assert extremes.biggest_temp_swings(con, n=1, now_utc=now)[0]["day"] == dt.date(2026, 11, 2)
    assert cli.main(["swings"], con=con) == 0
    assert "Model output" in capsys.readouterr().out
    con.close()


def test_wettest_3day_windows_need_consecutive_days_and_complete_days(capsys):
    from weatherwh import cli
    con = warehouse.connect(":memory:")
    # A: 1,2,3,4 then a gap then 50 (d5): best window is d1-d3 = 9.0; B: only two days
    load(con, [("A", 0, 1.0, 5), ("A", 1, 2.0, 5), ("A", 2, 3.0, 5), ("A", 3, 4.0, 5), ("A", 5, 50.0, 5),
               ("B", 0, 9.0, 5), ("B", 1, 9.0, 5)])
    now = dt.datetime(2026, 11, 20, tzinfo=dt.timezone.utc)
    out = extremes.wettest_3day_windows(con, now_utc=now)
    assert [(r["city"], r["total_mm"], r["start"]) for r in out] == [("A", 9.0, dt.date(2026, 11, 2))]
    assert cli.main(["wet3"], con=con) == 0
    assert "Model output" in capsys.readouterr().out
    con.close()


def test_windiest_days_orders_ties_and_excludes_in_progress(capsys):
    from weatherwh import cli
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 0, 30.0), ("B", 0, 0, 30.0), ("A", 1, 0, 55.0), ("A", 2, 0, 99.0)])
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)   # Nov 3 (day 2) still in progress for city-local
    out = extremes.windiest_days(con, now_utc=now)
    assert [(r["city"], r["max_wind_kmh"]) for r in out][:3] == [("A", 55.0), ("A", 30.0), ("B", 30.0)]
    assert all(r["max_wind_kmh"] != 99.0 for r in out)
    assert len(extremes.windiest_days(con, n=1, now_utc=now)) == 1
    assert cli.main(["windy"], con=con) == 0
    assert "Model output" in capsys.readouterr().out
    con.close()


def test_widest_temp_range_days_excludes_in_progress_and_rounds(capsys):
    from weatherwh import cli
    con = warehouse.connect(":memory:")
    spec = [("A", 0, 0, 2.0), ("A", 0, 12, 11.5), ("A", 1, 0, 5.0), ("A", 1, 12, 7.0),
            ("B", 0, 0, 0.0), ("B", 0, 12, 9.5), ("A", 2, 0, -10.0), ("A", 2, 12, 30.0)]
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d, hours=h), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0} for c, d, h, t in spec]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)   # day 2 still in progress
    out = extremes.widest_temp_range_days(con, now_utc=now)
    assert [(r["city"], r["range_c"]) for r in out][:3] == [("A", 9.5), ("B", 9.5), ("A", 2.0)]
    assert all(r["range_c"] != 40.0 for r in out)
    assert len(extremes.widest_temp_range_days(con, n=1, now_utc=now)) == 1
    assert cli.main(["range"], con=con) == 0
    assert "Model output" in capsys.readouterr().out
    con.close()


def test_coldest_days_order_ties_and_in_progress_excluded():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for c, d, t in [("A", 0, 4.0), ("B", 0, -2.0), ("A", 1, -2.0), ("A", 2, -30.0)]]   # day 2 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)
    out = extremes.coldest_days(con, now_utc=now)
    assert [(r["city"], r["min_temp_c"]) for r in out] == [("A", -2.0), ("B", -2.0), ("A", 4.0)]   # tie: city, then day
    assert out[0]["day"] < out[1]["day"] or out[0]["city"] < out[1]["city"]
    assert len(extremes.coldest_days(con, n=1, now_utc=now)) == 1
    con.close()


def test_degree_days_sums_base_and_in_progress_excluded():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in [(0, 8.0), (1, 25.0), (2, 18.0), (3, -50.0)]]       # day 3 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    out = extremes.degree_days(con, now_utc=now)
    assert out == [{"city": "A", "days": 3, "heating_dd": 10.0, "cooling_dd": 7.0, "base_c": 18.0}]
    assert extremes.degree_days(con, base_c=10.0, now_utc=now)[0]["heating_dd"] == 2.0
    con.close()


def test_monthly_summary_aggregates_complete_days_and_partial_months():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = []
    for d, t, mm, w in [(0, 10.0, 1.0, 20.0), (1, 14.0, 2.5, 35.0), (2, 99.0, 9.0, 99.0)]:   # day 2 in progress
        h = T0 + dt.timedelta(days=d)
        rows.append({"city": "A", "hour": h, "ingested_at": T0, "temperature_2m": t, "precipitation": mm, "wind_speed_10m": w})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)
    out = extremes.monthly_summary(con, now_utc=now)
    assert len(out) == 1
    m = out[0]
    assert m["city"] == "A" and m["month"] == T0.strftime("%Y-%m") and m["days"] == 2
    assert m["partial"] and m["days_in_month"] == 30
    assert m["avg_temp_c"] == 12.0 and m["total_precip_mm"] == 3.5 and m["peak_wind_kmh"] == 35.0
    con.close()


def test_freezing_days_counts_complete_days_at_or_below_threshold():
    import datetime as dt
    from weatherwh import extremes, warehouse
    con = warehouse.connect(":memory:")
    t0 = dt.datetime(2026, 1, 1)
    rows = [{"city": "Chicago", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d, t in enumerate([-3.0, 0.0, 0.1, 6.0])]
    rows.append({**rows[0], "city": "Miami", "temperature_2m": 20.0})
    warehouse.refresh(con, rows)
    out = extremes.freezing_days(con, now_utc=dt.datetime(2026, 3, 1))
    assert out[0] == {"city": "Chicago", "freezing_days": 2, "days": 4, "share": 0.5}
    assert out[1] == {"city": "Miami", "freezing_days": 0, "days": 1, "share": 0.0}
    assert extremes.freezing_days(con, threshold_c=-5, now_utc=dt.datetime(2026, 3, 1))[0]["freezing_days"] == 0
    assert extremes.freezing_days(con, now_utc=dt.datetime(2026, 1, 1)) == []  # nothing is complete yet


def test_freeze_cli_prints_caveat(capsys):
    import datetime as dt
    from weatherwh import cli, warehouse
    con = warehouse.connect(":memory:")
    t0 = dt.datetime(2026, 1, 1)
    warehouse.refresh(con, [{"city": "Chicago", "hour": t0, "ingested_at": t0, "temperature_2m": -1.0,
                             "precipitation": 0.0, "wind_speed_10m": 5.0}])
    assert cli.main(["freeze"], con=con) == 0
    out = capsys.readouterr().out
    assert "Chicago" in out and "1 of 1" in out and "not an official frost definition" in out


def test_wet_day_share_counts_days_at_or_above_cutoff():
    import datetime as dt
    from weatherwh import extremes, warehouse
    con = warehouse.connect(":memory:")
    t0 = dt.datetime(2026, 1, 1)
    rows = [{"city": "Chicago", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0,
             "temperature_2m": 5.0, "precipitation": p, "wind_speed_10m": 5.0} for d, p in enumerate([0.0, 1.0, 0.9, 6.0])]
    rows.append({**rows[0], "city": "Phoenix", "precipitation": 0.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    out = extremes.wet_day_share(con, now_utc=now)
    assert out[0] == {"city": "Chicago", "wet_days": 2, "days": 4, "share": 0.5}
    assert out[1] == {"city": "Phoenix", "wet_days": 0, "days": 1, "share": 0.0}
    assert extremes.wet_day_share(con, wet_mm=5, now_utc=now)[0]["wet_days"] == 1
    assert extremes.wet_day_share(con, now_utc=dt.datetime(2026, 1, 1)) == []


def test_wetdays_through_script_entry_point(tmp_path):
    import subprocess, sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    warehouse.refresh(con, [{"city": "Chicago", "hour": t0, "ingested_at": t0, "temperature_2m": 1.0,
                             "precipitation": 3.0, "wind_speed_10m": 5.0}])
    con.close()
    r = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "wetdays"], cwd=root, capture_output=True, text=True,
                       env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert r.returncode == 0 and "Chicago" in r.stdout and "1 of 1" in r.stdout and "Illustrative cutoff" in r.stdout


def test_hot_days_counts_complete_days_at_or_above_threshold_and_cli_entry_point(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    t0 = dt.datetime(2026, 7, 1)
    def rows(city, temps):
        return [{"city": city, "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": t,
                 "precipitation": 0.0, "wind_speed_10m": 5.0} for d, t in enumerate(temps)]
    con = warehouse.connect(":memory:")
    warehouse.refresh(con, rows("Phoenix", [41.0, 30.0, 29.9, 35.0]) + rows("Oslo", [15.0]))
    out = extremes.hot_days(con, now_utc=dt.datetime(2026, 9, 1))
    assert out[0] == {"city": "Phoenix", "hot_days": 3, "days": 4, "share": 0.75}
    assert out[1] == {"city": "Oslo", "hot_days": 0, "days": 1, "share": 0.0}
    assert extremes.hot_days(con, threshold_c=40, now_utc=dt.datetime(2026, 9, 1))[0]["hot_days"] == 1
    assert extremes.hot_days(con, now_utc=dt.datetime(2026, 7, 1)) == []
    root = Path(__file__).resolve().parents[1]
    db = tmp_path / "w.duckdb"
    c2 = warehouse.connect(str(db))
    warehouse.refresh(c2, rows("Phoenix", [41.0]))
    c2.close()
    r = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "hotdays", "--above", "35"], cwd=root,
                       capture_output=True, text=True, env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert r.returncode == 0 and "Phoenix" in r.stdout and "1 of 1" in r.stdout and "not an official heat-alert" in r.stdout


def test_coverage_counts_complete_in_progress_and_gaps(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    t0 = dt.datetime(2026, 7, 1)

    def rows(city, offsets):
        return [{"city": city, "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 20.0,
                 "precipitation": 0.0, "wind_speed_10m": 5.0} for d in offsets]
    con = warehouse.connect(":memory:")
    warehouse.refresh(con, rows("Oslo", [0, 1, 4, 6]) + rows("Rome", [2]))
    out = extremes.coverage(con, now_utc=dt.datetime(2026, 9, 1))
    assert out[0] == {"city": "Oslo", "days": 4, "complete": 4, "in_progress": 0, "first": "2026-07-01", "last": "2026-07-07", "missing_days": 3, "longest_gap_days": 2}
    assert out[1]["city"] == "Rome" and out[1]["missing_days"] == out[1]["longest_gap_days"] == 0
    assert extremes.coverage(con, now_utc=dt.datetime(2026, 7, 1))[0]["in_progress"] >= 1
    root = Path(__file__).resolve().parents[1]
    db = tmp_path / "c.duckdb"
    c2 = warehouse.connect(str(db))
    warehouse.refresh(c2, rows("Oslo", [0, 3]))
    c2.close()
    r = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "coverage"], cwd=root,
                       capture_output=True, text=True, env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert r.returncode == 0 and "Oslo" in r.stdout and "missing 2 (longest gap 2 days)" in r.stdout


def test_every_cli_command_is_documented():
    """Doc-drift guard: a view added to the CLI must appear in its docstring and the README."""
    import re
    from pathlib import Path
    from weatherwh import cli
    src = Path(cli.__file__).read_text()
    names = sorted(set(re.findall(r'add_parser\("(\w+)"\)', src)))
    readme = (Path(cli.__file__).resolve().parents[2] / "README.md").read_text()
    assert len(names) >= 14 and "coverage" in names
    assert not [c for c in names if c not in cli.__doc__], "missing from cli.py docstring"
    assert not [c for c in names if c not in readme], "missing from README"


def test_every_query_command_reports_an_empty_or_missing_warehouse_instead_of_crashing(tmp_path, capsys):
    """Regression: on a fresh warehouse (no mart table) or a missing db file every command raised a
    raw DuckDB exception. Now they print what to do and exit 1."""
    import re
    from pathlib import Path
    from weatherwh import cli, warehouse
    src = Path(cli.__file__).read_text()
    names = sorted(set(re.findall(r'add_parser\("(\w+)"\)', src)))
    argv_for = {"city": ["city", "Oslo"]}
    empty = warehouse.connect(":memory:")
    for c in names:
        assert cli.main(argv_for.get(c, [c]), con=empty) == 1, c
        assert "daily_update.py" in capsys.readouterr().out, c
    assert cli.main(["--db", str(tmp_path / "nope.duckdb"), "latest"]) == 1
    assert "no warehouse" in capsys.readouterr().out


import pytest as _pytest


@_pytest.mark.parametrize("argv", [["city", "Newark", "--days=-3"], ["city", "Newark", "--days=0"],
                                   ["hotdays", "--above=nan"], ["hotdays", "--above=inf"],
                                   ["wetdays", "--mm=nan"], ["wetdays", "--mm=-1"],
                                   ["freeze", "--below=nan"], ["dd", "--base=nan"], ["dd", "--base=inf"],
                                   ["dd", "--base=abc"]])
def test_numeric_options_reject_nan_inf_negative_and_non_numbers(argv, capsys):
    """Regression: city --days=-3 crashed in DuckDB (negative LIMIT); nan/inf thresholds ran and
    printed plausible all-zero or all-days answers; --mm=-1 counted every day as wet."""
    from weatherwh import cli, warehouse
    with _pytest.raises(SystemExit) as e:
        cli.main(argv, con=warehouse.connect(":memory:"))
    assert e.value.code == 2
    assert "usage" in capsys.readouterr().err


def test_city_lookup_trims_spaces_and_unknown_city_lists_the_known_ones(capsys):
    """Regression: ' Newark ' found nothing, and an unknown city printed a bare 'no rows'."""
    from weatherwh import cli, warehouse
    con = warehouse.connect(":memory:")
    con.execute("CREATE TABLE mart_daily_city (city VARCHAR, day DATE, avg_temp_c DOUBLE, min_temp_c DOUBLE, "
                "max_temp_c DOUBLE, total_precip_mm DOUBLE, max_wind_kmh DOUBLE)")
    con.execute("INSERT INTO mart_daily_city VALUES ('Newark', DATE '2026-11-01', 10, 5, 15, 0, 10), "
                "('Oslo', DATE '2026-11-01', 1, -2, 3, 0, 20)")
    assert cli.main(["city", " newark "], con=con) == 0
    assert "Newark" in capsys.readouterr().out
    assert cli.main(["city", "Atlantis"], con=con) == 1
    out = capsys.readouterr().out
    assert "'Atlantis'" in out and "Newark, Oslo" in out


def _load_temps(con, city, temps):
    rows = [{"city": city, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 5.0} for d, t in enumerate(temps)]
    warehouse.refresh(con, rows)


def test_unusual_temp_days_scores_against_the_cities_own_window():
    con = warehouse.connect(":memory:")
    temps = [10.0] * 19 + [20.0]                      # one hot day among 20
    _load_temps(con, "A", temps)
    out = extremes.unusual_temp_days(con, z=2.0, now_utc=dt.datetime(2030, 1, 1))
    assert len(out) == 1 and out[0]["day"] == (T0 + dt.timedelta(days=19)).date() and out[0]["z"] > 4
    assert out[0]["days_in_window"] == 20 and out[0]["city_mean_c"] == 10.5
    assert extremes.unusual_temp_days(con, z=5.0, now_utc=dt.datetime(2030, 1, 1)) == []
    con.close()


def test_unusual_temp_days_skips_short_and_flat_windows_and_rejects_bad_z():
    import pytest
    con = warehouse.connect(":memory:")
    _load_temps(con, "Short", [1.0] * 5 + [30.0])                   # fewer than 14 days: skipped
    _load_temps(con, "Flat", [12.0] * 20)                           # no spread: skipped
    assert extremes.unusual_temp_days(con, now_utc=dt.datetime(2030, 1, 1)) == []
    for bad in (0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError):
            extremes.unusual_temp_days(con, z=bad)
    con.close()


def test_unusual_cli_command_runs_and_rejects_non_positive_z(capsys):
    import pytest
    from weatherwh import cli
    con = warehouse.connect(":memory:")
    _load_temps(con, "A", [10.0] * 19 + [20.0])
    assert cli.main(["unusual", "--z", "2"], con=con) == 0
    assert "screening" in capsys.readouterr().out
    assert cli.main(["unusual", "--z=-1"], con=con) == 2
    with pytest.raises(SystemExit):
        cli.main(["unusual", "--z=nan"], con=con)


def load_temps(con, spec):
    """spec: (city, day_offset, temperature_c); no precip or wind, one row at hour 0."""
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 0.0}
            for c, d, t in spec]
    warehouse.refresh(con, rows)


def test_longest_hot_streaks_runs_gaps_and_threshold():
    con = warehouse.connect(":memory:")
    load_temps(con, [("A", 0, 31.0), ("A", 1, 32.0), ("A", 2, 10.0), ("A", 3, 35.0),
                     ("B", 0, 33.0), ("B", 2, 34.0)])      # B: day 1 missing, breaks the run
    out = extremes.longest_hot_streaks(con, 30.0)
    assert [(r["city"], r["days"], str(r["start"]), str(r["end"])) for r in out] == [
        ("A", 2, "2026-11-01", "2026-11-02"),               # day-3 single does not beat the 2-day run
        ("B", 1, "2026-11-01", "2026-11-01")]               # ties keep the earliest run
    assert extremes.longest_hot_streaks(con, 36.0) == []
    con.close()


def test_longest_hot_streaks_threshold_is_inclusive_and_excludes_in_progress():
    con = warehouse.connect(":memory:")
    today = extremes.city_today("A")
    spec = [("A", today - dt.timedelta(days=3), 29.9), ("A", today - dt.timedelta(days=2), 30.0), ("A", today - dt.timedelta(days=1), 30.0)]
    rows = [{"city": c, "hour": dt.datetime.combine(d, dt.time(12)), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 0.0}
            for c, d, t in spec]
    rows.append({"city": "A", "hour": dt.datetime.combine(today, dt.time(12)), "ingested_at": T0,
                 "temperature_2m": 40.0, "precipitation": 0.0, "wind_speed_10m": 0.0})
    warehouse.refresh(con, rows)                            # two complete days at exactly 30 C, then an in-progress day at 40 C
    out = extremes.longest_hot_streaks(con, 30.0)
    assert [(r["days"], str(r["start"]), str(r["end"])) for r in out] == [
        (2, str(today - dt.timedelta(days=2)), str(today - dt.timedelta(days=1)))]
    con.close()


def test_temp_volatility_math_gaps_and_order():
    con = warehouse.connect(":memory:")
    # A: steady 10, then 20, then 10 -> changes +10, -10, pstdev 10.0
    load_temps(con, [("A", 0, 10.0), ("A", 1, 20.0), ("A", 2, 10.0)])
    # B: 10, 11, 12 -> changes +1, +1, pstdev 0.0
    load_temps(con, [("B", 0, 10.0), ("B", 1, 11.0), ("B", 2, 12.0)])
    # C: day 1 missing, so no consecutive pairs at all
    load_temps(con, [("C", 0, 10.0), ("C", 2, 30.0)])
    out = extremes.temp_volatility(con)
    assert [(r["city"], r["volatility_c"], r["pairs"]) for r in out] == [("A", 10.0, 2), ("B", 0.0, 2)]
    con.close()


def test_temp_volatility_excludes_in_progress_days():
    con = warehouse.connect(":memory:")
    today = extremes.city_today("A")
    spec = [("A", today - dt.timedelta(days=2), 10.0), ("A", today - dt.timedelta(days=1), 20.0)]
    rows = [{"city": c, "hour": dt.datetime.combine(d, dt.time(12)), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 0.0}
            for c, d, t in spec]
    rows.append({"city": "A", "hour": dt.datetime.combine(today, dt.time(12)), "ingested_at": T0,
                 "temperature_2m": 90.0, "precipitation": 0.0, "wind_speed_10m": 0.0})
    warehouse.refresh(con, rows)   # today's 90 C is in progress: only one pair, under the two-pair floor
    assert extremes.temp_volatility(con) == []
    con.close()


def test_longest_wet_streaks_runs_gaps_and_inclusive_cutoff():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 1.0, 0.0), ("A", 1, 2.0, 0.0), ("A", 2, 0.0, 0.0), ("A", 3, 5.0, 0.0),
               ("B", 0, 3.0, 0.0), ("B", 2, 3.0, 0.0)])          # B: day 1 missing breaks the run
    out = extremes.longest_wet_streaks(con, 1.0)
    assert [(r["city"], r["days"], str(r["start"]), str(r["end"])) for r in out] == [
        ("A", 2, "2026-11-01", "2026-11-02"), ("B", 1, "2026-11-01", "2026-11-01")]
    assert extremes.longest_wet_streaks(con, 6.0) == []
    con.close()


def test_window_halves_math_odd_count_and_floor():
    con = warehouse.connect(":memory:")
    load_temps(con, [("A", d, t) for d, t in enumerate([10.0, 10.0, 10.0, 10.0, 99.0, 20.0, 20.0, 20.0, 20.0])])   # 9 days: middle (99) left out
    load_temps(con, [("B", d, 5.0) for d in range(7)])                                                           # under the floor
    out = extremes.window_halves(con, min_days=8)
    assert out == [{"city": "A", "days": 9, "first_half_c": 10.0, "second_half_c": 20.0, "change_c": 10.0}]
    con.close()


def test_mean_daily_range_complete_days_only_and_order():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = []
    for city, d, lo, hi in [("A", 0, 2.0, 10.0), ("A", 1, 5.0, 9.0), ("A", 2, -50.0, 50.0), ("B", 0, 0.0, 12.0)]:
        for h, t in ((0, lo), (12, hi)):
            rows.append({"city": city, "hour": T0 + dt.timedelta(days=d, hours=h), "ingested_at": T0,
                         "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 6, tzinfo=dt.timezone.utc)      # A day 2 in progress
    out = extremes.mean_daily_range(con, now_utc=now)
    assert out == [{"city": "B", "days": 1, "mean_range_c": 12.0, "max_range_c": 12.0},
                   {"city": "A", "days": 2, "mean_range_c": 6.0, "max_range_c": 8.0}]
    assert extremes.mean_daily_range(_empty()) == []
    con.close()


def test_hottest_days_order_ties_and_in_progress_excluded():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for c, d, t in [("A", 0, 30.0), ("B", 0, 35.0), ("A", 1, 35.0), ("A", 2, 50.0)]]   # day 2 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)
    out = extremes.hottest_days(con, now_utc=now)
    assert [(r["city"], r["max_temp_c"]) for r in out] == [("A", 35.0), ("B", 35.0), ("A", 30.0)]
    assert len(extremes.hottest_days(con, n=1, now_utc=now)) == 1 and extremes.hottest_days(_empty()) == []
    con.close()


def test_longest_freeze_streaks_runs_gaps_and_threshold():
    con = warehouse.connect(":memory:")
    load_temps(con, [("A", 0, -1.0), ("A", 1, -2.0), ("A", 2, 5.0), ("A", 3, -3.0),
                     ("B", 0, -4.0), ("B", 2, -5.0)])      # B: day 1 missing, breaks the run
    out = extremes.longest_freeze_streaks(con, 0.0)
    assert [(r["city"], r["days"], str(r["start"]), str(r["end"])) for r in out] == [
        ("A", 2, "2026-11-01", "2026-11-02"), ("B", 1, "2026-11-01", "2026-11-01")]
    assert extremes.longest_freeze_streaks(con, -10.0) == []
    assert extremes.longest_freeze_streaks(con, 10.0)[0]["days"] == 4 and extremes.longest_freeze_streaks(_empty()) == []
    con.close()


def test_windy_days_threshold_share_and_in_progress_excluded():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 10.0, "precipitation": 0.0, "wind_speed_10m": w}
            for c, d, w in [("A", 0, 60.0), ("A", 1, 50.0), ("A", 2, 10.0), ("A", 3, 90.0), ("B", 0, 49.9)]]   # A day 3 in progress
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    out = extremes.windy_days(con, now_utc=now)
    assert out == [{"city": "A", "windy_days": 2, "days": 3, "share": 0.6667},
                   {"city": "B", "windy_days": 0, "days": 1, "share": 0.0}]
    assert extremes.windy_days(con, 70.0, now_utc=now)[0]["windy_days"] == 0 and extremes.windy_days(_empty()) == []
    con.close()


def test_temp_slope_exact_line_floor_and_in_progress_excluded():
    from weatherwh import extremes
    con = warehouse.connect(":memory:")
    rows = [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0,
             "temperature_2m": 10.0 - 0.5 * d if d < 14 else 99.0, "precipitation": 0.0, "wind_speed_10m": 5.0}
            for d in range(15)]                                       # day 14 in progress, would bend the line
    rows += [{"city": "B", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": 1.0,
              "precipitation": 0.0, "wind_speed_10m": 5.0} for d in range(5)]      # B under the floor
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 15, 12, tzinfo=dt.timezone.utc)
    out = extremes.temp_slope(con, now_utc=now)
    assert out == [{"city": "A", "days": 14, "slope_c_per_day": -0.5, "slope_c_per_week": -3.5}]
    assert extremes.temp_slope(_empty()) == []
    con.close()


def test_wet_intensity_mean_max_cutoff_and_cli(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    rows = [{"city": "Chicago", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0,
             "temperature_2m": 5.0, "precipitation": p, "wind_speed_10m": 5.0} for d, p in enumerate([0.0, 2.0, 0.9, 6.0])]
    rows.append({**rows[0], "city": "Phoenix", "precipitation": 0.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    out = extremes.wet_intensity(con, now_utc=now)
    assert out == [{"city": "Chicago", "wet_days": 2, "mean_mm": 4.0, "max_mm": 6.0}]
    assert extremes.wet_intensity(con, wet_mm=5, now_utc=now)[0]["wet_days"] == 1
    assert extremes.wet_intensity(con, now_utc=dt.datetime(2026, 1, 1)) == []
    con.close()
    root = Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "wetintensity"], cwd=root, capture_output=True, text=True,
                       env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert r.returncode == 0 and "Chicago" in r.stdout and "mean" in r.stdout and "noisy" in r.stdout


def test_latest_anomaly_zscore_skips_short_flat_and_cli(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    temps = [10.0, 12.0] * 7 + [20.0]                      # 14 earlier days (mean 11, sd 1) then a 20 C day
    rows = [{"city": "Chicago", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 5.0} for d, t in enumerate(temps)]
    rows += [{"city": "Flat", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 5.0,
              "precipitation": 0.0, "wind_speed_10m": 5.0} for d in range(15)]
    rows += [{"city": "Short", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": float(d),
              "precipitation": 0.0, "wind_speed_10m": 5.0} for d in range(5)]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1, 12, tzinfo=dt.timezone.utc)
    out = extremes.latest_anomaly(con, now_utc=now)
    assert len(out) == 1                                      # Flat has no spread, Short has too few days
    r = out[0]
    assert r["city"] == "Chicago" and r["day"] == "2026-01-15" and r["window_mean_c"] == 11.0
    assert r["diff_c"] == 9.0 and r["z"] == 9.0 and r["days"] == 15
    assert extremes.latest_anomaly(con, now_utc=dt.datetime(2026, 1, 1)) == []
    assert r["days_before_yesterday"] == 44
    yesterday = extremes.latest_anomaly(con, now_utc=dt.datetime(2026, 1, 16, 12, tzinfo=dt.timezone.utc))
    assert yesterday[0]["days_before_yesterday"] == 0
    assert extremes.latest_anomaly(con, min_days=1, now_utc=dt.datetime(2026, 1, 2, 12, tzinfo=dt.timezone.utc)) == []
    con.close()
    root = Path(__file__).resolve().parents[1]
    p = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "latestanomaly"], cwd=root, capture_output=True, text=True,
                       env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert p.returncode == 0 and "Chicago" in p.stdout and "not climate normals" in p.stdout and "days before local yesterday" in p.stdout


def test_weekly_summary_monday_weeks_partial_flag_and_cli(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)                           # a Thursday: first week has Thu-Sun = 4 days
    rows = [{"city": "Chicago", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 10.0 + d,
             "precipitation": 1.0, "wind_speed_10m": 5.0 + d} for d in range(11)]    # Jan 1 to Jan 11
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    out = extremes.weekly_summary(con, now_utc=now)
    assert [(r["week_start"], r["days"], r["partial"]) for r in out] == [
        ("2025-12-29", 4, True), ("2026-01-05", 7, False)]
    full = out[1]
    assert full["total_precip_mm"] == 7.0 and full["peak_wind_kmh"] == 15.0 and full["avg_temp_c"] == 17.0  # days 4..10 -> 14..20
    assert extremes.weekly_summary(con, now_utc=dt.datetime(2026, 1, 1)) == []
    con.close()
    root = Path(__file__).resolve().parents[1]
    run = lambda *a: subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), *a], cwd=root, capture_output=True,
                                    text=True, env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    p = run("weekly", "--last", "1")
    assert p.returncode == 0 and "2026-01-05" in p.stdout and "2025-12-29" not in p.stdout and "partial week" in p.stdout


def test_temp_wind_correlation_known_values_skips_and_cli(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    rows = []
    for d in range(14):
        rows.append({"city": "Up", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": float(d),
                     "precipitation": 0.0, "wind_speed_10m": 2.0 * d + 1})              # perfectly aligned: r = +1
        rows.append({"city": "Down", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": float(d),
                     "precipitation": 0.0, "wind_speed_10m": 30.0 - d})                  # perfectly opposed: r = -1
        rows.append({"city": "Flat", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": float(d),
                     "precipitation": 0.0, "wind_speed_10m": 5.0})                       # no wind spread: skipped
    for d in range(5):
        rows.append({"city": "Short", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": float(d),
                     "precipitation": 0.0, "wind_speed_10m": float(d)})                  # too few days: skipped
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    out = extremes.temp_wind_correlation(con, now_utc=now)
    assert out == [{"city": "Down", "days": 14, "r": -1.0}, {"city": "Up", "days": 14, "r": 1.0}]
    assert extremes.temp_wind_correlation(con, now_utc=dt.datetime(2026, 1, 1)) == []
    con.close()
    root = Path(__file__).resolve().parents[1]
    p = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "tempwind"], cwd=root, capture_output=True, text=True,
                       env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert p.returncode == 0 and "Up" in p.stdout and "no statement about cause" in p.stdout


def test_wet_dry_wind_known_values_threshold_skips_and_cli(tmp_path):
    import subprocess, sys
    from pathlib import Path
    from weatherwh import extremes, warehouse
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    rows = []
    for d in range(6):
        wet = d < 3
        rows.append({"city": "Gusty", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 5.0,
                     "precipitation": 4.0 if wet else 0.0, "wind_speed_10m": 40.0 if wet else 10.0})
        rows.append({"city": "Thin", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 5.0,
                     "precipitation": 4.0 if d == 0 else 0.0, "wind_speed_10m": 20.0})      # one wet day only: skipped
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    out = extremes.wet_dry_wind(con, now_utc=now)
    assert out == [{"city": "Gusty", "wet_days": 3, "dry_days": 3, "wet_wind_kmh": 40.0, "dry_wind_kmh": 10.0, "diff_kmh": 30.0}]
    assert extremes.wet_dry_wind(con, mm=5.0, now_utc=now) == []                           # nothing reaches 5 mm
    assert extremes.wet_dry_wind(con, now_utc=dt.datetime(2026, 1, 1)) == []              # no complete days yet
    con.close()
    root = Path(__file__).resolve().parents[1]
    p = subprocess.run([sys.executable, "scripts/query.py", "--db", str(db), "wetwind"], cwd=root, capture_output=True, text=True,
                       env={"PYTHONPATH": str(root / "src"), "PATH": ""})
    assert p.returncode == 0 and "Gusty" in p.stdout and "no statement about cause" in p.stdout


def test_wet_dry_temp_known_values_and_bad_column_guard(tmp_path):
    import pytest
    from weatherwh import extremes, warehouse
    con = warehouse.connect(str(tmp_path / "w.duckdb"))
    t0 = dt.datetime(2026, 1, 1)
    rows = []
    for d in range(6):
        wet = d < 3
        rows.append({"city": "Cool", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0, "temperature_2m": 4.0 if wet else 10.0,
                     "precipitation": 3.0 if wet else 0.0, "wind_speed_10m": 5.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 3, 1)
    assert extremes.wet_dry_temp(con, now_utc=now) == [{"city": "Cool", "wet_days": 3, "dry_days": 3, "wet_temp_c": 4.0,
                                                         "dry_temp_c": 10.0, "diff_c": -6.0}]
    assert extremes.wet_dry_temp(con, mm=9.0, now_utc=now) == []
    with pytest.raises(ValueError):
        extremes._wet_dry_means(con, "city; DROP TABLE x", 1.0, 3, now)
    con.close()


def test_rain_concentration_shares_floor_and_dry_city():
    con = warehouse.connect(":memory:")
    wet = [10.0, 0.0, 5.0, 3.0, 2.0] + [0.0] * 10                      # 15 days, total 20: top1 0.5, top3 0.9
    rows = [("A", d, p, 0.0) for d, p in enumerate(wet)]
    rows += [("Dry", d, 0.0, 0.0) for d in range(15)]                  # no rain: skipped
    rows += [("Thin", d, 1.0, 0.0) for d in range(5)]                  # under the floor: skipped
    load(con, rows)
    out = extremes.rain_concentration(con)
    assert out == [{"city": "A", "days": 15, "total_mm": 20.0, "top1_share": 0.5, "top3_share": 0.9,
                    "wettest_dates": [(T0 + dt.timedelta(days=d)).date().isoformat() for d in (0, 2, 3)]}]
    assert extremes.rain_concentration(con, min_days=3)[0]["city"] == "A"
    assert extremes.rain_concentration(con, min_days=20) == []
    con.close()


def test_monthly_summary_uses_leap_year_calendar_and_flags_missing_day():
    from weatherwh import extremes
    with warehouse.connect(":memory:") as con:
        start = dt.datetime(2028, 2, 1)
        rows = [{"city": city, "hour": start + dt.timedelta(days=d), "ingested_at": start,
                 "temperature_2m": 10.0, "precipitation": 1.0, "wind_speed_10m": 5.0}
                for city, days in [("A", range(29)), ("B", range(1, 29))] for d in days]
        warehouse.refresh(con, rows)
        out = extremes.monthly_summary(con, now_utc=dt.datetime(2028, 3, 2, tzinfo=dt.timezone.utc))
    assert [(r["city"], r["days"], r["days_in_month"], r["partial"]) for r in out] == [
        ("A", 29, 29, False), ("B", 28, 29, True)]


def test_rain_concentration_does_not_list_dry_dates_and_breaks_ties_by_date():
    with warehouse.connect(":memory:") as con:
        load(con, [("A", d, 5.0 if d in (1, 4) else 0.0, 0.0) for d in range(7, -1, -1)])
        (row,) = extremes.rain_concentration(con, min_days=8)
    assert row["wettest_dates"] == [(T0 + dt.timedelta(days=d)).date().isoformat() for d in (1, 4)]
    assert row["top1_share"] == 0.5 and row["top3_share"] == 1


def test_average_temperature_forecast_band_has_width_for_one_day(tmp_path, monkeypatch):
    import datetime as dt
    from matplotlib.axes import Axes
    from weatherwh import dashboard
    from test_warehouse import make_rows

    today = dt.date(2026, 12, 16)
    spans = []
    old = Axes.axvspan

    def capture(self, left, right, **kwargs):
        spans.append((left, right, kwargs['label']))
        return old(self, left, right, **kwargs)

    monkeypatch.setattr(Axes, 'axvspan', capture)
    with warehouse.connect() as con:
        warehouse.refresh(con, make_rows(day=dt.datetime(2026, 12, 16), hours=24))
        assert dashboard.plot_avg_temp(con, tmp_path / 'temp.png', today=today)
        assert dashboard.plot_avg_temp(con, tmp_path / 'past.png', today=today + dt.timedelta(days=1))
    assert len(spans) == 1
    left, right, label = spans[0]
    assert right - left == dt.timedelta(days=1)
    assert label == 'Includes forecast hours'


def test_coverage_counts_missing_calendar_date_separately_from_short_stored_day():
    from test_warehouse import make_rows

    with warehouse.connect() as con:
        warehouse.refresh(con, make_rows(day=dt.datetime(2026, 10, 5), hours=24)
                          + make_rows(day=dt.datetime(2026, 10, 7), hours=20))
        assert dashboard.data_coverage(con, now_utc=dt.datetime(2026, 10, 9, tzinfo=dt.timezone.utc)) == [
            {'city': 'Newark', 'days': 2, 'first_date': '2026-10-05', 'last_date': '2026-10-07',
             'missing_days': 1, 'short_days': 1, 'missing_hours': 4}]
        md = dashboard.render_markdown(con)
        section = md.split("## Data coverage", 1)[1].split("\n## ", 1)[0]
        assert "First stored date | Last stored date" in section
        assert "| Newark | 2026-10-05 | 2026-10-07 | 2 | 1 | 1 | 4 |" in section


def test_future_fetch_timestamp_is_not_fresh():
    from weatherwh import quality
    with warehouse.connect() as con:
        now = dt.datetime(2026, 12, 20, 12, 0)
        warehouse.record_fetch(con, [_row('A', T0)], ['A'], now=now - dt.timedelta(hours=1))
        warehouse.record_fetch(con, [_row('A', T0)], ['A'], now=now + dt.timedelta(hours=1))
        assert quality.check_fresh_fetch(con, now=now, expected=['A']) == ['last successful fetch for A is dated in the future']


def test_dashboard_flags_future_fetch_time_without_reporting_an_age():
    con = warehouse.connect(':memory:')
    load(con, [('A', 0, 0.0, 5.0)])
    now = dt.datetime.now()
    future = now + dt.timedelta(hours=1)
    warehouse.record_fetch(con, [{'city': 'A', 'hour': now}], ['A'], now=future)
    row, = dashboard.source_freshness(con, now=now)
    assert row['future_success_timestamp'] is True and row['age_hours'] is None
    assert 'Invalid: future fetch timestamp | - | - |' in dashboard.render_markdown(con)


def test_missing_rain_total_is_not_a_dry_day():
    con = warehouse.connect(':memory:')
    load(con, [('A', 0, 0.0, 5.0), ('A', 1, 0.0, 5.0), ('A', 2, 0.0, 5.0)])
    con.execute("UPDATE mart_daily_city SET total_precip_mm = NULL WHERE day = '2026-11-02'")
    now = dt.datetime(2026, 11, 4, 12, tzinfo=dt.timezone.utc)
    assert dashboard.dry_streaks(con, now) == [
        {'city': 'A', 'current_dry_days': 1, 'longest_dry_days': 1}]
    con.execute("UPDATE mart_daily_city SET total_precip_mm = NULL WHERE day = '2026-11-03'")
    assert dashboard.dry_streaks(con, now)[0]['current_dry_days'] == 0


def test_week_over_week_omits_calendar_gap_even_with_enough_rows():
    con = warehouse.connect(':memory:')
    load(con, [('A', d, 0.0, 5.0) for d in (0, 1, 3, 4)])
    now = dt.datetime(2026, 11, 6, 12, tzinfo=dt.timezone.utc)
    assert dashboard.week_over_week_temp(con, now_utc=now, days=2) == []


def test_week_over_week_does_not_fall_back_to_stale_dates_when_latest_temperature_missing():
    con = warehouse.connect(':memory:')
    load(con, [('A', d, 0.0, 5.0) for d in range(5)])
    con.execute("UPDATE mart_daily_city SET avg_temp_c = NULL WHERE day = '2026-11-05'")
    now = dt.datetime(2026, 11, 6, 12, tzinfo=dt.timezone.utc)
    assert dashboard.week_over_week_temp(con, now_utc=now, days=2) == []


def test_precip_by_city_completed_only_skips_the_day_in_progress():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 2.0, 0.0), ("A", 1, 0.5, 0.0), ("A", 2, 9.0, 0.0)])
    days = [r[0] for r in con.execute("SELECT day FROM mart_daily_city ORDER BY day").fetchall()]
    now = dt.datetime.combine(days[-1], dt.time(12), tzinfo=dt.timezone.utc)
    assert extremes.precip_by_city(con, completed_as_of=now) == [("A", 2.5, 1, 2, days[0], days[1])]
    con.close()


def test_degree_days_table_shows_short_days():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 0.0, 5.0), ("A", 1, 0.0, 5.0)])       # one hourly value per day
    md = dashboard.render_markdown(con, generated_at=dt.datetime(2026, 11, 10, tzinfo=dt.timezone.utc))
    assert "| A | 2 | 2 | 16.0 | 0.0 |" in md
    con.close()


def test_week_over_week_precip_sums_ended_days_and_omits_gaps():
    con = warehouse.connect(":memory:")
    load(con, [("A", 0, 1.0, 5.0), ("A", 1, 2.0, 5.0), ("A", 2, 4.0, 5.0), ("A", 3, 8.0, 5.0), ("A", 4, 99.0, 5.0),
               ("B", 0, 1.0, 5.0), ("B", 2, 1.0, 5.0), ("B", 3, 1.0, 5.0), ("B", 5, 1.0, 5.0)])
    now = dt.datetime(2026, 11, 5, 12, tzinfo=dt.timezone.utc)        # day offset 4 in progress
    out = dashboard.week_over_week_precip(con, now_utc=now, days=2)
    assert [(r["city"], r["latest_mm"], r["previous_mm"], r["change_mm"], r["min_hours"]) for r in out] == [
        ("A", 12.0, 3.0, 9.0, 1)]
    con.close()


def test_longest_freezing_spell_breaks_on_gaps_and_skips_today():
    con = warehouse.connect(":memory:")
    def r(day, hour, t):
        return {"city": "A", "hour": T0 + dt.timedelta(days=day, hours=hour), "ingested_at": T0,
                "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 1.0}
    warehouse.refresh(con, [r(0, 0, -1.0), r(0, 1, 0.0), r(0, 2, 1.0), r(0, 3, -1.0), r(0, 5, -1.0),
                            r(2, 0, -5.0), r(2, 1, -5.0), r(2, 2, -5.0)])
    now = dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc)       # day offset 2 in progress
    out = dashboard.longest_freezing_spells(con, now_utc=now)
    assert out == [{"city": "A", "hours": 2, "start": T0, "end": T0 + dt.timedelta(hours=1)}]
    con.close()


def test_dashboard_lists_largest_temperature_changes_for_ended_days():
    con = warehouse.connect(":memory:")
    warehouse.refresh(con, [{"city": "A", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
                             "precipitation": 0.0, "wind_speed_10m": 1.0} for d, t in [(0, 10.0), (1, 2.0), (2, 40.0)]])
    md = dashboard.render_markdown(con, generated_at=dt.datetime(2026, 11, 3, 12, tzinfo=dt.timezone.utc))
    section = md.split("## Largest day-to-day temperature changes")[1].split("## ")[0]
    assert "| A | 2026-11-02 | -8.0 |" in section and "2026-11-03" not in section      # day in progress skipped
    con.close()


def test_main_table_labels_in_progress_days_as_including_forecast_hours():
    import datetime as dt
    from weatherwh import dashboard, warehouse
    from weatherwh.extremes import city_today

    now = dt.datetime(2026, 12, 25, 15, 0, tzinfo=dt.timezone.utc)
    today = city_today("Newark", now)
    con = warehouse.connect(":memory:")
    load(con, [("Newark", (d - T0.date()).days, 0.0, 5.0)
               for d in (today - dt.timedelta(days=1), today)])
    md = dashboard.render_markdown(con, now)
    table = [l for l in md.splitlines() if l.startswith("| Newark |")][:2]
    assert table[0].endswith("| in progress (includes forecast hours) |")
    assert table[1].endswith("| ended |")
    assert "hourly_values" in md and "| hours_observed |" not in md


def test_freeze_thaw_days_counts_only_ended_days_that_cross_the_threshold():
    from weatherwh import dashboard

    now = dt.datetime(2026, 12, 25, 15, 0, tzinfo=dt.timezone.utc)
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 12, 20, 0, 0)
    # (day offset, temperatures): crosses, stays below, high exactly 0, low exactly 0, today (in progress)
    spec = [(0, (-2.0, 3.0)), (1, (-5.0, -1.0)), (2, (-3.0, 0.0)), (3, (0.0, 4.0)), (5, (-4.0, 4.0))]
    warehouse.refresh(con, [{"city": "Newark", "hour": start + dt.timedelta(days=d, hours=h), "ingested_at": start,
                             "temperature_2m": t, "precipitation": 0.0, "wind_speed_10m": 1.0}
                            for d, temps in spec for h, t in enumerate(temps)])
    (row,) = extremes.freeze_thaw_days(con, now_utc=now)
    assert (row["freeze_thaw_days"], row["days"], row["skipped"]) == (2, 4, 0)
    assert row["latest"] == dt.date(2026, 12, 23)
    assert "| Newark | 2 | 4 | 0 | 2026-12-23 |" in dashboard.render_markdown(con, now)
    con.close()


def test_freeze_thaw_wet_days_need_at_least_one_mm():
    now = dt.datetime(2026, 12, 25, 15, 0, tzinfo=dt.timezone.utc)
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 12, 20, 0, 0)
    # per day: hourly precipitation for the two hours; totals 1.0, 0.8, and 5.0 on a day that never freezes
    spec = [(0, (-2.0, 3.0), 0.5), (1, (-2.0, 3.0), 0.4), (2, (2.0, 5.0), 2.5)]
    warehouse.refresh(con, [{"city": "Newark", "hour": start + dt.timedelta(days=d, hours=h), "ingested_at": start,
                             "temperature_2m": t, "precipitation": p, "wind_speed_10m": 1.0}
                            for d, temps, p in spec for h, t in enumerate(temps)])
    (row,) = extremes.freeze_thaw_days(con, now_utc=now)
    assert (row["freeze_thaw_days"], row["wet_days"]) == (2, 1)
    con.close()


def test_week_over_week_heating_degree_days_sum_each_window():
    from weatherwh import dashboard

    now = dt.datetime(2026, 12, 25, 15, 0, tzinfo=dt.timezone.utc)
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 12, 11, 0, 0)
    # first 7 days average 16 C (2 per day), last 7 average 8 C (10 per day)
    warehouse.refresh(con, [{"city": "Newark", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": 16.0 if d < 7 else 8.0, "precipitation": 0.0, "wind_speed_10m": 1.0}
                            for d in range(14)])
    (row,) = dashboard.week_over_week_temp(con, now_utc=now)
    assert (row["previous_hdd"], row["current_hdd"]) == (14.0, 70.0)
    assert "| Newark | 70.0 | 14.0 | +56.0 | 1 |" in dashboard.render_markdown(con, now)
    con.close()


def test_dashboard_uses_one_clock_so_a_past_snapshot_renders_the_same_later():
    from weatherwh import dashboard

    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 11, 1, 0, 0)
    warehouse.refresh(con, [{"city": "Newark", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": float(d), "precipitation": 12.0, "wind_speed_10m": 5.0}
                            for d in range(20)])
    now = dt.datetime(2026, 11, 15, 15, 0, tzinfo=dt.timezone.utc)   # days from Nov 15 are not ended at this clock
    md = dashboard.render_markdown(con, now)
    records = md.split("## Warmest and coldest completed days")[1].split("##")[0]
    assert "2026-11-14" in records and "2026-11-20" not in records
    degree = md.split("## Degree days (base 18 C)")[1].split("##")[0]
    assert "| Newark | 14 |" in degree
    severe = md.split("## Severe-weather days")[1]
    assert "| Newark | 2026-11-20 |" in severe and "in progress" in severe
    con.close()


def test_rain_trigger_counts_are_inclusive_and_skip_the_day_in_progress():
    con = warehouse.connect(":memory:")
    load(con, [("Newark", 0, 10.0, 5.0), ("Newark", 1, 25.0, 5.0), ("Newark", 2, 9.9, 5.0),
               ("Newark", 3, 80.0, 5.0)])
    now = dt.datetime(2026, 11, 4, 15, tzinfo=dt.timezone.utc)     # Nov 4 still in progress in Newark
    out = extremes.rain_trigger_counts(con, now_utc=now)
    assert out == [{"city": "Newark", "days": 3, "wettest_mm": 25.0, "at_or_above": {10.0: 2, 25.0: 1, 50.0: 0}}]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| City | Completed days | 10 mm+ | 25 mm+ | 50 mm+ | Wettest day (mm) |" in md
    assert "| Newark | 3 | 2 | 1 | 0 | 25.0 |" in md and "not contract terms" in md
    assert extremes.rain_trigger_counts(con, (100.0,), now)[0]["at_or_above"] == {100.0: 0}
    con.close()


def test_trigger_disagreement_counts_one_sided_days_on_shared_completed_days():
    con = warehouse.connect(":memory:")
    load(con, [("Newark", 0, 30.0, 5.0), ("New York", 0, 26.0, 5.0),
               ("Newark", 1, 25.0, 5.0), ("New York", 1, 24.9, 5.0),
               ("Newark", 2, 3.0, 5.0), ("New York", 2, 12.0, 5.0),
               ("Newark", 3, 90.0, 5.0),                                  # no New York total: not compared
               ("Newark", 5, 90.0, 5.0), ("New York", 5, 1.0, 5.0)])      # still in progress
    now = dt.datetime(2026, 11, 6, 15, tzinfo=dt.timezone.utc)
    out = extremes.trigger_disagreement(con, now_utc=now)
    assert out["days"] == 3
    assert [(r["level_mm"], r["both"], r["only_a"], r["only_b"]) for r in out["levels"]] == [
        (10.0, 2, 0, 1), (25.0, 1, 1, 0), (50.0, 0, 0, 0)]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| 25 mm+ | 1 | 1 | 0 |" in md and "basis risk" in md
    assert extremes.trigger_disagreement(con, "Newark", "Chicago", now_utc=now) is None
    con.close()


def test_rain_then_freeze_needs_consecutive_completed_days():
    con = warehouse.connect(":memory:")
    rows = []
    for offset, temp, rain in [(0, 5.0, 2.0), (1, -1.0, 0.0), (2, 4.0, 3.0), (3, 0.5, 0.5), (4, -2.0, 0.0),
                               (5, 3.0, 9.0), (7, -5.0, 9.0), (8, -5.0, 0.0)]:
        rows.append({"city": "Newark", "hour": T0 + dt.timedelta(days=offset), "ingested_at": T0,
                     "temperature_2m": temp, "precipitation": rain, "wind_speed_10m": 1.0})
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 9, 15, tzinfo=dt.timezone.utc)        # Nov 9 (offset 8) still in progress
    out = extremes.rain_then_freeze(con, now_utc=now)
    # pairs 0-1, 1-2, 2-3, 3-4, 4-5: day 5 has no next day (gap), day 7's next is in progress
    assert out == [{"city": "Newark", "pairs": 5, "wet_first_days": 2, "then_freeze": 1, "latest": dt.date(2026, 11, 2)}]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| Newark | 5 | 2 | 1 | 2026-11-02 |" in md and "does not observe ice" in md
    con.close()


def test_rain_near_misses_splits_days_just_under_and_just_over_a_level():
    con = warehouse.connect(":memory:")
    rows = [{"city": "Newark", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": 5.0,
             "precipitation": mm, "wind_speed_10m": 1.0}
            for d, mm in enumerate([7.9, 8.0, 9.9, 10.0, 11.9, 12.0, 9.0])]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 7, 15, tzinfo=dt.timezone.utc)        # the last day is still in progress
    assert extremes.rain_near_misses(con, (10.0,), now_utc=now) == [
        {"city": "Newark", "level_mm": 10.0, "just_under": 2, "just_over": 2}]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| Newark | 10 mm | 2 | 2 |" in md and "illustrative" in md
    with _pytest.raises(ValueError):
        extremes.rain_near_misses(con, within_mm=0, now_utc=now)
    con.close()


def test_hdd_index_windows_use_only_consecutive_completed_days():
    con = warehouse.connect(":memory:")
    rows = [{"city": "Newark", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 1.0}
            for d, t in [(0, 8.0), (1, 10.0), (2, 20.0), (3, 13.0), (5, 0.0), (6, 17.0), (7, -10.0)]]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 8, 15, tzinfo=dt.timezone.utc)        # offset 7 still in progress
    (row,) = extremes.hdd_index_windows(con, days=2, now_utc=now)
    # windows: 10+8, 8+0, 0+5, then a gap, then 18+1
    assert (row["windows"], row["lowest"], row["median"], row["highest"], row["latest"]) == (4, 5.0, 13.0, 19.0, 19.0)
    assert extremes.hdd_index_windows(con, days=14, now_utc=now) == []
    with _pytest.raises(ValueError):
        extremes.hdd_index_windows(con, days=0, now_utc=now)
    con.close()


def test_hdd_index_spread_compares_the_same_consecutive_days_in_both_cities():
    con = warehouse.connect(":memory:")
    temps = {"Newark": [8.0, 10.0, 12.0, 5.0, 4.0], "New York": [9.0, 12.0, 11.0, None, 6.0]}
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 1.0}
            for c, values in temps.items() for d, t in enumerate(values) if t is not None]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 20, 15, tzinfo=dt.timezone.utc)
    out = extremes.hdd_index_spread(con, days=2, now_utc=now)
    # shared days 0,1,2,4: windows (0,1) = 1+2, (1,2) = 2-1; (2,4) spans a gap
    assert (out["windows"], out["mean"], out["lowest"], out["highest"], out["latest"]) == (2, 2.0, 1.0, 3.0, 1.0)
    assert out["latest_end"] == dt.date(2026, 11, 3)
    assert extremes.hdd_index_spread(con, days=4, now_utc=now) is None
    with _pytest.raises(ValueError):
        extremes.hdd_index_spread(con, days=0, now_utc=now)
    con.close()


def test_wind_trigger_counts_are_inclusive_and_skip_the_day_in_progress():
    con = warehouse.connect(":memory:")
    rows = [{"city": "Newark", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": 5.0,
             "precipitation": 0.0, "wind_speed_10m": w} for d, w in enumerate([24.9, 25.0, 45.0, 90.0])]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 15, tzinfo=dt.timezone.utc)        # the fourth day is still in progress
    assert extremes.wind_trigger_counts(con, now_utc=now) == [
        {"city": "Newark", "days": 3, "highest_kmh": 45.0, "at_or_above": {25.0: 2, 35.0: 1, 45.0: 1}}]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| Newark | 3 | 2 | 1 | 1 | 45.0 |" in md and "not measured gusts" in md
    con.close()


def test_hdd_index_series_matches_windows_and_chart_writes(tmp_path):
    con = warehouse.connect(":memory:")
    now = dt.datetime(2026, 11, 20, 15, tzinfo=dt.timezone.utc)
    rows = [{"city": "Newark", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": 18.0 - d,
             "precipitation": 0.0, "wind_speed_10m": 1.0} for d in range(5)]
    warehouse.refresh(con, rows)
    series = extremes.hdd_index_series(con, days=2, now_utc=now)
    assert [v for _d, v in series["Newark"]] == [1.0, 3.0, 5.0, 7.0]
    (row,) = extremes.hdd_index_windows(con, days=2, now_utc=now)
    assert (row["windows"], row["lowest"], row["highest"], row["latest"]) == (4, 1.0, 7.0, 7.0)
    assert not dashboard.plot_hdd_index(con, tmp_path / "none.png", days=14, now_utc=now)     # no full window
    assert dashboard.plot_hdd_index(con, tmp_path / "hdd.png", days=2, now_utc=now)
    assert (tmp_path / "hdd.png").stat().st_size > 1000
    con.close()


def test_wind_trigger_disagreement_counts_one_sided_days():
    con = warehouse.connect(":memory:")
    winds = {"Newark": [30.0, 40.0, 10.0], "New York": [30.0, 20.0, 36.0]}
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": 5.0,
             "precipitation": 0.0, "wind_speed_10m": w} for c, values in winds.items() for d, w in enumerate(values)]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 20, 15, tzinfo=dt.timezone.utc)
    out = extremes.wind_trigger_disagreement(con, now_utc=now)
    assert out["days"] == 3
    assert [(r["level_kmh"], r["both"], r["only_a"], r["only_b"]) for r in out["levels"]] == [
        (25.0, 1, 1, 1), (35.0, 0, 1, 1), (45.0, 0, 0, 0)]
    assert "Same wind level" in dashboard.render_markdown(con, generated_at=now)
    assert extremes.wind_trigger_disagreement(con, "Newark", "Chicago", now_utc=now) is None
    con.close()


def test_freeze_trigger_disagreement_is_inclusive_and_counts_one_sided_days():
    con = warehouse.connect(":memory:")
    lows = {"Newark": [0.0, -6.0, 2.0, -20.0], "New York": [0.5, -5.0, -0.1, -20.0]}
    rows = [{"city": c, "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 1.0} for c, values in lows.items() for d, t in enumerate(values)]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 15, tzinfo=dt.timezone.utc)        # the fourth day is still in progress
    out = extremes.freeze_trigger_disagreement(con, now_utc=now)
    assert out["days"] == 3
    assert [(r["level_c"], r["both"], r["only_a"], r["only_b"]) for r in out["levels"]] == [
        (0.0, 1, 1, 1), (-5.0, 1, 0, 0), (-10.0, 0, 0, 0)]
    assert "Same cold level" in dashboard.render_markdown(con, generated_at=now)
    assert extremes.freeze_trigger_disagreement(con, "Newark", "Chicago", now_utc=now) is None
    con.close()


def test_dashboard_month_summary_shows_two_months_and_marks_partial_across_new_year():
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 11, 1, 12)
    rows = [{"city": "Newark", "hour": start + dt.timedelta(days=d), "ingested_at": start, "temperature_2m": 2.0,
             "precipitation": 1.0, "wind_speed_10m": 5.0} for d in range(63)]     # Nov 1 to Jan 2
    warehouse.refresh(con, rows)
    md = dashboard.render_markdown(con, generated_at=dt.datetime(2027, 1, 3, 15, tzinfo=dt.timezone.utc))
    section = md.split("## Month summary, latest two months")[1].split("\n## ")[0]
    assert "| Newark | 2026-12 | 31/31 | 2 | 31 | 5 | 496 |" in section      # 31 days x (18 - 2)
    assert "| Newark | 2027-01 (partial) | 2/31 | 2 | 2 | 5 | 32 |" in section
    assert "2026-11" not in section
    con.close()


def test_freeze_trigger_counts_are_inclusive_and_skip_the_day_in_progress():
    con = warehouse.connect(":memory:")
    rows = [{"city": "Newark", "hour": T0 + dt.timedelta(days=d), "ingested_at": T0, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 1.0} for d, t in enumerate([0.1, 0.0, -5.0, -30.0])]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 11, 4, 15, tzinfo=dt.timezone.utc)        # the fourth day is still in progress
    assert extremes.freeze_trigger_counts(con, now_utc=now) == [
        {"city": "Newark", "days": 3, "lowest_c": -5.0, "at_or_below": {0.0: 2, -5.0: 1, -10.0: 0}}]
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| Newark | 3 | 2 | 1 | 0 | -5.0 |" in md
    con.close()
