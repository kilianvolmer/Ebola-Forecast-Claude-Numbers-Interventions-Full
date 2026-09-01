#!/usr/bin/env python3
# ==================================================================================
# Underreporting NOWCAST - 2026 Bundibugyo virus disease outbreak (DRC; Uganda)
# forecast_date 2026-09-01
#
# Estimand: the PERMANENT undercount - cases and deaths that will never be captured -
#           as of anchor_date.  NOT a late-reporting/backfill estimate and NOT a
#           four-week forecast.  There are no +1..+4 horizons.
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
# inline (all re-verified from source this run - see reasoning/2026-09-01_*.md).
# ==================================================================================

import csv
import os
from datetime import date

import numpy as np

FORECAST_DATE = "2026-09-01"
ANCHOR_DRC = "2026-08-30"     # INSP SitRep N deg 108, reporting day 30 August 2026
ANCHOR_UGA = "2026-08-16"     # WHO ext. sitrep 14: 31 days without a case; counts frozen
OUT_CSV = "forecasts/underreporting/2026-09-01_full.csv"

N = 600_000
rng = np.random.default_rng(20260901)

# ----------------------------------------------------------------------------------
# 1. Reported counts at the anchor (in-repo)
# ----------------------------------------------------------------------------------
# DRC, INSP SitRep N deg 108 for the reporting day 30 August 2026, as carried by
# data/spread-summaries/spread_summary.json ("the national cumulative reaches 6,100
# confirmed cases and 2,950 confirmed deaths (case fatality 48.4%)").  The row dated
# 2026-08-30 of data/processed/DRC_numerical_data_daily.csv carries 6100 in the
# *recovered* column and 39 (= the day's 19 community + 20 intra-CTE deaths) in the
# *cases* column - a grid-parse column shift documented in the metadata JSON's
# `insp_fallback` block, which lists national_cumulative_confirmed_deaths among its
# `missing_columns`.
C_REP = 6100.0
D_REP = 2950.0

# Uganda: 20 confirmed cases / 2 confirmed deaths (MoH dashboard in
# data/processed/uganda/numerical_data_uganda_numerical_values.csv; Africa CDC brief
# No. 83 of 8 August 2026).  WHO additionally carries 1 probable case = 1 probable
# death (21 cases / 3 deaths, CFR 14.3%) - a case-definition difference, handled in
# section 5.
C_REP_UGA, D_REP_UGA = 20.0, 2.0

# ----------------------------------------------------------------------------------
# 2. Reconciled DRC daily series -> delay-adjusted CFR
#
# The in-repo CSV is a PDF-grid scrape and carries several column shifts / failed
# parses.  Every replacement value below is the value that spread_summary.json
# attributes to the named INSP situation report for that reporting day.
# ----------------------------------------------------------------------------------

CSV_PATH = "data/processed/DRC_numerical_data_daily.csv"

# (date -> (cumulative confirmed cases, cumulative confirmed deaths))
OVERRIDES = {
    # failed grid parse (metadata `insp_gap_fallbacks`: 5 / 53 / 3 / 4 are not
    # cumulative values); replaced by SitRep n deg 084 for the reporting day 6 Aug
    "2026-08-06": (4120.0, 1887.0),
    # the CSV row dated 08-08 carries 4209/1916, which SitRep n deg 085 and Africa CDC
    # brief No. 82 both attribute to the reporting day 7 August
    "2026-08-05": (4053.0, 1850.0),   # n deg 083
    "2026-08-07": (4209.0, 1916.0),   # n deg 085
    "2026-08-08": (4294.0, 1960.0),   # n deg 086
    # deaths / recovered transposed
    "2026-08-12": (4665.0, 2184.0),   # n deg 090
    "2026-08-13": (4727.0, 2214.0),   # n deg 091
    "2026-08-14": (4843.0, 2272.0),   # n deg 092
    "2026-08-16": (5021.0, 2378.0),   # n deg 094 (deaths absent from the CSV row)
    "2026-08-18": (5208.0, 2476.0),   # n deg 096 (death value sat in recovered col)
    # column-shifted rows
    "2026-08-21": (5458.0, 2606.0),   # n deg 099
    "2026-08-22": (5514.0, 2642.0),   # n deg 0100
    "2026-08-23": (5584.0, 2680.0),   # n deg 101
    # 08-25: the CSV/GitHub series carries 2755 deaths, which breaks the daily-flow
    # chain (2744 + 42 = 2786 = n deg 104).  SitRep n deg 103's summary/provincial tables
    # give 2744; the internally consistent value is retained.
    "2026-08-25": (5713.0, 2744.0),   # n deg 103
    "2026-08-27": (5863.0, 2824.0),   # n deg 105
    "2026-08-29": (6041.0, 2911.0),   # n deg 107
    "2026-08-30": (6100.0, 2950.0),   # n deg 108  <-- anchor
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

    Method source: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. Early
    epidemiological assessment of the virulence of emerging infectious diseases.
    PLoS ONE 2009;4(8):e6852 (PMID 19718434); implemented as cfr_static() in the
    epiverse-trace `cfr` package, which states the u_t denominator correction and
    cites Nishiura 2009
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
CFR_ADJ_CENTRAL, DENOM_CENTRAL = cfr_delay_adjusted(INC, D_REP, w0=0.60, mu=6.0)
SENS = {
    "w0=0.75, mu=4": cfr_delay_adjusted(INC, D_REP, 0.75, 4.0)[0],
    "w0=0.60, mu=6": CFR_ADJ_CENTRAL,
    "w0=0.45, mu=9": cfr_delay_adjusted(INC, D_REP, 0.45, 9.0)[0],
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
# 4. DRC parameters (anchor week = INSP reporting days 24-30 August 2026)
# ----------------------------------------------------------------------------------

cfr_adj = trunc_norm(CFR_ADJ_CENTRAL, 0.025, 0.42, 0.60)

# ---- Expected ("true") CFR benchmark -------------------------------------------
# BENCHMARK: pooled case fatality rate for BUNDIBUGYO virus = 32.8% (95% CI 25.8-40.2),
# meta-analysis of 42 Ebola outbreaks in 16 countries, 1976-2022 (all species pooled
# 60.6%; Zaire 66.6%; Sudan 48.5%).
#   Izudi J, Bajunirwe F. Case fatality rate for Ebola disease, 1976-2022: a
#   meta-analysis of global data. J Infect Public Health 2024;17(1):25-34,
#   doi:10.1016/j.jiph.2023.10.020, PMID 37992431.
# Severity uplift lambda for the present setting (see reasoning section 3.2):
# HELD at 1.14 - the small therapeutic gains (ERVEBO frontline-worker vaccination
# began 26-27 Aug with 20 doses at Buta and 122 at Makiso-Kisangani; Musienene CTE
# erected; Tshopo 14 -> 25 beds and a first batch of Ebola medicines) are offset by
# North Kivu bed occupancy reaching 128.2% on 30 Aug (its highest recorded), Ituri's
# ambulance fleet largely immobilised (27 without fuel), Bas-Uele's stockout of basic
# IPC inputs and the absence of a standards-compliant CTE there and at Isiro/Wamba.
cfr_bench = trunc_norm(0.328, 0.0367, 0.15, 0.60)      # 0.0367 = (0.402-0.258)/3.92
lam = trunc_norm(1.14, 0.12, 0.85, 1.60)
cfr_true = np.clip(cfr_bench * lam, 0.12, 0.85)

# CFR deconvolution identity:  CFR_true = CFR_obs_adj * (p/q)  =>  p/q = CFR_true/CFR_adj
# Capped at 1: a death must first be a case, and post-mortem swabbing is the principal
# death-capture route, so cases cannot be better ascertained than deaths here.
pq = np.minimum(cfr_true / cfr_adj, 1.0)

# ---- Death ascertainment, bottom-up --------------------------------------------
# rho = non-CTE (community / non-designated facility) share of REPORTED confirmed deaths
#   anchor week 24-30 Aug (INSP daily community vs intra-CTE split, via spread_summary):
#     18/17, 11/18, 35/7, 23/15, 24/14, 41/8, 19/20  ->  171/270 = 63.3%
#   pooled over all itemised days 3-30 Aug: 700/1132 = 61.8%
#   WHO six-week average to 16 Aug: ~62.3%; WHO cumulative to 2 Aug: 55.4%
#   cumulative-consistent: (0.554*1707 + 0.618*(2950-1707))/2950 = 0.581
rho = trunc_norm(0.60, 0.05, 0.47, 0.76)

# a = capture probability of a death INSIDE a CTE (already an inpatient with a
#     recorded outcome).  The 329 Ituri treatment-centre deaths carried as "to be
#     allocated" by health zone on 30 Aug are inside the national total; only their
#     geographic attribution is pending.
a_cte = beta_from_mean_q90(0.97, 0.92, 0.997)

# s = capture probability of a death in the non-CTE stream
#     (alert -> burial team reaches the body -> post-mortem swab -> tested)
#   Ituri swab/alert, anchor week (25, 26, 27, 30 Aug): 71/86, 65/87, 66/98, 48/83
#       = 250/354 = 70.6%  (63.1% at the previous anchor); burials 299/354 = 84.5%
#   North Kivu swab/alert (24-27 Aug): 44/44, 36/37, 37/54, 52/52 = 169/187 = 90.4%
#   combined 419/541 = 77.4%  (74.6% at the previous anchor)
#   against: 9 bodies unswabbed for community resistance + 9 technical failures in
#   Ituri on 30 Aug; bodies released or unswabbed for insecurity at Magambe (26 Aug),
#   Mangina/Komanda (24-25 Aug) and Zunguluka (23 Aug); a body snatched from the Pawa
#   CTE (30 Aug); Haut-Uele has mapped 10 of its 24 health areas as resistance areas;
#   burial/IPC reporting still covers only 7 of North Kivu's 12 health zones.
s_com = beta_from_mean_q90(0.75, 0.56, 0.90)

# kappa = residual loss: the pre-detection period (cluster dates to 1 April 2026,
# ~50 unexplained clustered deaths before the 8 May notification, laboratory
# confirmation only 14-15 May; a retrospective review at Mongbwalu surfaced 45
# previously unnotified community deaths) and deaths epidemiologically linked but
# never laboratory-confirmed and so excluded from the confirmed count.  Nudged from
# 0.961 because that fixed deficit is diluted by a 11.7% larger cumulative.
kappa = trunc_norm(0.962, 0.028, 0.86, 1.0)

R = (rho * a_cte) / ((1 - rho) * s_com)          # true non-CTE : CTE death ratio
q_gap = kappa * (a_cte + s_com * R) / (1 + R)    # current death gap
q_gap = np.clip(q_gap, 0.05, 0.999)

# ---- Case ascertainment ---------------------------------------------------------
# strand 1: CFR deconvolution (outbreak's own signal)
p_cfr = np.clip(q_gap * pq, 0.02, 0.999)

# strand 2: surveillance funnel + external capture-recapture / back-calculation prior
#   IMPROVED this week: IPC ring opening in Ituri 118/582 = 20.3% -> 159/322 = 49.4%;
#   investigation of validated suspected cases 90.3% -> ~100% (2194/2194 on INSP's
#   surveillance tables, though the 26 Aug key-messages box states 68.0%, an internal
#   inconsistency); Ituri test positivity 20.5% -> 300/1686 = 17.8% and North Kivu
#   101/1089 = 9.3%; national contacts under follow-up per case of the previous 21
#   days 12.4 -> 24330/1719 = 14.2 (24-35% of Africa CDC's 40-60 target, against its
#   published 17.7-26.5% of expected on 12-15 Aug).
#   WORSE: alert verification 10203/11913 = 85.6% (88.6% the week before), only
#   1179/2194 = 53.7% of validated suspected cases transferred to a CT/CTE, the
#   outbreak reached its 58th, 59th and 60th health zones (Ganga 24 Aug; Biena and
#   Manguredjipa 26 Aug), only 1 of Ituri's 11 strategic crossings (9.09%) functioned
#   without interruption on every day of the week, 20 refusals of isolation in Ituri
#   on 30 Aug, and Haut-Uele transmitted no alert or contact data at all on 25 Aug.
# External benchmarks used to centre and widen this prior (all re-verified this run):
#   Polonsky JA, et al. Emerg Infect Dis 2021;27(12):3063-72 - contact tracing found
#     99% of case-patients with any contacts but only 48% of those with infected
#     contacts (DRC 2018-2020 capture-recapture).
#   Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265-7 - MOHSW 227 / ETU 99 / 25 in
#     both => 876 (95% CI 608-1143), reporting ~0.26 (0.20-0.37), Montserrado 2014.
#   Dalziel BD, et al. PLoS Negl Trop Dis 2018;12(1):e0006161 - reporting inferred from
#     6491 community burials: 0.68 (0.45-0.73) Western Area Urban, 0.33 Bo, 0.27
#     Bombali in Oct 2014, rising to >=0.83 by Mar 2015 as the response matured.
#   Meltzer MI, et al. MMWR Suppl 2014;63(3):1-14 - bed-occupancy correction 2.5 (0.40).
p_funnel = beta_from_mean_q90(0.58, 0.32, 0.82)

W1, W2 = 0.65, 0.35
p_gap = np.exp(W1 * np.log(p_cfr) + W2 * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)                 # cases cannot beat deaths here

# ---- backfill credit: current gap -> PERMANENT undercount ------------------------
# The estimand is the undercount that will never be recovered.  Over the anchor week
# the cumulative increments equal the reported daily new counts EXACTLY - cases
# 72+57+81+69+82+96+59 = 516 = 6100-5584; deaths 35+29+42+38+38+49+39 = 270 =
# 2950-2680 - so not one retrospective addition is visible.  This is the FIFTH
# consecutive week without batch reconciliation (WHO quantified the last one for the
# week to 26 July: 272/839 case additions and 174/470 death additions).
# Stock-flow: batch flow averaged over six weeks ~ (272, 0, 0, 2, 2, 0)/6 ~ 46/week;
# with a 2-3 week lag the pending stock is ~ 92-138 against a missing stock of
# 6100/0.587 - 6100 ~ 4290 => mechanical beta ~ 0.021-0.032.  beta is held above that
# because the flow is demonstrably lumpy (the 22 July database integration moved
# cases 2536 -> 2905 and deaths 1033 -> 1269 in one day) and because end-of-outbreak
# retrospective review has recovered cases in this very outbreak (45 unnotified
# community deaths at Mongbwalu).  Trimmed 0.09 -> 0.085 on a fifth absent week.
beta_bf = beta_from_mean_q90(0.085, 0.023, 0.23)

p_drc = p_gap + beta_bf * (1 - p_gap)
q_drc = q_gap + beta_bf * (1 - q_gap)
p_drc = np.clip(p_drc, 1e-6, 0.9999)
q_drc = np.clip(q_drc, 1e-6, 0.9999)

# ----------------------------------------------------------------------------------
# 5. Uganda (CLOSED episode - MoH declared the outbreak over on 28 July 2026)
#    n = 20 cases / 2 deaths, so the counts are modelled directly.
# ----------------------------------------------------------------------------------
# WHO external situation report 12 (data as of 2 Aug 2026) carries Uganda at 21 cases
# (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable, CFR 14.3%),
# while the MoH dashboard and Africa CDC carry the confirmed 20 / 2 (CFR 10.0%).
# w_prob = the weight that WHO's single probable case/death is a genuine BDBV
# case-and-death (the SAME draw enters both numerators - it is the same person).
w_prob = beta_from_mean_q90(0.82, 0.42, 0.99)
# further never-ascertained cases / deaths; z_c trimmed 1.35 -> 1.32 and z_d
# 0.26 -> 0.255 because the closure has lengthened to 71 days at forecast_date.
z_c = gamma_from_mean_q90(1.32, 3.65)
z_d = gamma_from_mean_q90(0.255, 0.75)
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
print(f"  delay-adjusted CFR (w0=.60,mu=6) = {CFR_ADJ_CENTRAL:.4f} "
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
