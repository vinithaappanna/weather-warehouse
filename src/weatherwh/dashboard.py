"""Render the dashboard: one temperature chart and a markdown summary."""
from __future__ import annotations

import datetime as dt

from . import anomalies, extremes

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def daily_leaders(con, now_utc: dt.datetime | None = None) -> dict | None:
    """City leaders (warmest, coldest, wettest, windiest) for the most recent
    day that is complete in every city. In-progress days are skipped because
    they include forecast hours. Ties break on city name. None when no day is
    complete everywhere. Model output."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, max_temp_c, min_temp_c, total_precip_mm, max_wind_kmh "
        "FROM mart_daily_city ORDER BY day DESC, city").fetchall()
    by_day: dict = {}
    for r in rows:
        by_day.setdefault(r[1], []).append(r)
    for day in sorted(by_day, reverse=True):
        cs = by_day[day]
        if all(day_status(c[0], day, now_utc) == "complete" for c in cs):
            def pick(idx, fn):
                best = fn(cs, key=lambda c: ((c[idx] if c[idx] is not None else (-1e9 if fn is max else 1e9)), c[0]))
                return {"city": best[0], "value": best[idx]}
            return {"day": day,
                    "warmest": pick(2, max), "coldest": pick(3, min),
                    "wettest": pick(4, max), "windiest": pick(5, max)}
    return None


def source_freshness(con, now: dt.datetime | None = None) -> list[dict]:
    """Per city: last successful fetch (fetch_log, non-empty responses only),
    its age in hours, the number of failed or empty fetches since that success,
    and the latest weather hour held (normally in the future: forecast). Empty
    when nothing has been logged."""
    now = now or dt.datetime.now()
    try:
        rows = con.execute("SELECT city, fetched_at, rows_returned FROM fetch_log ORDER BY city, fetched_at").fetchall()
    except Exception:
        return []
    latest_hour = dict(con.execute("SELECT city, max(hour) FROM stg_hourly GROUP BY city").fetchall())
    out = []
    for city in sorted({r[0] for r in rows}):
        mine = [r for r in rows if r[0] == city]
        good = [r for r in mine if r[2] and r[2] > 0]
        last = good[-1][1] if good else None
        failed_since = sum(1 for r in mine if (last is None or r[1] > last) and not (r[2] and r[2] > 0))
        future = last is not None and last > now
        out.append({"city": city, "last_success": last, "future_success_timestamp": future,
                    "last_success_rows": good[-1][2] if good and not future else None,
                    "age_hours": round((now - last).total_seconds() / 3600, 1) if last and not future else None,
                    "failed_since": failed_since, "latest_hour": latest_hour.get(city)})
    return out


def dry_streaks(con, now_utc: dt.datetime | None = None, wet_mm: float = 1.0) -> list[dict]:
    """Per city: current run of consecutive completed days with total rain
    below wet_mm (a "dry" day), and the longest such run in the data.
    In-progress days are skipped (they include forecast hours). A missing
    (unobserved) day or missing precipitation ends a run. Model output;
    wet_mm is illustrative, not a drought measure."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, mm))
    out = []
    for city, days in sorted(per.items()):
        one = dt.timedelta(days=1)
        current = 0
        prev = None
        for day, mm in reversed(days):
            if mm is None or mm >= wet_mm or (prev is not None and prev - day != one):
                break  # wet day, or an unobserved day ends the run
            current += 1
            prev = day
        longest = run = 0
        prev = None
        for day, mm in days:
            if mm is not None and mm < wet_mm:
                run = run + 1 if (run and prev is not None and day - prev == one) else 1
            else:
                run = 0
            prev = day
            longest = max(longest, run)
        out.append({"city": city, "current_dry_days": current, "longest_dry_days": longest})
    return out


def temperature_records(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city, the warmest and coldest completed day by average temperature
    (in-progress days are skipped: they include forecast hours). Model
    output, within the data window only, not climatological records."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, avg_temp_c FROM mart_daily_city "
        "WHERE avg_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, avg in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, avg))
    out = []
    for city, days in sorted(per.items()):
        warm = max(days, key=lambda d: (d[1], d[0]))
        cold = min(days, key=lambda d: (d[1], d[0]))
        out.append({"city": city, "warmest_day": warm[0], "warmest_c": warm[1],
                    "coldest_day": cold[0], "coldest_c": cold[1], "days": len(days)})
    return out


def week_over_week_temp(con, now_utc: dt.datetime | None = None, days: int = 7,
                        base_c: float = 18.0) -> list[dict]:
    """Per city: mean of daily average temperature over the latest `days`
    consecutive ended local dates vs the preceding `days`, and the change.
    Gaps or missing temperatures in the latest two windows cause omission. Model output; compares two short
    windows, not a climate trend."""
    from .extremes import day_status

    if days < 1:
        raise ValueError("days must be positive")
    rows = con.execute(
        "SELECT city, day, avg_temp_c, hours_observed FROM mart_daily_city "
        "ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, avg, hours in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, avg, hours))
    out = []
    for city, vals in sorted(per.items()):
        if len(vals) < 2 * days:
            continue
        window = vals[-2 * days:]
        if any(avg is None for _, avg, _ in window):
            continue
        if any((right[0] - left[0]).days != 1 for left, right in zip(window, window[1:])):
            continue
        cur = sum(v for _, v, _ in window[-days:]) / days
        prev = sum(v for _, v, _ in window[:days]) / days
        out.append({"city": city, "current_c": round(cur, 2), "previous_c": round(prev, 2),
                    "change_c": round(cur - prev, 2),
                    "current_hdd": round(sum(max(0.0, base_c - v) for _, v, _ in window[-days:]), 1),
                    "previous_hdd": round(sum(max(0.0, base_c - v) for _, v, _ in window[:days]), 1),
                    "min_hours_per_day": min(h for _, _, h in window),
                    "current_dates": (window[-days][0].isoformat(), window[-1][0].isoformat()),
                    "previous_dates": (window[0][0].isoformat(), window[-days - 1][0].isoformat())})
    return out


def week_over_week_precip(con, now_utc: dt.datetime | None = None, days: int = 7) -> list[dict]:
    """Per city: total precipitation over the latest `days` consecutive ended
    local dates vs the preceding `days`. A gap or missing total in either window
    omits the city. Model output; two short windows, not a trend."""
    from .extremes import day_status

    per: dict[str, list] = {}
    for city, day, mm, hours in con.execute(
            "SELECT city, day, total_precip_mm, hours_observed FROM mart_daily_city ORDER BY city, day").fetchall():
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, mm, hours))
    out = []
    for city, vals in sorted(per.items()):
        window = vals[-2 * days:]
        if (len(window) < 2 * days or any(mm is None for _, mm, _ in window)
                or any((b[0] - a[0]).days != 1 for a, b in zip(window, window[1:]))):
            continue
        cur = sum(mm for _, mm, _ in window[days:])
        prev = sum(mm for _, mm, _ in window[:days])
        out.append({"city": city, "latest_mm": round(cur, 1), "previous_mm": round(prev, 1),
                    "change_mm": round(cur - prev, 1), "latest_dates": (window[days][0], window[-1][0]),
                    "previous_dates": (window[0][0], window[days - 1][0]),
                    "min_hours": min(h for _, _, h in window)})
    return out


def longest_freezing_spells(con, now_utc: dt.datetime | None = None, at_or_below_c: float = 0.0) -> list[dict]:
    """Per city: the longest run of consecutive hourly values at or below the
    threshold on ended local dates. A missing hour or temperature ends a run,
    so a spell across a gap is not joined. Earliest run wins ties. Model
    output; an illustrative cold-exposure view, not an advisory."""
    from .extremes import day_status

    best: dict[str, dict] = {}
    run_city, run_start, prev, length = None, None, None, 0
    for city, hour, t in con.execute("SELECT city, hour, temperature_c FROM stg_hourly ORDER BY city, hour").fetchall():
        if day_status(city, hour.date(), now_utc) != "complete":
            continue
        row = best.setdefault(city, {"city": city, "hours": 0, "start": None, "end": None})
        if t is None or t > at_or_below_c:
            length, prev, run_city = 0, None, city
            continue
        if city == run_city and prev is not None and hour - prev == dt.timedelta(hours=1):
            length += 1
        else:
            run_start, length = hour, 1
        run_city, prev = city, hour
        if length > row["hours"]:
            row.update(hours=length, start=run_start, end=hour)
    return [best[c] for c in sorted(best)]


def degree_days(con, now_utc: dt.datetime | None = None, base_c: float = 18.0) -> list[dict]:
    """Per city over completed days: heating degree days (sum of base minus
    daily average temperature where the day is colder than base) and cooling
    degree days (the reverse). A common load proxy for energy and exposure
    analysis; base 18 C is illustrative, and values are model output over the
    current data window only."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, avg_temp_c FROM mart_daily_city "
        "WHERE avg_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, dict] = {}
    for city, day, avg in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = per.setdefault(city, {"city": city, "days": 0, "hdd": 0.0, "cdd": 0.0})
        a["days"] += 1
        a["hdd"] += max(0.0, base_c - avg)
        a["cdd"] += max(0.0, avg - base_c)
    return [dict(a, hdd=round(a["hdd"], 1), cdd=round(a["cdd"], 1)) for _c, a in sorted(per.items())]


def wettest_days(con, now_utc: dt.datetime | None = None, n: int = 5) -> list[dict]:
    """The n wettest completed city-days by total precipitation (days with
    no rain are skipped). Model output; in-progress days excluded."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, total_precip_mm FROM mart_daily_city "
        "WHERE total_precip_mm > 0 ORDER BY total_precip_mm DESC, day DESC, city").fetchall()
    out = [{"city": c, "day": d, "precip_mm": mm} for c, d, mm in rows
           if day_status(c, d, now_utc) == "complete"]
    return out[:n]


def windiest_days(con, now_utc: dt.datetime | None = None, n: int = 5) -> list[dict]:
    """The n windiest completed city-days by maximum hourly wind speed.
    Model output; in-progress days excluded."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, max_wind_kmh FROM mart_daily_city "
        "WHERE max_wind_kmh IS NOT NULL ORDER BY max_wind_kmh DESC, day DESC, city").fetchall()
    out = [{"city": c, "day": d, "max_wind_kmh": w} for c, d, w in rows
           if day_status(c, d, now_utc) == "complete"]
    return out[:n]


def temperature_volatility(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city over completed days: mean absolute change in daily average
    temperature between consecutive days (C) and the largest single-day swing
    with its date. Gaps in days are not bridged (only calendar-adjacent days
    count). Model output, current window only."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, avg_temp_c FROM mart_daily_city "
        "WHERE avg_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, avg in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, avg))
    out = []
    for city, days in sorted(per.items()):
        swings = [(abs(b[1] - a[1]), b[0]) for a, b in zip(days, days[1:]) if (b[0] - a[0]).days == 1]
        if not swings:
            continue
        big = max(swings, key=lambda x: (x[0], x[1]))
        out.append({"city": city, "pairs": len(swings),
                    "mean_change_c": round(sum(x[0] for x in swings) / len(swings), 2),
                    "max_change_c": round(big[0], 2), "max_change_day": big[1]})
    return out


def frost_days(con, now_utc: dt.datetime | None = None, freeze_c: float = 0.0) -> list[dict]:
    """Per city over completed days: days whose minimum temperature was at or
    below freeze_c, the share of completed days, and the coldest minimum with
    its date. Model output, current window only."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, min_temp_c FROM mart_daily_city "
        "WHERE min_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, lo in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, lo))
    out = []
    for city, days in sorted(per.items()):
        frosty = [d for d in days if d[1] <= freeze_c]
        cold = min(days, key=lambda d: (d[1], d[0]))
        out.append({"city": city, "days": len(days), "frost_days": len(frosty),
                    "share": round(len(frosty) / len(days), 4),
                    "coldest_c": cold[1], "coldest_day": cold[0]})
    return out


def city_temp_correlation(con, now_utc: dt.datetime | None = None, min_days: int = 5) -> list[dict]:
    """Pearson correlation of daily mean temperature between each pair of
    cities, over completed days both cities share. Pairs with fewer than
    min_days shared days or a constant series are skipped. Model output."""
    import statistics
    from itertools import combinations
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, avg_temp_c FROM mart_daily_city WHERE avg_temp_c IS NOT NULL").fetchall()
    per: dict[str, dict] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, {})[day] = t
    out = []
    for a, b in combinations(sorted(per), 2):
        shared = sorted(set(per[a]) & set(per[b]))
        if len(shared) < min_days:
            continue
        xs, ys = [per[a][d] for d in shared], [per[b][d] for d in shared]
        if len(set(xs)) < 2 or len(set(ys)) < 2:
            continue
        out.append({"city_a": a, "city_b": b, "days": len(shared),
                    "r": round(statistics.correlation(xs, ys), 3)})
    return sorted(out, key=lambda r: (-r["r"], r["city_a"], r["city_b"]))


def data_coverage(con, now_utc: dt.datetime | None = None, full_hours: int = 24) -> list[dict]:
    """Count missing whole dates and short stored days separately.

    Whole-date gaps are limited to the span between each city's first and
    last stored, completed model date. Missing hours count within stored days.
    """
    from .extremes import day_status

    rows = con.execute("SELECT city, day, hours_observed FROM mart_daily_city").fetchall()
    per: dict[str, dict[dt.date, int]] = {}
    for city, day, hours in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, {})[day] = hours or 0
    return [{"city": city, "days": len(days), "first_date": min(days).isoformat(), "last_date": max(days).isoformat(),
             "missing_days": (max(days) - min(days)).days + 1 - len(days),
             "short_days": sum(h < full_hours for h in days.values()),
             "missing_hours": sum(max(full_hours - h, 0) for h in days.values())}
            for city, days in sorted(per.items())]


def diurnal_range(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city over completed days: mean daily temperature range (max minus
    min), the widest range and its date. Model output, current window only."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, min_temp_c, max_temp_c FROM mart_daily_city "
        "WHERE min_temp_c IS NOT NULL AND max_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, lo, hi in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((round(hi - lo, 1), day))
    out = []
    for city, vals in sorted(per.items()):
        widest = max(vals, key=lambda v: (v[0], -v[1].toordinal()))
        out.append({"city": city, "days": len(vals), "mean_range_c": round(sum(v[0] for v in vals) / len(vals), 1),
                    "widest_c": widest[0], "widest_day": widest[1]})
    return out


def breezy_days(con, now_utc: dt.datetime | None = None, threshold_kmh: float = 25.0) -> list[dict]:
    """Per city over completed days: days whose peak hourly wind reached
    threshold_kmh (inclusive), the share of completed days, and the peak day.
    The 25 km/h default is an illustrative choice made after inspecting this
    sample (30 km/h showed no hits in it); it is not an established standard or
    advisory level, and zero hits is a valid result. Model output."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, max_wind_kmh FROM mart_daily_city "
        "WHERE max_wind_kmh IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, w in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day, w))
    out = []
    for city, days in sorted(per.items()):
        peak = max(days, key=lambda d: (d[1], -d[0].toordinal()))
        hits = sum(d[1] >= threshold_kmh for d in days)
        out.append({"city": city, "days": len(days), "breezy_days": hits,
                    "share": round(hits / len(days), 4), "peak_kmh": peak[1], "peak_day": peak[0]})
    return out


def temperature_slope(con, now_utc: dt.datetime | None = None, min_days: int = 7) -> list[dict]:
    """Least-squares slope of daily mean temperature against day number over
    completed days (C per day), with the fitted change across the window.
    Cities with fewer than min_days days are skipped. A short seasonal window
    of model output: descriptive only, not a climate trend."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, avg_temp_c FROM mart_daily_city WHERE avg_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append((day.toordinal(), t))
    out = []
    for city, pts in sorted(per.items()):
        if len(pts) < min_days:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        slope = sum((x - mx) * (y - my) for x, y in pts) / sxx
        out.append({"city": city, "days": len(pts), "slope_c_per_day": round(slope, 3),
                    "fitted_change_c": round(slope * (xs[-1] - xs[0]), 1)})
    return out


def wet_day_intensity(con, now_utc: dt.datetime | None = None, wet_mm: float = 1.0) -> list[dict]:
    """Per city over completed days: wet days (total rain at or above wet_mm),
    their share, and mean rain on wet days. wet_mm matches dry_streaks and is
    illustrative. Zero wet days is a valid result (mean shown as 0.0). Model output."""
    from .extremes import day_status

    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append(mm or 0.0)
    out = []
    for city, vals in sorted(per.items()):
        wet = [v for v in vals if v >= wet_mm]
        out.append({"city": city, "days": len(vals), "wet_days": len(wet),
                    "share": round(len(wet) / len(vals), 4),
                    "mean_wet_mm": round(sum(wet) / len(wet), 1) if wet else 0.0})
    return out


def wind_summary(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city over completed days: mean and 90th percentile (nearest rank) of
    the daily peak hourly wind speed, in km/h. Model output, current window only."""
    import math
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, max_wind_kmh FROM mart_daily_city WHERE max_wind_kmh IS NOT NULL ORDER BY city, day").fetchall()
    per: dict[str, list] = {}
    for city, day, w in rows:
        if day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append(w)
    out = []
    for city, vals in sorted(per.items()):
        v = sorted(vals)
        out.append({"city": city, "days": len(v), "mean_peak_kmh": round(sum(v) / len(v), 1),
                    "p90_peak_kmh": v[max(0, math.ceil(0.9 * len(v)) - 1)]})
    return out


def plot_hdd_index(con, path, days: int = 14, now_utc: dt.datetime | None = None) -> bool:
    """Line per city of the rolling heating degree day total by window end date.
    Neighboring points share most of their days. Model output."""
    series = extremes.hdd_index_series(con, days=days, now_utc=now_utc)
    if not series:
        return False
    fig, ax = plt.subplots(figsize=(9, 4.4))
    styles = ["-", "--", "-.", ":"]
    for i, (city, values) in enumerate(series.items()):
        ax.plot([d for d, _v in values], [v for _d, v in values], styles[i % len(styles)], label=city)
    ax.set_title(f"{days}-day heating degree day total, base 18 C (model output, overlapping windows)", fontsize=11)
    ax.set_xlabel("Window end date")
    ax.set_ylabel("Degree days")
    ax.set_ylim(bottom=0)
    ax.legend(fontsize=9)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return True


def plot_rain_totals(con, out_path, now_utc: dt.datetime | None = None, wet_days: bool = True) -> bool:
    """Total rain per city over completed days only (in-progress days include
    forecast hours and would skew totals). Bars annotated with the number of
    completed days counted. Model output."""
    from .extremes import day_status

    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    if not rows:
        return False
    per: dict[str, list] = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) == "complete":
            a = per.setdefault(city, [0.0, 0])
            a[0] += mm or 0.0
            a[1] += 1
    if not per:
        return False
    cities = sorted(per)
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    bars = ax.bar(cities, [per[c][0] for c in cities], color="#1971c2")
    for bar, c in zip(bars, cities):
        ax.annotate(f"{per[c][1]} days", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("total rain (mm)")
    ax.set_title("Total rain per city over completed days (Open-Meteo model output)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return True


def render_markdown(con, generated_at: dt.datetime | None = None) -> str:
    generated_at = generated_at or dt.datetime.now(dt.timezone.utc)
    rows = con.execute(
        "SELECT * FROM mart_daily_city ORDER BY day DESC, city LIMIT 30"
    ).fetchall()
    cols = [d[0] for d in con.description]
    # The newest rows are usually the day in progress: the feed already holds
    # its later forecast hours, so say so on the row itself.
    header = ["hourly_values" if c == "hours_observed" else c for c in cols] + ["day_status"]
    lines = [
        "# Weather Warehouse - daily dashboard",
        "",
        f"Generated {generated_at:%Y-%m-%d %H:%M} UTC.",
        "",
        "Model output, not station readings. Rows marked in progress include forecast hours, so "
        "their averages, extremes and totals can still change. Ended days can still have missing "
        "hours: `hourly_values` counts the hourly rows held, not observations.",
        "",
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows:
        status = extremes.day_status(row[cols.index("city")], row[cols.index("day")], generated_at)
        lines.append("| " + " | ".join(str(v) for v in row) + f" | {'ended' if status == 'complete' else status} |")
    by_city: dict[str, list] = {}
    for city, day, *values in con.execute(
            "SELECT city, day, heat_hours, cold_hours, heat_degree_hours, cold_degree_hours "
            "FROM mart_exposure_city ORDER BY city, day").fetchall():
        if extremes.day_status(city, day, generated_at) == "complete":
            by_city.setdefault(city, []).append((day, values))
    if by_city:
        lines += ["", "## Heat / cold exposure (completed days)", "",
                  "Hours at or above 30C / at or below 0C and degree-hours beyond each threshold, "
                  "for ended city-local days only, so later forecast hours are not counted. "
                  "An ended day may have missing hours. Model output; illustrative thresholds, not clinical guidance.", "",
                  "| city | days | first day | last day | heat hours | cold hours | heat degree-hours | cold degree-hours |",
                  "| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |"]
        for city, rows_ in by_city.items():
            heat, cold, heat_dh, cold_dh = (sum(v[i] for _, v in rows_) for i in range(4))
            lines.append(f"| {city} | {len(rows_)} | {rows_[0][0]} | {rows_[-1][0]} | {heat} | {cold} | "
                         f"{round(heat_dh, 1)} | {round(cold_dh, 1)} |")
    unusual = anomalies.load_and_find(con, now_utc=generated_at)[:8]
    if unusual:
        lines += ["", "## Unusual days", "",
                  "Completed days only: daily average temperature vs the city's other days (|z| >= 2). "
                  "Informational: weather, not a data-quality failure.", "",
                  "| city | day | avg temp C | z-score |", "| --- | --- | ---: | ---: |"]
        for a in unusual:
            lines.append(f"| {a['city']} | {a['day']} | {a['avg_temp_c']} | {a['z']} |")
    wet = extremes.precip_by_city(con, completed_as_of=generated_at)
    if wet:
        lines += ["", "## Precipitation", "",
                  "Model output in mm for ended city-local days. The chart also shows the day in progress, "
                  "which includes forecast hours and is not in this table. Check the day counts before comparing cities.", "",
                  "![Daily precipitation by city](precip_by_city.png)", "",
                  "| city | total mm | wet days (>=1 mm) | days counted | first day | last day |",
                  "| --- | ---: | ---: | ---: | --- | --- |"]
        for city, total, wet_days, days, first, last in wet:
            lines.append(f"| {city} | {total} | {wet_days} | {days} | {first} | {last} |")
    lead = daily_leaders(con, now_utc=generated_at)
    if lead:
        lines += ["", f"## City leaders, {lead['day']} (latest day complete in every city)", "",
                  "Model output, not station readings.", "",
                  f"- Warmest high: {lead['warmest']['city']} ({lead['warmest']['value']} C)",
                  f"- Coldest low: {lead['coldest']['city']} ({lead['coldest']['value']} C)",
                  f"- Wettest: {lead['wettest']['city']} ({lead['wettest']['value']} mm)",
                  f"- Windiest: {lead['windiest']['city']} ({lead['windiest']['value']} km/h)"]
    fresh = source_freshness(con)
    if fresh:
        lines += ["", "## Source freshness", "",
                  "Last successful Open-Meteo fetch per city (empty or failed fetches do not count). "
                  "Rows returned by the last successful fetch include any overlapping hours. "
                  "The latest hour held is normally ahead of now because the feed includes forecast hours.", "",
                  "| City | Last successful fetch | Age (h) | Rows returned | Failed fetches since | Latest hour held |",
                  "| --- | --- | ---: | ---: | ---: | --- |"]
        for f in fresh:
            age = "Invalid: future fetch timestamp" if f["future_success_timestamp"] else f["age_hours"]
            failures = "-" if f["future_success_timestamp"] else f["failed_since"]
            returned = f["last_success_rows"] if f["last_success_rows"] is not None else "-"
            lines.append(f"| {f['city']} | {f['last_success'] or 'never'} | "
                         f"{age if age is not None else '-'} | {returned} | {failures} | "
                         f"{f['latest_hour'] or '-'} |")
    streaks = dry_streaks(con, now_utc=generated_at)
    if streaks:
        lines += ["", "## Dry-day streaks (rain under 1 mm)", "",
                  "Consecutive completed days below 1 mm of rain. Model output; illustrative, not a drought measure.", "",
                  "| City | Streak at latest stored ended date (days) | Longest streak (days) |", "| --- | ---: | ---: |"]
        for d in streaks:
            lines.append(f"| {d['city']} | {d['current_dry_days']} | {d['longest_dry_days']} |")
    thaw = extremes.freeze_thaw_days(con, now_utc=generated_at)
    if thaw:
        lines += ["", "## Freeze-thaw days", "",
                  "Completed days with a low at or below 0 C and a high above it. Model output; a plain "
                  "temperature screen that could prompt a look at property or road exposure, not a measure of damage. "
                  "The last column counts those days with at least 1 mm of precipitation; it does not show whether "
                  "the wet and the freezing hours overlapped.", "",
                  "| City | Freeze-thaw days | Days checked | Days skipped (missing low or high) | Latest | With 1 mm+ precipitation |",
                  "| --- | ---: | ---: | ---: | --- | ---: |"]
        for r in thaw:
            lines.append(f"| {r['city']} | {r['freeze_thaw_days']} | {r['days']} | {r['skipped']} | {r['latest'] or '-'} | {r['wet_days']} |")
    temps = temperature_records(con, now_utc=generated_at)
    if temps:
        lines += ["", "## Warmest and coldest completed days", "",
                  "By daily average temperature, within the current data window only. Model output, not climate records.", "",
                  "| City | Warmest day | Avg C | Coldest day | Avg C | Days compared |",
                  "| --- | --- | ---: | --- | ---: | ---: |"]
        for t in temps:
            lines.append(f"| {t['city']} | {t['warmest_day']} | {t['warmest_c']} | "
                         f"{t['coldest_day']} | {t['coldest_c']} | {t['days']} |")
    wow = week_over_week_temp(con, now_utc=generated_at)
    if wow:
        lines += ["", "## Week over week temperature", "",
                  "Mean of stored daily average temperatures for the latest 7 ended local dates vs the 7 before. "
                  "Cities with a missing date or temperature in those windows are omitted. Ended dates do not guarantee full hourly coverage. "
                  "The minimum is the fewest stored hourly rows on any one date in either window. "
                  "Two short windows of model output, not a climate trend.", "",
                  "| City | Latest local dates | Mean (C) | Previous local dates | Mean (C) | Change (C) | Min. hours on any date |", "| --- | --- | ---: | --- | ---: | ---: | ---: |"]
        for w in wow:
            latest = " to ".join(w["current_dates"])
            previous = " to ".join(w["previous_dates"])
            lines.append(f"| {w['city']} | {latest} | {w['current_c']} | {previous} | "
                         f"{w['previous_c']} | {w['change_c']:+.2f} | {w['min_hours_per_day']} |")
    hdd = week_over_week_temp(con, now_utc=generated_at)
    if hdd:
        lines += ["", "## Week over week heating degree days (base 18 C)", "",
                  "Same two 7-day windows of ended local dates. A higher total means colder days relative to the "
                  "illustrative base, a rough proxy for heating need. It is not an energy use or cost figure.", "",
                  "| City | Latest window | Previous window | Change | Min. hours on any date |",
                  "| --- | ---: | ---: | ---: | ---: |"]
        for r in hdd:
            change = round(r["current_hdd"] - r["previous_hdd"], 1) + 0.0
            lines.append(f"| {r['city']} | {r['current_hdd']} | {r['previous_hdd']} | {change:+} | "
                         f"{r['min_hours_per_day']} |")
    months = extremes.monthly_summary(con, now_utc=generated_at)
    if months:
        recent = sorted({r["month"] for r in months})[-2:]
        def cell(v):
            return "-" if v is None else f"{v:g}"
        lines += ["", "## Month summary, latest two months", "",
                  "Completed days only, model output. A month marked partial has fewer day rows than calendar days, so "
                  "do not compare its rain or heating degree day totals with a full month. Each measure uses the days that have a value. "
                  "Heating degree days sum how far each day's mean temperature fell below 18 C.", "",
                  "| City | Month | Days | Mean temp (C) | Rain (mm) | Peak wind (km/h) | Heating degree days |",
                  "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
        lines += [f"| {r['city']} | {r['month']}{' (partial)' if r['partial'] else ''} | {r['days']}/{r['days_in_month']} | "
                  f"{cell(r['avg_temp_c'])} | {cell(r['total_precip_mm'])} | {cell(r['peak_wind_kmh'])} | {cell(r['heating_dd'])} |"
                  for r in months if r["month"] in recent]
    rain = week_over_week_precip(con, now_utc=generated_at)
    if rain:
        lines += ["", "## Week over week precipitation", "",
                  "Totals for the latest 7 ended local dates vs the 7 before. Model output; rain is uneven, so two "
                  "weeks are not a trend. The minimum is the fewest hourly rows on any date in either window.", "",
                  "| City | Latest local dates | Total (mm) | Previous local dates | Total (mm) | Change (mm) | Min. hours on any date |",
                  "| --- | --- | ---: | --- | ---: | ---: | ---: |"]
        for r in rain:
            lines.append(f"| {r['city']} | {r['latest_dates'][0]} to {r['latest_dates'][1]} | {r['latest_mm']} | "
                         f"{r['previous_dates'][0]} to {r['previous_dates'][1]} | {r['previous_mm']} | "
                         f"{r['change_mm']:+} | {r['min_hours']} |")
    dd = degree_days(con, now_utc=generated_at)
    if dd:
        lines += ["", "## Degree days (base 18 C)", "",
                  "Heating degree days sum how far each completed day's average fell below 18 C; cooling degree days the reverse. "
                  "Illustrative base, model output, current window only.", "",
                  "| City | Days | Days with under 24 hourly values | Heating degree days | Cooling degree days |",
                  "| --- | ---: | ---: | ---: | ---: |"]
        # a short day's average can lean warm or cold, so say how many are in the totals
        short = {c["city"]: c["short_days"] for c in data_coverage(con, now_utc=generated_at)}
        for d in dd:
            lines.append(f"| {d['city']} | {d['days']} | {short.get(d['city'], 0)} | {d['hdd']} | {d['cdd']} |")
    wet = wettest_days(con, now_utc=generated_at)
    if wet:
        lines += ["", "## Wettest completed days", "", "Model output, current window only.", "",
                  "| City | Day | Precip (mm) |", "| --- | --- | ---: |"]
        for w in wet:
            lines.append(f"| {w['city']} | {w['day']} | {w['precip_mm']} |")
    windy = windiest_days(con, now_utc=generated_at)
    if windy:
        lines += ["", "## Windiest completed days", "", "Maximum hourly wind speed. Model output, current window only.", "",
                  "| City | Day | Max wind (km/h) |", "| --- | --- | ---: |"]
        for w in windy:
            lines.append(f"| {w['city']} | {w['day']} | {w['max_wind_kmh']} |")
    vol = temperature_volatility(con, now_utc=generated_at)
    if vol:
        lines += ["", "## Day-to-day temperature volatility", "",
                  "Mean absolute change in daily average temperature between consecutive completed days. Model output, current window only.", "",
                  "| City | Day pairs | Mean change (C) | Largest swing (C) | On |", "| --- | ---: | ---: | ---: | --- |"]
        for v in vol:
            lines.append(f"| {v['city']} | {v['pairs']} | {v['mean_change_c']} | {v['max_change_c']} | {v['max_change_day']} |")
    frost = frost_days(con, now_utc=generated_at)
    if frost:
        lines += ["", "## Frost days (minimum at or below 0 C)", "",
                  "Completed days only. Model output, current window only.", "",
                  "| City | Days | Frost days | Share | Coldest minimum (C) | On |", "| --- | ---: | ---: | ---: | ---: | --- |"]
        for f in frost:
            lines.append(f"| {f['city']} | {f['days']} | {f['frost_days']} | {f['share']:.1%} | {f['coldest_c']} | {f['coldest_day']} |")
    spells = longest_freezing_spells(con, now_utc=generated_at)
    if spells:
        lines += ["", "## Longest spell at or below 0 C", "",
                  "Consecutive hourly values on ended local dates; a missing hour ends a spell. Local times, "
                  "start and end hours inclusive. Model output; an illustrative cold-exposure view, not an advisory.", "",
                  "| City | Hours | First hour | Last hour |", "| --- | ---: | --- | --- |"]
        for s in spells:
            first = f"{s['start']:%Y-%m-%d %H:00}" if s["start"] else "-"
            last = f"{s['end']:%Y-%m-%d %H:00}" if s["end"] else "-"
            lines.append(f"| {s['city']} | {s['hours']} | {first} | {last} |")
    swings = extremes.biggest_temp_swings(con, now_utc=generated_at)
    if swings:
        lines += ["", "## Largest day-to-day temperature changes", "",
                  "Change in daily average temperature from the day before, ended local dates only; a missing day "
                  "breaks the pair. Model output; descriptive, not a health or weather advisory.", "",
                  "| City | Day | Change (C) |", "| --- | --- | ---: |"]
        for s in swings:
            lines.append(f"| {s['city']} | {s['day']} | {s['change_c']:+} |")
    corr = city_temp_correlation(con, now_utc=generated_at)
    if corr:
        lines += ["", "## City temperature co-movement", "",
                  "Pearson r of daily mean temperature over shared completed days. Short window, model output: descriptive only, not a climate relationship.", "",
                  "| City A | City B | Shared days | r |", "| --- | --- | ---: | ---: |"]
        for c in corr:
            lines.append(f"| {c['city_a']} | {c['city_b']} | {c['days']} | {c['r']} |")
    cov = data_coverage(con, now_utc=generated_at)
    if cov:
        lines += ["", "## Data coverage", "",
                  "Completed city-local dates only, using model output. Missing dates are gaps between the first and last "
                  "stored date. Short days have fewer than 24 hourly values. Missing hours are counted only on stored dates.", "",
                  "| City | First stored date | Last stored date | Stored dates | Missing whole dates | Short stored days | Missing hours on stored days |",
                  "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
        for c in cov:
            lines.append(f"| {c['city']} | {c['first_date']} | {c['last_date']} | {c['days']} | {c['missing_days']} | {c['short_days']} | {c['missing_hours']} |")
    dr = diurnal_range(con, now_utc=generated_at)
    if dr:
        lines += ["", "## Daily temperature range", "",
                  "Maximum minus minimum temperature per completed day. Model output, current window only.", "",
                  "| City | Days | Mean range (C) | Widest (C) | On |", "| --- | ---: | ---: | ---: | --- |"]
        for r in dr:
            lines.append(f"| {r['city']} | {r['days']} | {r['mean_range_c']} | {r['widest_c']} | {r['widest_day']} |")
    breezy = breezy_days(con, now_utc=generated_at)
    if breezy:
        lines += ["", "## Breezy days (peak wind at or above 25 km/h)", "",
                  "Completed days only. The 25 km/h cut-off is an illustrative choice made after inspecting this sample (30 km/h showed no hits in it), not an established standard or advisory level; zero hits is a valid result. Model output, current window only.", "",
                  "| City | Days | Breezy days | Share | Peak (km/h) | On |", "| --- | ---: | ---: | ---: | ---: | --- |"]
        for b in breezy:
            lines.append(f"| {b['city']} | {b['days']} | {b['breezy_days']} | {b['share']:.1%} | {b['peak_kmh']} | {b['peak_day']} |")
    slope = temperature_slope(con, now_utc=generated_at)
    if slope:
        lines += ["", "## Temperature drift over the window", "",
                  "Least-squares slope of daily mean temperature over completed days. A short autumn window of model output: descriptive only, mostly seasonal, not a climate trend.", "",
                  "| City | Days | Slope (C/day) | Fitted change (C) |", "| --- | ---: | ---: | ---: |"]
        for r in slope:
            lines.append(f"| {r['city']} | {r['days']} | {r['slope_c_per_day']} | {r['fitted_change_c']} |")
    wi = wet_day_intensity(con, now_utc=generated_at)
    if wi:
        lines += ["", "## Wet-day frequency and intensity", "",
                  "Wet day = 1 mm or more of total rain (illustrative, same cut-off as the dry streaks). Completed days only. Model output, current window only.", "",
                  "| City | Days | Wet days | Share | Mean rain on wet days (mm) |", "| --- | ---: | ---: | ---: | ---: |"]
        for r in wi:
            lines.append(f"| {r['city']} | {r['days']} | {r['wet_days']} | {r['share']:.1%} | {r['mean_wet_mm']} |")
    ws = wind_summary(con, now_utc=generated_at)
    if ws:
        lines += ["", "## Daily peak wind summary", "",
                  "Mean and 90th percentile (nearest rank) of each completed day's peak hourly wind. Model output, current window only.", "",
                  "| City | Days | Mean peak (km/h) | 90th percentile (km/h) |", "| --- | ---: | ---: | ---: |"]
        for r in ws:
            lines.append(f"| {r['city']} | {r['days']} | {r['mean_peak_kmh']} | {r['p90_peak_kmh']} |")
    lines += ["", "![Total rain per city](rain_totals.png)", ""]
    lines += ["", "![Daily temperature range by city](temp_range_by_city.png)", ""]
    triggers = extremes.rain_trigger_counts(con, now_utc=generated_at)
    if triggers:
        levels = list(triggers[0]["at_or_above"])
        lines += ["", "## Rain trigger levels", "",
                  "Completed days with a city-local rain total at or above each level. A parametric-insurance "
                  "style question: how much does the count depend on the level picked? Levels are illustrative, "
                  "not contract terms. Model output in a short window, so these are not gauge readings, payout "
                  "events or probabilities.", "",
                  "| City | Completed days | " + " | ".join(f"{level:g} mm+" for level in levels) + " | Wettest day (mm) |",
                  "| --- | ---: | " + " | ".join("---:" for _ in levels) + " | ---: |"]
        for r in triggers:
            lines.append(f"| {r['city']} | {r['days']} | " + " | ".join(str(r["at_or_above"][level]) for level in levels)
                         + f" | {r['wettest_mm']} |")
    near = [r for r in extremes.rain_near_misses(con, now_utc=generated_at) if r["just_under"] or r["just_over"]]
    if near:
        lines += ["", "### Days close to a level", "",
                  "Completed days within 2 mm of a level. Just under means short by 2 mm or less; just over means "
                  "at the level or less than 2 mm above. A difference of that size would move the day across. The "
                  "2 mm margin is illustrative, not a measured error. Cities and levels with none are left out.", "",
                  "| City | Level | Just under | Just over |", "| --- | ---: | ---: | ---: |"]
        lines += [f"| {r['city']} | {r['level_mm']:g} mm | {r['just_under']} | {r['just_over']} |" for r in near]
    pair = extremes.trigger_disagreement(con, now_utc=generated_at)
    if pair:
        a, b = pair["city_a"], pair["city_b"]
        lines += ["", f"### Same level, nearby places: {a} and {b}", "",
                  f"{pair['days']} completed days with a total for both. A day reaching a level in only one place "
                  "illustrates basis risk: a trigger read at one point can differ from another nearby. These are two "
                  "model points, not gauges, and a short window.", "",
                  f"| Level | Both | {a} only | {b} only |", "| ---: | ---: | ---: | ---: |"]
        lines += [f"| {r['level_mm']:g} mm+ | {r['both']} | {r['only_a']} | {r['only_b']} |" for r in pair["levels"]]
    gusty = extremes.wind_trigger_counts(con, now_utc=generated_at)
    if gusty:
        levels = list(gusty[0]["at_or_above"])
        lines += ["", "## Wind trigger levels", "",
                  "Completed days whose peak hourly wind speed reached each level. Levels are illustrative, not "
                  "contract terms. This is modelled wind speed in a short window, not measured gusts, payout events "
                  "or probabilities.", "",
                  "| City | Completed days | " + " | ".join(f"{level:g} km/h+" for level in levels) + " | Highest peak (km/h) |",
                  "| --- | ---: | " + " | ".join("---:" for _ in levels) + " | ---: |"]
        lines += [f"| {r['city']} | {r['days']} | " + " | ".join(str(r["at_or_above"][level]) for level in levels)
                  + f" | {r['highest_kmh']} |" for r in gusty]
    wind_pair = extremes.wind_trigger_disagreement(con, now_utc=generated_at)
    if wind_pair:
        a, b = wind_pair["city_a"], wind_pair["city_b"]
        lines += ["", f"### Same wind level, nearby places: {a} and {b}", "",
                  f"{wind_pair['days']} completed days with a peak for both. A day reaching a level in only one place "
                  "illustrates basis risk. Modelled wind at two points, not measured gusts.", "",
                  f"| Level | Both | {a} only | {b} only |", "| ---: | ---: | ---: | ---: |"]
        lines += [f"| {r['level_kmh']:g} km/h+ | {r['both']} | {r['only_a']} | {r['only_b']} |" for r in wind_pair["levels"]]
    cold = extremes.freeze_trigger_counts(con, now_utc=generated_at)
    if cold:
        levels = list(cold[0]["at_or_below"])
        lines += ["", "## Cold trigger levels", "",
                  "Completed days whose minimum temperature was at or below each level. Levels are illustrative, not "
                  "contract terms. Modelled temperature in a short window, not station readings, payout events or "
                  "probabilities.", "",
                  "| City | Completed days | " + " | ".join(f"{level:g} C or colder" for level in levels) + " | Lowest minimum (C) |",
                  "| --- | ---: | " + " | ".join("---:" for _ in levels) + " | ---: |"]
        lines += [f"| {r['city']} | {r['days']} | " + " | ".join(str(r["at_or_below"][level]) for level in levels)
                  + f" | {r['lowest_c']} |" for r in cold]
    cold_pair = extremes.freeze_trigger_disagreement(con, now_utc=generated_at)
    if cold_pair:
        a, b = cold_pair["city_a"], cold_pair["city_b"]
        lines += ["", f"## Same cold level, nearby places: {a} and {b}", "",
                  f"{cold_pair['days']} completed days with a minimum for both. A level counts when the day's minimum "
                  "is at or below it. A day reaching it in only one place illustrates basis risk. Levels are "
                  "illustrative, not contract terms. Modelled temperature at two points, not station readings.", "",
                  f"| Level | Both | {a} only | {b} only |", "| ---: | ---: | ---: | ---: |"]
        lines += [f"| {r['level_c']:g} C or colder | {r['both']} | {r['only_a']} | {r['only_b']} |" for r in cold_pair["levels"]]
    icy = extremes.rain_then_freeze(con, now_utc=generated_at)
    if icy:
        lines += ["", "## Wet day followed by a freeze", "",
                  "Consecutive completed days where the first had at least 1 mm of precipitation and the next had a "
                  "minimum at or below 0 C. A screen for possible icy mornings, for example before looking at falls or "
                  "missed appointments. It does not observe ice, and the hourly order and ground conditions are not "
                  "considered. Model output.", "",
                  "| City | Day pairs checked | Wet first days | Followed by a freeze | Latest freeze morning |",
                  "| --- | ---: | ---: | ---: | --- |"]
        lines += [f"| {r['city']} | {r['pairs']} | {r['wet_first_days']} | {r['then_freeze']} | {r['latest'] or '-'} |"
                  for r in icy]
    hdd = extremes.hdd_index_windows(con, now_utc=generated_at)
    if hdd:
        lines += ["", "## 14-day heating degree day index", "",
                  "Heating degree days (base 18 C) added over every run of 14 consecutive completed days, the way a "
                  "weather-derivative style index would be. It shows the range a strike would sit in. Windows overlap, "
                  "the stored period is short and this is model output, so it is not a climate history or a price.", "",
                  "![14-day heating degree day total by city](hdd_index.png)", "",
                  "| City | Windows | Lowest | Median | Highest | Latest | Latest window ends |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | --- |"]
        lines += [f"| {r['city']} | {r['windows']} | {r['lowest']} | {r['median']} | {r['highest']} | {r['latest']} | "
                  f"{r['latest_end']} |" for r in hdd]
    spread = extremes.hdd_index_spread(con, now_utc=generated_at)
    if spread:
        lines += ["", f"### Same index, nearby places: {spread['city_a']} minus {spread['city_b']}", "",
                  f"Difference in the {spread['days']}-day heating degree day total over {spread['windows']} shared "
                  "windows. A contract settled on one point leaves this gap for someone at the other. Overlapping "
                  "windows of model output, not station readings.", "",
                  "| Mean difference | Lowest | Highest | Latest | Latest window ends |",
                  "| ---: | ---: | ---: | ---: | --- |",
                  f"| {spread['mean']} | {spread['lowest']} | {spread['highest']} | {spread['latest']} | "
                  f"{spread['latest_end']} |"]
    severe = extremes.severe_days(con, now_utc=generated_at)[:8]
    lines += ["", "## Severe-weather days", "",
              "![Daily peak wind by city](wind_by_city.png)", "",
              f"Daily rain >= {extremes.HEAVY_RAIN_MM:g} mm or wind >= "
              f"{extremes.STRONG_WIND_KMH:g} km/h. Illustrative thresholds, not official "
              "weather alerts. Values are Open-Meteo model output in mm and km/h per "
              "city-local day, not gauge observations; a day still in progress includes "
              "forecast hours."]
    if severe:
        lines += ["", "| city | day | precip mm | max wind km/h | why | day status |",
                  "| --- | --- | ---: | ---: | --- | --- |"]
        for a in severe:
            lines.append(f"| {a['city']} | {a['day']} | {a['precip_mm']} | "
                         f"{a['max_wind_kmh']} | {a['reasons']} | {a['status']} |")
    else:
        lines += ["", "None in the current window."]
    lines += [
        "",
        "![Average temperature by city](avg_temp_by_city.png)",
        "",
        "Data: [Open-Meteo](https://open-meteo.com/) hourly forecast API "
        "(past days are model `past_days` output, not observations).",
        "",
    ]
    return "\n".join(lines)


def plot_avg_temp(con, out_path, today: dt.date | None = None) -> bool:
    rows = con.execute(
        "SELECT day, city, avg_temp_c FROM mart_daily_city ORDER BY day"
    ).fetchall()
    if not rows:
        return False
    today = today or dt.date.today()
    last_day = rows[-1][0]
    by_city: dict[str, list] = {}
    for day, city, temp in rows:
        by_city.setdefault(city, []).append((day, temp))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for city, points in by_city.items():
        ax.plot([p[0] for p in points], [p[1] for p in points], marker="o",
                markersize=3, label=city)
    if today <= last_day:
        # Convert to datetimes before shifting by half a day. A date drops
        # the sub-day portion of a timedelta, collapsing a one-day band.
        left = dt.datetime.combine(today, dt.time.min) - dt.timedelta(hours=12)
        right = dt.datetime.combine(last_day, dt.time.min) + dt.timedelta(hours=12)
        ax.axvspan(left, right, color="grey", alpha=0.18, label="Includes forecast hours")
    ax.set_title("Average daily temperature by city (Open-Meteo forecast model data)\n"
                 "past days are model past_days output, not ground-station observations",
                 fontsize=11)
    ax.set_ylabel("deg C")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return True


def _plot_daily_bars(con, column: str, out_path, ylabel: str, title: str,
                     now_utc: dt.datetime | None = None, ref_line: float | None = None,
                     ref_label: str = "") -> bool:
    """Grouped daily bars per city for one mart column. Days still in progress
    for a city (they include forecast hours) are hatched and lighter so they are
    not read as observed totals. Model output."""
    from .extremes import day_status

    rows = con.execute(
        f"SELECT day, city, {column} FROM mart_daily_city ORDER BY day, city").fetchall()
    if not rows:
        return False
    days = sorted({r[0] for r in rows})
    cities = sorted({r[1] for r in rows})
    val = {(r[0], r[1]): r[2] or 0.0 for r in rows}
    width = 0.8 / len(cities)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    seen = set()
    for ci, city in enumerate(cities):
        color = f"C{ci}"
        for di, day in enumerate(days):
            if (day, city) not in val:
                continue
            partial = day_status(city, day, now_utc) != "complete"
            ax.bar(di + ci * width, val[(day, city)], width, color=color,
                   alpha=0.45 if partial else 1.0, hatch="//" if partial else None,
                   edgecolor="grey" if partial else color,
                   label=city if city not in seen else None)
            seen.add(city)
    if ref_line is not None:
        ax.axhline(ref_line, color="black", linestyle="--", linewidth=1, label=ref_label)
    ax.set_xticks([i + 0.4 - width / 2 for i in range(len(days))])
    ax.set_xticklabels([str(d)[5:] for d in days], rotation=60, fontsize=7)
    ax.legend(fontsize=8, framealpha=1)
    ax.set_ylabel(ylabel)
    ax.set_title(title + "\nhatched = day in progress, includes forecast hours", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return True


def plot_precip(con, out_path, now_utc: dt.datetime | None = None) -> bool:
    """Daily precipitation per city (mm, model output)."""
    return _plot_daily_bars(con, "total_precip_mm", out_path, "mm per city-local day",
                            "Daily precipitation by city (Open-Meteo model output)", now_utc)


def plot_wind(con, out_path, now_utc: dt.datetime | None = None) -> bool:
    """Daily peak wind per city (km/h, model output) with the illustrative
    strong-wind threshold as a reference line (not an official alert level)."""
    from .extremes import STRONG_WIND_KMH
    return _plot_daily_bars(con, "max_wind_kmh", out_path, "peak km/h per city-local day",
                            "Daily peak wind by city (Open-Meteo model output)", now_utc,
                            ref_line=STRONG_WIND_KMH,
                            ref_label=f"{STRONG_WIND_KMH:g} km/h (illustrative, not an alert)")


def plot_temp_range(con, out_path, now_utc: dt.datetime | None = None) -> bool:
    """Daily min-max temperature band and mean line per city (deg C, model
    output). Days still in progress include forecast hours, so their mean
    marker is hollow and the band is not to be read as an observed range."""
    from .extremes import day_status

    rows = con.execute(
        "SELECT city, day, min_temp_c, avg_temp_c, max_temp_c FROM mart_daily_city "
        "ORDER BY city, day").fetchall()
    if not rows:
        return False
    cities = sorted({r[0] for r in rows})
    fig, axes = plt.subplots(len(cities), 1, figsize=(9, 2.2 * len(cities)), sharex=True,
                             squeeze=False)
    for ax, city in zip(axes[:, 0], cities):
        pts = [r for r in rows if r[0] == city]
        x = list(range(len(pts)))
        ax.fill_between(x, [p[2] for p in pts], [p[4] for p in pts], alpha=0.25)
        ax.plot(x, [p[3] for p in pts], color="C0", linewidth=1)
        for i, p in enumerate(pts):
            partial = day_status(city, p[1], now_utc) != "complete"
            ax.plot(i, p[3], "o", markersize=4, color="C0",
                    markerfacecolor="white" if partial else "C0")
        ax.set_ylabel(city, fontsize=8)
        ax.grid(alpha=0.3)
    days = [r[1] for r in rows if r[0] == cities[0]]
    axes[-1, 0].set_xticks(range(len(days)))
    axes[-1, 0].set_xticklabels([str(d)[5:] for d in days], rotation=60, fontsize=7)
    axes[0, 0].set_title("Daily min-max and mean temperature, deg C (Open-Meteo model output)\n"
                         "hollow marker = day in progress, includes forecast hours", fontsize=10)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return True
