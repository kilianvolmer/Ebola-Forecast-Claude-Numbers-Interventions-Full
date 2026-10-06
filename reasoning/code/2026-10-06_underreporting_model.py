#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-10-06   |   information cutoff 2026-10-06 00:00 UTC
#
# Estimand: of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date
#           (by symptom onset for cases, by date of death for deaths), the fraction
#           EVER reported as a confirmed case / confirmed death, including reports
#           that arrive after the anchor.  Reports still pending are NOT counted as
#           underreporting here.
#           This is a PRESENT-STATE nowcast keyed to anchor_date.  It is NOT the
#           late-reporting/backfill estimate, NOT a four-week forecast of counts,
#           regime or spillover, and it has no +1..+4 horizons.
#
# Every current-outbreak figure below traces to an in-repo file:
#   data/processed/DRC_numerical_data_daily.csv            (INSP sitrep series)
#   data/processed/DRC_numerical_data_daily_metadata.json  (provenance/fallbacks)
#   data/processed/outdated_INSP_reports.csv               (supersessions)
#   data/spread-summaries/spread_summary.json              (INSP / WHO AFRO / AfricaCDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
#   data/pharma-summaries/pharma_summary.json                       "
#
# Published methods / benchmarks / external corroborations taken from the web are
# cited inline with URL and date:
#   Nishiura-type denominator correction, as implemented in epiverse-trace `cfr`
#     https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
#   Izudi J & Bajunirwe F, J Infect Public Health 2024;17(1):25-34 (PMID 37992431)
#     https://www.sciencedirect.com/science/article/pii/S1876034123003581
#   Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72  (capture-recapture)
#     https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
#   Gignoux E et al., Emerg Infect Dis 2015;21(12):2265-7
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/
#   Dalziel BD et al., PLoS Negl Trop Dis 2018;12(1):e0006161
#     https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161
#   CDC MMWR 75(35), published 10 September 2026
#     https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
#   WHO Disease Outbreak News DON618, published 25 September 2026 (NEW this run:
#     external corroboration of the in-repo series at 23 September 2026)
#     https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
#   Nishiura H et al., "R0 of Bundibugyo virus disease and the critical issue of case
#     ascertainment in the DRC", New Microbes New Infect, 7 July 2026 (background)
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#
# Output: forecasts/underreporting/2026-10-06_full.csv  (6 rows; DRC only)
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)

FORECAST_DATE = "2026-10-06"
ANCHOR = "2026-10-02"          # latest date <= cutoff with cumulative cases OR deaths
COUNTRY = "DRC"
N = 600_000
rng = np.random.default_rng(20261006)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv, row 2026-10-02: 8442 / 4080 / 2213.
# Corroborated to the unit by INSP situation report N 141 for the reporting day of
# 2 October 2026 (data/spread-summaries/spread_summary.json): "66 new confirmed cases
# ... including 22 community deaths confirmed by post-mortem swab ... alongside 16
# intra-CTE confirmed deaths (38 confirmed deaths of the day), taking the national
# cumulative total to 8,442 confirmed cases and 4,080 confirmed deaths (case fatality
# 48.3%) with 2,213 people recovered; of 323 samples analysed, 66 were positive".
# Also corroborated by DRC_numerical_data_daily_metadata.json, whose GitHub provenance
# block records latest_date 2026-10-02 with latest_value 8442 / 4080 / 2213.
C_REP, D_REP, R_REP = 8442.0, 4080.0, 2213.0

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# ONE blank-cell repair remains this run (the 2026-09-16 death cell carried as an
# override by the 2026-09-29 run has since been filled upstream with 3605 and the
# override is retired):
#   2026-08-05  both cells blank in the CSV -> INSP SitRep n 083: 4053 / 1850
OVERRIDES = {
    "2026-08-05": (4053.0, 1850.0),
}


def load_drc_series():
    """Cumulative (cases, deaths) by date, up to and including the anchor."""
    series = {}
    with open(CSV_PATH) as f:
        for row in csv.DictReader(f):
            d = row["date"]
            if d > ANCHOR:
                continue
            try:
                c = float(row["national_cumulative_confirmed_cases"])
                k = float(row["national_cumulative_confirmed_deaths"])
            except (TypeError, ValueError):
                continue
            series[d] = (c, k)
    series.update({d: v for d, v in OVERRIDES.items() if d <= ANCHOR})
    dates = sorted(series)
    cc = kk = 0.0
    for d in dates:                       # defensive monotonicity
        c, k = series[d]
        cc, kk = max(cc, c), max(kk, k)
        series[d] = (cc, kk)
    return dates, series


DATES, SERIES = load_drc_series()
assert SERIES[ANCHOR] == (C_REP, D_REP), SERIES[ANCHOR]
assert DATES[-1] == ANCHOR, "anchor must be the last dated row at or before the cutoff"

# The 2026-09-16 upstream repair is now in the file itself (cases 7475, deaths 3605).
assert SERIES["2026-09-16"] == (7475.0, 3605.0)

# Provincial reconciliation of the anchor (INSP sitrep n 141, provincial entries of
# spread_summary.json).  Bas-Uele / South Kivu / Sud Ubangi notified no confirmed case
# in the anchor week, so their cumulatives are carried from 26 September.
PROV_CASES = {"Ituri": 6370, "North Kivu": 1657, "Haut-Uele": 352, "Tshopo": 48,
              "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
PROV_DEATHS = {"Ituri": 2933, "North Kivu": 979, "Haut-Uele": 146, "Tshopo": 16,
               "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
assert sum(PROV_CASES.values()) == int(C_REP)
assert sum(PROV_DEATHS.values()) == int(D_REP)

# ----------------------------------------------------------------------------------
# 2. Anchor week (INSP reporting days 27 September - 2 October 2026, sitreps n 136-141)
#    Every daily pair below is asserted against the cumulative series, so a typo in
#    the transcription cannot survive.  The anchor moved 6 days (not 7) because the
#    previous run's anchor was 2026-09-26.
# ----------------------------------------------------------------------------------
WEEK = ["2026-09-27", "2026-09-28", "2026-09-29", "2026-09-30",
        "2026-10-01", "2026-10-02"]
NEW_CASES = [49, 55, 53, 76, 76, 66]              # sitreps n 136 - 141
COMM_DEATHS = [18, 17, 22, 28, 19, 22]            # community deaths, post-mortem swab
CTE_DEATHS = [5, 13, 6, 8, 5, 16]                 # confirmed deaths inside CTE/CT

PREV_ANCHOR = "2026-09-26"                        # last run's anchor: 8067 / 3901
assert SERIES[PREV_ANCHOR] == (8067.0, 3901.0)
assert sum(NEW_CASES) == int(C_REP - SERIES[PREV_ANCHOR][0]) == 375
assert sum(COMM_DEATHS) + sum(CTE_DEATHS) == int(D_REP - SERIES[PREV_ANCHOR][1]) == 179
for i, d in enumerate(WEEK):                      # daily reconciliation, to the unit
    prev = WEEK[i - 1] if i else PREV_ANCHOR
    assert SERIES[d][0] - SERIES[prev][0] == NEW_CASES[i], d
    assert SERIES[d][1] - SERIES[prev][1] == COMM_DEATHS[i] + CTE_DEATHS[i], d

WK_DAYS = len(WEEK)                               # 6
WK_CASES = sum(NEW_CASES)                         # 375
WK_DEATHS = sum(COMM_DEATHS) + sum(CTE_DEATHS)    # 179
RHO_FLOW = sum(COMM_DEATHS) / WK_DEATHS           # 0.7039  (0.6287 last run)
INCR_CFR = WK_DEATHS / WK_CASES                   # 0.4773  (0.5114 last run)
PM_SHARE = sum(COMM_DEATHS) / WK_CASES            # 0.3360 of new confirmations were
                                                  # confirmed only post mortem
# per-day rates, because the window is 6 days and the previous one was 7
PREV_WK_CASES, PREV_WK_DEATHS, PREV_WK_DAYS = 395, 202, 7
CASES_PER_DAY = WK_CASES / WK_DAYS                # 62.5  (56.4 last run)
DEATHS_PER_DAY = WK_DEATHS / WK_DAYS              # 29.8  (28.9 last run)

# weekly provincial increments (cases / deaths), 26 September -> 2 October
PROV_DCASES = {"Ituri": 215, "North Kivu": 134, "Haut-Uele": 21, "Tshopo": 5,
               "Bas-Uele": 0, "South Kivu": 0, "Sud Ubangi": 0}
PROV_DDEATHS = {"Ituri": 99, "North Kivu": 73, "Haut-Uele": 7, "Tshopo": 0,
                "Bas-Uele": 0, "South Kivu": 0, "Sud Ubangi": 0}
assert sum(PROV_DCASES.values()) == WK_CASES
assert sum(PROV_DDEATHS.values()) == WK_DEATHS
# the two burden provinces swapped severity profiles AGAIN
INCR_CFR_PROV = {k: PROV_DDEATHS[k] / PROV_DCASES[k]
                 for k in PROV_DCASES if PROV_DCASES[k]}

# ---- signal: laboratory throughput and test positivity (npi_summary.json) ---------
# (samples analysed, positives) per province per reporting day 27 Sep - 2 Oct.
# The provincial positive counts reconcile EXACTLY to the provincial case increments.
LAB = {
    "Ituri":      [(137, 27), (200, 36), (175, 32), (209, 43), (291, 49), (171, 28)],
    "North Kivu": [(109, 18), (140, 12), (124, 17), (230, 31), (142, 23), (116, 33)],
    "Haut-Uele":  [(21, 4), (20, 5), (21, 4), (18, 2), (8, 3), (20, 3)],
    "Tshopo":     [(1, 0), (10, 2), (6, 0), (10, 0), (11, 1), (9, 2)],
}
for k, v in LAB.items():
    assert sum(p for _, p in v) == PROV_DCASES[k], (k, sum(p for _, p in v))
# national sample totals published by INSP for the same six days
NAT_SAMPLES = [270, 380, 328, 474, 452, 323]
BASUELE_SAMPLES = [2, 10, 2, 7, 0, 7]     # 18 Bas-Uele samples of 1 Oct were pending
assert sum(NAT_SAMPLES) == sum(sum(s for s, _ in v) for v in LAB.values()) + \
    sum(BASUELE_SAMPLES) == 2227

BURDEN = ("Ituri", "North Kivu", "Haut-Uele")     # three actively transmitting provinces
POSITIVITY = {k: sum(p for _, p in LAB[k]) / sum(s for s, _ in LAB[k]) for k in BURDEN}
LAB_SAMPLES = sum(sum(s for s, _ in LAB[k]) for k in BURDEN)          # 2152
LAB_POS = sum(sum(p for _, p in LAB[k]) for k in BURDEN)              # 370
POOLED_POSITIVITY = LAB_POS / LAB_SAMPLES                             # 0.1719
CASE_WEIGHTED_POSITIVITY = sum(
    PROV_DCASES[k] / WK_CASES * POSITIVITY[k] for k in BURDEN) / \
    sum(PROV_DCASES[k] / WK_CASES for k in BURDEN)
# previous run's values, for the direction of travel (reasoning file section 8)
PREV_POOLED_POSITIVITY, PREV_CASE_W_POSITIVITY = 387 / 2796, 0.146
PREV_BURDEN_SAMPLES = 2796

# ---- signal: post-mortem capture, safe-and-dignified-burial pillar ---------------
# Ituri RESUMED transmitting its burial pillar: all six anchor-week days are measured
# (the 25-26 September blackout that drove last run's uncertainty has closed).  North
# Kivu, by contrast, published swab counts on only three of the six days.
SDB = {
    # Ituri, 27 Sep - 2 Oct, all six days
    "Ituri":      {"alerts": [87, 82, 82, 76, 92, 69],
                   "burials": [60, 58, 60, 54, 57, 49],
                   "swabs": [59, 58, 55, 55, 63, 38]},
    # North Kivu: only 29, 30 Sep and 2 Oct publish alerts AND swabs
    "North Kivu": {"alerts": [47, 45, 51], "swabs": [45, 43, 51]},
    # Haut-Uele, 28 Sep - 2 Oct
    "Haut-Uele":  {"alerts": [5, 5, 6, 6, 7], "swabs": [2, 3, 5, 5, 6]},
    # Bas-Uele, 28, 29 Sep, 1, 2 Oct
    "Bas-Uele":   {"alerts": [3, 2, 4, 3], "swabs": [2, 1, 3, 2]},
}
SWAB_RATE = {k: sum(v["swabs"]) / sum(v["alerts"]) for k, v in SDB.items()}
ITURI_BURIAL_RATE = sum(SDB["Ituri"]["burials"]) / sum(SDB["Ituri"]["alerts"])
POOLED_SWAB_2P = ((sum(SDB["Ituri"]["swabs"]) + sum(SDB["North Kivu"]["swabs"])) /
                  (sum(SDB["Ituri"]["alerts"]) + sum(SDB["North Kivu"]["alerts"])))
DEATH_WEIGHTED_SWAB = sum(
    PROV_DDEATHS[k] / WK_DEATHS * SWAB_RATE[k] for k in SWAB_RATE if k in PROV_DDEATHS)

# Conservative variant: North Kivu did publish, for 28 September, 38 safe burials out
# of 56 alerts (67.9%) with NO swab count.  Imputing that day's swab/alert ratio at
# its own burial/alert ratio -- the only measurement the pillar gave for the day --
# gives a North Kivu ratio of 177/199 and a correspondingly lower death-weighted
# figure.  This is the variant the `s` prior is anchored to, because the three days
# North Kivu DID publish were its three best days.
NK_SWAB_CONS = (sum(SDB["North Kivu"]["swabs"]) + 38) / \
               (sum(SDB["North Kivu"]["alerts"]) + 56)
SWAB_RATE_CONS = dict(SWAB_RATE, **{"North Kivu": NK_SWAB_CONS})
DEATH_WEIGHTED_SWAB_CONS = sum(
    PROV_DDEATHS[k] / WK_DEATHS * SWAB_RATE_CONS[k]
    for k in SWAB_RATE_CONS if k in PROV_DDEATHS)

# ---- signal: capture-recapture bound on the burial-alert denominator -------------
# Two partially overlapping capture streams for deaths in Ituri.  THIS RUN BOTH
# STREAMS PUBLISH ON ALL SIX ANCHOR-WEEK DAYS, and they are now the same size:
#   stream A - safe-burial pillar death alerts          : 87+82+82+76+92+69 = 488
#   stream B - community-engagement pillar death alerts : 78+94+67+85+59+106 = 489,
#              reported from only 8-9 of the province's 28 affected health zones
#              (28.6 - 32.1% completeness, context_summary.json entry 194)
# Last run B/A was 202/339 = 0.60 on four days; it is now 1.00.  A community stream
# covering a third of the zones now signals as many deaths as the province-wide burial
# pillar, so the burial-alert denominator cannot be anywhere near complete.
# The overlap m is not published, so the Chapman estimator can only be evaluated as a
# BOUND (technique: Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72,
# https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article).
CR_A = sum(SDB["Ituri"]["alerts"])                 # 488
CR_B = 78 + 94 + 67 + 85 + 59 + 106                # 489
CR_SWABS = sum(SDB["Ituri"]["swabs"])              # 328
assert (CR_A, CR_B, CR_SWABS) == (488, 489, 328)


def chapman(a, b, m):
    return (a + 1) * (b + 1) / (m + 1) - 1


CR_BOUND = {m: (chapman(CR_A, CR_B, m), CR_SWABS / chapman(CR_A, CR_B, m))
            for m in (488, 440, 390, 340, 290)}

# ---- signal: the surveillance funnel (npi_summary.json / context_summary.json) ---
ALERTS = [1812, 2621, 1971, 2688, 2402, 2493]
VERIFIED = [1779, 2539, 1971, 1556, 2393, 2492]
VALIDATED = [283, 420, 334, 425, 514, 405]
INVESTIGATED = [283, 416, 334, 407, 514, 405]
TRANSFERRED = [115, 241, 218, 213, 255, 207]
VERIF_RATE = sum(VERIFIED) / sum(ALERTS)                 # 0.910  (0.965 last run)
INVEST_RATE = sum(INVESTIGATED) / sum(VALIDATED)         # 0.991  (0.970)
TRANSFER_RATE = sum(TRANSFERRED) / sum(VALIDATED)        # 0.525  (0.495)

# contact follow-up: 27 September published a rate (75.9%) but no counts, and its
# provincial table repeats 26 September verbatim (context_summary.json entry 242), so
# only the five days with counts enter the pooled ratio.
CONTACTS_SEEN = [24717, 24206, 26089, 25277, 23876]      # 28 Sep - 2 Oct
CONTACTS_BASE = [30159, 30751, 32363, 31092, 32654]
FOLLOWUP = sum(CONTACTS_SEEN) / sum(CONTACTS_BASE)       # 0.791  (0.800)
# contacts under follow-up at the anchor per case notified in the PREVIOUS 21 DAYS
# (2026-10-02 minus 21 days = 2026-09-11), the same convention as previous runs
CASES_21D = C_REP - SERIES["2026-09-11"][0]              # 1329
CONTACTS_PER_CASE = CONTACTS_BASE[-1] / CASES_21D        # 24.6  (21.2)

ITURI_RINGS = [(23, 37), (14, 33), (19, 34), (23, 41), (18, 29), (21, 39)]
RING_RATE_ITURI = sum(a for a, _ in ITURI_RINGS) / sum(b for _, b in ITURI_RINGS)
NK_RINGS = [(30, 36), (20, 27), (12, 19), (15, 25)]      # 30 Sep, 1 Oct not published
RING_RATE_NK = sum(a for a, _ in NK_RINGS) / sum(b for _, b in NK_RINGS)
NK_COMMUNITY_ALERTS = [(259, 650), (277, 650), (256, 650), (466, 650)]
NK_ALERT_RATE = (sum(a for a, _ in NK_COMMUNITY_ALERTS) /
                 sum(b for _, b in NK_COMMUNITY_ALERTS))     # 0.484  (0.425)
# North Kivu household decontamination around confirmed cases collapsed this week
NK_HOUSEHOLD_DECON = [(6, 21), (7, 27), (3, 21), (5, 27), (10, 24), (7, 30)]
NK_HH_RATE = (sum(a for a, _ in NK_HOUSEHOLD_DECON) /
              sum(b for _, b in NK_HOUSEHOLD_DECON))         # 0.253

# ---- signal: retrospective/batch reconciliation (the backfill channel) ------------
# No new WHO weekly external situation report exists in the repository this run (the
# latest remains report 19, data as of 20 September 2026), so the WHO delta check of
# the previous run cannot be repeated.  Two independent checks are available instead:
#   (i) the daily cumulative increments equal the reported daily new counts on every
#       one of the six anchor-week days (asserted in section 2 above), so no batch
#       entered the series inside the anchor week;
#  (ii) WHO Disease Outbreak News DON618, published 25 September 2026, states 7 890
#       confirmed cases and 3 799 deaths (CFR 48.1%) as of 23 September 2026 - exactly
#       the in-repo row for 2026-09-23 - and 83.4% of contacts monitored in the
#       previous 24 hours, exactly INSP's 83.4% for the same day.  That rules out any
#       retrospective revision of the series up to 23 September as of 25 September.
#       https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
assert SERIES["2026-09-23"] == (7890.0, 3799.0)
DON618_CASES, DON618_DEATHS, DON618_FOLLOWUP = 7890, 3799, 0.834
# This is the TENTH consecutive week with no quantified batch anywhere in the series.
# The last quantified batch remains the week to 26 July (272 of 839 case additions,
# 174 of 470 death additions).

# cumulative itemisation of confirmed deaths into community / intra-CTE: the previous
# run pooled 1 305 community of 2 032 itemised deaths over 3 August - 26 September;
# the six anchor-week days add 126 of 179, all itemised.
ITEM_COMM, ITEM_TOT = 1305 + sum(COMM_DEATHS), 2032 + WK_DEATHS       # 1431 / 2211
RHO_ITEMISED = ITEM_COMM / ITEM_TOT                                   # 0.647
# WHO's cumulative share of confirmed deaths outside designated treatment facilities
# at 2 August 2026 was 55.4% (context_summary.json); the series gives 1 707 deaths on
# 2026-08-02, so a cumulative-consistent rho at the anchor is:
WHO_EARLY_SHARE, WHO_EARLY_DEATHS = 0.554, SERIES["2026-08-02"][1]    # 0.554, 1707
RHO_CUMCONSISTENT = (WHO_EARLY_SHARE * WHO_EARLY_DEATHS +
                     RHO_ITEMISED * (D_REP - WHO_EARLY_DEATHS)) / D_REP   # 0.608
WHO_WEEKLY_SHARE = 136 / 222                                          # 0.613, 14-20 Sep


# ----------------------------------------------------------------------------------
# 3. Delay-adjusted observed CFR (Nishiura-type denominator correction)
# ----------------------------------------------------------------------------------

def daily_incidence(dates, series):
    """Daily incident confirmed cases; the cumulative is linearly interpolated across
    the dates for which the repository carries no sitrep row (2026-05-15, -16, 06-12,
    -26, -28, 07-16, -28, -29)."""
    d0 = date.fromisoformat(dates[0])
    dT = date.fromisoformat(dates[-1])
    ndays = (dT - d0).days + 1
    xs = [(date.fromisoformat(d) - d0).days for d in dates]
    ys = [series[d][0] for d in dates]
    grid = np.interp(np.arange(ndays), xs, ys)
    return np.diff(np.concatenate([[0.0], grid]))


def cfr_delay_adjusted(inc, deaths, w0, mu, sd=4.0):
    """CFR_adj(T) = D(T) / sum_i c_i F(T - t_i).

    Because a majority of confirmed deaths in this outbreak are community deaths
    confirmed by post-mortem swab - case and death notified on the SAME day - F is a
    mixture: mass w0 at lag 0 plus (1 - w0) on a Gamma(mean mu, sd 4 d).  This is what
    stops the deaths that have not yet occurred or not yet been reported among recent
    cases from being read as underreporting.

    Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE
    2009;4(8):e6852 (PMID 19718434), implemented as cfr_static() in epiverse-trace
    `cfr`, whose vignette states u_t = sum_{i<=t} sum_j c_{i-j} f_j / sum_i c_i and
    cites Nishiura 2009 (re-read off source 2026-10-06:
    https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html).
    """
    from scipy.stats import gamma as _gamma
    T = len(inc)
    lag = np.arange(T)
    shape = (mu / sd) ** 2
    scale = sd ** 2 / mu
    F = w0 + (1 - w0) * _gamma.cdf(lag, shape, scale=scale)
    denom = float(np.sum(inc * F[::-1]))
    return deaths / denom, denom


INC = daily_incidence(DATES, SERIES)
CRUDE = D_REP / C_REP                                   # 0.48330

# ----------------------------------------------------------------------------------
# 4. Sampling helpers
# ----------------------------------------------------------------------------------


def trunc_norm(mean, sd, lo, hi, n=N):
    x = rng.normal(mean, sd, n)
    while True:
        bad = (x < lo) | (x > hi)
        k = int(bad.sum())
        if k == 0:
            return x
        x[bad] = rng.normal(mean, sd, k)


def beta_from_mean_q90(mean, lo90, hi90, n=N):
    """Beta with the given mean whose central 90% span matches hi90 - lo90."""
    from scipy.stats import beta as _beta
    target = hi90 - lo90
    loK, hiK = 1.0, 5000.0
    for _ in range(200):
        K = (loK + hiK) / 2
        a, b = mean * K, (1 - mean) * K
        span = _beta.ppf(0.95, a, b) - _beta.ppf(0.05, a, b)
        if span > target:
            loK = K
        else:
            hiK = K
    K = (loK + hiK) / 2
    return rng.beta(mean * K, (1 - mean) * K, n)


# ----------------------------------------------------------------------------------
# 5. Named judgement calls (every one of them a documented parameter)
# ----------------------------------------------------------------------------------
# --- (a) expected ("true") CFR of BDBV if EVERY symptomatic case were counted ------
# BENCHMARK: pooled CFR for Bundibugyo virus = 32.8% (95% CI 25.8-40.2), meta-analysis
# of 42 Ebola outbreaks in 16 countries 1976-2022 (all species pooled 60.6%; Zaire
# 66.6%; Sudan 48.5%; Tai Forest 0%).  Izudi J, Bajunirwe F, J Infect Public Health
# 2024;17(1):25-34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431.
# Supporting BDBV primaries: Kratz T et al., PLoS ONE 2015;10(6):e0129333 (2012 Isiro
# BDBV, CFR 54.8% overall but 50.0% among ETC-treated confirmed cases against 93.8%
# among community *probable* cases - the very mechanism modelled here); MacNeil A
# et al., Emerg Infect Dis 2010;16(12):1969-72 (2007 Uganda BDBV, ~25% crude across
# all putative cases).
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367

# LAMBDA - severity uplift of THIS outbreak over the pooled BDBV benchmark.
# Trajectory across runs: 1.14 -> 1.12 -> 1.11 -> 1.10 this run.
#   down: North Kivu's share of hospitalised patients managed OUTSIDE standards-
#         compliant structures fell 32.0% (26 Sep) -> 28.3% (2 Oct: 261 of 364 in
#         normed structures), its normed-bed occupancy steady at 63.0%; Ituri's beds
#         remain far from binding (37.2% occupancy, 378 patients on 2 Oct); recoveries
#         accelerated (+143 over the six days, 31 declared recovered on 2 Oct alone);
#         compassionate vaccination extended to Aketi (1 Oct) and Viadana (2 Oct) and
#         Ituri reached 731 frontline workers vaccinated by 29 Sep.
#   up:   an ERVEBO stock-out temporarily halted vaccination in ITURI on 30 September;
#         Bas-Uele's ultra-cold-chain units are non-operational with no validated
#         micro-plan and no vaccination funds; North Kivu's household decontamination
#         around confirmed cases collapsed to 25.3% (38 of 150) with IPC kits at 0;
#         IPC and safe-burial activities were suspended at Nizi for insecurity on
#         28 September and the Bunia IPC teams struck on 2 October; Africa CDC repeats
#         on every day of the week its call for increased CTE/CT capacity in North
#         Kivu, which held 21 patients in critical condition at the Beni CTE.
#   NOT used: the FALL in the incremental CFR (51.1% -> 47.7%).  The previous run
#         refused to read a RISE in the incremental CFR as a rise in severity because
#         it is driven by the post-mortem-only share of confirmations; the same
#         refusal is applied symmetrically here, so lambda moves only on the
#         case-management evidence above.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.10, 0.12, 0.85, 1.60

# --- (b) death ascertainment, bottom-up -------------------------------------------
# RHO - non-CTE (community / ordinary-facility) share of REPORTED confirmed deaths.
# Measured inputs at this anchor:
#   INSP anchor-week flow           126/179  = 0.704   (0.629 last run - the three-week
#                                                       decline has REVERSED sharply:
#                                                       0.760 -> 0.683 -> 0.612 ->
#                                                       0.629 -> 0.704)
#   INSP pooled itemisation         1431/2211 = 0.647  (0.642 last run)
#   cumulative-consistent                      = 0.608 (0.604 last run)
#   WHO week 14-20 Sep (vintage unchanged)     = 0.613
# RHO is a fixed, documented blend of the three (the same weights reproduce the
# previous run's 0.612 from its own inputs: 0.65*0.604 + 0.22*0.629 + 0.13*0.613 =
# 0.611, which is how the weights were chosen).  The cumulative-consistent value
# carries most of the weight because the estimand is cumulative to the anchor.
RHO_W_CUM, RHO_W_FLOW, RHO_W_WHO = 0.65, 0.22, 0.13
RHO_MEAN = round(RHO_W_CUM * RHO_CUMCONSISTENT + RHO_W_FLOW * RHO_FLOW +
                 RHO_W_WHO * WHO_WEEKLY_SHARE, 3)
RHO_SD, RHO_LO, RHO_HI = 0.055, 0.46, 0.82     # sd widened 0.050 -> 0.055 for the
                                               # size of the move in the flow
# WHO's definition of a "community death" is any death outside a DESIGNATED Ebola
# treatment facility - "including at home, in the community or in another (non-Ebola)
# health facility" - and about 30% of them occur in non-designated health facilities.
# INSP's "intra-CTE" category is narrower, so INSP's split is if anything a floor on
# the non-designated share.  External corroboration of the same order: CDC MMWR 75(35),
# 10 September 2026, "more than one half (59%) of confirmed Ebola deaths are occurring
# outside an Ebola treatment unit" as of 21 August 2026.

# A - capture probability of a death INSIDE a CTE: near-complete (confirmed inpatients
# with recorded outcomes).  Unchanged across runs.
A_MEAN, A_LO90, A_HI90 = 0.97, 0.92, 0.997

# S - capture probability of a death in the non-CTE stream (alert raised -> burial team
# reaches the body -> post-mortem swab -> test).  Observed this week:
#   Ituri      328/488 = 0.672 swab/alert on ALL SIX days (0.698 on five days last
#              run); burial/alert 338/488 = 0.693 (0.727); 27+19+19+15+10 explicit
#              swab failures, at Mandima for lack of inputs and of teams and elsewhere
#              for refusal by families; resistance at Bambu, Rwampara, Mangala and
#              Fataki; burial teams without transport at Kilo, Nia-Nia, Mandima, Damas
#              and Fataki; IPC/burial suspended at Nizi for insecurity on 28 September
#   North Kivu 139/143 = 0.972 but on only THREE of six days; on 28 September it
#              completed 38 safe burials out of 56 alerts (67.9%) and published no
#              swab count at all -> conservative variant 177/199 = 0.889
#   Haut-Uele  21/29 = 0.724 on five days (7/7 on two days last run); two failures at
#              Boma Mangbetu and one at Isiro for community resistance; only four of
#              seven health zones report
#   Bas-Uele   8/12 = 0.667; failures at Poko, Koteli and in the Triangle health area
#              of Buta; strong resistance to swabbing in the Bomea health area
#   death-weighted across provinces  0.796 (observed)  /  0.763 (conservative NK)
#   two-province pooled              0.740 (0.814 last run)
#   WHO week to 20 Sep (vintage unchanged): 1 176 safe burials after 1 359 death
#              alerts (86.5%), Fataki failing 53.7%, Mandima 4.3%
# S is anchored to the CONSERVATIVE death-weighted ratio minus the same margin the
# previous run applied for the fact that every one of these ratios is conditioned on
# an alert having been raised at all (section 4.3 / the Chapman bound above).
S_MARGIN = 0.013                       # same margin as the 2026-09-29 run (0.789->0.775)
S_MEAN = round(DEATH_WEIGHTED_SWAB_CONS - S_MARGIN, 3)
S_LO90, S_HI90 = 0.575, 0.885          # widened downwards from 0.605-0.900 because the
                                       # Chapman bound is materially more adverse now
                                       # (stream B has grown to the size of stream A
                                       # while covering ~32% of Ituri's health zones)

# KAPPA - residual permanent loss not captured by (rho, a, s): the pre-detection period
# (cluster from 1 April 2026, health signal 5 May, notification 8 May, confirmation
# 14-15 May; a retrospective review at Mongbwalu surfaced 45 previously unnotified
# community deaths) and deaths epidemiologically linked but never laboratory-confirmed
# and so excluded from the confirmed count.  This is a FIXED deficit, so it is diluted
# arithmetically by the growth of the cumulative death count since the previous anchor.
KAPPA_PREV, KAPPA_PREV_DEATHS = 0.966, 3901.0
KAPPA_MEAN = round(1.0 - (1.0 - KAPPA_PREV) * KAPPA_PREV_DEATHS / D_REP, 3)
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0

# --- (c) case ascertainment, strand 2: surveillance-funnel prior -------------------
# 0.580 -> 0.565.
#   WORSE, and this is the dominant movement of the week: the TESTING NET NARROWED
#     SHARPLY while transmission did not.  Samples analysed in the three actively
#     transmitting provinces fell 2 796 -> 2 152 (-23.0%) while pooled positivity rose
#     13.8% -> 17.2% and the case-weighted figure 14.6% -> 17.1%; Ituri 16.5% -> 18.2%
#     on 19% fewer samples and North Kivu 9.8% -> 15.6% on 30% fewer samples.  The
#     system confirmed MORE cases per day (62.5 v 56.4) from FEWER tests, i.e. it is
#     testing a more selected, sicker population - exactly the signature of a net that
#     has stopped reaching mild and moderate illness.  Africa CDC itself lists high
#     laboratory positivity among its operational risks, reading it as "testing is
#     reaching only a fraction of the infections occurring and the epidemiological
#     picture understates transmission" (context_summary.json entry 265).
#   also worse: post-mortem-only confirmations 32.2% -> 33.6%; INSP alert verification
#     96.5% -> 91.0% (1 556 of 2 688 = 57.9% on 30 September, the lowest of the
#     series); contact follow-up 80.0% -> 79.1% with North Kivu at 60.2% on 2 October;
#     Ituri's community-engagement pillar still reporting from 8-9 of 28 affected
#     health zones (28.6-32.1%); two confirmed cases still absconded at Mangobo on
#     27-29 September; a validated live alert refused transfer at the Mankoko 2 control
#     point (Mambasa) on 2 October; a NEW health zone affected (Alimbongo, North Kivu)
#     after weeks with none; North Kivu household decontamination at 25.3%.
#   BETTER: transfer of validated suspects to a CT/CTE 49.5% -> 52.5%; investigation of
#     validated suspects 96.9% -> 99.1%; Ituri IPC ring opening 44.3% -> 55.4%; North
#     Kivu community-alert notification 42.5% -> 48.4%; contacts under follow-up per
#     case notified in the previous 21 days 21.2 -> 24.6 (partly mechanical - the
#     21-day case count fell 1 463 -> 1 329); Ituri's burial pillar resumed reporting.
# External anchors for the LEVEL (all population-level, cited in the reasoning file):
#   CDC MMWR 75(35), 10 Sep 2026 - 10.6 contacts identified per confirmed case against
#     a target of >=20, and only 15-20% of newly confirmed cases previously known as
#     contacts, i.e. most cases arise outside known transmission chains;
#   Polonsky JA et al. EID 2021 (DRC 2018-20): 99% of case-patients with any contact
#     traced but only 48-49% of those with infected contacts;
#   Gignoux E et al. EID 2015 (Montserrado 2014): reporting ~0.26 (0.20-0.37);
#   Dalziel BD et al. PLoS NTD 2018 (6 491 Sierra Leone community burials): 0.27-0.68
#     in Oct 2014 rising to >=0.83 by Mar 2015 - reporting improves last at the
#     periphery, exactly the gradient seen here;
#   Meltzer MI et al. MMWR Suppl 2014: bed-occupancy correction factor 2.5 (0.40);
#   Nishiura H et al., New Microbes New Infect, 7 July 2026 - for THIS outbreak,
#     "the actual incidence is substantially greater than reported count".
STRAND2_MEAN, STRAND2_LO90, STRAND2_HI90 = 0.565, 0.300, 0.800
W_STRAND1 = 0.65          # weight on the outbreak's own CFR-deconvolution signal

# --- (d) backfill credit: current gap -> PERMANENT undercount ----------------------
# A case sitting in a provincial database today and reconciled next week is late
# reporting, not a permanent miss, so a share BETA of the currently-missing stock is
# credited back.  Batch reconciliation has now been absent for TEN consecutive weeks.
# Mechanically: averaging the batch flow over eleven weeks (272, 0, 0, 2, 2, 0, 0, 0,
# 0, 0, 0 cases) gives ~25 cases/week; with a 2-3 week reconciliation lag the pending
# stock is ~50-75 against a missing stock of 8 442/0.58 - 8 442 ~ 6 100, i.e. a
# mechanical beta ~ 0.008-0.012.  BETA is held well above that because the flow is
# demonstrably lumpy (the 22 July Ituri/North Kivu database integration moved cases
# 2 536 -> 2 905 and deaths 1 033 -> 1 269 in a single day) and because end-of-outbreak
# retrospective review has recovered cases in this very outbreak (45 unnotified
# community deaths at Mongbwalu).  0.066 -> 0.063 for a tenth independent week.
# BETA for deaths is set EQUAL to BETA for cases by judgement rather than read off
# WHO's retrospective death additions, because INSP shows part of the death backfill is
# deaths of ALREADY-COUNTED cases attached retrospectively - outcome ascertainment,
# not recovered undercount (uncertainty 8.4 of the reasoning file).
BETA_MEAN, BETA_LO90, BETA_HI90 = 0.063, 0.016, 0.185

# w0 of the delay adjustment is set to rho, the non-CTE share of confirmed deaths
CFR_ADJ, DENOM = cfr_delay_adjusted(INC, D_REP, w0=RHO_MEAN, mu=6.0)
SENS_CFR = {
    "w0=0.78, mu=4": cfr_delay_adjusted(INC, D_REP, 0.78, 4.0)[0],
    f"w0={RHO_MEAN}, mu=6": CFR_ADJ,
    "w0=0.48, mu=9": cfr_delay_adjusted(INC, D_REP, 0.48, 9.0)[0],
}

# ----------------------------------------------------------------------------------
# 6. Monte Carlo
# ----------------------------------------------------------------------------------
cfr_true = trunc_norm(CFR_BENCH_MEAN, CFR_BENCH_SD, 0.15, 0.60) * \
    trunc_norm(LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI)
cfr_obs = trunc_norm(CFR_ADJ, 0.025, 0.42, 0.60)

rho = trunc_norm(RHO_MEAN, RHO_SD, RHO_LO, RHO_HI)
a = beta_from_mean_q90(A_MEAN, A_LO90, A_HI90)
s = beta_from_mean_q90(S_MEAN, S_LO90, S_HI90)
kappa = trunc_norm(KAPPA_MEAN, KAPPA_SD, KAPPA_LO, KAPPA_HI)

# reported non-CTE deaths = s * T_n and reported CTE deaths = a * T_c, so the observed
# split rho implies a TRUE ratio R = T_n/T_c = rho*a / ((1-rho)*s)
R = rho * a / ((1.0 - rho) * s)
q_gap = kappa * (a + s * R) / (1.0 + R)
q_gap = np.clip(q_gap, 1e-6, 1.0)

# CFR deconvolution: CFR_obs_adj = CFR_true * (q/p)  =>  p/q = CFR_true / CFR_obs_adj,
# capped at 1 because a death must first be a case and post-mortem swabbing is the
# principal death-capture route, so cases cannot be better ascertained than deaths.
ratio = np.clip(cfr_true / cfr_obs, 0.0, 1.0)
p_cfr = np.clip(q_gap * ratio, 1e-6, 1.0)

strand2 = beta_from_mean_q90(STRAND2_MEAN, STRAND2_LO90, STRAND2_HI90)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + (1 - W_STRAND1) * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)          # cases cannot beat deaths (see cap above)

beta = beta_from_mean_q90(BETA_MEAN, BETA_LO90, BETA_HI90)
p = p_gap + beta * (1.0 - p_gap)          # PERMANENT case reporting rate
q = q_gap + beta * (1.0 - q_gap)          # PERMANENT death reporting rate
p = np.clip(p, 1e-6, 1.0)
q = np.clip(q, 1e-6, 1.0)

# ----------------------------------------------------------------------------------
# 7. Quantiles -> CSV (3 quantities x 2 metrics = 6 rows)
# ----------------------------------------------------------------------------------
LABELS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
PROBS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
         0.50,
         0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + LABELS


def rows_for(metric, sample):
    """reporting_rate quantiles are rounded FIRST; the other two quantities are the
    monotone transforms of those rounded values, so the published rows are coherent at
    the published precision.  Both transforms are decreasing, so the bounds swap."""
    r = [round(float(v), 3) for v in np.quantile(sample, PROBS)]
    r = list(np.maximum.accumulate(r))                      # rounding-safe ordering
    ur = [round(1.0 - v, 3) for v in reversed(r)]
    uf = [round(1.0 / v, 2) for v in reversed(r)]
    return [
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "reporting_rate"] +
        [f"{v:.3f}" for v in r],
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "underreporting_rate"] +
        [f"{v:.3f}" for v in ur],
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "underreporting_factor"] +
        [f"{v:.2f}" for v in uf],
    ]


ROWS = rows_for("cases", p) + rows_for("deaths", q)

OUT = f"forecasts/underreporting/{FORECAST_DATE}_full.csv"
i = 1
while os.path.exists(OUT):
    i += 1
    OUT = f"forecasts/underreporting/{FORECAST_DATE}_full_v{i}.csv"
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(ROWS)

# ----------------------------------------------------------------------------------
# 8. Self-check
# ----------------------------------------------------------------------------------
fails = []
assert len(ROWS) == 6, "must be 6 rows"
by = {}
for row in ROWS:
    vals = [float(x) for x in row[5:]]
    by[(row[3], row[4])] = vals
    if vals != sorted(vals):
        fails.append(f"{row[3]}/{row[4]}: not ascending")
    if row[4] == "reporting_rate" and not all(0 < v <= 1 for v in vals):
        fails.append(f"{row[3]}/reporting_rate outside (0,1]")
    if row[4] == "underreporting_rate" and not all(0 <= v < 1 for v in vals):
        fails.append(f"{row[3]}/underreporting_rate outside [0,1)")
    if row[4] == "underreporting_factor" and not all(v >= 1 for v in vals):
        fails.append(f"{row[3]}/underreporting_factor below 1")
    if row[1] != ANCHOR or row[2] != COUNTRY or row[0] != FORECAST_DATE:
        fails.append(f"{row[3]}/{row[4]}: wrong key columns")
for m in ("cases", "deaths"):
    r = by[(m, "reporting_rate")]
    ur = by[(m, "underreporting_rate")]
    uf = by[(m, "underreporting_factor")]
    for k in range(19):
        if abs(ur[k] - (1.0 - r[18 - k])) > 5e-4:
            fails.append(f"{m}: underreporting_rate[{LABELS[k]}] incoherent")
        if abs(uf[k] - 1.0 / r[18 - k]) > 5e-3:
            fails.append(f"{m}: underreporting_factor[{LABELS[k]}] incoherent")

med_p, med_q = by[("cases", "reporting_rate")][9], by[("deaths", "reporting_rate")][9]

print("=" * 86)
print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {ANCHOR}  DRC")
print("=" * 86)
print(f"anchor counts                  : {C_REP:,.0f} confirmed cases / "
      f"{D_REP:,.0f} confirmed deaths / {R_REP:,.0f} recovered")
print(f"crude confirmed CFR            : {CRUDE:.4f}")
print(f"delay-adjusted CFR (w0={RHO_MEAN}, mu=6): {CFR_ADJ:.4f}  "
      f"(effective denominator {DENOM:,.0f} = {DENOM / C_REP:.1%} of reported cases)")
print("  sensitivity                  : " +
      ", ".join(f"{k} -> {v:.4f}" for k, v in SENS_CFR.items()))
print(f"anchor week 27 Sep - 2 Oct ({WK_DAYS} d): {WK_CASES} cases "
      f"({CASES_PER_DAY:.1f}/d v {PREV_WK_CASES / PREV_WK_DAYS:.1f}/d), "
      f"{WK_DEATHS} deaths ({DEATHS_PER_DAY:.1f}/d v "
      f"{PREV_WK_DEATHS / PREV_WK_DAYS:.1f}/d); incremental CFR {INCR_CFR:.3f}")
print(f"  community share of the week's deaths : {RHO_FLOW:.3f}   "
      f"(pooled itemised {RHO_ITEMISED:.3f}; cumulative-consistent "
      f"{RHO_CUMCONSISTENT:.3f}; WHO wk {WHO_WEEKLY_SHARE:.3f}) -> rho {RHO_MEAN}")
print(f"  post-mortem-only confirmations       : {PM_SHARE:.3f} of new confirmations")
print(f"  provincial incremental CFR           : " +
      ", ".join(f"{k} {v:.3f}" for k, v in INCR_CFR_PROV.items()))
print(f"  positivity (burden provinces)        : " +
      ", ".join(f"{k} {v:.3f}" for k, v in POSITIVITY.items()) +
      f"; pooled {POOLED_POSITIVITY:.3f} on {LAB_SAMPLES:,} samples "
      f"(was {PREV_POOLED_POSITIVITY:.3f} on {PREV_BURDEN_SAMPLES:,}); "
      f"case-weighted {CASE_WEIGHTED_POSITIVITY:.3f}")
print(f"  swab/alert Ituri {SWAB_RATE['Ituri']:.3f} (burial/alert "
      f"{ITURI_BURIAL_RATE:.3f}), NK {SWAB_RATE['North Kivu']:.3f} "
      f"(conservative {NK_SWAB_CONS:.3f}), HU {SWAB_RATE['Haut-Uele']:.3f}, "
      f"BU {SWAB_RATE['Bas-Uele']:.3f}")
print(f"    two-province pooled {POOLED_SWAB_2P:.3f}; death-weighted "
      f"{DEATH_WEIGHTED_SWAB:.3f} (conservative {DEATH_WEIGHTED_SWAB_CONS:.3f}) "
      f"-> s {S_MEAN}")
print(f"  Chapman bound on Ituri swab coverage (A={CR_A}, B={CR_B}, swabs={CR_SWABS}): "
      + ", ".join(f"m={m}: N={n:.0f} -> {c:.3f}" for m, (n, c) in CR_BOUND.items()))
print(f"  funnel: verification {VERIF_RATE:.3f}, investigation {INVEST_RATE:.3f}, "
      f"transfer {TRANSFER_RATE:.3f}, follow-up {FOLLOWUP:.3f}, "
      f"contacts/case(21d) {CONTACTS_PER_CASE:.1f}")
print(f"  rings Ituri {RING_RATE_ITURI:.3f}, NK {RING_RATE_NK:.3f}; "
      f"NK community alerts {NK_ALERT_RATE:.3f}; NK household decon {NK_HH_RATE:.3f}")
print(f"  kappa {KAPPA_MEAN} (fixed pre-detection deficit diluted by D 3901 -> "
      f"{D_REP:.0f})")
print("-" * 86)
for name, arr in (("CFR_true", cfr_true), ("CFR_obs_adj", cfr_obs), ("p/q", ratio),
                  ("q_gap (current)", q_gap), ("p_cfr (strand 1)", p_cfr),
                  ("strand 2", strand2), ("p_gap (current)", p_gap), ("beta", beta),
                  ("p permanent", p), ("q permanent", q)):
    lo, m5, hi = np.quantile(arr, [0.05, 0.5, 0.95])
    print(f"{name:<18} median {m5:.4f}   90% [{lo:.4f}, {hi:.4f}]")
print("-" * 86)
print("implied corrected totals (context only; the CSV reports rates and factors):")
tc = C_REP / p
td = D_REP / q
print(f"  true cases  ~ {np.median(tc):,.0f} "
      f"(90% {np.quantile(tc, 0.05):,.0f} - {np.quantile(tc, 0.95):,.0f}) "
      f"=> ~{np.median(tc) - C_REP:,.0f} never captured")
print(f"  true deaths ~ {np.median(td):,.0f} "
      f"(90% {np.quantile(td, 0.05):,.0f} - {np.quantile(td, 0.95):,.0f}) "
      f"=> ~{np.median(td) - D_REP:,.0f} never captured")
print(f"  implied corrected CFR ~ {np.median(td / tc):.4f} "
      f"(90% {np.quantile(td / tc, 0.05):.4f} - {np.quantile(td / tc, 0.95):.4f}) "
      f"against the benchmark {CFR_BENCH_MEAN * LAMBDA_MEAN:.4f}")
print("-" * 86)
print(f"cases  reporting_rate median {med_p:.3f} -> factor "
      f"{by[('cases', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('cases', 'underreporting_factor')][0]:.2f} - "
      f"{by[('cases', 'underreporting_factor')][18]:.2f})")
print(f"deaths reporting_rate median {med_q:.3f} -> factor "
      f"{by[('deaths', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('deaths', 'underreporting_factor')][0]:.2f} - "
      f"{by[('deaths', 'underreporting_factor')][18]:.2f})")
print(f"deaths are ascertained {med_q / med_p:.2f}x better than cases")
print("-" * 86)
# sensitivity of the headline to beta, the weakest link
for b in (0.0, BETA_MEAN, float(np.quantile(beta, 0.95))):
    pp = p_gap + b * (1 - p_gap)
    qq = q_gap + b * (1 - q_gap)
    print(f"  beta={b:.3f} -> cases factor {1 / np.median(pp):.2f}, "
          f"deaths factor {1 / np.median(qq):.2f}")
print("-" * 86)
print("SELF-CHECK:", "PASS - " + str(len(ROWS)) + " rows" if not fails
      else "FAIL\n  " + "\n  ".join(fails))
print("written:", OUT)
