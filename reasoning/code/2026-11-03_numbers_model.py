#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
DRC 2026 Bundibugyo virus disease (BDBV) outbreak
REPORTED CONFIRMED CASE AND DEATH NUMBER FORECAST  --  run of 2026-11-03
=============================================================================

Produces  forecasts/numbers/2026-11-03_full.csv  (16 rows + header) and prints
the whole derivation.  Deterministic: pure standard library, no network, fixed
seed.  Re-running reproduces the CSV byte-for-byte.

TARGET
    Reported, laboratory-CONFIRMED national cumulative cases and deaths
    (`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`
    in data/processed/DRC_numerical_data_daily.csv) and the increments between
    horizons, as they will appear in that series.  DRC only.
    This forecasts REPORTED COUNTS ONLY -- not true epidemic size, not the
    timing of a curve-shape change, not spillover, not under-ascertainment.

FRAME (pipeline runtime contract, supplied verbatim by the orchestrator)
    forecast_date      2026-11-03 (Tuesday)
    information cutoff 2026-11-03T01:05Z
    anchor_date        2026-10-31 (Saturday) -- latest date in the reference
                       series carrying cumulative confirmed cases/deaths
    anchors            10467 confirmed cases / 5103 confirmed deaths
    horizons +1..+4    2026-11-08, 2026-11-15, 2026-11-22, 2026-11-29
    days_from_anchor   8, 15, 22, 29
                       -> the +1 bridging interval spans EIGHT days
                          (2026-11-01 .. 2026-11-08 inclusive), the +2..+4
                          windows seven days each.  The whole forecast is
                          built on a DAILY intensity lambda(d) and summed over
                          each window, so unequal windows need no ad-hoc
                          weighting anywhere.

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
    section 5  21-day aggregate growth read (own, from the series)
    section 6  deaths: community/CTE lag weight, psi level + damped trend,
               provincial-mix drift
    section 7  scoring of every prior run -> empirical recalibration
    section 8  Monte-Carlo simulation (one joint predictive distribution)
    section 9  quantiles, self-checks, CSV write

No forecast number is typed in by hand.  Every CSV value falls out of the
parameters in section P applied to the in-repo series.
"""

import csv
import glob
import math
import os
import random
import statistics
import sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(ROOT, "forecasts", "numbers")
OUTCSV = os.path.join(OUTDIR, "2026-11-03_full.csv")

FORECAST_DATE = date(2026, 11, 3)
CUTOFF = date(2026, 11, 3)            # information cutoff 2026-11-03T01:05Z
SEED = 20261103
NPATH = 150000

QLEV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
         "hi80", "hi90"]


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

CUM_C, CUM_D, ISOL = {}, {}, {}
with open(SERIES, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        d = date.fromisoformat(r["date"])
        if d > CUTOFF:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            CUM_C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            CUM_D[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_suspected_cases_in_isolation"].strip():
            ISOL[d] = int(r["national_suspected_cases_in_isolation"])

anchor_date = max(max(CUM_C), max(CUM_D))
ANCHOR_C = CUM_C[max(d for d in CUM_C if d <= anchor_date)]
ANCHOR_D = CUM_D[max(d for d in CUM_D if d <= anchor_date)]

print("  series file      %s" % os.path.relpath(SERIES, ROOT))
print("  rows <= cutoff   cases %d, deaths %d" % (len(CUM_C), len(CUM_D)))
print("  anchor_date      %s (%s)" % (anchor_date, anchor_date.strftime("%A")))
print("  anchor cases     %d" % ANCHOR_C)
print("  anchor deaths    %d" % ANCHOR_D)
print("  cumulative reported CFR at anchor  %.4f %%" % (100.0 * ANCHOR_D / ANCHOR_C))

assert anchor_date == date(2026, 10, 31), anchor_date
assert ANCHOR_C == 10467 and ANCHOR_D == 5103
assert max(CUM_C) == anchor_date and max(CUM_D) == anchor_date, \
    "both columns must end on the anchor (no trailing one-sided gap)"

HORIZONS = [date(2026, 11, 8), date(2026, 11, 15), date(2026, 11, 22), date(2026, 11, 29)]
DAYS = [(h - anchor_date).days for h in HORIZONS]          # 8, 15, 22, 29
WSTART = [1] + [DAYS[k - 1] + 1 for k in range(1, 4)]      # 1, 9, 16, 23
assert DAYS == [8, 15, 22, 29]
for h in HORIZONS:
    assert h.weekday() == 6 and h > FORECAST_DATE
print("  horizons         " + ", ".join("%s(+%d, %dd)" % (HORIZONS[k], k + 1, DAYS[k])
                                        for k in range(4)))

# --- gaps in the reference series -------------------------------------------
# 2026-10-07 / 2026-10-08:  both columns blank (the sitreps exist but were not
#     ingested).  Filled from INSP N 146 / N 147 as quoted verbatim in
#     data/spread-summaries/spread_summary.json.
INSP_FILL_C = {date(2026, 10, 7): 8787, date(2026, 10, 8): 8845}
INSP_FILL_D = {date(2026, 10, 7): 4242, date(2026, 10, 8): 4275}
# 2026-10-30:  the DEATHS cell only is blank.  INSP N 169 published 5372 that
#     day, a figure that incorporates a retrospective Ituri data-harmonisation
#     (+314) which INSP's own N 170 then did NOT carry forward: N 170 reports
#     5103 = 5026 (29 Oct) + 32 (deaths of 30 Oct) + 45 (deaths of 31 Oct).
#     The processed series therefore drops the 30 Oct deaths cell.  For the
#     DAILY tables only, 30 Oct is reconstructed on the un-harmonised track
#     from INSP's own deaths-of-the-day figures, which close exactly on 31 Oct.
INSP_FILL_D[date(2026, 10, 30)] = 5026 + 32
assert INSP_FILL_D[date(2026, 10, 30)] + 45 == ANCHOR_D
NO_SITREP = date(2026, 10, 3)       # residual day: no INSP report in the repo
print("  gaps handled     2026-10-07/08 filled from INSP N146/N147; "
      "2026-10-30 deaths reconstructed as 5058 (un-harmonised track)")
print("  excluded from the daily GLM: %s (no sitrep; its increment is a residual)"
      % NO_SITREP)


# =============================================================================
# SECTION B -- in-repo INSP daily tables (from the qualitative summaries)
# =============================================================================
hr("B.  INSP DAILY TABLES TRANSCRIBED FROM THE IN-REPO SUMMARIES")

# Provincial splits of the day's new confirmed cases, INSP N 149 - N 170,
# quoted verbatim in data/spread-summaries/spread_summary.json (DRC country
# record).  Keys: Ituri, NK (Nord-Kivu), HU (Haut-Uele), Other.
PROV = {
    date(2026, 10, 10): {"Ituri": 30, "NK": 25, "HU": 7, "Other": 2},
    date(2026, 10, 11): {"Ituri": 56, "NK": 28, "HU": 4, "Other": 0},
    date(2026, 10, 12): {"Ituri": 40, "NK": 27, "HU": 8, "Other": 4},
    date(2026, 10, 13): {"Ituri": 41, "NK": 25, "HU": 2, "Other": 0},
    date(2026, 10, 14): {"Ituri": 31, "NK": 28, "HU": 5, "Other": 1},
    date(2026, 10, 15): {"Ituri": 41, "NK": 22, "HU": 1, "Other": 7},
    date(2026, 10, 16): {"Ituri": 44, "NK": 14, "HU": 7, "Other": 2},
    date(2026, 10, 17): {"Ituri": 27, "NK": 9, "HU": 2, "Other": 2},
    date(2026, 10, 18): {"Ituri": 42, "NK": 48, "HU": 7, "Other": 0},
    date(2026, 10, 19): {"Ituri": 43, "NK": 33, "HU": 6, "Other": 3},
    date(2026, 10, 20): {"Ituri": 37, "NK": 29, "HU": 0, "Other": 1},
    date(2026, 10, 21): {"Ituri": 40, "NK": 27, "HU": 4, "Other": 0},
    date(2026, 10, 22): {"Ituri": 27, "NK": 20, "HU": 4, "Other": 0},
    date(2026, 10, 23): {"Ituri": 28, "NK": 29, "HU": 2, "Other": 1},
    date(2026, 10, 24): {"Ituri": 44, "NK": 39, "HU": 5, "Other": 0},
    date(2026, 10, 25): {"Ituri": 32, "NK": 58, "HU": 0, "Other": 6},
    date(2026, 10, 26): {"Ituri": 36, "NK": 36, "HU": 6, "Other": 3},
    date(2026, 10, 27): {"Ituri": 31, "NK": 16, "HU": 2, "Other": 3},
    date(2026, 10, 28): {"Ituri": 40, "NK": 30, "HU": 6, "Other": 2},
    date(2026, 10, 29): {"Ituri": 28, "NK": 45, "HU": 3, "Other": 1},
    date(2026, 10, 30): {"Ituri": 34, "NK": 25, "HU": 4, "Other": 0},
    date(2026, 10, 31): {"Ituri": 32, "NK": 18, "HU": 3, "Other": 0},
}

# Daily split of confirmed deaths into community deaths confirmed by
# post-mortem swab and deaths of already-confirmed patients in treatment
# centres (same source).  (community, CTE)
DSPLIT = {
    date(2026, 10, 10): (13, 8), date(2026, 10, 11): (37, 8),
    date(2026, 10, 12): (18, 11), date(2026, 10, 13): (20, 11),
    date(2026, 10, 14): (22, 15), date(2026, 10, 15): (18, 14),
    date(2026, 10, 16): (18, 8), date(2026, 10, 17): (9, 16),
    date(2026, 10, 18): (30, 11), date(2026, 10, 19): (29, 15),
    date(2026, 10, 20): (23, 18), date(2026, 10, 21): (23, 18),
    date(2026, 10, 22): (12, 18), date(2026, 10, 23): (31, 15),
    date(2026, 10, 24): (26, 12), date(2026, 10, 25): (40, 6),
    date(2026, 10, 26): (28, 13), date(2026, 10, 27): (20, 12),
    date(2026, 10, 28): (18, 14), date(2026, 10, 29): (20, 14),
    date(2026, 10, 30): (23, 9), date(2026, 10, 31): (26, 19),
}

# National samples analysed per day, INSP via data/npi-summaries/npi_summary.json
# (and the same figures inside the sitrep narratives in spread_summary.json).
SAMPLES = {
    date(2026, 9, 27): 270, date(2026, 9, 28): 380, date(2026, 9, 29): 328,
    date(2026, 9, 30): 474, date(2026, 10, 1): 452, date(2026, 10, 2): 323,
    date(2026, 10, 4): 331, date(2026, 10, 5): 311, date(2026, 10, 6): 523,
    date(2026, 10, 7): 393, date(2026, 10, 8): 390, date(2026, 10, 9): 431,
    date(2026, 10, 10): 445, date(2026, 10, 11): 423, date(2026, 10, 12): 419,
    date(2026, 10, 13): 394, date(2026, 10, 14): 506, date(2026, 10, 15): 462,
    date(2026, 10, 16): 455,   # national total reconstructed from the
                               # provincial laboratory lines (155+239+28+7+26)
    date(2026, 10, 17): 411, date(2026, 10, 18): 500, date(2026, 10, 19): 514,
    date(2026, 10, 20): 462, date(2026, 10, 21): 580, date(2026, 10, 22): 545,
    date(2026, 10, 23): 450, date(2026, 10, 24): 512, date(2026, 10, 25): 479,
    date(2026, 10, 26): 383, date(2026, 10, 27): 474, date(2026, 10, 28): 488,
    date(2026, 10, 29): 430, date(2026, 10, 30): 439, date(2026, 10, 31): 421,
}
# 2026-10-03 has no sitrep in the repository, so no throughput figure; it is
# imputed at the mean of the six observed days of its own week.
print("  provincial daily splits   %d days (%s .. %s)"
      % (len(PROV), min(PROV), max(PROV)))
print("  community/CTE death split %d days" % len(DSPLIT))
print("  daily samples analysed    %d days" % len(SAMPLES))


# =============================================================================
# SECTION P -- EVERY JUDGEMENT CALL, AS A NAMED PARAMETER
# =============================================================================

# ---------------------------------------------------------------- central path
# Weight on the previous week when setting the current weekly level.  The two
# most recent anchor-aligned weeks are 509 and 503 -- essentially identical --
# so this parameter barely moves the level this run; it is kept at the previous
# run's value for continuity rather than retuned.
LEVEL_BLEND_PREV = 0.25

# Weights of the five growth reads blended into G_CEN.
#  BASE = pure persistence (G_BASE = 0): "next week looks like this week".
#         The outbreak-specific rolling-origin evaluation (medRxiv preprint
#         2026.07.28.26359159) found a recent-increment BASELINE was the most
#         accurate point forecaster for confirmed cases at every horizon in
#         THIS outbreak, with optimal ensemble weight ~0.8-0.9 on it.  That is
#         direct evidence for a large persistence weight; it gets the plurality
#         here but not 0.85, because the structural reads below do carry
#         information the baseline throws away.
#  TOP  = weekly OLS (4..8-week windows) + daily Poisson GLM on the series
#  BU   = provincial bottom-up (Ituri / Nord-Kivu / Haut-Uele / other)
#  LAB  = throughput x positivity decomposition, each component mean-reverted
#  D21  = own 21-day-over-21-day aggregate from the reference series
W_BASE, W_TOP, W_BU, W_LAB, W_D21 = 0.35, 0.28, 0.17, 0.11, 0.09
G_BASE = 0.0

# Window spans for G_TOP.  The anchor week (503) is BELOW the weekly level of
# mid-September (596 to 2026-09-12) and late August (527-569), so the series
# over the last ten weeks is flat-to-declining while the last four weeks are
# steeply rising: the four-week slope measures the recovery out of the
# late-September trough (395 in the week to 2026-09-26), not a trend.  The
# window ensemble is therefore run from the shortest span that can estimate a
# slope at all out to ten weeks / seventy days -- long enough to straddle the
# trough on both sides, short enough to stay inside the post-July reporting
# regime and clear of the only true backlog dump in this outbreak
# (2026-07-22, fifteen weeks before the anchor).  Pooling overlapping windows
# by inverse variance is a transparent shrinkage device, not an independent
# meta-analysis; it is used because the window choice, not the data, is what
# drives a single-window answer here.
OLS_MIN_WEEKS, OLS_MAX_WEEKS = 4, 10
GLM_DAYS = (28, 35, 42, 49, 56, 63, 70)

# Damping of the instantaneous growth rate with horizon:
# gamma(s) = G_CEN * PHI**(s/7).  Funk et al. 2019 (PLOS Comput Biol) find
# epidemic growth forecasts lose skill fast beyond 1-2 weeks, so the trend is
# not carried at full strength to +4.
PHI = 0.85

# Damping applied to every provincial growth rate before recombining them, and
# the size below which a province is pooled into "other" at the national rate.
PROV_DAMP = 0.50
SMALL_COMPONENT_MIN_WEEKLY = 20.0

# Mean reversion applied to the two factors of the laboratory decomposition.
# Last run throughput was surging (+11 %/week) and positivity falling; this
# week the surge REVERSED (3563 -> 3114 samples, -12.6 %) while positivity rose
# (14.29 % -> 16.15 %).  Over four weeks neither factor has a trend that can be
# distinguished from oscillation, so both are damped by the SAME factor and the
# read is honestly a shrinkage of the 4-week case trend, not an independent
# signal; it is weighted accordingly (W_LAB above).
THRU_DAMP = 0.50
POS_DAMP = 0.50

# 21-day aggregate read.  WHO external situation report 23 (data as of
# 2026-10-19, in spread_summary.json) gave +10.4 % cases / +7.5 % deaths over
# 21-day periods; that is now 12 days stale, so the same comparison is
# recomputed from the reference series itself to 2026-10-31 and WHO's figure is
# printed alongside as a check.
D21_PERIOD = 21
WHO_SR23_CASE_RATIO = 1466.0 / 1328.0      # for printing / comparison only
WHO_SR23_DEATH_RATIO = 692.0 / 644.0

# ---------------------------------------------------------------------- deaths
# Share of CTE (treatment-centre) deaths that fall in the SAME 7-day window as
# the confirmation of the case.  Community deaths are confirmed by the
# post-mortem swab itself, so they are contemporaneous with the case count by
# construction; CTE deaths follow confirmation by roughly a week.
CTE_SAME_WINDOW = 0.35

# psi' = reported confirmed deaths per lag-weighted reported confirmed case.
PSI_WEEKS = 8
PSI_HALFLIFE_W = 3.0
PSI_TREND_WEEKS = 6
PSI_LEVEL_BLEND_TREND = 0.50
PSI_TREND_DAMP = 0.30
PSI_TREND_CAP = 0.015          # per week, absolute
PSI_TOTAL_DRIFT_CAP = 0.030    # over the whole 29-day horizon
PSI_FLOOR, PSI_CEIL = 0.38, 0.64

# Provincial-mix drift of psi'.  Cumulative confirmed-case fatality by province
# at the anchor, from INSP N 170 via spread_summary.json: Ituri 3483/7412,
# Nord-Kivu 1382/2479, Haut-Uele 204/460, everything else at the national rate.
PSI_MIX_DAMP = 0.50
PSI_MIX_CAP = 0.020            # per week, absolute
PROV_CFR = {"Ituri": 3483.0 / 7412.0, "NK": 1382.0 / 2479.0,
            "HU": 204.0 / 460.0, "Other": 5103.0 / 10467.0}

# ------------------------------------------------------- pharmaceutical effect
# Assessed, not assumed.  At the anchor (INSP/Africa CDC via pharma_summary.json,
# 31 Oct 2026): Ervebo vaccination of front-line providers in Ituri cumulative
# 2448; Bas-Uele's compassionate campaign ENDED at 1943 of 13 202 targeted
# (14.7 %) with its ultra-cold-chain units still not operational; Nord-Kivu 800
# of 7105 expected in Beni; Haut-Uele stopped on 27 Oct when the Isiro PEV
# generator failed; Tshopo awaiting activation of the PEV continuity plan.
# Fewer than ~5 500 people vaccinated in total, front-line-worker targeted, and
# cross-protection of a Zaire-vectored vaccine against the Bundibugyo strain is
# under study rather than established.  Therapeutics (PARTNERS, EBO-PEP,
# ORACLE-BDBV, TUMAINI) remain at trial-enrolment scale.  None of this can move
# a NATIONAL REPORTED count of ~500 confirmations a week inside 29 days, so the
# modelled effect is zero; the chance that the response bites harder than
# expected is carried by the control regime below, not by a vaccine term.
PHARMA_EFFECT_PER_WEEK = 0.0

# ----------------------------------------------------------------- uncertainty
# The path's own growth rate is the damped central trend plus an undamped
# per-path offset, an undamped random walk that gains a fresh step each window,
# and a regime shift.  The shocks are NOT damped: forecast uncertainty must not
# shrink with horizon.
SD_RW = 0.055          # fresh step on the weekly rate, each window
SD_OFFSET = 0.045      # one-per-path persistent weekly rate offset
SD_REPORT = 0.060      # one-per-window publication-calendar shock on the level

# Regime mixture, active from +2.  Mildly CONTROL-tilted this run (last run was
# expansion-tilted).  For control: two flat weeks at the top of a five-week
# rise; the epicentre Ituri has fallen three weeks running in weekly
# confirmations (280 -> 261 -> 233); the Nord-Kivu alert-verification backlog
# that stood at 626 unverified alerts on 23 Oct had cleared to 37 unverified of
# 3246 and only 12 uninvestigated validated suspects on 31 Oct; the isolation
# census is flat (weekly mean 1036 -> 1012); contacts under follow-up flat at
# ~36-38k.  Against control: Nord-Kivu confirmations still rose (153 -> 225 ->
# 228) with treatment capacity at 87.3 % occupancy and 143 patients managed
# outside treatment/transit centres; a 67th health zone (Yakoma, Nord-Ubangi)
# appeared on 28 Oct; national contact follow-up is 86.6 %, below the 95 %
# target and only 79.3 % in Nord-Kivu (66.2 % at Beni); a point-of-control hut
# was burned at Maboya on the night of 29-30 Oct, Butuhe has been closed since
# 26 September, an ETC building was burned at Bafwasende and provider strikes
# continue in Tshopo and Bas-Uele.  Magnitudes are symmetric so the mixture
# widens without moving the median; only the probabilities differ, slightly.
P_CONTROL = 0.30
G_CONTROL = -0.095
P_EXPANSION = 0.26
G_EXPANSION = 0.095

# Negative-binomial reporting noise on the window counts (gamma-Poisson).
NB_SIZE_CASES = 120.0
NB_SIZE_DEATHS = 160.0
# psi' shocks: one persistent per path, one fresh per horizon.
PSI_SPREAD = 0.050
PSI_WALK = 0.040

# Retrospective backlog dump on CASES.  The only comparable event in this
# outbreak is 2026-07-22 (+369 cases / +236 deaths in one day).  Nothing of that
# scale has happened since, and the alert pipeline is currently clearing, so the
# weekly probability is kept at the previous run's modest value.
P_BACKLOG = 0.10
BACKLOG_MEDIAN = 115.0
BACKLOG_LOGSD = 0.55
BACKLOG_DEATH_FRAC = 0.60

# ---- NEW THIS RUN: the pending Ituri death harmonisation --------------------
# INSP N 169 (reporting day 30 Oct 2026) published cumulative national deaths of
# 5372 and a CFR of 51.6 %, incorporating a retrospective data-harmonisation
# carried out on 29 Oct between the national data-management pillar and Ituri's
# incident-management team, affecting 97 % of Ituri's health zones and raising
# the province's cumulative deaths from 3436 to 3750 (3769 in the provincial
# table).  INSP N 170 (31 Oct) did NOT carry it forward: it reports 5103, which
# is exactly the un-harmonised track.  The processed series therefore has a hole
# at 30 Oct for deaths and sits on the un-harmonised track at the anchor.
# BUT Africa CDC carried the revision into its continental brief of 1 Nov 2026
# (national CFR 51.6 %), so the reconciliation exists and is propagating.  If it
# is reinstated and persists, the reference series gains ~+314 confirmed deaths
# in a single publication day -- more than a normal week's deaths.
# This is modelled explicitly as a one-off step on a uniformly drawn day of the
# 29-day horizon.  It affects DEATHS ONLY: N 169's case total (10 414) is on the
# ordinary track (10 351 + 63), so the harmonisation did not touch cases.
P_HARMONISATION = 0.30         # over the whole 29-day window
HARM_DEATHS_MEDIAN = 314.0     # 5372 - (5026 + 32) = 314
HARM_LOGSD = 0.50              # the reconciled figure could differ, it could be
                               # absorbed only partly, and Nord-Kivu or
                               # Haut-Uele could be harmonised too
HARM_CASE_FRAC = 0.0           # cases were untouched by the 29 Oct exercise

# Empirical recalibration.  Only runs from CAL_SAMPLE_FROM onward are used:
# they are the ones issued with the current 19-quantile schema and the current
# method family.  Only a fraction of the measured correction is applied, and it
# is clamped, because the scorable rows come from a handful of runs and are
# strongly correlated.
CAL_SAMPLE_FROM = "2026-09-29"
CAL_APPLY = 0.30
CAL_MIN, CAL_MAX = 0.90, 1.35

random.seed(SEED)


# =============================================================================
# SECTION 1 -- weekly series and reporting-artifact checks
# =============================================================================
hr("1.  WEEKLY SERIES (windows ending on the anchor weekday, Saturday)")


def weekly(cum, end, n):
    out = []
    for i in range(n):
        hi = end - timedelta(days=7 * i)
        lo = hi - timedelta(days=7)
        if hi in cum and lo in cum:
            out.append((hi, cum[hi] - cum[lo]))
    out.reverse()
    return out


WC = weekly(CUM_C, anchor_date, 12)
WD = weekly(CUM_D, anchor_date, 12)
WDm = dict(WD)


def wk_samples(end):
    vals, miss = [], 0
    for j in range(7):
        d = end - timedelta(days=j)
        if d in SAMPLES:
            vals.append(SAMPLES[d])
        else:
            miss += 1
    if not vals:
        return None, miss
    return sum(vals) + miss * (sum(vals) / len(vals)), miss


print("  week ending    cases   d%%     deaths   d%%    samples  positivity  isolation")
prevc = prevd = None
SAMP_W = {}
for hi, c in WC:
    d = WDm.get(hi)
    s, miss = wk_samples(hi)
    if s:
        SAMP_W[hi] = s
    iso = [ISOL[hi - timedelta(days=j)] for j in range(7) if hi - timedelta(days=j) in ISOL]
    print("  %s   %4d  %+6.1f   %4s  %+6.1f   %7s   %8s   %6s"
          % (hi, c,
             100.0 * (c / prevc - 1) if prevc else float("nan"),
             d if d is not None else "-",
             100.0 * (d / prevd - 1) if (prevd and d) else float("nan"),
             ("%.0f%s" % (s, "*" if miss else "")) if s else "-",
             ("%.2f%%" % (100.0 * c / s)) if s else "-",
             ("%.0f" % (sum(iso) / len(iso))) if iso else "-"))
    prevc, prevd = c, d
print("  * one day of the week imputed at that week's own mean (2026-10-03, no sitrep)")

W0 = WC[-1][1]          # anchor week cases
W1 = WC[-2][1]          # week before
D0 = WDm[WC[-1][0]]
print("  anchor week: %d cases / %d deaths  (%.2f cases/day, %.2f deaths/day)"
      % (W0, D0, W0 / 7.0, D0 / 7.0))

# --- daily increments --------------------------------------------------------
cum_c_filled = dict(CUM_C); cum_c_filled.update(INSP_FILL_C)
cum_d_filled = dict(CUM_D); cum_d_filled.update(INSP_FILL_D)
DAILY_C, DAILY_D = {}, {}
for d in sorted(cum_c_filled):
    p = d - timedelta(days=1)
    if p in cum_c_filled:
        DAILY_C[d] = cum_c_filled[d] - cum_c_filled[p]
for d in sorted(cum_d_filled):
    p = d - timedelta(days=1)
    if p in cum_d_filled:
        DAILY_D[d] = cum_d_filled[d] - cum_d_filled[p]

print()
print("  reporting-artifact checks")
recent = [(d, DAILY_C[d]) for d in sorted(DAILY_C) if d >= date(2026, 9, 1)]
mx = max(recent, key=lambda t: t[1])
print("   - largest single-day case increment since 2026-09-01: +%d on %s%s"
      % (mx[1], mx[0], "  (no-sitrep residual)" if mx[0] == NO_SITREP else ""))
print("   - anchor week daily cases : %s  (sum %d)"
      % (", ".join(str(DAILY_C[anchor_date - timedelta(days=j)]) for j in range(6, -1, -1)), W0))
print("   - anchor week daily deaths: %s  (sum %d)"
      % (", ".join(str(DAILY_D[anchor_date - timedelta(days=j)]) for j in range(6, -1, -1)), D0))
dcl = sorted(DAILY_C[anchor_date - timedelta(days=j)] for j in range(7))
ddl = sorted(DAILY_D[anchor_date - timedelta(days=j)] for j in range(7))
print("   - drop each series' largest day: %d cases / %d deaths over six days "
      "= %.0f / %.0f on a seven-day basis"
      % (sum(dcl[:-1]), sum(ddl[:-1]), sum(dcl[:-1]) * 7 / 6.0, sum(ddl[:-1]) * 7 / 6.0))
print("   - INSP's daily positives equal the day's new confirmations wherever both")
print("     appear, so weekly cases = throughput x positivity mechanically (section 4)")
print("   - right-truncation is not an issue: the target is the cumulative value AS")
print("     REPORTED on the horizon date, and INSP publishes a cumulative every day")
print("   - the 30 Oct deaths hole is a HARMONISATION artefact, not a reporting lag;")
print("     it is modelled explicitly as an upside step (section P, P_HARMONISATION)")

# the transcribed tables must close on the series
for hi, c in WC[-3:]:
    ps = sum(sum(PROV[hi - timedelta(days=j)].values()) for j in range(7)
             if hi - timedelta(days=j) in PROV)
    print("   - provincial table week to %s: %d vs series %d (rescaled in section 3)"
          % (hi, ps, c))
dsum = sum(sum(DSPLIT[hi - timedelta(days=j)]) for hi in [w[0] for w in WC[-3:]] for j in range(7)
           if hi - timedelta(days=j) in DSPLIT)
dser = sum(WDm[w[0]] for w in WC[-3:])
print("   - community+CTE death split over the last three weeks: %d vs series %d"
      % (dsum, dser))


# =============================================================================
# SECTION 2 -- top-down growth
# =============================================================================
hr("2.  TOP-DOWN GROWTH  (weekly OLS over several windows + daily Poisson GLM)")


def ols_log(vals):
    n = len(vals)
    y = [math.log(v) for v in vals]
    xb = (n - 1) / 2.0
    yb = sum(y) / n
    sxx = sum((i - xb) ** 2 for i in range(n))
    sxy = sum((i - xb) * (y[i] - yb) for i in range(n))
    b = sxy / sxx
    a = yb - b * xb
    resid = [y[i] - (a + b * i) for i in range(n)]
    s2 = sum(r * r for r in resid) / (n - 2) if n > 2 else 0.0064
    return b, max(math.sqrt(s2 / sxx), 0.010)


print("  Window ensemble.  Every window from OLS_MIN_WEEKS to OLS_MAX_WEEKS is fitted")
print("  and the estimates are pooled by inverse variance.  The spread across windows")
print("  is itself the finding: windows that start inside the late-September trough")
print("  measure the recovery out of it, windows that start before it do not.")
print()
print("  window   slope/wk    %/wk      se")
ols = []
for n in range(OLS_MIN_WEEKS, OLS_MAX_WEEKS + 1):
    b, se = ols_log([c for _, c in WC[-n:]])
    ols.append((b, se))
    print("  %d weeks  %+8.5f  %+6.2f   %.5f" % (n, b, 100.0 * (math.exp(b) - 1), se))
wsum = sum(1.0 / (se * se) for _, se in ols)
G_OLS = sum(b / (se * se) for b, se in ols) / wsum
print("  inverse-variance weighted OLS slope      G_OLS = %+.5f  (%+.2f %%/week)"
      % (G_OLS, 100.0 * (math.exp(G_OLS) - 1)))


def poisson_glm(obs, days_back):
    xs, ys = [], []
    for i in range(days_back):
        d = anchor_date - timedelta(days=i)
        if d not in obs or d == NO_SITREP:
            continue
        row = [1.0, -i / 7.0] + [1.0 if d.weekday() == j else 0.0 for j in range(6)]
        xs.append(row)
        ys.append(float(obs[d]))
    p = 8
    beta = [math.log(sum(ys) / len(ys))] + [0.0] * (p - 1)
    for _ in range(60):
        XtWX = [[0.0] * p for _ in range(p)]
        XtWz = [0.0] * p
        for row, y in zip(xs, ys):
            mu = math.exp(min(sum(row[j] * beta[j] for j in range(p)), 20.0))
            z = sum(row[j] * beta[j] for j in range(p)) + (y - mu) / mu
            for a in range(p):
                XtWz[a] += mu * row[a] * z
                for b2 in range(p):
                    XtWX[a][b2] += mu * row[a] * row[b2]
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
        nb_ = [M[r][p] for r in range(p)]
        done = max(abs(nb_[j] - beta[j]) for j in range(p)) < 1e-10
        beta = nb_
        if done:
            break
    chi2 = 0.0
    XtWX = [[0.0] * p for _ in range(p)]
    for row, y in zip(xs, ys):
        mu = math.exp(sum(row[j] * beta[j] for j in range(p)))
        chi2 += (y - mu) ** 2 / mu
        for a in range(p):
            for b2 in range(p):
                XtWX[a][b2] += mu * row[a] * row[b2]
    disp = chi2 / max(len(ys) - p, 1)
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
    return beta[1], math.sqrt(max(A[1][p + 1] * disp, 1e-10)), disp, len(ys)


glm = []
print()
print("  daily Poisson GLM (log link, intercept + time + day-of-week)")
for db in GLM_DAYS:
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

PW = []
for hi, c in WC[-4:]:
    if any(hi - timedelta(days=j) not in PROV for j in range(7)):
        continue                      # incomplete week: the splits start 10 Oct
    agg = {"Ituri": 0.0, "NK": 0.0, "HU": 0.0, "Other": 0.0}
    for j in range(7):
        for k, v in PROV[hi - timedelta(days=j)].items():
            agg[k] += v
    raw = sum(agg.values())
    sc = c / raw
    PW.append((hi, {k: v * sc for k, v in agg.items()}, raw, c))

print("  week ending     Ituri      NK      HU   Other   raw  series  scale")
for hi, a, raw, c in PW:
    print("  %s  %7.1f %7.1f %7.1f %7.1f  %4d  %4d   %.4f"
          % (hi, a["Ituri"], a["NK"], a["HU"], a["Other"], raw, c, c / raw))

last = PW[-1][1]
mean3 = {k: sum(p[1][k] for p in PW[-3:]) / 3.0 for k in last}
big = [k for k in ("Ituri", "NK", "HU", "Other") if mean3[k] >= SMALL_COMPONENT_MIN_WEEKLY]
small = [k for k in ("Ituri", "NK", "HU", "Other") if k not in big]
print("  components modelled separately: %s   pooled at the national rate: %s"
      % (", ".join(big), ", ".join(small) if small else "(none)"))

print("  province   raw g/week   damped   projected week +1")
proj = 0.0
for k in big:
    b, _ = ols_log([max(p[1][k], 0.5) for p in PW[-3:]])
    dmp = PROV_DAMP * b
    nxt = last[k] * math.exp(dmp)
    proj += nxt
    print("  %-8s  %+10.4f  %+8.4f   %8.1f" % (k, b, dmp, nxt))
pool = sum(last[k] for k in small)
proj_pool_at_national = pool          # grown at G_TOP below
print("  %-8s  %10s  %8s   %8.1f  (pooled, national rate applied below)"
      % ("pooled", "-", "-", pool))
proj_total = proj + pool * math.exp(PROV_DAMP * G_TOP)
G_BU = math.log(proj_total / W0)
print("  total projected week +1 = %.1f against the anchor week's %d"
      % (proj_total, W0))
print("  G_BU = ln(%.1f / %d) = %+.5f  (%+.2f %%/week)"
      % (proj_total, W0, G_BU, 100.0 * (math.exp(G_BU) - 1)))


# =============================================================================
# SECTION 4 -- testing-denominator decomposition
# =============================================================================
hr("4.  TESTING DENOMINATOR  (throughput x positivity, both mean-reverted)")

L4 = [w for w in WC[-4:] if w[0] in SAMP_W]
print("  week ending   samples   cases   positivity")
for hi, c in L4:
    print("  %s   %7.0f   %5d     %6.2f %%" % (hi, SAMP_W[hi], c, 100.0 * c / SAMP_W[hi]))
b_thru, _ = ols_log([SAMP_W[hi] for hi, _ in L4])
b_pos, _ = ols_log([c / SAMP_W[hi] for hi, c in L4])
b_case4, _ = ols_log([c for _, c in L4])
print("  log-linear over those four weeks:")
print("    throughput %+.5f/week (%+.2f %%)   positivity %+.5f/week (%+.2f %%)"
      % (b_thru, 100.0 * (math.exp(b_thru) - 1), b_pos, 100.0 * (math.exp(b_pos) - 1)))
print("    identity check: %.5f + %.5f = %.5f  vs 4-week case OLS %.5f"
      % (b_thru, b_pos, b_thru + b_pos, b_case4))
assert abs(b_thru + b_pos - b_case4) < 1e-9
G_LAB = THRU_DAMP * b_thru + POS_DAMP * b_pos
print("  G_LAB = %.2f x %+.5f + %.2f x %+.5f = %+.5f  (%+.2f %%/week)"
      % (THRU_DAMP, b_thru, POS_DAMP, b_pos, G_LAB, 100.0 * (math.exp(G_LAB) - 1)))


# =============================================================================
# SECTION 5 -- 21-day aggregate read
# =============================================================================
hr("5.  21-DAY AGGREGATE READ (own, from the reference series)")

a0 = anchor_date
a1 = a0 - timedelta(days=D21_PERIOD)
a2 = a1 - timedelta(days=D21_PERIOD)
c_recent, c_prev = CUM_C[a0] - CUM_C[a1], CUM_C[a1] - CUM_C[a2]
d_recent, d_prev = CUM_D[a0] - CUM_D[a1], CUM_D[a1] - CUM_D[a2]
G_D21 = math.log(c_recent / c_prev) * 7.0 / D21_PERIOD
G_D21_D = math.log(d_recent / d_prev) * 7.0 / D21_PERIOD
print("  cases : %d (%s..%s) vs %d (%s..%s)  = %+.1f %%  ->  %+.5f/week (%+.2f %%)"
      % (c_recent, a1 + timedelta(days=1), a0, c_prev, a2 + timedelta(days=1), a1,
         100.0 * (c_recent / c_prev - 1), G_D21, 100.0 * (math.exp(G_D21) - 1)))
print("  deaths: %d vs %d = %+.1f %%  ->  %+.5f/week (%+.2f %%)"
      % (d_recent, d_prev, 100.0 * (d_recent / d_prev - 1), G_D21_D,
         100.0 * (math.exp(G_D21_D) - 1)))
print("  (WHO external situation report 23, data to 2026-10-19, gave %+.1f %% cases and"
      % (100.0 * (WHO_SR23_CASE_RATIO - 1)))
print("   %+.1f %% deaths on the same 21-day-over-21-day basis -- now 12 days stale)"
      % (100.0 * (WHO_SR23_DEATH_RATIO - 1)))


# =============================================================================
# SECTION 6 -- deaths
# =============================================================================
hr("6.  DEATHS  (community/CTE lag kernel, psi' level and drift)")

comm = cte = 0
for hi, _ in WC[-3:]:
    for j in range(7):
        d = hi - timedelta(days=j)
        if d in DSPLIT:
            comm += DSPLIT[d][0]
            cte += DSPLIT[d][1]
S_COMM = comm / float(comm + cte)
PSI_LAG_W = S_COMM + (1 - S_COMM) * CTE_SAME_WINDOW
print("  community deaths %d, CTE deaths %d over the last three weeks -> S_COMM = %.4f"
      % (comm, cte, S_COMM))
print("  PSI_LAG_W = %.4f + %.4f x %.2f = %.4f   (weight on the SAME window's cases)"
      % (S_COMM, 1 - S_COMM, CTE_SAME_WINDOW, PSI_LAG_W))

print()
print("  week ending   deaths   lagged case base   psi'")
PSI = []
WCm = dict(WC)
for hi, _ in WC[-PSI_WEEKS:]:
    if hi not in WDm:
        continue
    prev = hi - timedelta(days=7)
    if prev not in WCm:
        continue
    base = PSI_LAG_W * WCm[hi] + (1 - PSI_LAG_W) * WCm[prev]
    PSI.append((hi, WDm[hi], base, WDm[hi] / base))
    print("  %s    %4d        %8.1f       %.4f" % (hi, WDm[hi], base, WDm[hi] / base))

n = len(PSI)
wsum = 0.0
acc = 0.0
for i, (_, _, _, p) in enumerate(PSI):
    w = 0.5 ** ((n - 1 - i) / PSI_HALFLIFE_W)
    wsum += w
    acc += w * p
psi_ew = acc / wsum
tail = PSI[-PSI_TREND_WEEKS:]
m = len(tail)
xb = (m - 1) / 2.0
yb = sum(t[3] for t in tail) / m
sxx = sum((i - xb) ** 2 for i in range(m))
sxy = sum((i - xb) * (tail[i][3] - yb) for i in range(m))
psi_tr_slope = sxy / sxx
psi_tr_level = yb + psi_tr_slope * ((m - 1) - xb)
PSI0 = (1 - PSI_LEVEL_BLEND_TREND) * psi_ew + PSI_LEVEL_BLEND_TREND * psi_tr_level
print("  EW mean over %d weeks (half-life %.0f w)      = %.4f" % (n, PSI_HALFLIFE_W, psi_ew))
print("  level+trend fit over %d weeks at the anchor  = %.4f (slope %+.5f/week)"
      % (m, psi_tr_level, psi_tr_slope))
print("  PSI0 = %.2f x %.4f + %.2f x %.4f = %.4f"
      % (1 - PSI_LEVEL_BLEND_TREND, psi_ew, PSI_LEVEL_BLEND_TREND, psi_tr_level, PSI0))
sd_psi = statistics.pstdev([p[3] for p in PSI])
print("  sd(psi') over the %d weeks = %.4f; the anchor week sits %+.2f sd from the mean"
      % (n, sd_psi, (PSI[-1][3] - statistics.mean([p[3] for p in PSI])) / sd_psi))

drift_trend = max(-PSI_TREND_CAP, min(PSI_TREND_CAP, PSI_TREND_DAMP * psi_tr_slope))
mixp = []
for hi, a, _, _ in PW[-3:]:
    tot = sum(a.values())
    mixp.append(sum(a[k] * PROV_CFR[k] for k in a) / tot)
mix_slope = (mixp[-1] - mixp[0]) / 2.0
drift_mix = max(-PSI_MIX_CAP, min(PSI_MIX_CAP, PSI_MIX_DAMP * mix_slope))
PSI_DRIFT = drift_trend + drift_mix
print("  forward drift: trend %.2f x %+.5f = %+.5f ; provincial mix proxy %s"
      % (PSI_TREND_DAMP, psi_tr_slope, drift_trend,
         " -> ".join("%.4f" % v for v in mixp)))
print("                 mix %.2f x %+.5f = %+.5f ; TOTAL %+.5f/week"
      % (PSI_MIX_DAMP, mix_slope, drift_mix, PSI_DRIFT))


# =============================================================================
# SECTION 7 -- scoring the prior runs, and the recalibration factor
# =============================================================================
hr("7.  SCORING EVERY PRIOR RUN  ->  EMPIRICAL RECALIBRATION")


def pct_of(vals, obs):
    if obs <= vals[0]:
        return 2.5
    if obs >= vals[-1]:
        return 97.5
    for i in range(len(vals) - 1):
        if vals[i] <= obs <= vals[i + 1]:
            if vals[i + 1] == vals[i]:
                return float(QLEV[i])
            return QLEV[i] + (QLEV[i + 1] - QLEV[i]) * (obs - vals[i]) / (vals[i + 1] - vals[i])
    return 50.0


cover = {b: [0, 0] for b in (10, 20, 30, 40, 50, 60, 70, 80, 90)}
pcts = []
print("  file              metric  h   horizon      span   observed   median    pct")
for f in sorted(glob.glob(os.path.join(OUTDIR, "*_full.csv"))):
    base = os.path.basename(f)
    rr = list(csv.DictReader(open(f, newline="", encoding="utf-8")))
    if not set(QCOLS) <= set(rr[0].keys()):
        continue
    for r in rr:
        if r["type"] != "new":
            continue
        hd = date.fromisoformat(r["horizon_date"])
        ad = date.fromisoformat(r["anchor_date"])
        S = CUM_C if r["metric"] == "cases" else CUM_D
        start = ad if r["horizon"] == "+1" else hd - timedelta(days=7)
        span = (hd - start).days
        if start not in S:
            continue
        if hd in S:
            obs, scale, full, note = S[hd] - S[start], 1.0, True, ""
        elif anchor_date > start and anchor_date < hd and anchor_date in S:
            days = (anchor_date - start).days
            obs, scale, full = S[anchor_date] - S[start], days / float(span), False
            note = " partial %d/%d" % (days, span)
        else:
            continue
        vals = [float(r[c]) * scale for c in QCOLS]
        p = pct_of(vals, obs)
        print("  %s  %-6s  %s  %s   %2d    %6d   %8.1f  %5.1f%s"
              % (base, r["metric"], r["horizon"], r["horizon_date"], span, obs,
                 vals[9], p, note))
        if full and base >= CAL_SAMPLE_FROM:
            pcts.append((r["metric"], p))
            for b in cover:
                cover[b][1] += 1
                if float(r["lo%d" % b]) <= obs <= float(r["hi%d" % b]):
                    cover[b][0] += 1

print()
print("  coverage of fully-scorable `new` rows issued from %s onward" % CAL_SAMPLE_FROM)
for b in sorted(cover):
    k, nn = cover[b]
    print("    %2d%% band: %2d/%2d = %5.1f %%" % (b, k, nn, 100.0 * k / nn if nn else 0.0))
print("  median percentile of the observation: all %.1f  cases %.1f  deaths %.1f  (50 = centred)"
      % (statistics.median([p for _, p in pcts]),
         statistics.median([p for m_, p in pcts if m_ == "cases"]),
         statistics.median([p for m_, p in pcts if m_ == "deaths"])))


def znorm(p):
    # Acklam-style inverse normal, adequate here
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
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > ph:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


facs = []
for b in (50, 90):
    k, nn = cover[b]
    emp = min(max(k / float(nn), 0.5 / nn), (nn - 0.5) / nn)   # clip at +-0.5 count
    fac = znorm(0.5 + b / 200.0) / znorm(0.5 + emp / 2.0)
    facs.append(fac)
    print("  %2d%% band: empirical %.3f -> width factor %.3f" % (b, emp, fac))
raw_fac = sum(facs) / len(facs)
CAL = max(CAL_MIN, min(CAL_MAX, 1.0 + CAL_APPLY * (raw_fac - 1.0)))
print("  mean width factor %.3f; CAL = 1 + %.2f x (%.3f - 1) = %.4f  (clamped to [%.2f, %.2f])"
      % (raw_fac, CAL_APPLY, raw_fac, CAL, CAL_MIN, CAL_MAX))


# =============================================================================
# SECTION 8 -- Monte-Carlo simulation
# =============================================================================
hr("8.  SIMULATION  (one joint predictive distribution over the four windows)")

G_CEN = (W_BASE * G_BASE + W_TOP * G_TOP + W_BU * G_BU + W_LAB * G_LAB
         + W_D21 * G_D21 + PHARMA_EFFECT_PER_WEEK)
assert abs(W_BASE + W_TOP + W_BU + W_LAB + W_D21 - 1.0) < 1e-12
print("  read     value       %/week    weight")
for nm, v, w in (("G_BASE", G_BASE, W_BASE), ("G_TOP", G_TOP, W_TOP),
                 ("G_BU", G_BU, W_BU), ("G_LAB", G_LAB, W_LAB),
                 ("G_D21", G_D21, W_D21)):
    print("  %-7s  %+.5f   %+6.2f     %.2f" % (nm, v, 100.0 * (math.exp(v) - 1), w))
print("  pharmaceutical effect %+.5f" % PHARMA_EFFECT_PER_WEEK)
print("  ------------------------------------------")
print("  G_CEN = %+.5f  (%+.2f %%/week)" % (G_CEN, 100.0 * (math.exp(G_CEN) - 1)))

L0 = (1 - LEVEL_BLEND_PREV) * W0 + LEVEL_BLEND_PREV * (W1 * math.exp(G_CEN))
print("  weekly level  L0 = %.2f x %d + %.2f x (%d x e^G_CEN) = %.1f"
      % (1 - LEVEL_BLEND_PREV, W0, LEVEL_BLEND_PREV, W1, L0))

HIST = {}
for hi, c in WC:
    for j in range(7):
        HIST[(hi - timedelta(days=j) - anchor_date).days] = c / 7.0

LNPHI = math.log(PHI)


def F(d):
    if d >= 0:
        return (PHI ** (d / 7.0) - 1.0) / LNPHI
    return d / 7.0


HC = [G_CEN * F(d) for d in range(-6, 30)]


def hc(d):
    return HC[d + 6]


A0 = L0 / sum(math.exp(hc(d)) for d in range(-6, 1))
lam0 = [A0 * math.exp(hc(d)) for d in range(1, 30)]
cent = [sum(lam0[WSTART[k] - 1:DAYS[k]]) for k in range(4)]
print("  central daily intensity: day+1 %.2f, +8 %.2f, +15 %.2f, +22 %.2f, +29 %.2f"
      % (lam0[0], lam0[7], lam0[14], lam0[21], lam0[28]))
print("  central window case totals: %.1f  %.1f  %.1f  %.1f" % tuple(cent))
print("  weekly-equivalent level   : %.1f (8d) %.1f %.1f %.1f"
      % (cent[0] * 7.0 / 8.0, cent[1], cent[2], cent[3]))
print("  instantaneous central growth: +1 %+.2f %%/wk  ->  +4 %+.2f %%/wk"
      % (100.0 * (math.exp(G_CEN * PHI ** (4.5 / 7.0)) - 1),
         100.0 * (math.exp(G_CEN * PHI ** (26.0 / 7.0)) - 1)))

print("  central (shock-free) death path")
print("   h   days     case total   lagged base    psi'     deaths")
cent_d = []
for k in range(4):
    base = 0.0
    for d in range(WSTART[k], DAYS[k] + 1):
        a = lam0[d - 1]
        b2 = lam0[d - 8] if d - 7 >= 1 else HIST.get(d - 7, W0 / 7.0)
        base += PSI_LAG_W * a + (1 - PSI_LAG_W) * b2
    drift = max(-PSI_TOTAL_DRIFT_CAP, min(PSI_TOTAL_DRIFT_CAP,
                                          PSI_DRIFT * (DAYS[k] - 3.0) / 7.0))
    psi = PSI0 + drift
    cent_d.append(psi * base)
    print("   +%d  %2d-%2d (%dd)   %7.1f      %7.1f     %.4f   %7.1f"
          % (k + 1, WSTART[k], DAYS[k], DAYS[k] - WSTART[k] + 1,
             cent[k], base, psi, cent_d[k]))


def nb(mean, size):
    if mean <= 0:
        return 0
    lam_ = random.gammavariate(size, mean / size)
    if lam_ < 30:
        L, k, p = math.exp(-lam_), 0, 1.0
        while True:
            p *= random.random()
            if p <= L:
                return k
            k += 1
    v = lam_ + math.sqrt(lam_) * random.gauss(0.0, 1.0)
    return max(0, int(round(v)))


# which window contains day h (1..29)
WIN_OF_DAY = {}
for k in range(4):
    for d in range(WSTART[k], DAYS[k] + 1):
        WIN_OF_DAY[d] = k

new_c = [[] for _ in range(4)]
new_d = [[] for _ in range(4)]
cum_c = [[] for _ in range(4)]
cum_d = [[] for _ in range(4)]

gauss = random.gauss
n_harm = 0
for _ in range(NPATH):
    off = gauss(0.0, SD_OFFSET)
    u = random.random()
    reg = G_CONTROL if u < P_CONTROL else (G_EXPANSION if u < P_CONTROL + P_EXPANSION else 0.0)
    psi_off = gauss(0.0, PSI_SPREAD)

    # the Ituri death-harmonisation step, if this path carries it
    harm_win, harm_amt = -1, 0
    if random.random() < P_HARMONISATION:
        harm_win = WIN_OF_DAY[random.randint(1, DAYS[3])]
        harm_amt = int(round(HARM_DEATHS_MEDIAN * math.exp(gauss(0.0, HARM_LOGSD))))
        n_harm += 1

    walk = 0.0
    s = []
    for k in range(4):
        walk += gauss(0.0, SD_RW)
        s.append(off + walk + (reg if k >= 1 else 0.0))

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
            b2 = A0 * lam[d - 8] if d - 7 >= 1 else HIST.get(d - 7, W0 / 7.0)
            base += PSI_LAG_W * a + (1 - PSI_LAG_W) * b2
        base *= rep
        psi_walk += gauss(0.0, PSI_WALK)
        drift = max(-PSI_TOTAL_DRIFT_CAP, min(PSI_TOTAL_DRIFT_CAP,
                                              PSI_DRIFT * (DAYS[k] - 3.0) / 7.0))
        psi = (PSI0 + drift) * math.exp(psi_off + psi_walk)
        psi = max(PSI_FLOOR, min(PSI_CEIL, psi))
        md = psi * base

        c = nb(mc, NB_SIZE_CASES)
        d_ = nb(md, NB_SIZE_DEATHS)
        if random.random() < P_BACKLOG * (DAYS[k] - WSTART[k] + 1) / 7.0:
            extra = int(round(BACKLOG_MEDIAN * math.exp(gauss(0.0, BACKLOG_LOGSD))))
            c += extra
            d_ += int(round(extra * BACKLOG_DEATH_FRAC))
        if k == harm_win:
            d_ += harm_amt
            c += int(round(harm_amt * HARM_CASE_FRAC))
        tot_c += c
        tot_d += d_
        new_c[k].append(c)
        new_d[k].append(d_)
        cum_c[k].append(ANCHOR_C + tot_c)
        cum_d[k].append(ANCHOR_D + tot_d)

print("  paths simulated: %d; %d (%.1f %%) carry the Ituri death harmonisation"
      % (NPATH, n_harm, 100.0 * n_harm / NPATH))


# =============================================================================
# SECTION 9 -- quantiles, recalibration, self-checks, CSV
# =============================================================================
hr("9.  QUANTILES, SELF-CHECKS, CSV")


def quantiles(v):
    s = sorted(v)
    n_ = len(s)
    out = []
    for q in QLEV:
        x = (q / 100.0) * (n_ - 1)
        i = int(math.floor(x))
        f = x - i
        out.append(s[i] * (1 - f) + s[min(i + 1, n_ - 1)] * f)
    return out


def recal(qs):
    med = qs[QLEV.index(50)]
    return [med + CAL * (q - med) for q in qs]


def tidy(qs, floor=0):
    out = [max(floor, int(round(q))) for q in qs]
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1])
    return out


NC = [tidy(recal(quantiles(new_c[k]))) for k in range(4)]
ND = [tidy(recal(quantiles(new_d[k]))) for k in range(4)]
CC = [tidy(recal(quantiles(cum_c[k])), ANCHOR_C) for k in range(4)]
CD = [tidy(recal(quantiles(cum_d[k])), ANCHOR_D) for k in range(4)]

# +1 cumulative = anchor + +1 new at EVERY quantile (true on every path)
CC[0] = [ANCHOR_C + x for x in NC[0]]
CD[0] = [ANCHOR_D + x for x in ND[0]]
for k in range(1, 4):
    CC[k] = [max(CC[k][i], CC[k - 1][i]) for i in range(len(QLEV))]
    CD[k] = [max(CD[k][i], CD[k - 1][i]) for i in range(len(QLEV))]

print("  metric  type        h   date          lo90    lo50  median    hi50    hi90")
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
                         metric, typ, "+%d" % (k + 1), str(HORIZONS[k])]
                        + [str(v) for v in arr[k]])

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
    check(r[3] == "DRC", "country")
check([int(r[2]) for r in ROWS[:4]] == DAYS, "days_from_anchor 8,15,22,29")
for i in range(len(QLEV)):
    check(CC[0][i] == ANCHOR_C + NC[0][i], "+1 cases cumulative = anchor + new at q%d" % QLEV[i])
    check(CD[0][i] == ANCHOR_D + ND[0][i], "+1 deaths cumulative = anchor + new at q%d" % QLEV[i])
    for k in range(4):
        check(CC[k][i] >= ANCHOR_C and CD[k][i] >= ANCHOR_D, "cumulative >= anchor")
        if k:
            check(CC[k][i] >= CC[k - 1][i] and CD[k][i] >= CD[k - 1][i],
                  "cumulative non-decreasing across horizons")
prev = sorted(glob.glob(os.path.join(OUTDIR, "2026-10-27_full.csv")))
if prev:
    with open(prev[0], newline="", encoding="utf-8") as fh:
        check(fh.readline().strip() == ",".join(HEADER), "header identical to the previous run")

with open(OUTCSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(HEADER)
    w.writerows(ROWS)
print()
print("  written: %s" % os.path.relpath(OUTCSV, ROOT))
print("  self-checks: %s" % ("ALL PASS" if ok else "FAILURES ABOVE"))
if not ok:
    sys.exit(1)
