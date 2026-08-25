#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED laboratory-CONFIRMED cases and
confirmed deaths for the 2026 Bundibugyo virus disease (BDBV) outbreak.

forecast_date : 2026-08-25 (Tuesday, from the run context)
Countries     : DRC (ongoing transmission) and Uganda (declared over 2026-07-28 ->
                re-introduction hazard, kept for comparability with prior runs)
Output        : forecasts/numbers/2026-08-25_full.csv
Reasoning     : reasoning/2026-08-25_numbers-forecast-full.md

ALL outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv           (INSP sitrep daily cumulative series)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance / INSP post + PDF URLs)
  data/spread-summaries/spread_summary.json             (INSP N 093-0100, Africa CDC No. 91, WHO 14)
  data/context-summaries/context_summary.json           (surveillance / data-quality / risk)
  data/npi-summaries/npi_summary.json                   (alerts, contacts, IPC, PoE, burials)
  data/pharma-summaries/pharma_summary.json             (beds, therapeutics, ERVEBO deployment)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
Method/parameters taken from the literature are cited in the reasoning file.  No current-outbreak
number is taken from the web and no number is taken from memory.

Run:  python3 forecasts/numbers/2026-08-25_numbers_model.py
"""

import csv
import os
import sys
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = date(2026, 8, 25)
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-08-25_full.csv")
SEED = 20260825
NDRAW = 400_000

rng = np.random.default_rng(SEED)


def hr(t=""):
    print("\n" + "=" * 100)
    if t:
        print(t)
        print("=" * 100)


# ==================================================================================================
# 1. DRC daily cumulative CONFIRMED cases / deaths, with the repository's own repairs
# ==================================================================================================
hr("1. DRC daily series: load, repair, verify")

raw = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        if row["date"]:
            raw[date.fromisoformat(row["date"])] = row

# ---- Repairs, all forced by the repository itself and all reconciled against spread_summary.json,
# ---- which quotes the INSP situation-report numbers by reporting day.
#
# (a) 2026-08-06 is a mis-parse of INSP N084's header grid ("5" affected provinces, "53" affected
#     health zones) landing in the cases/deaths columns.  Dropped; true 6 Aug values in (e).
DROP = [date(2026, 8, 6)]
#
# (b) The row labelled 2026-08-08 carries 4209/1916/828, which spread_summary.json attributes to
#     INSP N085 "for the reporting day of 7 August 2026" (Africa CDC brief No. 82, same reporting
#     date).  8 August is 4294/1960 (INSP N086 / Africa CDC No. 83).  Re-dated.
#
# (c) 2026-08-12/13/14: the deaths and recovered columns are swapped in the scrape (634/749/777 in
#     the deaths slot; 2184/2214/2272 in the recovered slot).  spread_summary.json gives INSP
#     N090/091/092 national confirmed deaths as exactly 2184/2214/2272.
SWAP_DEATHS_FROM_RECOVERED = [date(2026, 8, 12), date(2026, 8, 13), date(2026, 8, 14)]
#
# (d) NEW THIS RUN.  The metadata's `insp_fallback` / `insp_gap_fallbacks` scraped the INSP post
#     grids for 16, 18, 21 and 22 August and mis-assigned the indicator labels:
#       2026-08-16  cases 5021, "recovered" 1061            -> 1061 IS recoveries; deaths missing
#       2026-08-18  cases 5208, "recovered" 2476            -> 2476 IS the DEATHS count (N096)
#       2026-08-21  "cases" 2606, "recovered" 5458          -> cases 5458, deaths 2606 (N099)
#       2026-08-22  "cases" 2642, "recovered" 1200          -> deaths 2642, recoveries 1200 (N0100);
#                                                              the CASES value 5514 is absent
#     Every replacement value below is quoted verbatim in spread_summary.json for the matching
#     INSP situation report, so the daily series is rebuilt from the summaries for 16-22 August.
#
# (e) Gap fills, every value quoted verbatim from spread_summary.json.
GAPFILL = {
    date(2026, 8, 5):  (4053, 1850),   # INSP N083 (Africa CDC No. 80 prints 1851; INSP used)
    date(2026, 8, 6):  (4120, 1887),   # INSP N084 / Africa CDC No. 81
    date(2026, 8, 7):  (4209, 1916),   # INSP N085 / Africa CDC No. 82 (the row mislabelled 8 Aug)
    date(2026, 8, 8):  (4294, 1960),   # INSP N086 / Africa CDC No. 83
    date(2026, 8, 16): (5021, 2378),   # INSP N094 / Africa CDC No. 91 / WHO report 14
    date(2026, 8, 17): (5105, 2420),   # INSP N095
    date(2026, 8, 18): (5208, 2476),   # INSP N096
    date(2026, 8, 19): (5290, 2516),   # INSP N097 (incl. +1 retrospective Tshopo case)
    date(2026, 8, 20): (5375, 2557),   # INSP N098
    date(2026, 8, 21): (5458, 2606),   # INSP N099
    date(2026, 8, 22): (5514, 2642),   # INSP N0100 (incl. +1 reconciled Haut-Uele case)
}

CASES, DEATHS = {}, {}
for d, row in raw.items():
    if d in DROP:
        continue
    c = row["national_cumulative_confirmed_cases"]
    k = row["national_cumulative_confirmed_deaths"]
    r = row["national_cumulative_recovered_cases"]
    if d in SWAP_DEATHS_FROM_RECOVERED:
        k = r                                     # repair (c)
    if d == date(2026, 8, 8):
        d = date(2026, 8, 7)                      # repair (b): the row carries the 7 Aug reporting day
    if d in GAPFILL:
        continue                                  # repairs (d)/(e) - taken from the summaries below
    if c:
        CASES[d] = int(c)
    if k:
        DEATHS[d] = int(k)
for d, (c, k) in GAPFILL.items():
    CASES[d], DEATHS[d] = c, k

# The GitHub-processed per-indicator CSVs of INRB-UMIE/BDBV2026-Data (the authoritative mirror of
# the INSP sitreps) run to 2026-08-20 = 5375/2557; the metadata records exactly that.  Assert it.
assert (CASES[date(2026, 8, 20)], DEATHS[date(2026, 8, 20)]) == (5375, 2557)

ANCHOR_DATE = max(CASES)
ANCHOR_CASES, ANCHOR_DEATHS = CASES[ANCHOR_DATE], DEATHS[ANCHOR_DATE]
assert ANCHOR_DATE == date(2026, 8, 22), ANCHOR_DATE
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (5514, 2642)

# Provincial recomposition at the anchor (INSP N0100, reporting day 22 Aug, via spread_summary.json)
PROV_22 = {"Ituri": (4607, 2065), "North Kivu": (714, 490), "Haut-Uele": (173, 77),
           "Tshopo": (15, 7), "South Kivu": (3, 1), "Bas Uele": (2, 1)}
assert sum(v[0] for v in PROV_22.values()) == ANCHOR_CASES        # cases sum EXACTLY
prov_deaths = sum(v[1] for v in PROV_22.values())
assert prov_deaths == ANCHOR_DEATHS - 1                            # documented 1-unit stale-snapshot gap
# Same recomposition at 2026-08-15 (INSP N093) for the bottom-up growth read.
PROV_15 = {"Ituri": (4194, 1838), "North Kivu": (596, 417), "Haut-Uele": (138, 62),
           "Tshopo": (13, 6), "South Kivu": (3, 1), "Bas Uele": (1, 1)}
assert sum(v[0] for v in PROV_15.values()) == CASES[date(2026, 8, 15)] == 4945
assert sum(v[1] for v in PROV_15.values()) == DEATHS[date(2026, 8, 15)] == 2325

print(f"anchor {ANCHOR_DATE}  cases={ANCHOR_CASES}  deaths={ANCHOR_DEATHS}  "
      f"cumulative CFR={ANCHOR_DEATHS / ANCHOR_CASES:.3%}")
print("provincial cases sum to the national anchor exactly; provincial deaths sum to "
      f"{prov_deaths} (Tshopo quoted to 19 Aug, Bas Uele to 18 Aug -> 1-unit stale-snapshot gap)")

days = sorted(CASES)
daily_new_cases, daily_new_deaths = {}, {}
for p, d in zip(days, days[1:]):
    if (d - p).days == 1:                 # consecutive reported sitrep days only
        daily_new_cases[d] = CASES[d] - CASES[p]
        daily_new_deaths[d] = DEATHS[d] - DEATHS[p]
print("\nreporting day |  cum cases  new | cum deaths  new")
for d in [x for x in days if x >= date(2026, 8, 2)]:
    if d in daily_new_cases:
        print(f"  {d} {d:%a} |   {CASES[d]:5d} {daily_new_cases[d]:4d} |    "
              f"{DEATHS[d]:5d} {daily_new_deaths[d]:4d}")
    else:
        print(f"  {d} {d:%a} |   {CASES[d]:5d}    - |    {DEATHS[d]:5d}    -")
assert min(daily_new_cases.values()) >= 0 and min(daily_new_deaths.values()) >= 0
assert all(b >= a for a, b in zip(days, days[1:]))

# ==================================================================================================
# 2. Frame: Sunday week-endings, anchors, horizons
# ==================================================================================================
hr("2. Frame")

# Reporting week-ending is Sunday - verified, not assumed: WHO's weekly external situation reports
# carry data "as of" 19 Jul, 26 Jul (report 11), 2 Aug (report 12) and 16 Aug 2026 (report 14).
for who_asof in (date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2), date(2026, 8, 16)):
    assert who_asof.weekday() == 6

h = FORECAST_DATE
while h.weekday() != 6:
    h += timedelta(days=1)
HORIZON_DATES = [h + timedelta(days=7 * i) for i in range(4)]
for d in HORIZON_DATES:
    assert d.weekday() == 6 and d >= FORECAST_DATE
print("forecast_date", FORECAST_DATE, f"({FORECAST_DATE:%A})")
print("horizon dates ", [f"{d} ({d:%a})" for d in HORIZON_DATES])

DRC_SPANS = [(HORIZON_DATES[0] - ANCHOR_DATE).days] + [7, 7, 7]
DRC_DFA = [(d - ANCHOR_DATE).days for d in HORIZON_DATES]
print(f"DRC    anchor {ANCHOR_DATE}: {ANCHOR_CASES} cases / {ANCHOR_DEATHS} deaths, "
      f"days_from_anchor {DRC_DFA}, window spans {DRC_SPANS} d")

# Uganda: Africa CDC brief No. 83 (reporting date 2026-08-08) prints continental totals
# 4314 cases / 1962 deaths = DRC 4294/1960 + Uganda 20/2.  WHO weekly external situation report 14
# (data as of 2026-08-16) records Uganda at 31 consecutive days without a confirmed case since the
# last patient's discharge on 2026-07-16, all contacts having completed follow-up - so 20/2 still
# holds on 2026-08-16, the newest in-repo date on which Uganda's status is affirmed.
UG_ANCHOR_DATE = date(2026, 8, 16)
UG_CASES, UG_DEATHS = 20, 2
assert 4294 + UG_CASES == 4314 and 1960 + UG_DEATHS == 1962
UG_SPANS = [(HORIZON_DATES[0] - UG_ANCHOR_DATE).days] + [7, 7, 7]
UG_DFA = [(d - UG_ANCHOR_DATE).days for d in HORIZON_DATES]
UG_LAST_CASE = date(2026, 6, 21)
print(f"Uganda anchor {UG_ANCHOR_DATE}: {UG_CASES} cases / {UG_DEATHS} deaths, "
      f"days_from_anchor {UG_DFA}, window spans {UG_SPANS} d; "
      f"{(FORECAST_DATE - UG_LAST_CASE).days} case-free days at forecast_date")

# ==================================================================================================
# 3. DRC growth read
# ==================================================================================================
hr("3. DRC growth and CFR read")


def cum_on(d, series):
    """Cumulative on date d, linearly interpolated across missing sitrep days."""
    if d in series:
        return float(series[d])
    ks = sorted(series)
    lo = max([k for k in ks if k < d], default=None)
    hi = min([k for k in ks if k > d], default=None)
    if lo is None or hi is None:
        return float("nan")
    f = (d - lo).days / (hi - lo).days
    return series[lo] + f * (series[hi] - series[lo])


# --- 3.1 day-of-week index, estimated on observed-to-observed days 2026-07-30 .. 2026-08-22 ------
dow_vals = {i: [] for i in range(7)}
for d in sorted(daily_new_cases):
    # only consecutive pairs of directly reported sitrep days (no interpolation across gaps)
    if d >= date(2026, 7, 30) and d in CASES and (d - timedelta(days=1)) in CASES:
        dow_vals[d.weekday()].append(daily_new_cases[d])
grand = np.mean([v for l in dow_vals.values() for v in l])
DOW = {i: float(np.mean(dow_vals[i]) / grand) for i in range(7)}
n_dow = sum(len(l) for l in dow_vals.values())
print(f"day-of-week index (31 Jul - 22 Aug, n={n_dow} consecutive reported days, "
      f"grand mean {grand:.1f} cases/day):")
print("   " + "  ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]} {DOW[i]:.3f} "
                        f"(n={len(dow_vals[i])})" for i in range(7)))

# --- 3.2 weekly (Sunday week-ending) series, backlog-adjusted ------------------------------------
# WHO weekly external situation report 11 flagged 272 retrospective cases / 174 retrospective deaths
# inside the week ending 2026-07-26 (the 22 July DHIS2 harmonisation of the Ituri and North Kivu
# provincial databases).  Removed from that week only; reports 12 and 14 flag no such component.
BACKLOG = {date(2026, 7, 26): (272, 174)}
WEEK_ENDS = [date(2026, 7, 12), date(2026, 7, 19), date(2026, 7, 26),
             date(2026, 8, 2), date(2026, 8, 9), date(2026, 8, 16)]
print("\nweek ending    new cases  new deaths   adj.cases  adj.deaths   ratio    psi")
wk_c, wk_k = [], []
for we in WEEK_ENDS:
    c = cum_on(we, CASES) - cum_on(we - timedelta(days=7), CASES)
    k = cum_on(we, DEATHS) - cum_on(we - timedelta(days=7), DEATHS)
    ac = c - BACKLOG.get(we, (0, 0))[0]
    ak = k - BACKLOG.get(we, (0, 0))[1]
    ratio = ac / wk_c[-1] if wk_c else float("nan")
    wk_c.append(ac)
    wk_k.append(ak)
    print(f"  {we}     {c:6.0f}      {k:6.0f}      {ac:6.0f}      {ak:6.0f}   {ratio:6.3f}  {ak/ac:6.3f}")

# Partial week ending 2026-08-23: Mon 17 - Sat 22 observed (6 of 7 days), Sunday 23 not yet reported.
# Right-truncation is corrected with the day-of-week index rather than a flat x7/6, because Sunday
# is a LOW reporting day here (index 0.87), so x7/6 would overstate the week.
part_c = CASES[ANCHOR_DATE] - CASES[date(2026, 8, 16)]
part_k = DEATHS[ANCHOR_DATE] - DEATHS[date(2026, 8, 16)]
obs_idx = sum(DOW[i] for i in (0, 1, 2, 3, 4, 5))
full_idx = sum(DOW.values())
now_c = part_c * full_idx / obs_idx
now_k = part_k * full_idx / obs_idx
print(f"  2026-08-23 (6 d observed) {part_c:6.0f}      {part_k:6.0f}   -> DOW-corrected "
      f"{now_c:6.0f}      {now_k:6.0f}   {now_c/wk_c[-1]:6.3f}  {now_k/now_c:6.3f}"
      f"   [naive x7/6 would give {part_c*7/6:.0f}]")
wk_c.append(now_c)
wk_k.append(now_k)
WEEK_ENDS = WEEK_ENDS + [date(2026, 8, 23)]


def ols_log(y):
    x = np.arange(len(y), dtype=float)
    ly = np.log(np.asarray(y, dtype=float))
    b, a = np.polyfit(x, ly, 1)
    fit = a + b * x
    res = ly - fit
    s2 = res @ res / (len(y) - 2)
    se = float(np.sqrt(s2 / ((x - x.mean()) @ (x - x.mean()))))
    return float(a), float(b), se, float(np.sqrt(s2))


print("\nlog-linear fits on the backlog-adjusted weekly series")
a5, b5, se5, sd5 = ols_log(wk_c[-5:])            # 26 Jul .. 23 Aug
print(f"  5 weekly points (26 Jul-23 Aug): slope {b5:+.5f}/wk -> ratio {np.exp(b5):.4f}  "
      f"SE {se5:.5f}  95% CI ratio [{np.exp(b5-1.96*se5):.3f}, {np.exp(b5+1.96*se5):.3f}]  "
      f"resid sd {sd5:.3f}")
a6, b6, se6, sd6 = ols_log(wk_c[-6:])
print(f"  6 weekly points (19 Jul-23 Aug): slope {b6:+.5f}/wk -> ratio {np.exp(b6):.4f}  "
      f"SE {se6:.5f}  95% CI ratio [{np.exp(b6-1.96*se6):.3f}, {np.exp(b6+1.96*se6):.3f}]")

# daily log-linear fit on the 20 observed daily new counts 3-22 August
dn = [daily_new_cases[date(2026, 8, d)] for d in range(3, 23)]
ad, bd, sed, sdd = ols_log(dn)
print(f"  20 daily points (3-22 Aug):      slope {bd:+.5f}/day -> weekly ratio {np.exp(7*bd):.4f}  "
      f"SE(wk) {7*sed:.5f}  95% CI weekly [{np.exp(7*(bd-1.96*sed)):.3f}, "
      f"{np.exp(7*(bd+1.96*sed)):.3f}]  resid sd {sdd:.3f}")
lvl_daily_fit = float(np.exp(ad + bd * 19))
print(f"     -> fitted daily level at the anchor (22 Aug): {lvl_daily_fit:.1f} cases/day")

# inverse-variance blend of the weekly and daily slope estimates
v_w, v_d = se5 ** 2, (7 * sed) ** 2
b_blend = (b5 / v_w + 7 * bd / v_d) / (1 / v_w + 1 / v_d)
print(f"  inverse-variance blend of the two slopes: {b_blend:+.5f}/wk -> ratio {np.exp(b_blend):.4f}")

# --- 3.3 level reads at the anchor ---------------------------------------------------------------
print("\nlevel reads at the anchor 2026-08-22 (confirmed cases/day)")
for n in (4, 6, 7, 10, 14, 21):
    p = ANCHOR_DATE - timedelta(days=n)
    print(f"  last {n:2d} days: {(CASES[ANCHOR_DATE]-CASES[p])/n:6.2f} cases/day, "
          f"{(DEATHS[ANCHOR_DATE]-DEATHS[p])/n:5.2f} deaths/day, "
          f"psi {(DEATHS[ANCHOR_DATE]-DEATHS[p])/(CASES[ANCHOR_DATE]-CASES[p]):.3f}")
print(f"  daily log-linear fit at 22 Aug: {lvl_daily_fit:6.2f} cases/day")
# 22 August is the weakest reporting day of the period (55 new confirmations, alerts down 30% to
# 1164, PoE reporting completeness low) so the raw 7-day mean is a slight under-read.
dow_repl = sum(daily_new_cases[date(2026, 8, d)] for d in range(16, 22)) + DOW[5] * grand
print(f"  last 7 days with 22 Aug replaced by its DOW expectation: {dow_repl/7:6.2f} cases/day")

# --- 3.4 bottom-up provincial recomposition ------------------------------------------------------
print("\nbottom-up provincial recomposition, 15 Aug -> 22 Aug (7 d), vs 7 Aug -> 15 Aug (8 d)")
PROV_07 = {"Ituri": 3636, "North Kivu": 470, "Haut-Uele": 91, "Tshopo": 9,
           "South Kivu": 3, "Bas Uele": 0}
assert sum(PROV_07.values()) == CASES[date(2026, 8, 7)] == 4209
print("  province      15 Aug -> 22 Aug   +7d   /day   (7-15 Aug /day)   direction")
for p in PROV_22:
    a, b = PROV_15[p][0], PROV_22[p][0]
    prev = (PROV_15[p][0] - PROV_07[p]) / 8
    print(f"  {p:<12} {a:6d} -> {b:6d}  {b-a:+5d}  {(b-a)/7:6.2f}        {prev:6.2f}        "
          f"{'slowing' if (b-a)/7 < prev - .3 else ('rising' if (b-a)/7 > prev + .3 else 'flat')}")
tot_now = (ANCHOR_CASES - CASES[date(2026, 8, 15)]) / 7
tot_prev = (CASES[date(2026, 8, 15)] - CASES[date(2026, 8, 7)]) / 8
print(f"  {'TOTAL':<12} {4945:6d} -> {5514:6d}  {569:+5d}  {tot_now:6.2f}        {tot_prev:6.2f}")

# --- 3.5 central path -----------------------------------------------------------------------------
LAMBDA0 = 83.0          # confirmed cases/day, instantaneous at 2026-08-22 (see 3.3)
G_WEEK = 1.012          # central undamped weekly growth (inverse-variance blend, rounded)
PHI = 0.85              # damped trend, Gardner & McKenzie 1985 (usual range 0.80-0.98)
r1 = np.log(G_WEEK)
R_CENTRAL = np.array([r1 * PHI ** k for k in range(4)])
print(f"\ncentral level lambda0 = {LAMBDA0:.1f} cases/day at {ANCHOR_DATE}")
print(f"central weekly growth {G_WEEK:.4f}, damped with phi = {PHI}: step ratios "
      + ", ".join(f"{np.exp(r):.4f}" for r in R_CENTRAL))

lam, central = LAMBDA0, []
for k, span in enumerate(DRC_SPANS):
    tot = 0.0
    for _ in range(span):
        lam *= np.exp(R_CENTRAL[k] / 7)
        tot += lam
    central.append(tot)
print("central weekly-new cases:", [round(c) for c in central],
      "-> cumulative", [ANCHOR_CASES + round(sum(central[:i + 1])) for i in range(4)])
flat = LAMBDA0 * np.array(DRC_SPANS)
print(f"flat-incidence counterfactual at lambda0: {[round(f) for f in flat]} "
      f"-> cumulative at +4 = {ANCHOR_CASES + round(flat.sum())} "
      f"({100*(sum(central)/flat.sum()-1):+.1f}% vs the central path)")

# --- 3.6 R_eff diagnostic (NOT used to generate the forecast) -------------------------------------
GI_MEAN, GI_SD = 15.4, 9.3      # Nash et al. 2024 serial interval used as generation interval
print("\nR_eff diagnostic (Wallinga-Lipsitch Euler-Lotka, gamma GI mean 15.4 d / sd 9.3 d):")
for lab, ratio in [("w/e 2026-08-02", wk_c[3] / wk_c[2]), ("w/e 2026-08-09", wk_c[4] / wk_c[3]),
                   ("w/e 2026-08-16", wk_c[5] / wk_c[4]), ("w/e 2026-08-23 (nowcast)", wk_c[6] / wk_c[5]),
                   ("weekly-fit slope", float(np.exp(b5))), ("central path step 1", G_WEEK)]:
    r_day = np.log(ratio) / 7.0
    R = (1 + r_day * GI_SD ** 2 / GI_MEAN) ** (GI_MEAN ** 2 / GI_SD ** 2)
    print(f"  {lab:<26} ratio {ratio:.3f}  ->  R_eff {R:.2f}")

# --- 3.7 deaths: lag-blended incident CFR ---------------------------------------------------------
print("\nincident ratio psi = new confirmed deaths / new confirmed cases")
print("week ending   psi (same window)   psi' (lag-blended 0.65 cur + 0.35 prev)")
for i in range(1, len(wk_c)):
    blend = 0.65 * wk_c[i] + 0.35 * wk_c[i - 1]
    print(f"  {WEEK_ENDS[i]}        {wk_k[i]/wk_c[i]:.3f}                {wk_k[i]/blend:.3f}")
PSI = 0.545            # central lag-blended incident CFR
PSI_DRIFT = 0.003      # +0.3 %/week
print(f"psi' central {PSI:.3f}, drift {PSI_DRIFT:+.3%}/week")
print(f"anchor cumulative CFR {ANCHOR_DEATHS/ANCHOR_CASES:.3%}; resolved-outcome CFR "
      f"{ANCHOR_DEATHS/(ANCHOR_DEATHS+1200):.3%} (1200 recoveries, INSP N0100); "
      f"{ANCHOR_CASES-ANCHOR_DEATHS-1200} confirmed cases with no recorded outcome")

# ==================================================================================================
# 4. DRC Monte-Carlo
# ==================================================================================================
hr("4. DRC simulation")

SD_STEP1 = 0.115        # log-level uncertainty at step 1 (level reads span 76.5-87.1/day)
SD_RW = 0.130           # per-step log-level random walk (Funk et al.: calibration decays past ~2 wk)
SD_GOFF = 0.045         # persistent per-path weekly log-growth offset (trend sign has flipped 3x)
NB_CASES, NB_DEATHS = 110.0, 85.0
P_DUMP, DUMP_MED, DUMP_SIG, DUMP_CFR = 0.12, 120.0, 0.70, 0.55
P_CTRL, CTRL_R = 0.20, -0.09            # "control takes hold" regime, applied from +2
P_EXPD, EXPD_R = 0.11, +0.06            # "renewed expansion / urban seeding" regime, from +2
PSI_SIG, PSI_RW = 0.085, 0.050
CFR_LO, CFR_HI = 0.43, 0.57

goff = rng.normal(0.0, SD_GOFF, NDRAW)
ctrl = rng.random(NDRAW) < P_CTRL
expd = (~ctrl) & (rng.random(NDRAW) < P_EXPD)
psi = np.exp(rng.normal(np.log(PSI), PSI_SIG, NDRAW))

lam = np.full(NDRAW, LAMBDA0)
cum_c = np.full(NDRAW, float(ANCHOR_CASES))
cum_k = np.full(NDRAW, float(ANCHOR_DEATHS))
prev_rate = LAMBDA0
new_c, new_k, cc, ck = [], [], [], []

for k, span in enumerate(DRC_SPANS):
    r = R_CENTRAL[k] + goff
    if k >= 1:
        r = r + np.where(ctrl, CTRL_R, 0.0) + np.where(expd, EXPD_R, 0.0)
    lam = lam * np.exp(r * span / 7.0)                       # end-of-window level
    rate = lam * np.exp(-r * span / 14.0)                    # mid-window mean daily rate
    u = rng.normal(0.0, SD_STEP1 if k == 0 else SD_RW, NDRAW)
    rate = rate * np.exp(u)
    lam = lam * np.exp(u)

    mean_c = rate * span
    p = NB_CASES / (NB_CASES + mean_c)
    draw_c = rng.negative_binomial(NB_CASES, p).astype(float)

    # further harmonisation / consolidation dump
    hit = rng.random(NDRAW) < (1 - (1 - P_DUMP) ** (span / 7.0))
    dump = np.where(hit, np.exp(rng.normal(np.log(DUMP_MED), DUMP_SIG, NDRAW)), 0.0)
    draw_c = draw_c + dump

    psi = psi * np.exp(rng.normal(PSI_DRIFT, PSI_RW, NDRAW))
    blended = 0.65 * rate + 0.35 * (prev_rate if k == 0 else prev_rate_arr)
    mean_k = psi * blended * span + DUMP_CFR * dump
    pk = NB_DEATHS / (NB_DEATHS + mean_k)
    draw_k = rng.negative_binomial(NB_DEATHS, pk).astype(float)

    prev_rate_arr = rate
    prev_cum_k = ck[-1] if ck else np.full(NDRAW, float(ANCHOR_DEATHS))
    cum_c = cum_c + draw_c
    cum_k = cum_k + draw_k
    # guard rails: cumulative CFR inside a data-supported band, cumulative deaths never decrease
    cum_k = np.clip(cum_k, CFR_LO * cum_c, CFR_HI * cum_c)
    cum_k = np.maximum(cum_k, prev_cum_k)
    draw_k = cum_k - prev_cum_k

    new_c.append(draw_c); new_k.append(draw_k); cc.append(cum_c.copy()); ck.append(cum_k.copy())

QS = [5, 25, 50, 75, 95]


def q(a):
    return [int(round(x)) for x in np.percentile(a, QS)]


print("DRC new cases (median, 50 %, 90 %) and cumulative")
for i in range(4):
    a, b, c, d, e = q(new_c[i])
    A, B, C, D, E = q(cc[i])
    print(f"  +{i+1} {HORIZON_DATES[i]} ({DRC_SPANS[i]} d)  new {c:5d} [{b},{d}] ({a},{e})   "
          f"cum {C:5d} [{B},{D}] ({A},{E})")
print("DRC new deaths and cumulative")
for i in range(4):
    a, b, c, d, e = q(new_k[i])
    A, B, C, D, E = q(ck[i])
    print(f"  +{i+1} {HORIZON_DATES[i]}          new {c:5d} [{b},{d}] ({a},{e})   "
          f"cum {C:5d} [{B},{D}] ({A},{E})")

# ==================================================================================================
# 5. Uganda: re-introduction hazard
# ==================================================================================================
hr("5. Uganda simulation (re-introduction hazard; outbreak declared over 2026-07-28)")

HAZ_MED, HAZ_SIG = 0.080, 0.50     # weekly probability of >=1 newly confirmed case
SIZES = np.array([1, 2, 3, 4, 5, 6, 8, 12])
SIZEP = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])
UG_CFR = 0.10                      # Uganda's own realised CFR, 2/20
SPLIT_NOW = 0.60                   # share of a cluster confirmed in the introduction window

wks_free = (FORECAST_DATE - UG_LAST_CASE).days / 7.0
print(f"{(FORECAST_DATE-UG_LAST_CASE).days} case-free days ({wks_free:.2f} weeks) since the last "
      f"confirmed case {UG_LAST_CASE}; rule-of-three upper bound on the weekly hazard "
      f"= 3/{wks_free:.2f} = {3/wks_free:.3f}/week")
haz = np.exp(rng.normal(np.log(HAZ_MED), HAZ_SIG, NDRAW))
print(f"hazard ~ LogNormal(ln {HAZ_MED}, {HAZ_SIG}): median {np.median(haz):.3f}, "
      f"mean {haz.mean():.3f}, 95th pct {np.percentile(haz,95):.3f} per week")

ug_new_c, ug_new_k, ug_cc, ug_ck = [], [], [], []
carry = np.zeros(NDRAW)
ucc = np.full(NDRAW, float(UG_CASES))
uck = np.full(NDRAW, float(UG_DEATHS))
any_case = np.zeros(NDRAW, dtype=bool)
for k, span in enumerate(UG_SPANS):
    p_intro = 1 - (1 - np.clip(haz, 0, 0.95)) ** (span / 7.0)
    intro = rng.random(NDRAW) < p_intro
    size = rng.choice(SIZES, size=NDRAW, p=SIZEP) * intro
    now = np.floor(size * SPLIT_NOW + rng.random(NDRAW) * 0.999).astype(float)
    now = np.minimum(now, size)
    later = size - now
    c = now + carry
    carry = later
    kd = rng.binomial(np.maximum(c, 0).astype(int), UG_CFR).astype(float)
    any_case |= c > 0
    ucc = ucc + c
    uck = uck + kd
    ug_new_c.append(c); ug_new_k.append(kd); ug_cc.append(ucc.copy()); ug_ck.append(uck.copy())
    print(f"  +{k+1} {HORIZON_DATES[k]} ({span:2d} d): P(>=1 newly confirmed case) "
          f"{(c>0).mean():.3%}   E[new cases] {c.mean():.3f}")
print(f"cumulative probability of any newly confirmed case within the four weeks: {any_case.mean():.1%}")

# ==================================================================================================
# 6. Assemble, enforce the reporting invariants, write the CSV
# ==================================================================================================
hr("6. Assemble and self-check")

HDR = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
       "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]


def bounds(sample, med=None):
    lo90, lo50, m, hi50, hi90 = q(sample)
    if med is not None:
        m = med
    lo50 = min(lo50, m); lo90 = min(lo90, lo50)
    hi50 = max(hi50, m); hi90 = max(hi90, hi50)
    return [max(0, int(v)) for v in (m, lo50, hi50, lo90, hi90)]


def build(country, anchor_date, dfa, anchor_c, anchor_k, nc, nk, cumc, cumk,
          floor_new_k_hi90=0, floor_cum_k_hi90=0):
    rows = []
    med_nc = [int(round(np.percentile(nc[i], 50))) for i in range(4)]
    med_nk = [int(round(np.percentile(nk[i], 50))) for i in range(4)]
    for metric, news, cums, anchor, med_new, fnew, fcum in [
            ("cases", nc, cumc, anchor_c, med_nc, 0, 0),
            ("deaths", nk, cumk, anchor_k, med_nk, floor_new_k_hi90, floor_cum_k_hi90)]:
        run = anchor
        prev_w50 = prev_w90 = -1
        for i in range(4):
            m, l5, h5, l9, h9 = bounds(news[i], med_new[i])
            h9 = max(h9, fnew)
            h5 = min(h5, h9)
            # intervals must widen with the horizon
            if h5 - l5 < prev_w50:
                grow = (prev_w50 - (h5 - l5)) / 2.0
                l5 = max(0, int(np.floor(l5 - grow))); h5 = int(np.ceil(h5 + grow))
            if h9 - l9 < prev_w90:
                grow = (prev_w90 - (h9 - l9)) / 2.0
                l9 = max(0, int(np.floor(l9 - grow))); h9 = int(np.ceil(h9 + grow))
            l9 = min(l9, l5); h9 = max(h9, h5)
            prev_w50, prev_w90 = h5 - l5, h9 - l9
            rows.append([FORECAST_DATE, anchor_date, dfa[i], country, metric, "new",
                         f"+{i+1}", HORIZON_DATES[i], m, l5, h5, l9, h9])
        prev_w50 = prev_w90 = -1
        for i in range(4):
            run += med_new[i]
            m, l5, h5, l9, h9 = bounds(cums[i], run)
            h9 = max(h9, anchor + fcum if fcum else h9)
            h5 = min(h5, h9)
            if h5 - l5 < prev_w50:
                grow = (prev_w50 - (h5 - l5)) / 2.0
                l5 = int(np.floor(l5 - grow)); h5 = int(np.ceil(h5 + grow))
            if h9 - l9 < prev_w90:
                grow = (prev_w90 - (h9 - l9)) / 2.0
                l9 = int(np.floor(l9 - grow)); h9 = int(np.ceil(h9 + grow))
            l5 = max(l5, anchor); l9 = max(min(l9, l5), anchor)
            h9 = max(h9, h5)
            prev_w50, prev_w90 = h5 - l5, h9 - l9
            rows.append([FORECAST_DATE, anchor_date, dfa[i], country, metric, "cumulative",
                         f"+{i+1}", HORIZON_DATES[i], m, l5, h5, l9, h9])
    return rows


rows = build("DRC", ANCHOR_DATE, DRC_DFA, ANCHOR_CASES, ANCHOR_DEATHS, new_c, new_k, cc, ck)
# Uganda: two deliberate upper-bound floors, stated in the reasoning file - the raw 95th percentiles
# are 0 (new deaths) and 2 (cumulative deaths at +1/+2), which would read as "impossible".
rows += build("Uganda", UG_ANCHOR_DATE, UG_DFA, UG_CASES, UG_DEATHS,
              ug_new_c, ug_new_k, ug_cc, ug_ck, floor_new_k_hi90=1, floor_cum_k_hi90=1)

# ---------------- self-check -----------------------------------------------------------------
ok = True


def check(cond, msg):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    ok = ok and bool(cond)


check(len(rows) == 32, f"32 rows total ({len(rows)})")
for c in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r[3] == c) == 16, f"16 rows for {c}")
check(all(r[11] <= r[9] <= r[8] <= r[10] <= r[12] for r in rows),
      "lo90 <= lo50 <= median <= hi50 <= hi90 on every row")
check(all(isinstance(v, (int, np.integer)) and v >= 0 for r in rows for v in r[8:]),
      "all interval values are non-negative integers")
for c, ac, ak in (("DRC", ANCHOR_CASES, ANCHOR_DEATHS), ("Uganda", UG_CASES, UG_DEATHS)):
    for metric, anchor in (("cases", ac), ("deaths", ak)):
        nn = [r for r in rows if r[3] == c and r[4] == metric and r[5] == "new"]
        cu = [r for r in rows if r[3] == c and r[4] == metric and r[5] == "cumulative"]
        check(all(cu[i][8] == anchor + sum(nn[j][8] for j in range(i + 1)) for i in range(4)),
              f"{c} {metric}: cumulative median = anchor + cumsum(new medians)")
        check(all(r[9] >= anchor and r[11] >= anchor for r in cu),
              f"{c} {metric}: every cumulative bound >= anchor")
        for lo, hi, lab in ((9, 10, "50%"), (11, 12, "90%")):
            for tp, lst in (("new", nn), ("cumulative", cu)):
                w = [r[hi] - r[lo] for r in lst]
                check(all(w[i + 1] >= w[i] for i in range(3)),
                      f"{c} {metric} {tp}: {lab} width non-decreasing {w}")
cu_c = [r for r in rows if r[3] == "DRC" and r[4] == "cases" and r[5] == "cumulative"]
cu_k = [r for r in rows if r[3] == "DRC" and r[4] == "deaths" and r[5] == "cumulative"]
cfrs = [cu_k[i][8] / cu_c[i][8] for i in range(4)]
print("  implied cumulative CFR on the DRC median path: "
      + ", ".join(f"{x:.1%}" for x in cfrs))
check(all(CFR_LO < x < CFR_HI for x in cfrs), "implied CFR strictly inside the [43 %, 57 %] guard rail")
check(all(0.40 <= x <= 0.548 for x in cfrs),
      "implied CFR inside the historical BDBV band 40 %-54.8 % (MacNeil 2010 / Kratz 2015)")
check(cfrs[0] > ANCHOR_DEATHS / ANCHOR_CASES, "implied CFR continues the observed upward path")

with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HDR)
    for r in rows:
        w.writerow(r)
print(f"\nwrote {OUT_CSV}")
with open(OUT_CSV) as fh:
    print("".join(fh.readlines()[:5]), end="")

if not ok:
    sys.exit(1)
print("\nALL CHECKS PASSED")
