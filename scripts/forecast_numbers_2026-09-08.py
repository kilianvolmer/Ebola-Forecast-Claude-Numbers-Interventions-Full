#!/usr/bin/env python3
"""
Four-week probabilistic forecast of REPORTED laboratory-CONFIRMED cases and deaths
for the 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda).

forecast_date : 2026-09-08 (Tuesday, from the run context)
output        : forecasts/numbers/2026-09-08_full.csv
reasoning     : reasoning/2026-09-08_numbers-forecast-full.md

ALL outbreak figures come from the repository; nothing is taken from the web:
  data/processed/DRC_numerical_data_daily.csv           (INSP daily national cumulatives)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance / INSP SitRep URLs)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json
  data/{spread,context,npi,pharma}-summaries/*.json     (INSP / WHO / Africa CDC narrative)

METHOD parameters taken from the literature (re-verified on the web 2026-09-08, cited in
the reasoning file):
  Nash RK et al., Lancet Infect Dis 2024;24(12):e762-e773  - serial interval 15.4 d
      (95% CI 13.2-17.5), incubation 8.5 d (7.7-9.2), onset-to-death 9.3 d (8.5-10.1)
  Funk S et al., PLOS Comput Biol 2019;15(2):e1006785      - semi-mechanistic structure,
      "Calibration ... good for a maximum of one or two weeks, but deteriorated rapidly
      at longer forecasting horizons"; "poor four weeks or more ahead"
  Gardner & McKenzie, Management Science 1985              - damped trend, phi in [0.8,0.98]
  Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604 (R = 1/M(-r)) with the gamma
      specialisation of Park SW et al., Epidemics 2019;27:12-18  - R_eff DIAGNOSTIC only
  MacNeil A et al., Emerg Infect Dis 2010;16(12):1969-72   - BDBV Uganda 2007-08: ~40%
      proportion of deaths among case-patients CONFIRMED by acute diagnostic specimens
      (the right comparator here, as this forecast is of confirmed cases; the whole-
      outbreak figure counting putative cases was 37/93 = 25%).  Verified 2026-09-08 at
      wwwnc.cdc.gov/eid/article/16/12/10-0627_article
  Kratz T et al., PLOS ONE 2015;10(6):e0129333             - BDBV Isiro 2012 aggregate
      CFR 53.8% (28/52); 50.0% (9/18) among ETC-treated confirmed patients
      (verified 2026-09-08 at pmc.ncbi.nlm.nih.gov/articles/PMC4479598/)
                                     -> historical BDBV sanity band 40%-53.8%
  Emerg Infect Dis 2026;32(8) "Antibodies Cross-Reactive with Bundibugyo Virus in Ferrets
      Vaccinated with Ebola Virus Vaccine" - cross-protection NOT established

Deterministic seed; prints the whole derivation, scores the prior runs, and runs the
self-check at the end (exits non-zero on failure).
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORECAST_DATE = date(2026, 9, 8)
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-09-08_full.csv")
SEED = 20260908
NDRAW = 400_000
rng = np.random.default_rng(SEED)

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

W = 100
def rule(ch="="):
    print(ch * W)

CHECKS = []
def chk(label, cond):
    CHECKS.append((label, bool(cond)))
    print(("  PASS  " if cond else "  FAIL  ") + label)


# =====================================================================================
# 1.  DRC daily series
# =====================================================================================
rule()
print("1.  DRC DAILY SERIES  (source: data/processed/DRC_numerical_data_daily.csv)")
rule()

drc_path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
raw = {}
blank_rows = []
with open(drc_path) as fh:
    for row in csv.DictReader(fh):
        d = date.fromisoformat(row["date"])
        c = row["national_cumulative_confirmed_cases"]
        k = row["national_cumulative_confirmed_deaths"]
        if c == "" or k == "":
            blank_rows.append(d)
            continue
        raw[d] = (int(c), int(k))

print("rows with usable confirmed cases AND deaths :", len(raw))
print("rows blank on one of the two               :", [str(d) for d in blank_rows])

# -------------------------------------------------------------------------------------
# 1.1  The single data repair this run: the 2026-08-05 gap fill.
#      The scraper's own metadata records a garbage fallback for that day
#      ("national_cumulative_confirmed_cases": "1"), and the CSV row is therefore blank
#      on cases and deaths.  INSP SitRep N-083 for the reporting day of 5 August 2026 is
#      quoted verbatim in data/spread-summaries/spread_summary.json:
#        "records 4,053 cumulative confirmed cases and 1,850 confirmed deaths
#         (case fatality 45.7%) nationally, with 80 new confirmed cases, 49 confirmed
#         deaths ... and 17 recoveries in 24 hours"
#      Arithmetic proof from INSP's own day counts: 3,973 + 80 = 4,053 and
#      1,801 + 49 = 1,850, and 4,053 + 67 = 4,120 (N-084) with 1,850 + 37 = 1,887.
# -------------------------------------------------------------------------------------
meta = json.load(open(os.path.join(REPO, "data", "processed",
                                   "DRC_numerical_data_daily_metadata.json")))
gapfb = {g["date"]: g.get("values", {}) for g in meta.get("insp_gap_fallbacks", [])}
assert gapfb["2026-08-05"].get("national_cumulative_confirmed_cases") == "1", \
    "expected the known garbage 2026-08-05 gap fallback"
assert date(2026, 8, 5) in blank_rows, "expected 2026-08-05 blank in the processed CSV"

GAPFILL = {date(2026, 8, 5): (4053, 1850)}          # INSP N-083, via spread_summary.json
for d, v in GAPFILL.items():
    raw[d] = v
print("\nREPAIR (a) gap fill 2026-08-05 = 4 053 / 1 850  (INSP SitRep N-083, "
      "quoted in spread_summary.json)")
assert raw[date(2026, 8, 4)][0] + 80 == 4053 and raw[date(2026, 8, 4)][1] + 49 == 1850
assert 4053 + 67 == raw[date(2026, 8, 6)][0] and 1850 + 37 == raw[date(2026, 8, 6)][1]
print("    checked: 3 973 + 80 = 4 053, 1 801 + 49 = 1 850, 4 053 + 67 = 4 120, "
      "1 850 + 37 = 1 887")

# The repairs the 2026-09-01 run had to make by hand have been fixed UPSTREAM this week:
# 2026-08-06 no longer reads "5 / 53"; 2026-08-07 carries 4 209 / 1 916 and 2026-08-08
# carries 4 294 / 1 960; 2026-08-12/13/14 no longer swap deaths and recoveries; and the
# INSP-post fallbacks of 23/27/29/30 August now carry correctly labelled values.
UPSTREAM_FIXED = {
    date(2026, 8, 6): (4120, 1887),    # was a mis-parse of N-084's "5 provinces / 53 HZ"
    date(2026, 8, 7): (4209, 1916),    # was mis-dated to 08-08
    date(2026, 8, 8): (4294, 1960),
    date(2026, 8, 12): (4665, 2184),   # deaths/recoveries were swapped
    date(2026, 8, 13): (4727, 2214),
    date(2026, 8, 14): (4843, 2272),
    date(2026, 8, 23): (5584, 2680),   # label-scramble in the INSP-post fallback
    date(2026, 8, 25): (5713, 2744),   # INSP N-103 tables (mirror printed 2 755)
    date(2026, 8, 27): (5863, 2824),
    date(2026, 8, 29): (6041, 2911),
    date(2026, 8, 30): (6100, 2950),
}
for d, v in UPSTREAM_FIXED.items():
    assert raw[d] == v, f"upstream value changed at {d}: {raw[d]} != {v}"
print("\nchecked: the 11 values the 2026-09-01 run had to repair by hand are now correct "
      "in the CSV as delivered")

series = dict(sorted(raw.items()))
ANCHOR_DATE = max(series)
ANCHOR_CASES, ANCHOR_DEATHS = series[ANCHOR_DATE]

# -------------------------------------------------------------------------------------
# 1.2  Reconciliation against the INSP situation reports quoted in spread_summary.json
#      (national daily new confirmations and daily confirmed deaths, N-109 ... N-114)
# -------------------------------------------------------------------------------------
INSP_DAILY = {          # reporting day: (new cases, community deaths, intra-CTE deaths)
    date(2026, 8, 31): (86, 43, 14),   # N-109
    date(2026, 9,  1): (64, 25,  7),   # N-110
    date(2026, 9,  2): (92, 24,  9),   # N-111
    date(2026, 9,  3): (94, 17,  6),   # N-112
    date(2026, 9,  4): (86, 30,  9),   # N-113
    date(2026, 9,  5): (82, 32,  9),   # N-114  <- ANCHOR
}
print("\nreconciliation of the last six reporting days against INSP N-109 ... N-114")
print("  day        CSV new cases  INSP new   CSV new deaths  INSP comm+CTE")
ok_c = ok_d = True
for d, (nc, cd, ctd) in INSP_DAILY.items():
    csv_c = series[d][0] - series[d - timedelta(1)][0]
    csv_d = series[d][1] - series[d - timedelta(1)][1]
    ok_c &= (csv_c == nc)
    ok_d &= (csv_d == cd + ctd)
    print(f"  {d}      {csv_c:>5}        {nc:>5}         {csv_d:>5}         "
          f"{cd:>3}+{ctd:<3} = {cd+ctd:>3}")
chk("INSP N-109..N-114 daily new confirmations reproduce the CSV differences", ok_c)
chk("INSP N-109..N-114 daily (community + intra-CTE) deaths reproduce the CSV "
    "difference", ok_d)

# provincial cumulatives quoted by INSP N-114 for the reporting day of 5 September 2026
PROV_ANCHOR = {          # province: (cumulative cases, cumulative deaths)
    "Ituri":       (5326, 2398),   # N-114, CFR 45.0%
    "North Kivu":  (1000,  659),   # N-114, CFR 65.9%  (highest of the six provinces)
    "Haut-Uele":   ( 249,  105),   # N-114, CFR 42.2%
    "Tshopo":      (  22,    9),   # N-111 (2 Sep) - last provincial statement
    "South Kivu":  (   3,    1),   # closed, last confirmed case 29 May 2026
    "Bas Uele":    (   4,    3),   # N-108 (30 Aug) - last confirmed case 30 Aug 2026
}
PROV_PREV = {            # INSP N-108, reporting day 30 August 2026
    "Ituri":       (5016, 2274),
    "North Kivu":  ( 836,  566),
    "Haut-Uele":   ( 222,   97),
    "Tshopo":      (  19,    8),
    "South Kivu":  (   3,    1),
    "Bas Uele":    (   4,    3),
}
sp_c = sum(v[0] for v in PROV_ANCHOR.values())
sp_d = sum(v[1] for v in PROV_ANCHOR.values())
print(f"\nINSP N-114 provincial cumulatives sum to {sp_c} cases / {sp_d} deaths "
      f"against the national {ANCHOR_CASES} / {ANCHOR_DEATHS}")
chk("provincial cases sum EXACTLY to the national case anchor", sp_c == ANCHOR_CASES)
chk("provincial deaths sum EXACTLY to the national death anchor", sp_d == ANCHOR_DEATHS)

# Africa CDC continental arithmetic (reconciles DRC + Uganda), quoted in spread_summary
chk("Africa CDC No.77 (2 Aug) continental 3 822 / 1 709 = DRC 3 802/1 707 + Uganda 20/2",
    3802 + 20 == 3822 and 1707 + 2 == 1709)
chk("Africa CDC No.83 (8 Aug) continental 4 314 / 1 962 = DRC 4 294/1 960 + Uganda 20/2",
    4294 + 20 == 4314 and 1960 + 2 == 1962)

# monotone, complete fitting window
FIT_START = date(2026, 8, 2)
win = [FIT_START + timedelta(i) for i in range((ANCHOR_DATE - FIT_START).days + 1)]
chk("fitting window 2026-08-02 .. 2026-09-05 complete (no missing day)",
    all(d in series for d in win))
cs = [series[d][0] for d in win]
ds = [series[d][1] for d in win]
chk("cumulative cases strictly non-decreasing over the window",
    all(b >= a for a, b in zip(cs, cs[1:])))
chk("cumulative deaths strictly non-decreasing over the window",
    all(b >= a for a, b in zip(ds, ds[1:])))

newc = {win[i]: cs[i] - cs[i - 1] for i in range(1, len(win))}
newd = {win[i]: ds[i] - ds[i - 1] for i in range(1, len(win))}

print(f"\nDRC ANCHOR  {ANCHOR_DATE}  {ANCHOR_CASES} confirmed cases / "
      f"{ANCHOR_DEATHS} confirmed deaths   (cumulative CFR "
      f"{100*ANCHOR_DEATHS/ANCHOR_CASES:.2f}%)")


# =====================================================================================
# 2.  FRAME  -  reporting week-ending, anchors, horizons
# =====================================================================================
rule()
print("2.  FRAME")
rule()

# WHO weekly external situation reports carry data "as of" these dates - all Sundays.
WHO_AS_OF = [date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2),
             date(2026, 8, 16), date(2026, 8, 23)]     # reports 10/11, 11, 12, 14, 15
chk("every WHO weekly 'data as of' date in the repository is a Sunday",
    all(d.weekday() == 6 for d in WHO_AS_OF))
print("  WHO weekly 'as of' dates:", ", ".join(str(d) for d in WHO_AS_OF),
      "-> reporting week-ending = SUNDAY (verified, not assumed)")

# WHO report 15 (data as of 2026-08-23) states 563 new confirmed cases and 302 new
# confirmed deaths since report 14 (data as of 2026-08-16) - reproduce from the series.
who15_c = series[date(2026, 8, 23)][0] - series[date(2026, 8, 16)][0]
who15_d = series[date(2026, 8, 23)][1] - series[date(2026, 8, 16)][1]
chk("WHO report 15's 563 new cases / 302 new deaths for the week to 2026-08-23 "
    f"reproduced from the series ({who15_c} / {who15_d})",
    (who15_c, who15_d) == (563, 302))

HORIZONS = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += timedelta(1)
for k in range(4):
    HORIZONS.append(d + timedelta(7 * k))
chk("all four horizon dates are Sundays on or after forecast_date",
    all(h.weekday() == 6 and h >= FORECAST_DATE for h in HORIZONS))
print("  horizons:", ", ".join(f"+{i+1} {h}" for i, h in enumerate(HORIZONS)))

DRC_SPANS = [(HORIZONS[0] - ANCHOR_DATE).days] + [7, 7, 7]
DRC_DFA = [(h - ANCHOR_DATE).days for h in HORIZONS]
print(f"  DRC anchor {ANCHOR_DATE} (Saturday) -> days_from_anchor {DRC_DFA}, "
      f"window spans {DRC_SPANS} days")
chk("DRC window spans sum to days_from_anchor at +4", sum(DRC_SPANS) == DRC_DFA[-1])

# ---------------------------------- Uganda frame --------------------------------------
ug_cases_path = os.path.join(REPO, "data", "processed", "uganda",
                             "numerical_data_uganda_cases.csv")
ug_rows = list(csv.DictReader(open(ug_cases_path)))
ug_last_case = max(date.fromisoformat(r["date"]) for r in ug_rows
                   if int(r["new_confirmed_cases"]) > 0)
ug_zero_run = [r for r in ug_rows
               if date.fromisoformat(r["date"]) > ug_last_case]
chk("every Uganda case-series row after 2026-06-21 reports 0 new confirmed cases",
    all(int(r["new_confirmed_cases"]) == 0 for r in ug_zero_run))
ug_snap = list(csv.DictReader(open(os.path.join(
    REPO, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv"))))[-1]
chk("Uganda dashboard snapshot gives 20 cumulative confirmed cases and 2 deaths",
    ug_snap["cumulative_confirmed_cases"] == "20" and ug_snap["cumulative_deaths"] == "2")

# The newest date on which the repository EXPLICITLY states Uganda's confirmed case and
# death totals is WHO weekly external situation report 15, data as of 2026-08-23:
# "20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death
#  ... 38 consecutive days without a new confirmed case since the last patient was
#  discharged on 16 July 2026".   16 July + 38 days = 23 August - consistent.
UG_ANCHOR_DATE = date(2026, 8, 23)
UG_ANCHOR_CASES, UG_ANCHOR_DEATHS = 20, 2
chk("WHO report 15's '38 consecutive days since discharge on 2026-07-16' lands exactly "
    "on the Uganda anchor date",
    date(2026, 7, 16) + timedelta(38) == UG_ANCHOR_DATE)
UG_DFA = [(h - UG_ANCHOR_DATE).days for h in HORIZONS]
UG_SPANS = [UG_DFA[0]] + [7, 7, 7]
UG_CASEFREE_DAYS = (FORECAST_DATE - ug_last_case).days
print(f"  Uganda anchor {UG_ANCHOR_DATE} (Sunday)  {UG_ANCHOR_CASES} confirmed cases / "
      f"{UG_ANCHOR_DEATHS} deaths; outbreak declared over 2026-07-28")
print(f"  Uganda days_from_anchor {UG_DFA}, window spans {UG_SPANS} days; "
      f"{UG_CASEFREE_DAYS} case-free days at forecast_date "
      f"({UG_CASEFREE_DAYS/7:.2f} weeks) since {ug_last_case}")


# =====================================================================================
# 3.  DRC  -  weekly series, day-of-week structure, level and growth
# =====================================================================================
rule()
print("3.  DRC  -  READING THE DYNAMICS")
rule()

SUNDAYS = [date(2026, 7, 12), date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2),
           date(2026, 8, 9), date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30)]
weekly = []
for a, b in zip(SUNDAYS, SUNDAYS[1:]):
    weekly.append((b, series[b][0] - series[a][0], series[b][1] - series[a][1]))

# WHO report 11 attributed 272 retrospective cases / 174 retrospective deaths to the
# 22 July DHIS2 harmonisation of the Ituri and North Kivu provincial databases.  That
# backlog belongs to the week ending 2026-07-26 only; WHO reports 12, 14 and 15 flag no
# retrospective component for any later week.  (Located by DATE, not by index.)
BACKLOG_WEEK, BACKLOG_C, BACKLOG_D = date(2026, 7, 26), 272, 174
adj = []
for b, c, k in weekly:
    if b == BACKLOG_WEEK:
        adj.append((b, c - BACKLOG_C, k - BACKLOG_D))
    else:
        adj.append((b, c, k))
_bl = {b: (c, k) for b, c, k in adj}
_raw = {b: (c, k) for b, c, k in weekly}
chk("the 272/174 retrospective adjustment is applied to the week ending 2026-07-26 "
    "and to no other week",
    _raw[BACKLOG_WEEK] == (839, 470) and
    _bl[BACKLOG_WEEK] == (839 - BACKLOG_C, 470 - BACKLOG_D) and
    all(_bl[b] == _raw[b] for b, _, _ in weekly if b != BACKLOG_WEEK))

print("\n3.1  weekly reported-new series (Mon-Sun weeks; adj = 22 July harmonisation removed)")
print("  week ending    cases  deaths   adj.cases  adj.deaths   ratio    psi")
prev = None
for (b, c, k), (_, ca, ka) in zip(weekly, adj):
    ratio = "  -  " if prev is None else f"{ca/prev:.3f}"
    print(f"  {b}     {c:>5}   {k:>5}      {ca:>6}      {ka:>6}    {ratio}   {ka/ca:.3f}")
    prev = ca

PART_START = date(2026, 8, 31)
PART_C = ANCHOR_CASES - series[date(2026, 8, 30)][0]
PART_D = ANCHOR_DEATHS - series[date(2026, 8, 30)][1]
PART_DAYS = (ANCHOR_DATE - PART_START).days + 1
print(f"  partial week 2026-08-31 .. {ANCHOR_DATE} ({PART_DAYS} of 7 days): "
      f"{PART_C} cases, {PART_D} deaths, psi {PART_D/PART_C:.3f}")

print("\n  rolling 7-day totals, last ten days:")
for i in range(len(win) - 10, len(win)):
    a, b = win[i - 7], win[i]
    rc = series[b][0] - series[a][0]
    rd = series[b][1] - series[a][1]
    print(f"    ending {b}   cases {rc:>4}   deaths {rd:>4}   psi {rd/rc:.4f}")


# ------------------------------------------------------------------------------------
# 3.2  Poisson GLM with a log-linear weekly trend and multiplicative day-of-week terms
# ------------------------------------------------------------------------------------
def poisson_glm_dow(obs, ref):
    """log mu = a + b*t(weeks from ref) + day-of-week terms (Sunday = baseline).
    IRLS; quasi-Poisson dispersion for the slope standard error."""
    n = len(obs)
    t = np.array([(d - ref).days / 7.0 for d, _ in obs])
    y = np.array([v for _, v in obs], float)
    dw = np.array([d.weekday() for d, _ in obs])
    X = [np.ones(n), t] + [(dw == k).astype(float) for k in range(6)]
    X = np.column_stack(X)
    beta = np.zeros(X.shape[1])
    beta[0] = math.log(y.mean())
    for _ in range(300):
        mu = np.exp(X @ beta)
        Wm = np.diag(mu)
        z = X @ beta + (y - mu) / mu
        nb = np.linalg.solve(X.T @ Wm @ X, X.T @ Wm @ z)
        if np.max(np.abs(nb - beta)) < 1e-12:
            beta = nb
            break
        beta = nb
    mu = np.exp(X @ beta)
    p = X.shape[1]
    phi = float(((y - mu) ** 2 / mu).sum() / (n - p))
    se = float(np.sqrt(np.diag(np.linalg.inv(X.T @ np.diag(mu) @ X) * phi)[1]))
    dowlog = np.array(list(beta[2:8]) + [0.0])
    idx = np.exp(dowlog)
    idx = idx / idx.mean()
    level = float(math.exp(beta[0]) * np.exp(dowlog).mean())   # DOW-averaged rate at ref
    return dict(slope=float(beta[1]), se=se, phi=phi, level=level,
                dow=dict(zip(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], idx)))

def newobs(start, idx):
    return [(d, (newc if idx == 0 else newd)[d])
            for d in win[1:] if d >= start]

print("\n3.2  Poisson GLM (log-linear weekly trend + multiplicative day-of-week terms)")
glm = {}
for lab, st in [("34 d 08-03..09-05", date(2026, 8, 3)),
                ("28 d 08-09..09-05", date(2026, 8, 9)),
                ("21 d 08-16..09-05", date(2026, 8, 16)),
                ("14 d 08-23..09-05", date(2026, 8, 23))]:
    g = poisson_glm_dow(newobs(st, 0), ANCHOR_DATE)
    glm[lab] = g
    print(f"  CASES  {lab}: slope {g['slope']:+.5f}/wk (se {g['se']:.5f}, ratio "
          f"{math.exp(g['slope']):.4f})  level at anchor {g['level']:.2f}/day  "
          f"dispersion {g['phi']:.2f}")
DOW = glm["34 d 08-03..09-05"]["dow"]
print("  day-of-week index (34-day fit, trend-controlled):",
      {k: round(v, 3) for k, v in DOW.items()})
glm_d = {}
for lab, st in [("34 d", date(2026, 8, 3)), ("28 d", date(2026, 8, 9)),
                ("21 d", date(2026, 8, 16))]:
    g = poisson_glm_dow(newobs(st, 1), ANCHOR_DATE)
    glm_d[lab] = g
    print(f"  DEATHS {lab}            : slope {g['slope']:+.5f}/wk (se {g['se']:.5f})  "
          f"level at anchor {g['level']:.2f}/day")
DOW_D = glm_d["34 d"]["dow"]

# nowcast of the (6 of 7 day) week ending 2026-09-06 using the DOW index
part_days = [PART_START + timedelta(i) for i in range(PART_DAYS)]
wsum_c = sum(DOW[d.strftime("%a")] for d in part_days)
wsum_d = sum(DOW_D[d.strftime("%a")] for d in part_days)
NOWCAST_C = PART_C * 7.0 / wsum_c
NOWCAST_D = PART_D * 7.0 / wsum_d
print(f"\n  DOW-adjusted nowcast of the week ending 2026-09-06 (6 observed days carry "
      f"{wsum_c:.3f}/7 of a week's case weight):")
print(f"    cases  {PART_C} x 7/{wsum_c:.3f} = {NOWCAST_C:.1f}      "
      f"deaths {PART_D} x 7/{wsum_d:.3f} = {NOWCAST_D:.1f}")
print(f"    -> weekly path 540, 579, 640, 563, 516, ~{NOWCAST_C:.0f}   "
      f"(a plateau with the anchor week the trough, not a trend)")

# ------------------------------------------------------------------------------------
# 3.3  Level at the anchor - seven reconciled reads
# ------------------------------------------------------------------------------------
print("\n3.3  where the instantaneous level is at the anchor (2026-09-05)")
reads = []
for nd in (3, 4, 7, 14, 21):
    a, b = win[-1 - nd], win[-1]
    tot = series[b][0] - series[a][0]
    dw = sum(DOW[(a + timedelta(1 + i)).strftime("%a")] for i in range(nd))
    reads.append((f"last {nd:>2} d trailing mean", tot / nd, tot * 7.0 / dw / 7.0))
reads.append(("partial week DOW-adjusted", PART_C / PART_DAYS, NOWCAST_C / 7.0))
for lab in ("14 d 08-23..09-05", "21 d 08-16..09-05", "28 d 08-09..09-05",
            "34 d 08-03..09-05"):
    reads.append((f"GLM level at anchor, {lab}", glm[lab]["level"], glm[lab]["level"]))
print("  construction                       raw cases/day   DOW-adjusted / at anchor")
for lab, rawv, adjv in reads:
    print(f"  {lab:<34} {rawv:>10.2f}        {adjv:>10.2f}")

LEVEL_POOL = [reads[2][2],           # trailing 7 d - DOW-neutral by construction
              reads[3][2], reads[4][2],
              reads[5][2],           # partial week, DOW-adjusted
              glm["14 d 08-23..09-05"]["level"], glm["21 d 08-16..09-05"]["level"],
              glm["28 d 08-09..09-05"]["level"], glm["34 d 08-03..09-05"]["level"]]
print(f"  pool of eight reads: min {min(LEVEL_POOL):.2f}  median "
      f"{float(np.median(LEVEL_POOL)):.2f}  mean {float(np.mean(LEVEL_POOL)):.2f}  "
      f"max {max(LEVEL_POOL):.2f}")

LAM0 = 80.5          # adopted instantaneous level, confirmed cases/day, at 2026-09-05
ANCHOR_WEEK_RATE = (series[ANCHOR_DATE][0] - series[ANCHOR_DATE - timedelta(7)][0]) / 7.0
print(f"  ADOPTED lambda_0 = {LAM0:.1f} confirmed cases/day at the anchor")
print(f"  (trailing 7 days 2026-08-30..09-05 contain each weekday exactly once: "
      f"{ANCHOR_WEEK_RATE:.2f}/day, DOW-neutral with no model assumption)")

# ------------------------------------------------------------------------------------
# 3.4  Growth: top-down aggregate fits vs bottom-up provincial recomposition
# ------------------------------------------------------------------------------------
print("\n3.4  growth")
# w/e 08-02 .. 08-30: the 5 clean weekly totals.  The two earliest weeks are dropped -
# w/e 07-19 as the outbreak's early-ascertainment ramp, and w/e 07-26 because its value
# is itself an estimate after the 272/174 backlog subtraction.  Located by DATE.
FIT_FROM = date(2026, 8, 2)
wk_vals = [c for b, c, _ in adj if b >= FIT_FROM]
assert len(wk_vals) == 5, f"expected 5 clean weekly totals, got {len(wk_vals)}"
def loglin(v):
    t = np.arange(len(v), dtype=float)
    y = np.log(np.array(v, float))
    b, a = np.polyfit(t, y, 1)
    r = y - (a + b * t)
    sd = math.sqrt((r ** 2).sum() / max(1, len(v) - 2))
    return float(b), float(sd / math.sqrt(((t - t.mean()) ** 2).sum()))

FITS = []
b, s_ = loglin(wk_vals)
FITS.append(("log-linear, 5 weekly totals 08-02..08-30", b, s_))
for lab in ("21 d 08-16..09-05", "28 d 08-09..09-05"):
    FITS.append((f"Poisson GLM+DOW, daily new, {lab}", glm[lab]["slope"], glm[lab]["se"]))
print("  top-down fits (three non-overlapping constructions)")
print("  fit                                          slope/wk       se     ratio")
for lab, sl, se in FITS:
    print(f"  {lab:<44} {sl:+.5f}  {se:.5f}   {math.exp(sl):.4f}")
wts = [1.0 / se ** 2 for _, _, se in FITS]
TOPDOWN = sum(w * sl for w, (_, sl, _) in zip(wts, FITS)) / sum(wts)
print(f"  inverse-variance blend (TOP-DOWN)            {TOPDOWN:+.5f}            "
      f"{math.exp(TOPDOWN):.4f}")

print("\n  bottom-up provincial recomposition, 2026-08-30 -> 2026-09-05 "
      f"({PART_DAYS} days, both endpoints asserted to sum exactly to the national totals)")
print("  province      30 Aug -> 5 Sep    +6d   /day  DOW-adj/day   prev wk /day  "
      "direction        cum CFR")
prev_rate = {"Ituri": 361 / 7, "North Kivu": 108 / 7, "Haut-Uele": 41 / 7,
             "Tshopo": 4 / 7, "South Kivu": 0.0, "Bas Uele": 2 / 7}
dow_scale = wsum_c / 7.0 * 7.0 / PART_DAYS       # raw-per-day -> DOW-adjusted per day
prov_rate, prov_r = {}, {}
for p in PROV_ANCHOR:
    dc = PROV_ANCHOR[p][0] - PROV_PREV[p][0]
    raw_pd = dc / PART_DAYS
    adj_pd = dc * 7.0 / wsum_c / 7.0 * 7.0 / 7.0 * 7.0 / 7.0
    adj_pd = dc / wsum_c                          # = dc*7/wsum_c/7
    prov_rate[p] = adj_pd
    pr = prev_rate[p]
    if pr > 0 and adj_pd > 0:
        prov_r[p] = math.log(adj_pd / pr)
    else:
        prov_r[p] = 0.0
    direc = ("RISING  " if adj_pd > pr * 1.05 else
             "SLOWING " if adj_pd < pr * 0.95 else "flat    ")
    cfr = 100 * PROV_ANCHOR[p][1] / PROV_ANCHOR[p][0]
    print(f"  {p:<12} {PROV_PREV[p][0]:>5} -> {PROV_ANCHOR[p][0]:>5}  {dc:>+6}  "
          f"{raw_pd:>5.2f}     {adj_pd:>6.2f}       {pr:>6.2f}      {direc} "
          f"{100*(adj_pd/pr-1) if pr>0 else float('nan'):>+7.1f}%   {cfr:>5.1f}%")
tot_rate = sum(prov_rate.values())
print(f"  TOTAL        {sum(v[0] for v in PROV_PREV.values()):>5} -> "
      f"{sp_c:>5}  {PART_C:>+6}  {PART_C/PART_DAYS:>5.2f}     {tot_rate:>6.2f}       "
      f"{516/7:>6.2f}")
chk("bottom-up DOW-adjusted provincial rates sum to the DOW-adjusted national rate",
    abs(tot_rate - NOWCAST_C / 7.0) < 1e-6)

# per-province forward growth, damped from the realised step, share-weighted
PROV_FWD = {"Ituri": -0.045, "North Kivu": +0.120, "Haut-Uele": -0.050,
            "Tshopo": 0.0, "South Kivu": 0.0, "Bas Uele": 0.0}
BOTTOMUP = sum(prov_rate[p] / tot_rate * PROV_FWD[p] for p in prov_rate)
print("\n  adopted forward per-province weekly log-growth (each damped well inside its "
      "realised step):")
for p, r in PROV_FWD.items():
    print(f"    {p:<12} {r:+.3f}/wk   share of current new confirmations "
          f"{100*prov_rate[p]/tot_rate:>5.1f}%")
print(f"  share-weighted national growth (BOTTOM-UP)   {BOTTOMUP:+.5f}            "
      f"{math.exp(BOTTOMUP):.4f}")

R_CENTRAL = 0.5 * (TOPDOWN + BOTTOMUP)
PHI = 0.85           # Gardner & McKenzie 1985; usual range 0.80-0.98
print(f"\n  ADOPTED central weekly log-growth = mean(top-down, bottom-up) = "
      f"{R_CENTRAL:+.5f}  (ratio {math.exp(R_CENTRAL):.4f})")
print(f"  damped with phi = {PHI} -> step log-growths "
      + ", ".join(f"{R_CENTRAL*PHI**k:+.5f}" for k in range(4)))

R_STEP = [R_CENTRAL * PHI ** k for k in range(4)]

# ------------------------------------------------------------------------------------
# 3.5  R_eff diagnostic (NOT used to generate the forecast)
# ------------------------------------------------------------------------------------
GI_MEAN, GI_SD = 15.4, 9.3                # Nash et al. 2024 serial interval
def reff(weekly_ratio):
    r = math.log(weekly_ratio) / 7.0      # per day
    return (1.0 + r * GI_SD ** 2 / GI_MEAN) ** (GI_MEAN ** 2 / GI_SD ** 2)
print("\n3.5  R_eff diagnostic (Wallinga-Lipsitch R = 1/M(-r); gamma GI mean 15.4 d, "
      "sd 9.3 d, Nash et al. 2024)")
for lab, ratio in [("w/e 2026-08-16", 640 / 579), ("w/e 2026-08-23", 563 / 640),
                   ("w/e 2026-08-30", 516 / 563),
                   ("w/e 2026-09-06 nowcast", NOWCAST_C / 516),
                   ("top-down blend", math.exp(TOPDOWN)),
                   ("bottom-up blend", math.exp(BOTTOMUP)),
                   ("central path, step 1", math.exp(R_STEP[0]))]:
    print(f"    {lab:<26} weekly ratio {ratio:.3f}  ->  R_eff {reff(ratio):.2f}")

# ------------------------------------------------------------------------------------
# 3.6  Deaths - lag-blended incident CFR estimated under the same blend it is used in
# ------------------------------------------------------------------------------------
BLEND_NOW, BLEND_PREV = 0.65, 0.35
print("\n3.6  deaths: lag-blended incident CFR  psi' , applied to "
      "0.65 x rate(window) + 0.35 x rate(previous window)")
wk_c = [c for _, c, _ in adj]
wk_d = [k for _, _, k in adj]
wk_lab = [b for b, _, _ in adj]
print("  week ending    psi (same window)   psi' (lag-blended)")
psis = []
for i in range(1, len(wk_c)):
    den = BLEND_NOW * wk_c[i] + BLEND_PREV * wk_c[i - 1]
    psis.append((wk_lab[i], wk_d[i] / wk_c[i], wk_d[i] / den))
den = BLEND_NOW * NOWCAST_C + BLEND_PREV * wk_c[-1]
psis.append((date(2026, 9, 6), PART_D / PART_C, NOWCAST_D / den))
for lab, a, b in psis[-5:]:
    print(f"  {lab}          {a:.4f}              {b:.4f}")
for nd in (7, 14, 21):
    a, b = win[-1 - nd], win[-1]
    rc = series[b][0] - series[a][0]
    rd = series[b][1] - series[a][1]
    print(f"  rolling {nd:>2}-day same-window psi at the anchor: {rd/rc:.4f}")

PSI = 0.483          # adopted central lag-blended incident CFR
PSI_DRIFT = 0.002    # +0.2 %/week, province-mix drift toward North Kivu
PSI_LNSD = 0.085     # parameter uncertainty on psi'
PSI_RWSD = 0.048     # per-week random walk on psi'
print(f"  ADOPTED psi' = {PSI:.3f}  ~ LogNormal(ln {PSI:.3f}, {PSI_LNSD}), random walk "
      f"sd {PSI_RWSD}/wk, drift {PSI_DRIFT:+.3f}/wk")
recov = 1548         # INSP N-114 cumulative recoveries, 2026-09-05 (CSV column)
print(f"  cumulative reported CFR at the anchor {100*ANCHOR_DEATHS/ANCHOR_CASES:.2f}% "
      f"(48.36% on 2026-08-30 - the FIRST fall of the outbreak);  resolved-outcome CFR "
      f"{100*ANCHOR_DEATHS/(ANCHOR_DEATHS+recov):.1f}%; "
      f"{ANCHOR_CASES-ANCHOR_DEATHS-recov} confirmed cases with no recorded outcome")

# ------------------------------------------------------------------------------------
# 3.7  Uncertainty budget
# ------------------------------------------------------------------------------------
SD_LEVEL   = 0.115   # step-1 log-level uncertainty (eight level reads span 74.4-82.6)
SD_RW      = 0.130   # per-step log-level random-walk innovation (Funk et al. 2019)
SD_GOFF    = 0.052   # persistent per-path weekly growth offset
NB_C, NB_D = 110.0, 85.0          # negative-binomial observation sizes
P_DUMP, DUMP_MED, DUMP_LNSD = 0.12, 110.0, 0.70
P_CTRL, CTRL_EXTRA = 0.18, -0.09  # "control takes hold" regime, from window 2
P_EXP,  EXP_EXTRA  = 0.22, +0.06  # "renewed expansion / urban seeding" regime
CFR_LO, CFR_HI = 0.43, 0.57       # guard rail on the cumulative CFR
print("\n3.7  uncertainty budget")
for lab, val in [("step-1 log-level sd", SD_LEVEL), ("per-step RW innovation sd", SD_RW),
                 ("persistent growth offset sd", SD_GOFF),
                 ("NegBin size, cases", NB_C), ("NegBin size, deaths", NB_D),
                 ("dump probability / 7 d", P_DUMP), ("dump median (cases)", DUMP_MED),
                 ("P(control regime)", P_CTRL), ("P(expansion regime)", P_EXP)]:
    print(f"    {lab:<30} {val}")


# =====================================================================================
# 4.  MONTE CARLO  -  DRC
# =====================================================================================
rule()
print("4.  MONTE CARLO  (seed %d, %d draws)" % (SEED, NDRAW))
rule()

def negbin(mean, size):
    mean = np.maximum(mean, 1e-9)
    p = size / (size + mean)
    return rng.negative_binomial(size, p)

L0 = LAM0 * np.exp(rng.normal(0.0, SD_LEVEL, NDRAW))
goff = rng.normal(0.0, SD_GOFF, NDRAW)
u = rng.random(NDRAW)
regime = np.where(u < P_CTRL, CTRL_EXTRA,
                  np.where(u < P_CTRL + P_EXP, EXP_EXTRA, 0.0))
psi_path = PSI * np.exp(rng.normal(0.0, PSI_LNSD, NDRAW))

lam = L0.copy()
rw = np.zeros(NDRAW)
prev_rate = np.full(NDRAW, ANCHOR_WEEK_RATE)
new_cases, new_deaths = [], []
psi_k = psi_path.copy()

for k, span in enumerate(DRC_SPANS):
    rk = R_STEP[k] + goff + (regime if k >= 1 else 0.0)
    rw = rw + rng.normal(0.0, SD_RW, NDRAW)
    rate = lam * np.exp(rk * span / 14.0) * np.exp(rw)
    lam = lam * np.exp(rk * span / 7.0)

    p_dump = 1.0 - (1.0 - P_DUMP) ** (span / 7.0)
    dump = np.where(rng.random(NDRAW) < p_dump,
                    np.exp(rng.normal(math.log(DUMP_MED), DUMP_LNSD, NDRAW)), 0.0)

    c = negbin(rate * span + dump, NB_C)
    if k >= 1:
        psi_k = psi_k * np.exp(rng.normal(0.0, PSI_RWSD, NDRAW)) * (1.0 + PSI_DRIFT)
    dmean = psi_k * (BLEND_NOW * rate + BLEND_PREV * prev_rate) * span + PSI * dump
    d_ = negbin(dmean, NB_D)

    new_cases.append(c)
    new_deaths.append(d_)
    prev_rate = rate

cum_c = ANCHOR_CASES + np.cumsum(np.array(new_cases), axis=0)
cum_d = ANCHOR_DEATHS + np.cumsum(np.array(new_deaths), axis=0)

# guard rail: cumulative CFR inside [0.43, 0.57] and cumulative deaths non-decreasing
for k in range(4):
    cum_d[k] = np.clip(cum_d[k], CFR_LO * cum_c[k], CFR_HI * cum_c[k])
    lo = ANCHOR_DEATHS if k == 0 else cum_d[k - 1]
    cum_d[k] = np.maximum(cum_d[k], lo)
cum_d = np.rint(cum_d).astype(np.int64)
new_deaths = [cum_d[0] - ANCHOR_DEATHS] + [cum_d[k] - cum_d[k - 1] for k in range(1, 4)]

Q = [5, 25, 50, 75, 95]
def qs(a):
    return [int(round(x)) for x in np.percentile(a, Q)]

print("\nDRC central path (deterministic, before the mixtures):")
lam_c, prev_c = LAM0, ANCHOR_WEEK_RATE
cc_, dd_ = ANCHOR_CASES, ANCHOR_DEATHS
psic = PSI
for k, span in enumerate(DRC_SPANS):
    rate = lam_c * math.exp(R_STEP[k] * span / 14.0)
    lam_c = lam_c * math.exp(R_STEP[k] * span / 7.0)
    if k >= 1:
        psic *= (1.0 + PSI_DRIFT)
    ic = rate * span
    idd = psic * (BLEND_NOW * rate + BLEND_PREV * prev_c) * span
    cc_ += ic
    dd_ += idd
    print(f"  +{k+1} {HORIZONS[k]}  span {span} d  mean rate {rate:6.2f}/day  "
          f"new cases {ic:7.1f}  new deaths {idd:6.1f}  cum {cc_:8.1f} / {dd_:7.1f}  "
          f"implied CFR {100*dd_/cc_:.2f}%")
    prev_c = rate


# =====================================================================================
# 5.  MONTE CARLO  -  Uganda re-introduction hazard model
# =====================================================================================
rule()
print("5.  UGANDA  -  re-introduction / importation forecast")
rule()
UG_HAZ_MED, UG_HAZ_LNSD = 0.075, 0.50      # per week, P(>=1 newly confirmed case)
UG_CFR = 0.10                              # Uganda's own realised CFR, 2/20
CL_SIZE = np.array([1, 2, 3, 4, 5, 6, 8, 12])
CL_P = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])
SPLIT_NOW = 0.60                           # share confirmed in the introduction window
print(f"  rule-of-three upper bound on 0 events in {UG_CASEFREE_DAYS/7:.2f} case-free "
      f"weeks: {3/(UG_CASEFREE_DAYS/7):.3f}/week")
print(f"  hazard ~ LogNormal(ln {UG_HAZ_MED}, {UG_HAZ_LNSD}) per week, drawn once per "
      f"path (parameter, not observation, uncertainty)")
haz = UG_HAZ_MED * np.exp(rng.normal(0.0, UG_HAZ_LNSD, NDRAW))
print(f"  E[hazard] {haz.mean():.4f}/wk, 95th pct {np.percentile(haz,95):.4f}/wk")
print(f"  cluster size given an introduction: E[size] {float((CL_SIZE*CL_P).sum()):.2f}")

ug_new_c = [np.zeros(NDRAW, np.int64) for _ in range(4)]
carry = np.zeros(NDRAW, np.int64)
for k, span in enumerate(UG_SPANS):
    n_int = rng.poisson(haz * span / 7.0)
    tot = np.zeros(NDRAW, np.int64)
    mx = int(n_int.max())
    for j in range(mx):
        act = n_int > j
        sz = rng.choice(CL_SIZE, size=NDRAW, p=CL_P)
        tot += np.where(act, sz, 0)
    now = rng.binomial(tot, SPLIT_NOW)
    ug_new_c[k] = now + carry
    carry = tot - now
ug_new_d = [rng.binomial(c, UG_CFR) for c in ug_new_c]
ug_cum_c = UG_ANCHOR_CASES + np.cumsum(np.array(ug_new_c), axis=0)
ug_cum_d = UG_ANCHOR_DEATHS + np.cumsum(np.array(ug_new_d), axis=0)
p_any = 1.0 - float(np.mean(ug_cum_c[-1] == UG_ANCHOR_CASES))
print(f"  P(Uganda reports >=1 newly confirmed case in the four weeks) = {100*p_any:.1f}%")
print("  per-window P(>=1 newly confirmed case): " +
      ", ".join(f"+{k+1} {100*float(np.mean(ug_new_c[k]>0)):.1f}%" for k in range(4)))


# =====================================================================================
# 6.  ASSEMBLE THE CSV
# =====================================================================================
rule()
print("6.  RESULTS")
rule()

rows = []
def emit(country, anchor_date, dfa, metric, typ, k, arr, med_override=None,
         floor_hi90=None, floor_lo=None):
    lo90, lo50, med, hi50, hi90 = qs(arr)
    if med_override is not None:
        med = int(med_override)
    if floor_hi90 is not None:
        hi90 = max(hi90, floor_hi90)
    if floor_lo is not None:
        lo90 = max(lo90, floor_lo)
        lo50 = max(lo50, floor_lo)
    # enforce ordering (integer rounding of separate quantiles can tie/invert)
    lo50 = min(max(lo50, lo90), med)
    hi50 = max(min(hi50, hi90), med)
    lo90 = min(lo90, lo50)
    hi90 = max(hi90, hi50)
    vals = [max(0, int(v)) for v in (med, lo50, hi50, lo90, hi90)]
    rows.append([FORECAST_DATE.isoformat(), anchor_date.isoformat(), dfa, country,
                 metric, typ, f"+{k+1}", HORIZONS[k].isoformat()] + vals)
    return vals

# ---- DRC ---------------------------------------------------------------------------
drc_new_c_med = [int(round(np.percentile(new_cases[k], 50))) for k in range(4)]
drc_new_d_med = [int(round(np.percentile(new_deaths[k], 50))) for k in range(4)]
drc_cum_c_med = list(np.cumsum(drc_new_c_med) + ANCHOR_CASES)
drc_cum_d_med = list(np.cumsum(drc_new_d_med) + ANCHOR_DEATHS)

print(f"\nDRC  -  anchor {ANCHOR_DATE}: {ANCHOR_CASES} confirmed cases, "
      f"{ANCHOR_DEATHS} confirmed deaths")
print("  h  date        d  new cases (50% / 90%)              cum cases (50% / 90%)")
for k in range(4):
    v = emit("DRC", ANCHOR_DATE, DRC_DFA[k], "cases", "new", k, new_cases[k],
             med_override=drc_new_c_med[k])
    w = emit("DRC", ANCHOR_DATE, DRC_DFA[k], "cases", "cumulative", k, cum_c[k],
             med_override=drc_cum_c_med[k], floor_lo=ANCHOR_CASES)
    print(f"  +{k+1} {HORIZONS[k]} {DRC_DFA[k]:>3}  {v[0]:>5} ({v[1]}-{v[2]} / "
          f"{v[3]}-{v[4]})      {w[0]:>5} ({w[1]}-{w[2]} / {w[3]}-{w[4]})")
print("  h  date        d  new deaths (50% / 90%)             cum deaths (50% / 90%)"
      "   implied CFR")
for k in range(4):
    v = emit("DRC", ANCHOR_DATE, DRC_DFA[k], "deaths", "new", k, new_deaths[k],
             med_override=drc_new_d_med[k])
    w = emit("DRC", ANCHOR_DATE, DRC_DFA[k], "deaths", "cumulative", k, cum_d[k],
             med_override=drc_cum_d_med[k], floor_lo=ANCHOR_DEATHS)
    print(f"  +{k+1} {HORIZONS[k]} {DRC_DFA[k]:>3}  {v[0]:>5} ({v[1]}-{v[2]} / "
          f"{v[3]}-{v[4]})      {w[0]:>5} ({w[1]}-{w[2]} / {w[3]}-{w[4]})   "
          f"{100*drc_cum_d_med[k]/drc_cum_c_med[k]:.2f}%")
print("  implied median daily rates: " +
      ", ".join(f"{drc_new_c_med[k]/DRC_SPANS[k]:.1f}" for k in range(4)) +
      " confirmed cases/day; " +
      ", ".join(f"{drc_new_d_med[k]/DRC_SPANS[k]:.1f}" for k in range(4)) +
      " confirmed deaths/day")

# ---- Uganda ------------------------------------------------------------------------
ug_new_c_med = [int(round(np.percentile(ug_new_c[k], 50))) for k in range(4)]
ug_new_d_med = [int(round(np.percentile(ug_new_d[k], 50))) for k in range(4)]
ug_cum_c_med = list(np.cumsum(ug_new_c_med) + UG_ANCHOR_CASES)
ug_cum_d_med = list(np.cumsum(ug_new_d_med) + UG_ANCHOR_DEATHS)

print(f"\nUganda  -  anchor {UG_ANCHOR_DATE}: {UG_ANCHOR_CASES} confirmed cases, "
      f"{UG_ANCHOR_DEATHS} deaths (outbreak declared over 2026-07-28)")
print("  h  date        d  new cases (90%)   cum cases (90%)   new deaths (90%)   "
      "cum deaths (90%)")
ug_print = []
for k in range(4):
    a = emit("Uganda", UG_ANCHOR_DATE, UG_DFA[k], "cases", "new", k, ug_new_c[k],
             med_override=ug_new_c_med[k], floor_hi90=2)
    b = emit("Uganda", UG_ANCHOR_DATE, UG_DFA[k], "cases", "cumulative", k, ug_cum_c[k],
             med_override=ug_cum_c_med[k], floor_lo=UG_ANCHOR_CASES)
    c = emit("Uganda", UG_ANCHOR_DATE, UG_DFA[k], "deaths", "new", k, ug_new_d[k],
             med_override=ug_new_d_med[k], floor_hi90=1)
    d_ = emit("Uganda", UG_ANCHOR_DATE, UG_DFA[k], "deaths", "cumulative", k, ug_cum_d[k],
              med_override=ug_cum_d_med[k], floor_hi90=3, floor_lo=UG_ANCHOR_DEATHS)
    ug_print.append((a, b, c, d_))
    print(f"  +{k+1} {HORIZONS[k]} {UG_DFA[k]:>3}   {a[0]} ({a[3]}-{a[4]})        "
          f"{b[0]} ({b[3]}-{b[4]})        {c[0]} ({c[3]}-{c[4]})           "
          f"{d_[0]} ({d_[3]}-{d_[4]})")

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"\nwritten: {OUT_CSV}  ({len(rows)} rows)")


# =====================================================================================
# 7.  SCORING THE PRIOR RUNS
# =====================================================================================
rule()
print("7.  SCORING THE PRIOR RUNS AGAINST OUTTURN (DRC cumulative, observed dates only)")
rule()
prior_files = ["2026-07-28_full.csv", "2026-08-04_full.csv", "2026-08-11_full.csv",
               "2026-08-18_full.csv", "2026-08-25_full.csv", "2026-09-01_full.csv"]
n50 = n90 = ntot = 0
for f in prior_files:
    p = os.path.join(REPO, "forecasts", "numbers", f)
    if not os.path.exists(p):
        continue
    for r in csv.DictReader(open(p)):
        if r["country"] != "DRC" or r["type"] != "cumulative":
            continue
        h = date.fromisoformat(r["horizon_date"])
        if h not in series:
            continue
        obs = series[h][0] if r["metric"] == "cases" else series[h][1]
        med, lo50, hi50 = int(r["median"]), int(r["lo50"]), int(r["hi50"])
        lo90, hi90 = int(r["lo90"]), int(r["hi90"])
        in50 = lo50 <= obs <= hi50
        in90 = lo90 <= obs <= hi90
        ntot += 1
        n50 += in50
        n90 += in90
        print(f"  {f[:10]} {r['horizon']} {h} {r['metric']:<6} pred {med:>5} "
              f"({lo50}-{hi50} / {lo90}-{hi90})  obs {obs:>5}  "
              f"{'IN50' if in50 else ('in90' if in90 else 'OUTSIDE 90')}")
print(f"\n  aggregate: {n50}/{ntot} inside the nominal-50% band ({100*n50/ntot:.0f}%), "
      f"{n90}/{ntot} inside the nominal-90% band ({100*n90/ntot:.0f}%)")
print("  NOTE the newest horizon date of the 2026-09-01 run (2026-09-06) is one day "
      "beyond the data horizon and is therefore NOT scorable.")
print(f"  Interim diagnostic only: cumulative cases already stand at {ANCHOR_CASES} on "
      f"{ANCHOR_DATE}, so the 2026-09-06 outturn is bounded below by {ANCHOR_CASES}.")
for f, hor in [("2026-08-25_full.csv", "+2"), ("2026-09-01_full.csv", "+1")]:
    p = os.path.join(REPO, "forecasts", "numbers", f)
    for r in csv.DictReader(open(p)):
        if (r["country"], r["metric"], r["type"], r["horizon"]) == \
           ("DRC", "cases", "cumulative", hor):
            print(f"    {f[:10]} {hor} 2026-09-06 predicted {r['median']} "
                  f"({r['lo50']}-{r['hi50']} / {r['lo90']}-{r['hi90']}); a Sunday at the "
                  f"anchor level and the fitted Sunday index "
                  f"({DOW['Sun']:.3f}) implies ~{ANCHOR_CASES + LAM0*DOW['Sun']:.0f}")


# =====================================================================================
# 8.  SELF-CHECK
# =====================================================================================
rule()
print("8.  SELF-CHECK")
rule()
out = list(csv.DictReader(open(OUT_CSV)))
chk("header matches the specification exactly",
    list(out[0].keys()) == HEADER)
chk("16 rows per country, 32 rows total",
    len(out) == 32 and
    all(sum(1 for r in out if r["country"] == c) == 16 for c in ("DRC", "Uganda")))
ordok = allnn = True
for r in out:
    v = [int(r[x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
    ordok &= all(a <= b for a, b in zip(v, v[1:]))
    allnn &= all(x >= 0 for x in v)
chk("lo90 <= lo50 <= median <= hi50 <= hi90 on all 32 rows", ordok)
chk("all values are non-negative integers", allnn)

widen = True
print("  interval widths by horizon:")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            sel = sorted((r for r in out if (r["country"], r["metric"], r["type"]) ==
                          (c, m, t)), key=lambda r: r["horizon"])
            w50 = [int(r["hi50"]) - int(r["lo50"]) for r in sel]
            w90 = [int(r["hi90"]) - int(r["lo90"]) for r in sel]
            ok = (all(b >= a for a, b in zip(w50, w50[1:])) and
                  all(b >= a for a, b in zip(w90, w90[1:])))
            widen &= ok
            print(f"    {c:<7}{m:<7}{t:<11} 50% {w50}   90% {w90}   "
                  f"{'ok' if ok else 'NOT MONOTONE'}")
chk("50% and 90% widths non-decreasing with the horizon for every series", widen)

exact = True
for c, ac, ad in (("DRC", ANCHOR_CASES, ANCHOR_DEATHS),
                  ("Uganda", UG_ANCHOR_CASES, UG_ANCHOR_DEATHS)):
    for m, a0 in (("cases", ac), ("deaths", ad)):
        nw = [int(r["median"]) for r in sorted(
            (r for r in out if (r["country"], r["metric"], r["type"]) == (c, m, "new")),
            key=lambda r: r["horizon"])]
        cu = [int(r["median"]) for r in sorted(
            (r for r in out if (r["country"], r["metric"], r["type"]) ==
             (c, m, "cumulative")), key=lambda r: r["horizon"])]
        exact &= (list(np.cumsum(nw) + a0) == cu)
        for r in out:
            if (r["country"], r["metric"], r["type"]) == (c, m, "cumulative"):
                exact &= all(int(r[x]) >= a0 for x in ("lo90", "lo50", "median",
                                                       "hi50", "hi90"))
chk("cumulative median = anchor + cumsum(new medians) exactly, and every cumulative "
    "bound >= anchor", exact)

cfrs = [drc_cum_d_med[k] / drc_cum_c_med[k] for k in range(4)]
print("  implied cumulative CFR on the DRC median path: " +
      ", ".join(f"{100*x:.2f}%" for x in cfrs) +
      f"   (anchor {100*ANCHOR_DEATHS/ANCHOR_CASES:.2f}%)")
chk(f"implied cumulative CFR inside the guard rail [{CFR_LO}, {CFR_HI}] and inside the "
    "historical BDBV band 40%-53.8%",
    all(CFR_LO <= x <= CFR_HI and 0.40 <= x <= 0.538 for x in cfrs))
chk("DRC every 'new' median > 0 and the case path stays above the anchor",
    all(x > 0 for x in drc_new_c_med) and drc_cum_c_med[0] > ANCHOR_CASES)

rule()
bad = [l for l, ok in CHECKS if not ok]
print(f"SELF-CHECK: {len(CHECKS) - len(bad)}/{len(CHECKS)} passed")
if bad:
    for l in bad:
        print("  FAILED:", l)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
rule()
