#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-09-29   |   information cutoff 2026-09-29 00:00 UTC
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
#   data/processed/DRC_numerical_data_daily.csv          (INSP sitrep series)
#   data/processed/DRC_numerical_data_daily_metadata.json (provenance/fallbacks)
#   data/spread-summaries/spread_summary.json            (INSP / WHO AFRO / Africa CDC)
#   data/context-summaries/context_summary.json                    "
#   data/npi-summaries/npi_summary.json                            "
#   data/pharma-summaries/pharma_summary.json                      "
#
# Published methods and benchmarks taken from the literature are cited inline; the
# two load-bearing ones were re-read off source on 2026-09-29:
#   Nishiura-type denominator correction, as implemented in epiverse-trace `cfr`
#     https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
#   Izudi J & Bajunirwe F, J Infect Public Health 2024;17(1):25-34 (PMID 37992431)
#     https://www.sciencedirect.com/science/article/pii/S1876034123003581
#   CDC MMWR 75(35), published 10 September 2026 (external corroboration only)
#     https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
#
# Output: forecasts/underreporting/2026-09-29_full.csv  (6 rows; DRC only)
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)

FORECAST_DATE = "2026-09-29"
ANCHOR = "2026-09-26"          # latest date <= cutoff with cumulative cases OR deaths
COUNTRY = "DRC"
N = 600_000
rng = np.random.default_rng(20260929)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv, row 2026-09-26: 8067 / 3901.
# Corroborated to the unit by INSP situation report N deg 135 for the reporting day
# of 26 September 2026 (data/spread-summaries/spread_summary.json): "78 new confirmed
# cases ... including 34 community deaths confirmed by post-mortem swab ... 15 further
# confirmed deaths occurred in treatment centres ... Cumulative totals reach 8,067
# confirmed cases and 3,901 confirmed deaths (case fatality 48.4%), with 2,070
# recoveries and 773 patients in isolation."
# UNLIKE last week, the anchor day is present in the numeric CSV itself: no override
# is needed for it.
C_REP, D_REP = 8067.0, 3901.0

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# Two blank-cell repairs only, both from the same INSP sitrep series:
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
assert SERIES[ANCHOR] == (C_REP, D_REP), SERIES[ANCHOR]

# Provincial reconciliation of the anchor (INSP sitrep n deg 135 and the provincial
# entries of spread_summary.json).  Tshopo's cumulative deaths advanced to 16 with the
# single intra-CTE death attributed to the province on 24 September (sitrep n deg 133).
PROV_CASES = {"Ituri": 6155, "North Kivu": 1523, "Haut-Uele": 331, "Tshopo": 43,
              "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
PROV_DEATHS = {"Ituri": 2834, "North Kivu": 906, "Haut-Uele": 139, "Tshopo": 16,
               "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
assert sum(PROV_CASES.values()) == int(C_REP)
assert sum(PROV_DEATHS.values()) == int(D_REP)

# ----------------------------------------------------------------------------------
# 2. Anchor week (INSP reporting days 20 - 26 September 2026), from spread_summary.json
#    Every daily pair below is asserted against the cumulative series, so a typo in
#    the transcription cannot survive.
# ----------------------------------------------------------------------------------
WEEK = ["2026-09-20", "2026-09-21", "2026-09-22", "2026-09-23",
        "2026-09-24", "2026-09-25", "2026-09-26"]
NEW_CASES = [61, 40, 47, 70, 56, 43, 78]          # sitreps n deg 129 - 135
COMM_DEATHS = [22, 14, 13, 11, 23, 10, 34]        # community deaths, post-mortem swab
CTE_DEATHS = [11, 13, 7, 9, 11, 9, 15]            # confirmed deaths inside CTE/CT

PREV_ANCHOR = "2026-09-19"                        # last week's anchor: 7672 / 3699
assert SERIES[PREV_ANCHOR] == (7672.0, 3699.0)
assert sum(NEW_CASES) == int(C_REP - SERIES[PREV_ANCHOR][0]) == 395
assert sum(COMM_DEATHS) + sum(CTE_DEATHS) == int(D_REP - SERIES[PREV_ANCHOR][1]) == 202
for i, d in enumerate(WEEK):                      # daily reconciliation, to the unit
    prev = WEEK[i - 1] if i else PREV_ANCHOR
    assert SERIES[d][0] - SERIES[prev][0] == NEW_CASES[i], d
    assert SERIES[d][1] - SERIES[prev][1] == COMM_DEATHS[i] + CTE_DEATHS[i], d

WK_CASES = sum(NEW_CASES)                         # 395
WK_DEATHS = sum(COMM_DEATHS) + sum(CTE_DEATHS)    # 202
RHO_FLOW = sum(COMM_DEATHS) / WK_DEATHS           # 0.6287
INCR_CFR = WK_DEATHS / WK_CASES                   # 0.5114
PM_SHARE = sum(COMM_DEATHS) / WK_CASES            # 0.3215 of new confirmations were
                                                  # confirmed only post mortem

# ---- signal: laboratory throughput and test positivity (npi_summary.json) ---------
# (samples analysed, positives) per province per reporting day 20 - 26 September
LAB = {
    "Ituri":      [(116, 34), (172, 19), (190, 35), (257, 31), (202, 35), (315, 31), (212, 57)],
    "North Kivu": [(229, 23), (180, 13), (130, 11), (162, 31), (218, 17), (135, 9), (179, 17)],
    "Haut-Uele":  [(13, 4), (27, 5), (2, 0), (26, 6), (12, 3), (10, 3), (9, 3)],
}
POSITIVITY = {k: sum(p for _, p in v) / sum(s for s, _ in v) for k, v in LAB.items()}
LAB_SAMPLES = sum(sum(s for s, _ in v) for v in LAB.values())
LAB_POS = sum(sum(p for _, p in v) for v in LAB.values())
POOLED_POSITIVITY = LAB_POS / LAB_SAMPLES
# Ituri's 242 laboratory positives equal its 242 confirmed-case increment exactly.
assert sum(p for _, p in LAB["Ituri"]) == PROV_CASES["Ituri"] - 5913 == 242

# weekly provincial increments (cases / deaths), 19 -> 26 September
PROV_DCASES = {"Ituri": 242, "North Kivu": 121, "Haut-Uele": 24, "Tshopo": 4,
               "Bas-Uele": 3, "South Kivu": 0, "Sud Ubangi": 1}
PROV_DDEATHS = {"Ituri": 131, "North Kivu": 56, "Haut-Uele": 13, "Tshopo": 2,
                "Bas-Uele": 0, "South Kivu": 0, "Sud Ubangi": 0}
assert sum(PROV_DCASES.values()) == WK_CASES
assert sum(PROV_DDEATHS.values()) == WK_DEATHS
CASE_WEIGHTED_POSITIVITY = sum(
    PROV_DCASES[k] / WK_CASES * POSITIVITY[k] for k in POSITIVITY)

# ---- signal: post-mortem capture, safe-and-dignified-burial pillar ---------------
# Ituri reported burial-pillar data on 20 - 24 September only (INSP transmitted NO
# safe-burial data for Ituri on 25 or 26 September - context_summary.json entry 194),
# so the epicentre's ratio is measured on 5 of the 7 reporting days and EXCLUDES the
# 26 September day on which 27 of the province's 40 confirmed deaths were community
# deaths.  That gap is why `s` below is set under the observed ratios.
SDB = {
    "Ituri":      {"alerts": [78, 98, 104, 91, 72], "burials": [61, 76, 76, 55, 54],
                   "swabs": [52, 68, 71, 66, 52]},
    "North Kivu": {"alerts": [50, 52, 54, 55, 54, 40],
                   "swabs": [50, 52, 54, 55, 50, 39]},
    "Haut-Uele":  {"alerts": [3, 4], "swabs": [3, 4]},          # 24, 25 Sep only
    "Bas-Uele":   {"alerts": [2, 3, 3], "swabs": [2, 2, 2]},    # 21, 23, 24 Sep
}
SWAB_RATE = {k: sum(v["swabs"]) / sum(v["alerts"]) for k, v in SDB.items()}
ITURI_BURIAL_RATE = sum(SDB["Ituri"]["burials"]) / sum(SDB["Ituri"]["alerts"])
POOLED_SWAB_2P = ((sum(SDB["Ituri"]["swabs"]) + sum(SDB["North Kivu"]["swabs"])) /
                  (sum(SDB["Ituri"]["alerts"]) + sum(SDB["North Kivu"]["alerts"])))
DEATH_WEIGHTED_SWAB = sum(
    PROV_DDEATHS[k] / WK_DEATHS * SWAB_RATE[k] for k in SWAB_RATE if k in PROV_DDEATHS)

# ---- signal: capture-recapture bound on the burial-alert denominator -------------
# Two partially overlapping capture streams for deaths in Ituri, on the four days for
# which both are published (20, 21, 23, 24 September):
#   stream A - safe-burial pillar death alerts          : 78 + 98 + 91 + 72 = 339
#   stream B - community-engagement pillar death alerts : 48 + 53 + 35 + 66 = 202,
#              reported from only 9 - 10 of the province's 28 health zones (32 - 36%)
# The overlap m is not published, so a Chapman estimator can only be evaluated as a
# bound (Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72 for the technique
# in this very setting: https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article).
CR_A, CR_B, CR_SWABS = 339, 202, 238


def chapman(a, b, m):
    return (a + 1) * (b + 1) / (m + 1) - 1


CR_BOUND = {m: (chapman(CR_A, CR_B, m), CR_SWABS / chapman(CR_A, CR_B, m))
            for m in (202, 180, 150, 120)}

# ---- signal: the surveillance funnel (npi_summary.json / context_summary.json) ---
ALERTS = [1764, 1898, 2806, 2173, 1877, 1924, 2340]
VERIFIED = [1746, 1872, 2687, 2133, 1851, 1892, 2084]
VALIDATED = [318, 359, 449, 353, 300, 321, 355]
INVESTIGATED = [313, 355, 427, 342, 290, 315, 338]
TRANSFERRED = [127, 212, 195, 165, 175, 170, 172]
VERIF_RATE = sum(VERIFIED) / sum(ALERTS)                 # 0.965
INVEST_RATE = sum(INVESTIGATED) / sum(VALIDATED)         # 0.970
TRANSFER_RATE = sum(TRANSFERRED) / sum(VALIDATED)        # 0.495

CONTACTS_SEEN = [27281, 26707, 25652, 26980, 23392, 23364, 23187]
CONTACTS_BASE = [33520, 31612, 32745, 32342, 29542, 30018, 31034]
FOLLOWUP = sum(CONTACTS_SEEN) / sum(CONTACTS_BASE)       # 0.800
# contacts under follow-up at the anchor per case notified in the PREVIOUS 21 DAYS
# (2026-09-26 minus 21 days = 2026-09-05), the same convention as the 2026-09-22 run
CONTACTS_PER_CASE = CONTACTS_BASE[-1] / (C_REP - SERIES["2026-09-05"][0])   # 21.2

ITURI_RINGS = [(13, 41), (21, 41), (16, 44), (15, 30), (16, 27)]
RING_RATE_ITURI = sum(a for a, _ in ITURI_RINGS) / sum(b for _, b in ITURI_RINGS)
NK_RINGS = [(17, 26), (83, 103), (26, 36), (36, 46), (26, 38), (21, 25)]
RING_RATE_NK = sum(a for a, _ in NK_RINGS) / sum(b for _, b in NK_RINGS)
NK_COMMUNITY_ALERTS = [(79, 450), (139, 450), (227, 450), (214, 450), (189, 450),
                       (527, 650), (134, 650)]
NK_ALERT_RATE = (sum(a for a, _ in NK_COMMUNITY_ALERTS) /
                 sum(b for _, b in NK_COMMUNITY_ALERTS))   # 0.425

# ---- signal: retrospective/batch reconciliation (the backfill channel) ------------
# WHO external situation report 19 (data as of 20 September 2026, spread_summary.json)
# states "a further 475 confirmed cases and 222 confirmed deaths since external
# situation report 18".  Those are EXACTLY the in-repo increments, so the ninth
# consecutive week closes with no retrospective addition anywhere in the series.
assert SERIES["2026-09-20"][0] - SERIES["2026-09-13"][0] == 475
assert SERIES["2026-09-20"][1] - SERIES["2026-09-13"][1] == 222
# WHO's own community/facility death split for 14 - 20 September (136 / 86) is
# reproduced to the unit by INSP's daily itemisation over the same seven days.
WHO_WK_COMMUNITY, WHO_WK_FACILITY = 136, 86
INSP_1420_COMM = [26, 16, 18, 16, 25, 13, 22]     # 14 - 20 September
INSP_1420_CTE = [9, 16, 10, 18, 12, 10, 11]
assert sum(INSP_1420_COMM) == WHO_WK_COMMUNITY
assert sum(INSP_1420_CTE) == WHO_WK_FACILITY
assert sum(INSP_1420_COMM) + sum(INSP_1420_CTE) == 222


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
    stops the deaths that have not yet occurred or not yet been reported among recent
    cases from being read as underreporting.

    Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE
    2009;4(8):e6852 (PMID 19718434), implemented as cfr_static() in epiverse-trace
    `cfr`, whose vignette states u_t = sum_{i<=t} sum_j c_{i-j} f_j / sum_i c_i and
    cites Nishiura 2009 (re-read off source 2026-09-29).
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
CRUDE = D_REP / C_REP                                   # 0.48358

# w0 is set to rho, the non-CTE share of confirmed deaths (section 4)
RHO_MEAN = 0.612
CFR_ADJ, DENOM = cfr_delay_adjusted(INC, D_REP, w0=RHO_MEAN, mu=6.0)
SENS_CFR = {
    "w0=0.75, mu=4": cfr_delay_adjusted(INC, D_REP, 0.75, 4.0)[0],
    "w0=0.612, mu=6": CFR_ADJ,
    "w0=0.46, mu=9": cfr_delay_adjusted(INC, D_REP, 0.46, 9.0)[0],
}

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
# 2024;17(1):25-34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431 (re-verified
# 2026-09-29).  Supporting BDBV primaries: Kratz T et al., PLoS ONE 2015;10(6):e0129333
# (2012 Isiro BDBV, CFR 54.8% overall but 50.0% among ETC-treated confirmed cases and
# 93.8% among community *probable* cases - the mechanism modelled here); MacNeil A
# et al., Emerg Infect Dis 2010;16(12):1969-72 (2007 Uganda BDBV, ~25% crude across all
# putative cases).
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367

# LAMBDA - severity uplift of THIS outbreak over the pooled BDBV benchmark.
# 2026-09-22: 1.14 -> 1.12.  This run 1.12 -> 1.11.
#   down: national case-management capacity 1 390 -> 1 535 active beds in 49 CTEs with
#         occupancy 66.3% -> 59.1% (WHO, 20 Sep); the Matanda CTE opened at Katwa and
#         the ITAV CTE/laboratory handed over at Butembo on 21 Sep, raising North
#         Kivu's standards-compliant capacity 228 -> 308 beds and cutting the share of
#         its patients managed outside compliant structures 42.0% -> 18.9% (21 Sep,
#         32.0% by 26 Sep); North Kivu's cumulative CFR eased 60.6% -> 59.5% and its
#         incremental CFR fell to 46.3%; Ituri's beds were never binding (37.4%
#         occupancy, 380 patients for 1 015 beds on 26 Sep); therapeutics at scale -
#         PARTNERS 515 participants across five CTEs with preliminary results due in
#         4-6 weeks and EBO-PEP 299 participants (WHO, 20 Sep); ERVEBO vaccination of
#         frontline workers launched at Bunia on 19-20 Sep (4 944 vaccinated across
#         12 health zones in 5 provinces); 26 active laboratories, >4 700 samples/day.
#   up:   no licensed BDBV vaccine or proven therapeutic (SAGE: evidence insufficient
#         for programmatic ERVEBO use against BVD); WHO's IPC scorecard across 202
#         health facilities returned a mean of 39.5% with 144 below 50% and only seven
#         at or above 80%, and six health workers were newly infected in the week;
#         Tshopo ran a complete ERVEBO stockout from 25 Sep while a doctor died on
#         24 Sep and five of its seven confirmed inpatients are frontline providers;
#         Bas-Uele still has no CTE/CT and no ambulance, five patients sitting in
#         non-compliant transit centres with 25 kg of chlorine and 170 l of fuel left;
#         North Kivu's frontline vaccination had still not started and 86.6% of its
#         IPC/WASH pillar remain off the payment list; a burial team was attacked at
#         the Paida cemetery (Beni) on 24 Sep; WHO finds under-fives over-represented
#         among recent community deaths (30.3% of the last 21 days against 24.7%
#         overall), i.e. more deaths before reaching care.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60

# --- (b) death ascertainment, bottom-up -------------------------------------------
# RHO - non-CTE (community / ordinary-facility) share of REPORTED confirmed deaths.
#   INSP anchor-week flow          127/202  = 0.629   (0.612 last week)
#   WHO week 14-20 Sep             136/222  = 0.613   (0.680 the week before; peak
#                                                      0.750 in 31 Aug - 6 Sep)
#   INSP pooled 3 Aug - 26 Sep    1305/2032 = 0.642
#   cumulative-consistent          0.554*1707 + 0.642*(3901-1707) all over 3901 = 0.604
#     (0.554 = WHO's cumulative share outside designated treatment facilities at 2 Aug)
#   CDC MMWR 75(35), 10 Sep 2026: "more than one half (59%) of confirmed Ebola deaths
#     are occurring outside an Ebola treatment unit" as of 21 Aug - an external
#     corroboration of the same order.
#   -> 0.615 -> 0.612: the three-week decline (0.760 -> 0.683 -> 0.612) has STALLED,
#      the flow ticking back up to 0.629, so rho is trimmed only marginally towards
#      the cumulative-consistent 0.604.
RHO_SD, RHO_LO, RHO_HI = 0.05, 0.46, 0.80

# A - capture probability of a death INSIDE a CTE: near-complete (confirmed inpatients
# with recorded outcomes).  Unchanged.
A_MEAN, A_LO90, A_HI90 = 0.97, 0.92, 0.997

# S - capture probability of a death in the non-CTE stream (alert raised -> burial team
# reaches the body -> post-mortem swab -> test).  Observed this week:
#   Ituri      309/443 = 0.698 swab/alert (0.704 last week) but burial/alert
#              322/443 = 0.727 (0.815), 66+ explicit swab failures over five days, and
#              NO burial-pillar data at all for 25 or 26 September
#   North Kivu 300/305 = 0.984 (0.974), with a burial team attacked at Paida (Beni) on
#              24 Sep, four swab failures at Beni on 25 Sep after the Katula incident,
#              one refusal at Katwa on 26 Sep and a body claimed from the Beni HGR
#              morgue on 22 Sep
#   Haut-Uele  7/7 = 1.000 on the two days it reported (0.485 last week - the periphery
#              drag of the previous run has, on the days measured, closed)
#   Bas-Uele   6/8 = 0.750
#   points of entry: Ituri swabbed 0 of 4 intercepted bodies over 23/24/26 Sep
#   WHO week to 20 Sep: 1 176 safe burials after 1 359 death alerts (86.5%), 176 alerts
#              with no safe burial, Fataki failing 53.7% and Mandima 4.3%
#   death-weighted across provinces 0.789 (0.766 last week); two-province pooled 0.814
#   -> S = 0.775 (0.77 last week): a small credit for the measured improvement, held
#      BELOW both observed aggregates because (i) every ratio is conditioned on an
#      alert having been raised at all (capture-recapture bound above) and (ii) the
#      epicentre did not report the pillar on the two days that carried the week's
#      largest community-death count.
S_MEAN, S_LO90, S_HI90 = 0.775, 0.605, 0.900

# KAPPA - residual permanent loss not captured by (rho, a, s): the pre-detection period
# (cluster from 1 April 2026, notification 8 May, confirmation 14-15 May; a
# retrospective review at Mongbwalu surfaced 45 previously unnotified community deaths)
# and deaths epidemiologically linked but never laboratory-confirmed.  A fixed deficit
# diluted by a cumulative death count 5.5% larger than at the previous anchor.
KAPPA_MEAN, KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.966, 0.028, 0.86, 1.0

# --- (c) case ascertainment, strand 2: surveillance-funnel prior -------------------
# 0.575 -> 0.580.  Better: the testing net WIDENED - case-weighted positivity
# 18.8% -> 14.6% and three-province pooled 17.9% -> 13.8% on 9% MORE samples
# (2 796 v 2 563), Ituri 22.7% -> 16.5% on 12% more samples and North Kivu
# 12.2% -> 9.8%; INSP alert verification 83.8% -> 96.5%; transfer of validated suspects
# 47.9% -> 49.5%; North Kivu's referral bottleneck eased with Matanda; Haut-Uele and
# Sud Ubangi resumed alert reporting.  Worse: Ituri's IPC ring opening 64.8% -> 44.3%;
# contact follow-up 85.5% -> 80.0% and falling monotonically to 74.7% at the anchor;
# North Kivu community-alert notification 54.2% -> 42.5%; WHO's transfer-within-24h
# 50.4% -> 35.0%, which it calls a critical weakness of the alert cascade; the share of
# new confirmations that were confirmed only post mortem 29.0% -> 32.2%; two confirmed
# cases still absconded in Tshopo, a confirmed case released from CH Soccer (Nyankunde)
# with staff complicity, an alert escaping at Poipo, repeated transfer refusals;
# Ituri's community-engagement pillar reporting from only 9-10 of 28 health zones.
# Contacts under follow-up per case notified in the previous 21 days rose 20.2 -> 21.2,
# but the rise is largely mechanical (the 21-day case count fell 1 631 -> 1 463 while
# the contact base was roughly flat), and 21.2 is still a third to a half of the
# 40-60 per case Africa CDC targets, so it earns only a small part of the +0.005.
# External anchors for the LEVEL (all population-level, cited in the reasoning file):
#   CDC MMWR 75(35), 10 Sep 2026 - 10.6 contacts identified per confirmed case against
#     a target of >=20, and only 15-20% of newly confirmed cases previously known as
#     contacts, i.e. most cases arise outside known transmission chains;
#   Polonsky JA et al. EID 2021 (DRC 2018-20): 99% of case-patients with any contact
#     traced but only 48-49% of those with infected contacts;
#   Gignoux E et al. EID 2015 (Montserrado 2014): reporting ~0.26 (0.20-0.37);
#   Dalziel BD et al. PLoS NTD 2018 (6 491 Sierra Leone community burials): 0.27-0.68
#     in Oct 2014 rising to >=0.83 by Mar 2015 - reporting improves last at the
#     periphery, which is exactly the gradient seen here;
#   Meltzer MI et al. MMWR Suppl 2014: bed-occupancy correction factor 2.5 (0.40).
STRAND2_MEAN, STRAND2_LO90, STRAND2_HI90 = 0.580, 0.31, 0.81
W_STRAND1 = 0.65          # weight on the outbreak's own CFR-deconvolution signal

# --- (d) backfill credit: current gap -> PERMANENT undercount ----------------------
# A case sitting in a provincial database today and reconciled next week is late
# reporting, not a permanent miss, so a share BETA of the currently-missing stock is
# credited back.  Batch reconciliation has now been absent for NINE consecutive weeks
# (asserted above against WHO report 19).  Mechanically: averaging the batch flow over
# ten weeks (272, 0, 0, 2, 2, 0, 0, 0, 0, 0 cases) gives ~28 cases/week; with a 2-3
# week reconciliation lag the pending stock is ~55-83 against a missing stock of
# 8067/0.59 - 8067 ~ 5 600, i.e. beta ~ 0.010-0.015.  BETA is held well above that
# because the flow is demonstrably lumpy (the 22 July Ituri/North Kivu database
# integration moved cases 2 536 -> 2 905 and deaths 1 033 -> 1 269 in one day) and
# because end-of-outbreak retrospective review has recovered cases in this very
# outbreak (45 unnotified community deaths at Mongbwalu).  0.070 -> 0.066 for a ninth
# independent week of evidence.
BETA_MEAN, BETA_LO90, BETA_HI90 = 0.066, 0.017, 0.19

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

print("=" * 82)
print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {ANCHOR}  DRC")
print("=" * 82)
print(f"anchor counts                  : {C_REP:,.0f} confirmed cases / "
      f"{D_REP:,.0f} confirmed deaths")
print(f"crude confirmed CFR            : {CRUDE:.4f}")
print(f"delay-adjusted CFR (w0={RHO_MEAN}, mu=6) : {CFR_ADJ:.4f}  "
      f"(effective denominator {DENOM:,.0f} = {DENOM / C_REP:.1%} of reported cases)")
print("  sensitivity                  : " +
      ", ".join(f"{k} -> {v:.4f}" for k, v in SENS_CFR.items()))
print(f"anchor week 20-26 Sep          : {WK_CASES} cases, {WK_DEATHS} deaths "
      f"(incremental CFR {INCR_CFR:.3f}); community share of deaths {RHO_FLOW:.3f}")
print(f"  post-mortem-only confirmations: {PM_SHARE:.3f} of new confirmations")
print(f"  positivity Ituri/NK/HU       : " +
      ", ".join(f"{k} {v:.3f}" for k, v in POSITIVITY.items()) +
      f"; pooled {POOLED_POSITIVITY:.3f}; case-weighted {CASE_WEIGHTED_POSITIVITY:.3f}")
print(f"  swab/alert Ituri {SWAB_RATE['Ituri']:.3f} (burial/alert "
      f"{ITURI_BURIAL_RATE:.3f}), NK {SWAB_RATE['North Kivu']:.3f}, "
      f"HU {SWAB_RATE['Haut-Uele']:.3f}; 2-province pooled {POOLED_SWAB_2P:.3f}; "
      f"death-weighted {DEATH_WEIGHTED_SWAB:.3f}")
print("  Chapman bound on Ituri swab coverage: " +
      ", ".join(f"m={m}: N={n:.0f} -> {c:.3f}" for m, (n, c) in CR_BOUND.items()))
print(f"  funnel: verification {VERIF_RATE:.3f}, investigation {INVEST_RATE:.3f}, "
      f"transfer {TRANSFER_RATE:.3f}, follow-up {FOLLOWUP:.3f}, "
      f"contacts/case {CONTACTS_PER_CASE:.1f}")
print(f"  rings Ituri {RING_RATE_ITURI:.3f}, NK {RING_RATE_NK:.3f}; "
      f"NK community alerts {NK_ALERT_RATE:.3f}")
print("-" * 82)
for name, arr in (("CFR_true", cfr_true), ("p/q", ratio), ("q_gap (current)", q_gap),
                  ("p_gap (current)", p_gap), ("beta", beta),
                  ("p permanent", p), ("q permanent", q)):
    lo, m5, hi = np.quantile(arr, [0.05, 0.5, 0.95])
    print(f"{name:<18} median {m5:.4f}   90% [{lo:.4f}, {hi:.4f}]")
print("-" * 82)
print(f"implied corrected totals (context only):")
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
print("-" * 82)
print(f"cases  reporting_rate median {med_p:.3f} -> factor "
      f"{by[('cases', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('cases', 'underreporting_factor')][0]:.2f} - "
      f"{by[('cases', 'underreporting_factor')][18]:.2f})")
print(f"deaths reporting_rate median {med_q:.3f} -> factor "
      f"{by[('deaths', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('deaths', 'underreporting_factor')][0]:.2f} - "
      f"{by[('deaths', 'underreporting_factor')][18]:.2f})")
print(f"deaths are ascertained {med_q / med_p:.2f}x better than cases")
print("-" * 82)
print("SELF-CHECK:", "PASS - " + str(len(ROWS)) + " rows" if not fails
      else "FAIL\n  " + "\n  ".join(fails))
print("written:", OUT)
