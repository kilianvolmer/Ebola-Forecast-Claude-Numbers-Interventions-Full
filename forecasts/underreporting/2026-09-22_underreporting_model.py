#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak (DRC; Uganda)
# forecast_date 2026-09-22
#
# Estimand: the PERMANENT undercount - cases and deaths that will never be captured -
#           as of anchor_date.  NOT a late-reporting/backfill estimate and NOT a
#           four-week forecast of counts, regime or spillover.  No +1..+4 horizons.
#
# Every outbreak figure below traces to an in-repo file:
#   data/processed/DRC_numerical_data_daily.csv                (INSP sitrep series)
#   data/processed/DRC_numerical_data_daily_metadata.json      (provenance/fallbacks)
#   data/processed/uganda/numerical_data_uganda_*.csv          (Uganda MoH dashboard)
#   data/spread-summaries/spread_summary.json                  (INSP/WHO/Africa CDC)
#   data/context-summaries/context_summary.json                       "
#   data/npi-summaries/npi_summary.json, data/pharma-summaries/pharma_summary.json
#
# Methods and severity benchmarks taken from the published literature are cited
# inline.  Both the Nishiura-type denominator correction and the Izudi & Bajunirwe
# BDBV benchmark were re-read off source this run:
#   https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html
#   https://www.sciencedirect.com/science/article/pii/S1876034123003581
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

FORECAST_DATE = "2026-09-22"
ANCHOR_DRC = "2026-09-19"     # INSP SitRep N deg 128, reporting day 19 September 2026
ANCHOR_UGA = "2026-09-06"     # WHO ext. sitrep 17 (data as of 6 Sep): totals restated
OUT_CSV = "forecasts/underreporting/2026-09-22_full.csv"

N = 600_000
rng = np.random.default_rng(20260922)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# DRC, INSP SitRep N deg 128 for the reporting day 19 September 2026 (via
# data/spread-summaries/spread_summary.json): "58 new confirmed cases nationally,
# including 13 community deaths confirmed by post-mortem swab, together with 10
# confirmed intra-CTE deaths, taking the cumulative national total to 7,672 confirmed
# cases and 3,699 confirmed deaths (case fatality 48.2%)".
#   The numeric series data/processed/DRC_numerical_data_daily.csv stops one day
#   earlier at 2026-09-18 with 7614 / 3676 (metadata `insp_fallback`: report_number
#   127, https://insp.cd/sitrep-n127-mvebdb-18-09-2026/).  The two agree exactly:
#   7614 + 58 = 7672 and 3676 + 23 = 3699, and the provincial cumulatives of sitrep
#   128 reconcile to the national total to the unit (see section 2 and reasoning 1.1).
C_REP = 7672.0
D_REP = 3699.0

# Uganda: 20 confirmed cases / 2 confirmed deaths (MoH dashboard in
# data/processed/uganda/numerical_data_uganda_numerical_values.csv, dashboard_as_of
# 2026-07-28; most recently restated by WHO external situation report 17, data as of
# 6 September 2026, which lists Uganda's status as ENDED with cumulative totals
# unchanged at 20 confirmed cases and 2 confirmed deaths PLUS 1 probable case and
# 1 probable death (21 cases, 3 deaths, CFR 14.3%)).  WHO's external situation
# report 18 (data as of 13 September 2026) is in the repository but covers only DRC,
# so the Uganda anchor does NOT advance this week.
C_REP_UGA, D_REP_UGA = 20.0, 2.0

# ----------------------------------------------------------------------------------
# 2. Reconciled DRC daily series -> delay-adjusted CFR
#
# Anchor-week corrections: the CSV rows for 13-18 September carry 7258/3510,
# 7345/3545, 7404/3577, 7475/3605, 7541/3639 and 7614/3676, matching INSP sitreps
# n deg 122-127 and (on 13 September) WHO external situation report 18 EXACTLY, and
# the series is monotone in both cumulatives.  Two overrides are carried:
#   * 2026-08-05 - blank case/death cells in the CSV (SitRep n deg 083 gives
#     4 053 / 1 850, CFR 45.7%); unchanged from previous runs.
#   * 2026-09-19 - the anchor day itself, absent from the CSV, taken from INSP
#     SitRep n deg 128 via spread_summary.json (7 672 / 3 699).
# `parser_preferred_dates` in the metadata JSON continues to resolve the two known
# GitHub/INSP same-date conflicts (2026-08-08, 2026-08-25) in favour of the INSP PDF
# parser, so no further correction is required.
# ----------------------------------------------------------------------------------

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

OVERRIDES = {
    "2026-08-05": (4053.0, 1850.0),   # blank cells in the CSV; SitRep n deg 083
    "2026-09-19": (7672.0, 3699.0),   # anchor day; SitRep n deg 128 (spread_summary)
}


def load_drc_series():
    series = {}
    with open(CSV_PATH) as f:
        for row in csv.DictReader(f):
            d = row["date"]
            if d > ANCHOR_DRC:
                continue
            try:
                c = float(row["national_cumulative_confirmed_cases"])
                k = float(row["national_cumulative_confirmed_deaths"])
            except (TypeError, ValueError):
                c = k = None
            if c is not None and k is not None:
                series[d] = (c, k)
    series.update(OVERRIDES)
    for d in list(series):
        if d > ANCHOR_DRC:
            del series[d]
    dates = sorted(series)
    cc = kk = 0.0
    for d in dates:                      # defensive monotonicity
        c, k = series[d]
        cc, kk = max(cc, c), max(kk, k)
        series[d] = (cc, kk)
    return dates, series


DATES, SERIES = load_drc_series()
assert SERIES[ANCHOR_DRC] == (C_REP, D_REP), SERIES[ANCHOR_DRC]

# Provincial reconciliation of the anchor (INSP sitrep n deg 128, spread_summary.json):
#   Ituri 5 913 / 2 703 (CFR 45.7%), North Kivu 1 402 / 850 (60.6%), Haut-Uele 307,
#   Tshopo 39, Bas-Uele 7, South Kivu 3, Sud Ubangi 1
#   -> 5913+1402+307+39+7+3+1 = 7 672 = the national cumulative, to the unit.
PROV_CASES = {"Ituri": 5913, "North Kivu": 1402, "Haut-Uele": 307, "Tshopo": 39,
              "Bas-Uele": 7, "South Kivu": 3, "Sud Ubangi": 1}
assert sum(PROV_CASES.values()) == int(C_REP)


def daily_incidence(dates, series):
    """Daily incident confirmed cases; cumulative linearly interpolated across the
    dates for which the repository carries no sitrep row (2026-05-15, -16, 06-12,
    06-26, 06-28, 07-16, 07-28, 07-29)."""
    d0 = date.fromisoformat(dates[0])
    dT = date.fromisoformat(dates[-1])
    ndays = (dT - d0).days + 1
    xs = [(date.fromisoformat(d) - d0).days for d in dates]
    ys = [series[d][0] for d in dates]
    grid = np.interp(np.arange(ndays), xs, ys)
    return np.diff(np.concatenate([[0.0], grid]))


def cfr_delay_adjusted(inc, deaths, w0, mu, sd=4.0):
    """Nishiura-type denominator correction.

    CFR_adj(T) = D(T) / sum_i c_i F(T - t_i).

    Because a majority of confirmed deaths in this outbreak are community deaths
    confirmed by POST-MORTEM SWAB - case and death notified on the same day - F is a
    mixture: mass w0 at lag 0 plus (1 - w0) on a Gamma(mean mu, sd 4 d).

    Method source (re-read off source this run): Nishiura H, Klinkenberg D, Roberts M,
    Heesterbeek JAP. Early epidemiological assessment of the virulence of emerging
    infectious diseases: a case study of an influenza pandemic. PLoS ONE
    2009;4(8):e6852 (PMID 19718434); implemented as cfr_static() in the
    epiverse-trace `cfr` package, whose vignette states the denominator correction
    u_t = sum_{i<=t} sum_j c_{i-j} f_j / sum_i c_i and cites Nishiura 2009
    (https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html).
    """
    from math import lgamma
    T = len(inc)
    lag = np.arange(T)
    shape = (mu / sd) ** 2
    scale = sd ** 2 / mu

    def gammainc_p(a, x):
        if x <= 0:
            return 0.0
        if x < a + 1:
            term = 1.0 / a
            s = term
            n = 1
            while n < 500:
                term *= x / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-14:
                    break
                n += 1
            return s * np.exp(-x + a * np.log(x) - lgamma(a))
        tiny = 1e-300
        b = x + 1 - a
        c = 1 / tiny
        d = 1 / b
        h = d
        for i in range(1, 500):
            an = -i * (i - a)
            b += 2
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1 / d
            de = d * c
            h *= de
            if abs(de - 1) < 1e-14:
                break
        q = np.exp(-x + a * np.log(x) - lgamma(a)) * h
        return 1 - q

    F = np.array([w0 + (1 - w0) * gammainc_p(shape, l / scale) for l in lag])
    denom = float(np.sum(inc * F[::-1]))
    return deaths / denom, denom


INC = daily_incidence(DATES, SERIES)
CRUDE = D_REP / C_REP

# w0 = the non-CTE share of confirmed deaths (rho, section 4)
CFR_ADJ_CENTRAL, DENOM_CENTRAL = cfr_delay_adjusted(INC, D_REP, w0=0.615, mu=6.0)
SENS = {
    "w0=0.75, mu=4": cfr_delay_adjusted(INC, D_REP, 0.75, 4.0)[0],
    "w0=0.615, mu=6": CFR_ADJ_CENTRAL,
    "w0=0.46, mu=9": cfr_delay_adjusted(INC, D_REP, 0.46, 9.0)[0],
}

# ----------------------------------------------------------------------------------
# 3. Sampling helpers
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


def gamma_from_mean_q90(mean, hi90, n=N):
    from scipy.stats import gamma as _gamma
    loK, hiK = 0.05, 200.0
    for _ in range(200):
        k = (loK + hiK) / 2
        if _gamma.ppf(0.95, k, scale=mean / k) > hi90:
            loK = k
        else:
            hiK = k
    k = (loK + hiK) / 2
    return rng.gamma(k, mean / k, n)


# ----------------------------------------------------------------------------------
# 4. DRC parameters (anchor week = INSP reporting days 13 - 19 September 2026)
# ----------------------------------------------------------------------------------

cfr_adj = trunc_norm(CFR_ADJ_CENTRAL, 0.025, 0.42, 0.60)

# ---- Expected ("true") CFR benchmark -------------------------------------------
# BENCHMARK: pooled case fatality rate for BUNDIBUGYO virus = 32.8% (95% CI 25.8-40.2),
# meta-analysis of 42 Ebola outbreaks in 16 countries, 1976-2022 (all species pooled
# 60.6% [51.6-69.4]; Zaire 66.6% [55.9-76.8]; Sudan 48.5% [38.6-58.4]; Tai Forest
# 0% [0.0-97.5]).
#   Izudi J, Bajunirwe F. Case fatality rate for Ebola disease, 1976-2022: a
#   meta-analysis of global data. J Infect Public Health 2024;17(1):25-34,
#   doi:10.1016/j.jiph.2023.10.020, PMID 37992431.  (Re-verified off source this run.)
#
# Severity uplift lambda for the present setting: TRIMMED 1.14 -> 1.12, because this
# week the composition of incidence moved back towards the LOWER-fatality province and
# the saturated province decompressed:
#   Favourable (why lambda fell):
#     * Incidence swung back to Ituri: 298 of the week's 472 confirmations (63.1%,
#       against 48.5% the week before) in the 45.7%-CFR province, while North Kivu's
#       share fell 45.1% -> 28.2% (133 cases, -50.6% week on week) in the 60.6%-CFR
#       province.
#     * North Kivu's reported occupancy fell 145.6% (13 Sep) and 152.6% (14 Sep) to
#       94.7%, 96.9%, 95.2%, 98.2% and 95.6% on 15-19 Sep, and the share of its
#       patients managed outside standard structures eased 49% -> 42.1-46.2% -> 42.0%.
#       CAVEAT (carried as an uncertainty): INSP CHANGED THE DENOMINATOR on 15 Sep,
#       from all hospitalised patients over 220 beds to only those in
#       standards-compliant structures over 228 beds.  The province's total patient
#       load did NOT fall (332, 348, 373, 376, 403, 392, 376 on 13-19 Sep), so this
#       is in part a measurement change, which is why lambda is trimmed only 0.02.
#     * North Kivu's cumulative CFR continued to ease 61.9% -> 60.6%.
#     * Ituri ran at 42.8-43.3% occupancy (434 then 439 patients for 1 015 beds);
#       Haut-Uele 45.7% then 43.5% of 138 beds; Tshopo 32.3-35.5% of 31 beds;
#       886 patients in isolation nationally on 19 Sep.
#     * First specific/prophylactic treatment administered: INRB started prophylactic
#       and specific treatment at the Isiro CTE on 12 September 2026 and is consenting
#       positive patients for a new molecule (ORACLE-BDBV protocol under analysis).
#     * WHO reports 26 active laboratories (10 open RT-PCR, 16 RadiOne) with >4 700
#       samples/day capacity (25 labs, >3 180/day the week before).
#   Adverse (why lambda stays above 1):
#     * Still no licensed BDBV vaccine and no proven therapeutic; ERVEBO is not to be
#       used programmatically against Bundibugyo virus.
#     * North Kivu still has NO free bed at Butembo or Katwa and 42% of its patients
#       outside standard structures; Ituri's Nizi, Mambasa, Lolwa, Kilo, Mangala and
#       Mandima sites were saturated on the suspected-case side on 19 Sep.
#     * Structural gaps unchanged or worse: Isiro CTE construction still SUSPENDED
#       (Haut-Uele holding at 136-138 beds); Bas-Uele still has no CTE/CT and no
#       ambulance; Tshopo has no safe blood, a limited technical platform, its
#       Makiso-Kisangani incinerator out of order, IPC-kit coverage of health
#       establishments down to 37.6% (35/93) and a provisional closure of the DHK
#       establishment under consideration; essential services at Haut-Uele's Matali
#       hospital have collapsed (>90% fall in new antenatal cases, -80% caesareans).
#     * 86.6% of North Kivu's IPC/WASH pillar are off the payment list and its Biena,
#       Masereka, Kyondo, Mabalako and Vuhovi health zones are uncovered by
#       decontamination for lack of trained, motivated teams.
cfr_bench = trunc_norm(0.328, 0.0367, 0.15, 0.60)      # 0.0367 = (0.402-0.258)/3.92
lam = trunc_norm(1.12, 0.12, 0.85, 1.60)
cfr_true = np.clip(cfr_bench * lam, 0.12, 0.85)

# CFR deconvolution identity:  CFR_true = CFR_obs_adj * (p/q)  =>  p/q = CFR_true/CFR_adj
# Capped at 1: a death must first be a case, and post-mortem swabbing is the principal
# death-capture route, so cases cannot be better ascertained than deaths here.
pq = np.minimum(cfr_true / cfr_adj, 1.0)

# ---- Death ascertainment, bottom-up --------------------------------------------
# rho = non-CTE (community / non-designated facility) share of REPORTED confirmed deaths
#   Anchor week, INSP daily community vs intra-CTE split (spread_summary.json,
#   sitreps n deg 122-128); every split reconciles to the cumulative death increment:
#     13 Sep 23/12 (=35=3510-3475), 14 Sep 26/9 (=35), 15 Sep 16/16 (=32),
#     16 Sep 18/10 (=28), 17 Sep 16/18 (=34), 18 Sep 25/12 (=37), 19 Sep 13/10 (=23)
#     -> 137/224 = 61.2%  (68.3% at the previous anchor: the flow FELL AGAIN)
#   pooled over all itemised days 3 Aug - 19 Sep: 1 178/1 830 = 64.4% (64.8% before)
#   cumulative-consistent: (0.554*1707 + 0.644*(3699-1707))/3699 = 0.602 (0.602 before)
#   WHO, week 7-13 Sep (ext. sitrep 18): community deaths 207 -> 193 (-6.8%) while
#     deaths IN treatment facilities rose 69 -> 91 (+31.9%), implying a community
#     share of 193/284 = 68.0%.  INSP's own daily itemisation over exactly those days
#     sums to 193 community and 91 intra-CTE deaths, so THE TWO AUTHORITIES NOW AGREE
#     TO THE UNIT on the overlapping week - last week's divergence is fully closed.
#   -> rho TRIMMED 0.625 -> 0.615: the flow has fallen for a second week and the
#      death stream is demonstrably migrating INTO the well-captured CTE channel
#      (WHO: facility deaths +31.9%), while the cumulative-consistent value pins it
#      near 0.60.  sd held at 0.05.
rho = trunc_norm(0.615, 0.05, 0.46, 0.80)

# a = capture probability of a death INSIDE a CTE (already an inpatient with a
#     recorded outcome).
a_cte = beta_from_mean_q90(0.97, 0.92, 0.997)

# s = capture probability of a death in the non-CTE stream
#     (alert -> burial team reaches the body -> post-mortem swab -> tested)
#   ITURI improved further; its alert base rose sharply at the end of the week.  Alerts / burials
#   carried out / bodies swabbed (INSP, npi_summary.json):
#     13 Sep 68/65/54, 14 Sep 79/61/54, 15 Sep 83/66/61, 18 Sep 104/80/69,
#     19 Sep 99/81/67  (16-17 Sep not itemised with denominators)
#     -> swab/alert 305/433 = 70.4% (66.9% at the previous anchor)
#     -> burial/alert 353/433 = 81.5% (80.6% before)
#     the alert base averaging 86.6/day against 88.7/day the week before but rising to
#     104 and 99 alerts on 18-19 Sep.
#   NORTH KIVU remains near-complete: 13 Sep 56 alerts/53 burials/51 swabs,
#     15 Sep 58/61/58 (100%), 16 Sep 56/51/56 (100%), 17 Sep 61/58/60 (98.4%, the one
#     failure at Katwa for community resistance in the Vihole health area),
#     18 Sep 53 burials with 42 of 44 bodies swabbed (95.5%)
#     -> on the four days with alert denominators, 225/231 = 97.4%.
#   Pooled across both dominant provinces on their reporting days: 530/664 = 79.8%
#     (76.1% on comparable days at the previous anchor).
#   THE PERIPHERY IS THE DRAG: Haut-Uele recorded 33 safe-burial alerts over
#     13-18 Sep but only 16 swabs (48.5%), including 14 alerts and just 4 burials on
#     17 Sep with two refusals at Tely (Isiro); a body intercepted at the PK10
#     Poko-road control point was FORCIBLY RECOVERED BY THE FAMILY before swabbing on
#     17 Sep (0% of Haut-Uele's intercepted bodies swabbed that day); Sud Ubangi
#     swabbed 1 of its 2 alerts (18 Sep); Tshopo notified five resistances of which
#     only two were broken (17 and 19 Sep).
#   Permanent Ituri losses persist: 9 bodies unswabbed at Mandima on 13 Sep for lack
#     of inputs and teams and family refusal; 10 at Fataki and Mandima on 15 Sep for
#     the same reasons; 12 of 79 (15.2%) unswabbed on 19 Sep; resistance at Bambu,
#     Komanda, Nia-Nia and Mangala.
#   -> s RAISED 0.75 -> 0.77 with the interval only slightly narrowed (0.60-0.90).
#      It is NOT raised to the death-weighted provincial average (76.6%) or beyond,
#      because the capture-recapture-style bound in the reasoning (section 3.3.1)
#      shows the burial-alert denominator is itself incomplete: Ituri's
#      community-engagement pillar notified 269 death alerts over the week from only
#      8-15 of the province's 28 health zones (29-54% reporting completeness) against
#      433 safe-burial alerts, so bodies that never generate ANY alert are invisible
#      to every ratio computed here.
s_com = beta_from_mean_q90(0.77, 0.60, 0.90)

# kappa = residual loss: the pre-detection period (the cluster dates to 1 April 2026,
# ~50 unexplained clustered deaths circulated before the 8 May notification,
# laboratory confirmation only 14-15 May; a retrospective review at Mongbwalu
# surfaced 45 previously unnotified community deaths) and deaths epidemiologically
# linked but never laboratory-confirmed and so excluded from the confirmed count.
# Nudged 0.964 -> 0.965: that fixed deficit is diluted by a cumulative death count
# 6.4% larger than at the previous anchor.
kappa = trunc_norm(0.965, 0.028, 0.86, 1.0)

R = (rho * a_cte) / ((1 - rho) * s_com)          # true non-CTE : CTE death ratio
q_gap = kappa * (a_cte + s_com * R) / (1 + R)    # current death gap
q_gap = np.clip(q_gap, 0.05, 0.999)

# ---- Case ascertainment ---------------------------------------------------------
# strand 1: CFR deconvolution (the outbreak's own signal).
p_cfr = np.clip(q_gap * pq, 0.02, 0.999)

# strand 2: surveillance funnel + external capture-recapture / back-calculation prior
#   NUDGED 0.570 -> 0.575.  The case-finding funnel improved markedly at the ring and
#   contact-elicitation stages, but the epicentre's TESTING NET NARROWED sharply and
#   transfer to care fell further, so the net movement is small.
#   BETTER:
#     * IPC ring opening around confirmed cases in Ituri ROSE 34.7% -> 79/122 = 64.8%
#       (29/41 = 70.7% on 17 Sep, 27/44 = 61.3% on 18 Sep, 23/37 = 62.0% on 19 Sep),
#       with decontamination around the rings actually opened near-complete
#       (152/154 = 98.7%, 69/72 = 95.8%, 42/48 = 87.5%).
#     * Contact elicitation improved: 32 958 contacts under follow-up on 19 Sep for
#       the 1 631 cases notified in the previous 21 days = 20.2 per case (15.9 the
#       week before) - still only ~34-50% of the 40-60 per case Africa CDC targets.
#     * National alert VERIFICATION recovered 81.7% -> 13 305/15 869 = 83.8%
#       (89.9%, 77.5%, 75.8%, 86.5%, 88.9%, 78.1%, 88.9% on 13-19 Sep).
#     * Laboratory network 25 -> 26 active laboratories, capacity >3 180 -> >4 700
#       samples/day, new capacity at Butembo via a Ugandan mobile laboratory.
#     * North Kivu's test positivity COLLAPSED 24.4% -> 133/1 095 = 12.2% while its
#       sample volume rose, and its weekly confirmations fell 269 -> 133 (-50.6%).
#     * Sud Ubangi began transmitting: alert data on 13, 15, 17 and 18 Sep and a
#       contact-follow-up denominator re-measured to 36/49 (73.5%) then 42/42 (100%).
#     * Point-of-entry reporting completeness reached 96.2% (101/105) on 19 Sep.
#   WORSE:
#     * ITURI'S TESTING NET NARROWED: 1 311 samples over the seven days (187/day
#       against ~306/day the week before, -39%) for 298 positives = 22.7% positivity,
#       up from 14.1%.  The epicentre is confirming the same number of cases from far
#       fewer tests, i.e. testing only those already very likely to be positive.
#       Case-weighted positivity across the burden provinces rose 18.2% -> 18.8%
#       (Ituri 22.7% x 63.1% + North Kivu 12.2% x 28.2% + Haut-Uele 17.8% x 5.9%).
#       National throughput was ~371 samples/day against >4 700/day of capacity.
#     * TRANSFER of validated suspected cases to a CT/CTE fell again to
#       1 145/2 391 = 47.9% (49.9% before), excluding 17 September whose published
#       "1 329 validated" is a three-fold outlier against 351-427 on every other day.
#       WHO independently reports 1 370/2 720 = 50.4% for 7-13 Sep, down from 53.2%,
#       and notes gaps along the alert-management cascade.
#     * INVESTIGATION of validated suspects slipped from 100% to 2 376/2 391 = 99.4%
#       (WHO: 2 720/2 845 = 95.6% for 7-13 Sep, down from 100%).
#     * CONTACT FOLLOW-UP is both lower and unreliable: 78.6%, 89.3%, 87.4%, 87.6%,
#       87.2%, 87.8% then 79.9% on 13-19 Sep -> pooled 188 534/220 431 = 85.5%
#       (87.6% the week before; WHO: weekly average 86.9% -> 85.6%, against its own
#       target of at least 95%); INSP's own surveillance-quality note records the
#       national denominator moving 35 158 -> 32 094 -> 29 873 -> 31 902 -> 30 541 ->
#       32 958 within six days while each report describes the rate as "stable".
#       Provincial floors on 19 Sep: Haut-Uele 73.6%, Ituri 79.2%, North Kivu 81.4%.
#     * North Kivu notified only 1 464 of its 6 x 450 = 2 700 expected community
#       alerts (54.2%), with 157/450 = 34.9% on 16 Sep, and engaged only 14.7-30.6%
#       of the 4 750 people targeted on each day.
#     * Point-of-entry yield remains ~zero: 4 alerts from 260 546 travellers (14 Sep),
#       3 from 262 535 (16 Sep), 5 from 291 557 (17 Sep), 3 from 265 594 (19 Sep);
#       transfer refused at the Dele and Bey control points.
#     * Absconding and refusal persist: the confirmed case that escaped the Tshopo
#       CTE remained at home on every day of the week; refusals of contact listing and
#       of investigation at the DHK establishment (Tshopo) and at Butembo and Biena
#       (North Kivu); a Bas-Uele patient escaped isolation on 12 Sep.
#     * A NEW FRONT: Dungu (Haut-Uele), affected 18 Sep, borders South Sudan, and
#       INSP's key messages now call for cross-border surveillance with South Sudan.
#     * Ituri's community-engagement pillar reported from only 8-15 of 28 health
#       zones (29-54%) on every day of the week.
# External benchmarks used to centre and widen this prior:
#   Polonsky JA, Bohning D, Keita M, et al. Novel use of capture-recapture methods to
#     estimate completeness of contact tracing during an Ebola outbreak, DRC 2018-2020.
#     Emerg Infect Dis 2021;27(12):3063-72 - contact tracing found 792/(792+8) = 99%
#     of case-patients with any contacts but only 207/(207+227) = 48-49% of those with
#     infected contacts (https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article).
#   Gignoux E, Idowu R, Bawo L, et al. Use of capture-recapture to estimate
#     underreporting of Ebola virus disease. Emerg Infect Dis 2015;21(12):2265-7 -
#     MOHSW 227 / ETU 99 / 25 in both => 876 (95% CI 608-1143) for Montserrado,
#     reporting ~0.26 (0.20-0.37) (https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/).
#   Dalziel BD, Scarpino SV, Hebert-Dufresne L, et al. Unreported cases in the
#     2014-2016 Ebola epidemic. PLoS Negl Trop Dis 2018;12(1):e0006161 - reporting
#     rates inferred from 6 491 community burials in four Sierra Leone districts:
#     0.68 (0.45-0.73) Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27
#     Bombali in Oct 2014, all >= 0.83 by 30 Mar 2015 as the response matured.
#   Meltzer MI, et al. MMWR Suppl 2014;63(3):1-14 - bed-occupancy correction 2.5 (0.40).
#   Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333 - the 2012
#     Isiro (Haut-Uele) BDBV outbreak: 36 confirmed + 21 probable + 5 suspect = 62
#     cases, 34 deaths, CFR 54.8%; ETC-treated confirmed 9/18 = 50.0%; community cases
#     55.9% (community probable 93.8% vs community-detected confirmed 22.2%).
p_funnel = beta_from_mean_q90(0.575, 0.31, 0.81)

W1, W2 = 0.65, 0.35
p_gap = np.exp(W1 * np.log(p_cfr) + W2 * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)                 # cases cannot beat deaths here

# ---- backfill credit: current gap -> PERMANENT undercount ------------------------
# The estimand is the undercount that will never be recovered.  Over the anchor week
# the cumulative increments equal the reported daily new counts EXACTLY on all seven
# reporting days - cases 58+87+59+71+66+73+58 = 472 = 7672-7200; deaths
# 35+35+32+28+34+37+23 = 224 = 3699-3475 - so not one retrospective addition is
# visible.  WHO's external situation report 18 independently states "572 confirmed
# cases and 284 confirmed deaths" added since report 17, which is exactly
# 7258-6686 and 3510-3226.  This is the EIGHTH consecutive week without a batch
# reconciliation (the last one, quantified by WHO for the week to 26 July, was
# 272/839 case additions = 32.4% and 174/470 death additions = 37.0%).
# Stock-flow: batch flow averaged over nine weeks ~ (272,0,0,2,2,0,0,0,0)/9 ~ 31/week;
# with a 2-3 week reconciliation lag the pending stock is ~ 62-93 against a missing
# stock of 7672/0.59 - 7672 ~ 5 330 cases => mechanical beta ~ 0.012-0.017.  beta is
# held well above that because the flow is demonstrably lumpy (the 22 July
# Ituri/North Kivu database integration moved cases 2536 -> 2905 and deaths
# 1033 -> 1269 in a single day; INSP has added retrospective cases in Tshopo and
# Haut-Uele) and because end-of-outbreak retrospective review has recovered cases in
# this very outbreak (45 unnotified community deaths at Mongbwalu).  Trimmed
# 0.075 -> 0.070 on an eighth absent week.
beta_bf = beta_from_mean_q90(0.070, 0.018, 0.20)

p_drc = p_gap + beta_bf * (1 - p_gap)
q_drc = q_gap + beta_bf * (1 - q_gap)
p_drc = np.clip(p_drc, 1e-6, 0.9999)
q_drc = np.clip(q_drc, 1e-6, 0.9999)

# ----------------------------------------------------------------------------------
# 5. Uganda (CLOSED episode - MoH declared the outbreak over on 28 July 2026)
#    n = 20 cases / 2 deaths, so the counts are modelled directly.
# ----------------------------------------------------------------------------------
# WHO external situation report 17 (data as of 6 Sep 2026) carries Uganda at 21 cases
# (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable, CFR 14.3%)
# and lists the status as ENDED, while the MoH dashboard and Africa CDC carry the
# confirmed 20 / 2 (CFR 10.0%).  WHO's report 18 (13 Sep) does not restate Uganda, so
# the anchor stays at 2026-09-06.
# w_prob = the weight that WHO's single probable case/death is a genuine BDBV
# case-and-death (the SAME draw enters both numerators - it is the same person).
w_prob = beta_from_mean_q90(0.82, 0.42, 0.99)
# further never-ascertained cases / deaths; z_c trimmed 1.28 -> 1.26 and z_d
# 0.245 -> 0.24 because the closure has lengthened to 90 days past the last confirmed
# case (21/22 June) at the anchor and 93 at forecast_date, with all 831 contacts
# through 21-day follow-up, no case under monitoring and no reintroduction signal -
# while WHO continues to assess the risk of spread to DRC's land-border neighbours as
# high, which is why z_c is trimmed rather than collapsed.
z_c = gamma_from_mean_q90(1.26, 3.50)
z_d = gamma_from_mean_q90(0.24, 0.72)
z_d = np.minimum(z_d, z_c)

p_uga = C_REP_UGA / (C_REP_UGA + w_prob + z_c)
q_uga = D_REP_UGA / (D_REP_UGA + w_prob + z_d)

# ----------------------------------------------------------------------------------
# 6. Quantiles -> coherent rows
# ----------------------------------------------------------------------------------
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def rows_for(country, anchor, metric, p):
    """One distribution for the reporting rate -> three coherent rows.

    The reporting-rate quantiles are rounded FIRST (3 dp) and the other two
    quantities are derived from those rounded values, so the published rows satisfy
    underreporting_rate = 1 - reporting_rate and underreporting_factor =
    1/reporting_rate exactly at the published precision, with the tails flipped
    because 1-x and 1/x are monotone DEcreasing in x.
    """
    lo90, lo50, med, hi50, hi90 = (round(float(v), 3) for v in np.quantile(p, QS))
    return [
        (country, anchor, metric, "reporting_rate",
         med, lo50, hi50, lo90, hi90),
        (country, anchor, metric, "underreporting_rate",
         round(1 - med, 3), round(1 - hi50, 3), round(1 - lo50, 3),
         round(1 - hi90, 3), round(1 - lo90, 3)),
        (country, anchor, metric, "underreporting_factor",
         round(1 / med, 2), round(1 / hi50, 2), round(1 / lo50, 2),
         round(1 / hi90, 2), round(1 / lo90, 2)),
    ]


ALL = []
ALL += rows_for("DRC", ANCHOR_DRC, "cases", p_drc)
ALL += rows_for("DRC", ANCHOR_DRC, "deaths", q_drc)
ALL += rows_for("Uganda", ANCHOR_UGA, "cases", p_uga)
ALL += rows_for("Uganda", ANCHOR_UGA, "deaths", q_uga)

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    for (country, anchor, metric, quantity, med, lo50, hi50, lo90, hi90) in ALL:
        fmt = (lambda v: f"{v:.3f}") if quantity != "underreporting_factor" else (lambda v: f"{v:.2f}")
        w.writerow([FORECAST_DATE, anchor, country, metric, quantity,
                    fmt(med), fmt(lo50), fmt(hi50), fmt(lo90), fmt(hi90)])

# ----------------------------------------------------------------------------------
# 7. Diagnostics + self-check
# ----------------------------------------------------------------------------------
print("=" * 82)
print(f"DRC anchor {ANCHOR_DRC}: reported {C_REP:.0f} confirmed cases / {D_REP:.0f} confirmed deaths")
print(f"  crude confirmed CFR               = {CRUDE:.4f}")
print(f"  delay-adjusted CFR (w0=.615,mu=6) = {CFR_ADJ_CENTRAL:.4f} "
      f"(effective denominator {DENOM_CENTRAL:.0f} of {C_REP:.0f} = {DENOM_CENTRAL/C_REP:.1%})")
for k, v in SENS.items():
    print(f"    sensitivity {k:16s} -> {v:.4f}")
print(f"  CFR_true (benchmark x lambda)     = {np.median(cfr_true):.4f} "
      f"(50% {np.quantile(cfr_true,.25):.3f}-{np.quantile(cfr_true,.75):.3f}; "
      f"90% {np.quantile(cfr_true,.05):.3f}-{np.quantile(cfr_true,.95):.3f})")
print(f"  p/q = min(CFR_true/CFR_adj,1)     = {np.median(pq):.4f} "
      f"(90% {np.quantile(pq,.05):.3f}-{np.quantile(pq,.95):.3f})")
print(f"  R = T_nonCTE/T_CTE                = {np.median(R):.3f}")
print(f"  q_gap (current death gap)         = {np.median(q_gap):.4f} "
      f"(50% {np.quantile(q_gap,.25):.3f}-{np.quantile(q_gap,.75):.3f}; "
      f"90% {np.quantile(q_gap,.05):.3f}-{np.quantile(q_gap,.95):.3f})")
print(f"  p_cfr  (strand 1)                 = {np.median(p_cfr):.4f}")
print(f"  p_funnel (strand 2)               = {np.median(p_funnel):.4f}")
print(f"  p_gap  (current case gap)         = {np.median(p_gap):.4f} "
      f"(50% {np.quantile(p_gap,.25):.3f}-{np.quantile(p_gap,.75):.3f}; "
      f"90% {np.quantile(p_gap,.05):.3f}-{np.quantile(p_gap,.95):.3f})")
print(f"  beta (backfill credit)            = median {np.median(beta_bf):.4f}")
print(f"  -> p_DRC = {np.median(p_drc):.4f}   q_DRC = {np.median(q_drc):.4f}")
print(f"  current-gap factors: cases {1/np.median(p_gap):.3f}x  deaths {1/np.median(q_gap):.3f}x")
print(f"  published factors  : cases {1/np.median(p_drc):.3f}x  deaths {1/np.median(q_drc):.3f}x")

true_c = C_REP / p_drc
true_d = D_REP / q_drc
print(f"  implied true cases  ~ {np.median(true_c):.0f} "
      f"(90% {np.quantile(true_c,.05):.0f}-{np.quantile(true_c,.95):.0f}) "
      f"-> {np.median(true_c)-C_REP:.0f} never captured")
print(f"  implied true deaths ~ {np.median(true_d):.0f} "
      f"(90% {np.quantile(true_d,.05):.0f}-{np.quantile(true_d,.95):.0f}) "
      f"-> {np.median(true_d)-D_REP:.0f} never captured")
cfr_corr = true_d / true_c
print(f"  implied corrected CFR = {np.median(cfr_corr):.4f} "
      f"(90% {np.quantile(cfr_corr,.05):.3f}-{np.quantile(cfr_corr,.95):.3f})")

# --- capture-recapture-style bound on the burial-alert denominator (section 3.3.1) --
# Ituri, 13-19 Sep: stream A = 433 safe-burial alerts (SDB pillar);
#                   stream B = 269 death alerts notified by the community-engagement
#                   pillar, reported from only 8-15 of the province's 28 health zones.
# Chapman: N_hat = (A+1)(B+1)/(m+1) - 1 for overlap m.  m is not published, so the
# estimator is reported as a BOUND over plausible m - it is a sensitivity, not an
# estimate, and it is why s is not raised to Ituri's observed 70.4% swab/alert ratio.
A_ALERTS, B_ALERTS, SWABS = 433, 269, 305
print("  Ituri capture-recapture bound (Chapman, overlap m unpublished):")
for m in (269, 240, 200, 150):
    nhat = (A_ALERTS + 1) * (B_ALERTS + 1) / (m + 1) - 1
    print(f"    m={m:3d} -> N_hat={nhat:6.0f} deaths signalled, swab coverage "
          f"{SWABS/nhat:.1%}")

print(f"Uganda anchor {ANCHOR_UGA}: reported {C_REP_UGA:.0f} confirmed cases / {D_REP_UGA:.0f} confirmed deaths")
print(f"  p_UGA = {np.median(p_uga):.4f}  q_UGA = {np.median(q_uga):.4f}")
print(f"  implied true cases ~ {np.median(C_REP_UGA/p_uga):.2f}, "
      f"true deaths ~ {np.median(D_REP_UGA/q_uga):.2f}")

print("=" * 82)
print("SELF-CHECK")
rows = list(csv.DictReader(open(OUT_CSV)))
ok = True
assert len(rows) == 12, len(rows)
hdr = open(OUT_CSV).readline().strip()
exp = "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90"
print(f"  header matches spec: {hdr == exp}")
ok &= hdr == exp
for r in rows:
    v = {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
    asc = v["lo90"] <= v["lo50"] <= v["median"] <= v["hi50"] <= v["hi90"] + 1e-12
    if not asc:
        print("  ORDER FAIL", r)
    ok &= asc
    if r["quantity"] == "reporting_rate":
        rng_ok = all(0 < x <= 1 for x in v.values())
    elif r["quantity"] == "underreporting_rate":
        rng_ok = all(0 <= x < 1 for x in v.values())
    else:
        rng_ok = all(x >= 1 for x in v.values())
    if not rng_ok:
        print("  RANGE FAIL", r)
    ok &= rng_ok
print(f"  ordering + ranges on all 12 rows: {ok}")

by = {}
for r in rows:
    by[(r["country"], r["metric"], r["quantity"])] = {
        k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
coh = True
for (c, m) in [("DRC", "cases"), ("DRC", "deaths"), ("Uganda", "cases"), ("Uganda", "deaths")]:
    RR = by[(c, m, "reporting_rate")]
    UR = by[(c, m, "underreporting_rate")]
    UF = by[(c, m, "underreporting_factor")]
    for aq, bq in [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                   ("lo90", "hi90"), ("hi90", "lo90")]:
        d1 = abs((1 - RR[aq]) - UR[bq])
        d2 = abs((1 / RR[aq]) - UF[bq])
        if d1 > 0.0015 or d2 > 0.006:
            print(f"  COHERENCE FAIL {c}/{m} {aq}->{bq}: {d1:.5f} {d2:.5f}")
            coh = False
print(f"  cross-quantity coherence (1-p and 1/p, tails flipped): {coh}")
print(f"  rows per country: DRC={sum(1 for r in rows if r['country']=='DRC')}, "
      f"Uganda={sum(1 for r in rows if r['country']=='Uganda')}")
print(f"  no reporting_rate == 1.0: "
      f"{all(float(r['median']) < 1.0 for r in rows if r['quantity']=='reporting_rate')}")
print(f"  one anchor per country: DRC={ {r['anchor_date'] for r in rows if r['country']=='DRC'} }, "
      f"Uganda={ {r['anchor_date'] for r in rows if r['country']=='Uganda'} }")
print(f"  no horizon / days_from_anchor column: "
      f"{'horizon' not in hdr and 'days_from_anchor' not in hdr}")
print(f"  cases vs deaths differ (DRC): {abs(np.median(p_drc)-np.median(q_drc)):.3f}")
print(f"  cases vs deaths differ (UGA): {abs(np.median(p_uga)-np.median(q_uga)):.3f}")
print(f"  written -> {OUT_CSV}")
