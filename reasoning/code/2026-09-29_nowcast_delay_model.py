#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak in the Democratic Republic of the Congo.

forecast_date        2026-09-29  (Tuesday; pipeline runtime contract)
information cutoff   2026-09-29 00:00 UTC
anchor_date          2026-09-26  (latest DRC series date on/before the cutoff that
                                  reports cumulative confirmed cases or deaths)
current_week_ending  2026-09-27  (latest Sunday on/before forecast_date; epi week 39,
                                  Mon 21 Sep - Sun 27 Sep 2026)
cohort               cases with symptom onset (deaths with date of death) in
                     2026-09-21 .. 2026-09-27 that will EVENTUALLY be reported as
                     confirmed.  Never-reported cases/deaths are NOT the target here
                     (separate underreporting task); they enter only as the floor
                     under the >+4-week residual.

WHAT THIS SCRIPT PRODUCES
    forecasts/future_underreporting/2026-09-29_full.csv      (18 rows, DRC only)

METHOD (occurrence-date nowcasting, parametric delay PMF)
    DRC publishes a *report-date cumulative* series and no public reporting
    triangle, so the delay distribution cannot be estimated from a triangle.  It is
    SPECIFIED parametrically from (a) in-repo pipeline evidence for epi week 39 and
    (b) published EVD / nowcasting delay benchmarks, then propagated by Monte Carlo
    over parameter uncertainty.  Every conditional probability is evaluated
    ANALYTICALLY given a parameter draw (no inner sampling), so the only Monte Carlo
    noise is over parameters.

    For one cohort member with occurrence day j (0 = Mon 21 Sep ... 6 = Sun 27 Sep,
    uniform within the week):

    DENOMINATOR.  The cohort is the week's cases/deaths that will EVENTUALLY be
    reported as confirmed.  Cases and deaths that are NEVER reported are excluded
    (they belong to the separate underreporting task), so the published fractions are
    conditional on eventual reporting and `still_unreported_fraction` at +4 is the
    share arriving LATER than four weeks - very late reports, not never-reported ones.
    NOTE: the 2026-09-22 and earlier runs of this series used the TRUE cohort as the
    denominator, i.e. they multiplied by (1 - p_perm) and let the permanent undercount
    sit inside the +4 residual.  That is corrected here; `p_perm_diag` below reproduces
    the old parameterisation as a diagnostic so the two series can be reconciled.

        with prob q         -> lumpy database-harmonisation / batch channel,
                               D ~ Uniform(a_h, b_h) days
        with prob (1-q)     -> routine pipeline,
                               cases  : D ~ Lognormal(median m, sigma s)
                               deaths : two-component mixture
                                        w_com  * Lognormal(m_com, s_com)
                                      + (1-w_com)*Lognormal(m_cte, s_cte)

    Present in the week-39 report iff j + D <= 6 (report covering through Sun 27 Sep);
    present by the end of horizon week +k iff j + D <= 6 + 7k.  Hence, per draw,

        u0  = 1 - P(j+D <= 6)
        l_k = P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
        s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)   (s_4 = arrives after +4)

    The coherence identities therefore hold EXACTLY inside every draw, and because
    s_k <= s_{k-1} <= u0 pointwise, they also hold at every quantile level.

ALL CURRENT-OUTBREAK FIGURES BELOW TRACE TO IN-REPO FILES:
    data/processed/DRC_numerical_data_daily.csv                 (counts)
    data/processed/DRC_numerical_data_daily_metadata.json       (provenance, SitRep N deg 135)
    data/npi-summaries/npi_summary.json        entry 5          (daily samples analysed / positives)
    data/context-summaries/context_summary.json entries 17,19,70,63,96,134,141,157,209,225,242
    data/spread-summaries/spread_summary.json  entry 0          (daily INSP SitRep narrative)
No current-outbreak figure is taken from the web.  Web sources are methodological /
benchmark only and are listed in the reasoning file.
"""

import csv
import datetime as dt
import json
import math
import os
import numpy as np
from scipy.stats import norm

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED = 20260929
N_REP = 200_000                      # parameter replicates (probabilities are analytic)
rng = np.random.default_rng(SEED)

FORECAST_DATE       = dt.date(2026, 9, 29)
ANCHOR_DATE         = dt.date(2026, 9, 26)
CURRENT_WEEK_ENDING = dt.date(2026, 9, 27)
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in range(5)]

# ----------------------------------------------------------------------------------
# 1.  EVIDENCE READ OFF THE IN-REPO SERIES (asserted, not typed in)
# ----------------------------------------------------------------------------------

def load_series():
    path = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
    out = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"]
            k = r["national_cumulative_confirmed_deaths"]
            out[d] = (int(c) if c else None, int(k) if k else None)
    return out

SERIES = load_series()

# Documented repair (in memory only; the CSV on disk is not modified).
# data/processed/DRC_numerical_data_daily.csv carries a BLANK confirmed-deaths cell
# for 2026-09-16 (the GitHub mirror row for that day has no deaths column).  INSP
# situation report N deg 125, reporting day 16 Sep 2026, records 7,475 cumulative
# confirmed cases and 3,605 confirmed deaths -- data/spread-summaries/spread_summary.json
# entry 0.  Without the repair the carried-forward value turns the 16/17 Sep daily
# death increments into 0 and 62 and corrupts the EW38 running-median comparator.
# Weekly totals are unaffected either way (EW38 deaths = 3732 - 3510 = 222).
_REPAIR = {dt.date(2026, 9, 16): (7475, 3605)}
for _d, (_c, _k) in _REPAIR.items():
    _c0, _k0 = SERIES[_d]
    assert _c0 == _c, (_d, _c0, _c)
    assert _k0 is None, (_d, _k0)
    SERIES[_d] = (_c, _k)

def cum(day):
    """Last reported cumulative (cases, deaths) on or before `day`."""
    c = k = None
    for d in sorted(SERIES):
        if d <= day:
            if SERIES[d][0] is not None:
                c = SERIES[d][0]
            if SERIES[d][1] is not None:
                k = SERIES[d][1]
    return c, k

ANCHOR_CASES, ANCHOR_DEATHS = cum(ANCHOR_DATE)

def week_increment(week_end):
    c1, k1 = cum(week_end)
    c0, k0 = cum(week_end - dt.timedelta(days=7))
    return c1 - c0, k1 - k0

# Sunday share of the completed week, EW31..EW38 (the eight completed post-dump weeks).
SUNDAY_SHARE_WEEKS = [dt.date(2026, 8, 2) + dt.timedelta(days=7 * i) for i in range(8)]

def sunday_shares():
    sc, sd = [], []
    for s in SUNDAY_SHARE_WEEKS:
        wc, wd = week_increment(s)
        c1, k1 = cum(s)
        c0, k0 = cum(s - dt.timedelta(days=1))
        sc.append((c1 - c0) / wc)
        sd.append((k1 - k0) / wd)
    return float(np.mean(sc)), float(np.mean(sd)), sc, sd

SUN_C, SUN_D, SUN_C_LIST, SUN_D_LIST = sunday_shares()

# EW39 observed Mon-Sat (anchor is Sat 26 Sep: 6 of 7 days observed)
EW39_MONSAT_C = cum(dt.date(2026, 9, 26))[0] - cum(dt.date(2026, 9, 20))[0]
EW39_MONSAT_D = cum(dt.date(2026, 9, 26))[1] - cum(dt.date(2026, 9, 20))[1]
EW38_FULL_C, EW38_FULL_D = week_increment(dt.date(2026, 9, 20))
EW37_FULL_C, EW37_FULL_D = week_increment(dt.date(2026, 9, 13))

# Sunday-completed EW39 (context / implied counts only; the published fractions do
# NOT depend on it -- horizon 0 is the report covering through Sun 27 Sep either way)
EW39_FULL_C = EW39_MONSAT_C / (1.0 - SUN_C)
EW39_FULL_D = EW39_MONSAT_D / (1.0 - SUN_D)

# --- daily report-date increments, used for the Nowcast-It running-median bound -----
def daily_increments(start, end):
    """Day-by-day (cases, deaths) increments over [start, end], carrying gaps."""
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    inc_c, inc_d = [], []
    for d in days:
        c1, k1 = cum(d)
        c0, k0 = cum(d - dt.timedelta(days=1))
        inc_c.append(c1 - c0)
        inc_d.append(k1 - k0)
    return days, inc_c, inc_d

def running_median_excess(series_with_lead, n_target):
    """
    Tariq et al. (Nowcast-It, 2025): a spike is replaced by 'the running median of
    the previous three data points'; the excess over that median is an UPPER BOUND on
    the day's retrospective/batch content.  `series_with_lead` holds 3 lead-in days
    followed by the n_target days to be scored.
    """
    exc = []
    for i in range(3, 3 + n_target):
        med = float(np.median(series_with_lead[i - 3:i]))
        exc.append(max(0.0, series_with_lead[i] - med))
    return exc

_, lead_c, lead_d = daily_increments(dt.date(2026, 9, 18), dt.date(2026, 9, 26))  # 3 lead + 6
EW39_EXC_C = running_median_excess(lead_c, 6)
EW39_EXC_D = running_median_excess(lead_d, 6)
BOUND_Q_CASES  = sum(EW39_EXC_C) / EW39_MONSAT_C
BOUND_Q_DEATHS = sum(EW39_EXC_D) / EW39_MONSAT_D

_, lead_c38, lead_d38 = daily_increments(dt.date(2026, 9, 11), dt.date(2026, 9, 19))
EW38_EXC_C = running_median_excess(lead_c38, 6)
EW38_EXC_D = running_median_excess(lead_d38, 6)
EW38_MONSAT_C = cum(dt.date(2026, 9, 19))[0] - cum(dt.date(2026, 9, 13))[0]
EW38_MONSAT_D = cum(dt.date(2026, 9, 19))[1] - cum(dt.date(2026, 9, 13))[1]
BOUND38_C = sum(EW38_EXC_C) / EW38_MONSAT_C
BOUND38_D = sum(EW38_EXC_D) / EW38_MONSAT_D

# ----------------------------------------------------------------------------------
# 2.  PIPELINE EVIDENCE FOR EW38 vs EW39 (in-repo qualitative summaries, transcribed
#     here so the arithmetic that sets the priors is reproducible and checkable)
#     Source: data/npi-summaries/npi_summary.json entry 5 ('national (DRC)',
#     collection and laboratory testing of samples), daily INSP figures.
# ----------------------------------------------------------------------------------
# samples analysed per day, national, by province:
#   (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
# The 22 Sep and 24 Sep national totals published by INSP (328 and 446 samples,
# 47 and 56 positives) exceed the province rows by one Sud-Ubangi item each: a
# Sud-Ubangi confirmation on 22 Sep counted nationally but not in the province
# laboratory row, and one Sud-Ubangi sample still being analysed on 24 Sep.
LAB = {
    # EW38 (Mon 14 - Sat 19 Sep)
    dt.date(2026, 9, 14): dict(samples=(203, 151, 45, 5, 5, 0),  pos=(57, 21, 9, 0, 0, 0)),
    dt.date(2026, 9, 15): dict(samples=(177, 160, 13, 6, 6, 0),  pos=(35, 21, 0, 1, 2, 0)),
    dt.date(2026, 9, 16): dict(samples=(204, 217, 16, 7, 3, 0),  pos=(41, 27, 2, 1, 0, 0)),
    dt.date(2026, 9, 17): dict(samples=(165, 171, 21, 17, 3, 0), pos=(37, 20, 4, 5, 0, 0)),
    dt.date(2026, 9, 18): dict(samples=(200, 116, 34, 6, 4, 0),  pos=(46, 18, 6, 3, 0, 0)),
    dt.date(2026, 9, 19): dict(samples=(151, 116, 19, 4, 2, 0),  pos=(38, 14, 5, 1, 0, 0)),
    # EW39 (Mon 21 - Sat 26 Sep)
    dt.date(2026, 9, 21): dict(samples=(172, 180, 27, 4, 1, 0),  pos=(19, 13, 5, 3, 0, 0)),
    dt.date(2026, 9, 22): dict(samples=(190, 130, 2, 4, 2, 0),   pos=(35, 11, 0, 0, 0, 1)),
    dt.date(2026, 9, 23): dict(samples=(257, 162, 26, 4, 4, 0),  pos=(31, 31, 6, 1, 1, 0)),
    dt.date(2026, 9, 24): dict(samples=(202, 218, 12, 8, 5, 1),  pos=(35, 17, 3, 0, 1, 0)),
    dt.date(2026, 9, 25): dict(samples=(315, 135, 10, 13, 1, 0), pos=(31, 9, 3, 0, 0, 0)),
    dt.date(2026, 9, 26): dict(samples=(212, 179, 9, 7, 15, 0),  pos=(57, 17, 3, 0, 1, 0)),
}
# INSP national sample totals as published (EW39 only; EW38 published no national line)
NAT_SAMPLES_EW39 = {dt.date(2026, 9, 21): 384, dt.date(2026, 9, 22): 328,
                    dt.date(2026, 9, 23): 453, dt.date(2026, 9, 24): 446,
                    dt.date(2026, 9, 25): 474, dt.date(2026, 9, 26): 422}
EW38_LAB_DAYS = [d for d in LAB if d <= dt.date(2026, 9, 19)]
EW39_LAB_DAYS = [d for d in LAB if d >= dt.date(2026, 9, 21)]

def lab_stats(days, prov=None):
    s = p = 0
    for d in days:
        if prov is None:
            s += sum(LAB[d]["samples"]); p += sum(LAB[d]["pos"])
        else:
            s += LAB[d]["samples"][prov]; p += LAB[d]["pos"][prov]
    return s, p, s / len(days), (p / s if s else float("nan"))

# INSP national alert cascade (context_summary.json entry 209).  23 Sep is not
# published nationally, so EW39 is scored on its five published days.
ALERTS = {   # day: (alerts, verified, validated, investigated, referred)
    dt.date(2026, 9, 14): (2022, 1568,  413,  408, 207),
    dt.date(2026, 9, 15): (2590, 1963,  423,  423, 185),
    dt.date(2026, 9, 16): (2222, 1922,  417,  417, 202),
    dt.date(2026, 9, 17): (2819, 2507, 1329, 1329, 201),
    dt.date(2026, 9, 18): (1852, 1447,  360,  360, 183),
    dt.date(2026, 9, 19): (2399, 2132,  427,  417, 179),
    dt.date(2026, 9, 21): (1898, None,   359, None, None),
    dt.date(2026, 9, 22): (2806, 2687,  449,  427, 195),
    dt.date(2026, 9, 24): (1877, None,   300, None, None),
    dt.date(2026, 9, 25): (1924, 1892,  321,  315, 170),
    dt.date(2026, 9, 26): (2340, 2084,  355,  338, 172),
}

# ----------------------------------------------------------------------------------
# 3.  PRIORS -- every judgement call is a named parameter with a documented basis
# ----------------------------------------------------------------------------------
# a_h, b_h: the lumpy harmonisation channel.  a_h = 6 days (shortest observed lag from
# a provincial reconciliation to its appearance nationally).  b_h widened 50 -> 54
# because the last full provincial harmonisation was 22 Jul 2026, i.e. 66 days before
# the anchor against an observed 17-19 day cadence, and because van de Kassteele et
# al. (2019) place ~99% completion at roughly six weeks (D = 42 d) in a STRONG
# European surveillance system - a reference point this outbreak is demonstrably past.
# b_h is now a DRAWN parameter, U(46, 66) days, because under the corrected
# denominator the >+4-week residual is driven entirely by the delay tail rather than
# by a permanent-undercount floor, so the length of the lumpy channel is load-bearing
# and deserves its own uncertainty.
A_H = 6.0
B_H_RANGE = (46.0, 66.0)

PRIORS = {
    "cases": dict(
        # m: median routine delay, occurrence -> appearance in the national report.
        # 2026-09-22 run had U(5.0, 8.6) after an ~11% lengthening on EW38's
        # laboratory contraction.  EW39 REVERSES that contraction: national
        # throughput 374.5 -> 417.8 samples/day (+11.6%), Ituri 183.3 -> 224.7
        # (+22.5%), pooled positivity 18.42% -> 13.32% (-5.1 pp), Ituri 23.09% ->
        # 15.43% (-7.7 pp), tests per confirmed case 5.43 -> 7.51 (+38%, and the
        # highest of the three weeks: EW37 was 6.46), alert verification 83.0% ->
        # ~94.2%.  m is therefore returned to (not below) the pre-EW38 level,
        # because the NON-laboratory limbs did not improve: investigation coverage
        # 95.1-98.1% (below 100%), national contact follow-up 84.5 -> 74.7% across
        # the week, weak DHIS2 alert entry in Ituri every day, Haut-Uele throughput
        # -42% at +5.7 pp positivity, and Ituri published no safe-burial/
        # infection-prevention data at all on 25 and 26 Sep.
        m=(4.6, 7.8),
        # s: lognormal sigma.  Widened 0.72-1.14 -> 0.74-1.16 for the sharply higher
        # WITHIN-week lumpiness (running-median bound 0.046 -> 0.162) and the
        # two-day epicentre reporting blackout, against provinces that are otherwise
        # converging rather than diverging this week.
        s=(0.74, 1.16),
        # q: share arriving through the lumpy harmonisation / batch channel.
        # RAISED 0.030-0.150 -> 0.040-0.165: the tenth consecutive week with no
        # documented retrospective/harmonisation/reclassification event, but the
        # running-median upper bound on within-week batch content jumped
        # 0.046 -> 0.162 (23 Sep +23, 26 Sep +22 of 334).  Only about half of that
        # excess is plausibly batch (23 Sep coincides with the week's highest
        # testing and a North Kivu cluster), so q is raised well below the bound.
        q=(0.040, 0.165),
        # p_perm_diag: never reported at all.  EXCLUDED from the published fractions
        # under the corrected denominator; retained only to reproduce the old
        # (2026-09-22 and earlier) parameterisation as a reconciliation diagnostic.
        # Trimmed 0.14-0.38 -> 0.13-0.36 on testing intensity
        # (7.51 tests/case), verification 83 -> 94%, Sud Ubangi resuming alert
        # reporting from 24 Sep, referral of validated suspects flat at ~47.7%
        # (46.9% de-spiked in EW38); offset by investigation coverage below 100%
        # and contact follow-up falling to 74.7%.
        p_perm_diag=(0.13, 0.36),
    ),
    "deaths": dict(
        # Two-component ascertainment: community deaths (post-mortem swab -> burial
        # team -> laboratory -> consolidation) and intra-treatment-centre deaths
        # (reported from inside the system).
        # m_com shortened 8.4-13.0 -> 7.9-12.4: EW38's swab-result queue visibly
        # drained into EW39 (community deaths -32.9% in EW38 but only -7.9% in EW39,
        # 114 -> 105, with a 34-community-death day on 26 Sep), and Ituri swab
        # coverage of burial alerts improved 68.8% -> 71.2% (257/361 over 21-24 Sep).
        # Not shortened further: Ituri burial completion fell to ~72% with alerts
        # postponed (11 on 23 Sep), 25 swab failures on 23 Sep, and Ituri published
        # NO safe-burial data at all on 25-26 Sep.
        m_com=(7.9, 12.4), s_com=(0.92, 1.30),
        # m_cte shortened 6.2-9.0 -> 6.0-8.6: the Matanda treatment centre opened at
        # Katwa on 21 Sep, raising North Kivu normed capacity 228 -> 308 beds, and
        # the share of North Kivu inpatients cared for outside standards-compliant
        # structures fell from 42-46% (EW38) to 18.9-32.2% (EW39); national isolation
        # census 893 (23 Sep) -> 773 (26 Sep), Ituri 440 -> 380 of 1 015 beds.
        m_cte=(6.0, 8.6), s_cte=(0.55, 0.88),
        # w_com: observed community share of confirmed deaths 0.760 (EW36) -> 0.683
        # (EW37) -> 0.603 (EW38) -> 0.621 (EW39, 105/169).  WHO (14-20 Sep) 61.3%.
        w_com=(0.56, 0.72),
        # q_deaths RAISED 0.06-0.19 -> 0.075-0.225: running-median bound on deaths
        # jumped 0.037 -> 0.254, almost all of it the 26 Sep day (49 deaths, 34 of
        # them community, 27 in Ituri, 74.1% of those in Mandima alone) on which
        # Ituri's burial pillar published nothing - a two-day consolidation, not a
        # single day's ascertainment.  Stays above q_cases: the one observed full
        # harmonisation (22 Jul) moved deaths +22.8% against cases +14.5%, and the
        # Ituri 'to be allocated' treatment-centre death block has not been
        # published since 8 Sep (408), i.e. opacity rather than resolution.
        q=(0.075, 0.225),
        # p_perm_diag HELD at 0.11-0.31 (diagnostic only, see cases): Ituri 19 of 104
        # alerts unswabbed (22 Sep, 18.3%),
        # 25 swab failures (23 Sep), 9 (24 Sep), WHO safe-burial coverage 86.5% for
        # 14-20 Sep with Fataki failing 53.7%; offset by North Kivu 50/54 and 39/40
        # bodies swabbed on 25-26 Sep and the Matanda opening.
        p_perm_diag=(0.11, 0.31),
    ),
}

# Week-on-week growth of the TRUE occurrence cohort, for the implied-count context
# only (section 5 of the reasoning file).  Re-centred DOWN from the 2026-09-22 run's
# [0.82, 1.10] central 0.94, which the realised EW37 -> EW38 completed-week ratios
# (cases 0.830, deaths 0.782) sat at or below.
G_RANGE = (0.72, 0.98)
G_CENTRAL = 0.84

# ----------------------------------------------------------------------------------
# 4.  DELAY CDF AND THE PER-DRAW QUANTITIES (analytic in D, exact over j)
# ----------------------------------------------------------------------------------
J_DAYS = np.arange(7)          # Mon..Sun of the cohort week, uniform


def lognorm_cdf(x, med, sig):
    """P(Lognormal(median=med, sigma=sig) <= x), vectorised, 0 for x <= 0."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    pos = x > 0
    if np.any(pos):
        out[pos] = norm.cdf((np.log(x[pos]) - np.log(med[pos])) / sig[pos])
    return out


def uniform_cdf(x, a, b):
    """P(Uniform(a, b) <= x); b may be an array."""
    return np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)


def prob_reported_by(T, pars, metric):
    """
    P(j + D <= T) with j ~ Uniform{0..6}, D the routine/batch mixture.
    `pars` holds arrays of length N_REP; returns an array of length N_REP.
    """
    acc = np.zeros(pars["q"].shape)
    for j in J_DAYS:
        x = np.full(pars["q"].shape, float(T - j))
        if metric == "cases":
            routine = lognorm_cdf(x, pars["m"], pars["s"])
        else:
            routine = (pars["w_com"] * lognorm_cdf(x, pars["m_com"], pars["s_com"])
                       + (1.0 - pars["w_com"]) * lognorm_cdf(x, pars["m_cte"], pars["s_cte"]))
        batch = uniform_cdf(x, A_H, pars["b_h"])
        acc += (1.0 - pars["q"]) * routine + pars["q"] * batch
    return acc / len(J_DAYS)


def draw_params(metric, n):
    U = rng.uniform
    p = PRIORS[metric]
    out = {"q": U(*p["q"], n), "p_perm_diag": U(*p["p_perm_diag"], n),
           "b_h": U(*B_H_RANGE, n)}
    if metric == "cases":
        out["m"] = U(*p["m"], n)
        out["s"] = U(*p["s"], n)
    else:
        out["m_com"] = U(*p["m_com"], n)
        out["s_com"] = U(*p["s_com"], n)
        out["m_cte"] = U(*p["m_cte"], n)
        out["s_cte"] = U(*p["s_cte"], n)
        out["w_com"] = U(*p["w_com"], n)
    return out


def simulate(metric, n=N_REP, pars=None, denominator="eventually_reported"):
    """
    denominator='eventually_reported' (published, per the task spec): fractions are
    conditional on the cohort member eventually being reported.
    denominator='true_cohort' (diagnostic only): the 2026-09-22-and-earlier
    parameterisation, in which never-reported cases sit inside the residual.
    """
    pars = draw_params(metric, n) if pars is None else pars
    keep = (1.0 - pars["p_perm_diag"]) if denominator == "true_cohort" else 1.0
    F = [prob_reported_by(6 + 7 * k, pars, metric) for k in range(5)]
    u0 = 1.0 - keep * F[0]
    late = [keep * (F[k] - F[k - 1]) for k in range(1, 5)]
    still, run = [], np.zeros_like(u0)
    for k in range(4):
        run = run + late[k]
        still.append(u0 - run)
    return dict(u0=u0, late=late, still=still, pars=pars)


# ----------------------------------------------------------------------------------
# 5.  QUANTILES AND COHERENCE
# ----------------------------------------------------------------------------------
LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
QCOLS = (["lo%d" % x for x in LEVELS] + ["median"]
         + ["hi%d" % x for x in reversed(LEVELS)])


def quantile_row(sample):
    ps = [(50 - x / 2) / 100 for x in LEVELS] + [0.5] + [(50 + x / 2) / 100 for x in reversed(LEVELS)]
    return list(np.quantile(sample, ps))


def enforce_ascending(row):
    """lo90 <= lo80 <= ... <= median <= ... <= hi90 (guards Monte Carlo ties)."""
    r = list(row)
    for i in range(1, len(r)):
        r[i] = max(r[i], r[i - 1])
    return r


def build(metric):
    res = simulate(metric)
    rows = {}
    rows[("unreported_this_week", 0)] = enforce_ascending(quantile_row(res["u0"]))
    for k in range(1, 5):
        rows[("late_report_fraction", k)] = enforce_ascending(quantile_row(res["late"][k - 1]))
        rows[("still_unreported_fraction", k)] = enforce_ascending(quantile_row(res["still"][k - 1]))
    return res, rows


def coherent_medians(rows):
    """
    Medians of differences are not differences of medians.  Re-derive the published
    still_unreported medians from the 3-dp-rounded u0 and late medians so that the
    identity holds EXACTLY at published precision, then widen the interval if the
    re-derived median would fall outside it.  The shift is <= a few thousandths.
    """
    mi = QCOLS.index("median")
    u0 = round(rows[("unreported_this_week", 0)][mi], 3)
    lates = [round(rows[("late_report_fraction", k)][mi], 3) for k in range(1, 5)]
    run = 0.0
    for k in range(1, 5):
        run += lates[k - 1]
        tgt = round(u0 - run, 3)
        row = rows[("still_unreported_fraction", k)]
        # shift the WHOLE row by the (few-thousandths) offset rather than clamping the
        # tails onto the median, so the Monte Carlo interval widths are preserved
        off = tgt - row[mi]
        row = [min(1.0, max(0.0, v + off)) for v in row]
        row[mi] = tgt
        rows[("still_unreported_fraction", k)] = enforce_ascending(row)
    # still_unreported must stay non-increasing in k, and <= u0, at EVERY quantile
    # level.  It already is, pointwise, inside each Monte Carlo draw; this clamp only
    # guards against the tiny median override above disturbing the ordering.
    for i in range(len(QCOLS)):
        prev = rows[("unreported_this_week", 0)][i]
        for k in range(1, 5):
            r = rows[("still_unreported_fraction", k)]
            r[i] = min(r[i], prev)
            prev = r[i]
    return rows


# ----------------------------------------------------------------------------------
# 6.  SELF-CHECKS
# ----------------------------------------------------------------------------------
def selfcheck_series():
    assert ANCHOR_CASES == 8067 and ANCHOR_DEATHS == 3901, (ANCHOR_CASES, ANCHOR_DEATHS)
    assert EW39_MONSAT_C == 334 and EW39_MONSAT_D == 169
    assert (EW38_FULL_C, EW38_FULL_D) == (475, 222)
    assert (EW37_FULL_C, EW37_FULL_D) == (572, 284)
    # every EW39 day's case increment equals that day's national laboratory positives
    days, inc_c, _ = daily_increments(dt.date(2026, 9, 21), dt.date(2026, 9, 26))
    agree = [(d, ic, sum(LAB[d]["pos"])) for d, ic in zip(days, inc_c)]
    bad = [a for a in agree if a[1] != a[2]]
    # the transcribed province sample rows must reproduce INSP's published national
    # sample total for every EW39 day
    for d, tot in NAT_SAMPLES_EW39.items():
        assert sum(LAB[d]["samples"]) == tot, (d, sum(LAB[d]["samples"]), tot)
    return agree, bad


def selfcheck_csv(path):
    """Re-read the written CSV and verify the published values end to end."""
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    hdr_expected = ("forecast_date,anchor_date,current_week_ending,country,metric,"
                    "quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,"
                    "lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,"
                    "hi80,hi90")
    with open(path) as fh:
        assert fh.readline().strip() == hdr_expected, "header mismatch"
    assert len(rows) == 18, len(rows)
    msgs = []
    for metric in ("cases", "deaths"):
        sub = {(r["quantity"], r["horizon"]): r for r in rows if r["metric"] == metric}
        assert len(sub) == 9
        get = lambda q, h, c="median": float(sub[(q, h)][c])
        u0 = get("unreported_this_week", "0")
        lates = [get("late_report_fraction", "+%d" % k) for k in range(1, 5)]
        s4 = get("still_unreported_fraction", "+4")
        assert abs(u0 - sum(lates) - s4) < 5e-4, (metric, u0, lates, s4)
        for k in range(1, 5):
            sk = get("still_unreported_fraction", "+%d" % k)
            assert abs(sk - (u0 - sum(lates[:k]))) < 5e-4, (metric, k)
        for r in rows:
            vals = [float(r[c]) for c in QCOLS]
            assert all(0.0 <= v <= 1.0 for v in vals)
            assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1))
        for c in QCOLS:
            prev = get("unreported_this_week", "0", c)
            for k in range(1, 5):
                cur = get("still_unreported_fraction", "+%d" % k, c)
                assert cur <= prev + 1e-9, (metric, c, k, cur, prev)
                prev = cur
        msgs.append("%s: CSV identities and orderings OK (u0 %.3f, s4 %.3f)" % (metric, u0, s4))
    return msgs


def selfcheck_rows(rows, metric):
    mi = QCOLS.index("median")
    msgs = []
    for (qty, h), row in rows.items():
        assert all(0.0 <= v <= 1.0 for v in row), (metric, qty, h)
        assert all(row[i] <= row[i + 1] for i in range(len(row) - 1)), (metric, qty, h)
    u0 = rows[("unreported_this_week", 0)]
    for i in range(len(QCOLS)):
        prev = u0[i]
        for k in range(1, 5):
            cur = rows[("still_unreported_fraction", k)][i]
            assert cur <= prev + 1e-12, (metric, QCOLS[i], k, cur, prev)
            prev = cur
    ident = u0[mi] - sum(rows[("late_report_fraction", k)][mi] for k in range(1, 5)) \
            - rows[("still_unreported_fraction", 4)][mi]
    msgs.append("median identity residual = %.6f" % ident)
    return msgs


# ----------------------------------------------------------------------------------
# 7.  LEVEL CHECKS, SENSITIVITY, IMPLIED COUNTS
# ----------------------------------------------------------------------------------
def mean_delays(metric):
    p = PRIORS[metric]
    n = 400_000
    r = np.random.default_rng(7)
    if metric == "cases":
        m = r.uniform(*p["m"], n); s = r.uniform(*p["s"], n)
        routine = m * np.exp(s ** 2 / 2)
    else:
        mc = r.uniform(*p["m_com"], n); sc = r.uniform(*p["s_com"], n)
        mt = r.uniform(*p["m_cte"], n); st = r.uniform(*p["s_cte"], n)
        w = r.uniform(*p["w_com"], n)
        routine = w * mc * np.exp(sc ** 2 / 2) + (1 - w) * mt * np.exp(st ** 2 / 2)
    q = r.uniform(*p["q"], n)
    bh = r.uniform(*B_H_RANGE, n)
    mixture = (1 - q) * routine + q * (A_H + bh) / 2
    return float(routine.mean()), float(mixture.mean())


def sensitivity(metric, overrides):
    """One block at a time, on a PAIRED random stream (same uniforms re-used)."""
    base_rng = np.random.default_rng(SEED + 11)
    keys = sorted(PRIORS[metric].keys()) + ["b_h"]
    n = 60_000
    U = {k: base_rng.uniform(0, 1, n) for k in keys}

    def build_pars(pri):
        out = {}
        for k in keys:
            a, b = pri[k]
            out[k] = a + (b - a) * U[k]
        return out

    def run(pri):
        pars = build_pars(pri)
        res = simulate(metric, n=n, pars=pars)
        return float(np.median(res["u0"])), float(np.median(res["still"][3]))

    full = dict(PRIORS[metric]); full["b_h"] = B_H_RANGE
    base = run(full)
    out = {"baseline": base}
    for name, (blk, rng_) in overrides.items():
        pri = dict(full); pri[blk] = rng_
        out[name] = run(pri)
    return out


def implied_counts(rows_c, rows_d):
    """
    Context only.  The published series is by REPORT date, so a week's reported total
    mixes occurrence weeks:  R_W = I_W * [ sum_k w_k / G^k + tail / G^5.5 ],
    w_0 = 1 - u0, w_k = late_k, tail = still_4.  I_W is the EVENTUALLY-REPORTED cohort
    of the week (never-reported cases/deaths are outside this task), so the weights sum
    to 1 and the identity is closed.
    """
    mi = QCOLS.index("median")
    out = {}
    for metric, rows, R in (("cases", rows_c, EW39_FULL_C), ("deaths", rows_d, EW39_FULL_D)):
        u0 = rows[("unreported_this_week", 0)][mi]
        lk = [rows[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = rows[("still_unreported_fraction", 4)][mi]
        per_g = {}
        for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
            fac = (1 - u0) + sum(lk[k - 1] / G ** k for k in range(1, 5)) + s4 / G ** 5.5
            I = R / fac
            per_g[G] = dict(cohort=I, in_week=I * (1 - u0),
                            late_1_4=I * sum(lk), missing_at_4=I * s4)
        out[metric] = per_g
    return out


# ----------------------------------------------------------------------------------
# 8.  MAIN
# ----------------------------------------------------------------------------------
def main():
    agree, bad = selfcheck_series()
    print("=" * 84)
    print("DRC series: anchor %s  cases %d  deaths %d" % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))
    print("EW37 full %d/%d   EW38 full %d/%d   EW39 Mon-Sat %d/%d"
          % (EW37_FULL_C, EW37_FULL_D, EW38_FULL_C, EW38_FULL_D, EW39_MONSAT_C, EW39_MONSAT_D))
    print("Sunday share EW31-EW38: cases %.4f  deaths %.4f" % (SUN_C, SUN_D))
    print("EW39 Sunday-completed (context only): cases %.1f  deaths %.1f" % (EW39_FULL_C, EW39_FULL_D))
    print("EW38->EW39 completed-week ratio: cases %.3f  deaths %.3f"
          % (EW39_FULL_C / EW38_FULL_C, EW39_FULL_D / EW38_FULL_D))
    print("lab-positives vs case increment, EW39:",
          "ALL SIX DAYS AGREE" if not bad else ("DISAGREE %s" % bad))
    for nm, days in (("EW38", EW38_LAB_DAYS), ("EW39", EW39_LAB_DAYS)):
        s, p, per, posr = lab_stats(days)
        si, pi, peri, posi = lab_stats(days, 0)
        sn, pn, pern, posn = lab_stats(days, 1)
        print("%s lab: %d samples over %d d = %.1f/day, positivity %.2f%% | "
              "Ituri %.1f/day %.2f%% | N.Kivu %.1f/day %.2f%% | tests per case %.2f"
              % (nm, s, len(days), per, 100 * posr, peri, 100 * posi, pern, 100 * posn, s / p))
    print("running-median batch bound: cases EW38 %.3f -> EW39 %.3f | deaths EW38 %.3f -> EW39 %.3f"
          % (BOUND38_C, BOUND_Q_CASES, BOUND38_D, BOUND_Q_DEATHS))
    print("  EW39 daily excesses  cases %s  deaths %s" % (EW39_EXC_C, EW39_EXC_D))
    for m in ("cases", "deaths"):
        r, mx = mean_delays(m)
        print("prior level check %-6s: routine mean %.2f d, full mixture mean %.2f d" % (m, r, mx))
    print("=" * 84)

    out_rows = []
    store = {}
    for metric in ("cases", "deaths"):
        res, rows = build(metric)
        rows = coherent_medians(rows)
        for msg in selfcheck_rows(rows, metric):
            print("selfcheck %-6s: %s" % (metric, msg))
        store[metric] = rows
        mi = QCOLS.index("median")
        u0 = rows[("unreported_this_week", 0)]
        print("%-6s u0 = %.3f (90%% PI %.3f-%.3f); late %s; s4 = %.3f (90%% PI %.3f-%.3f)"
              % (metric, u0[mi], u0[0], u0[-1],
                 ["%.3f" % rows[("late_report_fraction", k)][mi] for k in range(1, 5)],
                 rows[("still_unreported_fraction", 4)][mi],
                 rows[("still_unreported_fraction", 4)][0],
                 rows[("still_unreported_fraction", 4)][-1]))
        recov = [sum(rows[("late_report_fraction", j)][mi] for j in range(1, k + 1)) / u0[mi]
                 for k in (1, 2, 4)]
        print("        share of the gap recovered: +1 %.1f%%, within +2 %.1f%%, within +4 %.1f%%"
              % (100 * recov[0], 100 * recov[1], 100 * recov[2]))
        diag = simulate(metric, n=60_000, denominator="true_cohort")
        print("        [diagnostic, OLD true-cohort denominator as used up to "
              "2026-09-22: u0 %.3f, s4 %.3f]"
              % (float(np.median(diag["u0"])), float(np.median(diag["still"][3]))))

        for (qty, h) in [("unreported_this_week", 0)] + \
                        [("late_report_fraction", k) for k in range(1, 5)] + \
                        [("still_unreported_fraction", k) for k in range(1, 5)]:
            out_rows.append(dict(
                forecast_date=FORECAST_DATE.isoformat(),
                anchor_date=ANCHOR_DATE.isoformat(),
                current_week_ending=CURRENT_WEEK_ENDING.isoformat(),
                country="DRC", metric=metric, quantity=qty,
                horizon=("0" if h == 0 else "+%d" % h),
                horizon_week_ending=HORIZON_WEEK_ENDING[h].isoformat(),
                **{c: "%.3f" % v for c, v in zip(QCOLS, rows[(qty, h)])}))

    header = ["forecast_date", "anchor_date", "current_week_ending", "country",
              "metric", "quantity", "horizon", "horizon_week_ending"] + QCOLS
    path = os.path.join(REPO, "forecasts/future_underreporting/2026-09-29_full.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        for r in out_rows:
            w.writerow(r)
    print("wrote %s (%d rows)" % (path, len(out_rows)))
    for m in selfcheck_csv(path):
        print("selfcheck CSV %s" % m)

    print("-" * 84)
    print("SENSITIVITY (median u0 / s4, one block at a time, paired stream)")
    sc = sensitivity("cases", {
        "m held at 2026-09-22 U(5.0,8.6)": ("m", (5.0, 8.6)),
        "m at 2026-09-15 U(4.5,7.8)":      ("m", (4.5, 7.8)),
        "s held at U(0.72,1.14)":          ("s", (0.72, 1.14)),
        "q held at U(0.030,0.150)":        ("q", (0.030, 0.150)),
        "b_h held at U(46,46) (=42d-like)": ("b_h", (42.0, 46.0)),
        "b_h at U(56,66) (longer overdue)":  ("b_h", (56.0, 66.0)),
    })
    for k, v in sc.items():
        print("  cases  %-34s u0 %.3f  s4 %.3f" % (k, v[0], v[1]))
    sd = sensitivity("deaths", {
        "m_com held at U(8.4,13.0)":  ("m_com", (8.4, 13.0)),
        "m_cte held at U(6.2,9.0)":   ("m_cte", (6.2, 9.0)),
        "q held at U(0.06,0.19)":     ("q", (0.06, 0.19)),
        "w_com held at U(0.55,0.72)": ("w_com", (0.55, 0.72)),
        "b_h at U(56,66)":            ("b_h", (56.0, 66.0)),
    })
    for k, v in sd.items():
        print("  deaths %-34s u0 %.3f  s4 %.3f" % (k, v[0], v[1]))

    print("-" * 84)
    print("IMPLIED COUNTS (context only; report-date week completed to %.0f cases / %.0f deaths)"
          % (EW39_FULL_C, EW39_FULL_D))
    ic = implied_counts(store["cases"], store["deaths"])
    for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
        print("  coherence check G=%.2f: implied cohort CFR = %.1f%% (series crude CFR "
              "%.1f%%)" % (G, 100 * ic["deaths"][G]["cohort"] / ic["cases"][G]["cohort"],
                           100 * ANCHOR_DEATHS / ANCHOR_CASES))
    for metric, per_g in ic.items():
        for G, v in sorted(per_g.items()):
            print("  %-6s G=%.2f  eventually-reported cohort %5.0f | in EW39's own report %4.0f | "
                  "late +1..+4 %5.0f | still missing at +4 %5.0f"
                  % (metric, G, v["cohort"], v["in_week"], v["late_1_4"], v["missing_at_4"]))

    print("-" * 84)
    print("ALERT CASCADE (INSP national, context_summary entry 209)")
    for nm, days in (("EW38", [d for d in ALERTS if d <= dt.date(2026, 9, 19)]),
                     ("EW39", [d for d in ALERTS if d >= dt.date(2026, 9, 21)])):
        a = sum(ALERTS[d][0] for d in days)
        ver = [(ALERTS[d][1], ALERTS[d][0]) for d in days if ALERTS[d][1] is not None]
        val = sum(ALERTS[d][2] for d in days)
        ref = [(ALERTS[d][4], ALERTS[d][2]) for d in days if ALERTS[d][4] is not None]
        print("  %s: %d days, alerts %.0f/day, validated %.0f/day, verification %.1f%%, referral %.1f%%"
              % (nm, len(days), a / len(days), val / len(days),
                 100 * sum(x for x, _ in ver) / sum(y for _, y in ver),
                 100 * sum(x for x, _ in ref) / sum(y for _, y in ref)))
    d38 = [d for d in ALERTS if d <= dt.date(2026, 9, 19) and d != dt.date(2026, 9, 17)]
    print("  EW38 de-spiked (17 Sep dropped): alerts %.0f/day, validated %.0f/day"
          % (sum(ALERTS[d][0] for d in d38) / len(d38), sum(ALERTS[d][2] for d in d38) / len(d38)))


if __name__ == "__main__":
    main()
