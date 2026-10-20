#!/usr/bin/env python3
# =====================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
# forecast_date 2026-10-20   |   information cutoff 2026-10-20 00:00 UTC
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
#   forecasts/underreporting/2026-10-20_full.csv   (6 rows: 2 metrics x 3 quantities)
#
# Every CURRENT-OUTBREAK figure below traces to an in-repo file and is asserted
# against the national cumulative series before it is used:
#   data/processed/DRC_numerical_data_daily.csv            (INSP sitrep series)
#   data/spread-summaries/spread_summary.json              (INSP / WHO AFRO / AfricaCDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
#   data/pharma-summaries/pharma_summary.json                       "
#
# Published METHODS / BENCHMARKS / EXTERNAL ASCERTAINMENT ANCHORS taken from the web
# (none of them a current-outbreak count for the series), each cited with URL + date:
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
#   BlueDot, estimate as of 9 June 2026 - 1 345 cases (95% CI 735-2 255), "approximately
#     twice the number of confirmed cases" (=> ~0.50 reporting); border-closure
#     sensitivity 2 689 (1 471-4 512) (=> ~0.25).  NEW external anchor this run.
#     https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/
#   ECDC, "Overview of available modelling evidence...", published 17 June 2026 -
#     one model put cumulative INFECTIONS as of 13 June at 3.0-10.2x reported cases
#     (90% CrI); ECDC stresses the estimates are highly uncertain.  NEW this run.
#     https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread
#   Nishiura H, et al., New Microbes New Infect, 7 July 2026 (this outbreak; R0 3.26
#     vs 8.90 depending only on whether suspected cases are counted)
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#
# Run with python3.13 (numpy only; no scipy).  Deterministic: rng seed 20261020.
# =====================================================================================

import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FORECAST_DATE = "2026-10-20"
ANCHOR_DATE = "2026-10-18"
COUNTRY = "DRC"
RNG = np.random.default_rng(20261020)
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
        )

# --- anchor cells asserted straight off the raw CSV, before any repair -------------
assert RAW[ANCHOR_DATE][0] == "9552" and RAW[ANCHOR_DATE][1] == "4602", RAW[ANCHOR_DATE]
assert RAW["2026-10-17"][0] == "9455" and RAW["2026-10-17"][1] == "4561"
assert max(d for d, v in RAW.items() if v[0] and v[1]) == ANCHOR_DATE, \
    "anchor must be the latest date on/before cutoff carrying either cumulative"
ANCHOR_CASES, ANCHOR_DEATHS = 9552, 4602
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])
assert ANCHOR_RECOV == 2550

# --- blank-cell repairs, each sourced to a named INSP sitrep in spread_summary.json -
# (2026-08-05 and 2026-10-03, repaired by earlier runs, are now CARRIED IN THE CSV
#  itself - verified below - so only two blank cells remain.)
assert RAW["2026-08-05"][0] == "4053" and RAW["2026-08-05"][1] == "1850"   # was blank
assert RAW["2026-10-03"][0] == "8544" and RAW["2026-10-03"][1] == "4114"   # was absent
BLANK_REPAIR = {
    # date        cases deaths   source
    "2026-10-07": (8787, 4242),  # INSP sitrep n deg 146 (59 new; 26 community + 11 CTE deaths)
    "2026-10-08": (8845, 4275),  # INSP sitrep n deg 147 (58 new; 14 community + 19 CTE deaths)
}
for d in BLANK_REPAIR:
    assert RAW[d][0] == "" and RAW[d][1] == "", f"{d} expected blank in CSV"

SERIES = {}
for d, (c, k, _r) in RAW.items():
    if c and k:
        SERIES[d] = (int(c), int(k))
SERIES.update(BLANK_REPAIR)

# rows absent entirely (cumulative linearly interpolated for the incidence grid only)
MISSING_ROWS = ["2026-05-15", "2026-05-16", "2026-06-12", "2026-06-26",
                "2026-06-28", "2026-07-16", "2026-07-28", "2026-07-29"]
for d in MISSING_ROWS:
    assert d not in RAW, d
assert "2026-10-03" in RAW, "the 3 October reporting gap is now filled in the CSV"

print(f"anchor_date = {ANCHOR_DATE}   cases {ANCHOR_CASES}   deaths {ANCHOR_DEATHS}"
      f"   recovered {ANCHOR_RECOV}")
print(f"crude confirmed CFR at anchor = {ANCHOR_DEATHS/ANCHOR_CASES:.5f}")
print(f"previous anchor (2026-10-13 run) = 2026-10-10: {SERIES['2026-10-10']}")


# =====================================================================================
# 2.  ANCHOR PERIOD 11-18 OCTOBER 2026  (INSP sitreps n deg 150-157, all 8 days itemised)
#     Transcribed from data/spread-summaries/spread_summary.json (DRC national entry
#     and the provincial entries) and asserted against SERIES.
# =====================================================================================
hdr("2.  Anchor period 11-18 Oct 2026 (sitreps 150-157) - every day itemised")

# reporting day : (new cases, community deaths post-mortem swab, intra-CTE deaths,
#                  cum cases, cum deaths, sitrep no)
PERIOD = [
    ("2026-10-11", 88, 37,  8, 9066, 4381, 150),
    ("2026-10-12", 79, 18, 11, 9144, 4410, 151),
    ("2026-10-13", 68, 20, 11, 9212, 4441, 152),
    ("2026-10-14", 65, 22, 15, 9277, 4478, 153),
    ("2026-10-15", 71, 18, 14, 9348, 4510, 154),
    ("2026-10-16", 67, 18,  8, 9415, 4536, 155),
    ("2026-10-17", 40,  9, 16, 9455, 4561, 156),
    ("2026-10-18", 97, 30, 11, 9552, 4602, 157),
]
# sitrep n deg 150 is internally inconsistent by ONE case: its headline gives 9,065 and
# its narrative/health-zone table 9,066.  The CSV carries 9,066; the 12 Oct cumulative
# (9,144) is consistent with the 9,065 headline.  That single case is the ONLY
# discrepancy in the whole anchor period and is carried explicitly here.
N150_HEADLINE_CASES = 9065
assert SERIES["2026-10-11"][0] == 9066

prev = SERIES["2026-10-10"]
tot_new = tot_com = tot_cte = 0
for d, nc, com, cte, cc, cd, _s in PERIOD:
    assert SERIES[d] == (cc, cd), (d, SERIES[d], (cc, cd))
    dd = cd - prev[1]
    assert dd == com + cte, (d, dd, com, cte)          # deaths reconcile EXACTLY
    tot_new += nc; tot_com += com; tot_cte += cte
    prev = (cc, cd)

CASE_INC = ANCHOR_CASES - SERIES["2026-10-10"][0]      # 574
DEATH_INC = ANCHOR_DEATHS - SERIES["2026-10-10"][1]    # 266
assert (CASE_INC, DEATH_INC) == (574, 266)
assert tot_com + tot_cte == DEATH_INC == 266
assert tot_new - CASE_INC == 1, "only the n deg 150 one-case inconsistency may remain"
NDAYS = len(PERIOD)

RHO_FLOW = tot_com / DEATH_INC                          # community share of the flow
PM_ONLY = tot_com / CASE_INC                            # post-mortem-only confirmations
INC_CFR = DEATH_INC / CASE_INC

print(f"8 days: new cases {tot_new} (cum +{CASE_INC}), deaths +{DEATH_INC} "
      f"= {tot_com} community + {tot_cte} CTE")
print(f"incidence           {CASE_INC/NDAYS:7.2f} cases/day  (prev period 536/8 = 67.00)")
print(f"deaths              {DEATH_INC/NDAYS:7.2f} /day      (prev period 256/8 = 32.00)")
print(f"incremental CFR     {INC_CFR:7.4f}            (prev 256/536 = 0.4776)")
print(f"community share     {RHO_FLOW:7.4f}            (prev 143/222 = 0.6441)")
print(f"post-mortem-only    {PM_ONLY:7.4f}            (prev 143/434 = 0.3295)")

# --- provincial cumulatives at the anchor; must sum EXACTLY to the national ---------
PROV_ANCHOR = {              # (cases, deaths) at 2026-10-18, spread_summary.json
    "Ituri":       (6960, 3217),
    "North Kivu":  (2084, 1176),
    "Haut-Uele":   ( 415,  177),
    "Tshopo":      (  73,   25),
    "Bas-Uele":    (  13,    4),   # last notified 9 Oct
    "South Kivu":  (   3,    1),
    "Sud Ubangi":  (   2,    1),
    "Nord Ubangi": (   2,    1),   # NEW 8th province, Wapinda HZ, sitrep n deg 155, 16 Oct
}
PROV_PREV = {                # (cases, deaths) at 2026-10-10, previous anchor
    "Ituri":       (6639, 3074),
    "North Kivu":  (1883, 1075),
    "Haut-Uele":   ( 379,  159),
    "Tshopo":      (  59,   22),
    "Bas-Uele":    (  13,    4),
    "South Kivu":  (   3,    1),
    "Sud Ubangi":  (   2,    1),
    "Nord Ubangi": (   0,    0),
}
assert sum(v[0] for v in PROV_ANCHOR.values()) == ANCHOR_CASES
assert sum(v[1] for v in PROV_ANCHOR.values()) == ANCHOR_DEATHS
assert sum(v[0] for v in PROV_PREV.values()) == SERIES["2026-10-10"][0]
assert sum(v[1] for v in PROV_PREV.values()) == SERIES["2026-10-10"][1]

PROV_DC = {p: PROV_ANCHOR[p][0] - PROV_PREV[p][0] for p in PROV_ANCHOR}
PROV_DD = {p: PROV_ANCHOR[p][1] - PROV_PREV[p][1] for p in PROV_ANCHOR}
assert sum(PROV_DC.values()) == CASE_INC and sum(PROV_DD.values()) == DEATH_INC
DEATH_W = {p: PROV_DD[p] / DEATH_INC for p in PROV_DD}

print("\nprovincial increments over the anchor period (cases / deaths / incr. CFR / death weight)")
for p in PROV_ANCHOR:
    c, k = PROV_DC[p], PROV_DD[p]
    print(f"  {p:<12s} +{c:4d} / +{k:4d}   "
          f"{(k/c if c else float('nan')):6.3f}   w={DEATH_W[p]:.4f}")
print("  Ituri incremental CFR 0.524 -> %.3f ; North Kivu 0.425 -> %.3f  (FIFTH consecutive"
      % (PROV_DD["Ituri"]/PROV_DC["Ituri"], PROV_DD["North Kivu"]/PROV_DC["North Kivu"]))
print("  weekly swap of the two burden provinces -> read as a DETECTION signal, not severity)")

# --- laboratory reconciliation (npi_summary.json entry 5 / context entry 265) -------
# day : (national samples, national positives, Ituri s/p, NK s/p, HU s/p, Tshopo s/p, BU s/p)
LAB = {
    "2026-10-11": (423, 88, (239, 56), (132, 28), (36, 4), (5, 0),  (11, 0)),
    "2026-10-12": (419, 79, (227, 40), (141, 27), (36, 8), (12, 4), (3, 0)),
    "2026-10-13": (394, 68, (196, 41), (157, 25), (23, 2), (3, 0),  (15, 0)),
    "2026-10-14": (506, 65, (244, 31), (216, 28), (23, 5), (8, 1),  (15, 0)),
    "2026-10-15": (462, 71, (270, 41), (128, 22), (21, 1), (16, 7), (27, 0)),
    "2026-10-16": (455, 65, (155, 44), (239, 14), (28, 7), (7, 0),  (26, 0)),
    "2026-10-17": (411, 40, (165, 27), (185, 9),  (30, 2), (12, 2), (19, 0)),
    "2026-10-18": (500, 97, (202, 42), (247, 48), (28, 7), (11, 0), (12, 0)),
}
lab_s = {k: 0 for k in ("IT", "NK", "HU", "TS", "BU")}
lab_p = {k: 0 for k in ("IT", "NK", "HU", "TS", "BU")}
nat_s = nat_p = 0
for d, (ns, np_, it, nk, hu, ts, bu) in LAB.items():
    nat_s += ns; nat_p += np_
    for key, pair in zip(("IT", "NK", "HU", "TS", "BU"), (it, nk, hu, ts, bu)):
        lab_s[key] += pair[0]; lab_p[key] += pair[1]
# provincial positives must reproduce the provincial case increments
assert lab_p["NK"] == PROV_DC["North Kivu"] == 201
assert lab_p["HU"] == PROV_DC["Haut-Uele"] == 36
assert lab_p["TS"] == PROV_DC["Tshopo"] == 14
assert lab_p["BU"] == PROV_DC["Bas-Uele"] == 0
assert lab_p["IT"] - PROV_DC["Ituri"] == 1          # the n deg 150 one-case inconsistency
# the two non-laboratory positives of the period are Nord-Ubangi's two cases (16 Oct),
# analysed outside the five provincial laboratory lines
assert sum(lab_p.values()) + PROV_DC["Nord Ubangi"] == tot_new == 575

BURDEN_S = lab_s["IT"] + lab_s["NK"] + lab_s["HU"]
BURDEN_P = lab_p["IT"] + lab_p["NK"] + lab_p["HU"]
POS_BURDEN = BURDEN_P / BURDEN_S
POS_CASEW = sum(PROV_DC[p] * (lab_p[k] / lab_s[k])
                for p, k in (("Ituri", "IT"), ("North Kivu", "NK"), ("Haut-Uele", "HU"))) \
            / (PROV_DC["Ituri"] + PROV_DC["North Kivu"] + PROV_DC["Haut-Uele"])
print(f"\nlaboratory: national {nat_s/NDAYS:.1f} samples/day (prev 403.4), "
      f"positivity {nat_p/nat_s:.4f} (prev 0.154)")
print(f"            burden-province {BURDEN_S/NDAYS:.1f}/day (prev 377.3), "
      f"pooled positivity {POS_BURDEN:.4f} (prev 0.159), case-weighted {POS_CASEW:.4f} (prev 0.160)")


# =====================================================================================
# 3.  METHOD
#
#   p = C_rep / C_true  (case reporting rate)      q = D_rep / D_true (death rate)
#   CFR_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj * (p/q)   =>   p/q = CFR_true/CFR_adj
#
#   The CFR identity yields only the RATIO.  q is therefore built bottom-up from where
#   deaths occur and how they are captured (section 4); p is recovered from the ratio
#   (strand 1, section 6) and blended with an independent surveillance-funnel +
#   external-anchor prior (strand 2, section 7); a final step credits back the share of
#   the currently-missing stock that retrospective reconciliation will still recover
#   (BETA, section 8), which is what keeps this estimand disjoint from late reporting.
#
#   3.1  Delay-adjusted observed CFR (Nishiura 2009 denominator correction)
#        CFR_adj(T) = D(T) / sum_i c_i F(T - t_i)
#        F = mixture: mass w0 at 0 days (community deaths confirmed by POST-MORTEM
#            swab - case and death notified the same day) + (1-w0) Gamma(mean 6, sd 4).
#        w0 is set to RHO, the non-CTE share of confirmed deaths (section 4.1).
#        >>> THIS is what stops deaths that have not yet occurred, or not yet been
#        >>> reported, among recent cases from being read as underreporting. <<<
# =====================================================================================
hdr("3.  Delay-adjusted observed CFR")

def daily_incidence(series, anchor):
    """Daily incident confirmed cases from the repaired cumulative series.
    Cumulative linearly interpolated across the eight absent reporting days."""
    d0 = dt.date.fromisoformat(min(series))
    d1 = dt.date.fromisoformat(anchor)
    days = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    cum = []
    for d in days:
        k = d.isoformat()
        cum.append(float(series[k][0]) if k in series else float("nan"))
    # linear interpolation of the NaNs
    idx = [i for i, v in enumerate(cum) if not math.isnan(v)]
    for i, v in enumerate(cum):
        if math.isnan(v):
            lo = max(j for j in idx if j < i)
            hi = min(j for j in idx if j > i)
            cum[i] = cum[lo] + (cum[hi] - cum[lo]) * (i - lo) / (hi - lo)
    inc = [cum[0]] + [cum[i] - cum[i - 1] for i in range(1, len(cum))]
    return days, inc

DAYS, INC = daily_incidence(SERIES, ANCHOR_DATE)
assert abs(sum(INC) - ANCHOR_CASES) < 1e-6

def gamma_cdf(x, shape, scale):
    """Regularised lower incomplete gamma P(shape, x/scale) - series/CF, no scipy."""
    if x <= 0:
        return 0.0
    x = x / scale
    if x < shape + 1.0:                       # series expansion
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
    # continued fraction for Q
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

# w0 is RHO; RHO is finalised in section 4.1, so the point value is taken there and the
# CFR recomputed.  Provisional call with the previous run's RHO for the printout only.
MEAN_DELAY, SD_DELAY = 6.0, 4.0


# =====================================================================================
# 4.  DEATH ASCERTAINMENT, BOTTOM-UP  ->  q_gap
# =====================================================================================
hdr("4.  Death ascertainment (bottom-up)")

# -------------------------------------------------------------------------------
# 4.1  RHO - non-CTE ("community") share of REPORTED confirmed deaths
#      Fixed, documented three-way blend, UNCHANGED in form since the 2026-09-29 run
#      (the weights were chosen then so that the rule reproduced that run's published
#      0.612 from its own inputs), so any movement is data, not rule.
# -------------------------------------------------------------------------------
W_CUM, W_FLOW, W_WHO = 0.65, 0.22, 0.13
assert abs(W_CUM + W_FLOW + W_WHO - 1.0) < 1e-12

WHO_CUM_SHARE_2AUG = 0.554          # WHO: 55.4% of confirmed deaths outside designated
D_2AUG = SERIES["2026-08-02"][1]    # treatment facilities, cumulative at 2 Aug 2026
assert D_2AUG == 1707

# pooled INSP itemised community/total over ALL itemised days 3 Aug - 18 Oct:
#   1 574/2 433 through 10 Oct (previous run) + this period's 172/266
POOLED_COM, POOLED_TOT = 1574 + tot_com, 2433 + DEATH_INC
RHO_POOLED = POOLED_COM / POOLED_TOT
RHO_CUM = (WHO_CUM_SHARE_2AUG * D_2AUG + RHO_POOLED * (ANCHOR_DEATHS - D_2AUG)) / ANCHOR_DEATHS

# WHO weekly share: report 21 (28 Sep - 4 Oct) 150/224 = 67.0%.  NO WHO WEEKLY VINTAGE
# WAS PUBLISHED FOR THE ANCHOR PERIOD (no external situation report 22 anywhere in the
# four summary files), so this term is CARRIED FORWARD STALE and keeps RHO's sd wide.
RHO_WHO = 150 / 224
WHO_VINTAGE_STALE = True

RHO = round(W_CUM * RHO_CUM + W_FLOW * RHO_FLOW + W_WHO * RHO_WHO, 3)
RHO_SD = 0.055                       # HELD: WHO's term is stale and last disagreed in
                                     # DIRECTION with INSP's flow; see reasoning section 4.1
print(f"  pooled itemised 3 Aug-18 Oct : {POOLED_COM}/{POOLED_TOT} = {RHO_POOLED:.4f}")
print(f"  cumulative-consistent        : {RHO_CUM:.4f}   (prev run 0.6104)")
print(f"  current flow 11-18 Oct       : {RHO_FLOW:.4f}   (prev run 0.6441)")
print(f"  WHO weekly (STALE, 28 Sep-4 Oct): {RHO_WHO:.4f}")
print(f"  RHO = {W_CUM}*{RHO_CUM:.4f} + {W_FLOW}*{RHO_FLOW:.4f} + {W_WHO}*{RHO_WHO:.4f}"
      f" = {RHO:.3f}   (prev run 0.625), sd {RHO_SD}")
# Corroboration from INSP's North Kivu case-management pillar, which independently
# measures the WHO-definition sub-category: 27 of 49 deaths (55.1%) on 14 Oct and 36 of
# 57 (63.2%) on 15 Oct occurred in NON-DEDICATED health establishments - i.e. before any
# home deaths are added.  Supports RHO at or above the blend; not double-counted.

# -------------------------------------------------------------------------------
# 4.2  a, s  - capture probabilities inside / outside the CTE stream
# -------------------------------------------------------------------------------
A_MEAN, A_Q05, A_Q95 = 0.97, 0.92, 0.997     # deaths INSIDE a CTE: confirmed inpatients

# Safe-and-dignified-burial pillar, 11-18 Oct, from npi_summary.json.
# Alerts are as published, i.e. INCLUDING alerts carried over from the previous day -
# the same convention as the three previous runs, so the weeks are comparable.
ITURI_SDB = {  # day: (alerts, burials, swabbed, bodies-reached denominator or None)
    "2026-10-11": (68,  55, 56, None),
    "2026-10-12": (113, 80, 76, 102),
    "2026-10-13": (113, 79, 88, 96),
    "2026-10-14": (94,  61, 64, 81),
    "2026-10-15": (102, 64, 69, 90),
    "2026-10-16": (99,  59, 75, 92),
    "2026-10-17": (89,  74, 65, 79),
    "2026-10-18": (76,  44, 51, 67),
}
IT_AL = sum(v[0] for v in ITURI_SDB.values())
IT_BU = sum(v[1] for v in ITURI_SDB.values())
IT_SW = sum(v[2] for v in ITURI_SDB.values())
IT_BODY = sum(v[3] for v in ITURI_SDB.values() if v[3] is not None)
IT_SW_BODY = sum(v[2] for v in ITURI_SDB.values() if v[3] is not None)
S_ITURI = IT_SW / IT_AL                      # swab / alert  - the conditioning used
S_ITURI_BODY = IT_SW_BODY / IT_BODY          # swab / body REACHED - printed as a bound

# North Kivu: swab counts published on 7 of the 8 days (14 Oct silent on the pillar).
NK_SDB = {   # day: (new alerts, carried over, burials, swabbed)
    "2026-10-11": (54, 48, 57, 54),
    "2026-10-12": (59, 45, 63, 59),
    "2026-10-13": (39,  0, 39, 39),
    # 2026-10-14 : no burial-pillar figures published (50 SDB pending for want of family
    #              agreement; 27 of 49 deaths in non-dedicated health establishments)
    "2026-10-15": (57, 50, 62, 57),
    "2026-10-16": (59, 45, 60, 59),
    "2026-10-17": (58, 44, 55, 58),
    "2026-10-18": (55, 47, 62, 55),
}
NK_SILENT_DAYS = 1
NK_NEW = sum(v[0] for v in NK_SDB.values())
NK_SW = sum(v[3] for v in NK_SDB.values())
NK_EXPECTED = sum(v[0] + v[1] for v in NK_SDB.values())
NK_BURIALS = sum(v[2] for v in NK_SDB.values())
S_NK_OBS = NK_SW / NK_NEW                    # = 1.000 on the days it published
NK_BURIAL_COMPLETION = NK_BURIALS / NK_EXPECTED

# Haut-Uele: 13 Oct repeats 12 Oct VERBATIM (identical scorecard values, identical
# provider briefings, identical 9/6/7) and is excluded; 14 and 18 Oct publish none.
HU_SDB = {"2026-10-11": (9, 8, 5), "2026-10-12": (9, 6, 7),
          "2026-10-15": (3, 3, 3), "2026-10-16": (4, 4, 3), "2026-10-17": (2, 1, 1)}
HU_AL = sum(v[0] for v in HU_SDB.values()); HU_SW = sum(v[2] for v in HU_SDB.values())
S_HU = HU_SW / HU_AL

# Tshopo: days publishing both an alert/body denominator and a swab count.
TS_SDB = {"2026-10-11": (2, 1), "2026-10-12": (3, 3), "2026-10-13": (7, 3),
          "2026-10-18": (3, 0)}   # 18 Oct: "the absence of the families prevented the
                                  # swabbing of bodies"
TS_AL = sum(v[0] for v in TS_SDB.values()); TS_SW = sum(v[1] for v in TS_SDB.values())
S_TS = TS_SW / TS_AL

print(f"  Ituri      swab/alert {IT_SW}/{IT_AL} = {S_ITURI:.4f} (prev 483/694 = 0.696);"
      f"  burial/alert {IT_BU}/{IT_AL} = {IT_BU/IT_AL:.4f} (prev 0.695)")
print(f"             swab / body REACHED {IT_SW_BODY}/{IT_BODY} = {S_ITURI_BODY:.4f}"
      f"   (new denominator published from 12 Oct)")
print(f"  North Kivu swab/new alert {NK_SW}/{NK_NEW} = {S_NK_OBS:.4f} on {len(NK_SDB)} of 8 days"
      f"  (prev 247/247 on 5 of 7)")
print(f"             burial completion vs expected deaths {NK_BURIALS}/{NK_EXPECTED}"
      f" = {NK_BURIAL_COMPLETION:.4f}  (prev 249/470 = 0.530)")
print(f"  Haut-Uele  swab/alert {HU_SW}/{HU_AL} = {S_HU:.4f} (prev 15/24 = 0.625)")
print(f"  Tshopo     swab/alert {TS_SW}/{TS_AL} = {S_TS:.4f} (prev 11/20 = 0.550)")

PROV_S = {"Ituri": S_ITURI, "North Kivu": S_NK_OBS, "Haut-Uele": S_HU, "Tshopo": S_TS}
WSUM = sum(DEATH_W[p] for p in PROV_S)         # Bas-Uele / Nord Ubangi are UNMEASURED
S_OBS = sum(DEATH_W[p] * PROV_S[p] for p in PROV_S) / WSUM

# CONSERVATIVE branch: the single North Kivu day on which the burial pillar published
# nothing is imputed at that province's OWN burial-completion rate (the only coverage
# measurement the pillar gives for such a day), at its mean published new-alert volume.
# SAME RULE as the three previous runs.
NK_MEAN_ALERTS = NK_NEW / len(NK_SDB)
NK_CONS = (NK_SW + NK_BURIAL_COMPLETION * NK_MEAN_ALERTS * NK_SILENT_DAYS) / \
          (NK_NEW + NK_MEAN_ALERTS * NK_SILENT_DAYS)
PROV_S_CONS = dict(PROV_S); PROV_S_CONS["North Kivu"] = NK_CONS
S_CONS = sum(DEATH_W[p] * PROV_S_CONS[p] for p in PROV_S_CONS) / WSUM

# -------------------------------------------------------------------------------
# 4.3  Capture-recapture BOUND on the burial-alert denominator (Ituri), and the
#      margin it buys.  Technique: Polonsky et al., EID 2021;27(12):3063-72.
#      Stream A = safe-burial-pillar death alerts; stream B = community-engagement
#      pillar death alerts (reported from only ~10-12 of Ituri's 28 affected health
#      zones, 35.7-42.9%).  The overlap m is not published, so Chapman can only be
#      evaluated as a BOUND:  N_hat = (A+1)(B+1)/(m+1) - 1.
# -------------------------------------------------------------------------------
STREAM_A = IT_AL                                     # 754
STREAM_B = 129 + 84 + 159 + 152 + 139 + 70 + 186 + 92  # 1011 (npi_summary entry 24)
assert STREAM_B == 1011
def chapman(A, B, m):
    return (A + 1) * (B + 1) / (m + 1) - 1.0
print(f"\n  capture-recapture bound: A={STREAM_A} burial alerts, B={STREAM_B} community"
      f" death alerts  ->  B/A = {STREAM_B/STREAM_A:.3f}")
print("     (B/A was 0.60 three runs ago, 1.00 two runs ago, 1.11 last run)")
for m in (STREAM_A, 700, 600, 500, 400):
    n = chapman(STREAM_A, STREAM_B, m)
    print(f"       overlap m={m:4d}  ->  N_hat {n:7.0f}   swab coverage {IT_SW/n:.3f}")
NEST_COVER = IT_SW / chapman(STREAM_A, STREAM_B, STREAM_A)   # maximal-nesting coverage
COND_GAP_ITURI = S_ITURI - NEST_COVER                        # conditioning gap

# The standing margin is made RESPONSIVE to that bound instead of being a fixed 0.013.
# PHI is calibrated so that the rule reproduces the PREVIOUS run's published margin
# (0.013) from the PREVIOUS run's own inputs: its Ituri gap was 0.699-0.630 = 0.069 at
# an Ituri death weight of 0.551, i.e. a weighted gap of 0.0380, and 0.013/0.0380 = 0.342.
PHI = 0.013 / ((0.699 - 0.630) * 0.551)
MARGIN = PHI * COND_GAP_ITURI * DEATH_W["Ituri"]
S_MEAN = round(S_CONS - MARGIN, 3)
S_Q05, S_Q95 = 0.585, 0.905          # lower tail widened in ABSOLUTE terms vs last run
                                     # (0.740-0.560 = 0.180 -> 0.771-0.585 = 0.186)
print(f"\n  death-weighted observed      {S_OBS:.4f}   (prev 0.803)")
print(f"  death-weighted conservative  {S_CONS:.4f}   (prev 0.753)   "
      f"[NK silent-day imputation at {NK_BURIAL_COMPLETION:.3f}]")
print(f"  maximal-nesting swab coverage (Ituri) {NEST_COVER:.4f} vs observed {S_ITURI:.4f}"
      f"  -> conditioning gap {COND_GAP_ITURI:.4f}")
print(f"  PHI = {PHI:.4f} (calibrated on last run's margin) -> margin {MARGIN:.4f} (was 0.013)")
print(f"  s = {S_CONS:.4f} - {MARGIN:.4f} = {S_MEAN:.3f}   (prev run 0.740),"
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
print(f"\n  kappa = 1 - {KAPPA_DEFICIT:.1f}/{ANCHOR_DEATHS} = {KAPPA:.3f}   (prev run 0.969)")


# =====================================================================================
# 5.  POINT ARITHMETIC (medians) - recompute the delay-adjusted CFR at the final RHO
# =====================================================================================
hdr("5.  Point arithmetic")

CFR_ADJ, EFF_DENOM = cfr_adjusted(RHO, MEAN_DELAY, SD_DELAY)
print(f"  crude CFR {ANCHOR_DEATHS/ANCHOR_CASES:.5f}  ->  delay-adjusted {CFR_ADJ:.4f}"
      f"   (w0 = RHO = {RHO}, Gamma mean {MEAN_DELAY} sd {SD_DELAY})")
print(f"  effective denominator {EFF_DENOM:.0f} of {ANCHOR_CASES} reported cases"
      f" ({EFF_DENOM/ANCHOR_CASES:.3%})  - right-censoring is small precisely because")
print("  most deaths are ascertained AT death by post-mortem swab")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"    sensitivity w0={w0}, mean={mu}: CFR_adj = {cfr_adjusted(w0, mu, SD_DELAY)[0]:.4f}")
CFR_ADJ_SD = 0.025

R_POINT = RHO * A_MEAN / ((1 - RHO) * S_MEAN)
Q_GAP_POINT = KAPPA * (A_MEAN + S_MEAN * R_POINT) / (1 + R_POINT)
print(f"\n  R = rho*a/((1-rho)*s) = {R_POINT:.4f}")
print(f"  q_gap = kappa*(a + s*R)/(1+R) = {Q_GAP_POINT:.4f}"
      f"   -> current-gap death factor {1/Q_GAP_POINT:.3f}x   (prev run 0.787 / 1.27x)")


# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 1 - CFR deconvolution
# =====================================================================================
hdr("6.  Case ascertainment strand 1 - CFR deconvolution")

CFR_BENCH, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, pooled BDBV
LAMBDA, LAMBDA_SD = 1.10, 0.12            # severity uplift of THIS outbreak/setting
LAMBDA_LO, LAMBDA_HI = 0.85, 1.60
# LAMBDA 1.11 -> 1.10, a small TRIM, on the net of:
#   DOWN: North Kivu's out-of-standard share fell 31.1% (WHO, 4 Oct) to 27.5% pooled
#         over 12-14 Oct (112/445, 140/468, 123/453 - npi_summary entry 11 /
#         context entry 157); recoveries accelerated from 17.9/day to
#         (2550-2356)/8 = 24.25/day; frontline-provider vaccination LAUNCHED in North
#         Kivu (16 Oct, Beni HGR) and expanded in Ituri (1 007 cumulative by 13 Oct,
#         5 900 Ervebo doses received 12 Oct) and Haut-Uele (399/858); the standardised
#         Isiro ETC was handed over (8 Oct) and the Musienene ETC began care (16 Oct);
#         Ituri bed occupancy only 33-38%.
#   UP:   Ituri's blood stock fell to 16 bags (15 Oct), then to an "imminent risk of
#         stock-out" with 6 bags (17 Oct) before 100 bags arrived on 18 Oct, with the
#         "low reception capacity of certain CTE/CT" and 44-47 critical patients listed
#         throughout; North Kivu's ETC bed occupancy reached 89.0% (12 Oct); the Pawa
#         ETC has no fence, one latrine and no cleaning equipment (17 Oct); Tshopo
#         lacks resuscitation equipment and specialists (11-16 Oct); baseline
#         evaluations found the Mambangu garrison, Nyakunde, Carl Becker, Oicha and
#         Kyondo facilities unfit (13-16 Oct); Haut-Uele's free-care subsidy deficit
#         persists in its seven most affected health zones (16-17 Oct).
# The provincial incremental CFRs are NOT used: Ituri 0.524 -> 0.445 and North Kivu
# 0.425 -> 0.502 is the FIFTH consecutive weekly swap, so they are read as a detection
# signal in both directions, not as severity.
CFR_TRUE_POINT = CFR_BENCH * LAMBDA
PQ_POINT = min(CFR_TRUE_POINT / CFR_ADJ, 1.0)
P_CFR_POINT = Q_GAP_POINT * PQ_POINT
print(f"  CFR_true = {CFR_BENCH} x lambda {LAMBDA} = {CFR_TRUE_POINT:.4f}")
print(f"  p/q = min(CFR_true/CFR_adj, 1) = {PQ_POINT:.4f}   (prev run 0.739)")
print(f"  p_cfr = q_gap x p/q = {P_CFR_POINT:.4f}")


# =====================================================================================
# 7.  CASE ASCERTAINMENT, STRAND 2 - surveillance funnel + external anchors
# =====================================================================================
hdr("7.  Case ascertainment strand 2 - funnel + external anchors")

# national alert cascade, 11-18 Oct (npi_summary entry 0 / context entry 209)
CASCADE = {   # day: (alerts, verified, validated, investigated, transferred, provinces)
    "2026-10-11": (2503, 2503, 334, 334, 143, 6),
    "2026-10-12": (3098, 3047, 522, 496, 262, 5),
    "2026-10-13": (3140, 3080, 513, 506, 317, 6),   # "3 080 verified" stated as 93.8%
    "2026-10-14": (4048, 3988, 612, 612, 242, 6),
    "2026-10-15": (3779, 3421, 545, 528, 240, 5),   # stated 92.9%, actually 90.5%
    "2026-10-16": (3320, 3289, 530, 513, 271, 5),
    "2026-10-17": (2659, 2651, 458, 450, 151, 5),
    "2026-10-18": (3244, 3241, 474, 468, 232, 6),
}
AL = sum(v[0] for v in CASCADE.values()); VE = sum(v[1] for v in CASCADE.values())
VA = sum(v[2] for v in CASCADE.values()); IN_ = sum(v[3] for v in CASCADE.values())
TR = sum(v[4] for v in CASCADE.values())
# conservative reading wherever a report contradicts itself (same convention as the
# previous runs: take the STATED percentage, not the implied one)
VE_CONS = (2503 + 3047 + round(0.938 * 3140) + 3988 + 3421 + 3289 + 2651 + 3241)

FOLLOWUP = {  # day: (contacts seen, contacts to be followed, provinces reporting)
    "2026-10-11": (21512, 27043, 6), "2026-10-12": (25469, 32811, 5),
    "2026-10-13": (26870, 32864, 6), "2026-10-14": (25956, 33264, 6),
    "2026-10-15": (27976, 35306, 5), "2026-10-16": (26216, 33125, 6),
    "2026-10-17": (28144, 35162, 6), "2026-10-18": (25164, 32744, 7),
}
FU_SEEN = sum(v[0] for v in FOLLOWUP.values()); FU_TOT = sum(v[1] for v in FOLLOWUP.values())
CASES_PREV_21D = ANCHOR_CASES - SERIES["2026-09-27"][0]
CONTACTS_PER_CASE = (FU_TOT / NDAYS) / CASES_PREV_21D

print(f"  alert verification      {VE}/{AL} = {VE/AL:.4f}   (conservative {VE_CONS/AL:.4f};"
      f" prev run 0.993)")
print(f"  investigation           {IN_}/{VA} = {IN_/VA:.4f}   (prev run 1.000)")
print(f"  transfer to CT/CTE      {TR}/{VA} = {TR/VA:.4f}   (prev run 1379/2807 = 0.491)")
print(f"  contact follow-up       {FU_SEEN}/{FU_TOT} = {FU_SEEN/FU_TOT:.4f}  (prev 0.814)")
print(f"  contacts per case notified in previous 21 d {CONTACTS_PER_CASE:.1f} (prev 24.1)")

# North Kivu community-alert notification, 650 expected per day.  16 Oct REPEATS 11 Oct
# VERBATIM (identical home visits, talks, sessions, 266/650, 14/17 feedbacks) and is
# excluded, exactly as the previous run excluded NK's 6 Oct verbatim repeat.
NK_COMM = {"2026-10-11": 266, "2026-10-12": 435, "2026-10-13": 469, "2026-10-14": 561,
           "2026-10-15": 263, "2026-10-17": 372, "2026-10-18": 562}
NK_COMM_RATE = sum(NK_COMM.values()) / (650 * len(NK_COMM))
print(f"  NK community alerts notified {sum(NK_COMM.values())}/{650*len(NK_COMM)}"
      f" = {NK_COMM_RATE:.4f}   (prev run 0.422)")

# ---- the funnel prior, built as a documented sum of named movements ---------------
STRAND2_PREV = 0.555                 # the 2026-10-13 run's published level
MOVE_TESTING   =  0.000   # throughput +11.6% in the burden provinces (377.3 -> 421.0
                          # samples/day) but pooled positivity ROSE 0.159 -> 0.166 and
                          # case-weighted 0.160 -> 0.170; the two cancel.  Last run
                          # credited +0.015 for throughput AND positivity both moving
                          # favourably; only one of the two did so this week.
MOVE_CASCADE   = -0.015   # verification 0.993 -> 0.978, investigation 1.000 -> 0.980,
                          # transfer 0.491 -> 0.466, follow-up 0.814 -> 0.790,
                          # contacts/case 24.1 -> 23.0: all five down.  A SIXTH adverse
                          # item is named but not separately weighted because its
                          # denominator is published on only two of the eight days:
                          # Ituri's IPC ring opening collapsed from 150/245 = 61.2% last
                          # run to 8/22 (36.4%) on 11 Oct and 9/49 (18.4%) on 13 Oct,
                          # i.e. 17/71 = 23.9% on the days it was published, while a
                          # providers' strike over non-payment stopped work in the BUNIA
                          # health zone on 14 Oct and Bunia's own contact follow-up stood
                          # at 26.0% (936/3 599) on 18 Oct.  Including it would push
                          # strand 2 lower still, so -0.015 is the cautious side.
MOVE_COMMUNITY = +0.012   # NK community-alert notification 0.422 -> 0.644;
                          # post-mortem-only confirmations 0.330 -> 0.300.
MOVE_PERIPHERY = -0.007   # an EIGHTH province affected (Nord-Ubangi / Wapinda, 16 Oct)
                          # with no prior preparedness; Bas-Uele's "weak reporting of
                          # community death alerts" repeated on EVERY day 12-18 Oct and
                          # 15-18 verified patients left in the community for want of
                          # isolation (12-13 Oct); the PK12 Isiro control-point staff
                          # resigned (12 Oct) then struck (18 Oct); two confirmed cases
                          # escaped from Bafwasende and swabbing was refused there
                          # (16-18 Oct) with teams assaulted; a drivers' demonstration
                          # disrupted the Mudzi Bala control point (18 Oct).
STRAND2_MEAN = round(STRAND2_PREV + MOVE_TESTING + MOVE_CASCADE
                     + MOVE_COMMUNITY + MOVE_PERIPHERY, 3)
# External ascertainment anchors.  Their LEVEL adjustment (-0.025 for Africa CDC /
# INRB / Imperial "30-40% of cases detected", 20 Aug) is ALREADY inside STRAND2_PREV.
# The two anchors added this run - BlueDot (9 Jun; ~0.50 base, ~0.25 border-closure
# sensitivity) and ECDC's 17 Jun overview (infections 3.0-10.2x reported as of 13 Jun,
# i.e. 0.10-0.33, but for INFECTIONS, a different estimand from symptomatic cases) -
# are OLDER vintages than the anchor and both sit at or below this prior, so they
# widen the LOWER TAIL rather than shift the centre.
STRAND2_Q05, STRAND2_Q95 = 0.265, 0.785      # (prev run 0.280, 0.790)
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
      f"   (prev run 0.561 / 1.78x)")


# =====================================================================================
# 8.  BETA - from the CURRENT gap to the PERMANENT undercount (backfill credit)
#     This is the ONE place the two estimands touch, and it is what keeps them
#     disjoint: a case sitting in a provincial database today and reconciled into the
#     national count next week is LATE REPORTING (the other agent's task), not a
#     permanent miss, so a share BETA of the currently-missing stock is credited back.
# =====================================================================================
hdr("8.  Backfill credit BETA")

BETA_MEAN = 0.055                    # prev run 0.060
BETA_Q05, BETA_Q95 = 0.004, 0.153    # prev run 0.004, 0.167
# TWELFTH consecutive week with no batch flow.  This week ALL EIGHT days carry an
# itemising sitrep (n deg 150-157 - the previous run had a missing 3 October reporting day
# it could not itemise, and that is the trim it deferred); the daily new-case counts
# reconcile to the cumulative to within the single case of n deg 150's internal
# inconsistency; the deaths reconcile EXACTLY; the provincial cumulatives reconcile
# EXACTLY to the national at the anchor; and the provincial laboratory positives
# reproduce the provincial case increments.  The trim is only -0.005 because NO new WHO
# weekly vintage was published this run (external situation report 21, data as of
# 4 Oct, remains the latest), so there is no independent corroboration of the week.
# The last quantified batch remains the week to 26 July (272 of 839 case additions =
# 32.4%, 174 of 470 death additions = 37.0%).
MISSING_STOCK = ANCHOR_CASES / P_GAP_POINT - ANCHOR_CASES
BETA_MECH = (45 / MISSING_STOCK, 70 / MISSING_STOCK)
print(f"  missing case stock at p_gap: {MISSING_STOCK:.0f}")
print(f"  mechanical beta from a ~23 cases/week batch flow at a 2-3 week reconciliation"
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
    probe = np.random.default_rng(11).random(200_000)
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

rho   = trunc_normal(RHO, RHO_SD, 0.46, 0.82, NDRAW)
a     = RNG.beta(A_a, A_b, NDRAW)
s     = RNG.beta(S_a, S_b, NDRAW)
kappa = trunc_normal(KAPPA, KAPPA_SD, 0.86, 1.0, NDRAW)
cfr_adj = trunc_normal(CFR_ADJ, CFR_ADJ_SD, 0.42, 0.60, NDRAW)
lam   = trunc_normal(LAMBDA, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI, NDRAW)
cfr_true = RNG.normal(CFR_BENCH, CFR_BENCH_SD, NDRAW) * lam
cfr_true = np.clip(cfr_true, 0.10, 0.95)
strand2 = RNG.beta(T2_a, T2_b, NDRAW)
beta  = RNG.beta(B_a, B_b, NDRAW)

R = rho * a / ((1.0 - rho) * s)
q_gap = kappa * (a + s * R) / (1.0 + R)
q_gap = np.clip(q_gap, 1e-6, 1.0)

pq = np.minimum(cfr_true / cfr_adj, 1.0)
p_cfr = np.clip(q_gap * pq, 1e-6, 1.0)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)                       # a case cannot beat a death here

p = p_gap + beta * (1.0 - p_gap)
q = q_gap + beta * (1.0 - q_gap)
p = np.clip(p, 1e-6, 1.0)
q = np.clip(q, 1e-6, 1.0)

for nm, arr in (("q_gap", q_gap), ("p/q", pq), ("p_cfr", p_cfr), ("p_gap", p_gap),
                ("p (final)", p), ("q (final)", q)):
    print(f"    {nm:<10s} median {np.median(arr):.4f}   90% "
          f"[{np.quantile(arr,0.05):.4f}, {np.quantile(arr,0.95):.4f}]")

# ---- sensitivities named in the reasoning file ------------------------------------
hdr("9.1  Sensitivities")
def case_factor_at(lmbda):
    ct = CFR_BENCH * lmbda
    pq_ = min(ct / CFR_ADJ, 1.0)
    pc = Q_GAP_POINT * pq_
    pg = min(math.exp(W_STRAND1*math.log(pc) + W_STRAND2*math.log(STRAND2_MEAN)), Q_GAP_POINT)
    bmed = float(np.median(beta))
    return 1.0 / (pg + bmed * (1 - pg))
for l in (1.00, LAMBDA, 1.25):
    print(f"    lambda = {l:.2f}  ->  case factor {case_factor_at(l):.2f}")
bmed = float(np.median(beta))
print(f"    beta = 0          ->  case factor {1/P_GAP_POINT:.2f}, "
      f"death factor {1/Q_GAP_POINT:.2f}")
print(f"    beta at its 95th ({BETA_Q95}) -> case factor "
      f"{1/(P_GAP_POINT + BETA_Q95*(1-P_GAP_POINT)):.2f}, death factor "
      f"{1/(Q_GAP_POINT + BETA_Q95*(1-Q_GAP_POINT)):.2f}")
# North Kivu's silent burial-pillar day, the largest single lever on the death side
S_OPT = round(S_OBS - MARGIN, 3)
R_OPT = RHO * A_MEAN / ((1 - RHO) * S_OPT)
Q_OPT = KAPPA * (A_MEAN + S_OPT * R_OPT) / (1 + R_OPT)
print(f"    if NK's one silent day were as good as its seven published days: s = {S_OPT:.3f}"
      f"  ->  death factor {1/(Q_OPT + bmed*(1-Q_OPT)):.2f} (published "
      f"{1/float(np.median(q)):.2f})")
# capture-recapture: if s were pushed to the maximal-nesting bound in Ituri
S_CR = round(sum(DEATH_W[p_] * (NEST_COVER if p_ == "Ituri" else PROV_S_CONS[p_])
                 for p_ in PROV_S_CONS) / WSUM, 3)
R_CR = RHO * A_MEAN / ((1 - RHO) * S_CR)
Q_CR = KAPPA * (A_MEAN + S_CR * R_CR) / (1 + R_CR)
print(f"    if Ituri swab coverage were the maximal-nesting bound {NEST_COVER:.3f}:"
      f" s = {S_CR:.3f}  ->  death factor {1/(Q_CR + bmed*(1-Q_CR)):.2f}")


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

# ---- implied corrected totals, context only ---------------------------------------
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
      f"   (prev run 1.36x)")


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
