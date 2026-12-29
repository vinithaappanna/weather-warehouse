import datetime as dt

import pytest

from weatherwh import quality, warehouse

INGESTED = dt.datetime(2026, 11, 15, 12, 0)


def make_rows(city="Newark", day=dt.datetime(2026, 11, 14), hours=3, temp=8.0):
    return [
        {
            "city": city,
            "hour": day + dt.timedelta(hours=h),
            "ingested_at": INGESTED,
            "temperature_2m": temp + h,
            "precipitation": 0.1 * h,
            "wind_speed_10m": 10.0 + h,
        }
        for h in range(hours)
    ]


@pytest.fixture
def con():
    con = warehouse.connect(":memory:")
    yield con
    con.close()


def test_load_raw_is_idempotent(con):
    rows = make_rows()
    assert warehouse.load_raw(con, rows) == 3
    assert warehouse.load_raw(con, rows) == 0  # same city/hour pairs skipped
    assert warehouse.load_raw(con, []) == 0


def test_refresh_builds_daily_mart(con):
    rows = make_rows(hours=3) + make_rows(city="Chicago", temp=2.0)
    warehouse.refresh(con, rows)
    marts = con.execute(
        "SELECT city, hours_observed, avg_temp_c, total_precip_mm "
        "FROM mart_daily_city ORDER BY city"
    ).fetchall()
    assert len(marts) == 2
    chicago = [r for r in marts if r[0] == "Chicago"][0]
    assert chicago[1] == 3
    assert chicago[2] == 3.0  # avg of 2.0, 3.0, 4.0
    assert chicago[3] == 0.3  # 0.0 + 0.1 + 0.2


def test_staging_casts_and_renames(con):
    warehouse.refresh(con, make_rows(hours=1))
    row = con.execute(
        "SELECT temperature_c, precipitation_mm, wind_kmh FROM stg_hourly"
    ).fetchone()
    assert row == (8.0, 0.0, 10.0)


def test_quality_passes_on_clean_data(con):
    warehouse.refresh(con, make_rows(hours=24))
    issues = quality.run_all(con)
    assert issues == []


def test_quality_flags_implausible_temperature(con):
    rows = make_rows(hours=1, temp=500.0)
    warehouse.refresh(con, rows)
    issues = quality.check_temperature_sane(con)
    assert issues and "implausible" in issues[0]


def test_quality_flags_null_temperature(con):
    rows = make_rows(hours=1)
    rows[0]["temperature_2m"] = None
    warehouse.refresh(con, rows)
    assert quality.check_no_null_temperatures(con)


def test_quality_flags_far_future_hours(con):
    rows = make_rows(day=dt.datetime.now() + dt.timedelta(days=10), hours=2)
    warehouse.refresh(con, rows)
    assert quality.check_no_far_future_hours(con)


def test_quality_flags_sparse_days(con):
    warehouse.refresh(con, make_rows(hours=2))
    assert quality.check_full_days(con, expected_hours=20)


def test_export_mart_csv_roundtrip(tmp_path):
    con = warehouse.connect()
    rows = make_rows(hours=4) + make_rows(city="Chicago", hours=2)
    warehouse.refresh(con, rows)
    out = tmp_path / "mart.csv"
    n = warehouse.export_mart_csv(con, out)
    assert n == 2  # two city-days
    import csv as csv_mod
    with open(out, newline="", encoding="utf-8") as fh:
        read = list(csv_mod.DictReader(fh))
    assert {r["city"] for r in read} == {"Newark", "Chicago"}
    assert read[0]["day"] == "2026-11-14"
    con.close()


def test_merge_mart_csv_restores_history(tmp_path):
    import datetime as dt2
    # Day 1: warehouse has old data, snapshot it.
    old = warehouse.connect()
    warehouse.refresh(old, make_rows(day=dt2.datetime(2026, 11, 1), hours=4, temp=5.0))
    snap = tmp_path / "mart.csv"
    warehouse.export_mart_csv(old, snap)
    old.close()

    # Day 2: fresh warehouse (new checkout) only has recent data.
    new = warehouse.connect()
    warehouse.refresh(new, make_rows(day=dt2.datetime(2026, 11, 14), hours=3, temp=9.0))
    merged = warehouse.merge_mart_csv(new, snap)
    assert merged == 1  # the 2026-11-01 Newark city-day came back
    days = [r[0] for r in new.execute(
        "SELECT DISTINCT day FROM mart_daily_city ORDER BY day").fetchall()]
    assert days == [dt2.date(2026, 11, 1), dt2.date(2026, 11, 14)]
    new.close()


def test_merge_mart_csv_fresh_rows_win(tmp_path):
    import datetime as dt2
    old = warehouse.connect()
    warehouse.refresh(old, make_rows(hours=4, temp=5.0))  # 2026-11-14, avg 7.5
    snap = tmp_path / "mart.csv"
    warehouse.export_mart_csv(old, snap)
    old.close()

    new = warehouse.connect()
    warehouse.refresh(new, make_rows(hours=4, temp=20.0))  # same day, newer avg
    merged = warehouse.merge_mart_csv(new, snap)
    assert merged == 0  # nothing new to restore
    avg = new.execute("SELECT avg_temp_c FROM mart_daily_city").fetchone()[0]
    assert avg == 21.5  # fresh rebuild wins over the stale snapshot
    new.close()


def test_merge_mart_csv_missing_file(tmp_path):
    con = warehouse.connect()
    warehouse.refresh(con, make_rows())
    assert warehouse.merge_mart_csv(con, tmp_path / "nope.csv") == 0
    con.close()


def test_exposure_mart_counts_hours_and_degree_hours(con):
    day = dt.datetime(2026, 7, 1)
    temps = [28.0, 30.0, 33.0, -2.0, 0.0, 10.0]
    rows = [{"city": "Chicago", "hour": day + dt.timedelta(hours=h),
             "ingested_at": INGESTED, "temperature_2m": t,
             "precipitation": 0.0, "wind_speed_10m": 5.0}
            for h, t in enumerate(temps)]
    warehouse.refresh(con, rows)
    city, d, heat_h, cold_h, heat_dh, cold_dh = con.execute(
        "SELECT * FROM mart_exposure_city").fetchall()[0]
    assert (city, heat_h, cold_h) == ("Chicago", 2, 2)  # 30 and 33; -2 and 0
    assert heat_dh == 3.0  # (30-30) + (33-30)
    assert cold_dh == 2.0  # (0-(-2)) + (0-0)


def test_exposure_mart_is_per_city_day_and_zero_filled(con):
    rows = make_rows(city="Newark", temp=10.0) + make_rows(city="Chicago", temp=12.0)
    warehouse.refresh(con, rows)
    out = con.execute("SELECT city, heat_hours, cold_hours, heat_degree_hours "
                      "FROM mart_exposure_city ORDER BY city").fetchall()
    assert out == [("Chicago", 0, 0, 0.0), ("Newark", 0, 0, 0.0)]


def test_dashboard_includes_exposure_section(con):
    from weatherwh import dashboard
    warehouse.refresh(con, make_rows(temp=31.0))
    assert "Heat / cold exposure" in dashboard.render_markdown(con)


def test_missing_city_flagged(con):
    warehouse.refresh(con, make_rows(city="Newark"))
    issues = quality.check_all_cities_present(con, expected=["Newark", "Chicago"])
    assert issues == ["no data for city Chicago"]
    assert quality.check_all_cities_present(con, expected=["Newark"]) == []


def test_stale_ingest_flagged_and_fresh_passes(con):
    warehouse.refresh(con, make_rows())  # ingested_at = INGESTED (Nov 15 12:00)
    fresh_now = INGESTED + dt.timedelta(hours=2)
    stale_now = INGESTED + dt.timedelta(hours=30)
    assert quality.check_fresh_ingest(con, now=fresh_now) == []
    issues = quality.check_fresh_ingest(con, now=stale_now)
    assert len(issues) == 1 and "30.0h old" in issues[0]


def test_fresh_ingest_on_empty_warehouse(con):
    warehouse.ensure_raw_table(con)
    assert quality.check_fresh_ingest(con) == ["no ingest timestamps recorded"]


def test_precip_wind_sanity_check_flags_bad_values_and_ignores_nulls_and_boundaries():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    base = dt.datetime(2026, 11, 1, 0)
    def row(i, p, w):
        h = base + dt.timedelta(hours=i)
        return dict(city="A", hour=h, ingested_at=h, temperature_2m=8.0, precipitation=p, wind_speed_10m=w)
    rows = [row(0, 150.0, 250.0),      # exactly at the limits: allowed
            row(1, 0.0, 5.0),
            row(2, -1.0, 5.0),         # negative rain
            row(3, 0.0, 400.0),        # impossible wind
            row(4, None, None)]        # missing values: not flagged
    warehouse.refresh(con, rows)
    issues = quality.check_precip_wind_sane(con)
    assert len(issues) == 2
    assert "-1.0" in issues[0] and "400.0" in issues[1]
    assert any("implausible precipitation" in i for i in quality.run_all(con))   # wired into run_all
    con.close()


def test_temperature_jump_check_flags_spikes_not_gaps_or_nulls():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    base = dt.datetime(2026, 11, 1, 0)
    def row(h, t, city="A"):
        hr = base + dt.timedelta(hours=h)
        return dict(city=city, hour=hr, ingested_at=hr, temperature_2m=t, precipitation=0.0, wind_speed_10m=5.0)
    rows = [row(0, 10.0), row(1, 25.0),      # +15.0 exactly: allowed
            row(2, 41.0),                    # +16.0: flagged
            row(5, -10.0),                   # 3-hour gap: not a jump
            row(6, None), row(7, 30.0),      # NULL neighbour: skipped
            row(0, 0.0, "B"), row(1, 3.0, "B")]
    warehouse.refresh(con, rows)
    issues = quality.check_temperature_jumps(con)
    assert len(issues) == 1 and "25.0C to 41.0C" in issues[0] and "A" in issues[0]
    assert any("jumped" in i for i in quality.run_all(con))
    con.close()


def test_stuck_temperature_check_flags_long_runs_only():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    base = dt.datetime(2026, 11, 1, 0)
    def row(h, t, city="A"):
        hr = base + dt.timedelta(hours=h)
        return dict(city=city, hour=hr, ingested_at=hr, temperature_2m=t, precipitation=0.0, wind_speed_10m=5.0)
    rows = [row(h, 7.5) for h in range(12)]                    # exactly 12 equal hours: flagged
    rows += [row(h, 3.0, "B") for h in range(11)]              # 11: allowed
    rows += [row(h, 4.0, "C") for h in range(6)] + [row(h, 4.0, "C") for h in range(8, 20)]   # gap splits it into 6 and 12
    rows += [row(h, 9.0, "D") for h in range(5)] + [row(5, None, "D")] + [row(h, 9.0, "D") for h in range(6, 12)]  # NULL ends the run
    warehouse.refresh(con, rows)
    issues = quality.check_stuck_temperatures(con)
    cities = sorted(i.split(" in ")[1].split(" ")[0] for i in issues)
    assert cities == ["A", "C"] and "12 hours" in issues[0]
    assert len(quality.check_stuck_temperatures(con, min_run_hours=5)) == 6      # A, B, C twice, D twice
    con.close()


def test_unique_grain_check_catches_conflicting_duplicate_hours_but_not_clean_loads():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    hr = dt.datetime(2026, 11, 1, 3)
    good = dict(city="A", hour=hr, ingested_at=hr, temperature_2m=5.0, precipitation=0.0, wind_speed_10m=3.0)
    warehouse.refresh(con, [good])
    warehouse.refresh(con, [dict(good, temperature_2m=6.0)])      # load_raw updates in place
    assert quality.check_unique_grain(con) == []
    # bypass the loader: a second row for the same city-hour with different values survives SELECT DISTINCT
    cols = [r[0] for r in con.execute(f"DESCRIBE {warehouse.RAW_TABLE}").fetchall()]
    vals = {"city": "A", "hour": hr, "ingested_at": hr, "temperature_2m": 9.0, "precipitation": 0.0, "wind_speed_10m": 3.0}
    con.execute(f"INSERT INTO {warehouse.RAW_TABLE} VALUES ({', '.join('?' for _ in cols)})", [vals[c] for c in cols])
    warehouse.build_staging(con)
    out = quality.check_unique_grain(con)
    assert out == ["1 city-hours have more than one staged row (conflicting values for the same hour)"]
    assert any("more than one staged row" in i for i in quality.run_all(con))
    con.close()


def test_hour_gap_check_reports_largest_hole_per_city_and_respects_threshold():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    base = dt.datetime(2026, 11, 1, 0)
    def row(city, h):
        hr = base + dt.timedelta(hours=h)
        return dict(city=city, hour=hr, ingested_at=hr, temperature_2m=5.0 + h * 0.1, precipitation=0.0, wind_speed_10m=3.0)
    rows = [row("A", h) for h in list(range(0, 6)) + list(range(11, 16))]     # hours 6-10 missing: 5-hour hole
    rows += [row("B", h) for h in list(range(0, 4)) + list(range(6, 10))]      # hours 4-5 missing: 2-hour hole
    rows += [row("C", h) for h in range(10)]                                   # no hole
    warehouse.refresh(con, rows)
    out = quality.check_hour_gaps(con)
    assert len(out) == 1 and out[0].startswith("A has a 5-hour hole ending at 2026-11-01 11:00")
    assert len(quality.check_hour_gaps(con, max_gap_hours=1)) == 2            # A and B
    assert any("A has a 5-hour hole" in i for i in quality.run_all(con))
    con.close()


def test_city_sync_check_flags_a_lagging_city_only():
    import datetime as dt
    from weatherwh import quality
    con = warehouse.connect(":memory:")
    base = dt.datetime(2026, 11, 1, 0)
    def row(city, h):
        hr = base + dt.timedelta(hours=h)
        return dict(city=city, hour=hr, ingested_at=hr, temperature_2m=5.0 + h * 0.1, precipitation=0.0, wind_speed_10m=3.0)
    rows = [row("A", h) for h in range(30)] + [row("B", h) for h in range(24)] + [row("C", h) for h in range(23, 30)]
    warehouse.refresh(con, rows)
    # newest: A and C at hour 29, B at hour 23 -> B is 6h behind (not over the default 6), C fine
    assert quality.check_city_sync(con) == []
    out = quality.check_city_sync(con, max_lag_hours=5)
    assert len(out) == 1 and out[0].startswith("B is 6h behind the freshest city")
    one = warehouse.connect(":memory:")
    warehouse.refresh(one, [row("A", 0)])
    assert quality.check_city_sync(one) == []              # a single city has nothing to compare with
    con.close()
    one.close()


def test_mart_consistency_flags_corrupted_aggregates_and_is_wired_into_run_all(con):
    warehouse.refresh(con, make_rows(hours=24))
    assert quality.check_mart_consistency(con) == []
    con.execute("UPDATE mart_daily_city SET avg_temp_c = max_temp_c + 5")
    out = quality.check_mart_consistency(con)
    assert len(out) == 1 and "outside min" in out[0]
    assert any("outside min" in i for i in quality.run_all(con))
    warehouse.refresh(con, make_rows(hours=24))
    con.execute("UPDATE mart_daily_city SET total_precip_mm = -1, hours_observed = 30")
    out = quality.check_mart_consistency(con)
    assert any("negative rain" in i for i in out) and any("not in 1..24" in i for i in out)


def test_snapshot_export_does_not_replace_prior_csv_on_partial_write(tmp_path, monkeypatch):
    import csv
    from unittest.mock import Mock

    out = tmp_path / 'mart.csv'
    out.write_bytes(b'old,snapshot\n')
    con = warehouse.connect()
    warehouse.refresh(con, make_rows())
    write = Mock()
    write.writerows.side_effect = OSError('write failed')
    def writer(fh):
        write.writerow.side_effect = lambda cols: fh.write(','.join(cols) + '\n')
        return write

    monkeypatch.setattr(csv, 'writer', writer)
    try:
        with pytest.raises(OSError, match='write failed'):
            warehouse.export_mart_csv(con, out)
    finally:
        con.close()
    write.writerow.assert_called_once()  # failure came after starting the CSV
    assert out.read_bytes() == b'old,snapshot\n' and list(tmp_path.iterdir()) == [out]


@pytest.mark.parametrize('malformed', ['duplicate', 'missing city', 'missing day'])
def test_merge_snapshot_rejects_invalid_keys_before_restoring_rows(tmp_path, malformed):
    snap = tmp_path / 'mart.csv'
    with warehouse.connect() as old:
        warehouse.refresh(old, make_rows(day=dt.datetime(2026, 11, 1)))
        warehouse.export_mart_csv(old, snap)
    header, row = snap.read_text().splitlines()
    fields = row.split(',')
    if malformed == 'duplicate':
        bad = row
    else:
        fields[1 if malformed == 'missing city' else 0] = ''
        bad = ','.join(fields)
    snap.write_text(f'{header}\n{row}\n{bad}\n')
    with warehouse.connect() as con:
        warehouse.refresh(con, make_rows())
        before = con.execute('SELECT * FROM mart_daily_city').fetchall()
        with pytest.raises(ValueError, match='missing or duplicate city-day'):
            warehouse.merge_mart_csv(con, snap)
        assert con.execute('SELECT * FROM mart_daily_city').fetchall() == before


def test_daily_mart_rejects_nonfinite_values_negative_wind_and_missing_hour_count(con):
    warehouse.refresh(con, make_rows(hours=24))
    con.execute("UPDATE mart_daily_city SET avg_temp_c = 'NaN'::DOUBLE, total_precip_mm = 'Infinity'::DOUBLE, "
                "max_wind_kmh = -1, hours_observed = NULL")
    issues = quality.check_mart_consistency(con)
    assert len(issues) == 4
    for message in ('avg temp is non-finite', 'rain total is non-finite', 'negative peak wind', 'hours_observed None'):
        assert any(message in issue for issue in issues)


@pytest.mark.parametrize('hours', ['12.6', '', '25', '0'])
def test_historical_snapshot_rejects_invalid_hour_counts_before_casting(tmp_path, con, hours):
    warehouse.refresh(con, make_rows(hours=24))
    path = tmp_path / 'mart.csv'
    warehouse.export_mart_csv(con, path)
    header, row = path.read_text().splitlines()
    path.write_text(f"{header}\n{row.rsplit(',', 1)[0]},{hours}\n")
    with pytest.raises(ValueError, match='invalid hourly count'):
        warehouse.merge_mart_csv(con, path)
    assert con.execute('SELECT hours_observed FROM mart_daily_city').fetchall() == [(24,)]


@pytest.mark.parametrize('city, day', [('Newark', '2026-11-1'), ('Newark', '2026-11-31'), (' Newark', '2026-11-01')])
def test_restore_rejects_noncanonical_city_day_keys(tmp_path, con, city, day):
    warehouse.refresh(con, make_rows(hours=24))
    snap = tmp_path / 'mart.csv'
    warehouse.export_mart_csv(con, snap)
    header, row = snap.read_text().splitlines()
    fields = row.split(',')
    fields[:2] = [city, day]
    snap.write_text(header + '\n' + ','.join(fields) + '\n')
    with pytest.raises(ValueError, match='noncanonical city-day'):
        warehouse.merge_mart_csv(con, snap)
    assert con.execute('SELECT city, day FROM mart_daily_city').fetchall() == [('Newark', dt.date(2026, 11, 14))]


def test_dashboard_exposure_skips_the_in_progress_day(con):
    from weatherwh import dashboard

    rows = [{"city": "Newark", "hour": dt.datetime(2026, 7, day, 12), "ingested_at": INGESTED,
             "temperature_2m": 35.0, "precipitation": 0.0, "wind_speed_10m": 1.0} for day in (1, 2)]
    warehouse.refresh(con, rows)
    now = dt.datetime(2026, 7, 2, 16, 0, tzinfo=dt.timezone.utc)
    md = dashboard.render_markdown(con, generated_at=now)
    assert "| Newark | 1 | 2026-07-01 | 2026-07-01 | 1 | 0 | 5.0 | 0.0 |" in md


def test_mart_matches_staging_flags_a_stale_or_missing_day():
    import datetime as dt

    from weatherwh import quality, warehouse

    con = warehouse.connect(":memory:")
    t = dt.datetime(2026, 11, 1)
    warehouse.refresh(con, [{"city": "Newark", "hour": t + dt.timedelta(hours=h), "ingested_at": t,
                             "temperature_2m": 10.0 + h, "precipitation": 1.25, "wind_speed_10m": 5.0}
                            for h in (0, 1, 25)])
    assert quality.check_mart_matches_staging(con) == []
    con.execute("UPDATE mart_daily_city SET total_precip_mm = 9.0 WHERE day = DATE '2026-11-01'")
    con.execute("DELETE FROM mart_daily_city WHERE day = DATE '2026-11-02'")
    assert quality.check_mart_matches_staging(con) == [
        "Newark 2026-11-01: mart rain total 9.0 does not match staged 2.5",
        "Newark 2026-11-02: in the staging rows only"]
    assert "Newark 2026-11-01: mart rain total 9.0 does not match staged 2.5" in quality.run_all(con)
    con.close()


def test_mart_matches_staging_ignores_restored_history_before_the_first_staged_day():
    import datetime as dt

    from weatherwh import quality, warehouse

    con = warehouse.connect(":memory:")
    t = dt.datetime(2026, 11, 5)
    warehouse.refresh(con, [{"city": "Newark", "hour": t, "ingested_at": t, "temperature_2m": 10.0,
                             "precipitation": 0.0, "wind_speed_10m": 5.0}])
    con.execute("INSERT INTO mart_daily_city SELECT * REPLACE (DATE '2026-11-01' AS day) FROM mart_daily_city")
    assert quality.check_mart_matches_staging(con) == []
    con.execute("INSERT INTO mart_daily_city SELECT * REPLACE (DATE '2026-11-06' AS day) FROM mart_daily_city "
                "WHERE day = DATE '2026-11-05'")
    assert quality.check_mart_matches_staging(con) == ["Newark 2026-11-06: in the mart only"]
    con.close()


def test_mart_day_gaps_reports_each_missing_run_of_days():
    import datetime as dt

    from weatherwh import quality, warehouse

    con = warehouse.connect(":memory:")
    t = dt.datetime(2026, 11, 1)
    warehouse.refresh(con, [{"city": c, "hour": t + dt.timedelta(days=d), "ingested_at": t, "temperature_2m": 10.0,
                             "precipitation": 0.0, "wind_speed_10m": 5.0}
                            for c, days in (("Newark", (0, 1, 3, 7)), ("Chicago", (0, 1, 2))) for d in days])
    assert quality.check_mart_day_gaps(con) == [
        "Newark mart is missing 1 day(s), 2026-11-03 to 2026-11-03",
        "Newark mart is missing 3 day(s), 2026-11-05 to 2026-11-07"]
    con.close()
