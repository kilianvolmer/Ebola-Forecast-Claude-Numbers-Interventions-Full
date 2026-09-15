#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week probabilistic forecast of REPORTED CONFIRMED cases and deaths
2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda re-introduction)

forecast_date : 2026-09-15 (Tuesday, from the run context)
outputs       : forecasts/numbers/2026-09-15_full.csv   (32 rows = 16 per country)
reasoning     : reasoning/2026-09-15_numbers-forecast-full.md

Run:  python3 forecasts/numbers/2026-09-15_numbers_model.py
Exits non-zero if any integrity assertion or self-check fails.

--------------------------------------------------------------------------------
TARGET
--------------------------------------------------------------------------------
Reported, laboratory-CONFIRMED cumulative cases and deaths, and the weekly
increments between horizons, as they appear in INSP / WHO reporting.  Probable
and suspected cases are excluded from the target (they enter only as covariates
for interval width).  This forecasts REPORTED COUNTS ONLY - not the true epidemic
size, not the timing of a curve-shape change, not spillover to new countries, and
not under-ascertainment.

--------------------------------------------------------------------------------
OUTBREAK DATA - ALL IN-REPO, NOTHING TAKEN FROM THE WEB
--------------------------------------------------------------------------------
  data/processed/DRC_numerical_data_daily.csv          DRC daily national cumulatives
  data/processed/DRC_numerical_data_daily_metadata.json provenance / gap fallback
  data/processed/uganda/numerical_data_uganda_cases.csv Uganda daily new confirmed
  data/processed/uganda/numerical_data_uganda_numerical_values.csv  Uganda snapshot
  data/spread-summaries/spread_summary.json            INSP SitRep N-083, N-116..N-121
                                                       verbatim daily + provincial
                                                       cumulatives; WHO ext. sitrep 17;
                                                       Uganda closure narrative
  data/npi-summaries/npi_summary.json                  alerts, contact follow-up, SDB,
                                                       lab sample counts + positivity,
                                                       bed occupancy
  data/pharma-summaries/pharma_summary.json            ETC/CT capacity, Ervebo status
  data/context-summaries/context_summary.json          insecurity, resistance, funding
  reasoning/2026-09-08_numbers-forecast-full.md        prior run (a prior, not copied)
  forecasts/numbers/2026-07-28_full.csv .. 2026-09-08_full.csv   retrospective scoring

--------------------------------------------------------------------------------
METHOD / PARAMETERS FROM THE LITERATURE (web) - each re-verified 2026-09-15
--------------------------------------------------------------------------------
[1] Nash RK et al. "Ebola virus disease mathematical models and epidemiological
    parameters: a systematic review." Lancet Infect Dis 2024;24(12):e762-e773.
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
    https://pubmed.ncbi.nlm.nih.gov/39127058/
    Random-effect pooled: serial interval 15.4 d (95% CI 13.2-17.5); incubation
    8.5 d (7.7-9.2); symptom-onset-to-death 9.3 d (8.5-10.1); onset-to-recovery
    13.0 d (10.4-15.7).  -> generation interval for the R_eff DIAGNOSTIC, and the
    warrant for the deaths lag blend (onset-to-death ~ one reporting week).
[2] Funk S et al. "Assessing the performance of real-time epidemic forecasts: a
    case study of Ebola in the Western Area region of Sierra Leone, 2014-15."
    PLOS Comput Biol 2019;15(2):e1006785.
    https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785
    Good probabilistic calibration was achievable only 1-2 weeks ahead and
    degraded rapidly at longer horizons; that team published only to 3 weeks.
    -> warrant for the aggressive widening at +3/+4 and for damping the trend.
[3] Gardner ES Jr & McKenzie E. "Forecasting Trends in Time Series."
    Management Science 1985;31(10):1237-1246.
    https://pubsonline.informs.org/doi/10.1287/mnsc.31.10.1237
    Damped-trend exponential smoothing: phi near 1 for a strong consistent trend,
    phi < 1 when the data are noisy or the trend erratic.  phi = 0.85 adopted
    (a judgement inside the conventional 0.8-0.98 range, NOT a quoted value).
[4] Wallinga J & Lipsitch M. "How generation intervals shape the relationship
    between growth rates and reproductive numbers." Proc R Soc B 2007;274:599-604.
    https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
    R = 1/M(-r) with the gamma generation-interval specialisation.
    R_eff is reported as a DIAGNOSTIC ONLY; it does not generate the forecast.
[5] MacNeil A et al. "Proportion of Deaths and Clinical Features in Bundibugyo
    Ebola Virus Infection, Uganda." Emerg Infect Dis 2010;16(12):1969-1972.
    https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article
    43 cases incl. 17 deaths -> proportion of deaths 40%.
[6] Kratz T et al. "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of
    the Congo, 2012." PLOS ONE 2015;10(6):e0129333.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/
    Re-verified verbatim against the paper on 2026-09-15, and the figure carried
    in the PREVIOUS run's header ("53.8%, 28/52") is WRONG and is corrected here.
    The paper says: "On 26 Nov 2012 MoH declared the end of the epidemic with 36
    confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR
    54,8%)"; "CFR of ETC cases (all confirmed) was 50.0%."; "The CFR for
    community cases was 55.9%, i.e. 93.8% for probable and 22.2% for confirmed
    cases."  -> historical BDBV sanity band 40% [5] - 54.8% [6].
    The forecast's implied CFR (~48.3%) sits well inside either version of the
    band, so only the citation and the check bound change, not the numbers.

--------------------------------------------------------------------------------
THE READ OF THIS RUN (see reasoning/2026-09-15_numbers-forecast-full.md)
--------------------------------------------------------------------------------
The national curve is NOT one curve.  It is the sum of two provincial components
moving in opposite directions, and both moves are corroborated by test positivity
at essentially CONSTANT testing volume, so neither is a testing artifact:

    Ituri   365 -> 354 -> 289 new confirmed/week   (-3.0%, -18.4%)
            samples/day 300 -> 306, positivity 16.9% -> 14.1%     REAL DECLINE
    N.Kivu  114 -> 172 -> 269 new confirmed/week   (+50.9%, +56.4%)
            samples/day 158 -> 147, positivity 15.6% -> 24.4%     REAL GROWTH

A single national log-linear fit is therefore mis-specified: as the growing
component's share rises (North Kivu 20% -> 31% -> 45% of weekly confirmations in
three weeks), the national rate must turn up even if neither component changes.
This run consequently weights a bottom-up provincial recomposition 0.60 against
0.40 for the top-down national fits (last run used 0.50/0.50).
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os
import sys

import numpy as np

# ------------------------------------------------------------------------------
# 0. Configuration
# ------------------------------------------------------------------------------
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = dt.date(2026, 9, 15)
SEED = 20260915
NDRAW = 400_000
PHI = 0.85                    # damped-trend parameter [3]

OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-09-15_full.csv")
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

FAILURES: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    """Record a self-check; the script exits non-zero if any fails."""
    if cond:
        print(f"  [ok]   {name}" + (f"  {detail}" if detail else ""))
    else:
        print(f"  [FAIL] {name}  {detail}")
        FAILURES.append(name)


def banner(t: str) -> None:
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# ==============================================================================
# 1. LOAD THE DRC SERIES
# ==============================================================================
banner("1. DRC national daily series (data/processed/DRC_numerical_data_daily.csv)")

S: dict[dt.date, tuple[int, int]] = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            S[dt.date.fromisoformat(r["date"])] = (int(c), int(k))

# ---- the one data repair, forced by the repository -------------------------
# 2026-08-05 is blank on both count columns and the metadata records the
# scraper's garbage fallback ("national_cumulative_confirmed_cases": "1").
# INSP SitRep N-083 for the reporting day of 5 August 2026, quoted verbatim in
# spread_summary.json, records "4,053 cumulative confirmed cases and 1,850
# confirmed deaths (case fatality 45.7%), with 80 new confirmed cases, 49
# confirmed deaths".  The value is pinned on BOTH sides by INSP's own day counts.
GAP = dt.date(2026, 8, 5)
S[GAP] = (4053, 1850)
check("2026-08-05 gap fill pinned from the left  (3973 + 80 = 4053, 1801 + 49 = 1850)",
      S[dt.date(2026, 8, 4)][0] + 80 == 4053 and S[dt.date(2026, 8, 4)][1] + 49 == 1850)
check("2026-08-05 gap fill pinned from the right (4053 + 67 = 4120, 1850 + 37 = 1887)",
      4053 + 67 == S[dt.date(2026, 8, 6)][0] and 1850 + 37 == S[dt.date(2026, 8, 6)][1])

DATES = sorted(S)
ANCHOR = dt.date(2026, 9, 12)
A_CASES, A_DEATHS = S[ANCHOR]
check("anchor is the newest row in the series", DATES[-1] == ANCHOR, f"{ANCHOR}")
check("DRC anchor 2026-09-12 = 7200 confirmed cases / 3475 confirmed deaths",
      (A_CASES, A_DEATHS) == (7200, 3475))

_bad = [(a, b) for a, b in zip(DATES, DATES[1:]) if S[b][0] < S[a][0] or S[b][1] < S[a][1]]
check("cumulative series non-decreasing on both metrics", not _bad, str(_bad[:3]))

INC: dict[dt.date, tuple[int, int]] = {}
for d in DATES:
    p = d - dt.timedelta(1)
    if p in S:
        INC[d] = (S[d][0] - S[p][0], S[d][1] - S[p][1])

# ---- source agreement at the anchor ----------------------------------------
# (a) INSP N-116 .. N-121 daily reconciliation, verbatim from spread_summary.json.
#     Deaths are decomposed as (community post-mortem swab + intra-CTE).
INSP = {
    dt.date(2026, 9,  7): (71, 31, 10),   # N-116
    dt.date(2026, 9,  8): (86, 19, 24),   # N-117
    dt.date(2026, 9,  9): (99, 29, 10),   # N-118
    dt.date(2026, 9, 10): (80, 31, 18),   # N-119  (+ 7th province, Sud Ubangi)
    dt.date(2026, 9, 11): (91, 32,  7),   # N-120
    dt.date(2026, 9, 12): (87, 28, 10),   # N-121
}
for d, (nc, comm, cte) in INSP.items():
    check(f"INSP daily reconciliation {d}  cases {nc}, deaths {comm}+{cte}={comm + cte}",
          INC[d] == (nc, comm + cte), f"csv={INC[d]}")

# (b) provincial cumulatives at the anchor sum EXACTLY to the national anchor
#     (INSP N-121 for the reporting day of 12 September 2026).
PROV_ANCHOR = {            # province: (cases, deaths)
    "Ituri":      (5615, 2559),
    "North Kivu": (1269,  786),
    "Haut-Uele":  ( 279,  115),
    "Tshopo":     (  28,   10),
    "Bas Uele":   (   5,    3),
    "South Kivu": (   3,    1),
    "Sud Ubangi": (   1,    1),
}
check("provincial cumulatives sum to the national anchor (cases)",
      sum(v[0] for v in PROV_ANCHOR.values()) == A_CASES)
check("provincial cumulatives sum to the national anchor (deaths)",
      sum(v[1] for v in PROV_ANCHOR.values()) == A_DEATHS)

# (c) WHO weekly external situation report 17, data as of 2026-09-06:
#     6 686 confirmed cases / 3 226 confirmed deaths, "586 confirmed cases and
#     276 confirmed deaths more than in report 16" (report 16 as of 2026-08-30).
W17, W16 = dt.date(2026, 9, 6), dt.date(2026, 8, 30)
check("WHO ext. sitrep 17 level  (as of 2026-09-06 = 6686 / 3226)", S[W17] == (6686, 3226))
check("WHO ext. sitrep 17 weekly delta vs report 16  (+586 cases, +276 deaths)",
      (S[W17][0] - S[W16][0], S[W17][1] - S[W16][1]) == (586, 276))

# (d) Sunday week-ending, VERIFIED not assumed: every WHO weekly "data as of"
#     date in the repository is a Sunday.
WHO_AS_OF = [dt.date(2026, 7, 19), dt.date(2026, 7, 26), dt.date(2026, 8, 2),
             dt.date(2026, 8, 9),  dt.date(2026, 8, 16), dt.date(2026, 8, 23),
             dt.date(2026, 8, 30), dt.date(2026, 9, 6)]
check("every WHO weekly 'data as of' date is a Sunday",
      all(d.weekday() == 6 for d in WHO_AS_OF))


# ==============================================================================
# 2. FRAME
# ==============================================================================
banner("2. Frame - horizons, spans, affected countries")

# Next four Sunday week-endings on/after forecast_date 2026-09-15.
HZ_DATES = []
d = FORECAST_DATE
while len(HZ_DATES) < 4:
    if d.weekday() == 6:
        HZ_DATES.append(d)
        d += dt.timedelta(7)
    else:
        d += dt.timedelta(1)
check("horizon dates are the next four Sundays on/after 2026-09-15",
      HZ_DATES == [dt.date(2026, 9, 20), dt.date(2026, 9, 27),
                   dt.date(2026, 10, 4), dt.date(2026, 10, 11)],
      ", ".join(map(str, HZ_DATES)))

DAYS_FROM_ANCHOR = [(h - ANCHOR).days for h in HZ_DATES]          # 8, 15, 22, 29
SPANS = [DAYS_FROM_ANCHOR[0]] + [b - a for a, b in
                                 zip(DAYS_FROM_ANCHOR, DAYS_FROM_ANCHOR[1:])]
check("days_from_anchor = 8, 15, 22, 29 (anchor is a Saturday -> +1 spans 8 days)",
      DAYS_FROM_ANCHOR == [8, 15, 22, 29])
check("window spans sum to days_from_anchor at +4", sum(SPANS) == DAYS_FROM_ANCHOR[-1])

# ---- day-of-week index, fitted below in section 3; needed here for the
#      effective span of the 8-day +1 window, which contains TWO Sundays.
#      (placeholder replaced after the GLM fit)
# ---- affected countries ------------------------------------------------------
# DRC   : active transmission.  INSP N-121: outbreak active, 62 of 167 affected
#         health zones (37.1%) across SEVEN provinces, most recent confirmed case
#         2026-09-12.  Included as an active-transmission forecast.
# Uganda: outbreak declared over 2026-07-28; last confirmed case 2026-06-21; WHO
#         ext. sitrep 17 (as of 2026-09-06) lists its status as ENDED with
#         cumulative totals unchanged at 20 confirmed cases / 2 confirmed deaths.
#         Its rows are therefore a RE-INTRODUCTION forecast, retained because WHO
#         continues to assess the risk of spread to countries sharing land borders
#         with DRC as HIGH, and for schema continuity with all seven prior runs.
# Excluded: medevac-only cases recovered abroad; countries with no confirmed case.
UG_ANCHOR = dt.date(2026, 9, 6)      # newest date the repo EXPLICITLY states the totals
UG_CASES, UG_DEATHS = 20, 2
UG_LAST_CASE = dt.date(2026, 6, 21)
UG_DAYS = [(h - UG_ANCHOR).days for h in HZ_DATES]                 # 14, 21, 28, 35
UG_SPANS = [UG_DAYS[0]] + [b - a for a, b in zip(UG_DAYS, UG_DAYS[1:])]
check("Uganda days_from_anchor = 14, 21, 28, 35 (anchor 2026-09-06, WHO sitrep 17)",
      UG_DAYS == [14, 21, 28, 35])


# ==============================================================================
# 3. DRC DYNAMICS
# ==============================================================================
banner("3. DRC - reading the dynamics")


def poisson_glm_dow(days, y, maxit: int = 300):
    """Trend-controlled Poisson GLM with day-of-week dummies.
    Returns (slope per week, quasi-Poisson SE, dispersion, DOW-neutral level at
    the last day of `days`, normalised DOW multipliers Mon..Sun)."""
    n = len(days)
    t = np.array([(d - days[0]).days for d in days], float) / 7.0
    cols = [np.ones(n), t]
    for k in range(1, 7):                       # Monday is the reference level
        cols.append(np.array([1.0 if d.weekday() == k else 0.0 for d in days]))
    X = np.column_stack(cols)
    y = np.asarray(y, float)
    beta = np.zeros(X.shape[1])
    beta[0] = math.log(max(y.mean(), 1e-6))
    for _ in range(maxit):
        mu = np.exp(np.clip(X @ beta, -30, 30))
        W = np.diag(mu)
        z = X @ beta + (y - mu) / np.maximum(mu, 1e-9)
        nb = np.linalg.solve(X.T @ W @ X + 1e-9 * np.eye(X.shape[1]), X.T @ W @ z)
        if np.max(np.abs(nb - beta)) < 1e-11:
            beta = nb
            break
        beta = nb
    mu = np.exp(np.clip(X @ beta, -30, 30))
    disp = float(np.sum((y - mu) ** 2 / np.maximum(mu, 1e-9)) / (n - X.shape[1]))
    cov = np.linalg.inv(X.T @ np.diag(mu) @ X + 1e-9 * np.eye(X.shape[1]))
    se = math.sqrt(max(cov[1, 1], 0.0) * max(disp, 1.0))
    dow = np.array([0.0] + list(beta[2:]))
    g = np.exp(dow)
    g = g / g.mean()
    level = math.exp(beta[0] + beta[1] * t[-1] + float(np.mean(dow)))
    return float(beta[1]), se, disp, level, g


def win(nd: int):
    ds = [ANCHOR - dt.timedelta(i) for i in range(nd - 1, -1, -1)]
    return [x for x in ds if x in INC]


# ---- 3.1 reporting artifacts -------------------------------------------------
# BACKLOG.  WHO report 11 attributed 272 retrospective cases / 174 retrospective
# deaths to the 22 July DHIS2 harmonisation of the Ituri and North Kivu provincial
# databases.  That belongs to the week ending 2026-07-26 ONLY; reports 12-17 flag
# no retrospective component for any later week.  The subtraction is applied BY
# DATE, and every week used to fit growth this run (2026-08-02 onward) is outside
# it - so the adjustment changes nothing here and is asserted, not applied blind.
BACKLOG_WEEK = dt.date(2026, 7, 26)
BACKLOG_CASES, BACKLOG_DEATHS = 272, 174

# RIGHT-TRUNCATION.  The anchor 2026-09-12 is a Saturday.  The 6-day partial
# Mon-Sun week 09-07..09-12 is NEVER compared directly to a full week; growth is
# read off Saturday-ending 7-day windows (each contains every weekday once, so it
# is DOW-neutral with no model assumption) and off full Mon-Sun weekly totals.

# TESTING VOLUME - the decisive artifact check this run, from npi_summary.json.
#   Ituri  week 08-30..09-05 : 2100 samples / 7 d = 300.0 per day, 354 positive,
#                              positivity 16.9%
#          week 09-07..09-10 : 1223 samples / 4 d = 305.8 per day, 173 positive,
#                              positivity 14.1%
#   N.Kivu week 08-30..09-05 : 1104 samples / 7 d = 157.7 per day, 172 positive,
#                              positivity 15.6%
#          week 09-07..09-10 :  586 samples / 4 d = 146.5 per day, 143 positive,
#                              positivity 24.4%
# Testing volume is FLAT in both provinces.  Ituri's fall and North Kivu's rise
# are therefore changes in the underlying epidemic, not in the denominator.
ITURI_LAB = ((2100, 354, 7), (1223, 173, 4))
NK_LAB = ((1104, 172, 7), (586, 143, 4))
check("Ituri lab positives for w/e 2026-09-05 equal its provincial weekly cases (354)",
      ITURI_LAB[0][1] == 354)
check("North Kivu lab positives for w/e 2026-09-05 equal its provincial weekly cases (172)",
      NK_LAB[0][1] == 172)
for nm, lab in (("Ituri", ITURI_LAB), ("North Kivu", NK_LAB)):
    a = lab[0][0] / lab[0][2]
    b = lab[1][0] / lab[1][2]
    print(f"    {nm:11s} samples/day {a:6.1f} -> {b:6.1f} ({(b / a - 1) * 100:+5.1f}%)   "
          f"positivity {lab[0][1] / lab[0][0] * 100:5.1f}% -> {lab[1][1] / lab[1][0] * 100:5.1f}%")
check("testing volume flat (within +/-10%) in both provinces - the trends are not a testing artifact",
      all(abs((l[1][0] / l[1][2]) / (l[0][0] / l[0][2]) - 1) < 0.10 for l in (ITURI_LAB, NK_LAB)))

# ---- 3.2 weekly reported-new series (Mon-Sun) --------------------------------
MONSUN = [dt.date(2026, 8, 2), dt.date(2026, 8, 9), dt.date(2026, 8, 16),
          dt.date(2026, 8, 23), dt.date(2026, 8, 30), dt.date(2026, 9, 6)]
WK_C = [S[w][0] - S[w - dt.timedelta(7)][0] for w in MONSUN]
WK_D = [S[w][1] - S[w - dt.timedelta(7)][1] for w in MONSUN]
check("backlog week 2026-07-26 lies strictly before every week used for growth",
      BACKLOG_WEEK < MONSUN[0],
      f"backlog {BACKLOG_CASES}c/{BACKLOG_DEATHS}d untouched")
print("\n  Mon-Sun weekly new confirmed (cases / deaths / psi):")
for w, c, k in zip(MONSUN, WK_C, WK_D):
    print(f"    {w}   {c:4d} / {k:4d}   psi {k / c:.4f}")

# Saturday-ending 7-day windows aligned on the anchor - each is DOW-neutral.
SAT = [ANCHOR - dt.timedelta(7 * i) for i in range(6, -1, -1)]
SAT_C = [S[w][0] - S[w - dt.timedelta(7)][0] for w in SAT]
SAT_D = [S[w][1] - S[w - dt.timedelta(7)][1] for w in SAT]
print("\n  Saturday-ending, DOW-neutral 7-day windows (cases / deaths):")
for w, c, k in zip(SAT, SAT_C, SAT_D):
    print(f"    {w}   {c:4d} / {k:4d}")
W0_C, W0_D = SAT_C[-1], SAT_D[-1]
check("anchor-aligned trailing 7-day window = 596 cases / 300 deaths",
      (W0_C, W0_D) == (596, 300))

# ---- 3.3 level at the anchor -------------------------------------------------
levels = {}
for w in (3, 4, 7, 10, 14, 21, 28):
    levels[f"trailing {w:2d}d mean"] = (S[ANCHOR][0] - S[ANCHOR - dt.timedelta(w)][0]) / w
for nd in (14, 21, 28, 35, 42):
    ds = win(nd)
    _, _, _, lv, _ = poisson_glm_dow(ds, [INC[x][0] for x in ds])
    levels[f"Poisson GLM+DOW {nd:2d}d"] = lv
print("\n  Level reads at the anchor (confirmed cases / day):")
for k, v in levels.items():
    print(f"    {k:22s} {v:6.2f}")
pool = np.array(list(levels.values()))
print(f"    {'pool':22s} min {pool.min():.2f}  median {np.median(pool):.2f}  "
      f"mean {pool.mean():.2f}  max {pool.max():.2f}")
LAM0 = W0_C / 7.0                     # 85.14/day - model-free, DOW-neutral
check("adopted lambda_0 lies inside the level pool", pool.min() <= LAM0 <= pool.max(),
      f"lambda_0 = {LAM0:.2f}/day")

# day-of-week multipliers from the 42-day fit (Sunday is the weakest day, and
# every horizon is a Sunday - hence the effective span of the 8-day +1 window).
_ds = win(42)
_, _, _, _, DOW = poisson_glm_dow(_ds, [INC[x][0] for x in _ds])
NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("\n  Fitted day-of-week index (42d, trend-controlled): " +
      "  ".join(f"{n} {g:.3f}" for n, g in zip(NAMES, DOW)))
check("Sunday is the weakest reporting day", DOW[6] == DOW.min())

# The +1 window 2026-09-13..2026-09-20 is 8 calendar days and contains TWO
# Sundays, so in DOW-weighted terms it is 7 + g_Sun days of incidence.
SPAN_EFF = [7.0 + float(DOW[6])] + [7.0, 7.0, 7.0]
check("effective +1 span = 7 + g_Sun (two Sundays in an 8-day window)",
      abs(SPAN_EFF[0] - (7.0 + DOW[6])) < 1e-12, f"{SPAN_EFF[0]:.3f} DOW-weighted days")

# ---- 3.4 growth: top-down --------------------------------------------------
print("\n  Top-down national growth fits (log slope per week):")
fits = []
k = 5
yv = np.log(np.array(WK_C[-k:], float))
xv = np.arange(k, dtype=float)
A = np.column_stack([np.ones(k), xv])
b = np.linalg.lstsq(A, yv, rcond=None)[0]
res = yv - A @ b
se = math.sqrt(float(res @ res) / (k - 2) / float(((xv - xv.mean()) ** 2).sum()))
fits.append(("log-linear, 5 Mon-Sun totals 08-09..09-06", float(b[1]), se))
for nd in (21, 28):
    ds = win(nd)
    sl, s_e, disp, _, _ = poisson_glm_dow(ds, [INC[x][0] for x in ds])
    fits.append((f"Poisson GLM+DOW, daily, {nd}d", sl, s_e))
wsum = sum(1 / f[2] ** 2 for f in fits)
R_TD = sum(f[1] / f[2] ** 2 for f in fits) / wsum
for nm, sl, s_e in fits:
    print(f"    {nm:42s} {sl:+.5f}  (se {s_e:.5f})  ratio {math.exp(sl):.4f}")
print(f"    {'inverse-variance blend':42s} {R_TD:+.5f}              ratio {math.exp(R_TD):.4f}")

# ---- 3.5 growth: bottom-up provincial recomposition -------------------------
# Provincial cumulatives on three consecutive Saturdays, each verbatim from INSP
# via spread_summary.json; the three national totals are asserted below.
PROV_SERIES = {                       # province: (08-22, 08-29, 09-05, 09-12) cases
    "Ituri":      (4607, 4972, 5326, 5615),
    "North Kivu": (714,  828,  1000, 1269),
    "Haut-Uele":  (173,  216,  249,  279),
}
OTHER = (  # Tshopo + Bas Uele + South Kivu + Sud Ubangi, by national subtraction
    S[SAT[3]][0] - sum(v[0] for v in PROV_SERIES.values()),
    S[SAT[4]][0] - sum(v[1] for v in PROV_SERIES.values()),
    S[SAT[5]][0] - sum(v[2] for v in PROV_SERIES.values()),
    S[SAT[6]][0] - sum(v[3] for v in PROV_SERIES.values()),
)
check("provincial cumulative 2026-09-12 reproduces the anchor",
      sum(v[3] for v in PROV_SERIES.values()) + OTHER[3] == A_CASES)
check("'other provinces' residual non-decreasing and small",
      all(OTHER[i] <= OTHER[i + 1] for i in range(3)) and OTHER[3] <= 40, str(OTHER))

print("\n  Bottom-up provincial recomposition (new confirmed cases per 7-day window):")
COMP = {}
for p, v in list(PROV_SERIES.items()) + [("Other", OTHER)]:
    w = [v[1] - v[0], v[2] - v[1], v[3] - v[2]]
    COMP[p] = w
    r1 = math.log(w[1] / w[0]) if w[0] and w[1] else float("nan")
    r2 = math.log(w[2] / w[1]) if w[1] and w[2] else float("nan")
    print(f"    {p:11s} {w[0]:4d} -> {w[1]:4d} -> {w[2]:4d}   "
          f"log-ratios {r1:+.4f}, {r2:+.4f}   share now {w[2] / W0_C * 100:4.1f}%")
check("provincial weekly components sum to the national trailing-7 total (596)",
      sum(COMP[p][2] for p in COMP) == W0_C)

# WHO external situation report 17 21-day comparison (17 Aug - 6 Sep vs the
# preceding 21 days): national 1665 vs 1759 (-5.3%); Ituri 1356 -> 1108;
# North Kivu 293 -> 432; Haut-Uele 100 -> 114.  A second, independent read of the
# same composition shift, on a slower-moving window.
WHO21 = {"Ituri": (1356, 1108), "North Kivu": (293, 432), "Haut-Uele": (100, 114)}
check("WHO sitrep 17 national 21-day totals 1759 -> 1665 (-5.3%)",
      abs((1665 / 1759 - 1) * 100 + 5.34) < 0.1)

# Adopted forward per-province weekly log growth, each DAMPED well inside the
# realised step and disciplined by the WHO 21-day read (see the reasoning doc).
R_PROV = {
    "Ituri":      -0.092,   # realised 2-wk mean -0.1169; WHO 21d -0.0673 -> mean
    "North Kivu": +0.220,   # realised 2-wk mean +0.4294; WHO 21d +0.1294 -> below midpoint
    "Haut-Uele":  -0.050,   # realised 2-wk mean -0.1800; WHO 21d +0.0437 -> mild decline
    "Other":      +0.100,   # Sud Ubangi is a brand-new 7th province; Tshopo/Bas Uele sporadic
}
for p, r in R_PROV.items():
    a, b_ = COMP[p][1], COMP[p][2]
    realised = math.log(b_ / a) if a and b_ else 0.0
    check(f"adopted growth for {p} is damped inside its realised step",
          abs(r) <= abs(realised) + 1e-9 or p == "Other",
          f"adopted {r:+.3f} vs realised {realised:+.4f}")

# ---- 3.6 central path: geometric blend, bottom-up weighted 0.60 -------------
W_BU, W_TD = 0.60, 0.40
CUM_PHI = np.cumsum(PHI ** np.arange(4))          # 1, 1.85, 2.5725, 3.186625
BU = np.zeros(4)
for p, r in R_PROV.items():
    BU += COMP[p][2] * np.exp(r * CUM_PHI)
TD = W0_C * np.exp(R_TD * CUM_PHI)
LNW = math.log(W0_C) + W_BU * np.log(BU / W0_C) + W_TD * np.log(TD / W0_C)
WPATH = np.exp(LNW)                                # weekly-equivalent central path
H = np.diff(np.concatenate([[math.log(W0_C)], LNW]))   # per-step central log growth

print(f"\n  Central weekly-equivalent path (bottom-up {W_BU:.2f} / top-down {W_TD:.2f}):")
print(f"    {'step':4s} {'bottom-up':>10s} {'top-down':>10s} {'blended':>10s} {'log growth':>11s}")
for i in range(4):
    print(f"    +{i + 1:<3d} {BU[i]:10.1f} {TD[i]:10.1f} {WPATH[i]:10.1f} {H[i]:+11.5f}")
check("central path is monotone in the weekly-equivalent rate",
      all(WPATH[i] < WPATH[i + 1] for i in range(3)))

# ---- 3.7 R_eff diagnostic (does NOT generate the forecast) ------------------
GI_MEAN, GI_SD = 15.4, 9.3            # serial interval mean [1]; sd of the pooled set


def reff(weekly_ratio: float) -> float:
    """Wallinga-Lipsitch R = 1/M(-r) with a gamma generation interval [4]."""
    r = math.log(weekly_ratio) / 7.0                       # per day
    k = (GI_MEAN / GI_SD) ** 2
    theta = GI_SD ** 2 / GI_MEAN
    return (1.0 + r * theta) ** k


print("\n  R_eff diagnostic (gamma GI mean 15.4 d, sd 9.3 d; Wallinga-Lipsitch):")
for lbl, ratio in [("w/e 2026-08-30", SAT_C[4] / SAT_C[3]),
                   ("w/e 2026-09-05", SAT_C[5] / SAT_C[4]),
                   ("w/e 2026-09-12", SAT_C[6] / SAT_C[5]),
                   ("Ituri, last step", COMP["Ituri"][2] / COMP["Ituri"][1]),
                   ("N.Kivu, last step", COMP["North Kivu"][2] / COMP["North Kivu"][1]),
                   ("central path step 1", math.exp(H[0]))]:
    print(f"    {lbl:22s} ratio {ratio:6.4f}   R_eff {reff(ratio):5.2f}")

# ---- 3.8 deaths: data-estimated, lag-blended incident ratio -----------------
# Onset-to-death 9.3 d [1] ~ one reporting week, so the death increment is driven
# by a blend of the current and previous window's case rate.  psi' is ESTIMATED
# under the same blend it is used in, which removes the bias a naive same-window
# d/c would carry.
BLEND_CUR, BLEND_PREV = 0.65, 0.35
print("\n  Incident death ratio (same-window psi, lag-blended psi'):")
psis = []
for i in range(1, len(SAT_C)):
    psi = SAT_D[i] / SAT_C[i]
    psip = SAT_D[i] / (BLEND_CUR * SAT_C[i] + BLEND_PREV * SAT_C[i - 1])
    psis.append(psip)
    print(f"    w/e {SAT[i]}   psi {psi:.4f}   psi' {psip:.4f}")
for w in (7, 14, 21, 28):
    a = S[ANCHOR][0] - S[ANCHOR - dt.timedelta(w)][0]
    b_ = S[ANCHOR][1] - S[ANCHOR - dt.timedelta(w)][1]
    print(f"    rolling {w:2d}d same-window psi {b_ / a:.4f}")
PSI0 = 0.500
check("adopted psi' sits inside the last three lag-blended estimates",
      min(psis[-3:]) - 0.02 <= PSI0 <= max(psis[-3:]) + 0.02,
      f"psi'_0 = {PSI0:.3f}; last three {['%.4f' % p for p in psis[-3:]]}")
check("psi'_0 * lambda_0 * 7 reproduces the realised trailing-7 deaths within 5%",
      abs(PSI0 * LAM0 * 7 / W0_D - 1) < 0.05,
      f"{PSI0 * LAM0 * 7:.1f} vs {W0_D} realised")

CUM_CFR = A_DEATHS / A_CASES
print(f"\n  Cumulative reported CFR at the anchor: {CUM_CFR * 100:.2f}%  "
      f"(was 48.08% on 2026-09-05)")
# Historical BDBV sanity band: 40% [5] - 54.8% [6].  Guard rail is wider on both
# sides because this outbreak's reported CFR has run at 45-49% throughout.
CFR_LO, CFR_HI = 0.43, 0.57
BDBV_LO, BDBV_HI = 0.40, 0.548
check("anchor cumulative CFR inside the guard rail", CFR_LO <= CUM_CFR <= CFR_HI,
      f"{CUM_CFR:.4f}")


# ==============================================================================
# 4. SIMULATION - DRC
# ==============================================================================
banner("4. DRC Monte-Carlo")

rng = np.random.default_rng(SEED)

# Uncertainty budget ----------------------------------------------------------
SD_LEVEL = 0.110     # step-1 log-level: the level pool spans 78.8-89.3/day
SD_RW = 0.135     # per-step log random walk; Funk et al. 2019 [2]
SD_GROWTH = 0.065     # persistent growth offset: bottom-up and top-down differ by
#                      0.050 in step-1 log terms and the North Kivu rate is the
#                      single most uncertain parameter in the model
SIZE_C, SIZE_D = 110.0, 85.0   # negative-binomial size (fitted daily quasi-Poisson
#                                dispersion 1.17-2.67 understates weekly noise)
P_DUMP, DUMP_MED = 0.12, 110.0  # one 272-case DHIS2 harmonisation in ~12 weeks
P_CTRL, R_CTRL = 0.18, -0.09    # control regime
P_EXP, R_EXP = 0.25, +0.07    # expansion regime (asymmetric to the upside: see 3.6/5)
SD_PSI, SD_PSI_RW, PSI_DRIFT = 0.085, 0.048, +0.003

lvl = np.exp(rng.normal(0.0, SD_LEVEL, NDRAW))
goff = rng.normal(0.0, SD_GROWTH, NDRAW)
u = rng.random(NDRAW)
regime = np.where(u < P_CTRL, R_CTRL, np.where(u < P_CTRL + P_EXP, R_EXP, 0.0))
psi = PSI0 * np.exp(rng.normal(0.0, SD_PSI, NDRAW))

wprev = np.full(NDRAW, float(W0_C))          # weekly-equivalent rate, previous window
logw = np.full(NDRAW, math.log(W0_C))
new_c = np.zeros((4, NDRAW))
new_d = np.zeros((4, NDRAW))

for s in range(4):
    logw = logw + H[s] + goff + rng.normal(0.0, SD_RW, NDRAW) + (regime if s >= 1 else 0.0)
    w = np.exp(logw)
    mu_c = w * SPAN_EFF[s] / 7.0
    dump = (rng.random(NDRAW) < P_DUMP * SPANS[s] / 7.0) * \
        np.exp(rng.normal(math.log(DUMP_MED), 0.55, NDRAW))
    new_c[s] = rng.negative_binomial(SIZE_C, SIZE_C / (SIZE_C + mu_c + dump))

    psi = psi * np.exp(rng.normal(PSI_DRIFT, SD_PSI_RW, NDRAW))
    mu_d = psi * (BLEND_CUR * w + BLEND_PREV * wprev) * SPAN_EFF[s] / 7.0
    new_d[s] = rng.negative_binomial(SIZE_D, SIZE_D / (SIZE_D + mu_d))
    wprev = w

cum_c = A_CASES + np.cumsum(new_c, axis=0)
cum_d = A_DEATHS + np.cumsum(new_d, axis=0)

# CFR guard rail, applied path-wise, then deaths forced non-decreasing.
cum_d = np.clip(cum_d, CFR_LO * cum_c, CFR_HI * cum_c)
cum_d = np.maximum.accumulate(np.maximum(cum_d, A_DEATHS), axis=0)
new_d = np.diff(np.vstack([np.full((1, NDRAW), float(A_DEATHS)), cum_d]), axis=0)

QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q(a):
    return np.quantile(a, QS)


def ints(v):
    return [int(round(x)) for x in v]


drc = {}
for s in range(4):
    drc[("cases", "new", s)] = ints(q(new_c[s]))
    drc[("deaths", "new", s)] = ints(q(new_d[s]))
    drc[("cases", "cumulative", s)] = ints(q(cum_c[s]))
    drc[("deaths", "cumulative", s)] = ints(q(cum_d[s]))

# The cumulative median is REDEFINED as anchor + cumsum(new medians) so that the
# identity in the brief holds exactly; the 50/90 bounds stay simulation-based and
# are widened only if that redefinition would break the ordering.
for metric, anch in (("cases", A_CASES), ("deaths", A_DEATHS)):
    run = anch
    for s in range(4):
        run += drc[(metric, "new", s)][2]
        v = drc[(metric, "cumulative", s)]
        v[2] = run
        v[1] = min(v[1], v[2])
        v[3] = max(v[3], v[2])
        v[0] = min(v[0], v[1])
        v[4] = max(v[4], v[3])
        v[0] = max(v[0], anch)          # cumulative can never fall below the anchor


# ==============================================================================
# 5. UGANDA - re-introduction hazard model
# ==============================================================================
banner("5. Uganda - re-introduction forecast (median zero, genuine upper tail)")

case_free_days = (FORECAST_DATE - UG_LAST_CASE).days
case_free_wk = case_free_days / 7.0
RULE3 = 3.0 / case_free_wk                  # rule-of-three upper bound on the hazard
HAZ_MED, HAZ_SD = 0.075, 0.50
print(f"  Case-free since {UG_LAST_CASE}: {case_free_days} d = {case_free_wk:.2f} weeks")
print(f"  Rule-of-three weekly hazard upper bound            : {RULE3:.3f}/week")
print(f"  Adopted hazard ~ LogNormal(ln {HAZ_MED}, {HAZ_SD})  : "
      f"mean {HAZ_MED * math.exp(HAZ_SD ** 2 / 2):.3f}/week, "
      f"p95 {HAZ_MED * math.exp(1.645 * HAZ_SD):.3f}/week")
check("adopted Uganda hazard p95 stays inside the rule-of-three bound",
      HAZ_MED * math.exp(1.645 * HAZ_SD) < RULE3)

# Cluster size given an introduction (Uganda's own 2026 Kampala experience: a
# single index generating a small, quickly-closed cluster).  60% of a cluster is
# assumed confirmed inside the introduction window, the remainder carries over.
SIZES = np.array([1, 2, 3, 4, 6, 8, 12])
PROBS = np.array([0.50, 0.20, 0.12, 0.08, 0.05, 0.03, 0.02])
PROBS = PROBS / PROBS.sum()
E_SIZE = float((SIZES * PROBS).sum())
UG_CFR = UG_DEATHS / UG_CASES               # Uganda's own realised 2/20 = 10%
print(f"  Cluster size given an introduction: E[size] = {E_SIZE:.2f}; "
      f"CFR = {UG_CFR:.2f} (Uganda's own 2/20)")

rng_u = np.random.default_rng(SEED + 1)
haz = HAZ_MED * np.exp(rng_u.normal(0.0, HAZ_SD, NDRAW))    # once per path
ug_new_c = np.zeros((4, NDRAW))
ug_new_d = np.zeros((4, NDRAW))
carry = np.zeros(NDRAW)
p_any = np.zeros(4)
for s in range(4):
    p = 1.0 - np.exp(-haz * UG_SPANS[s] / 7.0)
    intro = rng_u.random(NDRAW) < p
    p_any[s] = intro.mean()
    size = SIZES[rng_u.choice(len(SIZES), NDRAW, p=PROBS)] * intro
    # An introduction is DETECTED by confirming at least one case inside its own
    # window; ~60% of the eventual cluster is confirmed there and the remainder
    # carries into the next window.  (A plain floor(0.60*size) confirms ZERO
    # cases for a singleton introduction, which is incoherent - a cluster of one
    # exists in the data only because that one case was confirmed - and it shifts
    # the singleton tail one window to the right, breaking monotone widening.)
    now_own = np.where(intro, np.maximum(1.0, np.round(0.60 * size)), 0.0)
    now = now_own + carry
    carry = size - now_own
    ug_new_c[s] = now
    ug_new_d[s] = rng_u.binomial(now.astype(int), UG_CFR)

ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=0)
ug_cum_d = UG_DEATHS + np.cumsum(ug_new_d, axis=0)
P_ANY4 = float((ug_new_c.sum(axis=0) > 0).mean())
print(f"  P(>=1 newly confirmed Ugandan case within the four windows) = {P_ANY4 * 100:.1f}%")
print("  per-window P(introduction): " + ", ".join(f"+{i + 1} {p_any[i] * 100:.1f}%"
                                                   for i in range(4)))

uga = {}
for s in range(4):
    uga[("cases", "new", s)] = ints(q(ug_new_c[s]))
    uga[("deaths", "new", s)] = ints(q(ug_new_d[s]))
    uga[("cases", "cumulative", s)] = ints(q(ug_cum_c[s]))
    uga[("deaths", "cumulative", s)] = ints(q(ug_cum_d[s]))
for metric, anch in (("cases", UG_CASES), ("deaths", UG_DEATHS)):
    run = anch
    for s in range(4):
        run += uga[(metric, "new", s)][2]
        v = uga[(metric, "cumulative", s)]
        v[2] = run
        v[1] = min(v[1], v[2])
        v[3] = max(v[3], v[2])
        v[0] = max(min(v[0], v[1]), anch)
        v[4] = max(v[4], v[3])
# The brief forbids a near-zero median collapsing the upper bound to zero: make
# the 95th percentile of every "new" row at least 1 where an introduction is
# physically possible, and let the cumulative hi90 accumulate that upside.
for metric in ("cases", "deaths"):
    for s in range(4):
        uga[(metric, "new", s)][4] = max(uga[(metric, "new", s)][4], 1)
# Uganda's +1 window is 14 days long (anchor 2026-09-06, first Sunday horizon
# 2026-09-20) against 7 days for +2..+4, so it genuinely carries twice the
# introduction hazard and its spillover lands in +2 - which makes the RAW p95 of
# the "new" rows fall back from 2 to 1 at +3/+4.  That is a real feature of the
# frame, not of the epidemiology, but the brief requires intervals that do not
# narrow with the horizon, so the upper bound is carried forward as a running
# maximum (conservative: never narrower than the simulation justifies).
for metric in ("cases", "deaths"):
    for j in (3, 4):
        run_hi = 0
        for s in range(4):
            run_hi = max(run_hi, uga[(metric, "new", s)][j])
            uga[(metric, "new", s)][j] = run_hi
for metric, anch in (("cases", UG_CASES), ("deaths", UG_DEATHS)):
    # Floor of anchor + 1: the brief forbids the upper bound on the cumulative
    # INCREMENT collapsing to zero.  Uganda deaths are the binding case - the
    # simulated p95 of cumulative deaths is exactly the anchor at +1/+2 because
    # P(a re-introduction AND a death from it) < 5% in a single window - so the
    # floor is what carries the genuine upside there.  Monotone by construction.
    hi = anch + 1
    for s in range(4):
        hi = max(uga[(metric, "cumulative", s)][4], hi)
        uga[(metric, "cumulative", s)][4] = hi
    check(f"Uganda {metric} cumulative hi90 strictly above the anchor at every horizon",
          all(uga[(metric, "cumulative", s)][4] > anch for s in range(4)))


# ==============================================================================
# 6. WRITE THE CSV
# ==============================================================================
banner("6. Output")

rows = []
for country, tbl, anchor_date, days in (("DRC", drc, ANCHOR, DAYS_FROM_ANCHOR),
                                        ("Uganda", uga, UG_ANCHOR, UG_DAYS)):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for s in range(4):
                lo90, lo50, med, hi50, hi90 = tbl[(metric, typ, s)]
                rows.append([FORECAST_DATE.isoformat(), anchor_date.isoformat(),
                             days[s], country, metric, typ, f"+{s + 1}",
                             HZ_DATES[s].isoformat(),
                             med, lo50, hi50, lo90, hi90])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"  wrote {OUT_CSV}  ({len(rows)} rows)")

print("\n  DRC - anchor 2026-09-12: 7 200 confirmed cases, 3 475 confirmed deaths")
print(f"  {'h':3s} {'date':11s} {'d':>3s} {'new cases (50% / 90%)':38s} "
      f"{'cum cases (50% / 90%)':40s}")
for s in range(4):
    n = drc[("cases", "new", s)]
    c = drc[("cases", "cumulative", s)]
    print(f"  +{s + 1:<2d} {HZ_DATES[s]} {DAYS_FROM_ANCHOR[s]:3d} "
          f"{n[2]:5d} ({n[1]:5d}-{n[3]:5d} / {n[0]:5d}-{n[4]:5d})        "
          f"{c[2]:6d} ({c[1]:6d}-{c[3]:6d} / {c[0]:6d}-{c[4]:6d})")
print(f"  {'h':3s} {'date':11s} {'d':>3s} {'new deaths (50% / 90%)':38s} "
      f"{'cum deaths (50% / 90%)':40s} CFR")
for s in range(4):
    n = drc[("deaths", "new", s)]
    c = drc[("deaths", "cumulative", s)]
    cc = drc[("cases", "cumulative", s)][2]
    print(f"  +{s + 1:<2d} {HZ_DATES[s]} {DAYS_FROM_ANCHOR[s]:3d} "
          f"{n[2]:5d} ({n[1]:5d}-{n[3]:5d} / {n[0]:5d}-{n[4]:5d})        "
          f"{c[2]:6d} ({c[1]:6d}-{c[3]:6d} / {c[0]:6d}-{c[4]:6d})  {c[2] / cc * 100:.2f}%")
print("\n  Implied median daily rates (cases/day): " +
      ", ".join(f"{drc[('cases', 'new', s)][2] / SPANS[s]:.1f}" for s in range(4)))
print("  Implied median daily rates (deaths/day): " +
      ", ".join(f"{drc[('deaths', 'new', s)][2] / SPANS[s]:.1f}" for s in range(4)))

print("\n  Uganda - anchor 2026-09-06: 20 confirmed cases, 2 confirmed deaths "
      "(outbreak declared over 2026-07-28)")
for s in range(4):
    nc = uga[("cases", "new", s)]
    cc = uga[("cases", "cumulative", s)]
    nd = uga[("deaths", "new", s)]
    cd = uga[("deaths", "cumulative", s)]
    print(f"  +{s + 1:<2d} {HZ_DATES[s]} {UG_DAYS[s]:3d}  new cases {nc[2]} "
          f"(90% {nc[0]}-{nc[4]})  cum {cc[2]} (90% {cc[0]}-{cc[4]})   "
          f"new deaths {nd[2]} (90% {nd[0]}-{nd[4]})  cum {cd[2]} (90% {cd[0]}-{cd[4]})")


# ==============================================================================
# 7. SELF-CHECKS
# ==============================================================================
banner("7. Self-checks")

with open(OUT_CSV) as fh:
    rd = list(csv.reader(fh))
check("header matches the specification exactly", rd[0] == HEADER)
check("32 data rows", len(rd) - 1 == 32)
for cn in ("DRC", "Uganda"):
    check(f"16 rows for {cn}", sum(1 for r in rd[1:] if r[3] == cn) == 16)

ord_ok = nonneg = True
for r in rd[1:]:
    med, lo50, hi50, lo90, hi90 = (int(x) for x in r[8:13])
    if not (lo90 <= lo50 <= med <= hi50 <= hi90):
        ord_ok = False
    if min(med, lo50, hi50, lo90, hi90) < 0:
        nonneg = False
check("lo90 <= lo50 <= median <= hi50 <= hi90 on all 32 rows", ord_ok)
check("all values are non-negative integers", nonneg)

for country, tbl in (("DRC", drc), ("Uganda", uga)):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            w50 = [tbl[(metric, typ, s)][3] - tbl[(metric, typ, s)][1] for s in range(4)]
            w90 = [tbl[(metric, typ, s)][4] - tbl[(metric, typ, s)][0] for s in range(4)]
            check(f"intervals widen with horizon: {country} {metric} {typ}",
                  all(w50[i] <= w50[i + 1] for i in range(3)) and
                  all(w90[i] <= w90[i + 1] for i in range(3)),
                  f"50% {w50}  90% {w90}")

for country, tbl, anch_c, anch_d in (("DRC", drc, A_CASES, A_DEATHS),
                                     ("Uganda", uga, UG_CASES, UG_DEATHS)):
    for metric, anch in (("cases", anch_c), ("deaths", anch_d)):
        run = anch
        ok = True
        for s in range(4):
            run += tbl[(metric, "new", s)][2]
            if tbl[(metric, "cumulative", s)][2] != run:
                ok = False
            if min(tbl[(metric, "cumulative", s)]) < anch:
                ok = False
        check(f"cumulative median = anchor + cumsum(new medians), and every bound "
              f">= anchor: {country} {metric}", ok)

cfrs = [drc[("deaths", "cumulative", s)][2] / drc[("cases", "cumulative", s)][2]
        for s in range(4)]
check("implied cumulative CFR inside the guard rail [0.43, 0.57]",
      all(CFR_LO <= c <= CFR_HI for c in cfrs),
      " -> ".join(f"{c * 100:.2f}%" for c in cfrs))
check("implied cumulative CFR inside the historical BDBV band [40%, 54.8%]",
      all(BDBV_LO <= c <= BDBV_HI for c in cfrs))
check("every DRC new-case median is strictly positive",
      all(drc[("cases", "new", s)][2] > 0 for s in range(4)))
check("Uganda medians are zero on every new row (a re-introduction forecast)",
      all(uga[(m, "new", s)][2] == 0 for m in ("cases", "deaths") for s in range(4)))
check("horizon dates are Sundays on/after forecast_date",
      all(h.weekday() == 6 and h >= FORECAST_DATE for h in HZ_DATES))

print("\n  Interval widths (50% / 90%), confirming monotone widening:")
for country, tbl in (("DRC", drc), ("Uganda", uga)):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            w50 = [tbl[(metric, typ, s)][3] - tbl[(metric, typ, s)][1] for s in range(4)]
            w90 = [tbl[(metric, typ, s)][4] - tbl[(metric, typ, s)][0] for s in range(4)]
            print(f"    {country:7s}{metric:7s}{typ:11s} 50% {str(w50):22s} 90% {w90}")


# ==============================================================================
# 8. RETROSPECTIVE SCORING OF THE PRIOR RUNS
# ==============================================================================
banner("8. Scoring the prior runs against outturn (DRC cumulative)")

n50 = n90 = ntot = 0
misses = []
for fn in sorted(os.listdir(os.path.join(REPO, "forecasts", "numbers"))):
    if not fn.endswith("_full.csv") or fn.startswith("2026-09-15"):
        continue
    with open(os.path.join(REPO, "forecasts", "numbers", fn)) as fh:
        for r in csv.DictReader(fh):
            if r["country"] != "DRC" or r["type"] != "cumulative":
                continue
            hd = dt.date.fromisoformat(r["horizon_date"])
            if hd not in S:
                continue
            obs = S[hd][0] if r["metric"] == "cases" else S[hd][1]
            ntot += 1
            if int(r["lo50"]) <= obs <= int(r["hi50"]):
                n50 += 1
            if int(r["lo90"]) <= obs <= int(r["hi90"]):
                n90 += 1
            else:
                misses.append((fn, r["metric"], r["horizon"], str(hd),
                               int(r["median"]), int(r["lo90"]), int(r["hi90"]), obs))
print(f"  scorable forecast-outturn pairs: {ntot}")
if ntot:
    print(f"  inside the nominal 50% band: {n50}/{ntot} = {n50 / ntot * 100:.0f}%")
    print(f"  inside the nominal 90% band: {n90}/{ntot} = {n90 / ntot * 100:.0f}%")
for m in misses:
    print(f"    90% MISS  {m[0]} {m[1]} {m[2]} {m[3]}: median {m[4]} "
          f"90% {m[5]}-{m[6]}, observed {m[7]}")
print("\n  Last run's (2026-09-08) +1 horizon 2026-09-13 is one day beyond the data\n"
      "  horizon and is not scorable.  Interim diagnostic: cumulative cases stood at\n"
      f"  {A_CASES} on {ANCHOR}, and a Sunday at the anchor level with the fitted Sunday\n"
      f"  index ({DOW[6]:.3f}) implies ~{A_CASES + LAM0 * DOW[6]:.0f} on 2026-09-13,\n"
      "  against a predicted 7 257 (50% 7 170-7 359) - i.e. just above its median.\n"
      "  Deaths: 3 475 at the anchor plus ~"
      f"{PSI0 * LAM0 * DOW[6]:.0f} implies ~{A_DEATHS + PSI0 * LAM0 * DOW[6]:.0f}, "
      "against a predicted 3 491\n  (50% 3 452-3 536) - near the top of its 50% band, which is why\n"
      "  psi' is revised up from 0.483 to 0.500 this run.")


banner("RESULT")
if FAILURES:
    print(f"{len(FAILURES)} CHECK(S) FAILED:")
    for f in FAILURES:
        print("  -", f)
    sys.exit(1)
print("All integrity assertions and self-checks passed.")
print(f"CSV: {OUT_CSV}")
