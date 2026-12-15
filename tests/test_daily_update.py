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
