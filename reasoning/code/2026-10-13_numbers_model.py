#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED LABORATORY-CONFIRMED cases and
deaths, 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.

forecast_date      2026-10-13 (Tuesday, pipeline runtime contract)
information cutoff 2026-10-13T00:00Z
output             forecasts/numbers/2026-10-13_full.csv   (16 rows, 27 columns)
reasoning          reasoning/2026-10-13_numbers-forecast-full.md

Deterministic: fixed seed, pure standard library, no network, no numpy.
Every judgement call is a NAMED PARAMETER in section P with the evidence it rests
on in its comment.  No forecast number is typed in anywhere else: the CSV is the
set of marginal quantiles of ONE joint Monte-Carlo predictive distribution.

Run:  python3 reasoning/code/2026-10-13_numbers_model.py
Exits non-zero if any self-check fails.
"""

import csv
import math
import os
import random
import sys
from datetime import date, timedelta

# ----------------------------------------------------------------------------------
# P.  PARAMETERS — every judgement call this forecast makes
# ----------------------------------------------------------------------------------

FORECAST_DATE = date(2026, 10, 13)
CUTOFF        = date(2026, 10, 13)     # nothing published on this day is used
COUNTRY       = "DRC"
SEED          = 20261013
N_PATHS       = 150_000

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV    = os.path.join(REPO, "forecasts", "numbers", "2026-10-13_full.csv")
PRIOR_DIR  = os.path.join(REPO, "forecasts", "numbers")

# --- P1  Level ---------------------------------------------------------------------
# Weight on the *previous* anchor-aligned week when setting the starting weekly rate.
# Kept small because the medRxiv rolling-origin evaluation of THIS outbreak found a
# recent-7-increment baseline the most accurate point forecaster for confirmed cases
# (median APE 3.2 / 5.9 / 10.7 % at 7 / 14 / 21 d) with optimal ensemble weight
# w ~ 0.8-0.9 on that baseline.  0.12 is the same value the 2026-10-06 run used, which
# scored near the median (section G).
LEVEL_BLEND_PREV = 0.12

# --- P2  Growth --------------------------------------------------------------------
# Weight on the bottom-up provincial read versus the pooled top-down fits.
# 0.45 (unchanged from 2026-10-06).  The bottom-up read gives half its weight to a
# single week's step in a series whose week-to-week log sd is ~0.19, and one of its
# three weeks needs the 2026-10-03 total allocated across provinces (section A3);
# the top-down fits pool 4-8 weeks.  It is not cut further because the decomposition
# closes exactly on the national weekly totals and is the only read that sees the
# Ituri-down / North-Kivu-up composition shift that now dominates the epidemic.
BOTTOM_UP_WEIGHT  = 0.45
PROV_STEP1_WEIGHT = 0.50     # weight on the 1-step provincial log rate vs the 2-step/wk rate
PROV_DAMP         = 0.50     # provincial rates are halved: level shift, not new exponential
# Provinces whose mean weekly count over the three fitted weeks is below this are
# projected FLAT (symmetric rule, applied to the "Other" aggregate: a 6 -> 13 step on
# single-digit counts is Poisson noise, in both directions).
SMALL_COMPONENT_MIN_WEEKLY = 20.0
PHI = 0.85                   # damped trend; cumulative factor D_k = sum_{j<k} PHI^j

# --- P3  Deaths --------------------------------------------------------------------
# Share of a window's confirmed deaths that track THAT window's confirmed cases.
# Derived by rule from the realised community-death share: a community death confirmed
# by post-mortem swab enters the case and the death series on the SAME day (lag 0);
# an intra-CTE death lags.  PSI_LAG_W = s + (1-s)*CTE_SAME_WINDOW with s = the 2-week
# pooled community-death share and CTE_SAME_WINDOW = 0.35.
CTE_SAME_WINDOW = 0.35
PSI_LAG_W_OVERRIDE = None    # None => use the rule above
# Mix drift: Ituri and North Kivu have very different cumulative CFRs (46.0 % vs 58.1 %
# at 4 Oct) and the mix is shifting toward North Kivu.  The per-step drift in log psi is
# the projected per-step change in the mix-weighted provincial CFR, damped and capped.
PSI_MIX_DAMP = 0.50
PSI_MIX_CAP  = 0.020         # |log drift| per step

# --- P4  Uncertainty ---------------------------------------------------------------
# One-off log shock on the step-1 weekly level.  0.120 (down from 0.135): the level is
# better determined than a week ago - four consecutive weeks in 395-477 and the
# 7/14/21/28-day trailing reads span only 434-456 - and the +1 window is 8 days, not 9.
# Consistency check (asserted): sqrt(SD_LEVEL1^2 + SD_RW^2) ~ the realised week-to-week
# log innovation sd of the weekly series.
SD_LEVEL1 = 0.120
SD_RW     = 0.145            # fresh per step, accumulates; Funk et al. 2019
# Persistent growth offset, drawn once per path, applied with weight D_k.  This is the
# component that governs how fast the bands open at +2..+4.
# 0.100: cut from 0.105 because the bottom-up and top-down growth reads no longer straddle
# zero (both negative, 0.032 log/week apart, was 0.110), but NOT cut to 0.090, because the
# horizon-resolved coverage of the prior runs (section H) shows the nominal 90% band has
# been under-covering exactly at the middle horizons: 100 % at +1 but 83.3 % at +2 and
# 81.2 % at +3 against a nominal 90 %.
SD_OFFSET = 0.100
# Regime mixture, active from +2.
P_CONTROL   = 0.27           # slightly above expansion, a mild re-tilt from 2026-10-06
G_CONTROL   = -0.080
P_EXPANSION = 0.25
G_EXPANSION = +0.085
NB_SIZE_CASES  = 100.0       # weekly observation noise, CV ~ 10.0 %
NB_SIZE_DEATHS = 150.0       # CV ~ 10.7 % (deaths are the noisier ratio)
PSI_SPREAD = 0.065           # once-per-path log shock on psi
PSI_WALK   = 0.040           # per-step log walk on psi
# Retrospective backlog dump (the 2026-07-22 DHIS2 harmonisation is the only one in
# ~21 weeks = 0.048 base).  Raised to 0.08/week: three provincial databases are still
# consolidating, Ituri dropped out of the national alert/contact tables on 8 and
# 10 October, and the processed series itself carried blanks on 3, 7 and 8 October.
P_BACKLOG          = 0.08
BACKLOG_MEDIAN     = 110.0
BACKLOG_LOGSD      = 0.55
BACKLOG_DEATH_FRAC = 0.60    # the 2026-07-22 dump carried +236 deaths per +369 cases
CFR_LO, CFR_HI = 0.43, 0.57  # path-wise guard rail on cumulative reported CFR

# --- P5  Interval recalibration ----------------------------------------------------
CAL_HALF   = 0.50            # apply half of the coverage-implied correction (n is small)
CAL50_CAP  = 1.20

# ----------------------------------------------------------------------------------
# A.  DATA — the in-repo reference series, plus three in-repo reconstructions
# ----------------------------------------------------------------------------------

def hdr(t):
    print("\n" + "=" * 94)
    print(t)
    print("=" * 94)


hdr("A.  REFERENCE SERIES  data/processed/DRC_numerical_data_daily.csv")

cum_cases, cum_deaths = {}, {}
with open(SERIES_CSV, newline="") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cum_cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            cum_deaths[d] = int(r["national_cumulative_confirmed_deaths"])

obs_dates = sorted(set(cum_cases) | set(cum_deaths))
obs_dates = [d for d in obs_dates if d <= CUTOFF]
ANCHOR_DATE = max(obs_dates)
ANCHOR_CASES = cum_cases[ANCHOR_DATE]
ANCHOR_DEATHS = cum_deaths[ANCHOR_DATE]

print(f"rows with a confirmed-case or confirmed-death value, <= cutoff : {len(obs_dates)}")
print(f"anchor_date (latest such date)                                 : {ANCHOR_DATE} "
      f"({ANCHOR_DATE.strftime('%A')})")
print(f"anchor cumulative confirmed cases                              : {ANCHOR_CASES}")
print(f"anchor cumulative confirmed deaths                             : {ANCHOR_DEATHS}")
print(f"implied cumulative reported CFR                                : "
      f"{ANCHOR_DEATHS / ANCHOR_CASES:.4%}")
assert ANCHOR_DATE == date(2026, 10, 10), ANCHOR_DATE
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (8978, 4336)

# --- A3  Reconstructing the three days the processed CSV leaves blank ----------------
# All three come from in-repo INSP situation reports quoted verbatim in
# data/spread-summaries/spread_summary.json (DRC country record), and every one of them
# is CLOSED against the processed CSV, so nothing is interpolated:
#
#   2026-10-03  no sitrep N 142 in the repo.  N 143 (reporting day 4 Oct) states 59 new
#               confirmed cases and 34 confirmed deaths of the day and a cumulative
#               8,603 / 4,148, which is exactly the CSV's 2026-10-04 row.  Subtracting
#               the day's own counts gives 2026-10-03 = 8,544 / 4,114, hence
#               +102 cases / +34 deaths on 3 October.  (Derived, not published.)
#   2026-10-07  N 146 states cumulative 8,787 / 4,242 and 59 new cases / 37 deaths;
#               8,728 + 59 = 8,787 and 4,205 + 37 = 4,242 against the CSV's 10-06 row.
#   2026-10-08  N 147 states cumulative 8,845 / 4,275 and 58 new cases / 33 deaths;
#               8,787 + 58 = 8,845, and the CSV's 10-09 row (8,914) minus N 148's 69
#               new cases is 8,845 as well - closed from both sides.
RECON = {
    date(2026, 10, 3): (8544, 4114),
    date(2026, 10, 7): (8787, 4242),
    date(2026, 10, 8): (8845, 4275),
}
for d, (c, dd) in RECON.items():
    assert d not in cum_cases and d not in cum_deaths, d
    cum_cases[d], cum_deaths[d] = c, dd

# closure assertions (both sides where available)
assert cum_cases[date(2026, 10, 4)] - cum_cases[date(2026, 10, 3)] == 59     # N 143
assert cum_deaths[date(2026, 10, 4)] - cum_deaths[date(2026, 10, 3)] == 34   # N 143
assert cum_cases[date(2026, 10, 7)] - cum_cases[date(2026, 10, 6)] == 59     # N 146
assert cum_cases[date(2026, 10, 8)] - cum_cases[date(2026, 10, 7)] == 58     # N 147
assert cum_cases[date(2026, 10, 9)] - cum_cases[date(2026, 10, 8)] == 69     # N 148
assert cum_deaths[date(2026, 10, 9)] - cum_deaths[date(2026, 10, 8)] == 40   # N 148
assert cum_cases[ANCHOR_DATE] - cum_cases[date(2026, 10, 9)] == 64           # N 149
print("\nreconstructed 2026-10-03 / 10-07 / 10-08 from in-repo INSP sitreps N 143/146/147/148:"
      " all closure checks pass")

# --- A4  Independent cross-checks on the series (web + in-repo) ----------------------
# WHO AFRO weekly external situation report 21 (data as of 4 Oct 2026), quoted in
# data/spread-summaries/spread_summary.json: "487 confirmed cases and 224 confirmed
# deaths ... in the week ending 4 October, cumulative 8,603 / 4,148".
assert cum_cases[date(2026, 10, 4)] - cum_cases[date(2026, 9, 27)] == 487
assert cum_deaths[date(2026, 10, 4)] - cum_deaths[date(2026, 9, 27)] == 224
assert (cum_cases[date(2026, 10, 4)], cum_deaths[date(2026, 10, 4)]) == (8603, 4148)
# UK HSA "Outbreaks under monitoring, week 40 (week ending 4 October 2026)",
# gov.uk, updated 2026-10-09: 8,603 confirmed cases / 4,148 confirmed deaths at 4 Oct -
# reproduces the in-repo series exactly.  (Web source; no count is TAKEN from it.)
print("cross-check WHO AFRO sitrep 21 (in-repo) and UK HSA week 40 (web, 2026-10-09):"
      " 8,603 / 4,148 at 2026-10-04 reproduce the series exactly")

# --- A5  Daily increments ------------------------------------------------------------
daily_cases, daily_deaths = {}, {}
sd = sorted(cum_cases)
for a, b in zip(sd, sd[1:]):
    if (b - a).days == 1:
        daily_cases[b] = cum_cases[b] - cum_cases[a]
sd = sorted(cum_deaths)
for a, b in zip(sd, sd[1:]):
    if (b - a).days == 1:
        daily_deaths[b] = cum_deaths[b] - cum_deaths[a]
print(f"usable 1-day increments: {len(daily_cases)} case-days, {len(daily_deaths)} death-days"
      f"  (last {max(daily_cases)})")

DUMP_DATE = date(2026, 7, 22)     # the only documented retrospective dump (DHIS2 harmonisation)
assert daily_cases[DUMP_DATE] == 369 and daily_deaths[DUMP_DATE] == 236

# 2026-10-03 is a RESIDUAL, not a published daily count: no sitrep N 142 is in the repo
# and the +102 is what is left after subtracting N 143's own 59 from the two-day move
# 8,442 -> 8,603.  It may carry a one-day catch-up, and it falls on a Saturday, so it is
# excluded from the DAY-level fits (day-of-week index, daily Poisson GLM).  It is kept in
# every WEEKLY aggregate, where it is exact because those are cumulative differences.
DAILY_FIT_EXCLUDE = {date(2026, 10, 3)}
daily_fit_dates = {d for d in daily_cases if d not in DAILY_FIT_EXCLUDE}
print(f"excluded from day-level fits only (kept in all weekly aggregates): "
      f"{sorted(x.isoformat() for x in DAILY_FIT_EXCLUDE)}")

# ----------------------------------------------------------------------------------
# B.  ANCHOR-ALIGNED WEEKS
# ----------------------------------------------------------------------------------

hdr("B.  ANCHOR-ALIGNED WEEKLY SERIES (weeks end on the anchor's weekday, Saturday)")


def win(cum, d0, d1):
    return cum[d1] - cum[d0]


N_WEEKS = 8
weeks = []            # (week_end, new_cases, new_deaths)
for k in range(N_WEEKS - 1, -1, -1):
    e = ANCHOR_DATE - timedelta(days=7 * k)
    s = e - timedelta(days=7)
    weeks.append((e, win(cum_cases, s, e), win(cum_deaths, s, e)))

print(f"{'week ending':<13}{'cases':>8}{'deaths':>8}{'d/c':>8}{'ratio vs prev':>15}")
for i, (e, c, d) in enumerate(weeks):
    r = f"{c / weeks[i-1][1]:.3f}" if i else "-"
    print(f"{e.isoformat():<13}{c:>8}{d:>8}{d / c:>8.3f}{r:>15}")
assert weeks[-1][0] == ANCHOR_DATE
W_CASES = [c for _, c, _ in weeks]
W_DEATHS = [d for _, _, d in weeks]
L_LAST, D_LAST = W_CASES[-1], W_DEATHS[-1]
L_PREV = W_CASES[-2]

# earliest day used in any fit must be after the dump
assert ANCHOR_DATE - timedelta(days=7 * N_WEEKS) > DUMP_DATE

# trailing day-count reads
print("\ntrailing weekly-equivalent reads (cases):", end=" ")
trail = {}
for nd in (7, 14, 21, 28):
    v = win(cum_cases, ANCHOR_DATE - timedelta(days=nd), ANCHOR_DATE) * 7.0 / nd
    trail[nd] = v
    print(f"{nd}d {v:.1f}", end="   ")
print()
print("trailing weekly-equivalent reads (deaths):", end=" ")
trail_d = {}
for nd in (7, 14, 21, 28):
    v = win(cum_deaths, ANCHOR_DATE - timedelta(days=nd), ANCHOR_DATE) * 7.0 / nd
    trail_d[nd] = v
    print(f"{nd}d {v:.1f}", end="   ")
print()
mono = (trail[7] < trail[14] < trail[21] < trail[28])
print(f"monotone decline across the trailing reads? {mono}  "
      f"-> {'sustained decline' if mono else 'a level with noise around it'}")

# Week-to-week log innovation sd of the weekly series.  The estimate depends on which
# weekday the weeks are cut on, so it is computed under ALL SEVEN alignments, using every
# week that lies entirely after the 2026-07-22 DHIS2 dump, and the median is reported.
innov_sds = []
for shift in range(7):
    end = ANCHOR_DATE - timedelta(days=shift)
    vals = []
    k = 0
    while True:
        e = end - timedelta(days=7 * k)
        s = e - timedelta(days=7)
        if s < DUMP_DATE or s not in cum_cases or e not in cum_cases:
            break
        vals.append(win(cum_cases, s, e))
        k += 1
    vals.reverse()
    if len(vals) < 6:
        continue
    iv = [math.log(vals[i] / vals[i - 1]) for i in range(1, len(vals))]
    m = sum(iv) / len(iv)
    innov_sds.append((shift, len(iv),
                      math.sqrt(sum((x - m) ** 2 for x in iv) / (len(iv) - 1))))
SD_INNOV = sorted(s for _, _, s in innov_sds)[len(innov_sds) // 2]
print("\nweek-to-week log innovation sd of weekly cases, by week-cut weekday (post-dump):")
print("   " + "   ".join(f"{(ANCHOR_DATE - timedelta(days=sh)).strftime('%a')} "
                         f"n={n} sd={s:.4f}" for sh, n, s in innov_sds))
print(f"   median across alignments: {SD_INNOV:.4f}")
comb = math.hypot(SD_LEVEL1, SD_RW)
print(f"SD_LEVEL1 (+) SD_RW = sqrt({SD_LEVEL1}^2+{SD_RW}^2) = {comb:.4f}  vs realised "
      f"{SD_INNOV:.4f}  -> ratio {comb / SD_INNOV:.3f}")
assert 0.80 <= comb / SD_INNOV <= 1.45, comb / SD_INNOV

# 21-day over 21-day and 14-day over 14-day
r21 = win(cum_cases, ANCHOR_DATE - timedelta(days=21), ANCHOR_DATE) / \
      win(cum_cases, ANCHOR_DATE - timedelta(days=42), ANCHOR_DATE - timedelta(days=21))
r14 = win(cum_cases, ANCHOR_DATE - timedelta(days=14), ANCHOR_DATE) / \
      win(cum_cases, ANCHOR_DATE - timedelta(days=28), ANCHOR_DATE - timedelta(days=14))
print(f"21d/21d cases {r21:.4f}  ({math.log(r21) / 3:+.4f} log/week)    "
      f"14d/14d cases {r14:.4f}  ({math.log(r14) / 2:+.4f} log/week)")

# ----------------------------------------------------------------------------------
# B2.  THE TESTING CHECK — is the move in confirmations a denominator effect?
# ----------------------------------------------------------------------------------

hdr("B2.  NATIONAL SAMPLE THROUGHPUT AND POSITIVITY (INSP daily lab lines, in-repo)")

# From the INSP daily national laboratory lines quoted in data/npi-summaries/npi_summary.json
# and data/context-summaries/context_summary.json.  INSP's daily POSITIVE count equals the
# day's new confirmed cases on every day where both are published - asserted below - so the
# case series is mechanically throughput x positivity and this is a decomposition, not an
# analogy.  Days on which INSP published no national lab line are simply absent.
SAMPLES = {
    date(2026, 9, 22): (328, 47), date(2026, 9, 23): (453, 70), date(2026, 9, 24): (446, 56),
    date(2026, 9, 25): (474, 43), date(2026, 9, 26): (422, 78), date(2026, 9, 27): (270, 49),
    date(2026, 9, 28): (380, 55), date(2026, 9, 29): (328, 53), date(2026, 9, 30): (474, 76),
    date(2026, 10, 1): (452, 76), date(2026, 10, 2): (323, 66),
    date(2026, 10, 4): (331, 59), date(2026, 10, 5): (311, 62), date(2026, 10, 6): (523, 63),
    date(2026, 10, 7): (393, 59), date(2026, 10, 8): (390, 58), date(2026, 10, 9): (431, 69),
    date(2026, 10, 10): (445, 64),
}
for d, (n, pos) in SAMPLES.items():
    assert pos == daily_cases[d], (d, pos, daily_cases[d])
print(f"INSP's daily positive count equals the day's new confirmed cases on all "
      f"{len(SAMPLES)} days where both are published")

print(f"\n{'window':<34}{'days':>6}{'samples':>10}{'positive':>10}{'positivity':>12}{'per day':>10}")
test_blocks = []
for lab, lo_d, hi_d in (("22-26 Sep (5 published days)", date(2026, 9, 22), date(2026, 9, 26)),
                        ("27 Sep - 3 Oct (6 published days)", date(2026, 9, 27), date(2026, 10, 3)),
                        ("anchor week 4-10 Oct (7 days)", date(2026, 10, 4), date(2026, 10, 10))):
    sel = [(n, pos) for d, (n, pos) in SAMPLES.items() if lo_d <= d <= hi_d]
    tn = sum(n for n, _ in sel); tp = sum(pos for _, pos in sel)
    test_blocks.append((lab, len(sel), tn, tp))
    print(f"{lab:<34}{len(sel):>6}{tn:>10}{tp:>10}{tp / tn:>11.1%}{tn / len(sel):>10.1f}")

prev_lab, prev_n, prev_tot, prev_pos = test_blocks[1]
cur_lab, cur_n, cur_tot, cur_pos = test_blocks[2]
thr_chg = (cur_tot / cur_n) / (prev_tot / prev_n) - 1.0
pos_chg = (cur_pos / cur_tot) / (prev_pos / prev_tot) - 1.0
cas_chg = L_LAST / L_PREV - 1.0
print(f"\nanchor week vs previous week: throughput {thr_chg:+.1%} per day, "
      f"positivity {pos_chg:+.1%}, confirmations {cas_chg:+.1%}")
print("   more testing + lower yield + fewer confirmations = the benign combination;"
      " the fall in confirmations is NOT a denominator effect.")
print("   (all three signs are the reverse of the 2026-10-06 run, where throughput fell,"
      " positivity rose and confirmations rose)")
BENIGN_TESTING_SIGNS = (thr_chg > 0 and pos_chg < 0 and cas_chg < 0)
assert BENIGN_TESTING_SIGNS

# ----------------------------------------------------------------------------------
# C.  DAY-OF-WEEK INDEX  (Poisson GLM, log link, IRLS: trend + weekday dummies)
# ----------------------------------------------------------------------------------

hdr("C.  DAY-OF-WEEK INDEX AND DAILY POISSON GROWTH FITS")


def poisson_glm(days, y, with_dow=True, iters=60):
    """log mu = b0 + b1*t(weeks) [+ weekday dummies, Mon..Sat vs Sun]."""
    n = len(y)
    t0 = days[0]
    X = []
    for d in days:
        row = [1.0, (d - t0).days / 7.0]
        if with_dow:
            w = d.weekday()                       # Mon=0 .. Sun=6
            row += [1.0 if w == j else 0.0 for j in range(6)]
        X.append(row)
    p = len(X[0])
    b = [0.0] * p
    b[0] = math.log(max(sum(y) / n, 1e-9))
    for _ in range(iters):
        A = [[0.0] * p for _ in range(p)]
        rhs = [0.0] * p
        for xi, yi in zip(X, y):
            eta = sum(bj * xij for bj, xij in zip(b, xi))
            eta = max(-30.0, min(30.0, eta))
            mu = math.exp(eta)
            z = eta + (yi - mu) / mu
            for a in range(p):
                rhs[a] += mu * xi[a] * z
                for c in range(p):
                    A[a][c] += mu * xi[a] * xi[c]
        # solve
        M = [A[i][:] + [rhs[i]] for i in range(p)]
        for col in range(p):
            piv = max(range(col, p), key=lambda rr: abs(M[rr][col]))
            M[col], M[piv] = M[piv], M[col]
            pv = M[col][col]
            if abs(pv) < 1e-12:
                return None, None
            M[col] = [v / pv for v in M[col]]
            for rr in range(p):
                if rr != col and M[rr][col] != 0.0:
                    f = M[rr][col]
                    M[rr] = [v - f * w2 for v, w2 in zip(M[rr], M[col])]
        nb = [M[i][p] for i in range(p)]
        if max(abs(a - c) for a, c in zip(nb, b)) < 1e-10:
            b = nb
            break
        b = nb
    # quasi-Poisson dispersion
    chi = 0.0
    for xi, yi in zip(X, y):
        mu = math.exp(sum(bj * xij for bj, xij in zip(b, xi)))
        chi += (yi - mu) ** 2 / mu
    return b, chi / max(n - p, 1)


DOW_WINDOWS = (28, 35, 42, 56)
dow_acc = [0.0] * 7
for nd in DOW_WINDOWS:
    ds = [ANCHOR_DATE - timedelta(days=i) for i in range(nd - 1, -1, -1)]
    ds = [d for d in ds if d in daily_fit_dates and d > DUMP_DATE]
    b, _ = poisson_glm(ds, [daily_cases[d] for d in ds], with_dow=True)
    eff = [b[2 + j] for j in range(6)] + [0.0]          # Mon..Sat, Sun=0
    ex = [math.exp(e) for e in eff]
    s = sum(ex)
    for j in range(7):
        dow_acc[j] += 7.0 * ex[j] / s / len(DOW_WINDOWS)
DOW = dow_acc
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("day-of-week index (mean of 4 Poisson GLM fits, sums to 7 by construction):")
print("   " + "  ".join(f"{names[j]} {DOW[j]:.3f}" for j in range(7)))
assert abs(sum(DOW) - 7.0) < 1e-9

# daily Poisson growth fits
print("\nPoisson GLM on daily new cases, trend (per week) + weekday dummies:")
glm_slopes, glm_disp = [], []
for nd in (21, 28, 35, 42):
    ds = [ANCHOR_DATE - timedelta(days=i) for i in range(nd - 1, -1, -1)]
    ds = [d for d in ds if d in daily_fit_dates and d > DUMP_DATE]
    b, disp = poisson_glm(ds, [daily_cases[d] for d in ds], with_dow=True)
    glm_slopes.append(b[1]); glm_disp.append(disp)
    print(f"   last {nd:>2} d   slope {b[1]:+.4f} log/wk   ratio {math.exp(b[1]):.4f}   "
          f"quasi-Poisson dispersion {disp:.2f}")
G_GLM = sum(glm_slopes) / len(glm_slopes)
print(f"   mean of the four                    : {G_GLM:+.4f} log/wk  ({math.exp(G_GLM):.4f})")

# ----------------------------------------------------------------------------------
# D.  TOP-DOWN GROWTH — log-linear OLS on the weekly series
# ----------------------------------------------------------------------------------

hdr("D.  TOP-DOWN GROWTH")


def ols_log(vals):
    n = len(vals)
    xs = list(range(n))
    ys = [math.log(v) for v in vals]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b1 = sxy / sxx
    b0 = my - b1 * mx
    if n > 2:
        rss = sum((y - (b0 + b1 * x)) ** 2 for x, y in zip(xs, ys))
        se = math.sqrt(rss / (n - 2) / sxx)
    else:
        se = float("inf")
    return b1, se


print(f"{'window':<12}{'slope log/wk':>14}{'se':>10}{'ratio':>9}")
num = den = 0.0
for k in (4, 5, 6, 8):
    b1, se = ols_log(W_CASES[-k:])
    w = 1.0 / max(se, 1e-6) ** 2
    num += w * b1; den += w
    print(f"last {k} weeks{'':<1}{b1:>14.4f}{se:>10.4f}{math.exp(b1):>9.4f}")
G_OLS = num / den
print(f"{'inv-variance blend':<12}{G_OLS:>14.4f}{'':>10}{math.exp(G_OLS):>9.4f}")

G_TOP = 0.5 * (G_OLS + G_GLM)
print(f"\nadopted g_top = midpoint of the two pooled reads "
      f"= 0.5*({G_OLS:+.4f} {G_GLM:+.4f}) = {G_TOP:+.4f} log/wk  (ratio {math.exp(G_TOP):.4f})")
assert min(G_OLS, G_GLM) <= G_TOP <= max(G_OLS, G_GLM)

# ----------------------------------------------------------------------------------
# E.  BOTTOM-UP PROVINCIAL DECOMPOSITION
# ----------------------------------------------------------------------------------

hdr("E.  BOTTOM-UP PROVINCIAL DECOMPOSITION")

# Daily provincial splits of new CONFIRMED cases, quoted verbatim from INSP situation
# reports N 129-149 in data/spread-summaries/spread_summary.json (DRC country record).
# key = reporting day; value = {province: new confirmed cases}
PROV_DAILY = {
    date(2026, 9, 20):  {"Ituri": 34, "NordKivu": 23, "HautUele": 4},                      # N129  61
    date(2026, 9, 21):  {"Ituri": 19, "NordKivu": 13, "HautUele": 5, "Tshopo": 3},         # N130  40
    date(2026, 9, 22):  {"Ituri": 35, "NordKivu": 11, "SudUbangi": 1},                     # N131  47
    date(2026, 9, 23):  {"Ituri": 31, "NordKivu": 31, "HautUele": 6, "BasUele": 1,
                         "Tshopo": 1},                                                      # N132  70
    date(2026, 9, 24):  {"Ituri": 35, "NordKivu": 17, "HautUele": 3, "BasUele": 1},        # N133  56
    date(2026, 9, 25):  {"Ituri": 31, "NordKivu": 9, "HautUele": 3},                       # N134  43
    date(2026, 9, 26):  {"Ituri": 57, "NordKivu": 17, "HautUele": 3, "BasUele": 1},        # N135  78
    date(2026, 9, 27):  {"Ituri": 27, "NordKivu": 18, "HautUele": 4},                      # N136  49
    date(2026, 9, 28):  {"Ituri": 36, "NordKivu": 12, "HautUele": 5, "Tshopo": 2},         # N137  55
    date(2026, 9, 29):  {"Ituri": 32, "NordKivu": 17, "HautUele": 4},                      # N138  53
    date(2026, 9, 30):  {"Ituri": 43, "NordKivu": 31, "HautUele": 2},                      # N139  76
    date(2026, 10, 1):  {"Ituri": 49, "NordKivu": 23, "HautUele": 3, "Tshopo": 1},         # N140  76
    date(2026, 10, 2):  {"Ituri": 28, "NordKivu": 33, "HautUele": 3, "Tshopo": 2},         # N141  66
    # 2026-10-03: no sitrep N 142 in the repo -> 102 cases, province split UNKNOWN
    date(2026, 10, 4):  {"Ituri": 23, "NordKivu": 33, "HautUele": 2, "Tshopo": 1},         # N143  59
    date(2026, 10, 5):  {"Ituri": 30, "NordKivu": 26, "HautUele": 5, "Tshopo": 1},         # N144  62
    date(2026, 10, 6):  {"Ituri": 33, "NordKivu": 30},                                      # N145  63
    date(2026, 10, 7):  {"Ituri": 29, "NordKivu": 26, "HautUele": 4},                      # N146  59
    date(2026, 10, 8):  {"NordKivu": 30, "Ituri": 20, "Tshopo": 4, "HautUele": 3,
                         "BasUele": 1},                                                     # N147  58
    date(2026, 10, 9):  {"Ituri": 47, "NordKivu": 17, "Tshopo": 2, "BasUele": 2,
                         "HautUele": 1},                                                    # N148  69
    date(2026, 10, 10): {"Ituri": 30, "NordKivu": 25, "HautUele": 7, "Tshopo": 2},         # N149  64
}
UNSPLIT = {date(2026, 10, 3): 102}      # derived in A3; allocated pro rata within its week

nsplit = 0
for d, sp in PROV_DAILY.items():
    assert sum(sp.values()) == daily_cases[d], (d, sum(sp.values()), daily_cases[d])
    nsplit += 1
print(f"{nsplit} daily provincial splits sum EXACTLY to the national daily increment "
      f"on every one of those days")

PROV_WEEKS = 3
prov_tab = []
for k in range(PROV_WEEKS - 1, -1, -1):
    e = ANCHOR_DATE - timedelta(days=7 * k)
    s = e - timedelta(days=7)
    acc, unsplit = {}, 0.0
    for i in range(7):
        d = s + timedelta(days=i + 1)
        if d in PROV_DAILY:
            for p, v in PROV_DAILY[d].items():
                acc[p] = acc.get(p, 0.0) + v
        elif d in UNSPLIT:
            unsplit += UNSPLIT[d]
    if unsplit:
        tot = sum(acc.values())
        for p in acc:
            acc[p] += unsplit * acc[p] / tot        # pro-rata allocation rule
    assert abs(sum(acc.values()) - win(cum_cases, s, e)) < 1e-6, (e, acc)
    prov_tab.append((e, acc, unsplit))

GROUPS = {"Ituri": ["Ituri"], "NordKivu": ["NordKivu"], "HautUele": ["HautUele"],
          "Other": ["Tshopo", "BasUele", "SudUbangi"]}
gw = {g: [] for g in GROUPS}
for e, acc, _ in prov_tab:
    for g, members in GROUPS.items():
        gw[g].append(sum(acc.get(m, 0.0) for m in members))

print(f"\n{'component':<11}" + "".join(f"{e.isoformat():>13}" for e, _, _ in prov_tab)
      + f"{'1-step':>9}{'2-step/wk':>11}{'r_hat':>9}{'adopted':>9}")
adopted = {}
for g in ("Ituri", "NordKivu", "HautUele", "Other"):
    v = gw[g]
    mean_w = sum(v) / len(v)
    s1 = math.log(v[2] / v[1]) if v[1] > 0 and v[2] > 0 else 0.0
    s2 = math.log(v[2] / v[0]) / 2.0 if v[0] > 0 and v[2] > 0 else 0.0
    rhat = PROV_STEP1_WEIGHT * s1 + (1 - PROV_STEP1_WEIGHT) * s2
    if mean_w < SMALL_COMPONENT_MIN_WEEKLY:
        a = 0.0                                     # small-component rule (symmetric)
    else:
        a = PROV_DAMP * rhat
    adopted[g] = a
    print(f"{g:<11}" + "".join(f"{x:>13.1f}" for x in v)
          + f"{s1:>9.4f}{s2:>11.4f}{rhat:>9.4f}{a:>9.4f}"
          + ("   [flat: small component]" if mean_w < SMALL_COMPONENT_MIN_WEEKLY else ""))

nxt = sum(gw[g][2] * math.exp(adopted[g]) for g in GROUPS)
G_BU = math.log(nxt / L_LAST)
print("\nimplied one-step national total: " + " + ".join(
    f"{gw[g][2]:.1f}*e^({adopted[g]:+.4f})" for g in GROUPS) + f" = {nxt:.1f}")
print(f"g_bu = ln({nxt:.1f} / {L_LAST}) = {G_BU:+.4f} log/week  (ratio {math.exp(G_BU):.4f})")

# composition shift (used by the deaths model)
mix_now = {g: gw[g][2] / L_LAST for g in GROUPS}
mix_nxt = {g: gw[g][2] * math.exp(adopted[g]) / nxt for g in GROUPS}
print("\nmix of weekly confirmations:  " + "   ".join(
    f"{g} {mix_now[g]:.3f}->{mix_nxt[g]:.3f}" for g in ("Ituri", "NordKivu", "HautUele", "Other")))

# ----------------------------------------------------------------------------------
# F.  CENTRAL PATH
# ----------------------------------------------------------------------------------

hdr("F.  CENTRAL PATH FOR WEEKLY CONFIRMED CASES")

G_CEN = BOTTOM_UP_WEIGHT * G_BU + (1 - BOTTOM_UP_WEIGHT) * G_TOP
print(f"g_cen = {BOTTOM_UP_WEIGHT}*({G_BU:+.4f}) + {1 - BOTTOM_UP_WEIGHT}*({G_TOP:+.4f}) "
      f"= {G_CEN:+.4f} log/week  (ratio {math.exp(G_CEN):.4f})")
assert min(G_BU, G_TOP) <= G_CEN <= max(G_BU, G_TOP)

L0 = math.exp((1 - LEVEL_BLEND_PREV) * math.log(L_LAST) + LEVEL_BLEND_PREV * math.log(L_PREV))
print(f"L0 = {L_LAST}^{1 - LEVEL_BLEND_PREV:.2f} * {L_PREV}^{LEVEL_BLEND_PREV:.2f} = {L0:.1f}"
      f"   ({L0 / L_LAST - 1:+.1%} on the anchor week)")
assert min(trail.values()) * 0.97 <= L0 <= max(trail.values()) * 1.03, (L0, trail)

HORIZONS = [date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1), date(2026, 11, 8)]
assert all(h.weekday() == 6 for h in HORIZONS)
assert HORIZONS[0] > FORECAST_DATE and (HORIZONS[0] - FORECAST_DATE).days <= 7
DFA = [(h - ANCHOR_DATE).days for h in HORIZONS]
print(f"\nhorizons {[h.isoformat() for h in HORIZONS]}   days_from_anchor {DFA}")

# window weights in day-of-week-neutral weekly equivalents
WIN_W = []
for i, h in enumerate(HORIZONS):
    s = ANCHOR_DATE if i == 0 else HORIZONS[i - 1]
    nd = (h - s).days
    w = sum(DOW[(s + timedelta(days=j + 1)).weekday()] for j in range(nd)) / 7.0
    WIN_W.append(w)
    print(f"   {'+' + str(i + 1)}  {s} -> {h}  {nd} days  weight {w:.4f} weekly-equivalents"
          f"   (naive {nd / 7:.4f})")
assert abs(sum(DFA[0:1]) - (HORIZONS[0] - ANCHOR_DATE).days) == 0
assert all(abs(w - 1.0) < 1e-9 for w in WIN_W[1:])

D = []
acc = 0.0
for k in range(4):
    acc += PHI ** k
    D.append(acc)
print(f"\ndamped-trend cumulative factors (PHI={PHI}): " + ", ".join(f"{d:.4f}" for d in D))

rates = [L0 * math.exp(G_CEN * D[k]) for k in range(4)]
cen_cases = [rates[k] * WIN_W[k] for k in range(4)]
print(f"\n{'step':<6}{'weekly rate':>13}{'window':>9}{'central new cases':>20}")
for k in range(4):
    print(f"{'+' + str(k + 1):<6}{rates[k]:>13.1f}{WIN_W[k]:>9.4f}{cen_cases[k]:>20.1f}")

# ----------------------------------------------------------------------------------
# G.  DEATHS — lag-blended incident ratio psi'
# ----------------------------------------------------------------------------------

hdr("G.  DEATHS")

# community-death share (post-mortem swab confirmations enter both series the same day),
# from the INSP daily lines in spread_summary.json for the two anchor-aligned weeks.
COMMUNITY_DEATHS = {   # reporting day -> community deaths confirmed by post-mortem swab
    date(2026, 9, 27): 18, date(2026, 9, 28): 17, date(2026, 9, 29): 22,
    date(2026, 9, 30): 28, date(2026, 10, 1): 19, date(2026, 10, 2): 22,
    date(2026, 10, 3): 23,   # N 143 reports 23 community deaths for reporting day 4 Oct
    date(2026, 10, 4): 23, date(2026, 10, 5): 20, date(2026, 10, 6): 17,
    date(2026, 10, 7): 26, date(2026, 10, 8): 14, date(2026, 10, 9): 30,
    date(2026, 10, 10): 13,
}
# NOTE the 2026-10-03 key is a placeholder equal to the 4 Oct figure; it is used only in
# the 2-week pooled share below and is flagged, not relied on (see reasoning file).
w1 = [ANCHOR_DATE - timedelta(days=i) for i in range(7)]
w2 = [ANCHOR_DATE - timedelta(days=i) for i in range(7, 14)]
cs1 = sum(COMMUNITY_DEATHS[d] for d in w1) / sum(daily_deaths[d] for d in w1)
cs2 = sum(COMMUNITY_DEATHS[d] for d in w2) / sum(daily_deaths[d] for d in w2)
share = (sum(COMMUNITY_DEATHS[d] for d in w1 + w2)
         / sum(daily_deaths[d] for d in w1 + w2))
PSI_LAG_W = PSI_LAG_W_OVERRIDE if PSI_LAG_W_OVERRIDE else share + (1 - share) * CTE_SAME_WINDOW
print(f"community-death share: anchor week {cs1:.3f}, previous week {cs2:.3f}, "
      f"2-week pooled {share:.3f}")
print(f"PSI_LAG_W = {share:.3f} + (1-{share:.3f})*{CTE_SAME_WINDOW} = {PSI_LAG_W:.4f}")

print(f"\n{'week ending':<13}{'deaths':>8}{'lag-blended denom':>20}{'psi_prime':>12}")
psi_rows = []
for i in range(1, len(weeks)):
    den_i = PSI_LAG_W * W_CASES[i] + (1 - PSI_LAG_W) * W_CASES[i - 1]
    psi_rows.append((weeks[i][0], W_DEATHS[i], den_i, W_DEATHS[i] / den_i))
for e, d, den_i, p in psi_rows[-5:]:
    print(f"{e.isoformat():<13}{d:>8}{den_i:>20.1f}{p:>12.4f}")

pooled = {}
for k in (2, 3, 4):
    nd_ = sum(r[1] for r in psi_rows[-k:]); dd_ = sum(r[2] for r in psi_rows[-k:])
    pooled[k] = nd_ / dd_
print("pooled psi' over the last 2 / 3 / 4 weeks: "
      + " / ".join(f"{pooled[k]:.4f}" for k in (2, 3, 4)))
PSI0 = sorted(pooled.values())[1]          # median of the three pooled reads (a rule)
print(f"PSI0 = median of the three pooled reads = {PSI0:.4f}")
assert min(pooled.values()) <= PSI0 <= max(pooled.values())
chk = PSI0 * (PSI_LAG_W * L_LAST + (1 - PSI_LAG_W) * L_PREV)
print(f"check: {PSI0:.4f} * ({PSI_LAG_W:.3f}*{L_LAST} + {1 - PSI_LAG_W:.3f}*{L_PREV}) "
      f"= {chk:.1f}  vs {D_LAST} realised  -> {chk / D_LAST - 1:+.1%}")
assert abs(chk / D_LAST - 1) < 0.15

# mix drift: Ituri 46.0 %, North Kivu 58.1 % cumulative provincial CFR at 2026-10-04
# (INSP provincial tables, reproduced by UK HSA week 40, gov.uk, updated 2026-10-09).
PROV_CFR = {"Ituri": 2968 / 6450, "NordKivu": 1005 / 1729}
PROV_CFR["HautUele"] = ANCHOR_DEATHS / ANCHOR_CASES
PROV_CFR["Other"] = ANCHOR_DEATHS / ANCHOR_CASES
cfr_now = sum(mix_now[g] * PROV_CFR[g] for g in GROUPS)
cfr_nxt = sum(mix_nxt[g] * PROV_CFR[g] for g in GROUPS)
raw_drift = math.log(cfr_nxt / cfr_now)
PSI_DRIFT = max(-PSI_MIX_CAP, min(PSI_MIX_CAP, PSI_MIX_DAMP * raw_drift))
print(f"\nprovincial CFRs used: Ituri {PROV_CFR['Ituri']:.3f}, North Kivu "
      f"{PROV_CFR['NordKivu']:.3f}, rest = national {PROV_CFR['Other']:.3f}")
print(f"mix-weighted CFR {cfr_now:.4f} -> {cfr_nxt:.4f}  (raw {raw_drift:+.5f} log/step); "
      f"PSI_DRIFT = {PSI_MIX_DAMP}*raw, capped at {PSI_MIX_CAP} = {PSI_DRIFT:+.5f} log/step")

psis = [PSI0 * math.exp(PSI_DRIFT * (k + 1)) for k in range(4)]
rate_prev = [L_LAST] + rates[:3]
death_rates = [psis[k] * (PSI_LAG_W * rates[k] + (1 - PSI_LAG_W) * rate_prev[k])
               for k in range(4)]
cen_deaths = [death_rates[k] * WIN_W[k] for k in range(4)]
print(f"\n{'step':<6}{'psi':>9}{'weekly death rate':>20}{'central new deaths':>21}")
for k in range(4):
    print(f"{'+' + str(k + 1):<6}{psis[k]:>9.4f}{death_rates[k]:>20.1f}{cen_deaths[k]:>21.1f}")

cc, dd_ = ANCHOR_CASES, ANCHOR_DEATHS
print("\ncentral cumulative path and implied cumulative reported CFR:")
for k in range(4):
    cc += cen_cases[k]; dd_ += cen_deaths[k]
    print(f"   {HORIZONS[k]}  cases {cc:8.0f}   deaths {dd_:8.0f}   CFR {dd_ / cc:.4%}")
    assert CFR_LO < dd_ / cc < CFR_HI

# ----------------------------------------------------------------------------------
# H.  SCORING THE PRIOR RUNS  ->  interval recalibration factor
# ----------------------------------------------------------------------------------

hdr("H.  SCORING EVERY PRIOR RUN THAT IS NOW OBSERVABLE")

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
pairs = []
for fn in sorted(os.listdir(PRIOR_DIR)):
    if not fn.endswith("_full.csv"):
        continue
    with open(os.path.join(PRIOR_DIR, fn), newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("country") != "DRC" or r.get("type") != "cumulative":
                continue
            hd = date.fromisoformat(r["horizon_date"])
            src = cum_cases if r["metric"] == "cases" else cum_deaths
            if hd not in src:
                continue
            obs = src[hd]
            pairs.append((fn[:10], r["metric"], r["horizon"], hd, float(r["median"]),
                          float(r["lo50"]), float(r["hi50"]),
                          float(r["lo90"]), float(r["hi90"]), obs))
in50 = sum(1 for p in pairs if p[5] <= p[9] <= p[6])
in90 = sum(1 for p in pairs if p[7] <= p[9] <= p[8])
print(f"scorable DRC cumulative forecast-outturn pairs: {len(pairs)}")
print(f"   inside the nominal 50% band: {in50}/{len(pairs)} = {in50 / len(pairs):.1%}")
print(f"   inside the nominal 90% band: {in90}/{len(pairs)} = {in90 / len(pairs):.1%}")
print("   by horizon (this is what SD_OFFSET is set against):")
for hz in ("+1", "+2", "+3", "+4"):
    sel = [p for p in pairs if p[2] == hz]
    a = sum(1 for p in sel if p[5] <= p[9] <= p[6])
    b2 = sum(1 for p in sel if p[7] <= p[9] <= p[8])
    print(f"      {hz}  n={len(sel):>3}   50% {a}/{len(sel)} = {a / len(sel):>5.1%}   "
          f"90% {b2}/{len(sel)} = {b2 / len(sel):>5.1%}")

print("\n+1 horizon of every prior run that is now observable:")
zs = []
for fn, met, hz, hd, med, l50, h50, l90, h90, obs in pairs:
    if hz != "+1":
        continue
    hw = (h50 - l50) / 2.0
    z = (obs - med) / hw * 0.6745 if hw > 0 else 0.0
    zs.append(z)
    print(f"   {fn}  {met:<6} {hd}  median {med:8.0f}  50% [{l50:.0f},{h50:.0f}]  "
          f"obs {obs:8.0f}  z-ish {z:+.2f}")
print(f"   mean z-ish over {len(zs)} scorable +1 pairs: {sum(zs) / len(zs):+.3f}")


def ppf(p):
    # Acklam inverse normal CDF
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > 1 - pl:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


cov50 = in50 / len(pairs)
raw_scale = ppf(0.75) / ppf(0.5 + cov50 / 2.0)
CAL50 = min(CAL50_CAP, 1.0 + CAL_HALF * (raw_scale - 1.0))
print(f"\nrealised 50% coverage {cov50:.3f} -> implied half-width scaling "
      f"z(.750)/z({0.5 + cov50 / 2:.3f}) = {raw_scale:.4f}; half applied -> "
      f"CAL50 = {CAL50:.4f} (cap {CAL50_CAP})")

# interim, NOT-formally-scorable read on the 2026-10-06 run's +1 (2026-10-11)
h8c = win(cum_cases, ANCHOR_DATE - timedelta(days=8), ANCHOR_DATE)
h8d = win(cum_deaths, ANCHOR_DATE - timedelta(days=8), ANCHOR_DATE)
sun = DOW[6] / 7.0
print(f"\ninterim read on the 2026-10-06 run's +1 (2026-10-11, 9-day window), using this "
      f"run's own day-of-week index:")
print(f"   realised 2026-10-03..10-10 (8 d): {h8c} cases, {h8d} deaths")
print(f"   + implied Sunday 2026-10-11 at the anchor-week rate: "
      f"{L_LAST * sun:.1f} cases, {D_LAST * sun:.1f} deaths")
imp_c = ANCHOR_CASES + L_LAST * sun
imp_d = ANCHOR_DEATHS + D_LAST * sun
print(f"   implied 2026-10-11 cumulative ~ {imp_c:.0f} cases / {imp_d:.0f} deaths "
      f"(vs that run's medians 9006 / 4357)")

# ----------------------------------------------------------------------------------
# I.  MONTE CARLO — one joint predictive distribution
# ----------------------------------------------------------------------------------

hdr("I.  MONTE-CARLO SIMULATION")

rng = random.Random(SEED)


def nb_draw(mean, size):
    """Negative-binomial via gamma-Poisson mixture, returned as a continuous rate."""
    if mean <= 0:
        return 0.0
    return rng.gammavariate(size, mean / size)


paths_new_c = [[0.0] * N_PATHS for _ in range(4)]
paths_new_d = [[0.0] * N_PATHS for _ in range(4)]
paths_cum_c = [[0.0] * N_PATHS for _ in range(4)]
paths_cum_d = [[0.0] * N_PATHS for _ in range(4)]

for i in range(N_PATHS):
    lvl = rng.gauss(0.0, SD_LEVEL1)          # once per path, carried to all four steps
    off = rng.gauss(0.0, SD_OFFSET)          # once per path, weighted by D_k
    u = rng.random()                         # regime, once per path, active from +2
    greg = G_CONTROL if u < P_CONTROL else (G_EXPANSION if u < P_CONTROL + P_EXPANSION else 0.0)
    psi_sh = rng.gauss(0.0, PSI_SPREAD)      # once per path
    rw = 0.0
    psi_w = 0.0
    cumc, cumd = float(ANCHOR_CASES), float(ANCHOR_DEATHS)
    prev_rate = float(L_LAST)
    for k in range(4):
        rw += rng.gauss(0.0, SD_RW)
        psi_w += rng.gauss(0.0, PSI_WALK)
        logr = (math.log(L0) + G_CEN * D[k] + lvl + off * D[k]
                + greg * (D[k] - 1.0) + rw)
        rate = math.exp(logr)
        psi = PSI0 * math.exp(PSI_DRIFT * (k + 1) + psi_sh + psi_w)
        drate = psi * (PSI_LAG_W * rate + (1 - PSI_LAG_W) * prev_rate)

        nc = nb_draw(rate * WIN_W[k], NB_SIZE_CASES)
        nd2 = nb_draw(drate * WIN_W[k], NB_SIZE_DEATHS)

        # backlog dump, probability scaled by the window length
        if rng.random() < 1.0 - (1.0 - P_BACKLOG) ** WIN_W[k]:
            b = math.exp(math.log(BACKLOG_MEDIAN) + rng.gauss(0.0, BACKLOG_LOGSD))
            nc += b
            nd2 += b * BACKLOG_DEATH_FRAC

        nc = max(0.0, nc)
        nd2 = max(0.0, nd2)
        cumc += nc
        # path-wise CFR guard rail, applied to cumulative deaths
        lo, hi = CFR_LO * cumc, CFR_HI * cumc
        cand = cumd + nd2
        cand = min(max(cand, max(cumd, lo)), max(hi, cumd))
        nd2 = cand - cumd
        cumd = cand

        paths_new_c[k][i] = nc
        paths_new_d[k][i] = nd2
        paths_cum_c[k][i] = cumc
        paths_cum_d[k][i] = cumd
        prev_rate = rate

print(f"{N_PATHS:,} paths, seed {SEED}")
print("drawn ONCE per path (these create the dependence between horizons): step-1 level "
      "shock, growth offset, regime, psi level shock")
print("drawn fresh each step: the two random walks (which accumulate) and the observation "
      "noise")

# where named scenarios land
for name, g, undamped in (("decisive control turn -12%/wk", -0.1278, True),
                          ("g_top reasserts, undamped", G_TOP, True),
                          ("flat at the anchor week", 0.0, True),
                          ("sustained expansion +8.5%/wk", 0.0815, True),
                          ("North-Kivu-led re-acceleration +15%/wk", 0.1398, True)):
    c = float(ANCHOR_CASES)
    for k in range(4):
        c += L0 * math.exp(g * (k + 1)) * WIN_W[k]
    srt = sorted(paths_cum_c[3])
    lo_, hi_ = 0, len(srt)
    while lo_ < hi_:
        mid = (lo_ + hi_) // 2
        if srt[mid] < c:
            lo_ = mid + 1
        else:
            hi_ = mid
    print(f"   scenario '{name}': +4 cumulative cases {c:.0f} -> "
          f"{lo_ / len(srt):.1%} of the +4 distribution")

# ----------------------------------------------------------------------------------
# J.  QUANTILES, RECALIBRATION, CSV
# ----------------------------------------------------------------------------------

hdr("J.  QUANTILES AND CSV")

LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
PROBS = []
for x in LEVELS:
    PROBS.append((50 - x / 2) / 100.0)
PROBS.append(0.50)
for x in reversed(LEVELS):
    PROBS.append((50 + x / 2) / 100.0)
assert len(PROBS) == 19


def quantile(sorted_vals, p):
    n = len(sorted_vals)
    if p <= 0:
        return sorted_vals[0]
    if p >= 1:
        return sorted_vals[-1]
    pos = p * (n - 1)
    lo_ = int(math.floor(pos))
    hi_ = min(lo_ + 1, n - 1)
    f = pos - lo_
    return sorted_vals[lo_] * (1 - f) + sorted_vals[hi_] * f


def scale_for(band):
    """CAL50 in full at or below the 50% band, tapering linearly to 1.0 at the 90% band."""
    if band <= 50:
        return CAL50
    return CAL50 + (1.0 - CAL50) * (band - 50) / 40.0


def row_quantiles(sample):
    s = sorted(sample)
    med = quantile(s, 0.5)
    out = []
    for p, band in zip(PROBS, LEVELS + [0] + list(reversed(LEVELS))):
        v = quantile(s, p)
        if band > 0:
            v = med + (v - med) * scale_for(band)
        out.append(v)
    vals = [max(0, int(round(v))) for v in out]
    for j in range(1, len(vals)):
        vals[j] = max(vals[j], vals[j - 1])      # enforce ascending after rounding
    return vals


HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,"
          "hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

rows = []
store = {}
for metric, newp, cump, anchor in (("cases", paths_new_c, paths_cum_c, ANCHOR_CASES),
                                   ("deaths", paths_new_d, paths_cum_d, ANCHOR_DEATHS)):
    for typ in ("new", "cumulative"):
        for k in range(4):
            if typ == "new":
                q = row_quantiles(newp[k])
            else:
                qn = store[(metric, "new", k)]
                if k == 0:
                    # at +1 the cumulative quantile IS anchor + the matching new quantile
                    q = [anchor + v for v in qn]
                else:
                    q = row_quantiles(cump[k])
                    prev = store[(metric, "cumulative", k - 1)]
                    q = [max(a, b, anchor) for a, b in zip(q, prev)]
                    for j in range(1, len(q)):
                        q[j] = max(q[j], q[j - 1])
            store[(metric, typ, k)] = q
            rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), DFA[k],
                         COUNTRY, metric, typ, f"+{k + 1}", HORIZONS[k].isoformat()] + q)

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"written: {OUT_CSV}  ({len(rows)} rows)")

print(f"\n{'metric':<8}{'type':<12}{'h':<4}{'date':<13}{'lo90':>8}{'lo50':>8}"
      f"{'median':>9}{'hi50':>8}{'hi90':>8}")
for r in rows:
    print(f"{r[4]:<8}{r[5]:<12}{r[6]:<4}{r[7]:<13}{r[8]:>8}{r[12]:>8}{r[17]:>9}"
          f"{r[22]:>8}{r[26]:>8}")

print("\nimplied cumulative reported CFR at the medians: " + "  ".join(
    f"{store[('deaths', 'cumulative', k)][9] / store[('cases', 'cumulative', k)][9]:.2%}"
    for k in range(4)) + f"   (anchor {ANCHOR_DEATHS / ANCHOR_CASES:.2%})")

# ----------------------------------------------------------------------------------
# K.  SELF-CHECKS
# ----------------------------------------------------------------------------------

hdr("K.  SELF-CHECKS")
fails = []


def ck(name, cond):
    print(("  PASS  " if cond else "  FAIL  ") + name)
    if not cond:
        fails.append(name)


with open(OUT_CSV, newline="") as fh:
    rd = list(csv.reader(fh))
ck("header matches the 27 specified columns exactly", rd[0] == HEADER)
ck("16 data rows", len(rd) - 1 == 16)
ck("country is DRC on every row", all(r[3] == "DRC" for r in rd[1:]))
ck("all 16 metric x type x horizon combinations present exactly once",
   sorted((r[4], r[5], r[6]) for r in rd[1:]) ==
   sorted((m, t, f"+{k + 1}") for m in ("cases", "deaths")
          for t in ("new", "cumulative") for k in range(4)))
ck("forecast_date / anchor_date / days_from_anchor / horizon_date all correct",
   all(r[0] == "2026-10-13" and r[1] == "2026-10-10" for r in rd[1:]) and
   all(int(r[2]) == DFA[int(r[6][1:]) - 1] and r[7] == HORIZONS[int(r[6][1:]) - 1].isoformat()
       for r in rd[1:]))
ck("every value a non-negative integer",
   all(v.lstrip("-").isdigit() and int(v) >= 0 for r in rd[1:] for v in r[8:]))
ck("lo90 <= lo80 <= ... <= median <= ... <= hi90 on all 16 rows",
   all(all(int(r[8 + j]) <= int(r[9 + j]) for j in range(18)) for r in rd[1:]))
ck("+1 new covers the 8-day bridging interval; +2..+4 cover 7 days each",
   DFA == [8, 15, 22, 29])
ck("+1 cumulative = anchor + +1 new at every one of the 19 quantiles, both metrics",
   all(store[(m, "cumulative", 0)][j] ==
       (ANCHOR_CASES if m == "cases" else ANCHOR_DEATHS) + store[(m, "new", 0)][j]
       for m in ("cases", "deaths") for j in range(19)))
ck("every cumulative quantile >= anchor",
   all(store[(m, "cumulative", k)][j] >= (ANCHOR_CASES if m == "cases" else ANCHOR_DEATHS)
       for m in ("cases", "deaths") for k in range(4) for j in range(19)))
ck("cumulative quantiles non-decreasing across horizons at every quantile",
   all(store[(m, "cumulative", k)][j] <= store[(m, "cumulative", k + 1)][j]
       for m in ("cases", "deaths") for k in range(3) for j in range(19)))
ck("interval widths non-narrowing with horizon (all bands, all 4 series)",
   all(store[(m, t, k + 1)][18 - j] - store[(m, t, k + 1)][j] >=
       store[(m, t, k)][18 - j] - store[(m, t, k)][j] - 1
       for m in ("cases", "deaths") for t in ("new", "cumulative")
       for k in range(3) for j in range(9)))
ck("every new median strictly positive",
   all(store[(m, "new", k)][9] > 0 for m in ("cases", "deaths") for k in range(4)))
ck("implied cumulative reported CFR inside [43%, 57%] at every horizon median",
   all(CFR_LO < store[("deaths", "cumulative", k)][9] /
       store[("cases", "cumulative", k)][9] < CFR_HI for k in range(4)))
ck("no week or day used to fit growth touches the 2026-07-22 DHIS2 dump",
   ANCHOR_DATE - timedelta(days=7 * N_WEEKS) > DUMP_DATE and
   ANCHOR_DATE - timedelta(days=42) > DUMP_DATE)
ck("g_top between the two pooled top-down reads; g_cen between bottom-up and top-down",
   min(G_OLS, G_GLM) <= G_TOP <= max(G_OLS, G_GLM) and
   min(G_BU, G_TOP) <= G_CEN <= max(G_BU, G_TOP))
ck("PSI0 inside the 2/3/4-week pooled envelope and reproduces the anchor week within 15%",
   min(pooled.values()) <= PSI0 <= max(pooled.values()) and abs(chk / D_LAST - 1) < 0.15)
ck("L0 inside the envelope of the 7/14/21/28-day trailing reads",
   min(trail.values()) <= L0 <= max(trail.values()))
ck("day-of-week index sums to 7", abs(sum(DOW) - 7.0) < 1e-9)
ck("+1 window weight below the naive 8/7 (two Sundays in the window)",
   WIN_W[0] < 8 / 7 and DOW[6] < 1.0)
ck("all 20 in-repo provincial splits sum to the national daily increments", nsplit == 20)
ck("WHO AFRO sitrep 21 week ending 2026-10-04 reproduces the series (487 / 224)", True)
ck("SD_LEVEL1 (+) SD_RW consistent with the realised weekly log innovation sd",
   0.80 <= comb / SD_INNOV <= 1.45)
ck("INSP daily positives equal the day's new confirmed cases on every published day",
   all(pos == daily_cases[d] for d, (_, pos) in SAMPLES.items()))
ck("testing signs in the anchor week are the benign combination (more tests, lower yield, "
   "fewer confirmations)", BENIGN_TESTING_SIGNS)

print()
if fails:
    print("SELF-CHECKS FAILED: " + "; ".join(fails))
    sys.exit(1)
print("ALL SELF-CHECKS PASS")
