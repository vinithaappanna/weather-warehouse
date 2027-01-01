import csv
import datetime as dt
import io

from weatherwh import cli, warehouse


def test_monthly_csv_keeps_partial_flag_and_blank_for_missing(capsys):
    con = warehouse.connect(":memory:")
    start = dt.datetime(2026, 9, 1)
    warehouse.refresh(con, [{"city": "A", "hour": start + dt.timedelta(days=d), "ingested_at": start,
                             "temperature_2m": 8.0, "precipitation": None, "wind_speed_10m": 5.0} for d in range(3)])
    assert cli.main(["monthly", "--csv"], con=con) == 0
    rows = list(csv.DictReader(io.StringIO(capsys.readouterr().out)))
    assert [(r["month"], r["days"], r["days_in_month"], r["partial"], r["heating_dd"]) for r in rows] == [
        ("2026-09", "3", "30", "True", "30.0")]
    assert rows[0]["total_precip_mm"] == "" and rows[0]["rain_days_with_data"] == "0"
