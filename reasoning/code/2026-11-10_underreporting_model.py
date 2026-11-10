#!/usr/bin/env python3.13
# =====================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
# forecast_date 2026-11-10   |   information cutoff 2026-11-10 00:35 UTC
#
# Estimand: of all TRUE BDBV cases / deaths in DRC that occurred up to anchor_date
#           (by symptom onset for cases, by date of death for deaths), whether or not
#           they were ever tested, the fraction EVER reported as a confirmed case /
#           confirmed death - INCLUDING reports that arrive after the anchor.
#           Reports still pending are NOT underreporting here; they belong to the
#           separate late-reporting / nowcast-delay task, which another agent runs.
#           The two estimands are kept non-overlapping by construction: this script
#           estimates the share that is NEVER reported, and explicitly credits back
#           (section 7) the share of the currently-missing stock that retrospective
#           reconciliation will still recover.
#           This is a PRESENT-STATE nowcast keyed to anchor_date.  It is NOT a
#           four-week forecast of counts, regime or spillover; it has no +1..+4
#           horizons and no `horizon` / `days_from_anchor` column.
#
# Output written by this script:
#   forecasts/underreporting/2026-11-10_full.csv   (6 rows: 2 metrics x 3 quantities)
#
# Every CURRENT-OUTBREAK figure below traces to an in-repo file and is asserted
# against the national cumulative series before it is used:
#   data/processed/DRC_numerical_data_daily.csv            (INSP sitrep series)
#   data/processed/DRC_numerical_data_daily_metadata.json  (source-conflict log)
#   data/spread-summaries/spread_summary.json              (INSP / WHO AFRO / AfricaCDC)
#   data/context-summaries/context_summary.json                     "
#   data/npi-summaries/npi_summary.json                             "
#   data/pharma-summaries/pharma_summary.json  (read; nothing bearing on ascertainment)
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
#   WEB CHECK 2026-11-10: searches for a newer outbreak-specific ascertainment
#     estimate, serosurvey or capture-recapture completeness study for the 2026 BDBV
#     outbreak returned nothing published after the August 2026 Africa CDC/INRB/
#     Imperial statement.  The external anchor set is unchanged and one week older.
#
# Run with python3.13 (numpy only; no scipy).  Deterministic: rng seed 20261110.
# =====================================================================================

import csv
import datetime as dt
import json
import math
import os

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FORECAST_DATE = "2026-11-10"
CUTOFF = "2026-11-10 00:35 UTC"
COUNTRY = "DRC"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META_JSON = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

NDRAW = 600_000
RNG = np.random.default_rng(20261110)


def hdr(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


# =====================================================================================
# 1.  ANCHOR AND REPORTED COUNTS - read and asserted off the in-repo series
# =====================================================================================
hdr("1.  ANCHOR  (data/processed/DRC_numerical_data_daily.csv)")

RAW = {}
with open(SERIES_CSV) as fh:
    for r in csv.DictReader(fh):
        assert r["nom"] == "DRC"
        RAW[r["date"]] = (
            r["national_cumulative_confirmed_cases"],
            r["national_cumulative_confirmed_deaths"],
            r["national_cumulative_recovered_cases"],
            r["national_suspected_cases_in_isolation"],
        )

# ---- raw cells asserted BEFORE any repair -----------------------------------------
assert RAW["2026-11-07"] == ("10920", "5323", "2940", "1010"), RAW["2026-11-07"]
assert RAW["2026-11-06"] == ("10878", "5302", "2919", "1016"), RAW["2026-11-06"]
assert RAW["2026-11-01"] == ("10532", "5126", "2834", "961"), RAW["2026-11-01"]
assert RAW["2026-10-31"] == ("10467", "5103", "2824", "980"), RAW["2026-10-31"]
# 2026-10-30 deaths was BLANK at the previous run and is now filled, on the
# UNHARMONISED track (5 026 + 32 = 5 058), exactly as the previous run repaired it.
assert RAW["2026-10-30"] == ("10414", "5058", "2803", "1002"), RAW["2026-10-30"]
assert RAW["2026-10-06"] == ("8728", "4205", "2269", "1066")
assert RAW["2026-10-07"][0] == "" and RAW["2026-10-07"][1] == ""
assert RAW["2026-10-08"][0] == "" and RAW["2026-10-08"][1] == ""
assert RAW["2026-08-02"][1] == "1707"          # WHO cumulative community-share anchor
assert "2026-11-02" not in RAW                 # no sitrep n 172
assert max(RAW) == "2026-11-07"

dates_with_either = sorted(d for d in RAW if RAW[d][0] or RAW[d][1])
ANCHOR_DATE = dates_with_either[-1]
assert ANCHOR_DATE == "2026-11-07"
ANCHOR_CASES = int(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = int(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])

PREV_ANCHOR_DATE = "2026-10-31"                # previous run's anchor
PREV_CASES, PREV_DEATHS = 10467, 5103

# ---- in-repo blank-cell repairs ----------------------------------------------------
# 2026-10-07 : INSP sitrep n.146 itemises 59 new confirmations and 37 confirmed deaths
#              (26 community post-mortem + 11 intra-CTE), quoted in spread_summary.json
# 2026-10-08 : INSP sitrep n.147 itemises 58 new confirmations and 33 confirmed deaths
#              (14 community post-mortem + 19 intra-CTE)
# Both are carried forward from the 2026-10-06 cumulative (8 728 / 4 205) and land on
# 2026-10-09's published 8 914 / 4 315, which the script asserts below.
REPAIR = {"2026-10-07": (8728 + 59, 4205 + 37), "2026-10-08": (8728 + 59 + 58, 4205 + 37 + 33)}
assert REPAIR["2026-10-07"] == (8787, 4242) and REPAIR["2026-10-08"] == (8845, 4275)
assert REPAIR["2026-10-08"][0] + 69 == 8914 and REPAIR["2026-10-08"][1] + 40 == 4315

SERIES = {}
for d, (c, de, _r, _i) in RAW.items():
    if d in REPAIR:
        SERIES[d] = REPAIR[d]
    elif c and de:
        SERIES[d] = (int(c), int(de))
assert SERIES["2026-10-09"] == (8914, 4315)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
PREV_CRUDE_CFR = PREV_DEATHS / PREV_CASES
UNRESOLVED = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)

print(f"anchor_date            {ANCHOR_DATE}")
print(f"cumulative confirmed   cases {ANCHOR_CASES}   deaths {ANCHOR_DEATHS}   recovered {ANCHOR_RECOV}")
print(f"crude confirmed CFR    {CRUDE_CFR:.5f}   (previous anchor {PREV_CRUDE_CFR:.5f})")
print(f"no recorded outcome    {UNRESOLVED} of {ANCHOR_CASES} = {UNRESOLVED/ANCHOR_CASES:.4%}")
print(f"resolved-outcome CFR   {RESOLVED_CFR:.5f}")

# ---- documented source conflict at 2026-11-06 (metadata) ---------------------------
with open(META_JSON) as fh:
    META = json.load(fh)
_c1106 = [c for c in META["github_parser_conflicts"] if c["date"] == "2026-11-06"]
assert _c1106, "expected the 2026-11-06 source conflict in the metadata"
_diff = {d["column"]: (d["github_value"], d["parser_value"]) for d in _c1106[0]["differences"]}
assert _diff["national_cumulative_confirmed_cases"] == ("10878", "10879")
# INSP sitrep n 176's narrative gives 10 879; the series build retains the GitHub
# (INRB-UMIE) value 10 878.  Immaterial to every quantity below (it shifts one day's
# incident count by +-1); recorded, not reconciled away.
_c1030 = [c for c in META["github_parser_conflicts"] if c["date"] == "2026-10-30"]
assert _c1030 and {d["column"]: (d["github_value"], d["parser_value"])
                   for d in _c1030[0]["differences"]}["national_cumulative_confirmed_deaths"] \
    == ("5058", "5372")
print("metadata: 2026-10-30 deaths github 5058 vs parser 5372 -> github retained")
print("          (the series is on the UNHARMONISED track by construction)")
print("metadata: 2026-11-06 cases  github 10878 vs parser 10879 -> github retained")

# ---- provincial reconciliation at the anchor ---------------------------------------
# Ituri, Haut-Uele, Tshopo, Nord-Ubangi read directly from spread_summary.json;
# Bas-Uele / Sud-Kivu / Sud-Ubangi carried (no new case or death in the window);
# North Kivu taken as the national residual and VALIDATED against INSP n 177's
# published Nord-Kivu case fatality of 54.8%.
PROV_CASES = {"Ituri": 7614, "Haut-Uele": 486, "Tshopo": 94, "Bas-Uele": 13,
              "Sud-Kivu": 3, "Sud-Ubangi": 2, "Nord-Ubangi": 9}
PROV_DEATHS = {"Ituri": 3594, "Haut-Uele": 213, "Tshopo": 29, "Bas-Uele": 4,
               "Sud-Kivu": 1, "Sud-Ubangi": 1, "Nord-Ubangi": 1}
NK_CASES = ANCHOR_CASES - sum(PROV_CASES.values())
NK_DEATHS = ANCHOR_DEATHS - sum(PROV_DEATHS.values())
PROV_CASES["Nord-Kivu"], PROV_DEATHS["Nord-Kivu"] = NK_CASES, NK_DEATHS
assert (NK_CASES, NK_DEATHS) == (2699, 1480), (NK_CASES, NK_DEATHS)
assert abs(NK_DEATHS / NK_CASES - 0.548) < 0.0005          # INSP n 177 "54.8%"
assert abs(PROV_DEATHS["Ituri"] / PROV_CASES["Ituri"] - 0.472) < 0.0005   # "47.2%"
assert abs(PROV_CASES["Ituri"] / ANCHOR_CASES - 0.697) < 0.0005           # "69.7%"
print(f"provincial check: Nord-Kivu {NK_CASES}/{NK_DEATHS} (CFR {NK_DEATHS/NK_CASES:.4f}), "
      f"Ituri {PROV_CASES['Ituri']}/{PROV_DEATHS['Ituri']} (CFR "
      f"{PROV_DEATHS['Ituri']/PROV_CASES['Ituri']:.4f})")

# =====================================================================================
# 2.  ANCHOR PERIOD 2026-11-01 .. 2026-11-07  (sitreps n 171, [172 absent], 173-177)
# =====================================================================================
hdr("2.  ANCHOR PERIOD 1-7 NOVEMBER 2026")

# itemised days (2 November carries no sitrep and no CSV row)
ITEM_DAYS = ["2026-11-01", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-07"]
NEW_CASES_ITEM = [65, 62, 73, 62, 76, 41]
COMM_DEATHS_ITEM = [20, 18, 23, 22, 22, 12]
CTE_DEATHS_ITEM = [3, 16, 9, 15, 13, 9]
SAMPLES_ITEM = [464, 441, 526, 454, 456, 423]
DEATHS_ITEM = [c + t for c, t in zip(COMM_DEATHS_ITEM, CTE_DEATHS_ITEM)]
assert DEATHS_ITEM == [23, 34, 32, 37, 35, 21]

WIN_CASES = ANCHOR_CASES - PREV_CASES           # 453
WIN_DEATHS = ANCHOR_DEATHS - PREV_DEATHS        # 220
# the unreported 2 November day is the exact residual of the cumulative
GAP_CASES = WIN_CASES - sum(NEW_CASES_ITEM)
GAP_DEATHS = WIN_DEATHS - sum(DEATHS_ITEM)
assert (WIN_CASES, WIN_DEATHS) == (453, 220)
assert (GAP_CASES, GAP_DEATHS) == (74, 38), (GAP_CASES, GAP_DEATHS)
# => the itemised flow reconciles EXACTLY once the single missing reporting day is
#    assigned its residual; there is no unexplained case or death this window.

POOLED_COMM = sum(COMM_DEATHS_ITEM)             # 117
POOLED_DEATH_ITEM = sum(DEATHS_ITEM)            # 182
RHO_FLOW = POOLED_COMM / POOLED_DEATH_ITEM
PM_ONLY_SHARE = POOLED_COMM / sum(NEW_CASES_ITEM)
SAMPLES_PER_DAY = sum(SAMPLES_ITEM) / len(SAMPLES_ITEM)
POSITIVITY = sum(NEW_CASES_ITEM) / sum(SAMPLES_ITEM)

print(f"window cases   +{WIN_CASES} over 7 d = {WIN_CASES/7:.2f}/day   (prev 503/7 = 71.86)")
print(f"window deaths  +{WIN_DEATHS} over 7 d = {WIN_DEATHS/7:.2f}/day  (prev 262/7 = 37.43)")
print(f"incremental CFR {WIN_DEATHS/WIN_CASES:.4f}  (prev 262/503 = 0.5209)")
print(f"community share of itemised deaths {POOLED_COMM}/{POOLED_DEATH_ITEM} = {RHO_FLOW:.5f}"
      f"   (prev 175/262 = 0.66794)")
print(f"post-mortem-only share of confirmations {POOLED_COMM}/{sum(NEW_CASES_ITEM)} = "
      f"{PM_ONLY_SHARE:.5f}   (prev 175/503 = 0.34791)")
print(f"samples/day {SAMPLES_PER_DAY:.1f} (prev 444.9)   positivity {POSITIVITY:.5f} (prev 0.16060)")

# provincial death increments over the six itemised days
PROV_DEATH_INC = {"Ituri": 9 + 16 + 9 + 24 + 19 + 10,
                  "Nord-Kivu": 13 + 14 + 19 + 13 + 15 + 9,
                  "Haut-Uele": 1 + 3 + 3 + 0 + 0 + 2,
                  "Tshopo": 0 + 1 + 1 + 0 + 0 + 0}
assert PROV_DEATH_INC == {"Ituri": 87, "Nord-Kivu": 83, "Haut-Uele": 9, "Tshopo": 2}
DW_TOT = sum(PROV_DEATH_INC.values())
DW = {k: v / DW_TOT for k, v in PROV_DEATH_INC.items()}
print("death weights (6 itemised days): " + "  ".join(f"{k} {v:.5f}" for k, v in DW.items()))

# provincial incremental CFRs over the full 7-day window
ITURI_INC_CFR = (PROV_DEATHS["Ituri"] - 3483) / (PROV_CASES["Ituri"] - 7412)
NK_INC_CFR = (NK_DEATHS - 1382) / (NK_CASES - 2479)
print(f"incremental CFR  Ituri {ITURI_INC_CFR:.4f} (prev 0.549)   "
      f"Nord-Kivu {NK_INC_CFR:.4f} (prev 0.526)")

# =====================================================================================
# 3.  DELAY-ADJUSTED OBSERVED CFR  (Nishiura 2009 denominator correction)
# =====================================================================================
hdr("3.  DELAY-ADJUSTED OBSERVED CFR")


def _lower_gamma_reg(a, x):
    """Regularised lower incomplete gamma P(a,x); series + continued fraction."""
    if x <= 0:
        return 0.0
    if x < a + 1.0:
        term = 1.0 / a
        s = term
        n = a
        for _ in range(500):
            n += 1.0
            term *= x / n
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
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
    return 1.0 - math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def delay_cdf(t, w0, mean=6.0, sd=4.0):
    """Mixture: point mass w0 at 0 days (post-mortem swab: case and death notified the
    same day) + (1-w0) Gamma(mean, sd) for case-report -> death-report."""
    if t < 0:
        return 0.0
    k = (mean / sd) ** 2
    theta = sd ** 2 / mean
    return w0 + (1.0 - w0) * _lower_gamma_reg(k, t / theta)


# daily incident confirmed cases from the repaired series, cumulative linearly
# interpolated across the days absent from the file
sd_sorted = sorted(SERIES)
d0 = dt.date.fromisoformat(sd_sorted[0])
dT = dt.date.fromisoformat(ANCHOR_DATE)
ndays = (dT - d0).days + 1
cum = np.full(ndays, np.nan)
for d, (c, _de) in SERIES.items():
    cum[(dt.date.fromisoformat(d) - d0).days] = c
idx = np.arange(ndays)
ok = ~np.isnan(cum)
MISSING_DAYS = [(d0 + dt.timedelta(days=int(i))).isoformat() for i in idx[~ok]]
cum = np.interp(idx, idx[ok], cum[ok])
inc = np.diff(np.concatenate([[0.0], cum]))
assert abs(cum[-1] - ANCHOR_CASES) < 1e-9
print(f"days interpolated ({len(MISSING_DAYS)}): {MISSING_DAYS}")
assert all(m < "2026-11-01" or m == "2026-11-02" for m in MISSING_DAYS)


def cfr_adjusted(w0, mean=6.0, sd=4.0):
    T = ndays - 1
    F = np.array([delay_cdf(T - i, w0, mean, sd) for i in range(ndays)])
    return ANCHOR_DEATHS / float(np.dot(inc, F)), float(np.dot(inc, F))


# =====================================================================================
# 4.  DEATH ASCERTAINMENT (bottom-up) - q_gap = g * kappa * (a + s R)/(1 + R)
# =====================================================================================
hdr("4.  DEATH ASCERTAINMENT")

# ---- 4.1  rho : non-CTE share of REPORTED confirmed deaths -------------------------
# pooled over every itemised day 3 Aug - 7 Nov: previous run published 2 065/3 201
# through 31 October; this window adds 117/182.
POOLED_ALL_NUM = 2065 + POOLED_COMM
POOLED_ALL_DEN = 3201 + POOLED_DEATH_ITEM
RHO_POOLED_ALL = POOLED_ALL_NUM / POOLED_ALL_DEN
WHO_CUM_SHARE_0802 = 0.554          # WHO, cumulative at 2026-08-02 (D = 1 707)
D_0802 = 1707
RHO_CUMCONS = (WHO_CUM_SHARE_0802 * D_0802
               + RHO_POOLED_ALL * (ANCHOR_DEATHS - D_0802)) / ANCHOR_DEATHS
# WHO external situation report 24 (data as of 1 November 2026) REFRESHES this leg:
# weekly confirmed deaths 239 during 26 Oct - 1 Nov, of which 155 community deaths.
WHO_WEEK_COMM, WHO_WEEK_TOT = 155, 239
RHO_WHO_WEEK = WHO_WEEK_COMM / WHO_WEEK_TOT
W_CUM, W_FLOW, W_WHO = 0.65, 0.22, 0.13        # fixed blend, unchanged for six runs
RHO = W_CUM * RHO_CUMCONS + W_FLOW * RHO_FLOW + W_WHO * RHO_WHO_WEEK
RHO_SD = 0.052                                  # narrowed 0.058 -> 0.052 (sec. 4.1)
RHO_LO, RHO_HI = 0.46, 0.82
print(f"pooled itemised 3 Aug - 7 Nov  {POOLED_ALL_NUM}/{POOLED_ALL_DEN} = {RHO_POOLED_ALL:.5f}")
print(f"cumulative-consistent          {RHO_CUMCONS:.5f}")
print(f"current flow                   {RHO_FLOW:.5f}")
print(f"WHO week 26 Oct - 1 Nov (NEW)  {WHO_WEEK_COMM}/{WHO_WEEK_TOT} = {RHO_WHO_WEEK:.5f}")
print(f"rho = {W_CUM}*{RHO_CUMCONS:.5f} + {W_FLOW}*{RHO_FLOW:.5f} + {W_WHO}*{RHO_WHO_WEEK:.5f}"
      f" = {RHO:.5f}   (prev 0.63351)")

# ---- 4.2  a : capture inside a CTE -------------------------------------------------
A_ALPHA, A_BETA = 43.23, 1.34                   # mean 0.970, 90% 0.920-0.997
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)

# ---- 4.3  s : capture probability of a death in the non-CTE stream -----------------
# branch A: burial alerts exactly as published (double-counts carried-over bodies,
#           biased DOWN).  branch B: net of the carry-over the sitreps NAME as already
#           counted (biased UP, undocumented carry-over remains).
# days with a published alert denominator in the window:
#   Ituri      1, 3, 4, 5 Nov        Nord-Kivu  1, 3, 4 Nov (5 Nov has no denominator)
#   Haut-Uele  1, 4, 5 Nov           Tshopo     3, 4, 5 Nov
# No burial-pillar figures were published for 6-7 November in the refreshed summaries.
BURIAL = {
    "Ituri":     dict(swabs=[49, 75, 49, 75], alerts=[73, 115, 90, 102], postponed=[11, 6, 16, 15]),
    "Nord-Kivu": dict(swabs=[70, 53, 69],     alerts=[72, 81, 100],      postponed=[0, 22, 25]),
    "Haut-Uele": dict(swabs=[1, 6, 4],        alerts=[2, 10, 4],         postponed=[0, 0, 0]),
    # Tshopo 3 Nov: "seven bodies were not swabbed for want of application of the
    # provincial decree" -> 0 of 7; 4 Nov 2 burials / 2 swabs; 5 Nov 1 / 1.
    "Tshopo":    dict(swabs=[0, 2, 1],        alerts=[7, 2, 1],          postponed=[0, 0, 0]),
}
ratios = {}
for p, v in BURIAL.items():
    sw, al, po = sum(v["swabs"]), sum(v["alerts"]), sum(v["postponed"])
    ratios[p] = (sw / al, sw / (al - po))
    print(f"  {p:<10} swabs {sw:>4}  alerts(A) {al:>4} -> {sw/al:.5f}   "
          f"alerts(B) {al-po:>4} -> {sw/(al-po):.5f}")

S_DW_A = sum(DW[p] * ratios[p][0] for p in ratios)
S_DW_B = sum(DW[p] * ratios[p][1] for p in ratios)
TOT_SW = sum(sum(v["swabs"]) for v in BURIAL.values())
TOT_AL = sum(sum(v["alerts"]) for v in BURIAL.values())
TOT_PO = sum(sum(v["postponed"]) for v in BURIAL.values())
S_AW_A = TOT_SW / TOT_AL
S_AW_B = TOT_SW / (TOT_AL - TOT_PO)
S_RAW = (S_DW_A + S_DW_B + S_AW_A + S_AW_B) / 4.0
print(f"  death-weighted A {S_DW_A:.5f}   B {S_DW_B:.5f}")
print(f"  alert-weighted A {S_AW_A:.5f}   B {S_AW_B:.5f}")
print(f"  s_raw = mean of the four = {S_RAW:.5f}   (prev 0.71917)")

# ---- 4.4  capture-recapture bound, demographic ceiling, margin ----------------------
# Ituri days on which BOTH death-alert streams publish: 1, 3, 5 November.
CR_A = [73, 115, 102]          # safe-burial-pillar death alerts
CR_B = [79, 191, 209]          # community-engagement-pillar death alerts
CR_SWABS = [49, 75, 75]
CR_DAYS = len(CR_A)
ITURI_POP_2026 = 4_392_200 * (1.022 ** 6)      # 2020 estimate grown at ~2.2 %/yr
DRC_CDR = 0.0085                               # crude deaths per person per year
CEILING = ITURI_POP_2026 * DRC_CDR / 365.0 * CR_DAYS
N_HAT = min(sum(CR_B), CEILING)                # Chapman bound at maximal nesting, capped
COV_BOUND = sum(CR_SWABS) / N_HAT
COV_OBS = sum(CR_SWABS) / sum(CR_A)
COND_GAP = COV_OBS - COV_BOUND
PHI = 0.3419                                   # calibrated in the 2026-10-13/20 runs
MARGIN = PHI * COND_GAP * DW["Ituri"]
S_MEAN = S_RAW - MARGIN
print(f"  B/A = {sum(CR_B)}/{sum(CR_A)} = {sum(CR_B)/sum(CR_A):.3f}   "
      f"ceiling {CEILING:.1f} over {CR_DAYS} d   N_hat {N_HAT:.1f}")
print(f"  observed coverage {COV_OBS:.5f}   capped-bound coverage {COV_BOUND:.5f}"
      f"   gap {COND_GAP:.5f}  (prev 0.18592)")
print(f"  margin = {PHI} * {COND_GAP:.5f} * {DW['Ituri']:.5f} = {MARGIN:.5f}")
print(f"  s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.68811)")
S_P05_TARGET = S_MEAN - 0.198                  # absolute lower tail held at last run's


def fit_beta(mean, p05):
    """Two-parameter Beta pinned to its mean and 5th percentile (bisection on nu)."""
    def q05(nu):
        a, b = mean * nu, (1 - mean) * nu
        x = RNG_FIT.beta(a, b, 200_000)
        return float(np.quantile(x, 0.05))
    lo, hi = 1.5, 4000.0
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if q05(mid) < p05:
            lo = mid
        else:
            hi = mid
    nu = math.sqrt(lo * hi)
    return mean * nu, (1 - mean) * nu


RNG_FIT = np.random.default_rng(777)
S_ALPHA, S_BETA = fit_beta(S_MEAN, S_P05_TARGET)

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ----
HARM_DELTA, HARM_NEW_TOTAL = 314, 3750         # Ituri 3 436 -> 3 750
ITURI_GAP_RATE = HARM_DELTA / HARM_NEW_TOTAL
ITURI_DEATH_SHARE = PROV_DEATHS["Ituri"] / ANCHOR_DEATHS
P_HARM_REAL = 0.80                             # held (sec. 4.5): evidence two-sided
print(f"  Ituri gap rate {HARM_DELTA}/{HARM_NEW_TOTAL} = {ITURI_GAP_RATE:.5f}")
print(f"  Ituri share of national confirmed deaths {ITURI_DEATH_SHARE:.5f} (prev 0.68254)")

# ---- 4.6  kappa : residual permanent loss (a FIXED deficit, arithmetically diluted) --
KAPPA_DEFICIT = 134.64
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"  kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS} = {KAPPA_MEAN:.5f}   (prev 0.97362)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 - CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1")
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.10, 0.12, 0.85, 1.60
print(f"lambda (severity uplift) = {LAMBDA_MEAN}   (prev 1.11)")
print(f"CFR_true centre = {CFR_BENCH_MEAN} * {LAMBDA_MEAN} = {CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 - surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2")
STRAND2_PREV = 0.525
ADJ_TESTING = +0.015     # throughput 444.9 -> 460.7/day AND positivity 16.06 -> 13.71%
ADJ_CASCADE = -0.005     # contact follow-up 85.34 -> 81.88%; alert volume +10.8%;
#                          verification flat 98.5 -> 98.3%; transfer of validated
#                          suspects 49.4 -> ~50.7% ex-6 Nov (60.3% incl. 6 Nov)
ADJ_COMMUNITY = +0.010   # community share of deaths 66.8 -> 64.3%; post-mortem-only
#                          confirmations 34.8 -> 30.9%; NK community-alert notification
#                          66.0 -> 89.9%; against Ituri CE reporting 11/28 zones
ADJ_PERIPHERY = -0.015   # Bafwasende response STOPPED for insecurity; Meteo CTE invaded
#                          to seize a body; ADF attack emptied a high-risk-contact
#                          observation site; strikes persist in Tshopo/Bas-Uele/Haut-Uele
STRAND2 = STRAND2_PREV + ADJ_TESTING + ADJ_CASCADE + ADJ_COMMUNITY + ADJ_PERIPHERY
STRAND2_P05 = STRAND2 - 0.285                  # absolute lower tail held at last run's
S2_ALPHA, S2_BETA = fit_beta(STRAND2, STRAND2_P05)
print(f"strand 2 = {STRAND2_PREV} {ADJ_TESTING:+.3f} (testing) {ADJ_CASCADE:+.3f} (cascade) "
      f"{ADJ_COMMUNITY:+.3f} (community) {ADJ_PERIPHERY:+.3f} (periphery) = {STRAND2:.3f}")

W_STRAND1, W_STRAND2 = 0.65, 0.35

# =====================================================================================
# 7.  BACKFILL CREDIT - from the CURRENT gap to the PERMANENT undercount
# =====================================================================================
hdr("7.  BACKFILL CREDIT (boundary with the late-reporting task)")
BETA_CASES_MEAN, BETA_CASES_P05 = 0.055, 0.004
BC_ALPHA, BC_BETA = fit_beta(BETA_CASES_MEAN, BETA_CASES_P05)
# r_g LOWERED 0.80 -> 0.65 this run: eight further reporting days (1-7 November) passed
# without the +314 being absorbed into the published national or provincial cumulative,
# and WHO's external situation report 24 (data as of 1 November) publishes the
# UNHARMONISED 5 126, so the only external carrier remains Africa CDC's 1 November brief.
R_G_MEAN, R_G_P05 = 0.65, 0.30
RG_ALPHA, RG_BETA = fit_beta(R_G_MEAN, R_G_P05)
print(f"beta_cases ~ Beta({BC_ALPHA:.3f}, {BC_BETA:.3f})   mean {BETA_CASES_MEAN}")
print(f"r_g        ~ Beta({RG_ALPHA:.3f}, {RG_BETA:.3f})   mean {R_G_MEAN}   (prev 0.80)")

# =====================================================================================
# 8.  MONTE CARLO
# =====================================================================================
hdr("8.  MONTE CARLO")


def tnorm(mean, sd, lo, hi, n):
    x = RNG.normal(mean, sd, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = RNG.normal(mean, sd, int(bad.sum()))
        bad = (x < lo) | (x > hi)
    return x


rho = tnorm(RHO, RHO_SD, RHO_LO, RHO_HI, NDRAW)
a = RNG.beta(A_ALPHA, A_BETA, NDRAW)
s = RNG.beta(S_ALPHA, S_BETA, NDRAW)
kappa = tnorm(KAPPA_MEAN, KAPPA_SD, KAPPA_LO, KAPPA_HI, NDRAW)
lam = tnorm(LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI, NDRAW)
cfr_bench = RNG.normal(CFR_BENCH_MEAN, CFR_BENCH_SD, NDRAW)
strand2 = RNG.beta(S2_ALPHA, S2_BETA, NDRAW)
beta_cases = RNG.beta(BC_ALPHA, BC_BETA, NDRAW)
r_g = RNG.beta(RG_ALPHA, RG_BETA, NDRAW)

# g : 1 - g = harm_real * Ituri gap rate * (Ituri death share + e * rest)
harm_real = (RNG.random(NDRAW) < P_HARM_REAL).astype(float)
e_ext = RNG.beta(2.0, 2.0, NDRAW)
g = 1.0 - harm_real * ITURI_GAP_RATE * (ITURI_DEATH_SHARE + e_ext * (1.0 - ITURI_DEATH_SHARE))

# delay-adjusted CFR, centred on the point estimate at w0 = rho
CFR_ADJ_POINT, EFF_DEN = cfr_adjusted(RHO)
CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI = 0.025, 0.42, 0.62
cfr_adj = tnorm(CFR_ADJ_POINT, CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI, NDRAW)
print(f"crude CFR {CRUDE_CFR:.5f}  ->  delay-adjusted {CFR_ADJ_POINT:.5f} at w0 = rho = {RHO:.3f}")
print(f"effective denominator {EFF_DEN:.1f} of {ANCHOR_CASES} = {EFF_DEN/ANCHOR_CASES:.4%}")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"  sensitivity w0={w0}, mean={mu}d -> CFR_adj {cfr_adjusted(w0, mu)[0]:.5f}")

# ---- death side --------------------------------------------------------------------
R = rho * a / ((1.0 - rho) * s)
q_field = kappa * (a + s * R) / (1.0 + R)
q_gap = g * q_field

# ---- case side ---------------------------------------------------------------------
cfr_true = cfr_bench * lam
pq = np.minimum(cfr_true / cfr_adj, 1.0)
p_cfr = np.clip(q_gap * pq, 1e-6, 1.0)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)

# ---- backfill ----------------------------------------------------------------------
p = p_gap + beta_cases * (1.0 - p_gap)

D_true = ANCHOR_DEATHS / q_gap
agg_bucket = ANCHOR_DEATHS * (1.0 / g - 1.0)
other_bucket = np.maximum(D_true - ANCHOR_DEATHS - agg_bucket, 0.0)
recovered = r_g * agg_bucket + beta_cases * other_bucket
q = (ANCHOR_DEATHS + recovered) / D_true
q = np.clip(q, 1e-6, 1.0)
p = np.minimum(p, q)

eff_death_credit = (q - q_gap) / np.maximum(1.0 - q_gap, 1e-12)

for nm, v in (("q_gap", q_gap), ("p_gap", p_gap), ("q", q), ("p", p),
              ("s", s), ("g", g), ("rho", rho), ("strand2", strand2),
              ("beta_cases", beta_cases), ("r_g", r_g),
              ("effective death backfill credit", eff_death_credit)):
    lo, me, hi = np.quantile(v, [0.05, 0.50, 0.95])
    print(f"  {nm:<32} median {me:.4f}   90% [{lo:.4f}, {hi:.4f}]")

print(f"\nimplied corrected totals at the median:")
print(f"  true cases  ~ {ANCHOR_CASES/np.median(p):,.0f}   "
      f"(90% {ANCHOR_CASES/np.quantile(p,0.95):,.0f} - {ANCHOR_CASES/np.quantile(p,0.05):,.0f})")
print(f"  true deaths ~ {ANCHOR_DEATHS/np.median(q):,.0f}   "
      f"(90% {ANCHOR_DEATHS/np.quantile(q,0.95):,.0f} - {ANCHOR_DEATHS/np.quantile(q,0.05):,.0f})")
impl_cfr = (ANCHOR_DEATHS / q) / (ANCHOR_CASES / p)
print(f"  implied corrected CFR {np.median(impl_cfr):.4f} "
      f"(90% {np.quantile(impl_cfr,0.05):.4f} - {np.quantile(impl_cfr,0.95):.4f})"
      f"   vs benchmark {CFR_BENCH_MEAN*LAMBDA_MEAN:.4f}")
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.41)")

# =====================================================================================
# 9.  SENSITIVITIES (point recomputation at the medians)
# =====================================================================================
hdr("9.  SENSITIVITIES")


def point(s_v=None, g_v=None, lam_v=None, rg_v=None, rho_v=None, strand2_v=None):
    s_ = S_MEAN if s_v is None else s_v
    rho_ = RHO if rho_v is None else rho_v
    g_ = (1.0 - ITURI_GAP_RATE * (ITURI_DEATH_SHARE + 0.5 * (1 - ITURI_DEATH_SHARE))) \
        if g_v is None else g_v
    lam_ = LAMBDA_MEAN if lam_v is None else lam_v
    rg_ = R_G_MEAN if rg_v is None else rg_v
    s2_ = STRAND2 if strand2_v is None else strand2_v
    R_ = rho_ * A_MEAN / ((1 - rho_) * s_)
    qg = g_ * KAPPA_MEAN * (A_MEAN + s_ * R_) / (1 + R_)
    pq_ = min(CFR_BENCH_MEAN * lam_ / CFR_ADJ_POINT, 1.0)
    pg = min(math.exp(W_STRAND1 * math.log(qg * pq_) + W_STRAND2 * math.log(s2_)), qg)
    bc = BETA_CASES_MEAN
    p_ = pg + bc * (1 - pg)
    Dt = ANCHOR_DEATHS / qg
    agg = ANCHOR_DEATHS * (1 / g_ - 1)
    oth = max(Dt - ANCHOR_DEATHS - agg, 0.0)
    q_ = (ANCHOR_DEATHS + rg_ * agg + bc * oth) / Dt
    return 1 / min(p_, q_), 1 / q_


for label, kw in (("published point", {}),
                  ("s: no CR margin", dict(s_v=S_RAW)),
                  ("s: uncapped Chapman bound", dict(s_v=S_RAW - PHI * (COV_OBS - sum(CR_SWABS)/sum(CR_B)) * DW["Ituri"])),
                  ("s: branch A only, death-weighted", dict(s_v=S_DW_A - MARGIN)),
                  ("s: branch B only, death-weighted", dict(s_v=S_DW_B - MARGIN)),
                  ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
                  ("g at Ituri rate nationwide", dict(g_v=1 - ITURI_GAP_RATE)),
                  ("r_g = 0 (never recovered)", dict(rg_v=0.0)),
                  ("r_g = 1 (fully recovered)", dict(rg_v=1.0)),
                  ("lambda = 1.00", dict(lam_v=1.00)),
                  ("lambda = 1.25", dict(lam_v=1.25)),
                  ("strand 2 = 0.45", dict(strand2_v=0.45)),
                  ("strand 2 = 0.62", dict(strand2_v=0.62))):
    fc, fd = point(**kw)
    print(f"  {label:<36} case factor {fc:.2f}   death factor {fd:.2f}")

# =====================================================================================
# 10.  QUANTILES AND CSV
# =====================================================================================
hdr("10.  CSV")
LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
COLS = ([f"lo{x}" for x in LEVELS] + ["median"] + [f"hi{x}" for x in reversed(LEVELS)])
PCTS = ([(50 - x / 2) / 100 for x in LEVELS] + [0.50]
        + [(50 + x / 2) / 100 for x in reversed(LEVELS)])
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + COLS

rows = []
for metric, draws in (("cases", p), ("deaths", q)):
    rr = np.quantile(draws, PCTS)
    rr3 = [round(float(v), 3) for v in rr]                       # reporting_rate, 3 dp
    ur3 = [round(1.0 - rr3[len(rr3) - 1 - i], 3) for i in range(len(rr3))]
    uf2 = [round(1.0 / rr3[len(rr3) - 1 - i], 2) for i in range(len(rr3))]
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                + [f"{v:.3f}" for v in rr3])
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                + [f"{v:.3f}" for v in ur3])
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                + [f"{v:.2f}" for v in uf2])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"written  {OUT_CSV}")

# =====================================================================================
# 11.  SELF-CHECK, re-read off the written CSV
# =====================================================================================
hdr("11.  SELF-CHECK (re-read off the written CSV)")
with open(OUT_CSV) as fh:
    back = list(csv.reader(fh))
assert back[0] == HEADER, "header mismatch"
assert len(back) == 7, f"expected 6 data rows, got {len(back)-1}"
by = {(r[3], r[4]): [float(x) for x in r[5:]] for r in back[1:]}
assert set(by) == {(m, q_) for m in ("cases", "deaths")
                   for q_ in ("reporting_rate", "underreporting_rate", "underreporting_factor")}
assert all(r[1] == ANCHOR_DATE and r[2] == "DRC" and r[0] == FORECAST_DATE for r in back[1:])
assert "horizon" not in back[0] and "days_from_anchor" not in back[0]

max_r, max_f = 0.0, 0.0
for m in ("cases", "deaths"):
    rr = by[(m, "reporting_rate")]
    ur = by[(m, "underreporting_rate")]
    uf = by[(m, "underreporting_factor")]
    assert all(0.0 < v <= 1.0 for v in rr), f"{m} reporting_rate out of (0,1]"
    assert all(0.0 <= v < 1.0 for v in ur), f"{m} underreporting_rate out of [0,1)"
    assert all(v >= 1.0 for v in uf), f"{m} underreporting_factor < 1"
    for arr, nm in ((rr, "reporting_rate"), (ur, "underreporting_rate"), (uf, "underreporting_factor")):
        assert all(arr[i] <= arr[i + 1] + 1e-12 for i in range(len(arr) - 1)), f"{m} {nm} not ascending"
    n = len(rr)
    for i in range(n):
        max_r = max(max_r, abs(ur[i] - (1.0 - rr[n - 1 - i])))
        max_f = max(max_f, abs(uf[i] - 1.0 / rr[n - 1 - i]))
    # precision
    for r in back[1:]:
        if r[3] == m:
            dp = 2 if r[4] == "underreporting_factor" else 3
            assert all(len(x.split(".")[1]) == dp for x in r[5:]), f"{m} {r[4]} precision"
    print(f"  {m:<7} reporting_rate median {rr[9]:.3f}  90% [{rr[0]:.3f}, {rr[18]:.3f}]"
          f"   factor {uf[9]:.2f}  90% [{uf[0]:.2f}, {uf[18]:.2f}]")
print(f"  monotone-transform coherence: max |ur - (1-rr)| = {max_r:.2e},"
      f"  max |uf - 1/rr| = {max_f:.2e} (2-dp rounding)")
print("  6 rows, header exact, ordering ascending, ranges valid, one anchor, country DRC"
      "  -> ALL CHECKS PASS")
