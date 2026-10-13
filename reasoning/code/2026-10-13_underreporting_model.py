#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-10-13   |   information cutoff 2026-10-13 00:00 UTC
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
# Published methods / benchmarks / external anchors taken from the web are cited
# inline with URL and date (none of them is a current-outbreak COUNT for the series):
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
#   WHO Disease Outbreak News DON618, published 25 September 2026
#     https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
#   Nishiura H et al., New Microbes New Infect, 7 July 2026 (background)
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#   NEW THIS RUN - outbreak-specific EXTERNAL ascertainment anchors (background only,
#   no count of the in-repo series is taken from them):
#     Africa CDC (Kyeng Mercy), 20 August 2026, modelling with INRB / Imperial
#     College London: "only 30 to 40 percent of cases currently being detected",
#     true cases "could already exceed 10,000 and may be as high as 15,000"
#       https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc
#       https://news.bgov.com/health-law-and-business/ebola-outbreak-may-be-triple-official-count-africa-cdc-says  (28 Aug 2026)
#     Imperial College London / WHO, 19 May 2026 - two independent methods (exported
#     cases; back-calculation from deaths using onset-to-death and historical CFR)
#       https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/
#
# Output: forecasts/underreporting/2026-10-13_full.csv  (6 rows; DRC only)
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)

FORECAST_DATE = "2026-10-13"
ANCHOR = "2026-10-10"          # latest date <= cutoff with cumulative cases OR deaths
COUNTRY = "DRC"
N = 600_000
rng = np.random.default_rng(20261013)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv, row 2026-10-10: 8978 / 4336 / 2356.
# Corroborated to the unit by INSP situation report N 149 for the reporting day of
# 10 October 2026 (data/spread-summaries/spread_summary.json): "64 new confirmed cases
# nationally ... with 21 confirmed deaths of the day (13 community deaths and 8 deaths
# in Ebola treatment centres).  The country reaches 8,978 cumulative confirmed cases
# and 4,336 confirmed deaths (case fatality 48.3%)".
# Also corroborated by DRC_numerical_data_daily_metadata.json, whose `insp_fallback`
# block records date 2026-10-10 with 8978 / 4336 / 2356 from sitrep n 149
# (https://insp.cd/sitrep-n149-mve-bdbv-10-10-2026/).
C_REP, D_REP, R_REP = 8978.0, 4336.0, 2356.0

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# ---- blank-cell / missing-row repairs, each traced to an in-repo summary ----------
#   2026-08-05  both cells blank in the CSV -> INSP SitRep n 083: 4053 / 1850
#               (carried unchanged from previous runs)
#   2026-10-07  both cells blank in the CSV -> INSP SitRep n 146 (spread_summary.json):
#               "8,787 cumulative confirmed cases and 4,242 confirmed deaths"
#   2026-10-08  both cells blank in the CSV -> INSP SitRep n 147 (spread_summary.json):
#               "8,845 cumulative confirmed cases and 4,275 confirmed deaths"
OVERRIDES = {
    "2026-08-05": (4053.0, 1850.0),
    "2026-10-07": (8787.0, 4242.0),
    "2026-10-08": (8845.0, 4275.0),
}

# ---- 2026-10-03: a MISSING REPORTING DAY, not a blank cell -----------------------
# No INSP sitrep n 142 exists anywhere in the repository; the series jumps from
# n 141 (reporting day 2 Oct, 8442/4080) to n 143 (reporting day 4 Oct, 8603/4148).
# n 143 states 59 new confirmed cases and 23 + 11 = 34 confirmed deaths FOR 4 OCTOBER,
# so the 3 October cumulative is forced arithmetically: 8603-59 = 8544 cases,
# 4148-34 = 4114 deaths, i.e. 102 cases and 34 deaths on 3 October.  This is a
# DERIVED row (flagged as such; see reasoning file section 1.1) used only so the
# daily incidence grid of section 3 is right.
DERIVED = {"2026-10-03": (8544.0, 4114.0)}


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
    series.update({d: v for d, v in DERIVED.items() if d <= ANCHOR})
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
# the raw CSV really does carry the anchor row (not an override)
with open(CSV_PATH) as _f:
    _raw = {r["date"]: (r["national_cumulative_confirmed_cases"],
                        r["national_cumulative_confirmed_deaths"])
            for r in csv.DictReader(_f)}
assert _raw["2026-10-10"] == ("8978", "4336")
assert _raw["2026-10-07"] == ("", "") and _raw["2026-10-08"] == ("", "")
assert "2026-10-03" not in _raw          # genuinely absent row, not a blank one

# Provincial reconciliation of the anchor (INSP sitrep n 149 / n 148, provincial
# entries of spread_summary.json).  Bas-Uele is carried from n 148 (9 Oct, its last
# notification); South Kivu and Sud Ubangi are carried from 22-26 September.
PROV_CASES = {"Ituri": 6639, "North Kivu": 1883, "Haut-Uele": 379, "Tshopo": 59,
              "Bas-Uele": 13, "South Kivu": 3, "Sud Ubangi": 2}
PROV_DEATHS = {"Ituri": 3074, "North Kivu": 1075, "Haut-Uele": 159, "Tshopo": 22,
               "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
assert sum(PROV_CASES.values()) == int(C_REP)
assert sum(PROV_DEATHS.values()) == int(D_REP)

# ----------------------------------------------------------------------------------
# 2. Anchor period (3 - 10 October 2026).  The anchor moved EIGHT days because the
#    previous run's anchor was 2026-10-02; of those eight days, SEVEN carry an INSP
#    sitrep that itemises the day (n 143 - n 149 for 4 - 10 October) and one
#    (3 October) does not exist in the repository at all.
# ----------------------------------------------------------------------------------
PREV_ANCHOR = "2026-10-02"                        # last run's anchor: 8442 / 4080
assert SERIES[PREV_ANCHOR] == (8442.0, 4080.0)

WEEK = ["2026-10-04", "2026-10-05", "2026-10-06", "2026-10-07",
        "2026-10-08", "2026-10-09", "2026-10-10"]            # itemised days
NEW_CASES = [59, 62, 63, 59, 58, 69, 64]          # sitreps n 143 - n 149
COMM_DEATHS = [23, 20, 17, 26, 14, 30, 13]        # community deaths, post-mortem swab
CTE_DEATHS = [11, 10, 10, 11, 19, 10, 8]          # confirmed deaths inside CTE/CT

GAP_DAY = "2026-10-03"
GAP_CASES = int(SERIES[GAP_DAY][0] - SERIES[PREV_ANCHOR][0])      # 102
GAP_DEATHS = int(SERIES[GAP_DAY][1] - SERIES[PREV_ANCHOR][1])     # 34
assert (GAP_CASES, GAP_DEATHS) == (102, 34)

for i, d in enumerate(WEEK):                      # daily reconciliation, to the unit
    prev = WEEK[i - 1] if i else GAP_DAY
    assert SERIES[d][0] - SERIES[prev][0] == NEW_CASES[i], d
    assert SERIES[d][1] - SERIES[prev][1] == COMM_DEATHS[i] + CTE_DEATHS[i], d

WK_DAYS = len(WEEK)                               # 7 itemised days
WK_CASES = sum(NEW_CASES)                         # 434
WK_DEATHS = sum(COMM_DEATHS) + sum(CTE_DEATHS)    # 222
PERIOD_DAYS = WK_DAYS + 1                         # 8 days since the previous anchor
PERIOD_CASES = int(C_REP - SERIES[PREV_ANCHOR][0])            # 536
PERIOD_DEATHS = int(D_REP - SERIES[PREV_ANCHOR][1])           # 256
assert PERIOD_CASES == WK_CASES + GAP_CASES
assert PERIOD_DEATHS == WK_DEATHS + GAP_DEATHS

RHO_FLOW = sum(COMM_DEATHS) / WK_DEATHS           # 0.6441 (0.7039 last run)
INCR_CFR = PERIOD_DEATHS / PERIOD_CASES           # 0.4776 (0.4773 last run)
INCR_CFR_ITEMISED = WK_DEATHS / WK_CASES          # 0.5115
PM_SHARE = sum(COMM_DEATHS) / WK_CASES            # 0.3295 of new confirmations were
                                                  # confirmed only post mortem
# per-day rates, because the windows differ in length (8 d v 6 d)
PREV_WK_CASES, PREV_WK_DEATHS, PREV_WK_DAYS = 375, 179, 6
CASES_PER_DAY = PERIOD_CASES / PERIOD_DAYS        # 67.0  (62.5 last run)
DEATHS_PER_DAY = PERIOD_DEATHS / PERIOD_DAYS      # 32.0  (29.8 last run)

# provincial increments (cases / deaths) over the whole 8-day period, 2 -> 10 October
PROV_PREV_CASES = {"Ituri": 6370, "North Kivu": 1657, "Haut-Uele": 352, "Tshopo": 48,
                   "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
PROV_PREV_DEATHS = {"Ituri": 2933, "North Kivu": 979, "Haut-Uele": 146, "Tshopo": 16,
                    "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
assert sum(PROV_PREV_CASES.values()) == 8442 and sum(PROV_PREV_DEATHS.values()) == 4080
PROV_DCASES = {k: PROV_CASES[k] - PROV_PREV_CASES[k] for k in PROV_CASES}
PROV_DDEATHS = {k: PROV_DEATHS[k] - PROV_PREV_DEATHS[k] for k in PROV_DEATHS}
assert sum(PROV_DCASES.values()) == PERIOD_CASES
assert sum(PROV_DDEATHS.values()) == PERIOD_DEATHS
# the two burden provinces swapped severity profiles for a FOURTH consecutive week
INCR_CFR_PROV = {k: PROV_DDEATHS[k] / PROV_DCASES[k]
                 for k in PROV_DCASES if PROV_DCASES[k]}

# ---- signal: laboratory throughput and test positivity (npi_summary.json entry 5,
#      corroborated day by day by context_summary.json entry 265) -------------------
# (samples analysed, positives) per province per reporting day 4 - 10 October.
LAB = {
    "Ituri":      [(146, 23), (146, 30), (221, 33), (175, 29), (139, 20), (218, 47),
                   (198, 30)],
    "North Kivu": [(161, 33), (116, 26), (265, 30), (180, 26), (180, 30), (156, 17),
                   (220, 25)],
    "Haut-Uele":  [(15, 2), (25, 5), (6, 0), (24, 4), (24, 3), (13, 1), (13, 7)],
    "Tshopo":     [(4, 1), (14, 1), (14, 0), (10, 0), (14, 4), (11, 2), (7, 2)],
    "Bas-Uele":   [(5, 0), (10, 0), (17, 0), (4, 0), (33, 1), (33, 2), (7, 0)],
}
# provincial new confirmations on the SAME seven itemised days (sitreps n 143 - n 149)
PROV_DCASES_7D = {"Ituri": 212, "North Kivu": 187, "Haut-Uele": 22, "Tshopo": 10,
                  "Bas-Uele": 3}
for k, v in LAB.items():                     # positives == confirmations, to the unit
    assert sum(p for _, p in v) == PROV_DCASES_7D[k], (k, sum(p for _, p in v))
assert sum(PROV_DCASES_7D.values()) == WK_CASES
# the province-by-province residual of the unreported 3 October day is non-negative
# and has the ordinary daily provincial mix (Ituri 57, NK 39, HU 5, Tshopo 1), which
# is why that day is read as a missing sitrep rather than as a batch reconciliation
GAP_PROV = {k: PROV_DCASES[k] - PROV_DCASES_7D.get(k, 0) for k in PROV_DCASES}
assert all(v >= 0 for v in GAP_PROV.values())
assert sum(GAP_PROV.values()) == GAP_CASES
NAT_SAMPLES = [331, 311, 523, 393, 390, 431, 445]      # INSP national daily totals
assert sum(NAT_SAMPLES) == sum(sum(s for s, _ in v) for v in LAB.values()) == 2824

BURDEN = ("Ituri", "North Kivu", "Haut-Uele")     # three actively transmitting provinces
POSITIVITY = {k: sum(p for _, p in LAB[k]) / sum(s for s, _ in LAB[k]) for k in BURDEN}
LAB_SAMPLES = sum(sum(s for s, _ in LAB[k]) for k in BURDEN)          # 2641
LAB_POS = sum(sum(p for _, p in LAB[k]) for k in BURDEN)              # 421
POOLED_POSITIVITY = LAB_POS / LAB_SAMPLES                             # 0.1594
CASE_WEIGHTED_POSITIVITY = (
    sum(PROV_DCASES_7D[k] * POSITIVITY[k] for k in BURDEN) /
    sum(PROV_DCASES_7D[k] for k in BURDEN))
SAMPLES_PER_DAY = LAB_SAMPLES / WK_DAYS                               # 377.3
# previous run's values, for the direction of travel (reasoning file section 8)
PREV_POOLED_POSITIVITY = 370 / 2152                                   # 0.1719
PREV_CASE_W_POSITIVITY = 0.173
PREV_SAMPLES_PER_DAY = 2152 / 6                                       # 358.7

# ---- signal: post-mortem capture, safe-and-dignified-burial pillar ---------------
# Ituri transmitted on ALL SEVEN itemised days; North Kivu on five of seven (it did
# not publish burial-pillar counts on 6 or 7 October); Haut-Uele on five; Tshopo on
# four.  Alert counts are as published, i.e. INCLUDING alerts carried over from the
# previous day - the same convention as the previous run, whose Ituri figures were
# also published that way, so the two weeks are comparable.
SDB = {
    "Ituri":      {"alerts": [94, 96, 100, 106, 99, 91, 108],
                   "burials": [83, 59, 78, 78, 57, 57, 70],
                   "swabs": [68, 65, 69, 74, 62, 63, 82]},
    # North Kivu, 4, 5, 8, 9, 10 Oct: NEW alerts, swabs, and the "expected deaths"
    # denominator (new + carried over) with the burials actually completed.
    "North Kivu": {"alerts": [44, 45, 58, 36, 64],
                   "swabs": [44, 45, 58, 36, 64],
                   "expected": [88, 87, 107, 87, 101],
                   "burials": [45, 45, 56, 50, 53]},
    # Haut-Uele, 6 - 10 Oct
    "Haut-Uele":  {"alerts": [5, 4, 4, 5, 6], "swabs": [3, 2, 2, 5, 3],
                   "burials": [3, 2, 4, 3, 3]},
    # Tshopo, 5 - 8 Oct (expected bodies incl. carried over)
    "Tshopo":     {"alerts": [2, 3, 8, 7], "swabs": [2, 3, 3, 3]},
}
SWAB_RATE = {k: sum(v["swabs"]) / sum(v["alerts"]) for k, v in SDB.items()}
ITURI_BURIAL_RATE = sum(SDB["Ituri"]["burials"]) / sum(SDB["Ituri"]["alerts"])
NK_BURIAL_RATE = sum(SDB["North Kivu"]["burials"]) / sum(SDB["North Kivu"]["expected"])
NK_BACKLOG_AT_ANCHOR = 48           # bodies carried over to 11 Oct (sitrep for 10 Oct)
DEATH_WEIGHTED_SWAB = sum(
    PROV_DDEATHS[k] / PERIOD_DEATHS * SWAB_RATE[k]
    for k in SWAB_RATE if k in PROV_DDEATHS)

# Conservative variant - SAME RULE as the 2026-09-29 and 2026-10-06 runs: a province
# day on which the burial pillar did not itemise swabs is imputed at that province's
# own burial-completion rate, the only coverage measurement the pillar gives for such
# a day.  North Kivu's two silent days (6 and 7 October) are imputed at its
# burial-completion rate over "expected deaths" (249/470 = 53.0%) with the day's alert
# volume set to its mean published new-alert volume (247/5 = 49.4/day).
NK_MEAN_ALERTS = sum(SDB["North Kivu"]["alerts"]) / len(SDB["North Kivu"]["alerts"])
NK_SILENT_DAYS = 2
NK_IMPUTED_ALERTS = NK_MEAN_ALERTS * NK_SILENT_DAYS
NK_SWAB_CONS = ((sum(SDB["North Kivu"]["swabs"]) + NK_BURIAL_RATE * NK_IMPUTED_ALERTS)
                / (sum(SDB["North Kivu"]["alerts"]) + NK_IMPUTED_ALERTS))
SWAB_RATE_CONS = dict(SWAB_RATE, **{"North Kivu": NK_SWAB_CONS})
DEATH_WEIGHTED_SWAB_CONS = sum(
    PROV_DDEATHS[k] / PERIOD_DEATHS * SWAB_RATE_CONS[k]
    for k in SWAB_RATE_CONS if k in PROV_DDEATHS)

# ---- signal: capture-recapture bound on the burial-alert denominator -------------
# Two partially overlapping capture streams for DEATHS in Ituri, on the six itemised
# days on which both published (5 October carries no community-pillar figure):
#   stream A - safe-burial pillar death alerts          : 94+100+106+99+91+108 = 598
#   stream B - community-engagement pillar death alerts : 142+72+96+135+127+91 = 663,
#              reported from only 10-11 of the province's 28 affected health zones
#              (36.0 - 39.3% completeness; was 28.6 - 32.1% last run)
# B/A was 0.60 two runs ago and 1.00 last run; it is now 1.11.  A community stream
# covering ~37% of the zones signals MORE deaths than the province-wide burial pillar.
# The overlap m is not published, so the Chapman estimator can only be evaluated as a
# BOUND (technique: Polonsky JA et al., Emerg Infect Dis 2021;27(12):3063-72,
# https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article).
CR_DAYS = [0, 2, 3, 4, 5, 6]                       # indices of 4, 6, 7, 8, 9, 10 Oct
CR_A = sum(SDB["Ituri"]["alerts"][i] for i in CR_DAYS)        # 598
CR_B = 142 + 72 + 96 + 135 + 127 + 91                         # 663
CR_SWABS = sum(SDB["Ituri"]["swabs"][i] for i in CR_DAYS)     # 418
assert (CR_A, CR_B, CR_SWABS) == (598, 663, 418)


def chapman(a, b, m):
    return (a + 1) * (b + 1) / (m + 1) - 1


CR_BOUND = {m: (chapman(CR_A, CR_B, m), CR_SWABS / chapman(CR_A, CR_B, m))
            for m in (598, 550, 500, 450, 400)}

# ---- signal: the surveillance funnel (npi_summary.json / context_summary.json) ---
# INSP national alert cascade, 4 - 10 October.  NOTE the shrinking denominator: six
# provinces notified alerts on 5-7 Oct, five on 9 Oct and FOUR on 8 and 10 Oct - and
# on 10 October ITURI, the epicentre, transmitted no alert and no contact data at all.
ALERTS = [1991, 3093, 3035, 3197, 1722, 3149, 1713]
# 10 October: the report says "all 1 713 alerts were verified (97.6%)", which is
# self-contradictory; the stated PERCENTAGE is used, as the conservative reading.
VERIFIED = [1991, 3093, 3035, 3197, 1722, 3059, round(1713 * 0.976)]
VALIDATED = [256, 498, 494, 506, 270, 473, 310]
INVESTIGATED = [256, 498, 494, 506, 270, 473, 310]
TRANSFERRED = [112, 268, 256, 267, 114, 219, 143]
VERIF_RATE = sum(VERIFIED) / sum(ALERTS)                 # 0.993  (0.910 last run)
INVEST_RATE = sum(INVESTIGATED) / sum(VALIDATED)         # 1.000  (0.991)
TRANSFER_RATE = sum(TRANSFERRED) / sum(VALIDATED)        # 0.491  (0.525)
PROV_REPORTING_ALERTS = [None, 6, 6, 6, 4, 5, 4]         # provinces in the alert table

# WHO AFRO weekly external situation report 21, data as of 4 October 2026 - the first
# NEW WHO weekly vintage since report 19 (the previous run had to carry a stale one).
WHO_WK_ALERTS, WHO_WK_VERIF = 17005, 15738 / 17005       # 0.925 (was 0.848, 14-20 Sep)
WHO_WK_VALIDATED, WHO_WK_INVEST = 2857, 2835 / 2857      # 0.992
WHO_WK_ISOL24 = 1485 / 2835                              # 0.524 isolated+transferred
                                                         # (35.0% for 14-20 Sep; 51.2%
                                                         #  for 21-27 Sep)
WHO_WK_FOLLOWUP = 0.785                                  # average, 28 Sep - 4 Oct

# contact follow-up, 4 - 10 October (10 Oct excludes Ituri and Sud-Ubangi)
CONTACTS_SEEN = [24673, 23741, 26105, 24717, 24337, 26170, 15672]
CONTACTS_BASE = [30973, 29535, 31832, 30891, 29140, 31476, 19346]
FOLLOWUP = sum(CONTACTS_SEEN) / sum(CONTACTS_BASE)       # 0.814  (0.791 last run)
# contacts under follow-up per case notified in the PREVIOUS 21 DAYS, using the last
# day with full provincial coverage (9 October) because 10 October omits Ituri
CASES_21D = C_REP - SERIES["2026-09-19"][0]              # 1306
CONTACTS_PER_CASE = CONTACTS_BASE[5] / CASES_21D         # 24.1  (24.6 last run)

ITURI_RINGS = [(20, 32), (20, 40), (20, 40), (31, 34), (12, 23), (22, 34), (25, 42)]
RING_RATE_ITURI = sum(a for a, _ in ITURI_RINGS) / sum(b for _, b in ITURI_RINGS)
NK_RINGS = [(45, 63)]                                    # only 5 Oct published
RING_RATE_NK = sum(a for a, _ in NK_RINGS) / sum(b for _, b in NK_RINGS)
# North Kivu community-alert notification: 6 October repeats 4 October's figures
# verbatim (a documented data-quality fault), so only the three distinct days count.
NK_COMMUNITY_ALERTS = [(201, 750), (269, 650), (396, 650)]       # 4, 7, 10 Oct
NK_ALERT_RATE = (sum(a for a, _ in NK_COMMUNITY_ALERTS) /
                 sum(b for _, b in NK_COMMUNITY_ALERTS))         # 0.422  (0.484)
NK_HOUSEHOLD_DECON = [(18, 63), (7, 36), (17, 43)]               # 5, 7, 10 Oct
NK_HH_RATE = (sum(a for a, _ in NK_HOUSEHOLD_DECON) /
              sum(b for _, b in NK_HOUSEHOLD_DECON))             # 0.296  (0.253)
ITURI_CE_ZONES = (10 / 28, 11 / 28)       # community-engagement reporting completeness

# ---- signal: retrospective/batch reconciliation (the backfill channel) ------------
# (i) The daily cumulative increments equal the reported daily new counts on every one
#     of the seven itemised days (asserted in section 2), so no batch entered the
#     series on those days.
# (ii) WHO AFRO weekly external situation report 21 (data as of 4 October 2026)
#     reports 487 confirmed cases and 224 confirmed deaths for the week ending
#     4 October and a cumulative 8 603 / 4 148 - EXACTLY the in-repo increments from
#     2026-09-27 and the in-repo row for 2026-10-04 (asserted below).  No retrospective
#     revision of the series is visible up to 4 October.
# (iii) The one place a small reconciliation cannot be ruled out is the missing
#     3 October sitrep: 102 cases in a day against a 67/day period mean.  Its
#     province-by-province residual has the ordinary daily mix (Ituri 57, NK 39,
#     HU 5, Tshopo 1), which argues for a missing report rather than a batch, and
#     102 cases is only ~1.7% of the missing case stock either way - but it does stop
#     this run from certifying a clean eleventh batch-free week.
assert SERIES["2026-10-04"] == (8603.0, 4148.0)
assert SERIES["2026-10-04"][0] - SERIES["2026-09-27"][0] == 487
assert SERIES["2026-10-04"][1] - SERIES["2026-09-27"][1] == 224
WHO_SR21_CASES, WHO_SR21_DEATHS = 8603, 4148

# cumulative itemisation of confirmed deaths into community / intra-CTE: the previous
# run pooled 1 431 community of 2 211 itemised deaths to 2 October; the seven itemised
# days add 143 of 222.  The 34 deaths of the unreported 3 October are NOT itemised and
# are therefore excluded from the ratio (but are in the cumulative denominator below).
ITEM_COMM, ITEM_TOT = 1431 + sum(COMM_DEATHS), 2211 + WK_DEATHS       # 1574 / 2433
RHO_ITEMISED = ITEM_COMM / ITEM_TOT                                   # 0.6469
# WHO's cumulative share of confirmed deaths outside designated treatment facilities
# at 2 August 2026 was 55.4% (context_summary.json); the series gives 1 707 deaths on
# 2026-08-02, so a cumulative-consistent rho at the anchor is:
WHO_EARLY_SHARE, WHO_EARLY_DEATHS = 0.554, SERIES["2026-08-02"][1]    # 0.554, 1707
assert WHO_EARLY_DEATHS == 1707.0
RHO_CUMCONSISTENT = (WHO_EARLY_SHARE * WHO_EARLY_DEATHS +
                     RHO_ITEMISED * (D_REP - WHO_EARLY_DEATHS)) / D_REP   # 0.6104
# WHO weekly share, 28 September - 4 October 2026 (external situation report 21):
# community deaths 150 of 224 confirmed deaths.  WHO's own series: 61.3% (14-20 Sep)
# -> 64.1% (21-27 Sep) -> 67.0% (28 Sep - 4 Oct), i.e. RISING, while INSP's daily flow
# fell.  This is the first contemporaneous WHO weekly vintage in two runs.
WHO_WEEKLY_SHARE = 150 / 224                                          # 0.6696


# ----------------------------------------------------------------------------------
# 3. Delay-adjusted observed CFR (Nishiura-type denominator correction)
# ----------------------------------------------------------------------------------

def daily_incidence(dates, series):
    """Daily incident confirmed cases; the cumulative is linearly interpolated across
    the dates for which the repository carries no row at all (2026-05-15, -16, 06-12,
    -26, -28, 07-16, -28, -29).  2026-10-03 is supplied as a derived row, so the
    8442 -> 8603 step is split 102 / 59 as INSP's own n 143 forces."""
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
    cites Nishiura 2009 (re-read off source 2026-10-13:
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
CRUDE = D_REP / C_REP                                   # 0.48295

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
# Trajectory across runs: 1.14 -> 1.12 -> 1.11 -> 1.10 -> 1.11 THIS RUN (first upward
# move; a higher CFR_true means LESS of the observed 48.3% CFR has to be explained by
# missed mild cases, so this pushes case underreporting DOWN).
#   up:   North Kivu's share of hospitalised patients managed OUTSIDE standards-
#         compliant structures REVERSED, 28.3% (2 Oct) -> 31.1% (WHO, 4 Oct: 119 of
#         382); validated live alerts could NOT be referred to the Mambasa treatment
#         centre for lack of places on 9 and 10 October, and WHO lists limited capacity
#         in the Ituri structures serving Mambasa, Kilo, Mangala, Mandima and Lolwa;
#         Bas-Uele still has no standardised treatment centre and no ambulance, and its
#         ERVEBO stock was exhausted again from 8 October (coverage stalled at
#         1 500/13 202 = 11.4%); its provincial health division ran out of diesel;
#         Tshopo had 41.4% of its ambulance staff demotivated for a full week and lacks
#         a delivery kit, a delivery bed and an ultrasound scanner; WHO and INSP both
#         record nutritional-support gaps; recoveries slowed from 23.8/day to 17.9/day.
#   down: Ituri's beds remain far from binding (372 patients, 36.7% occupancy, WHO
#         4 Oct); Haut-Uele 50.7% and Tshopo 64.5% occupancy; vaccination extended to
#         Makiso-Kisangani and Mangobo (Tshopo, 5 Oct) and launched in the Mayogo
#         health area of Haut-Uele (8 Oct), 8 497 people vaccinated across 15 health
#         zones in five provinces as of 4 October; 26 active laboratories with
#         decentralised testing now including Buta.
#   NOT used: the provincial incremental CFRs, which swapped for a FOURTH consecutive
#         week (Ituri 46.0 -> 52.4%, North Kivu 54.5 -> 42.5%); they are read as a
#         detection signal, not a severity signal, in both directions.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60

# --- (b) death ascertainment, bottom-up -------------------------------------------
# RHO - non-CTE (community / ordinary-facility) share of REPORTED confirmed deaths.
# Measured inputs at this anchor:
#   INSP itemised flow, 4-10 Oct     143/222  = 0.644  (0.704 last run)
#   INSP pooled itemisation          1574/2433 = 0.647 (0.647)
#   cumulative-consistent                      = 0.610 (0.608)
#   WHO week 28 Sep - 4 Oct (NEW vintage)      = 0.670 (0.613, 14-20 Sep)
# RHO is the SAME fixed, documented blend of the three as the previous run (the
# weights were chosen so that the rule reproduces the 2026-09-29 run's 0.612 from its
# own inputs), so any movement is data, not rule.
RHO_W_CUM, RHO_W_FLOW, RHO_W_WHO = 0.65, 0.22, 0.13
RHO_MEAN = round(RHO_W_CUM * RHO_CUMCONSISTENT + RHO_W_FLOW * RHO_FLOW +
                 RHO_W_WHO * WHO_WEEKLY_SHARE, 3)
RHO_SD, RHO_LO, RHO_HI = 0.055, 0.46, 0.82     # sd held at 0.055: the INSP flow fell
                                               # 0.704 -> 0.644 while the WHO weekly
                                               # share ROSE 0.613 -> 0.670, so the two
                                               # contemporaneous measurements now
                                               # disagree by 0.026 in opposite
                                               # directions from the blend
# WHO's definition of a "community death" is any death outside a DESIGNATED Ebola
# treatment facility - "including at home, in the community or in another (non-Ebola)
# health facility" - and about 30% of them occur in non-designated health facilities.
# INSP's "intra-CTE" category is narrower, so INSP's split is if anything a floor on
# the non-designated share - which is exactly the direction in which the two
# contemporaneous measurements differ this week.

# A - capture probability of a death INSIDE a CTE: near-complete (confirmed inpatients
# with recorded outcomes).  Unchanged across runs.
A_MEAN, A_LO90, A_HI90 = 0.97, 0.92, 0.997

# S - capture probability of a death in the non-CTE stream (alert raised -> burial team
# reaches the body -> post-mortem swab -> test).  Observed this period:
#   Ituri      483/694 = 0.696 swab/alert on ALL SEVEN itemised days (0.672 last run);
#              burial/alert 482/694 = 0.695 (0.693); 22, 32, 26 and 23 explicit burial
#              failures on 7-10 October, attributed to refusals at Bambu, Mambasa,
#              Mangala, Fataki, Mandima, Komanda, Nyankunde, Mongbwalu and Nia-Nia
#   North Kivu 247/247 = 1.000 - swabbing "recorded no failure at all" - but on only
#              FIVE of seven days, and the province is accumulating an unburied
#              backlog (51 bodies carried to 9 Oct, 37 to 10 Oct, 48 to 11 Oct) with
#              burial completion of only 249/470 = 53.0% of expected deaths, its teams
#              working under escort throughout 7-10 October after two assaults
#   Haut-Uele  15/24 = 0.625 on five days (0.724 last run); on 8 October two of the
#              four bodies were "already sampled at the transit centre", so crediting
#              them gives 17/24 = 0.708 (printed as a sensitivity)
#   Tshopo     11/20 = 0.550; five bodies could not be swabbed on 4 and 5 October
#   death-weighted across provinces  0.803 (observed) / 0.753 (conservative NK)
#   WHO week to 20 Sep (NOT refreshed in report 21): 1 176 safe burials after 1 359
#              death alerts (86.5%) - still the latest WHO burial-coverage vintage
# S is anchored to the CONSERVATIVE death-weighted ratio minus the same 0.013 margin
# the two previous runs applied for the fact that every one of these ratios is
# conditioned on an alert having been raised at all (the Chapman bound above).
S_MARGIN = 0.013
S_MEAN = round(DEATH_WEIGHTED_SWAB_CONS - S_MARGIN, 3)
S_LO90, S_HI90 = 0.560, 0.885          # 5th percentile pulled 0.575 -> 0.560 because
                                       # the Chapman maximal-nesting bound tightened
                                       # from 67.1% to 63.0%; not pulled further
                                       # because stream B's zone coverage improved
                                       # 32% -> 37%, so part of B's growth is wider
                                       # reporting of the same deaths (more overlap)
                                       # rather than more deaths missed

# KAPPA - residual permanent loss not captured by (rho, a, s): the pre-detection period
# (cluster from 1 April 2026, health signal 5 May, notification 8 May, confirmation
# 14-15 May; a retrospective review at Mongbwalu surfaced 45 previously unnotified
# community deaths) and deaths epidemiologically linked but never laboratory-confirmed
# and so excluded from the confirmed count.  This is a FIXED deficit, so it is diluted
# arithmetically by the growth of the cumulative death count since the previous anchor.
KAPPA_PREV, KAPPA_PREV_DEATHS = 0.967, 4080.0
KAPPA_MEAN = round(1.0 - (1.0 - KAPPA_PREV) * KAPPA_PREV_DEATHS / D_REP, 3)
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0

# --- (c) case ascertainment, strand 2: surveillance-funnel + literature prior ------
# 0.565 -> 0.555.  Two movements of OPPOSITE sign, the second slightly larger:
#  (+0.015) THE TESTING NET WIDENED AGAIN AND THE ALERT CASCADE RECOVERED - i.e. the
#     exact signal that drove last week's cut reversed.  Samples analysed in the three
#     actively transmitting provinces rose from 358.7/day to 377.3/day (+5.2%) while
#     pooled positivity FELL 17.2% -> 15.9% and the case-weighted figure 17.3% ->
#     16.1%; national throughput rose 371/day -> 403/day with positivity 16.8% ->
#     15.4%.  INSP alert verification 91.0% -> 99.3%, investigation 99.1% -> 100.0%,
#     contact follow-up 79.1% -> 81.4%, Ituri IPC ring opening 55.4% -> 61.2%, Ituri's
#     community-engagement pillar now reporting from 36-39% of its affected health
#     zones (was 28.6-32.1%), North Kivu household decontamination 25.3% -> 29.6%,
#     post-mortem-only confirmations 33.6% -> 33.0%.  WHO's own weekly cascade
#     (report 21, first new vintage in two runs) confirms it: verification 84.8% ->
#     92.5%, investigation 99.5% -> 99.2%, and isolation+transfer recovered from the
#     35.0% of 14-20 September to 51.2% and now 52.4%.
#  (-0.025) AN OUTBREAK-SPECIFIC EXTERNAL ASCERTAINMENT ESTIMATE, NOT USED BY ANY
#     PREVIOUS RUN, SITS WELL BELOW THIS PRIOR.  Africa CDC, 20 August 2026, reporting
#     modelling with the DRC's INRB and Imperial College London: "only 30 to 40 percent
#     of cases currently being detected", true cases "could already exceed 10 000 and
#     may be as high as 15 000" against 5 105 confirmed that day - i.e. a stated
#     detection fraction of 0.30-0.40 and a count-implied 0.34-0.51.  WHO's emergencies
#     chief put the scale at "two to four times" the found cases in July 2026 (0.25-
#     0.50).  Both are older vintages, and ascertainment improves as a response matures
#     (Dalziel 2018), which is why the adjustment is -0.025 and not larger; but both
#     are specific to THIS outbreak and both are below the funnel prior, so the prior
#     is pulled down and its lower tail widened.
#  ALSO WORSE, and holding the net movement small: INSP transfer of validated suspects
#     52.5% -> 49.1%; the national alert table covered only four provinces on 8 and
#     10 October and ITURI transmitted neither alerts nor contacts on 10 October, so
#     part of the verification gain is a shrinking denominator; a whole reporting day
#     (3 October) is missing; the Avakubi and Zunguluka points of control (Ituri) are
#     non-functional for insecurity and Butuhe (North Kivu) since 26 September;
#     Bas-Uele has 19 of 41 functional control points, 0 of 11 reinforced points of
#     entry, a non-operational PNHF, "weak and late" community-death alerting and
#     contacts suspected of being hidden in the community; Tshopo's point-of-entry
#     reporting collapsed to 44.4% on Sunday 5 October; transfers were refused at
#     Ituri's crossings (only 20.0% of validated point-of-entry alerts transferred on
#     10 October); a person who had escaped from Ebola care died in the community at
#     Kabondo and the tracing team was attacked; Dakwa (Bas-Uele) became the 65th
#     affected health zone and Adja (Ituri) reactivated; and the Kenya export is a
#     documented true DRC case that travelled symptomatic from 20 September to 3
#     October across three provinces and two countries WITHOUT being detected by DRC
#     surveillance.
# External anchors for the LEVEL (all population-level, cited in the reasoning file):
#   Africa CDC / INRB / Imperial, 20 Aug 2026 - 30-40% of cases detected;
#   WHO (Ihekweazu), Jul 2026 - outbreak "two to four times" the found cases;
#   Imperial College / WHO, 19 May 2026 - 400-800 (>1 000 not excluded) against 336
#     suspected, by exported-case inference and by back-calculation from deaths;
#   CDC MMWR 75(35), 10 Sep 2026 - 10.6 contacts per confirmed case against a target
#     of >=20, and only 15-20% of newly confirmed cases previously known as contacts;
#   Polonsky JA et al. EID 2021 (DRC 2018-20): 99% of case-patients with any contact
#     traced but only 48-49% of those with infected contacts;
#   Gignoux E et al. EID 2015 (Montserrado 2014): reporting ~0.26 (0.20-0.37);
#   Dalziel BD et al. PLoS NTD 2018 (6 491 Sierra Leone community burials): 0.27-0.68
#     in Oct 2014 rising to >=0.83 by Mar 2015 - reporting improves as a response
#     matures, and improves LAST at the periphery;
#   Meltzer MI et al. MMWR Suppl 2014: bed-occupancy correction factor 2.5 (0.40);
#   Nishiura H et al., New Microbes New Infect, 7 Jul 2026 - for THIS outbreak,
#     "the actual incidence is substantially greater than reported count".
STRAND2_MEAN, STRAND2_LO90, STRAND2_HI90 = 0.555, 0.280, 0.790
W_STRAND1 = 0.65          # weight on the outbreak's own CFR-deconvolution signal

# --- (d) backfill credit: current gap -> PERMANENT undercount ----------------------
# A case sitting in a provincial database today and reconciled next week is late
# reporting, not a permanent miss, so a share BETA of the currently-missing stock is
# credited back.  Batch reconciliation has now been absent for ELEVEN weeks, and WHO
# AFRO external situation report 21 reproduces the in-repo series exactly at both ends
# of the week ending 4 October.  Mechanically: averaging the batch flow over twelve
# weeks (272, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0 cases) gives ~23 cases/week; with a 2-3
# week reconciliation lag the pending stock is ~45-70 against a missing stock of
# 8 978/0.59 - 8 978 ~ 6 240, i.e. a mechanical beta ~ 0.007-0.011.  BETA is held well
# above that because the flow is demonstrably lumpy (the 22 July Ituri/North Kivu
# database integration moved cases 2 536 -> 2 905 and deaths 1 033 -> 1 269 in a single
# day) and because end-of-outbreak retrospective review has recovered cases in this
# very outbreak (45 unnotified community deaths at Mongbwalu).  0.063 -> 0.060: only a
# small trim, rather than the larger one an eleventh clean week would justify, because
# the missing 3 October sitrep leaves a 102-case single-day step this run cannot
# itemise or rule out as a partial reconciliation.
# BETA for deaths is set EQUAL to BETA for cases by judgement rather than read off
# WHO's retrospective death additions, because INSP shows part of the death backfill is
# deaths of ALREADY-COUNTED cases attached retrospectively - outcome ascertainment,
# not recovered undercount (uncertainty 9.4 of the reasoning file).
BETA_MEAN, BETA_LO90, BETA_HI90 = 0.060, 0.015, 0.177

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

print("=" * 88)
print(f"UNDERREPORTING NOWCAST  forecast_date {FORECAST_DATE}  anchor {ANCHOR}  DRC")
print("=" * 88)
print(f"anchor counts                  : {C_REP:,.0f} confirmed cases / "
      f"{D_REP:,.0f} confirmed deaths / {R_REP:,.0f} recovered")
print(f"crude confirmed CFR            : {CRUDE:.4f}")
print(f"delay-adjusted CFR (w0={RHO_MEAN}, mu=6): {CFR_ADJ:.4f}  "
      f"(effective denominator {DENOM:,.0f} = {DENOM / C_REP:.1%} of reported cases)")
print("  sensitivity                  : " +
      ", ".join(f"{k} -> {v:.4f}" for k, v in SENS_CFR.items()))
print(f"anchor period 3-10 Oct ({PERIOD_DAYS} d)  : {PERIOD_CASES} cases "
      f"({CASES_PER_DAY:.1f}/d v {PREV_WK_CASES / PREV_WK_DAYS:.1f}/d), "
      f"{PERIOD_DEATHS} deaths ({DEATHS_PER_DAY:.1f}/d v "
      f"{PREV_WK_DEATHS / PREV_WK_DAYS:.1f}/d); incremental CFR {INCR_CFR:.3f}")
print(f"  3 Oct sitrep MISSING: derived {GAP_CASES} cases / {GAP_DEATHS} deaths, "
      f"provincial residual {GAP_PROV}")
print(f"  itemised days (4-10 Oct)             : {WK_CASES} cases, {WK_DEATHS} deaths, "
      f"incremental CFR {INCR_CFR_ITEMISED:.3f}")
print(f"  community share of itemised deaths   : {RHO_FLOW:.3f}   "
      f"(pooled itemised {RHO_ITEMISED:.3f}; cumulative-consistent "
      f"{RHO_CUMCONSISTENT:.3f}; WHO wk 28 Sep-4 Oct {WHO_WEEKLY_SHARE:.3f}) "
      f"-> rho {RHO_MEAN}")
print(f"  post-mortem-only confirmations       : {PM_SHARE:.3f} of new confirmations")
print(f"  provincial incremental CFR           : " +
      ", ".join(f"{k} {v:.3f}" for k, v in INCR_CFR_PROV.items()))
print(f"  positivity (burden provinces)        : " +
      ", ".join(f"{k} {v:.3f}" for k, v in POSITIVITY.items()) +
      f"; pooled {POOLED_POSITIVITY:.3f} on {LAB_SAMPLES:,} samples "
      f"({SAMPLES_PER_DAY:.1f}/d, was {PREV_POOLED_POSITIVITY:.3f} on "
      f"{PREV_SAMPLES_PER_DAY:.1f}/d); case-weighted {CASE_WEIGHTED_POSITIVITY:.3f}")
print(f"  swab/alert Ituri {SWAB_RATE['Ituri']:.3f} (burial/alert "
      f"{ITURI_BURIAL_RATE:.3f}), NK {SWAB_RATE['North Kivu']:.3f} on 5/7 days "
      f"(burial/expected {NK_BURIAL_RATE:.3f}, backlog {NK_BACKLOG_AT_ANCHOR} bodies; "
      f"conservative {NK_SWAB_CONS:.3f}), HU {SWAB_RATE['Haut-Uele']:.3f} "
      f"(17/24={17/24:.3f} crediting transit-centre samples), "
      f"TS {SWAB_RATE['Tshopo']:.3f}")
print(f"    death-weighted {DEATH_WEIGHTED_SWAB:.3f} (conservative "
      f"{DEATH_WEIGHTED_SWAB_CONS:.3f}) -> s {S_MEAN}")
print(f"  Chapman bound on Ituri swab coverage (A={CR_A}, B={CR_B}, swabs={CR_SWABS}, "
      f"B/A={CR_B / CR_A:.2f}): "
      + ", ".join(f"m={m}: N={n:.0f} -> {c:.3f}" for m, (n, c) in CR_BOUND.items()))
print(f"  funnel: verification {VERIF_RATE:.3f}, investigation {INVEST_RATE:.3f}, "
      f"transfer {TRANSFER_RATE:.3f}, follow-up {FOLLOWUP:.3f}, "
      f"contacts/case(21d) {CONTACTS_PER_CASE:.1f}")
print(f"  WHO wk 28 Sep-4 Oct: verification {WHO_WK_VERIF:.3f}, investigation "
      f"{WHO_WK_INVEST:.3f}, isolation+transfer {WHO_WK_ISOL24:.3f} "
      f"(35.0% for 14-20 Sep), follow-up {WHO_WK_FOLLOWUP:.3f}")
print(f"  rings Ituri {RING_RATE_ITURI:.3f}, NK {RING_RATE_NK:.3f} (1 day); "
      f"NK community alerts {NK_ALERT_RATE:.3f}; NK household decon {NK_HH_RATE:.3f}; "
      f"Ituri CE zone coverage {ITURI_CE_ZONES[0]:.1%}-{ITURI_CE_ZONES[1]:.1%}")
print(f"  kappa {KAPPA_MEAN} (fixed pre-detection deficit diluted by D 4080 -> "
      f"{D_REP:.0f})")
print(f"  WHO ext. sitrep 21 reproduces the series: {WHO_SR21_CASES}/{WHO_SR21_DEATHS} "
      f"at 4 Oct and 487/224 for the week ending 4 Oct - both asserted")
print("-" * 88)
for name, arr in (("CFR_true", cfr_true), ("CFR_obs_adj", cfr_obs), ("p/q", ratio),
                  ("q_gap (current)", q_gap), ("p_cfr (strand 1)", p_cfr),
                  ("strand 2", strand2), ("p_gap (current)", p_gap), ("beta", beta),
                  ("p permanent", p), ("q permanent", q)):
    lo, m5, hi = np.quantile(arr, [0.05, 0.5, 0.95])
    print(f"{name:<18} median {m5:.4f}   90% [{lo:.4f}, {hi:.4f}]")
print("-" * 88)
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
print("-" * 88)
print(f"cases  reporting_rate median {med_p:.3f} -> factor "
      f"{by[('cases', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('cases', 'underreporting_factor')][0]:.2f} - "
      f"{by[('cases', 'underreporting_factor')][18]:.2f})")
print(f"deaths reporting_rate median {med_q:.3f} -> factor "
      f"{by[('deaths', 'underreporting_factor')][9]:.2f} "
      f"(90% {by[('deaths', 'underreporting_factor')][0]:.2f} - "
      f"{by[('deaths', 'underreporting_factor')][18]:.2f})")
print(f"deaths are ascertained {med_q / med_p:.2f}x better than cases")
print("-" * 88)
print("sensitivities (medians):")
for b in (0.0, BETA_MEAN, float(np.quantile(beta, 0.95))):
    pp = p_gap + b * (1 - p_gap)
    qq = q_gap + b * (1 - q_gap)
    print(f"  beta={b:.3f} -> cases factor {1 / np.median(pp):.2f}, "
          f"deaths factor {1 / np.median(qq):.2f}")
for s_alt, lbl in ((round(DEATH_WEIGHTED_SWAB - S_MARGIN, 3), "NK silent days as good "
                    "as its published ones"),
                   (S_MEAN, "published (conservative NK imputation)")):
    s_a = beta_from_mean_q90(s_alt, S_LO90, S_HI90)
    R_a = rho * a / ((1.0 - rho) * s_a)
    q_a = np.clip(kappa * (a + s_a * R_a) / (1.0 + R_a), 1e-6, 1.0)
    q_a = q_a + beta * (1.0 - q_a)
    print(f"  s={s_alt:.3f} ({lbl}) -> deaths factor {1 / np.median(q_a):.2f}")
for lam in (1.00, LAMBDA_MEAN, 1.25):
    ct = trunc_norm(CFR_BENCH_MEAN, CFR_BENCH_SD, 0.15, 0.60) * lam
    rt = np.clip(ct / cfr_obs, 0.0, 1.0)
    pa = np.minimum(np.exp(W_STRAND1 * np.log(np.clip(q_gap * rt, 1e-6, 1.0)) +
                           (1 - W_STRAND1) * np.log(strand2)), q_gap)
    pa = pa + beta * (1.0 - pa)
    print(f"  lambda={lam:.2f} -> cases factor {1 / np.median(pa):.2f}")
for s2 in (0.500, STRAND2_MEAN, 0.600):
    st = beta_from_mean_q90(s2, STRAND2_LO90, STRAND2_HI90)
    pa = np.minimum(np.exp(W_STRAND1 * np.log(p_cfr) + (1 - W_STRAND1) * np.log(st)),
                    q_gap)
    pa = pa + beta * (1.0 - pa)
    print(f"  strand2={s2:.3f} -> cases factor {1 / np.median(pa):.2f}")
print("-" * 88)
print("SELF-CHECK:", "PASS - " + str(len(ROWS)) + " rows" if not fails
      else "FAIL\n  " + "\n  ".join(fails))
print("written:", OUT)
