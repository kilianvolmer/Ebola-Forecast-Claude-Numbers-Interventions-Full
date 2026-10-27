#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
DRC 2026 Bundibugyo virus disease (BDBV) outbreak
REPORTED CONFIRMED CASE AND DEATH NUMBER FORECAST  --  run of 2026-10-27
=============================================================================

Produces  forecasts/numbers/2026-10-27_full.csv  (16 rows + header) and prints
the whole derivation.  Deterministic: pure standard library, no network, fixed
seed.  Re-running reproduces the CSV byte-for-byte.

TARGET
    Reported, laboratory-CONFIRMED national cumulative cases and deaths
    (`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`
    in data/processed/DRC_numerical_data_daily.csv) and the increments between
    horizons, as they will appear in INSP reporting.  DRC only.
    This forecasts REPORTED COUNTS ONLY -- not true epidemic size, not the
    timing of a curve-shape change, not spillover, not under-ascertainment.

FRAME (pipeline runtime contract, supplied verbatim by the orchestrator)
    forecast_date      2026-10-27 (Tuesday)
    information cutoff 2026-10-27T00:00Z
    anchor_date        2026-10-24 (Saturday) -- latest date in the reference
                       series carrying cumulative confirmed cases/deaths
    anchors            9964 confirmed cases / 4841 confirmed deaths
    horizons +1..+4    2026-11-01, 2026-11-08, 2026-11-15, 2026-11-22
    days_from_anchor   8, 15, 22, 29
                       -> the +1 bridging interval spans EIGHT days
                          (2026-10-25 .. 2026-11-01 inclusive), the +2..+4
                          windows seven days each.  The whole forecast is
                          therefore built on a DAILY intensity lambda(d) and
                          summed over each window, so unequal windows need no
                          ad-hoc weighting anywhere.

STRUCTURE
    section A  anchor and the reference series
    section B  in-repo INSP daily tables (provincial splits, community-vs-CTE
               deaths, laboratory throughput) transcribed from the summaries
    section P  every judgement call, as a named parameter with its evidence
    section 1  weekly series + reporting-artifact checks
    section 2  top-down growth (weekly OLS over several windows + daily
               Poisson GLM with day-of-week effects)
    section 3  bottom-up growth (provincial decomposition)
    section 4  testing-denominator decomposition (throughput x positivity)
    section 5  WHO 21-day aggregate growth read
    section 6  deaths: community/CTE lag weight, psi level + damped trend,
               provincial-mix drift
    section 7  scoring of every prior run -> empirical recalibration
    section 8  Monte-Carlo simulation (one joint predictive distribution)
    section 9  quantiles, self-checks, CSV write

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
OUTCSV = os.path.join(OUTDIR, "2026-10-27_full.csv")

FORECAST_DATE = date(2026, 10, 27)
CUTOFF = date(2026, 10, 27)          # information cutoff 2026-10-27T00:00Z
SEED = 20261027
NPATH = 150000


def hr(t=""):
    print()
    print("=" * 78)
    if t:
        print(t)
        print("=" * 78)


# =============================================================================
# SECTION A -- the reference series and the anchor
# =============================================================================
hr("A.  REFERENCE SERIES AND ANCHOR")

rows = []
with open(SERIES, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        d = date.fromisoformat(r["date"])
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        iso = r["national_suspected_cases_in_isolation"].strip()
        rows.append((d,
                     int(c) if c else None,
                     int(k) if k else None,
                     int(iso) if iso else None))
rows.sort()

CUM_C = {d: c for d, c, k, i in rows if c is not None}
CUM_D = {d: k for d, c, k, i in rows if k is not None}
ISO = {d: i for d, c, k, i in rows if i is not None}

cand = [d for d in sorted(set(CUM_C) | set(CUM_D)) if d <= CUTOFF]
anchor_date = cand[-1]
ANCHOR_C = CUM_C[anchor_date]
ANCHOR_D = CUM_D[anchor_date]

# The orchestrator supplied the frame verbatim; assert that the repository
# reproduces it, so the run fails loudly if the series ever moves under us.
assert anchor_date == date(2026, 10, 24), anchor_date
assert ANCHOR_C == 9964 and ANCHOR_D == 4841, (ANCHOR_C, ANCHOR_D)
assert max(CUM_C) == anchor_date and max(CUM_D) == anchor_date

print("series file        ", os.path.relpath(SERIES, ROOT))
print("rows               ", len(rows), "   first", rows[0][0], "  last", rows[-1][0])
print("anchor_date        ", anchor_date, "(Saturday)")
print("anchor cases       ", ANCHOR_C)
print("anchor deaths      ", ANCHOR_D)
print("cumulative CFR     %.4f %%" % (100.0 * ANCHOR_D / ANCHOR_C))

HORIZONS = [date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 15), date(2026, 11, 22)]
DAYS = [(h - anchor_date).days for h in HORIZONS]
assert DAYS == [8, 15, 22, 29], DAYS
# window k covers days WSTART[k] .. DAYS[k] inclusive, counted from anchor_date
WSTART = [1] + [DAYS[i] + 1 for i in range(3)]
print("horizons           ", ", ".join(str(h) for h in HORIZONS))
print("days_from_anchor   ", DAYS)
print("window day-spans   ", [(WSTART[k], DAYS[k], DAYS[k] - WSTART[k] + 1) for k in range(4)])

# missing days inside the series
allday = [rows[0][0] + timedelta(days=i) for i in range((rows[-1][0] - rows[0][0]).days + 1)]
present = {d for d, c, k, i in rows if c is not None}
GAPS = [d for d in allday if d >= date(2026, 9, 1) and d not in present]
print("gaps since 2026-09-01:", ", ".join(str(g) for g in GAPS) or "none")


# =============================================================================
# SECTION B -- in-repo INSP daily tables
#
# Transcribed from the repository's extracted summaries, which quote INSP
# situation reports N 140-N 163 verbatim:
#   data/spread-summaries/spread_summary.json  (DRC country-level record):
#       daily provincial splits of new confirmations and the daily
#       community-death / treatment-centre-death split
#   data/npi-summaries/npi_summary.json        (national laboratory record):
#       daily samples analysed
# Nothing here is a web figure.  Every national daily total below is checked
# against the reference series in section 1.
# =============================================================================
hr("B.  IN-REPO INSP DAILY TABLES (provincial, community/CTE deaths, lab)")

# date -> (Ituri, North Kivu, Haut-Uele, other provinces)
PROV = {
    date(2026, 10, 1):  (49, 23, 3, 1),
    date(2026, 10, 2):  (28, 33, 3, 2),
    date(2026, 10, 4):  (23, 33, 2, 1),
    date(2026, 10, 5):  (30, 26, 5, 1),
    date(2026, 10, 6):  (33, 30, 0, 0),
    date(2026, 10, 7):  (29, 26, 4, 0),
    date(2026, 10, 8):  (20, 30, 3, 5),
    date(2026, 10, 9):  (47, 17, 1, 4),
    date(2026, 10, 10): (30, 25, 7, 2),
    date(2026, 10, 11): (56, 28, 4, 0),
    date(2026, 10, 12): (40, 27, 8, 4),
    date(2026, 10, 13): (41, 25, 2, 0),
    date(2026, 10, 14): (31, 28, 5, 1),
    date(2026, 10, 15): (41, 22, 1, 7),
    date(2026, 10, 16): (44, 14, 7, 2),
    date(2026, 10, 17): (27, 9, 2, 2),
    date(2026, 10, 18): (42, 48, 7, 0),
    date(2026, 10, 19): (43, 33, 6, 3),
    date(2026, 10, 20): (37, 29, 0, 1),
    date(2026, 10, 21): (40, 27, 4, 0),
    date(2026, 10, 22): (27, 20, 4, 0),
    date(2026, 10, 23): (28, 29, 2, 1),
    date(2026, 10, 24): (44, 39, 5, 0),
}

# date -> (community deaths confirmed by post-mortem swab, deaths inside CTE)
DSPLIT = {
    date(2026, 10, 1):  (19, 5),
    date(2026, 10, 2):  (22, 16),
    date(2026, 10, 4):  (23, 11),
    date(2026, 10, 5):  (20, 10),
    date(2026, 10, 6):  (17, 10),
    date(2026, 10, 7):  (26, 11),
    date(2026, 10, 8):  (14, 19),
    date(2026, 10, 9):  (30, 10),
    date(2026, 10, 10): (13, 8),
    date(2026, 10, 11): (37, 8),
    date(2026, 10, 12): (18, 11),
    date(2026, 10, 13): (20, 11),
    date(2026, 10, 14): (22, 15),
    date(2026, 10, 15): (18, 14),
    date(2026, 10, 16): (18, 8),
    date(2026, 10, 17): (9, 16),
    date(2026, 10, 18): (30, 11),
    date(2026, 10, 19): (29, 15),
    date(2026, 10, 20): (23, 18),
    date(2026, 10, 21): (23, 18),
    date(2026, 10, 22): (12, 18),
    date(2026, 10, 23): (31, 15),
    date(2026, 10, 24): (26, 12),
}

# date -> samples analysed nationally (INSP laboratory pillar)
LAB = {
    date(2026, 9, 22): 328, date(2026, 9, 23): 453, date(2026, 9, 24): 446,
    date(2026, 9, 25): 474, date(2026, 9, 26): 422, date(2026, 9, 27): 270,
    date(2026, 9, 28): 380, date(2026, 9, 29): 328, date(2026, 9, 30): 474,
    date(2026, 10, 1): 452, date(2026, 10, 2): 323,
    date(2026, 10, 4): 331, date(2026, 10, 5): 311, date(2026, 10, 6): 523,
    date(2026, 10, 7): 393, date(2026, 10, 8): 390, date(2026, 10, 9): 431,
    date(2026, 10, 10): 445, date(2026, 10, 11): 423, date(2026, 10, 12): 419,
    date(2026, 10, 13): 394, date(2026, 10, 14): 506, date(2026, 10, 15): 462,
    # 2026-10-16: INSP gives only the provincial lines that day; their sum is
    # 155 (Ituri) + 239 (North Kivu) + 28 (Haut-Uele) + 7 (Tshopo) + 26 (Bas-Uele)
    date(2026, 10, 16): 455,
    date(2026, 10, 17): 411, date(2026, 10, 18): 500, date(2026, 10, 19): 514,
    date(2026, 10, 20): 462, date(2026, 10, 21): 580, date(2026, 10, 22): 545,
    date(2026, 10, 23): 450, date(2026, 10, 24): 512,
}

# 2026-10-07 and 2026-10-08 are BLANK in the reference series.  INSP N 146/N 147
# publish the cumulative totals for those two days and they close exactly on the
# series at 2026-10-09, so the daily increments are recoverable without
# interpolation.  Used only in the DAILY GLM (section 2); every weekly quantity
# is a difference of reference-series cumulative values and needs no filling.
INSP_FILL_C = {date(2026, 10, 7): 8787, date(2026, 10, 8): 8845}
INSP_FILL_D = {date(2026, 10, 7): 4242, date(2026, 10, 8): 4275}

# 2026-10-03 has no situation report in the repository: its increment is a
# residual of the series, not a published daily count.  Kept in every weekly
# aggregate (exact), excluded from the daily GLM and from the daily tables.
NO_SITREP = date(2026, 10, 3)

print("provincial split days :", len(PROV))
print("death split days      :", len(DSPLIT))
print("laboratory days       :", len(LAB))
print("INSP fill for the two blank series days:", sorted(INSP_FILL_C))
print("no-sitrep residual day:", NO_SITREP)


# =============================================================================
# SECTION P -- EVERY JUDGEMENT CALL, AS A NAMED PARAMETER
# =============================================================================

# ---------------------------------------------------------------- central path
# Weight on the previous week when setting the current weekly level.  The
# anchor week (ending 2026-10-24) is the highest since mid-September, and it
# arrived together with a 16 % jump in laboratory throughput, so part of it is
# a denominator effect; a quarter of the level is therefore taken from the
# preceding week carried forward at the central growth rate.
LEVEL_BLEND_PREV = 0.25

# Weights of the four independent growth reads blended into G_CEN.
# TOP  = weekly OLS (several windows) + daily Poisson GLM on the series itself
# BU   = provincial bottom-up (Ituri / North Kivu / Haut-Uele / other)
# LAB  = throughput x positivity decomposition, each component mean-reverted
# WHO  = WHO external situation report 23's 21-day-over-21-day comparison
W_TOP, W_BU, W_LAB, W_WHO = 0.40, 0.20, 0.25, 0.15

# Damping of the instantaneous growth rate with horizon.  gamma(s) = G_CEN *
# PHI**(s/7); with PHI = 0.85 the weekly rate has halved by day ~29.  Funk et
# al. 2019 (PLOS Comput Biol) find epidemic growth forecasts lose skill fast
# beyond 1-2 weeks, so the trend is not carried at full strength to +4.
PHI = 0.85

# Damping applied to every provincial growth rate before recombining them.
PROV_DAMP = 0.50
# Components averaging fewer than this many cases a week are pooled into
# "other" and given the national rate, so three-case zones cannot drive a
# national growth estimate.
SMALL_COMPONENT_MIN_WEEKLY = 20.0

# Mean reversion applied to the two factors of the laboratory decomposition.
# Weekly throughput grew ~11 %/week over the last four weeks, which is a
# capacity-expansion surge (WHO 19 Oct: 26 active laboratories, capacity
# >5000 samples/day, priority now "consolidation" rather than expansion), and
# positivity fell ~7 %/week over the same four weeks.  Both are damped by the
# SAME factor so the decomposition cannot smuggle in a directional prior.
THRU_DAMP = 0.50
POS_DAMP = 0.50

# WHO external situation report 23 (data as of 2026-10-19, quoted in
# spread_summary.json): 1466 confirmed cases in 29 Sep - 19 Oct against 1328 in
# 8 - 28 Sep (+10.4 %), and 692 confirmed deaths against 644 (+7.5 %).
WHO_CASE_RATIO, WHO_DEATH_RATIO, WHO_PERIOD_DAYS = 1466.0 / 1328.0, 692.0 / 644.0, 21.0

# ---------------------------------------------------------------------- deaths
# Share of CTE (treatment-centre) deaths that fall in the SAME 7-day window as
# the confirmation of the case.  Community deaths are confirmed by the
# post-mortem swab itself, so they are contemporaneous by construction; CTE
# deaths follow confirmation by roughly a week.
CTE_SAME_WINDOW = 0.35

# psi' = reported confirmed deaths per lag-weighted reported confirmed case.
# Level: exponentially weighted over the last PSI_WEEKS weeks with half-life
# PSI_HALFLIFE_W, blended 50/50 with the fitted current value of a linear
# level+trend fit over PSI_TREND_WEEKS weeks, which carries the recent rise.
PSI_WEEKS = 8
PSI_HALFLIFE_W = 3.0
PSI_TREND_WEEKS = 6
PSI_LEVEL_BLEND_TREND = 0.50
# Forward drift = PSI_TREND_DAMP x the fitted weekly trend, capped.
PSI_TREND_DAMP = 0.30
PSI_TREND_CAP = 0.015          # per week, absolute
PSI_TOTAL_DRIFT_CAP = 0.030    # over the whole 29-day horizon
PSI_FLOOR, PSI_CEIL = 0.38, 0.64

# Provincial-mix drift of psi': national psi' is a case-share-weighted mix of
# provincial ratios, and North Kivu's is far above Ituri's.
PSI_MIX_DAMP = 0.50
PSI_MIX_CAP = 0.020            # per week, absolute
# Cumulative confirmed-case fatality by province at the anchor, from INSP as
# quoted in the repository summaries (North Kivu 56.1 % on 2026-10-24; Ituri
# ~46.0 %; Haut-Uele ~45 %; everything else pooled at the national average).
PROV_CFR = {"Ituri": 0.460, "NK": 0.561, "HU": 0.450, "Other": 0.486}

# ------------------------------------------------------- pharmaceutical effect
# Ervebo vaccination in DRC is compassionate and front-line-worker only:
# cumulative 1613 vaccinated in Ituri, 1660 in Bas-Uele, 600 in North Kivu at
# the anchor (INSP via pharma_summary.json, 2026-10-24) -- under 4000 people in
# a population of millions, with repeated stock-outs and suspensions, and with
# cross-protection against the Bundibugyo strain still under study rather than
# established.  Therapeutics (PARTNERS, 520 enrolled; EBO-PEP; ORACLE-BDBV;
# TUMAINI) are trials at enrolment scale.  None of this can move NATIONAL
# REPORTED counts inside a 29-day window, so the modelled effect is zero; the
# possibility that response scale-up bites harder than expected is carried by
# the control regime below, not by a vaccine term.
PHARMA_EFFECT_PER_WEEK = 0.0

# ----------------------------------------------------------------- uncertainty
# The path's own growth rate is  G_CEN*PHI^(d/7)  (the damped central trend)
# plus an undamped per-path offset, an undamped random walk that gains a fresh
# step each window, and a regime shift.  The shocks are NOT damped: forecast
# uncertainty must not shrink with horizon.
#
# Scale: the ten anchor-aligned weekly case totals change by sd(log) = 0.137
# week on week.  Negative-binomial reporting noise accounts for ~0.10 of that,
# leaving ~0.09 of genuine one-step rate innovation, which is split between the
# persistent offset and the fresh walk.  At +4 the three terms together give
# sd(log level) ~ 0.40, i.e. a 90 % band of about x2.0 / /2.0 -- consistent
# with the largest four-week swings this series has actually produced
# (-18 %/week through mid-September; +17 %/week through early August).
SD_RW = 0.055          # fresh step on the weekly rate, each window
SD_OFFSET = 0.045      # one-per-path persistent weekly rate offset
SD_REPORT = 0.060      # one-per-window publication-calendar shock on the level
                       # (2026-10-03 had no sitrep; 2026-10-07/08 were blank
                       #  in the series and filled only later)
# Regime mixture, active from +2.  Expansion-tilted: the outbreak reached its
# eighth province on 2026-10-16 (Nord-Ubangi), Mahagi (Ituri) re-ignited on
# 2026-10-21, WHO reports incidence rising in 31 of the 52 health zones that
# reported in the last 21 days, the isolation census rose 13.7 % in the anchor
# week, and North Kivu is carrying a verification backlog (626 unverified
# alerts on 2026-10-23, 972 carried over from the day before).  Against that,
# treatment and transit capacity is still being added and a community blockage
# at Bulongo was lifted on 2026-10-22, so a genuine downturn stays live.
# The two probabilities are kept close so the mixture WIDENS the distribution
# without silently moving its centre: mean regime effect +0.0043/week.
# Magnitudes are symmetric so the mixture cannot tilt the median; only the
# probabilities differ, and they differ only slightly.  +/-9.5 %/week sustained
# from +2 reproduces the largest multi-week swings this series has produced
# (-18 %/week for two weeks to 2026-09-26; +17 %/week for two weeks to
# 2026-08-15) once the random walk is added on top.
P_CONTROL = 0.26
G_CONTROL = -0.095
P_EXPANSION = 0.28
G_EXPANSION = 0.095
# Negative-binomial reporting noise on the weekly counts (gamma-Poisson).
# Daily quasi-Poisson dispersion is 2.7-2.8 (section 2); these sizes put the
# weekly reporting CV at ~0.10 for cases and ~0.10 for deaths.
NB_SIZE_CASES = 120.0
NB_SIZE_DEATHS = 160.0
# psi' shocks: one persistent per path, one fresh per horizon.  sd(psi') across
# the eight weeks in section 6 is ~0.034 on a level of ~0.50, i.e. a log CV of
# ~0.068, which is what these two terms reproduce between them.
PSI_SPREAD = 0.050
PSI_WALK = 0.040
# Retrospective backlog dump.  The only comparable event in this outbreak is
# 2026-07-22 (+369 cases / +236 deaths in one day).  North Kivu's current
# verification and investigation backlog keeps the risk alive.
P_BACKLOG = 0.10
BACKLOG_MEDIAN = 115.0
BACKLOG_LOGSD = 0.55
BACKLOG_DEATH_FRAC = 0.60
# Empirical recalibration.  Only runs from CAL_SAMPLE_FROM onward are used:
# they are the ones issued with the current 19-quantile schema and the current
# method family, so their coverage is informative about THIS model.  The nine
# runs before that date were issued with a five-quantile schema and a different
# central model while the epidemic was still accelerating, and including them
# would import a stale, badly-missed error distribution.
# Only a fraction of the measured correction is applied, and it is clamped:
# the 24 scorable rows come from 4 runs and are strongly correlated, so they
# are worth perhaps six independent observations -- enough to nudge the width,
# not enough to rescale it.
CAL_SAMPLE_FROM = "2026-09-29"
CAL_APPLY = 0.30
CAL_MIN, CAL_MAX = 0.90, 1.35
# The +1 window is 8 days, not 7: count noise scales with the window, which the
# daily construction already handles, but the extra day of growth uncertainty
# is handled by evaluating the random walk at the window's own day span.
# (no free parameter -- recorded here so the reader knows it is not forgotten)

random.seed(SEED)


# =============================================================================
# SECTION 1 -- weekly series and reporting-artifact checks
# =============================================================================
hr("1.  WEEKLY SERIES (windows ending on the anchor weekday, Saturday)")


def weekly(cum, end, n):
    """n consecutive 7-day increments of `cum`, the last ending on `end`."""
    out = []
    for i in range(n):
        hi = end - timedelta(days=7 * i)
        lo = hi - timedelta(days=7)
        out.append((hi, cum[hi] - cum[lo]))
    return list(reversed(out))


NW = 10
WC = weekly(CUM_C, anchor_date, NW)
WD = weekly(CUM_D, anchor_date, NW)
WL = []
for hi, _ in WC:
    tot, miss = 0.0, 0
    for i in range(7):
        d = hi - timedelta(days=i)
        if d in LAB:
            tot += LAB[d]
        else:
            miss += 1
    WL.append((hi, (tot * 7.0 / (7 - miss)) if miss < 7 and miss else (tot if miss == 0 else None), miss))

print("  week-ending    cases   d%%     deaths  d%%     lab      posit.   isolation")
for i in range(NW):
    hi, c = WC[i]
    _, k = WD[i]
    _, lab, miss = WL[i]
    gc = "" if i == 0 else "%+6.1f" % (100.0 * (c / WC[i - 1][1] - 1))
    gk = "" if i == 0 else "%+6.1f" % (100.0 * (k / WD[i - 1][1] - 1))
    isov = [ISO[hi - timedelta(days=j)] for j in range(7) if (hi - timedelta(days=j)) in ISO]
    labs = ("%7.0f%s" % (lab, "*" if miss else " ")) if lab else "      -"
    pos = ("%6.2f%%" % (100.0 * c / lab)) if lab else "      -"
    print("  %s  %5d  %6s   %5d  %6s %s %s   %7.1f"
          % (hi, c, gc, k, gk, labs, pos, sum(isov) / len(isov) if isov else float("nan")))
print("  (* = one day of the week imputed at the week's own mean: 2026-10-03,")
print("     which has no situation report in the repository)")

W0, W1, W2, W3 = WC[-1][1], WC[-2][1], WC[-3][1], WC[-4][1]
D0, D1, D2 = WD[-1][1], WD[-2][1], WD[-3][1]
print()
print("anchor week (to %s): %d cases, %d deaths" % (anchor_date, W0, D0))

# --- reporting-artifact checks ----------------------------------------------
print()
print("reporting-artifact checks")
dmax, dmaxday = 0, None
for i in range(1, len(rows)):
    d, c, k, _ = rows[i]
    if c is None or d <= date(2026, 9, 1):
        continue
    prev = [x for x in rows[:i] if x[1] is not None]
    if not prev:
        continue
    inc = c - prev[-1][1]
    span = (d - prev[-1][0]).days
    if span == 1 and inc > dmax:
        dmax, dmaxday = inc, d
print("  largest single-day case increment since 2026-09-01: %d on %s" % (dmax, dmaxday))
print("  (the 2026-07-22 dump was +369 in one day; nothing of that size since)")
blank_ok = (CUM_C[date(2026, 10, 6)] + 59 == INSP_FILL_C[date(2026, 10, 7)]
            and INSP_FILL_C[date(2026, 10, 7)] + 58 == INSP_FILL_C[date(2026, 10, 8)]
            and INSP_FILL_C[date(2026, 10, 8)] + 69 == CUM_C[date(2026, 10, 9)])
print("  2026-10-07/08 blank days close exactly on the series via INSP N146/N147:", blank_ok)
assert blank_ok
isow = []
for i in range(NW):
    hi = WC[i][0]
    v = [ISO[hi - timedelta(days=j)] for j in range(7) if (hi - timedelta(days=j)) in ISO]
    isow.append(sum(v) / len(v))
print("  isolation census, last three weeks: %.0f -> %.0f -> %.0f  (%+.1f %% on the week)"
      % (isow[-3], isow[-2], isow[-1], 100.0 * (isow[-1] / isow[-2] - 1)))

# --- provincial / death-split tables close on the series ---------------------
for lab_, tbl in (("provincial", PROV), ("death-split", DSPLIT)):
    tot = sum(sum(v) for d, v in tbl.items() if anchor_date - timedelta(days=6) <= d <= anchor_date)
    ser = W0 if lab_ == "provincial" else D0
    print("  %s table, anchor week: %d vs series %d (%+d, absorbed by rescaling)"
          % (lab_, tot, ser, tot - ser))


# =============================================================================
# SECTION 2 -- top-down growth
# =============================================================================
hr("2.  TOP-DOWN GROWTH  (weekly OLS over several windows + daily Poisson GLM)")


def ols_log(vals):
    """slope (per step) and its standard error for log(vals) ~ step."""
    n = len(vals)
    y = [math.log(v) for v in vals]
    xb = (n - 1) / 2.0
    yb = sum(y) / n
    sxx = sum((i - xb) ** 2 for i in range(n))
    sxy = sum((i - xb) * (y[i] - yb) for i in range(n))
    b = sxy / sxx
    a = yb - b * xb
    resid = [y[i] - (a + b * i) for i in range(n)]
    if n > 2:
        s2 = sum(r * r for r in resid) / (n - 2)
        se = math.sqrt(s2 / sxx)
    else:
        se = 0.08
    return b, max(se, 0.010)


print("  window   slope/wk    %%/wk     se")
ols = []
for n in (4, 5, 6, 7, 8):
    vals = [c for _, c in WC[-n:]]
    b, se = ols_log(vals)
    ols.append((b, se))
    print("  %d weeks  %+8.5f  %+6.2f   %.5f" % (n, b, 100.0 * (math.exp(b) - 1), se))
wsum = sum(1.0 / (se * se) for _, se in ols)
G_OLS = sum(b / (se * se) for b, se in ols) / wsum
print("  inverse-variance weighted OLS slope      G_OLS = %+.5f  (%+.2f %%/week)"
      % (G_OLS, 100.0 * (math.exp(G_OLS) - 1)))

# --- daily Poisson GLM with day-of-week effects ------------------------------
DAILY_C, DAILY_D = {}, {}
cum_c_filled = dict(CUM_C)
cum_c_filled.update(INSP_FILL_C)
cum_d_filled = dict(CUM_D)
cum_d_filled.update(INSP_FILL_D)
for d in sorted(cum_c_filled):
    p = d - timedelta(days=1)
    if p in cum_c_filled:
        DAILY_C[d] = cum_c_filled[d] - cum_c_filled[p]
for d in sorted(cum_d_filled):
    p = d - timedelta(days=1)
    if p in cum_d_filled:
        DAILY_D[d] = cum_d_filled[d] - cum_d_filled[p]


def poisson_glm(obs, days_back):
    """IRLS Poisson log-link: intercept + time/7 + six day-of-week dummies.
    Returns (slope per week, se, dispersion, n)."""
    xs, ys = [], []
    for i in range(days_back):
        d = anchor_date - timedelta(days=i)
        if d not in obs or d == NO_SITREP:
            continue
        t = -i / 7.0
        dow = d.weekday()
        row = [1.0, t] + [1.0 if dow == j else 0.0 for j in range(6)]
        xs.append(row)
        ys.append(float(obs[d]))
    p = 8
    beta = [math.log(sum(ys) / len(ys))] + [0.0] * (p - 1)
    for _ in range(60):
        XtWX = [[0.0] * p for _ in range(p)]
        XtWz = [0.0] * p
        for row, y in zip(xs, ys):
            eta = sum(row[j] * beta[j] for j in range(p))
            mu = math.exp(min(eta, 20.0))
            z = eta + (y - mu) / mu
            for a in range(p):
                XtWz[a] += mu * row[a] * z
                for b in range(p):
                    XtWX[a][b] += mu * row[a] * row[b]
        # solve
        M = [XtWX[r][:] + [XtWz[r]] for r in range(p)]
        for c0 in range(p):
            piv = max(range(c0, p), key=lambda r: abs(M[r][c0]))
            M[c0], M[piv] = M[piv], M[c0]
            pv = M[c0][c0]
            if abs(pv) < 1e-12:
                return 0.0, 0.10, 1.0, len(ys)
            M[c0] = [v / pv for v in M[c0]]
            for r in range(p):
                if r != c0 and M[r][c0]:
                    f = M[r][c0]
                    M[r] = [M[r][j] - f * M[c0][j] for j in range(p + 1)]
        nb = [M[r][p] for r in range(p)]
        if max(abs(nb[j] - beta[j]) for j in range(p)) < 1e-10:
            beta = nb
            break
        beta = nb
    # dispersion and se of beta[1]
    chi2 = 0.0
    XtWX = [[0.0] * p for _ in range(p)]
    for row, y in zip(xs, ys):
        mu = math.exp(sum(row[j] * beta[j] for j in range(p)))
        chi2 += (y - mu) ** 2 / mu
        for a in range(p):
            for b in range(p):
                XtWX[a][b] += mu * row[a] * row[b]
    disp = chi2 / max(len(ys) - p, 1)
    M = [XtWX[r][:] + [1.0 if r == 1 else 0.0 for _ in range(1)] for r in range(p)]
    # invert for element (1,1)
    A = [XtWX[r][:] + [1.0 if r == c else 0.0 for c in range(p)] for r in range(p)]
    for c0 in range(p):
        piv = max(range(c0, p), key=lambda r: abs(A[r][c0]))
        A[c0], A[piv] = A[piv], A[c0]
        pv = A[c0][c0]
        A[c0] = [v / pv for v in A[c0]]
        for r in range(p):
            if r != c0 and A[r][c0]:
                f = A[r][c0]
                A[r] = [A[r][j] - f * A[c0][j] for j in range(2 * p)]
    var11 = A[1][p + 1] * disp
    return beta[1], math.sqrt(max(var11, 1e-10)), disp, len(ys)


glm = []
print()
print("  daily Poisson GLM (log link, intercept + time + day-of-week)")
for db in (28, 42):
    b, se, disp, n = poisson_glm(DAILY_C, db)
    glm.append((b, se))
    print("  last %2d days  n=%2d  slope %+8.5f /week (%+6.2f %%)  se %.5f  dispersion %.2f"
          % (db, n, b, 100.0 * (math.exp(b) - 1), se, disp))
gw = sum(1.0 / (se * se) for _, se in glm)
G_GLM = sum(b / (se * se) for b, se in glm) / gw
print("  inverse-variance weighted GLM slope      G_GLM = %+.5f  (%+.2f %%/week)"
      % (G_GLM, 100.0 * (math.exp(G_GLM) - 1)))

G_TOP = 0.5 * (G_OLS + G_GLM)
print()
print("  G_TOP = mean(G_OLS, G_GLM) = %+.5f  (%+.2f %%/week)"
      % (G_TOP, 100.0 * (math.exp(G_TOP) - 1)))


# =============================================================================
# SECTION 3 -- bottom-up provincial growth
# =============================================================================
hr("3.  BOTTOM-UP GROWTH  (provincial decomposition, INSP daily splits)")

PROVS = ["Ituri", "NK", "HU", "Other"]
prov_week = []     # [(week_end, [Ituri, NK, HU, Other]) ...] rescaled to the series
for i in range(3):
    hi = anchor_date - timedelta(days=7 * (2 - i))
    v = [0.0] * 4
    for j in range(7):
        d = hi - timedelta(days=j)
        if d in PROV:
            for a in range(4):
                v[a] += PROV[d][a]
    ser = dict(WC)[hi]
    s = sum(v)
    if s > 0:
        v = [x * ser / s for x in v]      # close exactly on the reference series
    prov_week.append((hi, v))

print("  week-ending    Ituri      NK       HU     Other     total")
for hi, v in prov_week:
    print("  %s  %7.1f %7.1f %7.1f %7.1f   %7.1f" % (hi, v[0], v[1], v[2], v[3], sum(v)))
print()
print("  province   wk-2    wk-1    wk-0    raw g/wk   damped   projected wk+1")
proj = 0.0
for a, nm in enumerate(PROVS):
    series3 = [prov_week[i][1][a] for i in range(3)]
    if min(series3) < SMALL_COMPONENT_MIN_WEEKLY:
        g = G_TOP            # too small to carry its own rate
        tag = "(pooled)"
    else:
        g, _ = ols_log(series3)
        tag = ""
    gd = PROV_DAMP * g
    p = series3[-1] * math.exp(gd)
    proj += p
    print("  %-8s %7.1f %7.1f %7.1f   %+7.4f  %+7.4f   %7.1f %s"
          % (nm, series3[0], series3[1], series3[2], g, gd, p, tag))
G_BU = math.log(proj / sum(prov_week[2][1]))
print("  bottom-up national one-week growth       G_BU  = %+.5f  (%+.2f %%/week)"
      % (G_BU, 100.0 * (math.exp(G_BU) - 1)))


# =============================================================================
# SECTION 4 -- testing-denominator decomposition
# =============================================================================
hr("4.  TESTING DENOMINATOR  (weekly cases = throughput x positivity)")

n_lab = 4
labs = [WL[-n_lab + i][1] for i in range(n_lab)]
cases = [WC[-n_lab + i][1] for i in range(n_lab)]
pos = [cases[i] / labs[i] for i in range(n_lab)]
print("  week-ending   throughput   cases   positivity")
for i in range(n_lab):
    print("  %s   %8.0f   %5d     %6.2f %%" % (WC[-n_lab + i][0], labs[i], cases[i], 100.0 * pos[i]))
g_thru, _ = ols_log(labs)
g_pos, _ = ols_log(pos)
print()
print("  throughput growth           %+.5f /week (%+6.2f %%)" % (g_thru, 100.0 * (math.exp(g_thru) - 1)))
print("  positivity growth           %+.5f /week (%+6.2f %%)" % (g_pos, 100.0 * (math.exp(g_pos) - 1)))
print("  identity check: sum = %+.5f vs 4-week case OLS %+.5f"
      % (g_thru + g_pos, ols_log(cases)[0]))
G_LAB = THRU_DAMP * g_thru + POS_DAMP * g_pos
print("  mean-reverted (THRU_DAMP=%.2f, POS_DAMP=%.2f)   G_LAB = %+.5f  (%+.2f %%/week)"
      % (THRU_DAMP, POS_DAMP, G_LAB, 100.0 * (math.exp(G_LAB) - 1)))


# =============================================================================
# SECTION 5 -- WHO 21-day aggregate read
# =============================================================================
hr("5.  WHO 21-DAY AGGREGATE READ  (external situation report 23)")

G_WHO = math.log(WHO_CASE_RATIO) * 7.0 / WHO_PERIOD_DAYS
G_WHO_D = math.log(WHO_DEATH_RATIO) * 7.0 / WHO_PERIOD_DAYS
print("  cases  1466 / 1328 over 21 days -> %+.5f /week (%+.2f %%)"
      % (G_WHO, 100.0 * (math.exp(G_WHO) - 1)))
print("  deaths  692 /  644 over 21 days -> %+.5f /week (%+.2f %%)"
      % (G_WHO_D, 100.0 * (math.exp(G_WHO_D) - 1)))


# =============================================================================
# SECTION 6 -- deaths
# =============================================================================
hr("6.  DEATHS  (community/CTE lag weight, psi' level + damped trend, mix drift)")

pool_c = pool_t = 0.0
for i in range(3):
    hi = anchor_date - timedelta(days=7 * (2 - i))
    for j in range(7):
        d = hi - timedelta(days=j)
        if d in DSPLIT:
            pool_c += DSPLIT[d][0]
            pool_t += sum(DSPLIT[d])
S_COMM = pool_c / pool_t
PSI_LAG_W = S_COMM + (1 - S_COMM) * CTE_SAME_WINDOW
print("  community share of confirmed deaths, last 3 weeks: %.4f (%d of %d)"
      % (S_COMM, pool_c, pool_t))
print("  same-window weight PSI_LAG_W = %.4f  (community are contemporaneous by"
      % PSI_LAG_W)
print("     construction; CTE_SAME_WINDOW = %.2f of the rest fall in the same week)" % CTE_SAME_WINDOW)

psi_hist = []
for i in range(len(WC) - 1, len(WC) - 1 - PSI_WEEKS, -1):
    c0, c1 = WC[i][1], WC[i - 1][1]
    base = PSI_LAG_W * c0 + (1 - PSI_LAG_W) * c1
    psi_hist.append((WC[i][0], WD[i][1] / base, base))
psi_hist.reverse()
print()
print("  week-ending   deaths  lagged case base   psi'")
for hi, p, base in psi_hist:
    print("  %s   %5d       %8.1f      %.4f" % (hi, dict(WD)[hi], base, p))

wts = [0.5 ** ((len(psi_hist) - 1 - i) / PSI_HALFLIFE_W) for i in range(len(psi_hist))]
PSI_EXP = sum(w * p for w, (_, p, _) in zip(wts, psi_hist)) / sum(wts)
tr = [p for _, p, _ in psi_hist[-PSI_TREND_WEEKS:]]
nT = len(tr)
xb = (nT - 1) / 2.0
yb = sum(tr) / nT
sxx = sum((i - xb) ** 2 for i in range(nT))
b_psi = sum((i - xb) * (tr[i] - yb) for i in range(nT)) / sxx
PSI_FIT_NOW = yb + b_psi * (nT - 1 - xb)
PSI0 = (1 - PSI_LEVEL_BLEND_TREND) * PSI_EXP + PSI_LEVEL_BLEND_TREND * PSI_FIT_NOW
print()
print("  exponentially weighted psi' (half-life %.1f wk, %d wk) = %.4f"
      % (PSI_HALFLIFE_W, PSI_WEEKS, PSI_EXP))
print("  level+trend fit over %d wk: trend %+.5f /week, fitted now %.4f"
      % (PSI_TREND_WEEKS, b_psi, PSI_FIT_NOW))
print("  PSI0 = %.2f x %.4f + %.2f x %.4f = %.4f"
      % (1 - PSI_LEVEL_BLEND_TREND, PSI_EXP, PSI_LEVEL_BLEND_TREND, PSI_FIT_NOW, PSI0))

PSI_TREND = max(-PSI_TREND_CAP, min(PSI_TREND_CAP, PSI_TREND_DAMP * b_psi))
print("  damped forward trend = %.2f x %+.5f = %+.5f /week (cap %.3f)"
      % (PSI_TREND_DAMP, b_psi, PSI_TREND, PSI_TREND_CAP))

# provincial-mix drift
mix = []
for hi, v in prov_week:
    s = sum(v)
    mix.append(sum(v[a] / s * PROV_CFR[PROVS[a]] for a in range(4)))
raw_mix = (mix[2] - mix[0]) / 2.0
PSI_MIX_DRIFT = max(-PSI_MIX_CAP, min(PSI_MIX_CAP, PSI_MIX_DAMP * raw_mix))
print("  provincial-mix psi' proxy, last 3 weeks: %.4f -> %.4f -> %.4f"
      % (mix[0], mix[1], mix[2]))
print("  raw mix drift %+.5f /week -> damped %+.5f /week"
      % (raw_mix, PSI_MIX_DRIFT))

PSI_DRIFT = PSI_TREND + PSI_MIX_DRIFT
print("  total psi' drift = %+.5f /week (total movement capped at %.3f)"
      % (PSI_DRIFT, PSI_TOTAL_DRIFT_CAP))


# =============================================================================
# SECTION 7 -- scoring of every prior run
# =============================================================================
hr("7.  SCORING OF PRIOR RUNS  -> empirical recalibration")

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
         "hi80", "hi90"]
QLEV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


def observed(metric, typ, hdate, adate, days):
    cum = CUM_C if metric == "cases" else CUM_D
    if hdate not in cum:
        return None
    if typ == "cumulative":
        return cum[hdate]
    lo = hdate - timedelta(days=days) if days else None
    # `new` is the increment over the forecast's own window
    return None if lo is None or lo not in cum else cum[hdate] - cum[lo]


prior_files = sorted(f for f in os.listdir(OUTDIR)
                     if f.endswith("_full.csv") and not f.startswith(str(FORECAST_DATE)))
rowsP = []
for fn in prior_files:
    with open(os.path.join(OUTDIR, fn), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rowsP.append(r)
# runs before 2026-09-29 published only median/lo50/hi50/lo90/hi90
FULLQ = [r for r in rowsP if "lo80" in r]
print("  prior forecast files scored:", len(prior_files),
      "   rows with the full 19-quantile schema:", len(FULLQ))


def pct_of(qs, lev, obs):
    if obs <= qs[0]:
        return max(0.5, lev[0] - 2.5)
    if obs >= qs[-1]:
        return min(99.5, lev[-1] + 2.5)
    for i in range(len(qs) - 1):
        if qs[i] <= obs <= qs[i + 1]:
            f = 0.0 if qs[i + 1] == qs[i] else (obs - qs[i]) / (qs[i + 1] - qs[i])
            return lev[i] + f * (lev[i + 1] - lev[i])
    return 50.0


# window length of each prior row: +1 uses days_from_anchor, +2..+4 use 7
cov_all = {q: [0, 0] for q in (10, 20, 30, 40, 50, 60, 70, 80, 90)}
cov_cal = {q: [0, 0] for q in (10, 20, 30, 40, 50, 60, 70, 80, 90)}
pcts = {"cases": [], "deaths": []}
pcts_cal = {"cases": [], "deaths": []}
recent_rows = []
for r in rowsP:
    hd = date.fromisoformat(r["horizon_date"])
    ad = date.fromisoformat(r["anchor_date"])
    if hd > anchor_date:
        continue
    span = int(r["days_from_anchor"]) if r["horizon"] == "+1" else 7
    obs = observed(r["metric"], r["type"], hd, ad, span)
    if obs is None:
        continue
    in_cal = r["forecast_date"] >= CAL_SAMPLE_FROM
    for q in cov_all:
        key = "lo%d" % q
        if key not in r:
            continue
        lo, hi = float(r[key]), float(r["hi%d" % q])
        cov_all[q][1] += 1
        if in_cal:
            cov_cal[q][1] += 1
        if lo <= obs <= hi:
            cov_all[q][0] += 1
            if in_cal:
                cov_cal[q][0] += 1
    if "lo80" in r:
        qs, lev = [float(r[c]) for c in QCOLS], QLEV
    else:
        qs = [float(r[c]) for c in ("lo90", "lo50", "median", "hi50", "hi90")]
        lev = [5, 25, 50, 75, 95]
    p = pct_of(qs, lev, obs)
    pcts[r["metric"]].append(p)
    if in_cal:
        pcts_cal[r["metric"]].append(p)
    if r["forecast_date"] >= "2026-10-06":
        recent_rows.append((r, obs, p))

print()
print("  empirical coverage   (ALL runs vs the calibration sample, runs >= %s)" % CAL_SAMPLE_FROM)
print("  band    all: covered/n   empirical     cal: covered/n   empirical")
for q in sorted(cov_all):
    ha, na = cov_all[q]
    hc, nc = cov_cal[q]
    if na:
        print("  %2d%%        %3d / %3d      %5.1f%%          %3d / %3d      %5.1f%%"
              % (q, ha, na, 100.0 * ha / na, hc, nc, 100.0 * hc / nc if nc else float("nan")))
for m in ("cases", "deaths"):
    v, vc = sorted(pcts[m]), sorted(pcts_cal[m])
    print("  %s: all n=%d median pct %.1f  |  calibration n=%d median pct %.1f  (50 = centred)"
          % (m, len(v), v[len(v) // 2], len(vc), vc[len(vc) // 2]))

print()
print("  the two most recent runs, rows whose horizon has now passed")
for r, obs, p in recent_rows:
    if r["forecast_date"] in ("2026-10-13", "2026-10-20"):
        print("   %s %s %-10s %s %s  median %7.0f  observed %7.0f  -> percentile %5.1f"
              % (r["forecast_date"], r["horizon"], r["metric"], r["type"],
                 r["horizon_date"], float(r["median"]), obs, p))

# --- the 2026-10-20 run's +1 horizon (2026-10-25) has not been reported yet.
# Score its 6 observable days against the pro-rata of its own prediction.
hr20 = {r["metric"]: r for r in rowsP
        if r["forecast_date"] == "2026-10-20" and r["horizon"] == "+1" and r["type"] == "new"}
print()
print("  2026-10-20 run, +1 (2026-10-25) -- not yet reported; 6 of its 7 days are")
print("  observable (2026-10-19..2026-10-24).  Pro-rata score at 6/7 of each quantile:")
for m, cum in (("cases", CUM_C), ("deaths", CUM_D)):
    r = hr20[m]
    obs6 = cum[anchor_date] - cum[date(2026, 10, 18)]
    qs = [float(r[c]) * 6.0 / 7.0 for c in QCOLS]
    p = pct_of(qs, QLEV, obs6)
    print("   %-6s observed(6d) %4d   pro-rata median %6.1f   -> percentile %5.1f"
          % (m, obs6, float(r["median"]) * 6.0 / 7.0, p))

# --- recalibration factor ----------------------------------------------------
emp50 = cov_cal[50][0] / cov_cal[50][1]
emp90 = cov_cal[90][0] / cov_cal[90][1]


def znorm(p):
    # Acklam inverse normal CDF, adequate here
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl, ph = 0.02425, 1 - 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > ph:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


eps = 1.0 / (2.0 * cov_cal[50][1])
need50 = znorm(0.5 + 0.25) / max(znorm(0.5 + min(emp50, 1 - eps) / 2.0), 1e-6)
need90 = znorm(0.5 + 0.45) / max(znorm(0.5 + min(emp90, 1 - eps) / 2.0), 1e-6)
raw_widen = 0.5 * (need50 + need90)
CAL = max(CAL_MIN, min(CAL_MAX, 1.0 + CAL_APPLY * (raw_widen - 1.0)))
print()
print("  calibration sample: runs from %s, n = %d scorable rows" % (CAL_SAMPLE_FROM, cov_cal[50][1]))
print("  empirical 50%% coverage %.3f -> width factor %.3f" % (emp50, need50))
print("  empirical 90%% coverage %.3f -> width factor %.3f" % (emp90, need90))
print("  raw %.3f, applied at CAL_APPLY=%.2f, clamped to [%.2f, %.2f]  ->  CAL = %.4f"
      % (raw_widen, CAL_APPLY, CAL_MIN, CAL_MAX, CAL))
print("  (CAL < 1 narrows, CAL > 1 widens; it rescales each quantile's distance")
print("   from the median and so cannot disturb ordering or the median itself)")


# =============================================================================
# SECTION 8 -- Monte-Carlo simulation
# =============================================================================
hr("8.  SIMULATION  (one joint predictive distribution over the four windows)")

G_CEN = W_TOP * G_TOP + W_BU * G_BU + W_LAB * G_LAB + W_WHO * G_WHO + PHARMA_EFFECT_PER_WEEK
print("  G_TOP %+.5f  x %.2f" % (G_TOP, W_TOP))
print("  G_BU  %+.5f  x %.2f" % (G_BU, W_BU))
print("  G_LAB %+.5f  x %.2f" % (G_LAB, W_LAB))
print("  G_WHO %+.5f  x %.2f" % (G_WHO, W_WHO))
print("  pharmaceutical effect %+.5f (see section P)" % PHARMA_EFFECT_PER_WEEK)
print("  -------------------------------------------")
print("  G_CEN = %+.5f  (%+.2f %%/week)" % (G_CEN, 100.0 * (math.exp(G_CEN) - 1)))

L0 = (1 - LEVEL_BLEND_PREV) * W0 + LEVEL_BLEND_PREV * (W1 * math.exp(G_CEN))
print("  weekly level  L0 = %.2f x %d + %.2f x (%d x e^G) = %.1f"
      % (1 - LEVEL_BLEND_PREV, W0, LEVEL_BLEND_PREV, W1, L0))

# historical daily case intensity for the lag term (weekly means)
HIST = {}
for i in range(len(WC)):
    hi = WC[i][0]
    for j in range(7):
        HIST[(hi - timedelta(days=j) - anchor_date).days] = WC[i][1] / 7.0


LNPHI = math.log(PHI)


def F(d):
    """integral of the damping kernel PHI**(u/7)/7 from 0 to d, in weeks."""
    if d >= 0:
        return (PHI ** (d / 7.0) - 1.0) / LNPHI
    return d / 7.0          # back-cast at the undamped rate


# deterministic log-growth from the anchor to day d, damped across the WHOLE
# horizon (not restarted at each window)
HC = [G_CEN * F(d) for d in range(-6, 30)]


def hc(d):
    return HC[d + 6]


A0 = L0 / sum(math.exp(hc(d)) for d in range(-6, 1))
lam0 = [A0 * math.exp(hc(d)) for d in range(1, 30)]
print("  central daily intensity: day+1 %.2f, day+8 %.2f, day+15 %.2f, day+22 %.2f, day+29 %.2f"
      % (lam0[0], lam0[7], lam0[14], lam0[21], lam0[28]))
cent = [sum(lam0[WSTART[k] - 1:DAYS[k]]) for k in range(4)]
print("  central window case totals: %.1f  %.1f  %.1f  %.1f" % tuple(cent))
print("  implied weekly-equivalent level: %.1f (8d) %.1f %.1f %.1f"
      % (cent[0] * 7.0 / 8.0, cent[1], cent[2], cent[3]))
print("  instantaneous central growth: +1 %+.2f %%/wk  ...  +4 %+.2f %%/wk"
      % (100.0 * (math.exp(G_CEN * PHI ** (4.5 / 7.0)) - 1),
         100.0 * (math.exp(G_CEN * PHI ** (26.0 / 7.0)) - 1)))

# central (shock-free) death path, for traceability of the deaths rows
print("  central death path")
print("   h   window days   case total   lagged base   psi'     deaths")
cent_d = []
for k in range(4):
    base = 0.0
    for d in range(WSTART[k], DAYS[k] + 1):
        a = lam0[d - 1]
        b = lam0[d - 8] if d - 7 >= 1 else HIST.get(d - 7, W0 / 7.0)
        base += PSI_LAG_W * a + (1 - PSI_LAG_W) * b
    drift = max(-PSI_TOTAL_DRIFT_CAP, min(PSI_TOTAL_DRIFT_CAP, PSI_DRIFT * (DAYS[k] - 3.0) / 7.0))
    psi = PSI0 + drift
    cent_d.append(psi * base)
    print("   +%d   %2d-%2d (%d d)     %6.1f        %6.1f     %.4f   %6.1f"
          % (k + 1, WSTART[k], DAYS[k], DAYS[k] - WSTART[k] + 1,
             cent[k], base, psi, cent_d[k]))

def nb(mean, size):
    if mean <= 0:
        return 0
    lam_ = random.gammavariate(size, mean / size)
    if lam_ < 30:
        # Knuth
        L, k, p = math.exp(-lam_), 0, 1.0
        while True:
            p *= random.random()
            if p <= L:
                return k
            k += 1
    v = lam_ + math.sqrt(lam_) * random.gauss(0.0, 1.0)
    return max(0, int(round(v)))


new_c = [[] for _ in range(4)]
new_d = [[] for _ in range(4)]
cum_c = [[] for _ in range(4)]
cum_d = [[] for _ in range(4)]

gauss = random.gauss
for _ in range(NPATH):
    off = gauss(0.0, SD_OFFSET)
    u = random.random()
    reg = G_CONTROL if u < P_CONTROL else (G_EXPANSION if u < P_CONTROL + P_EXPANSION else 0.0)
    psi_off = gauss(0.0, PSI_SPREAD)

    # the path's own, UNDAMPED rate deviation, as a step function over the four
    # windows: persistent offset + accumulating random walk + regime (from +2)
    walk = 0.0
    s = []
    for k in range(4):
        walk += gauss(0.0, SD_RW)
        s.append(off + walk + (reg if k >= 1 else 0.0))

    # log intensity: damped central trend + integral of the path's rate
    lam = []
    acc = 0.0
    prev_end = 0
    for k in range(4):
        for d in range(WSTART[k], DAYS[k] + 1):
            lam.append(math.exp(hc(d) + acc + s[k] * (d - prev_end) / 7.0))
        acc += s[k] * (DAYS[k] - prev_end) / 7.0
        prev_end = DAYS[k]

    tot_c = 0
    tot_d = 0
    psi_walk = 0.0
    for k in range(4):
        rep = math.exp(gauss(0.0, SD_REPORT))
        mc = A0 * rep * sum(lam[WSTART[k] - 1:DAYS[k]])
        base = 0.0
        for d in range(WSTART[k], DAYS[k] + 1):
            a = A0 * lam[d - 1]
            b = A0 * lam[d - 8] if d - 7 >= 1 else HIST.get(d - 7, W0 / 7.0)
            base += PSI_LAG_W * a + (1 - PSI_LAG_W) * b
        base *= rep
        psi_walk += gauss(0.0, PSI_WALK)
        drift = PSI_DRIFT * (DAYS[k] - 3.0) / 7.0
        drift = max(-PSI_TOTAL_DRIFT_CAP, min(PSI_TOTAL_DRIFT_CAP, drift))
        psi = (PSI0 + drift) * math.exp(psi_off + psi_walk)
        psi = max(PSI_FLOOR, min(PSI_CEIL, psi))
        md = psi * base

        c = nb(mc, NB_SIZE_CASES)
        d_ = nb(md, NB_SIZE_DEATHS)
        if random.random() < P_BACKLOG * (DAYS[k] - WSTART[k] + 1) / 7.0:
            extra = int(round(BACKLOG_MEDIAN * math.exp(gauss(0.0, BACKLOG_LOGSD))))
            c += extra
            d_ += int(round(extra * BACKLOG_DEATH_FRAC))
        tot_c += c
        tot_d += d_
        new_c[k].append(c)
        new_d[k].append(d_)
        cum_c[k].append(ANCHOR_C + tot_c)
        cum_d[k].append(ANCHOR_D + tot_d)

print("  paths simulated:", NPATH)


# =============================================================================
# SECTION 9 -- quantiles, recalibration, self-checks, CSV
# =============================================================================
hr("9.  QUANTILES, SELF-CHECKS, CSV")


def quantiles(v):
    s = sorted(v)
    n = len(s)
    out = []
    for q in QLEV:
        x = (q / 100.0) * (n - 1)
        i = int(math.floor(x))
        f = x - i
        out.append(s[i] * (1 - f) + s[min(i + 1, n - 1)] * f)
    return out


def recal(qs):
    med = qs[QLEV.index(50)]
    return [med + CAL * (q - med) for q in qs]


QNC = [recal(quantiles(new_c[k])) for k in range(4)]
QND = [recal(quantiles(new_d[k])) for k in range(4)]
QCC = [recal(quantiles(cum_c[k])) for k in range(4)]
QCD = [recal(quantiles(cum_d[k])) for k in range(4)]


def tidy(qs, floor=0):
    out = [max(floor, int(round(q))) for q in qs]
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1])
    return out


NC = [tidy(q) for q in QNC]
ND = [tidy(q) for q in QND]
CC = [tidy(q, ANCHOR_C) for q in QCC]
CD = [tidy(q, ANCHOR_D) for q in QCD]

# +1 cumulative must equal anchor + +1 new at EVERY quantile (true on every path)
CC[0] = [ANCHOR_C + x for x in NC[0]]
CD[0] = [ANCHOR_D + x for x in ND[0]]
# cumulative non-decreasing across horizons at each quantile level
for k in range(1, 4):
    CC[k] = [max(CC[k][i], CC[k - 1][i]) for i in range(len(QLEV))]
    CD[k] = [max(CD[k][i], CD[k - 1][i]) for i in range(len(QLEV))]

print("  metric  type        h   date         lo90    lo50   median    hi50    hi90")
for nm, arr in (("cases", NC), ("deaths", ND)):
    for k in range(4):
        q = arr[k]
        print("  %-6s  new        +%d  %s  %7d %7d %7d %7d %7d"
              % (nm, k + 1, HORIZONS[k], q[0], q[4], q[9], q[14], q[18]))
for nm, arr in (("cases", CC), ("deaths", CD)):
    for k in range(4):
        q = arr[k]
        print("  %-6s  cumulative +%d  %s  %7d %7d %7d %7d %7d"
              % (nm, k + 1, HORIZONS[k], q[0], q[4], q[9], q[14], q[18]))

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date"] + QCOLS

ROWS = []
for metric, newq, cumq in (("cases", NC, CC), ("deaths", ND, CD)):
    for typ, arr in (("new", newq), ("cumulative", cumq)):
        for k in range(4):
            ROWS.append([str(FORECAST_DATE), str(anchor_date), str(DAYS[k]), "DRC",
                         metric, typ, "+%d" % (k + 1), str(HORIZONS[k])] + [str(v) for v in arr[k]])

# ---- self-checks -------------------------------------------------------------
ok = True


def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("  FAIL:", msg)


check(len(ROWS) == 16, "16 data rows")
for r in ROWS:
    vals = [int(v) for v in r[8:]]
    check(all(v >= 0 for v in vals), "non-negative: %s" % r[:8])
    check(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)), "ascending: %s" % r[:8])
for k in range(4):
    check(all(v >= ANCHOR_C for v in CC[k]), "cumulative cases >= anchor at +%d" % (k + 1))
    check(all(v >= ANCHOR_D for v in CD[k]), "cumulative deaths >= anchor at +%d" % (k + 1))
    if k:
        check(all(CC[k][i] >= CC[k - 1][i] for i in range(19)), "cases cumulative non-decreasing +%d" % (k + 1))
        check(all(CD[k][i] >= CD[k - 1][i] for i in range(19)), "deaths cumulative non-decreasing +%d" % (k + 1))
check(all(CC[0][i] == ANCHOR_C + NC[0][i] for i in range(19)), "+1 cases cumulative = anchor + new")
check(all(CD[0][i] == ANCHOR_D + ND[0][i] for i in range(19)), "+1 deaths cumulative = anchor + new")
check(DAYS == [8, 15, 22, 29], "days_from_anchor")
check(HEADER[:8] == ["forecast_date", "anchor_date", "days_from_anchor", "country",
                     "metric", "type", "horizon", "horizon_date"], "header")

ref = os.path.join(OUTDIR, "2026-10-20_full.csv")
with open(ref, newline="", encoding="utf-8") as fh:
    check(fh.readline().strip() == ",".join(HEADER), "header identical to the previous run's")

print("  self-checks:", "ALL PASS" if ok else "FAILURES ABOVE")
if not ok:
    sys.exit(1)

with open(OUTCSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(HEADER)
    w.writerows(ROWS)
print("  written:", os.path.relpath(OUTCSV, ROOT))

hr("SUMMARY")
print("  anchor            %s   cases %d   deaths %d" % (anchor_date, ANCHOR_C, ANCHOR_D))
print("  central growth    %+.2f %%/week at +1, damped by PHI=%.2f to %+.2f %%/week at +4"
      % (100.0 * (math.exp(G_CEN) - 1), PHI,
         100.0 * (math.exp(G_CEN * PHI ** (29 / 7.0)) - 1)))
print("  psi'              %.4f at the anchor, drift %+.5f /week" % (PSI0, PSI_DRIFT))
print("  median path, new cases     %5d %5d %5d %5d" % tuple(NC[k][9] for k in range(4)))
print("  median path, new deaths    %5d %5d %5d %5d" % tuple(ND[k][9] for k in range(4)))
print("  median path, cum cases     %5d %5d %5d %5d" % tuple(CC[k][9] for k in range(4)))
print("  median path, cum deaths    %5d %5d %5d %5d" % tuple(CD[k][9] for k in range(4)))
print("  implied cumulative CFR at +4: %.2f %%" % (100.0 * CD[3][9] / CC[3][9]))
