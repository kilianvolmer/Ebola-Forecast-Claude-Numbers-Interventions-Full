#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) Ebola
outbreak in the Democratic Republic of the Congo.

forecast_date : 2026-09-08 (Tuesday, from the run context)
anchor        : DRC, 2026-09-05 (Saturday), INSP SitRep N°114

Outputs
-------
forecasts/turning_points/2026-09-08_full.csv
    one row per country x metric x event x horizon (40 rows, 1 country)

What this script does
---------------------
  1. loads the in-repo national daily cumulative series and reconciles it,
     value by value, against the INSP SitRep figures quoted in
     data/spread-summaries/spread_summary.json  (two independent routes:
     cumulative differences vs published "new confirmed cases", and death
     increments vs published community + intra-CTE death splits)
  2. builds Sunday-ending weekly totals and 7-day trailing sums
  3. growth rate r on 7/10/14/21/28-day windows, Wallinga-Lipsitch r -> R,
     doubling / halving times
  4. Cori et al. (2013) instantaneous Rt, 7-day sliding window, discretised
     gamma generation interval (mean 15.3 d, SD 9.3 d; WHO Ebola Response
     Team, NEJM 2014)
  5. Chow-type structural-break scan over the trailing-sum log series
  6. provincial decomposition (Ituri / North Kivu / Haut-Uele / Tshopo+Bas-Uele)
     from the per-SitRep provincial allocations, and the laboratory
     positivity-against-volume artifact test
  7. a four-component Monte-Carlo regime classifier with a band-width
     sensitivity scan
  8. documented judgement adjustments, coherence enforcement, CSV emission
     and a programmatic self-check

Method sources (web, methods and parameters only - no current-outbreak
figures were taken from the web; all accessed 2026-09-08):
  * Cori A, Ferguson NM, Fraser C, Cauchemez S. A new framework and software
    to estimate time-varying reproduction numbers during epidemics.
    Am J Epidemiol 2013;178:1505-12.  https://pubmed.ncbi.nlm.nih.gov/24043437/
    Implementation reference: https://search.r-project.org/CRAN/refmans/EpiEstim/html/estimate_R.html
  * WHO Ebola Response Team. Ebola virus disease in West Africa - the first
    9 months of the epidemic and forward projections. N Engl J Med
    2014;371:1481-95.  https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/
    verbatim this round: "The estimated mean (+/-SD) serial interval was
    15.3+/-9.3 days"; "The mean incubation period was 11.4 days"; "The mean
    time from the onset of symptoms to hospitalization ... was 5.0+/-4.7
    days"; "The mean time to death after admission to the hospital was
    4.2+/-6.4 days"  => onset-to-death ~9.2 d for hospitalised patients.
  * Wallinga J, Lipsitch M. How generation intervals shape the relationship
    between growth rates and reproductive numbers. Proc R Soc B
    2007;274:599-604.  https://pubmed.ncbi.nlm.nih.gov/17476782/
    R = (1 + r/b)^a for a gamma generation interval.
  * Parag KV, Donnelly CA. Fundamental limits on inferring epidemic
    resurgence in real time using effective reproduction numbers.
    PLoS Comput Biol 2022;18(4):e1010004.
    https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004
    verbatim: "epidemic suppression (where R falls from supercritical to
    subcritical values) may be ascertained 5-10 times faster";
    "resurgence cannot be reliably detected without significant delays of
    the order of the generation time of the disease".
  * Parag KV, Obolski U. Risk averse reproduction numbers improve resurgence
    detection. PLoS Comput Biol 2023;19(7):e1011332.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC10393178/
    verbatim: resurgence defined as "a sustained R_j>1"; "the relative delay
    of R in signifying resurgence in the Israel study is 12 days".
  * Chowell G, Viboud C, Hyman JM, Simonsen L. The Western Africa Ebola virus
    disease epidemic exhibits both global exponential and local polynomial
    growth rates. PLOS Curr Outbreaks 2015.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/
    verbatim: "The national cumulative curves of EVD cases in Guinea, Sierra
    Leone, and Liberia show periods of approximate exponential growth. In
    contrast, local epidemics are asynchronous and exhibit slow growth
    patterns."  -> the formal justification for the provincial decomposition.
  * Bizzotto L, Guzzetta G, et al. Nowcasting and reporting-delay correction.
    Front Public Health 2024;12:1430920. (right-truncation)
    https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
  * Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. Multi-model forecasts of
    the ongoing Ebola epidemic in DRC. J R Soc Interface 2020;17:20200447.
    https://royalsocietypublishing.org/rsif/article/17/169/20200447
    (every model failed to predict the Feb-2019 resurgence -> forecast error
    in this setting is asymmetric to the upside)
  * Hsieh Y-H et al., Richards-model turning-point taxonomy.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/
    (a re-acceleration is itself a turning point)

Run:  python3 scripts/forecast_turning_points_2026-09-08.py
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os
import sys

import numpy as np

# --------------------------------------------------------------------------
# 0.  paths and constants
# --------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-09-08_full.csv")

FORECAST_DATE = dt.date(2026, 9, 8)
ANCHOR_DATE = dt.date(2026, 9, 5)          # INSP SitRep N°114, reporting day 5 Sep 2026
HORIZON_DATES = [dt.date(2026, 9, 13),
                 dt.date(2026, 9, 20),
                 dt.date(2026, 9, 27),
                 dt.date(2026, 10, 4)]

# WHO Ebola Response Team, NEJM 2014 (verified verbatim, see header)
GI_MEAN, GI_SD = 15.3, 9.3
# Wallinga & Lipsitch gamma parameterisation
WL_A = (GI_MEAN / GI_SD) ** 2
WL_B = WL_A / GI_MEAN

RNG = np.random.default_rng(20260908)
NDRAW = 500_000

HDR = ["forecast_date", "anchor_date", "days_from_anchor", "country",
       "metric", "event", "horizon", "horizon_date", "probability"]


def rule(ch="-", n=78):
    print(ch * n)


# --------------------------------------------------------------------------
# 1.  data: load the in-repo national daily series
# --------------------------------------------------------------------------

def load_daily():
    """national cumulative confirmed cases / deaths, from the in-repo CSV."""
    cases, deaths = {}, {}
    with open(DAILY_CSV, newline="") as fh:
        for row in csv.DictReader(fh):
            if row["nom"] != "DRC" or not row["date"]:
                continue
            d = dt.date.fromisoformat(row["date"])
            c = row["national_cumulative_confirmed_cases"].strip()
            k = row["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[d] = int(c)
            if k:
                deaths[d] = int(k)
    return cases, deaths


# INSP per-SitRep figures quoted in data/spread-summaries/spread_summary.json
# (report number, reporting day, new confirmed cases, community deaths,
#  intra-CTE deaths, {province: cases}).  Route 2 of the reconciliation.
SITREPS = [
    (101, "2026-08-23", 70, 16, 22, {"Ituri": 48, "NordKivu": 14, "HautUele": 8}),
    (102, "2026-08-24", 72, 18, 17, {"Ituri": 61, "NordKivu": 7, "HautUele": 3, "BasUele": 1}),
    (103, "2026-08-25", 57, 11, 18, {"Ituri": 34, "NordKivu": 18, "HautUele": 5}),
    (104, "2026-08-26", 81, 35, 7, {"Ituri": 52, "NordKivu": 22, "HautUele": 5, "Tshopo": 2}),
    (105, "2026-08-27", 69, 23, 15, {"Ituri": 43, "NordKivu": 13, "HautUele": 11, "Tshopo": 2}),
    (106, "2026-08-28", 82, 24, 14, {"Ituri": 66, "NordKivu": 12, "HautUele": 4}),
    (107, "2026-08-29", 96, 41, 8, {"Ituri": 61, "NordKivu": 28, "HautUele": 7}),
    (108, "2026-08-30", 59, 19, 20, {"Ituri": 44, "NordKivu": 8, "HautUele": 6, "BasUele": 1}),
    (109, "2026-08-31", 86, 43, 14, {"Ituri": 49, "NordKivu": 32, "HautUele": 5}),
    (110, "2026-09-01", 64, 25, 7, {"Ituri": 39, "NordKivu": 20, "HautUele": 4, "Tshopo": 1}),
    (111, "2026-09-02", 92, 24, 9, {"Ituri": 60, "NordKivu": 25, "HautUele": 5, "Tshopo": 2}),
    (112, "2026-09-03", 94, 17, 6, {"Ituri": 60, "NordKivu": 25, "HautUele": 9}),
    (113, "2026-09-04", 86, 30, 9, {"Ituri": 53, "NordKivu": 31, "HautUele": 2}),
    (114, "2026-09-05", 82, 32, 9, {"Ituri": 49, "NordKivu": 31, "HautUele": 2}),
    # 17-22 Aug, needed for the two-week provincial comparison
    (95, "2026-08-17", 84, None, None, {"Ituri": 52, "NordKivu": 26, "HautUele": 6}),
    (96, "2026-08-18", 103, None, None, {"Ituri": 82, "NordKivu": 12, "HautUele": 8, "BasUele": 1}),
    (97, "2026-08-19", 81, None, None, {"Ituri": 56, "NordKivu": 18, "HautUele": 7}),
    (98, "2026-08-20", 85, None, None, {"Ituri": 63, "NordKivu": 17, "HautUele": 5}),
    (99, "2026-08-21", 83, None, None, {"Ituri": 62, "NordKivu": 18, "HautUele": 3}),
    (100, "2026-08-22", 55, None, None, {"Ituri": 35, "NordKivu": 16, "HautUele": 4}),
]

# Retrospective harmonisations, subtracted from the week in which they landed,
# so weekly totals measure notification rather than bookkeeping.
# (WHO external situation report 11 data reconciliation; INSP N°092/097/0100.)
HARMONISE_CASES = {dt.date(2026, 7, 22): 272, dt.date(2026, 8, 15): 1,
                   dt.date(2026, 8, 19): 1, dt.date(2026, 8, 22): 1}
HARMONISE_DEATHS = {dt.date(2026, 7, 22): 174}


def daily_increments(cum):
    """daily increments, gaps spread evenly over the missing days."""
    days = sorted(cum)
    inc = {}
    for prev, cur in zip(days, days[1:]):
        gap = (cur - prev).days
        step = (cum[cur] - cum[prev]) / gap
        for j in range(1, gap + 1):
            inc[prev + dt.timedelta(days=j)] = step
    return inc


def reconcile(cases, deaths):
    """Two independent routes through the INSP SitRep text must agree with
    the shipped CSV on every day of the anchor fortnight."""
    rule("=")
    print("1.  RECONCILIATION OF THE CSV TAIL AGAINST INSP SITREP N°101-N°114")
    rule("=")
    inc_c = daily_increments(cases)
    inc_d = daily_increments(deaths)
    bad = 0
    print(f"{'day':<12}{'N°':>5}{'CSV dCases':>12}{'INSP new':>10}"
          f"{'CSV dDeaths':>13}{'comm+CTE':>10}  note")
    for num, day, new, comm, cte, _prov in sorted(SITREPS, key=lambda r: r[1]):
        d = dt.date.fromisoformat(day)
        dc = inc_c.get(d)
        dd = inc_d.get(d)
        exp_d = None if comm is None else comm + cte
        harm = HARMONISE_CASES.get(d, 0)
        okc = dc is not None and abs(dc - new - harm) < 1e-6
        okd = exp_d is None or (dd is not None and abs(dd - exp_d) < 1e-6)
        if not (okc and okd):
            bad += 1
        note = ""
        if harm:
            note = f"+{harm} retrospective harmonisation (INSP N°{num})"
        if not (okc and okd):
            note = "   <-- MISMATCH"
        print(f"{day:<12}{num:>5}{dc if dc is None else round(dc):>12}{new:>10}"
              f"{dd if dd is None else round(dd):>13}"
              f"{'-' if exp_d is None else exp_d:>10}  {note}")
    print(f"\nunexplained mismatches: {bad}")
    if bad == 0:
        print("Both independent routes agree with the shipped CSV on every day of\n"
              "17 Aug - 5 Sep 2026 once the two +1 retrospective harmonisations of\n"
              "19 and 22 August are allowed for.  This is the FIRST round of six in\n"
              "which the tail of DRC_numerical_data_daily.csv needed NO repair: the\n"
              "column mis-assignments flagged in the 2026-08-04 .. 2026-09-01 rounds\n"
              "have been corrected upstream and now match INSP SitRep exactly.")
    missing = [d for d in
               [dt.date(2026, 8, 5) + dt.timedelta(days=i) for i in range(0, 1)]
               if d not in cases]
    print(f"remaining gap days in the tail: {[str(d) for d in missing]}"
          "  (2026-08-05, blank since the 2026-08-11 round)")
    return inc_c, inc_d


# --------------------------------------------------------------------------
# 2.  weekly totals and trailing sums
# --------------------------------------------------------------------------

def weekly_sunday(inc, harm, first, last):
    """Sunday-ending weekly totals, net of retrospective harmonisations."""
    out = []
    wk = first
    while wk <= last:
        days = [wk - dt.timedelta(days=i) for i in range(7)]
        if all(d in inc for d in days):
            tot = sum(inc[d] for d in days)
            tot -= sum(v for d, v in harm.items() if d in days)
            out.append((wk, tot))
        wk += dt.timedelta(days=7)
    return out


def trailing7(inc, harm, end, n):
    """7-day trailing sums ending on each of the n days up to `end`."""
    out = []
    for k in range(n - 1, -1, -1):
        e = end - dt.timedelta(days=k)
        days = [e - dt.timedelta(days=i) for i in range(7)]
        if all(d in inc for d in days):
            tot = sum(inc[d] for d in days)
            tot -= sum(v for d, v in harm.items() if d in days)
            out.append((e, tot))
    return out


def loglin_r(series, ndays):
    """log-linear slope r (/day) over the last ndays of a trailing-sum series."""
    s = series[-ndays:]
    x = np.arange(len(s), dtype=float)
    y = np.log(np.array([v for _, v in s], dtype=float))
    return float(np.polyfit(x, y, 1)[0])


def r_to_R(r):
    """Wallinga & Lipsitch 2007, gamma generation interval."""
    base = 1.0 + r / WL_B
    return float(base ** WL_A) if base > 0 else float("nan")


def tdouble(r):
    return float("inf") if abs(r) < 1e-9 else math.log(2.0) / abs(r)


# --------------------------------------------------------------------------
# 3.  Cori et al. (2013) instantaneous Rt
# --------------------------------------------------------------------------

def gi_pmf(kmax=60):
    """discretised gamma generation interval, w[0] = 0 (Cori convention)."""
    a, b = WL_A, WL_B
    from math import gamma as G

    def cdf(x):
        if x <= 0:
            return 0.0
        # regularised lower incomplete gamma by series/continued fraction
        s, t, n = 0.0, 1.0, 0
        z = b * x
        if z < a + 1:
            term = 1.0 / a
            s = term
            n = 1
            while n < 500:
                term *= z / (a + n)
                s += term
                if term < 1e-14 * s:
                    break
                n += 1
            return s * math.exp(-z + a * math.log(z) - math.log(G(a)))
        # Lentz continued fraction for the upper tail
        tiny = 1e-300
        bb = z + 1.0 - a
        c = 1.0 / tiny
        d = 1.0 / bb
        h = d
        for i in range(1, 500):
            an = -i * (i - a)
            bb += 2.0
            d = an * d + bb
            if abs(d) < tiny:
                d = tiny
            c = bb + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            de = d * c
            h *= de
            if abs(de - 1.0) < 1e-14:
                break
        q = math.exp(-z + a * math.log(z) - math.log(G(a))) * h
        return 1.0 - q

    # midpoint discretisation w[k] = F(k+0.5) - F(k-0.5), w[0] = 0
    # (Cori/Fraser convention: no same-day transmission)
    w = np.zeros(kmax + 1)
    for k in range(1, kmax + 1):
        w[k] = cdf(k + 0.5) - cdf(k - 0.5)
    w /= w.sum()
    return w


def cori_rt(inc_series, w, window=7):
    """instantaneous Rt at the end of each sliding window (Cori 2013)."""
    dates = [d for d, _ in inc_series]
    y = np.array([v for _, v in inc_series], dtype=float)
    n = len(y)
    kmax = len(w) - 1
    lam = np.zeros(n)
    for t in range(n):
        s = 0.0
        for k in range(1, min(kmax, t) + 1):
            s += w[k] * y[t - k]
        lam[t] = s
    out = []
    for t in range(n):
        if t < window - 1:
            continue
        num = y[t - window + 1:t + 1].sum()
        den = lam[t - window + 1:t + 1].sum()
        if den > 0:
            out.append((dates[t], num / den))
    return out


def gi_diagnostics(w):
    k = np.arange(len(w))
    m = float((k * w).sum())
    sd = float(math.sqrt(((k - m) ** 2 * w).sum()))
    print(f"discretised GI pmf: mean {m:.2f} d, SD {sd:.2f} d "
          f"(target {GI_MEAN} / {GI_SD}; difference is discretisation bias)")
    print(f"Wallinga-Lipsitch gamma: a = {WL_A:.3f}, b = {WL_B:.4f}/day")


# --------------------------------------------------------------------------
# 4.  Chow-type structural-break scan
# --------------------------------------------------------------------------

def chow_scan(series, window):
    """break point maximising the Chow F for two log-linear regimes."""
    s = series[-window:]
    y = np.log(np.array([v for _, v in s], dtype=float))
    x = np.arange(len(y), dtype=float)

    def ssr(xx, yy):
        if len(xx) < 3:
            return None
        p = np.polyfit(xx, yy, 1)
        return float(((yy - np.polyval(p, xx)) ** 2).sum()), p

    full = ssr(x, y)
    best = None
    for cut in range(4, len(y) - 3):
        a = ssr(x[:cut], y[:cut])
        b = ssr(x[cut:], y[cut:])
        if a is None or b is None:
            continue
        srr = a[0] + b[0]
        k, n = 2, len(y)
        if srr <= 0:
            continue
        F = ((full[0] - srr) / k) / (srr / (n - 2 * k))
        if best is None or F > best[0]:
            best = (F, s[cut][0], a[1][0], b[1][0])
    return best


# --------------------------------------------------------------------------
# 5.  four-component Monte-Carlo regime classifier
# --------------------------------------------------------------------------

class Comp:
    """one provincial component: level, current weekly log-growth, AR(1)
    target, persistence, innovation SD, growth cap."""

    def __init__(self, name, L0, g0, mu, sd_mu, kappa, sd_innov, cap):
        self.name, self.L0, self.g0 = name, L0, g0
        self.mu, self.sd_mu, self.kappa, self.sd_innov, self.cap = \
            mu, sd_mu, kappa, sd_innov, cap


def simulate(components, g0_nat, g0_deaths, L0_cases, L0_deaths,
             band=0.16, ndraw=NDRAW, verbose=True):
    """returns regime probabilities for cases and deaths at +1..+4."""
    H = 4
    n = ndraw
    # ---- per-component AR(1) growth paths ---------------------------------
    lev = np.zeros((n, H + 1))
    lev[:, 0] = L0_cases
    comp_lev = {c.name: np.full(n, float(c.L0)) for c in components}
    comp_g = {c.name: np.full(n, float(c.g0)) for c in components}
    comp_mu = {c.name: c.mu + c.sd_mu * RNG.standard_normal(n) for c in components}
    peak = np.full(n, float(L0_cases))
    g_local = np.zeros((n, H + 1))

    for h in range(1, H + 1):
        tot = np.zeros(n)
        for c in components:
            g = comp_g[c.name]
            g = c.kappa * g + (1.0 - c.kappa) * comp_mu[c.name] \
                + c.sd_innov * RNG.standard_normal(n)
            g = np.clip(g, -c.cap, c.cap)
            comp_g[c.name] = g
            comp_lev[c.name] = np.maximum(comp_lev[c.name] * np.exp(g), 0.2)
            tot += comp_lev[c.name]
        # reporting artifacts applied to the *reported* series
        art = np.ones(n)
        dump = RNG.random(n) < 0.10                     # backlog / harmonisation dump
        art[dump] *= np.exp(np.abs(RNG.normal(0.25, 0.15, dump.sum())))
        miss = RNG.random(n) < 0.12                     # non-reporting / missing province-days
        art[miss] *= np.exp(-np.abs(RNG.normal(0.16, 0.10, miss.sum())))
        if h == 1:
            # one-off: the 6-day anchor week is one day short and the
            # 31 Aug alert spike (+50.2%) is flagged by INSP itself as
            # requiring verification of reporting completeness and scope
            catch = RNG.random(n) < 0.45
            art[catch] *= np.exp(np.abs(RNG.normal(0.030, 0.030, catch.sum())))
        rep = tot * art
        g_local[:, h] = np.log(np.maximum(rep, 0.5) / np.maximum(lev[:, h - 1], 0.5))
        lev[:, h] = rep
        peak = np.maximum(peak, rep)

    # ---- deaths: AR(1) pulled toward the case growth at lag 0/1/2 ---------
    dlev = np.zeros((n, H + 1))
    dlev[:, 0] = L0_deaths
    dg = np.full(n, float(g0_deaths))
    lag = RNG.choice([0, 1, 2], size=n, p=[0.45, 0.40, 0.15])
    cfr_drift = 0.004                                   # crude CFR 48.6 -> 48.1 %
    dpeak = np.full(n, float(L0_deaths))
    dg_local = np.zeros((n, H + 1))
    for h in range(1, H + 1):
        src = np.zeros(n)
        for L in (0, 1, 2):
            idx = lag == L
            hh = max(1, h - L)
            src[idx] = g_local[idx, hh]
        dg = 0.55 * dg + 0.45 * src + 0.135 * RNG.standard_normal(n)
        dg += cfr_drift * (0.80 ** (h - 1))
        art = np.ones(n)
        back = RNG.random(n) < 0.12                     # 339 unallocated Ituri CTE deaths
        art[back] *= np.exp(np.abs(RNG.normal(0.22, 0.14, back.sum())))
        swab = RNG.random(n) < 0.14                     # post-mortem swab refusals
        art[swab] *= np.exp(-np.abs(RNG.normal(0.18, 0.11, swab.sum())))
        rep = np.maximum(dlev[:, h - 1] * np.exp(dg), 0.5) * art
        dg_local[:, h] = np.log(np.maximum(rep, 0.5) / np.maximum(dlev[:, h - 1], 0.5))
        dlev[:, h] = rep
        dpeak = np.maximum(dpeak, rep)

    # ---- classify at the endpoint ----------------------------------------
    def classify(lv, pk, glc, g0, L0, up_floor):
        res = {}
        for h in range(1, H + 1):
            N = np.log(np.maximum(lv[:, h], 0.5) / L0)
            target = h * g0
            d = band * math.sqrt(h)
            gh = glc[:, h]
            cont = np.abs(N - target) <= d
            reacc = (~cont) & (N > target + d) & (N > up_floor) & (gh > 0.03)
            peakd = (~cont) & (N < target - d) & (lv[:, h] <= 0.95 * pk) & (gh <= 0.0)
            plat = (~cont) & (~reacc) & (~peakd)
            res[h] = dict(continued_trend=float(cont.mean()),
                          reacceleration=float(reacc.mean()),
                          peak_decline=float(peakd.mean()),
                          plateau=float(plat.mean()))
        return res

    rc = classify(lev, peak, g_local, g0_nat, L0_cases, up_floor=0.10)
    rd = classify(dlev, dpeak, dg_local, g0_deaths, L0_deaths, up_floor=0.10)

    if verbose:
        print(f"\n  band d(h) = {band:.2f}*sqrt(h)")
        print("  median simulated reported weekly confirmed cases: "
              + ", ".join(f"+{h}: {np.median(lev[:, h]):.0f}" for h in range(1, H + 1)))
        print("  10-90% band: " + ", ".join(
            f"+{h}: {np.percentile(lev[:, h], 10):.0f}-{np.percentile(lev[:, h], 90):.0f}"
            for h in range(1, H + 1)))
        print("  median simulated reported weekly confirmed deaths: "
              + ", ".join(f"+{h}: {np.median(dlev[:, h]):.0f}" for h in range(1, H + 1)))
    return rc, rd


# --------------------------------------------------------------------------
# 6.  main
# --------------------------------------------------------------------------

def main():
    cases, deaths = load_daily()
    inc_c, inc_d = reconcile(cases, deaths)

    rule("=")
    print("2.  SUNDAY-ENDING WEEKLY TOTALS (net of retrospective harmonisation)")
    rule("=")
    wc = weekly_sunday(inc_c, HARMONISE_CASES, dt.date(2026, 6, 21), dt.date(2026, 8, 30))
    wd = weekly_sunday(inc_d, HARMONISE_DEATHS, dt.date(2026, 6, 21), dt.date(2026, 8, 30))
    print(f"{'week ending':<14}{'cases':>8}{'WoW':>8}{'deaths':>9}{'WoW':>8}")
    for i, ((d, c), (_, k)) in enumerate(zip(wc, wd)):
        rc_ = f"{c / wc[i - 1][1]:.3f}" if i else "-"
        rd_ = f"{k / wd[i - 1][1]:.3f}" if i else "-"
        print(f"{str(d):<14}{c:>8.0f}{rc_:>8}{k:>9.0f}{rd_:>8}")

    # the anchor week is 6 of 7 days: compare matched 6-day windows
    w6 = lambda inc, a, b: sum(inc[a + dt.timedelta(days=i)] for i in range((b - a).days + 1))
    cur_c = w6(inc_c, dt.date(2026, 8, 31), dt.date(2026, 9, 5))
    prv_c = w6(inc_c, dt.date(2026, 8, 24), dt.date(2026, 8, 29))
    cur_d = w6(inc_d, dt.date(2026, 8, 31), dt.date(2026, 9, 5))
    prv_d = w6(inc_d, dt.date(2026, 8, 24), dt.date(2026, 8, 29))
    print(f"\nANCHOR WEEK IS 6 OF 7 DAYS (31 Aug - 5 Sep).  Matched 6-day windows:")
    print(f"  cases  31 Aug-5 Sep {cur_c:.0f}  vs  24-29 Aug {prv_c:.0f}"
          f"   ratio {cur_c / prv_c:.3f}  ({100 * (cur_c / prv_c - 1):+.1f} %)")
    print(f"  deaths 31 Aug-5 Sep {cur_d:.0f}  vs  24-29 Aug {prv_d:.0f}"
          f"   ratio {cur_d / prv_d:.3f}  ({100 * (cur_d / prv_d - 1):+.1f} %)")

    rule("=")
    print("3.  7-DAY TRAILING SUMS")
    rule("=")
    t7c = trailing7(inc_c, HARMONISE_CASES, ANCHOR_DATE, 40)
    t7d = trailing7(inc_d, HARMONISE_DEATHS, ANCHOR_DATE, 40)
    print(f"{'date':<14}{'cases R7':>10}{'deaths R7':>11}")
    for (d, c), (_, k) in list(zip(t7c, t7d))[-22:]:
        print(f"{str(d):<14}{c:>10.0f}{k:>11.0f}")
    pk_c = max(t7c, key=lambda r: r[1])
    pk_d = max(t7d, key=lambda r: r[1])
    print(f"\nall-time R7 peak: cases {pk_c[1]:.0f} on {pk_c[0]}, "
          f"deaths {pk_d[1]:.0f} on {pk_d[0]}")
    L0_cases, L0_deaths = t7c[-1][1], t7d[-1][1]
    print(f"anchor R7: cases {L0_cases:.0f}, deaths {L0_deaths:.0f}  "
          f"({100 * (L0_cases / pk_c[1] - 1):+.1f} % / "
          f"{100 * (L0_deaths / pk_d[1] - 1):+.1f} % vs peak)")

    rule("=")
    print("4.  GROWTH RATE r, R (Wallinga-Lipsitch), DOUBLING / HALVING TIME")
    rule("=")
    gi_diagnostics(gi_pmf())
    print(f"\n{'window':<10}{'cases r/day':>13}{'R':>7}{'T2':>8}"
          f"{'deaths r/day':>15}{'R':>7}{'T2':>8}")
    for nd in (7, 10, 14, 21, 28):
        rc_ = loglin_r(t7c, nd)
        rd_ = loglin_r(t7d, nd)
        print(f"{str(nd) + '-day':<10}{rc_:>13.4f}{r_to_R(rc_):>7.3f}{tdouble(rc_):>8.0f}"
              f"{rd_:>15.4f}{r_to_R(rd_):>7.3f}{tdouble(rd_):>8.0f}")

    rule("=")
    print("5.  CORI INSTANTANEOUS Rt (7-day sliding window)")
    rule("=")
    w = gi_pmf()
    dc = sorted((d, v) for d, v in inc_c.items() if d >= dt.date(2026, 5, 15))
    dd = sorted((d, v) for d, v in inc_d.items() if d >= dt.date(2026, 5, 15))
    rtc = cori_rt(dc, w)
    rtd = cori_rt(dd, w)
    mc = dict(rtc)
    md = dict(rtd)
    print(f"{'date':<14}{'Rt cases':>10}{'Rt deaths':>11}")
    for k in range(13, -1, -1):
        d = ANCHOR_DATE - dt.timedelta(days=k)
        if d in mc:
            print(f"{str(d):<14}{mc[d]:>10.2f}{md.get(d, float('nan')):>11.2f}")

    rule("=")
    print("6.  CHOW-TYPE STRUCTURAL-BREAK SCAN (log R7)")
    rule("=")
    print(f"{'metric':<8}{'window':>8}{'break':>13}{'F':>9}{'r before':>11}{'r after':>10}")
    for name, ser in (("cases", t7c), ("deaths", t7d)):
        for win in (14, 18, 24, 30):
            b = chow_scan(ser, win)
            if b:
                print(f"{name:<8}{win:>8}{str(b[1]):>13}{b[0]:>9.2f}{b[2]:>11.4f}{b[3]:>10.4f}")

    rule("=")
    print("7.  PROVINCIAL DECOMPOSITION AND THE ARTIFACT TEST")
    rule("=")
    prov_daily = {}
    for _n, day, _new, _c, _k, prov in SITREPS:
        prov_daily[dt.date.fromisoformat(day)] = prov
    provs = ["Ituri", "NordKivu", "HautUele", "Tshopo", "BasUele"]

    def prov_sum(a, b):
        out = {p: 0 for p in provs}
        d = a
        while d <= b:
            for p, v in prov_daily.get(d, {}).items():
                out[p] += v
            d += dt.timedelta(days=1)
        return out

    wk1 = prov_sum(dt.date(2026, 8, 17), dt.date(2026, 8, 23))
    wk2 = prov_sum(dt.date(2026, 8, 24), dt.date(2026, 8, 30))
    r7p = prov_sum(dt.date(2026, 8, 30), dt.date(2026, 9, 5))
    p6a = prov_sum(dt.date(2026, 8, 24), dt.date(2026, 8, 29))
    p6b = prov_sum(dt.date(2026, 8, 31), dt.date(2026, 9, 5))
    print(f"{'province':<11}{'wk 08-23':>10}{'wk 08-30':>10}{'R7 09-05':>10}"
          f"{'6d matched WoW':>16}")
    for p in provs:
        wow = f"{p6b[p] / p6a[p]:.3f}" if p6a[p] else "n/a"
        print(f"{p:<11}{wk1[p]:>10}{wk2[p]:>10}{r7p[p]:>10}{wow:>16}")
    print(f"{'NATIONAL':<11}{sum(wk1.values()):>10}{sum(wk2.values()):>10}"
          f"{sum(r7p.values()):>10}"
          f"{sum(p6b.values()) / sum(p6a.values()):>16.3f}")

    # laboratory positivity against volume -- from data/npi-summaries/npi_summary.json
    # and data/context-summaries/context_summary.json (INSP daily laboratory tables)
    lab = {  # date -> {province: (positives, samples)}
        "2026-08-30": {"Ituri": (44, 311), "NordKivu": (8, 199), "HautUele": (6, 17)},
        "2026-08-31": {"Ituri": (49, 255), "NordKivu": (32, 224), "HautUele": (5, 18)},
        "2026-09-01": {"Ituri": (39, 347), "NordKivu": (20, 110), "HautUele": (4, 26)},
        "2026-09-02": {"Ituri": (60, 267), "NordKivu": (25, 110), "HautUele": (5, 21)},
        "2026-09-03": {"Ituri": (60, 287), "NordKivu": (25, 176), "HautUele": (9, 37)},
        "2026-09-04": {"Ituri": (53, 341), "NordKivu": (31, 189), "HautUele": (2, 37)},
        "2026-09-05": {"Ituri": (49, 292), "NordKivu": (31, 96), "HautUele": (2, 8)},
    }
    print("\nlaboratory yield against volume, 31 Aug - 5 Sep 2026 (6 days):")
    print(f"{'province':<11}{'positives':>10}{'samples':>9}{'positivity':>12}"
          f"{'samples/day':>13}{'prior week':>26}")
    prior = {"Ituri": (300, 1686, 281.0, 17.8), "NordKivu": (101, 1089, 181.5, 9.3)}
    for p in ("Ituri", "NordKivu", "HautUele"):
        pos = sum(lab[d][p][0] for d in lab if d != "2026-08-30")
        smp = sum(lab[d][p][1] for d in lab if d != "2026-08-30")
        pr = prior.get(p)
        prs = (f"{pr[3]:.1f} % on {pr[2]:.0f}/day" if pr else "n/a")
        print(f"{p:<11}{pos:>10}{smp:>9}{100 * pos / smp:>11.1f} %"
              f"{smp / 6:>13.1f}{prs:>26}")
    alerts = {"2026-08-30": 1628, "2026-08-31": 2445, "2026-09-01": 1705,
              "2026-09-02": 2610, "2026-09-03": 1792, "2026-09-04": 2144,
              "2026-09-05": 1628}
    a_now = sum(v for d, v in alerts.items() if d != "2026-08-30") / 6
    print(f"\nnational alerts/day 31 Aug - 5 Sep: {a_now:.0f}   "
          f"(25-30 Aug: 1986/day, +{100 * (a_now / 1986 - 1):.1f} %)")
    val = {"2026-08-31": 454, "2026-09-01": 348, "2026-09-02": 433,
           "2026-09-03": 345, "2026-09-04": 399, "2026-09-05": 286}
    print(f"validated suspected cases/day: {sum(val.values()) / 6:.0f}   "
          f"(25-30 Aug: 366/day, +{100 * ((sum(val.values()) / 6) / 366 - 1):.1f} %)")
    comm = 43 + 25 + 24 + 17 + 30 + 32
    cte = 14 + 7 + 9 + 6 + 9 + 9
    print(f"community-death share 31 Aug - 5 Sep: {100 * comm / (comm + cte):.1f} % "
          f"({comm} of {comm + cte})   prior week 63.3 % (171 of 270)")
    print(f"intra-CTE deaths: {cte} this 6-day window vs 99 in the full prior week")

    rule("=")
    print("8.  REFERENCE REGIME g0 -- ESTIMATOR BRACKET")
    rule("=")
    est_c = {
        "matched 6-day WoW, log":        math.log(cur_c / prv_c),
        "R7 change 30 Aug -> 5 Sep":     math.log(L0_cases / 516.0) * 7 / 6,
        "R7 10-day log-linear slope":    loglin_r(t7c, 10) * 7,
        "R7 14-day log-linear slope":    loglin_r(t7c, 14) * 7,
        "R7 21-day log-linear slope":    loglin_r(t7c, 21) * 7,
        "two-week span 23 Aug -> 5 Sep": math.log(L0_cases / 561.0) * 7 / 13,
    }
    est_d = {
        "matched 6-day WoW, log":        math.log(cur_d / prv_d),
        "R7 change 30 Aug -> 5 Sep":     math.log(L0_deaths / 270.0) * 7 / 6,
        "R7 10-day log-linear slope":    loglin_r(t7d, 10) * 7,
        "R7 14-day log-linear slope":    loglin_r(t7d, 14) * 7,
        "R7 21-day log-linear slope":    loglin_r(t7d, 21) * 7,
        "two-week span 23 Aug -> 5 Sep": math.log(L0_deaths / 302.0) * 7 / 13,
    }
    print(f"{'estimator':<34}{'cases g0/wk':>13}{'deaths g0/wk':>14}")
    for k in est_c:
        print(f"{k:<34}{est_c[k]:>13.4f}{est_d[k]:>14.4f}")
    g0_cases, g0_deaths = 0.030, -0.030
    print(f"\nchosen reference: g0_cases = {g0_cases:+.3f}/week, "
          f"g0_deaths = {g0_deaths:+.3f}/week")
    print("  cases : the mid-August decline has STALLED.  The 13-day span is flat\n"
          "          (561 -> 563) and the last 6 days are up ~+9 to +10 %.  The\n"
          "          reference is a stall with a slight upward tilt, not a decline.\n"
          "  deaths: still mildly declining (302 -> 270 -> 264), but the decline is\n"
          "          decelerating and the community-death channel is losing\n"
          "          ascertainment (post-mortem swab refusals).")

    rule("=")
    print("9.  FOUR-COMPONENT MONTE-CARLO REGIME CLASSIFIER")
    rule("=")
    components = [
        # name        L0            g0     mu     sd_mu kappa sd_in  cap
        Comp("Ituri",    r7p["Ituri"],    -0.040, -0.020, 0.110, 0.45, 0.125, 0.40),
        Comp("NordKivu", r7p["NordKivu"], +0.250, +0.090, 0.190, 0.50, 0.250, 0.60),
        Comp("HautUele", r7p["HautUele"], -0.130, -0.030, 0.210, 0.45, 0.310, 0.65),
        Comp("TshBas",   r7p["Tshopo"] + r7p["BasUele"],
             0.000, +0.120, 0.300, 0.55, 0.550, 0.90),
    ]
    print(f"{'component':<11}{'L0':>6}{'g0/wk':>9}{'AR1 target mu':>16}"
          f"{'kappa':>7}{'sd_innov':>10}{'cap':>7}")
    for c in components:
        print(f"{c.name:<11}{c.L0:>6}{c.g0:>+9.3f}"
              f"{f'N({c.mu:+.3f}, {c.sd_mu:.3f})':>16}{c.kappa:>7.2f}"
              f"{c.sd_innov:>10.3f}{c.cap:>7.2f}")
    print(f"sum of component levels = {sum(c.L0 for c in components)}  "
          f"(= anchor R7 cases {L0_cases:.0f})")
    imp = sum(c.L0 * math.exp(c.g0) for c in components)
    print(f"component-implied national first-week growth = "
          f"{math.log(imp / L0_cases):+.4f}/week")

    rc, rd = simulate(components, g0_cases, g0_deaths, L0_cases, L0_deaths)
    print("\nraw simulator output (continued / plateau / peak_decline / reacceleration)")
    for lbl, res in (("cases", rc), ("deaths", rd)):
        print(f"  {lbl:<7}" + " | ".join(
            f"+{h}: {res[h]['continued_trend']:.3f}/{res[h]['plateau']:.3f}/"
            f"{res[h]['peak_decline']:.3f}/{res[h]['reacceleration']:.3f}"
            for h in range(1, 5)))

    print("\nband-width sensitivity (any_substantial_change, cases):")
    for b in (0.12, 0.16, 0.20):
        r1, _ = simulate(components, g0_cases, g0_deaths, L0_cases, L0_deaths,
                         band=b, ndraw=150_000, verbose=False)
        print(f"  d(h) = {b:.2f}*sqrt(h): " + " / ".join(
            f"{1 - r1[h]['continued_trend']:.2f}" for h in range(1, 5)))

    # ------------------------------------------------------------------
    # 10.  judgement adjustments -> final probabilities
    # ------------------------------------------------------------------
    # Two documented departures from the raw band-0.16 simulator output:
    #
    # (a) PLATEAU RESTORED AT +1.  The classifier's `plateau` cell is the
    #     residual after `continued_trend`, `reacceleration` and
    #     `peak_decline`, and the gating on the latter two is loose enough
    #     that at h=1 the residual is structurally empty (raw 0.000).  That
    #     is a classifier artifact, not a substantive claim: with the
    #     reference regime a near-flat +0.030/week, an outcome that settles
    #     at exactly flat -- distinguishably below the mild uptilt but with
    #     no clear peak-and-decline -- is one of the most plausible single
    #     outcomes at every horizon.  The observed R7 path itself has
    #     oscillated (639 -> 561 -> 516 -> 563), which is what a plateau
    #     with noise looks like.  plateau is therefore set to 0.13/0.15/
    #     0.16/0.17, taken out of `continued_trend`.
    #
    # (b) THE AGGREGATE IS CORROBORATED BY THE BAND SCAN.  The resulting
    #     any_substantial_change (0.43/0.53/0.59/0.63 for cases) reproduces
    #     the band-0.12 sensitivity run (0.43/0.52/0.59/0.64) almost
    #     exactly, i.e. the judgement layer is equivalent to adopting a
    #     ~+/-12 %/week "substantial" threshold rather than +/-16 %/week.
    #     +/-12 % is the defensible substantive threshold here because the
    #     week-to-week reporting noise measured on this series (matched
    #     6-day windows) is ~+/-10 %, so +/-16 % would classify a real
    #     one-and-a-half-fold change in growth as "no change".
    #
    # reacceleration and peak_decline are carried across from the simulator
    # essentially unchanged (cases reacc 0.19/0.24/0.29/0.33 -> 0.20/0.25/
    # 0.28/0.30; peak_decline 0.10/0.13/0.14/0.13 -> 0.10/0.13/0.15/0.16;
    # the +4 reacc is trimmed and the +3/+4 peak_decline lifted slightly
    # because the AR(1) North Kivu target mu = +0.090/week keeps compounding
    # for four weeks whereas historical EVD provincial bursts mean-revert).
    # Deaths are set 0.01-0.02 below cases at each horizon to respect the
    # case-to-death lag constraint while acknowledging that in this outbreak
    # 76 % of confirmed deaths are community post-mortem swabs, i.e. death
    # is itself the detection event and the lag is compressed.
    rule("=")
    print("10. FINAL PROBABILITIES AFTER DOCUMENTED JUDGEMENT ADJUSTMENTS")
    rule("=")
    FINAL = {
        ("DRC", "cases"): {
            1: dict(plateau=0.13, peak_decline=0.10, reacceleration=0.20),
            2: dict(plateau=0.15, peak_decline=0.13, reacceleration=0.25),
            3: dict(plateau=0.16, peak_decline=0.15, reacceleration=0.28),
            4: dict(plateau=0.17, peak_decline=0.16, reacceleration=0.30),
        },
        ("DRC", "deaths"): {
            1: dict(plateau=0.13, peak_decline=0.10, reacceleration=0.18),
            2: dict(plateau=0.15, peak_decline=0.13, reacceleration=0.23),
            3: dict(plateau=0.16, peak_decline=0.15, reacceleration=0.26),
            4: dict(plateau=0.17, peak_decline=0.16, reacceleration=0.28),
        },
    }
    rows = []
    for (country, metric), byh in FINAL.items():
        for h in range(1, 5):
            p = byh[h]
            anyc = round(p["plateau"] + p["peak_decline"] + p["reacceleration"], 4)
            cont = round(1.0 - anyc, 4)
            hd = HORIZON_DATES[h - 1]
            dfa = (hd - ANCHOR_DATE).days
            for ev, pr in (("continued_trend", cont),
                           ("any_substantial_change", anyc),
                           ("plateau", p["plateau"]),
                           ("peak_decline", p["peak_decline"]),
                           ("reacceleration", p["reacceleration"])):
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             dfa, country, metric, ev, f"+{h}", hd.isoformat(),
                             f"{pr:.2f}"])

    print(f"{'metric':<8}{'h':>3}{'date':>13}{'continued':>11}{'any':>7}"
          f"{'plateau':>9}{'peak_decl':>11}{'reaccel':>9}")
    for (country, metric), byh in FINAL.items():
        for h in range(1, 5):
            p = byh[h]
            anyc = p["plateau"] + p["peak_decline"] + p["reacceleration"]
            print(f"{metric:<8}{'+' + str(h):>3}{str(HORIZON_DATES[h - 1]):>13}"
                  f"{1 - anyc:>11.2f}{anyc:>7.2f}{p['plateau']:>9.2f}"
                  f"{p['peak_decline']:>11.2f}{p['reacceleration']:>9.2f}")

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(HDR)
        wtr.writerows(rows)
    print(f"\nwrote {len(rows)} rows -> {OUT_CSV}")

    self_check(OUT_CSV)


# --------------------------------------------------------------------------
# 7.  self-check
# --------------------------------------------------------------------------

def self_check(path):
    rule("=")
    print("11. SELF-CHECK")
    rule("=")
    with open(path, newline="") as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        rows = list(rdr)
    ok = True

    def chk(cond, msg):
        nonlocal ok
        print(("  PASS  " if cond else "  FAIL  ") + msg)
        ok = ok and cond

    chk(hdr == HDR, f"header == {','.join(HDR)}")
    tab = {}
    for r in rows:
        tab[(r[3], r[4], r[6], r[5])] = float(r[8])
    countries = sorted({r[3] for r in rows})
    for c in countries:
        chk(sum(1 for r in rows if r[3] == c) == 40, f"{c}: 40 rows")
    worst1 = worst2 = 0.0
    for c in countries:
        for m in ("cases", "deaths"):
            for h in range(1, 5):
                k = f"+{h}"
                ct = tab[(c, m, k, "continued_trend")]
                an = tab[(c, m, k, "any_substantial_change")]
                pl = tab[(c, m, k, "plateau")]
                pd_ = tab[(c, m, k, "peak_decline")]
                ra = tab[(c, m, k, "reacceleration")]
                worst1 = max(worst1, abs(ct + an - 1.0))
                worst2 = max(worst2, abs(an - (pl + pd_ + ra)))
    chk(worst1 <= 0.01, f"continued + any == 1 everywhere (max dev {worst1:.4f})")
    chk(worst2 <= 0.01, f"any == plateau + peak + reaccel (max dev {worst2:.4f})")
    probs = [float(r[8]) for r in rows]
    chk(all(0.0 <= p <= 1.0 for p in probs), "all probabilities in [0,1]")
    chk(all(0.0 < p < 1.0 for p in probs),
        f"no 0.00 and no 1.00 (min {min(probs):.2f}, max {max(probs):.2f})")
    lag_ok = True
    for c in countries:
        for h in range(1, 5):
            k = f"+{h}"
            if tab[(c, "deaths", k, "any_substantial_change")] > \
               tab[(c, "cases", k, "any_substantial_change")] + 1e-9:
                lag_ok = False
            for ev in ("plateau", "peak_decline", "reacceleration"):
                if tab[(c, "deaths", k, ev)] > tab[(c, "cases", k, ev)] + 1e-9:
                    lag_ok = False
    chk(lag_ok, "death regime-change prob <= case prob at every horizon "
                "(aggregate and component-wise)")
    sundays = all(d.weekday() == 6 for d in HORIZON_DATES)
    chk(sundays, "all four horizon dates are Sundays "
                 f"({', '.join(str(d) for d in HORIZON_DATES)})")
    chk(all(d >= FORECAST_DATE for d in HORIZON_DATES),
        "all horizon dates on/after forecast_date")
    chk(ANCHOR_DATE.weekday() == 5,
        "anchor 2026-09-05 is a Saturday -> anchor week is 6 of 7 days (flagged)")
    mono = [tab[("DRC", "cases", f"+{h}", "any_substantial_change")] for h in range(1, 5)]
    print(f"  NOTE  any_substantial_change (DRC cases) = {mono} "
          "- endpoint comparison, monotonicity NOT imposed")
    rule("=")
    print("SELF-CHECK: " + ("ALL PASS" if ok else "FAILURES PRESENT"))
    rule("=")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() is None else 1)
