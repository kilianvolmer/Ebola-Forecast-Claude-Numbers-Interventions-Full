#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) Ebola outbreak.

forecast_date : 2026-08-25
anchor        : DR Congo, 2026-08-22 (INSP SitRep N-0100), 5 514 confirmed cases / 2 642 confirmed deaths
output        : forecasts/turning_points/2026-08-25_full.csv
reasoning     : reasoning/2026-08-25_turning-point-forecast-full.md

ALL outbreak figures below come from files in this repository:
  data/processed/DRC_numerical_data_daily.csv           (daily national cumulatives; tail is defective, see s.1)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance of every fallback row)
  data/spread-summaries/spread_summary.json             (INSP SitRep-by-SitRep national + provincial figures)
  data/context-summaries/context_summary.json           (surveillance / laboratory / health-system context)
  data/npi-summaries/npi_summary.json, data/pharma-summaries/pharma_summary.json
  data/processed/uganda/*                               (Uganda dashboard, stale at 2026-07-28; outbreak closed)

METHOD PARAMETERS taken from the literature (URLs + access date 2026-08-25 in the reasoning file):
  * Cori et al., AJE 2013 (EpiEstim) instantaneous-Rt framework
      https://academic.oup.com/aje/article/178/9/1505/89262 ; http://mrc-ide.github.io/EpiEstim/
  * Ebola generation interval gamma(mean 15.3 d, SD 9.3 d) -- WHO Ebola Response Team, NEJM 2014;371:1481
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  * Wallinga & Lipsitch, Proc R Soc B 2007, r -> R for a gamma generation interval: R = (1 + r/b)^a
      https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  * Change-point detection lag of 3-5 weeks (ISR and GAM second-derivative methods)
      https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/
  * Right-truncation / reporting-delay bias makes recent points artificially low and can manufacture an
    apparent peak; Bizzotto, Guzzetta et al., Front Public Health 2024;12:1430920
      https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
  * Roosa/Chowell et al., J R Soc Interface 2020 -- 29 weekly 1-4-week-ahead forecasts of the 2018-20 DRC
    epidemic; none of the seven models anticipated the Feb-2019 resurgence
      https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/
  * Kivu 2018-20 three-wave structure (907 / 1 104 / 1 477 cases, waves growing successively larger)
      https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/
"""

import csv
import math
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = date(2026, 8, 25)
ANCHOR_DATE = date(2026, 8, 22)
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-08-25_full.csv")
RNG = np.random.default_rng(20260825)
NDRAW = 500_000

# ----------------------------------------------------------------------------------
# 1. RECONCILED DRC DAILY CUMULATIVES
# ----------------------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv is defective on nine of its last twenty rows.
# Every repair is taken from the INSP situation report quoted (by number and reporting day)
# in data/spread-summaries/spread_summary.json, and cross-checked against the INRB-UMIE GitHub
# mirror recorded in DRC_numerical_data_daily_metadata.json (latest_date 2026-08-20:
# cases 5 375 / deaths 2 557 / recovered 1 167 -- identical to the values used here).
#
#   08-05 blank                       -> 4 053 / 1 851   (INSP N-083)
#   08-06 "5, 53, 3, 4, 2"            -> 4 120 / 1 887   (INSP N-084)  [parser grabbed wrong grid cells]
#   08-07 absent                      -> 4 209 / 1 916   (INSP N-085)
#   08-08 holds 4 209 / 1 916         -> re-dated to 08-07; true 08-08 = 4 294 / 1 960 (INSP N-086)
#   08-12/13/14 deaths col 634/749/777-> 2 184 / 2 214 / 2 272 (INSP N-090/091/092); the death series
#                                        sits in the *recovered* column of those rows
#   08-16 deaths blank                -> 2 378            (INSP N-094)
#   08-18 recovered col holds 2 476   -> that is the DEATH series (INSP N-096); recovered unknown
#   08-21 cases col 2 606, recov 5 458-> cases 5 458 / deaths 2 606 (INSP N-099) [columns transposed]
#   08-22 cases col 2 642, recov 1 200-> deaths 2 642, recovered 1 200; cases 5 514 from INSP N-0100
#                                        (55 new + 1 Haut-Uele reconciliation case)
CUM = {  # date -> (cumulative confirmed cases, cumulative confirmed deaths)
    date(2026, 5, 14): (8, 4), date(2026, 5, 17): (13, 4), date(2026, 5, 18): (33, 4),
    date(2026, 5, 19): (51, 4), date(2026, 5, 20): (64, 6), date(2026, 5, 21): (83, 9),
    date(2026, 5, 22): (91, 10), date(2026, 5, 23): (101, 10), date(2026, 5, 24): (105, 10),
    date(2026, 5, 25): (106, 12), date(2026, 5, 26): (121, 17), date(2026, 5, 27): (125, 17),
    date(2026, 5, 28): (210, 17), date(2026, 5, 29): (263, 42), date(2026, 5, 30): (282, 42),
    date(2026, 5, 31): (321, 48), date(2026, 6, 1): (344, 60), date(2026, 6, 2): (363, 62),
    date(2026, 6, 3): (381, 64), date(2026, 6, 4): (452, 82), date(2026, 6, 5): (488, 86),
    date(2026, 6, 6): (515, 91), date(2026, 6, 7): (550, 101), date(2026, 6, 8): (598, 115),
    date(2026, 6, 9): (635, 127), date(2026, 6, 10): (676, 136), date(2026, 6, 11): (689, 139),
    date(2026, 6, 13): (782, 181), date(2026, 6, 14): (808, 192), date(2026, 6, 15): (837, 196),
    date(2026, 6, 16): (875, 202), date(2026, 6, 17): (896, 232), date(2026, 6, 18): (933, 245),
    date(2026, 6, 19): (956, 247), date(2026, 6, 20): (1003, 254), date(2026, 6, 21): (1048, 267),
    date(2026, 6, 22): (1094, 277), date(2026, 6, 23): (1118, 291), date(2026, 6, 24): (1155, 304),
    date(2026, 6, 25): (1203, 321), date(2026, 6, 27): (1274, 360), date(2026, 6, 29): (1333, 399),
    date(2026, 6, 30): (1406, 438), date(2026, 7, 1): (1460, 452), date(2026, 7, 2): (1502, 473),
    date(2026, 7, 3): (1528, 492), date(2026, 7, 4): (1561, 506), date(2026, 7, 5): (1624, 521),
    date(2026, 7, 6): (1708, 580), date(2026, 7, 7): (1759, 600), date(2026, 7, 8): (1792, 625),
    date(2026, 7, 9): (1830, 648), date(2026, 7, 10): (1873, 672), date(2026, 7, 11): (1926, 702),
    date(2026, 7, 12): (1963, 719), date(2026, 7, 13): (2011, 754), date(2026, 7, 14): (2073, 796),
    date(2026, 7, 15): (2124, 828), date(2026, 7, 17): (2267, 893), date(2026, 7, 18): (2344, 930),
    date(2026, 7, 19): (2423, 967), date(2026, 7, 20): (2473, 999), date(2026, 7, 21): (2536, 1033),
    date(2026, 7, 22): (2905, 1269), date(2026, 7, 23): (2973, 1309), date(2026, 7, 24): (3075, 1354),
    date(2026, 7, 25): (3200, 1405), date(2026, 7, 26): (3262, 1437), date(2026, 7, 27): (3360, 1487),
    date(2026, 7, 30): (3605, 1587), date(2026, 7, 31): (3674, 1621), date(2026, 8, 1): (3748, 1657),
    date(2026, 8, 2): (3802, 1707), date(2026, 8, 3): (3874, 1751), date(2026, 8, 4): (3973, 1801),
    date(2026, 8, 5): (4053, 1851),   # repaired, INSP N-083
    date(2026, 8, 6): (4120, 1887),   # repaired, INSP N-084
    date(2026, 8, 7): (4209, 1916),   # repaired / re-dated, INSP N-085
    date(2026, 8, 8): (4294, 1960),   # inserted, INSP N-086 / AfricaCDC No. 83
    date(2026, 8, 9): (4381, 2011),   # INSP N-087
    date(2026, 8, 10): (4449, 2061),  # INSP N-088
    date(2026, 8, 11): (4566, 2128),  # INSP N-089 (118 confirmations, outbreak record)
    date(2026, 8, 12): (4665, 2184),  # INSP N-090 (deaths repaired)
    date(2026, 8, 13): (4727, 2214),  # INSP N-091 (deaths repaired)
    date(2026, 8, 14): (4843, 2272),  # INSP N-092 (deaths repaired)
    date(2026, 8, 15): (4945, 2325),  # INSP N-093
    date(2026, 8, 16): (5021, 2378),  # INSP N-094 / WHO ext. sitrep 14 (deaths repaired)
    date(2026, 8, 17): (5105, 2420),  # INSP N-095
    date(2026, 8, 18): (5208, 2476),  # INSP N-096 (deaths repaired)
    date(2026, 8, 19): (5290, 2516),  # INSP N-097
    date(2026, 8, 20): (5375, 2557),  # INSP N-098  (= GitHub mirror latest_date/latest_value)
    date(2026, 8, 21): (5458, 2606),  # INSP N-099 (columns repaired)
    date(2026, 8, 22): (5514, 2642),  # INSP N-0100 (cases repaired)  <-- ANCHOR
}
# 2026-07-28 and 2026-07-29 are absent from the CSV; the 07-27 -> 07-30 increment
# (245 cases / 100 deaths over three days) is split evenly for the daily series only.
for i, d in enumerate([date(2026, 7, 28), date(2026, 7, 29)], start=1):
    CUM[d] = (3360 + round(245 * i / 3), 1487 + round(100 * i / 3))

# Documented retrospective harmonisations (INSP footnotes / WHO report 11), subtracted from the
# week in which they landed so weekly ratios measure notification, not database reconciliation.
HARMONISATION = {
    date(2026, 7, 22): (272, 174),   # Ituri + North Kivu database integration (WHO report 11)
    date(2026, 7, 27): (0, 11),      # North Kivu death harmonisation by health zone
    date(2026, 8, 2): (-4, 13),      # Katwa/Butembo reclassification + Haut-Uele deaths 30 -> 34
    date(2026, 8, 12): (0, 3),       # Haut-Uele cumulative harmonised with the provincial team
    date(2026, 8, 15): (1, 0),       # Makiso-Kisangani case of 14 Aug omitted from N-092's cumulative
    date(2026, 8, 19): (1, 0),       # Tshopo harmonisation, cumulative 14 -> 15 (INSP N-097)
    date(2026, 8, 22): (1, 0),       # Haut-Uele reconciliation case, in Gombari (INSP N-0100)
}

DATES = sorted(CUM)


def series(idx):
    """Daily new (index 0 = cases, 1 = deaths), harmonisation-adjusted."""
    out = {}
    for prev, cur in zip(DATES, DATES[1:]):
        gap = (cur - prev).days
        inc = CUM[cur][idx] - CUM[prev][idx] - HARMONISATION.get(cur, (0, 0))[idx]
        for k in range(1, gap + 1):
            out[prev + timedelta(days=k)] = inc / gap
    return out


NEW_C, NEW_D = series(0), series(1)


def trailing7(new, d):
    return sum(new.get(d - timedelta(days=k), float("nan")) for k in range(7))


# ----------------------------------------------------------------------------------
# 2. GROWTH READ
# ----------------------------------------------------------------------------------
def loglin(new, end, ndays):
    """Log-linear fit of the 7-day trailing sum over `ndays` ending at `end`."""
    xs, ys = [], []
    for k in range(ndays):
        d = end - timedelta(days=k)
        v = trailing7(new, d)
        if v and v > 0 and not math.isnan(v):
            xs.append(-k)
            ys.append(math.log(v))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    resid = [y - (my + r * (x - mx)) for x, y in zip(xs, ys)]
    se = math.sqrt(sum(e * e for e in resid) / (n - 2) / sxx) if n > 2 else float("nan")
    return r, se, n


# Wallinga & Lipsitch (2007) r -> R for gamma GI, mean 15.3 d, SD 9.3 d (NEJM 2014)
GI_MEAN, GI_SD = 15.3, 9.3
A_SHAPE = (GI_MEAN / GI_SD) ** 2
B_RATE = A_SHAPE / GI_MEAN


def r_to_R(r):
    return (1.0 + r / B_RATE) ** A_SHAPE if 1.0 + r / B_RATE > 0 else float("nan")


def gi_pmf(nmax=60):
    """Discretised gamma generation-interval pmf (Cori et al. 2013 style)."""
    from math import exp, lgamma

    def gcdf(x):
        if x <= 0:
            return 0.0
        a, xx = A_SHAPE, B_RATE * x
        if xx < a + 1:
            term, s, n = 1.0 / a, 1.0 / a, 0
            while n < 500:
                n += 1
                term *= xx / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-14:
                    break
            return s * exp(-xx + a * math.log(xx) - lgamma(a))
        b0, c0, d0, h = xx + 1 - a, 1e300, 1.0 / (xx + 1 - a), 1.0 / (xx + 1 - a)
        for i in range(1, 500):
            an = -i * (i - a)
            b0 += 2
            d0 = an * d0 + b0
            if abs(d0) < 1e-300:
                d0 = 1e-300
            c0 = b0 + an / c0
            if abs(c0) < 1e-300:
                c0 = 1e-300
            d0 = 1.0 / d0
            de = d0 * c0
            h *= de
            if abs(de - 1) < 1e-14:
                break
        return 1.0 - exp(-xx + a * math.log(xx) - lgamma(a)) * h

    w = [0.0] + [gcdf(k + 0.5) - gcdf(k - 0.5) for k in range(1, nmax)]
    tot = sum(w)
    return [x / tot for x in w]


W = gi_pmf()
_m = sum(k * W[k] for k in range(len(W)))
_v = sum((k - _m) ** 2 * W[k] for k in range(len(W)))
GI_CHECK = (_m, math.sqrt(_v))


def cori_rt(new, d, window=7):
    """Cori-style instantaneous Rt on the 7-day-smoothed series, sliding `window`."""
    num = den = 0.0
    for k in range(window):
        t = d - timedelta(days=k)
        it = trailing7(new, t) / 7.0
        lam = 0.0
        for s in range(1, len(W)):
            v = trailing7(new, t - timedelta(days=s))
            if v and not math.isnan(v):
                lam += W[s] * v / 7.0
        if it and lam and not math.isnan(it) and not math.isnan(lam):
            num += it
            den += lam
    return num / den if den else float("nan")


def chow(new, end, span=35):
    """Chow-type scan for the strongest single break in the log 7-day trailing sum."""
    pts = []
    for k in range(span):
        d = end - timedelta(days=k)
        v = trailing7(new, d)
        if v and v > 0 and not math.isnan(v):
            pts.append((-k, math.log(v)))
    pts.sort()
    best = None

    def fit(seg):
        n = len(seg)
        mx = sum(p[0] for p in seg) / n
        my = sum(p[1] for p in seg) / n
        sxx = sum((p[0] - mx) ** 2 for p in seg)
        sl = sum((p[0] - mx) * (p[1] - my) for p in seg) / sxx
        ss = sum((p[1] - (my + sl * (p[0] - mx))) ** 2 for p in seg)
        return sl, ss

    _, ss_pool = fit(pts)
    for i in range(7, len(pts) - 7):
        s1, r1 = fit(pts[:i])
        s2, r2 = fit(pts[i:])
        rss = r1 + r2
        f = ((ss_pool - rss) / 2) / (rss / (len(pts) - 4)) if rss > 0 else 0
        if best is None or f > best[0]:
            best = (f, end + timedelta(days=pts[i][0]), s1, s2)
    return best


# ----------------------------------------------------------------------------------
# 3. PROVINCIAL DECOMPOSITION (spread_summary.json, INSP N-086 / N-093 / N-0100)
# ----------------------------------------------------------------------------------
# cumulative confirmed cases (deaths) per province on 8 / 15 / 22 August 2026
PROV = {
    #                 08 Aug        15 Aug        22 Aug
    "Ituri":        ((3704, 1584), (4194, 1838), (4607, 2065)),
    "North Kivu":   ((480, 326),   (596, 417),   (714, 490)),
    "Haut-Uele":    ((98, 44),     (138, 62),    (173, 77)),
    "Tshopo+Bas-U": ((9, 5),       (14, 7),      (17, 8)),
}
PROV_WK = {
    p: dict(
        prev_c=v[1][0] - v[0][0], cur_c=v[2][0] - v[1][0],
        prev_d=v[1][1] - v[0][1], cur_d=v[2][1] - v[1][1],
    )
    for p, v in PROV.items()
}

# Ituri laboratory: new samples analysed / positives, from context_summary.json (INSP + WHO)
ITURI_LAB = {  # reporting day -> (samples, positives)
    date(2026, 8, 12): (249, 80), date(2026, 8, 13): (284, 57), date(2026, 8, 14): (336, 93),
    date(2026, 8, 15): (288, 89), date(2026, 8, 16): (248, 63), date(2026, 8, 17): (287, 52),
    date(2026, 8, 18): (307, 82), date(2026, 8, 19): (265, 56), date(2026, 8, 20): (344, 63),
    date(2026, 8, 21): (389, 62), date(2026, 8, 22): (173, 35),
}

# ----------------------------------------------------------------------------------
# 4. MONTE-CARLO REGIME SIMULATOR
# ----------------------------------------------------------------------------------
H = 4
# starting weekly levels (7 d to 2026-08-22) and weekly log-growths (vs 7 d to 2026-08-15),
# straight from PROV_WK -- nothing invented.
COMPONENTS = {
    #             L0,  g0,                    mu mean, mu sd, kappa, innov sd, g cap
    "Ituri":     (413, math.log(413 / 490),   -0.075, 0.130, 0.45, 0.130, 0.40),
    "NorthKivu": (118, math.log(118 / 116),    0.030, 0.160, 0.50, 0.250, 0.55),
    "HautUele":  (35,  math.log(35 / 40),      0.020, 0.200, 0.45, 0.320, 0.65),
    "OtherProv": (3,   math.log(3 / 5),        0.100, 0.300, 0.55, 0.550, 0.90),
}
L0_CASES = sum(v[0] for v in COMPONENTS.values())          # 569 (raw provincial sum)
G0_CASES = loglin(NEW_C, ANCHOR_DATE, 8)[0] * 7.0          # 8-day log-linear slope, per week
L0_DEATHS = trailing7(NEW_D, ANCHOR_DATE)                  # adjusted R7 deaths to 2026-08-22
G0_DEATHS = loglin(NEW_D, ANCHOR_DATE, 8)[0] * 7.0

# Reported-series artifacts, calibrated on what actually happened in the last four weeks.
DUMP_P, DUMP_MU, DUMP_SD = 0.10, 0.25, 0.15       # backlog / harmonisation step, per week
DARK_P, DARK_MU, DARK_SD = 0.12, 0.16, 0.10       # province blackout / non-reporting, per week
# One-off catch-up at +1 only: the anchor week's last day (22 Aug) is demonstrably depressed --
# Ituri analysed 173 samples against 389 the day before and 288/day over 12-21 Aug, and eight of
# its health zones failed to transmit.  At the province's own 20.2% positivity that day, a normal
# throughput would have produced ~58 rather than 35 confirmations, i.e. the anchor week is short
# by roughly 20-25 cases (~4%).  Recovery of that shortfall inflates the +1 week mechanically.
CATCHUP_P, CATCHUP_MU, CATCHUP_SD = 0.55, 0.045, 0.035
DBACKFILL_P, DBACKFILL_MU = 0.09, 0.16            # retrospective death reconciliation (223->233 unallocated)
DTHRU_P, DTHRU_MU = 0.08, 0.14                    # swab / burial-throughput shortfall
D_AR, D_SD = 0.55, 0.135                          # death log-growth persistence / innovation sd
# Death lag on the case log-growth.  Unlike earlier rounds a lag of 0 is admitted with weight:
# 58.4% of the anchor week's confirmed deaths were community deaths ascertained BY post-mortem
# swab, i.e. the case and the death are recorded on the same day by the same pipeline, so the two
# series are substantially co-measured rather than lagged.  Lag 1-2 weeks retains the genuine
# CTE-death echo (median onset-to-death ~8-9 days).
DEATH_LAG_P = (0.35, 0.40, 0.25)                  # P(lag = 0 / 1 / 2 weeks)


def simulate(n=NDRAW):
    lev = np.zeros((n, H + 1))
    lev[:, 0] = L0_CASES
    comp_lv, comp_g, comp_mu = {}, {}, {}
    for name, (l0, g0, mum, mus, kap, sd, cap) in COMPONENTS.items():
        comp_lv[name] = np.full(n, float(l0))
        comp_g[name] = np.full(n, g0)
        comp_mu[name] = RNG.normal(mum, mus, n)
    gc_path = np.zeros((n, H + 1))
    gc_path[:, 0] = G0_CASES
    for h in range(1, H + 1):
        tot = np.zeros(n)
        for name, (l0, g0, mum, mus, kap, sd, cap) in COMPONENTS.items():
            g = comp_g[name]
            g = g + kap * (comp_mu[name] - g) + RNG.normal(0, sd, n)
            np.clip(g, -0.85, cap, out=g)
            comp_g[name] = g
            comp_lv[name] = comp_lv[name] * np.exp(g)
            tot += comp_lv[name]
        if h == 1:
            tot *= np.where(RNG.random(n) < CATCHUP_P,
                            np.exp(np.abs(RNG.normal(CATCHUP_MU, CATCHUP_SD, n))), 1.0)
        tot *= np.where(RNG.random(n) < DUMP_P, np.exp(np.abs(RNG.normal(DUMP_MU, DUMP_SD, n))), 1.0)
        tot *= np.where(RNG.random(n) < DARK_P, np.exp(-np.abs(RNG.normal(DARK_MU, DARK_SD, n))), 1.0)
        lev[:, h] = np.maximum(tot, 1.0)
        gc_path[:, h] = np.log(lev[:, h] / lev[:, h - 1])

    dlev = np.zeros((n, H + 1))
    dlev[:, 0] = L0_DEATHS
    gd = RNG.normal(G0_DEATHS, 0.08, n)
    u = RNG.random(n)
    lag = np.where(u < DEATH_LAG_P[0], 0, np.where(u < DEATH_LAG_P[0] + DEATH_LAG_P[1], 1, 2))
    cfr_drift = 0.012                                  # crude CFR still creeping, 47.0% -> 47.9%
    for h in range(1, H + 1):
        src = np.zeros(n)
        for L in (0, 1, 2):
            idx = max(h - L, 0)
            src = np.where(lag == L, gc_path[:, idx], src)
        gd = D_AR * gd + (1 - D_AR) * (src + cfr_drift) + RNG.normal(0, D_SD, n)
        cfr_drift *= 0.80
        step = np.exp(np.clip(gd, -0.85, 0.75))
        step *= np.where(RNG.random(n) < DBACKFILL_P, np.exp(np.abs(RNG.normal(DBACKFILL_MU, 0.12, n))), 1.0)
        step *= np.where(RNG.random(n) < DTHRU_P, np.exp(-np.abs(RNG.normal(DTHRU_MU, 0.10, n))), 1.0)
        dlev[:, h] = np.maximum(dlev[:, h - 1] * step, 1.0)
    return lev, dlev


# Endpoint regime classification.  The reference regime (`continued_trend`) is now a MILD DECLINE,
# so the split of "above the continued path" differs from earlier rounds: a level that ends up
# above a declining path but at or below today's level is a levelling-off, i.e. `plateau`; only a
# level materially above today's AND still rising is `reacceleration`.
REACC_LEVEL = 0.10   # +10% on the weekly level versus the anchor week (~ back above 625/week)
REACC_SLOPE = 0.03   # and still rising at the endpoint


def classify(lev, g0, tol=0.16):
    n, hh = lev.shape[0], lev.shape[1] - 1
    out = {}
    running_max = np.maximum.accumulate(lev, axis=1)
    for h in range(1, hh + 1):
        N = np.log(lev[:, h] / lev[:, 0])          # net level change versus now
        target = h * g0                            # counterfactual: current regime persists
        d = tol * math.sqrt(h)                     # tolerance, widening with the horizon
        gh = np.log(lev[:, h] / lev[:, h - 1])     # direction at the endpoint
        above = N > target + d
        below = N < target - d
        cont = ~above & ~below
        # substantial UPWARD change: above the (declining) reference path AND materially above
        # today's level AND still rising at the endpoint
        reacc = above & (N > REACC_LEVEL) & (gh > REACC_SLOPE)
        # a clear peak passed and a sustained decline in place at the endpoint
        peak = below & (lev[:, h] <= 0.95 * running_max[:, h]) & (gh <= 0.0)
        # everything else that leaves the band is a levelling-off relative to now
        plat = (above & ~reacc) | (below & ~peak)
        out[h] = dict(
            continued_trend=cont.mean(),
            reacceleration=reacc.mean(),
            peak_decline=peak.mean(),
            plateau=plat.mean(),
            med=float(np.median(lev[:, h])),
            p10=float(np.percentile(lev[:, h], 10)),
            p90=float(np.percentile(lev[:, h], 90)),
        )
    return out


# ----------------------------------------------------------------------------------
# 5. FINAL PROBABILITIES  (simulator + documented judgement adjustments, see reasoning s.5)
# ----------------------------------------------------------------------------------
FINAL = {
    ("DRC", "cases"): {
        # horizon: (continued_trend, plateau, peak_decline, reacceleration)
        1: (0.56, 0.18, 0.09, 0.17),
        2: (0.46, 0.22, 0.15, 0.17),
        3: (0.41, 0.24, 0.19, 0.16),
        4: (0.38, 0.24, 0.22, 0.16),
    },
    ("DRC", "deaths"): {
        1: (0.58, 0.18, 0.08, 0.16),
        2: (0.48, 0.22, 0.14, 0.16),
        3: (0.43, 0.24, 0.18, 0.15),
        4: (0.40, 0.24, 0.21, 0.15),
    },
}
HORIZON_DATES = [date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13), date(2026, 9, 20)]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]


def write_csv(path):
    rows = []
    for (country, metric), byh in FINAL.items():
        for h in range(1, 5):
            ct, pl, pd_, ra = byh[h]
            anysub = pl + pd_ + ra
            assert abs(ct + anysub - 1.0) < 1e-9, (country, metric, h)
            hd = HORIZON_DATES[h - 1]
            lead = (hd - ANCHOR_DATE).days
            for ev, p in (("continued_trend", ct), ("any_substantial_change", anysub),
                          ("plateau", pl), ("peak_decline", pd_), ("reacceleration", ra)):
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), lead,
                             country, metric, ev, "+%d" % h, hd.isoformat(), "%.2f" % p])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(rows)
    return rows


def self_check(rows):
    ok = True
    idx = {(r[3], r[4], r[5], r[6]): float(r[8]) for r in rows}
    for country in sorted({r[3] for r in rows}):
        for metric in ("cases", "deaths"):
            for h in ("+1", "+2", "+3", "+4"):
                ct = idx[(country, metric, "continued_trend", h)]
                an = idx[(country, metric, "any_substantial_change", h)]
                pl = idx[(country, metric, "plateau", h)]
                pk = idx[(country, metric, "peak_decline", h)]
                ra = idx[(country, metric, "reacceleration", h)]
                if abs(ct + an - 1) > 0.011:
                    print("FAIL sum-to-1", country, metric, h); ok = False
                if abs(an - (pl + pk + ra)) > 0.011:
                    print("FAIL decomposition", country, metric, h); ok = False
                if not all(0.0 < p < 1.0 for p in (ct, an, pl, pk, ra)):
                    print("FAIL interior", country, metric, h); ok = False
        for h in ("+1", "+2", "+3", "+4"):
            for ev in ("any_substantial_change", "plateau", "peak_decline", "reacceleration"):
                if idx[(country, "deaths", ev, h)] > idx[(country, "cases", ev, h)] + 1e-9:
                    print("FAIL death<=case", ev, country, h); ok = False
        n = len([r for r in rows if r[3] == country])
        if n != 40:
            print("FAIL rowcount", country, n); ok = False
    # horizon dates must be Sundays on/after the forecast date
    for hd in HORIZON_DATES:
        if hd.weekday() != 6 or hd < FORECAST_DATE:
            print("FAIL horizon date", hd); ok = False
    print("SELF-CHECK", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    print("GI pmf check  mean=%.2f d  sd=%.2f d  (target %.1f / %.1f)"
          % (GI_CHECK[0], GI_CHECK[1], GI_MEAN, GI_SD))

    print("\n--- 7-day trailing sums (harmonisation-adjusted) ---")
    for d in [date(2026, 7, 28), date(2026, 8, 2), date(2026, 8, 7), date(2026, 8, 11),
              date(2026, 8, 15), date(2026, 8, 16), date(2026, 8, 17), date(2026, 8, 18),
              date(2026, 8, 19), date(2026, 8, 20), date(2026, 8, 21), date(2026, 8, 22)]:
        print("  %s  cases R7=%6.1f   deaths R7=%6.1f" % (d, trailing7(NEW_C, d), trailing7(NEW_D, d)))

    print("\n--- Sunday-ending weekly totals (harmonisation-adjusted) ---")
    prevc = prevd = None
    w = date(2026, 6, 14)
    while w <= date(2026, 8, 16):
        c, dd = trailing7(NEW_C, w), trailing7(NEW_D, w)
        rc = c / prevc if prevc else float("nan")
        rd = dd / prevd if prevd else float("nan")
        print("  wk ending %s  cases %6.1f (x%.3f)   deaths %6.1f (x%.3f)" % (w, c, rc, dd, rd))
        prevc, prevd = c, dd
        w += timedelta(days=7)
    print("  7 d to    %s  cases %6.1f (x%.3f)   deaths %6.1f (x%.3f)   <-- ANCHOR"
          % (ANCHOR_DATE, trailing7(NEW_C, ANCHOR_DATE), trailing7(NEW_C, ANCHOR_DATE) / prevc,
             trailing7(NEW_D, ANCHOR_DATE), trailing7(NEW_D, ANCHOR_DATE) / prevd))

    print("\n--- non-overlapping 7-day windows ---")
    for end in (date(2026, 8, 8), date(2026, 8, 15), date(2026, 8, 22)):
        print("  7 d to %s  cases %6.1f  deaths %6.1f" % (end, trailing7(NEW_C, end), trailing7(NEW_D, end)))

    print("\n--- log-linear growth on the 7-day trailing sum, windows ending %s ---" % ANCHOR_DATE)
    for nd in (7, 8, 10, 14, 21, 28):
        rc, sec, _ = loglin(NEW_C, ANCHOR_DATE, nd)
        rd, sed, _ = loglin(NEW_D, ANCHOR_DATE, nd)
        hc = math.log(2) / abs(rc) if rc else float("nan")
        print("  %2d d  r_cases=%+.4f (se %.4f)  T2=%6.1f d  R=%.2f   |   r_deaths=%+.4f (se %.4f)  R=%.2f"
              % (nd, rc, sec, hc, r_to_R(rc), rd, sed, r_to_R(rd)))

    print("\n--- Cori-style instantaneous Rt (gamma GI 15.3/9.3, 7-day window) ---")
    for d in [date(2026, 7, 29), date(2026, 8, 2), date(2026, 8, 7), date(2026, 8, 11),
              date(2026, 8, 15), date(2026, 8, 18), date(2026, 8, 20), date(2026, 8, 22)]:
        print("  %s   Rt_cases=%.2f   Rt_deaths=%.2f" % (d, cori_rt(NEW_C, d), cori_rt(NEW_D, d)))

    print("\n--- Chow-type change-point scan ---")
    for span in (35, 24, 18):
        for nm, s in (("cases", NEW_C), ("deaths", NEW_D)):
            f, bd, s1, s2 = chow(s, ANCHOR_DATE, span=span)
            print("  span %2d d  %-6s break %s  F=%.1f   r %+.4f -> %+.4f /day"
                  % (span, nm, bd, f, s1, s2))

    print("\n--- provincial 7-day sums, week to 08-15 vs week to 08-22 ---")
    for p, v in PROV_WK.items():
        print("  %-14s cases %4d -> %4d (x%.3f, %+.3f/wk)   deaths %4d -> %4d (x%.3f)"
              % (p, v["prev_c"], v["cur_c"], v["cur_c"] / v["prev_c"],
                 math.log(v["cur_c"] / v["prev_c"]), v["prev_d"], v["cur_d"],
                 v["cur_d"] / v["prev_d"] if v["prev_d"] else float("nan")))
    print("  %-14s cases %4d -> %4d (x%.3f)   deaths %4d -> %4d (x%.3f)"
          % ("NATIONAL(raw)", 651, 569, 569 / 651, 365, 317, 317 / 365))

    print("\n--- Ituri laboratory: volume vs positivity (the lowest-artifact indicator) ---")
    for wk, days in (("12-15 Aug", [date(2026, 8, d) for d in (12, 13, 14, 15)]),
                     ("16-22 Aug", [date(2026, 8, d) for d in range(16, 23)])):
        s = sum(ITURI_LAB[d][0] for d in days)
        p = sum(ITURI_LAB[d][1] for d in days)
        print("  %s  samples/day %.0f   positives/day %.0f   positivity %.1f%%"
              % (wk, s / len(days), p / len(days), 100.0 * p / s))
    d22 = ITURI_LAB[date(2026, 8, 22)]
    base = sum(ITURI_LAB[date(2026, 8, d)][0] for d in range(12, 22)) / 10.0
    print("  22 Aug shortfall: %d samples vs %.0f/day over 12-21 Aug; at that day's %.1f%% positivity"
          " a normal throughput implies ~%.0f confirmations against the %d reported"
          % (d22[0], base, 100.0 * d22[1] / d22[0], base * d22[1] / d22[0], d22[1]))

    print("\n--- reference regime ---")
    print("  g0_cases  = %+.4f /week (8-day log-linear)   raw WoW ln(%.0f/%.0f) = %+.4f"
          % (G0_CASES, trailing7(NEW_C, ANCHOR_DATE), trailing7(NEW_C, date(2026, 8, 15)),
             math.log(trailing7(NEW_C, ANCHOR_DATE) / trailing7(NEW_C, date(2026, 8, 15)))))
    print("  g0_deaths = %+.4f /week (8-day log-linear)   raw WoW ln(%.0f/%.0f) = %+.4f"
          % (G0_DEATHS, trailing7(NEW_D, ANCHOR_DATE), trailing7(NEW_D, date(2026, 8, 15)),
             math.log(trailing7(NEW_D, ANCHOR_DATE) / trailing7(NEW_D, date(2026, 8, 15)))))

    print("\n--- Monte-Carlo simulator, raw output (%d draws) ---" % NDRAW)
    lev, dlev = simulate()
    cc = classify(lev, G0_CASES)
    dc = classify(dlev, G0_DEATHS)
    for nm, res in (("cases", cc), ("deaths", dc)):
        for h in range(1, 5):
            r = res[h]
            print("  %-6s +%d  cont=%.3f plateau=%.3f peak=%.3f reacc=%.3f   median=%.0f [%.0f-%.0f]"
                  % (nm, h, r["continued_trend"], r["plateau"], r["peak_decline"],
                     r["reacceleration"], r["med"], r["p10"], r["p90"]))

    print("\n--- sensitivity: tolerance band d(h) = tol*sqrt(h) ---")
    for tol in (0.12, 0.16, 0.20):
        c2 = classify(lev, G0_CASES, tol=tol)
        print("  tol=%.2f  cases any_change +1..+4 = %s"
              % (tol, " ".join("%.2f" % (1 - c2[h]["continued_trend"]) for h in range(1, 5))))

    print("\n--- writing %s ---" % OUT_CSV)
    rows = write_csv(OUT_CSV)
    self_check(rows)
    print("rows written: %d" % len(rows))
