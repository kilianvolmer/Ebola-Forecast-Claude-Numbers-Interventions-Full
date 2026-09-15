#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak (DRC; Uganda)
# forecast_date 2026-09-15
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
# inline; both the Nishiura-type denominator correction and the Izudi & Bajunirwe
# BDBV benchmark were re-read off source this run (see reasoning/2026-09-15_*.md).
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

FORECAST_DATE = "2026-09-15"
ANCHOR_DRC = "2026-09-12"     # INSP SitRep N deg 121, reporting day 12 September 2026
ANCHOR_UGA = "2026-09-06"     # WHO ext. sitrep 17 (data as of 6 Sep): totals restated
OUT_CSV = "forecasts/underreporting/2026-09-15_full.csv"

N = 600_000
rng = np.random.default_rng(20260915)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# DRC, INSP SitRep N deg 121 for the reporting day 12 September 2026:
# spread_summary.json gives "87 new confirmed cases nationally, including 28 community
# deaths confirmed by post-mortem swab, together with 10 confirmed intra-CTE deaths,
# bringing the national cumulative total to 7,200 confirmed cases and 3,475 confirmed
# deaths (case fatality 48.3%)".  The 2026-09-12 row of
# data/processed/DRC_numerical_data_daily.csv carries exactly 7200 / 3475 in the
# correct columns, and the metadata JSON's `insp_fallback` block gives the provenance
# (report_number 121, https://insp.cd/sitrep-n121-mvebdb-12-09-2026/,
# SitRep_MVEBDB_121_12_09_2026.pdf) with cases and deaths among `grid_indicators_found`.
C_REP = 7200.0
D_REP = 3475.0

# Uganda: 20 confirmed cases / 2 confirmed deaths (MoH dashboard in
# data/processed/uganda/numerical_data_uganda_numerical_values.csv; restated by WHO
# external situation report 17, data as of 6 September 2026, which lists Uganda's
# status as ENDED with "no new confirmed case and no new confirmed death in the last
# seven days and cumulative totals unchanged at 20 confirmed cases and 2 confirmed
# deaths plus 1 probable case and 1 probable death (21 cases, 3 deaths, case fatality
# 14.3%)").  The probable is a case-definition difference, not a count conflict - see
# section 5 and reasoning section 5.
C_REP_UGA, D_REP_UGA = 20.0, 2.0

# ----------------------------------------------------------------------------------
# 2. Reconciled DRC daily series -> delay-adjusted CFR
#
# The anchor week needs NO corrections: the rows for 6-12 September carry
# 6686/3226, 6757/3267, 6843/3310, 6942/3349, 7022/3398, 7113/3437 and 7200/3475,
# matching WHO external situation report 17 (data as of 6 Sep) and INSP sitreps
# n deg 116-121 exactly, and the whole series is monotone in both cumulatives.
# `parser_preferred_dates` in the metadata JSON still resolves the two known
# GitHub/INSP same-date conflicts (2026-08-08 and 2026-08-25) in favour of the INSP
# PDF parser, so only ONE override remains: 2026-08-05 has blank case/death cells.
# ----------------------------------------------------------------------------------

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# (date -> (cumulative confirmed cases, cumulative confirmed deaths))
OVERRIDES = {
    # blank case/death cells in the CSV row; SitRep n deg 083 for the reporting day
    # 5 August 2026 gives 4 053 cumulative cases / 1 850 deaths (CFR 45.7%)
    "2026-08-05": (4053.0, 1850.0),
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
    # enforce monotone cumulatives (defensive; the reconciled series already is)
    cc = kk = 0.0
    for d in dates:
        c, k = series[d]
        cc, kk = max(cc, c), max(kk, k)
        series[d] = (cc, kk)
    return dates, series


DATES, SERIES = load_drc_series()
assert SERIES[ANCHOR_DRC] == (C_REP, D_REP), SERIES[ANCHOR_DRC]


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

    Because most confirmed deaths in this outbreak are community deaths confirmed by
    POST-MORTEM SWAB - case and death notified on the same day - F is a mixture:
    mass w0 at lag 0 plus (1 - w0) on a Gamma(mean mu, sd 4 d).

    Method source (re-read off source this run): Nishiura H, Klinkenberg D, Roberts M,
    Heesterbeek JAP. Early epidemiological assessment of the virulence of emerging
    infectious diseases: a case study of an influenza pandemic. PLoS ONE
    2009;4(8):e6852 (PMID 19718434); implemented as cfr_static() in the
    epiverse-trace `cfr` package, whose vignette states the denominator correction
    u_t = sum_{i<=t} sum_j c_{i-j} f_j / sum_i c_i and cites Nishiura 2009
    (https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html;
    formula and citation both re-read this run).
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
CFR_ADJ_CENTRAL, DENOM_CENTRAL = cfr_delay_adjusted(INC, D_REP, w0=0.625, mu=6.0)
SENS = {
    "w0=0.76, mu=4": cfr_delay_adjusted(INC, D_REP, 0.76, 4.0)[0],
    "w0=0.625, mu=6": CFR_ADJ_CENTRAL,
    "w0=0.47, mu=9": cfr_delay_adjusted(INC, D_REP, 0.47, 9.0)[0],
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
# 4. DRC parameters (anchor week = INSP reporting days 6 - 12 September 2026)
# ----------------------------------------------------------------------------------

cfr_adj = trunc_norm(CFR_ADJ_CENTRAL, 0.025, 0.42, 0.60)

# ---- Expected ("true") CFR benchmark -------------------------------------------
# BENCHMARK: pooled case fatality rate for BUNDIBUGYO virus = 32.8% (95% CI 25.8-40.2),
# meta-analysis of 42 Ebola outbreaks in 16 countries, 1976-2022 (all species pooled
# 60.6% [51.6-69.4]; Zaire 66.6% [55.9-76.8]; Sudan 48.5% [38.6-58.4]; Tai Forest
# 0% [0.0-97.5]).
#   Izudi J, Bajunirwe F. Case fatality rate for Ebola disease, 1976-2022: a
#   meta-analysis of global data. J Infect Public Health 2024;17(1):25-34,
#   doi:10.1016/j.jiph.2023.10.020, PMID 37992431.  (Values re-verified this run.)
# Severity uplift lambda for the present setting (see reasoning section 3.2):
# HELD at 1.14 for a fourth week - this week's large capacity gain and its equally
# large compositional loss cancel.
#   Adverse: North Kivu's over-saturation deepened every day of the anchor week,
#     115.5% (7 Sep) -> 130.5% -> 132.2% -> 141.4% -> 139.0% -> 150.0% (342 patients
#     for 220 beds, 12 Sep) with NO bed at all free at Butembo and Katwa and three
#     ambulance calls unhonoured, and 49% of its patients cared for outside Ebola
#     treatment centres on 11-12 Sep (40% on 7 Sep); North Kivu took 269 of the
#     week's 596 confirmations (45.1%, against 32.5% the week before) and its CFR is
#     61.9% against Ituri's 45.6%; Haut-Uele's Pawa CTE still lacks hygiene
#     installations and Isiro still lacks space, water and permanent electricity;
#     Bas-Uele still has no CTE/CT and no ambulance (a confirmed case was being cared
#     for at the Ganga general referral hospital); Tshopo still lacks safe blood and
#     has a limited technical platform; 30 patients were in critical condition on
#     8-9 Sep; infection-prevention inputs were out of stock at Mandima and Nizi and
#     safe-burial inputs were short in Ituri.
#   Favourable: national case-management capacity is no longer the binding constraint
#     - WHO reports 49 treatment centres/units with 1 366 active beds at 62.0%
#     occupancy on 6 Sep (1 898 beds expected by mid-September, 3 000 by end-October);
#     Ituri ran at 43-48% occupancy every day of the week against saturation the week
#     before; WHO records confirmed deaths INSIDE treatment facilities falling
#     99 -> 69 (-30.3%); cumulative recoveries reached 1 563 (WHO, 6 Sep) and 1 671
#     (in-repo CSV, 10 Sep); North Kivu's cumulative CFR eased 65.9% -> 61.9%; hot
#     meals reached 433 of 457 Ituri inpatients (95%) on 7 Sep.
cfr_bench = trunc_norm(0.328, 0.0367, 0.15, 0.60)      # 0.0367 = (0.402-0.258)/3.92
lam = trunc_norm(1.14, 0.12, 0.85, 1.60)
cfr_true = np.clip(cfr_bench * lam, 0.12, 0.85)

# CFR deconvolution identity:  CFR_true = CFR_obs_adj * (p/q)  =>  p/q = CFR_true/CFR_adj
# Capped at 1: a death must first be a case, and post-mortem swabbing is the principal
# death-capture route, so cases cannot be better ascertained than deaths here.
pq = np.minimum(cfr_true / cfr_adj, 1.0)

# ---- Death ascertainment, bottom-up --------------------------------------------
# rho = non-CTE (community / non-designated facility) share of REPORTED confirmed deaths
#   anchor week, INSP daily community vs intra-CTE split (spread_summary.json,
#   sitreps n deg 116-121; 6 Sep / n deg 115 is not itemised in the repository):
#     7 Sep 31/10, 8 Sep 19/24, 9 Sep 29/10, 10 Sep 31/18, 11 Sep 32/7, 12 Sep 28/10
#     -> 170/249 = 68.3%  (76.0% at the previous anchor: the flow FELL this week)
#   pooled over all itemised days 3 Aug - 12 Sep: 1 041/1 606 = 64.8% (64.2% before)
#   cumulative-consistent: (0.554*1707 + 0.648*(3475-1707))/3475 = 0.602 (0.595 before)
#   WHO, week 31 Aug - 6 Sep: confirmed deaths in treatment facilities fell 99 -> 69
#     of 276 new confirmed deaths, so WHO's own implied community share is
#     (276-69)/276 = 75.0%, and WHO describes "a sharp rise in community deaths".
#   -> LAST WEEK'S WHO/INSP DIVERGENCE HAS CLOSED AND REVERSED SIGN: WHO's implied
#      75.0% now sits ABOVE INSP's 68.3% flow instead of 5-7 points below it, so the
#      two authorities now bracket rather than contradict each other.  rho is nudged
#      0.620 -> 0.625 (the cumulative composition keeps drifting towards the
#      community channel as the stock grows) and its sd NARROWED 0.055 -> 0.05
#      because the source disagreement that justified the widening is gone.
rho = trunc_norm(0.625, 0.05, 0.47, 0.80)

# a = capture probability of a death INSIDE a CTE (already an inpatient with a
#     recorded outcome).
a_cte = beta_from_mean_q90(0.97, 0.92, 0.997)

# s = capture probability of a death in the non-CTE stream
#     (alert -> burial team reaches the body -> post-mortem swab -> tested)
#   ITURI RECOVERED STRONGLY from last week's collapse.  Death alerts / safe and
#   dignified burials / bodies swabbed, 7-12 Sep: 92/79/67, 75/62/51, 96/77/65,
#   95/71/54, 82/66/56, 92/74/63 -> swab/alert 356/532 = 66.9% (58.6% at the previous
#   anchor) and burial/alert 429/532 = 80.6% (71.4% before).
#   NORTH KIVU stayed very high but slipped: 40/40/40 (9 Sep), 54/46/51 (10 Sep),
#   48/47/44 (11 Sep), 61/56/59 (12 Sep) -> 194/203 = 95.6% (99.2% before), the
#   failures at Kalunguta and Vuhovi.
#   Days on which both dominant provinces reported alert denominators (9-12 Sep):
#   432/568 = 76.1% combined (72.0% at the previous anchor).
#   Haut-Uele swabbed every body it was alerted to on 7, 10, 11 and 12 Sep (100%);
#   Bas-Uele swabbed its single 11 Sep alert.
#   Residual losses are real and permanent: 14 bodies left unswabbed at Fataki and
#   Mandima on 10 Sep and nine failed burials on 12 Sep FOR WANT OF TEAMS AND INPUTS
#   (the cause has shifted from pure community resistance to logistics, but a body
#   buried unswabbed is never confirmed either way); resistance around safe burials
#   at Bunia, Nizi, Nia-Nia, Aru, Nyankunde, Mambasa, Rwampara, Bambu and Komanda;
#   two of five planned Isiro burials blocked by resistance on 8 Sep; Tshopo carried
#   out no burial at all on 9 Sep and could not swab two bodies; and at the Ituri
#   points of control on 12 Sep three of five intercepted bodies passed with no swab
#   document (40% swabbed or secured in Ituri, 50% nationally).
#   -> s raised 0.72 -> 0.75 and the interval narrowed slightly, because the two
#      dominant provinces' 40-point disagreement has closed to 29 points and the
#      burden-weighted combined ratio improved.
s_com = beta_from_mean_q90(0.75, 0.57, 0.89)

# kappa = residual loss: the pre-detection period (the cluster dates to 1 April 2026,
# ~50 unexplained clustered deaths circulated before the 8 May notification,
# laboratory confirmation only 14-15 May; a retrospective review at Mongbwalu
# surfaced 45 previously unnotified community deaths) and deaths epidemiologically
# linked but never laboratory-confirmed and so excluded from the confirmed count.
# Nudged 0.963 -> 0.964: that fixed deficit is diluted by a cumulative death count
# 9.4% larger than at the previous anchor.
kappa = trunc_norm(0.964, 0.028, 0.86, 1.0)

R = (rho * a_cte) / ((1 - rho) * s_com)          # true non-CTE : CTE death ratio
q_gap = kappa * (a_cte + s_com * R) / (1 + R)    # current death gap
q_gap = np.clip(q_gap, 0.05, 0.999)

# ---- Case ascertainment ---------------------------------------------------------
# strand 1: CFR deconvolution (the outbreak's own signal).  WHO endorses the
# direction: it reads the divergence between rising deaths and falling reported cases
# as possibly reflecting "where fatal infections are more consistently ascertained
# than non-fatal ones", and on 6 Sep notes that deaths inside treatment facilities
# fell 30.3% while community deaths rose sharply and that "increasing bed capacity
# alone may be insufficient" without early detection and rapid referral.
p_cfr = np.clip(q_gap * pq, 0.02, 0.999)

# strand 2: surveillance funnel + external capture-recapture / back-calculation prior
#   TRIMMED 0.58 -> 0.57: the funnel's FRONT end improved but its BACK end - the part
#   that actually converts a signal into a confirmed case - deteriorated, and a
#   seventh province entered the outbreak transmitting no surveillance data at all.
#   WORSE: national alert VERIFICATION fell to 9 600/11 744 = 81.7% (90.1% the week
#     before), with only 64.9% (1 389 of 2 140) verified on 8 September; TRANSFER of
#     validated suspected cases to a CT/CTE fell below half for the first time,
#     1 181/2 369 = 49.9% (53.9% before; WHO independently reports 1 319/2 480 =
#     53.2% for 31 Aug - 6 Sep and calls the gap "substantial"); IPC ring opening
#     around confirmed cases in Ituri fell to 103/297 = 34.7% (39.9% before), 30.1%
#     on 10 Sep; NORTH KIVU TEST POSITIVITY ROSE AGAIN to 143/586 = 24.4% (18.1%)
#     while the province took 45.1% of the week's cases, so the case-weighted
#     positivity across the three burden provinces rose 17.6% -> 18.2%; North Kivu
#     notified only 174-241 of its 450 expected community alerts on 11-12 Sep
#     (38.6%, 53.5%) and its community-engagement actors have been unpaid for more
#     than three months with "refusals, resistance and sometimes violent community
#     incidents multiplying"; SUD UBANGI became the 7th affected province (Bulu
#     health zone, 10 Sep, the index case itself a community death confirmed by
#     post-mortem swab) and carries every alert indicator as "not available"; South
#     Kivu transmitted nothing on 10 Sep; point-of-entry screening detected 1 alert
#     among 180 107 travellers on 10 Sep and 4 among 270 138 on 9 Sep; confirmed
#     cases absconded at Masereka (North Kivu) and from the Tshopo CTE and remained
#     at home, and another patient escaped on 12 Sep.
#   BETTER: every validated suspected case was investigated on all six days (100%);
#     Ituri's test positivity fell 17.3% -> 173/1 223 = 14.1% and the three-province
#     pooled positivity 17.6% -> 333/2 088 = 15.9%; national contact follow-up
#     averaged ~87.6% over the week (WHO: 21 120 of 24 312 = 86.9% for 31 Aug - 6 Sep
#     against 84.6% for 25-30 Aug); contacts under follow-up per case notified in the
#     previous 21 days rose 14.4 -> 26 816/1 686 = 15.9; point-of-entry reporting
#     completeness climbed through the week to 90.6% (106 of 117) on 12 Sep; the
#     laboratory network reached 25 active laboratories with >3 180 samples/day and
#     Haut-Uele analysed 236 samples in a single day (10 Sep, 2.5% positivity).
#   Contact elicitation remains the binding gap at 15.9 per case against the 40-60
#     Africa CDC targets (27-40% of target).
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
#     55.9% (community probable 93.8% vs community-detected confirmed 22.2%) - how a
#     case is detected drives its apparent CFR far more than the virus does.
p_funnel = beta_from_mean_q90(0.57, 0.30, 0.81)

W1, W2 = 0.65, 0.35
p_gap = np.exp(W1 * np.log(p_cfr) + W2 * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)                 # cases cannot beat deaths here

# ---- backfill credit: current gap -> PERMANENT undercount ------------------------
# The estimand is the undercount that will never be recovered.  Over the anchor week
# the cumulative increments equal the reported daily new counts EXACTLY on every one
# of the six itemised days - cases 71+86+99+80+91+87 = 514 = 7200-6686; deaths
# 41+43+39+49+39+38 = 249 = 3475-3226 - so not one retrospective addition is visible.
# This is the SEVENTH consecutive week without a batch reconciliation (WHO quantified
# the last one for the week to 26 July: 272/839 case additions and 174/470 death
# additions, 32.4% and 37.0%).  WHO's 6 September report still cautions that trends
# should be read "cautiously given reporting delays and retrospective data
# reconciliation", but quantifies no batch.
# Stock-flow: batch flow averaged over eight weeks ~ (272,0,0,2,2,0,0,0)/8 ~ 35/week;
# with a 2-3 week reconciliation lag the pending stock is ~ 70-105 against a missing
# stock of 7200/0.56 - 7200 ~ 5 660 => mechanical beta ~ 0.012-0.019.  beta is held
# well above that because the flow is demonstrably lumpy (the 22 July Ituri/North Kivu
# database integration moved cases 2536 -> 2905 and deaths 1033 -> 1269 in a single
# day; INSP added a retrospective Haut-Uele case on 22 August) and because
# end-of-outbreak retrospective review has recovered cases in this very outbreak
# (45 unnotified community deaths at Mongbwalu).  Trimmed 0.08 -> 0.075 on a seventh
# absent week.
beta_bf = beta_from_mean_q90(0.075, 0.019, 0.21)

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
# confirmed 20 / 2 (CFR 10.0%).
# w_prob = the weight that WHO's single probable case/death is a genuine BDBV
# case-and-death (the SAME draw enters both numerators - it is the same person).
w_prob = beta_from_mean_q90(0.82, 0.42, 0.99)
# further never-ascertained cases / deaths; z_c trimmed 1.30 -> 1.28 and z_d
# 0.25 -> 0.245 because the closure has lengthened to 77 days past the last confirmed
# case (21/22 June) at the anchor, 86 at forecast_date, with all contacts through
# 21-day follow-up, no case under monitoring and no reintroduction signal.
z_c = gamma_from_mean_q90(1.28, 3.55)
z_d = gamma_from_mean_q90(0.245, 0.73)
z_d = np.minimum(z_d, z_c)

p_uga = C_REP_UGA / (C_REP_UGA + w_prob + z_c)
q_uga = D_REP_UGA / (D_REP_UGA + w_prob + z_d)

# ----------------------------------------------------------------------------------
# 6. Quantiles -> coherent rows
# ----------------------------------------------------------------------------------
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def rows_for(country, anchor, metric, p):
    lo90, lo50, med, hi50, hi90 = np.quantile(p, QS)
    return [
        (country, anchor, metric, "reporting_rate",
         round(med, 3), round(lo50, 3), round(hi50, 3), round(lo90, 3), round(hi90, 3)),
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
print(f"  delay-adjusted CFR (w0=.625,mu=6) = {CFR_ADJ_CENTRAL:.4f} "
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
