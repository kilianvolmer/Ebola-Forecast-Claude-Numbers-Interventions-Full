#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease (BVD) outbreak in the Democratic Republic of the Congo.

forecast_date        2026-10-06  (Tuesday; pipeline runtime contract)
information cutoff   2026-10-06 00:00 UTC
anchor_date          2026-10-02  (latest DRC series date on/before the cutoff that
                                  reports cumulative confirmed cases or deaths)
current_week_ending  2026-10-04  (latest Sunday on/before forecast_date; epi week 40,
                                  Mon 28 Sep - Sun 4 Oct 2026)
cohort               cases with symptom onset (deaths with date of death) in
                     2026-09-28 .. 2026-10-04 that will EVENTUALLY be reported as
                     confirmed.

WHAT THIS SCRIPT PRODUCES
    forecasts/future_underreporting/2026-10-06_full.csv      (18 rows, DRC only)

DENOMINATOR.  Fractions are conditional on the cohort member EVENTUALLY being
reported as confirmed.  Cases and deaths that are NEVER reported are excluded (they
belong to the separate underreporting task), so `still_unreported_fraction` at +4 is
the share arriving LATER than four weeks - very late reports, not never-reported
ones.  `p_perm_diag` reproduces the pre-2026-09-29 "true cohort" parameterisation as
a DIAGNOSTIC only, so the two vintages of this series can be spliced.

METHOD (occurrence-date nowcasting with a parametric delay PMF)
    DRC publishes a *report-date cumulative* series and no public reporting triangle,
    so the delay distribution cannot be estimated from a triangle.  It is SPECIFIED
    parametrically from (a) in-repo pipeline evidence for epi week 40 and (b)
    published EVD / nowcasting delay benchmarks, then propagated by Monte Carlo over
    parameter uncertainty.  Every conditional probability is evaluated ANALYTICALLY
    given a parameter draw, so the only Monte Carlo noise is over parameters.

    For one cohort member with occurrence day j (0 = Mon 28 Sep ... 6 = Sun 4 Oct,
    uniform within the week):

        with prob q         -> lumpy database-harmonisation / batch channel,
                               D ~ Uniform(a_h, b_h) days
        with prob (1-q)     -> routine pipeline,
                               cases  : D ~ Lognormal(median m, sigma s)
                               deaths : two-component mixture
                                        w_com  * Lognormal(m_com, s_com)
                                      + (1-w_com)*Lognormal(m_cte, s_cte)

    Present in the EW40 report iff j + D <= 6 (report covering through Sun 4 Oct);
    present by the end of horizon week +k iff j + D <= 6 + 7k.  Hence, per draw,

        u0  = 1 - P(j+D <= 6)
        l_k = P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
        s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)   (s_4 = arrives after +4)

    The coherence identities therefore hold EXACTLY inside every draw, and because
    s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise, they hold at every quantile level too.

ALL CURRENT-OUTBREAK FIGURES TRACE TO IN-REPO FILES:
    data/processed/DRC_numerical_data_daily.csv                 (counts)
    data/processed/DRC_numerical_data_daily_metadata.json       (provenance, SitRep 141)
    data/npi-summaries/npi_summary.json        entries 4,5,13,17,24,69,70,74,107,119,143
    data/context-summaries/context_summary.json entries 6,7,17,18,19,37,63,70,74,85,
                                                89,94,100,101,118,126,134,141,150,162,
                                                173,176,182,186,194,195,196,209,214,215,
                                                225,237,242,261
    data/spread-summaries/spread_summary.json  entries 0,1       (daily INSP narrative)
    data/pharma-summaries/pharma_summary.json  entries 0,2,3,66,69,71,92,93
No current-outbreak COUNT is taken from the web.  Web sources are methodological /
benchmark / qualitative-context only and are listed in the reasoning file.
"""

import csv
import datetime as dt
import math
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

OUT_CSV = os.path.join(REPO, "forecasts/future_underreporting/2026-10-06_full.csv")

# ==================================================================================
# 1.  THE IN-REPO SERIES
# ==================================================================================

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

# Documented repair (in memory only; the CSV on disk is NOT modified).
# data/processed/DRC_numerical_data_daily.csv carries a BLANK confirmed-deaths cell
# for 2026-09-16.  INSP situation report N 125, reporting day 16 Sep 2026, records
# 7,475 cumulative confirmed cases and 3,605 confirmed deaths
# (data/spread-summaries/spread_summary.json entry 0), and 3,577 + (18 community +
# 10 intra-CTE) = 3,605.  Without the repair the carried-forward value turns the
# 16/17 Sep daily death increments into 0 and 62 and corrupts the running-median
# comparator.  Weekly totals are unaffected either way.
#   NOTE for this run: the upstream mirror has since FILLED that cell (the CSV now
#   carries 3,605 for 16 Sep), so the repair is a no-op here and is kept only as an
#   idempotent guard.  REPAIR_NEEDED records which it was.
_REPAIR = {dt.date(2026, 9, 16): (7475, 3605)}
REPAIR_NEEDED = {}
for _d, (_c, _k) in _REPAIR.items():
    assert SERIES[_d][0] == _c, (_d, SERIES[_d])
    REPAIR_NEEDED[_d] = SERIES[_d][1] is None
    if SERIES[_d][1] is None:
        SERIES[_d] = (_c, _k)
    else:
        assert SERIES[_d][1] == _k, (_d, SERIES[_d], _k)

DATES = sorted(SERIES)
LAST_DATE = max(d for d in DATES if SERIES[d][0] is not None or SERIES[d][1] is not None)
assert LAST_DATE == ANCHOR_DATE, (LAST_DATE, ANCHOR_DATE)
ANCHOR_CASES, ANCHOR_DEATHS = SERIES[ANCHOR_DATE]

# current_week_ending = latest Sunday on or before forecast_date
_sun = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert _sun == CURRENT_WEEK_ENDING, (_sun, CURRENT_WEEK_ENDING)
assert CURRENT_WEEK_ENDING.weekday() == 6
assert HORIZON_WEEK_ENDING[1:] == [dt.date(2026, 10, 11), dt.date(2026, 10, 18),
                                   dt.date(2026, 10, 25), dt.date(2026, 11, 1)]

def cum(d, i):
    return SERIES[d][i]

def span(d0, d1, i):
    """Increment of cumulative column i over (d0, d1]."""
    return cum(d1, i) - cum(d0, i)

def daily_increments(d0, d1):
    """Day-by-day increments for the inclusive report-date range [d0, d1]."""
    days, ic, ik = [], [], []
    d = d0
    while d <= d1:
        p = d - dt.timedelta(days=1)
        days.append(d)
        ic.append(cum(d, 0) - cum(p, 0))
        ik.append(cum(d, 1) - cum(p, 1))
        d += dt.timedelta(days=1)
    return days, ic, ik

# ---- weekly report-date totals (Mon-Sun, read off the Sunday cumulatives) ---------
def week_total(end_sunday, i):
    return span(end_sunday - dt.timedelta(days=7), end_sunday, i)

EPIWEEKS = {}                      # label -> (week_ending, cases, deaths)
for _i, _end in enumerate([dt.date(2026, 8, 2) + dt.timedelta(days=7 * k) for k in range(9)]):
    EPIWEEKS[31 + _i] = (_end, week_total(_end, 0), week_total(_end, 1))

# EW40 is observed Mon 28 Sep - Fri 2 Oct only (5 of 7 days): the anchor is a Friday.
EW40_START = CURRENT_WEEK_ENDING - dt.timedelta(days=7)     # Sun 27 Sep (cum basis)
EW40_MONFRI_C = span(EW40_START, ANCHOR_DATE, 0)            # 8442 - 8116 = 326
EW40_MONFRI_D = span(EW40_START, ANCHOR_DATE, 1)            # 4080 - 3924 = 156
EW39_MONFRI_C = span(dt.date(2026, 9, 20), dt.date(2026, 9, 25), 0)   # 256
EW39_MONFRI_D = span(dt.date(2026, 9, 20), dt.date(2026, 9, 25), 1)   # 120

# ==================================================================================
# 2.  TRANSCRIBED INSP DAILY FIGURES (each line cites its in-repo source)
# ==================================================================================
# National laboratory throughput by province: samples analysed / positives.
# Source: data/npi-summaries/npi_summary.json entry 5 ("national (DRC)"), which
# reproduces INSP's daily per-province laboratory lines.  Used ONLY as population-
# level surveillance throughput (how many samples the surveillance system put through
# and how many were positive); no laboratory, sampling or diagnostic method is used.
PROV = ["Ituri", "NordKivu", "HautUele", "Tshopo", "BasUele"]
LAB = {
    # EW38 Mon-Fri
    dt.date(2026, 9, 14): dict(samples=[203, 151, 45, 5, 5],  pos=[57, 21, 9, 0, 0]),
    dt.date(2026, 9, 15): dict(samples=[177, 160, 13, 6, 6],  pos=[35, 21, 0, 1, 2]),
    dt.date(2026, 9, 16): dict(samples=[204, 217, 16, 7, 3],  pos=[41, 27, 2, 1, 0]),
    dt.date(2026, 9, 17): dict(samples=[165, 171, 21, 17, 3], pos=[37, 20, 4, 5, 0]),
    dt.date(2026, 9, 18): dict(samples=[200, 116, 34, 6, 4],  pos=[46, 18, 6, 3, 0]),
    # EW39 Mon-Fri (+ Sat/Sun for the running-median lead-in)
    dt.date(2026, 9, 21): dict(samples=[172, 180, 27, 4, 1],  pos=[19, 13, 5, 3, 0]),
    dt.date(2026, 9, 22): dict(samples=[190, 130, 2, 4, 2],   pos=[35, 11, 0, 0, 0]),
    dt.date(2026, 9, 23): dict(samples=[257, 162, 26, 4, 4],  pos=[31, 31, 6, 1, 1]),
    dt.date(2026, 9, 24): dict(samples=[202, 218, 12, 8, 5],  pos=[35, 17, 3, 0, 1]),
    dt.date(2026, 9, 25): dict(samples=[315, 135, 10, 13, 1], pos=[31, 9, 3, 0, 0]),
    dt.date(2026, 9, 26): dict(samples=[212, 179, 9, 7, 15],  pos=[57, 17, 3, 0, 1]),
    dt.date(2026, 9, 27): dict(samples=[137, 109, 21, 1, 2],  pos=[27, 18, 4, 0, 0]),
    # EW40 Mon-Fri  (the cohort week, observed part)
    dt.date(2026, 9, 28): dict(samples=[200, 140, 20, 10, 10], pos=[36, 12, 5, 2, 0]),
    dt.date(2026, 9, 29): dict(samples=[175, 124, 21, 6, 2],   pos=[32, 17, 4, 0, 0]),
    dt.date(2026, 9, 30): dict(samples=[209, 230, 18, 10, 7],  pos=[43, 31, 2, 0, 0]),
    dt.date(2026, 10, 1): dict(samples=[291, 142, 8, 11, 0],   pos=[49, 23, 3, 1, 0]),
    dt.date(2026, 10, 2): dict(samples=[171, 116, 20, 9, 7],   pos=[28, 33, 3, 2, 0]),
}
# INSP's published national "samples analysed" total for each day (same source).
# 2026-10-01: 18 further samples collected in Bas-Uele were SENT to the Isiro
# laboratory with the results PENDING, so they are outside the day's analysed total.
NAT_SAMPLES = {
    dt.date(2026, 9, 22): 328, dt.date(2026, 9, 23): 453, dt.date(2026, 9, 24): 446,
    dt.date(2026, 9, 25): 474, dt.date(2026, 9, 26): 422, dt.date(2026, 9, 27): 270,
    dt.date(2026, 9, 28): 380, dt.date(2026, 9, 29): 328, dt.date(2026, 9, 30): 474,
    dt.date(2026, 10, 1): 452, dt.date(2026, 10, 2): 323,
}
BASUELE_PENDING_1OCT = 18          # context_summary entry 161 / npi_summary entry 5
# Documented differences between the sum of the transcribed province rows and INSP's
# published national "samples analysed" total.  Each is an item INSP reports OUTSIDE
# the province laboratory rows.
SAMPLE_ROW_EXCEPTIONS = {
    dt.date(2026, 9, 24): (1, "one Sud-Ubangi sample received but still being analysed"),
}

# National alert cascade.  Source: data/context-summaries/context_summary.json
# entry 209 (+ 215 for the referral share, 118 for the within-24h investigation rate).
# (alerts, verified, validated, investigated, referred); None = not published.
ALERTS = {
    dt.date(2026, 9, 21): (1898, None, 355, 355, 212),
    dt.date(2026, 9, 22): (2806, 2687, 449, 427, 195),
    dt.date(2026, 9, 24): (1877, None, 290, 290, 175),
    dt.date(2026, 9, 25): (1924, 1892, 321, 315, 170),
    dt.date(2026, 9, 26): (2340, 2084, 355, 338, 172),
    dt.date(2026, 9, 30): (2688, 1556, 425, 407, 213),
    dt.date(2026, 10, 1): (2402, 2393, 514, 514, 255),
    dt.date(2026, 10, 2): (2493, 2492, 405, 405, 207),
}
# Share of validated suspected cases investigated within 24 h (context 118 key messages)
INVEST_24H = {
    dt.date(2026, 9, 22): 0.951, dt.date(2026, 9, 25): 0.981, dt.date(2026, 9, 26): 0.952,
    dt.date(2026, 9, 27): 0.956, dt.date(2026, 9, 28): 0.990, dt.date(2026, 9, 29): 1.000,
    dt.date(2026, 9, 30): 0.958, dt.date(2026, 10, 1): 1.000, dt.date(2026, 10, 2): 1.000,
}
# National contact follow-up (context 18)
CONTACT_FU = {
    dt.date(2026, 9, 21): 0.845, dt.date(2026, 9, 22): 0.783, dt.date(2026, 9, 23): 0.834,
    dt.date(2026, 9, 24): 0.792, dt.date(2026, 9, 25): 0.778, dt.date(2026, 9, 26): 0.747,
    dt.date(2026, 9, 27): 0.759, dt.date(2026, 9, 28): 0.820, dt.date(2026, 9, 29): 0.787,
    dt.date(2026, 9, 30): 0.806, dt.date(2026, 10, 1): 0.813, dt.date(2026, 10, 2): 0.731,
}
# Ituri safe-burial alerts and post-mortem swabs (npi_summary entry 4 / context 237).
# Ituri's burial pillar published NOTHING on 25 and 26 Sep, so EW39 has four days.
ITURI_BURIAL = {                               # date: (alerts, burials, swabbed)
    dt.date(2026, 9, 21): (94, None, 68), dt.date(2026, 9, 22): (104, None, 71),
    dt.date(2026, 9, 23): (91, None, 66),  dt.date(2026, 9, 24): (72, None, 52),
    dt.date(2026, 9, 27): (87, 60, 59),
    dt.date(2026, 9, 28): (82, 58, 58),  dt.date(2026, 9, 29): (82, 60, 55),
    dt.date(2026, 9, 30): (76, 54, 55),  dt.date(2026, 10, 1): (92, 57, 63),
    dt.date(2026, 10, 2): (69, 49, 38),
}
# North Kivu safe-burial alerts leading to a swab (context 70 / 89, npi 107)
NK_BURIAL = {
    dt.date(2026, 9, 22): (55, 54), dt.date(2026, 9, 23): (55, 55),
    dt.date(2026, 9, 25): (54, 50), dt.date(2026, 9, 26): (40, 39),
    dt.date(2026, 9, 30): (45, 43), dt.date(2026, 10, 2): (51, 51),
}
# Confirmed deaths split community (post-mortem swab) / intra-treatment-centre.
# Source: data/spread-summaries/spread_summary.json entry 0 (daily INSP SitRep lines).
DEATH_SPLIT = {
    dt.date(2026, 9, 21): (14, 13), dt.date(2026, 9, 22): (13, 7),
    dt.date(2026, 9, 23): (11, 9),  dt.date(2026, 9, 24): (23, 11),
    dt.date(2026, 9, 25): (10, 9),  dt.date(2026, 9, 26): (34, 15),
    dt.date(2026, 9, 27): (18, 5),
    dt.date(2026, 9, 28): (17, 13), dt.date(2026, 9, 29): (22, 6),
    dt.date(2026, 9, 30): (28, 8),  dt.date(2026, 10, 1): (19, 5),
    dt.date(2026, 10, 2): (22, 16),
}
# Ituri confirmed deaths "still to be allocated by health zone" (spread entry 1 /
# context entry 17): the within-province attribution backlog.
ITURI_UNALLOCATED = {dt.date(2026, 9, 5): 366, dt.date(2026, 9, 7): 387,
                     dt.date(2026, 9, 8): 408, dt.date(2026, 10, 2): 493}
LAST_FULL_HARMONISATION = dt.date(2026, 7, 22)   # context 17 / spread 0

# ==================================================================================
# 3.  EVIDENCE ARITHMETIC
# ==================================================================================

def lab_block(days):
    s = sum(sum(LAB[d]["samples"]) for d in days)
    p = sum(sum(LAB[d]["pos"]) for d in days)
    return dict(days=len(days), samples=s, pos=p, per_day=s / len(days),
                positivity=p / s, tests_per_case=s / p)

def lab_prov(days, idx):
    s = sum(LAB[d]["samples"][idx] for d in days)
    p = sum(LAB[d]["pos"][idx] for d in days)
    return dict(samples=s, pos=p, per_day=s / len(days),
                positivity=(p / s if s else float("nan")))

EW38_MF = [dt.date(2026, 9, d) for d in (14, 15, 16, 17, 18)]
EW39_MF = [dt.date(2026, 9, d) for d in (21, 22, 23, 24, 25)]
EW40_MF = [dt.date(2026, 9, 28), dt.date(2026, 9, 29), dt.date(2026, 9, 30),
           dt.date(2026, 10, 1), dt.date(2026, 10, 2)]

LAB38, LAB39, LAB40 = lab_block(EW38_MF), lab_block(EW39_MF), lab_block(EW40_MF)

def monfri_shares():
    """Mon-Fri share of each COMPLETED week's report-date total, EW31..EW39."""
    out = {}
    for lab, (end, wc, wd) in EPIWEEKS.items():
        st = end - dt.timedelta(days=7)
        fri = end - dt.timedelta(days=2)
        out[lab] = (span(st, fri, 0) / wc, span(st, fri, 1) / wd)
    return out

MF_SHARES = monfri_shares()
MF_C = float(np.mean([v[0] for v in MF_SHARES.values()]))
MF_D = float(np.mean([v[1] for v in MF_SHARES.values()]))
MF_C_SD = float(np.std([v[0] for v in MF_SHARES.values()]))
MF_D_SD = float(np.std([v[1] for v in MF_SHARES.values()]))

EW40_FULL_C = EW40_MONFRI_C / MF_C
EW40_FULL_D = EW40_MONFRI_D / MF_D

def monfri_backtest():
    """Leave-one-out back-test of the Mon-Fri completion convention."""
    rows = []
    for lab, (end, wc, wd) in EPIWEEKS.items():
        st = end - dt.timedelta(days=7)
        fri = end - dt.timedelta(days=2)
        others = [k for k in EPIWEEKS if k != lab]
        mc = float(np.mean([MF_SHARES[k][0] for k in others]))
        md = float(np.mean([MF_SHARES[k][1] for k in others]))
        pc, pd_ = span(st, fri, 0) / mc, span(st, fri, 1) / md
        rows.append((lab, end, wc, pc, pc / wc - 1.0, wd, pd_, pd_ / wd - 1.0))
    return rows

def running_median_bound(days):
    """
    Nowcast-It (Tariq et al. 2025) surge rule: replace a spike by the running median
    of the previous three data points; the excess is an UPPER BOUND on the day's
    retrospective/batch content.  Lead-in = the three report days before `days[0]`.
    """
    d0 = days[0]
    lead = [d0 - dt.timedelta(days=k) for k in (3, 2, 1)]
    all_days = lead + list(days)
    _, ic, ik = daily_increments(all_days[0], all_days[-1])
    idx = {d: i for i, d in enumerate(daily_increments(all_days[0], all_days[-1])[0])}
    exc_c, exc_d = [], []
    for d in days:
        i = idx[d]
        mc = float(np.median(ic[i - 3:i]))
        md = float(np.median(ik[i - 3:i]))
        exc_c.append(max(0.0, ic[i] - mc))
        exc_d.append(max(0.0, ik[i] - md))
    tot_c = sum(ic[idx[d]] for d in days)
    tot_d = sum(ik[idx[d]] for d in days)
    return dict(exc_c=exc_c, exc_d=exc_d, bound_c=sum(exc_c) / tot_c,
                bound_d=sum(exc_d) / tot_d, tot_c=tot_c, tot_d=tot_d)

RM40 = running_median_bound(EW40_MF)
RM39 = running_median_bound([dt.date(2026, 9, d) for d in (21, 22, 23, 24, 25, 26)])

# ==================================================================================
# 4.  PRIORS - every judgement call is a named, documented parameter
# ==================================================================================
# All priors are Uniform(lo, hi), drawn once per replicate.  The "2026-09-29" column
# in the reasoning file gives the previous run's range for each one.
A_H = 6.0                          # shortest observed lag provincial reconciliation -> national
B_H_RANGE = (48.0, 72.0)           # lumpy-channel upper support, in days

PRIORS = {
    "cases": dict(
        # m : median routine delay, occurrence -> appears in a national report.
        # 2026-09-29 used U(4.6, 7.8) on the EW39 laboratory EXPANSION (throughput
        # +11.6 %, positivity -5.10 pp, tests per confirmed case 5.49 -> 8.14 on a
        # Mon-Fri basis).  That expansion lasted exactly one week: EW40 throughput is
        # back at the EW38 level (391.4 vs 391.0 samples/day) while confirmations rose
        # 27.3 %, so tests per confirmed case fell to 6.00 and positivity rose 4.38 pp.
        # The epidemic has ALSO turned upward, which biases naively-read delays SHORT
        # (Charniga et al. 2024), and epicentre field capacity degraded (IPC/safe-burial
        # suspended at Nizi 28 Sep for insecurity; strike of the teams at Bunia 2 Oct;
        # burial teams without transport at Kilo, Nia-Nia, Mandima, Damas, Fataki).
        # Against that, alert verification and investigation ran at ~100 % on 1-2 Oct
        # and validated-suspect volumes rose.  -> lengthen back to just under the
        # EW38-informed range U(5.0, 8.6) used on 2026-09-22.
        m=(5.0, 8.4),
        # s : lognormal sigma.  Within-week lumpiness roughly flat (running-median
        # bound 0.162 -> 0.153) but BETWEEN-province heterogeneity widened: North Kivu
        # drew level with Ituri (33 vs 28 confirmations on 2 Oct), Bas-Uele's samples
        # queue at an out-of-province laboratory, Tshopo is in a "lull", and national
        # alert verification swung 57.9 % -> 99.9 % in one day.  Only a MODEST widening:
        # the within-week lumpiness bound did not rise (0.162 -> 0.153), so the
        # lengthening of this run is carried by m, not by dispersion.
        s=(0.76, 1.18),
        # q : probability a cohort member arrives through the lumpy harmonisation /
        # batch channel rather than the routine pipeline.  Eleventh consecutive week
        # with no documented retrospective case, death, reclassification or backlog
        # event dated inside the window; the last full provincial harmonisation
        # (22 Jul) is now 72 days before the anchor.  Prior mean 0.100 stays well
        # below the running-median upper bound of 0.153.
        q=(0.040, 0.160),
        # DIAGNOSTIC ONLY (never-reported share; not part of the published fractions).
        p_perm_diag=(0.15, 0.39),
    ),
    "deaths": dict(
        # Community (post-mortem swab) channel.  Second week of the EW38 swab-result
        # queue draining: confirmed community deaths 71 -> 108 Mon-Fri (+52.1 %) while
        # the Ituri burial front end FELL 11.1 %.  But Ituri's swab coverage of burial
        # alerts fell 71.2 % -> 67.1 % with 27 bodies unswabbed on 1 Oct, and the
        # province's attribution backlog grew 408 (8 Sep) -> 493 (2 Oct).  North Kivu,
        # where the rise is concentrated, swabbed 94 of 96 burial alerts (97.9 %).
        # Net: a slight lengthening of the top of the range.
        m_com=(8.0, 12.6),
        s_com=(0.90, 1.28),
        # Intra-treatment-centre channel.  Deaths inside centres were flat (49 -> 48).
        # North Kivu bed occupancy spiked to 70.3 % / 72.3 % and INSP repeated its call
        # to increase CTE/CT capacity there on every day of the week; ~29 % of its
        # inpatients are still cared for outside standards-compliant structures.
        m_cte=(6.0, 8.8),
        s_cte=(0.55, 0.88),
        # Mixing weight on the community channel.  Observed community share of the
        # week's confirmed deaths: EW36 0.760, EW37 0.683, EW38 0.603, EW39 0.641,
        # EW40 (Mon-Fri) 0.692.  WHO (14-20 Sep) 61.3 %.
        w_com=(0.58, 0.74),
        # q on deaths: the death-side running-median bound FELL 0.254 -> 0.160, so the
        # 2026-09-29 range U(0.075, 0.225) is trimmed.  It stays above q_cases because
        # the one observed full harmonisation (22 Jul) moved deaths +22.8 % against
        # cases +14.5 %, and Ituri's unallocated-death block is still growing.
        q=(0.060, 0.185),
        p_perm_diag=(0.12, 0.33),
    ),
}

# Week-on-week growth G of the eventually-reported OCCURRENCE cohort.  Implied-count
# context only (section 6 of the reasoning file); it does not touch the published
# fractions.  2026-09-29 used [0.72, 0.98] central 0.84 and was wrong-footed: the
# realised EW39 -> EW40 completed report-date ratios are 1.170 (cases) and 1.162
# (deaths), ABOVE the whole interval.  Re-centred on the last step (1.17) tempered by
# the two-week geometric mean (sqrt(0.806 * 1.170) = 0.971) and by the fact that the
# EW40 completion rests on 5 of 7 days.
G_RANGE = (0.88, 1.30)
G_CENTRAL = 1.06

# ==================================================================================
# 5.  DELAY CDF AND PER-DRAW QUANTITIES (analytic in D, exact over the occurrence day)
# ==================================================================================
J_DAYS = np.arange(7)              # Mon..Sun of the cohort week, uniform

def lognorm_cdf(x, med, sig):
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    pos = x > 0
    if np.any(pos):
        out[pos] = norm.cdf((np.log(x[pos]) - np.log(med[pos])) / sig[pos])
    return out

def uniform_cdf(x, a, b):
    return np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)

def prob_reported_by(T, pars, metric):
    """P(j + D <= T), j ~ Uniform{0..6}; returns an array over parameter replicates."""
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

def draw_params(metric, n, generator=None, overrides=None):
    gen = generator if generator is not None else rng
    p = dict(PRIORS[metric])
    if overrides:
        p.update(overrides)
    U = gen.uniform
    out = {"q": U(*p["q"], n), "p_perm_diag": U(*p["p_perm_diag"], n),
           "b_h": U(*p.get("b_h", B_H_RANGE), n)}
    if metric == "cases":
        out["m"] = U(*p["m"], n)
        out["s"] = U(*p["s"], n)
    else:
        for k in ("m_com", "s_com", "m_cte", "s_cte", "w_com"):
            out[k] = U(*p[k], n)
    return out

def simulate(metric, n=N_REP, pars=None, denominator="eventually_reported"):
    """
    denominator='eventually_reported' (PUBLISHED, per the task spec).
    denominator='true_cohort' (diagnostic): the pre-2026-09-29 parameterisation in
    which the never-reported share sits inside the residual.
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

def routine_mean_delay(metric, pars):
    """Mean of the routine component and of the full mixture, in days."""
    if metric == "cases":
        rt = pars["m"] * np.exp(pars["s"] ** 2 / 2.0)
    else:
        rt = (pars["w_com"] * pars["m_com"] * np.exp(pars["s_com"] ** 2 / 2.0)
              + (1 - pars["w_com"]) * pars["m_cte"] * np.exp(pars["s_cte"] ** 2 / 2.0))
    mix = (1 - pars["q"]) * rt + pars["q"] * (A_H + pars["b_h"]) / 2.0
    return float(np.mean(rt)), float(np.mean(mix))

# ==================================================================================
# 6.  QUANTILES AND COHERENCE
# ==================================================================================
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

def coherent_medians(rows):
    """
    The median of a difference is not the difference of medians.  Re-derive the
    published still_unreported medians from the 3-dp-rounded u0 and late medians so
    that the identity holds EXACTLY at published precision, shifting the whole row by
    the (few-thousandths) offset so the Monte Carlo interval widths are preserved.
    """
    mi = QCOLS.index("median")
    u0 = round(rows[("unreported_this_week", 0)][mi], 3)
    lates = [round(rows[("late_report_fraction", k)][mi], 3) for k in range(1, 5)]
    run = 0.0
    shifts = []
    for k in range(1, 5):
        run += lates[k - 1]
        tgt = round(u0 - run, 3)
        row = rows[("still_unreported_fraction", k)]
        off = tgt - row[mi]
        shifts.append(off)
        row = [min(1.0, max(0.0, v + off)) for v in row]
        row[mi] = tgt
        rows[("still_unreported_fraction", k)] = enforce_ascending(row)
    # still_unreported non-increasing in k and <= u0 at EVERY quantile level
    for i in range(len(QCOLS)):
        prev = rows[("unreported_this_week", 0)][i]
        for k in range(1, 5):
            r = rows[("still_unreported_fraction", k)]
            r[i] = min(r[i], prev)
            prev = r[i]
    return rows, shifts

# ==================================================================================
# 7.  SELF-CHECKS ON THE EVIDENCE
# ==================================================================================
def selfcheck_series():
    assert (ANCHOR_CASES, ANCHOR_DEATHS) == (8442, 4080), (ANCHOR_CASES, ANCHOR_DEATHS)
    assert (EW40_MONFRI_C, EW40_MONFRI_D) == (326, 156)
    assert (EW39_MONFRI_C, EW39_MONFRI_D) == (256, 120)
    assert EPIWEEKS[39][1:] == (383, 192), EPIWEEKS[39]
    assert EPIWEEKS[38][1:] == (475, 222), EPIWEEKS[38]
    # (i) every EW40 day's case increment equals that day's national laboratory positives
    days, ic, ik = daily_increments(EW40_MF[0], EW40_MF[-1])
    axis1 = [(d, c, sum(LAB[d]["pos"])) for d, c in zip(days, ic)]
    bad1 = [a for a in axis1 if a[1] != a[2]]
    # (ii) the transcribed province sample rows reproduce INSP's published national total
    bad2 = []
    for d, tot in NAT_SAMPLES.items():
        got = sum(LAB[d]["samples"]) + SAMPLE_ROW_EXCEPTIONS.get(d, (0, ""))[0]
        if got != tot:
            bad2.append((d, got, tot))
    # (iii) every day's death increment equals community + intra-CTE
    axis3 = [(d, k, sum(DEATH_SPLIT[d])) for d, k in zip(days, ik)]
    bad3 = [a for a in axis3 if a[1] != a[2]]
    return axis1, bad1, bad2, axis3, bad3

def selfcheck_csv(path):
    with open(path) as fh:
        hdr = fh.readline().strip()
    hdr_expected = ("forecast_date,anchor_date,current_week_ending,country,metric,"
                    "quantity,horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,"
                    "lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,"
                    "hi80,hi90")
    assert hdr == hdr_expected, "header mismatch"
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 18, len(rows)
    msgs = []
    for r in rows:
        assert r["country"] == "DRC" and r["forecast_date"] == "2026-10-06"
        assert r["anchor_date"] == "2026-10-02" and r["current_week_ending"] == "2026-10-04"
        vals = [float(r[c]) for c in QCOLS]
        assert all(0.0 <= v <= 1.0 for v in vals), r
        assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)), r
        assert all(len(r[c].split(".")[1]) == 3 for c in QCOLS), r
    for metric in ("cases", "deaths"):
        sub = {(r["quantity"], r["horizon"]): r for r in rows if r["metric"] == metric}
        assert len(sub) == 9, sub.keys()
        g = lambda q, h, c="median": float(sub[(q, h)][c])
        u0 = g("unreported_this_week", "0")
        lates = [g("late_report_fraction", "+%d" % k) for k in range(1, 5)]
        s4 = g("still_unreported_fraction", "+4")
        assert abs(u0 - sum(lates) - s4) < 5e-4, (metric, u0, lates, s4)
        for k in range(1, 5):
            assert abs(g("still_unreported_fraction", "+%d" % k)
                       - (u0 - sum(lates[:k]))) < 5e-4, (metric, k)
        for c in QCOLS:
            prev = g("unreported_this_week", "0", c)
            for k in range(1, 5):
                cur = g("still_unreported_fraction", "+%d" % k, c)
                assert cur <= prev + 1e-9, (metric, c, k)
                prev = cur
        # horizon_week_ending must equal current_week_ending + 7k
        for k in range(1, 5):
            want = (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k)).isoformat()
            assert sub[("late_report_fraction", "+%d" % k)]["horizon_week_ending"] == want
            assert sub[("still_unreported_fraction", "+%d" % k)]["horizon_week_ending"] == want
        assert sub[("unreported_this_week", "0")]["horizon_week_ending"] == \
            CURRENT_WEEK_ENDING.isoformat()
        msgs.append("%-6s CSV identities, orderings, dates and 3-dp formatting OK "
                    "(u0 %.3f, s4 %.3f)" % (metric, u0, s4))
    return msgs

# ==================================================================================
# 8.  RUN
# ==================================================================================
def main():
    print("=" * 86)
    print("REPORTING-DELAY / BACKFILL NOWCAST - DRC Bundibugyo virus disease, epi week 40")
    print("forecast_date %s | cutoff 2026-10-06T00:00Z | anchor %s = %d cases / %d deaths"
          % (FORECAST_DATE, ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))
    print("current_week_ending %s (Mon 28 Sep - Sun 4 Oct); horizons %s"
          % (CURRENT_WEEK_ENDING, ", ".join(str(d) for d in HORIZON_WEEK_ENDING[1:])))
    print("=" * 86)

    # ---- 1. series self-checks --------------------------------------------------
    axis1, bad1, bad2, axis3, bad3 = selfcheck_series()
    print("\n[1] SERIES SELF-CHECKS")
    print("  day          d(cases)  lab positives   d(deaths)  community+intraCTE")
    for (d, c, p), (_, k, s) in zip(axis1, axis3):
        print("  %s %8d %13d %11d %18d" % (d, c, p, k, s))
    print("  case-increment == lab positives on all %d EW40 days: %s"
          % (len(axis1), "YES" if not bad1 else "NO %s" % bad1))
    print("  death-increment == community + intra-CTE on all days: %s"
          % ("YES" if not bad3 else "NO %s" % bad3))
    print("  province sample rows reproduce INSP's national total: %s"
          % ("YES, all %d days" % len(NAT_SAMPLES) if not bad2 else "NO %s" % bad2))
    for d, (n, why) in sorted(SAMPLE_ROW_EXCEPTIONS.items()):
        print("    (%s needs +%d outside the province rows: %s)" % (d, n, why))
    print("  (2026-10-01: %d further Bas-Uele samples sent to Isiro, results PENDING,"
          % BASUELE_PENDING_1OCT)
    print("   so outside the day's analysed total - a visible queue.)")

    # ---- 2. truncation ----------------------------------------------------------
    print("\n[2] RIGHT-TRUNCATION OF EPI WEEK 40 (anchor is a FRIDAY: 5 of 7 days observed)")
    print("  week-ending   cases  deaths   Mon-Fri share c / d")
    for lab in sorted(EPIWEEKS):
        end, wc, wd = EPIWEEKS[lab]
        print("  EW%-2d %s %6d %7d        %.4f / %.4f"
              % (lab, end, wc, wd, MF_SHARES[lab][0], MF_SHARES[lab][1]))
    print("  mean Mon-Fri share  cases %.4f (sd %.4f)   deaths %.4f (sd %.4f)"
          % (MF_C, MF_C_SD, MF_D, MF_D_SD))
    print("  EW40 observed Mon-Fri: %d cases / %d deaths" % (EW40_MONFRI_C, EW40_MONFRI_D))
    print("  EW40 completed estimate: %.1f cases / %.1f deaths" % (EW40_FULL_C, EW40_FULL_D))
    print("  like-for-like Mon-Fri EW39 -> EW40: cases %d -> %d (%+.1f %%), deaths %d -> %d (%+.1f %%)"
          % (EW39_MONFRI_C, EW40_MONFRI_C, 100 * (EW40_MONFRI_C / EW39_MONFRI_C - 1),
             EW39_MONFRI_D, EW40_MONFRI_D, 100 * (EW40_MONFRI_D / EW39_MONFRI_D - 1)))
    print("  completed-week EW39 -> EW40: cases %d -> %.1f (%+.1f %%), deaths %d -> %.1f (%+.1f %%)"
          % (EPIWEEKS[39][1], EW40_FULL_C, 100 * (EW40_FULL_C / EPIWEEKS[39][1] - 1),
             EPIWEEKS[39][2], EW40_FULL_D, 100 * (EW40_FULL_D / EPIWEEKS[39][2] - 1)))
    print("\n  leave-one-out back-test of the Mon-Fri completion convention:")
    print("   week   obs c   pred c    err      obs d   pred d    err")
    for lab, end, wc, pc, ec, wd, pd_, ed in monfri_backtest():
        print("   EW%-2d %6d %8.1f %+7.1f%% %7d %8.1f %+7.1f%%"
              % (lab, wc, pc, 100 * ec, wd, pd_, 100 * ed))

    # ---- 3. delay-shape evidence ------------------------------------------------
    print("\n[3] DELAY-SHAPE EVIDENCE (Mon-Fri, like for like)")
    print("        samples  /day   positivity  tests per confirmed case")
    for nm, b in (("EW38", LAB38), ("EW39", LAB39), ("EW40", LAB40)):
        print("  %s %8d %6.1f %10.2f %% %14.2f" % (nm, b["samples"], b["per_day"],
                                                   100 * b["positivity"], b["tests_per_case"]))
    print("  EW39 -> EW40: throughput %+.1f %%, positivity %+.2f pp, tests/case %+.1f %%"
          % (100 * (LAB40["per_day"] / LAB39["per_day"] - 1),
             100 * (LAB40["positivity"] - LAB39["positivity"]),
             100 * (LAB40["tests_per_case"] / LAB39["tests_per_case"] - 1)))
    print("  province split (samples/day, positivity):")
    for i, nm in enumerate(PROV[:3]):
        a, b = lab_prov(EW39_MF, i), lab_prov(EW40_MF, i)
        print("   %-9s EW39 %6.1f / %5.2f %%   EW40 %6.1f / %5.2f %%   (%+.1f %% throughput, %+.2f pp)"
              % (nm, a["per_day"], 100 * a["positivity"], b["per_day"], 100 * b["positivity"],
                 100 * (b["per_day"] / a["per_day"] - 1),
                 100 * (b["positivity"] - a["positivity"])))

    print("\n  national alert cascade (published days):")
    print("   date        alerts verified  valid. invest. referred  verif%%  refer%%")
    for d in sorted(ALERTS):
        a, v, va, iv, rf = ALERTS[d]
        print("   %s %7d %8s %7d %7d %9d  %5s  %5.1f"
              % (d, a, v if v is not None else "  n/a", va, iv, rf,
                 ("%.1f" % (100 * v / a)) if v else "  n/a", 100 * rf / va))
    e39 = [d for d in ALERTS if d < dt.date(2026, 9, 28)]
    e40 = [d for d in ALERTS if d >= dt.date(2026, 9, 28)]
    print("   validated/day EW39 %.0f -> EW40 %.0f  (%+.1f %%)"
          % (np.mean([ALERTS[d][2] for d in e39]), np.mean([ALERTS[d][2] for d in e40]),
             100 * (np.mean([ALERTS[d][2] for d in e40]) / np.mean([ALERTS[d][2] for d in e39]) - 1)))
    print("   30 Sep verification 57.9 %% leaves %d alerts unverified in one day (lowest of the series)"
          % (ALERTS[dt.date(2026, 9, 30)][0] - ALERTS[dt.date(2026, 9, 30)][1]))
    v39 = float(np.mean([ALERTS[d][2] for d in e39]))
    v40 = float(np.mean([ALERTS[d][2] for d in e40]))
    print("   SCISSORS: samples analysed per validated suspect %.2f (EW39) -> %.2f (EW40), %+.1f %%"
          % (LAB39["per_day"] / v39, LAB40["per_day"] / v40,
             100 * ((LAB40["per_day"] / v40) / (LAB39["per_day"] / v39) - 1)))
    print("   investigation within 24 h: EW39 %.1f %% -> EW40 %.1f %%"
          % (100 * np.mean([v for d, v in INVEST_24H.items() if d < dt.date(2026, 9, 28)]),
             100 * np.mean([v for d, v in INVEST_24H.items() if d >= dt.date(2026, 9, 28)])))
    print("   contact follow-up (Mon-Fri mean): EW39 %.1f %% -> EW40 %.1f %% (ends at %.1f %%)"
          % (100 * np.mean([CONTACT_FU[d] for d in EW39_MF]),
             100 * np.mean([CONTACT_FU[d] for d in EW40_MF]),
             100 * CONTACT_FU[dt.date(2026, 10, 2)]))

    i39 = [d for d in ITURI_BURIAL if dt.date(2026, 9, 21) <= d <= dt.date(2026, 9, 25)]
    i40 = EW40_MF
    a39 = sum(ITURI_BURIAL[d][0] for d in i39); s39 = sum(ITURI_BURIAL[d][2] for d in i39)
    a40 = sum(ITURI_BURIAL[d][0] for d in i40); s40 = sum(ITURI_BURIAL[d][2] for d in i40)
    print("\n  deaths: ascertainment channels")
    print("   Ituri burial alerts/day %.1f (%d published days) -> %.1f (%d days)  (%+.1f %%)"
          % (a39 / len(i39), len(i39), a40 / len(i40), len(i40),
             100 * ((a40 / len(i40)) / (a39 / len(i39)) - 1)))
    print("   Ituri swab coverage of burial alerts %.1f %% -> %.1f %% (%+.1f pp)"
          % (100 * s39 / a39, 100 * s40 / a40, 100 * (s40 / a40 - s39 / a39)))
    nk39 = [d for d in NK_BURIAL if d < dt.date(2026, 9, 28)]
    nk40 = [d for d in NK_BURIAL if d >= dt.date(2026, 9, 28)]
    print("   North Kivu swab coverage %.1f %% (%d d) -> %.1f %% (%d d)"
          % (100 * sum(NK_BURIAL[d][1] for d in nk39) / sum(NK_BURIAL[d][0] for d in nk39), len(nk39),
             100 * sum(NK_BURIAL[d][1] for d in nk40) / sum(NK_BURIAL[d][0] for d in nk40), len(nk40)))
    c39 = sum(DEATH_SPLIT[d][0] for d in EW39_MF); t39 = sum(DEATH_SPLIT[d][1] for d in EW39_MF)
    c40 = sum(DEATH_SPLIT[d][0] for d in EW40_MF); t40 = sum(DEATH_SPLIT[d][1] for d in EW40_MF)
    print("   confirmed deaths Mon-Fri: community %d -> %d (%+.1f %%), intra-CTE %d -> %d (%+.1f %%)"
          % (c39, c40, 100 * (c40 / c39 - 1), t39, t40, 100 * (t40 / t39 - 1)))
    print("   community share %.3f -> %.3f" % (c39 / (c39 + t39), c40 / (c40 + t40)))
    print("   Ituri deaths still 'to be allocated' by health zone: %s"
          % ", ".join("%s %d" % (d, v) for d, v in sorted(ITURI_UNALLOCATED.items())))

    print("\n  Nowcast-It running-median upper bound on within-week batch content:")
    print("   EW39 cases %s -> %.3f ; deaths %s -> %.3f"
          % ([int(x) for x in RM39["exc_c"]], RM39["bound_c"],
             [int(x) for x in RM39["exc_d"]], RM39["bound_d"]))
    print("   EW40 cases %s -> %.3f ; deaths %s -> %.3f"
          % ([int(x) for x in RM40["exc_c"]], RM40["bound_c"],
             [int(x) for x in RM40["exc_d"]], RM40["bound_d"]))
    print("   last full provincial harmonisation %s = %d days before the anchor"
          % (LAST_FULL_HARMONISATION, (ANCHOR_DATE - LAST_FULL_HARMONISATION).days))

    # ---- 4. the nowcast ---------------------------------------------------------
    print("\n[4] DELAY MODEL (seed %d, %d parameter replicates, probabilities analytic)"
          % (SEED, N_REP))
    results, table = {}, {}
    for metric in ("cases", "deaths"):
        res, rows = build(metric)
        rows, shifts = coherent_medians(rows)
        results[metric], table[metric] = res, rows
        rt, mx = routine_mean_delay(metric, res["pars"])
        mi = QCOLS.index("median")
        print("\n  %s: routine mean delay %.2f d, full mixture mean %.2f d" % (metric, rt, mx))
        print("    u0 median %.3f  (90 %% PI %.3f - %.3f)"
              % (rows[("unreported_this_week", 0)][mi],
                 rows[("unreported_this_week", 0)][0], rows[("unreported_this_week", 0)][-1]))
        print("    late +1..+4 medians %s"
              % ["%.3f" % rows[("late_report_fraction", k)][mi] for k in range(1, 5)])
        print("    still +1..+4 medians %s"
              % ["%.3f" % rows[("still_unreported_fraction", k)][mi] for k in range(1, 5)])
        print("    median-coherence shifts applied to still rows: %s"
              % ["%+.4f" % s for s in shifts])
        u0m = rows[("unreported_this_week", 0)][mi]
        cumlate = np.cumsum([rows[("late_report_fraction", k)][mi] for k in range(1, 5)])
        print("    share of the MISSING fraction recovered: +1 %.1f %%, by +2 %.1f %%, by +4 %.1f %%"
              % (100 * cumlate[0] / u0m, 100 * cumlate[1] / u0m, 100 * cumlate[3] / u0m))
        # diagnostic on the pre-2026-09-29 "true cohort" basis, for splicing
        d = simulate(metric, n=60_000,
                     pars=draw_params(metric, 60_000, np.random.default_rng(SEED + 7)),
                     denominator="true_cohort")
        print("    [diagnostic, old true-cohort denominator] u0 %.3f  s4 %.3f"
              % (float(np.median(d["u0"])), float(np.median(d["still"][3]))))

    # ---- 5. sensitivity ---------------------------------------------------------
    print("\n[5] SENSITIVITY (median u0 / s4, one block at a time, paired random stream)")
    def sens(metric, label, overrides):
        g = np.random.default_rng(SEED + 101)
        pars = draw_params(metric, 60_000, g, overrides)
        r = simulate(metric, pars=pars)
        return label, float(np.median(r["u0"])), float(np.median(r["still"][3]))
    for metric, variations in (
        ("cases", [("baseline", None),
                   ("m held at 2026-09-29 U(4.6, 7.8)", {"m": (4.6, 7.8)}),
                   ("m at 2026-09-22 U(5.0, 8.6)", {"m": (5.0, 8.6)}),
                   ("s held at 2026-09-29 U(0.74, 1.16)", {"s": (0.74, 1.16)}),
                   ("s widened to U(0.78, 1.22)", {"s": (0.78, 1.22)}),
                   ("q held at U(0.040, 0.165)", {"q": (0.040, 0.165)}),
                   ("b_h at U(42, 48) (van de Kassteele-like)", {"b_h": (42.0, 48.0)}),
                   ("b_h at U(62, 80) (longer overdue)", {"b_h": (62.0, 80.0)})]),
        ("deaths", [("baseline", None),
                    ("m_com held at U(7.9, 12.4)", {"m_com": (7.9, 12.4)}),
                    ("m_cte held at U(6.0, 8.6)", {"m_cte": (6.0, 8.6)}),
                    ("q held at U(0.075, 0.225)", {"q": (0.075, 0.225)}),
                    ("w_com held at U(0.56, 0.72)", {"w_com": (0.56, 0.72)}),
                    ("b_h at U(62, 80)", {"b_h": (62.0, 80.0)})])):
        base = None
        print("  --- %s" % metric)
        for label, ov in variations:
            lb, u0, s4 = sens(metric, label, ov)
            if base is None:
                base = (u0, s4)
                print("   %-44s %.3f        %.3f" % (lb, u0, s4))
            else:
                print("   %-44s %.3f (%+.3f) %.3f (%+.3f)"
                      % (lb, u0, u0 - base[0], s4, s4 - base[1]))

    # ---- 6. implied counts ------------------------------------------------------
    print("\n[6] IMPLIED COUNTS (context only - NOT a count forecast)")
    print("  R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ],  R_W = the Sunday-")
    print("  completed EW40 report-date total (%.1f cases / %.1f deaths)."
          % (EW40_FULL_C, EW40_FULL_D))
    mi = QCOLS.index("median")
    for metric, R in (("cases", EW40_FULL_C), ("deaths", EW40_FULL_D)):
        rows = table[metric]
        u0 = rows[("unreported_this_week", 0)][mi]
        l = [rows[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = rows[("still_unreported_fraction", 4)][mi]
        print("  %s:" % metric)
        for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
            fac = (1 - u0) + sum(l[k - 1] / G ** k for k in range(1, 5)) + s4 / G ** 5.5
            I = R / fac
            print("    G=%.2f -> eventually-reported cohort %5.0f | in EW40's own report %4.0f"
                  " | late +1..+4 %4.0f | later than +4 %3.0f"
                  % (G, I, I * (1 - u0), I * sum(l), I * s4))
    # implied cohort CFR at the central G
    def cohort(metric, R, G):
        rows = table[metric]
        u0 = rows[("unreported_this_week", 0)][mi]
        l = [rows[("late_report_fraction", k)][mi] for k in range(1, 5)]
        s4 = rows[("still_unreported_fraction", 4)][mi]
        fac = (1 - u0) + sum(l[k - 1] / G ** k for k in range(1, 5)) + s4 / G ** 5.5
        return R / fac
    for G in (G_RANGE[0], G_CENTRAL, G_RANGE[1]):
        ic = cohort("cases", EW40_FULL_C, G)
        idd = cohort("deaths", EW40_FULL_D, G)
        print("    implied cohort CFR at G=%.2f: %.1f %%" % (G, 100 * idd / ic))
    print("    series crude cumulative CFR at the anchor: %.1f %% (%d / %d)"
          % (100 * ANCHOR_DEATHS / ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_CASES))

    # ---- 7. write the CSV -------------------------------------------------------
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    header = (["forecast_date", "anchor_date", "current_week_ending", "country",
               "metric", "quantity", "horizon", "horizon_week_ending"] + QCOLS)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for metric in ("cases", "deaths"):
            rows = table[metric]
            order = ([("unreported_this_week", 0)]
                     + [("late_report_fraction", k) for k in range(1, 5)]
                     + [("still_unreported_fraction", k) for k in range(1, 5)])
            for q, k in order:
                vals = rows[(q, k)]
                w.writerow([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            CURRENT_WEEK_ENDING.isoformat(), "DRC", metric, q,
                            ("0" if k == 0 else "+%d" % k),
                            HORIZON_WEEK_ENDING[k].isoformat()]
                           + ["%.3f" % v for v in vals])
    print("\n[7] WROTE %s" % OUT_CSV)
    for m in selfcheck_csv(OUT_CSV):
        print("    " + m)
    print("\nDONE.")


if __name__ == "__main__":
    main()
