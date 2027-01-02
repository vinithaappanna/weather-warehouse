"""Read-only query CLI over the daily mart: city history, severe days, latest.

  python scripts/query.py city Chicago --days 5 | latest | severe
  dry | swings | wet3 | windy | range | cold | hottest | monthly      (complete-day views, model output)
  hotdays [--above C] | wetdays [--mm MM] | freeze [--below C] | dd [--base C]    (threshold counts)
  coldstreak [--below C]   (longest run of consecutive complete days at or below a low temperature)
  windydays [--above KMH]   (complete days per city with a high hourly wind speed, and the share)
  hotstreak [--above C]   (longest run of consecutive complete days at or above a high temperature)
  wetintensity [--mm MM]   (mean and largest daily rain on wet days per city)
  latestanomaly   (latest complete day vs the city's other days in the window, as a z-score)
  weekly [--last N]   (per city and Monday-start week: days, mean temperature, rain, peak wind; last N weeks, default 4)
  tempwind   (per-city correlation of daily average temperature with daily peak wind)
  wetwind [--mm MM]   (mean daily peak wind on wet vs dry complete days, per city)
  wettemp [--mm MM]   (mean daily average temperature on wet vs dry complete days, per city)
  rainconc   (share of a city's rain that fell on its wettest day and its three wettest days)
  tempslope   (per-city slope of daily average temperature over the window, C per week)
  dailyrange   (per-city mean and largest high-minus-low temperature gap over complete days)
  volatility   (per-city spread of day-to-day changes in average temperature)
  wetstreak [--mm MM]   (longest run of consecutive complete days at or above a rain total)
  halves   (mean temperature in the first vs second half of the window, per city)
  unusual [--z 2.0]   (complete days far from their city's own mean, screening only)
  levels rain|wind|cold VALUE [VALUE ...]   (complete days per city at your own levels)
  coverage     (days, complete vs in progress, first/last day and calendar gaps per city)

Day status is shown so in-progress days (which include forecast hours) are
never mistaken for completed observed totals. Thresholds are illustrative."""
from __future__ import annotations

import argparse
import sys
import csv
import datetime as dt

from . import extremes

COLS = "city, day, avg_temp_c, min_temp_c, max_temp_c, total_precip_mm, max_wind_kmh"


def city_history(con, city: str, days: int = 7, complete_only: bool = False,
                 now_utc: dt.datetime | None = None, through: dt.date | None = None,
                 since: dt.date | None = None) -> list[dict]:
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    query = f"SELECT {COLS} FROM mart_daily_city WHERE lower(city) = lower(?)"
    params = [city]
    if since is not None:
        query += " AND day >= ?"
        params.append(since)
    if through is not None:
        query += " AND day <= ?"
        params.append(through)
    query += " ORDER BY day DESC"
    if not complete_only:
        query += " LIMIT ?"
        params.append(days)
    rows = con.execute(query, params).fetchall()
    keys = [c.strip() for c in COLS.split(",")]
    out = []
    for r in rows:
        d = dict(zip(keys, r))
        d["status"] = extremes.day_status(d["city"], d["day"], now_utc)
        if not complete_only or d["status"] == "complete":
            out.append(d)
        if len(out) == days:
            break
    return out


def latest_by_city(con, complete_only: bool = False, now_utc: dt.datetime | None = None) -> list[dict]:
    now_utc = now_utc or dt.datetime.now(dt.timezone.utc)
    query = f"SELECT {COLS} FROM mart_daily_city m "
    if not complete_only:
        query += "WHERE day = (SELECT max(day) FROM mart_daily_city x WHERE x.city = m.city) "
    rows = con.execute(query + "ORDER BY city, day DESC").fetchall()
    keys = [c.strip() for c in COLS.split(",")]
    latest = {}
    for row in rows:
        city, day = row[:2]
        if city not in latest:
            status = extremes.day_status(city, day, now_utc)
            if not complete_only or status == "complete":
                latest[city] = dict(zip(keys, row), status=status)
    return list(latest.values())


def _fmt(rows: list[dict]) -> str:
    if not rows:
        return "no rows"
    def measurement(value, unit):
        return "n/a" if value is None else f"{value}{unit}"

    return "\n".join(
        f"{r['city']:<14} {r['day']} avg {measurement(r['avg_temp_c'], 'C')}  "
        f"rain {measurement(r['total_precip_mm'], ' mm')}  wind {measurement(r['max_wind_kmh'], ' km/h')}  [{r['status']}]"
        for r in rows)


def _finite(text: str) -> float:
    """argparse type: a finite number. nan and inf used to be accepted and gave plausible-looking
    all-zero or all-days answers."""
    import math
    try:
        v = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not math.isfinite(v):
        raise argparse.ArgumentTypeError(f"must be a finite number, got {text}")
    return v


def _non_negative(text: str) -> float:
    v = _finite(text)
    if v < 0:
        raise argparse.ArgumentTypeError(f"must be 0 or more, got {text}")
    return v


def _positive_int(text: str) -> int:
    try:
        v = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if v < 1:
        raise argparse.ArgumentTypeError(f"must be 1 or more, got {v}")
    return v


def _iso_date(text: str) -> dt.date:
    try:
        day = dt.date.fromisoformat(text)
        if day.isoformat() != text:
            raise ValueError
        return day
    except ValueError:
        raise argparse.ArgumentTypeError("expected a calendar date (YYYY-MM-DD)") from None


def main(argv=None, con=None) -> int:
    ap = argparse.ArgumentParser(prog="weather-query")
    ap.add_argument("--db", default="data/warehouse.duckdb")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("city"); c.add_argument("name"); c.add_argument("--days", type=_positive_int, default=7)
    c.add_argument("--complete-only", action="store_true", help="Exclude current and future local dates.")
    c.add_argument("--since", type=_iso_date, help="Include dates starting at YYYY-MM-DD.")
    c.add_argument("--through", type=_iso_date, help="Include dates up to and including YYYY-MM-DD.")
    latest = sub.add_parser("latest")
    latest.add_argument("--complete-only", action="store_true", help="Exclude current and future local dates.")
    sub.add_parser("severe")
    sub.add_parser("dry")
    sub.add_parser("swings")
    un = sub.add_parser("unusual"); un.add_argument("--z", type=_finite, default=2.0)
    sub.add_parser("wet3")
    sub.add_parser("windy")
    sub.add_parser("range")
    sub.add_parser("cold")
    sub.add_parser("hottest")
    mo = sub.add_parser("monthly")
    mo.add_argument("--csv", action="store_true", help="CSV with day counts, so partial months and missing values stay visible.")
    wk = sub.add_parser("weekly"); wk.add_argument("--last", type=_positive_int, default=4)
    for period in (mo, wk):
        period.add_argument("--full-periods", action="store_true", help="Only show periods with a row for every ended calendar date.")
    sub.add_parser("coverage")
    lv = sub.add_parser("levels", help="count complete days per city at your own rain, wind or cold levels")
    lv.add_argument("kind", choices=("rain", "wind", "cold"))
    lv.add_argument("values", type=_finite, nargs="+", help="mm for rain, km/h for wind, C for cold")
    wy = sub.add_parser("windydays"); wy.add_argument("--above", type=_non_negative, default=extremes.STRONG_WIND_KMH)
    hd = sub.add_parser("hotdays"); hd.add_argument("--above", type=_finite, default=30.0)
    cs_ = sub.add_parser("coldstreak"); cs_.add_argument("--below", type=_finite, default=0.0)
    hs = sub.add_parser("hotstreak"); hs.add_argument("--above", type=_finite, default=30.0)
    sub.add_parser("volatility")
    sub.add_parser("halves")
    ws_ = sub.add_parser("wetstreak"); ws_.add_argument("--mm", type=_non_negative, default=1.0)
    wd = sub.add_parser("wetdays"); wd.add_argument("--mm", type=_non_negative, default=1.0)
    fz = sub.add_parser("freeze"); fz.add_argument("--below", type=_finite, default=0.0)
    sub.add_parser("dailyrange")
    wi = sub.add_parser("wetintensity"); wi.add_argument("--mm", type=_non_negative, default=1.0)
    sub.add_parser("latestanomaly")
    sub.add_parser("tempwind")
    sub.add_parser("wettemp").add_argument("--mm", type=float, default=1.0)
    sub.add_parser("rainconc")
    sub.add_parser("wetwind").add_argument("--mm", type=float, default=1.0)
    sub.add_parser("tempslope")
    hp = sub.add_parser("hddpayoff", help="hypothetical heating degree day option payoff for a complete month")
    hp.add_argument("city"); hp.add_argument("month"); hp.add_argument("--strike", type=_non_negative, required=True)
    hp.add_argument("--per-degree-day", type=_non_negative, required=True)
    hp.add_argument("--put", action="store_true"); hp.add_argument("--cap", type=_non_negative)
    pc = sub.add_parser("hddpace", help="month-to-date heating degree days against a strike")
    pc.add_argument("city"); pc.add_argument("month"); pc.add_argument("--strike", type=_non_negative, required=True)
    fr = sub.add_parser("freshness", help="exit 2 if a city's latest ended day is too old")
    fr.add_argument("--max-lag-days", type=_non_negative, default=0)
    dd = sub.add_parser("dd"); dd.add_argument("--base", type=_finite, default=18.0)
    args = ap.parse_args(argv)
    if args.cmd == "city" and args.since and args.through and args.since > args.through:
        ap.error("--since must be on or before --through")
    if con is None:
        import duckdb
        try:
            con = duckdb.connect(args.db, read_only=True)
        except duckdb.Error:
            print(f"no warehouse at {args.db}: run python scripts/daily_update.py first")
            return 1
    has_mart = con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name = 'mart_daily_city'").fetchall()[0][0]
    if not has_mart:
        print("the warehouse has no mart_daily_city table yet: run python scripts/daily_update.py first")
        return 1
    if args.cmd == "city":
        rows = city_history(con, args.name.strip(), args.days, complete_only=args.complete_only, through=args.through, since=args.since)
        if not rows:
            known = [r[0] for r in con.execute("SELECT DISTINCT city FROM mart_daily_city ORDER BY city").fetchall()]
            city = args.name.strip()
            if any(c.lower() == city.lower() for c in known):
                kind = "ended local dates" if args.complete_only else "dates"
                print(f"no {kind} match the filters for city {city!r}")
            else:
                print(f"unknown city {city!r}; the warehouse holds: {', '.join(known)}")
            return 1
        print(_fmt(rows))
        return 0
    if args.cmd == "latest":
        print(_fmt(latest_by_city(con, complete_only=args.complete_only)))
        if args.complete_only:
            print("Model output on ended local dates only; cities without an ended date are omitted.")
        return 0
    if args.cmd == "levels":
        if args.kind != "cold" and min(args.values) < 0:
            print(f"{args.kind} levels must be 0 or more")
            return 2
        levels = tuple(sorted(set(args.values), reverse=args.kind == "cold"))
        count, key, words, unit = {
            "rain": (extremes.rain_trigger_counts, "at_or_above", "at or above", "mm"),
            "wind": (extremes.wind_trigger_counts, "at_or_above", "at or above", "km/h"),
            "cold": (extremes.freeze_trigger_counts, "at_or_below", "at or below", "C")}[args.kind]
        rows = count(con, levels)
        print("\n".join(f"{r['city']:<14} {r['days']} complete days  " +
                        "  ".join(f"{words} {level:g} {unit}: {r[key][level]}" for level in levels) for r in rows)
              or "no complete days")
        print("Model output over complete days. Levels are your own illustrative inputs, not contract terms or probabilities.")
        return 0
    if args.cmd == "windy":
        ws = extremes.windiest_days(con)
        print("\n".join(f"{r['city']:<14} {r['day']} {r['max_wind_kmh']:.1f} km/h peak" for r in ws)
              or "no complete days")
        print("Model output; highest hourly wind speed on complete days.")
        return 0
    if args.cmd == "tempslope":
        ts = extremes.temp_slope(con)
        print("\n".join(f"{r['city']:<14} {r['slope_c_per_week']:+.2f} C/week over {r['days']} days" for r in ts)
              or "not enough complete days")
        print("Model output; least-squares slope over this window only. A short window mostly shows the season "
              "turning, not a climate trend.")
        return 0
    if args.cmd == "dailyrange":
        rs = extremes.mean_daily_range(con)
        print("\n".join(f"{r['city']:<14} mean {r['mean_range_c']} C  max {r['max_range_c']} C  ({r['days']} days)" for r in rs)
              if rs else "no rows")
        return 0
    if args.cmd == "hddpayoff":
        result = extremes.hdd_payoff(con, args.city.strip(), args.month, args.strike, args.per_degree_day,
                                     put=args.put, cap=args.cap)
        if "error" in result:
            print(result["error"])
            return 1
        cap = "" if result["cap"] is None else f", cap ${result['cap']:,.2f}"
        print(f"{result['city']} {result['month']}: {result['heating_dd']} heating degree days (base 18 C), "
              f"{result['side']} strike {result['strike']:g} at ${result['per_degree_day']:,.2f} per degree day{cap}: "
              f"hypothetical payoff ${result['hypothetical_payoff']:,.2f}")
        print("Illustrative only, from model daily means. Not a contract settlement; no money moves.")
        return 0
    if args.cmd == "hddpace":
        result = extremes.hdd_pace(con, args.city.strip(), args.month, args.strike)
        if "error" in result:
            print(result["error"])
            return 1
        if result["passed"]:
            tail = "already above the strike"
        elif result["needed_per_day_left"] is None:
            tail = "month over, did not pass the strike" if not result["days_left"] else "at the strike"
        else:
            tail = f"needs to average about {result['needed_per_day_left']} per day over the {result['days_left']} days left to pass it"
        print(f"{result['city']} {result['month']}: {result['heating_dd']} heating degree days over {result['days_counted']} "
              f"ended day{'' if result['days_counted'] == 1 else 's'}, strike {result['strike']:g}: {tail}")
        print("Model output, base 18 C. Arithmetic only, not a forecast.")
        return 0
    if args.cmd == "freshness":
        result = extremes.freshness(con, args.max_lag_days)
        for r in result["cities"]:
            state = "ok" if r["fresh"] else "STALE"
            detail = "no ended day with a temperature" if r["lag_days"] is None else f"latest {r['latest_ended_day']}, lag {r['lag_days']} days"
            print(f"{r['city']:<14} {state:<5} {detail}")
        print("Checks only the newest ended day per city, not earlier gaps or hourly completeness.")
        return 0 if result["passed"] else 2
    if args.cmd == "dd":
        ds = extremes.degree_days(con, base_c=args.base)
        print("\n".join(f"{r['city']:<14} {r['days']} days  heating {r['heating_dd']:.1f}  cooling {r['cooling_dd']:.1f}" for r in ds)
              or "no complete days")
        print(f"Degree days vs a {args.base:g} C base from daily average model temperature; illustrative base, coarse proxy.")
        return 0
    def period_measure(row, key, days_key, unit, label):
        value = row[key]
        n = row[days_key]
        return ("n/a" if value is None else f"{value}{unit}") + (f" ({n}/{row['days']} {label} values)" if n < row["days"] else "")

    if args.cmd == "weekly":
        ws = extremes.weekly_summary(con)
        if args.full_periods:
            ws = [r for r in ws if not r["partial"]]
        weeks = sorted({r["week_start"] for r in ws})[-args.last:]
        ws = [r for r in ws if r["week_start"] in weeks]
        print("\n".join(f"{r['city']:<14} week of {r['week_start']} {r['days']}{'*' if r['partial'] else ' '} days  avg {period_measure(r, 'avg_temp_c', 'temp_days_with_data', 'C', 'temp')}  "
                        f"rain {period_measure(r, 'total_precip_mm', 'rain_days_with_data', ' mm', 'rain')}  peak wind {period_measure(r, 'peak_wind_kmh', 'wind_days_with_data', ' km/h', 'wind')}" for r in ws) or ("no full calendar weeks" if args.full_periods else "no complete days"))
        print("Model output over complete days, weeks start Monday. * marks a partial week (under 7 complete days); do not compare it with a full week's rain total. Coverage is shown when a day value is missing.")
        return 0
    if args.cmd == "monthly":
        ms = extremes.monthly_summary(con)
        if args.full_periods:
            ms = [r for r in ms if not r["partial"]]
        if args.csv:
            fields = ["city", "month", "days", "days_in_month", "partial", "temp_days_with_data", "avg_temp_c", "heating_dd",
                      "rain_days_with_data", "total_precip_mm", "wind_days_with_data", "peak_wind_kmh"]
            writer = csv.writer(sys.stdout, lineterminator="\n")
            writer.writerow(fields)
            writer.writerows([r[f] for f in fields] for r in ms)      # a missing value is an empty cell, not zero
            return 0
        print("\n".join(f"{r['city']:<14} {r['month']} {r['days']:>2}/{r['days_in_month']} days{' (partial)' if r['partial'] else ''}  avg {period_measure(r, 'avg_temp_c', 'temp_days_with_data', 'C', 'temp')}  rain {period_measure(r, 'total_precip_mm', 'rain_days_with_data', ' mm', 'rain')}  "
                        f"peak wind {period_measure(r, 'peak_wind_kmh', 'wind_days_with_data', ' km/h', 'wind')}" for r in ms) or ("no full calendar months" if args.full_periods else "no complete days"))
        print("Model output over ended city-local days. Partial months have fewer day rows than calendar days; rainfall totals are not directly comparable. Coverage is shown when a day value is missing.")
        return 0
    if args.cmd == "coverage":
        cv = extremes.coverage(con)
        print("\n".join(f"{r['city']:<14} {r['days']:>3} days ({r['complete']} complete, {r['in_progress']} in progress)  "
                        f"{r['first']} to {r['last']}  missing {r['missing_days']} (longest gap {r['longest_gap_days']} days)" for r in cv) or "no days in the mart")
        print("Counts dates in the mart, not hourly completeness. Missing days are gaps inside each city’s stored date span.")
        return 0
    if args.cmd == "windydays":
        ws = extremes.windy_days(con, args.above)
        print("\n".join(f"{r['city']:<14} {r['windy_days']} of {r['days']} complete days ({r['share']:.1%})" for r in ws)
              or "no complete days")
        print(f"Model output; complete days whose highest hourly wind speed is at or above {args.above:g} km/h. "
              "Plain threshold, not an official wind-warning definition.")
        return 0
    if args.cmd == "hotdays":
        hs = extremes.hot_days(con, args.above)
        print("\n".join(f"{r['city']:<14} {r['hot_days']:>2} of {r['days']} days  ({r['share']:.0%})" for r in hs)
              or "no complete days")
        print(f"Model output; complete days whose highest hourly temperature is at or above {args.above:g} C. "
              "Plain default threshold, not an official heat-alert definition or a heat index.")
        return 0
    if args.cmd == "coldstreak":
        cst = extremes.longest_freeze_streaks(con, args.below)
        print("\n".join(f"{r['city']:<14} {r['days']} days ({r['start']} to {r['end']})" for r in cst)
              or f"no complete days at or below {args.below:g} C")
        print(f"Model output; consecutive complete days whose lowest hourly temperature is at or below "
              f"{args.below:g} C. Plain threshold, not an official cold-snap definition.")
        return 0
    if args.cmd == "hotstreak":
        hst = extremes.longest_hot_streaks(con, args.above)
        print("\n".join(f"{r['city']:<14} {r['days']} days ({r['start']} to {r['end']})" for r in hst)
              or f"no complete days at or above {args.above:g} C")
        print(f"Model output; consecutive complete days whose highest hourly temperature is at or above "
              f"{args.above:g} C. Plain threshold, not an official heat-wave definition.")
        return 0
    if args.cmd == "wetintensity":
        ws = extremes.wet_intensity(con, args.mm)
        print("\n".join(f"{r['city']:<14} {r['wet_days']:>2} wet days  mean {r['mean_mm']:.1f} mm  max {r['max_mm']:.1f} mm" for r in ws)
              or f"no complete days with at least {args.mm:g} mm")
        print(f"Model output; daily rain totals on complete days with at least {args.mm:g} mm. Few wet days make the mean noisy; not gauge readings.")
        return 0
    if args.cmd == "latestanomaly":
        la = extremes.latest_anomaly(con)
        print("\n".join(f"{r['city']:<14} {r['day']}  {r['avg_temp_c']:>6.1f} C vs window mean {r['window_mean_c']:.1f} C  "
                        f"({r['diff_c']:+.1f} C, z {r['z']:+.2f}, {r['days']} days)"
                        + (f"  [{r['days_before_yesterday']} days before local yesterday]" if r['days_before_yesterday'] else "") for r in la)
              or "no city has enough complete days")
        print("Model output; latest complete day's average against the city's other complete days in this short window (not climate normals). "
              "A z-score in a window that spans a turning season mostly reflects the season; at least 14 days needed.")
        return 0
    if args.cmd == "wettemp":
        wt = extremes.wet_dry_temp(con, args.mm)
        print("\n".join(f"{r['city']:<14} wet {r['wet_temp_c']:>5.1f} C ({r['wet_days']} d)  dry {r['dry_temp_c']:>5.1f} C ({r['dry_days']} d)  "
                        f"diff {r['diff_c']:+.1f}" for r in wt) or "no city has enough wet and dry complete days")
        print(f"Model output; mean daily average temperature on complete days with at least {args.mm:g} mm of rain against the rest, "
              "needing 3 of each. Two small groups of days in a short window, no test; a turning season can drive the gap, and there is no statement about cause.")
        return 0
    if args.cmd == "rainconc":
        rc = extremes.rain_concentration(con)
        print("\n".join(f"{r['city']:<14} wettest day {r['top1_share']:>4.0%}, three wettest {r['top3_share']:>4.0%}  of {r['total_mm']:.1f} mm ({r['days']} days)  dates: {', '.join(r['wettest_dates'])}" for r in rc)
              or "no city has enough complete days with rain")
        print("Model output; share of a city's rain over complete days (at least 14) that fell on its wettest day and its three wettest days. "
              "One storm can dominate a short window, so this describes this window and not the climate.")
        return 0
    if args.cmd == "wetwind":
        ww = extremes.wet_dry_wind(con, args.mm)
        print("\n".join(f"{r['city']:<14} wet {r['wet_wind_kmh']:>5.1f} km/h ({r['wet_days']} d)  dry {r['dry_wind_kmh']:>5.1f} km/h ({r['dry_days']} d)  "
                        f"diff {r['diff_kmh']:+.1f}" for r in ww) or "no city has enough wet and dry complete days")
        print(f"Model output; mean daily peak hourly wind on complete days with at least {args.mm:g} mm of rain against the rest, "
              "needing 3 of each. Two small groups of days in a short window, no test and no statement about cause.")
        return 0
    if args.cmd == "tempwind":
        tw = extremes.temp_wind_correlation(con)
        print("\n".join(f"{r['city']:<14} r {r['r']:+.2f}  ({r['days']} days)" for r in tw) or "no city has enough complete days")
        print("Model output; Pearson r between daily average temperature and daily peak hourly wind over complete days (at least 14). "
              "Short window, one linear coefficient, no statement about cause; one or two days can drive it.")
        return 0
    if args.cmd == "wetdays":
        ws = extremes.wet_day_share(con, args.mm)
        print("\n".join(f"{r['city']:<14} {r['wet_days']:>2} of {r['days']} days  ({r['share']:.0%})" for r in ws)
              or "no complete days")
        print(f"Model output; complete days with at least {args.mm:g} mm of rain. Illustrative cutoff (1 mm matches the dry-day cutoff).")
        return 0
    if args.cmd == "freeze":
        fs = extremes.freezing_days(con, args.below)
        print("\n".join(f"{r['city']:<14} {r['freezing_days']:>2} of {r['days']} days  ({r['share']:.0%})" for r in fs)
              or "no complete days")
        print(f"Model output; complete days whose lowest hourly temperature is at or below {args.below:g} C. "
              "Plain default threshold, not an official frost definition.")
        return 0
    if args.cmd == "hottest":
        hs = extremes.hottest_days(con)
        print("\n".join(f"{r['city']:<14} {r['day']} {r['max_temp_c']:.1f} C high" for r in hs) or "no complete days")
        print("Model output; highest hourly temperature on complete days, not a heat index.")
        return 0
    if args.cmd == "cold":
        cs = extremes.coldest_days(con)
        print("\n".join(f"{r['city']:<14} {r['day']} {r['min_temp_c']:.1f} C low" for r in cs) or "no complete days")
        print("Model output; lowest hourly temperature on complete days, no frost threshold.")
        return 0
    if args.cmd == "range":
        rs = extremes.widest_temp_range_days(con)
        print("\n".join(f"{r['city']:<14} {r['day']} {r['range_c']:.1f} C ({r['min_c']:.1f} to {r['max_c']:.1f})" for r in rs)
              or "no complete days")
        print("Model output; spread between highest and lowest hourly temperature on complete days.")
        return 0
    if args.cmd == "wet3":
        ws = extremes.wettest_3day_windows(con)
        print("\n".join(f"{r['city']:<14} {r['total_mm']:>6.1f} mm ({r['start']} to {r['end']})" for r in ws)
              or "no three consecutive complete days")
        print("Model output; wettest three consecutive complete days per city.")
        return 0
    if args.cmd == "unusual":
        if args.z <= 0:
            print("--z must be above 0")
            return 2
        rows_u = extremes.unusual_temp_days(con, args.z)
        print("\n".join(f"{r['city']:<14} {r['day']} avg {r['avg_temp_c']}C vs city mean {r['city_mean_c']}C  z {r['z']:+.2f}"
                        f"  ({r['days_in_window']} days)" for r in rows_u)
              or f"no complete day is {args.z:g} or more standard deviations from its city's mean")
        print("Model output; screening on a short window using the window's own mean and spread, so a seasonal trend "
              "alone can create large z-scores. Not a climate anomaly.")
        return 0
    if args.cmd == "wetstreak":
        wst = extremes.longest_wet_streaks(con, args.mm)
        print("\n".join(f"{r['city']:<14} {r['days']} days ({r['start']} to {r['end']})" for r in wst)
              or f"no complete days with at least {args.mm:g} mm")
        print(f"Model output; consecutive complete days with at least {args.mm:g} mm of rain. Illustrative cutoff.")
        return 0
    if args.cmd == "halves":
        hv = extremes.window_halves(con)
        print("\n".join(f"{r['city']:<14} {r['first_half_c']:>6.2f} C -> {r['second_half_c']:>6.2f} C  ({r['change_c']:+.2f} C, {r['days']} days)" for r in hv)
              or "fewer than 8 complete days per city")
        print("Model output; first vs second half of a short window. Follows the season as much as any local change; not a trend test.")
        return 0
    if args.cmd == "volatility":
        vs = extremes.temp_volatility(con)
        print("\n".join(f"{r['city']:<14} {r['volatility_c']:>5.2f} C day-to-day  ({r['pairs']} pairs)" for r in vs)
              or "fewer than three consecutive complete days per city")
        print("Model output; spread of day-to-day average-temperature changes over this window, not a climate measure.")
        return 0
    if args.cmd == "swings":
        sw = extremes.biggest_temp_swings(con)
        print("\n".join(f"{r['city']:<14} {r['day']} {r['change_c']:+.1f} C vs previous day" for r in sw)
              or "no consecutive complete days")
        print("Model output; day-to-day change in average temperature.")
        return 0
    if args.cmd == "dry":
        runs = extremes.longest_dry_streaks(con)
        print("\n".join(f"{r['city']:<14} {r['days']} days ({r['start']} to {r['end']})" for r in runs)
              or "no complete dry days")
        print("Model output; dry means under 1 mm/day, the same illustrative cutoff as the dashboard dry streaks.")
        return 0
    sev = extremes.severe_days(con)
    print("\n".join(f"{s['city']:<14} {s['day']} {s['reasons']} (rain {s['precip_mm']} mm, "
                    f"wind {s['max_wind_kmh']} km/h) [{s['status']}]" for s in sev)
          or "no days over the illustrative thresholds")
    print("Illustrative thresholds, not official weather alerts.")
    return 0


if __name__ == "__main__":  # python -m weatherwh.cli --db data/warehouse.duckdb freeze
    import sys
    sys.exit(main())
