"""Data quality checks over the warehouse. Each check returns a list of issues;
an empty list means the check passed."""
from __future__ import annotations

import datetime as dt
import math


def check_no_null_temperatures(con) -> list[str]:
    n = con.execute(
        "SELECT count(*) FROM stg_hourly WHERE temperature_c IS NULL"
    ).fetchall()[0][0]
    return [f"{n} hourly rows have NULL temperature"] if n else []


def check_temperature_sane(con, low=-60.0, high=60.0) -> list[str]:
    rows = con.execute(
        "SELECT city, hour, temperature_c FROM stg_hourly "
        "WHERE temperature_c < ? OR temperature_c > ?",
        [low, high],
    ).fetchall()
    return [f"implausible temperature {t}C in {c} at {h}" for c, h, t in rows]


def check_precip_wind_sane(con, max_hourly_precip_mm=150.0, max_wind_kmh=250.0) -> list[str]:
    """Rain and wind must be non-negative and physically plausible per hour.
    NULLs are skipped (a missing value is not an implausible one); limits are
    generous sanity bounds, not weather thresholds."""
    rows = con.execute(
        "SELECT city, hour, precipitation_mm, wind_kmh FROM stg_hourly "
        "WHERE precipitation_mm < 0 OR precipitation_mm > ? OR wind_kmh < 0 OR wind_kmh > ? "
        "ORDER BY city, hour",
        [max_hourly_precip_mm, max_wind_kmh],
    ).fetchall()
    return [f"implausible precipitation {p} mm / wind {w} km/h in {c} at {h}" for c, h, p, w in rows]


def check_no_far_future_hours(con, now: dt.datetime | None = None,
                              horizon_hours: int = 24) -> list[str]:
    """Forecast rows legitimately cover the rest of today, so only flag rows
    beyond the forecast horizon (and any timezone slop)."""
    now = now or dt.datetime.now()
    cutoff = now + dt.timedelta(hours=horizon_hours)
    n = con.execute(
        "SELECT count(*) FROM stg_hourly WHERE hour > ?", [cutoff]
    ).fetchall()[0][0]
    return [f"{n} hourly rows are beyond the {horizon_hours}h forecast horizon"] if n else []


def check_unique_grain(con) -> list[str]:
    """stg_hourly must have one row per city and hour. It dedupes with
    SELECT DISTINCT over values, so two loads of the same hour with different
    values (a revised model run) would both survive and double count in the
    daily mart. Reports how many city-hours have more than one row."""
    n = con.execute(
        "SELECT count(*) FROM (SELECT city, hour FROM stg_hourly GROUP BY city, hour HAVING count(*) > 1)"
    ).fetchall()[0][0]
    return [f"{n} city-hours have more than one staged row (conflicting values for the same hour)"] if n else []


def check_hour_gaps(con, max_gap_hours: int = 3) -> list[str]:
    """Flag a hole inside a city's hourly series: consecutive staged hours more
    than `max_gap_hours` apart. A day can pass the sparse-day check while a
    long hole sits in it, so this looks at the largest gap itself. One line per
    city with its largest gap and where it starts. Leading and trailing gaps
    are not visible here (see check_fresh_ingest for staleness)."""
    rows = con.execute(
        "WITH g AS (SELECT city, hour, date_diff('hour', lag(hour) OVER (PARTITION BY city ORDER BY hour), hour) AS gap "
        "           FROM stg_hourly), "
        "r AS (SELECT city, hour, gap, row_number() OVER (PARTITION BY city ORDER BY gap DESC NULLS LAST, hour) AS rk FROM g) "
        "SELECT city, hour, gap FROM r WHERE rk = 1 AND gap > ? ORDER BY city",
        [max_gap_hours],
    ).fetchall()
    return [f"{c} has a {g - 1}-hour hole ending at {h} (largest gap)" for c, h, g in rows]


def check_city_sync(con, max_lag_hours: int = 6) -> list[str]:
    """Flag a city whose newest staged hour trails the freshest city by more
    than `max_lag_hours`. One city falling behind (a failed per-city fetch)
    skews cross-city comparisons without tripping the overall freshness check.
    Needs at least two cities."""
    rows = con.execute("SELECT city, max(hour) FROM stg_hourly GROUP BY city ORDER BY city").fetchall()
    if len(rows) < 2:
        return []
    newest = max(h for _, h in rows)
    return [f"{c} is {int((newest - h).total_seconds() // 3600)}h behind the freshest city (newest hour {h})"
            for c, h in rows if (newest - h).total_seconds() / 3600 > max_lag_hours]


def check_full_days(con, expected_hours: int = 20) -> list[str]:
    """Flag city-days with suspiciously few observed hours."""
    rows = con.execute(
        "SELECT city, day, hours_observed FROM mart_daily_city "
        "WHERE hours_observed < ?",
        [expected_hours],
    ).fetchall()
    return [f"only {h} hours observed for {c} on {d}" for c, d, h in rows]


def check_all_cities_present(con, expected: list[str] | None = None) -> list[str]:
    """Every configured city must have rows in staging; a silently missing
    city would make dashboards look complete while dropping a source."""
    if expected is None:
        from .config import CITIES
        expected = [c.name for c in CITIES]
    present = {r[0] for r in con.execute("SELECT DISTINCT city FROM stg_hourly").fetchall()}
    return [f"no data for city {name}" for name in expected if name not in present]


def check_fresh_ingest(con, now: dt.datetime | None = None, max_age_hours: int = 6) -> list[str]:
    """The newest ingest must be recent, otherwise the daily job is serving
    stale data without anyone noticing."""
    now = now or dt.datetime.now()
    latest = con.execute("SELECT max(ingested_at) FROM raw_weather_hourly").fetchall()[0][0]
    if latest is None:
        return ["no ingest timestamps recorded"]
    age = (now - latest).total_seconds() / 3600
    return [f"latest ingest is {age:.1f}h old (limit {max_age_hours}h)"] if age > max_age_hours else []


def check_fresh_fetch(con, now: dt.datetime | None = None, max_age_hours: int = 6,
                      expected: list[str] | None = None) -> list[str]:
    """Source-fetch freshness: every city needs a recent fetch that returned
    rows. Uses fetch_log, not raw ingested_at, so an empty or failed fetch
    is detected even though cached rows still sit in the warehouse. Future
    fetch timestamps are invalid and do not prove freshness."""
    if expected is None:
        from .config import CITIES
        expected = [c.name for c in CITIES]
    now = now or dt.datetime.now()
    try:
        logged = con.execute(
            "SELECT city, max(fetched_at) FROM fetch_log WHERE rows_returned > 0 GROUP BY city"
        ).fetchall()
    except Exception:
        return ["no fetch log recorded"]
    last = dict(logged)
    issues = []
    for city in expected:
        if city not in last:
            issues.append(f"no successful fetch recorded for {city}")
        else:
            age = (now - last[city]).total_seconds() / 3600
            if age < 0:
                issues.append(f"last successful fetch for {city} is dated in the future")
            elif age > max_age_hours:
                issues.append(f"last successful fetch for {city} is {age:.1f}h old (limit {max_age_hours}h)")
    return issues


def latest_available_hour(con) -> dict[str, dt.datetime]:
    """Latest weather hour held per city. Reported separately from fetch
    freshness: forecast_days=1 means this is normally later than 'now'."""
    return dict(con.execute("SELECT city, max(hour) FROM stg_hourly GROUP BY city").fetchall())


def check_temperature_jumps(con, max_jump_c: float = 15.0) -> list[str]:
    """Flag a change of more than max_jump_c between two consecutive hours for
    one city: usually a bad record or a unit error, rarely real weather. Only
    hours exactly one apart are compared (a gap is not a jump) and NULLs are
    skipped. The limit is an illustrative sanity bound."""
    rows = con.execute(
        "SELECT city, hour, temperature_c, "
        "lag(temperature_c) OVER w, lag(hour) OVER w FROM stg_hourly "
        "WINDOW w AS (PARTITION BY city ORDER BY hour) ORDER BY city, hour"
    ).fetchall()
    issues = []
    for city, hour, t, prev_t, prev_h in rows:
        if t is None or prev_t is None or prev_h is None:
            continue
        if (hour - prev_h) == dt.timedelta(hours=1) and abs(t - prev_t) > max_jump_c:
            issues.append(f"temperature jumped {prev_t}C to {t}C in one hour in {city} at {hour}")
    return issues


def check_stuck_temperatures(con, min_run_hours: int = 12) -> list[str]:
    """Flag a run of at least min_run_hours consecutive hourly temperatures with
    exactly the same value for one city: a sign of a forward-filled or stuck
    feed. Only hours exactly one apart extend a run (a gap ends it) and NULLs
    end it. One issue per run, reported at its start. Model output can repeat
    by chance for an hour or two, so the 12-hour limit is an illustrative bound."""
    rows = con.execute("SELECT city, hour, temperature_c FROM stg_hourly ORDER BY city, hour").fetchall()
    issues: list[str] = []
    run_city = run_start = prev_hour = run_val = None
    length = 0

    def close():
        if length >= min_run_hours:
            issues.append(f"temperature stuck at {run_val}C for {length} hours in {run_city} from {run_start}")

    for city, hour, t in rows:
        extends = (t is not None and city == run_city and t == run_val
                   and prev_hour is not None and hour - prev_hour == dt.timedelta(hours=1))
        if extends:
            length += 1
        else:
            close()
            run_city, run_start, run_val, length = city, hour, t, (1 if t is not None else 0)
        prev_hour = hour
    close()
    return issues


def check_mart_consistency(con, tol: float = 0.01) -> list[str]:
    """Internal consistency of mart_daily_city, the table the dashboard and every
    query read: min <= avg <= max temperature (within `tol`), non-negative rain,
    non-negative wind, and hours_observed between 1 and 24. Null aggregate
    measurements are not interpreted as zero; non-finite values are invalid."""
    rows = con.execute(
        "SELECT city, day, min_temp_c, avg_temp_c, max_temp_c, total_precip_mm, max_wind_kmh, hours_observed FROM mart_daily_city").fetchall()
    issues = []
    for city, day, lo, avg, hi, rain, wind, hrs in rows:
        for name, value in zip(("min temp", "avg temp", "max temp", "rain total", "peak wind"), (lo, avg, hi, rain, wind)):
            if value is not None and not math.isfinite(value):
                issues.append(f"{city} {day}: {name} is non-finite")
        if all(v is not None and math.isfinite(v) for v in (lo, avg, hi)) and not (lo - tol <= avg <= hi + tol):
            issues.append(f"{city} {day}: avg {avg} outside min {lo} / max {hi}")
        if rain is not None and math.isfinite(rain) and rain < 0:
            issues.append(f"{city} {day}: negative rain total {rain}")
        if wind is not None and math.isfinite(wind) and wind < 0:
            issues.append(f"{city} {day}: negative peak wind {wind}")
        if hrs is None or not 1 <= hrs <= 24:
            issues.append(f"{city} {day}: hours_observed {hrs} not in 1..24")
    return issues


def check_mart_matches_staging(con, tol: float = 0.01) -> list[str]:
    """Reconcile mart_daily_city with a fresh rollup of stg_hourly: every staged
    city-day is in the mart with the same hour count, rain total, min and max
    temperature and peak wind. Catches a mart left over from older staging rows,
    which the mart's own range checks cannot see. Mart days from before a
    city's first staged day are restored history with no hourly rows to compare,
    so they are not checked."""
    rows = con.execute(
        "WITH s AS (SELECT city, CAST(hour AS DATE) AS day, count(*) AS hrs, sum(precipitation_mm) AS rain, "
        "           min(temperature_c) AS lo, max(temperature_c) AS hi, max(wind_kmh) AS wind "
        "           FROM stg_hourly GROUP BY 1, 2), "
        "f AS (SELECT city, min(day) AS first_day FROM s GROUP BY 1), "
        "j AS (SELECT city, day, s.city IS NULL AS no_staging, m.city IS NULL AS no_mart, m.hours_observed, s.hrs, "
        "      m.total_precip_mm, s.rain, m.min_temp_c, s.lo, m.max_temp_c, s.hi, m.max_wind_kmh, s.wind "
        "      FROM mart_daily_city m FULL OUTER JOIN s USING (city, day)) "
        "SELECT j.* FROM j JOIN f USING (city) WHERE j.day >= f.first_day ORDER BY j.city, j.day").fetchall()
    issues = []
    for city, day, no_staging, no_mart, *values in rows:
        if no_staging or no_mart:
            issues.append(f"{city} {day}: in the {'mart' if no_staging else 'staging rows'} only")
            continue
        for name, mart, staged in zip(("hours", "rain total", "min temp", "max temp", "peak wind"),
                                      values[::2], values[1::2]):
            if (mart is None) != (staged is None) or (mart is not None and abs(mart - staged) > tol):
                issues.append(f"{city} {day}: mart {name} {mart} does not match staged {staged}")
    return issues


def check_mart_day_gaps(con) -> list[str]:
    """Flag calendar days missing between a city's first and last mart day.
    Restored history has no hourly rows, so the staging gap checks cannot see a
    day lost from it, and run-based views (streaks, rolling windows) would break
    there without saying why. One line per gap. Leading and trailing days are
    not visible here."""
    rows = con.execute(
        "SELECT city, day, next_day FROM (SELECT city, day, lead(day) OVER (PARTITION BY city ORDER BY day) AS next_day "
        "FROM mart_daily_city) WHERE next_day > day + 1 ORDER BY city, day").fetchall()
    one = dt.timedelta(days=1)
    return [f"{city} mart is missing {(after - day).days - 1} day(s), {day + one} to {after - one}"
            for city, day, after in rows]


def run_all(con) -> list[str]:
    issues: list[str] = []
    for check in (check_no_null_temperatures, check_temperature_sane, check_precip_wind_sane,
                  check_no_far_future_hours, check_unique_grain, check_hour_gaps, check_city_sync, check_full_days, check_temperature_jumps, check_stuck_temperatures, check_mart_consistency,
                  check_mart_matches_staging, check_mart_day_gaps):
        issues.extend(check(con))
    return issues
