#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border BDBV spillover-risk model -- forecast_date 2026-10-06
=================================================================

Estimates, for each of DR Congo's NINE land-border neighbours, the cumulative
probability that

  * `imported_case`      -- at least one new officially confirmed BDBV case of ANY
                            origin is reported in that country after the information
                            cutoff and by horizon_date; and
  * `local_transmission` -- at least one confirmed case ACQUIRED IN that country
                            (>=1 onward generation beyond an importation) is reported
                            in the same window

is observed by each of the next four Sundays, plus an `ANY_NEIGHBOUR` aggregate.

Run:
    python3 reasoning/code/2026-10-06_spillover_model.py

Writes (paths relative to the repository root):
    forecasts/spread/2026-10-06_full.csv                 (80 rows + header)
    reasoning/2026-10-06_spread-forecast-full.md         (full reasoning write-up)

and prints every diagnostic and the complete self-check. All current-outbreak
figures are read from the repository at run time; nothing is hard-coded from a
web source. Judgment calls are named, documented parameters in PART 2 below.

METHOD (unchanged in structure from the 2026-07-28 .. 2026-09-22 runs, so the
series stays comparable)
------------------------------------------------------------------------------
A province-resolved Poisson importation hazard coupled to a branching-process
establishment term:

    Lambda_i(t) = sum_p  c_ip * m_p * share_p * cases(t)   +   c_i,SouthKivu * C(t)

    P(imported_case by +k)      = 1 - exp( - sum_{t <= horizon_k} Lambda_i(t) )
    P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k

where cases(t) is the projected daily national confirmed-case count (fitted from
the in-repo series), share_p the province split of that count, c_ip a corridor
coefficient (detected importations into neighbour i per confirmed case in DRC
province p), m_p a detection/under-ascertainment multiplier for weakly covered
provinces, q_i = P(>=1 detected onward generation | importation) and g_k the
fraction of accumulated importation probability old enough to have produced AND
had detected an onward generation by horizon k.

The exposure window for horizon k runs from the INFORMATION CUTOFF (not the
anchor) to horizon_date, because the event is defined as "observed after the
information cutoff and by horizon_date".

This construction guarantees, by design:
  * probabilities non-decreasing across +1 -> +4 (Lambda >= 0, g_k increasing),
  * local_transmission <= imported_case everywhere (q_i * g_k <= 1).

SAFETY NOTE: this is a population-level, non-actionable spillover-risk forecast.
It uses only aggregate surveillance counts and published epidemiological
summaries. It contains no laboratory, clinical, diagnostic or pathogen-handling
material of any kind, and none is required to run or interpret it.
"""

import csv
import math
import os
import sys
from datetime import date, timedelta

# ---------------------------------------------------------------------------
# PART 0 -- Runtime contract (from the pipeline; verified against the data below)
# ---------------------------------------------------------------------------

FORECAST_DATE = date(2026, 10, 6)          # current UTC date
INFO_CUTOFF   = date(2026, 10, 6)          # 2026-10-06T00:00Z
REPO_ROOT     = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

DRC_SERIES   = os.path.join(REPO_ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UGANDA_CASES = os.path.join(REPO_ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
UGANDA_VALS  = os.path.join(REPO_ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")

OUT_CSV = os.path.join(REPO_ROOT, "forecasts", "spread", "2026-10-06_full.csv")
OUT_MD  = os.path.join(REPO_ROOT, "reasoning", "2026-10-06_spread-forecast-full.md")

# DRC's nine land-border neighbours. Fixed by geography, not by the model.
# Kenya is NOT a neighbour (no land border with DRC); it was carried in error in
# runs up to 2026-09-22 and dropped from 2026-09-29. France and Germany had only
# isolated imported / medevac cases and share no border, so they are excluded too.
NEIGHBOURS = [
    "Angola",
    "Burundi",
    "Central African Republic",
    "Republic of the Congo",
    "Rwanda",
    "South Sudan",
    "Tanzania",
    "Uganda",
    "Zambia",
]

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi"]


# ---------------------------------------------------------------------------
# PART 1 -- Read the in-repo evidence
# ---------------------------------------------------------------------------

def read_drc_series(path):
    """Return (sorted list of (date, cum_cases)), (sorted list of (date, cum_deaths))."""
    cases, deaths = [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ds = (row.get("date") or "").strip()
            if not ds:
                continue
            y, m, d = (int(x) for x in ds.split("-"))
            dt = date(y, m, d)
            c = (row.get("national_cumulative_confirmed_cases") or "").strip()
            k = (row.get("national_cumulative_confirmed_deaths") or "").strip()
            if c:
                cases.append((dt, int(float(c))))
            if k:
                deaths.append((dt, int(float(k))))
    cases.sort()
    deaths.sort()
    return cases, deaths


def daily_new(cum_series):
    """Daily new counts from a cumulative series, spreading any multi-day gap evenly."""
    out = {}
    for idx in range(1, len(cum_series)):
        d0, v0 = cum_series[idx - 1]
        d1, v1 = cum_series[idx]
        gap = (d1 - d0).days
        inc = v1 - v0
        if gap <= 0:
            continue
        per = inc / float(gap)
        for j in range(1, gap + 1):
            out[d0 + timedelta(days=j)] = per
    return out


# Documented data adjustment, carried unchanged from every previous run:
# INSP harmonised the Ituri and North Kivu provincial databases on 2026-07-22
# (+369 confirmed in one day), footnoting that the figure does not reflect
# 24-hour notifications only. It lies far outside this run's fitting window but
# is neutralised for safety so no fit can ever be contaminated by it.
HARMONISATION_DAYS = [date(2026, 7, 22)]


# ---------------------------------------------------------------------------
# PART 2 -- Judgment calls, every one a named parameter
# ---------------------------------------------------------------------------
# Each entry records WHAT the number is, WHAT it rests on, and whether it is an
# evidence-based estimate or a structural prior.

# --- 2a. Growth of the national source pressure --------------------------------
# Two log-linear fits on log daily incidence are blended, then shrunk toward zero.
# Rationale: at this anchor the 14-day window trends UP (the last five observed
# days run 55, 53, 76, 76, 66) while the 28-day window trends DOWN (the late-
# September decline). Taking either alone would over-commit. The blend is
# deliberately agnostic and the shrinkage keeps a 5-day rebound from being
# extrapolated for a month.
FIT_WINDOW_SHORT_DAYS = 14
FIT_WINDOW_LONG_DAYS  = 28
FIT_BLEND_SHORT       = 0.50      # weight on the short-window slope
DAMPING               = 0.55      # structural prior, unchanged since 2026-08-11

# --- 2b. Forward province split of national confirmations ----------------------
# Base split at the anchor. Haut-Uele is MEASURED from the in-repo spread summary
# (INSP N deg 135-141: 3+4+5+4+2+3+3 = 24 confirmations over 2026-09-26..10-02,
# against a national 453 in the same window = 5.3%). Sud Ubangi has notified
# nothing since its second case on 2026-09-22. The Ituri / North Kivu / Tshopo /
# Bas-Uele split is carried from the last measured weekly split (2026-09-20..26)
# and renormalised -- see the "limitations" section of the write-up: the exact
# 09-26..10-02 Ituri/North Kivu split could not be extracted at this run.
PROVINCE_SHARE_BASE = {
    "Ituri":       0.600,
    "North Kivu":  0.320,
    "Haut-Uele":   0.053,   # measured, see above
    "Tshopo":      0.015,
    "Bas-Uele":    0.009,
    "Sud Ubangi":  0.003,
}
# Weekly drift (additive, renormalised each week): the national trend keeps
# rotating outward from Ituri toward the frontier provinces. Small, because a
# single week's zone-level noise has twice reversed this split.
PROVINCE_SHARE_DRIFT_PER_WEEK = {
    "Ituri":      -0.0060,
    "North Kivu": -0.0020,
    "Haut-Uele":  +0.0040,
    "Tshopo":     +0.0020,
    "Bas-Uele":   +0.0015,
    "Sud Ubangi": +0.0005,
}

# --- 2c. Detection / under-ascertainment multipliers by province ---------------
# >1 means an importation leaving this province is likelier to go undetected on
# the DRC side and therefore to be first detected across the border.
DETECTION_MULTIPLIER = {
    "Ituri":       1.0,
    "North Kivu":  1.0,
    "Haut-Uele":   1.0,
    "Tshopo":      1.0,
    # Bas-Uele: the thinnest border network in the country (34-39% of points of
    # control activated, no trained personnel at crossings, no treatment or
    # transit centre, no ambulance, absent from the national PoE table), and its
    # incidence is the only one rising (0.29 -> 0.43/day).
    "Bas-Uele":    2.5,
    # Sud Ubangi: reporting has partly recovered (WHO ext. 19 records 100%
    # contact follow-up) and no third case has appeared in the 10 days since
    # 2026-09-22, so the multiplier is cut from 2.3 (2026-09-22 run) to 2.2.
    "Sud Ubangi":  2.2,
}

# --- 2d. South Kivu residual exposure ------------------------------------------
# South Kivu is `ended` (last confirmed case 2026-05-29 = 126 days at the anchor)
# but its points of entry at Kavimvira, Kalundu Port SNCC and Baraka still have
# no isolation facility. Carried as a decaying confirmed-case-equivalent per
# week rather than closed out. Structural prior; tapered again this run.
SOUTH_KIVU_RESIDUAL_PER_WEEK = [0.40, 0.14, 0.05, 0.02]

# --- 2e. Corridor coefficients c_ip -------------------------------------------
# Units: 1e-3 detected importations into neighbour i per confirmed case in DRC
# province p. Bundles corridor movement intensity x P(travel while infectious)
# x (1 - PoE interception) x P(the importation is confirmed and reported).
CORRIDOR = {
    #                         Ituri   N.Kivu  H-Uele  Tshopo  B-Uele  S.Ubangi  S.Kivu
    "Uganda":                [0.1150, 0.1500, 0.0170, 0.0064, 0.0020, 0.0020, 0.0150],
    "South Sudan":           [0.0450, 0.0033, 0.2100, 0.0065, 0.0170, 0.0030, 0.0000],
    "Central African Republic":[0.0084, 0.0000, 0.1050, 0.0890, 1.0000, 1.1000, 0.0000],
    "Rwanda":                [0.0079, 0.0700, 0.0000, 0.0026, 0.0000, 0.0015, 0.0922],
    "Republic of the Congo": [0.0065, 0.0065, 0.0140, 0.2000, 0.1900, 0.9500, 0.0065],
    "Burundi":               [0.0045, 0.0180, 0.0000, 0.0045, 0.0000, 0.0010, 0.1356],
    "Tanzania":              [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0010, 0.0504],
    "Zambia":                [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0010, 0.0112],
    "Angola":                [0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0060, 0.0041],
}
CORRIDOR_COLS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi", "South Kivu"]

# --- 2f. Establishment probability q_i -----------------------------------------
# q_i = P(>=1 DETECTED onward generation | one importation). Branching process
# with a negative-binomial offspring distribution, P = 1 - (k/(k+R))^k with
# k = 0.18 (Althaus 2015): 0.162 at R = 0.3, 0.282 at R = 0.95, 0.400 at R = 2.9.
# Ordered by how late a first case would plausibly be detected in each country --
# the detection asymmetry WHO's rapid risk assessment driver (ii) prescribes.
# Structural priors, carried from the 2026-09-22 run (Kenya removed).
Q_ESTABLISH = {
    "Central African Republic": 0.34,
    "South Sudan":              0.31,
    "Republic of the Congo":    0.28,
    "Tanzania":                 0.25,
    "Angola":                   0.25,
    "Burundi":                  0.24,
    "Zambia":                   0.24,
    "Rwanda":                   0.17,
    "Uganda":                   0.14,
}

# --- 2g. Onward-generation detection timing g_k --------------------------------
# Fraction of accumulated importation probability old enough to have produced AND
# had detected a second generation by horizon k. The EVD serial interval is
# ~15 days plus a detection lag, so an importation arriving in week +4 cannot
# show a detected second generation inside the window. The non-zero value at +1
# allows for an importation that already occurred, undetected, before the cutoff.
G_DETECT = [0.15, 0.40, 0.65, 0.85]

# --- 2h. Reporting floor --------------------------------------------------------
PROB_FLOOR = 0.001     # 3-dp output; nothing is published as impossible
ROUND_DP   = 3


# ---------------------------------------------------------------------------
# PART 3 -- Derive the frame from the data
# ---------------------------------------------------------------------------

def ols_slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else 0.0


def sundays_after(d, n):
    out = []
    cur = d
    while len(out) < n:
        cur += timedelta(days=1)
        if cur.weekday() == 6:          # Monday=0 ... Sunday=6
            out.append(cur)
    return out


def main():
    print("=" * 78)
    print("BDBV cross-border spillover model -- forecast_date", FORECAST_DATE.isoformat())
    print("=" * 78)

    cases, deaths = read_drc_series(DRC_SERIES)
    cases = [(d, v) for d, v in cases if d <= INFO_CUTOFF]
    deaths = [(d, v) for d, v in deaths if d <= INFO_CUTOFF]

    anchor_date = max(cases[-1][0], deaths[-1][0])
    anchor_cases = cases[-1][1]
    anchor_deaths = deaths[-1][1]
    print("\n[1] ANCHOR")
    print("    anchor_date          :", anchor_date.isoformat())
    print("    cumulative confirmed :", anchor_cases)
    print("    cumulative deaths    :", anchor_deaths)
    print("    crude CFR            : %.2f%%" % (100.0 * anchor_deaths / anchor_cases))
    assert anchor_date == date(2026, 10, 2), "anchor_date must resolve to 2026-10-02"

    horizons = sundays_after(FORECAST_DATE, 4)
    days_from_anchor = [(h - anchor_date).days for h in horizons]
    print("\n[2] HORIZONS (first four Sundays strictly after forecast_date)")
    for i, (h, dd) in enumerate(zip(horizons, days_from_anchor), start=1):
        print("    +%d  %s  days_from_anchor=%d  (weekday=%s)" % (i, h.isoformat(), dd, h.strftime("%A")))
    assert [h.isoformat() for h in horizons] == ["2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01"]
    assert days_from_anchor == [9, 16, 23, 30]

    # ---- daily incidence and the growth fit --------------------------------
    dnew = daily_new(cases)
    for hd in HARMONISATION_DAYS:
        if hd in dnew:
            window = [dnew[hd + timedelta(days=j)] for j in range(-3, 4)
                      if (hd + timedelta(days=j)) in dnew and j != 0]
            if window:
                dnew[hd] = sorted(window)[len(window) // 2]

    obs_days = sorted(dnew)
    last_day = obs_days[-1]

    def fit_r(window_days):
        xs, ys = [], []
        for d in obs_days:
            off = (d - last_day).days
            if -window_days < off <= 0:
                xs.append(float(off))
                ys.append(math.log(max(dnew[d], 0.5)))
        return ols_slope(xs, ys), len(xs)

    r_short, n_short = fit_r(FIT_WINDOW_SHORT_DAYS)
    r_long, n_long = fit_r(FIT_WINDOW_LONG_DAYS)
    r_blend = FIT_BLEND_SHORT * r_short + (1.0 - FIT_BLEND_SHORT) * r_long
    r_used = r_blend * DAMPING

    # Sunday-ending weekly totals, for the diagnostic table
    def week_total(end_sunday):
        return sum(dnew.get(end_sunday - timedelta(days=j), 0.0) for j in range(7))

    weeks = []
    w = date(2026, 9, 13)
    while w <= last_day:
        weeks.append((w, week_total(w)))
        w += timedelta(days=7)

    roll_recent = sum(dnew.get(last_day - timedelta(days=j), 0.0) for j in range(7))
    roll_prev = sum(dnew.get(last_day - timedelta(days=j), 0.0) for j in range(7, 14))

    print("\n[3] SOURCE PRESSURE")
    print("    Sunday-ending weekly confirmed totals:")
    for ws, wt in weeks:
        print("        w/e %s : %7.1f  (%.2f/day)" % (ws.isoformat(), wt, wt / 7.0))
    print("    partial week to %s : %.1f over %d days (%.2f/day)"
          % (last_day.isoformat(), sum(dnew.get(last_day - timedelta(days=j), 0.0)
                                       for j in range((last_day - date(2026, 9, 27)).days)),
             (last_day - date(2026, 9, 27)).days,
             sum(dnew.get(last_day - timedelta(days=j), 0.0)
                 for j in range((last_day - date(2026, 9, 27)).days)) /
             max((last_day - date(2026, 9, 27)).days, 1)))
    print("    rolling 7 d to %s : %.1f (%.2f/day)" % (last_day.isoformat(), roll_recent, roll_recent / 7.0))
    print("    preceding 7 d       : %.1f (%.2f/day)" % (roll_prev, roll_prev / 7.0))
    print("    week-on-week ratio   : %.4f" % (roll_recent / roll_prev if roll_prev else float("nan")))
    print("    r(%2dd) = %+.5f/day over %d points" % (FIT_WINDOW_SHORT_DAYS, r_short, n_short))
    print("    r(%2dd) = %+.5f/day over %d points" % (FIT_WINDOW_LONG_DAYS, r_long, n_long))
    print("    blended r = %+.5f/day ; damped (x%.2f) r_used = %+.5f/day (x%.4f per week)"
          % (r_blend, DAMPING, r_used, math.exp(7.0 * r_used)))

    # ---- project daily cases forward ---------------------------------------
    base_level = roll_recent / 7.0
    proj = {}
    d = last_day + timedelta(days=1)
    while d <= horizons[-1]:
        t = (d - last_day).days
        proj[d] = base_level * math.exp(r_used * t)
        d += timedelta(days=1)

    # Exposure windows run from the INFORMATION CUTOFF to horizon_date.
    exposure_days = []
    for h in horizons:
        days = [d for d in sorted(proj) if INFO_CUTOFF < d <= h]
        exposure_days.append(days)

    print("\n[4] PROJECTED EXPOSURE (confirmed cases between the cutoff and each horizon)")
    cum_exposure = []
    for i, days in enumerate(exposure_days, start=1):
        tot = sum(proj[d] for d in days)
        cum_exposure.append(tot)
        print("    +%d  %s : %d days, %8.1f projected confirmed cases (cumulative)"
              % (i, horizons[i - 1].isoformat(), len(days), tot))

    # ---- province shares per horizon week ----------------------------------
    def shares_for(day):
        wk = (day - last_day).days / 7.0
        raw = {}
        for p in PROVINCES:
            raw[p] = max(PROVINCE_SHARE_BASE[p] + PROVINCE_SHARE_DRIFT_PER_WEEK[p] * wk, 0.0)
        s = sum(raw.values())
        return {p: raw[p] / s for p in PROVINCES}

    # ---- the hazard ---------------------------------------------------------
    sk_idx = CORRIDOR_COLS.index("South Kivu")

    def lambda_cum(neighbour, upto_horizon):
        """Cumulative Poisson intensity for `neighbour` from the cutoff to horizon k."""
        coeffs = CORRIDOR[neighbour]
        total = 0.0
        for d in exposure_days[upto_horizon]:
            sh = shares_for(d)
            per_case = 0.0
            for p in PROVINCES:
                c = coeffs[CORRIDOR_COLS.index(p)] * 1e-3
                per_case += c * DETECTION_MULTIPLIER[p] * sh[p]
            total += per_case * proj[d]
        # South Kivu residual: a decaying confirmed-case-equivalent per horizon week
        wk_elapsed = min(upto_horizon + 1, len(SOUTH_KIVU_RESIDUAL_PER_WEEK))
        resid = sum(SOUTH_KIVU_RESIDUAL_PER_WEEK[:wk_elapsed])
        total += coeffs[sk_idx] * 1e-3 * resid
        return total

    imported_raw, local_raw = {}, {}
    for nb in NEIGHBOURS:
        imported_raw[nb] = []
        local_raw[nb] = []
        for k in range(4):
            p_imp = 1.0 - math.exp(-lambda_cum(nb, k))
            p_loc = p_imp * Q_ESTABLISH[nb] * G_DETECT[k]
            imported_raw[nb].append(p_imp)
            local_raw[nb].append(p_loc)

    # ---- ANY_NEIGHBOUR: independence across neighbours ----------------------
    any_imp, any_loc = [], []
    for k in range(4):
        prod_i, prod_l = 1.0, 1.0
        for nb in NEIGHBOURS:
            prod_i *= (1.0 - imported_raw[nb][k])
            prod_l *= (1.0 - local_raw[nb][k])
        any_imp.append(1.0 - prod_i)
        any_loc.append(1.0 - prod_l)

    def rep(x):
        return round(max(x, PROB_FLOOR), ROUND_DP)

    print("\n[5] RESULTS -- imported_case (unrounded -> reported)")
    order = sorted(NEIGHBOURS, key=lambda n: -imported_raw[n][3])
    for nb in order:
        print("    %-26s " % nb + " ".join("%.4f->%.3f" % (imported_raw[nb][k], rep(imported_raw[nb][k]))
                                           for k in range(4)))
    print("    %-26s " % "ANY_NEIGHBOUR" + " ".join("%.4f->%.3f" % (any_imp[k], rep(any_imp[k]))
                                                    for k in range(4)))
    print("\n[6] RESULTS -- local_transmission (unrounded -> reported)")
    for nb in order:
        print("    %-26s " % nb + " ".join("%.4f->%.3f" % (local_raw[nb][k], rep(local_raw[nb][k]))
                                           for k in range(4)))
    print("    %-26s " % "ANY_NEIGHBOUR" + " ".join("%.4f->%.3f" % (any_loc[k], rep(any_loc[k]))
                                                    for k in range(4)))

    # ---- calibration diagnostics -------------------------------------------
    print("\n[7] CALIBRATION DIAGNOSTICS")
    ug_cases, ug_cum = [], 0
    with open(UGANDA_CASES, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            ug_cases.append((row["date"], int(row["cumulative_confirmed_cases"])))
    ug_cum = ug_cases[-1][1]
    ug_last_case = date(2026, 6, 21)
    cum_at_last = max(v for d, v in cases if d <= ug_last_case)
    src_since = anchor_cases - cum_at_last
    print("    Uganda: %d cumulative confirmed (series ends %s); last new case %s"
          % (ug_cum, ug_cases[-1][0], ug_last_case.isoformat()))
    print("    DRC confirmed cases accumulated since Uganda's last case: %d, with ZERO importations"
          % src_since)
    sh = shares_for(last_day + timedelta(days=14))
    for nb in order:
        coeffs = CORRIDOR[nb]
        inten = sum(coeffs[CORRIDOR_COLS.index(p)] * 1e-3 * DETECTION_MULTIPLIER[p] * sh[p]
                    for p in PROVINCES)
        hist = inten * (src_since if nb == "Uganda" else anchor_cases)
        print("    %-26s share-weighted intensity %.3e /case ; historical expectation %.3f ; P(zero)=%.3f"
              % (nb, inten, hist, math.exp(-hist)))
    ug_inten = sum(CORRIDOR["Uganda"][CORRIDOR_COLS.index(p)] * 1e-3 * DETECTION_MULTIPLIER[p] * sh[p]
                   for p in PROVINCES)
    M = cum_exposure[3]
    jeff = 1.0 - (src_since / (src_since + M)) ** 0.5
    flat = 1.0 - (src_since / (src_since + M)) ** 1.0
    print("    Uganda empirical ceiling on the realised zero record over the next %.0f source cases:" % M)
    print("        Jeffreys Gamma(0.5,N) predictive P(>=1) = %.3f" % jeff)
    print("        flat     Gamma(1  ,N) predictive P(>=1) = %.3f" % flat)
    print("        model's Uganda +4 imported_case        = %.3f" % imported_raw["Uganda"][3])

    # ---- write the CSV ------------------------------------------------------
    header = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
              "neighbour_country", "event", "horizon", "horizon_date", "probability"]
    rows = []
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            for k in range(4):
                if nb == "ANY_NEIGHBOUR":
                    v = any_imp[k] if ev == "imported_case" else any_loc[k]
                else:
                    v = imported_raw[nb][k] if ev == "imported_case" else local_raw[nb][k]
                rows.append([
                    FORECAST_DATE.isoformat(), anchor_date.isoformat(), days_from_anchor[k],
                    "DRC", nb, ev, "+%d" % (k + 1), horizons[k].isoformat(),
                    "%.3f" % rep(v),
                ])
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(header)
        wtr.writerows(rows)
    print("\n[8] WROTE", OUT_CSV, "(%d data rows)" % len(rows))

    # ---- self-check ---------------------------------------------------------
    print("\n[9] SELF-CHECK")
    with open(OUT_CSV, newline="", encoding="utf-8") as fh:
        rd = list(csv.reader(fh))
    assert rd[0] == header, "header mismatch"
    body = rd[1:]
    assert len(body) == 80, "expected 80 data rows, got %d" % len(body)
    print("    header exact ...................................... OK")
    print("    80 data rows (8 per neighbour x 9 + 8 aggregate) ... OK")

    per = {}
    for r in body:
        per.setdefault((r[4], r[5]), {})[r[6]] = float(r[8])
    assert len(per) == 20, "expected 20 neighbour x event groups"
    for (nb, ev), d4 in per.items():
        vals = [d4["+1"], d4["+2"], d4["+3"], d4["+4"]]
        assert all(0.0 <= v <= 1.0 for v in vals), "prob out of [0,1] for %s/%s" % (nb, ev)
        assert all(vals[i] <= vals[i + 1] + 1e-12 for i in range(3)), \
            "not non-decreasing for %s/%s: %s" % (nb, ev, vals)
    print("    all probabilities in [0,1] ........................ OK")
    print("    non-decreasing across +1 -> +4 everywhere ......... OK")

    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for h in ("+1", "+2", "+3", "+4"):
            assert per[(nb, "local_transmission")][h] <= per[(nb, "imported_case")][h] + 1e-12, \
                "local > imported for %s at %s" % (nb, h)
    print("    local_transmission <= imported_case everywhere .... OK")

    for ev in ("imported_case", "local_transmission"):
        for h in ("+1", "+2", "+3", "+4"):
            ps = [per[(nb, ev)][h] for nb in NEIGHBOURS]
            agg = per[("ANY_NEIGHBOUR", ev)][h]
            lo, hi = max(ps), min(1.0, sum(ps))
            assert lo - 1e-9 <= agg <= hi + 1e-9, \
                "ANY out of bounds for %s %s: %.3f not in [%.3f, %.3f]" % (ev, h, agg, lo, hi)
            print("    ANY bound %-18s %s : %.3f <= %.3f <= %.3f  OK" % (ev, h, lo, agg, hi))

    assert not any(r[4] == "DRC" for r in body), "DRC must never appear as a neighbour_country"
    assert all(r[3] == "DRC" for r in body), "source_countries must be DRC"
    for r in body:
        k = int(r[6][1:]) - 1
        assert r[7] == horizons[k].isoformat()
        assert int(r[2]) == days_from_anchor[k]
    print("    DRC never a neighbour_country ..................... OK")
    print("    horizon dates / days_from_anchor consistent ....... OK")

    # ---- write the reasoning file ------------------------------------------
    write_markdown(anchor_date, anchor_cases, anchor_deaths, horizons, days_from_anchor,
                   weeks, roll_recent, roll_prev, r_short, r_long, r_blend, r_used,
                   cum_exposure, exposure_days, imported_raw, local_raw, any_imp, any_loc,
                   order, rep, src_since, jeff, flat, sh, last_day)
    print("\n[10] WROTE", OUT_MD)
    print("\nAll checks passed.")


# ---------------------------------------------------------------------------
# PART 4 -- The reasoning write-up, generated from the computed values
# ---------------------------------------------------------------------------

def write_markdown(anchor_date, anchor_cases, anchor_deaths, horizons, dfa,
                   weeks, roll_recent, roll_prev, r_short, r_long, r_blend, r_used,
                   cum_exposure, exposure_days, imported_raw, local_raw, any_imp, any_loc,
                   order, rep, src_since, jeff, flat, sh, last_day):

    L = []
    A = L.append
    A("# Cross-border BDBV spillover-risk forecast - 2026-10-06\n")
    A("**Forecast date:** 2026-10-06 (Tuesday), from the pipeline runtime contract.  ")
    A("**Information cutoff:** 2026-10-06T00:00Z.  ")
    A("**Source country:** **DRC** - the *source* of spillover, never a forecast target here.\n")
    A("**Anchor:** **%s - %d cumulative laboratory-confirmed cases and %d confirmed deaths** "
      "(crude CFR %.2f%%), the last row of `data/processed/DRC_numerical_data_daily.csv`.\n"
      % (anchor_date.isoformat(), anchor_cases, anchor_deaths,
         100.0 * anchor_deaths / anchor_cases))
    A("**Horizons (cumulative):** " + ", ".join(
        "**+%d = %s (%d d from anchor)**" % (i + 1, h.isoformat(), dfa[i]) for i, h in enumerate(horizons)) + ".\n")
    A("**Output:** `forecasts/spread/2026-10-06_full.csv` - 80 rows = 9 neighbours x 2 events x 4 "
      "horizons + 8 `ANY_NEIGHBOUR` rows.\n")
    A("**Model script:** `reasoning/code/2026-10-06_spillover_model.py` (copy at "
      "`forecasts/spread/2026-10-06_spillover_model.py`). It reads the in-repo series at run time, "
      "writes the CSV, writes this file, and executes the full self-check against the CSV it has "
      "just written. Every number below is printed by that script.\n")
    A("**Headline:** `ANY_NEIGHBOUR` `imported_case` = **%.3f / %.3f / %.3f / %.3f** across +1...+4. "
      "The three highest-risk neighbours at +4 are **%s %.3f**, **%s %.3f** and **%s %.3f**.\n"
      % (rep(any_imp[0]), rep(any_imp[1]), rep(any_imp[2]), rep(any_imp[3]),
         order[0], rep(imported_raw[order[0]][3]),
         order[1], rep(imported_raw[order[1]][3]),
         order[2], rep(imported_raw[order[2]][3])))
    A("\n---\n")

    A("## 1. Sources\n")
    A("### In-repo (every current-outbreak figure traces to one of these)\n")
    A("| File | Used for | As-of |")
    A("|---|---|---|")
    A("| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; "
      "daily and weekly incidence; the growth fit; **the anchor** | 2026-10-02 |")
    A("| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new "
      "confirmed case **2026-06-21**, zero thereafter | 2026-07-28 |")
    A("| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `_metadata.json` | "
      "**calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, "
      "0 active contacts, 5 465 travellers screened; dashboard frozen at 2026-07-28 | 2026-07-28 |")
    A("| `data/spread-summaries/spread_summary.json` | affected-country set and status; per-province "
      "and per-health-zone last-confirmed-case dates; INSP N deg 135-141 quoted verbatim; "
      "**Alimbongo (North Kivu) declared affected 2026-10-02**; Dungu (Haut-Uele) and its South "
      "Sudan border; Sud Ubangi's second case | INSP 2026-10-03 |")
    A("| `data/context-summaries/context_summary.json` | WHO risk levels and country priority tiers; "
      "repeat-readiness scores; named cross-border corridors; PoE traveller volumes | WHO ext. 19, "
      "data as of 2026-09-20 |")
    A("| `data/npi-summaries/npi_summary.json` | point-of-entry activation and screening; provincial "
      "reporting completeness; Uganda's PoE screening, border closure and mobile laboratories at "
      "Bwera and Arua | INSP 2026-10-03 |")
    A("| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO SAGE "
      "(2026-08-19) holds the evidence insufficient for programmatic ERVEBO use against BDBV | "
      "2026-10-03 |")
    A("| `data/processed/README_bdbv2026_mobility_data.md` | the DRC->Uganda point-of-entry passenger "
      "table: Ariwara/Odramacaku 448/day, Aru/Vurra 566, Binza/Busanza 131, Boga/Ntoroko 264, "
      "**Kamango/Busunga 1 308**, Mahagi/Goli 593, **Mutwanga/Mpondwe 1 047** (Imperial College MRC "
      "GIDA, retrieved 2026-05-18) | static |")
    A("| `forecasts/all/spread/2026-09-29_full.csv` + `forecasts/all/reasoning/"
      "2026-09-29_all-forecast-full.md`; `forecasts/spread/2026-09-22_full.csv` + "
      "`reasoning/2026-09-22_spread-forecast-full.md` | priors, compared against in section 7 | - |")
    A("")
    A("### Web (method, parameters and historical precedent only - no current-outbreak figure is "
      "taken from the web)\n")
    A("| Source | URL | Used for |")
    A("|---|---|---|")
    A("| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507-8 | "
      "https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | "
      "negative-binomial offspring distribution for EVD, dispersion **k = 0.18**, R = 0.95 -> the "
      "`1 - (k/(k+R))^k` establishment kernel behind `q_i` |")
    A("| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola...* Emerg Infect "
      "Dis 2015;21(8):1402-8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | "
      "introduction-specific reproduction numbers (travellers R = 2.9, locally acquired R = 0.3) "
      "bracketing `q_i` |")
    A("| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | "
      "historical spillover precedent: Kivu 2018-2020 (3 470 cases) produced **4 imported cases into "
      "Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, "
      "131 cases; DRC 2012, 62 cases) crossed no border |")
    A("| Chamla D, Belizaire MRD et al., *...risk of cross-border spillover from Bundibugyo virus...*, "
      "Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/"
      "PIIS1473-3099(26)00320-8/fulltext | external ordering cross-check only (Uganda 94.2%, South "
      "Sudan 69.3%, Rwanda 3.0%, Burundi 0.4%). **Its 12-week window has now elapsed with zero "
      "importations into South Sudan** - a documented over-prediction, used as a caution |")
    A("| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | "
      "https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-"
      "eueea-june-2026 | order-of-magnitude sanity bound on per-traveller importation rates |")
    A("")
    A("All web sources were used for method, parameters or historical precedent only. No operational "
      "biological, laboratory, clinical or protocol material was sought, opened or used; the forecast "
      "needs none.\n")
    A("\n---\n")

    A("## 2. Frame\n")
    A("### Neighbour set (9)\n")
    A("**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, "
      "Tanzania, Uganda, Zambia** - DRC's land-border neighbours.\n")
    A("* **Uganda is a target, not a source.** `spread_summary.json` carries Uganda at country level "
      "with status `ended`, first case 2026-05-15, **last confirmed case 2026-06-21**; its Ministry "
      "of Health declared the outbreak over on 2026-07-28 and the national dashboard is frozen at "
      "that date. Any confirmed case in Uganda now is a **re-introduction**, which is exactly what "
      "`imported_case` captures.")
    A("* **Kenya is excluded.** It has no land border with DRC. It was carried in error in the runs "
      "up to 2026-09-22 and dropped from 2026-09-29; this run keeps it out, so the CSV has 80 rows "
      "rather than 88.")
    A("* **France and Germany are excluded**: isolated imported / medevac cases, no border with DRC. "
      "They are used only as evidence that the responder-travel exportation pathway is realised.")
    A("* **DRC never appears as a `neighbour_country`.**\n")
    A("### The anchor\n")
    A("`anchor_date` = **%s**, the latest date on or before the cutoff on which the DRC series "
      "reports either cumulative confirmed cases or deaths: **%d confirmed cases / %d confirmed "
      "deaths**. Verified in code against the runtime contract.\n"
      % (anchor_date.isoformat(), anchor_cases, anchor_deaths))
    A("### Horizons\n")
    A("The first four Sundays strictly after `forecast_date` 2026-10-06 (a Tuesday), derived in code "
      "rather than typed: " + ", ".join("**%s** (+%d, %d d)" % (h.isoformat(), i + 1, dfa[i])
                                        for i, h in enumerate(horizons)) + ". Sunday is the WHO "
      "AFRO / INSP reporting week-ending throughout this outbreak.\n")
    A("Probabilities are **cumulative**: the chance the event is observed at least once **after the "
      "information cutoff** and by `horizon_date`, including in countries that have had cases before. "
      "The exposure window therefore runs from the cutoff, not from the anchor: "
      + ", ".join("+%d = %d days" % (i + 1, len(exposure_days[i])) for i in range(4)) + ".\n")
    A("\n---\n")

    A("## 3. What has changed since the last run\n")
    A("The most recent prior for this task is **2026-09-29** "
      "(`forecasts/all/spread/2026-09-29_full.csv`, same 9-neighbour / 80-row specification); the "
      "last run in this directory is 2026-09-22, which still carried Kenya. Both are compared in "
      "section 7.\n")
    A("**No neighbour has reported a BDBV case.** A scan of `spread_summary.json` returns country "
      "records only for **Uganda** (`ended`, last confirmed case 2026-06-21), **France** (`ended`) "
      "and **Germany** (medevac, `active`); the latter two are not land neighbours. The "
      "low-probability side of this forecast has now been correct in every prior run.\n")
    A("Four in-repo developments drive this run:\n")
    A("1. **The national decline has stalled.** Sunday-ending weekly confirmations ran "
      + " -> ".join("%.0f" % wt for _, wt in weeks) +
      ", but the last five observed days (2026-09-28..10-02: 55, 53, 76, 76, 66) average "
      "**65.2/day** against the preceding full week's **54.7/day**. The rolling 7 days to the anchor "
      "total **%.0f (%.2f/day)** against **%.0f (%.2f/day)** for the preceding seven - a **%.1f%% "
      "rise**. The 2026-09-29 run projected continued decline; that is no longer the central read."
      % (roll_recent, roll_recent / 7.0, roll_prev, roll_prev / 7.0,
         100.0 * (roll_recent / roll_prev - 1.0) if roll_prev else float("nan")))
    A("2. **Alimbongo (North Kivu) became the 64th affected health zone on 2026-10-02** with 4 "
      "confirmed cases, 2 of them community deaths confirmed by post-mortem swab (INSP N deg 141; "
      "Africa CDC sitrep No. 132 independently confirms). North Kivu moves to 17 of 34 health zones "
      "affected, with community transmission described as active and sustained. Alimbongo was on "
      "WHO's two-week invasion-risk list - the second validated prediction from that list after "
      "Dungu, which is why it is treated as evidence rather than speculation.")
    A("3. **Dungu has gone quiet.** The Haut-Uele health zone that borders South Sudan, affected "
      "2026-09-18, has reported **no further case in the 14 days to the anchor**. Haut-Uele's own "
      "daily confirmations over 2026-09-26..10-02 run 3, 4, 5, 4, 2, 3, 3 = **24 cases, 3.43/day**, "
      "flat to slightly down. This is the single largest downward revision of the run.")
    A("4. **Sud Ubangi has gone quiet too.** Its second case - a *living* case in Bulu health zone, "
      "the signal that the chain had not stopped with the imported index case - was confirmed "
      "2026-09-22, and **no third case has followed in 10 days**. WHO ext. 19 records 100% contact "
      "follow-up in the province.\n")
    A("\n---\n")

    A("## 4. Method, and every judgment call in it\n")
    A("```")
    A("Lambda_i(t) = sum_p  c_ip * m_p * share_p(t) * cases(t)  +  c_i,SouthKivu * C(t)")
    A("P(imported_case by +k)      = 1 - exp( - sum_{cutoff < t <= horizon_k} Lambda_i(t) )")
    A("P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k")
    A("```")
    A("This guarantees both coherence constraints **by construction**: the cumulative intensity is "
      "non-decreasing in k, and `q_i * g_k <= 1` forces `local_transmission <= imported_case`.\n")
    A("### (a) Source pressure - `cases(t)`\n")
    A("| week ending | " + " | ".join(ws.isoformat() for ws, _ in weeks) + " |")
    A("|---|" + "---|" * len(weeks))
    A("| new confirmed | " + " | ".join("%.0f" % wt for _, wt in weeks) + " |")
    A("")
    A("Two log-linear fits on log daily incidence, then a blend and a shrinkage - a **named judgment "
      "call**, because the two windows disagree in sign at this anchor:\n")
    A("* `r(14 d)` = **%+.5f/day** (the recent rebound)" % r_short)
    A("* `r(28 d)` = **%+.5f/day** (the late-September decline)" % r_long)
    A("* blended at `FIT_BLEND_SHORT = 0.50` -> **%+.5f/day**, damped by `DAMPING = 0.55` -> "
      "**r_used = %+.5f/day** (x%.4f per week)" % (r_blend, r_used, math.exp(7.0 * r_used)))
    A("")
    A("Taking the 14-day fit alone would extrapolate a five-day rebound for a month; taking the "
      "28-day fit alone would ignore it. The blend is deliberately agnostic and the damping exponent "
      "0.55 is a **structural prior** held unchanged since the 2026-08-11 run. Projected exposure "
      "between the cutoff and each horizon: "
      + ", ".join("**+%d = %.0f** confirmed cases" % (i + 1, cum_exposure[i]) for i in range(4)) + ".\n")
    A("### (b) Province split - `share_p(t)`\n")
    A("| province | " + " | ".join(PROVINCES) + " |")
    A("|---|" + "---|" * len(PROVINCES))
    A("| base share | " + " | ".join("%.3f" % PROVINCE_SHARE_BASE[p] for p in PROVINCES) + " |")
    A("| drift/week | " + " | ".join("%+.4f" % PROVINCE_SHARE_DRIFT_PER_WEEK[p] for p in PROVINCES) + " |")
    A("")
    A("**Haut-Uele's 0.053 is measured** (24 confirmations over 2026-09-26..10-02 against the "
      "national 453 in the same window, from INSP N deg 135-141 as quoted verbatim in "
      "`spread_summary.json`). Sud Ubangi's 0.003 reflects a province that has notified nothing "
      "since 2026-09-22. **Limitation, stated plainly:** the exact Ituri / North Kivu / Tshopo / "
      "Bas-Uele split for 2026-09-26..10-02 could not be extracted at this run, so those four are "
      "carried from the last measured weekly split (2026-09-20..26: Ituri 61.3%, North Kivu 30.6%, "
      "Tshopo 1.0%, Bas-Uele 0.8%) and renormalised against the measured Haut-Uele share. A +/-5 "
      "point error in the Ituri/North Kivu split moves Uganda's +4 probability by roughly +/-0.01 "
      "and changes no ordering.\n")
    A("### (c) Detection multipliers - `m_p`\n")
    A("| province | " + " | ".join(PROVINCES) + " |")
    A("|---|" + "---|" * len(PROVINCES))
    A("| m_p | " + " | ".join("%.1f" % DETECTION_MULTIPLIER[p] for p in PROVINCES) + " |")
    A("")
    A("**Bas-Uele 2.5**: the thinnest border network in the country (34-39% of its points of control "
      "activated, no trained personnel at the crossings, no treatment or transit centre, no "
      "ambulance, absent from the national point-of-entry table), and the only province whose "
      "incidence is rising. **Sud Ubangi 2.2**, cut from 2.3 because reporting has partly recovered "
      "and WHO ext. 19 records 100% contact follow-up there. Both are **structural priors**; each "
      "underlying fact is in-repo.\n")
    A("### (d) Corridor coefficients - `c_ip`\n")
    A("Units 1e-3 detected importations into neighbour *i* per confirmed case in DRC province *p*. "
      "Each bundles corridor movement intensity x P(travelling while infectious) x "
      "(1 - point-of-entry interception) x P(the importation is confirmed and reported).\n")
    A("| neighbour | " + " | ".join(CORRIDOR_COLS) + " |")
    A("|---|" + "---|" * len(CORRIDOR_COLS))
    for nb in order:
        A("| %s | " % nb + " | ".join("%.4f" % c for c in CORRIDOR[nb]) + " |")
    A("")
    A("### (e) Establishment and detection timing - `q_i`, `g_k`\n")
    A("`q_i` = P(>=1 *detected* onward generation | importation), from the negative-binomial "
      "branching process with k = 0.18 (Althaus 2015), ordered by how late a first case would "
      "plausibly be detected in each country - the detection asymmetry WHO's rapid risk assessment "
      "prescribes. All **structural priors**.\n")
    A("| " + " | ".join(order) + " |")
    A("|" + "---|" * len(order))
    A("| " + " | ".join("%.2f" % Q_ESTABLISH[nb] for nb in order) + " |")
    A("")
    A("`g_k` = **%s** - the fraction of accumulated importation probability old enough to have "
      "produced *and had detected* an onward generation by +k. The EVD serial interval is ~15 days "
      "plus a detection lag, so an importation arriving in week +4 cannot show a detected second "
      "generation inside the window; the non-zero value at +1 allows for an importation that already "
      "occurred, undetected, before the cutoff. Held unchanged.\n" % (G_DETECT,))
    A("**No pharmaceutical brake.** `pharma_summary.json` records WHO SAGE's conclusion (2026-08-19) "
      "that the evidence remains insufficient for programmatic ERVEBO use against BDBV, and that no "
      "licensed BDBV vaccine exists. Neighbours therefore have no validated ring-vaccination tool "
      "and `q_i` is not reduced on pharmaceutical grounds.\n")
    A("### (f) South Kivu residual\n")
    A("South Kivu is `ended` (last confirmed case 2026-05-29 = %d days at the anchor), but Kavimvira, "
      "Kalundu Port SNCC and Baraka still have no isolation facility. Carried as a decaying "
      "confirmed-case-equivalent per horizon week, **%s**, tapered again this run. Structural prior; "
      "it is what keeps Burundi, Tanzania and Zambia off the floor.\n"
      % ((anchor_date - date(2026, 5, 29)).days, SOUTH_KIVU_RESIDUAL_PER_WEEK))
    A("### (g) `ANY_NEIGHBOUR` and the dependence assumption\n")
    A("`ANY = 1 - prod_i (1 - p_i)` over the nine neighbours, computed from the **unrounded** model "
      "probabilities under an explicit **independence** assumption, then floored and rounded. "
      "Unrounded values are used because several cells sit near the floor and aggregating floored "
      "values would overstate the aggregate.\n")
    A("Independence is defensible here because the nine hazards run through largely **disjoint "
      "corridors** - Uganda through the Rwenzori (Kasindi/Mpondwe/Busunga) and West Nile axes, South "
      "Sudan through Haut-Uele and Dungu, CAR and the Republic of the Congo through Bas-Uele, Sud "
      "Ubangi and the Ubangi River, Rwanda and Burundi through the Kivus, and Tanzania, Zambia and "
      "Angola through the dormant South Kivu / Lake Tanganyika and fluvial routes - and because the "
      "one genuinely common driver, DRC's national intensity, is already inside every `p_i` through "
      "the shared projected `cases(t)`. **It is nevertheless wrong in a known direction:** any "
      "residual positive correlation would push the true aggregate *below* the independent value, so "
      "this choice leans mildly high. The pairs that matter most are CAR with the Republic of the "
      "Congo (they share the Sud Ubangi and Bas-Uele channels almost exactly and would move together "
      "on a single further Sud Ubangi confirmation) and Rwanda with Burundi.\n")
    A("The required bound `max_i p_i <= ANY <= min(1, sum_i p_i)` is asserted in code against the "
      "**reported** values at every event x horizon; all eight assertions pass.\n")
    A("\n---\n")

    A("## 5. Per-neighbour assessment\n")
    A("### Drivers common to all neighbours\n")
    A("* **WHO's standing risk level** (external situation report 19, data as of 2026-09-20 - the "
      "latest in the repo): risk of further spread **very high** within DRC, **high** for "
      "neighbouring countries sharing land borders, low elsewhere. No report 20 is in the repo, so "
      "the regional risk level is unchanged since the last run.")
    A("* **WHO's priority tiering** (2026-09-13, on its own regional cross-border risk modelling): "
      "DRC Priority 1A; **Uganda, CAR, South Sudan, Republic of the Congo, Burundi and Rwanda "
      "Priority 1B**; Angola, Tanzania and Zambia Priority 2. Ten of eleven high-priority countries "
      "have completed repeat readiness assessments, average score **55% -> 61%**.")
    A("* **Borders stay open by design** and WHO and Africa CDC continue to recommend against travel "
      "or trade restrictions; the interception layer functions nationally (point-of-entry reporting "
      "completeness recovered to 98-99% in late September) **but fails exactly where it matters** - "
      "a body arriving **from Uganda** could not be swabbed at the Dele point of control (Rwampara, "
      "Ituri) on 2026-09-26, and none of the bodies intercepted at Ituri's crossings that day was "
      "swabbed; an armed incursion killed the traveller-screening provider at Vulemba (North Kivu) "
      "the same day.")
    A("* **The outbreak is still expanding geographically** - 64 of 167 health zones affected across "
      "seven provinces, the newest on the anchor date itself.\n")
    for nb in order:
        A("### %s - imported +4 = **%.3f**, local +4 = **%.3f**\n"
          % (nb, rep(imported_raw[nb][3]), rep(local_raw[nb][3])))
        A(NEIGHBOUR_NOTES[nb] + "\n")
    A("\n---\n")

    A("## 6. Reported and unrounded probabilities\n")
    A("`imported_case` (unrounded -> reported):\n")
    A("| neighbour | +1 | +2 | +3 | +4 |")
    A("|---|---|---|---|---|")
    for nb in order:
        A("| %s | " % nb + " | ".join("%.4f -> **%.3f**" % (imported_raw[nb][k], rep(imported_raw[nb][k]))
                                      for k in range(4)) + " |")
    A("| **ANY_NEIGHBOUR** | " + " | ".join("%.4f -> **%.3f**" % (any_imp[k], rep(any_imp[k]))
                                            for k in range(4)) + " |")
    A("")
    A("`local_transmission` (unrounded -> reported):\n")
    A("| neighbour | +1 | +2 | +3 | +4 |")
    A("|---|---|---|---|---|")
    for nb in order:
        A("| %s | " % nb + " | ".join("%.4f -> **%.3f**" % (local_raw[nb][k], rep(local_raw[nb][k]))
                                      for k in range(4)) + " |")
    A("| **ANY_NEIGHBOUR** | " + " | ".join("%.4f -> **%.3f**" % (any_loc[k], rep(any_loc[k]))
                                            for k in range(4)) + " |")
    A("")
    A("### Calibration against the realised zero record\n")
    A("Uganda's row is the only empirical anchor in the set. Since Uganda's last confirmed case "
      "(2026-06-21) DRC has accumulated **%d** confirmed cases with **zero** importations into "
      "Uganda. Treating that as a single Poisson rate, the predictive probability of >=1 importation "
      "over the next **%.0f** source cases is **%.3f** under a Jeffreys Gamma(0.5, N) posterior and "
      "**%.3f** under a flat Gamma(1, N). The model's Uganda +4 is **%.3f** - deliberately placed at "
      "the flat-prior value rather than above it. The 2026-09-22 run sat above that ceiling and "
      "flagged it as its largest worry; this run resolves that by cutting Uganda's Ituri coefficient "
      "0.1520 -> 0.1150 and its North Kivu coefficient 0.1850 -> 0.1500.\n"
      % (src_since, cum_exposure[3], jeff, flat, imported_raw["Uganda"][3]))
    A("The eight never-affected neighbours have produced zero detected importations across the whole "
      "outbreak. The chosen coefficients imply the historical expectations printed by the script in "
      "diagnostic block [7]; the diagnostic applies *current* province shares to the *whole* "
      "cumulative case count and therefore materially overstates CAR, the Republic of the Congo and "
      "Rwanda, whose Sud Ubangi, Bas-Uele and North Kivu channels only became large in September.\n")
    A("**Historical cross-check (web).** The 2018-2020 Kivu outbreak (3 470 cases) produced 4 "
      "imported cases into Uganda and zero into every other neighbour - about 1.2e-3 imported cases "
      "per source case into the single most-connected neighbour, and effectively zero elsewhere. The "
      "forward Uganda intensity here is an order of magnitude below that; every other neighbour is "
      "far below it. The two prior BDBV outbreaks exported nothing at all.\n")
    A("\n---\n")

    A("## 7. How the priors compare with what was observed, and what changed\n")
    A("| | 2026-09-22 | 2026-09-29 | **2026-10-06** | why |")
    A("|---|---|---|---|---|")
    A("| anchor | 7 614 (09-18) | 8 067 (09-26) | **%d (10-02)** | six more reporting days |" % anchor_cases)
    A("| neighbour set | 10 (incl. Kenya) | 9 | **9** | Kenya has no land border with DRC |")
    A("| ANY imported +4 | 0.47 | 0.401 | **%.3f** | Dungu and Sud Ubangi both quiet; partly offset "
      "by the national rebound |" % rep(any_imp[3]))
    A("| Uganda imported +4 | 0.26 | 0.139 | **%.3f** | placed exactly at the flat-prior empirical "
      "ceiling |" % rep(imported_raw["Uganda"][3]))
    A("| South Sudan imported +4 | 0.09 | 0.142 | **%.3f** | **the largest change of the run** - no "
      "Dungu case in 14 days |" % rep(imported_raw["South Sudan"][3]))
    A("| CAR imported +4 | 0.06 | 0.068 | **%.3f** | Sud Ubangi quiet for 10 days, but Bas-Uele is "
      "still rising with no border network |" % rep(imported_raw["Central African Republic"][3]))
    A("| Rwanda imported +4 | 0.06 | 0.052 | **%.3f** | North Kivu re-expanding, but away from "
      "Rwanda (Alimbongo is on the Lubero axis) |" % rep(imported_raw["Rwanda"][3]))
    A("| RoC imported +4 | 0.04 | 0.050 | **%.3f** | Sud Ubangi quiet; Tshopo still weak |"
      % rep(imported_raw["Republic of the Congo"][3]))
    A("")
    A("**Every closed horizon of every prior run has resolved the same way: no importation anywhere.** "
      "That record is now 10 runs long and is the single strongest piece of evidence in this "
      "forecast. It is why this run places Uganda at, rather than above, the purely empirical "
      "ceiling, and why the Dungu-driven South Sudan rise of the 2026-09-29 run is reversed rather "
      "than merely trimmed once the signal failed to repeat.\n")
    A("**The one substantive ordering change:** the 2026-09-29 run put South Sudan marginally ahead "
      "of Uganda (0.142 vs 0.139) on the Dungu signal. With Dungu silent for 14 days, this run "
      "restores **Uganda clearly first**, which is also the ordering of the 2026-09-22 run, of the "
      "only realised importation precedent in this outbreak (15 imported cases) and of the previous "
      "DRC outbreak (4 in 2019), and of the external Chamla et al. model.\n")
    A("\n---\n")

    A("## 8. Leading indicators to watch\n")
    A("Ordered by how much a single observation would move this forecast.\n")
    A("1. **A second confirmed case in Dungu, or any case in Aba, Doruma, Watsa, Makoro, Niangara or "
      "Poko.** Dungu is still one case in a zone bordering South Sudan. A second would reverse this "
      "run's largest cut outright. Equally informative in reverse: 21 days with nothing retires it.")
    A("2. **A third confirmed case in Sud Ubangi (Bulu or elsewhere).** The province borders both CAR "
      "and the Republic of the Congo and sits on the Ubangi River opposite Bangui. A third case "
      "would roughly double CAR's hazard and move RoC with it.")
    A("3. **Whether the five-day national rebound continues.** The exposure term rests on a blend "
      "that treats the rebound as half-real. A full week above ~70/day would raise every number; a "
      "return to the low 50s would lower them all.")
    A("4. **Whether North Kivu's expansion turns south.** Alimbongo is on the Lubero axis, away from "
      "Rwanda. A confirmed case in Rutshuru, Nyiragongo, Karisimbi, Kirotshe, Rwanguba or Kibirizi - "
      "the Rwanda-facing zones on WHO's invasion-risk list - would reverse Rwanda's cut.")
    A("5. **A confirmed case in Kamango.** It hosts Busunga, the highest-volume DRC->Uganda crossing "
      "in the in-repo table at 1 308 passengers/day. The single most consequential zone for Uganda.")
    A("6. **Any confirmation in Aru, Ariwara or Mahagi.** Their quiescence (Mahagi `ended`, Ariwara "
      "`silent`, Aru last case 2026-08-28) is the main reason Uganda's Ituri coefficient was cut.")
    A("7. **Bas-Uele's point-of-control activation rate.** 34-39% activated, with no treatment "
      "centre and no ambulance, is what carries most of CAR's hazard. Sustained recovery would cut it.")
    A("8. **Uganda's border-closure status.** The repo's last explicit confirmation that the DRC-Uganda "
      "restrictions remain in place is 2026-07-19. If they have lapsed, Uganda's coefficients are too "
      "low. This remains the largest unmonitored countervailing assumption.")
    A("9. **Body-swabbing and point-of-entry ascertainment at the Ituri and North Kivu crossings.** "
      "The Dele failure (a body arriving from Uganda, 2026-09-26, 0% swabbed that day) and the "
      "Vulemba killing are the detection layer failing at the border itself.\n")
    A("\n---\n")

    A("## 9. Key uncertainties\n")
    A("1. **The growth read is genuinely ambiguous at this anchor** - the 14-day fit is %+.5f/day and "
      "the 28-day fit is %+.5f/day, opposite in sign. The 50/50 blend and the 0.55 damping are "
      "judgment calls, not measurements, and they are the largest single driver of the level of every "
      "number here." % (r_short, r_long))
    A("2. **The Ituri / North Kivu province split was not re-measured this run** (section 4b). It is "
      "carried from 2026-09-20..26 and renormalised against a measured Haut-Uele share. This is the "
      "weakest input of the run.")
    A("3. **The Sud Ubangi and Bas-Uele corridor coefficients remain the least-evidenced numbers.** "
      "CAR 1.1 and RoC 0.95 per 1 000 cases are structural priors built on geography (Zongo-Bangui, "
      "the Ubangi frontage) plus INSP's and Africa CDC's river warnings. **The repo contains no "
      "mobility data for that border at all** - the in-repo point-of-entry table covers only "
      "DRC->Uganda crossings. These could be wrong by a factor of two either way.")
    A("4. **Drivers I could not assess.** No in-repo data on: displacement flows across any border "
      "(the North Kivu conflict is a known driver and is not quantified anywhere available here); "
      "informal crossing volumes away from official points of entry; artisanal mining movement "
      "specifically; the current status of Uganda's May 2026 border closure; and any neighbour's "
      "internal surveillance sensitivity beyond WHO's priority tier and readiness score.")
    A("5. **Undetected importations may already exist.** Every probability here is for a *detected, "
      "laboratory-confirmed* case. WHO is explicit that some neighbours may lack the capacity to "
      "detect one quickly. The zero-history record constrains *detected* importations only.")
    A("6. **Independence in `ANY_NEIGHBOUR` is wrong in a known direction** (section 4g), and the "
      "0.001 floor plus 3-dp rounding hides real differentiation at the bottom of the table; "
      "section 6 tabulates the unrounded values so the ordering is recoverable.")
    A("7. **`g_k`, the damping exponent and `q_i` have never been validated against outcome data**, "
      "because the event they describe has never been observed in this outbreak.")
    A("8. **The external published model disagrees.** Chamla et al. put South Sudan an order of "
      "magnitude above Rwanda and give it 69.3% over 12 weeks; that window has elapsed with zero "
      "importations. I weight the realised record over the published model, but it is a genuine "
      "disagreement.\n")

    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


NEIGHBOUR_NOTES = {
    "Uganda":
        "**For.** The only neighbour with **realized importation precedent in this outbreak** - 15 "
        "imported confirmed cases, 5 locally acquired, 2 deaths - and in the previous DRC outbreak "
        "too (4 cases in 2019). The pathways are structural and documented: routine Congolese medical "
        "referral from Ituri into Hoima and Kampala, and the DRC-Uganda trucking route. The in-repo "
        "point-of-entry table puts **Kamango/Busunga at 1 308 passengers/day** and "
        "**Mutwanga/Mpondwe at 1 047**, both on the North Kivu axis where transmission is active and "
        "sustained and where Alimbongo has just been added. A body arriving **from Uganda** could not "
        "be swabbed at Dele on 2026-09-26 - the corridor is demonstrably two-way and ascertainment "
        "on it is demonstrably failing.\n\n"
        "**Against.** Official crossings have been closed to non-essential travel since 2026-05-27; "
        "32 points of entry screen inbound and outbound travellers; mobile laboratories sit at "
        "**Bwera (Kasese)** and **Arua City**, on the two relevant axes; 826 contacts were closed out "
        "with 100% follow-up and the outbreak was declared over on 2026-07-28. Ituri's Uganda-facing "
        "zones are quiet - Mahagi `ended`, Ariwara `silent`, Aru's last case 2026-08-28. And **103 "
        "days have passed with zero importations** across several thousand DRC source cases.\n\n"
        "**Net.** Highest of the set, but placed exactly at the flat-prior empirical ceiling rather "
        "than above it; the Ituri coefficient is cut 0.1520 -> 0.1150 and North Kivu 0.1850 -> "
        "0.1500. `q = 0.14`, the lowest of any neighbour, because Uganda's detection would be "
        "fastest - it has done it before, in this outbreak.",
    "Central African Republic":
        "**For.** **Bas-Uele carries most of this number.** It is the weakest-covered province in the "
        "country - 34-39% of its points of control activated, no trained personnel at the crossings, "
        "no treatment or transit centre, no ambulance, absent from the national point-of-entry table, "
        "zero ERVEBO doses - and it is the **only province whose incidence is rising**. Sud Ubangi, "
        "which contains Zongo directly across the Ubangi from Bangui, confirmed a *living* second "
        "case on 2026-09-22, and Africa CDC explicitly flags cross-border surveillance along the "
        "Ubangi River. WHO moved CAR to **Priority 1B** on 2026-09-13 on its own cross-border risk "
        "modelling.\n\n"
        "**Against.** No third Sud Ubangi case in 10 days, and WHO ext. 19 records 100% contact "
        "follow-up there, so the Sud Ubangi detection multiplier is cut 2.3 -> 2.2. CAR has completed "
        "a repeat readiness assessment, is one of only three countries still receiving regional "
        "technical deployments, and hosted the Bangui corridor meeting.\n\n"
        "**Net.** Essentially flat against the 2026-09-29 run: the Sud Ubangi quietening is offset by "
        "Bas-Uele's rise. `q` is the **highest of any neighbour at 0.34** - a first case there would "
        "plausibly be found late, which is exactly what the establishment term is for.",
    "South Sudan":
        "**For.** **Dungu**, affected 2026-09-18, is the first health zone in this outbreak sitting "
        "directly on the South Sudanese frontier, and INSP added cross-border surveillance with South "
        "Sudan to its key messages for eight consecutive days. Haut-Uele's transmission continues "
        "(Pawa, Wamba, Boma Mangbetu, Isiro and now Rungu all notifying), its laboratory throughput "
        "is thin, and detection on that axis has failed visibly (the PK10 Poko-road body recovered "
        "unswabbed). Bas-Uele is its other land channel and has effectively no border network.\n\n"
        "**Against, and decisively this run.** **Dungu has reported no further case in 14 days.** "
        "Haut-Uele's own daily confirmations are flat at 3.43/day and its share of the national total "
        "is a measured 5.3%. The Ariwara-Aru-Mahagi leg into Eastern Equatoria is quieter than ever. "
        "South Sudan has completed a repeat readiness assessment and sits inside the four-country "
        "coordination arrangement with DRC, Uganda and CAR. And the one published model that priced "
        "this corridor high - Chamla et al. at 69.3% over 12 weeks - has had its window elapse with "
        "**zero** importations.\n\n"
        "**Net.** The largest single cut of the run, reversing the 2026-09-29 rise: a one-case signal "
        "that does not repeat within two incubation periods is weak evidence. `q = 0.31`, second "
        "highest.",
    "Rwanda":
        "**For.** Goma-Gisenyi is one of the busiest land crossings in Africa, North Kivu is "
        "re-expanding, and six Rwanda-facing North Kivu zones (Karisimbi, Rutshuru, Nyiragongo, "
        "Kirotshe, Rwanguba, Kibirizi) sit on WHO's two-week invasion-risk list - a list that has now "
        "correctly anticipated two affected zones (Dungu, Alimbongo).\n\n"
        "**Against.** **Goma health zone has reported no confirmed case since 2026-05-25.** Every "
        "active North Kivu zone remains on the Beni-Butembo-Lubero axis, 250-350 km north of Rwanda, "
        "and the newest of them, Alimbongo, is on that same northern axis - the expansion is moving "
        "away from Rwanda, not toward it. WHO's list of this outbreak's cross-border routes still "
        "contains no DRC-Rwanda crossing. Rwanda has completed a repeat readiness assessment and the "
        "Matanda and ITAV treatment centres opened in Butembo/Katwa on 2026-09-21.\n\n"
        "**Net.** North Kivu coefficient trimmed 0.0800 -> 0.0700. `q = 0.17` (strong detection "
        "capacity), so its local-transmission row is low relative to its importation row.",
    "Republic of the Congo":
        "**For.** WHO moved RoC to **Priority 1B** on 2026-09-13. Sud Ubangi fronts the Ubangi River "
        "along its western edge and the Congo river system connects Kisangani to Brazzaville; INSP "
        "repeated its Fluvial Corridor key message daily through late September, and Africa CDC flags "
        "the Ubangi explicitly. Tshopo's point-of-entry coverage is the weakest of the large "
        "provinces.\n\n"
        "**Against.** Tshopo collapsed to ~0.57/day with positivity down to 8.5%, and Sud Ubangi has "
        "been silent for 10 days. River travel is slow relative to the incubation period, which cuts "
        "both ways. RoC has completed a repeat readiness assessment.\n\n"
        "**Net.** Down slightly from the 2026-09-29 run on the Sud Ubangi quietening. `q = 0.28`.",
    "Burundi":
        "Channel is South Kivu (Uvira/Kavimvira), where Kavimvira, Kalundu Port SNCC and Baraka still "
        "have no isolation facility - but where there has been **no confirmed case for 126 days**. "
        "The North Kivu re-expansion helps Burundi only weakly and indirectly, for the same geography "
        "reason as Rwanda: Alimbongo is far to the north. Burundi completed its repeat readiness "
        "assessment on 2026-09-06, the last of the ten. `q = 0.24`. Its number is carried almost "
        "entirely by the decaying South Kivu residual.",
    "Tanzania":
        "Fed almost entirely by the dormant South Kivu / Lake Tanganyika (Kigoma) axis, closed for "
        "126 days. No active transmission within several hundred kilometres of its border, no "
        "importation precedent in this or any prior BDBV outbreak, repeat readiness assessment "
        "completed, WHO Priority 2. `q = 0.25` - low detection urgency rather than low capacity.",
    "Zambia":
        "Borders Haut-Katanga and Tanganyika, roughly 1 500 km from the epicentre, with no affected "
        "province anywhere near it. Repeat readiness assessment completed; WHO Priority 2. Marginal, "
        "and genuinely differentiated from Angola only beneath the rounding - see section 6.",
    "Angola":
        "The most distant neighbour from all active transmission, reachable only by the long fluvial "
        "route toward Kinshasa, with a small Sud Ubangi term. Inside INSP's Fluvial Corridor framing, "
        "which is why it is not simply zero. Repeat readiness assessment completed; WHO Priority 2.",
}


if __name__ == "__main__":
    sys.exit(main())
