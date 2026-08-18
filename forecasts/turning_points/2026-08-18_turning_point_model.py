#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) Ebola outbreak.

forecast_date : 2026-08-18
anchor        : DR Congo, 2026-08-15 (INSP SitRep N-093), 4 945 confirmed cases / 2 325 confirmed deaths
output        : forecasts/turning_points/2026-08-18_full.csv
reasoning     : reasoning/2026-08-18_turning-point-forecast-full.md

ALL outbreak figures below come from files in this repository:
  data/processed/DRC_numerical_data_daily.csv          (daily national cumulatives)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance of every fallback row)
  data/spread-summaries/spread_summary.json            (INSP SitRep-by-SitRep national + provincial figures)
  data/context-summaries/context_summary.json          (surveillance / laboratory / health-system context)
  data/npi-summaries/npi_summary.json, data/pharma-summaries/pharma_summary.json
  data/processed/uganda/*                              (Uganda dashboard, stale at 2026-07-28)

METHOD PARAMETERS taken from the literature (URLs + access date 2026-08-18 in the reasoning file):
  * Cori et al., AJE 2013 (EpiEstim) instantaneous-Rt framework
      https://academic.oup.com/aje/article/178/9/1505/89262 ; http://mrc-ide.github.io/EpiEstim/
  * Ebola generation interval gamma(mean 15.3 d, SD 9.3 d) -- WHO Ebola Response Team, NEJM 2014;371:1481
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  * Wallinga & Lipsitch, Proc R Soc B 2007, r -> R for a gamma generation interval: R = (1 + r/b)^a
      https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  * Change-point detection lag of 3-5 weeks (ISR and GAM second-derivative methods)
      https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/
  * Roosa/Chowell et al., J R Soc Interface 2020 -- all seven models failed to predict the Feb-2019 DRC resurgence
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
FORECAST_DATE = date(2026, 8, 18)
ANCHOR_DATE = date(2026, 8, 15)
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-08-18_full.csv")
RNG = np.random.default_rng(20260818)
NDRAW = 500_000

# ----------------------------------------------------------------------------------
# 1. RECONCILED DRC DAILY CUMULATIVES
# ----------------------------------------------------------------------------------
# data/processed/DRC_numerical_data_daily.csv is defective at the tail; every repair below
# is taken from the INSP situation report quoted (by number and reporting day) in
# data/spread-summaries/spread_summary.json.  See reasoning file section 1.1.
#
#   CSV row 2026-08-05 : cases/deaths blank      -> 4 053 / 1 851  (INSP N-083 / AfricaCDC No. 80)
#   CSV row 2026-08-06 : "5, 53, 3, 4, 2"        -> 4 120 / 1 887  (INSP N-084)  [parser artifact]
#   CSV row 2026-08-07 : absent                  -> 4 209 / 1 916  (INSP N-085)
#   CSV row 2026-08-08 : holds 4 209 / 1 916     -> re-dated to 08-07; true 08-08 = 4 294 / 1 960 (INSP N-086)
#   CSV rows 08-12/13/14: deaths column holds 634 / 749 / 777, which are NOT deaths (cumulative
#            deaths cannot fall from 2 128).  spread_summary quotes INSP N-090/091/092:
#            2 184 / 2 214 / 2 272.  The recovered column of those rows holds the death series.
CUM = {  # date -> (cumulative confirmed cases, cumulative confirmed deaths)
    # --- as shipped in DRC_numerical_data_daily.csv (GitHub mirror INRB-UMIE/BDBV2026-Data) ---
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
    date(2026, 7, 19): (2423, 967),
    date(2026, 7, 20): (2473, 999),
    date(2026, 7, 21): (2536, 1033),
    date(2026, 7, 22): (2905, 1269),
    date(2026, 7, 23): (2973, 1309),
    date(2026, 7, 24): (3075, 1354),
    date(2026, 7, 25): (3200, 1405),
    date(2026, 7, 26): (3262, 1437),
    date(2026, 7, 27): (3360, 1487),
    date(2026, 7, 30): (3605, 1587),
    date(2026, 7, 31): (3674, 1621),
    date(2026, 8, 1): (3748, 1657),
    date(2026, 8, 2): (3802, 1707),
    date(2026, 8, 3): (3874, 1751),
    date(2026, 8, 4): (3973, 1801),
    date(2026, 8, 5): (4053, 1851),   # repaired, INSP N-083
    date(2026, 8, 6): (4120, 1887),   # repaired, INSP N-084
    date(2026, 8, 7): (4209, 1916),   # repaired/re-dated, INSP N-085
    date(2026, 8, 8): (4294, 1960),   # inserted, INSP N-086 / AfricaCDC No. 83
    date(2026, 8, 9): (4381, 2011),   # INSP N-087
    date(2026, 8, 10): (4449, 2061),  # INSP N-088
    date(2026, 8, 11): (4566, 2128),  # INSP N-089 (118 confirmations, outbreak record)
    date(2026, 8, 12): (4665, 2184),  # INSP N-090 (deaths repaired)
    date(2026, 8, 13): (4727, 2214),  # INSP N-091 (deaths repaired)
    date(2026, 8, 14): (4843, 2272),  # INSP N-092 (deaths repaired)
    date(2026, 8, 15): (4945, 2325),  # INSP N-093  <-- ANCHOR
}
# 2026-07-28 and 2026-07-29 are absent from the CSV; the 07-27 -> 07-30 increment
# (245 cases / 100 deaths over three days) is split evenly for the daily series only.
for i, d in enumerate([date(2026, 7, 28), date(2026, 7, 29)], start=1):
    CUM[d] = (3360 + round(245 * i / 3), 1487 + round(100 * i / 3))

# Documented retrospective harmonisations (INSP footnotes / WHO report 11), subtracted from the
# week in which they landed so weekly ratios measure notification, not database reconciliation.
HARMONISATION = {
    date(2026, 7, 22): (272, 174),   # Ituri + North Kivu database integration
    date(2026, 7, 27): (0, 11),      # North Kivu death harmonisation by health zone
    date(2026, 8, 2): (-4, 13),      # Katwa/Butembo reclassification + Haut-Uele deaths 30 -> 34
    date(2026, 8, 12): (0, 3),       # Haut-Uele cumulative harmonised with the provincial team
    date(2026, 8, 15): (1, 0),       # Makiso-Kisangani case of 14 Aug omitted from N-092's cumulative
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
    from math import erf, exp, lgamma

    def gcdf(x):
        if x <= 0:
            return 0.0
        # regularised lower incomplete gamma via series/continued fraction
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
# 3. PROVINCIAL DECOMPOSITION (spread_summary.json, INSP N-079 / N-086 / N-093)
# ----------------------------------------------------------------------------------
# cumulative confirmed cases (deaths) per province on 1 / 8 / 15 August 2026
PROV = {
    #                 01 Aug        08 Aug        15 Aug
    "Ituri":        ((3278, 1359), (3704, 1584), (4194, 1838)),
    "North Kivu":   ((400, 262),   (480, 326),   (596, 417)),
    "Haut-Uele":    ((60, 30),     (98, 44),     (138, 62)),
    "Tshopo+Bas-U": ((7, 4),       (9, 5),       (14, 7)),
}
PROV_WK = {
    p: dict(
        prev_c=v[1][0] - v[0][0], cur_c=v[2][0] - v[1][0],
        prev_d=v[1][1] - v[0][1], cur_d=v[2][1] - v[1][1],
    )
    for p, v in PROV.items()
}

# ----------------------------------------------------------------------------------
# 4. MONTE-CARLO REGIME SIMULATOR
# ----------------------------------------------------------------------------------
H = 4
# starting weekly levels and weekly log-growths, straight from PROV_WK
COMPONENTS = {
    #            L0,  g0,                       mu mean, mu sd, kappa, innovation sd, g cap
    "Ituri":     (490, math.log(490 / 426),     0.050, 0.100, 0.45, 0.130, 0.45),
    "NorthKivu": (116, math.log(116 / 80),      0.060, 0.150, 0.55, 0.270, 0.60),
    "HautUele":  (40,  math.log(40 / 38),       0.070, 0.180, 0.50, 0.340, 0.70),
    "OtherProv": (5,   math.log(5 / 2),         0.120, 0.300, 0.60, 0.550, 0.90),
}
L0_CASES = sum(v[0] for v in COMPONENTS.values())          # 651 (raw provincial sum)
G0_CASES = math.log(650 / 546)                             # +0.1743 / week, adjusted R7
L0_DEATHS = 362                                            # adjusted R7 to 2026-08-15
G0_DEATHS = math.log(362 / 303)                            # +0.1782 / week

DUMP_P, DUMP_MU, DUMP_SD = 0.10, 0.25, 0.15       # backlog / harmonisation step, per week
DARK_P, DARK_MU, DARK_SD = 0.12, 0.16, 0.10       # province blackout / non-reporting, per week
DBACKFILL_P, DBACKFILL_MU = 0.07, 0.16            # retrospective death reconciliation
DTHRU_P, DTHRU_MU = 0.07, 0.14                    # swab / burial-throughput shortfall
D_AR, D_SD = 0.55, 0.135                          # death log-growth persistence / innovation sd


def simulate(n=NDRAW):
    lev = np.zeros((n, H + 1))
    lev[:, 0] = L0_CASES
    comp_lv = {}
    comp_g = {}
    comp_mu = {}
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
        # reported-series artifacts
        tot *= np.where(RNG.random(n) < DUMP_P, np.exp(np.abs(RNG.normal(DUMP_MU, DUMP_SD, n))), 1.0)
        tot *= np.where(RNG.random(n) < DARK_P, np.exp(-np.abs(RNG.normal(DARK_MU, DARK_SD, n))), 1.0)
        lev[:, h] = np.maximum(tot, 1.0)
        gc_path[:, h] = np.log(lev[:, h] / lev[:, h - 1])

    # deaths: AR(1) pulled to the case log-growth lagged 1-3 weeks (uniform), + decaying CFR drift
    dlev = np.zeros((n, H + 1))
    dlev[:, 0] = L0_DEATHS
    gd = RNG.normal(G0_DEATHS, 0.08, n)
    lag = RNG.integers(1, 4, n)
    cfr_drift = 0.018
    for h in range(1, H + 1):
        src = np.zeros(n)
        for L in (1, 2, 3):
            idx = max(h - L, 0)
            src = np.where(lag == L, gc_path[:, idx], src)
        gd = D_AR * gd + (1 - D_AR) * (src + cfr_drift) + RNG.normal(0, D_SD, n)
        cfr_drift *= 0.80
        step = np.exp(np.clip(gd, -0.85, 0.75))
        step *= np.where(RNG.random(n) < DBACKFILL_P, np.exp(np.abs(RNG.normal(DBACKFILL_MU, 0.12, n))), 1.0)
        step *= np.where(RNG.random(n) < DTHRU_P, np.exp(-np.abs(RNG.normal(DTHRU_MU, 0.10, n))), 1.0)
        dlev[:, h] = np.maximum(dlev[:, h - 1] * step, 1.0)
    return lev, dlev


def classify(lev, g0):
    """Endpoint regime classification, versus the 'current growth regime persists' path."""
    n, hh = lev.shape[0], lev.shape[1] - 1
    out = {}
    running_max = np.maximum.accumulate(lev, axis=1)
    for h in range(1, hh + 1):
        N = np.log(lev[:, h] / lev[:, 0])          # net level change versus now
        target = h * g0                            # counterfactual: current regime persists
        d = 0.16 * math.sqrt(h)                    # tolerance, widening with the horizon
        gh = np.log(lev[:, h] / lev[:, h - 1])     # direction at the endpoint
        below = N < target - d
        above = N > target + d
        cont = ~below & ~above
        peak = below & (gh <= -0.05) & (lev[:, h] <= 0.95 * running_max[:, h])
        plat = below & ~peak
        out[h] = dict(
            continued_trend=cont.mean(),
            reacceleration=above.mean(),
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
        1: (0.60, 0.17, 0.08, 0.15),
        2: (0.48, 0.24, 0.13, 0.15),
        3: (0.42, 0.27, 0.17, 0.14),
        4: (0.39, 0.28, 0.20, 0.13),
    },
    ("DRC", "deaths"): {
        1: (0.66, 0.15, 0.06, 0.13),
        2: (0.55, 0.22, 0.09, 0.14),
        3: (0.47, 0.26, 0.13, 0.14),
        4: (0.43, 0.28, 0.16, 0.13),
    },
}
HORIZON_DATES = [date(2026, 8, 23), date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13)]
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
    idx = {}
    for r in rows:
        idx[(r[3], r[4], r[5], r[6])] = float(r[8])
    for country in {r[3] for r in rows}:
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
            for ev in ("any_substantial_change", "peak_decline", "reacceleration"):
                if idx[(country, "deaths", ev, h)] > idx[(country, "cases", ev, h)] + 1e-9:
                    print("FAIL death<=case", ev, country, h); ok = False
        n = len([r for r in rows if r[3] == country])
        if n != 40:
            print("FAIL rowcount", country, n); ok = False
    print("SELF-CHECK", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    print("GI pmf check  mean=%.2f d  sd=%.2f d  (target %.1f / %.1f)" % (GI_CHECK[0], GI_CHECK[1], GI_MEAN, GI_SD))
    print("\n--- 7-day trailing sums ---")
    for d in [date(2026, 7, 26), date(2026, 7, 28), date(2026, 8, 2), date(2026, 8, 5),
              date(2026, 8, 7), date(2026, 8, 8), date(2026, 8, 11), date(2026, 8, 13),
              date(2026, 8, 15)]:
        print("  %s  cases R7=%6.1f   deaths R7=%6.1f" % (d, trailing7(NEW_C, d), trailing7(NEW_D, d)))

    print("\n--- Sunday-ending weekly totals (harmonisation-adjusted) ---")
    prevc = prevd = None
    w = date(2026, 6, 14)
    while w <= date(2026, 8, 9):
        c, dd = trailing7(NEW_C, w), trailing7(NEW_D, w)
        rc = c / prevc if prevc else float("nan")
        rd = dd / prevd if prevd else float("nan")
        print("  wk ending %s  cases %6.1f (x%.3f)   deaths %6.1f (x%.3f)" % (w, c, rc, dd, rd))
        prevc, prevd = c, dd
        w += timedelta(days=7)
    print("  7 d to    %s  cases %6.1f (x%.3f)   deaths %6.1f (x%.3f)"
          % (ANCHOR_DATE, trailing7(NEW_C, ANCHOR_DATE), trailing7(NEW_C, ANCHOR_DATE) / prevc,
             trailing7(NEW_D, ANCHOR_DATE), trailing7(NEW_D, ANCHOR_DATE) / prevd))

    print("\n--- log-linear growth on the 7-day trailing sum, windows ending %s ---" % ANCHOR_DATE)
    for nd in (7, 10, 14, 21, 28):
        rc, sec, _ = loglin(NEW_C, ANCHOR_DATE, nd)
        rd, sed, _ = loglin(NEW_D, ANCHOR_DATE, nd)
        print("  %2d d  r_cases=%+.4f (se %.4f)  T2=%6.1f d  R=%.2f   |   r_deaths=%+.4f (se %.4f)  R=%.2f"
              % (nd, rc, sec, math.log(2) / rc if rc else float("nan"), r_to_R(rc), rd, sed, r_to_R(rd)))

    print("\n--- Cori-style instantaneous Rt (gamma GI 15.3/9.3, 7-day window) ---")
    for d in [date(2026, 7, 26), date(2026, 7, 29), date(2026, 8, 2), date(2026, 8, 7),
              date(2026, 8, 11), date(2026, 8, 15)]:
        print("  %s   Rt_cases=%.2f   Rt_deaths=%.2f" % (d, cori_rt(NEW_C, d), cori_rt(NEW_D, d)))

    print("\n--- Chow-type change-point scan ---")
    for span in (35, 24, 18):
        for nm, s in (("cases", NEW_C), ("deaths", NEW_D)):
            f, bd, s1, s2 = chow(s, ANCHOR_DATE, span=span)
            print("  span %2d d  %-6s break %s  F=%.1f   r %+.4f -> %+.4f /day"
                  % (span, nm, bd, f, s1, s2))

    print("\n--- provincial 7-day sums, week to 08-08 vs week to 08-15 ---")
    for p, v in PROV_WK.items():
        print("  %-14s cases %4d -> %4d (x%.2f, %+.3f/wk)   deaths %4d -> %4d (x%.2f)"
              % (p, v["prev_c"], v["cur_c"], v["cur_c"] / v["prev_c"], math.log(v["cur_c"] / v["prev_c"]),
                 v["prev_d"], v["cur_d"], v["cur_d"] / v["prev_d"]))
    print("  %-14s cases %4d -> %4d (x%.3f)   deaths %4d -> %4d (x%.3f)"
          % ("NATIONAL", 546, 651, 651 / 546, 303, 365, 365 / 303))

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

    print("\n--- final (post-judgement) probabilities written to CSV ---")
    rows = write_csv(OUT_CSV)
    for (country, metric), byh in FINAL.items():
        for h in range(1, 5):
            ct, pl, pd_, ra = byh[h]
            print("  %s %-6s +%d %s  cont=%.2f any=%.2f plateau=%.2f peak=%.2f reacc=%.2f"
                  % (country, metric, h, HORIZON_DATES[h - 1], ct, pl + pd_ + ra, pl, pd_, ra))
    self_check(rows)
    print("\nwrote", OUT_CSV, "(%d rows)" % len(rows))
