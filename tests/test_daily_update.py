import importlib.util
from pathlib import Path


def test_failed_city_fetch_keeps_snapshot_and_report_unchanged(tmp_path, monkeypatch, capsys):
    script = Path(__file__).resolve().parents[1] / 'scripts' / 'daily_update.py'
    spec = importlib.util.spec_from_file_location('weather_daily_update', script)
    update = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(update)
    snapshot = tmp_path / 'data' / 'mart_daily_city.csv'
    report = tmp_path / 'reports' / 'dashboard.md'
    for path in (snapshot, report):
        path.parent.mkdir()
        path.write_text('last known good\n')
    monkeypatch.setattr(update, 'ROOT', tmp_path)
    monkeypatch.setattr(update, 'REPORTS', report.parent)
    monkeypatch.setattr(update, 'DB_PATH', snapshot.parent / 'warehouse.duckdb')
    monkeypatch.setattr(update.ingest, 'fetch_all', lambda _: ([], ['Chicago: upstream unavailable']))
    assert update.main() == 1
    assert 'Chicago: upstream unavailable' in capsys.readouterr().out
    assert snapshot.read_text() == report.read_text() == 'last known good\n'
    assert not update.DB_PATH.exists()


def test_restored_rows_must_pass_mart_checks_before_publication(tmp_path, monkeypatch, capsys):
    import datetime as dt
    from test_warehouse import make_rows

    script = Path(__file__).resolve().parents[1] / 'scripts' / 'daily_update.py'
    spec = importlib.util.spec_from_file_location('weather_daily_update', script)
    update = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(update)
    snapshot = tmp_path / 'data' / 'mart_daily_city.csv'
    report = tmp_path / 'reports' / 'dashboard.md'
    snapshot.parent.mkdir()
    report.parent.mkdir()
    report.write_text('last known report')
    with update.warehouse.connect() as con:
        update.warehouse.refresh(con, make_rows(day=dt.datetime(2026, 11, 1)))
        con.execute('UPDATE mart_daily_city SET total_precip_mm = -1')
        update.warehouse.export_mart_csv(con, snapshot)
    prior = snapshot.read_bytes()
    monkeypatch.setattr(update, 'ROOT', tmp_path)
    monkeypatch.setattr(update, 'REPORTS', report.parent)
    monkeypatch.setattr(update, 'DB_PATH', snapshot.parent / 'warehouse.duckdb')
    monkeypatch.setattr(update.ingest, 'fetch_all', lambda _: (make_rows(hours=24), []))
    for fn in ('run_all', 'check_all_cities_present', 'check_fresh_fetch'):
        monkeypatch.setattr(update.quality, fn, lambda _: [])  # exercise the real post-restore mart check
    assert update.main() == 1
    assert 'restored mart: Newark 2026-11-01: negative rain total' in capsys.readouterr().out
    assert snapshot.read_bytes() == prior and report.read_text() == 'last known report'
    with update.warehouse.connect(str(update.DB_PATH)) as con:
        names = {row[0] for row in con.execute('SHOW TABLES').fetchall()}
    assert update.warehouse.RAW_TABLE not in names and update.warehouse.FETCH_LOG not in names
