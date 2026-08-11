#!/usr/bin/env python3
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) outbreak.

Run date (forecast_date): 2026-08-11.

What this script does
---------------------
1.  Loads the in-repo DRC national daily cumulative series and RECONCILES the
    three defective rows at its tail against the INSP situation-report values
    carried in `data/spread-summaries/spread_summary.json` (see §RECONCILIATION).
2.  Applies the documented INSP harmonisation / retrospective-reclassification
    adjustments so the weekly series measures notifications rather than
    database integrations.
3.  Computes weekly (Sunday-ending) totals, 7-day trailing sums, log-linear
    growth rates r, doubling/halving times, Wallinga-Lipsitch R(r) and a
    Cori-style instantaneous Rt.
4.  Runs a Chow-type change-point scan on the 7-day trailing sums.
5.  Runs a three-component Monte-Carlo regime classifier (Ituri / North Kivu /
    Haut-Uele+Tshopo) with reporting-artifact hazards, and classifies each
    simulated path at each horizon into
    {continued_trend, plateau, peak_decline, reacceleration}.
6.  Writes forecasts/turning_points/2026-08-11_full.csv after a programmatic
    self-check.

Every outbreak figure traces to a file in this repository.  Method parameters
that come from the literature are cited inline with a URL.

Usage:  python3 scripts/forecast_turning_points_2026-08-11.py [--write]
"""

import argparse
import csv
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-08-11_full.csv")

FORECAST_DATE = date(2026, 8, 11)
ANCHOR_DATE = date(2026, 8, 7)          # INSP SitRep N-085, reporting day 7 Aug 2026
HORIZON_DATES = [date(2026, 8, 16), date(2026, 8, 23),
                 date(2026, 8, 30), date(2026, 9, 6)]

# ---------------------------------------------------------------------------
# Literature parameters (web sources, methods only -- no outbreak figures)
# ---------------------------------------------------------------------------
# Ebola serial interval == generation time, gamma, mean 15.3 d, SD 9.3 d
#   WHO Ebola Response Team, NEJM 2014;371:1481-1495
#   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
#   (also used as gamma GI in https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/)
GI_MEAN, GI_SD = 15.3, 9.3
# Wallinga & Lipsitch (2007) r -> R for a gamma generation interval:
#   R = (1 + r/b)^a ,  a = (mean/sd)^2 , b = a/mean
# https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
WL_A = (GI_MEAN / GI_SD) ** 2
WL_B = WL_A / GI_MEAN
# Change points in growth rate are detected only 3-5 weeks after they occur
#   https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/
CHANGEPOINT_DETECTION_LAG_WEEKS = (3, 5)

# ---------------------------------------------------------------------------
# RECONCILIATION of the tail of DRC_numerical_data_daily.csv
# ---------------------------------------------------------------------------
# The processed CSV's last four rows are defective; all four are repaired from
# the INSP situation-report values recorded in data/spread-summaries/spread_summary.json
# (country record "DRC", which quotes each SitRep by number and reporting day):
#
#   2026-08-05  cases/deaths MISSING   -> SitRep N-083, reporting day 5 Aug: 4 053 / 1 850
#   2026-08-06  "5 / 53 / 3 / 4 / 2"   -> parser artifact (these are not cumulative
#                                          values; the day's true cumulative from
#                                          SitRep N-084 is 4 120 / 1 887)
#   2026-08-07  ROW ABSENT             -> SitRep N-085, reporting day 7 Aug: 4 209 / 1 916
#   2026-08-08  "4 209 / 1 916"        -> MIS-DATED: these are exactly SitRep N-085's
#                                          figures for reporting day 7 Aug (the GitHub
#                                          mirror stamped them with the publication
#                                          date).  Row dropped, value re-dated to 08-07.
#   The metadata JSON corroborates: insp_fallback for 2026-08-07 points at
#   https://insp.cd/sitrep-n085-mvebdb-07-08-2026/ with values={} (extraction failed),
#   and the 08-06 fallback lists exactly the five bogus values above.
RECONCILED_TAIL = {
    # date: (cum_cases, cum_deaths, INSP sitrep no.)
    date(2026, 8, 2): (3802, 1707, "N-080"),
    date(2026, 8, 3): (3874, 1751, "N-081"),
    date(2026, 8, 4): (3973, 1801, "N-082"),
    date(2026, 8, 5): (4053, 1850, "N-083"),
    date(2026, 8, 6): (4120, 1887, "N-084"),
    date(2026, 8, 7): (4209, 1916, "N-085"),
}

# Documented INSP harmonisation / retrospective adjustments (excess NOT reflecting
# the previous 24 h of notifications).  Sources: spread_summary.json (DRC record)
# and context_summary.json (surveillance_data_quality).
HARMONISATION = {
    date(2026, 7, 22): (272, 174),   # integration of harmonised Ituri + N.Kivu databases
    date(2026, 7, 27): (0, 11),      # upward harmonisation of North Kivu deaths
    date(2026, 8, 2): (-4, 13),      # Katwa/Butembo reclassification + Haut-Uele 30->34
}


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
def load_daily():
    rows = {}
    with open(DAILY_CSV) as fh:
        for r in csv.DictReader(fh):
            d = date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"]
            k = r["national_cumulative_confirmed_deaths"]
            rows[d] = (int(c) if c else None, int(k) if k else None)

    # drop the mis-dated / artifact rows and splice in the reconciled tail
    for bad in (date(2026, 8, 5), date(2026, 8, 6), date(2026, 8, 8)):
        rows.pop(bad, None)
    for d, (c, k, _) in RECONCILED_TAIL.items():
        rows[d] = (c, k)

    dates = sorted(d for d in rows if rows[d][0] is not None)
    return dates, rows


def daily_new(dates, rows, adjust=True):
    """Daily new confirmations/deaths, linearly spread across reporting gaps,
    optionally net of the documented harmonisation excess."""
    day0, day1 = dates[0], dates[-1]
    n = (day1 - day0).days + 1
    cases = np.full(n, np.nan)
    deaths = np.full(n, np.nan)
    for i in range(1, len(dates)):
        d0, d1 = dates[i - 1], dates[i]
        gap = (d1 - d0).days
        dc = rows[d1][0] - rows[d0][0]
        dk = rows[d1][1] - rows[d0][1]
        if adjust:
            for hd, (ec, ek) in HARMONISATION.items():
                if d0 < hd <= d1:
                    dc -= ec
                    dk -= ek
        for j in range(gap):
            idx = (d0 - day0).days + 1 + j
            cases[idx] = dc / gap
            deaths[idx] = dk / gap
    cases[0] = deaths[0] = 0.0
    return day0, cases, deaths


def trailing7(x):
    out = np.full(len(x), np.nan)
    for i in range(6, len(x)):
        out[i] = np.nansum(x[i - 6:i + 1])
    return out


def loglin_r(y, days):
    """log-linear slope r (per day) on the last `days` points of y."""
    seg = y[-days:]
    if np.any(seg <= 0):
        return np.nan, np.nan
    t = np.arange(len(seg))
    ly = np.log(seg)
    b, a = np.polyfit(t, ly, 1)
    resid = ly - (a + b * t)
    se = math.sqrt(np.sum(resid ** 2) / max(1, len(seg) - 2) /
                   np.sum((t - t.mean()) ** 2))
    return b, se


def wl_R(r):
    """Wallinga & Lipsitch (2007) r -> R for a gamma generation interval."""
    return (1.0 + r / WL_B) ** WL_A


def gi_pmf(kmax=60):
    """Discretised gamma generation-interval pmf, mean 15.3 d, SD 9.3 d."""
    from math import lgamma
    a, b = WL_A, WL_B

    def cdf(x):
        # regularised lower incomplete gamma via series/continued fraction
        if x <= 0:
            return 0.0
        if x < a + 1:
            s, term = 1.0 / a, 1.0 / a
            for i in range(1, 500):
                term *= x / (a + i)
                s += term
                if abs(term) < abs(s) * 1e-14:
                    break
            return s * math.exp(-x + a * math.log(x) - lgamma(a))
        f, C, D = 1e-300, 1e-300, 0.0
        for i in range(1, 500):
            an = i - a if i > 1 else 1.0
            bb = (x + 1 - a) if i == 1 else 2.0
            if i == 1:
                D = 1.0 / bb
                C = bb
                f = D
                continue
            D = bb + an * D
            if abs(D) < 1e-300:
                D = 1e-300
            C = bb + an / C
            if abs(C) < 1e-300:
                C = 1e-300
            D = 1.0 / D
            delta = D * C
            f *= delta
            if abs(delta - 1.0) < 1e-14:
                break
        q = math.exp(-x + a * math.log(x) - lgamma(a)) * f
        return 1.0 - q

    w = np.array([cdf(b * (k + 0.5)) - cdf(b * max(0.0, k - 0.5))
                  for k in range(kmax + 1)])
    w[0] = 0.0
    return w / w.sum()


def cori_rt(incidence, w, window=7):
    """Cori et al. (2013) instantaneous Rt, sliding window, no prior smoothing.
    http://mrc-ide.github.io/EpiEstim/"""
    n = len(incidence)
    rt = np.full(n, np.nan)
    for t in range(window, n):
        num = np.nansum(incidence[t - window + 1:t + 1])
        den = 0.0
        for u in range(t - window + 1, t + 1):
            s = min(u, len(w) - 1)
            den += np.nansum(incidence[u - s:u][::-1] * w[1:s + 1])
        if den > 0:
            rt[t] = num / den
    return rt


def chow_scan(y, min_seg=6):
    """Chow-type F for a break in the slope of log(y); returns (index, F)."""
    ly = np.log(y)
    t = np.arange(len(ly))
    best = (None, 0.0, None, None)
    b_full, a_full = np.polyfit(t, ly, 1)
    rss_full = np.sum((ly - (a_full + b_full * t)) ** 2)
    for k in range(min_seg, len(ly) - min_seg):
        b1, a1 = np.polyfit(t[:k], ly[:k], 1)
        b2, a2 = np.polyfit(t[k:], ly[k:], 1)
        rss = (np.sum((ly[:k] - (a1 + b1 * t[:k])) ** 2) +
               np.sum((ly[k:] - (a2 + b2 * t[k:])) ** 2))
        F = ((rss_full - rss) / 2) / (rss / (len(ly) - 4))
        if F > best[1]:
            best = (k, F, b1, b2)
    return best


# ---------------------------------------------------------------------------
# Monte-Carlo regime classifier
# ---------------------------------------------------------------------------
def simulate(rng, n=500_000):
    """Three-component weekly simulator on the reported series.

    Components and their anchor 7-day trailing sums at 2026-08-07, each from
    provincial cumulative differences in spread_summary.json:
        Ituri            407   (R7 417 -> 407 over 5 days,  -2.4 %  => -0.034/wk)
        North Kivu        92   (R7 101 ->  92,              -8.9 %  => -0.131/wk)
        Haut-Uele+Tshopo  36   (R7  23 ->  36,             +56.5 %  => +0.627/wk)
    Sum 535 == the *raw* national R7 at the anchor (4 209 - 3 674).  The
    harmonisation-adjusted national R7 is 539; the 4-unit gap is the 2 August
    retrospective downward reclassification, which sits in the comparison
    window, not the current one.  The classifier works on ratios, so the choice
    between 535 and 539 is immaterial.
    """
    H = 4
    I0, N0, U0 = 407.0, 92.0, 36.0
    L0 = I0 + N0 + U0

    # weekly log-growth now, per component (from the 5-day R7 comparison)
    gI = rng.normal(-0.034, 0.075, n)    # Ituri: essentially flat, wide
    gN = rng.normal(-0.131, 0.130, n)    # North Kivu: falling, noisy small base
    # Haut-Uele+Tshopo: the observed +0.627/wk is shrunk to +0.55 because the
    # week contains one lumpy 13-case day (6 Aug) that INSP did not break down
    # by health zone.
    gU = rng.normal(0.550, 0.300, n)     # Haut-Uele+Tshopo: fast growth, small base

    # drifts (per week, applied cumulatively)
    # Ituri: response scaling + susceptible depletion vs weak alert investigation
    branch = rng.random(n)
    muI = np.where(branch < 0.30, rng.normal(0.045, 0.055, n),   # deterioration branch
                   rng.normal(-0.055, 0.050, n))                 # control branch
    muN = rng.normal(-0.040, 0.070, n)
    muU = rng.normal(-0.140, 0.100, n)    # strong mean reversion off a small base

    sdI, sdN, sdU = 0.115, 0.230, 0.330   # weekly innovation sd

    LI, LN, LU = np.full(n, I0), np.full(n, N0), np.full(n, U0)
    gi, gn, gu = gI.copy(), gN.copy(), gU.copy()

    L = np.zeros((H, n))
    Lprev = np.full(n, L0)
    Lpath_max = np.full(n, 0.0)
    Lpath_min = np.full(n, 0.0)
    gloc = np.zeros((H, n))
    excursion = np.zeros((H, n))

    # reporting artifacts on the reported (not true) series
    for h in range(H):
        gi = gi + muI + rng.normal(0, sdI, n)
        gn = gn + muN + rng.normal(0, sdN, n)
        gu = np.clip(gu + muU + rng.normal(0, sdU, n), None, 0.70)

        LI = LI * np.exp(gi)
        LN = LN * np.exp(gn)
        LU = LU * np.exp(gu)
        tot = LI + LN + LU

        # backlog dump 8 %/wk ; non-reporting / provincial blackout 7 %/wk
        dump = rng.random(n) < 0.08
        tot = np.where(dump, tot * np.exp(np.abs(rng.normal(0.30, 0.18, n))), tot)
        dark = rng.random(n) < 0.07
        tot = np.where(dark, tot * np.exp(-np.abs(rng.normal(0.18, 0.10, n))), tot)

        L[h] = tot
        gloc[h] = np.log(tot / Lprev)
        Lprev = tot
        dl = np.log(tot / L0)
        Lpath_max = np.maximum(Lpath_max, dl)
        Lpath_min = np.minimum(Lpath_min, dl)
        excursion[h] = np.maximum(Lpath_max, -Lpath_min)

    # ---- deaths: AR(1) pulled toward case log-growth lagged 1-3 weeks --------
    D0 = 282.0
    gd_now = rng.normal(0.050, 0.090, n)      # noisy plateau, mild rebound
    cfr_drift = 0.022                          # crude CFR still creeping up
    lag = rng.integers(1, 4, n)                # 1-3 weeks, uniform
    gcase_hist = np.vstack([np.zeros(n), gloc])   # index 0 == "now"
    D = np.zeros((H, n))
    Dprev = np.full(n, D0)
    gd = gd_now.copy()
    Dpath_max = np.zeros(n)
    Dpath_min = np.zeros(n)
    gdloc = np.zeros((H, n))
    dexcursion = np.zeros((H, n))
    Dlvl = np.full(n, D0)
    for h in range(H):
        idx = np.clip(h + 1 - lag, 0, H)
        pull = gcase_hist[idx, np.arange(n)]
        gd = 0.55 * gd + 0.45 * (pull + cfr_drift * (0.8 ** h)) + rng.normal(0, 0.175, n)
        Dlvl = Dlvl * np.exp(gd)
        # death-specific artifacts: retrospective backfill 7 %/wk,
        # swab / burial throughput shortfall 8 %/wk
        bf = rng.random(n) < 0.07
        Dlvl = np.where(bf, Dlvl * np.exp(np.abs(rng.normal(0.26, 0.16, n))), Dlvl)
        sh = rng.random(n) < 0.08
        Dlvl = np.where(sh, Dlvl * np.exp(-np.abs(rng.normal(0.22, 0.12, n))), Dlvl)
        D[h] = Dlvl
        gdloc[h] = np.log(Dlvl / Dprev)
        Dprev = Dlvl
        dl = np.log(Dlvl / D0)
        Dpath_max = np.maximum(Dpath_max, dl)
        Dpath_min = np.minimum(Dpath_min, dl)
        dexcursion[h] = np.maximum(Dpath_max, -Dpath_min)

    return dict(L=L, L0=L0, gloc=gloc, exc=excursion,
                D=D, D0=D0, gdloc=gdloc, dexc=dexcursion)


def classify(level, level0, gloc, exc, h=1, d_lvl=0.16, d_g=0.04, d_exc=0.22):
    """Endpoint regime classification.

    Delta = log(level_h / level_anchor_week)  -- net endpoint change vs NOW
    g_h   = local weekly log-growth at the horizon week
    exc   = largest |log level deviation| reached anywhere on the path

    peak_decline    : Delta <= -d_lvl and g_h <= -d_g   (peak passed, decline in place)
    reacceleration  : Delta >= +d_lvl and g_h >= +d_g   (growth resumed markedly)
    plateau         : a substantial change happened but the endpoint is level --
                      either it netted out (|Delta| small after a big excursion)
                      or the curve stepped to a new level and flattened
    continued_trend : the current regime simply persists

    The level threshold widens as sqrt(h): "the regime is unchanged" tolerates
    continued drift plus reporting noise, whose endpoint sd grows as sqrt(h).
    A fixed +-16 % band would mechanically drain `continued_trend` at +4.

    NOTE: at h == 1 the weekly model cannot represent a substantial change that
    nets out inside one week (delta and g_h are the same quantity), so `plateau`
    is structurally 0 at +1 here.  That is a resolution artifact, not a real
    zero -- sub-weekly excursions (a mid-week backlog dump that reverts, a two-
    day provincial blackout that is later made up) are visible in the daily
    series.  The +1 `plateau` probability is therefore set by judgement in FINAL.
    """
    d_lvl = d_lvl * math.sqrt(h)
    delta = np.log(level / level0)
    pk = (delta <= -d_lvl) & (gloc <= -d_g)
    ra = (delta >= d_lvl) & (gloc >= d_g)
    pl = (~pk & ~ra) & (((np.abs(delta) <= d_lvl) & (exc >= d_exc)) |
                        ((np.abs(delta) > d_lvl) & (np.abs(gloc) < d_g)))
    ct = ~(pk | ra | pl)
    n = len(delta)
    return dict(continued_trend=ct.sum() / n, plateau=pl.sum() / n,
                peak_decline=pk.sum() / n, reacceleration=ra.sum() / n)


# ---------------------------------------------------------------------------
# Final (judgement-adjusted) probabilities
# ---------------------------------------------------------------------------
FINAL = {
    # judgement-adjusted; see reasoning/2026-08-11_turning-point-forecast-full.md §5
    ("cases", 0): dict(continued_trend=0.57, plateau=0.10, peak_decline=0.17, reacceleration=0.16),
    ("cases", 1): dict(continued_trend=0.45, plateau=0.12, peak_decline=0.24, reacceleration=0.19),
    ("cases", 2): dict(continued_trend=0.38, plateau=0.13, peak_decline=0.27, reacceleration=0.22),
    ("cases", 3): dict(continued_trend=0.34, plateau=0.14, peak_decline=0.29, reacceleration=0.23),
    ("deaths", 0): dict(continued_trend=0.62, plateau=0.13, peak_decline=0.10, reacceleration=0.15),
    ("deaths", 1): dict(continued_trend=0.53, plateau=0.15, peak_decline=0.15, reacceleration=0.17),
    ("deaths", 2): dict(continued_trend=0.46, plateau=0.17, peak_decline=0.19, reacceleration=0.18),
    ("deaths", 3): dict(continued_trend=0.41, plateau=0.17, peak_decline=0.23, reacceleration=0.19),
}


def write_csv(path):
    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "event", "horizon", "horizon_date", "probability"]
    out = []
    for metric in ("cases", "deaths"):
        for h, hd in enumerate(HORIZON_DATES):
            p = FINAL[(metric, h)]
            anysub = p["plateau"] + p["peak_decline"] + p["reacceleration"]
            ordered = [("continued_trend", p["continued_trend"]),
                       ("any_substantial_change", anysub),
                       ("plateau", p["plateau"]),
                       ("peak_decline", p["peak_decline"]),
                       ("reacceleration", p["reacceleration"])]
            for ev, pr in ordered:
                out.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            (hd - ANCHOR_DATE).days, "DRC", metric, ev,
                            f"+{h + 1}", hd.isoformat(), f"{pr:.2f}"])

    # ---- self-check ------------------------------------------------------
    ok = True
    for metric in ("cases", "deaths"):
        for h in range(4):
            p = FINAL[(metric, h)]
            anysub = round(p["plateau"] + p["peak_decline"] + p["reacceleration"], 10)
            if abs(p["continued_trend"] + anysub - 1.0) > 0.011:
                print(f"FAIL sum!=1 {metric} +{h+1}"); ok = False
            for k, v in p.items():
                if not (0.0 < v < 1.0):
                    print(f"FAIL bound {metric} +{h+1} {k}={v}"); ok = False
    for h in range(4):
        c, d = FINAL[("cases", h)], FINAL[("deaths", h)]
        ac = c["plateau"] + c["peak_decline"] + c["reacceleration"]
        ad = d["plateau"] + d["peak_decline"] + d["reacceleration"]
        if ad > ac + 1e-9:
            print(f"FAIL deaths any_change {ad:.2f} > cases {ac:.2f} at +{h+1}"); ok = False
        for k in ("peak_decline", "reacceleration"):
            if d[k] > c[k] + 1e-9:
                print(f"FAIL deaths {k} {d[k]:.2f} > cases {c[k]:.2f} at +{h+1}"); ok = False
    if len(out) != 40:
        print(f"FAIL row count {len(out)}"); ok = False
    print("SELF-CHECK", "PASS" if ok else "FAIL", f"({len(out)} rows, 1 country)")
    if not ok:
        sys.exit(1)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(out)
    print("wrote", path)


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    dates, rows = load_daily()
    print(f"series {dates[0]} .. {dates[-1]}  ({len(dates)} reporting days)")
    print(f"anchor {ANCHOR_DATE}: {rows[ANCHOR_DATE][0]} confirmed cases, "
          f"{rows[ANCHOR_DATE][1]} confirmed deaths, "
          f"crude CFR {100*rows[ANCHOR_DATE][1]/rows[ANCHOR_DATE][0]:.1f}%")

    day0, c_adj, k_adj = daily_new(dates, rows, adjust=True)
    day0r, c_raw, k_raw = daily_new(dates, rows, adjust=False)

    # ---- weekly Sunday-ending -------------------------------------------
    print("\n--- weekly (Sunday-ending), harmonisation-adjusted ---")
    print(f"{'w/e':<12}{'cases':>8}{'WoW':>8}{'logr':>9}{'deaths':>9}{'WoW':>8}{'logr':>9}")
    sundays = [d for d in (day0 + timedelta(days=i) for i in range(len(c_adj)))
               if d.weekday() == 6]
    prev_c = prev_k = None
    weekly = []
    for s in sundays:
        i = (s - day0).days
        if i < 6:
            continue
        cw = np.nansum(c_adj[i - 6:i + 1])
        kw = np.nansum(k_adj[i - 6:i + 1])
        rc = cw / prev_c if prev_c else float("nan")
        rk = kw / prev_k if prev_k else float("nan")
        print(f"{s.isoformat():<12}{cw:8.0f}{rc:8.3f}{math.log(rc) if rc==rc else float('nan'):9.3f}"
              f"{kw:9.0f}{rk:8.3f}{math.log(rk) if rk==rk else float('nan'):9.3f}")
        weekly.append((s, cw, kw))
        prev_c, prev_k = cw, kw

    # ---- 7-day trailing sums --------------------------------------------
    r7c, r7k = trailing7(c_adj), trailing7(k_adj)
    print("\n--- 7-day trailing sums (day-of-week free), adjusted ---")
    for i in range(len(r7c) - 14, len(r7c)):
        d = day0 + timedelta(days=i)
        print(f"  {d.isoformat()}  cases {r7c[i]:6.0f}   deaths {r7k[i]:6.0f}")
    ipk_c, ipk_k = int(np.nanargmax(r7c)), int(np.nanargmax(r7k))
    print(f"  R7 case peak   {day0+timedelta(days=ipk_c)}  {r7c[ipk_c]:.0f}  "
          f"(anchor is {100*(r7c[-1]/r7c[ipk_c]-1):+.1f}%)")
    print(f"  R7 death peak  {day0+timedelta(days=ipk_k)}  {r7k[ipk_k]:.0f}  "
          f"(anchor is {100*(r7k[-1]/r7k[ipk_k]-1):+.1f}%)")

    # ---- growth rates ----------------------------------------------------
    print("\n--- log-linear r on the 7-day trailing sum, windows ending anchor ---")
    print(f"{'win':>5}{'r_cases':>10}{'se':>8}{'dbl(d)':>9}{'R(gamma)':>10}"
          f"{'r_deaths':>11}{'se':>8}{'R(gamma)':>10}")
    for w in (7, 10, 14, 21, 28):
        rc, sc = loglin_r(r7c[~np.isnan(r7c)], w)
        rk, sk = loglin_r(r7k[~np.isnan(r7k)], w)
        dbl = math.log(2) / rc if rc not in (0,) and rc == rc and rc != 0 else float("nan")
        print(f"{w:>5}{rc:10.4f}{sc:8.4f}{dbl:9.1f}{wl_R(rc):10.2f}"
              f"{rk:11.4f}{sk:8.4f}{wl_R(rk):10.2f}")

    # ---- Cori Rt ---------------------------------------------------------
    w = gi_pmf()
    print(f"\n  [GI check] discretised pmf mean {np.sum(np.arange(len(w))*w):.2f} d, "
          f"sd {math.sqrt(np.sum((np.arange(len(w))-np.sum(np.arange(len(w))*w))**2*w)):.2f} d")
    sm_c = np.nan_to_num(r7c / 7.0)
    sm_k = np.nan_to_num(r7k / 7.0)
    rtc, rtk = cori_rt(sm_c, w), cori_rt(sm_k, w)
    print("--- Cori instantaneous Rt (7-day window, on the 7-day-smoothed series) ---")
    for d in [date(2026, 7, 19), date(2026, 7, 26), date(2026, 7, 29),
              date(2026, 8, 2), date(2026, 8, 5), date(2026, 8, 7)]:
        i = (d - day0).days
        print(f"  {d.isoformat()}  Rt_cases {rtc[i]:.2f}   Rt_deaths {rtk[i]:.2f}")

    # ---- change-point scan ----------------------------------------------
    tail = 35
    kc, Fc, b1c, b2c = chow_scan(r7c[-tail:])
    kk, Fk, b1k, b2k = chow_scan(r7k[-tail:])
    print("\n--- Chow-type change-point scan on the last 35 days of R7 ---")
    print(f"  cases : break {day0+timedelta(days=len(r7c)-tail+kc)}  F={Fc:.1f}  "
          f"r {b1c:+.4f} -> {b2c:+.4f}/day")
    print(f"  deaths: break {day0+timedelta(days=len(r7k)-tail+kk)}  F={Fk:.1f}  "
          f"r {b1k:+.4f} -> {b2k:+.4f}/day")
    print(f"  (formal detection lag for a real break: "
          f"{CHANGEPOINT_DETECTION_LAG_WEEKS[0]}-{CHANGEPOINT_DETECTION_LAG_WEEKS[1]} weeks, PMC7616874)")

    # ---- Monte Carlo -----------------------------------------------------
    rng = np.random.default_rng(20260811)
    sim = simulate(rng)
    print("\n--- Monte-Carlo regime probabilities (raw simulator, 500 000 draws) ---")
    print(f"{'':<8}{'+1':>26}{'+2':>26}{'+3':>26}{'+4':>26}")
    for name, lvl, l0, g, e in (("cases", sim["L"], sim["L0"], sim["gloc"], sim["exc"]),
                                ("deaths", sim["D"], sim["D0"], sim["gdloc"], sim["dexc"])):
        cells = []
        for h in range(4):
            p = classify(lvl[h], l0, g[h], e[h], h=h + 1)
            cells.append(f"{p['continued_trend']:.3f}/{p['plateau']:.3f}/"
                         f"{p['peak_decline']:.3f}/{p['reacceleration']:.3f}")
        print(f"{name:<8}" + "".join(f"{c:>26}" for c in cells))
    print("        (continued / plateau / peak_decline / reacceleration)")
    print("\n  median simulated weekly reported cases : " +
          ", ".join(f"+{h+1} {np.median(sim['L'][h]):.0f}" for h in range(4)))
    print("  10-90% band                            : " +
          ", ".join(f"+{h+1} {np.percentile(sim['L'][h],10):.0f}-{np.percentile(sim['L'][h],90):.0f}"
                    for h in range(4)))
    print("  median simulated weekly reported deaths: " +
          ", ".join(f"+{h+1} {np.median(sim['D'][h]):.0f}" for h in range(4)))

    print()
    write_csv(OUT_CSV if args.write else OUT_CSV + ".dryrun")


if __name__ == "__main__":
    main()
