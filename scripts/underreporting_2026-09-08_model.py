#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak (DRC; Uganda)
# forecast_date 2026-09-08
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
# inline; all were re-read off source this run (see reasoning/2026-09-08_*.md).
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

FORECAST_DATE = "2026-09-08"
ANCHOR_DRC = "2026-09-05"     # INSP SitRep N deg 114, reporting day 5 September 2026
ANCHOR_UGA = "2026-08-23"     # WHO ext. sitrep 15 (data as of 23 Aug): totals restated
OUT_CSV = "forecasts/underreporting/2026-09-08_full.csv"

N = 600_000
rng = np.random.default_rng(20260908)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# DRC, INSP SitRep N deg 114 for the reporting day 5 September 2026: spread_summary.json
# gives "the national cumulative reaches 6,604 confirmed cases and 3,175 confirmed
# deaths (case fatality 48.1%)"; the 2026-09-05 row of
# data/processed/DRC_numerical_data_daily.csv carries exactly 6604 / 3175 in the
# correct columns, and the metadata JSON's `insp_fallback` block gives the provenance
# (report_number 114, https://insp.cd/sitrep-n114-mvebdb-06-09-2026/,
# SitRep_MVEBDB_114_05_09_2026.pdf) with cases and deaths among `grid_indicators_found`.
C_REP = 6604.0
D_REP = 3175.0

# Uganda: 20 confirmed cases / 2 confirmed deaths (MoH dashboard in
# data/processed/uganda/numerical_data_uganda_numerical_values.csv; restated by WHO
# external situation report 15, data as of 23 August 2026 - 38 consecutive days
# without a confirmed case).  WHO additionally carries 1 probable case = 1 probable
# death (21 cases / 3 deaths, CFR 14.3%) - a case-definition difference, section 5.
C_REP_UGA, D_REP_UGA = 20.0, 2.0

# ----------------------------------------------------------------------------------
# 2. Reconciled DRC daily series -> delay-adjusted CFR
#
# NEW THIS RUN: the upstream sync (commit 68bbc95) repaired every column shift the
# 2026-08-25 and 2026-09-01 runs had to override by hand, and resolved the 25 August
# GitHub-vs-INSP death conflict in favour of the INSP PDF parser value 2744 - exactly
# as the 2026-09-01 reasoning argued.  The metadata JSON records this in
# `parser_preferred_dates` / `insp_parser_preferred_overrides`
# ("2026-08-25": deaths github 2755 vs parser 2744 -> parser_preferred_override).
# Only ONE override therefore remains: 2026-08-05 has blank case/death cells.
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
CFR_ADJ_CENTRAL, DENOM_CENTRAL = cfr_delay_adjusted(INC, D_REP, w0=0.62, mu=6.0)
SENS = {
    "w0=0.76, mu=4": cfr_delay_adjusted(INC, D_REP, 0.76, 4.0)[0],
    "w0=0.62, mu=6": CFR_ADJ_CENTRAL,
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
# 4. DRC parameters (anchor week = INSP reporting days 31 Aug - 5 Sep 2026)
# ----------------------------------------------------------------------------------

cfr_adj = trunc_norm(CFR_ADJ_CENTRAL, 0.025, 0.42, 0.60)

# ---- Expected ("true") CFR benchmark -------------------------------------------
# BENCHMARK: pooled case fatality rate for BUNDIBUGYO virus = 32.8% (95% CI 25.8-40.2),
# meta-analysis of 42 Ebola outbreaks in 16 countries, 1976-2022 (all species pooled
# 60.6% [51.6-69.4]; Zaire 66.6%; Sudan 48.5%; Tai Forest 0%).
#   Izudi J, Bajunirwe F. Case fatality rate for Ebola disease, 1976-2022: a
#   meta-analysis of global data. J Infect Public Health 2024;17(1):25-34,
#   doi:10.1016/j.jiph.2023.10.020, PMID 37992431.  (Values re-read this run.)
# Severity uplift lambda for the present setting (see reasoning section 3.2):
# HELD at 1.14.  Adverse: North Kivu's CT/CTE stayed over-saturated all week
# (118.6% on 2 Sep, 102.7%, 107.7%, 115.0% on 5 Sep) with 51.7% of its patients in
# non-standards-compliant facilities on 3 Sep and its population threatening to burn
# the Katwa CTE under construction; Bas-Uele still has neither a standards-compliant
# CTE/CT nor an ambulance; Haut-Uele still has no standardised CTE across its six
# affected health zones; safe blood was unavailable in Tshopo for six days; 39
# patients were in critical condition on 5 Sep; and incidence shifted further towards
# North Kivu (32.5% of the week's confirmations in the province whose CFR is 65.9%).
# Favourable: food support in Ituri rose to 469/485 = 96.7% of inpatients (93% on
# 4 Sep, against 19-77 patients with no food at all in mid-August, which had driven
# absconding); cumulative recoveries reached 1 548 with 32 patients declared cured on
# 5 Sep alone; both dominant provinces' CFRs eased (Ituri 45.3 -> 45.0%, North Kivu
# 67.7 -> 65.9%); ERVEBO frontline vaccination expanded (1 834 people by 3 Sep) though
# WHO states it should NOT be used programmatically for Bundibugyo virus.
cfr_bench = trunc_norm(0.328, 0.0367, 0.15, 0.60)      # 0.0367 = (0.402-0.258)/3.92
lam = trunc_norm(1.14, 0.12, 0.85, 1.60)
cfr_true = np.clip(cfr_bench * lam, 0.12, 0.85)

# CFR deconvolution identity:  CFR_true = CFR_obs_adj * (p/q)  =>  p/q = CFR_true/CFR_adj
# Capped at 1: a death must first be a case, and post-mortem swabbing is the principal
# death-capture route, so cases cannot be better ascertained than deaths here.
pq = np.minimum(cfr_true / cfr_adj, 1.0)

# ---- Death ascertainment, bottom-up --------------------------------------------
# rho = non-CTE (community / non-designated facility) share of REPORTED confirmed deaths
#   anchor week 31 Aug - 5 Sep (INSP daily community vs intra-CTE split, via
#   spread_summary.json; corroborated day by day by Africa CDC in context_summary.json):
#     43/14, 25/7, 24/9, 17/6, 30/9, 32/9  ->  171/225 = 76.0%
#     (63.3% at the previous anchor - the week's single largest adverse movement)
#   pooled over all itemised days 3 Aug - 5 Sep: 871/1357 = 64.2%
#   WHO week to 23 Aug: 56.6% community vs 43.4% in Ebola treatment facilities
#   WHO cumulative to 2 Aug: 55.4%
#   cumulative-consistent: (0.554*1707 + 0.642*(3175-1707))/3175 = 0.595
#   -> centred at 0.62, between the cumulative-consistent 0.595 and the 76.0% flow,
#      with sd widened 0.05 -> 0.055 because WHO's weekly share now runs ~5-7 points
#      BELOW INSP's daily itemisation on overlapping dates.
rho = trunc_norm(0.62, 0.055, 0.47, 0.80)

# a = capture probability of a death INSIDE a CTE (already an inpatient with a
#     recorded outcome).  The 366 Ituri treatment-centre deaths carried as "to be
#     allocated" by health zone on 5 Sep (354 on 3 Sep, 361 on 4 Sep) are INSIDE the
#     national total; only their geographic attribution is pending, so they are not
#     an undercount.
a_cte = beta_from_mean_q90(0.97, 0.92, 0.997)

# s = capture probability of a death in the non-CTE stream
#     (alert -> burial team reaches the body -> post-mortem swab -> tested)
#   Ituri swab/alert, anchor week (31 Aug - 5 Sep): 61/93, 65/126, 56/91, 48/83,
#       52/80, 56/104 = 338/577 = 58.6%  (70.6% at the previous anchor); safe and
#       dignified burials 412/577 = 71.4% (84.5% before).
#   The driver is explicit and permanent: 108 of those 577 alerted bodies (18.7%)
#       could not be swabbed BECAUSE OF COMMUNITY RESISTANCE - 9, 42, 11, 9, 7 and 30
#       on the six days, the 42 on 1 Sep and the 30 on 5 Sep being the worst days of
#       the outbreak.  A body buried unswabbed is never confirmed.
#   North Kivu, by contrast, still swabs essentially every body it is alerted to:
#       45/46 (3 Sep, the one failure community resistance at Mataba), 44/44 (4 Sep)
#       and 43/43 (5 Sep) = 132/133 = 99.2% - but with 21 then 16 files carried over.
#   Days on which both provinces reported alerts (3-5 Sep): 288/400 = 72.0%
#       (77.4% at the previous anchor).
#   Other losses: Tshopo's single burial alert (Kabondo, 5 Sep) blocked by resistance;
#       bodies removed by the community from the Ndindi morgue (Beni) and exposed at
#       the Rwahwa cemetery (Katwa) on 5 Sep with security alerted late; a Kalunguta
#       response team assaulted at Mataba (3 Sep).
#   -> lowered 0.75 -> 0.72 and widened, because the two dominant provinces now
#      disagree by 40 points.
s_com = beta_from_mean_q90(0.72, 0.53, 0.88)

# kappa = residual loss: the pre-detection period (cluster dates to 1 April 2026,
# ~50 unexplained clustered deaths before the 8 May notification, laboratory
# confirmation only 14-15 May; a retrospective review at Mongbwalu surfaced 45
# previously unnotified community deaths) and deaths epidemiologically linked but
# never laboratory-confirmed and so excluded from the confirmed count.  Nudged
# 0.962 -> 0.963 because that fixed deficit is diluted by a 7.6% larger cumulative.
kappa = trunc_norm(0.963, 0.028, 0.86, 1.0)

R = (rho * a_cte) / ((1 - rho) * s_com)          # true non-CTE : CTE death ratio
q_gap = kappa * (a_cte + s_com * R) / (1 + R)    # current death gap
q_gap = np.clip(q_gap, 0.05, 0.999)

# ---- Case ascertainment ---------------------------------------------------------
# strand 1: CFR deconvolution (outbreak's own signal).  WHO endorses the direction
# explicitly on 23 Aug: "where fatal infections are more consistently ascertained
# than non-fatal ones, a reduction in reported cases without a corresponding
# reduction in deaths - as in Bunia, where deaths rose 29.8% while reported cases
# fell 6.6% - may reflect differences in case ascertainment".
p_cfr = np.clip(q_gap * pq, 0.02, 0.999)

# strand 2: surveillance funnel + external capture-recapture / back-calculation prior
#   HELD at 0.58 - the funnel's front end improved and its back end did not.
#   BETTER: national alert verification 11109/12324 = 90.1% (85.6% the week before);
#     every validated suspected case investigated on all six days (2265/2265 = 100%);
#     the daily national contact-follow-up rate stayed above the 85% threshold every
#     day (88.0, 89.0, 86.5, 88.5, 86.0, 85.7%) against 80.9-87.3% before; household
#     decontamination in Ituri 637/678 = 94.0% (82.9%); Ituri food support 96.7%.
#   WORSE: IPC ring opening around confirmed cases in Ituri fell to 103/258 = 39.9%
#     (49.4%), reaching only 29-33% on 2, 4 and 5 Sep; only 1220/2265 = 53.9% of
#     validated suspected cases reached a CT/CTE (53.7%); NORTH KIVU TEST POSITIVITY
#     DOUBLED, 164/905 = 18.1% against 9.3%, while the province took 32.5% of the
#     week's confirmations, so national positivity rose 14.5% -> ~17.5%; a 61st health
#     zone was reached (Kayna, North Kivu, 4 Sep); only 1 of Ituri's 11 strategic
#     crossings (9.1%) functioned without interruption on every day, with 8 more on
#     strike for want of payment; 2 581 refusals of screening and 2 998 of handwashing
#     in Ituri on 5 Sep, motivated by rumours that the water and thermoflash devices
#     are poisoned; 17-21 refusals of isolation in Ituri EVERY day; escapes at
#     Rwampara, Nizi, Mangala, Isiro and Katwa; rings could not be opened around
#     Tshopo's 20th-22nd cases (resistance, and no usable address); alert volume swung
#     1628-2610 with INSP itself demanding "a verification of the completeness and of
#     the temporal scope of the reporting".
#   Contact elicitation remains the binding gap: 23 880 contacts under follow-up on
#     5 Sep for the 1 659 cases of the previous 21 days = 14.4 per case, i.e. 24-36%
#     of the 40-60 Africa CDC targets; Africa CDC repeats on 31 Aug that "contact
#     listing and the contact-per-case ratio remain lower than expected even though
#     the published follow-up rate improved to 88.0%".
# External benchmarks used to centre and widen this prior (all re-read this run):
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
p_funnel = beta_from_mean_q90(0.58, 0.31, 0.82)

W1, W2 = 0.65, 0.35
p_gap = np.exp(W1 * np.log(p_cfr) + W2 * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)                 # cases cannot beat deaths here

# ---- backfill credit: current gap -> PERMANENT undercount ------------------------
# The estimand is the undercount that will never be recovered.  Over the anchor week
# the cumulative increments equal the reported daily new counts EXACTLY - cases
# 86+64+92+94+86+82 = 504 = 6604-6100; deaths 57+32+33+23+39+41 = 225 = 3175-2950 -
# so not one retrospective addition is visible.  This is the SIXTH consecutive week
# without a batch reconciliation (WHO quantified the last one for the week to 26 July:
# 272/839 case additions and 174/470 death additions, 32.4% and 37.0%).
# Stock-flow: batch flow averaged over seven weeks ~ (272,0,0,2,2,0,0)/7 ~ 39/week;
# with a 2-3 week reconciliation lag the pending stock is ~ 78-117 against a missing
# stock of 6604/0.568 - 6604 ~ 5020 => mechanical beta ~ 0.016-0.023.  beta is held
# well above that because the flow is demonstrably lumpy (the 22 July Ituri/North Kivu
# database integration moved cases 2536 -> 2905 and deaths 1033 -> 1269 in a single
# day) and because end-of-outbreak retrospective review has recovered cases in this
# very outbreak (45 unnotified community deaths at Mongbwalu).  Trimmed 0.085 -> 0.08
# on a sixth absent week.
beta_bf = beta_from_mean_q90(0.08, 0.021, 0.22)

p_drc = p_gap + beta_bf * (1 - p_gap)
q_drc = q_gap + beta_bf * (1 - q_gap)
p_drc = np.clip(p_drc, 1e-6, 0.9999)
q_drc = np.clip(q_drc, 1e-6, 0.9999)

# ----------------------------------------------------------------------------------
# 5. Uganda (CLOSED episode - MoH declared the outbreak over on 28 July 2026)
#    n = 20 cases / 2 deaths, so the counts are modelled directly.
# ----------------------------------------------------------------------------------
# WHO external situation report 15 (data as of 23 Aug 2026) carries Uganda at 21 cases
# (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable, CFR 14.3%),
# while the MoH dashboard and Africa CDC carry the confirmed 20 / 2 (CFR 10.0%).
# w_prob = the weight that WHO's single probable case/death is a genuine BDBV
# case-and-death (the SAME draw enters both numerators - it is the same person).
w_prob = beta_from_mean_q90(0.82, 0.42, 0.99)
# further never-ascertained cases / deaths; z_c trimmed 1.32 -> 1.30 and z_d
# 0.255 -> 0.25 because the closure has lengthened to 63 days past the last confirmed
# case at the anchor (79 at forecast_date) with no reintroduction signal, and WHO
# records 38 consecutive case-free days with all contacts through follow-up.
z_c = gamma_from_mean_q90(1.30, 3.60)
z_d = gamma_from_mean_q90(0.25, 0.74)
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
print(f"  crude confirmed CFR              = {CRUDE:.4f}")
print(f"  delay-adjusted CFR (w0=.62,mu=6) = {CFR_ADJ_CENTRAL:.4f} "
      f"(effective denominator {DENOM_CENTRAL:.0f} of {C_REP:.0f} = {DENOM_CENTRAL/C_REP:.1%})")
for k, v in SENS.items():
    print(f"    sensitivity {k:16s} -> {v:.4f}")
print(f"  CFR_true (benchmark x lambda)    = {np.median(cfr_true):.4f} "
      f"(50% {np.quantile(cfr_true,.25):.3f}-{np.quantile(cfr_true,.75):.3f}; "
      f"90% {np.quantile(cfr_true,.05):.3f}-{np.quantile(cfr_true,.95):.3f})")
print(f"  p/q = min(CFR_true/CFR_adj,1)    = {np.median(pq):.4f} "
      f"(90% {np.quantile(pq,.05):.3f}-{np.quantile(pq,.95):.3f})")
print(f"  R = T_nonCTE/T_CTE               = {np.median(R):.3f}")
print(f"  q_gap (current death gap)        = {np.median(q_gap):.4f} "
      f"(50% {np.quantile(q_gap,.25):.3f}-{np.quantile(q_gap,.75):.3f}; "
      f"90% {np.quantile(q_gap,.05):.3f}-{np.quantile(q_gap,.95):.3f})")
print(f"  p_cfr  (strand 1)                = {np.median(p_cfr):.4f}")
print(f"  p_funnel (strand 2)              = {np.median(p_funnel):.4f}")
print(f"  p_gap  (current case gap)        = {np.median(p_gap):.4f} "
      f"(50% {np.quantile(p_gap,.25):.3f}-{np.quantile(p_gap,.75):.3f}; "
      f"90% {np.quantile(p_gap,.05):.3f}-{np.quantile(p_gap,.95):.3f})")
print(f"  beta (backfill credit)           = median {np.median(beta_bf):.4f}")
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
