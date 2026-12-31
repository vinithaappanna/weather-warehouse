import datetime as dt

from weatherwh import cli, warehouse


def _con():
    con = warehouse.connect(":memory:")
    rows = []
    for city, day, p in [("Chicago", 1, 0.0), ("Chicago", 2, 12.0), ("Newark", 2, 1.0)]:
        h = dt.datetime(2026, 11, day, 12)
        rows.append(dict(city=city, hour=h, ingested_at=h, temperature_2m=8.0,
                         precipitation=p, wind_speed_10m=5.0))
    warehouse.refresh(con, rows)
    return con


def test_city_history_newest_first_case_insensitive():
    out = cli.city_history(_con(), "chicago", days=5)
    assert [str(r["day"]) for r in out] == ["2026-11-02", "2026-11-01"]
    assert out[0]["status"] == "complete"


def test_latest_by_city_one_row_each():
    out = cli.latest_by_city(_con())
    assert [(r["city"], str(r["day"])) for r in out] == [("Chicago", "2026-11-02"), ("Newark", "2026-11-02")]


def test_main_outputs_and_exit_codes(capsys):
    con = _con()
    assert cli.main(["city", "Chicago"], con=con) == 0
    assert "rain 12.0 mm" in capsys.readouterr().out
    assert cli.main(["city", "Nowhere"], con=con) == 1
    capsys.readouterr()
    assert cli.main(["severe"], con=con) == 0
    out = capsys.readouterr().out
    assert "heavy rain" in out and "not official weather alerts" in out


def test_dry_subcommand_prints_streaks_and_caveat(capsys):
    import datetime as dt
    from weatherwh import cli, warehouse
    con = warehouse.connect(":memory:")
    t0 = dt.datetime(2026, 1, 1)
    warehouse.refresh(con, [{"city": "New York", "hour": t0 + dt.timedelta(days=d), "ingested_at": t0,
                             "temperature_2m": 5.0, "precipitation": 0.0, "wind_speed_10m": 5.0} for d in range(3)])
    assert cli.main(["dry"], con=con) == 0
    out = capsys.readouterr().out
    assert "New York" in out and "3 days" in out and "1 mm/day" in out and "same illustrative cutoff" in out


def test_freeze_through_the_documented_script_entry_point(tmp_path):
    """Runs `python scripts/query.py freeze` as a subprocess against a temp database:
    real argv handling, nonempty output and exit status 0."""
    import subprocess, sys, datetime as dt
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    db = tmp_path / "w.duckdb"
    con = warehouse.connect(str(db))
    t0 = dt.datetime(2026, 1, 1)
    warehouse.refresh(con, [{"city": "Chicago", "hour": t0, "ingested_at": t0, "temperature_2m": -2.0,
                             "precipitation": 0.0, "wind_speed_10m": 5.0}])
    con.close()
    for cmd in (["scripts/query.py", "--db", str(db), "freeze"], ["-m", "weatherwh.cli", "--db", str(db), "freeze"]):
        r = subprocess.run([sys.executable, *cmd], cwd=root, capture_output=True, text=True,
                           env={"PYTHONPATH": str(root / "src"), "PATH": ""})
        assert r.returncode == 0, r.stderr
        assert "Chicago" in r.stdout and "1 of 1" in r.stdout and "frost definition" in r.stdout


def test_city_history_complete_only_filters_before_limiting_by_local_date():
    now = dt.datetime(2026, 11, 3, 3, tzinfo=dt.timezone.utc)  # still November 2 in Chicago
    with _con() as con:
        assert str(cli.city_history(con, "chicago", days=1, now_utc=now)[0]["day"]) == "2026-11-02"
        rows = cli.city_history(con, "chicago", days=1, complete_only=True, now_utc=now)
        assert [str(r["day"]) for r in rows] == ["2026-11-01"]


def test_city_history_through_is_inclusive_before_limit_and_validates_date(capsys):
    import pytest

    with _con() as con:
        assert cli.main(["city", "Chicago", "--days", "1", "--through", "2026-11-01"], con=con) == 0
        assert "2026-11-01" in capsys.readouterr().out
        with pytest.raises(SystemExit) as exc:
            cli.main(["city", "Chicago", "--through", "2026-11-31"], con=con)
        assert exc.value.code == 2


def test_latest_complete_only_uses_city_local_dates_and_omits_empty_cities():
    with _con() as con:
        now = dt.datetime(2026, 11, 3, 3, tzinfo=dt.timezone.utc)
        rows = cli.latest_by_city(con, complete_only=True, now_utc=now)
    assert [(r["city"], str(r["day"])) for r in rows] == [("Chicago", "2026-11-01")]


def test_city_history_since_and_through_include_boundaries(capsys):
    import pytest
    with _con() as con:
        assert cli.main(["city", "Chicago", "--since", "2026-11-02", "--through", "2026-11-02"], con=con) == 0
        out = capsys.readouterr().out
        assert "2026-11-02" in out and "2026-11-01" not in out
        with pytest.raises(SystemExit) as exc:
            cli.main(["city", "Chicago", "--since", "2026-11-03", "--through", "2026-11-02"], con=con)
        assert exc.value.code == 2


def test_city_output_distinguishes_missing_values_from_zero():
    row = {"city": "Chicago", "day": dt.date(2026, 12, 1), "avg_temp_c": None,
           "total_precip_mm": 0.0, "max_wind_kmh": None, "status": "complete"}
    assert "avg n/a  rain 0.0 mm  wind n/a" in cli._fmt([row])


def test_monthly_and_weekly_rain_distinguish_partial_and_absent_measurements(capsys):
    with warehouse.connect(':memory:') as con:
        con.execute('CREATE TABLE mart_daily_city(city VARCHAR, day DATE, avg_temp_c DOUBLE, total_precip_mm DOUBLE, max_wind_kmh DOUBLE)')
        con.execute("INSERT INTO mart_daily_city VALUES ('A', '2026-11-02', NULL, NULL, NULL), ('A', '2026-11-03', 12, 0, 10), ('B', '2026-11-02', NULL, NULL, NULL)")
        for command in ('monthly', 'weekly'):
            assert cli.main([command], con=con) == 0
            output = capsys.readouterr().out
            assert 'rain 0.0 mm (1/2 rain values)' in output
            assert 'rain n/a (0/1 rain values)' in output
            assert 'avg 12.0C (1/2 temp values)' in output
            assert 'peak wind n/a (0/1 wind values)' in output


def test_full_periods_filters_before_week_limit_and_can_omit_all_months(capsys):
    with warehouse.connect(':memory:') as con:
        con.execute('CREATE TABLE mart_daily_city(city VARCHAR, day DATE, avg_temp_c DOUBLE, total_precip_mm DOUBLE, max_wind_kmh DOUBLE)')
        con.executemany('INSERT INTO mart_daily_city VALUES (?, ?, ?, ?, ?)',
                        [('A', dt.date(2026, 11, 2) + dt.timedelta(days=d), 12, 0, 10) for d in range(8)])
        assert cli.main(['weekly', '--last', '1', '--full-periods'], con=con) == 0
        out = capsys.readouterr().out
        assert '2026-11-02' in out and '2026-11-09' not in out
        assert cli.main(['monthly', '--full-periods'], con=con) == 0
        assert 'no full calendar months' in capsys.readouterr().out


def test_city_distinguishes_unknown_city_from_empty_date_filter(capsys):
    with _con() as con:
        assert cli.main(["city", "chicago", "--through", "2026-10-01"], con=con) == 1
        assert "no dates match the filters" in capsys.readouterr().out
        assert cli.main(["city", "Nowhere"], con=con) == 1
        assert "unknown city" in capsys.readouterr().out


def test_levels_command_counts_at_custom_levels_and_rejects_negative_rain(tmp_path, capsys):
    import datetime as dt

    from weatherwh import cli, warehouse

    db = str(tmp_path / "w.duckdb")
    con = warehouse.connect(db)
    start = dt.datetime(2026, 1, 1, 12)
    warehouse.refresh(con, [{"city": "Newark", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": t, "precipitation": 4.0, "wind_speed_10m": 10.0}
                            for d, t in enumerate([1.0, -3.0, -9.0])])
    con.close()
    assert cli.main(["--db", db, "levels", "cold", "-8", "0"]) == 0
    assert "3 complete days  at or below 0 C: 2  at or below -8 C: 1" in capsys.readouterr().out
    assert cli.main(["--db", db, "levels", "rain", "-1"]) == 2
