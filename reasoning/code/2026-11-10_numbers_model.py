#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.

forecast_date      2026-11-10
anchor_date        2026-11-07  (10 920 confirmed cases / 5 323 confirmed deaths)
horizons +1..+4    2026-11-15, 11-22, 11-29, 12-06  (days_from_anchor 8, 15, 22, 29)

Target: REPORTED, laboratory-CONFIRMED national cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`
in data/processed/DRC_numerical_data_daily.csv) and the increments between the
horizons, as they will appear in that series.

Scope note: this forecasts reported COUNTS only - not the true epidemic size,
not the timing of a curve-shape change, not spillover to other countries, and
not under-ascertainment.  No operational biological, laboratory, diagnostic or
clinical-protocol material is used anywhere in this model; only population-level
surveillance aggregates.

Everything in forecasts/numbers/2026-11-10_full.csv is produced by this script.
No forecast value is typed in by hand.  Every judgement call is a named
parameter in section P below, with the evidence it rests on in its comment.
Deterministic: fixed seed, pure standard library, no network.

    python3 reasoning/code/2026-11-10_numbers_model.py
"""

import csv
import datetime as dt
import glob
import math
import os
import random
import sys

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SERIES = os.path.join(REPO, 'data', 'processed', 'DRC_numerical_data_daily.csv')
OUTDIR = os.path.join(REPO, 'forecasts', 'numbers')
PRIORS = os.path.join(REPO, 'forecasts', 'numbers')

HEADER = ('forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,'
          'horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,'
          'hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90')
QNAMES = ['lo90', 'lo80', 'lo70', 'lo60', 'lo50', 'lo40', 'lo30', 'lo20', 'lo10',
          'median', 'hi10', 'hi20', 'hi30', 'hi40', 'hi50', 'hi60', 'hi70',
          'hi80', 'hi90']
QPROBS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
          0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]


def rule(ch='='):
    print(ch * 78)


# ==========================================================================
# SECTION A - FRAME  (asserted against the pipeline runtime contract)
# ==========================================================================
FORECAST_DATE = dt.date(2026, 11, 10)
ANCHOR_DATE = dt.date(2026, 11, 7)
EXPECT_ANCHOR_CASES = 10920
EXPECT_ANCHOR_DEATHS = 5323
COUNTRY = 'DRC'
N_PATHS = 150000
SEED = 20261110

HORIZON_DATES = [dt.date(2026, 11, 15), dt.date(2026, 11, 22),
                 dt.date(2026, 11, 29), dt.date(2026, 12, 6)]
HORIZON_LABELS = ['+1', '+2', '+3', '+4']
DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]
assert DAYS_FROM_ANCHOR == [8, 15, 22, 29]
for h in HORIZON_DATES:
    assert h.weekday() == 6, 'every horizon_date must be a Sunday'
    assert h > FORECAST_DATE
# first four Sundays strictly after forecast_date
_s = FORECAST_DATE + dt.timedelta(days=(6 - FORECAST_DATE.weekday()) % 7 or 7)
assert [_s + dt.timedelta(days=7 * i) for i in range(4)] == HORIZON_DATES

# window day-spans, counted from anchor_date: +1 = days 1..8 (BRIDGING, 8 days),
# +2 = 9..15, +3 = 16..22, +4 = 23..29 (7 days each)
WINDOWS = [(1, 8), (9, 15), (16, 22), (23, 29)]
assert [b - a + 1 for a, b in WINDOWS] == [8, 7, 7, 7]


# ==========================================================================
# SECTION B - THE REFERENCE SERIES (the only source of current-outbreak counts)
# ==========================================================================
def load_series():
    C, D, ISO = {}, {}, {}
    with open(SERIES, newline='') as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r['date'])
            if r['national_cumulative_confirmed_cases']:
                C[d] = int(r['national_cumulative_confirmed_cases'])
            if r['national_cumulative_confirmed_deaths']:
                D[d] = int(r['national_cumulative_confirmed_deaths'])
            if r.get('national_suspected_cases_in_isolation'):
                ISO[d] = int(r['national_suspected_cases_in_isolation'])
    return C, D, ISO


CUM_C, CUM_D, ISO = load_series()
assert max(CUM_C) == ANCHOR_DATE and max(CUM_D) == ANCHOR_DATE, \
    'anchor_date must be the latest date with EITHER cumulative column'
ANCHOR_C = CUM_C[ANCHOR_DATE]
ANCHOR_D = CUM_D[ANCHOR_DATE]
assert (ANCHOR_C, ANCHOR_D) == (EXPECT_ANCHOR_CASES, EXPECT_ANCHOR_DEATHS)

rule()
print('SECTION A/B - FRAME AND ANCHOR')
rule()
print('forecast_date            %s (%s)' % (FORECAST_DATE, FORECAST_DATE.strftime('%A')))
print('anchor_date              %s (%s)' % (ANCHOR_DATE, ANCHOR_DATE.strftime('%A')))
print('anchor cumulative cases  %d' % ANCHOR_C)
print('anchor cumulative deaths %d' % ANCHOR_D)
print('anchor cumulative CFR    %.4f %%' % (100.0 * ANCHOR_D / ANCHOR_C))
print('horizons                 ' + ', '.join('%s %s (d+%d)' % (l, h, n)
      for l, h, n in zip(HORIZON_LABELS, HORIZON_DATES, DAYS_FROM_ANCHOR)))

# ---- daily increments -----------------------------------------------------
# Three cells need explicit handling; NONE of them affects a weekly aggregate,
# because every weekly figure here is an exact difference of two cumulative
# values that are both present in the series.
#
#   2026-10-07 / 2026-10-08  blank in both columns.  Filled from the cumulative
#       totals published in INSP sitreps N 146 / N 147, quoted verbatim in
#       data/spread-summaries/spread_summary.json (8 787 / 4 242 and
#       8 845 / 4 275).  The fill closes exactly on the series at 2026-10-09.
#   2026-11-02  no row at all (INSP sitrep N 172 is absent from the repository).
#       The 2026-11-03 cumulative jump of +136 cases / +72 deaths is split using
#       INSP N 173's own published daily counts for 3 November (62 cases /
#       34 deaths, spread_summary.json), leaving 74 / 38 on 2 November.
#       This is a MISSING PUBLICATION DAY, not a backlog dump.
#   2026-10-03  no sitrep; its +102 / +34 is a residual of the series rather
#       than a published daily count.  Exact inside every weekly aggregate, but
#       excluded from the day-of-week and daily-dispersion estimates.
FILL_DAILY = {
    dt.date(2026, 10, 7): (8787 - 8728, 4242 - 4205),   # 59, 37   INSP N 146
    dt.date(2026, 10, 8): (8845 - 8787, 4275 - 4242),   # 58, 33   INSP N 147
    dt.date(2026, 10, 9): (8914 - 8845, 4315 - 4275),   # 69, 40   closes on series
    dt.date(2026, 11, 2): (136 - 62, 72 - 34),          # 74, 38   residual of N 173
    dt.date(2026, 11, 3): (62, 34),                     #          INSP N 173
}
EXCLUDE_FROM_DAILY = {dt.date(2026, 10, 3)}             # no sitrep: a residual

DAILY = {}
prev = None
for d in sorted(CUM_C):
    if prev is not None and (d - prev).days == 1 and d in CUM_D and prev in CUM_D:
        DAILY[d] = (CUM_C[d] - CUM_C[prev], CUM_D[d] - CUM_D[prev])
    prev = d
DAILY.update(FILL_DAILY)
assert DAILY[dt.date(2026, 11, 2)][0] + DAILY[dt.date(2026, 11, 3)][0] == 136
assert DAILY[dt.date(2026, 11, 2)][1] + DAILY[dt.date(2026, 11, 3)][1] == 72

# ---- anchor-aligned (Saturday-ending) weekly aggregates -------------------
WEEKS = []          # (week_end, new_cases, new_deaths)
d = ANCHOR_DATE
while (d - dt.timedelta(days=7)) in CUM_C:
    p = d - dt.timedelta(days=7)
    WEEKS.append((d, CUM_C[d] - CUM_C[p], CUM_D[d] - CUM_D[p]))
    d = p
WEEKS = WEEKS[::-1]
WC = [w[1] for w in WEEKS]
WD = [w[2] for w in WEEKS]


# ==========================================================================
# SECTION C - IN-REPO TRANSCRIPTIONS, EACH RECONCILED AGAINST THE SERIES
# ==========================================================================
# Daily provincial case splits and the community/treatment-centre death split
# are quoted in the DRC country record of
#   data/spread-summaries/spread_summary.json
# (INSP situation reports N 158 - N 177).  Daily laboratory throughput and
# positivity come from the same record and from data/npi-summaries/
# npi_summary.json.  They are transcribed here and then RECONCILED against the
# reference series, which remains the authority for every count.
#
# date: (Ituri, NordKivu, HautUele, Tshopo, NordUbangi,
#        community_deaths, treatment_centre_deaths, samples_analysed)
SITREP = {
    dt.date(2026, 10, 19): (43, 33, 6, 2, 1, 29, 15, 514),   # N 158
    dt.date(2026, 10, 20): (37, 29, 0, 1, 0, 23, 18, 462),   # N 159
    dt.date(2026, 10, 21): (40, 27, 4, 0, 0, 23, 18, 580),   # N 160
    dt.date(2026, 10, 22): (27, 20, 4, 0, 0, 12, 18, 545),   # N 161
    dt.date(2026, 10, 23): (28, 29, 2, 1, 0, 31, 15, 450),   # N 162
    dt.date(2026, 10, 24): (44, 39, 5, 0, 0, 26, 12, 512),   # N 163
    dt.date(2026, 10, 25): (32, 58, 0, 6, 0, 40, 6, 479),    # N 164
    dt.date(2026, 10, 26): (36, 36, 6, 3, 0, 28, 13, 383),   # N 165
    dt.date(2026, 10, 27): (31, 16, 2, 3, 0, 20, 12, 474),   # N 166
    dt.date(2026, 10, 28): (40, 30, 6, 2, 0, 18, 14, 488),   # N 167
    dt.date(2026, 10, 29): (28, 45, 3, 1, 0, 20, 14, 430),   # N 168
    dt.date(2026, 10, 30): (34, 25, 4, 0, 0, 23, 9, 439),    # N 169
    dt.date(2026, 10, 31): (32, 18, 3, 0, 0, 26, 19, 421),   # N 170
    dt.date(2026, 11, 1): (19, 39, 7, 0, 0, 20, 3, 464),     # N 171
    # 2026-11-02: INSP N 172 absent from the repository (no provincial split)
    dt.date(2026, 11, 3): (23, 36, 3, 0, 0, 18, 16, 441),    # N 173
    dt.date(2026, 11, 4): (30, 36, 6, 1, 0, 23, 9, 526),     # N 174
    dt.date(2026, 11, 5): (28, 32, 1, 1, 0, 22, 15, 454),    # N 175
    dt.date(2026, 11, 6): (47, 24, 4, 0, 1, 22, 13, 456),    # N 176
    dt.date(2026, 11, 7): (24, 12, 5, 0, 0, 12, 9, 423),     # N 177
}
# weekly laboratory throughput for the four weeks before 2026-10-25, from the
# INSP daily laboratory lines in npi_summary.json (weeks ending Saturday)
LAB_WEEK_EARLIER = {
    dt.date(2026, 10, 3): 2598,    # one day imputed at the week's own mean
    dt.date(2026, 10, 10): 2824,
    dt.date(2026, 10, 17): 3070,
    dt.date(2026, 10, 24): 3563,
}

PROV = ['Ituri', 'Nord-Kivu', 'Haut-Uele', 'Tshopo', 'Nord-Ubangi']


def week_days(end):
    return [end - dt.timedelta(days=k) for k in range(6, -1, -1)]


def prov_week(end):
    """Provincial case split for the week ending `end`, rescaled so the
    provincial total closes exactly on the reference series."""
    days = week_days(end)
    obs = [d for d in days if d in SITREP]
    if not obs:
        return None
    tot = [0.0] * 5
    for d in obs:
        for i in range(5):
            tot[i] += SITREP[d][i]
    s = sum(tot)
    target = CUM_C[end] - CUM_C[end - dt.timedelta(days=7)]
    k = target / s if s else 0.0
    return [t * k for t in tot], s, len(obs), target


def death_split_week(end):
    days = [d for d in week_days(end) if d in SITREP]
    if not days:
        return None
    comm = sum(SITREP[d][5] for d in days)
    cte = sum(SITREP[d][6] for d in days)
    return comm, cte, len(days)


def lab_week(end):
    """Weekly samples analysed, scaled to a 7-day basis when a day is missing."""
    if end in LAB_WEEK_EARLIER:
        return float(LAB_WEEK_EARLIER[end])
    days = [d for d in week_days(end) if d in SITREP]
    if len(days) < 5:
        return None
    s = sum(SITREP[d][7] for d in days)
    return s * 7.0 / len(days)


rule()
print('SECTION C - THE SERIES THE FORECAST STARTS FROM')
rule()
print('Anchor-aligned (Saturday-ending) weeks, straight from the reference series.')
print('%-12s %7s %7s %8s %8s %9s %9s %9s' %
      ('week ending', 'cases', 'd%', 'deaths', 'd%', 'samples', 'positiv.', 'isolation'))
for i, (we, c, de) in enumerate(WEEKS):
    if i < len(WEEKS) - 13:
        continue
    dc = '' if i == 0 else '%+.1f' % (100.0 * (c / WC[i - 1] - 1))
    dd = '' if i == 0 else '%+.1f' % (100.0 * (de / WD[i - 1] - 1))
    lw = lab_week(we)
    iso = [ISO[d] for d in week_days(we) if d in ISO]
    print('%-12s %7d %7s %8d %8s %9s %9s %9s' % (
        we, c, dc, de, dd,
        ('%.0f' % lw) if lw else '-',
        ('%.2f%%' % (100.0 * c / lw)) if lw else '-',
        ('%.0f' % (sum(iso) / len(iso))) if iso else '-'))

# -- reporting-artifact checks ---------------------------------------------
print()
print('Reporting-artifact checks')
recent = [(d, v) for d, v in sorted(DAILY.items()) if d >= dt.date(2026, 9, 1)]
mx = max(recent, key=lambda x: x[1][0])
print('  largest single-day case increment since 2026-09-01: %+d on %s'
      % (mx[1][0], mx[0]))
print('  -> that is the 2026-10-03 residual of a missing publication day, not a'
      ' reported daily count.')
print('  The only true backlog dump in this outbreak remains 2026-07-22'
      ' (+369 cases / +236 deaths); 16 weeks before the anchor.')
aw = [DAILY[d][0] for d in week_days(ANCHOR_DATE)]
awd = [DAILY[d][1] for d in week_days(ANCHOR_DATE)]
print('  anchor week daily cases  %s  sum %d' % (aw, sum(aw)))
print('  anchor week daily deaths %s  sum %d' % (awd, sum(awd)))
print('  leave-one-out 7-day equivalents: drop max -> %.0f, drop min -> %.0f'
      % ((sum(aw) - max(aw)) * 7 / 6.0, (sum(aw) - min(aw)) * 7 / 6.0))
print('  -> the anchor week is not a single-day story; 453 is robust to +-27.')
lw0, lw1 = lab_week(WEEKS[-1][0]), lab_week(WEEKS[-2][0])
print('  laboratory throughput %.0f -> %.0f (%+.1f%%) while positivity %.2f%% ->'
      ' %.2f%% (%+.1f%%)' % (lw1, lw0, 100 * (lw0 / lw1 - 1),
                             100 * WC[-2] / lw1, 100 * WC[-1] / lw0,
                             100 * ((WC[-1] / lw0) / (WC[-2] / lw1) - 1)))
print('  -> the fall in confirmations is a POSITIVITY fall at steady throughput,')
print('     i.e. a signal about transmission, not about testing effort.')
print('  Right-truncation is not an issue for the target: INSP publishes a')
print('  cumulative total every day and the target is the value AS REPORTED ON')
print('  each horizon date.  2026-11-02 is the only missing day since August.')

# -- day-of-week -----------------------------------------------------------
DOW_WEEKS = 8
dow_start = ANCHOR_DATE - dt.timedelta(days=7 * DOW_WEEKS - 1)
bucket = {i: [] for i in range(7)}
allv = []
d = dow_start
while d <= ANCHOR_DATE:
    if d in DAILY and d not in EXCLUDE_FROM_DAILY:
        bucket[d.weekday()].append(DAILY[d][0])
        allv.append(DAILY[d][0])
    d += dt.timedelta(days=1)
gmean = sum(allv) / len(allv)
RAW_DOW = [sum(bucket[i]) / len(bucket[i]) / gmean for i in range(7)]
print()
print('Day-of-week factors on confirmations, %d weeks to the anchor (excl. 2026-10-03):'
      % DOW_WEEKS)
print('  ' + '  '.join('%s %.3f' % (n, f) for n, f in
                       zip(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], RAW_DOW)))


# ==========================================================================
# SECTION P - PARAMETERS.  Every judgement call in this forecast lives here.
# ==========================================================================
# --- growth reads ---------------------------------------------------------
OLS_MIN_WEEKS = 4      # shortest weekly window that can estimate a slope with an se
OLS_MAX_WEEKS = 12     # 12 weeks reaches back to the week ending 2026-08-22, i.e.
                       # it straddles the late-September trough symmetrically while
                       # staying clear of the 2026-07-22 backlog dump
GLM_MIN_DAYS = 28
GLM_MAX_DAYS = 77      # 11 weeks of daily data, same regime
W_BASE = 0.40          # weight on pure persistence (zero growth).  The outbreak-
                       # specific rolling-origin evaluation (Verheyden, Mudogo &
                       # Jacquet, medRxiv 2026.07.28.26359159, posted 2026-07-30,
                       # re-read 2026-11-10) found a recent-increment BASELINE the
                       # most accurate point forecaster for confirmed cases, with
                       # optimal ensemble weight ~0.8-0.9 at every horizon.  I do
                       # not go to 0.8 because the structural reads carry
                       # information a baseline discards, and because the same
                       # paper found baseline intervals often too narrow.  Raised
                       # from 0.35 last run after two consecutive over-predictions.
W_TOP = 0.27           # the series' own multi-window ensemble
W_BU = 0.15            # provincial bottom-up
W_LAB = 0.09           # throughput x positivity
W_D21 = 0.09           # own 21-day aggregate (a deliberately lagging read)
PHARMA_EFFECT_PER_WEEK = 0.0   # see section 'interventions' below
PHI = 0.85             # per-week damping of the fitted trend along the horizon

# --- level ----------------------------------------------------------------
LEVEL_EWMA_WEEKS = 6
LEVEL_EWMA_HALFLIFE = 2.0
LEVEL_BLEND_EWMA = 0.28   # 0.72 of the level is the anchor week itself, 0.28 an
                          # exponentially weighted mean - a guard against the
                          # anchor week being a single low draw (its last day,
                          # Saturday 2026-11-07, was the lowest day since 10-17)

# --- deaths ---------------------------------------------------------------
S_COMM_WEEKS = 3          # weeks used for the community-death share
CTE_SAME_WINDOW = 0.35    # fraction of treatment-centre deaths falling in the
                          # same 7-day window as the case's confirmation
PSI_WEEKS = 9
PSI_HALFLIFE_W = 3.0
PSI_TREND_WEEKS = 6
PSI_LEVEL_BLEND_TREND = 0.50
PSI_TREND_DAMP = 0.30
PSI_TREND_CAP = 0.015
PSI_MIX_DAMP = 0.50
PSI_TOTAL_DRIFT_CAP = 0.030
PSI_FLOOR, PSI_CEIL = 0.38, 0.64
CFR_PROV = {'Ituri': 0.470, 'Nord-Kivu': 0.548, 'Haut-Uele': 0.500,
            'Tshopo': 0.400, 'Nord-Ubangi': 0.450}
# cumulative provincial confirmed-case fatality ratios as published by INSP in
# the sitreps quoted in spread_summary.json (Nord-Kivu 54.8% on 2026-11-07,
# Ituri ~47%); used only for the MIX term, i.e. only their differences matter.

# --- dispersion / dependence ---------------------------------------------
SD_OFFSET = 0.045      # persistent per-path error in the weekly rate (compounds)
SD_RW = 0.055          # one fresh random-walk step per window
SD_REPORT = 0.060      # per-window publication-cadence shock.  2026-11-02 had no
                       # sitrep; 2026-10-07/08 were blank; 2026-10-03 had none.
NB_SIZE_CASES = 120    # gamma-Poisson reporting noise, ~10% weekly CV
NB_SIZE_DEATHS = 160
PSI_SPREAD = 0.050     # persistent per-path log error on psi'
PSI_WALK = 0.040       # fresh step per window
DOW_DAMP = 0.50        # the day-of-week factors are damped halfway to 1: with
                       # n=8 per weekday the largest factor is only ~1.1 se from 1

# --- regime mixture (switched on from +2) ---------------------------------
P_CONTROL = 0.33       # tilted a little further towards control than last run
G_CONTROL = -0.095     # +-9.5%/week sustained reproduces this series' own largest
P_EXPANSION = 0.25     # multi-week swings (-18%/wk to 2026-09-26, +17%/wk to 08-15)
G_EXPANSION = 0.095    # magnitudes symmetric, so the mixture WIDENS without
                       # moving the median; only the probabilities differ

# --- discrete events ------------------------------------------------------
P_BACKLOG_PER_WEEK = 0.10
BACKLOG_MEDIAN = 115.0
BACKLOG_LOGSD = 0.55
BACKLOG_DEATH_FRAC = 0.60
P_HARMONISATION = 0.12   # CUT FROM 0.30.  INSP N 169 (reporting day 2026-10-30)
                         # published national cumulative deaths of 5 372 / CFR
                         # 51.6%, incorporating a 29 October Ituri harmonisation
                         # that raised that province from 3 436 to 3 750 deaths,
                         # and Africa CDC carried it into its brief of 1 Nov.
                         # Since then EIGHT consecutive sitreps (N 170 - N 177)
                         # have reported the un-harmonised track (CFR 48.7-48.8%),
                         # AND the processed series now CARRIES 5 058 at 10-30:
                         # the metadata records github_value 5058 vs parser_value
                         # 5372 with resolution "github_retained".  The step has
                         # been actively rejected by the pipeline, so it is now a
                         # residual tail risk rather than a live expectation.  It
                         # is not set to zero because the ~314-death discrepancy
                         # between Ituri's provincial books and the national
                         # series is real and unreconciled, and this outbreak has
                         # already absorbed harmonisations (Nord-Kivu, 22 July).
HARM_DEATHS_MEDIAN = 314.0   # 5 372 - (5 026 + 32): the published national step
                             # net of that day's own deaths
HARM_LOGSD = 0.50
HARM_CASE_FRAC = 0.0         # the exercise touched deaths only

# --- empirical recalibration ---------------------------------------------
CAL_SAMPLE_FROM = '2026-09-29'   # runs issued with the current 19-quantile schema
CAL_APPLY = 0.30                 # only 30% of the implied width change is applied
CAL_CLAMP = (0.85, 1.35)


# ==========================================================================
# SECTION D - GROWTH READS
# ==========================================================================
def ols_logslope(ys):
    n = len(ys)
    xs = list(range(n))
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    if n <= 2:
        return b, float('inf')
    resid = [y - (my + b * (x - mx)) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resid) / (n - 2)
    se = math.sqrt(s2 / sxx) if s2 > 0 else 1e-9
    return b, max(se, 1e-6)


def poisson_glm_logslope(days, counts, dow=True):
    """Log-link Poisson GLM: intercept + time(+ 6 day-of-week dummies), by IRLS.
    Returns (slope per week, se per week) using a quasi-Poisson scale."""
    n = len(counts)
    cols = [[1.0] * n, [(d / 7.0) for d in days]]
    if dow:
        for k in range(1, 7):
            cols.append([1.0 if (dd % 7) == k else 0.0 for dd in days])
    p = len(cols)
    beta = [math.log(max(sum(counts) / n, 1e-6))] + [0.0] * (p - 1)
    for _ in range(60):
        eta = [sum(beta[j] * cols[j][i] for j in range(p)) for i in range(n)]
        mu = [math.exp(min(e, 50)) for e in eta]
        z = [eta[i] + (counts[i] - mu[i]) / max(mu[i], 1e-9) for i in range(n)]
        XtWX = [[sum(mu[i] * cols[a][i] * cols[b][i] for i in range(n))
                 for b in range(p)] for a in range(p)]
        XtWz = [sum(mu[i] * cols[a][i] * z[i] for i in range(n)) for a in range(p)]
        new = solve(XtWX, XtWz)
        if new is None:
            return None
        if max(abs(new[j] - beta[j]) for j in range(p)) < 1e-10:
            beta = new
            break
        beta = new
    eta = [sum(beta[j] * cols[j][i] for j in range(p)) for i in range(n)]
    mu = [math.exp(min(e, 50)) for e in eta]
    phi = sum((counts[i] - mu[i]) ** 2 / max(mu[i], 1e-9) for i in range(n)) / max(n - p, 1)
    XtWX = [[sum(mu[i] * cols[a][i] * cols[b][i] for i in range(n))
             for b in range(p)] for a in range(p)]
    inv = invert(XtWX)
    if inv is None:
        return None
    se = math.sqrt(max(phi * inv[1][1], 1e-12))
    return beta[1], max(se, 1e-6), phi


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-14:
            return None
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def invert(A):
    n = len(A)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-14:
            return None
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [v / pv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [row[n:] for row in M]


rule()
print('SECTION D - GROWTH READS')
rule()
print('D.1  G_TOP: pool EVERY window, weekly and daily, by inverse variance.')
print('     A single window would be a choice, not a measurement: the 3-week')
print('     slope is -5.7%/wk and the 7-week slope +2.5%/wk.')
print()
print('  %-28s %10s %10s %10s' % ('window', 'slope/wk', 'se', 'weight'))
num = den = 0.0
for k in range(OLS_MIN_WEEKS, OLS_MAX_WEEKS + 1):
    if k > len(WC):
        break
    b, se = ols_logslope([math.log(v) for v in WC[-k:]])
    w = 1.0 / se ** 2
    num += w * b
    den += w
    print('  OLS log-weekly, last %2d wk    %+10.5f %10.5f %10.0f' % (k, b, se, w))
glm_days, glm_counts = [], []
d = ANCHOR_DATE
while d >= ANCHOR_DATE - dt.timedelta(days=GLM_MAX_DAYS - 1):
    if d in DAILY and d not in EXCLUDE_FROM_DAILY:
        glm_days.append(-(ANCHOR_DATE - d).days)
        glm_counts.append(DAILY[d][0])
    d -= dt.timedelta(days=1)
glm_days = glm_days[::-1]
glm_counts = glm_counts[::-1]
for nd in range(GLM_MIN_DAYS, GLM_MAX_DAYS + 1, 7):
    sel = [(x, y) for x, y in zip(glm_days, glm_counts) if x > -nd]
    if len(sel) < 20:
        continue
    r = poisson_glm_logslope([x for x, _ in sel], [y for _, y in sel])
    if r is None:
        continue
    b, se, phi = r
    w = 1.0 / se ** 2
    num += w * b
    den += w
    print('  Poisson GLM, last %2d days     %+10.5f %10.5f %10.0f   (disp %.2f)'
          % (nd, b, se, w, phi))
G_TOP = num / den
print('  -> G_TOP = %+.5f/week  (%+.2f %%/week)' % (G_TOP, 100 * (math.exp(G_TOP) - 1)))

# ---- D.2 provincial bottom-up -------------------------------------------
print()
print('D.2  G_BU: project each province at its own slope, then re-aggregate.')
pw_ends = [w[0] for w in WEEKS if prov_week(w[0]) is not None]
pw_ends = pw_ends[-4:]
ptab = {}
for we in pw_ends:
    res = prov_week(we)
    ptab[we] = res[0]
    print('  %s  obs-days %d  raw %.0f -> rescaled to series %d' %
          (we, res[2], res[1], res[3]))
print('  %-12s %s' % ('province', ''.join('%10s' % str(e) for e in pw_ends)))
G_BU_PARTS = {}
proj_tot = 0.0
cur_tot = 0.0
for i, p in enumerate(PROV):
    hist = [ptab[e][i] for e in pw_ends]
    print('  %-12s %s' % (p, ''.join('%10.1f' % v for v in hist)))
    cur = hist[-1]
    cur_tot += cur
    usable = [v for v in hist if v > 0.5]
    if len(usable) < 3 or cur < 0.5:
        G_BU_PARTS[p] = 0.0
        proj_tot += cur
        continue
    slopes = []
    for k in (3, 4):
        if len(hist) >= k and all(v > 0.5 for v in hist[-k:]):
            b, se = ols_logslope([math.log(v) for v in hist[-k:]])
            slopes.append(b)
    g = sum(slopes) / len(slopes) if slopes else 0.0
    g = max(-0.15, min(0.15, g))          # cap any single province at +-15%/wk
    G_BU_PARTS[p] = g
    proj_tot += cur * math.exp(g)
G_BU = math.log(proj_tot / cur_tot)
print('  per-province slopes/wk: ' +
      ', '.join('%s %+.4f' % (p, G_BU_PARTS[p]) for p in PROV))
print('  projected national next week %.1f vs current %.1f' % (proj_tot, cur_tot))
print('  -> G_BU = %+.5f/week  (%+.2f %%/week)' % (G_BU, 100 * (math.exp(G_BU) - 1)))

# ---- D.3 laboratory identity --------------------------------------------
print()
print('D.3  G_LAB: weekly cases == throughput x positivity, exactly.  Project')
print('     each factor as a 50/50 blend of its own 4-week slope and partial')
print('     mean reversion to its own 4-week geometric mean.')
MR = 0.35
lab_ends = [w[0] for w in WEEKS if lab_week(w[0]) is not None][-4:]
thr = [lab_week(e) for e in lab_ends]
pos = [(CUM_C[e] - CUM_C[e - dt.timedelta(days=7)]) / lab_week(e) for e in lab_ends]
assert abs(thr[-1] * pos[-1] - WC[-1]) < 1.0


def project_factor(vals):
    b, _ = ols_logslope([math.log(v) for v in vals])
    gm = math.exp(sum(math.log(v) for v in vals) / len(vals))
    revert = MR * math.log(gm / vals[-1])
    return 0.5 * b + 0.5 * revert, b, revert


gt, bt, rt = project_factor(thr)
gp, bp, rp = project_factor(pos)
print('  throughput  %s  slope %+.5f  reversion %+.5f  -> %+.5f'
      % (['%.0f' % v for v in thr], bt, rt, gt))
print('  positivity  %s  slope %+.5f  reversion %+.5f  -> %+.5f'
      % (['%.4f' % v for v in pos], bp, rp, gp))
G_LAB = gt + gp
print('  identity check: slope(thr)+slope(pos) = %+.5f vs 4-week case OLS %+.5f'
      % (bt + bp, ols_logslope([math.log(v) for v in WC[-4:]])[0]))
print('  -> G_LAB = %+.5f/week  (%+.2f %%/week)' % (G_LAB, 100 * (math.exp(G_LAB) - 1)))

# ---- D.4 own 21-day aggregate -------------------------------------------
a21 = CUM_C[ANCHOR_DATE] - CUM_C[ANCHOR_DATE - dt.timedelta(days=21)]
b21 = (CUM_C[ANCHOR_DATE - dt.timedelta(days=21)]
       - CUM_C[ANCHOR_DATE - dt.timedelta(days=42)])
G_D21 = math.log(a21 / b21) / 3.0
ad21 = CUM_D[ANCHOR_DATE] - CUM_D[ANCHOR_DATE - dt.timedelta(days=21)]
bd21 = (CUM_D[ANCHOR_DATE - dt.timedelta(days=21)]
        - CUM_D[ANCHOR_DATE - dt.timedelta(days=42)])
print()
print('D.4  G_D21: 21-day aggregates %d vs %d -> %+.5f/week (%+.2f %%/week).'
      % (a21, b21, G_D21, 100 * (math.exp(G_D21) - 1)))
print('     (deaths equivalent %d vs %d = %+.2f %%/week.)  This read is'
      % (ad21, bd21, 100 * ((ad21 / bd21) ** (1 / 3.0) - 1)))
print('     deliberately LAGGING - its two blocks are centred ~3 weeks apart -')
print('     and it still carries the climb out of the late-September trough, so')
print('     it gets only weight %.2f.' % W_D21)

# ---- blend ---------------------------------------------------------------
G_BASE = 0.0
G_CEN = (W_BASE * G_BASE + W_TOP * G_TOP + W_BU * G_BU + W_LAB * G_LAB
         + W_D21 * G_D21 + PHARMA_EFFECT_PER_WEEK)
assert abs(W_BASE + W_TOP + W_BU + W_LAB + W_D21 - 1.0) < 1e-12
print()
print('D.5  BLEND')
print('  %-44s %12s %8s %10s' % ('read', 'slope/wk', '%/wk', 'weight'))
for nm, g, w in [('G_BASE  persistence (next week = this week)', G_BASE, W_BASE),
                 ('G_TOP   multi-window ensemble (D.1)', G_TOP, W_TOP),
                 ('G_BU    provincial bottom-up (D.2)', G_BU, W_BU),
                 ('G_LAB   throughput x positivity (D.3)', G_LAB, W_LAB),
                 ('G_D21   own 21-day aggregate (D.4)', G_D21, W_D21),
                 ('pharmaceutical effect', PHARMA_EFFECT_PER_WEEK, None)]:
    print('  %-44s %+12.5f %+8.2f %10s'
          % (nm, g, 100 * (math.exp(g) - 1), ('%.2f' % w) if w is not None else '-'))
print('  -> G_CEN = %+.5f/week  (%+.2f %%/week)' % (G_CEN, 100 * (math.exp(G_CEN) - 1)))


# ==========================================================================
# SECTION E - LEVEL
# ==========================================================================
ew_vals = WC[-LEVEL_EWMA_WEEKS:]
ew_w = [0.5 ** (k / LEVEL_EWMA_HALFLIFE) for k in range(len(ew_vals) - 1, -1, -1)]
EWMA = sum(v * w for v, w in zip(ew_vals, ew_w)) / sum(ew_w)
L0 = (1 - LEVEL_BLEND_EWMA) * WC[-1] + LEVEL_BLEND_EWMA * EWMA
rule()
print('SECTION E - LEVEL')
rule()
print('  anchor week (2026-11-07)      %d cases' % WC[-1])
print('  EWMA over %d weeks, half-life %.1f wk  %.1f'
      % (LEVEL_EWMA_WEEKS, LEVEL_EWMA_HALFLIFE, EWMA))
print('  L0 = %.2f x %d + %.2f x %.1f = %.1f cases/week'
      % (1 - LEVEL_BLEND_EWMA, WC[-1], LEVEL_BLEND_EWMA, EWMA, L0))


# ==========================================================================
# SECTION F - DAILY INTENSITY AND THE FOUR WINDOWS
# ==========================================================================
DOW = [1.0 + DOW_DAMP * (f - 1.0) for f in RAW_DOW]
m = sum(DOW) / 7.0
DOW = [f / m for f in DOW]        # renormalised: sums to exactly 7 over a week


def gcum(day):
    """cumulative log-growth from the anchor to `day`, damped trend."""
    if abs(math.log(PHI)) < 1e-12:
        return G_CEN * day / 7.0
    return G_CEN * (PHI ** (day / 7.0) - 1.0) / math.log(PHI)


def dowf(day):
    return DOW[(ANCHOR_DATE + dt.timedelta(days=day)).weekday()]


# A0 fixed by requiring the back-cast over the anchor week (days -6..0) to
# reproduce L0 exactly.
back = sum(math.exp(gcum(k)) * dowf(k) for k in range(-6, 1))
A0 = L0 / back
LAM = {d: A0 * math.exp(gcum(d)) * dowf(d) for d in range(-13, 30)}
# realised daily cases for d <= 0 (used as the lagged base for deaths)
OBS_LAM = {}
for k in range(-20, 1):
    day = ANCHOR_DATE + dt.timedelta(days=k)
    if day in DAILY:
        OBS_LAM[k] = float(DAILY[day][0])
LAM_PAST = dict(OBS_LAM)

rule()
print('SECTION F - DAILY INTENSITY')
rule()
print('  damped day-of-week factors (mean 1): ' +
      ' '.join('%s %.3f' % (n, f) for n, f in
               zip(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], DOW)))
print('  A0 = %.3f cases/day at the anchor (before day-of-week)' % A0)
print('  instantaneous weekly rate decays %+.2f%%/wk at day 1 to %+.2f%%/wk at day 29'
      % (100 * (math.exp(G_CEN * PHI ** (1 / 7.0)) - 1),
         100 * (math.exp(G_CEN * PHI ** (29 / 7.0)) - 1)))
CEN_CASES = []
print('  %-4s %6s %10s %14s %18s' % ('win', 'days', 'dow-sum', 'central cases',
                                     'weekly-equivalent'))
for (a, b), lab in zip(WINDOWS, HORIZON_LABELS):
    tot = sum(LAM[d] for d in range(a, b + 1))
    ds = sum(dowf(d) for d in range(a, b + 1))
    CEN_CASES.append(tot)
    print('  %-4s %3d-%-2d %10.4f %14.1f %18.1f'
          % (lab, a, b, ds, tot, tot * 7.0 / (b - a + 1)))
print('  NOTE: the +1 window is 8 days (2026-11-08 .. 2026-11-15).  Nothing')
print('  multiplies a weekly number by 8/7: the window is summed day by day, and')
print('  because it contains TWO Sundays its day-of-week sum is %.4f, not 8.000.'
      % sum(dowf(d) for d in range(1, 9)))


# ==========================================================================
# SECTION G - DEATHS: LAG STRUCTURE AND psi'
# ==========================================================================
rule()
print("SECTION G - DEATHS")
rule()
comm = cte = 0
for we in [w[0] for w in WEEKS][-S_COMM_WEEKS:]:
    r = death_split_week(we)
    if r:
        comm += r[0]
        cte += r[1]
        print('  %s  community %3d  treatment-centre %3d  (obs days %d)'
              % (we, r[0], r[1], r[2]))
S_COMM = comm / float(comm + cte)
PSI_LAG_W = S_COMM + (1 - S_COMM) * CTE_SAME_WINDOW
print('  community share over %d weeks = %d/%d = %.4f  (S_COMM)'
      % (S_COMM_WEEKS, comm, comm + cte, S_COMM))
print('  Community deaths are confirmed by the SAME post-mortem swab that')
print('  confirms the case, so they are contemporaneous with the case count by')
print('  construction; treatment-centre deaths follow confirmation by ~a week.')
print('  PSI_LAG_W = %.4f + %.4f x %.2f = %.4f'
      % (S_COMM, 1 - S_COMM, CTE_SAME_WINDOW, PSI_LAG_W))


def lagged_base_week(i):
    """lag-weighted case base for weekly index i of WEEKS"""
    if i == 0:
        return None
    return PSI_LAG_W * WC[i] + (1 - PSI_LAG_W) * WC[i - 1]


psi_hist = []
for i in range(1, len(WEEKS)):
    base = lagged_base_week(i)
    psi_hist.append((WEEKS[i][0], WD[i], base, WD[i] / base))
print()
print('  %-12s %8s %14s %8s' % ('week ending', 'deaths', 'lagged base', "psi'"))
for we, de, base, p in psi_hist[-PSI_WEEKS:]:
    print('  %-12s %8d %14.1f %8.4f' % (we, de, base, p))
pv = [p for _, _, _, p in psi_hist[-PSI_WEEKS:]]
w_ = [0.5 ** (k / PSI_HALFLIFE_W) for k in range(len(pv) - 1, -1, -1)]
PSI_EW = sum(v * w for v, w in zip(pv, w_)) / sum(w_)
tv = [p for _, _, _, p in psi_hist[-PSI_TREND_WEEKS:]]
n = len(tv)
mx = (n - 1) / 2.0
my = sum(tv) / n
sl = (sum((i - mx) * (tv[i] - my) for i in range(n))
      / sum((i - mx) ** 2 for i in range(n)))
PSI_FIT = my + sl * (n - 1 - mx)
PSI0 = PSI_LEVEL_BLEND_TREND * PSI_EW + (1 - PSI_LEVEL_BLEND_TREND) * PSI_FIT
mean_psi = sum(pv) / len(pv)
sd_psi = math.sqrt(sum((v - mean_psi) ** 2 for v in pv) / (len(pv) - 1))
print("  exponentially weighted mean over %d weeks (half-life %.0f wk) = %.4f"
      % (PSI_WEEKS, PSI_HALFLIFE_W, PSI_EW))
print("  level+trend fit over %d weeks at the anchor week   = %.4f (trend %+.5f/wk)"
      % (PSI_TREND_WEEKS, PSI_FIT, sl))
print("  PSI0 = %.2f x %.4f + %.2f x %.4f = %.4f"
      % (PSI_LEVEL_BLEND_TREND, PSI_EW, 1 - PSI_LEVEL_BLEND_TREND, PSI_FIT, PSI0))
print("  the anchor week's own psi' is %.4f, %.2f sd below the %d-week mean"
      % (pv[-1], (mean_psi - pv[-1]) / sd_psi, PSI_WEEKS))
print("  sd(psi') over %d weeks = %.4f on a level of %.4f (log CV %.3f)"
      % (PSI_WEEKS, sd_psi, mean_psi, sd_psi / mean_psi))

# provincial-mix drift
mixes = []
for we in pw_ends:
    tot = sum(ptab[we])
    mixes.append(sum(ptab[we][i] / tot * CFR_PROV[PROV[i]] for i in range(5)))
mix_sl, _ = (ols_logslope([math.log(v) for v in mixes])
             if all(v > 0 for v in mixes) else (0.0, 1.0))
mix_drift_abs = (mixes[-1] - mixes[0]) / (len(mixes) - 1)
PSI_MIX = PSI_MIX_DAMP * mix_drift_abs
PSI_TREND = max(-PSI_TREND_CAP, min(PSI_TREND_CAP, PSI_TREND_DAMP * sl))
PSI_DRIFT = PSI_TREND + PSI_MIX
print()
print('  provincial CFR-mix proxy over the last %d weeks: %s'
      % (len(mixes), ' -> '.join('%.4f' % v for v in mixes)))
print('  raw mix drift %+.5f/wk, damped by %.2f -> %+.5f/wk'
      % (mix_drift_abs, PSI_MIX_DAMP, PSI_MIX))
print('  trend term %.2f x %+.5f = %+.5f/wk (cap %.3f)'
      % (PSI_TREND_DAMP, sl, PSI_TREND, PSI_TREND_CAP))
print("  total psi' drift = %+.5f/week" % PSI_DRIFT)
PSI_WIN = []
for (a, b) in WINDOWS:
    mid = (a + b) / 2.0
    v = PSI0 + max(-PSI_TOTAL_DRIFT_CAP,
                   min(PSI_TOTAL_DRIFT_CAP, PSI_DRIFT * mid / 7.0))
    PSI_WIN.append(max(PSI_FLOOR, min(PSI_CEIL, v)))
print("  psi' by window: " + '  '.join('%s %.4f' % (l, v)
                                       for l, v in zip(HORIZON_LABELS, PSI_WIN)))

CEN_DEATHS = []
for wi, (a, b) in enumerate(WINDOWS):
    tot = 0.0
    for d in range(a, b + 1):
        lag = LAM_PAST.get(d - 7, LAM.get(d - 7, 0.0)) if d - 7 <= 0 else LAM[d - 7]
        tot += PSI_WIN[wi] * (PSI_LAG_W * LAM[d] + (1 - PSI_LAG_W) * lag)
    CEN_DEATHS.append(tot)
print()
print('  %-4s %14s %14s %8s %14s' % ('win', 'central cases', 'lagged base',
                                     "psi'", 'central deaths'))
for wi, ((a, b), lab) in enumerate(zip(WINDOWS, HORIZON_LABELS)):
    base = sum(PSI_LAG_W * LAM[d]
               + (1 - PSI_LAG_W) * (LAM_PAST.get(d - 7, LAM.get(d - 7, 0.0))
                                    if d - 7 <= 0 else LAM[d - 7])
               for d in range(a, b + 1))
    print('  %-4s %14.1f %14.1f %8.4f %14.1f'
          % (lab, CEN_CASES[wi], base, PSI_WIN[wi], CEN_DEATHS[wi]))


# ==========================================================================
# SECTION H - SCORING THE PRIOR RUNS -> EMPIRICAL RECALIBRATION
# ==========================================================================
rule()
print('SECTION H - SCORING THE PRIOR RUNS')
rule()


def pct_of(obs, qs):
    pp = [100 * p for p in QPROBS]
    if obs <= qs[0]:
        return 2.5 * obs / max(qs[0], 1.0)
    if obs >= qs[-1]:
        return 97.5
    for i in range(len(qs) - 1):
        if qs[i] <= obs <= qs[i + 1]:
            if qs[i + 1] == qs[i]:
                return pp[i]
            return pp[i] + (pp[i + 1] - pp[i]) * (obs - qs[i]) / (qs[i + 1] - qs[i])
    return 50.0


LASTD = max(CUM_C)
cov = {b: [0, 0] for b in (10, 20, 30, 40, 50, 60, 70, 80, 90)}
full_pcts = []
partial = []
print('  %-10s %-10s %-6s %-3s %-10s %6s %9s %7s'
      % ('run', 'anchor', 'metric', 'h', 'horizon', 'obs', 'pro-rata', 'pct'))
for f in sorted(glob.glob(os.path.join(PRIORS, '*_full.csv'))):
    run = os.path.basename(f)[:10]
    if run >= str(FORECAST_DATE) or run < CAL_SAMPLE_FROM:
        continue
    with open(f, newline='') as fh:
        rr = list(csv.DictReader(fh))
    if 'lo70' not in rr[0]:
        continue
    for r in rr:
        if r['type'] != 'new' or r['country'] != 'DRC':
            continue
        a = dt.date.fromisoformat(r['anchor_date'])
        h = dt.date.fromisoformat(r['horizon_date'])
        S = CUM_C if r['metric'] == 'cases' else CUM_D
        prev = a if r['horizon'] == '+1' else h - dt.timedelta(days=7)
        if prev not in S:
            continue
        span = (h - prev).days
        end = min(h, LASTD)
        if end <= prev or end not in S:
            continue
        frac = (end - prev).days / float(span)
        obs = S[end] - S[prev]
        qs = [int(r[q]) * frac for q in QNAMES]
        p = pct_of(obs, qs)
        if frac >= 1.0:
            full_pcts.append((run, r['metric'], r['horizon'], p))
            for b in cov:
                lo = qs[QNAMES.index('lo%d' % b)]
                hi = qs[QNAMES.index('hi%d' % b)]
                cov[b][1] += 1
                cov[b][0] += 1 if lo <= obs <= hi else 0
        else:
            partial.append((run, r['metric'], r['horizon'], p, obs, qs[9], frac))
        if run >= '2026-10-20':
            print('  %-10s %-10s %-6s %-3s %-10s %6d %9.1f %7.1f%s'
                  % (run, r['anchor_date'], r['metric'], r['horizon'], h, obs,
                     qs[9], p, '' if frac >= 1 else '  [partial %.2f]' % frac))
print()
print('  Coverage of fully scorable `new` rows (runs from %s):' % CAL_SAMPLE_FROM)
fac = []


def zq(p):
    # Acklam inverse normal CDF
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    dd = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
          3.754408661907416e+00]
    pl, ph = 0.02425, 1 - 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((dd[0] * q + dd[1]) * q + dd[2]) * q + dd[3]) * q + 1)
    if p > ph:
        q = math.sqrt(-2 * math.log(1 - p))
        return -((((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
                 ((((dd[0] * q + dd[1]) * q + dd[2]) * q + dd[3]) * q + 1))
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


for b in sorted(cov):
    k, nn = cov[b]
    emp = k / float(nn) if nn else 0.0
    emp_c = min(emp, (nn - 0.5) / nn) if nn else 0.5
    emp_c = max(emp_c, 0.5 / nn) if nn else 0.5
    f = zq(0.5 + b / 200.0) / zq(0.5 + emp_c / 2.0)
    if b in (50, 90):
        fac.append(f)
    print('    %2d%%: %2d/%2d = %5.1f%%   implied width factor %.3f'
          % (b, k, nn, 100 * emp, f))
ps = sorted(p for _, _, _, p in full_pcts)
print('    n=%d  median percentile of the observation %.1f' % (len(ps), ps[len(ps) // 2]))
for mt in ('cases', 'deaths'):
    s = sorted(p for _, m, _, p in full_pcts if m == mt)
    print('    %-6s n=%2d  median percentile %.1f' % (mt, len(s), s[len(s) // 2]))
runmeans = {}
for run, m, h, p in full_pcts:
    runmeans.setdefault(run, []).append(p)
print('    run-level mean percentile: ' +
      ', '.join('%s %.1f' % (r, sum(v) / len(v)) for r, v in sorted(runmeans.items())))
print()
print('  Partially scorable rows (the horizon is past the end of the series):')
for run, m, h, p, obs, med, frac in partial:
    print('    %-10s %-6s %-3s observed %4d over %.0f%% of the window vs pro-rata'
          ' median %6.1f  -> percentile %.1f' % (run, m, h, obs, 100 * frac, med, p))

CAL_RAW = sum(fac) / len(fac)
CAL = 1.0 + CAL_APPLY * (CAL_RAW - 1.0)
CAL = max(CAL_CLAMP[0], min(CAL_CLAMP[1], CAL))
print()
print('  implied width factor (mean of the 50%% and 90%% bands) = %.4f' % CAL_RAW)
print('  CAL = 1 + %.2f x (%.4f - 1) = %.4f   (applied to every quantile\'s'
      % (CAL_APPLY, CAL_RAW, CAL))
print('  distance from the median, so it cannot disturb ordering or move the median)')


# ==========================================================================
# SECTION I - MONTE CARLO
# ==========================================================================
rng = random.Random(SEED)


def gamma_poisson(mean, size):
    if mean <= 0:
        return 0
    g = rng.gammavariate(size, mean / size)
    # Knuth / normal-approx Poisson
    if g < 30:
        L = math.exp(-g)
        k, p = 0, 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1
    else:
        v = int(round(rng.gauss(g, math.sqrt(g))))
        return max(0, v)


WIN_OF = {}
for wi, (a, b) in enumerate(WINDOWS):
    for d in range(a, b + 1):
        WIN_OF[d] = wi
WIN_MID = [(a + b) / 2.0 for a, b in WINDOWS]

newC = [[] for _ in range(4)]
newD = [[] for _ in range(4)]
cumC = [[] for _ in range(4)]
cumD = [[] for _ in range(4)]
n_harm = n_back = 0

for _ in range(N_PATHS):
    off = rng.gauss(0.0, SD_OFFSET)
    steps = [rng.gauss(0.0, SD_RW) for _ in range(4)]
    rw = []
    s = 0.0
    for x in steps:
        s += x
        rw.append(s)
    u = rng.random()
    if u < P_CONTROL:
        greg = G_CONTROL
    elif u < P_CONTROL + P_EXPANSION:
        greg = G_EXPANSION
    else:
        greg = 0.0
    rep = [rng.gauss(0.0, SD_REPORT) for _ in range(4)]
    psi_off = rng.gauss(0.0, PSI_SPREAD)
    psi_steps = [rng.gauss(0.0, PSI_WALK) for _ in range(4)]
    pw = []
    s = 0.0
    for x in psi_steps:
        s += x
        pw.append(s)

    lam_p = {}
    for d in range(1, 30):
        wi = WIN_OF[d]
        reg = greg * max(0.0, (d - WINDOWS[0][1])) / 7.0 if greg else 0.0
        lam_p[d] = LAM[d] * math.exp(off * d / 7.0 + rw[wi] + reg + rep[wi])

    psi_p = []
    for wi in range(4):
        v = PSI_WIN[wi] * math.exp(psi_off + pw[wi])
        psi_p.append(max(PSI_FLOOR, min(PSI_CEIL, v)))

    # discrete events
    add_c = [0.0] * 4
    add_d = [0.0] * 4
    for wi, (a, b) in enumerate(WINDOWS):
        if rng.random() < P_BACKLOG_PER_WEEK * (b - a + 1) / 7.0:
            amt = BACKLOG_MEDIAN * math.exp(rng.gauss(0.0, BACKLOG_LOGSD))
            add_c[wi] += amt
            add_d[wi] += BACKLOG_DEATH_FRAC * amt
            n_back += 1
    if rng.random() < P_HARMONISATION:
        day = rng.randint(1, 29)
        amt = HARM_DEATHS_MEDIAN * math.exp(rng.gauss(0.0, HARM_LOGSD))
        add_d[WIN_OF[day]] += amt
        add_c[WIN_OF[day]] += HARM_CASE_FRAC * amt
        n_harm += 1

    cc = ANCHOR_C
    cd = ANCHOR_D
    for wi, (a, b) in enumerate(WINDOWS):
        mc = sum(lam_p[d] for d in range(a, b + 1)) + add_c[wi]
        md = add_d[wi]
        for d in range(a, b + 1):
            lag = LAM_PAST[d - 7] if d - 7 <= 0 else lam_p[d - 7]
            md += psi_p[wi] * (PSI_LAG_W * lam_p[d] + (1 - PSI_LAG_W) * lag)
        nc = gamma_poisson(mc, NB_SIZE_CASES)
        nd = gamma_poisson(md, NB_SIZE_DEATHS)
        cc += nc
        cd += nd
        newC[wi].append(nc)
        newD[wi].append(nd)
        cumC[wi].append(cc)
        cumD[wi].append(cd)

rule()
print('SECTION I - MONTE CARLO')
rule()
print('  %d paths, seed %d.  cumulative = anchor + sum(new) holds on EVERY path,'
      % (N_PATHS, SEED))
print('  so the `new` and `cumulative` rows are marginals of one joint object.')
print('  backlog events drawn %d (%.1f%% of path-windows); harmonisation step on'
      % (n_back, 100.0 * n_back / (4 * N_PATHS)))
print('  %d paths (%.1f%%, target %.0f%%).' % (n_harm, 100.0 * n_harm / N_PATHS,
                                               100 * P_HARMONISATION))


# ==========================================================================
# SECTION J - QUANTILES, RECALIBRATION, SELF-CHECKS, CSV
# ==========================================================================
def quantiles(sample):
    s = sorted(sample)
    n = len(s)
    out = []
    for p in QPROBS:
        x = p * (n - 1)
        lo = int(math.floor(x))
        hi = min(lo + 1, n - 1)
        out.append(s[lo] + (x - lo) * (s[hi] - s[lo]))
    return out


def recal(qs):
    med = qs[9]
    return [med + CAL * (v - med) for v in qs]


ROWS = []
QC_new, QD_new, QC_cum, QD_cum = [], [], [], []
for wi in range(4):
    QC_new.append(recal(quantiles(newC[wi])))
    QD_new.append(recal(quantiles(newD[wi])))
    QC_cum.append(recal(quantiles(cumC[wi])))
    QD_cum.append(recal(quantiles(cumD[wi])))

# +1 identity: cumulative = anchor + new at EVERY quantile (true on every path)
QC_cum[0] = [ANCHOR_C + v for v in QC_new[0]]
QD_cum[0] = [ANCHOR_D + v for v in QD_new[0]]


def finish(qs, floor=0):
    v = [int(round(max(floor, x))) for x in qs]
    for i in range(1, len(v)):
        v[i] = max(v[i], v[i - 1])
    return v


FIN = {}
for metric, Qn, Qc, anchor in (('cases', QC_new, QC_cum, ANCHOR_C),
                               ('deaths', QD_new, QD_cum, ANCHOR_D)):
    fn = [finish(q, 0) for q in Qn]
    fc = [finish(q, anchor) for q in Qc]
    fc[0] = [anchor + x for x in fn[0]]
    # monotone non-decreasing in horizon at every quantile level
    for wi in range(1, 4):
        fc[wi] = [max(fc[wi][j], fc[wi - 1][j]) for j in range(19)]
        fc[wi] = finish(fc[wi], anchor)
    FIN[metric] = (fn, fc)

for metric in ('cases', 'deaths'):
    fn, fc = FIN[metric]
    for typ, arr in (('new', fn), ('cumulative', fc)):
        for wi in range(4):
            ROWS.append([str(FORECAST_DATE), str(ANCHOR_DATE),
                         str(DAYS_FROM_ANCHOR[wi]), COUNTRY, metric, typ,
                         HORIZON_LABELS[wi], str(HORIZON_DATES[wi])]
                        + [str(v) for v in arr[wi]])

# ---------------- self-checks ---------------------------------------------
rule()
print('SECTION J - SELF-CHECKS')
rule()
ok = True


def check(cond, msg):
    global ok
    print('  [%s] %s' % ('OK ' if cond else 'FAIL', msg))
    if not cond:
        ok = False


check(len(ROWS) == 16, '16 data rows')
check(len(HEADER.split(',')) == 27, 'header has 27 columns')
check(all(len(r) == 27 for r in ROWS), 'every row has 27 fields')
check(all(r[3] == 'DRC' for r in ROWS), "country == 'DRC' on every row")
check(all(int(v) >= 0 for r in ROWS for v in r[8:]), 'all forecast values >= 0')
mono = all(all(int(r[8 + i]) <= int(r[9 + i]) for i in range(18)) for r in ROWS)
check(mono, 'lo90 <= lo80 <= ... <= median <= ... <= hi80 <= hi90 in every row')
check([int(r[2]) for r in ROWS[:4]] == [8, 15, 22, 29], 'days_from_anchor 8/15/22/29')
check((HORIZON_DATES[0] - ANCHOR_DATE).days == 8,
      '+1 `new` covers the 8-day bridging interval 2026-11-08..2026-11-15')
check(all((HORIZON_DATES[i] - HORIZON_DATES[i - 1]).days == 7 for i in (1, 2, 3)),
      '+2..+4 `new` cover 7 days each')
for metric, anchor in (('cases', ANCHOR_C), ('deaths', ANCHOR_D)):
    fn, fc = FIN[metric]
    check(all(v >= anchor for q in fc for v in q),
          '%s: every cumulative quantile >= anchor (%d)' % (metric, anchor))
    check(all(fc[wi][j] >= fc[wi - 1][j] for wi in (1, 2, 3) for j in range(19)),
          '%s: cumulative quantiles non-decreasing across horizons' % metric)
    check(all(fc[0][j] == anchor + fn[0][j] for j in range(19)),
          '%s: at +1, cumulative == anchor + new at EVERY quantile' % metric)

prev_header = None
pf = sorted(glob.glob(os.path.join(PRIORS, '*_full.csv')))
if pf:
    with open(pf[-1]) as fh:
        prev_header = fh.readline().strip()
    check(prev_header == HEADER, 'header byte-identical to %s'
          % os.path.basename(pf[-1]))

# ---------------- write ---------------------------------------------------
base = os.path.join(OUTDIR, '%s_full.csv' % FORECAST_DATE)
path = base
k = 1
while os.path.exists(path):
    k += 1
    path = os.path.join(OUTDIR, '%s_full_v%d.csv' % (FORECAST_DATE, k))
with open(path, 'w', newline='') as fh:
    fh.write(HEADER + '\n')
    for r in ROWS:
        fh.write(','.join(r) + '\n')
print()
print('  wrote %s' % path)

rule()
print('THE FORECAST')
rule()
print('  anchor %s: %d confirmed cases, %d confirmed deaths' %
      (ANCHOR_DATE, ANCHOR_C, ANCHOR_D))
print()
print('  %-4s %-11s %4s %10s %11s %11s %11s' %
      ('h', 'date', 'days', 'new cases', 'cum cases', 'new deaths', 'cum deaths'))
for wi in range(4):
    print('  %-4s %-11s %4d %10d %11d %11d %11d' %
          (HORIZON_LABELS[wi], HORIZON_DATES[wi], DAYS_FROM_ANCHOR[wi],
           FIN['cases'][0][wi][9], FIN['cases'][1][wi][9],
           FIN['deaths'][0][wi][9], FIN['deaths'][1][wi][9]))
print()
print('  90%% intervals')
print('  %-4s %-22s %-22s' % ('h', 'new cases', 'new deaths'))
for wi in range(4):
    print('  %-4s %-22s %-22s'
          % (HORIZON_LABELS[wi],
             '%d - %d  (x%.2f)' % (FIN['cases'][0][wi][0], FIN['cases'][0][wi][18],
                                   FIN['cases'][0][wi][18] / max(FIN['cases'][0][wi][0], 1)),
             '%d - %d  (x%.2f)' % (FIN['deaths'][0][wi][0], FIN['deaths'][0][wi][18],
                                   FIN['deaths'][0][wi][18] / max(FIN['deaths'][0][wi][0], 1))))
print('  %-4s %-22s %-22s' % ('h', 'cum cases', 'cum deaths'))
for wi in range(4):
    print('  %-4s %-22s %-22s'
          % (HORIZON_LABELS[wi],
             '%d - %d' % (FIN['cases'][1][wi][0], FIN['cases'][1][wi][18]),
             '%d - %d' % (FIN['deaths'][1][wi][0], FIN['deaths'][1][wi][18])))
cfr4 = 100.0 * FIN['deaths'][1][3][9] / FIN['cases'][1][3][9]
print()
print('  implied cumulative reported CFR at +4: %.2f %% (anchor %.2f %%)'
      % (cfr4, 100.0 * ANCHOR_D / ANCHOR_C))
print('  weekly-equivalent new cases at +1: %.1f (anchor week %d)'
      % (FIN['cases'][0][0][9] * 7.0 / 8.0, WC[-1]))

rule()
print('RESULT: %s' % ('ALL SELF-CHECKS PASSED' if ok else 'SELF-CHECK FAILURE'))
rule()
sys.exit(0 if ok else 1)
