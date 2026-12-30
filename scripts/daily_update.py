#!/usr/bin/env python3
"""Daily refresh: ingest the last 7 days of hourly weather for every city,
load the warehouse (idempotently), rebuild marts, run quality checks, and
regenerate the dashboard. Exits non-zero if a quality check fails."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from weatherwh import config, dashboard, ingest, quality, warehouse

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "warehouse.duckdb"
REPORTS = ROOT / "reports"


def main() -> int:
    rows, fetch_failures = ingest.fetch_all(config.CITIES)
    for city in config.CITIES:
        n = sum(1 for r in rows if r["city"] == city.name)
        if n:
            print(f"{city.name}: fetched {n} hourly rows")

    if fetch_failures:
        for issue in fetch_failures:
            print(f"QUALITY ISSUE: {issue}")
        print("Refresh stopped before writing: at least one city fetch failed.")
        return 1

    (ROOT / "data").mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)

    with warehouse.connect(str(DB_PATH)) as con:
        con.begin()
        warehouse.record_fetch(con, rows, [c.name for c in config.CITIES])
        added = warehouse.refresh(con, rows)
        print(f"warehouse: {added} new rows loaded")

        # Freshness is evaluated right after this run's own ingest, so the overnight
        # gap between rounds (3pm to 7am) cannot trip it: each run loads new hours stamped
        # now. It fails only if a run loads nothing new for over 6h (a stalled upstream).
        issues = (quality.run_all(con) + quality.check_all_cities_present(con)
                  + quality.check_fresh_fetch(con))
        for city, hr in sorted(quality.latest_available_hour(con).items()):
            print(f"latest available hour {city}: {hr}")
        for issue in issues:
            print(f"QUALITY ISSUE: {issue}")

        if issues:
            con.rollback()
            print("Snapshot and report unchanged: warehouse quality checks failed.")
            return 1

        # The DuckDB file is gitignored; the committed CSV is the durable store.
        # Merge its history back into the mart first (so the snapshot grows
        # monotonically across fresh checkouts), then re-export.
        csv_path = ROOT / "data" / "mart_daily_city.csv"
        try:
            merged = warehouse.merge_mart_csv(con, csv_path)
        except (ValueError, warehouse.duckdb.Error) as exc:
            con.rollback()
            print(f"QUALITY ISSUE: could not restore the historical snapshot: {exc}")
            print("Snapshot and report unchanged.")
            return 1
        if merged:
            print(f"restored {merged} historical city-days from CSV snapshot")
            restored_issues = quality.check_mart_consistency(con)
            if restored_issues:
                con.rollback()
                for issue in restored_issues:
                    print(f"QUALITY ISSUE: restored mart: {issue}")
                print("Snapshot and report unchanged: restored mart quality checks failed.")
                return 1
        con.commit()
        for gap in quality.check_mart_day_gaps(con):      # a warning: blocking would stop all later updates
            print(f"QUALITY WARNING: {gap}")
        written = warehouse.export_mart_csv(con, csv_path)
        print(f"exported {written} mart rows to data/mart_daily_city.csv")

        (REPORTS / "dashboard.md").write_text(dashboard.render_markdown(con), encoding="utf-8")
        if dashboard.plot_avg_temp(con, REPORTS / "avg_temp_by_city.png"):
            print("wrote chart")
        if dashboard.plot_precip(con, REPORTS / "precip_by_city.png"):
            print("wrote precip chart")
        if dashboard.plot_hdd_index(con, REPORTS / "hdd_index.png"):
            print("wrote degree day chart")
        if dashboard.plot_rain_totals(con, REPORTS / "rain_totals.png"):
            print("wrote rain totals chart")
        if dashboard.plot_temp_range(con, REPORTS / "temp_range_by_city.png"):
            print("wrote temperature chart")
        if dashboard.plot_wind(con, REPORTS / "wind_by_city.png"):
            print("wrote wind chart")
        print("wrote reports/dashboard.md")
        return 0


if __name__ == "__main__":
    sys.exit(main())
