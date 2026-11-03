#!/usr/bin/env python3.13
# =====================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
# forecast_date 2026-11-03   |   information cutoff 2026-11-03 01:05 UTC
#
# Estimand: of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date
#           (by symptom onset for cases, by date of death for deaths), whether or not
#           they were ever tested, the fraction EVER reported as a confirmed case /
#           confirmed death - INCLUDING reports that arrive after the anchor.
#           Reports still pending are NOT underreporting here; they belong to the
#           separate late-reporting / nowcast-delay task, which another agent runs.
#           The two estimands are non-overlapping by construction: this script
#           estimates the share that is NEVER reported, and explicitly credits back
#           (section 7) the share of the currently-missing stock that retrospective
#           reconciliation will still recover.
#           This is a PRESENT-STATE nowcast keyed to anchor_date.  It is NOT a
#           four-week forecast of counts, regime or spillover; it has no +1..+4
#           horizons and no `horizon` / `days_from_anchor` column.
#
# Output written by this script:
#   forecasts/underreporting/2026-11-03_full.csv   (6 rows: 2 metrics x 3 quantities)
#
# Every CURRENT-OUTBREAK figure below traces to an in-repo file and is asserted
# against the national cumulative series before it is used:
#   data/processed/DRC_numerical_data_daily.csv            (INSP sitrep series)
#   data/spread-summaries/spread_summary.json              (INSP / WHO AFRO / AfricaCDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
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
#   MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969-72 (2007 Uganda BDBV index)
#   Polonsky JA, Boehning D, Keita M, et al., Emerg Infect Dis 2021;27(12):3063-72
#     capture-recapture completeness of contact tracing, DRC 2018-2020
#     https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
#   Gignoux E, Idowu R, Bawo L, et al., Emerg Infect Dis 2015;21(12):2265-7
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/
#   Dalziel BD, Scarpino SV, Hebert-Dufresne L, et al., PLoS Negl Trop Dis
#     2018;12(1):e0006161
#   Meltzer MI, et al., MMWR Suppl 2014;63(3):1-14 (bed-occupancy correction 2.5)
#   Richardson ET, et al., PLoS Negl Trop Dis 2016;10(11):e0005087 (Sukudu serosurvey)
#   CDC MMWR 75(35), 10 September 2026
#     https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm
#   WHO Disease Outbreak News DON618, 25 September 2026
#     https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618
#   Africa CDC / INRB / Imperial College London, 20-22 August 2026 - "only 30 to 40
#     percent of cases currently being detected"
#     https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc
#   Imperial College London / WHO, 19-20 May 2026 (~400-900 true cases by 20 May)
#     https://www.imperial.ac.uk/media/imperial-college/medicine/mrc-gida/Report-ebola-update-20-05-2026.pdf
#   BlueDot, as of 22 May / 9 June 2026
#     https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/
#   ECDC, "Overview of available modelling evidence...", 17 June 2026 (3.0-10.2x
#     INFECTIONS, a different estimand)
#     https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf
#   Nishiura H, et al., New Microbes New Infect, 7 July 2026 (this outbreak)
#     https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/
#   DEMOGRAPHIC PLAUSIBILITY CEILING (section 4.4), both population-level background
#   statistics, neither a current-outbreak count:
#     Ituri Province population 4 392 200 (2020 estimate)
#       https://en.wikipedia.org/wiki/Ituri_Province       (retrieved 2026-11-03)
#     DR Congo crude death rate ~8.5 per 1 000 per year (World Bank, 2023)
#       https://www.macrotrends.net/global-metrics/countries/cod/democratic-republic-of-congo/death-rate
#       (retrieved 2026-11-03)
#   EXTERNAL CORROBORATION of the in-repo series this week (figures NOT taken from the
#   web - quoted only because they reproduce in-repo cells exactly):
#     ECDC, "Updates for Ebola disease outbreak caused by Bundibugyo virus -
#     Multi-country - 2026", https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026
#     (retrieved 2026-11-03): 10 141/4 928, 10 193/4 960 and 10 274/4 992 in its
#     updates published 28, 29 and 30 October 2026 - exactly the CSV's 2026-10-26,
#     2026-10-27 and 2026-10-28 rows.
#
# Run with python3.13 (numpy only; no scipy).  Deterministic: rng seed 20261103.
# =====================================================================================

import csv
import datetime as dt
import json
import math
import os

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FORECAST_DATE = "2026-11-03"
CUTOFF = "2026-11-03 01:05 UTC"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
SPREAD_JSON = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")

NDRAW = 600_000
RNG = np.random.default_rng(20261103)


def hdr(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


# =====================================================================================
# 1.  ANCHOR AND REPORTED COUNTS - read and asserted off the in-repo series
# =====================================================================================
hdr("1.  Anchor and reported counts (data/processed/DRC_numerical_data_daily.csv)")

RAW = {}
with open(SERIES_CSV) as fh:
    for row in csv.DictReader(fh):
        RAW[row["date"]] = (row["national_cumulative_confirmed_cases"],
                            row["national_cumulative_confirmed_deaths"],
                            row["national_cumulative_recovered_cases"],
                            row["national_suspected_cases_in_isolation"])

# ---- raw cells asserted BEFORE any repair ----------------------------------------
assert RAW["2026-10-31"] == ("10467", "5103", "2824", "980"), RAW["2026-10-31"]
assert RAW["2026-10-30"] == ("10414", "", "2803", "1002"), RAW["2026-10-30"]
assert RAW["2026-10-29"] == ("10351", "5026", "2788", "1101"), RAW["2026-10-29"]
assert RAW["2026-10-24"] == ("9964", "4841", "2670", "1008"), RAW["2026-10-24"]   # prev anchor
assert RAW["2026-10-07"] == ("", "", "2292", "980")
assert RAW["2026-10-08"] == ("", "", "2320", "950")
assert RAW["2026-08-02"][1] == "1707"       # the 2 Aug deaths base used by rho
assert max(RAW) == "2026-10-31"

# anchor_date = latest date on/before the cutoff carrying EITHER cumulative
dates_with_either = sorted(d for d in RAW if RAW[d][0] or RAW[d][1])
ANCHOR_DATE = dates_with_either[-1]
assert ANCHOR_DATE == "2026-10-31"
# both cumulatives are present on the anchor date, so one anchor serves both metrics
ANCHOR_CASES = int(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = int(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (10467, 5103)

PREV_ANCHOR_DATE = "2026-10-24"
PREV_CASES, PREV_DEATHS = 9964, 4841

# ---- in-repo blank-cell repairs (all sourced to a named INSP sitrep) --------------
# 2026-10-07 : INSP sitrep n.146 -> 8 787 / 4 242      (quoted in spread_summary.json)
# 2026-10-08 : INSP sitrep n.147 -> 8 845 / 4 275
# 2026-10-30 : INSP sitrep n.169 gives 10 414 cases (present in the CSV) but a
#              cumulative death figure of 5 372 that INCORPORATES the 29 October Ituri
#              data-harmonisation (+314).  INSP's own next report (n.170, 31 Oct)
#              reverts to the unharmonised track (5 103 = 5 026 + 32 + 45), and the
#              provincial table at 31 Oct reconciles to 5 103 exactly.  The blank cell
#              is therefore repaired on the UNHARMONISED track, 5 026 + 32 = 5 058, and
#              the +314 is carried explicitly as the aggregation parameter g (sec. 4.5)
#              and the backfill credit r_g (sec. 7) - NOT folded into the series.
REPAIR = {"2026-10-07": (8787, 4242), "2026-10-08": (8845, 4275),
          "2026-10-30": (10414, 5058)}
SERIES = {}
for d, (c, dd, _, _) in RAW.items():
    if d in REPAIR:
        SERIES[d] = REPAIR[d]
    elif c and dd:
        SERIES[d] = (int(c), int(dd))
assert SERIES[ANCHOR_DATE] == (ANCHOR_CASES, ANCHOR_DEATHS)
assert SERIES["2026-10-30"] == (10414, 5058)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
PREV_CRUDE_CFR = PREV_DEATHS / PREV_CASES
UNRESOLVED = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)

print(f"  anchor_date              {ANCHOR_DATE}")
print(f"  cumulative confirmed     cases {ANCHOR_CASES}   deaths {ANCHOR_DEATHS}"
      f"   recovered {ANCHOR_RECOV}")
print(f"  crude confirmed CFR      {CRUDE_CFR:.5f}   (prev anchor {PREV_CRUDE_CFR:.5f})")
print(f"  no recorded outcome      {UNRESOLVED} of {ANCHOR_CASES}"
      f" ({UNRESOLVED/ANCHOR_CASES:.1%});  resolved-outcome CFR {RESOLVED_CFR:.4f}")

# ---- provincial reconciliation at the anchor (spread_summary.json) ---------------
PROV_CASES = {"Ituri": 7412, "Nord-Kivu": 2479, "Haut-Uele": 460, "Tshopo": 92,
              "Bas-Uele": 13, "Sud-Kivu": 3, "Sud-Ubangi": 2, "Nord-Ubangi": 6}
PROV_DEATHS = {"Ituri": 3483, "Nord-Kivu": 1382, "Haut-Uele": 204, "Tshopo": 27,
               "Bas-Uele": 4, "Sud-Kivu": 1, "Sud-Ubangi": 1, "Nord-Ubangi": 1}
assert sum(PROV_CASES.values()) == ANCHOR_CASES
assert sum(PROV_DEATHS.values()) == ANCHOR_DEATHS
print(f"  provincial totals reconcile EXACTLY to the national cumulatives at the anchor")

with open(SPREAD_JSON) as fh:
    SPREAD = json.load(fh)
_drc = [e for e in SPREAD if e.get("location") == "DRC"][0]["spread_description"]
for frag in ("10 467 confirmed cases and 5 103 confirmed deaths",
             "raising its cumulative death count from 3436 to 3750",
             "N°170 for the reporting day of 31 October 2026"):
    assert frag in _drc, frag
print("  INSP sitrep n.170 (31 Oct) quoted verbatim in spread_summary.json - asserted")


# =====================================================================================
# 2.  ANCHOR PERIOD 25 - 31 OCTOBER 2026  (sitreps n.164 - n.170)
# =====================================================================================
hdr("2.  Anchor period 25 - 31 October 2026 (7 days, sitreps n.164 - n.170)")

# per reporting day: new confirmed cases, community (post-mortem swab) deaths,
# intra-CTE deaths, samples analysed nationally.  All from spread_summary.json (DRC).
WIN = {  # day : (new cases, community deaths, CTE deaths, samples)
    "2026-10-25": (96, 40, 6, 479),
    "2026-10-26": (81, 28, 13, 383),
    "2026-10-27": (52, 20, 12, 474),
    "2026-10-28": (78, 18, 14, 488),
    "2026-10-29": (77, 20, 14, 430),
    "2026-10-30": (63, 23, 9, 439),
    "2026-10-31": (53, 26, 19, 421),
}
NDAYS = len(WIN)
W_CASES = sum(v[0] for v in WIN.values())
W_COMM = sum(v[1] for v in WIN.values())
W_CTE = sum(v[2] for v in WIN.values())
W_DEATHS = W_COMM + W_CTE
W_SAMPLES = sum(v[3] for v in WIN.values())
W_POS = 96 + 81 + 52 + 78 + 77 + 63 + 53          # 30 Oct: 14.4% of 439 = 63

CUM_DCASES = ANCHOR_CASES - PREV_CASES
CUM_DDEATHS = ANCHOR_DEATHS - PREV_DEATHS
# the itemised death flow reconciles EXACTLY to the cumulative movement
assert W_DEATHS == CUM_DDEATHS == 262, (W_DEATHS, CUM_DDEATHS)
# the case flow is 3 short: Nord-Ubangi's cumulative rose 3 -> 6 on 28 October with no
# new case in the 24-hour columns and no date given (Yakoma health zone appearing for
# the first time).  That is a retrospective CASE backfill item.
NORD_UBANGI_BACKFILL_CASES = CUM_DCASES - W_CASES
assert NORD_UBANGI_BACKFILL_CASES == 3, NORD_UBANGI_BACKFILL_CASES

INC_CFR = CUM_DDEATHS / CUM_DCASES
COMM_SHARE_FLOW = W_COMM / W_DEATHS
PM_ONLY_SHARE = W_COMM / CUM_DCASES
POSITIVITY = W_POS / W_SAMPLES

print(f"  new confirmed cases   {W_CASES} itemised + {NORD_UBANGI_BACKFILL_CASES}"
      f" Nord-Ubangi retrospective = {CUM_DCASES} ({CUM_DCASES/NDAYS:.2f}/day;"
      f" prev 68.67/day)")
print(f"  confirmed deaths      {W_DEATHS} = {W_COMM} community + {W_CTE} intra-CTE"
      f"  ({W_DEATHS/NDAYS:.2f}/day; prev 39.83/day)")
print(f"  intra-CTE deaths/day  {W_CTE/NDAYS:.2f}   (prev 16.00/day)")
print(f"  community deaths/day  {W_COMM/NDAYS:.2f}   (prev 24.00/day)")
print(f"  incremental CFR       {INC_CFR:.4f}   (prev period 0.5801)")
print(f"  community share of the period's confirmed deaths {COMM_SHARE_FLOW:.4f}"
      f"   (prev 0.6000)")
print(f"  post-mortem-only share of new confirmations      {PM_ONLY_SHARE:.4f}"
      f"   (prev 0.3495)")
print(f"  samples/day {W_SAMPLES/NDAYS:.1f} (prev 510.5)   positivity"
      f" {POSITIVITY:.4f} (prev 0.1378)  -> BOTH legs unfavourable")

# provincial death increments over the window -> death weights used throughout sec. 4
PROV_PREV_DEATHS = {"Ituri": 3355, "Nord-Kivu": 1262, "Haut-Uele": 190, "Tshopo": 27}
DW = {k: PROV_DEATHS[k] - PROV_PREV_DEATHS[k] for k in PROV_PREV_DEATHS}
assert DW == {"Ituri": 128, "Nord-Kivu": 120, "Haut-Uele": 14, "Tshopo": 0}
assert sum(DW.values()) == CUM_DDEATHS
DW_FRAC = {k: v / CUM_DDEATHS for k, v in DW.items()}
print("  provincial death weights: " +
      ", ".join(f"{k} {v:.4f}" for k, v in DW_FRAC.items()))

# the harmonisation of 29 October (Ituri), carried by INSP n.169 and Africa CDC n.159
HARM_FROM, HARM_TO = 3436, 3750
HARM_ADD = HARM_TO - HARM_FROM
assert HARM_ADD == 314
HARM_GAP_RATE = HARM_ADD / HARM_TO            # share of Ituri deaths absent nationally
W_ITURI_DEATHS = PROV_DEATHS["Ituri"] / ANCHOR_DEATHS
print(f"  29 Oct Ituri data-harmonisation: {HARM_FROM} -> {HARM_TO} cumulative deaths"
      f" (+{HARM_ADD}; {HARM_GAP_RATE:.5f} of the harmonised total),"
      f" 97% of Ituri's health zones")
print(f"  Ituri share of national confirmed deaths at the anchor {W_ITURI_DEATHS:.5f}")


# =====================================================================================
# 3.  DELAY-ADJUSTED OBSERVED CFR  (Nishiura 2009 denominator correction)
# =====================================================================================
hdr("3.  Delay-adjusted observed CFR")


def daily_incidence(series, anchor):
    d0 = dt.date.fromisoformat(min(series))
    d1 = dt.date.fromisoformat(anchor)
    days = [d0 + dt.timedelta(days=i) for i in range((d1 - d0).days + 1)]
    cum = [float(series[d.isoformat()][0]) if d.isoformat() in series else float("nan")
           for d in days]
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
print(f"  {len(MISSING_ROWS)} absent reporting days, cumulative interpolated:"
      f" {MISSING_ROWS}")
assert ANCHOR_DATE not in MISSING_ROWS and not any(m >= "2026-10-25" for m in MISSING_ROWS)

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
    return 1.0 - math.exp(-x + shape * math.log(x) - math.lgamma(shape)) * h


def cfr_adjusted(w0, mean_delay, sd_delay):
    """CFR_adj(T) = D(T) / sum_i c_i F(T - t_i); F = mass w0 at 0 + (1-w0) Gamma."""
    shape = (mean_delay / sd_delay) ** 2
    scale = sd_delay ** 2 / mean_delay
    T = len(DAYS) - 1
    denom = sum(c * (w0 + (1.0 - w0) * gamma_cdf(T - i, shape, scale))
                for i, c in enumerate(INC))
    return ANCHOR_DEATHS / denom, denom


MEAN_DELAY, SD_DELAY = 6.0, 4.0


# =====================================================================================
# 4.  DEATH ASCERTAINMENT, BOTTOM-UP  ->  q_gap
# =====================================================================================
hdr("4.  Death ascertainment (bottom-up)")

# -------------------------------------------------------------------------------
# 4.1  RHO - non-CTE ("community") share of REPORTED confirmed deaths.
#      Fixed, documented three-way blend, unchanged in form since the 2026-09-29 run.
# -------------------------------------------------------------------------------
POOLED_PREV_NUM, POOLED_PREV_DEN = 1890, 2939          # itemised days 3 Aug - 24 Oct
POOLED_NUM = POOLED_PREV_NUM + W_COMM
POOLED_DEN = POOLED_PREV_DEN + W_DEATHS
POOLED_SHARE = POOLED_NUM / POOLED_DEN
WHO_AUG2 = 0.554                 # WHO cumulative share at 2026-08-02 (context_summary)
D_AUG2 = int(RAW["2026-08-02"][1])
WHO_WEEK = 150 / 224             # WHO week 28 Sep - 4 Oct, now THREE vintages stale
CUM_CONSISTENT = (WHO_AUG2 * D_AUG2 + POOLED_SHARE * (ANCHOR_DEATHS - D_AUG2)) / ANCHOR_DEATHS

RHO_W = (0.65, 0.22, 0.13)       # cumulative-consistent / current flow / WHO week
RHO = RHO_W[0] * CUM_CONSISTENT + RHO_W[1] * COMM_SHARE_FLOW + RHO_W[2] * WHO_WEEK
RHO_SD = 0.058                   # widened from 0.055: the flow moved 6.8 points and
                                 # the WHO term cannot be refreshed at all
print(f"  pooled itemised 3 Aug - 31 Oct   {POOLED_NUM}/{POOLED_DEN} ="
      f" {POOLED_SHARE:.5f}   (prev 1890/2939 = 0.64308)")
print(f"  cumulative-consistent            {CUM_CONSISTENT:.5f}")
print(f"  current flow 25-31 Oct           {COMM_SHARE_FLOW:.5f}")
print(f"  WHO week 28 Sep-4 Oct (stale x3) {WHO_WEEK:.5f}")
print(f"  rho = .65*{CUM_CONSISTENT:.5f} + .22*{COMM_SHARE_FLOW:.5f} + .13*{WHO_WEEK:.5f}"
      f" = {RHO:.5f}   (prev run 0.617)")

# -------------------------------------------------------------------------------
# 4.2  a - capture probability of a death INSIDE a CTE (unchanged across all runs)
# -------------------------------------------------------------------------------
A_MEAN, A_Q05, A_Q95 = 0.970, 0.920, 0.997

# -------------------------------------------------------------------------------
# 4.3  s - capture probability of a death in the NON-CTE stream
#      (alert raised -> burial team reaches the body -> post-mortem swab -> tested)
#
#      2x2 measurement design, both axes documented:
#        denominator axis  A = alerts exactly as published (prior runs' convention)
#                          B = alerts net of the carry-over the sitreps NAME as
#                              already counted the previous day (Ituri "including 23 /
#                              12 / 10 postponed"; Nord-Kivu 28 Oct "71 alerts (36
#                              postponed from the previous day)").  Carried-over bodies
#                              enter the denominator twice but the numerator once, so A
#                              is biased down and B up.
#        weighting axis    death-weighted (prior runs' convention) and alert-weighted.
#                          Death-weighting is ENDOGENOUS: a province that swabs nothing
#                          reports no confirmed deaths and so receives zero weight -
#                          exactly what Tshopo (0 deaths, 37 burial alerts, 4 swabs) and
#                          Bas-Uele (0 deaths, burials stopped by a providers' strike)
#                          did this window.  Alert-weighting keeps them in.
# -------------------------------------------------------------------------------
SWAB = {"Ituri": [40, 58, 58, 40, 56, 59],          # 26-31 Oct (25 Oct: Ituri silent)
        "Nord-Kivu": [55, 57, 67, 47, 51, 59],      # 26-31 Oct
        "Haut-Uele": [3, 3, 6, 7, 4, 3],            # 25,27,28,29,30,31 Oct
        "Tshopo": [2, 1, 0, 0]}                     # 26,27,28,29 Oct (31 Oct: 1 swab
#                                                     but no alert denominator, excluded)
ALERT = {"Ituri": [84, 72, 93, 68, 83, 91],
         "Nord-Kivu": [108, 89, 71, 47, 51, 79],
         "Haut-Uele": [3, 3, 7, 7, 5, 4],
         "Tshopo": [10, 10, 6, 11]}
# carry-over explicitly NAMED as already counted on a previous day
CARRY = {"Ituri": 23 + 12 + 10, "Nord-Kivu": 36, "Haut-Uele": 0, "Tshopo": 0}
BURIALS = {"Ituri": [46, 44, 66, 47, 60, 66], "Nord-Kivu": [59, 52, 66, 47, 46, 58]}

SW = {k: sum(v) for k, v in SWAB.items()}
AL_A = {k: sum(v) for k, v in ALERT.items()}
AL_B = {k: AL_A[k] - CARRY[k] for k in AL_A}
RATIO_A = {k: SW[k] / AL_A[k] for k in SW}
RATIO_B = {k: SW[k] / AL_B[k] for k in SW}
assert SW == {"Ituri": 311, "Nord-Kivu": 336, "Haut-Uele": 26, "Tshopo": 3}
assert AL_A == {"Ituri": 491, "Nord-Kivu": 445, "Haut-Uele": 29, "Tshopo": 37}

print("\n  swab/alert by province (window):")
for k in ("Ituri", "Nord-Kivu", "Haut-Uele", "Tshopo"):
    print(f"    {k:<10s} A {SW[k]:>4d}/{AL_A[k]:<4d} = {RATIO_A[k]:.5f}"
          f"    B {SW[k]:>4d}/{AL_B[k]:<4d} = {RATIO_B[k]:.5f}")
print(f"    Ituri burial completion {sum(BURIALS['Ituri'])}/{AL_A['Ituri']} ="
      f" {sum(BURIALS['Ituri'])/AL_A['Ituri']:.4f} (prev 0.6628);"
      f"  Nord-Kivu {sum(BURIALS['Nord-Kivu'])}/{AL_A['Nord-Kivu']} ="
      f" {sum(BURIALS['Nord-Kivu'])/AL_A['Nord-Kivu']:.4f}")

S_DEATHW_A = sum(DW_FRAC[k] * RATIO_A[k] for k in RATIO_A)
S_DEATHW_B = sum(DW_FRAC[k] * RATIO_B[k] for k in RATIO_B)
S_ALERTW_A = sum(SW.values()) / sum(AL_A.values())
S_ALERTW_B = sum(SW.values()) / sum(AL_B.values())
S_RAW = (S_DEATHW_A + S_DEATHW_B + S_ALERTW_A + S_ALERTW_B) / 4.0
print(f"\n    death-weighted  A {S_DEATHW_A:.5f}   B {S_DEATHW_B:.5f}")
print(f"    alert-weighted  A {S_ALERTW_A:.5f}   B {S_ALERTW_B:.5f}")
print(f"    s_raw = mean of the four = {S_RAW:.5f}   (prev run's conservative 0.7704)")

# -------------------------------------------------------------------------------
# 4.4  Capture-recapture BOUND on Ituri, capped by a demographic plausibility ceiling,
#      and the responsive margin (phi calibrated in the 2026-10-20 run, held fixed).
# -------------------------------------------------------------------------------
# the four window days on which BOTH Ituri streams publish death alerts: 27,28,30,31 Oct
CR_DAYS = ["2026-10-27", "2026-10-28", "2026-10-30", "2026-10-31"]
STREAM_A = [72, 93, 83, 91]       # safe-burial-pillar death alerts
STREAM_B = [73, 152, 155, 118]    # community-engagement-pillar death alerts
CR_SWAB = [58, 58, 56, 59]
A_TOT, B_TOT, SW_TOT = sum(STREAM_A), sum(STREAM_B), sum(CR_SWAB)

ITURI_POP_2020, ITURI_GROWTH = 4_392_200, 0.022
ITURI_POP = ITURI_POP_2020 * (1 + ITURI_GROWTH) ** 6
DRC_CDR = 8.5 / 1000.0
ALLCAUSE_PER_DAY = ITURI_POP * DRC_CDR / 365.0
CEILING = ALLCAUSE_PER_DAY * len(CR_DAYS)
N_HAT_RAW = B_TOT                 # Chapman with maximal nesting m = A  ->  N_hat = B
N_HAT = min(N_HAT_RAW, CEILING)
BOUND_COV = SW_TOT / N_HAT
OBS_COV = SW_TOT / A_TOT
COND_GAP = OBS_COV - BOUND_COV
PHI = 0.3419                      # calibrated once in the 2026-10-13/20 runs; unchanged
MARGIN = PHI * COND_GAP * DW_FRAC["Ituri"]
S_MEAN = S_RAW - MARGIN
S_Q05, S_Q95 = 0.490, 0.845
print(f"\n    stream A {A_TOT}  stream B {B_TOT}  B/A {B_TOT/A_TOT:.3f} (prev 1.83)")
print(f"    Ituri population {ITURI_POP:,.0f}; all-cause ceiling over"
      f" {len(CR_DAYS)} days {CEILING:.1f}")
print(f"    N_hat = min({N_HAT_RAW}, {CEILING:.1f}) = {N_HAT:.1f}")
print(f"    bound coverage {SW_TOT}/{N_HAT:.1f} = {BOUND_COV:.5f};"
      f"  observed {SW_TOT}/{A_TOT} = {OBS_COV:.5f};  gap {COND_GAP:.5f}")
print(f"    margin = {PHI} x {COND_GAP:.5f} x {DW_FRAC['Ituri']:.5f} = {MARGIN:.5f}")
print(f"    s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev run 0.737)")

# -------------------------------------------------------------------------------
# 4.5  g - NATIONAL AGGREGATION COMPLETENESS (new this run)
#      Share of the confirmed deaths already known at provincial/health-zone level that
#      appear in the PUBLISHED national cumulative.  Measured for the first time by the
#      29 October Ituri data-harmonisation (+314 deaths over 97% of the province's
#      health zones), which changed NO case count, so it is a deaths-only channel and
#      is distinct from kappa (never-lab-confirmed deaths) and from s (field capture).
#      Two named judgements:
#        P_HARM_REAL     - the +314 reflects genuinely missing deaths rather than a
#                          counting error.  For: Africa CDC carried it into its
#                          continental brief of 1 Nov 2026.  Against: INSP n.170
#                          reverted to the unharmonised track the next day and ECDC's
#                          30 Oct vintage does not carry it.
#        HARM_EXT (e)    - how much of Ituri's gap rate applies to the 31.7% of national
#                          deaths outside Ituri, which no harmonisation has reviewed.
# -------------------------------------------------------------------------------
P_HARM_REAL = 0.80
HARM_EXT_A, HARM_EXT_B = 2.0, 2.0          # Beta(2,2): mean 0.5, full support [0,1]
print(f"\n    Ituri gap rate {HARM_ADD}/{HARM_TO} = {HARM_GAP_RATE:.5f};"
      f"  P(real) = {P_HARM_REAL};  extension ~ Beta({HARM_EXT_A},{HARM_EXT_B})")
G_POINT = 1.0 - HARM_GAP_RATE * (W_ITURI_DEATHS + 0.5 * (1 - W_ITURI_DEATHS))
print(f"    g at the median draw (real, e = 0.5) = {G_POINT:.5f}")

# -------------------------------------------------------------------------------
# 4.6  kappa - residual permanent loss (pre-detection + epi-linked, never confirmed).
#      A FIXED deficit, computed not set, so it dilutes as the cumulative grows.
# -------------------------------------------------------------------------------
KAPPA_DEFICIT = (1 - 0.967) * 4080          # 134.64 deaths, calibrated in earlier runs
KAPPA = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD = 0.028
print(f"\n    kappa = 1 - {KAPPA_DEFICIT:.2f}/{ANCHOR_DEATHS} = {KAPPA:.5f}"
      f"   (prev 0.972)")


# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 - CFR DECONVOLUTION
# =====================================================================================
hdr("5.  Case ascertainment, strand 1 (CFR deconvolution)")

CFR_BENCH, CFR_BENCH_SD = 0.328, 0.0367       # Izudi & Bajunirwe 2024, BDBV pooled
LAMBDA, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60
CFR_TRUE_POINT = CFR_BENCH * LAMBDA
CFR_ADJ, DENOM = cfr_adjusted(RHO, MEAN_DELAY, SD_DELAY)
CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI = 0.025, 0.42, 0.62
print(f"  crude CFR {CRUDE_CFR:.5f}  ->  delay-adjusted {CFR_ADJ:.5f}"
      f"  (w0 = rho = {RHO:.3f}, Gamma mean {MEAN_DELAY} sd {SD_DELAY})")
print(f"  effective denominator {DENOM:.0f} of {ANCHOR_CASES}"
      f" ({DENOM/ANCHOR_CASES:.2%})   (prev run 0.4943)")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"    sensitivity w0={w0}, mu={mu}:  CFR_adj = {cfr_adjusted(w0, mu, 4.0)[0]:.5f}")
print(f"  lambda {LAMBDA} (prev 1.12)  ->  CFR_true = {CFR_TRUE_POINT:.5f}")
print(f"  p/q = min(CFR_true/CFR_adj, 1) = {min(CFR_TRUE_POINT/CFR_ADJ,1.0):.5f}")


# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 - SURVEILLANCE FUNNEL + EXTERNAL ANCHORS
# =====================================================================================
hdr("6.  Case ascertainment, strand 2 (funnel + external anchors)")

# ---- the funnel measurements this window, all from npi_summary.json --------------
FOLLOWUP_SEEN = [16205, 29528, 32930, 31489, 31573, 32306, 31621]
FOLLOWUP_BASE = [19853, 34935, 38538, 36095, 37367, 37674, 36517]
ALERTS_DAY = [1839, 4203, 3990, 3743, 2790, 3802, 3246]
VERIFIED = [4203, 3724, 3743, 2773, 3802, 3209]            # 6 days publishing it
VERIF_BASE = [4203, 3990, 3743, 2790, 3802, 3246]
VALIDATED = [249, 581, 632, 611, 413, 465, 506]
INVESTIGATED = [142, 557, 614, 601, 409, 366, 494]
TRANSFERRED = [111, 293, 320, 285, 266, 212, 220]
FU = sum(FOLLOWUP_SEEN) / sum(FOLLOWUP_BASE)
VR = sum(VERIFIED) / sum(VERIF_BASE)
IV = sum(INVESTIGATED) / sum(VALIDATED)
TR = sum(TRANSFERRED) / sum(VALIDATED)
print(f"  contact follow-up      {sum(FOLLOWUP_SEEN)}/{sum(FOLLOWUP_BASE)} = {FU:.4f}"
      f"   (prev 0.8461; threshold 0.95)")
print(f"  alert verification     {sum(VERIFIED)}/{sum(VERIF_BASE)} = {VR:.4f}"
      f"   (prev 0.9231)")
print(f"  investigation of validated suspects {sum(INVESTIGATED)}/{sum(VALIDATED)}"
      f" = {IV:.4f}   (prev 0.9257)")
print(f"  transfer of validated suspects      {sum(TRANSFERRED)}/{sum(VALIDATED)}"
      f" = {TR:.4f}   (prev 0.4974)")
print(f"  alert volume {sum(ALERTS_DAY)/NDAYS:.1f}/day   (prev 3407.5/day)")

STRAND2_PREV = 0.550
MOVES = {"testing  (throughput -12.9% AND positivity 0.1378->0.1606, both legs bad)": -0.015,
         "cascade  (verification 0.923->0.985; follow-up 0.846->0.853; transfers flat)": +0.010,
         "community(community share of deaths 0.600->0.668; NK alert notification"
         " 0.615->0.660; post-mortem-only share flat)": -0.005,
         "periphery(health-worker/provider STRIKES in Tshopo, Bas-Uele and Pawa;"
         " Bolebole refuses control points; Maboya post burned; 2 absconded cases"
         " at large all week; Tshopo ETC building burned)": -0.015}
STRAND2_MEAN = STRAND2_PREV + sum(MOVES.values())
STRAND2_Q05, STRAND2_Q95 = 0.240, 0.770
print(f"\n  strand 2 = {STRAND2_PREV}" +
      "".join(f"\n             {v:+.3f}  {k}" for k, v in MOVES.items()) +
      f"\n           = {STRAND2_MEAN:.3f}")

W_STRAND1, W_STRAND2 = 0.65, 0.35


# =====================================================================================
# 7.  BACKFILL CREDIT - from the CURRENT gap to the PERMANENT undercount
# =====================================================================================
hdr("7.  Backfill credit (boundary with the late-reporting task)")

# Cases: the reconciliation channel produced 3 retrospective Nord-Ubangi cases on
# 28 October, and last window's 10 unreconciled Nord-Kivu cases of 21 October are still
# absent - ~13 cases against a missing stock of ~9 800, i.e. a mechanical beta ~0.001.
# Held far above mechanical for demonstrated lumpiness (22 July database integration:
# cases 2 536 -> 2 905, deaths 1 033 -> 1 269 in one day) and for end-of-outbreak
# retrospective review (45 previously unnotified community deaths at Mongbwalu).
BETA_CASES_MEAN, BETA_CASES_Q05, BETA_CASES_Q95 = 0.055, 0.004, 0.150

# Deaths: structured, because the window produced a LARGE, QUANTIFIED, ALREADY-PUBLISHED
# pending item.  The (1-g) bucket is deaths known locally but absent from the published
# national cumulative; it was published once (INSP n.169) and carried by Africa CDC, so
# it is recovered with high probability r_g.  The rest of the death gap (field capture
# and kappa) is recovered only at the ordinary low rate r_other = beta_cases.
R_G_MEAN, R_G_Q05, R_G_Q95 = 0.80, 0.52, 0.97
print(f"  beta_cases  mean {BETA_CASES_MEAN}  (prev run 0.050, both metrics)")
print(f"  r_g (recovery of the aggregation bucket) mean {R_G_MEAN}")
print(f"  r_other     = beta_cases")


# =====================================================================================
# 8.  MONTE CARLO
# =====================================================================================
hdr("8.  Monte Carlo")


def trunc_normal(mean, sd, lo, hi, n):
    out = RNG.normal(mean, sd, n)
    bad = (out < lo) | (out > hi)
    while bad.any():
        out[bad] = RNG.normal(mean, sd, int(bad.sum()))
        bad = (out < lo) | (out > hi)
    return out


def fit_beta(mean, q05, q95, name):
    """Beta with the given MEAN; concentration fitted by bisection on the 5th pct."""
    def q05_at(nu):
        s = np.random.default_rng(11).beta(mean * nu, (1 - mean) * nu, 200_000)
        return float(np.quantile(s, 0.05))
    lo, hi = 1.2, 6000.0
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if q05_at(mid) < q05:
            lo = mid
        else:
            hi = mid
    nu = math.sqrt(lo * hi)
    a, b = mean * nu, (1 - mean) * nu
    s = np.random.default_rng(11).beta(a, b, 200_000)
    print(f"    {name:<12s} Beta(a={a:.3f}, b={b:.3f})  mean {mean:.3f}"
          f"  5th {np.quantile(s,0.05):.3f} (target {q05})"
          f"  95th {np.quantile(s,0.95):.3f} (target {q95})")
    return a, b


print("  fitted priors:")
A_a, A_b = fit_beta(A_MEAN, A_Q05, A_Q95, "a (CTE)")
S_a, S_b = fit_beta(S_MEAN, S_Q05, S_Q95, "s (non-CTE)")
T2_a, T2_b = fit_beta(STRAND2_MEAN, STRAND2_Q05, STRAND2_Q95, "strand2")
BC_a, BC_b = fit_beta(BETA_CASES_MEAN, BETA_CASES_Q05, BETA_CASES_Q95, "beta_cases")
RG_a, RG_b = fit_beta(R_G_MEAN, R_G_Q05, R_G_Q95, "r_g")

rho = trunc_normal(RHO, RHO_SD, 0.46, 0.82, NDRAW)
a = RNG.beta(A_a, A_b, NDRAW)
s = RNG.beta(S_a, S_b, NDRAW)
kappa = trunc_normal(KAPPA, KAPPA_SD, 0.86, 1.0, NDRAW)
cfr_adj = trunc_normal(CFR_ADJ, CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI, NDRAW)
lam = trunc_normal(LAMBDA, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI, NDRAW)
cfr_true = np.clip(RNG.normal(CFR_BENCH, CFR_BENCH_SD, NDRAW) * lam, 0.10, 0.95)
strand2 = RNG.beta(T2_a, T2_b, NDRAW)
beta_c = RNG.beta(BC_a, BC_b, NDRAW)
r_g = RNG.beta(RG_a, RG_b, NDRAW)

harm_real = (RNG.random(NDRAW) < P_HARM_REAL).astype(float)
harm_ext = RNG.beta(HARM_EXT_A, HARM_EXT_B, NDRAW)
g = 1.0 - harm_real * HARM_GAP_RATE * (W_ITURI_DEATHS + harm_ext * (1 - W_ITURI_DEATHS))

# ---- current gaps ---------------------------------------------------------------
R = rho * a / ((1.0 - rho) * s)
q_field = kappa * (a + s * R) / (1.0 + R)        # capture before national aggregation
q_gap = np.clip(g * q_field, 1e-4, 1.0)          # vs the PUBLISHED cumulative
pq = np.minimum(cfr_true / cfr_adj, 1.0)
p_cfr = np.clip(q_gap * pq, 1e-4, 1.0)
p_gap = np.minimum(np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2)), q_gap)

# ---- credit back the recoverable share  ->  PERMANENT reporting rates ------------
p = np.clip(p_gap + beta_c * (1.0 - p_gap), 1e-4, 1.0)

D_true = ANCHOR_DEATHS / q_gap
agg_missing = ANCHOR_DEATHS * (1.0 / g - 1.0)     # locally known, nationally absent
other_missing = np.maximum(D_true - ANCHOR_DEATHS - agg_missing, 0.0)
recovered = r_g * agg_missing + beta_c * other_missing
q = np.clip((ANCHOR_DEATHS + recovered) / D_true, 1e-4, 1.0)
q = np.maximum(q, q_gap)
p = np.minimum(p, q)

beta_deaths_eff = (q - q_gap) / np.maximum(1.0 - q_gap, 1e-9)

for nm, v in (("g", g), ("q_field", q_field), ("q_gap", q_gap), ("p/q", pq),
              ("p_cfr", p_cfr), ("p_gap", p_gap), ("beta_d_eff", beta_deaths_eff),
              ("p", p), ("q", q)):
    print(f"  {nm:<11s} median {np.median(v):.4f}   90% [{np.quantile(v,0.05):.4f},"
          f" {np.quantile(v,0.95):.4f}]")

Q_GAP_POINT = float(np.median(q_gap))


# =====================================================================================
# 9.  SENSITIVITIES
# =====================================================================================
hdr("9.  Sensitivities (point values, medians of the other inputs)")


def point_pq(lmbda):
    return min(CFR_BENCH * lmbda / CFR_ADJ, 1.0)


def point_q_gap(s_val, g_val, rho_val=RHO, kap=KAPPA):
    Rp = rho_val * A_MEAN / ((1 - rho_val) * s_val)
    return g_val * kap * (A_MEAN + s_val * Rp) / (1 + Rp)


def point_p(s_val, g_val, lmbda=LAMBDA, st2=STRAND2_MEAN):
    qg = point_q_gap(s_val, g_val)
    pc = qg * point_pq(lmbda)
    return min(math.exp(W_STRAND1 * math.log(pc) + W_STRAND2 * math.log(st2)), qg)


BETA_C_MED = float(np.median(beta_c))
R_G_MED = float(np.median(r_g))


def perm_q(qg, rg=R_G_MED, g_val=G_POINT, bc=BETA_C_MED):
    dt_ = ANCHOR_DEATHS / qg
    agg = ANCHOR_DEATHS * (1 / g_val - 1)
    oth = max(dt_ - ANCHOR_DEATHS - agg, 0.0)
    return (ANCHOR_DEATHS + rg * agg + bc * oth) / dt_


for lm in (1.00, 1.11, 1.25):
    pp = point_p(S_MEAN, G_POINT, lm)
    pp = pp + BETA_C_MED * (1 - pp)
    print(f"    lambda {lm:.2f}  ->  p {pp:.4f}  case factor {1/pp:.2f}")
for sv, tag in ((S_RAW, "no margin"), (S_MEAN, "published"),
                (S_RAW - PHI * (OBS_COV - SW_TOT / N_HAT_RAW) * DW_FRAC["Ituri"],
                 "uncapped Chapman bound"),
                (S_DEATHW_A, "branch A only (published alerts, death-weighted)"),
                (S_DEATHW_B, "branch B only (carry-over removed, death-weighted)")):
    qg = point_q_gap(sv, G_POINT)
    qq = perm_q(qg)
    pp = point_p(sv, G_POINT)
    pp = pp + BETA_C_MED * (1 - pp)
    print(f"    s {sv:.4f} ({tag:<44s}) -> q {qq:.4f} factor {1/qq:.2f};"
          f"  p {pp:.4f} factor {1/pp:.2f}")
for gv, tag in ((1.0, "harmonisation spurious"), (G_POINT, "published"),
                (1 - HARM_GAP_RATE, "Ituri rate applied nationally")):
    qg = point_q_gap(S_MEAN, gv)
    qq = perm_q(qg, g_val=gv)
    pp = point_p(S_MEAN, gv)
    pp = pp + BETA_C_MED * (1 - pp)
    print(f"    g {gv:.4f} ({tag:<30s}) -> q {qq:.4f} factor {1/qq:.2f};"
          f"  p {pp:.4f} factor {1/pp:.2f}")
for rg, tag in ((0.0, "no credit for the harmonised deaths"), (R_G_MED, "published"),
                (1.0, "all harmonised deaths recovered")):
    qq = perm_q(point_q_gap(S_MEAN, G_POINT), rg=rg)
    print(f"    r_g {rg:.2f} ({tag:<36s}) -> q {qq:.4f} factor {1/qq:.2f}")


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
      f"   (prev run 1.37x)")


# =====================================================================================
# 11.  SELF-CHECK (re-read off the written CSV)
# =====================================================================================
hdr("11.  Self-check, re-read off the written CSV")

with open(OUT_CSV) as fh:
    lines = fh.read().strip().split("\n")
HDR_EXPECTED = ("forecast_date,anchor_date,country,metric,quantity,"
                "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
                "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
ok = True


def chk(cond, msg):
    global ok
    print(("    PASS  " if cond else "    FAIL  ") + msg)
    ok = ok and bool(cond)


chk(lines[0] == HDR_EXPECTED, "header matches exactly (24 columns, no horizon column)")
chk(len(lines) - 1 == 6, f"exactly 6 data rows (got {len(lines)-1})")

tab = {}
for ln in lines[1:]:
    f = ln.split(",")
    chk(f[0] == FORECAST_DATE and f[1] == ANCHOR_DATE and f[2] == "DRC",
        f"{f[3]}/{f[4]}: forecast_date, anchor_date {ANCHOR_DATE}, country DRC")
    vals = [float(x) for x in f[5:]]
    tab[(f[3], f[4])] = vals
    chk(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)),
        f"{f[3]}/{f[4]}: ordering lo90 <= ... <= median <= ... <= hi90")
    dec = 2 if f[4] == "underreporting_factor" else 3
    chk(all(len(x.split(".")[1]) == dec for x in f[5:]),
        f"{f[3]}/{f[4]}: every value printed to {dec} decimal places")

for m in ("cases", "deaths"):
    rr, ur, uf = tab[(m, "reporting_rate")], tab[(m, "underreporting_rate")], \
        tab[(m, "underreporting_factor")]
    chk(all(0.0 < v <= 1.0 for v in rr), f"{m}: reporting_rate in (0,1]")
    chk(all(0.0 <= v < 1.0 for v in ur), f"{m}: underreporting_rate in [0,1)")
    chk(all(v >= 1.0 for v in uf), f"{m}: underreporting_factor >= 1")
    e1 = max(abs(ur[i] - (1 - rr[len(rr) - 1 - i])) for i in range(len(rr)))
    e2 = max(abs(uf[i] - 1 / rr[len(rr) - 1 - i]) for i in range(len(rr)))
    chk(e1 < 1e-9, f"{m}: underreporting_rate[loX] = 1 - reporting_rate[hiX] at all 19"
                   f" levels (max err {e1:.1e})")
    chk(e2 < 6e-3, f"{m}: underreporting_factor[hiX] = 1/reporting_rate[loX] at all 19"
                   f" levels (max err {e2:.1e}, 2-dp rounding)")

chk(tab[("deaths", "reporting_rate")][9] > tab[("cases", "reporting_rate")][9],
    "deaths are better ascertained than cases (justified in the reasoning file)")
print(f"\n  OVERALL: {'PASS' if ok else 'FAIL'}")
assert ok
