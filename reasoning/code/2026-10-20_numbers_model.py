#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
DRC 2026 Bundibugyo virus disease (BDBV) outbreak
REPORTED CONFIRMED CASE AND DEATH NUMBER FORECAST  --  run of 2026-10-20
=============================================================================

Produces  forecasts/numbers/2026-10-20_full.csv  (16 rows + header) and prints
the whole derivation.  Deterministic: pure standard library, no network, fixed
seed.  Re-running reproduces the CSV byte-for-byte.

TARGET
    Reported, laboratory-CONFIRMED national cumulative cases and deaths
    (`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`
    in data/processed/DRC_numerical_data_daily.csv) and the increments between
    horizons, as they will appear in INSP reporting.  DRC only.
    This forecasts REPORTED COUNTS ONLY -- not true epidemic size, not the
    timing of a curve-shape change, not spillover, not under-ascertainment.

FRAME (pipeline runtime contract)
    forecast_date      2026-10-20 (Tuesday)
    information cutoff 2026-10-20T00:00Z
    anchor_date        latest date <= cutoff with a reported cumulative value
                       = 2026-10-18 (Sunday)
    horizons +1..+4    2026-10-25, 2026-11-01, 2026-11-08, 2026-11-15
    days_from_anchor   7, 14, 21, 28  -- every window is exactly 7 days, so
                       the +1 bridging interval needs NO day-of-week weighting
                       this run (unlike 2026-10-13, whose +1 spanned 8 days).

STRUCTURE
    section A  anchor and the reference series
    section B  in-repo INSP daily splits (provincial / community-vs-CTE deaths)
    section P  every judgement call, as a named parameter with its evidence
    section 1  weekly series + reporting-artifact checks
    section 2  top-down growth (weekly OLS + daily Poisson GLM)
    section 3  bottom-up growth (provincial decomposition)
    section 4  testing denominator check
    section 5  deaths: lag weight, psi', psi drift
    section 6  scoring of every prior run
    section 7  Monte-Carlo simulation (one joint predictive distribution)
    section 8  quantiles, self-checks, CSV write

No forecast number is typed in by hand.  Every CSV value falls out of the
parameters in section P applied to the in-repo series.
"""

import csv
import math
import os
import random
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(ROOT, "forecasts", "numbers")
OUTCSV = os.path.join(OUTDIR, "2026-10-20_full.csv")

FORECAST_DATE = date(2026, 10, 20)
CUTOFF = date(2026, 10, 20)          # information cutoff 2026-10-20T00:00Z
SEED = 20261020
NPATH = 150000

def hr(t=""):
    print("\n" + "=" * 78)
    if t:
        print(t)
        print("=" * 78)

# =============================================================================
# SECTION A -- the reference series and the anchor
# =============================================================================
hr("A.  REFERENCE SERIES  data/processed/DRC_numerical_data_daily.csv")

rows = []
with open(SERIES, newline="") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = date.fromisoformat(r["date"])
        c = int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None
        k = int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None
        rows.append((d, c, k))
rows.sort()

CUM_C = {d: c for d, c, k in rows if c is not None}
CUM_D = {d: k for d, c, k in rows if k is not None}

# anchor = latest date on or before the cutoff with a reported cumulative value
anchor_date = max(d for d in set(CUM_C) | set(CUM_D) if d <= CUTOFF)
ANCHOR_C = CUM_C[anchor_date]
ANCHOR_D = CUM_D[anchor_date]

print(f"  rows (DRC)            : {len(rows)}   first {rows[0][0]}   last {rows[-1][0]}")
print(f"  anchor_date           : {anchor_date}  ({anchor_date.strftime('%A')})")
print(f"  cumulative confirmed  : cases {ANCHOR_C}   deaths {ANCHOR_D}")
print(f"  cumulative CFR        : {100.0*ANCHOR_D/ANCHOR_C:.4f} %")

assert anchor_date == date(2026, 10, 18), anchor_date
assert (ANCHOR_C, ANCHOR_D) == (9552, 4602), (ANCHOR_C, ANCHOR_D)   # runtime contract
assert max(CUM_C) == max(CUM_D) == anchor_date

HORIZONS = [date(2026, 10, 25), date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 15)]
DAYS = [(h - anchor_date).days for h in HORIZONS]
assert DAYS == [7, 14, 21, 28], DAYS
assert all(h.strftime("%A") == "Sunday" for h in HORIZONS)
assert HORIZONS[0] > FORECAST_DATE
# every window is exactly one week -> window weight 1.0 at every horizon
WINDOW_W = [7.0 / 7.0] * 4
print(f"  horizons              : {[str(h) for h in HORIZONS]}")
print(f"  days_from_anchor      : {DAYS}   window weights {WINDOW_W}")
print("  NOTE: the +1 bridging interval is exactly 7 days this run, so no")
print("        day-of-week re-weighting of the bridging window is required.")

# gaps in the daily series (dates with no cumulative value)
span = [rows[0][0] + timedelta(days=i) for i in range((anchor_date - rows[0][0]).days + 1)]
gaps = [d for d in span if d not in CUM_C]
print(f"  dates with no cumulative case value: {len(gaps)}")
print("   ", ", ".join(str(d) for d in gaps))

# =============================================================================
# SECTION B -- in-repo INSP daily detail (quoted in data/spread-summaries/
#              spread_summary.json, DRC country record, sitreps N136-N157).
#              Used ONLY for the provincial decomposition (section 3) and the
#              community-vs-CTE death split (section 5).  Each block is
#              asserted to close on the reference series.
# =============================================================================
hr("B.  IN-REPO INSP DAILY DETAIL (spread_summary.json, sitreps N136-N157)")

# date -> (new confirmed cases, {province: cases}, deaths_of_day, community_deaths)
INSP = {
    date(2026, 9, 28): (55, {"Ituri": 36, "NK": 12, "HU": 5, "Other": 2}, 30, 17),   # N137
    date(2026, 9, 29): (53, {"Ituri": 32, "NK": 17, "HU": 4, "Other": 0}, 28, 22),   # N138
    date(2026, 9, 30): (76, {"Ituri": 43, "NK": 31, "HU": 2, "Other": 0}, 36, 28),   # N139
    date(2026, 10, 1): (76, {"Ituri": 49, "NK": 23, "HU": 3, "Other": 1}, 24, 19),   # N140
    date(2026, 10, 2): (66, {"Ituri": 28, "NK": 33, "HU": 3, "Other": 2}, 38, 22),   # N141
    # 2026-10-03: sitrep N142 is NOT in the repository -> residual, handled below
    date(2026, 10, 4): (59, {"Ituri": 23, "NK": 33, "HU": 2, "Other": 1}, 34, 23),   # N143
    date(2026, 10, 5): (62, {"Ituri": 30, "NK": 26, "HU": 5, "Other": 1}, 30, 20),   # N144
    date(2026, 10, 6): (63, {"Ituri": 33, "NK": 30, "HU": 0, "Other": 0}, 27, 17),   # N145
    date(2026, 10, 7): (59, {"Ituri": 29, "NK": 26, "HU": 4, "Other": 0}, 37, 26),   # N146
    date(2026, 10, 8): (58, {"Ituri": 20, "NK": 30, "HU": 3, "Other": 5}, 33, 14),   # N147
    date(2026, 10, 9): (69, {"Ituri": 47, "NK": 17, "HU": 1, "Other": 4}, 40, 30),   # N148
    date(2026, 10, 10): (64, {"Ituri": 30, "NK": 25, "HU": 7, "Other": 2}, 21, 13),  # N149
    date(2026, 10, 11): (88, {"Ituri": 56, "NK": 28, "HU": 4, "Other": 0}, 45, 37),  # N150
    date(2026, 10, 12): (79, {"Ituri": 40, "NK": 27, "HU": 8, "Other": 4}, 29, 18),  # N151
    date(2026, 10, 13): (68, {"Ituri": 41, "NK": 25, "HU": 2, "Other": 0}, 31, 20),  # N152
    date(2026, 10, 14): (65, {"Ituri": 31, "NK": 28, "HU": 5, "Other": 1}, 37, 22),  # N153
    date(2026, 10, 15): (71, {"Ituri": 41, "NK": 22, "HU": 1, "Other": 7}, 32, 18),  # N154
    date(2026, 10, 16): (67, {"Ituri": 44, "NK": 14, "HU": 7, "Other": 2}, 26, 18),  # N155
    date(2026, 10, 17): (40, {"Ituri": 27, "NK": 9, "HU": 2, "Other": 2}, 25, 9),    # N156
    date(2026, 10, 18): (97, {"Ituri": 42, "NK": 48, "HU": 7, "Other": 0}, 41, 30),  # N157
}
for d, (n, pr, dd, cd) in INSP.items():
    assert sum(pr.values()) == n, (d, pr, n)
    assert 0 <= cd <= dd, (d, cd, dd)
print(f"  {len(INSP)} INSP reporting days loaded; every provincial split sums to its")
print("  published national daily count.")

# the day with no sitrep in the repository
NO_SITREP = date(2026, 10, 3)
resid_c = CUM_C[NO_SITREP] - CUM_C[NO_SITREP - timedelta(days=1)]
resid_d = CUM_D[NO_SITREP] - CUM_D[NO_SITREP - timedelta(days=1)]
print(f"  {NO_SITREP}: no sitrep in repo -> residual from the series "
      f"= +{resid_c} cases / +{resid_d} deaths (allocated pro rata in section 3)")

# cross-check: every INSP daily count that is adjacent to two reported
# cumulative values must equal the series increment.
nchk = 0
for d, (n, pr, dd, cd) in INSP.items():
    p = d - timedelta(days=1)
    if p in CUM_C and d in CUM_C:
        got = CUM_C[d] - CUM_C[p]
        if got != n:
            print(f"    note: {d} INSP {n} vs series increment {got} "
                  f"(sitrep narrative/table discrepancy)")
        nchk += 1
print(f"  {nchk} INSP days checked against the series increment.")

# =============================================================================
# SECTION P -- EVERY JUDGEMENT CALL, AS A NAMED PARAMETER
# =============================================================================
hr("P.  PARAMETERS (each is a judgement call; the evidence is in the comment)")

# --- central path ------------------------------------------------------------
LEVEL_BLEND_PREV   = 0.12   # weight on the previous week when setting the level.
                            # Small because the medRxiv rolling-origin evaluation
                            # of THIS outbreak found a recent-7-increment baseline
                            # the most accurate point forecaster for confirmed
                            # cases, with ensemble weight 0.8-0.9 on that baseline.
BOTTOM_UP_WEIGHT   = 0.45   # weight on the provincial bottom-up growth read vs
                            # the top-down fits.  Below 1/2 because the bottom-up
                            # gives half its weight to a single week's step in a
                            # series whose weekly log sd is ~0.16, and one of its
                            # three weeks needs the 3-Oct pro-rata allocation.
PHI                = 0.85   # damping of the trend across steps (D_k below).
PROV_STEP1_WEIGHT  = 0.50   # 1-step vs 2-step/wk weight inside a province
PROV_DAMP          = 0.50   # damping applied to every provincial rate
SMALL_COMPONENT_MIN_WEEKLY = 20.0  # symmetric rule: components averaging fewer
                            # than this many cases/week are projected FLAT
                            # (a cap as well as a floor) -- single-digit to
                            # low-teens counts cannot support an exponential fit.

# --- deaths ------------------------------------------------------------------
CTE_SAME_WINDOW    = 0.35   # share of intra-CTE deaths that fall in the same
                            # weekly window as their confirmation.  Community
                            # deaths confirmed by post-mortem swab enter BOTH
                            # series on the same day, so they do not lag at all.
PSI_MIX_DAMP       = 0.50   # damping of the provincial-mix CFR drift (cumulative
                            # provincial CFRs are proxies for incident ones)
PSI_MIX_CAP        = 0.020  # hard cap on |drift| per step

# --- uncertainty -------------------------------------------------------------
SD_LEVEL1  = 0.105  # one-per-path log-level shock.  DOWN from 0.120 last run:
                    # the +1 window is 7 days not 8; the three weeks to the
                    # anchor sit in 463-487 (+-2.5% of 479); the realised weekly
                    # log-innovation sd fell to 0.157 (median over the seven
                    # week-cut alignments) from 0.166; and 24 of 24 scorable +1
                    # outturns have landed inside the 90% band, i.e. the +1 tails
                    # have been too wide.  sqrt(SD_LEVEL1^2+SD_RW^2)/innov_sd
                    # is held near 1.14 (section 7 asserts the check is printed).
SD_RW      = 0.145  # fresh log random-walk step each horizon (Funk et al. 2019;
                    # medRxiv: recalibrated 80% coverage 80.0% at 7d, 76.9% at
                    # 14d, and 28-day horizons were NEVER evaluated).
SD_OFFSET  = 0.105  # one-per-path persistent growth offset, weight D_k.  UP from
                    # 0.100: the bottom-up (+0.010/wk) and top-down (about
                    # -0.020/wk) reads STRADDLE ZERO again this week, and the
                    # prior runs' 90% coverage was 83%/81% at +2/+3.
P_CONTROL    = 0.25 # regime mixture, active from +2
G_CONTROL    = -0.080
P_EXPANSION  = 0.28 # expansion-tilted this run: 8th province (Nord-Ubangi,
                    # 16 Oct), escalating violence against response teams
                    # (Bafwasende 15-18 Oct, Beni 18 Oct), 50 safe burials
                    # pending in North Kivu for want of family agreement
                    # (14 Oct), Haut-Uele weekly cases 24 -> 32, and the
                    # September decline has stopped (3 flat weeks).
G_EXPANSION  = +0.085
NB_SIZE_CASES  = 100.0   # negative-binomial reporting noise on weekly cases
NB_SIZE_DEATHS = 150.0   # (fitted daily quasi-Poisson dispersion ~1.8-2.2
                         # understates weekly noise; these give ~10.0%/10.7% CV)
PSI_SPREAD = 0.065  # one-per-path log shock on psi'
PSI_WALK   = 0.040  # fresh log step on psi' each horizon
                    # realised psi' log sd over the last 5 weeks is 0.042; the
                    # model is deliberately wider because psi' rests on 5 points
P_BACKLOG            = 0.09   # per-week probability of a retrospective dump.
                              # One documented dump in ~22 weeks = 0.045 base,
                              # raised for the 50 pending North Kivu safe
                              # burials (deferred post-mortem ascertainment),
                              # the blocked Bafwasende investigations, and the
                              # deteriorating provincial reporting completeness.
BACKLOG_MEDIAN       = 110.0
BACKLOG_LOGSD        = 0.55
BACKLOG_DEATH_FRAC   = 0.60   # the 2026-07-22 dump carried 236/369 = 0.64
CFR_LO, CFR_HI       = 0.43, 0.57   # path-wise guard rail on cumulative CFR
CAL_APPLY            = 0.50   # fraction of the empirical 50%-band widening applied

for nm in ["LEVEL_BLEND_PREV", "BOTTOM_UP_WEIGHT", "PHI", "PROV_STEP1_WEIGHT",
           "PROV_DAMP", "SMALL_COMPONENT_MIN_WEEKLY", "CTE_SAME_WINDOW",
           "PSI_MIX_DAMP", "PSI_MIX_CAP", "SD_LEVEL1", "SD_RW", "SD_OFFSET",
           "P_CONTROL", "G_CONTROL", "P_EXPANSION", "G_EXPANSION",
           "NB_SIZE_CASES", "NB_SIZE_DEATHS", "PSI_SPREAD", "PSI_WALK",
           "P_BACKLOG", "BACKLOG_MEDIAN", "BACKLOG_LOGSD",
           "BACKLOG_DEATH_FRAC", "CFR_LO", "CFR_HI", "CAL_APPLY"]:
    print(f"  {nm:<28} = {globals()[nm]}")

# =============================================================================
# SECTION 1 -- weekly series, anchor-aligned (Sunday-ending)
# =============================================================================
hr("1.  WEEKLY SERIES, ANCHOR-ALIGNED (Sunday-ending), AND ARTIFACT CHECKS")

def weekly(cum, end, n):
    """n weekly increments ending on `end`, newest last."""
    out = []
    for i in range(n - 1, -1, -1):
        b = end - timedelta(days=7 * (i + 1))
        e = end - timedelta(days=7 * i)
        if b not in cum or e not in cum:
            return None
        out.append((e, cum[e] - cum[b]))
    return out

NW = 9
wc = weekly(CUM_C, anchor_date, NW)
wd = weekly(CUM_D, anchor_date, NW)
assert wc and wd
print("  week ending | new cases | new deaths | deaths/cases | case ratio vs prev")
for i in range(NW):
    e, c = wc[i]
    _, k = wd[i]
    r = f"{c/wc[i-1][1]:.3f}" if i else "   -"
    print(f"  {e}  |   {c:5d}   |    {k:4d}    |    {k/c:.3f}     |  {r}")

W = [c for _, c in wc]
K = [k for _, k in wd]
ANCHOR_WEEK_C, PREV_WEEK_C = W[-1], W[-2]
ANCHOR_WEEK_D = K[-1]

print("\n  Trailing weekly-equivalents")
for n in (1, 2, 3, 4):
    print(f"    {7*n:2d} d : cases {sum(W[-n:])/n:7.1f}   deaths {sum(K[-n:])/n:7.1f}")

# week-to-week log innovation sd under all seven week-cut alignments,
# using only weeks entirely after the single documented backlog dump.
DUMP = date(2026, 7, 22)
print("\n  Weekly log-innovation sd under all seven alignments "
      "(weeks entirely after the 2026-07-22 dump):")
sds = []
for off in range(7):
    end = anchor_date - timedelta(days=off)
    ser = []
    i = 0
    while True:
        b = end - timedelta(days=7 * (i + 1))
        e = end - timedelta(days=7 * i)
        if b <= DUMP or b not in CUM_C or e not in CUM_C:
            break
        ser.append(CUM_C[e] - CUM_C[b])
        i += 1
    ser.reverse()
    if len(ser) < 5:
        continue
    lg = [math.log(ser[j + 1] / ser[j]) for j in range(len(ser) - 1)]
    m = sum(lg) / len(lg)
    sd = math.sqrt(sum((x - m) ** 2 for x in lg) / (len(lg) - 1))
    sds.append(sd)
    print(f"    cut on {end.strftime('%a')}  n={len(ser):2d}  sd={sd:.4f}")
sds.sort()
INNOV_SD = sds[len(sds) // 2]
print(f"    median across alignments: {INNOV_SD:.4f}")

print("\n  Reporting-artifact checks")
print(f"   - Backlog: the only documented retrospective dump is the 2026-07-22")
print(f"     DHIS2 harmonisation (+369 cases/+236 deaths that day).  The longest")
print(f"     fitted window starts {anchor_date - timedelta(days=7*NW)}, i.e. AFTER the dump.")
assert anchor_date - timedelta(days=7 * NW) > DUMP
print(f"   - Right-truncation: INSP publishes cumulative totals daily and the")
print(f"     anchor is a full reporting day, so no partial week is compared")
print(f"     with a full one.  The series runs to the anchor with no trailing gap.")
print(f"   - The two blank days 2026-10-07/08 are earlier than every fitted week's")
print(f"     start only for the 1-week window; they lie INSIDE weekly aggregates,")
print(f"     where the figure is exact because weekly values are cumulative")
print(f"     differences.  They are excluded from the daily GLM (section 2).")
print(f"   - 2026-10-03 (+{resid_c}) is a residual, not a published daily count:")
print(f"     kept in weekly aggregates (exact), excluded from the daily GLM.")
print(f"   - `national_suspected_cases_in_isolation` intermittently carries INSP's")
print(f"     'samples analysed' rather than patients in isolation.  It is not a")
print(f"     target column and is not used.")

# =============================================================================
# SECTION 2 -- top-down growth
# =============================================================================
hr("2.  TOP-DOWN GROWTH")

def ols_log(series):
    n = len(series)
    xs = list(range(n))
    ys = [math.log(v) for v in series]
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    b = sxy / sxx
    a = my - b * mx
    if n > 2:
        resid = [ys[i] - (a + b * xs[i]) for i in range(n)]
        s2 = sum(r * r for r in resid) / (n - 2)
        se = math.sqrt(s2 / sxx)
    else:
        se = float("inf")
    return b, se

print("  (a) log-linear OLS on log(weekly new cases), anchor-aligned")
print("      window | slope log/wk |   se   | weekly ratio")
ols = []
for n in (4, 5, 6, 8):
    b, se = ols_log(W[-n:])
    ols.append((b, se))
    print(f"      {n:2d} wk  |   {b:+.4f}    | {se:.4f} |    {math.exp(b):.3f}")
wsum = sum(1.0 / (se * se) for _, se in ols)
G_OLS = sum(b / (se * se) for b, se in ols) / wsum
print(f"      inverse-variance blend: {G_OLS:+.4f} log/wk  (ratio {math.exp(G_OLS):.4f})")

print("\n  (b) Poisson GLM on daily new cases: weekday dummies + linear trend")
print(f"      (excludes {NO_SITREP} -- a residual, not a published count -- and")
print("       any day whose previous cumulative value is missing)")

def daily_increments(ndays):
    out = []
    for i in range(ndays):
        d = anchor_date - timedelta(days=i)
        p = d - timedelta(days=1)
        if d in CUM_C and p in CUM_C and d != NO_SITREP:
            out.append((d, CUM_C[d] - CUM_C[p]))
    out.reverse()
    return out

def poisson_glm(obs):
    """IRLS Poisson GLM.  Design: intercept, 6 weekday dummies, trend (weeks)."""
    n = len(obs)
    t0 = obs[0][0]
    X, y = [], []
    for d, v in obs:
        row = [1.0]
        wd_ = d.weekday()                       # 0=Mon .. 6=Sun ; Sun is base
        row += [1.0 if wd_ == j else 0.0 for j in range(6)]
        row.append((d - t0).days / 7.0)
        X.append(row)
        y.append(float(v))
    p = len(X[0])
    beta = [0.0] * p
    beta[0] = math.log(sum(y) / n)
    for _ in range(80):
        eta = [sum(X[i][j] * beta[j] for j in range(p)) for i in range(n)]
        mu = [math.exp(min(12.0, e)) for e in eta]
        XtWX = [[0.0] * p for _ in range(p)]
        XtWz = [0.0] * p
        for i in range(n):
            w = mu[i]
            z = eta[i] + (y[i] - mu[i]) / max(mu[i], 1e-9)
            for a in range(p):
                XtWz[a] += w * X[i][a] * z
                for b2 in range(a, p):
                    XtWX[a][b2] += w * X[i][a] * X[i][b2]
        for a in range(p):
            for b2 in range(a):
                XtWX[a][b2] = XtWX[b2][a]
        M = [XtWX[r][:] + [XtWz[r]] for r in range(p)]
        for c in range(p):                       # Gaussian elimination
            piv = max(range(c, p), key=lambda r: abs(M[r][c]))
            M[c], M[piv] = M[piv], M[c]
            pv = M[c][c]
            if abs(pv) < 1e-12:
                return None, None
            for j in range(c, p + 1):
                M[c][j] /= pv
            for r in range(p):
                if r != c and M[r][c] != 0.0:
                    f = M[r][c]
                    for j in range(c, p + 1):
                        M[r][j] -= f * M[c][j]
        nb = [M[r][p] for r in range(p)]
        if max(abs(nb[j] - beta[j]) for j in range(p)) < 1e-10:
            beta = nb
            break
        beta = nb
    eta = [sum(X[i][j] * beta[j] for j in range(p)) for i in range(n)]
    mu = [math.exp(e) for e in eta]
    disp = sum((y[i] - mu[i]) ** 2 / mu[i] for i in range(n)) / (n - p)
    # quasi-Poisson standard error of the trend coefficient:
    # se = sqrt( disp * [ (X'WX)^-1 ]_{pp} ),  W = diag(mu)
    XtWX = [[0.0] * p for _ in range(p)]
    for i in range(n):
        for a in range(p):
            for b2 in range(p):
                XtWX[a][b2] += mu[i] * X[i][a] * X[i][b2]
    M = [XtWX[r][:] + [1.0 if r == p - 1 else 0.0 for _ in range(1)] for r in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        for j in range(c, p + 1):
            M[c][j] /= pv
        for r in range(p):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                for j in range(c, p + 1):
                    M[r][j] -= f * M[c][j]
    vpp = M[p - 1][p]           # last diagonal element of (X'WX)^-1
    se = math.sqrt(max(disp, 1.0) * max(vpp, 1e-12))
    return beta[-1], disp, se

print("      window | slope log/wk | ratio |   se   | quasi-Poisson dispersion | n")
glm = []
for nd in (21, 28, 35, 42):
    obs = daily_increments(nd)
    b, disp, se = poisson_glm(obs)
    glm.append((b, se))
    print(f"      {nd:2d} d  |   {b:+.4f}    | {math.exp(b):.3f} | {se:.4f} |          {disp:.2f}            | {len(obs)}")
gw = sum(1.0 / (se * se) for _, se in glm)
G_GLM = sum(b / (se * se) for b, se in glm) / gw
print(f"      inverse-variance blend: {G_GLM:+.4f} log/wk  (ratio {math.exp(G_GLM):.4f})")
print(f"      [unweighted mean of the four would be "
      f"{sum(b for b,_ in glm)/len(glm):+.4f}; inverse-variance weighting is used so")
print("       that the two fit families are pooled the same way, and so that the")
print("       short, heavily overdispersed windows -- three of which START inside")
print("       the 2026-09-27 trough week and therefore read trough-recovery as")
print("       trend -- do not get equal say with the 42-day window.]")

G_TOP = 0.5 * (G_OLS + G_GLM)
assert min(G_OLS, G_GLM) <= G_TOP <= max(G_OLS, G_GLM)
print(f"\n  ADOPTED g_top = midpoint of the two pooled reads "
      f"= 0.5*({G_OLS:+.4f} {G_GLM:+.4f}) = {G_TOP:+.4f} log/wk "
      f"(ratio {math.exp(G_TOP):.4f})")

r21 = sum(W[-3:]) / sum(W[-6:-3])
r14 = sum(W[-2:]) / sum(W[-4:-2])
print(f"\n  Long comparisons:  21d/21d = {sum(W[-3:])}/{sum(W[-6:-3])} = {r21:.4f} "
      f"-> {math.log(r21)/3:+.4f} log/wk")
print(f"                     14d/14d = {sum(W[-2:])}/{sum(W[-4:-2])} = {r14:.4f} "
      f"-> {math.log(r14)/2:+.4f} log/wk")

# =============================================================================
# SECTION 3 -- bottom-up provincial decomposition
# =============================================================================
hr("3.  BOTTOM-UP PROVINCIAL DECOMPOSITION (3 anchor-aligned weeks)")

PROVS = ["Ituri", "NK", "HU", "Other"]
week_ends = [wc[-3][0], wc[-2][0], wc[-1][0]]
prov_week = []
for we in week_ends:
    days = [we - timedelta(days=i) for i in range(6, -1, -1)]
    acc = {p: 0.0 for p in PROVS}
    known = 0
    for d in days:
        if d in INSP:
            for p in PROVS:
                acc[p] += INSP[d][1][p]
            known += INSP[d][0]
    tot = CUM_C[we] - CUM_C[we - timedelta(days=7)]
    missing = tot - known
    if missing != 0:
        # pro-rata allocation of days with no published split (2026-10-03),
        # and absorption of the +-1 sitrep narrative/table discrepancy
        for p in PROVS:
            acc[p] += missing * (acc[p] / known)
    s = sum(acc.values())
    for p in PROVS:                       # close exactly on the series weekly total
        acc[p] *= tot / s
    prov_week.append((we, acc, tot))
    assert abs(sum(acc.values()) - tot) < 1e-6

print("  province |  w/e " + " |  w/e ".join(str(w) for w in week_ends) + " |")
for p in PROVS:
    print(f"  {p:<8} | " + " | ".join(f"{prov_week[i][1][p]:11.1f}" for i in range(3)) + " |")
print("  " + "-" * 60)
print("  total    | " + " | ".join(f"{prov_week[i][2]:11.1f}" for i in range(3)) + " |")

print("\n  rule:  r_hat = PROV_STEP1_WEIGHT*ln(w3/w2) + (1-PROV_STEP1_WEIGHT)*0.5*ln(w3/w1)")
print("         adopted = PROV_DAMP * r_hat ;  adopted = 0 if mean weekly < "
      f"{SMALL_COMPONENT_MIN_WEEKLY:g}")
print("  province |    w1   |    w2   |    w3   | 1-step  | 2-step/wk |  r_hat  | adopted")
adopted = {}
for p in PROVS:
    w1 = prov_week[0][1][p]
    w2 = prov_week[1][1][p]
    w3 = prov_week[2][1][p]
    s1 = math.log(w3 / w2)
    s2 = 0.5 * math.log(w3 / w1)
    rh = PROV_STEP1_WEIGHT * s1 + (1 - PROV_STEP1_WEIGHT) * s2
    mean_w = (w1 + w2 + w3) / 3.0
    ad = 0.0 if mean_w < SMALL_COMPONENT_MIN_WEEKLY else PROV_DAMP * rh
    adopted[p] = ad
    flag = "  (flat: small component)" if mean_w < SMALL_COMPONENT_MIN_WEEKLY else ""
    print(f"  {p:<8} | {w1:7.1f} | {w2:7.1f} | {w3:7.1f} | {s1:+.4f} |  {s2:+.4f}  "
          f"| {rh:+.4f} | {ad:+.4f}{flag}")

proj = sum(prov_week[2][1][p] * math.exp(adopted[p]) for p in PROVS)
G_BU = math.log(proj / prov_week[2][2])
print(f"\n  one-step projection = " +
      " + ".join(f"{prov_week[2][1][p]:.1f}*e^({adopted[p]:+.4f})" for p in PROVS))
print(f"                      = {proj:.1f}")
print(f"  g_bu = ln({proj:.1f}/{prov_week[2][2]:.0f}) = {G_BU:+.4f} log/wk "
      f"(ratio {math.exp(G_BU):.4f})")

mix_prev = {p: prov_week[1][1][p] / prov_week[1][2] for p in PROVS}
mix_now = {p: prov_week[2][1][p] / prov_week[2][2] for p in PROVS}
print("\n  composition shift (share of weekly confirmations):")
for p in PROVS:
    print(f"    {p:<8} {mix_prev[p]:.4f} -> {mix_now[p]:.4f}")

# =============================================================================
# SECTION 4 -- testing denominator check
# =============================================================================
hr("4.  TESTING DENOMINATOR CHECK (INSP national laboratory lines, in-repo)")

# national samples analysed / positives, quoted in npi_summary.json and
# context_summary.json.  (16 Oct: 455 samples / 65 positives.)
LAB = {
    date(2026, 10, 5): (311, 62), date(2026, 10, 6): (523, 63),
    date(2026, 10, 7): (393, 59), date(2026, 10, 8): (390, 58),
    date(2026, 10, 9): (431, 69), date(2026, 10, 10): (445, 64),
    date(2026, 10, 11): (423, 88), date(2026, 10, 12): (419, 79),
    date(2026, 10, 13): (394, 68), date(2026, 10, 14): (506, 65),
    date(2026, 10, 15): (462, 71), date(2026, 10, 16): (455, 65),
    date(2026, 10, 17): (411, 40), date(2026, 10, 18): (500, 97),
}
def lab_block(end):
    days = [end - timedelta(days=i) for i in range(6, -1, -1)]
    s = sum(LAB[d][0] for d in days if d in LAB)
    q = sum(LAB[d][1] for d in days if d in LAB)
    n = sum(1 for d in days if d in LAB)
    return n, s, q

print("  window                 | days | samples | positive | positivity | per day")
blocks = []
for end in (date(2026, 10, 11), date(2026, 10, 18)):
    n, s, q = lab_block(end)
    blocks.append((s, q, n))
    print(f"  7 d ending {end}  |  {n}   |  {s:5d}  |   {q:4d}   |   {100*q/s:5.2f} %  | {s/n:6.1f}")
(s1_, q1_, n1_), (s2_, q2_, n2_) = blocks
thr = (s2_ / n2_) / (s1_ / n1_) - 1.0
pos = (q2_ / s2_) / (q1_ / s1_) - 1.0
conf = W[-1] / W[-2] - 1.0
print(f"\n  throughput {thr*100:+.1f} %/day | positivity {pos*100:+.1f} % | "
      f"confirmations {conf*100:+.1f} %")
print("  Reading: testing effort ROSE and positivity FELL slightly while")
print("  confirmations rose ~5%.  The flat case curve is therefore NOT a")
print("  denominator artifact in either direction; it is a genuine plateau in")
print("  detected incidence with detection effort if anything improving.")
assert thr > 0 and pos < 0

# =============================================================================
# SECTION 5 -- deaths
# =============================================================================
hr("5.  DEATHS: lag weight, incident ratio psi', provincial-mix drift")

def comm_share(we):
    days = [we - timedelta(days=i) for i in range(6, -1, -1)]
    tot = CUM_D[we] - CUM_D[we - timedelta(days=7)]
    known_d = sum(INSP[d][2] for d in days if d in INSP)
    known_c = sum(INSP[d][3] for d in days if d in INSP)
    # pro-rata the unpublished day(s) at the observed community share
    miss = tot - known_d
    est_c = known_c + miss * (known_c / known_d)
    return est_c, tot

print("  week ending | community deaths | total confirmed deaths | share")
cs = []
for we in week_ends:
    c_, t_ = comm_share(we)
    cs.append((c_, t_))
    print(f"  {we}  |      {c_:8.1f}    |        {t_:5d}           | {100*c_/t_:5.1f} %")
pool_c = cs[-1][0] + cs[-2][0]
pool_t = cs[-1][1] + cs[-2][1]
S_COMM = pool_c / pool_t
print(f"  2-week pooled community share s = {pool_c:.1f}/{pool_t} = {S_COMM:.4f}")
PSI_LAG_W = S_COMM + (1 - S_COMM) * CTE_SAME_WINDOW
print(f"  PSI_LAG_W = s + (1-s)*CTE_SAME_WINDOW = {S_COMM:.4f} + "
      f"{1-S_COMM:.4f}*{CTE_SAME_WINDOW} = {PSI_LAG_W:.4f}")

print("\n  psi'_t = deaths_t / (PSI_LAG_W*cases_t + (1-PSI_LAG_W)*cases_{t-1})")
print("  week ending | deaths | lag-blended denominator |  psi'")
psis, dens = [], []
for i in range(1, NW):
    den = PSI_LAG_W * W[i] + (1 - PSI_LAG_W) * W[i - 1]
    psis.append(K[i] / den)
    dens.append(den)
    if i >= NW - 5:
        print(f"  {wc[i][0]}  |  {K[i]:4d}  |        {den:8.1f}        | {K[i]/den:.4f}")
pooled = []
for n in (2, 3, 4):
    pooled.append(sum(K[-n:]) / sum(dens[-n:]))
print(f"  pooled over last 2/3/4 weeks: " + " / ".join(f"{p:.4f}" for p in pooled))
PSI0 = sorted(pooled)[1]
assert min(pooled) <= PSI0 <= max(pooled)
print(f"  PSI0 = median of the three pooled reads = {PSI0:.4f}")
chk = PSI0 * dens[-1]
print(f"  check: {PSI0:.4f} * {dens[-1]:.1f} = {chk:.1f} vs {K[-1]} realised "
      f"-> {100*(chk/K[-1]-1):+.1f} %")

# provincial cumulative CFRs at 2026-10-11 -- UK HSA "Outbreaks under
# monitoring: week 41", gov.uk, updated 2026-10-15 (matches the in-repo series
# exactly at 9,066 / 4,381).  Used ONLY as a proxy for relative incident CFR.
PROV_CFR = {
    "Ituri": 3099 / 6695,
    "NK": 1092 / 1911,
    "HU": 162 / 383,
    "Other": (4381 - 3099 - 1092 - 162) / (9066 - 6695 - 1911 - 383),
}
print("\n  provincial cumulative CFR at 2026-10-11 (UK HSA week 41, 2026-10-15):")
for p in PROVS:
    print(f"    {p:<8} {100*PROV_CFR[p]:5.2f} %")
cfr_prev = sum(mix_prev[p] * PROV_CFR[p] for p in PROVS)
cfr_now = sum(mix_now[p] * PROV_CFR[p] for p in PROVS)
raw_drift = math.log(cfr_now / cfr_prev)
PSI_DRIFT = max(-PSI_MIX_CAP, min(PSI_MIX_CAP, PSI_MIX_DAMP * raw_drift))
print(f"  mix-weighted CFR {cfr_prev:.4f} -> {cfr_now:.4f}   raw drift "
      f"{raw_drift:+.5f}/step")
print(f"  PSI_DRIFT = PSI_MIX_DAMP*raw (capped at {PSI_MIX_CAP}) = {PSI_DRIFT:+.5f} log/step")
print("  -> NEGATIVE this run (last run +0.00434): Ituri, the LOWER-CFR province,")
print("     regained share from North Kivu over the two fitted weeks.")

# =============================================================================
# SECTION 6 -- scoring every prior run
# =============================================================================
hr("6.  SCORING OF PRIOR RUNS (all now-observable DRC cumulative pairs)")

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
         "hi80", "hi90"]
QLEV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

prior_files = sorted(f for f in os.listdir(OUTDIR)
                     if f.endswith("_full.csv") and f < "2026-10-20")
pairs = []
for fn in prior_files:
    with open(os.path.join(OUTDIR, fn), newline="") as fh:
        rd = csv.DictReader(fh)
        have = [c for c in QCOLS if c in (rd.fieldnames or [])]   # runs before
        for r in rd:                                              # 2026-09-29
            if r["country"] != "DRC" or r["type"] != "cumulative": # carry only
                continue                                           # 5 columns
            hd = date.fromisoformat(r["horizon_date"])
            cum = CUM_C if r["metric"] == "cases" else CUM_D
            if hd not in cum:
                continue
            q = {c: float(r[c]) for c in have}
            pairs.append((r["forecast_date"], r["metric"], r["horizon"], hd, q, cum[hd]))
print(f"  prior forecast files read: {len(prior_files)}")

def cover(ps, lo, hi):
    n = sum(1 for p in ps if p[4][lo] <= p[5] <= p[4][hi])
    return n, len(ps)

n50, t50 = cover(pairs, "lo50", "hi50")
n90, t90 = cover(pairs, "lo90", "hi90")
print(f"  all observable pairs (n={t50}):  50% band {n50}/{t50} = {100*n50/t50:.1f} %"
      f"   90% band {n90}/{t90} = {100*n90/t90:.1f} %")
print("  horizon |  n  | 50% cov | 90% cov")
for h in ("+1", "+2", "+3", "+4"):
    sub = [p for p in pairs if p[2] == h]
    if not sub:
        continue
    a, b = cover(sub, "lo50", "hi50")
    c, d_ = cover(sub, "lo90", "hi90")
    print(f"     {h}   | {b:3d} | {100*a/b:6.1f} % | {100*c/d_:6.1f} %")

def pctile_of(q, obs):
    """linear interpolation of the observed value's percentile in the forecast
    (uses whichever quantile columns the prior file carries)"""
    pts = sorted((q[c], QLEV[i]) for i, c in enumerate(QCOLS) if c in q)
    xs = [p[0] for p in pts]
    ls = [p[1] for p in pts]
    if obs <= xs[0]:
        return max(0.0, ls[0] - (xs[0] - obs) / max(xs[1] - xs[0], 1e-9) * (ls[1] - ls[0]))
    if obs >= xs[-1]:
        return min(100.0, ls[-1] + (obs - xs[-1]) / max(xs[-1] - xs[-2], 1e-9) * (ls[-1] - ls[-2]))
    for i in range(len(xs) - 1):
        if xs[i] <= obs <= xs[i + 1]:
            f = (obs - xs[i]) / max(xs[i + 1] - xs[i], 1e-9)
            return ls[i] + f * (ls[i + 1] - ls[i])
    return 50.0

print("\n  +1 horizon of every prior run (percentile at which the outturn landed)")
print("  run        | metric | horizon date | median | 50% band      | observed | pct")
zs = []
for fd, met, h, hd, q, obs in pairs:
    if h != "+1":
        continue
    pc = pctile_of(q, obs)
    half = (q["hi50"] - q["lo50"]) / 2.0
    zs.append((obs - q["median"]) / max(half, 1e-9) * 0.6745)
    print(f"  {fd} | {met:<6} | {hd}   | {q['median']:7.0f} | "
          f"{q['lo50']:7.0f}-{q['hi50']:7.0f} | {obs:8d} | {pc:5.1f}")
print(f"  mean z-ish over the {len(zs)} scorable +1 pairs: {sum(zs)/len(zs):+.3f}")

print("\n  --- the 2026-10-13 run, whose +1 (2026-10-18) is now observed ---")
for fd, met, h, hd, q, obs in pairs:
    if fd == "2026-10-13" and h == "+1":
        print(f"    {met:<6} cumulative: median {q['median']:.0f}, 50% "
              f"{q['lo50']:.0f}-{q['hi50']:.0f}, 90% {q['lo90']:.0f}-{q['hi90']:.0f}; "
              f"observed {obs} -> {pctile_of(q, obs):.1f}th percentile")
prev_anchor_c, prev_anchor_d = CUM_C[date(2026, 10, 10)], CUM_D[date(2026, 10, 10)]
print(f"    realised 8-day increments from its anchor 2026-10-10: "
      f"{ANCHOR_C - prev_anchor_c} cases / {ANCHOR_D - prev_anchor_d} deaths")
print(f"    its +1 central path was 483.0 cases / 234.4 deaths for that window;")
print(f"    the realised 8-day window came in "
      f"{100*((ANCHOR_C-prev_anchor_c)/483.0-1):+.1f} % on cases and "
      f"{100*((ANCHOR_D-prev_anchor_d)/234.4-1):+.1f} % on deaths.")

CAL50 = 0.5 / (sum(1 for p in pairs if p[4]["lo50"] <= p[5] <= p[4]["hi50"]) / len(pairs))
CAL50 = 1.0 + CAL_APPLY * (CAL50 - 1.0)
print(f"\n  empirical 50%-band calibration factor (half-applied): CAL50 = {CAL50:.4f}")

# =============================================================================
# SECTION 7 -- the central path and the Monte-Carlo simulation
# =============================================================================
hr("7.  CENTRAL PATH AND SIMULATION")

L0 = (ANCHOR_WEEK_C ** (1 - LEVEL_BLEND_PREV)) * (PREV_WEEK_C ** LEVEL_BLEND_PREV)
trail = [sum(W[-n:]) / n for n in (1, 2, 3, 4)]
print(f"  L0 = {ANCHOR_WEEK_C}^{1-LEVEL_BLEND_PREV:.2f} * {PREV_WEEK_C}^{LEVEL_BLEND_PREV:.2f} "
      f"= {L0:.1f}   (trailing 7/14/21/28 d reads {min(trail):.1f}-{max(trail):.1f})")
assert min(trail) <= L0 <= max(trail)

G_CEN = BOTTOM_UP_WEIGHT * G_BU + (1 - BOTTOM_UP_WEIGHT) * G_TOP
print(f"  g_cen = {BOTTOM_UP_WEIGHT}*({G_BU:+.4f}) + {1-BOTTOM_UP_WEIGHT}*({G_TOP:+.4f}) "
      f"= {G_CEN:+.4f} log/wk  (ratio {math.exp(G_CEN):.4f})")

D = []
acc = 0.0
for k in range(1, 5):
    acc += PHI ** (k - 1)
    D.append(acc)
print(f"  damped cumulative trend factors D = {['%.4f' % x for x in D]}  (PHI={PHI})")

rate = [L0 * math.exp(G_CEN * D[k]) for k in range(4)]
print("\n  step | weekly case rate | window wks | central NEW cases")
for k in range(4):
    print(f"   +{k+1}  |      {rate[k]:7.1f}     |   {WINDOW_W[k]:.4f}   |     {rate[k]*WINDOW_W[k]:7.1f}")
print(f"  i.e. weekly rate {ANCHOR_WEEK_C} -> " +
      " -> ".join(f"{r:.0f}" for r in rate) +
      f"   ({100*(math.exp(G_CEN)-1):+.1f} %/wk at +1, "
      f"{100*(math.exp(G_CEN*(D[3]-D[2]))-1):+.1f} %/wk at +4)")

psi_path = [PSI0 * math.exp(PSI_DRIFT * (k + 1)) for k in range(4)]
drate = []
prev_rate = float(ANCHOR_WEEK_C)
print("\n  step |  psi   | lag-blended case rate | weekly death rate | central NEW deaths")
for k in range(4):
    den = PSI_LAG_W * rate[k] + (1 - PSI_LAG_W) * prev_rate
    dr = psi_path[k] * den
    drate.append(dr)
    print(f"   +{k+1}  | {psi_path[k]:.4f} |        {den:7.1f}        |      {dr:7.1f}      |      {dr*WINDOW_W[k]:7.1f}")
    prev_rate = rate[k]

cc, dd_ = ANCHOR_C, ANCHOR_D
print("\n  central cumulative path and implied cumulative reported CFR")
for k in range(4):
    cc += rate[k] * WINDOW_W[k]
    dd_ += drate[k] * WINDOW_W[k]
    print(f"   {HORIZONS[k]}  cases {cc:8.0f}   deaths {dd_:8.0f}   CFR {100*dd_/cc:.2f} %")
print(f"   anchor CFR {100*ANCHOR_D/ANCHOR_C:.2f} %")

print("\n  consistency check on the width at +1:")
print(f"    sqrt(SD_LEVEL1^2 + SD_RW^2) = {math.sqrt(SD_LEVEL1**2 + SD_RW**2):.4f}")
print(f"    realised weekly log-innovation sd (median over alignments) = {INNOV_SD:.4f}")
print(f"    ratio = {math.sqrt(SD_LEVEL1**2 + SD_RW**2)/INNOV_SD:.3f}  "
      "(>1 is right: the model also carries level and growth uncertainty)")

rng = random.Random(SEED)

def nb_draw(mean, size):
    """negative binomial via Gamma-Poisson mixture"""
    if mean <= 0:
        return 0
    shape = size
    scale = mean / size
    lam = rng.gammavariate(shape, scale)
    # Poisson draw (normal approximation above 60, exact below)
    if lam > 60:
        v = int(round(rng.gauss(lam, math.sqrt(lam))))
        return max(0, v)
    L = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1

qlev = [q / 100.0 for q in QLEV]
new_c = [[] for _ in range(4)]
new_d = [[] for _ in range(4)]
cum_c = [[] for _ in range(4)]
cum_d = [[] for _ in range(4)]

for _ in range(NPATH):
    lvl = rng.gauss(0.0, SD_LEVEL1)          # once per path
    off = rng.gauss(0.0, SD_OFFSET)          # once per path, weight D_k
    u = rng.random()                          # once per path
    reg = G_EXPANSION if u < P_EXPANSION else (G_CONTROL if u < P_EXPANSION + P_CONTROL else 0.0)
    psi_sh = rng.gauss(0.0, PSI_SPREAD)      # once per path
    rw = 0.0
    psi_rw = 0.0
    prev_r = float(ANCHOR_WEEK_C)
    C, Dd = ANCHOR_C, ANCHOR_D
    for k in range(4):
        rw += rng.gauss(0.0, SD_RW)
        psi_rw += rng.gauss(0.0, PSI_WALK)
        logr = (math.log(L0) + G_CEN * D[k] + lvl + off * D[k]
                + reg * (D[k] - 1.0) + rw)
        r_ = math.exp(logr)
        psi_ = PSI0 * math.exp(PSI_DRIFT * (k + 1) + psi_sh + psi_rw)
        den = PSI_LAG_W * r_ + (1 - PSI_LAG_W) * prev_r
        dmean = psi_ * den
        nc = nb_draw(r_ * WINDOW_W[k], NB_SIZE_CASES)
        nd = nb_draw(dmean * WINDOW_W[k], NB_SIZE_DEATHS)
        if rng.random() < P_BACKLOG * WINDOW_W[k]:
            extra = int(round(BACKLOG_MEDIAN * math.exp(rng.gauss(0.0, BACKLOG_LOGSD))))
            nc += extra
            nd += int(round(extra * BACKLOG_DEATH_FRAC))
        C += nc
        Dd += nd
        # path-wise CFR guard rail, cumulative deaths non-decreasing
        Dd = max(ANCHOR_D, min(Dd, int(CFR_HI * C)))
        Dd = max(Dd, int(CFR_LO * C)) if Dd < CFR_LO * C else Dd
        new_c[k].append(nc)
        new_d[k].append(Dd - (ANCHOR_D if k == 0 else cum_d[k - 1][-1]))
        cum_c[k].append(C)
        cum_d[k].append(Dd)
        prev_r = r_

def quantiles(v):
    v = sorted(v)
    n = len(v)
    out = []
    for q in qlev:
        x = q * (n - 1)
        i = int(math.floor(x))
        f = x - i
        out.append(v[i] * (1 - f) + v[min(i + 1, n - 1)] * f)
    return out

def recal(qs):
    """widen about the median by CAL50 (empirical 50%-band calibration)"""
    med = qs[9]
    return [med + CAL50 * (x - med) for x in qs]

# =============================================================================
# SECTION 8 -- quantiles, self-checks, CSV
# =============================================================================
hr("8.  QUANTILES, SELF-CHECKS, CSV")

QNC = [recal(quantiles(new_c[k])) for k in range(4)]
QND = [recal(quantiles(new_d[k])) for k in range(4)]
QCC = [recal(quantiles(cum_c[k])) for k in range(4)]
QCD = [recal(quantiles(cum_d[k])) for k in range(4)]

# enforce the structural identity cumulative(+1) = anchor + new(+1) at every
# quantile (true on every path, so it must survive the common recalibration)
for j in range(19):
    QCC[0][j] = ANCHOR_C + QNC[0][j]
    QCD[0][j] = ANCHOR_D + QND[0][j]

def tidy(qs, floor=0):
    v = [max(floor, int(round(x))) for x in qs]
    for j in range(1, 19):
        v[j] = max(v[j], v[j - 1])
    return v

ROWS = []
for metric, typ, Q in (("cases", "new", QNC), ("cases", "cumulative", QCC),
                       ("deaths", "new", QND), ("deaths", "cumulative", QCD)):
    for k in range(4):
        floor = 0 if typ == "new" else (ANCHOR_C if metric == "cases" else ANCHOR_D)
        ROWS.append([str(FORECAST_DATE), str(anchor_date), DAYS[k], "DRC",
                     metric, typ, f"+{k+1}", str(HORIZONS[k])] + tidy(Q[k], floor))

# cumulative non-decreasing across horizons, quantile by quantile
for metric in ("cases", "deaths"):
    idx = [i for i, r in enumerate(ROWS) if r[4] == metric and r[5] == "cumulative"]
    for k in range(1, 4):
        for j in range(19):
            ROWS[idx[k]][8 + j] = max(ROWS[idx[k]][8 + j], ROWS[idx[k - 1]][8 + j])

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date"] + QCOLS

# ---- self-checks ----
ok = True
def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("  FAIL:", msg)

check(len(ROWS) == 16, "16 rows")
for r in ROWS:
    v = r[8:]
    check(all(isinstance(x, int) and x >= 0 for x in v), f"non-negative integers {r[:8]}")
    check(all(v[j] <= v[j + 1] for j in range(18)), f"ascending quantiles {r[:8]}")
for metric, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    rs = [r for r in ROWS if r[4] == metric and r[5] == "cumulative"]
    nn = [r for r in ROWS if r[4] == metric and r[5] == "new"]
    check(all(all(x >= anc for x in r[8:]) for r in rs), f"{metric} cumulative >= anchor")
    for k in range(1, 4):
        check(all(rs[k][8 + j] >= rs[k - 1][8 + j] for j in range(19)),
              f"{metric} cumulative non-decreasing across horizons")
    check(all(rs[0][8 + j] == anc + nn[0][8 + j] for j in range(19)),
          f"{metric} +1 cumulative == anchor + +1 new at every quantile")
check(all(r[2] == (date.fromisoformat(r[7]) - anchor_date).days for r in ROWS),
      "days_from_anchor consistent")
check(all(r[3] == "DRC" for r in ROWS), "country == DRC")

os.makedirs(OUTDIR, exist_ok=True)
with open(OUTCSV, "w", newline="") as fh:
    w_ = csv.writer(fh)
    w_.writerow(HEADER)
    for r in ROWS:
        w_.writerow(r)

print(f"  written: {OUTCSV}")
print(f"  rows: {len(ROWS)}  header fields: {len(HEADER)}")
print("\n  medians and three bands")
print("  metric | type       | h  | date       |  lo90 |  lo50 | median |  hi50 |  hi90")
for r in ROWS:
    v = r[8:]
    print(f"  {r[4]:<6} | {r[5]:<10} | {r[6]} | {r[7]} | {v[0]:5d} | {v[4]:5d} | "
          f"{v[9]:6d} | {v[14]:5d} | {v[18]:5d}")

cm = [r for r in ROWS if r[4] == "cases" and r[5] == "cumulative"]
dm = [r for r in ROWS if r[4] == "deaths" and r[5] == "cumulative"]
print("\n  implied cumulative reported CFR at the medians: " +
      " / ".join(f"{100*dm[k][17]/cm[k][17]:.2f} %" for k in range(4)) +
      f"   (anchor {100*ANCHOR_D/ANCHOR_C:.2f} %)")
for k in range(4):
    check(CFR_LO <= dm[k][17] / cm[k][17] <= CFR_HI, "median CFR inside guard rail")

# where named scenarios land in the +4 cumulative-case distribution
print("\n  where named scenarios land in the +4 cumulative-case distribution")
s4 = sorted(cum_c[3])
def pct_in(x):
    lo, hi = 0, len(s4)
    while lo < hi:
        mid = (lo + hi) // 2
        if s4[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return 100.0 * lo / len(s4)
for name, g in (("decisive control turn, -12 %/wk sustained", -0.1278),
                ("g_top reasserts, held undamped", G_TOP),
                ("flat at the anchor week", 0.0),
                ("sustained expansion +8.5 %/wk", 0.0815),
                ("North-Kivu/periphery-led re-acceleration +15 %/wk", 0.1398)):
    tot = ANCHOR_C + sum(ANCHOR_WEEK_C * math.exp(g * (k + 1)) for k in range(4))
    print(f"    {name:<52} {tot:8.0f}   {pct_in(tot):5.1f} %")

print()
if ok:
    print("  ALL SELF-CHECKS PASSED")
else:
    print("  SELF-CHECKS FAILED")
    sys.exit(1)
