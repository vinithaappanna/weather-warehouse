"""DuckDB warehouse: raw layer, staging model, and daily-summary mart."""
from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

import duckdb

from .config import HOURLY_VARIABLES

RAW_TABLE = "raw_weather_hourly"


def connect(path: str = ":memory:") -> duckdb.DuckDBPyConnection:
    return duckdb.connect(path)


def _run(con, sql: str, params=None) -> None:
    """Execute and fully consume the result: newer DuckDB errors if a
    connection has an unconsumed result when the next statement runs."""
    cur = con.execute(sql, params) if params else con.execute(sql)
    cur.fetchall()


def _scalar(con, sql: str, params=None):
    """Execute a single-value query, consuming every row it returns."""
    cur = con.execute(sql, params) if params else con.execute(sql)
    rows = cur.fetchall()
    return rows[0][0] if rows else None


def ensure_raw_table(con) -> None:
    _run(con,
        f"""
        CREATE TABLE IF NOT EXISTS {RAW_TABLE} (
            city VARCHAR,
            hour TIMESTAMP,
            ingested_at TIMESTAMP,
            {", ".join(f"{v} DOUBLE" for v in HOURLY_VARIABLES)}
        )
        """
    )


def load_raw(con, rows: list[dict]) -> int:
    """Insert new city/hour pairs; returns how many were new.

    Hours already loaded are refreshed in place with the latest fetch: an hour
    first loaded as a forecast must pick up the model's later values instead
    of freezing the first forecast forever. Re-loading identical rows changes
    nothing.
    """
    ensure_raw_table(con)
    if not rows:
        return 0
    before = _scalar(con, f"SELECT count(*) FROM {RAW_TABLE}")
    import pandas as pd

    frame = pd.DataFrame(rows)
    con.register("_incoming", frame)
    cols = ", ".join(["city", "hour", "ingested_at", *HOURLY_VARIABLES])
    _run(con,
        f"""
        INSERT INTO {RAW_TABLE}
        SELECT {cols} FROM _incoming i
        WHERE NOT EXISTS (
            SELECT 1 FROM {RAW_TABLE} r
            WHERE r.city = i.city AND r.hour = i.hour
        )
        """
    )
    sets = ", ".join(f"{v} = i.{v}" for v in ("ingested_at", *HOURLY_VARIABLES))
    changed = " OR ".join(f"r.{v} IS DISTINCT FROM i.{v}" for v in HOURLY_VARIABLES)
    _run(con,
        f"""
        UPDATE {RAW_TABLE} AS r SET {sets}
        FROM _incoming i
        WHERE r.city = i.city AND r.hour = i.hour AND ({changed})
        """
    )
    con.unregister("_incoming")
    after = _scalar(con, f"SELECT count(*) FROM {RAW_TABLE}")
    return after - before


def build_staging(con) -> None:
    """Typed, deduped, sanity-filtered view over raw."""
    _run(con,
        f"""
        CREATE OR REPLACE VIEW stg_hourly AS
        SELECT DISTINCT
            city,
            hour,
            CAST(temperature_2m AS DOUBLE) AS temperature_c,
            CAST(precipitation AS DOUBLE) AS precipitation_mm,
            CAST(wind_speed_10m AS DOUBLE) AS wind_kmh
        FROM {RAW_TABLE}
        WHERE hour IS NOT NULL
        """
    )


def build_marts(con) -> None:
    """Daily per-city summary."""
    _run(con,
        """
        CREATE OR REPLACE TABLE mart_daily_city AS
        SELECT
            city,
            CAST(hour AS DATE) AS day,
            round(avg(temperature_c), 2) AS avg_temp_c,
            round(min(temperature_c), 2) AS min_temp_c,
            round(max(temperature_c), 2) AS max_temp_c,
            round(sum(precipitation_mm), 2) AS total_precip_mm,
            round(max(wind_kmh), 2) AS max_wind_kmh,
            count(*) AS hours_observed
        FROM stg_hourly
        GROUP BY city, CAST(hour AS DATE)
        ORDER BY day, city
        """
    )


HEAT_C = 30.0  # illustrative public-health style thresholds
COLD_C = 0.0


def build_exposure_mart(con, heat_c: float = HEAT_C, cold_c: float = COLD_C) -> None:
    """Daily heat/cold exposure per city: hours above/below a threshold and
    degree-hours beyond it. A simple health-risk style view (heat illness,
    cold stress); thresholds are illustrative, not clinical guidance."""
    _run(con,
        """
        CREATE OR REPLACE TABLE mart_exposure_city AS
        SELECT
            city,
            CAST(hour AS DATE) AS day,
            count(*) FILTER (WHERE temperature_c >= ?) AS heat_hours,
            count(*) FILTER (WHERE temperature_c <= ?) AS cold_hours,
            round(coalesce(sum(temperature_c - ?) FILTER (WHERE temperature_c >= ?), 0), 2)
                AS heat_degree_hours,
            round(coalesce(sum(? - temperature_c) FILTER (WHERE temperature_c <= ?), 0), 2)
                AS cold_degree_hours
        FROM stg_hourly
        GROUP BY city, CAST(hour AS DATE)
        ORDER BY day, city
        """,
        [heat_c, cold_c, heat_c, heat_c, cold_c, cold_c],
    )


def refresh(con, rows: list[dict]) -> int:
    """Full daily refresh: load raw, rebuild staging and marts. Returns rows added."""
    added = load_raw(con, rows)
    build_staging(con)
    build_marts(con)
    build_exposure_mart(con)
    return added


def export_mart_csv(con, path) -> int:
    """Snapshot mart_daily_city to CSV. The DuckDB file is gitignored, so this
    committed CSV is what lets daily history survive a fresh checkout.
    Returns rows written (excluding header)."""
    import csv as csv_mod

    cur = con.execute("SELECT * FROM mart_daily_city ORDER BY day, city")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    path = Path(path)
    temp = None
    try:
        with NamedTemporaryFile(mode="w", newline="", encoding="utf-8", delete=False,
                                dir=path.parent, prefix=f".{path.name}-") as fh:
            temp = Path(fh.name)
            writer = csv_mod.writer(fh)
            writer.writerow(cols)
            writer.writerows(rows)
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    return len(rows)



def merge_mart_csv(con, path) -> int:
    """Merge historical city-day rows from a committed CSV snapshot into
    mart_daily_city. Freshly rebuilt rows win on overlap; rows older than the
    ingest window are restored, so the committed snapshot grows monotonically
    instead of shrinking to the API window after a fresh checkout.
    Rejects invalid hourly counts and missing or duplicate city-day keys before inserting rows.
    Returns rows merged."""
    import os

    path = str(path)
    if not os.path.exists(path):
        return 0
    safe = path.replace("'", "''")
    before = _scalar(con, "SELECT count(*) FROM mart_daily_city")
    _run(con, f"CREATE OR REPLACE TEMP VIEW _mart_hist_raw AS "
              f"SELECT * FROM read_csv_auto('{safe}', header=true, all_varchar=true)")
    malformed_keys = _scalar(con, """
        SELECT count(*) FROM _mart_hist_raw
        WHERE (city IS NOT NULL AND city <> trim(city))
           OR (day IS NOT NULL AND (
              try_cast(day AS DATE) IS NULL OR strftime(try_cast(day AS DATE), '%Y-%m-%d') <> day))
    """)
    if malformed_keys:
        raise ValueError(f"historical snapshot has {malformed_keys} noncanonical city-day key(s)")
    bad_counts = _scalar(con, """
        SELECT count(*) FROM _mart_hist_raw
        WHERE hours_observed IS NULL OR NOT regexp_full_match(hours_observed, '[0-9]+')
           OR try_cast(hours_observed AS BIGINT) IS NULL
           OR try_cast(hours_observed AS BIGINT) NOT BETWEEN 1 AND 24
    """)
    if bad_counts:
        raise ValueError(f"historical snapshot has {bad_counts} invalid hourly count(s); expected integers in 1..24")
    _run(con,
        f"""
        CREATE OR REPLACE TEMP VIEW _mart_hist AS
        SELECT
            city::VARCHAR AS city,
            day::DATE AS day,
            avg_temp_c::DOUBLE AS avg_temp_c,
            min_temp_c::DOUBLE AS min_temp_c,
            max_temp_c::DOUBLE AS max_temp_c,
            total_precip_mm::DOUBLE AS total_precip_mm,
            max_wind_kmh::DOUBLE AS max_wind_kmh,
            hours_observed::BIGINT AS hours_observed
        FROM _mart_hist_raw
        """
    )
    invalid_keys = _scalar(con, """
        SELECT count(*) FROM (
          SELECT city, day FROM _mart_hist GROUP BY city, day
          HAVING city IS NULL OR trim(city) = '' OR day IS NULL OR count(*) > 1
        ) invalid_keys
    """)
    if invalid_keys:
        raise ValueError(f"historical snapshot has {invalid_keys} missing or duplicate city-day key(s)")
    _run(con,
        """
        INSERT INTO mart_daily_city
        SELECT h.* FROM _mart_hist h
        WHERE NOT EXISTS (
            SELECT 1 FROM mart_daily_city m
            WHERE m.city = h.city AND m.day = h.day
        )
        """
    )
    after = _scalar(con, "SELECT count(*) FROM mart_daily_city")
    return after - before


FETCH_LOG = "fetch_log"


def record_fetch(con, rows: list[dict], cities: list[str], now=None) -> None:
    """Log one upstream fetch per city: when it happened and how many hours
    came back. Only a non-empty response counts as a successful fetch, so
    source-fetch freshness cannot be satisfied by re-stamping cached rows."""
    import datetime as dt

    now = now or dt.datetime.now()
    _run(con, f"CREATE TABLE IF NOT EXISTS {FETCH_LOG} "
              "(city VARCHAR, fetched_at TIMESTAMP, rows_returned BIGINT, latest_hour_returned TIMESTAMP)")
    for city in cities:
        mine = [r for r in rows if r["city"] == city]
        latest = max((r["hour"] for r in mine), default=None)
        _run(con, f"INSERT INTO {FETCH_LOG} VALUES (?, ?, ?, ?)", [city, now, len(mine), latest])
