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
#   data/processed/DRC_numerical_data_daily.csv           (INSP sitrep series)
#   data/processed/DRC_numerical_data_daily_metadata.json (provenance/fallbacks)
#   data/spread-summaries/spread_summary.json             (INSP / WHO AFRO / Africa CDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
#   data/pharma-summaries/pharma_summary.json                       "
#
# Published methods and benchmarks taken from the literature are cited inline:
#   Nishiura-type denominator correction, as implemented in epiverse-trace `cfr`
#     https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
#   Izudi J & Bajunirwe F, J Infect Public Health 2024;17(1):25-34 (PMID 37992431)
#     https://www.sciencedirect.com/science/article/pii/S1876034123003581
#   NEW THIS RUN - ascertainment-ADJUSTED BDBV CFR benchmark:
#     "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda,
#      2007", Emerg Infect Dis 2026;32(10), early release published 16 September 2026
#     https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article
#   NEW THIS RUN - ascertainment context for THIS outbreak (background only):
#     Fujiwara S, Nishiura H, "R0 of Bundibugyo virus disease and the critical issue of
#     case ascertainment in the DRC", New Microbes New Infect, 7 July 2026
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#   Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72 (capture-recapture)
#     https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
#   CDC MMWR 75(35), 10 September 2026 (external corroboration only)
#     https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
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
# data/processed/DRC_numerical_data_daily.csv, row 2026-10-02: 8442 / 4080.
# Corroborated to the unit by INSP situation report N deg 141 for the reporting day of
# 2 October 2026 (data/spread-summaries/spread_summary.json): "66 new confirmed cases
# ... including 22 community deaths confirmed by post-mortem swab ... alongside 16
# intra-CTE confirmed deaths (38 confirmed deaths of the day), taking the national
# cumulative total to 8,442 confirmed cases and 4,080 confirmed deaths (case fatality
# 48.3%) with 2,213 people recovered".
C_REP, D_REP = 8442.0, 4080.0

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# Two blank-cell repairs only, both from the same INSP sitrep series (carried forward
# from the 2026-09-29 run; no new blank cells appear in 27 Sep - 2 Oct):
#   2026-08-05  both cells blank in the CSV        -> SitRep n deg 083: 4053 / 1850
#   2026-09-16  cases 7475 present, deaths blank   -> SitRep n deg 125: 3605
#               (3639 on 17 Sep minus the 34 deaths reported for 17 Sep)
OVERRIDES = {
    "2026-08-05": (4053.0, 1850.0),
    "2026-09-16": (7475.0, 3605.0),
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
assert DATES[-1] == ANCHOR, DATES[-1]          # anchor IS the last dated row
assert SERIES[ANCHOR] == (C_REP, D_REP), SERIES[ANCHOR]

# Provincial reconciliation of the anchor (INSP sitrep n deg 141 and the provincial
# entries of spread_summary.json).  Bas-Uele / South Kivu / Sud Ubangi notified no
# confirmed case or death in the anchor week, so their 26 September values stand.
PROV_CASES = {"Ituri": 6370, "North Kivu": 1657, "Haut-Uele": 352, "Tshopo": 48,
              "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
PROV_DEATHS = {"Ituri": 2933, "North Kivu": 979, "Haut-Uele": 146, "Tshopo": 16,
               "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
assert sum(PROV_CASES.values()) == int(C_REP)
assert sum(PROV_DEATHS.values()) == int(D_REP)

# ----------------------------------------------------------------------------------
# 2. Anchor week (INSP reporting days 27 September - 2 October 2026, sitreps 136-141)
#    SIX reporting days, not seven: the previous anchor was 2026-09-26, so the window
#    since it is 27 Sep - 2 Oct.  Every rate below is therefore computed per day or as
#    a ratio, never as a raw weekly total compared with a 7-day total.
#    Every daily pair is asserted against the cumulative series, so a typo in the
#    transcription cannot survive.
# ----------------------------------------------------------------------------------
WEEK = ["2026-09-27", "2026-09-28", "2026-09-29", "2026-09-30",
        "2026-10-01", "2026-10-02"]
NEW_CASES = [49, 55, 53, 76, 76, 66]              # sitreps n deg 136 - 141
COMM_DEATHS = [18, 17, 22, 28, 19, 22]            # community deaths, post-mortem swab
CTE_DEATHS = [5, 13, 6, 8, 5, 16]                 # confirmed deaths inside CTE/CT

PREV_ANCHOR = "2026-09-26"                        # last week's anchor: 8067 / 3901
assert SERIES[PREV_ANCHOR] == (8067.0, 3901.0)
assert sum(NEW_CASES) == int(C_REP - SERIES[PREV_ANCHOR][0]) == 375
assert sum(COMM_DEATHS) + sum(CTE_DEATHS) == int(D_REP - SERIES[PREV_ANCHOR][1]) == 179
for i, d in enumerate(WEEK):                      # daily reconciliation, to the unit
    prev = WEEK[i - 1] if i else PREV_ANCHOR
    assert SERIES[d][0] - SERIES[prev][0] == NEW_CASES[i], d
    assert SERIES[d][1] - SERIES[prev][1] == COMM_DEATHS[i] + CTE_DEATHS[i], d

NDAYS = len(WEEK)                                 # 6
WK_CASES = sum(NEW_CASES)                         # 375
WK_DEATHS = sum(COMM_DEATHS) + sum(CTE_DEATHS)    # 179
RHO_FLOW = sum(COMM_DEATHS) / WK_DEATHS           # 0.7039  <- UP from 0.629
INCR_CFR = WK_DEATHS / WK_CASES                   # 0.4773
PM_SHARE = sum(COMM_DEATHS) / WK_CASES            # 0.3360 of new confirmations were
#                                                   people confirmed only after death
# per-day comparison with the previous (7-day) window, which is the like-for-like one
PREV_WK_CASES, PREV_WK_DEATHS, PREV_WK_DAYS = 395, 202, 7
CASES_PER_DAY, PREV_CASES_PER_DAY = WK_CASES / NDAYS, PREV_WK_CASES / PREV_WK_DAYS
DEATHS_PER_DAY, PREV_DEATHS_PER_DAY = WK_DEATHS / NDAYS, PREV_WK_DEATHS / PREV_WK_DAYS

# ---- signal: laboratory throughput and test positivity (npi_summary.json, entry 5;
#      corroborated by context_summary.json entry 265) -------------------------------
# (samples, positives) per province per reporting day, 27 Sep - 2 Oct
LAB = {
    "Ituri":      [(137, 27), (200, 36), (175, 32), (209, 43), (291, 49), (171, 28)],
    "North Kivu": [(109, 18), (140, 12), (124, 17), (230, 31), (142, 23), (116, 33)],
    "Haut-Uele":  [(21, 4), (20, 5), (21, 4), (18, 2), (8, 3), (20, 3)],
}
POSITIVITY = {k: sum(p for _, p in v) / sum(s for s, _ in v) for k, v in LAB.items()}
LAB_SAMPLES = sum(sum(s for s, _ in v) for v in LAB.values())      # 2152 over 6 days
LAB_POS = sum(sum(p for _, p in v) for v in LAB.values())          # 370
POOLED_POSITIVITY = LAB_POS / LAB_SAMPLES                          # 0.172
SAMPLES_PER_DAY = LAB_SAMPLES / NDAYS                              # 358.7
PREV_SAMPLES, PREV_POS, PREV_DAYS = 2796, 387, 7                   # 2026-09-29 run
PREV_SAMPLES_PER_DAY = PREV_SAMPLES / PREV_DAYS                    # 399.4
PREV_POOLED_POSITIVITY = PREV_POS / PREV_SAMPLES                   # 0.138

# provincial weekly increments (spread_summary.json provincial entries)
PROV_DCASES = {"Ituri": 215, "North Kivu": 134, "Haut-Uele": 21, "Tshopo": 5}
PROV_DDEATHS = {"Ituri": 99, "North Kivu": 73, "Haut-Uele": 7, "Tshopo": 0}
assert sum(PROV_DCASES.values()) == WK_CASES
assert sum(PROV_DDEATHS.values()) == WK_DEATHS
for k in PROV_DCASES:
    assert PROV_CASES[k] - PROV_DCASES[k] == {"Ituri": 6155, "North Kivu": 1523,
                                              "Haut-Uele": 331, "Tshopo": 43}[k]
    assert PROV_DEATHS[k] - PROV_DDEATHS[k] == {"Ituri": 2834, "North Kivu": 906,
                                                "Haut-Uele": 139, "Tshopo": 16}[k]

CASE_WEIGHTED_POSITIVITY = sum(
    POSITIVITY[k] * PROV_DCASES[k] for k in POSITIVITY) / sum(
    PROV_DCASES[k] for k in POSITIVITY)                            # 0.173

# ---- signal: post-mortem capture, safe-and-dignified-burial pillar ---------------
# (alerts, swabs, burials) per reporting day, from npi_summary.json.
# Ituri (entry 4) reported all six days - the 25/26 Sep blackout of the previous run
# has closed.  North Kivu (entry 70) published a swab/alert pair on only three of the
# six days (29, 30 Sep, 2 Oct).  Haut-Uele (entry 119) on five (28 Sep - 2 Oct).
SDB = {
    "Ituri": {"alerts": [87, 82, 82, 76, 92, 69],
              "swabs":  [59, 58, 55, 55, 63, 38],
              "burials": [60, 58, 60, 54, 57, 49]},
    "North Kivu": {"alerts": [47, 45, 51], "swabs": [45, 43, 51],
                   "burials": [61, 33, 51]},
    "Haut-Uele": {"alerts": [5, 5, 6, 6, 7], "swabs": [2, 3, 5, 5, 6],
                  "burials": [2, 3, 5, 5, 6]},
    "Bas-Uele": {"alerts": [3, 2, 4, 3], "swabs": [2, 1, 3, 2],
                 "burials": [0, 0, 0, 0]},
}
SWAB_RATE = {k: sum(v["swabs"]) / sum(v["alerts"]) for k, v in SDB.items()}
ITURI_BURIAL_RATE = sum(SDB["Ituri"]["burials"]) / sum(SDB["Ituri"]["alerts"])
POOLED_SWAB_2P = ((sum(SDB["Ituri"]["swabs"]) + sum(SDB["North Kivu"]["swabs"])) /
                  (sum(SDB["Ituri"]["alerts"]) + sum(SDB["North Kivu"]["alerts"])))
DEATH_WEIGHTED_SWAB = sum(
    SWAB_RATE[k] * PROV_DDEATHS[k] for k in ("Ituri", "North Kivu", "Haut-Uele")
) / sum(PROV_DDEATHS[k] for k in ("Ituri", "North Kivu", "Haut-Uele"))

# ---- signal: capture-recapture bound on the burial-alert denominator -------------
# Two partially overlapping capture streams for deaths in Ituri, over the SIX days of
# the anchor week for which both pillars published:
#   stream A - safe-burial pillar death alerts          : 87+82+82+76+92+69 = 488
#   stream B - community-engagement pillar death alerts :  78+94+67+85+59+106 = 489,
#              reported from only 8 - 9 of the province's 28 health zones (28.6-32.1%)
# LAST WEEK stream B was 0.60 x stream A; it is now 1.00 x stream A while covering a
# third of the zones, so the burial pillar's own alert denominator is demonstrably
# incomplete and the bound below is materially tighter than it was.
# The overlap m is not published, so a Chapman estimator can only be evaluated as a
# bound (technique: Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72).
CR_A = sum(SDB["Ituri"]["alerts"])                 # 488
CR_B = 78 + 94 + 67 + 85 + 59 + 106                # 489
CR_SWABS = sum(SDB["Ituri"]["swabs"])              # 328
assert CR_A == 488 and CR_B == 489 and CR_SWABS == 328


def chapman(a, b, m):
    return (a + 1) * (b + 1) / (m + 1) - 1


CR_BOUND = {m: (chapman(CR_A, CR_B, m), CR_SWABS / chapman(CR_A, CR_B, m))
            for m in (488, 450, 400, 350, 300)}

# ---- signal: the surveillance funnel (npi_summary.json entry 0, context entries
#      18/209/215/242) ------------------------------------------------------------
ALERTS = [1812, 2621, 1971, 2688, 2402, 2493]
VERIFIED = [1779, 2539, 1971, 1556, 2393, 2492]
VALIDATED = [283, 420, 334, 425, 514, 405]
INVESTIGATED = [283, 416, 334, 407, 514, 405]
TRANSFERRED = [115, 241, 218, 213, 255, 207]
VERIF_RATE = sum(VERIFIED) / sum(ALERTS)                 # 0.910  (0.965 last week)
INVEST_RATE = sum(INVESTIGATED) / sum(VALIDATED)         # 0.991  (0.970)
TRANSFER_RATE = sum(TRANSFERRED) / sum(VALIDATED)        # 0.525  (0.495)

# contact follow-up: INSP published numerator/denominator on five of the six days
# (27 Sep gives only a rate, 75.9%, and its provincial table is irreconcilable -
# context_summary.json entry 242)
CONTACTS_SEEN = [24717, 24206, 26089, 25277, 23876]
CONTACTS_BASE = [30159, 30751, 32363, 31092, 32654]
FOLLOWUP = sum(CONTACTS_SEEN) / sum(CONTACTS_BASE)       # 0.791  (0.800 last week)
FOLLOWUP_ANCHOR_DAY = CONTACTS_SEEN[-1] / CONTACTS_BASE[-1]        # 0.731
# contacts under follow-up at the anchor per case notified in the PREVIOUS 21 DAYS
# (2026-10-02 minus 21 days = 2026-09-11), same convention as previous runs
CASES_21D = C_REP - SERIES["2026-09-11"][0]
CONTACTS_PER_CASE = CONTACTS_BASE[-1] / CASES_21D        # 24.6  (21.2 last week)

ITURI_RINGS = [(23, 37), (14, 33), (19, 34), (23, 41), (18, 29), (21, 39)]
RING_RATE_ITURI = sum(a for a, _ in ITURI_RINGS) / sum(b for _, b in ITURI_RINGS)
NK_RINGS = [(30, 36), (20, 27), (12, 19), (15, 21), (16, 18), (15, 25)]
RING_RATE_NK = sum(a for a, _ in NK_RINGS) / sum(b for _, b in NK_RINGS)
# North Kivu community-alert notification: published on four of six days, all against
# the 650-alert expectation that replaced the old 450 expectation on 25 September
NK_COMMUNITY_ALERTS = [(259, 650), (277, 650), (256, 650), (466, 650)]
NK_ALERT_RATE = (sum(a for a, _ in NK_COMMUNITY_ALERTS) /
                 sum(b for _, b in NK_COMMUNITY_ALERTS))   # 0.484

# ---- signal: retrospective/batch reconciliation (the backfill channel) ------------
# The per-day assertions in section 2 already show that every one of the six daily
# cumulative increments equals the day's REPORTED new confirmations exactly: nothing
# was added retrospectively anywhere in the anchor week.  That is a TENTH consecutive
# week with the batch channel shut.  WHO published no external situation report after
# report 19 (data as of 20 September) inside the cutoff, so report 19's deltas remain
# the last independent corroboration and are re-asserted here.
assert SERIES["2026-09-20"][0] - SERIES["2026-09-13"][0] == 475
assert SERIES["2026-09-20"][1] - SERIES["2026-09-13"][1] == 222
WHO_WK_COMMUNITY, WHO_WK_FACILITY = 136, 86        # WHO report 19, 14 - 20 September
INSP_1420_COMM = [26, 16, 18, 16, 25, 13, 22]
INSP_1420_CTE = [9, 16, 10, 18, 12, 10, 11]
assert sum(INSP_1420_COMM) == WHO_WK_COMMUNITY
assert sum(INSP_1420_CTE) == WHO_WK_FACILITY

# external corroboration of the SERIES itself (web, cited in the reasoning file):
#   AP/Philadelphia Inquirer, 2 October 2026 - "4,018 deaths among 8,300 confirmed
#   cases", i.e. exactly the in-repo row for 2026-09-30;
#   Outbreak News Today, 1 October 2026 - "8,376 cumulative confirmed cases and 4,042
#   deaths", exactly the in-repo row for 2026-10-01;
#   WHO Disease Outbreak News 2026-DON617 (data as of 7 September 2026) - 6,757
#   confirmed cases in DRC, exactly the in-repo row for 2026-09-07.
for d, c, k in (("2026-09-30", 8300.0, 4018.0), ("2026-10-01", 8376.0, 4042.0)):
    assert SERIES[d] == (c, k), d
assert SERIES["2026-09-07"][0] == 6757.0


# ----------------------------------------------------------------------------------
# 3. Delay-adjusted observed CFR (Nishiura-type denominator correction)
# ----------------------------------------------------------------------------------

def daily_incidence(dates, series):
    """Daily incident confirmed cases; the cumulative is linearly interpolated across
    the dates for which the repository carries no sitrep row."""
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
    stops deaths that have not yet occurred or not yet been reported among recent
    cases from being read as underreporting.

    Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE
    2009;4(8):e6852 (PMID 19718434), implemented as cfr_static() in epiverse-trace
    `cfr`, whose vignette states u_t = sum_{i<=t} sum_j c_{i-j} f_j / sum_i c_i.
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
# TWO benchmarks are now blended, where the previous runs used only the first.
#
# B1  Pooled CFR for Bundibugyo virus = 32.8% (95% CI 25.8-40.2), meta-analysis of 42
#     Ebola outbreaks in 16 countries 1976-2022 (all species pooled 60.6%; Zaire 66.6%;
#     Sudan 48.5%; Tai Forest 0%).  Izudi J, Bajunirwe F, J Infect Public Health
#     2024;17(1):25-34, PMID 37992431.  Computed over historically REPORTED cases, so
#     it is itself conditioned on ascertainment.
# B2  NEW: ascertainment-ADJUSTED CFR for BDBV, Uganda 2007 = 31.4%
#     (95% CrI 21.8-42.8) pre-intervention and 25.1% (16.3-34.6) post-intervention,
#     from a Bayesian reconstruction that assumed complete death reporting and
#     allowed for missed non-fatal cases (~15% of cases missed).  Emerg Infect Dis
#     2026;32(10), early release 16 September 2026.  This is conceptually exactly the
#     CFR_true wanted here - a CFR among ALL cases, not among reported ones - and it
#     is BDBV-specific, so it is given real weight.  The pre-intervention value is
#     used as the central one; the post-intervention 25.1% is carried only as a
#     left-tail scenario in the reasoning file, since the DRC 2026 response is far
#     from the post-intervention state of a 2007 district outbreak.
# Precision-weighted blend of B1 (sd 0.0367) and B2-pre (sd (0.428-0.218)/3.92 =
# 0.0536) gives 0.3235.  The blended SD is NOT shrunk to the precision-weighted
# 0.0303, because the two benchmarks are not independent draws on the same quantity;
# it is held at 0.035, between the two inputs.
CFR_B1_MEAN, CFR_B1_SD = 0.328, 0.0367
CFR_B2_MEAN, CFR_B2_SD = 0.314, 0.0536
_w1, _w2 = 1.0 / CFR_B1_SD ** 2, 1.0 / CFR_B2_SD ** 2
CFR_BENCH_MEAN = (CFR_B1_MEAN * _w1 + CFR_B2_MEAN * _w2) / (_w1 + _w2)   # 0.3235
CFR_BENCH_SD = 0.035
# Supporting BDBV primaries (background): Kratz T et al., PLoS ONE 2015;10(6):e0129333
# (2012 Isiro BDBV, CFR 54.8% overall but 50.0% among ETC-treated confirmed cases and
# 93.8% among community *probable* cases - the mechanism modelled here); MacNeil A
# et al., Emerg Infect Dis 2010;16(12):1969-72 (2007 Uganda BDBV, ~25% crude across
# all putative cases).

# LAMBDA - severity uplift of THIS outbreak over the BDBV benchmark.
# 2026-09-22: 1.14 -> 1.12; 2026-09-29: 1.12 -> 1.11.  This run 1.11 -> 1.10.
#   down: Ituri's incremental CFR fell 54.1% -> 46.0% over the anchor week; North
#         Kivu's share of patients managed OUTSIDE standards-compliant structures fell
#         32.0% -> 28.3% (261 of 364 hospitalised in compliant structures on 2 Oct)
#         and its occupancy sat at 63.0%; Ituri's beds remain non-binding (378
#         patients, 37.2% occupancy on 2 Oct); transfer of validated suspects to a
#         CT/CTE improved 49.5% -> 52.5%; capacity continued to be built (Meteo CTE
#         extended to 30 beds, Bafwasende CTE and Kongakonga isolation unit under
#         construction, Buta transit centre continuing, Mabalako CTE at Mangina
#         validated by the local security council); Bas-Uele vaccination reached 1 147
#         people (8.7% of its provincial target) with compassionate vaccination
#         started at Aketi (1 Oct) and Viadana (2 Oct).
#   up:   an ERVEBO stock-out HALTED vaccination and the vaccine-efficacy research in
#         the EPICENTRE on 30 September, with no vaccination activity reported for
#         Ituri at all on 1 October; North Kivu's incremental CFR rose 46.3% -> 54.5%
#         and its cumulative CFR is still the country's highest at 59.1%; IPC scores
#         stay poor (North Kivu mean 36.6% on 29 Sep and 42% at Butembo on 2 Oct; only
#         2 of 15 Haut-Uele facilities at or above 80%); North Kivu household
#         decontamination ran at 14-42% with no kits issued; Pawa and Wamba
#         (Haut-Uele) still have no compliant CTE and Bas-Uele neither a compliant CTE
#         nor an ambulance, its 16 suspected patients held in four non-compliant
#         transit centres with 25 kg of chlorine and no diesel; IPC activities were
#         suspended at Nizi for insecurity (28 Sep) and ring opening at Bunia was
#         blocked by a strike of the teams (2 Oct); frontline workers protested
#         unpaid August and September wages ("No money, no data!") and an Ebola
#         treatment centre was burned by soldiers, displacing 19 000 people
#         (AP, 2 October 2026).
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.10, 0.12, 0.85, 1.60

# --- (b) death ascertainment, bottom-up -------------------------------------------
# RHO - non-CTE (community / ordinary-facility) share of REPORTED confirmed deaths.
#   INSP anchor-week flow (27 Sep - 2 Oct)  126/179  = 0.704  <- UP from 0.629
#   INSP pooled 3 Aug - 2 Oct              1431/2211 = 0.647  (1305/2032 = 0.642 last)
#   WHO week 14-20 Sep (report 19, unchanged) 136/222 = 0.613
#   WHO cumulative share outside designated treatment facilities at 2 Aug  = 0.554
#   CDC MMWR 75(35) as of 21 Aug                                           = 0.59
#   cumulative-consistent: (0.554*1707 + 0.647*(4080-1707))/4080           = 0.608
# RHO describes the composition of the whole STOCK of 4 080 reported deaths, so the
# cumulative-consistent value is the natural centre; it is tilted towards the current
# flow with a weight W_RHO_FLOW because the stream the response faces now is the one
# that governs marginal capture.  W_RHO_FLOW = 0.35 reproduces the tilt the previous
# run applied (0.604 cum / 0.629 flow -> 0.612 published, i.e. w = 0.32).
# The week's daily values ranged 57.9% - 78.3%, so the flow is noisy on six days and
# is deliberately NOT taken at face value.
W_RHO_FLOW = 0.35
# pooled community / total over every day INSP itemised between 3 Aug and 2 Oct:
# the 2026-09-29 run's 1 305/2 032 (3 Aug - 26 Sep) plus this week's 126/179
POOL_COMM_PREV, POOL_TOT_PREV = 1305, 2032
POOL_COMM = POOL_COMM_PREV + sum(COMM_DEATHS)              # 1431
POOL_TOT = POOL_TOT_PREV + WK_DEATHS                       # 2211
assert (POOL_COMM, POOL_TOT) == (1431, 2211)
RHO_POOLED = POOL_COMM / POOL_TOT                          # 0.6473
WHO_CUM_SHARE_2AUG, WHO_DEATHS_2AUG = 0.554, 1707          # WHO ext. sitrep 12
RHO_CUM_CONSISTENT = (WHO_CUM_SHARE_2AUG * WHO_DEATHS_2AUG +
                      RHO_POOLED * (D_REP - WHO_DEATHS_2AUG)) / D_REP      # 0.608
RHO_MEAN = W_RHO_FLOW * RHO_FLOW + (1 - W_RHO_FLOW) * RHO_CUM_CONSISTENT   # 0.642
RHO_SD, RHO_LO, RHO_HI = 0.05, 0.48, 0.82

# A - capture probability of a death INSIDE a CTE: near-complete (confirmed inpatients
# with recorded outcomes).  Unchanged.
A_MEAN, A_LO90, A_HI90 = 0.97, 0.92, 0.997

# S - capture probability of a death in the non-CTE stream (alert raised -> burial team
# reaches the body -> post-mortem swab -> test).  Observed this week:
#   Ituri      328/488 = 0.672 swab/alert (0.698 last week); burial/alert
#              338/488 = 0.693 (0.727); explicit swab failures 19, 19, 15, -, 27, 10;
#              the 25/26 Sep reporting blackout closed, so the series is complete
#   North Kivu 139/143 = 0.972 on the THREE days it published a pair (0.984 last week)
#   Haut-Uele   21/29  = 0.724 on five days (1.000 on the two days it reported last
#              week - the periphery drag is back), two refusals at Boma Mangbetu and
#              one at Isiro
#   Bas-Uele     8/12  = 0.667, with strong resistance to swabbing at Buta (Bomea and
#              Triangle health areas) and NO safe burial carried out on any day
#   Tshopo      4 of 6 bodies admitted to the morgues swabbed on 1 Oct
#   death-weighted across provinces 0.796 (0.789 last week - it rises only because the
#              death weight moved towards the well-performing North Kivu, whose share
#              of the week's deaths went 27.7% -> 40.8%)
#   two-province pooled 467/631 = 0.740  (0.814 last week) - DOWN sharply
#   capture-recapture bound (below): best case 0.671, and every non-nested case worse
#   -> S = 0.775 -> 0.765.  A small trim: the epicentre's own ratio fell, Haut-Uele's
#      fell from 1.00 to 0.72, the two-province pooled fell 7.4 pp, and the Chapman
#      bound tightened materially because the community pillar now signals as many
#      deaths from a THIRD of Ituri's zones as the burial pillar does from all of them.
#      Held below every observed aggregate for the same reason as before: each ratio is
#      conditioned on an alert having been raised at all.
S_MEAN, S_LO90, S_HI90 = 0.765, 0.590, 0.895

# KAPPA - residual permanent loss not captured by (rho, a, s): the pre-detection period
# (cluster from 1 April 2026, notification 8 May, confirmation 14-15 May; a
# retrospective review at Mongbwalu surfaced 45 previously unnotified community deaths)
# and deaths epidemiologically linked but never laboratory-confirmed.  A fixed deficit
# diluted by a cumulative death count 4.6% larger than at the previous anchor.
KAPPA_MEAN, KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.967, 0.028, 0.86, 1.0

# --- (c) case ascertainment, strand 2: surveillance-funnel prior -------------------
# 0.580 -> 0.570.  LAST WEEK'S ONE BIG WIN REVERSED.
#   worse: the testing net NARROWED while positivity rose - three-province pooled
#          positivity 13.8% -> 17.2% and case-weighted 14.6% -> 17.3%, on 358.7
#          samples/day against 399.4 (-10.2%); Ituri 16.5% -> 18.2% and North Kivu
#          9.8% -> 15.6% (28.4% on the anchor day itself); INSP alert verification
#          96.5% -> 91.0%, with 1 132 of 2 688 alerts left unverified on 30 September
#          (57.9%, the lowest of the series); contact follow-up 80.0% -> 79.1% pooled
#          and 73.1% on the anchor day, against a 95% threshold, on a denominator that
#          moved 30 159 -> 30 751 -> 32 363 -> 31 092 -> 32 654 in five days and whose
#          published comparators failed to reconcile on 27, 28, 29 Sep and 2 Oct;
#          North Kivu IPC rings 76.3% -> 74.0%; Ituri's community-engagement pillar
#          reporting completeness fell to 8-9 of 28 health zones (28.6-32.1%); the
#          post-mortem-only share of confirmations 32.2% -> 33.6%; two confirmed cases
#          still absconded at Mangobo (Tshopo) through 29 September; a validated live
#          suspect refused transfer at the Mankoko 2 control point (2 Oct); the
#          point-of-entry net still yields almost nothing (ONE alert nationally on
#          27 September from ~250 000 screened travellers); INSP omitted the active
#          health-zone count from sitreps 136 and 140 and the infected-health-worker
#          count from sitrep 141, so Africa CDC carries values forward.
#   better: transfer of validated suspects to a CT/CTE 49.5% -> 52.5%; investigation
#          of validated suspects 96.9% -> 99.1%; Ituri IPC ring opening 44.3% ->
#          55.4%; contacts under follow-up per case notified in the previous 21 days
#          21.2 -> 24.6 (still only half the 40-60 Africa CDC target, and still partly
#          mechanical: the 21-day case count fell 1 463 -> 1 329); North Kivu
#          community-alert notification 42.5% -> 48.4% on the new 650-alert
#          expectation.
# External anchors for the LEVEL (all population-level, cited in the reasoning file):
#   CDC MMWR 75(35), 10 Sep 2026 - 10.6 contacts identified per confirmed case against
#     a target of >=20, and only 15-20% of newly confirmed cases previously known as
#     contacts, i.e. most cases arise outside known transmission chains;
#   Fujiwara & Nishiura, New Microbes New Infect, 7 Jul 2026 - R0 3.26 on suspected +
#     confirmed cases against 8.90 on confirmed cases alone, the gap being an
#     ascertainment artefact, and suspected cases dominating confirmed ones throughout
#     the first month;
#   Polonsky JA et al. EID 2021 (DRC 2018-20): 99% of case-patients with any contact
#     traced but only 48-49% of those with infected contacts;
#   Gignoux E et al. EID 2015 (Montserrado 2014): reporting ~0.26 (0.20-0.37);
#   Dalziel BD et al. PLoS NTD 2018 (6 491 Sierra Leone community burials): 0.27-0.68
#     in Oct 2014 rising to >=0.83 by Mar 2015 - reporting improves last at the
#     periphery, which is exactly the gradient seen here;
#   Meltzer MI et al. MMWR Suppl 2014: bed-occupancy correction factor 2.5 (0.40).
STRAND2_MEAN, STRAND2_LO90, STRAND2_HI90 = 0.570, 0.30, 0.80
W_STRAND1 = 0.65          # weight on the outbreak's own CFR-deconvolution signal

# --- (d) backfill credit: current gap -> PERMANENT undercount ----------------------
# A case sitting in a provincial database today and reconciled next week is late
# reporting, not a permanent miss, so a share BETA of the currently-missing stock is
# credited back.  Batch reconciliation has now been absent for TEN consecutive weeks:
# every one of the six daily cumulative increments of the anchor week equals the day's
# reported new confirmations exactly (asserted in section 2).  Mechanically: averaging
# the batch flow over eleven weeks (272, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0 cases) gives
# ~25 cases/week; with a 2-3 week reconciliation lag the pending stock is ~50-75
# against a missing stock of 8 442/0.576 - 8 442 ~ 6 200, i.e. beta ~ 0.008-0.012.
# BETA is held well above that because the flow is demonstrably lumpy (the 22 July
# Ituri/North Kivu database integration moved cases 2 536 -> 2 905 and deaths
# 1 033 -> 1 269 in one day) and because end-of-outbreak retrospective review has
# recovered cases in this very outbreak (45 unnotified community deaths at Mongbwalu).
# 0.066 -> 0.062 for a tenth independent week of evidence.
BETA_MEAN, BETA_LO90, BETA_HI90 = 0.062, 0.015, 0.18

# w0 of the delay distribution is set to rho, the non-CTE share of confirmed deaths
CFR_ADJ, DENOM = cfr_delay_adjusted(INC, D_REP, w0=RHO_MEAN, mu=6.0)
SENS_CFR = {
    "w0=0.80, mu=4": cfr_delay_adjusted(INC, D_REP, 0.80, 4.0)[0],
    f"w0={RHO_MEAN:.3f}, mu=6": CFR_ADJ,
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
assert HEADER == ("forecast_date,anchor_date,country,metric,quantity,lo90,lo80,lo70,"
                  "lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,hi20,hi30,hi40,hi50,"
                  "hi60,hi70,hi80,hi90").split(",")
by = {}
for row in ROWS:
    assert row[2] == "DRC" and row[1] == ANCHOR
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
      f"{D_REP:,.0f} confirmed deaths")
print(f"crude confirmed CFR            : {CRUDE:.4f}")
print(f"delay-adjusted CFR (w0={RHO_MEAN:.3f}, mu=6) : {CFR_ADJ:.4f}  "
      f"(effective denominator {DENOM:,.0f} = {DENOM / C_REP:.1%} of reported cases)")
print("  sensitivity                  : " +
      ", ".join(f"{k} -> {v:.4f}" for k, v in SENS_CFR.items()))
print(f"anchor week 27 Sep - 2 Oct ({NDAYS} d): {WK_CASES} cases "
      f"({CASES_PER_DAY:.1f}/d v {PREV_CASES_PER_DAY:.1f}/d), {WK_DEATHS} deaths "
      f"({DEATHS_PER_DAY:.1f}/d v {PREV_DEATHS_PER_DAY:.1f}/d)")
print(f"  incremental CFR {INCR_CFR:.3f}; community share of deaths {RHO_FLOW:.3f}; "
      f"post-mortem-only confirmations {PM_SHARE:.3f}")
print("  positivity: " +
      ", ".join(f"{k} {v:.3f}" for k, v in POSITIVITY.items()) +
      f"; pooled {POOLED_POSITIVITY:.3f} (prev {PREV_POOLED_POSITIVITY:.3f}); "
      f"case-weighted {CASE_WEIGHTED_POSITIVITY:.3f}; "
      f"{SAMPLES_PER_DAY:.0f} samples/d v {PREV_SAMPLES_PER_DAY:.0f}")
print(f"  swab/alert Ituri {SWAB_RATE['Ituri']:.3f} (burial/alert "
      f"{ITURI_BURIAL_RATE:.3f}), NK {SWAB_RATE['North Kivu']:.3f}, "
      f"HU {SWAB_RATE['Haut-Uele']:.3f}, BU {SWAB_RATE['Bas-Uele']:.3f}; "
      f"2-province pooled {POOLED_SWAB_2P:.3f}; "
      f"death-weighted {DEATH_WEIGHTED_SWAB:.3f}")
print("  Chapman bound on Ituri swab coverage: " +
      ", ".join(f"m={m}: N={n:.0f} -> {c:.3f}" for m, (n, c) in CR_BOUND.items()))
print(f"  funnel: verification {VERIF_RATE:.3f}, investigation {INVEST_RATE:.3f}, "
      f"transfer {TRANSFER_RATE:.3f}, follow-up {FOLLOWUP:.3f} "
      f"({FOLLOWUP_ANCHOR_DAY:.3f} on the anchor day), "
      f"contacts/case {CONTACTS_PER_CASE:.1f}")
print(f"  rings Ituri {RING_RATE_ITURI:.3f}, NK {RING_RATE_NK:.3f}; "
      f"NK community alerts {NK_ALERT_RATE:.3f}")
print(f"  rho inputs: flow {RHO_FLOW:.3f}, cumulative-consistent "
      f"{RHO_CUM_CONSISTENT:.3f}, w_flow {W_RHO_FLOW} -> rho {RHO_MEAN:.3f}")
print(f"  CFR benchmark blend: B1 {CFR_B1_MEAN:.3f} (sd {CFR_B1_SD:.4f}) + "
      f"B2 {CFR_B2_MEAN:.3f} (sd {CFR_B2_SD:.4f}) -> {CFR_BENCH_MEAN:.4f} "
      f"(sd {CFR_BENCH_SD:.3f}); lambda {LAMBDA_MEAN}")
print("-" * 86)
for name, arr in (("CFR_true", cfr_true), ("p/q", ratio), ("q_gap (current)", q_gap),
                  ("p_gap (current)", p_gap), ("beta", beta),
                  ("p permanent", p), ("q permanent", q)):
    lo, m5, hi = np.quantile(arr, [0.05, 0.5, 0.95])
    print(f"{name:<18} median {m5:.4f}   90% [{lo:.4f}, {hi:.4f}]")
print("-" * 86)
print("implied corrected totals (context only):")
tc = C_REP / p
td = D_REP / q
print(f"  true cases  ~ {np.median(tc):,.0f} "
      f"(90% {np.quantile(tc, 0.05):,.0f} - {np.quantile(tc, 0.95):,.0f}) "
      f"=> ~{np.median(tc) - C_REP:,.0f} never captured")
print(f"  true deaths ~ {np.median(td):,.0f} "
      f"(90% {np.quantile(td, 0.05):,.0f} - {np.quantile(td, 0.95):,.0f}) "
      f"=> ~{np.median(td) - D_REP:,.0f} never captured")
print(f"  implied corrected CFR ~ {np.median(td / tc):.4f} "
      f"(90% {np.quantile(td / tc, 0.05):.4f} - {np.quantile(td / tc, 0.95):.4f})")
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
print("BETA sensitivity: beta=0 -> cases "
      f"{1 / np.median(p_gap):.2f}x, deaths {1 / np.median(q_gap):.2f}x; "
      f"beta=p95 ({np.quantile(beta, 0.95):.3f}) -> cases "
      f"{1 / np.median(p_gap + np.quantile(beta, 0.95) * (1 - p_gap)):.2f}x, "
      f"deaths {1 / np.median(q_gap + np.quantile(beta, 0.95) * (1 - q_gap)):.2f}x")
print("SELF-CHECK:", "PASS - " + str(len(ROWS)) + " rows" if not fails
      else "FAIL\n  " + "\n  ".join(fails))
print("written:", OUT)
