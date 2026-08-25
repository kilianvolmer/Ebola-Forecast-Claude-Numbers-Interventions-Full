#!/usr/bin/env python3
"""
Underreporting nowcast for the 2026 Bundibugyo virus disease outbreak
(DR Congo; Uganda closed episode).

forecast_date : 2026-08-25
anchor_date   : DRC 2026-08-22 (INSP SitRep n.0100), Uganda 2026-08-16 (WHO external
                situation report 14; counts last explicitly restated by Africa CDC
                executive situation brief No. 83 for 8 August 2026)

Estimand: the PERMANENT undercount -- cases / deaths that will never be captured.
This is a present-state nowcast keyed to anchor_date. It is NOT a late-reporting
backfill estimate and NOT a four-week forecast of counts, regime or spillover.

All outbreak figures trace to in-repo files:
  data/processed/DRC_numerical_data_daily.csv                (INSP SitRep daily series)
  data/processed/DRC_numerical_data_daily_metadata.json      (provenance / INSP fallback)
  data/processed/uganda/numerical_data_uganda_*.csv          (Uganda MoH dashboard)
  data/spread-summaries/spread_summary.json                  (INSP / WHO / Africa CDC narrative)
  data/context-summaries/context_summary.json                (surveillance & response indicators)
  data/npi-summaries/npi_summary.json                        (burial / ring / contact operations)
  data/pharma-summaries/pharma_summary.json                  (therapeutics / vaccine status)

Methods and severity benchmarks come from the published literature (cited inline and
in reasoning/2026-08-25_underreporting-full.md); no current-outbreak figure is taken
from the web.

Outputs:
  forecasts/underreporting/2026-08-25_full.csv
"""

import csv
import os
from datetime import date

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FORECAST_DATE = "2026-08-25"
ANCHOR_DRC = "2026-08-22"
ANCHOR_UGA = "2026-08-16"
OUT_CSV = os.path.join(REPO, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

rng = np.random.default_rng(20260825)
N = 600_000

# ----------------------------------------------------------------------------------
# 1. Reconciled DRC cumulative series (reporting day -> cumulative confirmed cases,
#    cumulative confirmed deaths).  Base = data/processed/DRC_numerical_data_daily.csv,
#    with five documented in-repo corrections.  Every replacement value is the value
#    that data/spread-summaries/spread_summary.json attributes to the named INSP
#    situation report for that reporting day.
#
#      (a) the row dated 2026-08-06 (cases=5, deaths=53, recovered=3) is a failed grid
#          parse of the INSP fallback (metadata JSON -> insp_gap_fallbacks) -> dropped;
#      (b) the row dated 2026-08-08 carries 4209/1916, which INSP SitRep n.085 and
#          Africa CDC brief No. 82 both attribute to the REPORTING DAY 7 August 2026
#          -> re-dated to 2026-08-07, and the missing reporting days 5, 6 and 8 August
#          are filled from spread_summary.json (INSP SitRep n.083, n.084, n.086);
#      (c) the rows dated 2026-08-12/13/14 have the confirmed-deaths and recovered
#          columns transposed: the third column (2184 / 2214 / 2272) is the death
#          series, confirmed by INSP SitRep n.090 / n.091 / n.092;
#      (d) NEW this run -- 2026-08-16 has no death value (the grid parse captured only
#          cases and recoveries, see metadata insp_gap_fallbacks): deaths = 2378 from
#          INSP SitRep n.094.  2026-08-18 has the death value in the recovered column
#          (2476), confirmed by INSP SitRep n.096;
#      (e) NEW this run -- 2026-08-21 and 2026-08-22 are column-shifted.  For 21 August
#          the CSV carries 2606 under cases and 5458 under recoveries; INSP SitRep n.099
#          gives 5 458 cases / 2 606 deaths.  For 22 August the CSV carries 2642 under
#          cases and 1200 under recoveries; INSP SitRep n.0100 gives 5 514 cases /
#          2 642 deaths (1 200 is the recovery count).
# ----------------------------------------------------------------------------------

# reporting day -> (cumulative confirmed cases, cumulative confirmed deaths), all from
# spread_summary.json's attribution of the named INSP situation report
INSP_FIX = {
    "2026-08-05": (4053, 1850),   # n.083
    "2026-08-06": (4120, 1887),   # n.084
    "2026-08-08": (4294, 1960),   # n.086
    "2026-08-16": (5021, 2378),   # n.094
    "2026-08-18": (5208, 2476),   # n.096
    "2026-08-21": (5458, 2606),   # n.099
    "2026-08-22": (5514, 2642),   # n.0100
}


def load_drc_series():
    path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = list(csv.DictReader(open(path)))
    series = {}
    for r in rows:
        d = r["date"]
        if d == "2026-08-06":                                  # correction (a)
            continue
        if d in ("2026-08-16", "2026-08-18", "2026-08-21", "2026-08-22"):
            continue                                            # corrections (d), (e)
        c = r["national_cumulative_confirmed_cases"]
        dd = r["national_cumulative_confirmed_deaths"]
        rc = r["national_cumulative_recovered_cases"]
        if not c:
            continue
        c = int(c)
        if d in ("2026-08-12", "2026-08-13", "2026-08-14"):      # correction (c)
            dd = int(rc)
        else:
            dd = int(dd) if dd else None
        if d == "2026-08-08":                                   # correction (b)
            d = "2026-08-07"
        series[d] = (c, dd)

    for d, (c, dd) in INSP_FIX.items():                         # (b), (d), (e)
        series[d] = (c, dd)

    dates = sorted(series)
    return dates, series


DATES, SERIES = load_drc_series()
C_REP, D_REP = SERIES[ANCHOR_DRC]
assert (C_REP, D_REP) == (5514, 2642), (C_REP, D_REP)

# ----------------------------------------------------------------------------------
# 2. Delay-adjusted observed CFR (CFR deconvolution)
#    CFR_adj(T) = D(T) / sum_i c_i F(T - t_i)
#    Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. Early epidemiological
#    assessment of the virulence of emerging infectious diseases. PLoS ONE 2009;4(8):e6852
#    (PMID 19718434); implemented as cfr_static() in the epiverse-trace `cfr` package
#    (https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html).
#    F is a mixture: mass w0 at 0 days (deaths ascertained AT death by post-mortem swab,
#    so case and death are notified the same day) + (1-w0) Gamma(mean mu, sd 4).
# ----------------------------------------------------------------------------------

def daily_incidence(dates, series):
    """Linear interpolation of the cumulative confirmed-case series onto a daily grid."""
    d0 = date.fromisoformat(dates[0])
    dT = date.fromisoformat(dates[-1])
    ndays = (dT - d0).days + 1
    xs = [(date.fromisoformat(d) - d0).days for d in dates]
    ys = [series[d][0] for d in dates]
    grid = np.interp(np.arange(ndays), xs, ys)
    inc = np.diff(np.concatenate([[0.0], grid]))
    return inc


def cfr_delay_adjusted(inc, deaths, w0, mu, sd=4.0):
    T = len(inc)
    lag = np.arange(T)
    shape = (mu / sd) ** 2
    scale = sd ** 2 / mu
    from math import lgamma

    def gammainc_p(a, x):
        """Regularised lower incomplete gamma P(a, x)."""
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

CFR_ADJ_CENTRAL, DENOM_CENTRAL = cfr_delay_adjusted(INC, D_REP, w0=0.59, mu=6.0)
SENS = {
    "w0=0.75, mu=4": cfr_delay_adjusted(INC, D_REP, 0.75, 4.0)[0],
    "w0=0.59, mu=6": CFR_ADJ_CENTRAL,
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
    """Beta with the given mean, concentration solved so the 5-95% span matches."""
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
# 4. DRC parameters (anchor week = reporting days 16-22 August 2026)
# ----------------------------------------------------------------------------------

# Delay-adjusted observed CFR
cfr_adj = trunc_norm(CFR_ADJ_CENTRAL, 0.025, 0.42, 0.60)

# Expected ("true") CFR benchmark:
#   BDBV pooled CFR 32.8% (95% CI 25.8-40.2), Izudi J & Bajunirwe F, J Infect Public
#   Health 2024;17(1):25-34, doi:10.1016/j.jiph.2023.10.020 (PMID 37992431),
#   multiplied by a severity uplift lambda for the present setting.
#   lambda trimmed 1.15 -> 1.14 this run: Haut-Uele capacity rose from 78 to 130 beds
#   with seven operational treatment centres (18-22 Aug), a 60-bed Mongbwalu extension
#   opened, WHO counts 33 facilities / 1 184 beds at 63.4% occupancy (12 Aug), and the
#   first 16 520 of 50 120 Gavi-financed ERVEBO doses arrived on 21 Aug for compassionate
#   use -- against unchanged absence of any licensed BDBV vaccine or proven therapeutic,
#   North Kivu case fatality 68.6% and continued strikes / food stock-outs.
cfr_bench = trunc_norm(0.328, (0.402 - 0.258) / (2 * 1.96), 0.20, 0.48)
lam = trunc_norm(1.14, 0.12, 0.85, 1.60)
cfr_true = np.clip(cfr_bench * lam, 0.18, 0.62)

pq = np.minimum(cfr_true / cfr_adj, 1.0)      # p/q, capped at 1

# Death ascertainment, bottom-up
#   rho: cumulative-consistent (0.554 x 1707 + 0.623 x 935) / 2642 = 0.578, where 0.623
#        is the pooled community share of the deaths itemised on 3-5, 9-22 August
#        (513/824) and matches WHO's six-week average of ~162 community vs 98 facility
#        deaths per week (62.3%) reported on 16 August.
rho = trunc_norm(0.59, 0.05, 0.46, 0.75)      # non-CTE share of REPORTED confirmed deaths
a_cte = beta_from_mean_q90(0.97, 0.92, 0.997)  # capture of a death inside a CTE
#   s: Ituri swab/alert 281/445 = 63.1% (17-21 Aug, up from 61.2%), Ituri burial/alert
#      364/445 = 81.8% (up from 75.4%), North Kivu 219/225 = 97.3% on day alerts,
#      Haut-Uele recovered to 15 swabs on ~16 alerts after the previous week's collapse;
#      offset by Bas-Uele 0/2, Tshopo 1/4 on 21 Aug and burial-pillar reporting covering
#      only 9 of Ituri's 14 and 7 of North Kivu's 12 health zones.
s_non = beta_from_mean_q90(0.74, 0.55, 0.89)   # capture of a death in the non-CTE stream
kappa = trunc_norm(0.961, 0.028, 0.86, 1.0)    # pre-detection + never-confirmed residual

R = (rho * a_cte) / ((1 - rho) * s_non)        # true non-CTE : CTE death ratio
q_gap = kappa * (a_cte + s_non * R) / (1 + R)
q_gap = np.clip(q_gap, 0.05, 0.999)

# Case ascertainment, strand 1 (CFR deconvolution)
p_cfr = q_gap * pq

# Case ascertainment, strand 2 (surveillance funnel + literature prior)
#   nudged 0.55 -> 0.56: validated-suspect investigation 2 058/2 279 = 90.3% (up from
#   85.9%), Ituri IPC ring opening 118/582 = 20.3% (up from 13.9%), Ituri test positivity
#   413/2 013 = 20.5% (down from 30.9% on 15 Aug), Bas-Uele resumed alert reporting --
#   against contact elicitation of only ~6.5 listed contacts per Ituri case
#   (2 695/413, i.e. 11-16% of a 40-60 target) and 36.0% (9 of 25) strategic
#   point-of-entry functionality nationally on 22 August.
p_funnel = beta_from_mean_q90(0.56, 0.30, 0.81)

W1 = 0.65
p_gap = np.exp(W1 * np.log(p_cfr) + (1 - W1) * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)               # a case must be captured to be a death

# Backfill credit: share of the currently-missing stock that retrospective
# reconciliation will still recover (so it is NOT a permanent miss).
#   Fourth consecutive week with no batch reconciliation: over 16-22 August the daily
#   cumulative increments equal the reported daily new cases and deaths except for two
#   single-unit retrospective additions (Tshopo 14->15 on 19 Aug; Haut-Uele +1 on 22 Aug).
beta_bf = beta_from_mean_q90(0.09, 0.025, 0.24)

p_drc = p_gap + beta_bf * (1 - p_gap)
q_drc = q_gap + beta_bf * (1 - q_gap)
p_drc = np.clip(p_drc, 1e-4, 0.999)
q_drc = np.clip(q_drc, 1e-4, 0.999)

# ----------------------------------------------------------------------------------
# 5. Uganda (closed episode) -- modelled on the counts, n = 20 cases / 2 deaths
#    WHO external situation report 12 (data as of 2 Aug 2026) carries Uganda as
#    21 cases (20 confirmed + 1 probable) and 3 deaths (2 confirmed + 1 probable),
#    CFR 14.3%, against the MoH dashboard / Africa CDC confirmed 20 / 2.
#    WHO's report of 16 August 2026 records 31 consecutive days without a new confirmed
#    case, so the counts are unchanged at the anchor.
# ----------------------------------------------------------------------------------
w_prob = beta_from_mean_q90(0.82, 0.42, 0.99)   # weight that WHO's probable is a true case+death
z_c = gamma_from_mean_q90(1.35, 3.70)           # further never-ascertained cases
z_d = gamma_from_mean_q90(0.26, 0.76)           # further never-ascertained deaths
z_d = np.minimum(z_d, z_c)

p_uga = 20.0 / (20.0 + w_prob + z_c)
q_uga = 2.0 / (2.0 + w_prob + z_d)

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
print("=" * 78)
print(f"DRC anchor {ANCHOR_DRC}: reported {C_REP} confirmed cases / {D_REP} confirmed deaths")
print(f"  crude confirmed CFR              = {CRUDE:.4f}")
print(f"  delay-adjusted CFR (w0=.59,mu=6) = {CFR_ADJ_CENTRAL:.4f} "
      f"(effective denominator {DENOM_CENTRAL:.0f} of {C_REP} = {DENOM_CENTRAL/C_REP:.1%})")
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
print(f"  beta (backfill credit)           = {np.median(beta_bf):.4f}")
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
print(f"Uganda anchor {ANCHOR_UGA}: reported 20 confirmed cases / 2 confirmed deaths")
print(f"  p_UGA = {np.median(p_uga):.4f}  q_UGA = {np.median(q_uga):.4f}")
print(f"  implied true cases ~ {np.median(20/p_uga):.2f}, true deaths ~ {np.median(2/q_uga):.2f}")

print("=" * 78)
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
    pairs = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
             ("lo90", "hi90"), ("hi90", "lo90")]
    for a, b in pairs:
        d1 = abs((1 - RR[a]) - UR[b])
        d2 = abs((1 / RR[a]) - UF[b])
        if d1 > 0.0015 or d2 > 0.006:
            print(f"  COHERENCE FAIL {c}/{m} {a}->{b}: {d1:.5f} {d2:.5f}")
            coh = False
print(f"  cross-quantity coherence (1-p and 1/p, tails flipped): {coh}")
print(f"  rows per country: DRC={sum(1 for r in rows if r['country']=='DRC')}, "
      f"Uganda={sum(1 for r in rows if r['country']=='Uganda')}")
print(f"  no reporting_rate == 1.0: "
      f"{all(float(r['median']) < 1.0 for r in rows if r['quantity']=='reporting_rate')}")
print(f"  one anchor per country: DRC={ {r['anchor_date'] for r in rows if r['country']=='DRC'} }, "
      f"Uganda={ {r['anchor_date'] for r in rows if r['country']=='Uganda'} }")
print(f"  no horizon / days_from_anchor column: {'horizon' not in hdr and 'days_from_anchor' not in hdr}")
print(f"  written -> {OUT_CSV}")
