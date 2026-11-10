#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-11-10 | anchor_date 2026-11-07 | anchor 10 920 confirmed cases /
5 323 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-11-10_full.csv                16 rows
  forecasts/all/turning_points/2026-11-10_full.csv         40 rows
  forecasts/all/spread/2026-11-10_full.csv                 80 rows
  forecasts/all/underreporting/2026-11-10_full.csv          6 rows
  forecasts/all/future_underreporting/2026-11-10_full.csv  18 rows

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-11-10.py` prints every in-repo number quoted there.
No scipy in this image, so the incomplete-gamma CDF in section 9 is a series expansion.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-11-10.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-11-10_full.csv"

RNG = np.random.default_rng(20261110)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 11, 10)
HORIZON_DATES = [dt.date(2026, 11, 15), dt.date(2026, 11, 22),
                 dt.date(2026, 11, 29), dt.date(2026, 12, 6)]
COUNTRY = "DRC"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = v.strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}

ANCHOR_DATE = max(d for d in C if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)
assert ANCHOR_DATE == dt.date(2026, 11, 7), ANCHOR_DATE


def _interp(series):
    ks = sorted(k for k in series if series[k] is not None)

    def f(d):
        if d in series and series[d] is not None:
            return float(series[d])
        i = bisect.bisect_left(ks, d)
        if i == 0:
            return float(series[ks[0]])
        if i >= len(ks):
            return float(series[ks[-1]])
        a, b = ks[i - 1], ks[i]
        return series[a] + (d - a).days / (b - a).days * (series[b] - series[a])

    return f


Ci, Di, Ri = _interp(C), _interp(D), _interp(R)
ANCHOR_C, ANCHOR_D = int(Ci(ANCHOR_DATE)), int(Di(ANCHOR_DATE))
assert (ANCHOR_C, ANCHOR_D) == (10920, 5323)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 8, 15, 22, 29
assert DAYS_FROM_ANCHOR == [8, 15, 22, 29]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 8, 7, 7, 7
# latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 11, 8)
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(7 * k) for k in range(1, 5)]
assert HORIZON_WEEK_ENDING == HORIZON_DATES


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


WC = [wk(Ci, ANCHOR_DATE - dt.timedelta(7 * k)) for k in range(7, -1, -1)]
WD = [wk(Di, ANCHOR_DATE - dt.timedelta(7 * k)) for k in range(7, -1, -1)]

# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the anchor-aligned (Saturday) calendar:
#   ... 477 (10-17), 509 (10-24), 503 (10-31), 453 (11-07) cases
#   ... 225,          280,         262,         220          deaths
# The level blend takes the endpoints of the 4- and 5-week log-linear fits, the 4-week mean
# and -- NEW THIS RUN -- a 20% weight on the raw last observed week.  The 2026-11-03 run blended
# only (fit4, fit5, mean4) at 0.40/0.40/0.20 and over-predicted both metrics at +1 (cases 17th
# percentile, deaths 5th); the raw-week term is the correction, and it is kept small because the
# week-on-week log sd of this series is 0.122 (cases) / 0.140 (deaths), i.e. a single week is a
# noisy level estimate.  7 Nov alone was 41 cases at 9.7% positivity against 62-76 on the five
# preceding reporting days, so roughly half of the week's shortfall sits in one day.
FIT4_C, FIT5_C, MEAN4_C, LAST_C = 473.0, 487.7, 485.5, 453.0
FIT4_D, FIT5_D, MEAN4_D, LAST_D = 240.6, 247.1, 246.8, 220.0
LEVEL_W = (0.35, 0.30, 0.15, 0.20)          # (4-wk fit end, 5-wk fit end, 4-wk mean, last week)
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C
           + LEVEL_W[2] * MEAN4_C + LEVEL_W[3] * LAST_C)          # 475.29 cases/week
LEVEL_D = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D
           + LEVEL_W[2] * MEAN4_D + LEVEL_W[3] * LAST_D)          # 239.36 deaths/week
# reported deaths per reported case at the anchor: half the level ratio, half the pooled 28-day
# ratio (987/1942 = 0.5082).  The weekly ratio has run 0.472, 0.550, 0.521, 0.486 -- no trend.
RHO0 = 0.5 * (LEVEL_D / LEVEL_C) + 0.5 * (987.0 / 1942.0)         # 0.5059
RHO0_SD = 0.058        # log sd on the anchor ratio (0.050 last run; raised, the ratio moved
                       # 0.521 -> 0.486 in one week)
L0_SD = 0.068          # log sd of the anchor level (0.052 last run; raised after the +1 miss)

# ---- 2.2  two components: Ituri and the "extension" -------------------------
# Weekly confirmed cases by component, reconstructed from the INSP province splits in
# spread_summary.json and rescaled so each week sums to the national series:
#   Ituri     298, (289), 274, 212, 279, 256, 234, 204
#   Extension 174, (106), 204, 222, 198, 253, 269, 249     (week ending 09-26 = 1 sitrep day)
LVL_I_RAW = 0.35 * 207.4 + 0.30 * 224.2 + 0.15 * 243.5 + 0.20 * 204.4     # 217.26
LVL_E_RAW = 0.35 * 269.0 + 0.30 * 263.2 + 0.15 * 242.0 + 0.20 * 248.6     # 259.13
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc                           # 216.75, 258.54
# Component drifts.  Raw reads (7on7, 2-week, 4-week span, fit4, fit5, fit8):
#   Ituri      -0.137, -0.1125, -0.0091, -0.1026, -0.0249, -0.0429  -> mean -0.0715
#   Extension  -0.0773, -0.0088, +0.0283, +0.0749, +0.0533, +0.0913 -> mean +0.0270
# Both are shrunk toward zero: the 2026-10-27 and 2026-11-03 runs both found the UNSHRUNK
# component read wrong in sign or size one week later.  Ituri keeps more of its read than the
# extension because its last three weeks fall monotonically (256 -> 234 -> 204) and its 8-week
# fitted slope (-0.0429) agrees; the extension's long-run growth is real but its last week turned
# down, so its read is shrunk harder.
R_I_MU, R_E_MU = -0.045, +0.020
R_SD = 0.036           # per-component uncertainty on the current drift
R_CLIP = 0.16          # |weekly drift| cap
# implied national current growth, exposure-weighted:
R0_NATIONAL = (LVL_I * R_I_MU + LVL_E * R_E_MU) / LEVEL_C                 # -0.00964/week
# relaxation of the drift toward a long-run target over the window.
# -0.025/wk: Ituri is in a sustained fall, Ervebo doses are arriving (3 000 at Isiro 5 Nov,
# 500 in Nord-Ubangi for 9-14 Nov) and active case search is running at 74-95% of planned sites;
# against that, the realised 8-week slope is still +0.0144, i.e. this epidemic has repeatedly
# failed to decline, so the target is mild and its sd is wide.
R_INF_MU, R_INF_SD = -0.025, 0.040
R_PHI = 0.76           # weekly AR(1) pull toward R_INF (half-life ~2.5 weeks)
RW_SD = 0.035          # weekly innovation on the drift

# ---- 2.3  changepoint mixture ----------------------------------------------
P_CP = 0.42            # chance of a regime shift somewhere in the 29-day window
CP_BRANCH_P = [0.40, 0.38, 0.22]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# escalation stays live: an ADF attack on the night of 5-6 Nov emptied an observation site of
# high-risk contacts in Beni (the extension's main focus); the providers' strike has halted the
# Magambe point of control and threatens Haut-Uele's treatment centres; ring opening is blocked
# at Isiro by community resistance; Nord-Ubangi/Yakoma is newly active.

# ---- 2.4  reporting-side terms ---------------------------------------------
ASC_SIG = 0.025        # /wk, persistent ascertainment random walk, cases
ASC_D_SIG = 0.022      # /wk, deaths (post-mortem swab coverage)
RHO_DRIFT_MU = +0.004  # /wk on log rho: North Kivu's share of weekly cases rose 0.32 -> 0.47
RHO_DRIFT_SD = 0.012   # over four weeks and its published CFR (54.8%) is above the national 48.7%
SIG_C, SIG_D = 0.062, 0.086    # one-off block observation noise (log sd at a 7-day block);
                               # residual sd of log weekly counts about the 8-week fit is
                               # 0.0699 / 0.0857, part of which is already in the process noise
P_DEFER, DEFER_LO, DEFER_HI = 0.12, 0.05, 0.22   # a slice of a block's reports slips forward
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.055, 0.04, 0.16
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.030, 0.04, 0.18
# the horizon date is a Sunday; if no sitrep is published for it the series carries the Saturday
# value, so the block loses ~1 day of flow to the next block.  2026-11-02 has no row at all and
# 2026-10-07/08 are blank, i.e. 3 holes in 32 days.
P_MISS = [0.05, 0.07, 0.09, 0.11]
MISS_LO, MISS_HI = 0.7, 1.0

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N°169 (reporting day 30 Oct) published a national cumulative confirmed-death total
# of 5 372, incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314) across 97% of its health zones; Africa CDC carried it on 1 Nov.  N°170
# (31 Oct) reverted to 5 103 and every sitrep since (N°171, 173-177) stays on the unharmonised
# base, as do UKHSA week 44 (published 5 Nov) and ECDC (updated 9 Nov).  Eight days of
# non-reappearance, plus two external trackers declining to carry it, cut the probability that
# the step enters the series inside this window from the previous run's 0.40 to 0.24
# (~0.07/week hazard over four weeks).
HARM_STEP = 314.0
P_HARM = 0.24
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.30, 0.27, 0.23, 0.20]
P_HARM_SPLIT = 0.40                       # absorbed over two consecutive blocks

# ---- 2.5  turning points ----------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/week counts as "no substantial change"
# NEW THIS RUN: the regime is classified against the model's CENTRAL anchor-week level and
# central current rate, not against each path's own anchor draw.  The 2026-11-03 run used the
# path's own draw, which cancels level uncertainty; it gave continued_trend 0.73/0.83 at +1 and
# both metrics resolved to peak_decline on the published series.  A reader scoring this call sees
# only the published weekly flow against the published level, so the reference must be fixed.

# ---- 2.6  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda; its outbreak was declared over 27 Aug 2026
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior on the all-neighbour weekly
                                                   # hazard of >=1 confirmed case
PRESENCE_RATE = 0.20                # documented infectious presences in a land neighbour per
                                    # week: 2 in the 9 weeks to 2026-11-07 (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct),
                                    # trimmed 0.222 -> 0.20 for Uganda's 1 Nov transit ban
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.60                # weight on the zero-count posterior (0.58 last run; one more
                                    # week of zero in all nine neighbours)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province
PROV_FLOW = {                       # 4-week mean weekly confirmed cases + undetected floor
    "Ituri":     243.5 + UNDETECTED_FLOOR,
    "NorthKivu": 204.2 + UNDETECTED_FLOOR,
    "HautUele":   27.9 + UNDETECTED_FLOOR,
    "Tshopo":      8.8 + UNDETECTED_FLOOR,
    "BasUele":     0.0 + UNDETECTED_FLOOR,
    "Ubangis":     1.0 + UNDETECTED_FLOOR,
    "SouthKivu":   0.0 + 1.5,       # provincial episode closed -> half floor
}
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local)
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, 54% of them through
    # Mutwanga/Mpondwe and Kamango/Busunga (North Kivu) and 593/day through Mahagi/Goli, and
    # Mahagi re-notified cases on 21 Oct and 4 Nov.  The multiplier falls 1.00 -> 0.80 for the
    # 1 Nov Ugandan measures (non-essential DRC nationals returned, no transit, 21-day quarantine
    # for returning Ugandans); q_local falls 0.42 -> 0.36 because those same returnees are
    # quarantined, which truncates onward spread even when an importation occurs.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.85, 0.52),
    # CAR: raised 0.95 -> 1.00.  Nord-Ubangi is now at 9 confirmed cases in two health zones and
    # Yakoma, on the Ubangi, notified a dated case on 6 Nov.
    "Central African Republic": ({"Ubangis": .85, "BasUele": .60, "HautUele": .10, "Tshopo": .03}, 1.00, 0.52),
    "Rwanda":                   ({"NorthKivu": .10, "Ituri": .03, "SouthKivu": .25}, 0.75, 0.24),
    "Burundi":                  ({"SouthKivu": .35, "NorthKivu": .05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis": .45, "Tshopo": .10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu": .02, "SouthKivu": .05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu": .010}, 0.55, 0.33),
    "Angola":                   ({"Ituri": .002, "NorthKivu": .002}, 0.55, 0.33),
}

# ---- 2.7  underreporting ----------------------------------------------------
# observed confirmed CFR on an "ever reported" basis.  Reads: published cumulative
# 5 323/10 920 = 0.4875; including the pending Ituri harmonisation 5 637/10 920 = 0.5162;
# 28-day 987/1 942 = 0.5082; 28-day with a 3-day case lag 0.5104; 1 010 confirmed cases are
# still in isolation at the anchor, so more deaths are pending.
CFR_OBS, CFR_OBS_CV = 0.520, 0.030
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]
RHO_D_MED, RHO_D_SIG = 0.650, 0.465         # logit-normal; 90% CI ~ [0.46, 0.80]
RHO_C_EXTRA = 0.10                          # extra log-sd on rho_C from the direct case-side
                                            # signals (alert cascade, access, external anchors)

# ---- 2.8  late reporting ----------------------------------------------------
PM_SHARE_C = 141.4 / 453.0      # 0.3122 of the case cohort is first detected at death by
                                # post-mortem swab (community deaths 1-7 Nov scaled to the week)
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 141.4 / 220.0    # 0.6427 of confirmed deaths are community deaths
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.090, 0.105   # raised 0.085/0.100: the cohort week contains a
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # reporting day with NO sitrep at all (2 Nov,
                                              # N°172 absent), the Haut-Uele providers' strike,
                                              # Sud-/Nord-Ubangi alert blackouts on 3-6 Nov, and
                                              # North Kivu case-management completeness 71-79%.
SCEN_SIG_C, SCEN_SIG_D = 0.33, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.24, 0.25, 0.90   # dragged-backlog scenario (0.22 last run)

# ============================================================================
# 3.  LATENT DAILY PATHS
# ============================================================================
D0, D1 = -20, 29
DAYS = np.arange(D0, D1 + 1)
idx = {int(d): i for i, d in enumerate(DAYS)}


def _norm(sd, size):
    return RNG.normal(0.0, sd, size)


I0 = LVL_I / 7.0 * np.exp(_norm(L0_SD, N))
E0 = LVL_E / 7.0 * np.exp(_norm(L0_SD, N))

rI = np.clip(R_I_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rE = np.clip(R_E_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rinf = R_INF_MU + _norm(R_INF_SD, N)

cp_on = RNG.random(N) < P_CP
cp_branch = RNG.choice(3, N, p=CP_BRANCH_P)
cp_week = RNG.uniform(0.0, 4.14, N)          # when in the window the shift bites (weeks)
dI = np.where(cp_on, np.array(CP_DI)[cp_branch], 0.0)
dE = np.where(cp_on, np.array(CP_DE)[cp_branch], 0.0)

NW = 5
eps = _norm(RW_SD, (NW, N))                  # weekly drift innovations, shared by the components

TW = (DAYS - 0.5) / 7.0                      # mid-day time in weeks since the anchor


def drift_path(r0, dcp):
    """cumulative log growth from the anchor to each day, for an AR(1) drift relaxing toward
    rinf, with the changepoint step added from cp_week onward."""
    out = np.zeros((DAYS.size, N))
    cum = np.zeros(N)
    prev_t = 0.0
    r_cur = r0.copy()
    for i, t in enumerate(TW):
        if t <= 0:
            # before the anchor the drift is held at r0 (used only for the -7 reference day)
            out[i] = r0 * t
            continue
        dtw = t - prev_t
        # AR(1) relaxation over dtw weeks, plus the week's innovation
        decay = R_PHI ** dtw
        wk_i = min(int(t), NW - 1)
        r_new = rinf + (r_cur - rinf) * decay + eps[wk_i] * math.sqrt(dtw)
        r_eff = 0.5 * (r_cur + r_new) + np.where(t >= cp_week, dcp, 0.0)
        cum = cum + np.clip(r_eff, -R_CLIP, R_CLIP) * dtw
        out[i] = cum
        r_cur = r_new
        prev_t = t
    return out


GI = drift_path(rI, dI)
GE = drift_path(rE, dE)

# persistent ascertainment random walks (scaled Brownian motion in weeks)
zc = _norm(1.0, (NW, N))
zd = _norm(1.0, (NW, N))


def asc_path(z, sig):
    out = np.zeros((DAYS.size, N))
    for i, t in enumerate(TW):
        tt = max(t, 0.0)
        k = int(tt)
        acc = z[:k].sum(axis=0) if k else 0.0
        frac = tt - k
        acc = acc + (z[k] * math.sqrt(frac) if k < NW and frac > 0 else 0.0)
        out[i] = sig * acc
    return out


AC = asc_path(zc, ASC_SIG)
AD = asc_path(zd, ASC_D_SIG)

lamI = I0[None, :] * np.exp(GI + AC)
lamE = E0[None, :] * np.exp(GE + AC)
lamC = lamI + lamE

rho = RHO0 * np.exp(_norm(RHO0_SD, N))
rho_dr = RHO_DRIFT_MU + _norm(RHO_DRIFT_SD, N)
lamD = lamC * rho[None, :] * np.exp(np.maximum(TW, 0.0)[:, None] * rho_dr[None, :]
                                    + AD - AC)

# ---- block integrals --------------------------------------------------------
BLOCK_DAYS, s = [], 1
for L in BLOCK_LEN:
    BLOCK_DAYS.append(list(range(s, s + L)))
    s += L
latC = np.stack([lamC[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
latD = np.stack([lamD[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
anchor_blkC = lamC[[idx[d] for d in range(-7, 1)]].sum(0)     # the 8 days ending at the anchor
anchor_blkD = lamD[[idx[d] for d in range(-7, 1)]].sum(0)


def observe(lat, anchor_blk, sig, p_dump, dump_lo, dump_hi, harm=None):
    """Turn latent block flows into REPORTED block totals: one-off block noise, a missing-Sunday
    carry-forward, a deferral transfer, a generic backlog dump, and (deaths only) the Ituri
    harmonisation step."""
    obs = np.empty_like(lat)
    for k in range(4):
        obs[k] = lat[k] * np.exp(_norm(sig * math.sqrt(7.0 / BLOCK_LEN[k]), N))
    # missing horizon Sunday: the block loses MISS days of its own daily flow to the next block
    for k in range(4):
        on = RNG.random(N) < P_MISS[k]
        lost = np.where(on, RNG.uniform(MISS_LO, MISS_HI, N) * obs[k] / BLOCK_LEN[k], 0.0)
        obs[k] = obs[k] - lost
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + lost
    # deferral: a fraction of block k slips into block k+1; the anchor block carries the same
    # draw IN to block 0, so the near horizon is not biased down by construction
    for k in range(-1, 4):
        on = RNG.random(N) < P_DEFER
        fr = np.where(on, RNG.uniform(DEFER_LO, DEFER_HI, N), 0.0)
        src = anchor_blk if k == -1 else obs[k]
        moved = fr * src
        if k >= 0:
            obs[k] = obs[k] - moved
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + moved
    # generic backlog dump into one block
    on = RNG.random(N) < p_dump
    blk = RNG.integers(0, 4, N)
    frac = RNG.uniform(dump_lo, dump_hi, N)
    for k in range(4):
        obs[k] = obs[k] + np.where(on & (blk == k), frac * obs[k], 0.0)
    if harm is not None:
        hon, hblk, hsize, hsplit = harm
        first = np.where(hsplit, 0.60, 1.00) * hsize
        second = np.where(hsplit, 0.40, 0.00) * hsize
        for k in range(4):
            obs[k] = obs[k] + np.where(hon & (hblk == k), first, 0.0)
            if k >= 1:
                obs[k] = obs[k] + np.where(hon & (hblk == k - 1), second, 0.0)
    return np.maximum(obs, 0.0)


harm_on = RNG.random(N) < P_HARM
harm_blk = RNG.choice(4, N, p=HARM_BLOCK_P)
harm_size = HARM_STEP * RNG.uniform(HARM_FRAC_LO, HARM_FRAC_HI, N)
harm_split = harm_on & (RNG.random(N) < P_HARM_SPLIT)

newC = observe(latC, anchor_blkC, SIG_C, P_DUMP_C, DUMP_LO_C, DUMP_HI_C)
newD = observe(latD, anchor_blkD, SIG_D, P_DUMP_D, DUMP_LO_D, DUMP_HI_D,
               harm=(harm_on, harm_blk, harm_size, harm_split))
cumC = ANCHOR_C + np.cumsum(newC, axis=0)
cumD = ANCHOR_D + np.cumsum(newD, axis=0)


def q(a):
    return np.percentile(a, QLEVELS)


# ============================================================================
# 4.  NUMBERS
# ============================================================================
(OUT / "numbers").mkdir(parents=True, exist_ok=True)
num_rows = []
for k in range(4):
    for metric, nw, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn = np.round(q(nw)).astype(int)
        qc = np.round(q(cm)).astype(int)
        base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                DAYS_FROM_ANCHOR[k], COUNTRY, metric]
        num_rows.append(base + ["new", f"+{k+1}", HORIZON_DATES[k].isoformat()] + list(qn))
        num_rows.append(base + ["cumulative", f"+{k+1}", HORIZON_DATES[k].isoformat()] + list(qc))
num_rows.sort(key=lambda r: (r[2], {"cases": 0, "deaths": 1}[r[4]],
                             {"new": 0, "cumulative": 1}[r[5]]))
with open(OUT / "numbers" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
                "horizon_date," + ",".join(QCOLS)).split(","))
    w.writerows(num_rows)
for metric, nw, cm, anc in (("cases", newC[0], cumC[0], ANCHOR_C),
                            ("deaths", newD[0], cumD[0], ANCHOR_D)):
    assert np.all(np.round(q(cm)).astype(int) == anc + np.round(q(nw)).astype(int)), metric

# ============================================================================
# 5.  TURNING POINTS  (from the same paths)
# ============================================================================
# The classified object is the path's REPORTED weekly-equivalent new-case (new-death) flow in the
# block ending at the horizon date -- i.e. exactly the `new` column of section 4, rescaled 7/8 at
# +1 so every horizon is a weekly rate.  The spec defines the regimes on the reported series and
# says reporting artifacts can change them, so the block observation noise, the deferral transfer,
# the missing-Sunday carry-forward, the backlog dump and the Ituri harmonisation step are ALL in.
# The reference is FIXED at the model's central anchor-week level and central current rate
# (see 2.5): a reader scoring this call sees only the published weekly flow against the published
# level, so the reference cannot be each path's own draw.
def flow7(lam, end_day):
    return 7.0 * lam[idx[end_day]]


REF_C, REF_D = LEVEL_C, LEVEL_D
C_REF_CASES = R0_NATIONAL
C_REF_DEATHS = R0_NATIONAL + RHO_DRIFT_MU
EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
# weekly-equivalent REPORTED flow at each horizon, straight from the Numbers paths
REP_WK_C = np.stack([newC[k] * 7.0 / BLOCK_LEN[k] for k in range(4)])
REP_WK_D = np.stack([newD[k] * 7.0 / BLOCK_LEN[k] for k in range(4)])
tp_rows, tp_table, tp_latent = [], {}, {}
for metric, lam, rep, ref, Cref in (("cases", lamC, REP_WK_C, REF_C, C_REF_CASES),
                                    ("deaths", lamD, REP_WK_D, REF_D, C_REF_DEATHS)):
    for k in range(4):
        dk = DAYS_FROM_ANCHOR[k]
        # sensitivity: the same classification on the LATENT flow (one-off reporting accidents
        # removed).  Printed only; not written.
        lgl = np.log(flow7(lam, dk) / ref) / (dk / 7.0)
        cl = np.abs(lgl - Cref) <= TP_DELTA
        pl = (~cl) & (np.abs(lgl) <= TP_DELTA)
        tp_latent[(metric, k)] = (float(cl.mean()), float(pl.mean()),
                                  float(((~cl) & (~pl) & (lgl < Cref)).mean()),
                                  float(((~cl) & (~pl) & (lgl >= Cref)).mean()))
        lg = np.log(np.maximum(rep[k], 1e-6) / ref) / (dk / 7.0)
        cont = np.abs(lg - Cref) <= TP_DELTA
        plat = (~cont) & (np.abs(lg) <= TP_DELTA)
        peak = (~cont) & (~plat) & (lg < Cref)
        reac = (~cont) & (~plat) & (lg >= Cref)
        p = {"continued_trend": float(cont.mean()), "plateau": float(plat.mean()),
             "peak_decline": float(peak.mean()), "reacceleration": float(reac.mean())}
        p["any_substantial_change"] = p["plateau"] + p["peak_decline"] + p["reacceleration"]
        r = {e: round(p[e], 2) for e in EVENTS}
        r["any_substantial_change"] = round(r["plateau"] + r["peak_decline"]
                                            + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
        tp_table[(metric, k)] = (p, r, float(np.median(lg)))
        for e in EVENTS:
            tp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), dk, COUNTRY,
                            metric, e, f"+{k+1}", HORIZON_DATES[k].isoformat(), f"{r[e]:.2f}"])
(OUT / "turning_points").mkdir(parents=True, exist_ok=True)
with open(OUT / "turning_points" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
                "horizon_date,probability").split(","))
    w.writerows(tp_rows)

# ============================================================================
# 6.  SPILLOVER
# ============================================================================
zero_start = LAST_NEIGHBOUR_CASE + dt.timedelta(days=1)
expo, d = 0.0, ANCHOR_DATE
while d - dt.timedelta(days=7) >= zero_start - dt.timedelta(days=1):
    expo += wk(Ci, d) / wk(Ci, ANCHOR_DATE)
    d -= dt.timedelta(days=7)
tail = (d - zero_start).days + 1
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, ANCHOR_DATE))
EXPO_WEEKS = expo

mu = math.log(PRIOR_MED)
sig = (math.log(PRIOR_HI) - math.log(PRIOR_LO)) / (2 * 1.6449)
gl = RNG.lognormal(mu, sig, 2_000_000)
wgt = np.exp(-EXPO_WEEKS * gl)
LAM_A = float((gl * wgt).sum() / wgt.sum())          # zero-count posterior mean weekly hazard
LAM_B = PRESENCE_RATE * P_PRESENCE_TO_CONFIRMED * OTHER_NEIGHBOUR_UPLIFT
LAM_ANY_TARGET = W_ZERO_RECORD * LAM_A + (1 - W_ZERO_RECORD) * LAM_B

E_i, S_i, Q_i = {}, {}, {}
for nb, (wts, m, qloc) in CORRIDOR.items():
    e = sum(wts.get(p, 0.0) * PROV_FLOW[p] for p in PROV_FLOW) * m
    E_i[nb] = e
    S_i[nb] = (wts.get("Ituri", 0.0) * PROV_FLOW["Ituri"] * m / e) if e > 0 else 0.0
    Q_i[nb] = qloc
share = {nb: E_i[nb] ** EXPO_POW for nb in E_i}
tot_share = sum(share.values())
LAM_I = {nb: LAM_ANY_TARGET * share[nb] / tot_share for nb in share}

M = np.exp(_norm(FRAILTY_SD, N) - 0.5 * FRAILTY_SD ** 2)
fdays = np.arange(1, D1 + 1)
lamI0, lamE0 = lamI[idx[0]], lamE[idx[0]]
H, HL = {}, {}
for nb in CORRIDOR:
    sI = S_i[nb]
    tr = np.empty((fdays.size, N))
    for i, dd in enumerate(fdays):
        tr[i] = (sI * lamI[idx[dd]] / lamI0 + (1 - sI) * lamE[idx[dd]] / lamE0) ** TRAJ_POW
    idio = np.exp(_norm(IDIO_SD, N) - 0.5 * IDIO_SD ** 2)
    haz = (LAM_I[nb] / 7.0 * M * idio)[None, :] * tr
    cum = np.cumsum(haz, axis=0)
    H[nb] = cum
    lag = np.zeros_like(cum)
    lag[LOCAL_LAG_D:] = cum[:-LOCAL_LAG_D]
    HL[nb] = lag * Q_i[nb]
    assert np.all(HL[nb] <= cum + 1e-12)

sp_rows, p_imp, p_loc = [], {}, {}
for k, dk in enumerate(DAYS_FROM_ANCHOR):
    i = dk - 1
    tot_i = np.zeros(N)
    tot_l = np.zeros(N)
    for nb in CORRIDOR:
        p_imp[(nb, k)] = float((1 - np.exp(-H[nb][i])).mean())
        p_loc[(nb, k)] = float((1 - np.exp(-HL[nb][i])).mean())
        tot_i += H[nb][i]
        tot_l += HL[nb][i]
    p_imp[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_i)).mean())
    p_loc[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_l)).mean())
# enforce monotonicity in k, local <= imported, and the ANY bounds on the WRITTEN values
for nb in list(CORRIDOR) + ["ANY_NEIGHBOUR"]:
    for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(1, 4):
            dct[(nb, k)] = max(dct[(nb, k)], dct[(nb, k - 1)])
    for k in range(4):
        p_loc[(nb, k)] = min(p_loc[(nb, k)], p_imp[(nb, k)])
(OUT / "spread").mkdir(parents=True, exist_ok=True)
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(4):
            sp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            DAYS_FROM_ANCHOR[k], COUNTRY, nb, ev, f"+{k+1}",
                            HORIZON_DATES[k].isoformat(), f"{dct[(nb, k)]:.3f}"])
with open(OUT / "spread" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
                "event,horizon,horizon_date,probability").split(","))
    w.writerows(sp_rows)

# ============================================================================
# 7.  UNDERREPORTING  (present-state nowcast, no horizons)
# ============================================================================
def logitn(med, s, n):
    z = math.log(med / (1 - med)) + RNG.normal(0.0, s, n)
    return 1.0 / (1.0 + np.exp(-z))


cfr_true = logitn(CFR_TRUE_MED, CFR_TRUE_SIG, N_UR)
rho_D = logitn(RHO_D_MED, RHO_D_SIG, N_UR)
cfr_obs = CFR_OBS * np.exp(RNG.normal(0.0, CFR_OBS_CV, N_UR) - 0.5 * CFR_OBS_CV ** 2)
# the reported death-to-case ratio IS the true CFR times the ratio of the two ascertainments:
#   CFR_obs = CFR_true * rho_D / rho_C   ->   rho_C = rho_D * CFR_true / CFR_obs
rho_C = np.clip(rho_D * cfr_true / cfr_obs
                * np.exp(RNG.normal(0.0, RHO_C_EXTRA, N_UR) - 0.5 * RHO_C_EXTRA ** 2),
                0.02, 1.0)
(OUT / "underreporting").mkdir(parents=True, exist_ok=True)
ur_rows = []
for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
    qr = np.percentile(rr, QLEVELS)
    # the two derived quantities are monotone transforms of the WRITTEN (3-dp) reporting rate, so
    # a reader can reproduce them exactly from the published row; bounds swap sides because both
    # transforms are decreasing in the reporting rate.
    qw = np.round(qr, 3)
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), COUNTRY, metric]
    ur_rows.append(base + ["reporting_rate"] + [f"{v:.3f}" for v in qw])
    ur_rows.append(base + ["underreporting_rate"] + [f"{1 - v:.3f}" for v in qw[::-1]])
    ur_rows.append(base + ["underreporting_factor"] + [f"{1 / v:.2f}" for v in qw[::-1]])
with open(OUT / "underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","))
    w.writerows(ur_rows)
RHO_C_MED = float(np.percentile(rho_C, 50))
RHO_D_MED_SIM = float(np.percentile(rho_D, 50))

# ============================================================================
# 8.  LATE REPORTING  (recent-week backfill)
# ============================================================================
def gamma_cdf(x, mean_, sd_):
    """regularised lower incomplete gamma P(k, x/theta) by series / continued fraction."""
    k = (mean_ / sd_) ** 2
    th = sd_ ** 2 / mean_
    x = np.maximum(np.asarray(x, dtype=float), 0.0) / th
    out = np.zeros_like(x)
    lg = math.lgamma(k)
    small = x < k + 1.0
    # series expansion for the small branch
    xs = x[small]
    if xs.size:
        ap = np.full(xs.shape, k)
        s = 1.0 / k
        dl = s.copy() if hasattr(s, "copy") else np.full(xs.shape, s)
        dl = np.full(xs.shape, 1.0 / k)
        s = dl.copy()
        for _ in range(400):
            ap = ap + 1.0
            dl = dl * xs / ap
            s = s + dl
            if np.all(np.abs(dl) < np.abs(s) * 1e-14):
                break
        out[small] = s * np.exp(-xs + k * np.log(np.maximum(xs, 1e-300)) - lg)
    # continued fraction for the large branch
    xl = x[~small]
    if xl.size:
        tiny = 1e-300
        b = xl + 1.0 - k
        c = np.full(xl.shape, 1.0 / tiny)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 400):
            an = -i * (i - k)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < tiny, tiny, d)
            c = b + an / c
            c = np.where(np.abs(c) < tiny, tiny, c)
            d = 1.0 / d
            dl = d * c
            h = h * dl
            if np.all(np.abs(dl - 1.0) < 1e-14):
                break
        out[~small] = 1.0 - np.exp(-xl + k * np.log(xl) - lg) * h
    return np.clip(out, 0.0, 1.0)


def cohort_fracs(n, pm_share, m1, s1, m2, s2, admin_share, scen_sig):
    """Share of the cohort reported by day index T, for n scenarios.
    A cohort member with onset/death on cohort day j (0 = 2026-11-02 ... 6 = 2026-11-08) has
    6 - j days of reporting time before current_week_ending; the primary event is taken at the
    middle of its day (Park et al. 2024: naive CDF differencing with an exactly known primary
    event is biased, so the half-day offset is carried)."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)

    def R(T):
        acc = np.zeros(n)
        for j in range(7):
            t = T - j + 0.5
            f = (pm_share * gamma_cdf(t / scale, m1, s1)
                 + (1 - pm_share) * gamma_cdf(t / scale, m2, s2))
            f = (1 - admin_share) * f + admin_share * gamma_cdf(t / scale, ADMIN_MEAN, ADMIN_SD)
            acc += f
        return acc / 7.0

    R6 = R(6.0)
    unrep = 1.0 - R6
    Rk = [R(6.0 + 7.0 * k) for k in range(1, 5)]
    late = [Rk[0] - R6] + [Rk[k] - Rk[k - 1] for k in range(1, 4)]
    still = [1.0 - r for r in Rk]
    # identities hold on every scenario
    assert np.allclose(unrep, sum(late) + still[3], atol=1e-10)
    for k in range(4):
        assert np.allclose(still[k], unrep - sum(late[:k + 1]), atol=1e-10)
    return unrep, late, still


unrepC, lateC, stillC = cohort_fracs(N_LR, PM_SHARE_C, CASE_PM_MEAN, CASE_PM_SD,
                                     CASE_FAST_MEAN, CASE_FAST_SD, ADMIN_SHARE_C, SCEN_SIG_C)
unrepD, lateD, stillD = cohort_fracs(N_LR, COMM_SHARE_D, DEATH_COMM_MEAN, DEATH_COMM_SD,
                                     DEATH_TC_MEAN, DEATH_TC_SD, ADMIN_SHARE_D, SCEN_SIG_D)
(OUT / "future_underreporting").mkdir(parents=True, exist_ok=True)
lr_rows = []
for metric, unrep, late, still in (("cases", unrepC, lateC, stillC),
                                   ("deaths", unrepD, lateD, stillD)):
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
            CURRENT_WEEK_ENDING.isoformat(), COUNTRY, metric]
    lr_rows.append(base + ["unreported_this_week", "0", CURRENT_WEEK_ENDING.isoformat()]
                   + [f"{v:.3f}" for v in np.percentile(unrep, QLEVELS)])
    for k in range(4):
        lr_rows.append(base + ["late_report_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in np.percentile(late[k], QLEVELS)])
    for k in range(4):
        lr_rows.append(base + ["still_unreported_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in np.percentile(still[k], QLEVELS)])
with open(OUT / "future_underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
                "horizon_week_ending," + ",".join(QCOLS)).split(","))
    w.writerows(lr_rows)

# ============================================================================
# 9.  CONSOLE SUMMARY  (every number quoted in the reasoning file)
# ============================================================================
GI_SHAPE, GI_SCALE = (15.3 / 9.3) ** 2, 9.3 ** 2 / 15.3


def rt(r_week):
    return (1.0 + (r_week / 7.0) * GI_SCALE) ** GI_SHAPE


print("=" * 78)
print("FRAME")
print("=" * 78)
print(f"forecast_date {FORECAST_DATE} | anchor {ANCHOR_DATE} = {ANCHOR_C} cases / {ANCHOR_D} deaths")
print(f"horizons {[h.isoformat() for h in HORIZON_DATES]}  days_from_anchor {DAYS_FROM_ANCHOR}")
print(f"block lengths {BLOCK_LEN}  current_week_ending {CURRENT_WEEK_ENDING}")
print()
print(f"LEVEL_C {LEVEL_C:.2f}/wk ({LEVEL_C/7:.2f}/day)   LEVEL_D {LEVEL_D:.2f}/wk   RHO0 {RHO0:.4f}")
print(f"LVL_I {LVL_I:.2f}  LVL_E {LVL_E:.2f}  R_I_MU {R_I_MU:+.3f}  R_E_MU {R_E_MU:+.3f}")
print(f"R0_NATIONAL {R0_NATIONAL:+.5f}/wk  -> Rt proxy {rt(R0_NATIONAL):.4f}"
      f"   (Gamma GI mean 15.3 d, sd 9.3 d)")
print(f"R_INF_MU {R_INF_MU:+.3f} -> Rt proxy {rt(R_INF_MU):.4f}")
print()
print("=" * 78)
print("NUMBERS (medians and 90% intervals)")
print("=" * 78)
for k in range(4):
    for metric, nw, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn, qc = q(nw), q(cm)
        print(f"  +{k+1} {HORIZON_DATES[k]} {metric:6s} new {qn[9]:8.1f} "
              f"[{qn[0]:7.1f},{qn[-1]:8.1f}]  width {100*(qn[-1]-qn[0])/qn[9]:5.1f}% of median"
              f" | cum {qc[9]:9.1f}")
print(f"  implied reported deaths/cases on the medians: "
      + ", ".join(f"{q(newD[k])[9]/q(newC[k])[9]:.3f}" for k in range(4)))
print(f"  P(harmonisation step inside the window) = {P_HARM}; realised in paths "
      f"{harm_on.mean():.3f}")
print()
print("=" * 78)
print("TURNING POINTS")
print("=" * 78)
print(f"  reference level cases {REF_C:.1f}/wk, deaths {REF_D:.1f}/wk; "
      f"C_cases {C_REF_CASES:+.5f}, C_deaths {C_REF_DEATHS:+.5f}; band +/-{TP_DELTA}")
for metric in ("cases", "deaths"):
    for k in range(4):
        p, r, med_lg = tp_table[(metric, k)]
        lt = tp_latent[(metric, k)]
        print(f"  {metric:6s} +{k+1}  median lg {med_lg:+.4f}/wk | raw "
              + " ".join(f"{e[:4]}={p[e]:.3f}" for e in EVENTS)
              + " | written " + " ".join(f"{e[:4]}={r[e]:.2f}" for e in EVENTS))
        print(f"            latent-only sensitivity: cont={lt[0]:.3f} plat={lt[1]:.3f} "
              f"peak={lt[2]:.3f} reac={lt[3]:.3f}")
print()
print("=" * 78)
print("SPILLOVER")
print("=" * 78)
print(f"  exposure-weighted zero-record weeks {EXPO_WEEKS:.2f}; LAM_A {LAM_A:.4f}/wk, "
      f"LAM_B {LAM_B:.4f}/wk -> LAM_ANY_TARGET {LAM_ANY_TARGET:.4f}/wk")
for nb in NEIGHBOURS:
    print(f"  {nb:26s} lambda {LAM_I[nb]:.5f}/wk  Ituri share {S_i[nb]:.3f}  q_local {Q_i[nb]:.2f}"
          f"  imp +4 {p_imp[(nb,3)]:.3f}  loc +4 {p_loc[(nb,3)]:.3f}")
print(f"  ANY_NEIGHBOUR imported {[round(p_imp[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
print(f"  ANY_NEIGHBOUR local    {[round(p_loc[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
for k in range(4):
    mx = max(p_imp[(nb, k)] for nb in NEIGHBOURS)
    sm = sum(p_imp[(nb, k)] for nb in NEIGHBOURS)
    print(f"    +{k+1} bounds imported: max {mx:.3f} <= ANY {p_imp[('ANY_NEIGHBOUR',k)]:.3f} "
          f"<= sum {min(1.0, sm):.3f}")
print()
print("=" * 78)
print("UNDERREPORTING")
print("=" * 78)
print(f"  rho_C median {RHO_C_MED:.3f}  90% [{np.percentile(rho_C,5):.3f}, "
      f"{np.percentile(rho_C,95):.3f}]  factor {1/RHO_C_MED:.2f}")
print(f"  rho_D median {RHO_D_MED_SIM:.3f}  90% [{np.percentile(rho_D,5):.3f}, "
      f"{np.percentile(rho_D,95):.3f}]  factor {1/RHO_D_MED_SIM:.2f}")
print(f"  implied CFR_true = CFR_obs * rho_C / rho_D at the medians: "
      f"{CFR_OBS * RHO_C_MED / RHO_D_MED_SIM:.4f}  (prior median {CFR_TRUE_MED})")
print(f"  implied true cumulative cases {ANCHOR_C/RHO_C_MED:,.0f}  deaths {ANCHOR_D/RHO_D_MED_SIM:,.0f}")
print()
print("=" * 78)
print("LATE REPORTING  (cohort 2026-11-02 .. 2026-11-08)")
print("=" * 78)
for metric, unrep, late, still, rr in (("cases", unrepC, lateC, stillC, RHO_C_MED),
                                       ("deaths", unrepD, lateD, stillD, RHO_D_MED_SIM)):
    m = lambda a: float(np.percentile(a, 50))
    print(f"  {metric:6s} unreported_this_week {m(unrep):.3f} | late "
          + " ".join(f"{m(l):.3f}" for l in late)
          + " | still " + " ".join(f"{m(s):.3f}" for s in still))
    print(f"         median identity check: {m(late[0])+m(late[1])+m(late[2])+m(late[3])+m(still[3]):.3f}"
          f" vs unreported {m(unrep):.3f}")
    print(f"         reporting_rate x (1 - still_+k) = "
          + ", ".join(f"{rr*(1-m(s)):.3f}" for s in still)
          + f"   (converges on rho = {rr:.3f})")
print()
print(f"steady state check: LEVEL_C / rho_C = {LEVEL_C/RHO_C_MED:,.0f} true onsets/week; "
      f"x rho_C = {LEVEL_C:,.1f} reported/week")
print("written:", ", ".join(str((OUT / d / TAG)) for d in
                            ("numbers", "turning_points", "spread", "underreporting",
                             "future_underreporting")))
