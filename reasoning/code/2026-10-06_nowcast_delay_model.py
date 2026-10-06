#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak in the Democratic Republic of the Congo.

forecast_date        2026-10-06  (Tuesday; pipeline runtime contract)
information cutoff   2026-10-06 00:00 UTC
anchor_date          2026-10-02  (latest DRC series date on/before the cutoff that
                                  reports cumulative confirmed cases or deaths)
anchor               8 442 confirmed cases / 4 080 confirmed deaths
current_week_ending  2026-10-04  (latest Sunday on/before forecast_date; epi week 40,
                                  Mon 28 Sep - Sun 4 Oct 2026)
cohort               cases with symptom onset (deaths with date of death) in
                     2026-09-28 .. 2026-10-04 that will EVENTUALLY be reported as
                     confirmed.  Never-reported cases/deaths are NOT the target here
                     (separate underreporting task) and are EXCLUDED from the
                     denominator; `p_perm_diag` below reproduces the pre-2026-09-29
                     ("true cohort") parameterisation as a reconciliation diagnostic
                     only.

WHAT THIS SCRIPT PRODUCES
    forecasts/future_underreporting/2026-10-06_full.csv      (18 rows, DRC only)

METHOD (occurrence-date nowcasting, parametric delay PMF)
    DRC publishes a *report-date cumulative* series and no public reporting
    triangle, so the delay distribution cannot be estimated from a triangle.  It is
    SPECIFIED parametrically from (a) in-repo pipeline evidence for epi week 40 and
    (b) published EVD / nowcasting delay benchmarks, then propagated by Monte Carlo
    over parameter uncertainty.  Every conditional probability is evaluated
    ANALYTICALLY given a parameter draw (no inner sampling), so the only Monte Carlo
    noise is over parameters.

    For one cohort member with occurrence day j (0 = Mon 28 Sep ... 6 = Sun 4 Oct,
    uniform within the week):

        with prob q         -> lumpy database-harmonisation / batch channel,
                               D ~ Uniform(a_h, b_h) days
        with prob (1-q)     -> routine pipeline,
                               cases  : D ~ Lognormal(median m, sigma s)
                               deaths : two-component mixture
                                        w_com  * Lognormal(m_com, s_com)
                                      + (1-w_com)*Lognormal(m_cte, s_cte)

    Present in the week-40 report iff j + D <= 6 (the report covering through
    Sun 4 Oct); present by the end of horizon week +k iff j + D <= 6 + 7k.  Hence,
    per draw,

        u0  = 1 - P(j+D <= 6)
        l_k = P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
        s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)   (s_4 = arrives after +4)

    The coherence identities therefore hold EXACTLY inside every draw, and because
    s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise, they also hold at every quantile level.

ALL CURRENT-OUTBREAK FIGURES BELOW TRACE TO IN-REPO FILES:
    data/processed/DRC_numerical_data_daily.csv                 (counts)
    data/processed/DRC_numerical_data_daily_metadata.json       (provenance, mirror state)
    data/processed/outdated_INSP_reports.csv                    (in-place supersessions)
    data/npi-summaries/npi_summary.json         entry 5         (daily samples / positives)
    data/context-summaries/context_summary.json entries 7,17,18,30,63,70,74,85,89,94,
                                                101,126,134,141,150,157,161,172,186,194,
                                                209,215,225,237,242,265
    data/spread-summaries/spread_summary.json   entries 0,1     (daily INSP SitRep narrative)
No current-outbreak figure is taken from the web.  Web sources are methodological /
benchmark only and are listed in the reasoning file.
"""

import csv
import datetime as dt
import os
import numpy as np
from scipy.stats import norm

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED = 20261006
N_REP = 200_000                      # parameter replicates (probabilities are analytic)
rng = np.random.default_rng(SEED)

FORECAST_DATE       = dt.date(2026, 10, 6)
ANCHOR_DATE         = dt.date(2026, 10, 2)
CURRENT_WEEK_ENDING = dt.date(2026, 10, 4)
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

# OBSERVED BACKFILL IN THE REFERENCE SERIES ITSELF.
# At the 2026-09-29 run the file carried a BLANK confirmed-deaths cell for 2026-09-16
# and that run repaired it IN MEMORY to 3,605 from INSP situation report N deg 125
# (reporting day 16 Sep 2026: 7,475 cumulative confirmed cases and 3,605 confirmed
# deaths, spread_summary.json entry 0).  The cell is now PRESENT in the file and
# carries exactly 3,605: the upstream mirror backfilled it during the intervening
# week, at the value the previous run inferred.  This block therefore no longer
# repairs anything - it ASSERTS the arrived value, and records the arrival as the one
# directly observed backfill event the reference series can supply.
_BACKFILLED = {dt.date(2026, 9, 16): (7475, 3605)}
BACKFILL_OBSERVED = []
for _d, (_c, _k) in _BACKFILLED.items():
    _c0, _k0 = SERIES[_d]
    assert _c0 == _c, (_d, _c0, _c)
    assert _k0 == _k, ("2026-09-16 deaths expected %s, found %s" % (_k, _k0))
    BACKFILL_OBSERVED.append((_d, _k))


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


# --- week completion -------------------------------------------------------------
# The anchor is FRIDAY 2 Oct, so EW40 is observed on 5 of its 7 days (Mon-Fri).  Last
# run the anchor was a Saturday and the week was completed with the mean SUNDAY share;
# this run needs the mean SATURDAY+SUNDAY share.  Computed over the nine completed
# post-dump weeks EW31..EW39, NOT typed in.
COMPLETED_WEEKS = [dt.date(2026, 8, 2) + dt.timedelta(days=7 * i) for i in range(9)]


def weekend_shares():
    sc, sd = [], []
    for s in COMPLETED_WEEKS:
        wc, wd = week_increment(s)
        c1, k1 = cum(s)
        c0, k0 = cum(s - dt.timedelta(days=2))     # through Friday
        sc.append((c1 - c0) / wc)
        sd.append((k1 - k0) / wd)
    return float(np.mean(sc)), float(np.mean(sd)), sc, sd


WKND_C, WKND_D, WKND_C_LIST, WKND_D_LIST = weekend_shares()


def backtest_completion():
    """
    Leave-one-out check of the Sat+Sun completion rule: for each completed week from
    EW33 on, predict the week total from its Mon-Fri partial using the mean Sat+Sun
    share of all PRECEDING completed weeks, and report the percentage error.
    """
    rows = []
    for i, s in enumerate(COMPLETED_WEEKS):
        if i < 2:
            continue
        prior_c = float(np.mean(WKND_C_LIST[:i]))
        prior_d = float(np.mean(WKND_D_LIST[:i]))
        wc, wd = week_increment(s)
        c1, k1 = cum(s - dt.timedelta(days=2))
        c0, k0 = cum(s - dt.timedelta(days=7))
        pc = (c1 - c0) / (1.0 - prior_c)
        pd = (k1 - k0) / (1.0 - prior_d)
        rows.append((s, pc, wc, 100 * (pc - wc) / wc, pd, wd, 100 * (pd - wd) / wd))
    return rows


# EW40 observed Mon-Fri (anchor is Fri 2 Oct: 5 of 7 days observed)
EW40_MONFRI_C = cum(dt.date(2026, 10, 2))[0] - cum(dt.date(2026, 9, 27))[0]
EW40_MONFRI_D = cum(dt.date(2026, 10, 2))[1] - cum(dt.date(2026, 9, 27))[1]
EW39_MONFRI_C = cum(dt.date(2026, 9, 25))[0] - cum(dt.date(2026, 9, 20))[0]
EW39_MONFRI_D = cum(dt.date(2026, 9, 25))[1] - cum(dt.date(2026, 9, 20))[1]
EW38_MONFRI_C = cum(dt.date(2026, 9, 18))[0] - cum(dt.date(2026, 9, 13))[0]
EW38_MONFRI_D = cum(dt.date(2026, 9, 18))[1] - cum(dt.date(2026, 9, 13))[1]
EW39_FULL_C, EW39_FULL_D = week_increment(dt.date(2026, 9, 27))
EW38_FULL_C, EW38_FULL_D = week_increment(dt.date(2026, 9, 20))
EW37_FULL_C, EW37_FULL_D = week_increment(dt.date(2026, 9, 13))

# Sat+Sun-completed EW40 (context / implied counts only; the published fractions do
# NOT depend on it -- horizon 0 is the report covering through Sun 4 Oct either way)
EW40_FULL_C = EW40_MONFRI_C / (1.0 - WKND_C)
EW40_FULL_D = EW40_MONFRI_D / (1.0 - WKND_D)

# What the PREVIOUS run predicted for EW39 with the Sunday rule, against the realised
# week (the only direct out-of-sample check the report-date series can supply).
PREV_RUN_EW39_PRED_C, PREV_RUN_EW39_PRED_D = 380.5, 199.5


# --- daily report-date increments, for the Nowcast-It running-median bound ---------
def daily_increments(start, end):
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
    return [max(0.0, series_with_lead[i] - float(np.median(series_with_lead[i - 3:i])))
            for i in range(3, 3 + n_target)]


_, _lead_c40, _lead_d40 = daily_increments(dt.date(2026, 9, 25), dt.date(2026, 10, 2))
EW40_EXC_C = running_median_excess(_lead_c40, 5)
EW40_EXC_D = running_median_excess(_lead_d40, 5)
BOUND_Q_CASES  = sum(EW40_EXC_C) / EW40_MONFRI_C
BOUND_Q_DEATHS = sum(EW40_EXC_D) / EW40_MONFRI_D

_, _lead_c39, _lead_d39 = daily_increments(dt.date(2026, 9, 18), dt.date(2026, 9, 26))
BOUND39_C = sum(running_median_excess(_lead_c39, 6)) / (
    cum(dt.date(2026, 9, 26))[0] - cum(dt.date(2026, 9, 20))[0])
BOUND39_D = sum(running_median_excess(_lead_d39, 6)) / (
    cum(dt.date(2026, 9, 26))[1] - cum(dt.date(2026, 9, 20))[1])

# ----------------------------------------------------------------------------------
# 2.  PIPELINE EVIDENCE FOR EW39 vs EW40, transcribed from the in-repo qualitative
#     summaries so the arithmetic that sets the priors is reproducible and checkable.
#     Source: data/npi-summaries/npi_summary.json entry 5 (national (DRC), collection
#     and laboratory testing of samples), daily INSP figures, and
#     data/context-summaries/context_summary.json entry 265 (daily national positivity).
#     Province tuple order: (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
# ----------------------------------------------------------------------------------
LAB = {
    # EW39 Mon-Fri (21-25 Sep) -- like-for-like 5-day comparator for the EW40 partial
    dt.date(2026, 9, 21): dict(samples=(172, 180, 27, 4, 1, 0),  pos=(19, 13, 5, 3, 0, 0), nat=384),
    dt.date(2026, 9, 22): dict(samples=(190, 130, 2, 4, 2, 0),   pos=(35, 11, 0, 0, 0, 1), nat=328),
    dt.date(2026, 9, 23): dict(samples=(257, 162, 26, 4, 4, 0),  pos=(31, 31, 6, 1, 1, 0), nat=453),
    dt.date(2026, 9, 24): dict(samples=(202, 218, 12, 8, 5, 1),  pos=(35, 17, 3, 0, 1, 0), nat=446),
    dt.date(2026, 9, 25): dict(samples=(315, 135, 10, 13, 1, 0), pos=(31, 9, 3, 0, 0, 0),  nat=474),
    # EW40 Mon-Fri (28 Sep - 2 Oct)
    dt.date(2026, 9, 28): dict(samples=(200, 140, 20, 10, 10, 0), pos=(36, 12, 5, 2, 0, 0), nat=380),
    dt.date(2026, 9, 29): dict(samples=(175, 124, 21, 6, 2, 0),   pos=(32, 17, 4, 0, 0, 0), nat=328),
    dt.date(2026, 9, 30): dict(samples=(209, 230, 18, 10, 7, 0),  pos=(43, 31, 2, 0, 0, 0), nat=474),
    # 1 Oct: 18 further Bas-Uele samples were SENT to the Isiro laboratory with results
    # still awaited, so they are not part of the day's analysed total (context 161).
    dt.date(2026, 10, 1): dict(samples=(291, 142, 8, 11, 0, 0),   pos=(49, 23, 3, 1, 0, 0), nat=452),
    dt.date(2026, 10, 2): dict(samples=(171, 116, 20, 9, 7, 0),   pos=(28, 33, 3, 2, 0, 0), nat=323),
}
EW39_LAB_DAYS = [d for d in LAB if d <= dt.date(2026, 9, 25)]
EW40_LAB_DAYS = [d for d in LAB if d >= dt.date(2026, 9, 28)]


def lab_stats(days, prov=None):
    s = p = 0
    for d in days:
        if prov is None:
            s += sum(LAB[d]["samples"]); p += sum(LAB[d]["pos"])
        else:
            s += LAB[d]["samples"][prov]; p += LAB[d]["pos"][prov]
    return s, p, s / len(days), (p / s if s else float("nan")), (s / p if p else float("nan"))


# INSP national alert cascade (context_summary.json entry 209).  EW39 publishes no
# national alert line on 23 Sep and no verification/investigation/referral line on
# 21 and 24 Sep; EW40 publishes the national line only for 30 Sep, 1 and 2 Oct.
ALERTS = {   # day: (alerts, verified, validated, investigated, referred)
    dt.date(2026, 9, 21): (1898, None, 359, None, None),
    dt.date(2026, 9, 22): (2806, 2687, 449, 427, 195),
    dt.date(2026, 9, 24): (1877, None, 300, None, None),
    dt.date(2026, 9, 25): (1924, 1892, 321, 315, 170),
    dt.date(2026, 9, 26): (2340, 2084, 355, 338, 172),
    dt.date(2026, 9, 30): (2688, 1556, 425, 407, 213),
    dt.date(2026, 10, 1): (2402, 2393, 514, 514, 255),
    dt.date(2026, 10, 2): (2493, 2492, 405, 405, 207),
}


def cascade(days):
    a = sum(ALERTS[d][0] for d in days)
    vd = [d for d in days if ALERTS[d][1] is not None]
    v = sum(ALERTS[d][1] for d in vd) / sum(ALERTS[d][0] for d in vd)
    val = sum(ALERTS[d][2] for d in days) / len(days)
    inv = sum(ALERTS[d][3] for d in vd) / sum(ALERTS[d][2] for d in vd)
    ref = sum(ALERTS[d][4] for d in vd) / sum(ALERTS[d][2] for d in vd)
    return a / len(days), v, val, inv, ref


# Confirmed deaths split by ascertainment channel (spread_summary.json entry 0,
# context_summary.json entries 94 and 141): (community post-mortem swab, intra-CTE).
DEATH_SPLIT = {
    dt.date(2026, 9, 21): (14, 13), dt.date(2026, 9, 22): (13, 7),
    dt.date(2026, 9, 23): (11, 9),  dt.date(2026, 9, 24): (23, 11),
    dt.date(2026, 9, 25): (10, 9),  dt.date(2026, 9, 26): (34, 15),
    dt.date(2026, 9, 27): (18, 5),
    dt.date(2026, 9, 28): (17, 13), dt.date(2026, 9, 29): (22, 6),
    dt.date(2026, 9, 30): (28, 8),  dt.date(2026, 10, 1): (19, 5),
    dt.date(2026, 10, 2): (22, 16),
}

# Ituri safe-burial alerts and bodies swabbed (context_summary.json entries 63, 237).
# 29 Sep publishes the burials acted on and the number of bodies NOT swabbed but no
# swab count, so that day is excluded from the like-for-like coverage ratio.
ITURI_BURIAL = {   # day: (alerts, bodies swabbed or None)
    dt.date(2026, 9, 21): (94, 68), dt.date(2026, 9, 22): (104, 71),
    dt.date(2026, 9, 23): (91, 66), dt.date(2026, 9, 24): (72, 52),
    dt.date(2026, 9, 28): (82, 58), dt.date(2026, 9, 29): (82, None),
    dt.date(2026, 9, 30): (76, 55), dt.date(2026, 10, 1): (92, 63),
    dt.date(2026, 10, 2): (69, 38),
}


def burial_cov(days):
    dd = [d for d in days if ITURI_BURIAL[d][1] is not None]
    return (sum(ITURI_BURIAL[d][1] for d in dd), sum(ITURI_BURIAL[d][0] for d in dd),
            sum(ITURI_BURIAL[d][1] for d in dd) / sum(ITURI_BURIAL[d][0] for d in dd))


# Ituri confirmed treatment-centre deaths carried as 'to be allocated' by health zone
# (context_summary.json entry 17; spread_summary.json entry 1).  Republished for the
# first time since 8 September in SitRep N deg 141 (reporting day 2 Oct).
UNALLOCATED_DEATHS = {dt.date(2026, 9, 5): 366, dt.date(2026, 9, 7): 387,
                      dt.date(2026, 9, 8): 408, dt.date(2026, 10, 2): 493}

# Last documented FULL provincial harmonisation of the series (22 Jul 2026).
LAST_FULL_HARMONISATION = dt.date(2026, 7, 22)
DAYS_SINCE_HARMONISATION = (ANCHOR_DATE - LAST_FULL_HARMONISATION).days


def superseded_reports():
    """In-place supersessions of INSP situation reports (data/processed/outdated_INSP_reports.csv)."""
    path = os.path.join(REPO, "data/processed/outdated_INSP_reports.csv")
    with open(path) as fh:
        return [r for r in csv.DictReader(fh)]


# ----------------------------------------------------------------------------------
# 3.  PRIORS -- every judgement call is a named parameter with a documented basis
# ----------------------------------------------------------------------------------
# a_h: shortest observed lag from a provincial reconciliation to its appearance
# nationally (6 days), unchanged.
# b_h: WIDENED U(46, 66) -> U(48, 72).  The upper end is the elapsed interval since
# the last full provincial harmonisation (22 Jul 2026 -> 2 Oct 2026 = 72 days) against
# an observed cadence of 17-19 days; the lower end stays above van de Kassteele et
# al.'s D ~ 42 d (~99% complete in six weeks in a STRONG European system).  Under the
# eventually-reported denominator the >+4-week residual is driven entirely by this
# tail, so b_h is drawn rather than fixed.
A_H = 6.0
B_H_RANGE = (48.0, 72.0)

PRIORS = {
    "cases": dict(
        # m: median routine delay, occurrence -> appearance in the national report.
        # 2026-09-29 run: U(4.6, 7.8) after an ~9% SHORTENING on EW39's laboratory
        # expansion at falling positivity.  EW40 reverses the laboratory signal:
        # national throughput 417.0 -> 391.4 samples/day (-6.1%), pooled positivity
        # 12.28% -> 16.66% (+4.38 pp), Ituri 13.29% -> 17.97%, North Kivu 9.82% ->
        # 15.43%, and tests per confirmed case 8.14 -> 6.00 (-26.3%).  Alert
        # verification collapsed to 57.9% on 30 Sep (the lowest of the series, >1 100
        # alerts left unverified).  Ituri ring opening ran at 42-62% all week with a
        # strike of the Bunia teams on 2 Oct and transport shortfalls named for Kilo,
        # Nia-Nia, Mandima, Damas and Fataki; Haut-Uele's whole provincial alert table
        # was zero on 29 Sep; 18 Bas-Uele samples were still awaiting results at Isiro
        # on 1 Oct; and the series' own lag to the cutoff widened from 3 to 4 days.
        # DECISIVELY, the dynamical-bias correction now points the SAME way: Charniga
        # et al. (2024) - "during the increasing phase of an epidemic, patients with
        # short delays are overrepresented ... leading to underestimation of delay
        # intervals" - and EW40's report-date flow ROSE.  m is therefore lengthened
        # ~5.6% on the midpoint (6.20 -> 6.55 d) but NOT back to the EW38-era 6.80 d,
        # because the non-laboratory limbs improved: verification reached 99.6% and
        # 99.9% on 1-2 Oct (the two best days of the series), investigation 95.8/100/
        # 100%, referral of validated suspects 47.7% -> ~50.2%, validated suspects
        # +25.5% in step with confirmations, and the GitHub mirror caught up (no INSP
        # gap fallback was needed for ANY September date, against 11 of the last 16
        # days at the previous run).
        m=(4.9, 8.2),
        # s: lognormal sigma.  WIDENED 0.74-1.16 -> 0.76-1.20.  Within-week lumpiness
        # is flat (running-median bound 0.162 -> 0.153), but BETWEEN-week sloshing is
        # now visible: EW39's Sat+Sun share was 0.332, the highest of the nine
        # completed weeks, and EW40 Mon-Fri rebounded +27.3% on EW39 Mon-Fri while
        # sitting 8.4% BELOW EW38 Mon-Fri - a week-to-week redistribution rather than
        # a level change.  The 30 Sep verification collapse and its one-day clearance
        # add a short lumpy tail, and the provinces diverged again (North Kivu
        # overtook Ituri in daily confirmations on 2 Oct; Haut-Uele went dark on
        # 29 Sep).
        s=(0.76, 1.20),
        # q: share arriving through the lumpy harmonisation / batch channel.
        # Essentially HELD, 0.040-0.165 -> 0.045-0.160.  Upper end trimmed because the
        # running-median bound eased to 0.153 and its two excess days (30 Sep +23,
        # 1 Oct +21) sit on the week's two HIGHEST testing days (474 and 452 samples),
        # so they are throughput-explained rather than obviously retrospective.  Lower
        # end raised because INSP superseded its 1 October report in place on 5 Oct
        # (data/processed/outdated_INSP_reports.csv) - the second in-place
        # supersession in ten days - and because the harmonisation channel is now
        # 72 days overdue.
        q=(0.045, 0.160),
        # p_perm_diag: never reported at all.  EXCLUDED from the published fractions;
        # retained only to reproduce the pre-2026-09-29 parameterisation.  Nudged up
        # 0.13-0.36 -> 0.14-0.37 on rising positivity, falling tests per case and
        # North Kivu's community-alert notification running at 39-43% of expectation
        # on three of five days.
        p_perm_diag=(0.14, 0.37),
    ),
    "deaths": dict(
        # Two-component ascertainment: community deaths (post-mortem swab -> burial
        # team -> laboratory -> consolidation) and intra-treatment-centre deaths
        # (reported from inside the system).
        # m_com lengthened 7.9-12.4 -> 8.1-12.7 (+2.4% on the midpoint).  Ituri's swab
        # coverage of its own burial-alert denominator fell 71.2% (257/361, 21-24 Sep)
        # to 67.1% (214/319, four published EW40 days), collapsing to 55.1% on 2 Oct,
        # when the day's 69 alerts INCLUDED EIGHT CARRIED OVER from previous days -
        # the first explicit carry-over recorded in this series.  Unswabbed bodies ran
        # at 19 (28 Sep), 15 (29 Sep), 27 (1 Oct) and 10 (2 Oct), attributed to want of
        # inputs and of teams at Mandima or to family refusals, with the burial teams
        # of five health zones short of transport and the Bunia teams on strike on
        # 2 Oct.  Lengthened only slightly because North Kivu swabbed 43/45 (95.6%) and
        # 51/51 (100%), raised its community-alert notification to 71.7% on 2 Oct, and
        # is where the epidemic's weight is moving (33 of the day's 66 confirmations on
        # 2 Oct, the first day North Kivu exceeded Ituri).
        m_com=(8.1, 12.7), s_com=(0.94, 1.32),
        # m_cte lengthened 6.0-8.6 -> 6.2-8.8.  No treatment capacity actually opened
        # in EW40 (the Mabalako centre at Mangina was only VALIDATED for construction
        # on 2 Oct); North Kivu still held 28.9%, 29.2% and 28.3% of its inpatients
        # outside standards-compliant structures, no better than EW39's 18.9-32.2%; the
        # national isolation census rose again (759 -> 851 -> 842 -> 869 -> 846);
        # Bas-Uele still has neither a standards-compliant treatment centre nor an
        # ambulance, holding 16 suspects across four non-compliant transit centres, and
        # Pawa and Wamba (Haut-Uele) still have no compliant centre.
        m_cte=(6.2, 8.8), s_cte=(0.56, 0.90),
        # w_com RAISED 0.56-0.72 -> 0.60-0.76.  Community share of confirmed deaths:
        # 0.760 (EW36), 0.683 (EW37), 0.603 (EW38), 0.621 (EW39 Mon-Sat), and
        # 108/156 = 0.692 on EW40 Mon-Fri against 71/120 = 0.592 on EW39 Mon-Fri -
        # community deaths +52.1% like-for-like against intra-CTE -2.0%.  This
        # compositional shift towards the slower channel is the largest single
        # death-side change of the week.
        w_com=(0.60, 0.76),
        # q_deaths LOWERED 0.075-0.225 -> 0.065-0.200.  The running-median bound on
        # within-week batch content fell 0.254 -> 0.160: the 26 September Mandima
        # consolidation that drove last week's raise has passed and was not repeated.
        # It stays well ABOVE q_cases because the Ituri 'to be allocated'
        # treatment-centre death block was republished in SitRep N deg 141 (reporting
        # day 2 Oct) for the first time since 8 September and has GROWN 408 -> 493
        # (+20.8% in 24 days), so the attribution backlog is live and larger rather
        # than resolved, and because the one observed full harmonisation (22 Jul) moved
        # deaths +22.8% against cases +14.5%.
        q=(0.065, 0.200),
        # p_perm_diag nudged up 0.11-0.31 -> 0.12-0.32 (diagnostic only): Ituri's
        # unswabbed bodies, Bas-Uele carrying out NO safe and dignified burial at all
        # on 30 Sep and 1 Oct despite five and three bodies swabbed, and hardened
        # swab resistance at Bomea (Buta); offset by North Kivu's 95.6-100% swab
        # coverage and Haut-Uele's 83-86%.
        p_perm_diag=(0.12, 0.32),
    ),
}

# Week-on-week growth of the eventually-reported occurrence cohort, for the
# implied-count context only.  Re-centred UP from the 2026-09-29 run's [0.72, 0.98]
# central 0.84.  Upper reference: the realised EW39 -> EW40 Sat+Sun-completed ratios
# of 1.170 (cases) and 1.162 (deaths), which however unwind the EW39 trough rather
# than measuring occurrence growth.  Lower reference: the two-week EW38 -> EW40 ratio,
# only 0.943 on cases and 1.005 on deaths.  WHO external situation report 19 (data to
# 20 Sep) decomposes the national trajectory into a declining epicentre (Ituri -25.8%)
# and an expanding second focus (North Kivu +72.7%) over consecutive 21-day periods.
# The implied-cohort-CFR coherence check below mildly favours the lower half.
G_RANGE = (0.88, 1.30)
G_CENTRAL = 1.05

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
    """P(j + D <= T) with j ~ Uniform{0..6}; returns an array of length N_REP."""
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


def draw_params(metric, n, generator=None):
    U = (generator or rng).uniform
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


def routine_mean(pars, metric):
    if metric == "cases":
        return pars["m"] * np.exp(pars["s"] ** 2 / 2.0)
    return (pars["w_com"] * pars["m_com"] * np.exp(pars["s_com"] ** 2 / 2.0)
            + (1.0 - pars["w_com"]) * pars["m_cte"] * np.exp(pars["s_cte"] ** 2 / 2.0))


def simulate(metric, n=N_REP, pars=None, denominator="eventually_reported"):
    """
    denominator='eventually_reported' (published, per the task spec): fractions are
    conditional on the cohort member eventually being reported.
    denominator='true_cohort' (diagnostic only): the pre-2026-09-29 parameterisation,
    in which never-reported cases sit inside the residual.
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
    rm = routine_mean(pars, metric)
    return dict(u0=u0, late=late, still=still, pars=pars,
                routine_mean=float(np.mean(rm)),
                mixture_mean=float(np.mean((1.0 - pars["q"]) * rm
                                           + pars["q"] * (A_H + pars["b_h"]) / 2.0)))


# ----------------------------------------------------------------------------------
# 5.  QUANTILES AND COHERENCE
# ----------------------------------------------------------------------------------
LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
QCOLS = (["lo%d" % x for x in LEVELS] + ["median"]
         + ["hi%d" % x for x in reversed(LEVELS)])


def quantile_row(sample):
    ps = ([(50 - x / 2) / 100 for x in LEVELS] + [0.5]
          + [(50 + x / 2) / 100 for x in reversed(LEVELS)])
    return list(np.quantile(sample, ps))


def enforce_ascending(row):
    r = list(row)
    for i in range(1, len(r)):
        r[i] = max(r[i], r[i - 1])
    return r


def build(metric):
    res = simulate(metric)
    rows = {("unreported_this_week", 0): enforce_ascending(quantile_row(res["u0"]))}
    for k in range(1, 5):
        rows[("late_report_fraction", k)] = enforce_ascending(quantile_row(res["late"][k - 1]))
        rows[("still_unreported_fraction", k)] = enforce_ascending(quantile_row(res["still"][k - 1]))
    return res, rows


MEDIAN_OFFSETS = []


def coherent_medians(rows):
    """
    Medians of differences are not differences of medians.  Re-derive the published
    still_unreported medians from the 3-dp-rounded u0 and late medians so the identity
    holds EXACTLY at published precision, shifting the WHOLE row by the (few-
    thousandths) offset so the Monte Carlo interval widths are preserved.
    """
    mi = QCOLS.index("median")
    u0 = round(rows[("unreported_this_week", 0)][mi], 3)
    lates = [round(rows[("late_report_fraction", k)][mi], 3) for k in range(1, 5)]
    run = 0.0
    for k in range(1, 5):
        run += lates[k - 1]
        tgt = round(u0 - run, 3)
        row = rows[("still_unreported_fraction", k)]
        off = tgt - row[mi]
        MEDIAN_OFFSETS.append((k, round(off, 4)))
        row = [min(1.0, max(0.0, v + off)) for v in row]
        row[mi] = tgt
        rows[("still_unreported_fraction", k)] = enforce_ascending(row)
    # still_unreported must stay non-increasing in k and <= u0 at EVERY quantile level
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
    assert (ANCHOR_CASES, ANCHOR_DEATHS) == (8442, 4080), (ANCHOR_CASES, ANCHOR_DEATHS)
    assert (EW40_MONFRI_C, EW40_MONFRI_D) == (326, 156)
    assert (EW39_FULL_C, EW39_FULL_D) == (383, 192)
    assert (EW38_FULL_C, EW38_FULL_D) == (475, 222)
    assert (EW37_FULL_C, EW37_FULL_D) == (572, 284)
    # every EW39/EW40 day's case increment must equal that day's national lab positives
    rows = []
    for d in sorted(LAB):
        c1, _ = cum(d); c0, _ = cum(d - dt.timedelta(days=1))
        rows.append((d, c1 - c0, sum(LAB[d]["pos"])))
    bad_pos = [r for r in rows if r[1] != r[2]]
    # transcribed province sample rows must reproduce INSP's published national total
    bad_nat = [(d, sum(LAB[d]["samples"]), LAB[d]["nat"])
               for d in LAB if sum(LAB[d]["samples"]) != LAB[d]["nat"]]
    # death splits must reproduce the series' daily death increments
    bad_dth = []
    for d, (com, cte) in sorted(DEATH_SPLIT.items()):
        _, k1 = cum(d); _, k0 = cum(d - dt.timedelta(days=1))
        if com + cte != k1 - k0:
            bad_dth.append((d, com + cte, k1 - k0))
    return rows, bad_pos, bad_nat, bad_dth


def selfcheck_csv(path):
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
        for r in rows:
            assert r["country"] == "DRC"
            assert r["forecast_date"] == "2026-10-06"
            assert r["anchor_date"] == "2026-10-02"
            assert r["current_week_ending"] == "2026-10-04"
        msgs.append("%s: CSV identities and orderings OK (u0 %.3f, s4 %.3f)" % (metric, u0, s4))
    return msgs


# ----------------------------------------------------------------------------------
# 7.  SENSITIVITY (one block at a time, paired random stream)
# ----------------------------------------------------------------------------------
def sensitivity(metric, variations, n=60_000):
    base_seed = SEED + 7
    out = []

    def one(overrides, label):
        g = np.random.default_rng(base_seed)
        saved = {k: PRIORS[metric][k] for k in overrides if k in PRIORS[metric]}
        saved_b = B_H_RANGE
        globals_b = None
        for k, v in overrides.items():
            if k == "b_h":
                globals_b = v
            else:
                PRIORS[metric][k] = v
        if globals_b is not None:
            globals()["B_H_RANGE"] = globals_b
        pars = draw_params(metric, n, generator=g)
        res = simulate(metric, n=n, pars=pars)
        for k, v in saved.items():
            PRIORS[metric][k] = v
        globals()["B_H_RANGE"] = saved_b
        out.append((label, float(np.median(res["u0"])), float(np.median(res["still"][3]))))

    one({}, "baseline")
    for label, ov in variations:
        one(ov, label)
    return out


# ----------------------------------------------------------------------------------
# 8.  MAIN
# ----------------------------------------------------------------------------------
def main():
    agree, bad_pos, bad_nat, bad_dth = selfcheck_series()

    print("=" * 94)
    print("REPORTING-DELAY / BACKFILL NOWCAST -- DRC, epi week 40 (Mon 28 Sep - Sun 4 Oct 2026)")
    print("=" * 94)
    print("forecast_date %s | cutoff 2026-10-06T00:00Z | anchor_date %s | current_week_ending %s"
          % (FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING))
    print("anchor: %d confirmed cases / %d confirmed deaths" % (ANCHOR_CASES, ANCHOR_DEATHS))
    print("horizon_week_ending +1..+4: %s" % ", ".join(str(d) for d in HORIZON_WEEK_ENDING[1:]))

    print("\n--- 1. SERIES AND TRUNCATION -------------------------------------------------")
    print("EW37 %d c / %d d | EW38 %d / %d | EW39 %d / %d  (completed weeks)"
          % (EW37_FULL_C, EW37_FULL_D, EW38_FULL_C, EW38_FULL_D, EW39_FULL_C, EW39_FULL_D))
    print("EW40 observed Mon-Fri (5 of 7 days): %d cases / %d deaths" % (EW40_MONFRI_C, EW40_MONFRI_D))
    print("Like-for-like Mon-Fri: cases %d -> %d (%+.1f%%) vs EW39, %d -> %d (%+.1f%%) vs EW38"
          % (EW39_MONFRI_C, EW40_MONFRI_C, 100 * (EW40_MONFRI_C / EW39_MONFRI_C - 1),
             EW38_MONFRI_C, EW40_MONFRI_C, 100 * (EW40_MONFRI_C / EW38_MONFRI_C - 1)))
    print("                      deaths %d -> %d (%+.1f%%) vs EW39, %d -> %d (%+.1f%%) vs EW38"
          % (EW39_MONFRI_D, EW40_MONFRI_D, 100 * (EW40_MONFRI_D / EW39_MONFRI_D - 1),
             EW38_MONFRI_D, EW40_MONFRI_D, 100 * (EW40_MONFRI_D / EW38_MONFRI_D - 1)))
    print("Mean Sat+Sun share, EW31-EW39: cases %.4f, deaths %.4f" % (WKND_C, WKND_D))
    print("  per week (cases): %s" % ", ".join("%.3f" % v for v in WKND_C_LIST))
    print("  per week (deaths): %s" % ", ".join("%.3f" % v for v in WKND_D_LIST))
    print("EW40 Sat+Sun-completed estimate: %.1f cases / %.1f deaths" % (EW40_FULL_C, EW40_FULL_D))
    print("  -> EW39 completed ratio %.3f (cases), %.3f (deaths); EW38 two-week ratio %.3f / %.3f"
          % (EW40_FULL_C / EW39_FULL_C, EW40_FULL_D / EW39_FULL_D,
             EW40_FULL_C / EW38_FULL_C, EW40_FULL_D / EW38_FULL_D))
    print("Completion-rule backtest (predict week total from Mon-Fri, Sat+Sun share of prior weeks):")
    for s, pc, wc, ec, pd, wd, ed in backtest_completion():
        print("   week ending %s: cases %.1f vs %d (%+.1f%%) | deaths %.1f vs %d (%+.1f%%)"
              % (s, pc, wc, ec, pd, wd, ed))
    print("PREVIOUS RUN's Sunday-rule prediction for EW39: %.1f cases vs %d realised (%+.1f%%); "
          "%.1f deaths vs %d (%+.1f%%)"
          % (PREV_RUN_EW39_PRED_C, EW39_FULL_C,
             100 * (PREV_RUN_EW39_PRED_C / EW39_FULL_C - 1),
             PREV_RUN_EW39_PRED_D, EW39_FULL_D,
             100 * (PREV_RUN_EW39_PRED_D / EW39_FULL_D - 1)))

    print("\n--- 2. NOWCAST-IT RUNNING-MEDIAN BOUND ON WITHIN-WEEK BATCH CONTENT ----------")
    print("EW39 (6 d): cases %.3f, deaths %.3f" % (BOUND39_C, BOUND39_D))
    print("EW40 (5 d): cases %s = %d/%d = %.3f" % (EW40_EXC_C, sum(EW40_EXC_C), EW40_MONFRI_C, BOUND_Q_CASES))
    print("            deaths %s = %d/%d = %.3f" % (EW40_EXC_D, sum(EW40_EXC_D), EW40_MONFRI_D, BOUND_Q_DEATHS))

    print("\n--- 3. LABORATORY THROUGHPUT AND POSITIVITY (like-for-like Mon-Fri) ----------")
    for nm, days in (("EW39", EW39_LAB_DAYS), ("EW40", EW40_LAB_DAYS)):
        s, p, spd, pos, tpc = lab_stats(days)
        print("%s national: %d samples / %d days = %.1f per day, %d positives, positivity %.2f%%, "
              "tests per confirmed case %.2f" % (nm, s, len(days), spd, p, 100 * pos, tpc))
    for pi, pname in ((0, "Ituri"), (1, "North Kivu"), (2, "Haut-Uele")):
        s9, p9, spd9, pos9, _ = lab_stats(EW39_LAB_DAYS, pi)
        s0, p0, spd0, pos0, _ = lab_stats(EW40_LAB_DAYS, pi)
        print("  %-11s samples/day %.1f -> %.1f (%+.1f%%), positivity %.2f%% -> %.2f%% (%+.2f pp)"
              % (pname, spd9, spd0, 100 * (spd0 / spd9 - 1), 100 * pos9, 100 * pos0,
                 100 * (pos0 - pos9)))

    print("\n--- 4. ALERT CASCADE ---------------------------------------------------------")
    for nm, days in (("EW39 (published days)", [d for d in ALERTS if d <= dt.date(2026, 9, 26)]),
                     ("EW40 (published days)", [d for d in ALERTS if d >= dt.date(2026, 9, 30)])):
        a, v, val, inv, ref = cascade(days)
        print("%s: %.0f alerts/day, verification %.1f%%, validated/day %.0f, "
              "investigation %.1f%%, referral of validated %.1f%%"
              % (nm, a, 100 * v, val, 100 * inv, 100 * ref))

    print("\n--- 5. DEATH ASCERTAINMENT CHANNELS ------------------------------------------")
    for nm, days in (("EW39 Mon-Fri", [dt.date(2026, 9, 20) + dt.timedelta(days=i) for i in range(1, 6)]),
                     ("EW39 Mon-Sat", [dt.date(2026, 9, 20) + dt.timedelta(days=i) for i in range(1, 7)]),
                     ("EW40 Mon-Fri", [dt.date(2026, 9, 27) + dt.timedelta(days=i) for i in range(1, 6)])):
        com = sum(DEATH_SPLIT[d][0] for d in days)
        cte = sum(DEATH_SPLIT[d][1] for d in days)
        print("%s: community %d, intra-CTE %d, community share %.1f%%"
              % (nm, com, cte, 100 * com / (com + cte)))
    s9, a9, c9 = burial_cov([d for d in ITURI_BURIAL if d <= dt.date(2026, 9, 24)])
    s0, a0, c0 = burial_cov([d for d in ITURI_BURIAL if d >= dt.date(2026, 9, 28)])
    print("Ituri swab coverage of the burial-alert denominator: EW39 %d/%d = %.1f%% -> "
          "EW40 %d/%d = %.1f%% (%+.1f pp, four published days each)"
          % (s9, a9, 100 * c9, s0, a0, 100 * c0, 100 * (c0 - c9)))
    ud = sorted(UNALLOCATED_DEATHS.items())
    print("Ituri treatment-centre deaths 'to be allocated': %s -> %s (%+d, %+.1f%% over %d days); "
          "republished after %d days of silence"
          % (ud[-2][1], ud[-1][1], ud[-1][1] - ud[-2][1],
             100 * (ud[-1][1] / ud[-2][1] - 1), (ud[-1][0] - ud[-2][0]).days,
             (ud[-1][0] - ud[-2][0]).days))
    print("Days since the last full provincial harmonisation (%s): %d"
          % (LAST_FULL_HARMONISATION, DAYS_SINCE_HARMONISATION))
    sup = superseded_reports()
    print("INSP reports superseded in place (%d in the series): most recent %s -> %s on %s"
          % (len(sup), sup[-1]["filename"], sup[-1]["superseded_by_filename"], sup[-1]["moved_at"][:10]))

    print("\n--- 6. PRIORS ----------------------------------------------------------------")
    for metric in ("cases", "deaths"):
        print("%s: %s" % (metric, {k: v for k, v in PRIORS[metric].items()}))
    print("a_h = %.1f, b_h ~ U%s, G in %s (central %.2f)" % (A_H, B_H_RANGE, G_RANGE, G_CENTRAL))

    # --- build and write ----------------------------------------------------------
    results, all_rows = {}, {}
    for metric in ("cases", "deaths"):
        res, rows = build(metric)
        results[metric] = res
        all_rows[metric] = coherent_medians(rows)

    out_dir = os.path.join(REPO, "forecasts/future_underreporting")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "%s_full.csv" % FORECAST_DATE)
    header = (["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
               "quantity", "horizon", "horizon_week_ending"] + QCOLS)
    with open(out_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for metric in ("cases", "deaths"):
            rows = all_rows[metric]
            order = ([("unreported_this_week", 0)]
                     + [("late_report_fraction", k) for k in range(1, 5)]
                     + [("still_unreported_fraction", k) for k in range(1, 5)])
            for q, k in order:
                w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, "DRC", metric, q,
                            ("0" if k == 0 else "+%d" % k), HORIZON_WEEK_ENDING[k]]
                           + ["%.3f" % v for v in rows[(q, k)]])

    print("\n--- 7. RESULTS ---------------------------------------------------------------")
    mi = QCOLS.index("median")
    for metric in ("cases", "deaths"):
        r = all_rows[metric]
        u0 = r[("unreported_this_week", 0)]
        lates = [r[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = r[("still_unreported_fraction", 4)]
        print("%s: u0 %.3f (90%% %.3f-%.3f) | late +1..+4 %s | s4 %.3f (90%% %.3f-%.3f)"
              % (metric, u0[mi], u0[0], u0[-1], ["%.3f" % v for v in lates], s4[mi], s4[0], s4[-1]))
        print("    of the missing fraction: %.1f%% recovered in +1, %.1f%% within +2, %.1f%% within +4"
              % (100 * lates[0] / u0[mi], 100 * (lates[0] + lates[1]) / u0[mi],
                 100 * (1 - s4[mi] / u0[mi])))
        print("    routine mean delay %.2f d, full-mixture mean %.2f d"
              % (results[metric]["routine_mean"], results[metric]["mixture_mean"]))

    print("Median-coherence shifts applied to the still_unreported rows (raw MC median -> "
          "identity-exact median), by metric and k: %s" % MEDIAN_OFFSETS)

    print("\n--- 8. DIAGNOSTIC: pre-2026-09-29 ('true cohort') parameterisation -----------")
    for metric in ("cases", "deaths"):
        d = simulate(metric, denominator="true_cohort")
        print("%s: u0 %.3f, s4 %.3f  (published basis: u0 %.3f, s4 %.3f)"
              % (metric, float(np.median(d["u0"])), float(np.median(d["still"][3])),
                 all_rows[metric][("unreported_this_week", 0)][mi],
                 all_rows[metric][("still_unreported_fraction", 4)][mi]))

    print("\n--- 9. IMPLIED COUNTS (context only -- NOT a count forecast) -----------------")
    print("R_W = I_W * [(1-u0) + sum_k l_k / G^k + s_4 / G^5.5], R_W = the Sat+Sun-completed")
    print("EW40 report-date total (%.1f cases, %.1f deaths)." % (EW40_FULL_C, EW40_FULL_D))
    for metric, RW in (("cases", EW40_FULL_C), ("deaths", EW40_FULL_D)):
        r = all_rows[metric]
        u0 = r[("unreported_this_week", 0)][mi]
        lates = [r[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = r[("still_unreported_fraction", 4)][mi]
        for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
            fac = (1 - u0) + sum(lates[k - 1] / G ** k for k in range(1, 5)) + s4 / G ** 5.5
            I = RW / fac
            print("  %s G=%.2f: cohort %.0f | in EW40's own report %.0f | late +1..+4 %.0f | after +4 %.0f"
                  % (metric, G, I, I * (1 - u0), I * sum(lates), I * s4))
    # implied cohort CFR at the central G
    def cohort(metric, RW, G):
        r = all_rows[metric]; u0 = r[("unreported_this_week", 0)][mi]
        lates = [r[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = r[("still_unreported_fraction", 4)][mi]
        return RW / ((1 - u0) + sum(lates[k - 1] / G ** k for k in range(1, 5)) + s4 / G ** 5.5)
    for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
        print("  implied cohort CFR at G=%.2f: %.1f%%"
              % (G, 100 * cohort("deaths", EW40_FULL_D, G) / cohort("cases", EW40_FULL_C, G)))
    print("  series crude cumulative CFR at the anchor: %.1f%%" % (100 * ANCHOR_DEATHS / ANCHOR_CASES))

    print("\n--- 10. SENSITIVITY (median u0 / s4, one block at a time) --------------------")
    for metric, variations in (
        ("cases", [("m held at 2026-09-29 U(4.6,7.8)", {"m": (4.6, 7.8)}),
                   ("m at EW38-era U(5.0,8.6)",        {"m": (5.0, 8.6)}),
                   ("s held at U(0.74,1.16)",          {"s": (0.74, 1.16)}),
                   ("q held at U(0.040,0.165)",        {"q": (0.040, 0.165)}),
                   ("b_h at U(42,46) (van de Kassteele)", {"b_h": (42.0, 46.0)}),
                   ("b_h held at U(46,66)",            {"b_h": (46.0, 66.0)})]),
        ("deaths", [("m_com held at U(7.9,12.4)",      {"m_com": (7.9, 12.4)}),
                    ("m_cte held at U(6.0,8.6)",       {"m_cte": (6.0, 8.6)}),
                    ("w_com held at U(0.56,0.72)",     {"w_com": (0.56, 0.72)}),
                    ("q held at U(0.075,0.225)",       {"q": (0.075, 0.225)}),
                    ("b_h held at U(46,66)",           {"b_h": (46.0, 66.0)})]),
    ):
        print("  [%s]" % metric)
        rows = sensitivity(metric, variations)
        base = rows[0]
        for label, u0, s4 in rows:
            if label == "baseline":
                print("    %-38s u0 %.3f        s4 %.3f" % (label, u0, s4))
            else:
                print("    %-38s u0 %.3f (%+.3f) s4 %.3f (%+.3f)"
                      % (label, u0, u0 - base[1], s4, s4 - base[2]))

    print("\n--- 11. SELF-CHECKS ----------------------------------------------------------")
    print("day increment == national lab positives on all %d transcribed days: %s"
          % (len(agree), "YES" if not bad_pos else "NO %s" % bad_pos))
    print("province sample rows reproduce INSP's published national total: %s"
          % ("YES" if not bad_nat else "NO %s" % bad_nat))
    print("community+intra-CTE splits reproduce the series' daily death increments: %s"
          % ("YES" if not bad_dth else "NO %s" % bad_dth))
    for m in selfcheck_csv(out_path):
        print(m)
    print("\nWROTE %s" % out_path)


if __name__ == "__main__":
    main()
