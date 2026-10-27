#!/usr/bin/env python3
# =====================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
# forecast_date 2026-10-27   |   information cutoff 2026-10-27 00:00 UTC
#
# Estimand: of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date
#           (by symptom onset for cases, by date of death for deaths), whether or not
#           they were ever tested, the fraction EVER reported as a confirmed case /
#           confirmed death - INCLUDING reports that arrive after the anchor.
#           Reports still pending are NOT underreporting here; they belong to the
#           separate late-reporting / nowcast-delay task, which another agent runs.
#           The two estimands are non-overlapping by construction: this script
#           estimates the share that is NEVER reported, and explicitly credits back
#           (parameter BETA, section 8) the share of the currently-missing stock that
#           retrospective reconciliation will still recover.
#           This is a PRESENT-STATE nowcast keyed to anchor_date.  It is NOT a
#           four-week forecast of counts, regime or spillover; it has no +1..+4
#           horizons and no `horizon` / `days_from_anchor` column.
#
# Outputs (written by this script):
#   forecasts/underreporting/2026-10-27_full.csv   (6 rows: 2 metrics x 3 quantities)
#
# Every CURRENT-OUTBREAK figure below traces to an in-repo file and is asserted
# against the national cumulative series before it is used:
#   data/processed/DRC_numerical_data_daily.csv            (INSP sitrep series)
#   data/spread-summaries/spread_summary.json              (INSP / WHO AFRO / AfricaCDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
#   data/pharma-summaries/pharma_summary.json                       "
#
# Published METHODS / BENCHMARKS / EXTERNAL ANCHORS taken from the web (none of them a
# current-outbreak count for the series), each cited with URL + date:
#   Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE 2009;4(8):e6852
#     (PMID 19718434) - delay-adjusted CFR denominator correction, as implemented in
#     the epiverse-trace `cfr` package `cfr_static()`:
#     https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
#   Izudi J & Bajunirwe F, J Infect Public Health 2024;17(1):25-34 (PMID 37992431)
#     pooled BDBV CFR 32.8% (95% CI 25.8-40.2) over 42 Ebola outbreaks 1976-2022
#     https://www.sciencedirect.com/science/article/pii/S1876034123003581
#   Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333
#     2012 Isiro (Haut-Uele, DRC) BDBV outbreak - ETC-treated confirmed CFR 50.0%
#     against community probable 93.8%
#   MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969-72 (2007 Uganda BDBV index)
#   Polonsky JA, Boehning D, Keita M, et al., Emerg Infect Dis 2021;27(12):3063-72
#     capture-recapture completeness of contact tracing, DRC 2018-2020
#     https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
#   Gignoux E, Idowu R, Bawo L, et al., Emerg Infect Dis 2015;21(12):2265-7
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/
#   Dalziel BD, Scarpino SV, Hebert-Dufresne L, et al., PLoS Negl Trop Dis
#     2018;12(1):e0006161  https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161
#   Meltzer MI, et al., MMWR Suppl 2014;63(3):1-14 (bed-occupancy correction 2.5)
#   Richardson ET, et al., PLoS Negl Trop Dis 2016;10(11):e0005087 (Sukudu serosurvey)
#   CDC MMWR 75(35), published 10 September 2026
#     https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
#   WHO Disease Outbreak News DON618, published 25 September 2026
#     https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
#   Africa CDC / INRB / Imperial College London, 20-22 August 2026 - "only 30 to 40
#     percent of cases currently being detected", true cases "could already exceed
#     10 000 and may be as high as 15 000" against 5 105 confirmed that day
#     https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc
#     https://news.cgtn.com/news/2026-08-22/DR-Congo-Ebola-cases-top-5-200-Africa-CDC-warns-outbreak-far-larger-1POb7AKAJwc/p.html
#   Imperial College London / WHO, 19 May 2026 (~400-800 true cases, >1 000 not excluded)
#     https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/
#   BlueDot, as of 9 June 2026 - 1 345 cases (95% CI 735-2 255) ~ 2x confirmed
#     (=> ~0.50); border-closure sensitivity 2 689 (1 471-4 512) (=> ~0.25)
#     https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/
#   ECDC, "Overview of available modelling evidence...", 17 June 2026 - one model put
#     cumulative INFECTIONS as of 13 June at 3.0-10.2x reported cases (90% CrI)
#     https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread
#   Nishiura H, et al., New Microbes New Infect, 7 July 2026 (this outbreak; R0 3.26
#     vs 8.90 depending only on whether suspected cases are counted)
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#   DEMOGRAPHIC PLAUSIBILITY CEILING, new this run (section 4.3), both population-level
#   background statistics, neither a current-outbreak count:
#     Ituri Province population 4 392 200 (2020 estimate)
#       https://en.wikipedia.org/wiki/Ituri_Province   (retrieved 2026-10-27)
#     DR Congo crude death rate ~8.5 per 1 000 per year (World Bank, 2023)
#       https://www.macrotrends.net/global-metrics/countries/cod/democratic-republic-of-congo/death-rate
#       (retrieved 2026-10-27)
#   EXTERNAL CORROBORATION of the in-repo series this week (figures NOT taken from the
#   web - they are quoted only because they reproduce the in-repo cells exactly):
#     ECDC communicable disease threats, data to 20 October 2026: 9 704 confirmed cases
#     and 4 687 deaths  https://www.ecdc.europa.eu/en/epipulse_event/2090 (ret. 2026-10-27)
#
# Run with python3 (numpy only; no scipy).  Deterministic: rng seed 20261027.
# =====================================================================================

import csv
import datetime as dt
import math
import os
import sys

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FORECAST_DATE = "2026-10-27"
ANCHOR_DATE = "2026-10-24"
COUNTRY = "DRC"
RNG = np.random.default_rng(20261027)
NDRAW = 600_000

OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")


def hdr(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


# =====================================================================================
# 1.  IN-REPO SERIES, ANCHOR, AND DATA REPAIRS
# =====================================================================================
hdr("1.  In-repo national series, anchor, repairs")

RAW = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        RAW[row["date"]] = (
            row["national_cumulative_confirmed_cases"],
            row["national_cumulative_confirmed_deaths"],
            row["national_cumulative_recovered_cases"],
            row["national_suspected_cases_in_isolation"],
        )

# --- anchor cells asserted straight off the raw CSV, before any repair -------------
assert RAW[ANCHOR_DATE][0] == "9964" and RAW[ANCHOR_DATE][1] == "4841", RAW[ANCHOR_DATE]
assert RAW[ANCHOR_DATE][2] == "2670" and RAW[ANCHOR_DATE][3] == "1008"
assert RAW["2026-10-23"][0] == "9876" and RAW["2026-10-23"][1] == "4803"
assert RAW["2026-10-18"][0] == "9552" and RAW["2026-10-18"][1] == "4602"  # previous anchor
assert max(d for d, v in RAW.items() if v[0] and v[1]) == ANCHOR_DATE, \
    "no later date in the CSV carries either cumulative"

# --- the two surviving blank-cell repairs, each sourced to a named INSP sitrep ------
# 2026-10-07 blank pair -> sitrep n 146 = 8 787 / 4 242 ; 2026-10-08 -> n 147 = 8 845 / 4 275
REPAIRS = {"2026-10-07": (8787, 4242), "2026-10-08": (8845, 4275)}
for d, (c, k) in REPAIRS.items():
    assert RAW[d][0] == "" and RAW[d][1] == "", f"{d} is expected to be a blank pair"

SERIES = {}
for d, v in RAW.items():
    if v[0] and v[1]:
        SERIES[d] = (int(v[0]), int(v[1]))
    elif d in REPAIRS:
        SERIES[d] = REPAIRS[d]
SERIES = dict(sorted(SERIES.items()))

ANCHOR_CASES, ANCHOR_DEATHS = SERIES[ANCHOR_DATE]
PREV_ANCHOR = "2026-10-18"
PREV_CASES, PREV_DEATHS = SERIES[PREV_ANCHOR]
NDAYS = (dt.date.fromisoformat(ANCHOR_DATE) - dt.date.fromisoformat(PREV_ANCHOR)).days
CASE_INC = ANCHOR_CASES - PREV_CASES
DEATH_INC = ANCHOR_DEATHS - PREV_DEATHS
assert (ANCHOR_CASES, ANCHOR_DEATHS, NDAYS, CASE_INC, DEATH_INC) == (9964, 4841, 6, 412, 239)

print(f"  anchor {ANCHOR_DATE}: {ANCHOR_CASES} confirmed cases, {ANCHOR_DEATHS} confirmed deaths")
print(f"  crude confirmed CFR {ANCHOR_DEATHS/ANCHOR_CASES:.5f}"
      f"   (previous anchor {PREV_DEATHS/PREV_CASES:.5f})")
print(f"  recovered {RAW[ANCHOR_DATE][2]}, suspected cases in isolation {RAW[ANCHOR_DATE][3]}")
print(f"  anchor period {PREV_ANCHOR} -> {ANCHOR_DATE}: {NDAYS} days,"
      f" +{CASE_INC} cases ({CASE_INC/NDAYS:.2f}/d, prev 71.75/d),"
      f" +{DEATH_INC} deaths ({DEATH_INC/NDAYS:.2f}/d, prev 33.25/d)")
print(f"  incremental CFR {DEATH_INC/CASE_INC:.4f}   (prev period 266/574 = 0.4634)")

# --- anchor period, itemised day by day from the INSP sitreps n 158-163 ------------
# (spread_summary.json, DRC country entry; community = post-mortem-swab-confirmed)
PERIOD = {   # reporting day: (new cases, community deaths, intra-CTE deaths, samples)
    "2026-10-19": (85, 29, 15, 514),
    "2026-10-20": (67, 23, 18, 462),
    "2026-10-21": (71, 23, 18, 580),
    "2026-10-22": (51, 12, 18, 545),
    "2026-10-23": (60, 31, 15, 450),
    "2026-10-24": (88, 26, 12, 512),
}
assert len(PERIOD) == NDAYS
tot_new = sum(v[0] for v in PERIOD.values())
tot_com = sum(v[1] for v in PERIOD.values())
tot_cte = sum(v[2] for v in PERIOD.values())
tot_smp = sum(v[3] for v in PERIOD.values())
assert (tot_new, tot_com, tot_cte, tot_smp) == (422, 144, 96, 3063)

# >>> the ONE internal inconsistency of the window, localised exactly <<<
#   n 160 (21 Oct) states 71 new cases (Ituri 40 + Nord-Kivu 27 + Haut-Uele 4) and
#   41 deaths of the day, but the cumulative moves only 9 704 -> 9 765 (+61) and
#   4 687 -> 4 727 (+40).  Both shortfalls sit in NORTH KIVU, whose provincial
#   cumulative moves 2 146 -> 2 163 (+17) against the 27 cases its own line reports.
#   Every other day of the window reconciles to the unit.
assert tot_new - CASE_INC == 10 and tot_com + tot_cte - DEATH_INC == 1
for d, (nc, cd, ctd, _) in PERIOD.items():
    prev = (dt.date.fromisoformat(d) - dt.timedelta(days=1)).isoformat()
    dc = SERIES[d][0] - SERIES[prev][0]
    dd = SERIES[d][1] - SERIES[prev][1]
    if d == "2026-10-21":
        assert (nc - dc, cd + ctd - dd) == (10, 1)
    else:
        assert (nc, cd + ctd) == (dc, dd), (d, nc, dc, cd + ctd, dd)
print(f"  itemised days {len(PERIOD)}/{NDAYS}; daily sums reconcile to the cumulative on"
      f" 5 of 6 days EXACTLY; the single discrepancy (+10 cases, +1 death) is 21 Oct, N Kivu")

# --- provincial cumulatives at the anchor reconcile EXACTLY to the national --------
PROV_CUM = {"Ituri": (7179, 3355), "North Kivu": (2251, 1262), "Haut-Uele": (436, 190),
            "Tshopo": (77, 27), "Bas-Uele": (13, 4), "South Kivu": (3, 1),
            "Sud Ubangi": (2, 1), "Nord Ubangi": (3, 1)}
assert sum(v[0] for v in PROV_CUM.values()) == ANCHOR_CASES
assert sum(v[1] for v in PROV_CUM.values()) == ANCHOR_DEATHS
PROV_CUM_PREV = {"Ituri": (6960, 3217), "North Kivu": (2084, 1176), "Haut-Uele": (415, 177),
                 "Tshopo": (73, 25), "Bas-Uele": (13, 4), "South Kivu": (3, 1),
                 "Sud Ubangi": (2, 1), "Nord Ubangi": (2, 1)}
assert sum(v[0] for v in PROV_CUM_PREV.values()) == PREV_CASES
assert sum(v[1] for v in PROV_CUM_PREV.values()) == PREV_DEATHS
print("  provincial cumulatives reconcile EXACTLY to the national at BOTH anchors")

# --- provincial laboratory positives vs provincial case increments ----------------
LAB_POS = {"Ituri": [43, 37, 40, 27, 28, 44], "North Kivu": [33, 29, 27, 20, 29, 39],
           "Haut-Uele": [6, 0, 4, 4, 2, 5], "Tshopo": [2, 1, 0, 0, 1, 0]}
for p, pos in LAB_POS.items():
    inc = PROV_CUM[p][0] - PROV_CUM_PREV[p][0]
    gap = sum(pos) - inc
    assert gap == (10 if p == "North Kivu" else 0), (p, sum(pos), inc)
assert sum(sum(v) for v in LAB_POS.values()) + 1 == tot_new   # +1 = the Nord-Ubangi case (19 Oct)
print("  provincial laboratory positives reproduce the provincial case increments to the"
      " unit, except the same 10 in North Kivu on 21 Oct")

DEATH_INC_PROV = {p: PROV_CUM[p][1] - PROV_CUM_PREV[p][1] for p in PROV_CUM}
DEATH_W = {p: v / DEATH_INC for p, v in DEATH_INC_PROV.items() if v > 0}
assert abs(sum(DEATH_W.values()) - 1.0) < 1e-12
print("  death weights for the period: "
      + ", ".join(f"{p} {w:.4f}" for p, w in sorted(DEATH_W.items(), key=lambda kv: -kv[1])))


# =====================================================================================
# 2.  METHOD
#   p = C_rep/C_true, q = D_rep/D_true.
#   CFR_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj * (p/q)  =>  p/q = CFR_true/CFR_obs_adj
#   q is built bottom-up (section 4); p is recovered from the ratio (section 6) and
#   blended with an independent surveillance-funnel + external-anchor prior (7);
#   section 8 credits back the share that retrospective reconciliation will recover.
#
# 3.  DELAY-ADJUSTED OBSERVED CFR
#     CFR_adj(T) = D(T) / sum_i c_i F(T - t_i),  F = w0 * delta_0 + (1-w0) * Gamma(6, 4)
#     w0 = RHO, the non-CTE share of confirmed deaths (section 4.1), because a majority
#     of confirmed deaths are community deaths confirmed by post-mortem swab, i.e. case
#     and death notified the SAME day.
#     >>> THIS is what stops deaths that have not yet occurred, or not yet been
#     >>> reported, among recent cases from being read as underreporting. <<<
# =====================================================================================
hdr("3.  Delay-adjusted observed CFR")


def daily_incidence(series, anchor):
    """Daily incident confirmed cases from the repaired cumulative series.
    Cumulative linearly interpolated across the absent reporting days."""
    d0 = dt.date.fromisoformat(min(series))
    d1 = dt.date.fromisoformat(anchor)
    days = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    cum = []
    for d in days:
        k = d.isoformat()
        cum.append(float(series[k][0]) if k in series else float("nan"))
    idx = [i for i, v in enumerate(cum) if not math.isnan(v)]
    for i, v in enumerate(cum):
        if math.isnan(v):
            lo = max(j for j in idx if j < i)
            hi = min(j for j in idx if j > i)
            cum[i] = cum[lo] + (cum[hi] - cum[lo]) * (i - lo) / (hi - lo)
    inc = [cum[0]] + [cum[i] - cum[i - 1] for i in range(1, len(cum))]
    return days, inc


MISSING_ROWS = [d.isoformat() for d in
                (dt.date.fromisoformat(min(SERIES)) + dt.timedelta(days=i)
                 for i in range((dt.date.fromisoformat(ANCHOR_DATE)
                                 - dt.date.fromisoformat(min(SERIES))).days + 1))
                if d.isoformat() not in SERIES]
print(f"  {len(MISSING_ROWS)} absent reporting days, interpolated: {MISSING_ROWS}")
assert ANCHOR_DATE not in MISSING_ROWS and not any(m >= "2026-10-19" for m in MISSING_ROWS)

DAYS, INC = daily_incidence(SERIES, ANCHOR_DATE)
assert abs(sum(INC) - ANCHOR_CASES) < 1e-6


def gamma_cdf(x, shape, scale):
    """Regularised lower incomplete gamma P(shape, x/scale) - series/CF, no scipy."""
    if x <= 0:
        return 0.0
    x = x / scale
    if x < shape + 1.0:
        term = 1.0 / shape
        s = term
        n = shape
        for _ in range(500):
            n += 1.0
            term *= x / n
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-x + shape * math.log(x) - math.lgamma(shape))
    tiny = 1e-300
    b = x + 1.0 - shape
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - shape)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    q = math.exp(-x + shape * math.log(x) - math.lgamma(shape)) * h
    return 1.0 - q


def cfr_adjusted(w0, mean_delay, sd_delay):
    shape = (mean_delay / sd_delay) ** 2
    scale = sd_delay ** 2 / mean_delay
    T = len(DAYS) - 1
    denom = 0.0
    for i, c in enumerate(INC):
        lag = T - i
        F = w0 + (1.0 - w0) * gamma_cdf(lag, shape, scale)
        denom += c * F
    return ANCHOR_DEATHS / denom, denom


MEAN_DELAY, SD_DELAY = 6.0, 4.0


# =====================================================================================
# 4.  DEATH ASCERTAINMENT, BOTTOM-UP  ->  q_gap
# =====================================================================================
hdr("4.  Death ascertainment (bottom-up)")

# -------------------------------------------------------------------------------
# 4.1  RHO - non-CTE ("community") share of REPORTED confirmed deaths
#      Fixed, documented three-way blend, UNCHANGED in form since the 2026-09-29 run
#      (the weights were chosen then so that the rule reproduced that run's published
#      0.612 from its own inputs), so any movement is DATA, not rule.
# -------------------------------------------------------------------------------
W_CUM, W_FLOW, W_WHO = 0.65, 0.22, 0.13
assert abs(W_CUM + W_FLOW + W_WHO - 1.0) < 1e-12

WHO_CUM_SHARE_2AUG = 0.554          # WHO: 55.4% of confirmed deaths outside designated
D_2AUG = SERIES["2026-08-02"][1]    # treatment facilities, cumulative at 2 Aug 2026
assert D_2AUG == 1707

# pooled INSP itemised community/total over ALL itemised days 3 Aug - 24 Oct:
#   1 746/2 699 through 18 Oct (previous run) + this period's 144/240
POOLED_COM, POOLED_TOT = 1746 + tot_com, 2699 + (tot_com + tot_cte)
RHO_POOLED = POOLED_COM / POOLED_TOT
assert (POOLED_COM, POOLED_TOT) == (1890, 2939)
RHO_CUM = (WHO_CUM_SHARE_2AUG * D_2AUG + RHO_POOLED * (ANCHOR_DEATHS - D_2AUG)) / ANCHOR_DEATHS
RHO_FLOW = tot_com / (tot_com + tot_cte)
# WHO weekly share: report 21 (28 Sep - 4 Oct) 150/224 = 67.0%.  WHO external situation
# report 23 (data as of 19 Oct) IS in the repository and reproduces the series exactly,
# but it publishes NO community/treatment-facility split, and report 22 is referenced by
# report 23 without being extracted, so this term is now TWO vintages stale.
RHO_WHO = 150 / 224
RHO = round(W_CUM * RHO_CUM + W_FLOW * RHO_FLOW + W_WHO * RHO_WHO, 3)
RHO_SD = 0.055                      # HELD, see reasoning file section 4.1
print(f"  INSP itemised flow this period {tot_com}/{tot_com+tot_cte} = {RHO_FLOW:.4f}"
      f"   (prev period 172/266 = 0.6466)")
print(f"  pooled itemised 3 Aug - {ANCHOR_DATE}: {POOLED_COM}/{POOLED_TOT}"
      f" = {RHO_POOLED:.4f}   (prev 1746/2699 = 0.6469)")
print(f"  cumulative-consistent = (0.554*{D_2AUG} + {RHO_POOLED:.4f}*"
      f"({ANCHOR_DEATHS}-{D_2AUG}))/{ANCHOR_DEATHS} = {RHO_CUM:.4f}")
print(f"  WHO weekly (28 Sep - 4 Oct, STALE x2) {RHO_WHO:.4f}")
print(f"  RHO = {W_CUM}*{RHO_CUM:.4f} + {W_FLOW}*{RHO_FLOW:.4f} + {W_WHO}*{RHO_WHO:.4f}"
      f" = {RHO:.3f}   (prev run 0.627), sd {RHO_SD}")

# -------------------------------------------------------------------------------
# 4.2  a  - capture probability of a death INSIDE a CTE (already a confirmed inpatient)
#      s  - capture probability in the non-CTE stream
#           (alert -> burial team reaches the body -> post-mortem swab -> tested)
#      Alert counts are AS PUBLISHED, i.e. including alerts carried over from the
#      previous day - the same convention as the four previous runs.
# -------------------------------------------------------------------------------
A_MEAN, A_Q05, A_Q95 = 0.970, 0.920, 0.997       # unchanged across all runs

# ---- Ituri safe-burial pillar, 19-24 Oct (npi_summary entry 4) ---------------------
IT_SDB = {   # day: (alerts, burials carried out, bodies swabbed, bodies reached or None)
    "2026-10-19": (115, 85, 86, 104),
    "2026-10-20": (86, 54, 53, 71),
    "2026-10-21": (87, 51, 50, 70),
    "2026-10-22": (76, 47, None, None),          # no swab figure published
    "2026-10-23": (71, 47, 47, None),
    "2026-10-24": (78, 56, 56, None),
}
IT_AL_ALL = sum(v[0] for v in IT_SDB.values())
IT_BUR_ALL = sum(v[1] for v in IT_SDB.values())
IT_AL = sum(v[0] for v in IT_SDB.values() if v[2] is not None)
IT_SW = sum(v[2] for v in IT_SDB.values() if v[2] is not None)
IT_BODY = sum(v[3] for v in IT_SDB.values() if v[3] is not None)
IT_SW_BODY = sum(v[2] for v in IT_SDB.values() if v[3] is not None)
assert (IT_AL_ALL, IT_BUR_ALL, IT_AL, IT_SW) == (513, 340, 437, 292)
S_ITURI = IT_SW / IT_AL
IT_BURIAL_COMPLETION = IT_BUR_ALL / IT_AL_ALL
S_ITURI_BODY = IT_SW_BODY / IT_BODY

# ---- North Kivu safe-burial pillar, 19-24 Oct (npi_summary entry 70) --------------
NK_SDB = {   # day: (new alerts, burials carried out, bodies swabbed, expected or None)
    "2026-10-19": (53, 48, 52, 93),              # 53 new + 40 carried over
    "2026-10-20": (67, 53, 66, 111),             # 67 new + 44 carried over
    "2026-10-21": (76, 64, 64, 133),             # 76 new + 57 carried over
    "2026-10-22": (61, 61, 59, 106),             # 61 new + 45 carried over
    "2026-10-23": (64, 57, 60, None),
    "2026-10-24": (61, 53, 61, None),
}
NK_NEW = sum(v[0] for v in NK_SDB.values())
NK_SW = sum(v[2] for v in NK_SDB.values())
NK_EXPECTED = sum(v[3] for v in NK_SDB.values() if v[3] is not None)
NK_BURIALS_EXP = sum(v[1] for v in NK_SDB.values() if v[3] is not None)
assert (NK_NEW, NK_SW, NK_EXPECTED, NK_BURIALS_EXP) == (382, 362, 443, 226)
S_NK_OBS = NK_SW / NK_NEW
NK_BURIAL_COMPLETION = NK_BURIALS_EXP / NK_EXPECTED
NK_SILENT_DAYS = 0                                # every day of the window published

# ---- Haut-Uele safe-burial pillar, 19-24 Oct (npi_summary entry 119) --------------
#  19 Oct 4 alerts / 2 burials / 2 swabs (two families refused burial AND swab at Isiro)
#  20 Oct no burial-pillar data at all
#  21 Oct 2 burials / 1 swab, alert denominator NOT published (one refusal at Wamba)
#  22 Oct 6 alerts / 3 burials, swabs NOT published (2 refused: Boma Mangbetu, Legu)
#  23 Oct 12 alerts / 10 burials / 10 swabs
#  24 Oct 4 alerts / 4 burials / 4 swabs
HU_SDB = {"2026-10-19": (4, 2, 2), "2026-10-22": (6, 3, None),
          "2026-10-23": (12, 10, 10), "2026-10-24": (4, 4, 4)}
HU_AL = sum(v[0] for v in HU_SDB.values() if v[2] is not None)
HU_SW = sum(v[2] for v in HU_SDB.values() if v[2] is not None)
HU_BUR = sum(v[1] for v in HU_SDB.values())
HU_AL_ALL = sum(v[0] for v in HU_SDB.values())
assert (HU_AL, HU_SW, HU_BUR, HU_AL_ALL) == (20, 16, 19, 26)
S_HU = HU_SW / HU_AL
HU_BURIAL_COMPLETION = HU_BUR / HU_AL_ALL

# ---- Tshopo safe-burial pillar, 19-21 Oct (npi_summary entry 112) ----------------
#  19 Oct 6 alerts (+3 carried) / 1 burial / 1 swab - 5 of 6 burials impossible, families absent
#  20 Oct 6 alerts / 1 burial / 2 swabs - 9 bodies unswabbed, families absent; the body of
#         the 71st confirmed case was RECOVERED BY THE FAMILY before the safe burial
#  21 Oct 6 deferrals, no burial, 4 bodies could not be swabbed
#  22-24 Oct no burial-pillar data at all
TS_SDB = {"2026-10-19": (6, 1), "2026-10-20": (6, 2), "2026-10-21": (6, 0)}
TS_AL = sum(v[0] for v in TS_SDB.values())
TS_SW = sum(v[1] for v in TS_SDB.values())
assert (TS_AL, TS_SW) == (18, 3)
S_TS = TS_SW / TS_AL

print(f"\n  Ituri      swab/alert {IT_SW}/{IT_AL} = {S_ITURI:.4f}  on 5 of 6 days"
      f"   (prev 544/754 = 0.7215)")
print(f"             burial completion {IT_BUR_ALL}/{IT_AL_ALL} = {IT_BURIAL_COMPLETION:.4f}"
      f"   (prev 516/754 = 0.684)")
print(f"             swab / body REACHED {IT_SW_BODY}/{IT_BODY} = {S_ITURI_BODY:.4f}"
      f"   (prev 488/607 = 0.804) - an UPPER reading, printed not used")
print(f"  North Kivu swab/new alert {NK_SW}/{NK_NEW} = {S_NK_OBS:.4f} on ALL 6 days"
      f"   (prev 381/381 = 1.000 on 7 of 8)")
print(f"             burial completion vs expected deaths {NK_BURIALS_EXP}/{NK_EXPECTED}"
      f" = {NK_BURIAL_COMPLETION:.4f}   (prev 398/660 = 0.603); backlog 40 -> 44 -> 57"
      f" -> 45 -> ... -> 50")
print(f"  Haut-Uele  swab/alert {HU_SW}/{HU_AL} = {S_HU:.4f}   (prev 19/27 = 0.704)")
print(f"  Tshopo     swab/alert {TS_SW}/{TS_AL} = {S_TS:.4f}   (prev 7/15 = 0.467) - COLLAPSE")

PROV_S = {"Ituri": S_ITURI, "North Kivu": S_NK_OBS, "Haut-Uele": S_HU, "Tshopo": S_TS}
WSUM = sum(DEATH_W[p] for p in PROV_S)
assert abs(WSUM - 1.0) < 1e-12, "all four measured provinces carry the whole death weight"
S_OBS = sum(DEATH_W[p] * PROV_S[p] for p in PROV_S) / WSUM

# CONSERVATIVE branch: a province-day on which the burial pillar did NOT itemise swabs
# is imputed at that province's OWN burial-completion rate - the only coverage
# measurement the pillar gives for such a day.  SAME RULE as the four previous runs.
# This run there are two such days with a published alert denominator: Ituri 22 Oct
# (76 alerts) and Haut-Uele 22 Oct (6 alerts).  North Kivu has none.
IT_CONS = (IT_SW + IT_BURIAL_COMPLETION * 76) / (IT_AL + 76)
HU_CONS = (HU_SW + HU_BURIAL_COMPLETION * 6) / (HU_AL + 6)
PROV_S_CONS = dict(PROV_S)
PROV_S_CONS["Ituri"] = IT_CONS
PROV_S_CONS["Haut-Uele"] = HU_CONS
S_CONS = sum(DEATH_W[p] * PROV_S_CONS[p] for p in PROV_S_CONS) / WSUM

# -------------------------------------------------------------------------------
# 4.3  Capture-recapture BOUND on the burial-alert denominator (Ituri), the
#      DEMOGRAPHIC PLAUSIBILITY CEILING that is new this run, and the margin they buy.
#      Technique: Polonsky et al., EID 2021;27(12):3063-72.
#      Stream A = safe-burial-pillar death alerts; stream B = community-engagement
#      pillar death alerts (reported from only 10-12 of Ituri's 28 affected health
#      zones, 35.7-46.4%).  The overlap m is not published, so Chapman can only be
#      evaluated as a BOUND:  N_hat = (A+1)(B+1)/(m+1) - 1.
# -------------------------------------------------------------------------------
# stream B, the SAME five days on which stream A itemises swabs (npi_summary entry 24)
STREAM_B_DAYS = {"2026-10-19": 139, "2026-10-20": 186, "2026-10-21": 135,
                 "2026-10-23": 128, "2026-10-24": 213}
STREAM_A = IT_AL                                  # 437 over those five days
STREAM_B = sum(STREAM_B_DAYS.values())            # 801
assert STREAM_B == 801


def chapman(A, B, m):
    return (A + 1) * (B + 1) / (m + 1) - 1.0


print(f"\n  capture-recapture bound: A={STREAM_A} burial alerts, B={STREAM_B} community"
      f" death alerts  ->  B/A = {STREAM_B/STREAM_A:.3f}")
print("     (B/A was 0.60 four runs ago, 1.00 three ago, 1.11 two ago, 1.34 last run)")
for m in (STREAM_A, 400, 350, 300, 250):
    n = chapman(STREAM_A, STREAM_B, m)
    print(f"       overlap m={m:4d}  ->  N_hat {n:7.0f}   swab coverage {IT_SW/n:.3f}")

# ---- DEMOGRAPHIC PLAUSIBILITY CEILING (new this run) ------------------------------
# B has now outgrown the whole province's ALL-CAUSE mortality, so it cannot be a clean
# capture of distinct deaths and the raw Chapman bound is no longer informative at the
# top.  Ceiling: expected all-cause deaths in the WHOLE province over the window
# (generous - the burial pillar's catchment is only the 28 AFFECTED health zones).
ITURI_POP_2020 = 4_392_200          # Wikipedia, 2020 estimate (retrieved 2026-10-27)
ITURI_GROWTH = 0.022                # ~2.2%/yr
ITURI_POP = ITURI_POP_2020 * (1 + ITURI_GROWTH) ** 6
DRC_CDR = 0.0085                    # World Bank 2023, ~8.5 per 1 000 per year
ALLCAUSE_DAY = ITURI_POP * DRC_CDR / 365.0
N_DEMOG = ALLCAUSE_DAY * len(STREAM_B_DAYS)
N_CHAPMAN = chapman(STREAM_A, STREAM_B, STREAM_A)         # maximal nesting
N_CAP = min(N_CHAPMAN, N_DEMOG)
NEST_COVER = IT_SW / N_CAP
COND_GAP_ITURI = S_ITURI - NEST_COVER
print(f"     Ituri population ~{ITURI_POP:,.0f} (2026), CDR {DRC_CDR*1000:.1f}/1000/yr"
      f"  ->  {ALLCAUSE_DAY:.1f} all-cause deaths/day, {N_DEMOG:.0f} over the 5 days")
print(f"     raw maximal-nesting N_hat = {N_CHAPMAN:.0f} EXCEEDS the province's whole"
      f" all-cause mortality ({N_DEMOG:.0f}) by {N_CHAPMAN/N_DEMOG-1:.0%}, so stream B")
print("     cannot be a clean capture of distinct deaths; N_hat is capped at the ceiling")
print(f"     capped bound coverage {IT_SW}/{N_CAP:.0f} = {NEST_COVER:.4f}"
      f"  (uncapped would be {IT_SW/N_CHAPMAN:.4f})")

# The standing margin is RESPONSIVE to that bound (rule introduced 2026-10-20).  PHI is
# calibrated so the rule reproduces the 2026-10-13 run's published flat margin (0.013)
# from THAT run's own inputs: Ituri gap 0.699-0.630 = 0.069 at an Ituri death weight of
# 0.551 => weighted gap 0.0380, and 0.013/0.0380 = 0.342.  PHI is UNCHANGED this run.
PHI = 0.013 / ((0.699 - 0.630) * 0.551)
MARGIN = PHI * COND_GAP_ITURI * DEATH_W["Ituri"]
S_MEAN = round(S_CONS - MARGIN, 3)
S_Q05, S_Q95 = 0.542, 0.880     # lower tail widened in ABSOLUTE terms vs last run
                                # (0.771-0.585 = 0.186  ->  0.737-0.542 = 0.195)
print(f"\n  death-weighted observed      {S_OBS:.4f}   (prev run 0.8235)")
print(f"  death-weighted conservative  {S_CONS:.4f}   (prev run 0.8046)"
      f"   [Ituri 22 Oct imputed at {IT_BURIAL_COMPLETION:.3f}, Haut-Uele 22 Oct at"
      f" {HU_BURIAL_COMPLETION:.3f}]")
print(f"  conditioning gap (Ituri) {S_ITURI:.4f} - {NEST_COVER:.4f} = {COND_GAP_ITURI:.4f}"
      f"   (prev run 0.1834)")
print(f"  PHI = {PHI:.4f} (unchanged) -> margin {MARGIN:.4f}   (prev run 0.0337)")
print(f"  s = {S_CONS:.4f} - {MARGIN:.4f} = {S_MEAN:.3f}   (prev run 0.771),"
      f" 90% [{S_Q05}, {S_Q95}]")

# -------------------------------------------------------------------------------
# 4.4  KAPPA - residual PERMANENT loss: the pre-detection period (cluster dates to
#      1 Apr 2026; health signal 5 May; notification 8 May; confirmation 14-15 May; a
#      retrospective review at Mongbwalu surfaced 45 previously unnotified community
#      deaths) plus deaths epidemiologically linked but never laboratory-confirmed.
#      A FIXED deficit, therefore diluted arithmetically by the growing cumulative.
# -------------------------------------------------------------------------------
KAPPA_REF, D_REF = 0.967, 4080        # the value and denominator of the 2026-10-06 run
KAPPA_DEFICIT = (1 - KAPPA_REF) * D_REF
KAPPA = round(1 - KAPPA_DEFICIT / ANCHOR_DEATHS, 3)
KAPPA_SD = 0.028
print(f"\n  kappa = 1 - {KAPPA_DEFICIT:.1f}/{ANCHOR_DEATHS} = {KAPPA:.3f}   (prev run 0.971)")


# =====================================================================================
# 5.  POINT ARITHMETIC (medians) - delay-adjusted CFR at the final RHO
# =====================================================================================
hdr("5.  Point arithmetic")

CFR_ADJ, EFF_DENOM = cfr_adjusted(RHO, MEAN_DELAY, SD_DELAY)
print(f"  crude CFR {ANCHOR_DEATHS/ANCHOR_CASES:.5f}  ->  delay-adjusted {CFR_ADJ:.4f}"
      f"   (w0 = RHO = {RHO}, Gamma mean {MEAN_DELAY} sd {SD_DELAY}); prev run 0.4904")
print(f"  effective denominator {EFF_DENOM:.0f} of {ANCHOR_CASES} reported cases"
      f" ({EFF_DENOM/ANCHOR_CASES:.3%}) - right-censoring is small precisely because")
print("  most deaths are ascertained AT death by post-mortem swab")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"    sensitivity w0={w0}, mean={mu}: CFR_adj = {cfr_adjusted(w0, mu, SD_DELAY)[0]:.4f}")
CFR_ADJ_SD = 0.025
CFR_ADJ_LO, CFR_ADJ_HI = 0.42, 0.62   # upper truncation widened 0.60 -> 0.62 this run:
# 2 453 of 9 964 confirmed cases (24.6%) have NO recorded outcome (9 964 - 4 841 deaths
# - 2 670 recoveries), and the resolved-outcome CFR is 4 841/7 511 = 64.4%, so the
# delay adjustment - which corrects only the right-censoring of DEATHS - may understate
# the eventual confirmed CFR.  Understating CFR_adj understates case underreporting, so
# the extra upper room is carried in the direction that widens the case lower tail.
RESOLVED = ANCHOR_DEATHS + int(RAW[ANCHOR_DATE][2])
print(f"  outcome ledger: {ANCHOR_DEATHS} deaths + {RAW[ANCHOR_DATE][2]} recoveries ="
      f" {RESOLVED} resolved of {ANCHOR_CASES} ({RESOLVED/ANCHOR_CASES:.1%});"
      f" resolved-outcome CFR {ANCHOR_DEATHS/RESOLVED:.4f}")

R_POINT = RHO * A_MEAN / ((1 - RHO) * S_MEAN)
Q_GAP_POINT = KAPPA * (A_MEAN + S_MEAN * R_POINT) / (1 + R_POINT)
print(f"\n  R = rho*a/((1-rho)*s) = {R_POINT:.4f}")
print(f"  q_gap = kappa*(a + s*R)/(1+R) = {Q_GAP_POINT:.4f}"
      f"   -> current-gap death factor {1/Q_GAP_POINT:.3f}x   (prev run 0.811 / 1.23x)")


# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 1 - CFR deconvolution
# =====================================================================================
hdr("6.  Case ascertainment strand 1 - CFR deconvolution")

CFR_BENCH, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, pooled BDBV
LAMBDA, LAMBDA_SD = 1.12, 0.12            # severity uplift of THIS outbreak/setting
LAMBDA_LO, LAMBDA_HI = 0.85, 1.60
# LAMBDA 1.10 -> 1.12, a small RISE, on the net of:
#   UP:   intra-CTE confirmed deaths rose from 94/8 = 11.75/day to 96/6 = 16.0/day
#         (+36%) on a hospitalised census that rose only ~8% (930 -> ~1 000-1 130);
#         the incremental CFR rose in BOTH burden provinces AT ONCE for the first time
#         in six weeks (Ituri 44.5% -> 63.0%, North Kivu 50.2% -> 51.5%) instead of
#         swapping; North Kivu's out-of-standard care share held at 392/1 419 = 27.6%
#         with suspect beds 97.9% saturated (24 Oct) and ambulance response at 50%
#         (14/28); Ituri's blood "remained insufficient" on every day of the window,
#         11-20 Mandima patients went unfed, the Biakato Mayi transit CTE lacked
#         drinking water and at Biakato Mines bodies were decontaminated in the same
#         room as living patients (23 Oct); Nord-Ubangi has neither a CTE nor an
#         isolation structure (24 Oct); recoveries DECELERATED from 24.25/day to
#         (2670-2550)/6 = 20.0/day (-17.5%).
#   DOWN: transfer of validated suspects improved 46.6% -> 49.7% and contact follow-up
#         79.0% -> 84.6%, both of which should bring patients in EARLIER; Ituri bed
#         occupancy stayed at 38-49%; frontline-provider vaccination continued to expand.
# The move is deliberately small (+0.02) because a one-week CFR rise immediately after
# an 8-day case surge (574 cases) is partly the lagged mortality of that cohort, which
# is a timing effect the delay adjustment already handles, not a virulence signal.
# LAMBDA series: 1.14 -> 1.12 -> 1.11 -> 1.10 -> 1.11 -> 1.10 -> 1.12: it oscillates
# within +-0.02 of 1.11 and should be read as stable, not trending.
CFR_TRUE_POINT = CFR_BENCH * LAMBDA
PQ_POINT = min(CFR_TRUE_POINT / CFR_ADJ, 1.0)
P_CFR_POINT = Q_GAP_POINT * PQ_POINT
print(f"  CFR_true = {CFR_BENCH} x lambda {LAMBDA} = {CFR_TRUE_POINT:.4f}")
print(f"  p/q = min(CFR_true/CFR_adj, 1) = {PQ_POINT:.4f}   (prev run 0.7357)")
print(f"  p_cfr = q_gap x p/q = {P_CFR_POINT:.4f}   (prev run 0.5964)")


# =====================================================================================
# 7.  CASE ASCERTAINMENT, STRAND 2 - surveillance funnel + external anchors
# =====================================================================================
hdr("7.  Case ascertainment strand 2 - funnel + external anchors")

# ---- national alert cascade, 19-24 Oct (npi_summary entry 0) ----------------------
CASCADE = {   # day: (alerts, verified or None, validated, investigated, transferred)
    "2026-10-19": (3184, 3184, 556, 533, 272),
    "2026-10-20": (3856, 3643, 663, 656, 293),   # 213 left without definitive class.
    "2026-10-21": (3210, None, 481, 469, 255),
    "2026-10-22": (3104, None, 451, 410, 261),
    "2026-10-23": (4068, 3427, 549, 449, 236),   # N Kivu 626 unverified of 2 074
    "2026-10-24": (3023, None, 424, 375, 237),
}
AL = sum(v[0] for v in CASCADE.values())
VE = sum(v[1] for v in CASCADE.values() if v[1] is not None)
VE_DEN = sum(v[0] for v in CASCADE.values() if v[1] is not None)
VA = sum(v[2] for v in CASCADE.values())
IN_ = sum(v[3] for v in CASCADE.values())
TR = sum(v[4] for v in CASCADE.values())
assert (AL, VE, VE_DEN, VA, IN_, TR) == (20445, 10254, 11108, 3124, 2892, 1554)

# ---- national contact follow-up, 19-24 Oct (npi_summary entry 3) ------------------
FOLLOWUP = {"2026-10-19": (24679, 31725), "2026-10-20": (24017, 30130),
            "2026-10-21": (28615, 33736), "2026-10-22": (25005, 28067),
            "2026-10-23": (32023, 36218), "2026-10-24": (32697, 37552)}
FU_SEEN = sum(v[0] for v in FOLLOWUP.values())
FU_TOT = sum(v[1] for v in FOLLOWUP.values())
CASES_PREV_21D = ANCHOR_CASES - SERIES["2026-10-03"][0]
assert CASES_PREV_21D == 1420
CONTACTS_PER_CASE = (FU_TOT / NDAYS) / CASES_PREV_21D

print(f"  alert volume            {AL}/{NDAYS} = {AL/NDAYS:.1f}/day   (prev 3223.9/day)")
print(f"  alert verification      {VE}/{VE_DEN} = {VE/VE_DEN:.4f} on the 3 days it is"
      f" published   (prev run 0.9779)")
print(f"  investigation           {IN_}/{VA} = {IN_/VA:.4f}   (prev run 0.9797)")
print(f"  transfer to CT/CTE      {TR}/{VA} = {TR/VA:.4f}   (prev run 0.4659)")
print(f"  contact follow-up       {FU_SEEN}/{FU_TOT} = {FU_SEEN/FU_TOT:.4f}  (prev 0.7903)")
print(f"  contacts per case notified in previous 21 d {CONTACTS_PER_CASE:.1f} (prev 22.8)")

# ---- testing, three burden provinces, 19-24 Oct (npi_summary entry 5) -------------
LAB = {   # province: (samples, positives)
    "Ituri": (278 + 227 + 272 + 232 + 225 + 257, 43 + 37 + 40 + 27 + 28 + 44),
    "North Kivu": (199 + 209 + 278 + 278 + 179 + 229, 33 + 29 + 27 + 20 + 29 + 39),
    "Haut-Uele": (24 + 18 + 23 + 21 + 5 + 18, 6 + 0 + 4 + 4 + 2 + 5),
}
BURDEN_SMP = sum(v[0] for v in LAB.values())
BURDEN_POS = sum(v[1] for v in LAB.values())
assert (BURDEN_SMP, BURDEN_POS) == (2972, 417)
NAT_POS = tot_new
print(f"\n  samples/day, burden provinces {BURDEN_SMP}/{NDAYS} = {BURDEN_SMP/NDAYS:.1f}"
      f"   (prev 421.0/day)  +{BURDEN_SMP/NDAYS/421.0-1:.1%}")
print(f"  pooled positivity, burden provinces {BURDEN_POS}/{BURDEN_SMP}"
      f" = {BURDEN_POS/BURDEN_SMP:.4f}   (prev 0.1660)")
print(f"  national samples/day {tot_smp/NDAYS:.1f} (prev 446.2), positivity"
      f" {NAT_POS/tot_smp:.4f} (prev 0.1605)")
print("  BOTH moved favourably this week, the first clean double move in five weeks;"
      " WHO puts laboratory capacity at >5 000 samples/day across 26 laboratories")

# ---- community / post-mortem streams ---------------------------------------------
NK_COMM = {"2026-10-19": 191, "2026-10-20": 383, "2026-10-21": 440,
           "2026-10-22": 496, "2026-10-23": 445, "2026-10-24": 445}
NK_COMM_RATE = sum(NK_COMM.values()) / (650 * len(NK_COMM))
PM_ONLY = tot_com / CASE_INC
print(f"\n  NK community alerts notified {sum(NK_COMM.values())}/{650*len(NK_COMM)}"
      f" = {NK_COMM_RATE:.4f}   (prev run 0.644)")
print(f"  post-mortem-only confirmations {tot_com}/{CASE_INC} = {PM_ONLY:.4f}"
      f"   (prev run 172/574 = 0.2997) - WORSE")
print(f"  community share of the period's confirmed deaths {RHO_FLOW:.4f} (prev 0.6466)"
      f" - BETTER; the two conflict because the case denominator FELL while deaths ROSE")

# ---- the funnel prior, built as a documented sum of named movements ---------------
STRAND2_PREV = 0.545                 # the 2026-10-20 run's published level
MOVE_TESTING   = +0.015   # throughput +17.6% in the burden provinces (421.0 -> 495.3
                          # samples/day) AND pooled positivity 0.1660 -> 0.1403;
                          # nationally 446.2 -> 510.5/day and 0.1605 -> 0.1378.  Both
                          # legs favourable for the first time in five weeks, so the
                          # standard +0.015 credit is restored.  It is NOT enlarged
                          # beyond the standard credit because the laboratory signal
                          # has failed to persist four times in a row.
MOVE_CASCADE   = +0.010   # contact follow-up 0.7903 -> 0.8461 (+5.6 pts; Ituri went
                          # 69.9% -> 86-94% and Bunia 26.0% -> 38.8%), transfer of
                          # validated suspects 0.4659 -> 0.4974, contacts/case 22.8 ->
                          # 23.2, alert volume +5.7%/day (WHO independently records
                          # +26.1% to 3 327/day for 12-18 Oct).  AGAINST: verification
                          # 0.9779 -> 0.9231 and investigation 0.9797 -> 0.9257, both
                          # driven by backlog on one day (N Kivu left 626 of 2 074
                          # alerts unverified on 23 Oct, 972 of them carried over).
                          # Net positive but small: the gains are on the finding-and-
                          # following end, the losses on a volume backlog.
MOVE_COMMUNITY = -0.010   # post-mortem-ONLY confirmations 0.2997 -> 0.3495, i.e. over
                          # a third of confirmations are again of people never detected
                          # alive; NK community-alert notification 0.644 -> 0.615;
                          # Ituri's community-engagement reporting still covers only
                          # 10-13 of its 28 affected health zones (35.7-46.4%), with a
                          # strike of the risk-communication actors in Bunia.
MOVE_PERIPHERY = -0.010   # NEW and large: 969 of 3 247 travellers (29.8%) refused
                          # screening at the Pluto control point (Mongbwalu, 23 Oct)
                          # and 921 of 2 354 (39.1%) at Nzebi (24 Oct).  Confirmed
                          # cases absconded from isolation in Nord-Ubangi (Wapinda HGR)
                          # and Haut-Uele (Boma Mangbetu CTE); four confirmed cases in
                          # Tshopo refused hospitalisation; the family of a suspected
                          # case at Yakoma refused isolation; five confirmed cases of
                          # the Bolebole axis stayed in the community; Tshopo's families
                          # prevented swabbing and recovered the body of the 71st
                          # confirmed case; Bas-Uele transferred NONE of its 23-26
                          # validated suspects on any day; Butuhe has been closed four
                          # weeks and Avakubi remains non-functional for insecurity; the
                          # body of a CONFIRMED-POSITIVE one-year-old was intercepted in
                          # a public transport vehicle heading for the Ugandan border.
                          # Offsetting: no NINTH province was affected this week.
STRAND2_MEAN = round(STRAND2_PREV + MOVE_TESTING + MOVE_CASCADE
                     + MOVE_COMMUNITY + MOVE_PERIPHERY, 3)
# External ascertainment anchors.  Their LEVEL adjustment (-0.025 for Africa CDC /
# INRB / Imperial "30-40% of cases detected", 20 Aug) is ALREADY inside STRAND2_PREV.
# BlueDot (9 Jun) and ECDC (17 Jun) remain the only outbreak-specific published
# estimates; a web check on 2026-10-27 found NO newer one.  All of them are older than
# the anchor and sit at or below this prior, so they widen the LOWER TAIL, not the centre.
STRAND2_Q05, STRAND2_Q95 = 0.265, 0.790      # (prev run 0.265, 0.785)
print(f"\n  strand 2 = {STRAND2_PREV} {MOVE_TESTING:+.3f} {MOVE_CASCADE:+.3f}"
      f" {MOVE_COMMUNITY:+.3f} {MOVE_PERIPHERY:+.3f} = {STRAND2_MEAN:.3f}"
      f"   90% [{STRAND2_Q05}, {STRAND2_Q95}]")

W_STRAND1 = 0.65                      # outbreak-specific, data-driven
W_STRAND2 = 1.0 - W_STRAND1
P_GAP_POINT = math.exp(W_STRAND1 * math.log(P_CFR_POINT)
                       + W_STRAND2 * math.log(STRAND2_MEAN))
P_GAP_POINT = min(P_GAP_POINT, Q_GAP_POINT)        # cap p <= q
print(f"  p_gap = exp({W_STRAND1}*ln {P_CFR_POINT:.4f} + {W_STRAND2}*ln {STRAND2_MEAN:.3f})"
      f" = {P_GAP_POINT:.4f}   -> current-gap case factor {1/P_GAP_POINT:.3f}x"
      f"   (prev run 0.5779 / 1.73x)")


# =====================================================================================
# 8.  BETA - from the CURRENT gap to the PERMANENT undercount (backfill credit)
#     This is the ONE place the two estimands touch, and it is what keeps them
#     disjoint: a case sitting in a provincial database today and reconciled into the
#     national count next week is LATE REPORTING (the other agent's task), not a
#     permanent miss, so a share BETA of the currently-missing stock is credited back.
# =====================================================================================
hdr("8.  Backfill credit BETA")

BETA_MEAN = 0.050                    # prev run 0.055
BETA_Q05, BETA_Q95 = 0.004, 0.140    # prev run 0.004, 0.153
# THIRTEENTH consecutive week with no batch reconciliation flow.  The decisive new
# evidence is that EXTERNAL CORROBORATION RETURNED: WHO external situation report 23
# (data as of 19 October) reproduces the in-repo series EXACTLY - 9 637 confirmed cases
# and 4 646 confirmed deaths, the CSV's 2026-10-19 row to the unit - and its "572
# additional cases and 265 additional deaths since report 22" implies 9 065 / 4 381 at
# the previous vintage, matching the CSV's 2026-10-11 deaths exactly and resolving
# sitrep n 150's one-case headline/narrative conflict in favour of 9 065.  ECDC's
# 21 October bulletin independently reproduces 9 704 / 4 687 at 20 October.  Two
# independent vintages therefore rule out retrospective revision up to 20 October,
# which is why the trim is taken.  It is only -0.005 because this window carries its own
# unreconciled item: 10 cases and 1 death reported in North Kivu's 21 October lines that
# never entered the cumulative - a small live example of pending reconciliation.
# The last quantified batch remains the week to 26 July (272 of 839 case additions =
# 32.4%, 174 of 470 death additions = 37.0%).
MISSING_STOCK = ANCHOR_CASES / P_GAP_POINT - ANCHOR_CASES
BETA_MECH = (42 / MISSING_STOCK, 63 / MISSING_STOCK)
print(f"  missing case stock at p_gap: {MISSING_STOCK:.0f}")
print(f"  mechanical beta from a ~21 cases/week batch flow at a 2-3 week reconciliation"
      f" lag: {BETA_MECH[0]:.4f}-{BETA_MECH[1]:.4f}")
print(f"  BETA ~ Beta(mean {BETA_MEAN}), 90% [{BETA_Q05}, {BETA_Q95}] - held well ABOVE the")
print("  mechanical value because the flow is demonstrably lumpy (the 22 July Ituri/North")
print("  Kivu database integration moved cases 2 536 -> 2 905 and deaths 1 033 -> 1 269 in")
print("  one day) and because end-of-outbreak retrospective review has recovered cases in")
print("  THIS outbreak before (45 previously unnotified community deaths at Mongbwalu).")
print("  BETA for deaths is set EQUAL to BETA for cases BY JUDGEMENT, not read off WHO's")
print("  retrospective death additions, because INSP shows part of that flow is deaths of")
print("  ALREADY-COUNTED cases attached retrospectively - outcome ascertainment, not")
print("  recovered undercount.")


# =====================================================================================
# 9.  MONTE CARLO
# =====================================================================================
hdr("9.  Monte Carlo propagation")


def trunc_normal(mean, sd, lo, hi, n):
    out = RNG.normal(mean, sd, n)
    bad = (out < lo) | (out > hi)
    while bad.any():
        out[bad] = RNG.normal(mean, sd, int(bad.sum()))
        bad = (out < lo) | (out > hi)
    return out


def fit_beta(mean, q05, q95, name):
    """Beta(alpha,beta) with the given MEAN; concentration nu fitted by bisection so the
    empirical 5th percentile matches q05.  The achieved 95th percentile is reported."""
    def q05_at(nu):
        a, b = mean * nu, (1 - mean) * nu
        s = np.random.default_rng(11).beta(a, b, 200_000)
        return float(np.quantile(s, 0.05))
    lo, hi = 1.5, 4000.0
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if q05_at(mid) < q05:
            lo = mid
        else:
            hi = mid
    nu = math.sqrt(lo * hi)
    a, b = mean * nu, (1 - mean) * nu
    s = np.random.default_rng(11).beta(a, b, 200_000)
    print(f"    {name:<10s} Beta(a={a:.3f}, b={b:.3f})  mean {mean:.3f}"
          f"  5th {np.quantile(s,0.05):.3f} (target {q05})"
          f"  95th {np.quantile(s,0.95):.3f} (target {q95})")
    return a, b


print("  fitted priors:")
A_a, A_b = fit_beta(A_MEAN, A_Q05, A_Q95, "a (CTE)")
S_a, S_b = fit_beta(S_MEAN, S_Q05, S_Q95, "s (non-CTE)")
T2_a, T2_b = fit_beta(STRAND2_MEAN, STRAND2_Q05, STRAND2_Q95, "strand2")
B_a, B_b = fit_beta(BETA_MEAN, BETA_Q05, BETA_Q95, "beta")

rho = trunc_normal(RHO, RHO_SD, 0.46, 0.82, NDRAW)
a = RNG.beta(A_a, A_b, NDRAW)
s = RNG.beta(S_a, S_b, NDRAW)
kappa = trunc_normal(KAPPA, KAPPA_SD, 0.86, 1.0, NDRAW)
cfr_adj = trunc_normal(CFR_ADJ, CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI, NDRAW)
lam = trunc_normal(LAMBDA, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI, NDRAW)
cfr_true = RNG.normal(CFR_BENCH, CFR_BENCH_SD, NDRAW) * lam
cfr_true = np.clip(cfr_true, 0.10, 0.95)
strand2 = RNG.beta(T2_a, T2_b, NDRAW)
beta = RNG.beta(B_a, B_b, NDRAW)

R = rho * a / ((1.0 - rho) * s)
q_gap = kappa * (a + s * R) / (1.0 + R)
q_gap = np.clip(q_gap, 1e-4, 1.0)
pq = np.minimum(cfr_true / cfr_adj, 1.0)
p_cfr = np.clip(q_gap * pq, 1e-4, 1.0)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)

p = p_gap + beta * (1.0 - p_gap)
q = q_gap + beta * (1.0 - q_gap)
p = np.clip(p, 1e-4, 1.0)
q = np.clip(q, 1e-4, 1.0)

print(f"\n  q_gap  median {np.median(q_gap):.3f}  90% [{np.quantile(q_gap,0.05):.3f},"
      f" {np.quantile(q_gap,0.95):.3f}]")
print(f"  p/q    median {np.median(pq):.3f}  90% [{np.quantile(pq,0.05):.3f},"
      f" {np.quantile(pq,0.95):.3f}]")
print(f"  p_cfr  median {np.median(p_cfr):.3f}  90% [{np.quantile(p_cfr,0.05):.3f},"
      f" {np.quantile(p_cfr,0.95):.3f}]")
print(f"  p_gap  median {np.median(p_gap):.3f}  90% [{np.quantile(p_gap,0.05):.3f},"
      f" {np.quantile(p_gap,0.95):.3f}]")
print(f"  p      median {np.median(p):.3f}   q median {np.median(q):.3f}")

# ---- sensitivities printed for the reasoning file --------------------------------
hdr("9b.  Sensitivities")


def case_factor_at(lmbda):
    ct = CFR_BENCH * lmbda
    pqp = min(ct / CFR_ADJ, 1.0)
    pc = Q_GAP_POINT * pqp
    pg = min(math.exp(W_STRAND1 * math.log(pc) + W_STRAND2 * math.log(STRAND2_MEAN)),
             Q_GAP_POINT)
    return 1.0 / (pg + np.median(beta) * (1 - pg))


for lm in (1.00, 1.12, 1.25):
    print(f"  lambda = {lm:.2f}  ->  case factor {case_factor_at(lm):.2f}")
S_FLAT = round(S_CONS - 0.013, 3)                       # old flat margin
S_UNCAP = round(S_CONS - PHI * (S_ITURI - IT_SW / N_CHAPMAN) * DEATH_W["Ituri"], 3)
S_RAW = round(S_CONS, 3)
for nm, sv in (("flat 0.013 margin", S_FLAT), ("UNCAPPED Chapman bound", S_UNCAP),
               ("no margin at all", S_RAW),
               ("Ituri at the capped bound", round(
                   sum(DEATH_W[p_] * (NEST_COVER if p_ == "Ituri" else PROV_S_CONS[p_])
                       for p_ in PROV_S_CONS), 3))):
    rr = RHO * A_MEAN / ((1 - RHO) * sv)
    qg = KAPPA * (A_MEAN + sv * rr) / (1 + rr)
    qq = qg + np.median(beta) * (1 - qg)
    print(f"  s = {sv:.3f} ({nm})  ->  death factor {1/qq:.2f}x")
bz = 0.0
print(f"  beta = 0            ->  case factor {1/P_GAP_POINT:.2f}x,"
      f" death factor {1/Q_GAP_POINT:.2f}x")
b95 = float(np.quantile(beta, 0.95))
print(f"  beta = {b95:.3f} (95th)  ->  case factor"
      f" {1/(P_GAP_POINT + b95*(1-P_GAP_POINT)):.2f}x,"
      f" death factor {1/(Q_GAP_POINT + b95*(1-Q_GAP_POINT)):.2f}x")


# =====================================================================================
# 10.  QUANTILES, TRANSFORMS, CSV
# =====================================================================================
hdr("10.  Output rows")

LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
COLS = (["lo%d" % x for x in LEVELS] + ["median"] + ["hi%d" % x for x in reversed(LEVELS)])
PROBS = ([(50 - x / 2) / 100 for x in LEVELS] + [0.5]
         + [(50 + x / 2) / 100 for x in reversed(LEVELS)])


def rows_for(metric, draws):
    rr = [round(float(np.quantile(draws, pr)), 3) for pr in PROBS]
    rr = [min(max(v, 0.001), 1.0) for v in rr]
    # monotone transforms applied to the ROUNDED reporting-rate quantiles, so the three
    # published rows are coherent at the published precision; the bounds SWAP sides.
    ur = [round(1.0 - rr[len(rr) - 1 - i], 3) for i in range(len(rr))]
    uf = [round(1.0 / rr[len(rr) - 1 - i], 2) for i in range(len(rr))]
    return [(metric, "reporting_rate", rr),
            (metric, "underreporting_rate", ur),
            (metric, "underreporting_factor", uf)]


ROWS = rows_for("cases", p) + rows_for("deaths", q)

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity"] + COLS)
    for metric, quantity, vals in ROWS:
        w.writerow([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, quantity] +
                   [f"{v:.3f}" if quantity != "underreporting_factor" else f"{v:.2f}"
                    for v in vals])
print(f"  written: {OUT_CSV}")

tc = ANCHOR_CASES / p
td = ANCHOR_DEATHS / q
print(f"\n  implied true cases  ~ {np.median(tc):.0f}  90% "
      f"[{np.quantile(tc,0.05):.0f}, {np.quantile(tc,0.95):.0f}]"
      f"  -> ~{np.median(tc)-ANCHOR_CASES:.0f} never captured")
print(f"  implied true deaths ~ {np.median(td):.0f}  90% "
      f"[{np.quantile(td,0.05):.0f}, {np.quantile(td,0.95):.0f}]"
      f"  -> ~{np.median(td)-ANCHOR_DEATHS:.0f} never captured")
print(f"  implied corrected CFR = {np.median(td/tc):.4f}  90% "
      f"[{np.quantile(td/tc,0.05):.4f}, {np.quantile(td/tc,0.95):.4f}]"
      f"   (benchmark {CFR_BENCH} x {LAMBDA} = {CFR_TRUE_POINT:.4f})")
print(f"  death-to-case ascertainment ratio = {np.median(q)/np.median(p):.3f}x"
      f"   (prev run 1.39x)")


# =====================================================================================
# 11.  SELF-CHECK (re-read off the written CSV)
# =====================================================================================
hdr("11.  Self-check, re-read off the written CSV")

with open(OUT_CSV) as fh:
    lines = fh.read().strip().split("\n")
hdr_expected = ("forecast_date,anchor_date,country,metric,quantity,"
                "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
                "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
ok = True


def chk(cond, msg):
    global ok
    print(("    PASS  " if cond else "    FAIL  ") + msg)
    ok = ok and bool(cond)


chk(lines[0] == hdr_expected, "header matches exactly (24 columns, no horizon column)")
chk(len(lines) - 1 == 6, f"exactly 6 data rows (got {len(lines)-1})")

tab = {}
for ln in lines[1:]:
    f = ln.split(",")
    chk(f[0] == FORECAST_DATE and f[1] == ANCHOR_DATE and f[2] == COUNTRY,
        f"forecast_date/anchor_date/country on row {f[3]}/{f[4]}")
    tab[(f[3], f[4])] = [float(x) for x in f[5:]]

for metric in ("cases", "deaths"):
    rr = tab[(metric, "reporting_rate")]
    ur = tab[(metric, "underreporting_rate")]
    uf = tab[(metric, "underreporting_factor")]
    chk(all(0.0 < v <= 1.0 for v in rr), f"{metric}: reporting_rate in (0,1]")
    chk(all(0.0 <= v < 1.0 for v in ur), f"{metric}: underreporting_rate in [0,1)")
    chk(all(v >= 1.0 for v in uf), f"{metric}: underreporting_factor >= 1")
    for nm, v in (("reporting_rate", rr), ("underreporting_rate", ur),
                  ("underreporting_factor", uf)):
        chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
            f"{metric}/{nm}: lo90 <= ... <= median <= ... <= hi90")
    n = len(rr)
    e1 = max(abs(ur[i] - (1.0 - rr[n - 1 - i])) for i in range(n))
    e2 = max(abs(uf[i] - 1.0 / rr[n - 1 - i]) for i in range(n))
    chk(e1 < 5e-4, f"{metric}: underreporting_rate[loX] == 1 - reporting_rate[hiX] "
                   f"at all 19 levels (max err {e1:.2e})")
    chk(e2 < 6e-3, f"{metric}: underreporting_factor[hiX] == 1/reporting_rate[loX] "
                   f"at all 19 levels (max err {e2:.2e}, 2-dp rounding)")
    dp_ok = all(len(x.split(".")[1]) == 3 for ln in lines[1:] if ln.split(",")[3] == metric
                and ln.split(",")[4] != "underreporting_factor" for x in ln.split(",")[5:])
    chk(dp_ok, f"{metric}: rates printed to 3 dp")
    dp2 = all(len(x.split(".")[1]) == 2 for ln in lines[1:] if ln.split(",")[3] == metric
              and ln.split(",")[4] == "underreporting_factor" for x in ln.split(",")[5:])
    chk(dp2, f"{metric}: underreporting_factor printed to 2 dp")

chk(tab[("cases", "reporting_rate")][9] < tab[("deaths", "reporting_rate")][9],
    "cases are ascertained WORSE than deaths (justified in the reasoning file)")

print("\n  medians:")
for metric in ("cases", "deaths"):
    rr = tab[(metric, "reporting_rate")]
    uf = tab[(metric, "underreporting_factor")]
    ur = tab[(metric, "underreporting_rate")]
    print(f"    {metric:<7s} reporting_rate {rr[9]:.3f} (80% {rr[1]:.3f}-{rr[17]:.3f};"
          f" 90% {rr[0]:.3f}-{rr[18]:.3f})")
    print(f"            underreporting_rate {ur[9]:.3f} (80% {ur[1]:.3f}-{ur[17]:.3f})")
    print(f"            underreporting_factor {uf[9]:.2f} (80% {uf[1]:.2f}-{uf[17]:.2f};"
          f" 90% {uf[0]:.2f}-{uf[18]:.2f})")

print("\n  ALL CHECKS PASS" if ok else "\n  *** SELF-CHECK FAILURE ***")
sys.exit(0 if ok else 1)
