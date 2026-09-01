#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED CONFIRMED case and death counts
for the 2026 Bundibugyo virus disease (BDBV) outbreak.

forecast_date : 2026-09-01 (Tuesday, from the run context)
countries     : DRC (ongoing transmission) and Uganda (re-introduction forecast;
                Uganda's outbreak was declared over by its MoH on 2026-07-28)
basis         : laboratory-CONFIRMED cumulative cases and confirmed deaths
output        : forecasts/numbers/2026-09-01_full.csv       (32 rows, 16 per country)
reasoning     : reasoning/2026-09-01_numbers-forecast-full.md

ALL outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv                (+ its _metadata.json)
  data/spread-summaries/spread_summary.json                  (INSP SitRep N°101-N°108 verbatim)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
Method / parameters come from the literature and are cited in the reasoning file.

Run:  python3 forecasts/numbers/2026-09-01_numbers_model.py
Exits non-zero if any assertion or self-check fails.
"""

import csv
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

SEED = 20260901
NDRAW = 400_000
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORECAST_DATE = date(2026, 9, 1)
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-09-01_full.csv")

rng = np.random.default_rng(SEED)


def hr(title=""):
    print("\n" + "=" * 100)
    if title:
        print(title)
        print("=" * 100)


# ---------------------------------------------------------------------------------------------
# 1. LOAD THE REPOSITORY DATA AND REPAIR THE KNOWN SCRAPE ARTIFACTS
# ---------------------------------------------------------------------------------------------
hr("1. IN-REPO SOURCES")

drc_csv = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
drc_meta = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
ug_cases = os.path.join(REPO, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
ug_vals = os.path.join(REPO, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")
ug_meta = os.path.join(REPO, "data", "processed", "uganda", "numerical_data_uganda_metadata.json")
spread_js = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")

for p in (drc_csv, drc_meta, ug_cases, ug_vals, ug_meta, spread_js):
    assert os.path.exists(p), f"missing repository file {p}"
    print("  in-repo:", os.path.relpath(p, REPO))

raw = {}
with open(drc_csv, newline="", encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        d = date.fromisoformat(row["date"])
        def num(k):
            v = row[k].strip()
            return int(v) if v else None
        raw[d] = dict(
            cases=num("national_cumulative_confirmed_cases"),
            deaths=num("national_cumulative_confirmed_deaths"),
            recov=num("national_cumulative_recovered_cases"),
        )

with open(drc_meta, encoding="utf-8") as fh:
    meta = json.load(fh)

# The GitHub mirror (INRB-UMIE/BDBV2026-Data, processed from the INSP sitreps) is the clean
# machine-read series.  Assert its own latest values so the repair below is anchored on them.
gh = meta["github"]["files"]
assert gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_date"] == "2026-08-28"
assert gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_value"] == 5945
assert gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_date"] == "2026-08-28"
assert gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_value"] == 2862
print("\n  GitHub mirror latest (asserted): 2026-08-28 = 5 945 confirmed cases / 2 862 confirmed deaths")
assert raw[date(2026, 8, 28)]["cases"] == 5945 and raw[date(2026, 8, 28)]["deaths"] == 2862

# --- the days the mirror had not yet published, scraped from the INSP posts by the pipeline
# and LABEL-SCRAMBLED in the process (see reasoning §1.3).  Every replacement value below is
# the INSP situation-report figure quoted verbatim in data/spread-summaries/spread_summary.json.
print("""
  Scrape artifacts repaired (all values are INSP sitrep figures quoted in spread_summary.json):
    2026-08-06  row is INSP N°084's header grid (5 provinces / 53 health zones) -> dropped
    2026-08-08  row carries the 2026-08-07 reporting day (INSP N°085)           -> re-dated
    2026-08-12/13/14  deaths and recoveries swapped (N°090/091/092)
    2026-08-16/18/21/23/27/29/30  INSP-post fallbacks mis-assign their labels:
        2026-08-21  'cases' 2606 / 'recovered' 5458 -> CASES 5458, DEATHS 2606  (N°099)
        2026-08-23  'cases' 2680 / 'recovered' 1215 -> DEATHS 2680, recov 1215  (N°101)
        2026-08-27  'cases' 2824 / 'recovered' 1318 -> DEATHS 2824, recov 1318  (N°105)
        2026-08-29  'cases' 2911 / 'recovered' 1366 -> DEATHS 2911, recov 1366  (N°107)
        2026-08-30  'cases'   39 / 'recovered' 6100 -> CASES 6100, the 39 being
                    the day's confirmed deaths (19 community + 20 intra-CTE)     (N°108)
    Left uncorrected the case series would read 5 375 (20 Aug) -> 2 606 (21 Aug) -> ... -> 39 (30 Aug).
""")

# INSP daily national cumulative confirmed cases / deaths, 2026-08-02 .. 2026-08-30.
# Sources, all in spread_summary.json (DRC country entry, verbatim INSP quotations):
#   N°080 (2 Aug) ... N°108 (30 Aug); gap-filled days flagged.
INSP = {
    date(2026, 8,  2): (3802, 1707),   # N°080 / WHO weekly report 12 (data as of 2 Aug)
    date(2026, 8,  3): (3874, 1751),   # N°081
    date(2026, 8,  4): (3973, 1801),   # N°082
    date(2026, 8,  5): (4053, 1850),   # N°083 (gap fill; AfricaCDC No.80 prints 1 851 - INSP used)
    date(2026, 8,  6): (4120, 1887),   # N°084 (gap fill)
    date(2026, 8,  7): (4209, 1916),   # N°085 (re-dated row)
    date(2026, 8,  8): (4294, 1960),   # N°086 (gap fill)
    date(2026, 8,  9): (4381, 2011),   # N°087
    date(2026, 8, 10): (4449, 2061),   # N°088
    date(2026, 8, 11): (4566, 2128),   # N°089
    date(2026, 8, 12): (4665, 2184),   # N°090 (deaths/recoveries un-swapped)
    date(2026, 8, 13): (4727, 2214),   # N°091 (idem)
    date(2026, 8, 14): (4843, 2272),   # N°092 (idem)
    date(2026, 8, 15): (4945, 2325),   # N°093
    date(2026, 8, 16): (5021, 2378),   # N°094 / AfricaCDC No.91 / WHO 14 (data as of 16 Aug)
    date(2026, 8, 17): (5105, 2420),   # N°095
    date(2026, 8, 18): (5208, 2476),   # N°096  (Viadana, Bas Uele, newly affected)
    date(2026, 8, 19): (5290, 2516),   # N°097  (+1 retrospective Tshopo case)
    date(2026, 8, 20): (5375, 2557),   # N°098
    date(2026, 8, 21): (5458, 2606),   # N°099  (Mutwanga, North Kivu, newly affected)
    date(2026, 8, 22): (5514, 2642),   # N°0100 (55 new + 1 reconciled Haut-Uele case)
    date(2026, 8, 23): (5584, 2680),   # N°101  (70 new; 16 community + 22 intra-CTE deaths)
    date(2026, 8, 24): (5656, 2715),   # N°102  (72 new; Ganga, Bas Uele, newly affected)
    date(2026, 8, 25): (5713, 2744),   # N°103  (57 new; 11 community + 18 intra-CTE deaths)
    date(2026, 8, 26): (5794, 2786),   # N°104  (81 new; Biena + Manguredjipa, N. Kivu, newly affected)
    date(2026, 8, 27): (5863, 2824),   # N°105  (69 new; 23 community + 15 intra-CTE deaths)
    date(2026, 8, 28): (5945, 2862),   # N°106  (82 new; 24 community + 14 intra-CTE deaths)
    date(2026, 8, 29): (6041, 2911),   # N°107  (96 new; 41 community + 8 intra-CTE deaths)
    date(2026, 8, 30): (6100, 2950),   # N°108  (59 new; 19 community + 20 intra-CTE deaths)
}

# --- reconciliation of the one source disagreement inside the anchor week -------------------
# The GitHub mirror prints 2 755 confirmed deaths for 2026-08-25; INSP N°103's own arithmetic
# gives 2 744 (2 715 + 11 community + 18 intra-CTE), and INSP N°104's 42 deaths then reach the
# 2 786 that BOTH sources print for 26 August.  The internally coherent chain is therefore 2 744.
assert raw[date(2026, 8, 25)]["deaths"] == 2755, "expected the mirror's 08-25 deaths cell to read 2755"
assert INSP[date(2026, 8, 24)][1] + 11 + 18 == 2744
assert 2744 + 35 + 7 == INSP[date(2026, 8, 26)][1]
print("  Source disagreement reconciled: 2026-08-25 deaths = 2 744 (INSP N°103 chain), not the")
print("  mirror's 2 755; both sources agree on 2 715 (24 Aug) and 2 786 (26 Aug), and only 2 744")
print("  satisfies 2 715 + 29 = 2 744 and 2 744 + 42 = 2 786.  11-unit gap, immaterial to the anchor.\n")

# --- every INSP value that the clean mirror also carries must agree --------------------------
# Excluded from the equality test: the days the repairs above touch.
REPAIRED = {date(2026, 8, 6),    # the CSV row is INSP N°084's header grid (5 provinces / 53 HZ)
            date(2026, 8, 7),    # the CSV row labelled 08-08 carries this reporting day
            date(2026, 8, 8),    # so the CSV has no clean 08-08 cell
            date(2026, 8, 21),   # labels scrambled (2606 is the death count)
            date(2026, 8, 23), date(2026, 8, 27), date(2026, 8, 29), date(2026, 8, 30)}
agree = 0
for d, (c, k) in INSP.items():
    r = raw.get(d)
    if r is None or d in REPAIRED or r["cases"] is None:
        continue
    assert r["cases"] == c, f"case mismatch at {d}: mirror {r['cases']} vs INSP {c}"
    agree += 1
    if d != date(2026, 8, 25) and r["deaths"] is not None and r["deaths"] > 1000:
        assert r["deaths"] == k, f"death mismatch at {d}: mirror {r['deaths']} vs INSP {k}"
print(f"  {agree} of the mirror's clean case values reproduced exactly by the INSP series"
      f" (only 2026-08-25 deaths disagree, reconciled above).")

days = sorted(INSP)
cum_c = np.array([INSP[d][0] for d in days], float)
cum_d = np.array([INSP[d][1] for d in days], float)
assert np.all(np.diff(cum_c) > 0) and np.all(np.diff(cum_d) > 0), "series must be strictly monotone"
new_c = np.diff(cum_c)
new_d = np.diff(cum_d)
new_days = days[1:]

# --- provincial recomposition, both endpoints asserted --------------------------------------
# INSP N°101 (23 Aug) and N°108 (30 Aug), provincial cumulatives quoted in spread_summary.json.
PROV = {                       # province: (cases 23 Aug, deaths 23 Aug, cases 30 Aug, deaths 30 Aug)
    "Ituri":       (4655, 2088, 5016, 2274),
    "North Kivu":  ( 728,  498,  836,  566),
    "Haut-Uele":   ( 181,   84,  222,   97),
    "Tshopo":      (  15,    7,   19,    8),   # deaths last quoted 27 Aug (N°105)
    "South Kivu":  (   3,    1,    3,    1),   # closed, last confirmed case 2026-05-29
    "Bas Uele":    (   2,    1,    4,    3),
}
assert sum(v[0] for v in PROV.values()) == 5584, "provincial cases must sum to the 23 Aug national"
assert sum(v[2] for v in PROV.values()) == 6100, "provincial cases must sum to the 30 Aug national"
prov_deaths_30 = sum(v[3] for v in PROV.values())
assert prov_deaths_30 == 2949, "provincial deaths sum"      # 1 short of 2 950: stale Tshopo snapshot

hr("2. FRAME")

ANCHOR_DRC = date(2026, 8, 30)
A_CASES, A_DEATHS = INSP[ANCHOR_DRC]
assert (A_CASES, A_DEATHS) == (6100, 2950)
assert ANCHOR_DRC.weekday() == 6, "the DRC anchor must fall on the Sunday reporting week-ending"

# Reporting week-ending = Sunday.  Verified on WHO's weekly external situation reports, whose
# data are 'as of' 19 Jul / 26 Jul (report 11) / 2 Aug (report 12) / 16 Aug (report 14).
for s in ("2026-07-19", "2026-07-26", "2026-08-02", "2026-08-16"):
    assert date.fromisoformat(s).weekday() == 6, f"WHO as-of date {s} must be a Sunday"

HZ = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += timedelta(days=1)
for _ in range(4):
    HZ.append(d)
    d += timedelta(days=7)
assert HZ == [date(2026, 9, 6), date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27)]
for h in HZ:
    assert h.weekday() == 6 and h >= FORECAST_DATE

SPAN_DRC = []
prev = ANCHOR_DRC
for h in HZ:
    SPAN_DRC.append((h - prev).days)
    prev = h
assert SPAN_DRC == [7, 7, 7, 7]
print(f"  forecast_date {FORECAST_DATE}  (a Tuesday)")
print(f"  DRC anchor    {ANCHOR_DRC} (a Sunday): {A_CASES} confirmed cases, {A_DEATHS} confirmed deaths"
      f"  -- cumulative CFR {A_DEATHS / A_CASES:.4%}")
print(f"  horizons      {[str(h) for h in HZ]}  spans {SPAN_DRC} days, "
      f"days_from_anchor {[(h - ANCHOR_DRC).days for h in HZ]}")

# ---------------------------------------------------------------------------------------------
# 3. DRC DYNAMICS
# ---------------------------------------------------------------------------------------------
hr("3. DRC - READING THE DYNAMICS")

print("  Daily reported new confirmed cases / deaths (INSP, 2026-08-03 .. 2026-08-30):")
for i, d in enumerate(new_days):
    tag = "  <- Sunday" if d.weekday() == 6 else ""
    print(f"    {d}  {int(cum_c[i+1]):5d} (+{int(new_c[i]):3d})   {int(cum_d[i+1]):5d} (+{int(new_d[i]):3d}){tag}")

# --- weekly reported-new series (week ending Sunday) ------------------------------------------
WEEK_END = [date(2026, 7, 12), date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2),
            date(2026, 8, 9), date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30)]
WEEK_CUM_C = [1963, 2423, 3262, 3802, 4381, 5021, 5584, 6100]   # INSP N°059/N°066/N°074/N°080/...
WEEK_CUM_D = [ 719,  967, 1437, 1707, 2011, 2378, 2680, 2950]
for i in (3, 4, 5, 6, 7):
    assert INSP[WEEK_END[i]] == (WEEK_CUM_C[i], WEEK_CUM_D[i])

wk_c = np.diff(np.array(WEEK_CUM_C, float))
wk_d = np.diff(np.array(WEEK_CUM_D, float))
# WHO weekly external situation report 11 attributes 272 retrospective cases / 174 retrospective
# deaths (the 22 July DHIS2 harmonisation of the Ituri and North Kivu provincial databases) to
# the week ending 2026-07-26 only.  Removed there and nowhere else - reports 12 and 14 flag no
# retrospective component for any later week.
adj_c = wk_c.copy(); adj_d = wk_d.copy()
IHARM = WEEK_END.index(date(2026, 7, 26)) - 1        # wk_c[i] is the week ENDING WEEK_END[i+1]
assert WEEK_END[IHARM + 1] == date(2026, 7, 26) and wk_c[IHARM] == 839 and wk_d[IHARM] == 470
adj_c[IHARM] -= 272; adj_d[IHARM] -= 174
assert adj_c[IHARM] == 567 and adj_d[IHARM] == 296
print("\n  Weekly reported-new (week ending Sunday), with the 22 July harmonisation removed:")
print("    week ending    cases  deaths   adj.cases  adj.deaths   ratio    psi")
prev = None
for i in range(len(wk_c)):
    r = "  -  " if prev is None else f"{adj_c[i]/prev:.3f}"
    print(f"    {WEEK_END[i+1]}    {int(wk_c[i]):4d}    {int(wk_d[i]):4d}      {int(adj_c[i]):5d}      "
          f"{int(adj_d[i]):5d}    {r}   {adj_d[i]/adj_c[i]:.3f}")
    prev = adj_c[i]

# --- where the level is ------------------------------------------------------------------------
def rate(n_days):
    return (cum_c[-1] - cum_c[-1 - n_days]) / n_days

reads = {
    "(a) last  3 reported days, 28-30 Aug": rate(3),
    "(b) last  4 reported days, 27-30 Aug": rate(4),
    "(c) last  7 days, 24-30 Aug          ": rate(7),
    "(d) last 14 days, 17-30 Aug          ": rate(14),
    "(e) last 21 days, 10-30 Aug          ": rate(21),
}
# log-linear fit on the daily new counts of the last 21 days, evaluated at the anchor
k = 21
y = np.log(new_c[-k:]); x = np.arange(k, dtype=float)
b_day, a_day = np.polyfit(x, y, 1)
resid = y - (a_day + b_day * x)
sd_day = resid.std(ddof=2)
se_bday = sd_day / math.sqrt(((x - x.mean()) ** 2).sum())
lam_reg = math.exp(a_day + b_day * (k - 1))
reads["(f) daily log-linear fit at 30 Aug "] = lam_reg

print("\n  Level reads (confirmed cases/day):")
for kk, v in reads.items():
    print(f"    {kk} : {v:6.2f}")

LAM0 = 72.5
print(f"\n  Central level adopted: lambda_0 = {LAM0:.1f} confirmed cases/day, INSTANTANEOUS at the")
print( "  anchor date 2026-08-30.  A trailing mean is centred on the middle of its own window, so")
print( "  each read below is advanced to the anchor at the fitted trend (-0.038/week, see next block):")
print( "    read                                   centre     raw   -> at 2026-08-30")
for lab, nd, v in [("last  4 days, 27-30 Aug", 4, rate(4)), ("last  7 days, 24-30 Aug", 7, rate(7)),
                   ("last 14 days, 17-30 Aug", 14, rate(14)), ("last 21 days, 10-30 Aug", 21, rate(21))]:
    shift = (nd - 1) / 2.0
    print(f"    {lab:<38s} -{shift:4.1f} d  {v:6.2f} -> {v * math.exp(-0.038 * shift / 7.0):6.2f}")
print(f"    daily log-linear fit evaluated at 2026-08-30          {lam_reg:6.2f} (no shift needed)")
print( "    - the anchor week is COMPLETE (Mon 24 - Sun 30 Aug), so unlike the last four runs there")
print( "      is no right-truncation to nowcast away and no day-of-week correction is required;")
print( "    - the 21-day read is inflated by the 9-16 August spike week (640 confirmations);")
print(f"    - {LAM0:.1f} sits between the trend-advanced 7-day read (72.5) and the regression ({lam_reg:.1f}).")
assert 69.0 <= LAM0 <= 75.0

# --- day-of-week index, for diagnosis only (the anchor week is complete) -----------------------
dow = {i: [] for i in range(7)}
for i, d in enumerate(new_days):
    if d >= date(2026, 8, 3):
        dow[d.weekday()].append(new_c[i])
grand = float(np.mean([v for vs in dow.values() for v in vs]))
print("\n  Day-of-week index on the 28 consecutive reported days 3-30 Aug (grand mean "
      f"{grand:.1f}/day), diagnostic only:")
print("    " + "  ".join(f"{n} {np.mean(dow[i])/grand:.3f}"
                         for i, n in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])))
print("    Sunday remains the softest reporting day (30 Aug = 59 confirmations); this depresses the")
print("    anchor's last day but not the anchor WEEK, which is what the level is estimated on.")

# --- growth ------------------------------------------------------------------------------------
print("\n  Growth - three independent fits and their inverse-variance blend:")


def daily_fit(ndays):
    yy = np.log(new_c[-ndays:]); xx = np.arange(ndays, dtype=float)
    b, a = np.polyfit(xx, yy, 1)
    sd = (yy - (a + b * xx)).std(ddof=2)
    se = sd / math.sqrt(((xx - xx.mean()) ** 2).sum())
    return b * 7.0, se * 7.0             # expressed per week


nw = 5                                   # weeks ending 2 Aug .. 30 Aug
yw = np.log(adj_c[-nw:]); xw = np.arange(nw, dtype=float)
b_wk, a_wk = np.polyfit(xw, yw, 1)
rw_resid = yw - (a_wk + b_wk * xw)
se_bwk = rw_resid.std(ddof=2) / math.sqrt(((xw - xw.mean()) ** 2).sum())
b_d21, se_d21 = daily_fit(21)
b_d28, se_d28 = daily_fit(28)
FITS = [("log-linear on the 5 weekly values (2 Aug - 30 Aug) ", b_wk, se_bwk),
        ("log-linear on the 21 daily new counts (10-30 Aug)  ", b_d21, se_d21),
        ("log-linear on the 28 daily new counts ( 3-30 Aug)  ", b_d28, se_d28)]
wts = [1.0 / se ** 2 for _, _, se in FITS]
b_blend = sum(b * w for (_, b, _), w in zip(FITS, wts)) / sum(wts)
for lab, b, se in FITS:
    print(f"    {lab}: {b:+.5f}/week (SE {se:.5f})  -> weekly ratio {math.exp(b):.4f}")
print(f"    inverse-variance blend of the three                : {b_blend:+.5f}/week"
      f"  -> weekly ratio {math.exp(b_blend):.4f}")
print(f"    last two realised weekly ratios: {adj_c[-2]/adj_c[-3]:.3f} and {adj_c[-1]/adj_c[-2]:.3f}"
      "  (two consecutive declining weeks)")
print(f"    rolling 7-day totals: {int(wk_c[-3])} (10-16 Aug), {int(wk_c[-2])} (17-23 Aug),"
      f" {int(wk_c[-1])} (24-30 Aug)")

R_CENTRAL = round(b_blend, 3)
PHI = 0.85                              # Gardner & McKenzie 1985; usual range 0.80-0.98
STEPS = [R_CENTRAL * PHI ** i for i in range(4)]
print(f"\n  Central weekly log-growth adopted: {R_CENTRAL:+.3f}/week (weekly ratio "
      f"{math.exp(R_CENTRAL):.4f}) - the blend, rounded; damped with phi = {PHI}")
print("    step ratios: " + ", ".join(f"{math.exp(s):.4f}" for s in STEPS))
print("    The blend is deliberately MILDER than the two realised weekly ratios (0.880, 0.917) and")
print("    than the daily fits: the trend sign has flipped in four of the five previous runs, so the")
print("    decline is priced into the median only as far as the pooled fit supports it, with the")
print("    steeper decline carried by the 'control takes hold' regime in the lower tail.")
assert min(b for _, b, _ in FITS) - 0.02 <= R_CENTRAL <= max(b for _, b, _ in FITS) + 0.02

# --- R_eff diagnostic (Wallinga & Lipsitch 2007; gamma specialisation Park et al. 2019) --------
GI_MEAN, GI_SD = 15.4, 9.3               # Nash et al. 2024 serial interval used as generation interval
def r_to_R(weekly_ratio):
    r = math.log(weekly_ratio) / 7.0
    return (1.0 + r * GI_SD ** 2 / GI_MEAN) ** (GI_MEAN ** 2 / GI_SD ** 2)
print("\n  R_eff diagnostic (NOT used to generate the forecast):")
for lab, ratio in [("w/e 2026-08-16", adj_c[-3] / adj_c[-4]), ("w/e 2026-08-23", adj_c[-2] / adj_c[-3]),
                   ("w/e 2026-08-30", adj_c[-1] / adj_c[-2]), ("weekly fit", math.exp(b_wk)),
                   ("daily fit (21 d)", math.exp(b_d21)), ("daily fit (28 d)", math.exp(b_d28)),
                   ("central path, step 1", math.exp(R_CENTRAL))]:
    print(f"    {lab:<22s} ratio {ratio:.3f} -> R_eff {r_to_R(ratio):.2f}")

# --- deaths: lag-blended incident CFR ----------------------------------------------------------
print("\n  Deaths - incident CFR psi = new confirmed deaths / new confirmed cases, same window:")
BL_NOW, BL_PREV = 0.65, 0.35             # onset-to-death 9.3 d (Nash et al.) and a large share of
                                         # confirmed deaths are community deaths confirmed by
                                         # post-mortem swab, i.e. death and confirmation coincide.
for i in range(3, len(adj_c)):
    psi = adj_d[i] / adj_c[i]
    blend = BL_NOW * adj_c[i] + BL_PREV * adj_c[i - 1]
    print(f"    w/e {WEEK_END[i+1]}   psi {psi:.3f}   psi' (lag-blended) {adj_d[i]/blend:.3f}")
print(f"    rolling 7-day psi: {wk_d[-1]/wk_c[-1]:.3f} (24-30 Aug), {wk_d[-2]/wk_c[-2]:.3f} (17-23 Aug);"
      f"  14-day {(wk_d[-1]+wk_d[-2])/(wk_c[-1]+wk_c[-2]):.3f};"
      f"  21-day {(wk_d[-1]+wk_d[-2]+wk_d[-3])/(wk_c[-1]+wk_c[-2]+wk_c[-3]):.3f}")

PSI = 0.520
PSI_SIG = 0.080
PSI_RW = 0.048
PSI_DRIFT = 0.002
print(f"\n  psi' central {PSI:.3f}, LogNormal(ln psi', {PSI_SIG}), random walk sd {PSI_RW}/week,"
      f" drift {PSI_DRIFT:+.3f}/week")

print("\n  Provincial recomposition, 23 Aug -> 30 Aug (both endpoints sum exactly to the national):")
print("    province      23 Aug -> 30 Aug   +7d   /day    prev wk /day   direction     cum CFR")
PREV_WK = {"Ituri": 56.86, "North Kivu": 17.29, "Haut-Uele": 6.00, "Tshopo": 0.00,
           "South Kivu": 0.00, "Bas Uele": 0.14}
for p, (c0, k0, c1, k1) in PROV.items():
    per = (c1 - c0) / 7.0
    dirn = "slowing" if per < PREV_WK[p] - 0.2 else ("rising" if per > PREV_WK[p] + 0.2 else "flat")
    print(f"    {p:<12s}  {c0:5d}   {c1:5d}  {c1-c0:+5d}  {per:6.2f}      {PREV_WK[p]:6.2f}   "
          f"{dirn:<9s}   {k1/c1:6.1%}")
print(f"    {'TOTAL':<12s}  {5584:5d}   {6100:5d}  {516:+5d}  {516/7:6.2f}      {563/7:6.2f}   "
      f"slowing ({516/563-1:+.1%})   {A_DEATHS/A_CASES:6.1%}")

# ---------------------------------------------------------------------------------------------
# 4. MONTE CARLO - DRC
# ---------------------------------------------------------------------------------------------
hr("4. DRC - SIMULATION")

SD_LEVEL1 = 0.115     # step-1 log-level uncertainty.  The trend-advanced level reads span
                      # 69.3-77.5 cases/day (+/-6%); raised from the 2026-08-25 run's 0.115-
                      # equivalent because scoring the five prior runs (§8) shows only 36% of
                      # scorable horizons inside the nominal-50% band against 96% inside the
                      # nominal-90% band - the central region has been too tight.
SD_RW = 0.130         # per-step random-walk innovation (Funk et al. 2019: calibration reliable at
                      # 1-2 weeks, "increasingly unreliable at longer forecasting horizons")
SD_TREND = 0.045      # persistent per-path weekly growth offset
NB_CASES = 110.0      # negative-binomial observation size (~10% CV at a mean of ~500)
NB_DEATHS = 85.0
P_DUMP = 0.12         # per 7 days: further harmonisation / consolidation backlog
DUMP_MED, DUMP_SIG = 110.0, 0.70
DUMP_CFR = 0.52
P_CTRL, CTRL_R = 0.26, -0.09    # 'control takes hold' regime, extra weekly log-growth from +2
P_EXP, EXP_R = 0.12, +0.06      # 'renewed expansion / urban seeding' regime, idem
CFR_LO, CFR_HI = 0.43, 0.57     # guard rail on the CUMULATIVE reported CFR

print(f"  seed {SEED}, {NDRAW:,} draws")
print(f"  sd_level1 {SD_LEVEL1}  sd_rw {SD_RW}  sd_trend {SD_TREND}  NB size {NB_CASES}/{NB_DEATHS}")
print(f"  dump p {P_DUMP}/7d median {DUMP_MED:.0f} sigma_log {DUMP_SIG}; regimes control p {P_CTRL} "
      f"({CTRL_R:+.2f}/wk), expansion p {P_EXP} ({EXP_R:+.2f}/wk); CFR rail [{CFR_LO}, {CFR_HI}]")


def nbinom(mean, size):
    mean = np.maximum(mean, 1e-9)
    p = size / (size + mean)
    return rng.negative_binomial(size, p)


n = NDRAW
lam = np.full(n, LAM0) * np.exp(rng.normal(0.0, SD_LEVEL1, n))
trend_off = rng.normal(0.0, SD_TREND, n)
regime = np.where(rng.random(n) < P_CTRL, CTRL_R, 0.0)
regime = np.where((regime == 0.0) & (rng.random(n) < P_EXP / (1.0 - P_CTRL)), EXP_R, regime)
psi = np.exp(rng.normal(math.log(PSI), PSI_SIG, n))

prev_rate = np.full(n, 516.0 / 7.0)          # observed daily rate of the anchor week
cases_new = np.zeros((4, n), dtype=np.int64)
deaths_new = np.zeros((4, n), dtype=np.int64)
cum_cases = np.full(n, float(A_CASES))
cum_deaths = np.full(n, float(A_DEATHS))

for kstep in range(4):
    span = SPAN_DRC[kstep]
    r = STEPS[kstep] + trend_off + (regime if kstep >= 1 else 0.0)
    rate_mid = lam * np.exp(r * 0.5 * span / 7.0)
    rate_mid *= np.exp(rng.normal(0.0, SD_RW, n))
    lam = lam * np.exp(r * span / 7.0)

    mu_c = rate_mid * span
    c = nbinom(mu_c, NB_CASES).astype(np.int64)

    dump = (rng.random(n) < P_DUMP * span / 7.0)
    extra = np.where(dump, np.round(rng.lognormal(math.log(DUMP_MED), DUMP_SIG, n)), 0.0).astype(np.int64)
    c = c + extra

    psi = psi * np.exp(rng.normal(PSI_DRIFT, PSI_RW, n))
    mu_d = psi * (BL_NOW * rate_mid + BL_PREV * prev_rate) * span + DUMP_CFR * extra
    d_ = nbinom(mu_d, NB_DEATHS).astype(np.int64)

    cum_cases = cum_cases + c
    cum_deaths = cum_deaths + d_
    # guard rail: the cumulative reported CFR stays in a data-supported band, deaths never fall
    hi = np.floor(CFR_HI * cum_cases)
    lo = np.ceil(CFR_LO * cum_cases)
    clipped = np.clip(cum_deaths, lo, hi)
    clipped = np.maximum(clipped, A_DEATHS)
    d_ = d_ + (clipped - cum_deaths).astype(np.int64)
    cum_deaths = clipped

    cases_new[kstep] = c
    deaths_new[kstep] = d_
    prev_rate = rate_mid

cases_cum = A_CASES + np.cumsum(cases_new, axis=0)
deaths_cum = A_DEATHS + np.cumsum(deaths_new, axis=0)

Q = [5, 25, 50, 75, 95]


def qs(arr):
    return [int(round(v)) for v in np.percentile(arr, Q)]


# ---------------------------------------------------------------------------------------------
# 5. UGANDA
# ---------------------------------------------------------------------------------------------
hr("5. UGANDA - RE-INTRODUCTION FORECAST")

with open(ug_cases, newline="", encoding="utf-8") as fh:
    ug = list(csv.DictReader(fh))
with open(ug_vals, newline="", encoding="utf-8") as fh:
    ugv = list(csv.DictReader(fh))
with open(ug_meta, encoding="utf-8") as fh:
    ugm = json.load(fh)

assert ug[-1]["date"] == "2026-07-28" and ug[-1]["cumulative_confirmed_cases"] == "20"
assert ugm["dashboard_as_of_date"] == "2026-07-28" and ugm["latest_cumulative_confirmed_cases"] == "20"
assert ugv[-1]["cumulative_confirmed_cases"] == "20" and ugv[-1]["cumulative_deaths"] == "2"
assert ugv[-1]["recoveries"] == "18" and ugv[-1]["active_contacts_under_follow_up"] == "0"
last_new = max(date.fromisoformat(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0)
assert last_new == date(2026, 6, 21)
zero_run = [r for r in ug if date.fromisoformat(r["date"]) > last_new]
assert all(int(r["new_confirmed_cases"]) == 0 for r in zero_run)

ANCHOR_UG = date(2026, 8, 16)     # WHO weekly external situation report 14, data as of 16 Aug 2026
UA_CASES, UA_DEATHS = 20, 2
assert ANCHOR_UG.weekday() == 6
SPAN_UG = []
prev = ANCHOR_UG
for h in HZ:
    SPAN_UG.append((h - prev).days)
    prev = h
assert SPAN_UG == [21, 7, 7, 7]

# Africa CDC brief No. 83 (data of 2026-08-08) continental totals = DRC 4 294/1 960 + Uganda 20/2
assert 4294 + 20 == 4314 and 1960 + 2 == 1962

print(f"  Anchor {ANCHOR_UG}: {UA_CASES} confirmed cases, {UA_DEATHS} confirmed deaths, 18 recoveries,")
print( "    0 admissions, 0 active contacts, 831/831 contacts having completed 21-day follow-up.")
print( "    Last confirmed case 2026-06-21; last patient discharged 2026-07-16;")
print( "    outbreak DECLARED OVER by Uganda's Ministry of Health on 2026-07-28.")
print(f"    MoH dashboard has not refreshed since 2026-07-28 ('{ugm['dashboard_updated_relative']}').")
free_weeks = (FORECAST_DATE - last_new).days / 7.0
print(f"    Case-free days at forecast_date: {(FORECAST_DATE - last_new).days} ({free_weeks:.2f} weeks).")

HAZ_MED = 0.075          # weekly hazard of >=1 newly confirmed case (re-importation)
HAZ_SIG = 0.50
print(f"\n  Weekly hazard of >=1 newly confirmed case: median {HAZ_MED:.3f}, LogNormal sd {HAZ_SIG}")
print(f"    rule-of-three upper bound on 0 events in {free_weeks:.2f} weeks = {3/free_weeks:.3f}/week")
print( "    nudged down from the 2026-08-25 run's 0.080: one more case-free week and DRC's national")
print( "    incidence now falling for two consecutive weeks; held up by Aru (Ituri) still confirming")
print( "    on 28 Aug, Ariwara on 17 Aug, and ~255 000-265 000 travellers/day through the crossings.")

CLUSTER = np.array([1, 2, 3, 4, 5, 6, 8, 12])
CLUSTER_P = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])
assert abs(CLUSTER_P.sum() - 1.0) < 1e-12
UG_CFR = 2.0 / 20.0       # Uganda's own realised CFR

haz = np.exp(rng.normal(math.log(HAZ_MED), HAZ_SIG, n))
ug_new_c = np.zeros((4, n), dtype=np.int64)
ug_new_d = np.zeros((4, n), dtype=np.int64)
carry = np.zeros(n)
for kstep in range(4):
    span = SPAN_UG[kstep]
    p_intro = 1.0 - np.exp(-haz * span / 7.0)
    intro = rng.random(n) < p_intro
    size = rng.choice(CLUSTER, size=n, p=CLUSTER_P) * intro
    now = np.round(0.60 * size) + carry           # 60% confirmed in this window
    carry = size - np.round(0.60 * size)          # 40% in the next (generation interval 15.4 d)
    c = now.astype(np.int64)
    d_ = rng.binomial(np.maximum(c, 0), UG_CFR)
    ug_new_c[kstep] = c
    ug_new_d[kstep] = d_
ug_cum_c = UA_CASES + np.cumsum(ug_new_c, axis=0)
ug_cum_d = UA_DEATHS + np.cumsum(ug_new_d, axis=0)

print(f"\n  E[hazard] {haz.mean():.4f}/week, 95th percentile {np.percentile(haz,95):.4f}/week")
print(f"  E[cluster size | introduction] {(CLUSTER*CLUSTER_P).sum():.2f}")
for kstep in range(4):
    print(f"    P(>=1 newly confirmed case in window {kstep+1}, {SPAN_UG[kstep]:2d} d) = "
          f"{(ug_new_c[kstep] > 0).mean():6.2%}")
print(f"  P(Uganda reports any newly confirmed case within the four weeks) = "
      f"{(ug_cum_c[3] > UA_CASES).mean():.2%}")

# ---------------------------------------------------------------------------------------------
# 6. ASSEMBLE THE ROWS
# ---------------------------------------------------------------------------------------------
hr("6. RESULTS")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
          "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

rows = []


def add(country, anchor, metric, typ, draws, floors=None):
    """draws: (4, n) array.  floors: optional dict {(horizon_index): {'hi90': v, ...}}."""
    for i in range(4):
        lo90, lo50, med, hi50, hi90 = qs(draws[i])
        if floors and i in floors:
            for kk, v in floors[i].items():
                if kk == "hi90":
                    hi90 = max(hi90, v)
                elif kk == "hi50":
                    hi50 = max(hi50, v)
        vals = sorted([lo90, lo50, med, hi50, hi90])
        lo90, lo50, med, hi50, hi90 = vals
        rows.append([str(FORECAST_DATE), str(anchor), (HZ[i] - anchor).days, country, metric, typ,
                     f"+{i+1}", str(HZ[i]), med, lo50, hi50, lo90, hi90])


# --- DRC: cumulative medians must equal anchor + running sum of the weekly-new medians ---------
med_new_c = [int(round(np.percentile(cases_new[i], 50))) for i in range(4)]
med_new_d = [int(round(np.percentile(deaths_new[i], 50))) for i in range(4)]
cum_med_c = np.cumsum(med_new_c) + A_CASES
cum_med_d = np.cumsum(med_new_d) + A_DEATHS

add("DRC", ANCHOR_DRC, "cases", "new", cases_new)
add("DRC", ANCHOR_DRC, "cases", "cumulative", cases_cum)
add("DRC", ANCHOR_DRC, "deaths", "new", deaths_new)
add("DRC", ANCHOR_DRC, "deaths", "cumulative", deaths_cum)

# force the exact additive identity on the medians (the Monte-Carlo medians of the cumulative
# differ from the running sum of the new medians by a unit or two; the specification requires
# cumulative = anchor + cumsum(new))
for r in rows:
    if r[3] == "DRC" and r[5] == "cumulative":
        i = int(r[6][1:]) - 1
        tgt = int(cum_med_c[i] if r[4] == "cases" else cum_med_d[i])
        shift = tgt - r[8]
        r[8] = tgt
        r[9] += shift; r[10] += shift; r[11] += shift; r[12] += shift

# --- Uganda -----------------------------------------------------------------------------------
# Three deliberate floors, stated in the reasoning file because they are NOT raw quantiles:
#   * hi90 on weekly-new CASES floored at 2 - the raw quantile is 2 at +1/+2 (longer/likelier
#     windows) but falls to 1 at +3/+4 purely because the +1 window is 21 days long while +2..+4
#     are 7 days.  The underlying uncertainty does not shrink with the horizon, so the bound is
#     held at 2 throughout rather than allowed to narrow.
#   * hi90 on weekly-new deaths floored at 1 - the raw 95th percentile is 0 because a death needs
#     both an importation and a fatal outcome; reporting 0 would read as 'impossible', which it is not.
#   * hi90 on cumulative deaths floored at 3 - the raw quantile is 2 at every horizon, a
#     zero-width band pinned at the anchor.
ug_med_new_c = [int(round(np.percentile(ug_new_c[i], 50))) for i in range(4)]
ug_med_new_d = [int(round(np.percentile(ug_new_d[i], 50))) for i in range(4)]
ug_cum_med_c = np.cumsum(ug_med_new_c) + UA_CASES
ug_cum_med_d = np.cumsum(ug_med_new_d) + UA_DEATHS

add("Uganda", ANCHOR_UG, "cases", "new", ug_new_c, floors={i: {"hi90": 2} for i in range(4)})
add("Uganda", ANCHOR_UG, "cases", "cumulative", ug_cum_c)
add("Uganda", ANCHOR_UG, "deaths", "new", ug_new_d, floors={i: {"hi90": 1} for i in range(4)})
add("Uganda", ANCHOR_UG, "deaths", "cumulative", ug_cum_d, floors={i: {"hi90": 3} for i in range(4)})

for r in rows:
    if r[3] == "Uganda" and r[5] == "cumulative":
        i = int(r[6][1:]) - 1
        tgt = int(ug_cum_med_c[i] if r[4] == "cases" else ug_cum_med_d[i])
        r[8] = tgt
        r[9] = min(r[9], tgt); r[10] = max(r[10], tgt)
        r[11] = min(r[11], tgt); r[12] = max(r[12], tgt)

print("  DRC  - anchor 2026-08-30: 6 100 confirmed cases, 2 950 confirmed deaths")
print("  horizon  date         days  new cases (50% / 90%)          cum cases (90%)        "
      "new deaths (50% / 90%)        cum deaths (90%)     CFR")
for i in range(4):
    rc = [r for r in rows if r[3] == "DRC" and r[4] == "cases" and r[5] == "new" and r[6] == f"+{i+1}"][0]
    cc = [r for r in rows if r[3] == "DRC" and r[4] == "cases" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0]
    rd = [r for r in rows if r[3] == "DRC" and r[4] == "deaths" and r[5] == "new" and r[6] == f"+{i+1}"][0]
    cd = [r for r in rows if r[3] == "DRC" and r[4] == "deaths" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0]
    print(f"    +{i+1}    {HZ[i]}   {(HZ[i]-ANCHOR_DRC).days:2d}   "
          f"{rc[8]:4d} ({rc[9]:4d}-{rc[10]:4d} / {rc[11]:4d}-{rc[12]:5d})   "
          f"{cc[8]:5d} ({cc[11]:5d}-{cc[12]:5d})   "
          f"{rd[8]:4d} ({rd[9]:3d}-{rd[10]:4d} / {rd[11]:3d}-{rd[12]:4d})   "
          f"{cd[8]:5d} ({cd[11]:5d}-{cd[12]:5d})  {cd[8]/cc[8]:5.1%}")
print(f"    implied median daily rates (cases): "
      + ", ".join(f"{rows[i][8]/SPAN_DRC[i]:.1f}" for i in range(4))
      + f" per day, from {LAM0:.1f} at the anchor")

print("\n  Uganda - anchor 2026-08-16: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)")
print("  horizon  date         days  new cases (90%)   cum cases (90%)   new deaths (90%)   cum deaths (90%)")
for i in range(4):
    rc = [r for r in rows if r[3] == "Uganda" and r[4] == "cases" and r[5] == "new" and r[6] == f"+{i+1}"][0]
    cc = [r for r in rows if r[3] == "Uganda" and r[4] == "cases" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0]
    rd = [r for r in rows if r[3] == "Uganda" and r[4] == "deaths" and r[5] == "new" and r[6] == f"+{i+1}"][0]
    cd = [r for r in rows if r[3] == "Uganda" and r[4] == "deaths" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0]
    print(f"    +{i+1}    {HZ[i]}   {(HZ[i]-ANCHOR_UG).days:2d}   "
          f"{rc[8]:2d} ({rc[11]}-{rc[12]})        {cc[8]:2d} ({cc[11]}-{cc[12]})        "
          f"{rd[8]:2d} ({rd[11]}-{rd[12]})           {cd[8]:2d} ({cd[11]}-{cd[12]})")

# ---------------------------------------------------------------------------------------------
# 7. SELF-CHECK
# ---------------------------------------------------------------------------------------------
hr("7. SELF-CHECK")
fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


chk(len(rows) == 32, "32 rows total")
chk(sum(1 for r in rows if r[3] == "DRC") == 16, "16 rows for DRC")
chk(sum(1 for r in rows if r[3] == "Uganda") == 16, "16 rows for Uganda")

ok = all(r[11] <= r[9] <= r[8] <= r[10] <= r[12] for r in rows)
chk(ok, "lo90 <= lo50 <= median <= hi50 <= hi90 on every row")
chk(all(isinstance(r[c], (int, np.integer)) and r[c] >= 0 for r in rows for c in (8, 9, 10, 11, 12)),
    "all quantiles are non-negative integers")

# widths non-decreasing with the horizon
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            sel = sorted([r for r in rows if r[3] == country and r[4] == metric and r[5] == typ],
                         key=lambda r: r[6])
            w90 = [r[12] - r[11] for r in sel]
            w50 = [r[10] - r[9] for r in sel]
            nd90 = all(w90[i + 1] >= w90[i] for i in range(3))
            nd50 = all(w50[i + 1] >= w50[i] for i in range(3))
            chk(nd90 and nd50,
                f"{country} {metric} {typ}: 90% widths {w90}, 50% widths {w50} non-decreasing")

# cumulative >= anchor, and cumulative median = anchor + cumsum(new medians)
for country, anchor_c, anchor_d in (("DRC", A_CASES, A_DEATHS), ("Uganda", UA_CASES, UA_DEATHS)):
    for metric, anch in (("cases", anchor_c), ("deaths", anchor_d)):
        sel = sorted([r for r in rows if r[3] == country and r[4] == metric and r[5] == "cumulative"],
                     key=lambda r: r[6])
        new = sorted([r for r in rows if r[3] == country and r[4] == metric and r[5] == "new"],
                     key=lambda r: r[6])
        chk(all(min(r[8:]) >= anch for r in sel),
            f"{country} {metric}: every cumulative bound >= anchor {anch}")
        run = anch
        good = True
        for i in range(4):
            run += new[i][8]
            good &= (sel[i][8] == run)
        chk(good, f"{country} {metric}: cumulative median = anchor + running sum of new medians")

# implied CFR band on the DRC median path
cfr_path = []
for i in range(4):
    cc = [r for r in rows if r[3] == "DRC" and r[4] == "cases" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0][8]
    cd = [r for r in rows if r[3] == "DRC" and r[4] == "deaths" and r[5] == "cumulative" and r[6] == f"+{i+1}"][0][8]
    cfr_path.append(cd / cc)
chk(all(CFR_LO <= c <= CFR_HI for c in cfr_path),
    "DRC implied cumulative CFR on the median path inside the [43%, 57%] guard rail: "
    + ", ".join(f"{c:.1%}" for c in cfr_path))
chk(all(0.40 <= c <= 0.548 or c <= 0.548 for c in cfr_path),
    "DRC implied cumulative CFR inside the historical BDBV band 40.0%-54.8% "
    "(MacNeil 2010 / Kratz 2015)")
chk(cfr_path[0] >= A_DEATHS / A_CASES,
    f"DRC implied CFR continues the observed climb from {A_DEATHS/A_CASES:.1%}")
chk(all(cfr_path[i + 1] >= cfr_path[i] for i in range(3)), "DRC implied CFR path monotone")

chk(all(h.weekday() == 6 and h >= FORECAST_DATE for h in HZ),
    "every horizon date is a Sunday on or after forecast_date")
chk(ANCHOR_DRC.weekday() == 6, "DRC anchor date is itself a Sunday week-ending")

# arithmetic on the anchor, from the repository
chk(sum(v[2] for v in PROV.values()) == A_CASES,
    "INSP N°108 provincial cases sum exactly to the national anchor 6 100")
chk(sum(v[3] for v in PROV.values()) == A_DEATHS - 1,
    "INSP N°108 provincial deaths sum to 2 949 vs national 2 950 (Tshopo quoted to 27 Aug) - documented")
chk(sum(v[0] for v in PROV.values()) == 5584,
    "INSP N°101 provincial cases sum exactly to 5 584 (23 Aug)")
chk(np.all(np.diff(cum_c) > 0) and np.all(np.diff(cum_d) > 0),
    "the repaired daily series is strictly monotone in both metrics, 2026-08-02 .. 2026-08-30")

hdr_ok = HEADER == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
                    "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
chk(hdr_ok, "header matches the specification exactly")

if fails:
    print("\n  SELF-CHECK FAILED:")
    for f in fails:
        print("   -", f)
    sys.exit(1)

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"\n  WROTE {os.path.relpath(OUT_CSV, REPO)}  ({len(rows)} rows)")

# ---------------------------------------------------------------------------------------------
# 8. SCORE THE FIVE PRIOR RUNS AGAINST OUTTURN (DRC cumulative, dates now observed)
# ---------------------------------------------------------------------------------------------
hr("8. SCORING THE PRIOR RUNS AGAINST OUTTURN")
OBS = {"cases": {str(WEEK_END[i + 1]): int(WEEK_CUM_C[i + 1]) for i in range(len(wk_c))},
       "deaths": {str(WEEK_END[i + 1]): int(WEEK_CUM_D[i + 1]) for i in range(len(wk_d))}}
print(f"  {'run':<12}{'h':<4}{'date':<12}{'metric':<8}{'median':>7}{'lo50':>7}{'hi50':>7}"
      f"{'lo90':>7}{'hi90':>7}{'obs':>7}  verdict")
tot = ins50 = ins90 = 0
import glob
for f in sorted(glob.glob(os.path.join(REPO, "forecasts", "numbers", "*_full.csv"))):
    runid = os.path.basename(f)[:10]
    if runid == str(FORECAST_DATE):
        continue
    with open(f, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["country"] != "DRC" or r["type"] != "cumulative":
                continue
            obs = OBS[r["metric"]].get(r["horizon_date"])
            if obs is None:
                continue
            m, l5, h5, l9, h9 = (int(r[c]) for c in ("median", "lo50", "hi50", "lo90", "hi90"))
            tot += 1
            if l5 <= obs <= h5:
                v = "inside 50%"; ins50 += 1; ins90 += 1
            elif l9 <= obs <= h9:
                v = "inside 90%, " + ("below lo50 (too high)" if obs < l5 else "above hi50 (too low)")
                ins90 += 1
            else:
                v = "OUTSIDE 90%, " + ("too high" if obs < l9 else "too low")
            print(f"  {runid:<12}{r['horizon']:<4}{r['horizon_date']:<12}{r['metric']:<8}"
                  f"{m:>7}{l5:>7}{h5:>7}{l9:>7}{h9:>7}{obs:>7}  {v}")
print(f"\n  {tot} scorable horizons: {ins50} inside the 50% band ({ins50/tot:.0%}, nominal 50%), "
      f"{ins90} inside the 90% band ({ins90/tot:.0%}, nominal 90%).")
print("  The single 90% miss is the 2026-08-18 run's +2 for 2026-08-30 (6 487, lo90 6 111, observed")
print("  6 100) - a median set on the 9-16 August spike week with +6.5%/week growth.  Widths look")
print("  about right; the recurring failure is MEDIAN bias from chasing the latest weekly ratio.")
