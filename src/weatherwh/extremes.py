"""Severe-weather days from the daily mart: heavy rain and strong wind.

Thresholds are illustrative (not official warning criteria). Useful as a
disruption signal, e.g. days when claims-heavy facilities or travel are
likely affected. Informational only.
"""
from __future__ import annotations

import calendar
import datetime as dt
from zoneinfo import ZoneInfo

HEAVY_RAIN_MM = 10.0
STRONG_WIND_KMH = 50.0


def severe_days(con, rain_mm: float = HEAVY_RAIN_MM, wind_kmh: float = STRONG_WIND_KMH,
                now_utc: dt.datetime | None = None) -> list[dict]:
    """City-days at or over either threshold, newest first, then city."""
    rows = con.execute(
        "SELECT city, day, total_precip_mm, max_wind_kmh FROM mart_daily_city "
        "WHERE total_precip_mm >= ? OR max_wind_kmh >= ? ORDER BY day DESC, city",
        [rain_mm, wind_kmh],
    ).fetchall()
    out = []
    for city, day, precip, wind in rows:
        reasons = []
        if precip is not None and precip >= rain_mm:
            reasons.append("heavy rain")
        if wind is not None and wind >= wind_kmh:
            reasons.append("strong wind")
        out.append({"city": city, "day": day, "precip_mm": precip,
                    "max_wind_kmh": wind, "reasons": " + ".join(reasons),
                    "status": day_status(city, day, now_utc)})
    return out


def precip_by_city(con, completed_as_of: dt.datetime | None = None) -> list[tuple]:
    """(city, total precipitation mm, wet days) over the mart, wettest first.
    A wet day has at least 1 mm. With completed_as_of, only city-local days
    that had ended by then count, and each row also carries the number of days
    counted and the first and last of them."""
    if completed_as_of is None:
        return con.execute(
            "SELECT city, round(sum(total_precip_mm), 1), "
            "count(*) FILTER (WHERE total_precip_mm >= 1) "
            "FROM mart_daily_city GROUP BY city ORDER BY 2 DESC, city"
        ).fetchall()
    per: dict[str, list] = {}
    for city, day, mm in con.execute(
            "SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall():
        if mm is not None and day_status(city, day, completed_as_of) == "complete":
            per.setdefault(city, []).append((day, mm))
    out = [(city, round(sum(mm for _, mm in v), 1), sum(mm >= 1 for _, mm in v), len(v), v[0][0], v[-1][0])
           for city, v in per.items()]
    return sorted(out, key=lambda r: (-r[1], r[0]))


def city_today(city: str, now_utc: dt.datetime | None = None) -> dt.date:
    """Today's date in the city's own timezone (the warehouse's day boundary)."""
    from .config import CITIES
    tz = next((c.timezone for c in CITIES if c.name == city), "UTC")
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    return now_utc.astimezone(ZoneInfo(tz)).date()


def day_status(city: str, day, now_utc: dt.datetime | None = None) -> str:
    """'complete' for city-local days that have ended; otherwise the day is
    still in progress and its totals include forecast hours."""
    return "complete" if day < city_today(city, now_utc) else "in progress (includes forecast hours)"


DRY_DAY_MM = 1.0  # same cut-off as the dashboard dry streaks and claims_link.WET_MM


def longest_dry_streaks(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Longest run of consecutive complete days under DRY_DAY_MM total
    precipitation, per city (model output; in-progress days are excluded and a
    missing day ends a run). Ties keep the earliest run. Sorted by length then
    city. The 1 mm cutoff is the same illustrative one the dashboard uses, not a standard."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    best: dict[str, dict] = {}
    cur: dict[str, dict] = {}
    for city, day, precip in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        run = cur.get(city)
        dry = precip is not None and precip < DRY_DAY_MM
        if dry and run and day == run["end"] + dt.timedelta(days=1):
            run["end"], run["days"] = day, run["days"] + 1
        elif dry:
            run = cur[city] = {"city": city, "start": day, "end": day, "days": 1}
        else:
            cur.pop(city, None)
            continue
        if city not in best or run["days"] > best[city]["days"]:
            best[city] = dict(run)
    return sorted(best.values(), key=lambda r: (-r["days"], r["city"]))


def freeze_thaw_days(con, threshold_c: float = 0.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Ended days per city whose low was at or below threshold_c and whose high
    was above it, with the number of days checked. In-progress days are
    excluded, as are days with a missing low or high (counted separately).
    `wet_days` is the subset with at least DRY_DAY_MM of precipitation that day
    (the order of rain and freeze within the day is not checked). Model
    output; a plain screen, not a measure of damage."""
    out: dict[str, dict] = {}
    for city, day, low, high, precip in con.execute(
            "SELECT city, day, min_temp_c, max_temp_c, total_precip_mm FROM mart_daily_city "
            "ORDER BY city, day").fetchall():
        if day_status(city, day, now_utc) != "complete":
            continue
        c = out.setdefault(city, {"city": city, "days": 0, "freeze_thaw_days": 0, "wet_days": 0,
                                  "skipped": 0, "latest": None})
        if low is None or high is None:
            c["skipped"] += 1
            continue
        c["days"] += 1
        if low <= threshold_c < high:
            c["freeze_thaw_days"] += 1
            c["latest"] = day
            if precip is not None and precip >= DRY_DAY_MM:
                c["wet_days"] += 1
    return sorted(out.values(), key=lambda r: (-r["freeze_thaw_days"], r["city"]))


def longest_freeze_streaks(con, threshold_c: float = 0.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Longest run of consecutive complete days with min_temp_c at or below
    threshold_c, per city (model output; in-progress days are excluded and a
    missing day ends a run). Ties keep the earliest run. Sorted by length then
    city. The default 0 C matches the freeze default: a plain threshold, not
    an official cold-snap or frost definition."""
    rows = con.execute("SELECT city, day, min_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    best: dict[str, dict] = {}
    cur: dict[str, dict] = {}
    for city, day, min_temp in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        run = cur.get(city)
        cold = min_temp is not None and min_temp <= threshold_c
        if cold and run and day == run["end"] + dt.timedelta(days=1):
            run["end"], run["days"] = day, run["days"] + 1
        elif cold:
            run = cur[city] = {"city": city, "start": day, "end": day, "days": 1}
        else:
            cur.pop(city, None)
            continue
        if city not in best or run["days"] > best[city]["days"]:
            best[city] = dict(run)
    return sorted(best.values(), key=lambda r: (-r["days"], r["city"]))


def longest_hot_streaks(con, threshold_c: float = 30.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Longest run of consecutive complete days with max_temp_c at or above
    threshold_c, per city (model output; in-progress days are excluded and a
    missing day ends a run). Ties keep the earliest run. Sorted by length then
    city. The default 30 C matches the hotdays default: a plain threshold, not
    an official heat-wave definition (those also need duration and often a
    heat index)."""
    rows = con.execute("SELECT city, day, max_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    best: dict[str, dict] = {}
    cur: dict[str, dict] = {}
    for city, day, max_temp in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        run = cur.get(city)
        hot = max_temp is not None and max_temp >= threshold_c
        if hot and run and day == run["end"] + dt.timedelta(days=1):
            run["end"], run["days"] = day, run["days"] + 1
        elif hot:
            run = cur[city] = {"city": city, "start": day, "end": day, "days": 1}
        else:
            cur.pop(city, None)
            continue
        if city not in best or run["days"] > best[city]["days"]:
            best[city] = dict(run)
    return sorted(best.values(), key=lambda r: (-r["days"], r["city"]))


def temp_volatility(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city, the spread of day-to-day changes in average temperature:
    population standard deviation of the change between consecutive complete
    days (a missing day breaks the pair), plus the number of pairs used.
    Complements `swings`, which lists the largest single changes; this is a
    per-city summary of how jumpy the daily average is. Cities with fewer
    than two pairs are skipped. Model output over a short window: it describes
    this window, not the city's climate."""
    import statistics
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    diffs: dict[str, list[float]] = {}
    prev: dict[str, tuple] = {}
    for city, day, avg in rows:
        if day_status(city, day, now_utc) != "complete" or avg is None:
            prev.pop(city, None)
            continue
        last = prev.get(city)
        if last and day == last[0] + dt.timedelta(days=1):
            diffs.setdefault(city, []).append(avg - last[1])
        prev[city] = (day, avg)
    out = [{"city": city, "pairs": len(ds), "volatility_c": round(statistics.pstdev(ds), 3)}
           for city, ds in diffs.items() if len(ds) >= 2]
    return sorted(out, key=lambda r: (-r["volatility_c"], r["city"]))


def longest_wet_streaks(con, wet_mm: float = 1.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Longest run of consecutive complete days with total precipitation at or
    above wet_mm, per city (model output; in-progress days are excluded and a
    missing day ends a run). Ties keep the earliest run. Sorted by length then
    city. Mirror of the dry-streak view; the 1 mm default matches the wetdays
    default and is an illustrative cutoff, not a standard."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    best: dict[str, dict] = {}
    cur: dict[str, dict] = {}
    for city, day, precip in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        run = cur.get(city)
        wet = precip is not None and precip >= wet_mm
        if wet and run and day == run["end"] + dt.timedelta(days=1):
            run["end"], run["days"] = day, run["days"] + 1
        elif wet:
            run = cur[city] = {"city": city, "start": day, "end": day, "days": 1}
        else:
            cur.pop(city, None)
            continue
        if city not in best or run["days"] > best[city]["days"]:
            best[city] = dict(run)
    return sorted(best.values(), key=lambda r: (-r["days"], r["city"]))


def window_halves(con, min_days: int = 8, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city, mean average temperature in the first and second half of the
    complete days in the window, and the change (second minus first). With an
    odd count the middle day is left out. Cities with fewer than min_days
    complete days are skipped. A crude drift screen over a short window: it
    follows the season as much as any local change, and it is not a trend test.
    Model output. Sorted by absolute change, then city."""
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    per: dict[str, list[float]] = {}
    for city, day, avg in rows:
        if avg is not None and day_status(city, day, now_utc) == "complete":
            per.setdefault(city, []).append(avg)
    out = []
    for city, vals in per.items():
        if len(vals) < min_days:
            continue
        h = len(vals) // 2
        first, second = sum(vals[:h]) / h, sum(vals[-h:]) / h
        out.append({"city": city, "days": len(vals), "first_half_c": round(first, 2),
                    "second_half_c": round(second, 2), "change_c": round(second - first, 2)})
    return sorted(out, key=lambda r: (-abs(r["change_c"]), r["city"]))


def biggest_temp_swings(con, n: int = 5, now_utc: dt.datetime | None = None) -> list[dict]:
    """Largest day-to-day changes in average temperature between consecutive
    complete days (a missing day breaks the pair, in-progress days are
    excluded). Sorted by absolute change, then city, then day. Model output;
    descriptive only, no threshold involved."""
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    out = []
    prev: dict[str, tuple] = {}
    for city, day, temp in rows:
        if temp is None or day_status(city, day, now_utc) != "complete":
            prev.pop(city, None)
            continue
        p = prev.get(city)
        if p and day - p[0] == dt.timedelta(days=1):
            out.append({"city": city, "day": day, "change_c": round(temp - p[1], 2)})
        prev[city] = (day, temp)
    out.sort(key=lambda r: (-abs(r["change_c"]), r["city"], r["day"]))
    return out[:n]


def wettest_3day_windows(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city, the three consecutive complete days with the most total rain.
    A window needs three calendar-consecutive observed days (a missing day
    breaks it; in-progress days are excluded); cities with no such window are
    omitted. Ties keep the earliest window. Sorted by rain, then city. Model
    output; descriptive only, no threshold."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city ORDER BY city, day").fetchall()
    one = dt.timedelta(days=1)
    seq: dict[str, list] = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) == "complete":
            seq.setdefault(city, []).append((day, mm or 0.0))
    out = []
    for city, days in seq.items():
        best = None
        for i in range(len(days) - 2):
            a, b, c = days[i:i + 3]
            if b[0] - a[0] != one or c[0] - b[0] != one:
                continue
            total = round(a[1] + b[1] + c[1], 1)
            if best is None or total > best["total_mm"]:
                best = {"city": city, "start": a[0], "end": c[0], "total_mm": total}
        if best:
            out.append(best)
    return sorted(out, key=lambda r: (-r["total_mm"], r["city"]))


def windiest_days(con, n: int = 5, now_utc: dt.datetime | None = None) -> list[dict]:
    """The n complete city-days with the highest peak wind (max hourly wind
    speed, km/h). In-progress days are excluded because they include forecast
    hours. Sorted by wind, then city, then day. Model output; descriptive only,
    no threshold."""
    rows = con.execute("SELECT city, day, max_wind_kmh FROM mart_daily_city WHERE max_wind_kmh IS NOT NULL").fetchall()
    done = [{"city": c, "day": d, "max_wind_kmh": w} for c, d, w in rows if day_status(c, d, now_utc) == "complete"]
    done.sort(key=lambda r: (-r["max_wind_kmh"], r["city"], r["day"]))
    return done[:n]


def wind_trigger_counts(con, triggers_kmh: tuple[float, ...] = (25.0, 35.0, 45.0),
                        now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose peak hourly wind speed is at or above each
    trigger level, the complete days counted and the highest peak. The wind
    counterpart of rain_trigger_counts, as a parametric-insurance design
    question would ask it. Levels are illustrative, not contract terms. Model
    wind speed, not measured gusts. Sorted by city."""
    rows = con.execute("SELECT city, day, max_wind_kmh FROM mart_daily_city WHERE max_wind_kmh IS NOT NULL").fetchall()
    peaks: dict[str, list[float]] = {}
    for city, day, kmh in rows:
        if day_status(city, day, now_utc) == "complete":
            peaks.setdefault(city, []).append(kmh)
    return [{"city": city, "days": len(v), "highest_kmh": round(max(v), 1),
             "at_or_above": {level: sum(x >= level for x in v) for level in triggers_kmh}}
            for city, v in sorted(peaks.items())]


def wind_trigger_disagreement(con, city_a: str = "Newark", city_b: str = "New York",
                              triggers_kmh: tuple[float, ...] = (25.0, 35.0, 45.0),
                              now_utc: dt.datetime | None = None) -> dict | None:
    """For two nearby places, on days complete and with a peak wind in both: how
    often each wind level is reached in both, only in city_a or only in city_b.
    The wind counterpart of trigger_disagreement. Model wind at two points, not
    measured gusts. None when the two share no such day."""
    rows = con.execute("SELECT city, day, max_wind_kmh FROM mart_daily_city "
                       "WHERE max_wind_kmh IS NOT NULL AND city IN (?, ?)", [city_a, city_b]).fetchall()
    peaks: dict = {}
    for city, day, kmh in rows:
        if day_status(city, day, now_utc) == "complete":
            peaks.setdefault(day, {})[city] = kmh
    pairs = [(v[city_a], v[city_b]) for v in peaks.values() if city_a in v and city_b in v]
    if not pairs:
        return None
    return {"city_a": city_a, "city_b": city_b, "days": len(pairs),
            "levels": [{"level_kmh": level,
                        "both": sum(a >= level and b >= level for a, b in pairs),
                        "only_a": sum(a >= level > b for a, b in pairs),
                        "only_b": sum(b >= level > a for a, b in pairs)} for level in triggers_kmh]}


def widest_temp_range_days(con, n: int = 5, now_utc: dt.datetime | None = None) -> list[dict]:
    """The n complete city-days with the largest spread between the day's
    highest and lowest hourly temperature (C). In-progress days are excluded
    because they include forecast hours. Sorted by range, then city, then day.
    Model output; descriptive only, no threshold."""
    rows = con.execute("SELECT city, day, min_temp_c, max_temp_c FROM mart_daily_city "
                       "WHERE min_temp_c IS NOT NULL AND max_temp_c IS NOT NULL").fetchall()
    done = [{"city": c, "day": d, "min_c": lo, "max_c": hi, "range_c": round(hi - lo, 2)}
            for c, d, lo, hi in rows if day_status(c, d, now_utc) == "complete"]
    done.sort(key=lambda r: (-r["range_c"], r["city"], r["day"]))
    return done[:n]


def hottest_days(con, n: int = 5, now_utc: dt.datetime | None = None) -> list[dict]:
    """The n complete city-days with the highest hourly temperature (C).
    In-progress days are excluded because they include forecast hours. Sorted
    by maximum temperature (highest first), then city, then day. Model
    output; descriptive only, not a heat index or heat-alert definition."""
    rows = con.execute("SELECT city, day, max_temp_c FROM mart_daily_city WHERE max_temp_c IS NOT NULL").fetchall()
    done = [{"city": c, "day": d, "max_temp_c": t} for c, d, t in rows if day_status(c, d, now_utc) == "complete"]
    done.sort(key=lambda r: (-r["max_temp_c"], r["city"], r["day"]))
    return done[:n]


def coldest_days(con, n: int = 5, now_utc: dt.datetime | None = None) -> list[dict]:
    """The n complete city-days with the lowest hourly temperature (C).
    In-progress days are excluded because they include forecast hours. Sorted
    by minimum temperature, then city, then day. Model output; descriptive
    only, no frost or cold-snap threshold."""
    rows = con.execute("SELECT city, day, min_temp_c FROM mart_daily_city WHERE min_temp_c IS NOT NULL").fetchall()
    done = [{"city": c, "day": d, "min_temp_c": t} for c, d, t in rows if day_status(c, d, now_utc) == "complete"]
    done.sort(key=lambda r: (r["min_temp_c"], r["city"], r["day"]))
    return done[:n]


def freezing_days(con, threshold_c: float = 0.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose lowest hourly temperature is at or below
    threshold_c, the complete days counted, and the share. A simple cold
    exposure count (for example for cold-weather claim or clinic demand
    studies). In-progress days and days without a minimum are excluded. Model
    output; 0 C is a plain default, not an official frost definition. Sorted by
    freezing days (most first), then city."""
    rows = con.execute("SELECT city, day, min_temp_c FROM mart_daily_city WHERE min_temp_c IS NOT NULL").fetchall()
    agg: dict[str, list[int]] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault(city, [0, 0])
        a[0] += t <= threshold_c
        a[1] += 1
    out = [{"city": c, "freezing_days": f, "days": n, "share": round(f / n, 4)} for c, (f, n) in agg.items()]
    out.sort(key=lambda r: (-r["freezing_days"], r["city"]))
    return out


def hot_days(con, threshold_c: float = 30.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose highest hourly temperature is at or above
    threshold_c, the complete days counted and the share. A simple heat exposure
    count (for example for heat-related claim or clinic demand studies). 30 C is
    a plain default, not an official heat-alert definition, and hourly model
    temperature is not a heat index. In-progress days and days without a
    maximum are excluded. Sorted by hot days (most first), then city."""
    rows = con.execute("SELECT city, day, max_temp_c FROM mart_daily_city WHERE max_temp_c IS NOT NULL").fetchall()
    agg: dict[str, list[int]] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault(city, [0, 0])
        a[0] += t >= threshold_c
        a[1] += 1
    out = [{"city": c, "hot_days": h, "days": n, "share": round(h / n, 4)} for c, (h, n) in agg.items()]
    out.sort(key=lambda r: (-r["hot_days"], r["city"]))
    return out


def windy_days(con, threshold_kmh: float = STRONG_WIND_KMH, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose highest hourly wind speed is at or above
    threshold_kmh, the complete days counted and the share. 50 km/h is the
    same plain default the severe-day view uses, not an official wind-warning
    definition; hourly model wind is not a gust measurement. In-progress days
    and days without a wind maximum are excluded. Sorted by windy days (most
    first), then city."""
    rows = con.execute("SELECT city, day, max_wind_kmh FROM mart_daily_city WHERE max_wind_kmh IS NOT NULL").fetchall()
    agg: dict[str, list[int]] = {}
    for city, day, w in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault(city, [0, 0])
        a[0] += w >= threshold_kmh
        a[1] += 1
    out = [{"city": c, "windy_days": h, "days": n, "share": round(h / n, 4)} for c, (h, n) in agg.items()]
    out.sort(key=lambda r: (-r["windy_days"], r["city"]))
    return out


def rain_trigger_counts(con, triggers_mm: tuple[float, ...] = (10.0, 25.0, 50.0),
                        now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose rain total is at or above each trigger
    level, plus the complete days counted and the wettest total. Shows how the
    choice of trigger changes the count, as a parametric-insurance style
    design question would. Levels are illustrative, not contract terms, and a
    short window of model output says nothing about how often a level is
    reached in general. In-progress days and days without a total are
    excluded. Sorted by city."""
    days = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city "
                       "WHERE total_precip_mm IS NOT NULL").fetchall()
    totals: dict[str, list[float]] = {}
    for city, day, mm in days:
        if day_status(city, day, now_utc) == "complete":
            totals.setdefault(city, []).append(mm)
    return [{"city": city, "days": len(values), "wettest_mm": round(max(values), 1),
             "at_or_above": {level: sum(v >= level for v in values) for level in triggers_mm}}
            for city, values in sorted(totals.items())]


def rain_near_misses(con, triggers_mm: tuple[float, ...] = (10.0, 25.0, 50.0), within_mm: float = 2.0,
                     now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city and trigger level: complete days that fell short of the level by
    `within_mm` or less, and days that reached it by less than `within_mm`. Both
    groups would change sides with a difference of about that size, so they show
    how sensitive a trigger count is. `within_mm` is an illustrative margin, not
    a measured error for this data. Sorted by city, then level."""
    if not within_mm > 0:
        raise ValueError("within_mm must be positive")
    days = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city "
                       "WHERE total_precip_mm IS NOT NULL").fetchall()
    totals: dict[str, list[float]] = {}
    for city, day, mm in days:
        if day_status(city, day, now_utc) == "complete":
            totals.setdefault(city, []).append(round(mm, 6))     # summed hours carry float dust
    return [{"city": city, "level_mm": level,
             "just_under": sum(level - within_mm <= v < level for v in values),
             "just_over": sum(level <= v < level + within_mm for v in values)}
            for city, values in sorted(totals.items()) for level in triggers_mm]


def freeze_trigger_counts(con, triggers_c: tuple[float, ...] = (0.0, -5.0, -10.0),
                          now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days whose minimum temperature is at or below each
    cold level, the complete days counted and the lowest minimum. The cold
    counterpart of wind_trigger_counts. Levels are illustrative, not contract
    terms. Model temperature, not station readings. Sorted by city."""
    rows = con.execute("SELECT city, day, min_temp_c FROM mart_daily_city WHERE min_temp_c IS NOT NULL").fetchall()
    lows: dict[str, list[float]] = {}
    for city, day, c in rows:
        if day_status(city, day, now_utc) == "complete":
            lows.setdefault(city, []).append(c)
    return [{"city": city, "days": len(v), "lowest_c": round(min(v), 1),
             "at_or_below": {level: sum(x <= level for x in v) for level in triggers_c}}
            for city, v in sorted(lows.items())]


def freeze_trigger_disagreement(con, city_a: str = "Newark", city_b: str = "New York",
                                triggers_c: tuple[float, ...] = (0.0, -5.0, -10.0),
                                now_utc: dt.datetime | None = None) -> dict | None:
    """For two nearby places, on days complete and with a minimum temperature in
    both: how often each cold level (minimum at or below it) is reached in both,
    only in city_a or only in city_b. The cold counterpart of
    trigger_disagreement. Model temperature at two points, not station readings.
    None when the two share no such day."""
    rows = con.execute("SELECT city, day, min_temp_c FROM mart_daily_city "
                       "WHERE min_temp_c IS NOT NULL AND city IN (?, ?)", [city_a, city_b]).fetchall()
    lows: dict = {}
    for city, day, c in rows:
        if day_status(city, day, now_utc) == "complete":
            lows.setdefault(day, {})[city] = c
    pairs = [(v[city_a], v[city_b]) for v in lows.values() if city_a in v and city_b in v]
    if not pairs:
        return None
    return {"city_a": city_a, "city_b": city_b, "days": len(pairs),
            "levels": [{"level_c": level,
                        "both": sum(a <= level and b <= level for a, b in pairs),
                        "only_a": sum(a <= level < b for a, b in pairs),
                        "only_b": sum(b <= level < a for a, b in pairs)} for level in triggers_c]}


def trigger_disagreement(con, city_a: str = "Newark", city_b: str = "New York",
                         triggers_mm: tuple[float, ...] = (10.0, 25.0, 50.0),
                         now_utc: dt.datetime | None = None) -> dict | None:
    """For two nearby places, on days complete and with a rain total in both:
    how often each trigger level is reached in both, only in city_a or only in
    city_b. The one-sided days illustrate basis risk (a trigger read at one
    point can differ from what happened at another). Model output at two
    points, not gauge readings. None when the two share no such day."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city "
                       "WHERE total_precip_mm IS NOT NULL AND city IN (?, ?)", [city_a, city_b]).fetchall()
    totals: dict = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) == "complete":
            totals.setdefault(day, {})[city] = mm
    pairs = [(v[city_a], v[city_b]) for v in totals.values() if city_a in v and city_b in v]
    if not pairs:
        return None
    levels = [{"level_mm": level,
               "both": sum(a >= level and b >= level for a, b in pairs),
               "only_a": sum(a >= level > b for a, b in pairs),
               "only_b": sum(b >= level > a for a, b in pairs)} for level in triggers_mm]
    return {"city_a": city_a, "city_b": city_b, "days": len(pairs), "levels": levels}


def rain_then_freeze(con, wet_mm: float = 1.0, freeze_c: float = 0.0,
                     now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: pairs of consecutive calendar days, both complete, and how many
    had at least `wet_mm` of rain or melt on the first and a minimum at or below
    `freeze_c` on the next. A screen for possible icy mornings (for example
    before looking at fall-related visits or missed appointments). It does not
    observe ice: the order of hours and ground conditions are unknown."""
    rows = con.execute("SELECT city, day, total_precip_mm, min_temp_c FROM mart_daily_city").fetchall()
    days = {(c, d): (p, low) for c, d, p, low in rows if day_status(c, d, now_utc) == "complete"}
    out: dict[str, dict] = {}
    for (city, day), (rain, _low) in sorted(days.items()):
        following = days.get((city, day + dt.timedelta(days=1)))
        if following is None or rain is None or following[1] is None:
            continue
        r = out.setdefault(city, {"city": city, "pairs": 0, "wet_first_days": 0, "then_freeze": 0, "latest": None})
        r["pairs"] += 1
        if rain >= wet_mm:
            r["wet_first_days"] += 1
            if following[1] <= freeze_c:
                r["then_freeze"] += 1
                r["latest"] = day + dt.timedelta(days=1)
    return [out[c] for c in sorted(out)]


def wet_day_share(con, wet_mm: float = 1.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: complete days with at least `wet_mm` of model-output rain, the
    complete days counted and the share. The 1 mm default matches the dry-day
    cutoff used elsewhere (dry means under 1 mm/day); it is illustrative.
    In-progress days and days without a rain total are excluded. Sorted by wet
    share (highest first), then city."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city WHERE total_precip_mm IS NOT NULL").fetchall()
    agg: dict[str, list[int]] = {}
    for city, day, mm in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault(city, [0, 0])
        a[0] += mm >= wet_mm
        a[1] += 1
    out = [{"city": c, "wet_days": w, "days": n, "share": round(w / n, 4)} for c, (w, n) in agg.items()]
    out.sort(key=lambda r: (-r["share"], r["city"]))
    return out


def wet_intensity(con, wet_mm: float = 1.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: on complete days with at least `wet_mm` of model-output rain,
    the mean and largest daily total and the wet days counted. Complements
    wet_day_share (how often) with how much. Cities with no wet day are
    skipped. Model output, not gauge readings; with few wet days the mean is
    noisy. In-progress days and days without a rain total are excluded.
    Sorted by mean wet-day rain (largest first), then city."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city WHERE total_precip_mm IS NOT NULL").fetchall()
    agg: dict[str, list[float]] = {}
    for city, day, mm in rows:
        if mm >= wet_mm and day_status(city, day, now_utc) == "complete":
            agg.setdefault(city, []).append(mm)
    out = [{"city": c, "wet_days": len(v), "mean_mm": round(sum(v) / len(v), 2), "max_mm": round(max(v), 2)}
           for c, v in agg.items()]
    out.sort(key=lambda r: (-r["mean_mm"], r["city"]))
    return out


def latest_anomaly(con, min_days: int = 14, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: the latest complete day's average temperature against the
    mean and population standard deviation of that city's other complete
    days, as a z-score and the difference in C. Cities with fewer than
    min_days complete days (including the latest) or no spread are skipped.
    The window is short and spans a turning season, so this says how unusual
    the last day is within this window, not against climate normals. In-
    progress days and days without an average are excluded. Sorted by
    absolute z-score (largest first), then city."""
    import statistics
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city WHERE avg_temp_c IS NOT NULL ORDER BY city, day").fetchall()
    by: dict[str, list] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) == "complete":
            by.setdefault(city, []).append((day, t))
    out = []
    for city, pts in by.items():
        if len(pts) < max(2, min_days):
            continue
        day, last = pts[-1]
        rest = [t for _, t in pts[:-1]]
        sd = statistics.pstdev(rest)
        if sd == 0:
            continue
        mean = sum(rest) / len(rest)
        out.append({"city": city, "day": day.isoformat(), "avg_temp_c": round(last, 2), "window_mean_c": round(mean, 2),
                    "days_before_yesterday": (city_today(city, now_utc) - day).days - 1,
                    "diff_c": round(last - mean, 2), "z": round((last - mean) / sd, 2), "days": len(pts)})
    out.sort(key=lambda r: (-abs(r["z"]), r["city"]))
    return out


def temp_slope(con, min_days: int = 14, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: least-squares slope of the daily average temperature against
    day number over complete days, in C per day and C per week, with the days
    used. Cities with fewer than min_days complete days or no spread in day
    number are skipped. A short window in one season mostly measures the
    season turning, so this is a description of the window, not a climate
    trend. In-progress days and days without an average are excluded. Sorted
    by slope (largest first), then city."""
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city WHERE avg_temp_c IS NOT NULL").fetchall()
    by: dict[str, list] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) == "complete":
            by.setdefault(city, []).append((day.toordinal(), t))
    out = []
    for city, pts in by.items():
        n = len(pts)
        if n < min_days:
            continue
        mx = sum(x for x, _ in pts) / n
        my = sum(y for _, y in pts) / n
        sxx = sum((x - mx) ** 2 for x, _ in pts)
        if sxx == 0:
            continue
        b = sum((x - mx) * (y - my) for x, y in pts) / sxx
        out.append({"city": city, "days": n, "slope_c_per_day": round(b, 4), "slope_c_per_week": round(b * 7, 3)})
    out.sort(key=lambda r: (-r["slope_c_per_day"], r["city"]))
    return out


def mean_daily_range(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: mean and largest gap between the day's highest and lowest hourly
    model temperature over complete days, plus the days counted. A coarse
    day-night swing measure; hourly model output, not station readings.
    In-progress days and days missing either extreme are excluded. Sorted by
    mean range (largest first), then city."""
    rows = con.execute("SELECT city, day, min_temp_c, max_temp_c FROM mart_daily_city "
                       "WHERE min_temp_c IS NOT NULL AND max_temp_c IS NOT NULL").fetchall()
    agg: dict[str, list[float]] = {}
    for city, day, lo, hi in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        agg.setdefault(city, []).append(hi - lo)
    out = [{"city": c, "days": len(v), "mean_range_c": round(sum(v) / len(v), 2), "max_range_c": round(max(v), 2)}
           for c, v in agg.items()]
    out.sort(key=lambda r: (-r["mean_range_c"], r["city"]))
    return out


def degree_days(con, base_c: float = 18.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Heating and cooling degree days per city over complete days: heating is
    max(0, base - avg temp), cooling is max(0, avg temp - base), summed per day.
    The 18 C base is a common illustrative choice, not a standard for any
    particular use, so pass your own. Uses each day's average of hourly model
    temperatures, a coarse proxy. In-progress days and days without an average
    are excluded. Sorted by city."""
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city WHERE avg_temp_c IS NOT NULL").fetchall()
    agg: dict[str, dict] = {}
    for city, day, t in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault(city, {"city": city, "days": 0, "heating_dd": 0.0, "cooling_dd": 0.0})
        a["days"] += 1
        a["heating_dd"] += max(0.0, base_c - t)
        a["cooling_dd"] += max(0.0, t - base_c)
    out = [dict(a, heating_dd=round(a["heating_dd"], 1), cooling_dd=round(a["cooling_dd"], 1), base_c=base_c)
           for a in agg.values()]
    return sorted(out, key=lambda r: r["city"])


def hdd_index_series(con, days: int = 14, base_c: float = 18.0,
                     now_utc: dt.datetime | None = None) -> dict[str, list[tuple[dt.date, float]]]:
    """Per city: (window end date, heating degree day total) for every run of
    `days` consecutive complete days, in date order. A gap or an in-progress day
    breaks the run."""
    if days < 1:
        raise ValueError("days must be at least 1")
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    runs: dict[str, list] = {}
    totals: dict[str, list] = {}
    for city, day, temp in rows:
        run = runs.setdefault(city, [])
        if temp is None or day_status(city, day, now_utc) != "complete":
            run.clear()
            continue
        if run and day - run[-1][0] != dt.timedelta(days=1):
            run.clear()
        run.append((day, max(base_c - temp, 0.0)))
        if len(run) >= days:
            totals.setdefault(city, []).append((day, sum(h for _d, h in run[-days:])))
    return {city: totals[city] for city in sorted(totals)}


def hdd_index_windows(con, days: int = 14, base_c: float = 18.0, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: heating degree day totals over every run of `days` consecutive
    complete days, as a weather-derivative style index would add them up. Gives
    the lowest, median, highest and latest total. A gap or an in-progress day
    breaks the run. Windows overlap, so they are far from independent, and a
    short stored period is not a climate history. Cities without one full
    window are left out."""
    totals = hdd_index_series(con, days, base_c, now_utc)
    out = []
    for city, values in sorted(totals.items()):
        ordered = sorted(v for _d, v in values)
        mid = len(ordered) // 2
        median = ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2
        out.append({"city": city, "windows": len(values), "lowest": round(ordered[0], 1),
                    "median": round(median, 1), "highest": round(ordered[-1], 1),
                    "latest": round(values[-1][1], 1), "latest_end": values[-1][0]})
    return out


def hdd_index_spread(con, city_a: str = "Newark", city_b: str = "New York", days: int = 14,
                     base_c: float = 18.0, now_utc: dt.datetime | None = None) -> dict | None:
    """Difference (city_a minus city_b) between the two cities' heating degree
    day totals over the same runs of `days` consecutive days that are complete
    with a temperature in both. It shows how far an index read at one point can
    sit from a nearby one (location basis). Windows overlap and are model
    output, not station readings. None when no window is shared."""
    if days < 1:
        raise ValueError("days must be at least 1")
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city "
                       "WHERE avg_temp_c IS NOT NULL AND city IN (?, ?)", [city_a, city_b]).fetchall()
    by_day: dict = {}
    for city, day, temp in rows:
        if day_status(city, day, now_utc) == "complete":
            by_day.setdefault(day, {})[city] = max(base_c - temp, 0.0)
    shared = sorted(d for d, v in by_day.items() if city_a in v and city_b in v)
    gaps = []
    for i in range(days - 1, len(shared)):
        window = shared[i - days + 1:i + 1]
        if (window[-1] - window[0]).days != days - 1:
            continue
        gaps.append((window[-1], sum(by_day[d][city_a] - by_day[d][city_b] for d in window)))
    if not gaps:
        return None
    values = [g for _d, g in gaps]
    return {"city_a": city_a, "city_b": city_b, "days": days, "windows": len(gaps),
            "mean": round(sum(values) / len(values), 1), "lowest": round(min(values), 1),
            "highest": round(max(values), 1), "latest": round(values[-1], 1), "latest_end": gaps[-1][0]}


def monthly_summary(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city and calendar month: counts, mean temperature, rain and peak wind.

    A month is partial when fewer ended day rows appear than its calendar day
    count. This checks date coverage, not hourly completeness. Model output.
    """
    rows = con.execute("SELECT city, day, avg_temp_c, total_precip_mm, max_wind_kmh FROM mart_daily_city").fetchall()
    agg: dict[tuple, dict] = {}
    for city, day, t, mm, w in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        a = agg.setdefault((city, day.strftime("%Y-%m")), {"days": 0, "temps": [], "rain": [], "wind": None, "wind_days": 0})
        a["days"] += 1
        if t is not None:
            a["temps"].append(t)
        if mm is not None:
            a["rain"].append(mm)
        if w is not None:
            a["wind_days"] += 1
            a["wind"] = w if a["wind"] is None else max(a["wind"], w)
    out = []
    for (c, m), a in sorted(agg.items()):
        year, month = map(int, m.split("-"))
        days_in_month = calendar.monthrange(year, month)[1]
        out.append({"city": c, "month": m, "days": a["days"], "days_in_month": days_in_month,
                    "partial": a["days"] < days_in_month,
                    "avg_temp_c": round(sum(a["temps"]) / len(a["temps"]), 2) if a["temps"] else None,
                    "heating_dd": round(sum(max(0.0, 18.0 - t) for t in a["temps"]), 1) if a["temps"] else None,
                    "total_precip_mm": round(sum(a["rain"]), 1) if a["rain"] else None,
                    "rain_days_with_data": len(a["rain"]), "temp_days_with_data": len(a["temps"]),
                    "wind_days_with_data": a["wind_days"], "peak_wind_kmh": a["wind"]})
    return out


def hdd_payoff(con, city: str, month: str, strike: float, per_degree_day: float, put: bool = False,
               cap: float | None = None, now_utc: dt.datetime | None = None) -> dict:
    """Hypothetical payoff of a heating degree day option over one month. A call
    pays per_degree_day for each degree day above strike, a put for each below,
    optionally capped. Base 18 C on model daily means, so it is not a contract
    settlement and no money moves. Refuses a month that lacks a temperature for
    any calendar day, because a short total would move the payoff."""
    row = next((r for r in monthly_summary(con, now_utc)
                if r["month"] == month and r["city"].casefold() == city.casefold()), None)
    if row is None:
        return {"error": f"no completed days for {city} in {month}"}
    if row["temp_days_with_data"] < row["days_in_month"]:
        return {"error": f"{row['city']} {month} has temperatures for {row['temp_days_with_data']} of "
                         f"{row['days_in_month']} days, so no payoff is computed"}
    index = row["heating_dd"]
    units = max(0.0, strike - index) if put else max(0.0, index - strike)
    payoff = units * per_degree_day
    return {"city": row["city"], "month": month, "heating_dd": index, "strike": strike,
            "side": "put" if put else "call", "per_degree_day": per_degree_day, "cap": cap,
            "hypothetical_payoff": round(payoff if cap is None else min(payoff, cap), 2)}


def hdd_pace(con, city: str, month: str, strike: float, now_utc: dt.datetime | None = None) -> dict:
    """Where a month in progress stands against a heating degree day strike: the
    total over ended days, the days left, and the average per remaining day
    needed to pass the strike. Base 18 C on model daily means. Refuses when an
    ended day of the month has no temperature. It is arithmetic, not a forecast."""
    try:
        first = dt.datetime.strptime(month, "%Y-%m").date()
    except ValueError:
        return {"error": f"month must be YYYY-MM, not {month!r}"}
    days_in_month = calendar.monthrange(first.year, first.month)[1]
    row = next((r for r in monthly_summary(con, now_utc)
                if r["month"] == month and r["city"].casefold() == city.casefold()), None)
    if row is None:
        return {"error": f"no completed days for {city} in {month}"}
    ended = min(days_in_month, max(0, (city_today(row["city"], now_utc) - first).days))
    if row["temp_days_with_data"] < ended:
        return {"error": f"{row['city']} {month} has temperatures for {row['temp_days_with_data']} of "
                         f"{ended} ended days, so no total is computed"}
    left = days_in_month - ended
    short = max(0.0, strike - row["heating_dd"])
    return {"city": row["city"], "month": month, "heating_dd": row["heating_dd"], "days_counted": ended,
            "days_left": left, "strike": strike,
            "needed_per_day_left": round(short / left, 2) if left and short else None,
            "passed": row["heating_dd"] > strike}


def freshness(con, max_lag_days: int = 0, now_utc: dt.datetime | None = None) -> dict:
    """Per configured city, how many ended city-local days are missing after its
    latest ended day that has a temperature. A lag of 0 means yesterday is there.
    `passed` is false when a city exceeds max_lag_days or has no ended day. It
    does not check for gaps earlier in the series or hourly completeness."""
    from .config import CITIES
    rows = con.execute("SELECT city, day FROM mart_daily_city WHERE avg_temp_c IS NOT NULL").fetchall()
    latest: dict[str, dt.date] = {}
    for city, day in rows:
        if day_status(city, day, now_utc) == "complete" and (city not in latest or day > latest[city]):
            latest[city] = day
    out = []
    for c in CITIES:
        day = latest.get(c.name)
        lag = None if day is None else (city_today(c.name, now_utc) - day).days - 1
        out.append({"city": c.name, "latest_ended_day": day.isoformat() if day else None, "lag_days": lag,
                    "fresh": lag is not None and lag <= max_lag_days})
    return {"max_lag_days": max_lag_days, "passed": all(r["fresh"] for r in out), "cities": out}


def weekly_summary(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city and calendar week (Monday start, labeled by that Monday) over
    complete days: day count, `partial` when under 7 days, mean of the daily
    average temperatures, total rain and the peak hourly wind. A partial week
    at the start or end of the window is listed with its day count so it is
    not read as a full week, and a gap inside a week also shows as a short
    day count. In-progress days are excluded. Model output, no thresholds.
    Sorted by city then week."""
    rows = con.execute("SELECT city, day, avg_temp_c, total_precip_mm, max_wind_kmh FROM mart_daily_city").fetchall()
    agg: dict[tuple, dict] = {}
    for city, day, t, mm, w in rows:
        if day_status(city, day, now_utc) != "complete":
            continue
        monday = day - dt.timedelta(days=day.weekday())
        a = agg.setdefault((city, monday), {"days": 0, "temps": [], "rain": [], "wind": None, "wind_days": 0})
        a["days"] += 1
        if t is not None:
            a["temps"].append(t)
        if mm is not None:
            a["rain"].append(mm)
        if w is not None:
            a["wind_days"] += 1
            a["wind"] = w if a["wind"] is None else max(a["wind"], w)
    return [{"city": c, "week_start": m.isoformat(), "days": a["days"], "partial": a["days"] < 7,
             "avg_temp_c": round(sum(a["temps"]) / len(a["temps"]), 2) if a["temps"] else None,
             "total_precip_mm": round(sum(a["rain"]), 1) if a["rain"] else None,
                    "rain_days_with_data": len(a["rain"]), "temp_days_with_data": len(a["temps"]),
                    "wind_days_with_data": a["wind_days"], "peak_wind_kmh": a["wind"]}
            for (c, m), a in sorted(agg.items())]


def coverage(con, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: days in the mart, how many are complete versus in progress, first and
    last day, missing dates inside that span, and the longest run of missing dates.
    Dates outside the stored span are not counted. Sorted by city."""
    rows = con.execute("SELECT city, day FROM mart_daily_city").fetchall()
    by: dict[str, list] = {}
    for city, day in rows:
        by.setdefault(city, []).append(day)
    out = []
    for city in sorted(by):
        days = sorted(by[city])
        span = (days[-1] - days[0]).days + 1
        complete = sum(day_status(city, d, now_utc) == "complete" for d in days)
        longest = max(((right - left).days - 1 for left, right in zip(days, days[1:])), default=0)
        out.append({"city": city, "days": len(days), "complete": complete, "in_progress": len(days) - complete,
                    "first": str(days[0]), "last": str(days[-1]), "missing_days": span - len(days),
                    "longest_gap_days": longest})
    return out


def unusual_temp_days(con, z: float = 2.0, min_days: int = 14, now_utc: dt.datetime | None = None) -> list[dict]:
    """Complete days whose average temperature is at least `z` sample standard deviations from the
    same city's mean over the complete days in the warehouse. Cities with fewer than `min_days`
    complete days, or no spread, are skipped. A screening view on a short window: a seasonal trend
    across the window also produces large z-scores at its ends, and the mean and spread are the
    window's own, not a climate normal. Sorted by |z| (largest first), then city, then day."""
    import math
    import statistics
    if not math.isfinite(z) or z <= 0:
        raise ValueError("z must be a finite number above 0")
    rows = con.execute("SELECT city, day, avg_temp_c FROM mart_daily_city ORDER BY city, day").fetchall()
    by_city: dict[str, list[tuple]] = {}
    for city, day, temp in rows:
        if temp is not None and day_status(city, day, now_utc) == "complete":
            by_city.setdefault(city, []).append((day, temp))
    out = []
    for city, series in by_city.items():
        if len(series) < min_days:
            continue
        temps = [t for _, t in series]
        sd = statistics.stdev(temps)
        if sd == 0:
            continue
        mean = statistics.fmean(temps)
        for day, t in series:
            score = (t - mean) / sd
            if abs(score) >= z:
                out.append({"city": city, "day": day, "avg_temp_c": round(t, 2), "city_mean_c": round(mean, 2),
                            "z": round(score, 2), "days_in_window": len(series)})
    out.sort(key=lambda r: (-abs(r["z"]), r["city"], r["day"]))
    return out


def temp_wind_correlation(con, min_days: int = 14, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: Pearson correlation between the daily average temperature and
    the daily peak hourly wind speed over complete days that have both, with
    the days used. Cities with fewer than min_days such days or no spread in
    either series are skipped. A single linear coefficient on a short window:
    it describes how the two moved together here, says nothing about cause and
    can be driven by one or two days. In-progress days are excluded. Sorted by
    absolute correlation (largest first), then city."""
    import math
    rows = con.execute("SELECT city, day, avg_temp_c, max_wind_kmh FROM mart_daily_city "
                       "WHERE avg_temp_c IS NOT NULL AND max_wind_kmh IS NOT NULL").fetchall()
    by: dict[str, list] = {}
    for city, day, t, w in rows:
        if day_status(city, day, now_utc) == "complete":
            by.setdefault(city, []).append((t, w))
    out = []
    for city, pts in by.items():
        n = len(pts)
        if n < min_days:
            continue
        mx, my = sum(t for t, _ in pts) / n, sum(w for _, w in pts) / n
        sxx = sum((t - mx) ** 2 for t, _ in pts)
        syy = sum((w - my) ** 2 for _, w in pts)
        if sxx == 0 or syy == 0:
            continue
        r = sum((t - mx) * (w - my) for t, w in pts) / math.sqrt(sxx * syy)
        out.append({"city": city, "days": n, "r": round(r, 3)})
    out.sort(key=lambda x: (-abs(x["r"]), x["city"]))
    return out


def _wet_dry_means(con, column: str, mm: float, min_each: int, now_utc) -> list[dict]:
    if column not in ("max_wind_kmh", "avg_temp_c"):          # fixed names only: the column goes into SQL text
        raise ValueError("unsupported column")
    rows = con.execute(f"SELECT city, day, total_precip_mm, {column} FROM mart_daily_city "
                       f"WHERE total_precip_mm IS NOT NULL AND {column} IS NOT NULL").fetchall()
    by: dict[str, tuple[list, list]] = {}
    for city, day, p, w in rows:
        if day_status(city, day, now_utc) == "complete":
            by.setdefault(city, ([], []))[0 if p >= mm else 1].append(w)
    out = []
    for city, (wet, dry) in by.items():
        if len(wet) < min_each or len(dry) < min_each:
            continue
        mw, md = sum(wet) / len(wet), sum(dry) / len(dry)
        out.append({"city": city, "wet_days": len(wet), "dry_days": len(dry), "wet": mw, "dry": md, "diff": mw - md})
    out.sort(key=lambda r: (-abs(round(r["diff"], 1)), r["city"]))
    return out


def wet_dry_wind(con, mm: float = 1.0, min_each: int = 3, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: mean daily peak hourly wind on wet complete days (rain total
    at or above mm) against dry complete days (below mm), with the day counts
    and the difference. Cities with fewer than min_each days of either kind
    are skipped. A comparison of two small groups of days in a short window,
    not a test: it says nothing about cause. In-progress days are excluded.
    Sorted by absolute difference (largest first), then city."""
    return [{"city": r["city"], "wet_days": r["wet_days"], "dry_days": r["dry_days"], "wet_wind_kmh": round(r["wet"], 1),
             "dry_wind_kmh": round(r["dry"], 1), "diff_kmh": round(r["diff"], 1)}
            for r in _wet_dry_means(con, "max_wind_kmh", mm, min_each, now_utc)]


def wet_dry_temp(con, mm: float = 1.0, min_each: int = 3, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: mean daily average temperature on wet complete days against
    dry ones, same rules as wet_dry_wind. Two small groups of days in a short
    window, not a test, and the season can drive the gap: it says nothing
    about cause. Sorted by absolute difference, then city."""
    return [{"city": r["city"], "wet_days": r["wet_days"], "dry_days": r["dry_days"], "wet_temp_c": round(r["wet"], 1),
             "dry_temp_c": round(r["dry"], 1), "diff_c": round(r["diff"], 1)}
            for r in _wet_dry_means(con, "avg_temp_c", mm, min_each, now_utc)]


def rain_concentration(con, min_days: int = 14, now_utc: dt.datetime | None = None) -> list[dict]:
    """Per city: total rain over complete days, the share that fell on the
    single wettest day, and the share on the three wettest days, with dates for positive-rain contributors. Ties use the
    earlier date first. A city with
    no rain at all is skipped, as is one with fewer than min_days complete days
    with a rain value. A short window description: one storm can dominate it,
    and it says nothing about the climate. In-progress days are excluded.
    Sorted by the wettest-day share (largest first), then city."""
    rows = con.execute("SELECT city, day, total_precip_mm FROM mart_daily_city WHERE total_precip_mm IS NOT NULL").fetchall()
    by: dict[str, list[tuple[dt.date, float]]] = {}
    for city, day, p in rows:
        if day_status(city, day, now_utc) == "complete":
            by.setdefault(city, []).append((day, float(p)))
    out = []
    for city, vals in by.items():
        total = sum(p for _, p in vals)
        if len(vals) < min_days or total <= 0:
            continue
        top = sorted(((day, p) for day, p in vals if p > 0), key=lambda pair: (-pair[1], pair[0]))[:3]
        out.append({"city": city, "days": len(vals), "total_mm": round(total, 1),
                    "top1_share": round(top[0][1] / total, 3), "top3_share": round(sum(p for _, p in top) / total, 3),
                    "wettest_dates": [day.isoformat() for day, _ in top]})
    out.sort(key=lambda r: (-r["top1_share"], r["city"]))
    return out
