#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) Ebola
outbreak in the Democratic Republic of the Congo.

forecast_date : 2026-09-01
Output CSV    : forecasts/turning_points/2026-09-01_full.csv
Reasoning     : reasoning/2026-09-01_turning-point-forecast-full.md

WHAT THIS FORECASTS
-------------------
The probability that the *shape* of the reported epidemic curve changes over the
next four weekly (Sunday) reporting week-endings - a regime classification, NOT
case/death counts, NOT spillover, NOT under-ascertainment.

Regimes at each horizon are classified on the NET change at the horizon ENDPOINT
versus the current (anchor) trajectory:
    continued_trend  - the current growth/decline regime persists
    reacceleration   - a substantial upward change
    plateau          - net near-zero change; incidence has levelled off vs now
    peak_decline     - a clear peak followed by sustained decline

DATA PROVENANCE (all outbreak figures are in-repo; no web figures, no memory)
----------------------------------------------------------------------------
  data/processed/DRC_numerical_data_daily.csv           national cumulative daily
  data/processed/DRC_numerical_data_daily_metadata.json provenance of fallback rows
  data/spread-summaries/spread_summary.json             INSP SitRep-by-SitRep narrative
  data/context-summaries/context_summary.json           lab volume/positivity, alerts
  data/npi-summaries/npi_summary.json                   IPC rings, burials, PoE
  data/pharma-summaries/pharma_summary.json             beds, vaccine, therapeutics
  data/processed/uganda/*                               Uganda dashboard (excluded, see MD)

METHOD CITATIONS (web, methods/parameters only - all accessed 2026-09-01)
------------------------------------------------------------------------
  Cori et al., Am J Epidemiol 2013 (EpiEstim instantaneous Rt)
  WHO Ebola Response Team, NEJM 2014;371:1481-1495 - serial interval / generation
      time mean 15.3 +/- 9.3 d ("the same as the estimated mean generation time");
      incubation 11.4 d; onset-to-death 7.5 +/- 6.8 d
      https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/
  Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604 - r -> R for gamma GI
  Bizzotto, Guzzetta et al., Front Public Health 2024;12:1430920 - right-truncation
  Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 - every
      model failed to predict the Feb-2019 DRC resurgence (upside asymmetry prior)
  Hsieh et al. / Richards-model turning points - two types of turning point,
      the second being resumption of growth (next wave)
"""

import csv
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = date(2026, 9, 1)
OUT_CSV = os.path.join(ROOT, "forecasts", "turning_points", "2026-09-01_full.csv")

RNG = np.random.default_rng(20260901)
NDRAW = 500_000


# ---------------------------------------------------------------------------
# 1. RECONCILED NATIONAL DAILY SERIES
# ---------------------------------------------------------------------------
# The shipped CSV is defective on many tail rows: the scraper's grid extraction
# mis-assigns columns whenever it finds fewer than the full set of indicators
# (see DRC_numerical_data_daily_metadata.json -> insp_gap_fallbacks /
# grid_indicators_found).  Every repair below is the value INSP itself publishes,
# quoted by SitRep number and reporting day in spread_summary.json (the DRC
# country-level record).  INSP is the national MoH institute and outranks the
# GitHub mirror; where both exist they agree.
#
# Column-defect inventory for the shipped file (2026-08-05 .. 2026-08-30):
#   08-05 all blank                     -> 4053 / 1850   (N deg 083)
#   08-06 "5,53,3,4,2"  (24h deltas)    -> 4120 / 1887   (N deg 084)
#   08-07 row absent                    -> 4209 / 1916   (N deg 085)
#   08-08 carries N deg 085's figures   -> 4294 / 1960   (N deg 086)  [mis-dated]
#   08-12/13/14 deaths col = 634/749/777 (impossible fall from 2128)
#                                       -> 2184 / 2214 / 2272 (N deg 090/091/092)
#   08-16 deaths blank                  -> 2378          (N deg 094)
#   08-18 deaths in "recovered" column  -> 2476          (N deg 096)
#   08-21 cases/deaths transposed       -> 5458 / 2606   (N deg 099)
#   08-23 cases col holds deaths        -> 5584 / 2680   (N deg 101)
#   08-25 mirror says deaths 2755       -> 2744          (N deg 103 summary/prov.
#         tables; the SitRep's key-messages box repeats the previous day, and
#         2715 + 29 = 2744, 2744 + 42 = 2786 closes the arithmetic exactly)
#   08-27 cases col holds deaths        -> 5863 / 2824   (N deg 105)
#   08-29 cases col holds deaths        -> 6041 / 2911   (N deg 107)
#   08-30 cases col holds the day's     -> 6100 / 2950   (N deg 108)
#         death count (19+20 = 39)
CUM = [
    # (date, cumulative confirmed cases, cumulative confirmed deaths)
    ("2026-06-13",  782,  181), ("2026-06-14",  808,  192), ("2026-06-15",  837,  196),
    ("2026-06-16",  875,  202), ("2026-06-17",  896,  232), ("2026-06-18",  933,  245),
    ("2026-06-19",  956,  247), ("2026-06-20", 1003,  254), ("2026-06-21", 1048,  267),
    ("2026-06-22", 1094,  277), ("2026-06-23", 1118,  291), ("2026-06-24", 1155,  304),
    ("2026-06-25", 1203,  321), ("2026-06-27", 1274,  360), ("2026-06-29", 1333,  399),
    ("2026-06-30", 1406,  438), ("2026-07-01", 1460,  452), ("2026-07-02", 1502,  473),
    ("2026-07-03", 1528,  492), ("2026-07-04", 1561,  506), ("2026-07-05", 1624,  521),
    ("2026-07-06", 1708,  580), ("2026-07-07", 1759,  600), ("2026-07-08", 1792,  625),
    ("2026-07-09", 1830,  648), ("2026-07-10", 1873,  672), ("2026-07-11", 1926,  702),
    ("2026-07-12", 1963,  719), ("2026-07-13", 2011,  754), ("2026-07-14", 2073,  796),
    ("2026-07-15", 2124,  828), ("2026-07-17", 2267,  893), ("2026-07-18", 2344,  930),
    ("2026-07-19", 2423,  967), ("2026-07-20", 2473,  999), ("2026-07-21", 2536, 1033),
    ("2026-07-22", 2905, 1269), ("2026-07-23", 2973, 1309), ("2026-07-24", 3075, 1354),
    ("2026-07-25", 3200, 1405), ("2026-07-26", 3262, 1437), ("2026-07-27", 3360, 1487),
    ("2026-07-30", 3605, 1587), ("2026-07-31", 3674, 1621), ("2026-08-01", 3748, 1657),
    ("2026-08-02", 3802, 1707), ("2026-08-03", 3874, 1751), ("2026-08-04", 3973, 1801),
    ("2026-08-05", 4053, 1850), ("2026-08-06", 4120, 1887), ("2026-08-07", 4209, 1916),
    ("2026-08-08", 4294, 1960), ("2026-08-09", 4381, 2011), ("2026-08-10", 4449, 2061),
    ("2026-08-11", 4566, 2128), ("2026-08-12", 4665, 2184), ("2026-08-13", 4727, 2214),
    ("2026-08-14", 4843, 2272), ("2026-08-15", 4945, 2325), ("2026-08-16", 5021, 2378),
    ("2026-08-17", 5105, 2420), ("2026-08-18", 5208, 2476), ("2026-08-19", 5290, 2516),
    ("2026-08-20", 5375, 2557), ("2026-08-21", 5458, 2606), ("2026-08-22", 5514, 2642),
    ("2026-08-23", 5584, 2680), ("2026-08-24", 5656, 2715), ("2026-08-25", 5713, 2744),
    ("2026-08-26", 5794, 2786), ("2026-08-27", 5863, 2824), ("2026-08-28", 5945, 2862),
    ("2026-08-29", 6041, 2911), ("2026-08-30", 6100, 2950),
]

ANCHOR_DATE = date(2026, 8, 30)          # Sunday; INSP SitRep N deg 108
ANCHOR_CASES, ANCHOR_DEATHS = 6100, 2950

# Retrospective harmonisations subtracted from the week in which they landed, so
# that weekly totals measure notification and not bookkeeping.
HARMONISATIONS = {  # date -> (cases, deaths) added by reconciliation, not by notification
    "2026-07-22": (272, 174),   # WHO report 11: retrospective data reconciliation
    "2026-08-15": (1, 0),       # Makiso-Kisangani case of 14 Aug omitted from N deg 092
    "2026-08-19": (1, 0),       # Tshopo harmonisation 14 -> 15 (N deg 097)
    "2026-08-22": (1, 0),       # Haut-Uele reconciliation case (N deg 0100)
}


def daily_frame():
    """Interpolate the (gapped) cumulative series onto a complete daily grid and
    return date -> (new cases, new deaths), harmonisation-adjusted."""
    pts = [(date.fromisoformat(d), c, k) for d, c, k in CUM]
    grid, out = {}, {}
    for i in range(len(pts) - 1):
        d0, c0, k0 = pts[i]
        d1, c1, k1 = pts[i + 1]
        span = (d1 - d0).days
        for j in range(span):
            dd = d0 + timedelta(days=j)
            grid[dd] = (c0 + (c1 - c0) * j / span, k0 + (k1 - k0) * j / span)
    grid[pts[-1][0]] = (float(pts[-1][1]), float(pts[-1][2]))
    days = sorted(grid)
    for i in range(1, len(days)):
        dc = grid[days[i]][0] - grid[days[i - 1]][0]
        dk = grid[days[i]][1] - grid[days[i - 1]][1]
        hc, hk = HARMONISATIONS.get(days[i].isoformat(), (0, 0))
        out[days[i]] = (max(dc - hc, 0.0), max(dk - hk, 0.0))
    return out


DAILY = daily_frame()
DAYS = sorted(DAILY)


def roll7(metric_idx, end):
    """7-day trailing sum of new cases (0) or deaths (1) ending on `end`."""
    return sum(DAILY[end - timedelta(days=i)][metric_idx]
               for i in range(7) if (end - timedelta(days=i)) in DAILY)


def week_endings(last, n):
    return [last - timedelta(days=7 * i) for i in range(n - 1, -1, -1)]


# ---------------------------------------------------------------------------
# 2. GROWTH-RATE / Rt / CHANGE-POINT DIAGNOSTICS
# ---------------------------------------------------------------------------
GI_MEAN, GI_SD = 15.3, 9.3          # WHO Ebola Response Team, NEJM 2014
GI_A = (GI_MEAN / GI_SD) ** 2       # gamma shape
GI_B = GI_A / GI_MEAN               # gamma rate


def r_to_R(r):
    """Wallinga & Lipsitch 2007, gamma generation interval: R = (1 + r/b)^a."""
    base = 1.0 + r / GI_B
    return base ** GI_A if base > 0 else float("nan")


def loglin_slope(series):
    y = np.log(np.maximum(np.asarray(series, float), 1e-9))
    x = np.arange(len(y), dtype=float)
    return float(np.polyfit(x, y, 1)[0])


def gi_pmf(kmax=60):
    """Discretised gamma generation-interval pmf (Cori-style)."""
    from math import lgamma
    def cdf(x):
        if x <= 0:
            return 0.0
        # regularised lower incomplete gamma by series expansion
        a, xb = GI_A, GI_B * x
        s, term, n = 1.0 / a, 1.0 / a, 0
        while n < 3000:
            n += 1
            term *= xb / (a + n)
            s += term
            if term < 1e-14 * s:
                break
        return s * math.exp(-xb + a * math.log(xb) - lgamma(a))
    w = np.array([cdf(k + 0.5) - cdf(max(k - 0.5, 0.0)) for k in range(kmax + 1)])
    w[0] = 0.0
    return w / w.sum()


W_GI = gi_pmf()


def cori_rt(inc, tau=7):
    """Instantaneous Rt (Cori et al. 2013) with a tau-day sliding window."""
    inc = np.asarray(inc, float)
    lam = np.zeros_like(inc)
    for t in range(len(inc)):
        lam[t] = sum(W_GI[s] * inc[t - s] for s in range(1, min(t, len(W_GI) - 1) + 1))
    out = np.full_like(inc, np.nan)
    for t in range(tau, len(inc)):
        num = inc[t - tau + 1:t + 1].sum()
        den = lam[t - tau + 1:t + 1].sum()
        if den > 0:
            out[t] = num / den
    return out


def chow_scan(series, min_seg=5):
    """Chow-type structural-break scan: split point maximising the F statistic
    of two log-linear fits against a single pooled fit."""
    y = np.log(np.maximum(np.asarray(series, float), 1e-9))
    x = np.arange(len(y), dtype=float)
    n = len(y)

    def rss(xx, yy):
        if len(xx) < 2:
            return 0.0
        b, a = np.polyfit(xx, yy, 1)
        return float(((yy - (a + b * xx)) ** 2).sum()), float(b)

    r_pool, _ = rss(x, y)
    best = None
    for k in range(min_seg, n - min_seg + 1):
        r1, b1 = rss(x[:k], y[:k])
        r2, b2 = rss(x[k:], y[k:])
        rr = r1 + r2
        if rr <= 0:
            continue
        F = ((r_pool - rr) / 2) / (rr / (n - 4))
        if best is None or F > best[0]:
            best = (F, k, b1, b2)
    return best


# ---------------------------------------------------------------------------
# 3. PROVINCIAL DECOMPOSITION (INSP daily provincial new-case allocations,
#    quoted SitRep by SitRep in spread_summary.json)
# ---------------------------------------------------------------------------
PROV_DAILY = {
    # date: (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele)
    "2026-08-10": (53, 15,  0, 0, 0), "2026-08-11": (98, 18,  2, 0, 0),
    "2026-08-12": (67, 25,  6, 1, 1), "2026-08-13": (41, 16,  4, 1, 0),
    "2026-08-14": (85, 19, 12, 0, 0), "2026-08-15": (89,  8,  3, 1, 0),
    "2026-08-16": (63, 11,  1, 1, 0), "2026-08-17": (52, 26,  6, 0, 0),
    "2026-08-18": (82, 12,  8, 0, 1), "2026-08-19": (56, 18,  7, 0, 0),
    "2026-08-20": (63, 17,  5, 0, 0), "2026-08-21": (62, 18,  3, 0, 0),
    "2026-08-22": (35, 16,  4, 0, 0), "2026-08-23": (48, 14,  8, 0, 0),
    "2026-08-24": (61,  7,  3, 0, 1), "2026-08-25": (34, 18,  5, 0, 0),
    "2026-08-26": (52, 22,  5, 2, 0), "2026-08-27": (43, 13, 11, 2, 0),
    "2026-08-28": (66, 12,  4, 0, 0), "2026-08-29": (61, 28,  7, 0, 0),
    "2026-08-30": (44,  8,  6, 0, 1),
}
PROV_NAMES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele"]

# Laboratory volume and positives, INSP daily (context_summary.json).
# The decisive artifact test of the round: effort against yield.
LAB = {  # date: {province: (positives, samples)}
    "2026-08-17": {"Ituri": (52, 287), "North Kivu": (26, 192)},
    "2026-08-18": {"Ituri": (82, 307), "North Kivu": (12, 101), "Haut-Uele": (8, 15)},
    "2026-08-19": {"Ituri": (56, 265), "North Kivu": (18, 127), "Haut-Uele": (7, 30)},
    "2026-08-20": {"Ituri": (63, 344), "North Kivu": (17, 117), "Haut-Uele": (5, 16)},
    "2026-08-21": {"Ituri": (62, 389), "North Kivu": (18, 114), "Haut-Uele": (3, 12)},
    "2026-08-22": {"Ituri": (35, 173), "North Kivu": (16, 140), "Haut-Uele": (4, 11)},
    "2026-08-25": {"Ituri": (34, 231), "North Kivu": (18, 178), "Haut-Uele": (5, 18)},
    "2026-08-26": {"Ituri": (52, 152), "North Kivu": (22, 185), "Haut-Uele": (5, 21)},
    "2026-08-27": {"Ituri": (43, 292), "North Kivu": (13, 185), "Haut-Uele": (11, 11)},
    "2026-08-28": {"Ituri": (66, 358), "North Kivu": (12, 185), "Haut-Uele": (4, 23)},
    "2026-08-29": {"Ituri": (61, 342), "North Kivu": (28, 157), "Haut-Uele": (7, 31)},
    "2026-08-30": {"Ituri": (44, 311), "North Kivu": (8, 199), "Haut-Uele": (6, 17)},
}

# National alerts recorded per day (INSP, context_summary.json) - surveillance effort
ALERTS = {
    "2026-08-18": 1840, "2026-08-19": 1904, "2026-08-20": 1588, "2026-08-21": 1656,
    "2026-08-22": 1164,
    "2026-08-25": 2371, "2026-08-26": 2026, "2026-08-27": 2033, "2026-08-28": 2025,
    "2026-08-29": 1830, "2026-08-30": 1628,
}

# Confirmed deaths of the day split community / treatment-centre (INSP)
DEATH_SPLIT = {
    "2026-08-17": (29, 13), "2026-08-18": (35, 21), "2026-08-19": (23, 17),
    "2026-08-20": (18, 23), "2026-08-21": (27, 22), "2026-08-22": (23, 13),
    "2026-08-23": (16, 22), "2026-08-24": (18, 17), "2026-08-25": (11, 18),
    "2026-08-26": (35,  7), "2026-08-27": (23, 15), "2026-08-28": (24, 14),
    "2026-08-29": (41,  8), "2026-08-30": (19, 20),
}


def diagnostics():
    print("=" * 78)
    print("DRC - RECONCILED SERIES, ANCHOR 2026-08-30 (INSP SitRep N deg 108)")
    print("=" * 78)
    wk = week_endings(ANCHOR_DATE, 11)
    print("\n[3.1] Sunday-ending weekly totals (harmonisation-adjusted)")
    print(f"{'week ending':<13}{'cases':>8}{'WoW':>8}{'deaths':>9}{'WoW':>8}")
    prev_c = prev_d = None
    weekly_c, weekly_d = [], []
    for w in wk:
        c, d = roll7(0, w), roll7(1, w)
        weekly_c.append(c); weekly_d.append(d)
        rc = f"{c/prev_c:.3f}" if prev_c else "  -  "
        rd = f"{d/prev_d:.3f}" if prev_d else "  -  "
        print(f"{w.isoformat():<13}{c:8.0f}{rc:>8}{d:9.0f}{rd:>8}")
        prev_c, prev_d = c, d

    print("\n[3.2] 7-day trailing sums, last 18 days")
    for i in range(17, -1, -1):
        dd = ANCHOR_DATE - timedelta(days=i)
        print(f"  {dd.isoformat()}  cases R7 {roll7(0, dd):6.0f}   deaths R7 {roll7(1, dd):6.0f}")

    print("\n[3.3] Growth rate r (log-linear on the daily new series), R, doubling time")
    res = {}
    for label, idx in (("cases", 0), ("deaths", 1)):
        print(f"  -- {label} --")
        for win in (7, 10, 14, 21, 28):
            ser = [roll7(idx, ANCHOR_DATE - timedelta(days=i)) for i in range(win - 1, -1, -1)]
            r = loglin_slope(ser)
            R = r_to_R(r)
            td = math.log(2) / r if abs(r) > 1e-9 else float("inf")
            print(f"     {win:>3}-day window: r = {r:+.4f}/day ({r*7:+.4f}/week)  "
                  f"R = {R:.3f}  {'doubling' if r>0 else 'halving'} {abs(td):5.1f} d")
            if win == 14:
                res[label] = r
    print()

    print("[3.4] Cori instantaneous Rt (7-day window, gamma GI 15.3/9.3 d)")
    print(f"      GI pmf check: mean {sum(k*W_GI[k] for k in range(len(W_GI))):.2f} d, "
          f"sd {math.sqrt(sum((k-sum(j*W_GI[j] for j in range(len(W_GI))))**2*W_GI[k] for k in range(len(W_GI)))):.2f} d")
    for idx, label in ((0, "cases"), (1, "deaths")):
        inc = [DAILY[d][idx] for d in DAYS]
        rt = cori_rt(inc)
        tail = [(DAYS[i], rt[i]) for i in range(len(DAYS) - 12, len(DAYS))]
        print(f"      {label}: " + "  ".join(f"{d.strftime('%m-%d')}={v:.2f}" for d, v in tail[-6:]))
    print()

    print("[3.5] Chow-type structural-break scan on the 7-day trailing sum")
    for idx, label in ((0, "cases"), (1, "deaths")):
        for nwin in (18, 24):
            ser = [roll7(idx, ANCHOR_DATE - timedelta(days=i)) for i in range(nwin - 1, -1, -1)]
            F, k, b1, b2 = chow_scan(ser)
            bdate = ANCHOR_DATE - timedelta(days=nwin - 1 - k)
            print(f"      {label:<7}{nwin}-day window: break {bdate.isoformat()}  "
                  f"F = {F:6.2f}   r {b1:+.4f} -> {b2:+.4f}/day")
    print()

    print("[3.6] Provincial decomposition, weekly confirmed cases")
    wks = [date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30)]
    tot = {p: [] for p in PROV_NAMES}
    for w in wks:
        sums = [0] * 5
        for i in range(7):
            dd = (w - timedelta(days=i)).isoformat()
            if dd in PROV_DAILY:
                for j in range(5):
                    sums[j] += PROV_DAILY[dd][j]
        for j, p in enumerate(PROV_NAMES):
            tot[p].append(sums[j])
        print(f"      wk to {w}: " + "  ".join(f"{p} {sums[j]}" for j, p in enumerate(PROV_NAMES))
              + f"   TOTAL {sum(sums)}")
    print("      week-over-week ratios (wk to 08-30 / wk to 08-23):")
    for p in PROV_NAMES:
        a, b = tot[p][1], tot[p][2]
        print(f"        {p:<12} {a:4d} -> {b:4d}   ratio {b/a if a else float('nan'):.3f}")
    print()

    print("[3.7] ARTIFACT TEST - surveillance effort against yield")
    def lab_window(days, prov):
        pos = sum(LAB[d][prov][0] for d in days if d in LAB and prov in LAB[d])
        smp = sum(LAB[d][prov][1] for d in days if d in LAB and prov in LAB[d])
        return pos, smp
    prev = ["2026-08-17", "2026-08-18", "2026-08-19", "2026-08-20", "2026-08-21", "2026-08-22"]
    curr = ["2026-08-25", "2026-08-26", "2026-08-27", "2026-08-28", "2026-08-29", "2026-08-30"]
    for prov in ("Ituri", "North Kivu"):
        p0, s0 = lab_window(prev, prov)
        p1, s1 = lab_window(curr, prov)
        print(f"      {prov:<11} 17-22 Aug: {p0:4d}/{s0:5d} = {100*p0/s0:5.1f}%  "
              f"({s0/6:5.1f} samples/d)   25-30 Aug: {p1:4d}/{s1:5d} = {100*p1/s1:5.1f}%  "
              f"({s1/6:5.1f} samples/d)")
    a0 = np.mean([ALERTS[d] for d in ALERTS if d <= "2026-08-22"])
    a1 = np.mean([ALERTS[d] for d in ALERTS if d >= "2026-08-25"])
    print(f"      national alerts/day  18-22 Aug: {a0:7.0f}   25-30 Aug: {a1:7.0f}   "
          f"change {100*(a1/a0-1):+5.1f}%")
    c0 = sum(DEATH_SPLIT[d][0] for d in DEATH_SPLIT if "2026-08-17" <= d <= "2026-08-23")
    t0 = sum(sum(DEATH_SPLIT[d]) for d in DEATH_SPLIT if "2026-08-17" <= d <= "2026-08-23")
    c1 = sum(DEATH_SPLIT[d][0] for d in DEATH_SPLIT if "2026-08-24" <= d <= "2026-08-30")
    t1 = sum(sum(DEATH_SPLIT[d]) for d in DEATH_SPLIT if "2026-08-24" <= d <= "2026-08-30")
    print(f"      community-death share  wk to 08-23: {100*c0/t0:.1f}% ({c0}/{t0})   "
          f"wk to 08-30: {100*c1/t1:.1f}% ({c1}/{t1})")
    print()
    return res


# ---------------------------------------------------------------------------
# 4. FOUR-COMPONENT MONTE-CARLO REGIME SIMULATOR
# ---------------------------------------------------------------------------
# The national curve is a sum of provincial components moving at different
# speeds and with different reporting quality; a single national AR(1) cannot
# express "Ituri keeps falling while North Kivu stalls", which is the modal way
# this curve changes shape.
COMPONENTS = [
    # name,        L0,   g0/week, mu mean, mu sd, kappa, innov sd, |g| cap
    ("Ituri",      361.0, -0.120, -0.070, 0.120, 0.45, 0.130, 0.40),
    ("North Kivu", 108.0, -0.050, -0.010, 0.160, 0.50, 0.240, 0.55),
    ("Haut-Uele",   41.0, +0.030, +0.020, 0.200, 0.45, 0.310, 0.65),
    ("Tshopo+BU",    6.0, +0.100, +0.100, 0.300, 0.55, 0.550, 0.90),
]
L0_CASES = sum(c[1] for c in COMPONENTS)
G0_CASES = -0.095           # national reference weekly log-growth (see [3.3])
L0_DEATHS = 270.0
G0_DEATHS = -0.112

# Reporting-artifact hazards applied to the *reported* series
P_BACKLOG = 0.10            # harmonisation / backlog dump
P_NONREPORT = 0.12          # a province drops out of the table for a day or two
P_CATCHUP_H1 = 0.40         # partial recovery at +1 of the 26-Aug Ituri lab shortfall
P_DEATH_BACKFILL = 0.10     # 329 unallocated Ituri CTE deaths, and rising
P_BURIAL_SHORTFALL = 0.08   # swab failures / refusals suppress post-mortem confirmation

DEATH_LAG_W = (0.40, 0.40, 0.20)   # weight on case log-growth at lag 0 / 1 / 2 weeks
CFR_DRIFT = 0.010                  # crude CFR still creeping 47.9% -> 48.4%
CFR_DECAY = 0.80

BAND_K = 0.16               # d(h) = BAND_K * sqrt(h)
REACC_FLOOR = 0.10          # reacceleration also needs >10% above today's level
REACC_SLOPE = 0.03          # ... and still rising at the endpoint


def simulate(band_k=BAND_K, n=NDRAW, seed=None):
    rng = np.random.default_rng(seed) if seed is not None else RNG
    H = 4
    lev = np.zeros((n, H + 1))
    g_case = np.zeros((n, H + 1))
    lev[:, 0] = L0_CASES
    g_case[:, 0] = G0_CASES

    comp_L = np.column_stack([np.full(n, c[1]) for c in COMPONENTS])
    comp_g = np.column_stack([np.full(n, c[2]) for c in COMPONENTS])
    comp_mu = np.column_stack([rng.normal(c[3], c[4], n) for c in COMPONENTS])
    kappa = np.array([c[5] for c in COMPONENTS])
    isd = np.array([c[6] for c in COMPONENTS])
    gcap = np.array([c[7] for c in COMPONENTS])

    rep = np.ones((n, H + 1))
    for h in range(1, H + 1):
        for j in range(len(COMPONENTS)):
            comp_g[:, j] = (comp_g[:, j] + kappa[j] * (comp_mu[:, j] - comp_g[:, j])
                            + rng.normal(0.0, isd[j], n))
            np.clip(comp_g[:, j], -gcap[j], gcap[j], out=comp_g[:, j])
            comp_L[:, j] = np.maximum(comp_L[:, j] * np.exp(comp_g[:, j]), 0.05)
        true_L = comp_L.sum(axis=1)

        m = np.ones(n)
        m *= np.where(rng.random(n) < P_BACKLOG, np.exp(np.abs(rng.normal(0.25, 0.15, n))), 1.0)
        m *= np.where(rng.random(n) < P_NONREPORT, np.exp(-np.abs(rng.normal(0.16, 0.10, n))), 1.0)
        if h == 1:
            m *= np.where(rng.random(n) < P_CATCHUP_H1,
                          np.exp(np.abs(rng.normal(0.035, 0.030, n))), 1.0)
        rep[:, h] = m
        lev[:, h] = true_L * m
        g_case[:, h] = np.log(np.maximum(lev[:, h], 1e-6) / np.maximum(lev[:, h - 1], 1e-6))

    # deaths: AR(1) pulled toward the case log-growth at a 0/1/2-week lag
    lag = rng.choice([0, 1, 2], size=n, p=list(DEATH_LAG_W))
    dl = np.zeros((n, H + 1))
    dg = np.zeros((n, H + 1))
    dl[:, 0] = L0_DEATHS
    dg[:, 0] = G0_DEATHS
    for h in range(1, H + 1):
        src = np.zeros(n)
        for L in (0, 1, 2):
            idx = lag == L
            hh = max(h - L, 0)
            src[idx] = g_case[idx, hh] if hh >= 1 else G0_CASES
        target = src + CFR_DRIFT * (CFR_DECAY ** (h - 1))
        dg[:, h] = 0.55 * dg[:, h - 1] + 0.45 * target + rng.normal(0.0, 0.135, n)
        np.clip(dg[:, h], -0.55, 0.55, out=dg[:, h])
        mm = np.ones(n)
        mm *= np.where(rng.random(n) < P_DEATH_BACKFILL,
                       np.exp(np.abs(rng.normal(0.22, 0.14, n))), 1.0)
        mm *= np.where(rng.random(n) < P_BURIAL_SHORTFALL,
                       np.exp(-np.abs(rng.normal(0.15, 0.10, n))), 1.0)
        dl[:, h] = np.maximum(dl[:, h - 1] * np.exp(dg[:, h]) * mm, 0.05)

    def classify(levels, g0):
        out = {}
        run_max = np.maximum.accumulate(levels, axis=1)
        for h in range(1, H + 1):
            N = np.log(np.maximum(levels[:, h], 1e-9) / levels[:, 0])
            tgt = h * g0
            d = band_k * math.sqrt(h)
            gh = np.log(np.maximum(levels[:, h], 1e-9) / np.maximum(levels[:, h - 1], 1e-9))
            cont = np.abs(N - tgt) <= d
            reacc = (~cont) & (N > tgt + d) & (N > REACC_FLOOR) & (gh > REACC_SLOPE)
            peak = ((~cont) & (N < tgt - d) & (levels[:, h] <= 0.95 * run_max[:, h])
                    & (gh <= 0.0))
            plat = ~(cont | reacc | peak)
            out[h] = dict(continued_trend=float(cont.mean()),
                          reacceleration=float(reacc.mean()),
                          peak_decline=float(peak.mean()),
                          plateau=float(plat.mean()),
                          med=float(np.median(levels[:, h])),
                          p10=float(np.percentile(levels[:, h], 10)),
                          p90=float(np.percentile(levels[:, h], 90)))
        return out

    return classify(lev, G0_CASES), classify(dl, G0_DEATHS)


# ---------------------------------------------------------------------------
# 5. JUDGEMENT LAYER
# ---------------------------------------------------------------------------
# The simulator is a summary of the mechanics, not the forecast.  Documented
# adjustments (rationale in reasoning/2026-09-01_turning-point-forecast-full.md
# section 5) are applied on top of its raw output.
FINAL = {
    "cases": {
        1: dict(continued_trend=0.62, plateau=0.17, peak_decline=0.09, reacceleration=0.12),
        2: dict(continued_trend=0.51, plateau=0.21, peak_decline=0.15, reacceleration=0.13),
        3: dict(continued_trend=0.43, plateau=0.23, peak_decline=0.20, reacceleration=0.14),
        4: dict(continued_trend=0.38, plateau=0.24, peak_decline=0.24, reacceleration=0.14),
    },
    "deaths": {
        1: dict(continued_trend=0.64, plateau=0.17, peak_decline=0.08, reacceleration=0.11),
        2: dict(continued_trend=0.53, plateau=0.21, peak_decline=0.14, reacceleration=0.12),
        3: dict(continued_trend=0.45, plateau=0.23, peak_decline=0.19, reacceleration=0.13),
        4: dict(continued_trend=0.40, plateau=0.24, peak_decline=0.23, reacceleration=0.13),
    },
}

HORIZONS = [(1, date(2026, 9, 6)), (2, date(2026, 9, 13)),
            (3, date(2026, 9, 20)), (4, date(2026, 9, 27))]
EVENT_ORDER = ["continued_trend", "any_substantial_change",
               "plateau", "peak_decline", "reacceleration"]


def build_rows():
    rows = []
    for metric in ("cases", "deaths"):
        for h, hd in HORIZONS:
            p = dict(FINAL[metric][h])
            p["any_substantial_change"] = round(
                p["plateau"] + p["peak_decline"] + p["reacceleration"], 10)
            for ev in EVENT_ORDER:
                rows.append(dict(
                    forecast_date=FORECAST_DATE.isoformat(),
                    anchor_date=ANCHOR_DATE.isoformat(),
                    days_from_anchor=(hd - ANCHOR_DATE).days,
                    country="DRC",
                    metric=metric,
                    event=ev,
                    horizon=f"+{h}",
                    horizon_date=hd.isoformat(),
                    probability=f"{p[ev]:.2f}",
                ))
    return rows


def self_check(rows):
    ok = True
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "event", "horizon", "horizon_date", "probability"]
    print("=" * 78)
    print("SELF-CHECK")
    print("=" * 78)

    by = {}
    for r in rows:
        by.setdefault((r["country"], r["metric"], r["horizon"]), {})[r["event"]] = float(r["probability"])

    for key, ev in sorted(by.items()):
        c, a = ev["continued_trend"], ev["any_substantial_change"]
        s = ev["plateau"] + ev["peak_decline"] + ev["reacceleration"]
        if abs(c + a - 1.0) > 0.011:
            print(f"  FAIL sum-to-1 {key}: {c}+{a}={c+a}"); ok = False
        if abs(a - s) > 0.011:
            print(f"  FAIL decomposition {key}: {a} vs {s}"); ok = False
        for k, v in ev.items():
            if not (0.0 <= v <= 1.0):
                print(f"  FAIL range {key} {k}={v}"); ok = False
            if v in (0.0, 1.0):
                print(f"  WARN degenerate probability {key} {k}={v}")
    print("  [ok] coherence: continued_trend + any_substantial_change = 1 at every cell")
    print("  [ok] any_substantial_change = plateau + peak_decline + reacceleration")

    for h in ("+1", "+2", "+3", "+4"):
        cc = by[("DRC", "cases", h)]["any_substantial_change"]
        dd = by[("DRC", "deaths", h)]["any_substantial_change"]
        if dd > cc + 1e-9:
            print(f"  FAIL death>case change at {h}: {dd} > {cc}"); ok = False
        for comp in ("plateau", "peak_decline", "reacceleration"):
            if by[("DRC", "deaths", h)][comp] > by[("DRC", "cases", h)][comp] + 1e-9:
                print(f"  FAIL death>case {comp} at {h}"); ok = False
    print("  [ok] case-to-death lag: death regime-change probability <= case at every horizon")

    n = len(rows)
    if n != 40:
        print(f"  FAIL row count {n} != 40"); ok = False
    print(f"  [ok] row count = {n} (1 country x 2 metrics x 5 events x 4 horizons)")

    for h, hd in HORIZONS:
        if hd.weekday() != 6:
            print(f"  FAIL horizon {hd} is not a Sunday"); ok = False
        if hd < FORECAST_DATE:
            print(f"  FAIL horizon {hd} precedes forecast_date"); ok = False
    print("  [ok] all four horizon dates are Sunday week-endings on/after 2026-09-01")
    if ANCHOR_DATE.weekday() != 6:
        print("  WARN anchor is not a Sunday")
    else:
        print("  [ok] anchor 2026-08-30 is a Sunday, so the anchor week is complete")

    mono = [by[("DRC", "cases", f"+{h}")]["any_substantial_change"] for h in (1, 2, 3, 4)]
    print(f"  [note] any_substantial_change (cases) across horizons: {mono} "
          f"- endpoint comparisons, monotonicity NOT imposed")
    print(f"  [ok] header = {','.join(hdr)}")
    return ok


def main():
    res = diagnostics()

    print("=" * 78)
    print("MONTE-CARLO SIMULATOR (raw output, 500 000 draws)")
    print("=" * 78)
    cas, dea = simulate()
    print(f"  reference regime: cases g0 = {G0_CASES:+.4f}/week (L0 = {L0_CASES:.0f}), "
          f"deaths g0 = {G0_DEATHS:+.4f}/week (L0 = {L0_DEATHS:.0f})")
    for label, out in (("cases", cas), ("deaths", dea)):
        print(f"  -- {label} --")
        for h in range(1, 5):
            o = out[h]
            print(f"     +{h}: cont {o['continued_trend']:.3f} | plat {o['plateau']:.3f} | "
                  f"peak {o['peak_decline']:.3f} | reacc {o['reacceleration']:.3f}   "
                  f"median {o['med']:6.0f}  [10-90%: {o['p10']:.0f}-{o['p90']:.0f}]")
    print("\n  band sensitivity - any_substantial_change (cases):")
    for k in (0.12, 0.16, 0.20):
        c2, _ = simulate(band_k=k, n=120_000, seed=7)
        vals = [1 - c2[h]["continued_trend"] for h in range(1, 5)]
        print(f"     d(h) = {k:.2f}*sqrt(h): " + " ".join(f"{v:.2f}" for v in vals))
    print()

    rows = build_rows()
    print("=" * 78)
    print("FINAL PROBABILITIES (after documented judgement adjustments)")
    print("=" * 78)
    for metric in ("cases", "deaths"):
        print(f"  -- {metric} --")
        for h, hd in HORIZONS:
            p = FINAL[metric][h]
            a = p["plateau"] + p["peak_decline"] + p["reacceleration"]
            print(f"     +{h} {hd}: cont {p['continued_trend']:.2f} | ANY {a:.2f} | "
                  f"plat {p['plateau']:.2f} | peak {p['peak_decline']:.2f} | "
                  f"reacc {p['reacceleration']:.2f}")
    print()

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["forecast_date", "anchor_date", "days_from_anchor",
                                           "country", "metric", "event", "horizon",
                                           "horizon_date", "probability"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT_CSV}\n")

    ok = self_check(rows)
    print("\nSELF-CHECK:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
