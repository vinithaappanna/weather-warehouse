# Weather Warehouse

![tests](https://github.com/vinithaappanna/weather-warehouse/actions/workflows/tests.yml/badge.svg)

![Average daily temperature by city](reports/avg_temp_by_city.png)

A small but real data engineering pipeline: hourly weather for four U.S. cities
flows from the [Open-Meteo](https://open-meteo.com/) API (free, no key) into a
local [DuckDB](https://duckdb.org/) warehouse with layered models, data quality
checks, and an auto-generated dashboard.

## Architecture

```
Open-Meteo API
     |
     v
raw_weather_hourly      append-only, idempotent loads (dedupe on city+hour)
     |
     v
stg_hourly (view)       typed, renamed, sanity-filtered
     |
     v
mart_daily_city         per-city daily summary: avg/min/max temp,
                        total precipitation, max wind, hours observed
     |
     v
quality checks ------>  null temps, implausible values, future rows, sparse days, one-hour temperature jumps, stuck runs of 12+ equal hours, duplicate city-hours, holes in the hourly series, a city lagging the others
     |
     v
reports/dashboard.md + avg_temp_by_city.png
```

Tracked cities: Newark, New York, Chicago, San Francisco.

The dashboard lists days that fell within 2 mm of a rain trigger level on either side, to show how much a trigger count depends on small differences. The margin is illustrative.

It also adds heating degree days over rolling 14-day windows, to show the range a weather-index strike would sit in. This is not a price or a climate history.

The same index is compared between Newark and New York on shared days, to show the location basis between two nearby points.

## Quickstart

```bash
pip install -r requirements.txt
python scripts/daily_update.py   # ingest, load, test quality, build dashboard
python scripts/describe_schema.py          # regenerate docs/data_model.md (tests fail if stale)
python examples/claims_vs_weather.py            # join synthetic claim counts to the mart (demo only)
python scripts/query.py city Chicago --days 5   # read-only; also: latest, severe, dry, swings, wet3, windy, range, cold, monthly, weekly, hottest, coldstreak, windydays, dd, dailyrange, tempslope, freeze, hotdays, wetdays, wetintensity, tempwind, latestanomaly, hotstreak, volatility, wetstreak, halves, coverage
python scripts/query.py city Chicago --days 5 --complete-only   # ended local dates only; still model output
python scripts/query.py city Chicago --days 5 --since 2026-11-16 --through 2026-11-20   # inclusive local dates
python scripts/query.py monthly --csv > monthly.csv   # model output with day counts; check `partial` before comparing months
python scripts/query.py hddpace Newark 2027-01 --strike 500   # month to date against a strike (not a forecast)
python scripts/query.py freshness            # exit 2 if a city is missing its latest ended day(s); --max-lag-days
python scripts/query.py hddpayoff Newark 2026-12 --strike 450 --per-degree-day 20   # hypothetical HDD call (--put, --cap); full months only
python scripts/query.py latest --complete-only    # latest ended local date per city, still model output
python -m pytest                 # offline test suite (in-memory DuckDB)
```

`daily_update.py` exits non-zero if any data quality check fails, so a bad
ingest is loud instead of silent. Re-runs are idempotent: already-loaded
city/hour rows are skipped. The latest dashboard lives at
[reports/dashboard.md](reports/dashboard.md); forecast days are shaded on the
chart. Note the source is the Open-Meteo forecast endpoint for all dates:
past days are the model's `past_days` output, not ground-station observations.

The daily update also warns when a calendar day is missing from a city's stored history, including restored days that have no hourly rows.

The dashboard counts days reaching illustrative wind levels as well as rain levels. It compares the wind levels between Newark and New York to show basis risk, and does the same for cold levels on the daily minimum temperature.

## Why DuckDB

Embedded, zero-ops, and speaks great SQL - the same layered-model pattern
(raw -> staging -> marts) used with Snowflake/BigQuery/dbt, but runnable on a
laptop in seconds.

## Committing

`scripts/safe_commit.sh "message"` runs the test suite and commits only if it passes (fail-closed: a failing test, a collection error or no passing tests blocks the commit). It does not push.

`python scripts/query.py dry` lists each city's longest run of complete days under 1 mm precipitation (model output; the same illustrative cutoff as the dashboard's dry-day streaks).

`python scripts/query.py unusual [--z 2.0]` lists complete days whose average temperature is at least z sample standard deviations from the same city's mean over the warehouse's complete days (cities need 14 or more). It uses the window's own mean and spread, so a seasonal trend alone can produce large z-scores at the ends of the window; it is a screening view, not a climate anomaly.

`python scripts/query.py swings` shows the largest day-to-day changes in average temperature between consecutive complete days (model output, no threshold).

`python scripts/query.py wet3` shows each city's wettest three consecutive complete days (model output, no threshold).

`python scripts/query.py windy` lists the complete city-days with the highest peak hourly wind (model output, no threshold).
`python scripts/query.py hottest` lists the complete city-days with the highest hourly temperature (model output, not a heat index).

`python scripts/query.py cold` lists the complete city-days with the lowest hourly temperature (model output, no frost threshold).
`python scripts/query.py levels cold 0 -3 -8` counts complete days per city at levels you choose (`rain` in mm, `wind` in km/h, `cold` in C). Model output, not contract terms.

`python scripts/query.py monthly` gives per city and month: complete-day count, mean daily temperature, total rain and peak wind. The command flags partial months and shows available versus calendar days; partial-month rainfall totals are not directly comparable to full-month totals.

`python scripts/query.py freeze [--below C]` counts complete days per city whose lowest hourly temperature is at or below the threshold (default 0 C, a plain default and not an official frost definition), with the share of complete days. Useful as a cold-exposure input for claims or clinic-demand studies.

`python scripts/query.py windydays [--above 50]` counts complete days per city whose highest hourly model wind speed is at or above the threshold, with the share of complete days. Plain threshold, not an official wind-warning definition.

`python scripts/query.py hotdays [--above 30]` counts complete days per city whose highest hourly model temperature is at or above the threshold (default 30 C, a plain default and not an official heat-alert definition or heat index), with the share of complete days.

`python scripts/query.py coldstreak [--below 0]` reports the longest run of consecutive complete days per city whose lowest hourly model temperature is at or below the threshold (a missing day ends a run; in-progress days are excluded). Plain threshold, not an official cold-snap definition.

`python scripts/query.py hotstreak [--above 30]` reports the longest run of consecutive complete days per city whose highest hourly model temperature is at or above the threshold (a missing day ends a run; in-progress days are excluded). Plain threshold, not an official heat-wave definition.

`python scripts/query.py wetdays [--mm 1]` counts complete days per city with at least that much model-output rain (default 1 mm, the same illustrative cutoff as the dry-day streaks) and the share of complete days.
`python scripts/query.py dd [--base 18]` sums heating and cooling degree days per city from daily average model temperature. The base is an illustrative choice and the average is a coarse proxy.

`python scripts/query.py wetintensity [--mm 1]` gives, for days at or above the wet cutoff, each city's mean and largest daily model-output rain and the wet days counted (how much, where `wetdays` says how often). Few wet days make the mean noisy.

`python scripts/query.py latestanomaly` compares each city's latest complete day's average temperature with its other complete days in the window (difference in C and a z-score, at least 14 days). If the latest usable date is older than local yesterday, the command shows how far back it is. The window is short and spans a turning season, so it is not a comparison with climate normals.

`python scripts/query.py weekly [--last N]` summarizes each city by Monday-start week over complete days (day count, mean temperature, total rain, peak wind) for the last N weeks (default 4). A week with fewer than 7 complete days is marked partial. On `weekly` and `monthly`, `--full-periods` omits partial periods; it checks dates, not hourly completeness.

`python scripts/query.py tempwind` gives each city's Pearson correlation between daily average temperature and daily peak wind over complete days (at least 14). It is one linear coefficient on a short window and says nothing about cause.

`python scripts/query.py wetwind [--mm 1]` compares each city's mean daily peak wind on wet complete days with dry ones (at least 3 of each). It compares two small groups of days, runs no test and says nothing about cause.

`python scripts/query.py wettemp [--mm 1]` does the same for mean daily average temperature. A turning season can drive the gap; it is two small groups of days, no test, no cause.

`python scripts/query.py rainconc` shows what share of each city's rain fell on its wettest day and its three wettest days over complete days (at least 14), and lists the positive-rain dates behind the shares (earliest first on ties). One storm can dominate a short window; it describes this window, not the climate.

`python scripts/query.py tempslope` gives each city's least-squares slope of daily average temperature over the complete days in the window (C per week, at least 14 days). It describes this short window, which mostly shows the season turning, and is not a climate trend.

`python scripts/query.py dailyrange` shows each city's mean and largest high-minus-low hourly model temperature gap over complete days, a coarse day-night swing measure.

`python scripts/query.py range` lists the complete city-days with the widest spread between the highest and lowest hourly temperature (model output, no threshold).

`python scripts/query.py coverage` shows per city how many days the mart holds, how many are complete versus in progress, the first and last day, and total and longest-run missing dates between them. This measures date coverage, not hourly completeness.
