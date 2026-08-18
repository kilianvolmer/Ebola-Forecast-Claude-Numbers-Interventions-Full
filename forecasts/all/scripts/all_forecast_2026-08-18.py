#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Combined five-deliverable forecast pass for the 2026 Bundibugyo virus disease
outbreak (DR Congo; Uganda post-declaration).

forecast_date 2026-08-18 | anchor_date 2026-08-15 | current_week_ending 2026-08-16

Produces, in ONE shared frame and from ONE Monte-Carlo ensemble:
  forecasts/all/numbers/2026-08-18_full.csv
  forecasts/all/turning_points/2026-08-18_full.csv
  forecasts/all/spread/2026-08-18_full.csv
  forecasts/all/underreporting/2026-08-18_full.csv
  forecasts/all/future_underreporting/2026-08-18_full.csv

Every outbreak figure traces to an in-repository file:
  data/processed/DRC_numerical_data_daily.csv           (DRC cumulative confirmed cases/deaths)
  data/processed/DRC_numerical_data_daily_metadata.json (INSP sitrep provenance)
  data/processed/uganda/numerical_data_uganda_*.csv     (Uganda snapshot + daily series)
  data/context-summaries/context_summary.json           (INSP / WHO / Africa CDC narrative)
  data/spread-summaries/spread_summary.json             (per-health-zone status)
  data/npi-summaries/npi_summary.json, data/pharma-summaries/pharma_summary.json

Method parameters taken from the literature are cited in the reasoning file; no
outbreak figure is taken from the web.

Run:  python3 forecasts/all/scripts/all_forecast_2026-08-18.py
"""

import csv
import os
import datetime as dt
import numpy as np

SEED = 20260818
NDRAW = 200_000
RNG = np.random.default_rng(SEED)

REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(REPO, "forecasts", "all")
DATA = os.path.join(REPO, "data")

FORECAST_DATE = "2026-08-18"
ANCHOR_DATE = "2026-08-15"          # INSP sitrep n.093, reporting day 15 Aug (metadata insp_fallback)
CURRENT_WEEK_ENDING = "2026-08-16"  # reporting week (Sunday) containing the anchor
HORIZONS = ["+1", "+2", "+3", "+4"]
HORIZON_DATES = ["2026-08-23", "2026-08-30", "2026-09-06", "2026-09-13"]
DAYS_FROM_ANCHOR = [8, 15, 22, 29]

QS = [5, 25, 50, 75, 95]            # lo90, lo50, median, hi50, hi90

# ============================================================================
# 1. EVIDENCE -- reconstruct the DRC daily reported series
# ============================================================================


def load_drc_series():
    """Cumulative confirmed cases/deaths by INSP reporting day.

    Four documented repairs to data/processed/DRC_numerical_data_daily.csv, each
    verifiable inside the repository:

      (a) the row dated 2026-08-06 holds a PDF-grid mis-parse (5 / 53 / 3 / 4 / 2)
          -- impossible as a cumulative.  metadata insp_gap_fallbacks for 2026-08-06
          (sitrep n.084) confirms the fallback scrape.  DROPPED and replaced by the
          narrative value (4120 / 1887, sitrep n.084 for reporting day 6 Aug).

      (b) the rows dated 2026-08-12 / 13 / 14 have the confirmed-death and recovered
          columns TRANSPOSED by the fallback scraper.  metadata insp_gap_fallbacks
          records e.g. 2026-08-12 with cases 4665, "recovered" 2184 and "deaths" 634.
          The series proves the swap: deaths are 2128 on 11 Aug and 2325 on 15 Aug, so
          2184 / 2214 / 2272 is the death path, while 634 < 918 (the 11 Aug recovered
          value) breaks the non-regression rule for recoveries.  The three values
          filed as "recovered" are used as DEATHS; the third column is discarded.

      (c) the row dated 2026-08-08 (4209 / 1916) is INSP's cumulative at the close of
          reporting day 2026-08-07 (sitrep n.085, published 8 Aug).  Proof, all in-repo
          (data/spread-summaries/spread_summary.json, DRC country record): sitrep n.085
          FOR reporting day 7 Aug = 4209 cases / 1916 deaths; sitrep n.086 for 8 Aug =
          4294 / 1960.  RELABELLED to 2026-08-07.

      (d) reporting days 2026-08-05, 2026-08-06 and 2026-08-08 are then filled from the
          same in-repo narrative (sitreps n.083 / n.084 / n.086).

    Anchor check: the CSV tail row 2026-08-15 = 4945 / 2325 equals the metadata
    insp_fallback for sitrep n.093 (reporting day 15 Aug) and the spread summary's
    "4 945 cumulative confirmed cases and 2 325 confirmed deaths (case fatality 47.0%)".
    """
    path = os.path.join(DATA, "processed", "DRC_numerical_data_daily.csv")
    cum = {}
    with open(path) as fh:
        for row in csv.DictReader(fh):
            d = row["date"]
            if d == "2026-08-06":                    # (a) mis-parsed row
                continue
            c = row["national_cumulative_confirmed_cases"]
            k = row["national_cumulative_confirmed_deaths"]
            if d in ("2026-08-12", "2026-08-13", "2026-08-14"):   # (b) transposed columns
                k = row["national_cumulative_recovered_cases"]
            if c and k:
                cum[d] = (int(c), int(k))
    if "2026-08-08" in cum:                          # (c) relabel to its INSP reporting day
        cum["2026-08-07"] = cum.pop("2026-08-08")
    cum["2026-08-05"] = (4053, 1851)                 # (d) sitrep n.083, reporting day 5 Aug
    cum["2026-08-06"] = (4120, 1887)                 #     sitrep n.084, reporting day 6 Aug
    cum["2026-08-08"] = (4294, 1960)                 #     sitrep n.086, reporting day 8 Aug
    return dict(sorted(cum.items()))


CUM = load_drc_series()
ANCHOR_CASES, ANCHOR_DEATHS = CUM[ANCHOR_DATE]        # 4945 / 2325

# Documented retrospective / harmonisation components removed to obtain "organic"
# notifications (each traced in data/context-summaries/context_summary.json or
# data/spread-summaries/spread_summary.json).
RETRO = {                      # date -> (cases removed, deaths removed)
    "2026-07-22": (272, 174),  # WHO SitRep 11: 272 cases / 174 deaths from retrospective reconciliation
    "2026-07-27": (0, 11),     # North Kivu death harmonisation by health zone (+11)
    "2026-07-30": (0, 7),      # seven Haut-Uele deaths under harmonisation integrated
    "2026-08-02": (5, 13),     # NK Katwa +6/-1 cases and +9 retrospective deaths; Haut-Uele 30 -> 34
    "2026-08-04": (0, -2),     # INSP: 52 confirmed deaths reported, cumulative advanced by 50
    "2026-08-15": (1, 0),      # Makiso (Tshopo) case of 14 Aug omitted from SitRep 092, added on 15 Aug
}


def daily_series():
    dates = sorted(CUM)
    rep = {}
    for i in range(1, len(dates)):
        d0, d1 = dates[i - 1], dates[i]
        n = (dt.date.fromisoformat(d1) - dt.date.fromisoformat(d0)).days
        dc = CUM[d1][0] - CUM[d0][0]
        dk = CUM[d1][1] - CUM[d0][1]
        for j in range(1, n + 1):
            day = (dt.date.fromisoformat(d0) + dt.timedelta(days=j)).isoformat()
            rep[day] = [dc / n, dk / n]
    org = {}
    for day, (c, k) in rep.items():
        rc, rk = RETRO.get(day, (0, 0))
        org[day] = [max(c - rc, 0.0), max(k - rk, 0.0)]
    return rep, org


NEW_REP, NEW_ORG = daily_series()


def week_end(dstr):
    d = dt.date.fromisoformat(dstr)
    return (d + dt.timedelta(days=(6 - d.weekday()) % 7)).isoformat()


def weekly(series):
    out = {}
    for day, v in series.items():
        a = out.setdefault(week_end(day), [0.0, 0.0, 0])
        a[0] += v[0]; a[1] += v[1]; a[2] += 1
    return dict(sorted(out.items()))


WK_REP, WK_ORG = weekly(NEW_REP), weekly(NEW_ORG)

# ============================================================================
# 2. GROWTH DIAGNOSTICS -- log-linear fit + Wallinga-Lipsitch r -> Rt
# ============================================================================
GI_MEAN, GI_SD = 15.3, 9.3                 # WHO Ebola Response Team, NEJM 2014;371:1481
GI_SHAPE = (GI_MEAN / GI_SD) ** 2          # a = (T/SD)^2 = 2.707


def r_to_R(r):
    """R = 1/M(-r) (Wallinga & Lipsitch 2007); gamma GI -> R = (1 + rT/a)^a."""
    return np.power(np.maximum(1.0 + np.asarray(r) * GI_MEAN / GI_SHAPE, 1e-9), GI_SHAPE)


def loglin(days_back, key=0):
    days = [d for d in sorted(NEW_ORG) if d <= ANCHOR_DATE][-days_back:]
    t = np.array([(dt.date.fromisoformat(d) - dt.date.fromisoformat(ANCHOR_DATE)).days
                  for d in days], float)
    y = np.log(np.maximum([NEW_ORG[d][key] for d in days], 0.5))
    A = np.vstack([t, np.ones_like(t)]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ beta
    se = np.sqrt((resid @ resid / max(len(t) - 2, 1)) * np.linalg.inv(A.T @ A)[0, 0])
    return float(beta[0]), float(se), float(np.exp(beta[1]))


FITS = {n: loglin(n) for n in (10, 14, 17, 21, 28, 35, 42)}
FITS_D = {n: loglin(n, key=1) for n in (10, 14, 21, 28, 42)}

# ============================================================================
# 3. SHARED LATENT MODEL (drives BOTH numbers and turning points)
# ============================================================================
# Anchor-week level, split Ituri / extension provinces.  The six reported days of the
# current week (10-15 Aug) carry 564 confirmed cases -> 94.0/day.  INSP's daily
# provincial breakdowns for those days (spread_summary.json, DRC country record) give
# Ituri 53+98+67+41+85+89 = 433 (72.2/d) and the extension provinces
# North Kivu 101 + Haut-Uele 27 + Tshopo 3 + Bas-Uele 1 = 132 (22.0/d).
LAM_I0, LAM_R0 = 72.5, 22.0
LAM0 = LAM_I0 + LAM_R0

# Ituri: 3-week trend +0.0041/d, last-week trend +0.0199/d.  Shrunk toward the 3-week
# trend for statistical reasons only -- a 10-day estimate of r is +0.0297 +/- 0.0240, and
# the two prior runs of this series over-extrapolated a 1-2 week move.  The rise itself is
# genuine: Ituri's throughput went 202 samples (6 Aug) -> 249/284/336/288 (12-15 Aug) while
# its new-case positivity ROSE, 42/202 = 20.8 % -> 282/1157 = 24.4 %.  Extension: +0.0203/d over
# the last week and +0.0197/d over the last three weeks (a consistent signal), tempered
# for the damping toward r_inf and for Haut-Uele's harmonisation catch-up.
# Blended anchor growth (72.5*0.008 + 22.0*0.016)/94.5 = +0.0099/d = x1.071/week, Rt 1.16 --
# essentially the geometric midpoint of the 21-day (x1.095) and 28-day (x1.054) organic fits.
MU_rI, SD_rI = +0.008, 0.018
MU_rR, SD_rR = +0.016, 0.020
CAP_MED, CAP_LSD = 235.0, 0.34      # soft reporting/laboratory ceiling, confirmations/day

P_CP = 0.62                         # probability of a within-window regime change
CP_MIX = np.array([0.24, 0.27, 0.11]) / P_CP   # consolidation / escalation / epicentre turn


def truncnorm(mu, sd, lo, hi, n):
    return np.clip(RNG.normal(mu, sd, n), lo, hi)


def simulate(n=NDRAW):
    rI = truncnorm(MU_rI, SD_rI, -0.045, 0.055, n)
    rR = truncnorm(MU_rR, SD_rR, -0.030, 0.070, n)
    rR_inf = truncnorm(0.006, 0.012, -0.030, 0.045, n)
    tau_R = RNG.uniform(14, 40, n)

    has_cp = RNG.random(n) < P_CP
    which = RNG.choice(3, size=n, p=CP_MIX)
    t_cp = np.where(has_cp, RNG.uniform(0.5, 25.0, n), 1e9)
    dI = np.zeros(n); dR = np.zeros(n)
    m = has_cp & (which == 0)                    # control consolidation (both fall)
    dI[m] = RNG.normal(-0.030, 0.012, int(m.sum())); dR[m] = RNG.normal(-0.030, 0.014, int(m.sum()))
    m = has_cp & (which == 1)                    # escalation: extension front + Ituri rebound
    dI[m] = RNG.normal(+0.022, 0.010, int(m.sum())); dR[m] = RNG.normal(+0.040, 0.018, int(m.sum()))
    m = has_cp & (which == 2)                    # the epicentre finally turns
    dI[m] = RNG.normal(-0.028, 0.012, int(m.sum())); dR[m] = RNG.normal(-0.004, 0.010, int(m.sum()))

    cap = np.exp(np.log(CAP_MED) + RNG.normal(0, CAP_LSD, n))

    ts = np.arange(-14, 30, dtype=float)         # t = 0 is the anchor; t = 29 is +4
    lam = np.zeros((n, ts.size)); lamI = np.zeros_like(lam)
    for j, t in enumerate(ts):
        eI = np.where(t <= t_cp, rI * t, rI * t_cp + (rI + dI) * (t - t_cp))
        base = np.where(t <= 0, rR * t,
                        rR_inf * t + (rR - rR_inf) * tau_R * (1 - np.exp(-t / tau_R)))
        eR = np.where(t <= t_cp, base, base + dR * np.maximum(t - t_cp, 0.0))
        li = LAM_I0 * np.exp(eI)
        lr = LAM_R0 * np.exp(eR)
        raw = li + lr
        sm = raw / np.power(1.0 + (raw / cap) ** 3, 1.0 / 3.0)
        lam[:, j] = sm
        lamI[:, j] = li * (sm / np.maximum(raw, 1e-9))
    return dict(lam=lam, lamI=lamI, ts=ts, rI=rI, rR=rR, dI=dI, dR=dR, t_cp=t_cp)


SIM = simulate()
LAM, TS = SIM["lam"], SIM["ts"]
WIN = [(0, 8), (8, 15), (15, 22), (22, 29)]


def wsum(mat, a, b):
    idx = [i for i, t in enumerate(TS) if a < t <= b]
    return mat[:, idx].sum(axis=1)


CASE_WIN = np.column_stack([wsum(LAM, a, b) for a, b in WIN])
# lagged death flow: 47-66 % of confirmed deaths in the anchor week were post-mortem
# community confirmations (52.8 % on 12 Aug, 46.7 % on 13, 65.5 % on 14, 62.3 % on 15),
# so the majority of deaths are confirmed with the case; a minority lag by ~one week.
LAG_SAME, LAG_WEEK = 0.60, 0.40
MU_FLOW = (LAG_SAME * LAM
           + LAG_WEEK * np.concatenate([LAM[:, :1].repeat(7, axis=1), LAM[:, :-7]], axis=1))
DEATH_WIN = np.column_stack([wsum(MU_FLOW, a, b) for a, b in WIN])

# ============================================================================
# 4. OBSERVATION LAYER -> reported weekly-new and cumulative
# ============================================================================
K_CASE, K_DEATH = 30.0, 22.0
LUMP_P_CASE, LUMP_P_DEATH = 0.20, 0.24
IMMATURITY = [0.00, 0.025, 0.055, 0.100]   # extra log-sd at longer horizons
RETRO_MULT_CASE, RETRO_MULT_DEATH = 1.015, 1.030
CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.542, 0.055, 0.360, 0.680
CFR_DRIFT = 0.002


def nbinom(mean, k):
    mean = np.maximum(mean, 1e-6)
    return RNG.negative_binomial(k, k / (k + mean))


cfr_draw = truncnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI, NDRAW)
case_new = np.zeros((NDRAW, 4), np.int64)
death_new = np.zeros((NDRAW, 4), np.int64)
run_c = np.full(NDRAW, float(ANCHOR_CASES))
run_d = np.full(NDRAW, float(ANCHOR_DEATHS))
for k in range(4):
    infl = np.exp(RNG.normal(0, IMMATURITY[k], NDRAW)) if IMMATURITY[k] > 0 else 1.0
    c = nbinom(CASE_WIN[:, k] * RETRO_MULT_CASE * infl, K_CASE).astype(float)
    c += (RNG.random(NDRAW) < LUMP_P_CASE) * RNG.uniform(0.015, 0.085, NDRAW) * run_c
    cf = np.clip(cfr_draw + CFR_DRIFT * k, 0.30, 0.72)
    d = nbinom(DEATH_WIN[:, k] * cf * RETRO_MULT_DEATH * infl, K_DEATH).astype(float)
    d += (RNG.random(NDRAW) < LUMP_P_DEATH) * RNG.uniform(0.015, 0.085, NDRAW) * run_d
    case_new[:, k] = np.rint(c); death_new[:, k] = np.rint(d)
    run_c += case_new[:, k]; run_d += death_new[:, k]

case_cum = ANCHOR_CASES + np.cumsum(case_new, axis=1)
death_cum = ANCHOR_DEATHS + np.cumsum(death_new, axis=1)


def qrow(x, force_median=None, floor=None):
    q = np.percentile(x, QS)
    med, lo50, hi50, lo90, hi90 = q[2], q[1], q[3], q[0], q[4]
    if force_median is not None:
        med = float(force_median)
        lo50 = min(lo50, med); hi50 = max(hi50, med)
        lo90 = min(lo90, lo50); hi90 = max(hi90, hi50)
    out = [med, lo50, hi50, lo90, hi90]
    if floor is not None:
        out = [max(v, floor) for v in out]
    return [int(round(v)) for v in out]


# ============================================================================
# 5. UGANDA -- post-declaration re-introduction hazard (one number, used 3x)
# ============================================================================
UG_CASES, UG_DEATHS = 20, 2
# Laplace on the silent period: 0 events in 8.3 weeks (last case 2026-06-21) ->
# 0.5 / 9.3 = 0.054/week, lifted for the ~15 % higher and accelerating DRC daily incidence
# and for Aru (last confirmed case 2026-08-09) and Tchomia (2026-08-13) being active.
UG_WEEKLY_HAZ = 0.068
UG_P_IMPORT = [1 - (1 - UG_WEEKLY_HAZ) ** (d / 7.0) for d in DAYS_FROM_ANCHOR]
UG_SIZES, UG_PROBS = [1, 2, 3, 5, 9], [0.55, 0.22, 0.12, 0.08, 0.03]
UG_CFR = 0.30

_step = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[k] - DAYS_FROM_ANCHOR[k - 1] for k in range(1, 4)]
UG_STEP_HAZ = [1 - (1 - UG_WEEKLY_HAZ) ** (s / 7.0) for s in _step]

ug_new_c = np.zeros((NDRAW, 4), int)
ug_new_d = np.zeros((NDRAW, 4), int)
for k in range(4):
    ev = RNG.random(NDRAW) < UG_STEP_HAZ[k]
    sz = RNG.choice(UG_SIZES, size=NDRAW, p=UG_PROBS) * ev
    ug_new_c[:, k] = sz
    ug_new_d[:, k] = RNG.binomial(sz, UG_CFR)
ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=1)
ug_cum_d = UG_DEATHS + np.cumsum(ug_new_d, axis=1)

# ============================================================================
# 6. DELIVERABLE 1 -- numbers
# ============================================================================
NUM_HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
              "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
NUM_ROWS = []


def add_num(country, metric, typ, k, vals):
    NUM_ROWS.append([FORECAST_DATE, ANCHOR_DATE, DAYS_FROM_ANCHOR[k], country, metric, typ,
                     HORIZONS[k], HORIZON_DATES[k]] + [int(v) for v in vals])


med_new_c = [int(round(np.percentile(case_new[:, k], 50))) for k in range(4)]
med_new_d = [int(round(np.percentile(death_new[:, k], 50))) for k in range(4)]
cum_med_c = ANCHOR_CASES + np.cumsum(med_new_c)
cum_med_d = ANCHOR_DEATHS + np.cumsum(med_new_d)

for k in range(4):
    add_num("DRC", "cases", "new", k, qrow(case_new[:, k], med_new_c[k], floor=0))
    add_num("DRC", "deaths", "new", k, qrow(death_new[:, k], med_new_d[k], floor=0))
    add_num("DRC", "cases", "cumulative", k, qrow(case_cum[:, k], cum_med_c[k], floor=ANCHOR_CASES))
    add_num("DRC", "deaths", "cumulative", k, qrow(death_cum[:, k], cum_med_d[k], floor=ANCHOR_DEATHS))

# Uganda: medians are 0 new / 20 cases / 2 deaths; upper bounds are NOT collapsed to zero.
ug_med_new_c = [int(round(np.percentile(ug_new_c[:, k], 50))) for k in range(4)]
ug_med_new_d = [int(round(np.percentile(ug_new_d[:, k], 50))) for k in range(4)]
ug_cum_med_c = UG_CASES + np.cumsum(ug_med_new_c)
ug_cum_med_d = UG_DEATHS + np.cumsum(ug_med_new_d)
for k in range(4):
    r = qrow(ug_new_c[:, k], ug_med_new_c[k], floor=0); r[4] = max(r[4], 1)
    add_num("Uganda", "cases", "new", k, r)
    r = qrow(ug_new_d[:, k], ug_med_new_d[k], floor=0); r[4] = max(r[4], 1)   # documented floor
    add_num("Uganda", "deaths", "new", k, r)
    r = qrow(ug_cum_c[:, k], ug_cum_med_c[k], floor=UG_CASES); r[4] = max(r[4], UG_CASES + 1)
    add_num("Uganda", "cases", "cumulative", k, r)
    r = qrow(ug_cum_d[:, k], ug_cum_med_d[k], floor=UG_DEATHS); r[4] = max(r[4], UG_DEATHS + 1)
    add_num("Uganda", "deaths", "cumulative", k, r)

# ============================================================================
# 7. DELIVERABLE 2 -- turning points (classified on the SAME latent draws)
# ============================================================================
BAND = np.log(1.07)      # "substantial" = >= 7 % shift in weekly growth
UP, DOWN = 1.03, 0.97


def instantaneous_pre_change_weekly_growth():
    """Weekly growth implied by the currently observable (pre-change-point) regime."""
    w = (LAM_I0 * SIM["rI"] + LAM_R0 * SIM["rR"]) / LAM0
    return np.exp(7.0 * w)


G_NOW = instantaneous_pre_change_weekly_growth()


def classify(flow):
    """Return (continued, reaccel, plateau, peak_decline) probabilities per horizon."""
    res = []
    base = flow[:, [i for i, t in enumerate(TS) if t == 0][0]]
    for k, d in enumerate(DAYS_FROM_ANCHOR):
        end = flow[:, [i for i, t in enumerate(TS) if t == d][0]]
        gbar = np.power(np.maximum(end / np.maximum(base, 1e-9), 1e-9), 7.0 / d)
        ratio = np.log(np.maximum(gbar / np.maximum(G_NOW, 1e-9), 1e-9))
        cont = np.abs(ratio) <= BAND
        up = (~cont) & (ratio > 0)
        dn = (~cont) & (ratio < 0)
        reac = up & (gbar >= UP)
        plat = (up & (gbar < UP)) | (dn & (gbar > DOWN))
        peak = dn & (gbar <= DOWN)
        res.append([cont.mean(), reac.mean(), plat.mean(), peak.mean()])
    return np.array(res)


TP_CASES = classify(LAM)
TP_DEATH_RAW = classify(MU_FLOW)
# lag attenuation: the death series still tracks the pre-anchor case regime with prob 1-s
S_LAG = np.array([0.62, 0.78, 0.88, 0.94])
TP_DEATHS = np.zeros_like(TP_DEATH_RAW)
for k in range(4):
    a_c = TP_CASES[k, 1:].sum()
    a_d_raw = TP_DEATH_RAW[k, 1:].sum()
    s = S_LAG[k]
    if a_d_raw > 0:
        s = min(s, 0.95 * a_c / a_d_raw)
    TP_DEATHS[k, 1:] = TP_DEATH_RAW[k, 1:] * s
    TP_DEATHS[k, 0] = 1.0 - TP_DEATHS[k, 1:].sum()


def round_regimes(p, floor=0.01, cap=0.96):
    """Round to 2 dp keeping interior values and a sum of exactly 1.00."""
    p = np.clip(np.asarray(p, float), floor, cap)
    p = p / p.sum()
    q = np.floor(p * 100).astype(int)
    rem = 100 - q.sum()
    order = np.argsort(-(p * 100 - q))
    for i in range(rem):
        q[order[i % len(q)]] += 1
    q = np.maximum(q, int(floor * 100))
    while q.sum() != 100:
        if q.sum() > 100:
            q[int(np.argmax(q))] -= 1
        else:
            q[int(np.argmax(q))] += 1
    return q / 100.0


# Uganda: zero baseline, outbreak declared over 2026-07-28.
# reacceleration = confirmed incidence in the ENDPOINT week; plateau = an importation
# already closed out by the endpoint week; peak_decline is not constructible from zero.
UG_TP = []
for k in range(4):
    p_any = UG_P_IMPORT[k]
    week_haz = UG_WEEKLY_HAZ
    carry = 0.35 * week_haz                       # a chain started the previous week still visible
    reac = min(week_haz + carry, p_any)
    plat = max(p_any - reac, 0.0)
    peak = 0.01
    cont = max(1.0 - reac - plat - peak, 0.01)
    UG_TP.append([cont, reac, plat, peak])
UG_TP = np.array(UG_TP)
UG_TP_D = np.zeros_like(UG_TP)
for k in range(4):
    s = min(0.45 + 0.03 * k, 0.95)
    UG_TP_D[k, 1:] = UG_TP[k, 1:] * s
    UG_TP_D[k, 0] = 1.0 - UG_TP_D[k, 1:].sum()

TP_HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
             "event", "horizon", "horizon_date", "probability"]
TP_ROWS = []


def emit_tp(country, metric, table):
    for k in range(4):
        q = round_regimes(table[k])
        cont, reac, plat, peak = q
        any_ch = round(reac + plat + peak, 2)
        cont = round(1.0 - any_ch, 2)
        for ev, p in (("continued_trend", cont), ("any_substantial_change", any_ch),
                      ("plateau", plat), ("peak_decline", peak), ("reacceleration", reac)):
            TP_ROWS.append([FORECAST_DATE, ANCHOR_DATE, DAYS_FROM_ANCHOR[k], country, metric,
                            ev, HORIZONS[k], HORIZON_DATES[k], f"{p:.2f}"])


emit_tp("DRC", "cases", TP_CASES)
emit_tp("DRC", "deaths", TP_DEATHS)
emit_tp("Uganda", "cases", UG_TP)
emit_tp("Uganda", "deaths", UG_TP_D)


def _tp_any(country, metric, k):
    for r in TP_ROWS:
        if r[3] == country and r[4] == metric and r[5] == "any_substantial_change" and r[6] == HORIZONS[k]:
            return float(r[8])
    raise KeyError


# repair loop after 2-dp rounding: death regime change must be <= case regime change
for country in ("DRC", "Uganda"):
    for k in range(4):
        while _tp_any(country, "deaths", k) > _tp_any(country, "cases", k):
            for r in TP_ROWS:
                if r[3] == country and r[4] == "deaths" and r[6] == HORIZONS[k]:
                    if r[5] == "plateau" and float(r[8]) > 0.01:
                        r[8] = f"{float(r[8]) - 0.01:.2f}"
                        break
                    if r[5] == "reacceleration" and float(r[8]) > 0.01:
                        r[8] = f"{float(r[8]) - 0.01:.2f}"
                        break
            for r in TP_ROWS:
                if r[3] == country and r[4] == "deaths" and r[6] == HORIZONS[k]:
                    if r[5] == "any_substantial_change":
                        vals = {x[5]: float(x[8]) for x in TP_ROWS
                                if x[3] == country and x[4] == "deaths" and x[6] == HORIZONS[k]}
                        a = round(vals["plateau"] + vals["peak_decline"] + vals["reacceleration"], 2)
                        r[8] = f"{a:.2f}"
            for r in TP_ROWS:
                if (r[3] == country and r[4] == "deaths" and r[6] == HORIZONS[k]
                        and r[5] == "continued_trend"):
                    r[8] = f"{1.0 - _tp_any(country, 'deaths', k):.2f}"

# ============================================================================
# 8. DELIVERABLE 3 -- spillover
# ============================================================================
NEIGHBOURS = {
    # name: (p_imported at +4, onward-transmission conditional c_i, detection profile)
    "Uganda":                   (0.253, 0.30, "fast"),
    "South Sudan":              (0.185, 0.38, "slow"),
    "Rwanda":                   (0.098, 0.20, "fast"),
    "Central African Republic": (0.068, 0.36, "slow"),
    "Republic of the Congo":    (0.046, 0.28, "slow"),
    "Burundi":                  (0.040, 0.26, "fast"),
    "Kenya":                    (0.034, 0.16, "fast"),
    "Tanzania":                 (0.024, 0.20, "fast"),
    "Zambia":                   (0.011, 0.22, "fast"),
    "Angola":                   (0.009, 0.24, "fast"),
}
# Cumulative-hazard fractions.  Window lengths are 8/7/7/7 days (29 in total) and the
# median incidence path now RISES at about +1 %/day, so the hazard is back-loaded:
# int_0^t e^{0.01 s} ds / int_0^29 e^{0.01 s} ds = 0.248 / 0.481 / 0.732 / 1.000.
F_FAST = [0.26, 0.50, 0.74, 1.00]
F_SLOW = [0.21, 0.44, 0.71, 1.00]
TAU = [0.22, 0.43, 0.61, 0.74]      # time for an import to yield a DETECTED onward generation
SOURCE = "DRC"

SPREAD_HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                 "neighbour_country", "event", "horizon", "horizon_date", "probability"]
SPREAD_ROWS = []
p_imp = {}
p_loc = {}
for name, (p4, c_i, prof) in NEIGHBOURS.items():
    F = F_FAST if prof == "fast" else F_SLOW
    imp = [max(1 - (1 - p4) ** f, 0.001) for f in F]
    loc = [max(imp[k] * c_i * TAU[k], 0.001) for k in range(4)]
    loc = [min(loc[k], imp[k]) for k in range(4)]
    imp = list(np.maximum.accumulate(imp))
    loc = list(np.maximum.accumulate(loc))
    # publish at 3 dp and build the aggregate from the SAME rounded values, so that
    # ANY_NEIGHBOUR is exactly reproducible from the per-neighbour rows of the CSV
    p_imp[name] = [round(float(v), 3) for v in imp]
    p_loc[name] = [round(float(v), 3) for v in loc]

any_imp = [round(1 - float(np.prod([1 - p_imp[n][k] for n in NEIGHBOURS])), 3) for k in range(4)]
any_loc = [round(1 - float(np.prod([1 - p_loc[n][k] for n in NEIGHBOURS])), 3) for k in range(4)]

for name in NEIGHBOURS:
    for ev, arr in (("imported_case", p_imp[name]), ("local_transmission", p_loc[name])):
        for k in range(4):
            SPREAD_ROWS.append([FORECAST_DATE, ANCHOR_DATE, DAYS_FROM_ANCHOR[k], SOURCE, name,
                                ev, HORIZONS[k], HORIZON_DATES[k], f"{arr[k]:.3f}"])
for ev, arr in (("imported_case", any_imp), ("local_transmission", any_loc)):
    for k in range(4):
        SPREAD_ROWS.append([FORECAST_DATE, ANCHOR_DATE, DAYS_FROM_ANCHOR[k], SOURCE,
                            "ANY_NEIGHBOUR", ev, HORIZONS[k], HORIZON_DATES[k], f"{arr[k]:.3f}"])

# ============================================================================
# 9. DELIVERABLE 4 -- underreporting nowcast (present state, no horizons)
# ============================================================================
# reporting_rate quantiles, ascending [lo90, lo50, median, hi50, hi90]
RHO = {
    ("DRC", "cases"):     [0.402, 0.503, 0.575, 0.647, 0.738],
    ("DRC", "deaths"):    [0.472, 0.574, 0.645, 0.716, 0.807],
    ("Uganda", "cases"):  [0.315, 0.445, 0.545, 0.630, 0.730],
    ("Uganda", "deaths"): [0.355, 0.505, 0.605, 0.695, 0.790],
}
UR_HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity",
             "median", "lo50", "hi50", "lo90", "hi90"]
UR_ROWS = []
for (country, metric), q in RHO.items():
    lo90, lo50, med, hi50, hi90 = q
    UR_ROWS.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "reporting_rate",
                    f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}", f"{lo90:.3f}", f"{hi90:.3f}"])
    UR_ROWS.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_rate",
                    f"{1-med:.3f}", f"{1-hi50:.3f}", f"{1-lo50:.3f}", f"{1-hi90:.3f}", f"{1-lo90:.3f}"])
    UR_ROWS.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_factor",
                    f"{1/med:.2f}", f"{1/hi50:.2f}", f"{1/lo50:.2f}", f"{1/hi90:.2f}", f"{1/lo90:.2f}"])

# ============================================================================
# 10. DELIVERABLE 5 -- late reporting (week ending 2026-08-16 cohort)
# ============================================================================
# The cohort week 10-16 Aug has 6 of its 7 days in hand (10-15 Aug), so
#   phi = (day-count completeness) x (occurred-but-not-yet-reported completeness).
DAY_COMPLETE = 6.0 / 7.0
PHI_ONYR = {("DRC", "cases"): 0.895, ("DRC", "deaths"): 0.855,
            ("Uganda", "cases"): 0.775, ("Uganda", "deaths"): 0.795}
# Incremental backfill fractions of the week's TRUE cases.  Each set sums to the
# recoverable share (1-phi)*rho, so residual_+4 lands exactly on the permanent
# undercount 1-rho.  DRC is front-loaded (the single missing calendar day 16 Aug is
# certain to appear inside the +1 window); Uganda is slower and flatter (no active
# case-finding, detection would come from a severe case or a non-trauma-death alert).
BACKFILL_SHAPE = {
    ("DRC", "cases"):     [0.093, 0.024, 0.011, 0.006],
    ("DRC", "deaths"):    [0.117, 0.032, 0.015, 0.008],
    ("Uganda", "cases"):  [0.075, 0.052, 0.033, 0.023],
    ("Uganda", "deaths"): [0.079, 0.055, 0.035, 0.024],
}
U_SPREAD = {("DRC", "cases"): (0.072, 0.165), ("DRC", "deaths"): (0.075, 0.172),
            ("Uganda", "cases"): (0.090, 0.200), ("Uganda", "deaths"): (0.090, 0.200)}
DELAY_F50, DELAY_F90 = (0.62, 1.45), (0.32, 2.30)

FU_HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
             "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"]
FU_ROWS = []
LATE_SUMMARY = {}
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rho_q = RHO[(country, metric)]
        rho = rho_q[2]
        phi = DAY_COMPLETE * PHI_ONYR[(country, metric)]
        U = 1.0 - phi * rho
        s50, s90 = U_SPREAD[(country, metric)]
        Uq = [max(U - s90, 0.0), max(U - s50, 0.0), U, min(U + s50, 1.0), min(U + s90, 1.0)]
        late = BACKFILL_SHAPE[(country, metric)]
        perm_q = [1 - v for v in rho_q][::-1]   # underreporting_rate [lo90,lo50,med,hi50,hi90]
        FU_ROWS.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                        "unreported_this_week", "0", CURRENT_WEEK_ENDING,
                        f"{Uq[2]:.3f}", f"{Uq[1]:.3f}", f"{Uq[3]:.3f}", f"{Uq[0]:.3f}", f"{Uq[4]:.3f}"])
        cum_lo = cum_med = cum_hi = 0.0
        cum_lo90 = cum_hi90 = 0.0
        res_rows = []
        for k in range(4):
            m = late[k]
            l50, h50 = m * DELAY_F50[0], m * DELAY_F50[1]
            l90, h90 = m * DELAY_F90[0], m * DELAY_F90[1]
            FU_ROWS.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                            "late_report_fraction", HORIZONS[k], HORIZON_DATES[k],
                            f"{m:.3f}", f"{l50:.3f}", f"{h50:.3f}", f"{l90:.3f}", f"{h90:.3f}"])
            cum_med += m; cum_lo += l50; cum_hi += h50
            cum_lo90 += l90; cum_hi90 += h90
            # residual: pair a high initial undercount with slow backfill, floored at the
            # permanent shortfall (the residual can never fall below it)
            r_med = max(Uq[2] - cum_med, perm_q[2])
            r_lo50 = max(Uq[1] - cum_hi, perm_q[1])
            r_hi50 = max(Uq[3] - cum_lo, perm_q[3])
            r_lo90 = max(Uq[0] - cum_hi90, perm_q[0])
            r_hi90 = max(Uq[4] - cum_lo90, perm_q[4])
            r_lo50 = min(r_lo50, r_med); r_hi50 = max(r_hi50, r_med)
            r_lo90 = min(r_lo90, r_lo50); r_hi90 = max(r_hi90, r_hi50)
            res_rows.append([r_med, r_lo50, r_hi50, r_lo90, r_hi90])
        for k in range(1, 4):                    # enforce non-increasing at every quantile
            for j in range(5):
                res_rows[k][j] = min(res_rows[k][j], res_rows[k - 1][j])
        for k in range(4):
            r = res_rows[k]
            FU_ROWS.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                            "still_unreported_fraction", HORIZONS[k], HORIZON_DATES[k],
                            f"{r[0]:.3f}", f"{r[1]:.3f}", f"{r[2]:.3f}", f"{r[3]:.3f}", f"{r[4]:.3f}"])
        LATE_SUMMARY[(country, metric)] = dict(phi=phi, U=U, late=late,
                                               residual=[r[0] for r in res_rows])

# ============================================================================
# 11. WRITE
# ============================================================================
FILES = [("numbers", NUM_HEADER, NUM_ROWS),
         ("turning_points", TP_HEADER, TP_ROWS),
         ("spread", SPREAD_HEADER, SPREAD_ROWS),
         ("underreporting", UR_HEADER, UR_ROWS),
         ("future_underreporting", FU_HEADER, FU_ROWS)]
for sub, header, rows in FILES:
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{FORECAST_DATE}_full.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)

# ============================================================================
# 12. VALIDATION
# ============================================================================


def validate():
    # -- numbers -------------------------------------------------------------
    assert len(NUM_ROWS) == 32
    for c in ("DRC", "Uganda"):
        assert sum(1 for r in NUM_ROWS if r[3] == c) == 16, c
    for r in NUM_ROWS:
        med, lo50, hi50, lo90, hi90 = r[8:13]
        assert lo90 <= lo50 <= med <= hi50 <= hi90, r
        assert all(v >= 0 for v in r[8:13]), r
        assert hi90 > 0, r

    def get(c, m, t, k):
        for r in NUM_ROWS:
            if r[3] == c and r[4] == m and r[5] == t and r[6] == HORIZONS[k]:
                return r
        raise KeyError((c, m, t, k))
    for c, anc in (("DRC", (ANCHOR_CASES, ANCHOR_DEATHS)), ("Uganda", (UG_CASES, UG_DEATHS))):
        for mi, m in enumerate(("cases", "deaths")):
            run = anc[mi]
            for k in range(4):
                run += get(c, m, "new", k)[8]
                assert get(c, m, "cumulative", k)[8] == run, (c, m, k)
                assert get(c, m, "cumulative", k)[11] >= anc[mi], (c, m, k)
    for k in range(4):
        cfr_k = get("DRC", "deaths", "cumulative", k)[8] / get("DRC", "cases", "cumulative", k)[8]
        assert 0.40 <= cfr_k <= 0.56, (k, cfr_k)
        marg = get("DRC", "deaths", "new", k)[8] / max(get("DRC", "cases", "new", k)[8], 1)
        assert CFR_LO <= marg <= CFR_HI, (k, marg)

    # -- turning points ------------------------------------------------------
    assert len(TP_ROWS) == 80
    for c in ("DRC", "Uganda"):
        assert sum(1 for r in TP_ROWS if r[3] == c) == 40, c
    for c in ("DRC", "Uganda"):
        for m in ("cases", "deaths"):
            for k in range(4):
                v = {r[5]: float(r[8]) for r in TP_ROWS
                     if r[3] == c and r[4] == m and r[6] == HORIZONS[k]}
                s = v["continued_trend"] + v["plateau"] + v["peak_decline"] + v["reacceleration"]
                assert abs(s - 1.0) < 1e-9, (c, m, k, s)
                assert abs(v["any_substantial_change"]
                           - (v["plateau"] + v["peak_decline"] + v["reacceleration"])) < 1e-9
                assert abs(v["continued_trend"] + v["any_substantial_change"] - 1.0) < 1e-9
                for e, p in v.items():
                    assert 0.0 < p < 1.0, (c, m, k, e, p)
            for k in range(4):
                ac = _tp_any(c, "cases", k); ad = _tp_any(c, "deaths", k)
                assert ad <= ac + 1e-9, (c, k, ad, ac)

    # -- spillover -----------------------------------------------------------
    assert len(SPREAD_ROWS) == 8 * (len(NEIGHBOURS) + 1)
    for name in list(NEIGHBOURS) + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            vals = [float(r[8]) for r in SPREAD_ROWS if r[4] == name and r[5] == ev]
            assert len(vals) == 4
            assert all(vals[i] <= vals[i + 1] + 1e-12 for i in range(3)), (name, ev, vals)
            assert all(0.0 < v < 1.0 for v in vals), (name, ev, vals)
    for k in range(4):
        for ev in ("imported_case", "local_transmission"):
            per = [float(r[8]) for r in SPREAD_ROWS
                   if r[4] in NEIGHBOURS and r[5] == ev and r[6] == HORIZONS[k]]
            agg = [float(r[8]) for r in SPREAD_ROWS
                   if r[4] == "ANY_NEIGHBOUR" and r[5] == ev and r[6] == HORIZONS[k]][0]
            assert max(per) <= agg + 1e-9 <= sum(per) + 1e-9, (k, ev, max(per), agg, sum(per))
    for name in NEIGHBOURS:
        for k in range(4):
            assert p_loc[name][k] <= p_imp[name][k] + 1e-12

    # -- underreporting ------------------------------------------------------
    assert len(UR_ROWS) == 12
    for c in ("DRC", "Uganda"):
        assert sum(1 for r in UR_ROWS if r[2] == c) == 6, c
    for r in UR_ROWS:
        med, lo50, hi50, lo90, hi90 = [float(x) for x in r[5:10]]
        assert lo90 <= lo50 <= med <= hi50 <= hi90, r
    for (c, m), q in RHO.items():
        rr = [r for r in UR_ROWS if r[2] == c and r[3] == m]
        rate = {r[4]: [float(x) for x in r[5:10]] for r in rr}
        # columns are [median, lo50, hi50, lo90, hi90]; the transforms invert lo<->hi
        pair = [(0, 0), (1, 2), (2, 1), (3, 4), (4, 3)]
        for a, b in pair:
            assert abs(rate["reporting_rate"][a] + rate["underreporting_rate"][b] - 1) < 5e-4
            assert abs(rate["underreporting_factor"][b] - 1 / rate["reporting_rate"][a]) < 5e-3
        assert max(q) < 1.0
    for m in ("cases", "deaths"):
        for i in range(5):
            assert RHO[("Uganda", m)][i] <= RHO[("DRC", m)][i] + 1e-12, m

    # -- late reporting ------------------------------------------------------
    assert len(FU_ROWS) == 36
    for c in ("DRC", "Uganda"):
        assert sum(1 for r in FU_ROWS if r[3] == c) == 18, c
    for r in FU_ROWS:
        med, lo50, hi50, lo90, hi90 = [float(x) for x in r[8:13]]
        assert lo90 <= lo50 <= med <= hi50 <= hi90, r
        assert all(0.0 <= float(x) <= 1.0 for x in r[8:13]), r
    for c in ("DRC", "Uganda"):
        for m in ("cases", "deaths"):
            rows = [r for r in FU_ROWS if r[3] == c and r[4] == m]
            U = float([r for r in rows if r[5] == "unreported_this_week"][0][8])
            late = [float(r[8]) for r in rows if r[5] == "late_report_fraction"]
            res = [float(r[8]) for r in rows if r[5] == "still_unreported_fraction"]
            for k in range(4):
                assert abs(res[k] - (U - sum(late[:k + 1]))) < 1.5e-3, (c, m, k)
            assert abs(U - (sum(late) + res[3])) < 1.5e-3, (c, m)
            assert all(res[i] >= res[i + 1] - 1e-12 for i in range(3)), (c, m, res)
            perm = 1 - RHO[(c, m)][2]
            assert res[3] >= perm - 1e-9, (c, m, res[3], perm)

    # -- shared frame --------------------------------------------------------
    frames = set()
    for rows, idx in ((NUM_ROWS, (0, 1, 2, 6, 7)), (TP_ROWS, (0, 1, 2, 6, 7)),
                      (SPREAD_ROWS, (0, 1, 2, 6, 7))):
        frames.add(frozenset(tuple(str(r[i]) for i in idx) for r in rows))
    assert len(frames) == 1, "shared-frame columns differ across CSVs"
    for r in UR_ROWS:
        assert r[0] == FORECAST_DATE and r[1] == ANCHOR_DATE
    for r in FU_ROWS:
        assert r[0] == FORECAST_DATE and r[1] == ANCHOR_DATE and r[2] == CURRENT_WEEK_ENDING
    print("VALIDATION: all checks passed")


# ============================================================================
# 13. DIAGNOSTIC PRINT
# ============================================================================
if __name__ == "__main__":
    print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES} confirmed cases / {ANCHOR_DEATHS} confirmed deaths"
          f"  (crude CFR {ANCHOR_DEATHS/ANCHOR_CASES:.3f})")
    print("\nweekly reported / organic (week ending Sunday, n days observed):")
    for w in sorted(WK_REP):
        print(f"  {w}  rep {WK_REP[w][0]:7.1f} c / {WK_REP[w][1]:6.1f} d   "
              f"org {WK_ORG[w][0]:7.1f} c / {WK_ORG[w][1]:6.1f} d   ({WK_REP[w][2]} d)")
    print("\nlog-linear fits on organic daily CASES (window, r/day, se, weekly ratio, Rt, level):")
    for n, (r, se, lvl) in FITS.items():
        print(f"  {n:3d} d  r={r:+.4f}  se={se:.4f}  x{np.exp(7*r):.3f}/wk  Rt={float(r_to_R(r)):.2f}  lvl={lvl:.1f}/d")
    print("log-linear fits on organic daily DEATHS:")
    for n, (r, se, lvl) in FITS_D.items():
        print(f"  {n:3d} d  r={r:+.4f}  se={se:.4f}  x{np.exp(7*r):.3f}/wk  Rt={float(r_to_R(r)):.2f}  lvl={lvl:.1f}/d")
    print(f"\nlatent split: Ituri {LAM_I0}/d + extension {LAM_R0}/d = {LAM0}/d")
    _rb = (LAM_I0 * MU_rI + LAM_R0 * MU_rR) / LAM0
    print(f"blended anchor growth: r={_rb:+.4f}/d  x{np.exp(7*_rb):.3f}/wk  Rt={float(r_to_R(_rb)):.2f}")
    print(f"median g_now = x{np.median(G_NOW):.3f}/wk   "
          f"continued_trend band [{np.median(G_NOW)/1.07:.3f}, {np.median(G_NOW)*1.07:.3f}]")
    print("\nDRC numbers (median [lo90-hi90]):")
    for k in range(4):
        cn = [r for r in NUM_ROWS if r[3] == "DRC" and r[4] == "cases" and r[5] == "new" and r[6] == HORIZONS[k]][0]
        cc = [r for r in NUM_ROWS if r[3] == "DRC" and r[4] == "cases" and r[5] == "cumulative" and r[6] == HORIZONS[k]][0]
        dn = [r for r in NUM_ROWS if r[3] == "DRC" and r[4] == "deaths" and r[5] == "new" and r[6] == HORIZONS[k]][0]
        dc = [r for r in NUM_ROWS if r[3] == "DRC" and r[4] == "deaths" and r[5] == "cumulative" and r[6] == HORIZONS[k]][0]
        wl = WIN[k][1] - WIN[k][0]
        print(f"  {HORIZONS[k]} {HORIZON_DATES[k]} ({DAYS_FROM_ANCHOR[k]}d, window {wl}d): "
              f"new {cn[8]:5d} [{cn[11]}-{cn[12]}] cases ({cn[8]/wl:.1f}/d), "
              f"{dn[8]:4d} [{dn[11]}-{dn[12]}] deaths ({dn[8]/wl:.1f}/d) | "
              f"cum {cc[8]:5d} [{cc[11]}-{cc[12]}] / {dc[8]:5d} [{dc[11]}-{dc[12]}] "
              f"CFR {dc[8]/cc[8]:.3f}  marg {dn[8]/cn[8]:.3f}")
    print("\nUganda numbers (median [lo90-hi90]):")
    for k in range(4):
        for m in ("cases", "deaths"):
            for t in ("new", "cumulative"):
                r = [x for x in NUM_ROWS if x[3] == "Uganda" and x[4] == m and x[5] == t and x[6] == HORIZONS[k]][0]
                print(f"  {HORIZONS[k]} {m:6s} {t:10s} {r[8]:3d} [{r[11]}-{r[12]}]")
    print(f"\nUganda P(>=1 imported) = {[round(p,3) for p in UG_P_IMPORT]}")
    print("\nturning points (continued / reaccel / plateau / peak_decline / any):")
    for c in ("DRC", "Uganda"):
        for m in ("cases", "deaths"):
            for k in range(4):
                v = {r[5]: r[8] for r in TP_ROWS if r[3] == c and r[4] == m and r[6] == HORIZONS[k]}
                print(f"  {c:7s} {m:6s} {HORIZONS[k]}  {v['continued_trend']} / {v['reacceleration']}"
                      f" / {v['plateau']} / {v['peak_decline']}  any={v['any_substantial_change']}")
    print("\nspillover (+1..+4 imported | +4 local):")
    for n in NEIGHBOURS:
        print(f"  {n:26s} {[round(float(x),3) for x in p_imp[n]]}  local+4 {p_loc[n][3]:.3f}")
    print(f"  {'ANY_NEIGHBOUR':26s} {[round(float(x),3) for x in any_imp]}  local+4 {any_loc[3]:.3f}   "
          f"(max {max(p_imp[n][3] for n in NEIGHBOURS):.3f}, sum {sum(p_imp[n][3] for n in NEIGHBOURS):.3f})")
    print("\nlate reporting (phi, unreported_this_week, residual +1..+4):")
    for kk, v in LATE_SUMMARY.items():
        print(f"  {kk[0]:7s} {kk[1]:6s} phi={v['phi']:.3f} U={v['U']:.3f} "
              f"late={v['late']} res={[round(x,3) for x in v['residual']]}")
    print("\nbenchmark placement of the +4 cumulative case total:")
    for label, wk in (("flat at anchor rate", 1.000), ("21-d fit", np.exp(7*FITS[21][0])),
                      ("28-d fit", np.exp(7*FITS[28][0])), ("14-d fit", np.exp(7*FITS[14][0])),
                      ("x1.05/wk", 1.05), ("x0.90/wk", 0.90), ("x0.85/wk", 0.85)):
        tot = ANCHOR_CASES
        lam = LAM0
        for k in range(4):
            wl = WIN[k][1] - WIN[k][0]
            tot += lam * wl * (wk ** ((WIN[k][0] + wl / 2) / 7.0))
        pct = float((case_cum[:, 3] < tot).mean() * 100)
        print(f"  {label:22s} -> {tot:8.0f}  ~{pct:.0f}th percentile")
    validate()
