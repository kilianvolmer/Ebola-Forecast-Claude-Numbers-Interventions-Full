#!/usr/bin/env python3.13
"""
Combined BDBV forecast set for DR Congo, forecast_date 2026-11-03.

Writes the five CSVs:
  forecasts/all/numbers/2026-11-03_full.csv              16 rows
  forecasts/all/turning_points/2026-11-03_full.csv       40 rows
  forecasts/all/spread/2026-11-03_full.csv               80 rows
  forecasts/all/underreporting/2026-11-03_full.csv        6 rows
  forecasts/all/future_underreporting/2026-11-03_full.csv 18 rows

Every judgement call is a NAMED CONSTANT in the PARAMETERS section with a comment
saying what it rests on.  No forecast value is typed in by hand: all CSV numbers
come out of the simulation below.

Run with /usr/local/bin/python3.13 (numpy 2.5.3).
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"

RNG = np.random.default_rng(20261103)
N = 250_000            # latent daily paths (Numbers / turning points / spillover)
N_UR = 400_000         # underreporting draws
N_LR = 120_000         # late-reporting delay scenarios

# ----------------------------------------------------------------------------
# 0.  FRAME  (pipeline runtime contract + spec)
# ----------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 11, 3)
HORIZON_DATES = [dt.date(2026, 11, 8), dt.date(2026, 11, 15),
                 dt.date(2026, 11, 22), dt.date(2026, 11, 29)]
COUNTRY = "DRC"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic",
              "Republic of the Congo", "Rwanda", "South Sudan",
              "Tanzania", "Uganda", "Zambia"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50,
           55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

# ----------------------------------------------------------------------------
# 1.  THE IN-REPO SERIES  (the only source of current-outbreak counts)
# ----------------------------------------------------------------------------
C: dict[dt.date, int] = {}
D: dict[dt.date, int] = {}
for r in csv.DictReader(open(SERIES)):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"].strip():
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        D[d] = int(r["national_cumulative_confirmed_deaths"])

ANCHOR_DATE = max(d for d in set(C) | set(D) if d <= FORECAST_DATE)
ANCHOR_C, ANCHOR_D = C[ANCHOR_DATE], D[ANCHOR_DATE]
assert ANCHOR_DATE == dt.date(2026, 10, 31) and ANCHOR_C == 10467 and ANCHOR_D == 5103

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]   # 8,15,22,29
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]           # 8,7,7,7
assert BLOCK_LEN == [8, 7, 7, 7]

# latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 11, 1)

def _interp(series):
    ks = sorted(series); out = {}
    for i in range(len(ks) - 1):
        a, b = ks[i], ks[i + 1]
        out[a] = float(series[a]); gap = (b - a).days
        for j in range(1, gap):
            out[a + dt.timedelta(days=j)] = series[a] + (series[b] - series[a]) * j / gap
    out[ks[-1]] = float(series[ks[-1]]); return out
Ci, Di = _interp(C), _interp(D)

def wk(series, end, days=7):
    return series[end] - series[end - dt.timedelta(days=days)]

ANC_WEEKS_C = [wk(Ci, ANCHOR_DATE - dt.timedelta(days=7 * k)) for k in range(7, -1, -1)]
ANC_WEEKS_D = [wk(Di, ANCHOR_DATE - dt.timedelta(days=7 * k)) for k in range(7, -1, -1)]

# ----------------------------------------------------------------------------
# 2.  PARAMETERS  (every judgement call, named, with its evidence)
# ----------------------------------------------------------------------------
# --- 2.1 level ---------------------------------------------------------------
# Anchor-aligned (Saturday) weekly confirmed cases, last five:
#   477, 434, 477, 509, 503   (DRC_numerical_data_daily.csv)
# Log-linear fits on that calendar: 4-week endpoint 517.8 slope +0.0508/wk;
#   5-week endpoint 505.4 slope +0.0266/wk; 4-week mean 480.75.
# The Sunday calendar gives 498.7 / 518.4 / 486.0 -> the same blend (504.0), so
# unlike last week the two calendars agree and no cross-calendar blend is needed.
LEVEL_W = (0.40, 0.40, 0.20)          # weights on (4-wk fit, 5-wk fit, 4-wk mean)
FIT4_C, FIT5_C, MEAN4_C = 517.8, 505.4, 480.75
LEVEL_FIT_C = LEVEL_W[0]*FIT4_C + LEVEL_W[1]*FIT5_C + LEVEL_W[2]*MEAN4_C     # 505.4
FIT4_D, FIT5_D, MEAN4_D = 273.9, 272.0, 247.25
LEVEL_FIT_D = LEVEL_W[0]*FIT4_D + LEVEL_W[1]*FIT5_D + LEVEL_W[2]*MEAN4_D     # 267.8

# reported deaths per reported case at the anchor.  Half the fit-implied ratio
# (267.8/505.4 = 0.5299, pulled up by the 280-death week of 24 Oct) and half the
# pooled 4-week ratio (989/1923 = 0.5143).  Last week realised 262/503 = 0.5209.
RHO0 = 0.5 * (LEVEL_FIT_D / LEVEL_FIT_C) + 0.5 * (989.0 / 1923.0)            # 0.5221
RHO0_SD = 0.050        # log sd on the anchor ratio; 0.055 last week, trimmed
                       # because the 2026-10-27 death forecast landed on its median
L0_SD = 0.052          # log sd of the fitted level endpoint (5-pt fit se)

# --- 2.2 two components: Ituri and "extension" (everything else) -------------
# Province flows, 7-day equivalents, from the INSP sitreps summarised in
# data/spread-summaries/spread_summary.json, each week rescaled so the province
# totals reproduce the authoritative cumulative series increment.
#   week ending   total   Ituri   extension
#   2026-10-04     487     261       226
#   2026-10-11     463     245       218
#   2026-10-18     486     266       220
#   2026-10-19..24 480.7   249.4     231.3   (7-day equivalent of a 6-day window)
#   2026-10-25..31 503     234.4     268.6   (N 164-170, raw 233/270 rescaled x 503/500)
ITURI_W = [261.0, 245.0, 266.0, 249.4, 234.4]
EXT_W   = [226.0, 218.0, 220.0, 231.3, 268.6]

def loglin(v, n):
    y = np.log(np.array(v[-n:], float)); x = np.arange(n, dtype=float)
    sl = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
    return sl, math.exp(y.mean() + sl * (n - 1 - x.mean()))

slI4, endI4 = loglin(ITURI_W, 4); slI5, endI5 = loglin(ITURI_W, 5)
slE4, endE4 = loglin(EXT_W, 4);   slE5, endE5 = loglin(EXT_W, 5)
LVL_I = LEVEL_W[0]*endI4 + LEVEL_W[1]*endI5 + LEVEL_W[2]*np.mean(ITURI_W[-4:])
LVL_E = LEVEL_W[0]*endE4 + LEVEL_W[1]*endE5 + LEVEL_W[2]*np.mean(EXT_W[-4:])
_sc = LEVEL_FIT_C / (LVL_I + LVL_E)
LVL_I, LVL_E = LVL_I * _sc, LVL_E * _sc       # rescaled so I0 + E0 = LEVEL_FIT_C

# drifts: shrunk from each component's own reads toward zero, because last week's
# unshrunk component drifts (+0.005 Ituri, +0.047 extension) were both wrong in
# sign/size (Ituri realised -6.0%/wk, the extension +16.1%/wk).
R_I_MU = -0.015        # reads -0.0197 (4wk), -0.0132 (5wk), -0.0620 (7on7)
R_E_MU = +0.050        # reads +0.0677 (4wk), +0.0405 (5wk), +0.1495 (7on7)
R_I_SD, R_E_SD = 0.050, 0.055
R_CLIP = 0.16

# relaxation target of the weekly drift (Rt proxy 0.935 at -0.030).
# Softer than last week's -0.035: the testing-frame argument reversed.  Samples
# fell from 510.5/day (19-24 Oct) to 444.9/day (25-31 Oct), -12.8%, while
# positivity rose 13.78% -> 16.06%; reported counts held flat because the two
# cancelled.  A shrinking test frame with a rising yield does not support the
# "reported counts are only held up by more testing" story used last week.
R_INF_MU, R_INF_SD, R_INF_CLIP = -0.030, 0.045, 0.10
PHI_LO, PHI_HI = 0.55, 0.85
RW_SD = 0.035          # weekly innovation on the drift

# change points (sustained additive shifts to the weekly drift)
P_CP = 0.42
CP_START_LO, CP_START_HI = 0.3, 3.5          # weeks
CP_BRANCH_P = [0.38, 0.40, 0.22]             # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]
CP_DE = [-0.055, +0.075, +0.010]

# ascertainment (persistent, inside the REPORTED latent flow)
ASC_SIG  = 0.025       # /wk, cases.  Raised 0.022 -> 0.025: Beni and Kisangani
                       # laboratories reported supply/equipment gaps on 31 Oct.
ASC_D_SIG = 0.022      # /wk, deaths (post-mortem swab coverage)

# deaths: same-day (community post-mortem) vs one-week-lagged (in-centre) mixture
# 25-31 Oct: 175 community post-mortem confirmations vs 87 in-centre deaths,
# community share 0.668 (0.600 the week before).  W_SAME is the shrunk mean.
W_SAME = 0.65
RHO_DRIFT_MU, RHO_DRIFT_SD = -0.003, 0.016

# observation noise on a block
SIG_C, SIG_D = 0.100, 0.075
IMMATURE = [0.010, 0.030, 0.050, 0.070]      # risk the horizon Sunday has no sitrep

# deferral of a block's reports into the next block (a transfer, not a gain)
P_DEFER, DEFER_LO, DEFER_HI = 0.12, 0.04, 0.20
# generic harmonisation backlog (a genuine addition) -- cases
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.055, 0.10, 0.55
# residual generic backlog -- deaths (small, because the big one is explicit below)
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.030, 0.05, 0.25

# ---- the Ituri mortality harmonisation, the single biggest feature this week --
# INSP sitrep N 169 (reporting day 30 Oct) published a national cumulative
# confirmed-death total of 5 372 and footnoted a data-harmonisation exercise
# carried out on 29 Oct between the national data-management pillar and Ituri's
# incident-management system, affecting 97% of the province's health zones and
# raising Ituri's cumulative deaths from 3 436 to 3 750.  Africa CDC's brief of
# 1 Nov carries the revision (national case fatality 51.6%).  Sitrep N 170
# (31 Oct) reverted to the pre-harmonisation base: 5 103 = 5 058 + 45.  The repo
# series therefore blanks 2026-10-30 and anchors on 5 103.  Harmonised minus
# unharmonised at the anchor = (5 372 + 45) - 5 103 = 314 confirmed deaths.
HARM_STEP = 314.0
P_HARM = 0.40          # that the step (re-)enters the national series by 29 Nov.
                       # Up-weighted by the 22 July precedent (a provincial
                       # harmonisation added +369 cases and +236 deaths in one
                       # reporting day and stuck) and by Africa CDC already
                       # carrying it; down-weighted -- the decisive discount --
                       # by the 31 Oct reversion, which the July precedent did
                       # not have: INSP published the harmonised total once and
                       # then went back to the unharmonised base.
HARM_FRAC_LO, HARM_FRAC_HI = 0.60, 1.25      # partial vs slightly wider revision
HARM_BLOCK_P = [0.36, 0.27, 0.21, 0.16]      # sooner is likelier: already published once
P_HARM_SPLIT = 0.40    # given it lands, the chance it is absorbed over TWO
                       # consecutive reporting weeks (60/40) rather than one day

# --- 2.3 turning points ------------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/wk, about +/-18% over four weeks

# --- 2.4 spillover -----------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda, onset; outbreak declared over 27 Aug
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior, all-neighbour weekly hazard
# export-channel strand: 2 documented infectious presences in a land neighbour
# (Uganda) in the 8 weeks 2026-09-06..2026-10-31 -- the Kenya index (Kampala,
# 2 Oct) and the Nigeria index (left Uganda 3 Oct).  No new presence since.
PRESENCE_RATE = 2.0 / 8.0
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves first
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.58                # weight on the zero-count posterior
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11
FRAILTY_SD, IDIO_SD = 0.55, 0.30
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province

PROV_FLOW = {   # 4-week average weekly confirmed cases + undetected floor
    "Ituri":        248.7 + UNDETECTED_FLOOR,
    "NorthKivu":    196.6 + UNDETECTED_FLOOR,
    "HautUele":      24.0 + UNDETECTED_FLOOR,
    "Tshopo":         7.2 + UNDETECTED_FLOOR,
    "BasUele":        0.5 + UNDETECTED_FLOOR,
    "Ubangis":        1.0 + UNDETECTED_FLOOR,
    "SouthKivu":      0.0 + 1.5,     # provincial episode closed -> half floor
}
CORRIDOR = {   # neighbour -> (province weights, detection/connectivity multiplier, q_local)
    "Uganda":                   ({"Ituri":.62,"NorthKivu":.80,"HautUele":.25,"Tshopo":.05}, 1.00, 0.42),
    "South Sudan":              ({"Ituri":.25,"HautUele":.65,"BasUele":.35,"Tshopo":.02}, 0.85, 0.52),
    "Rwanda":                   ({"NorthKivu":.10,"Ituri":.03,"SouthKivu":.25}, 0.75, 0.24),
    "Central African Republic": ({"Ubangis":.85,"BasUele":.60,"HautUele":.10,"Tshopo":.03}, 0.95, 0.52),
    "Burundi":                  ({"SouthKivu":.35,"NorthKivu":.05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis":.45,"Tshopo":.10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu":.02,"SouthKivu":.05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu":.010}, 0.55, 0.33),
    "Angola":                   ({"Ituri":.002,"NorthKivu":.002}, 0.55, 0.33),
}

# --- 2.5 underreporting ------------------------------------------------------
# observed confirmed CFR on an "ever reported" basis.  Reads: cumulative as
# published 5103/10467 = 0.4875; cumulative including the pending Ituri
# harmonisation 5417/10467 = 0.5175; 28-day 989/1923 = 0.5143; 28-day with a
# 7-day case lag 989/1897 = 0.5213; Africa CDC's harmonised national CFR 51.6%.
CFR_OBS, CFR_OBS_CV = 0.518, 0.030
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255    # logit-normal; 90% CI ~ [0.30, 0.52]
RHO_D_MED, RHO_D_SIG = 0.648, 0.470          # logit-normal; 90% CI ~ [0.46, 0.80]

# --- 2.6 late reporting ------------------------------------------------------
PM_SHARE_C = 175.0 / 503.0        # post-mortem arm of the case cohort (0.348)
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0
COMM_SHARE_D = 175.0 / 262.0      # community arm of the death cohort (0.668)
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.085, 0.100
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0
SCEN_SIG_C, SCEN_SIG_D = 0.33, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.22, 0.25, 0.90

# ============================================================================
# 3.  THE LATENT DAILY PATHS
# ============================================================================
D0, D1 = -20, 29                      # daily grid (day 0 = anchor_date)
DAYS = np.arange(D0, D1 + 1)
nD = DAYS.size

def _norm(sd, size): return RNG.normal(0.0, sd, size)

I0 = LVL_I / 7.0 * np.exp(_norm(L0_SD, N))
E0 = LVL_E / 7.0 * np.exp(_norm(L0_SD, N))
rI0 = np.clip(RNG.normal(R_I_MU, R_I_SD, N), -R_CLIP, R_CLIP)
rE0 = np.clip(RNG.normal(R_E_MU, R_E_SD, N), -R_CLIP, R_CLIP)
phi = RNG.uniform(PHI_LO, PHI_HI, N)
r_inf = np.clip(RNG.normal(R_INF_MU, R_INF_SD, N), -R_INF_CLIP, R_INF_CLIP)

cp_on = RNG.random(N) < P_CP
cp_start = RNG.uniform(CP_START_LO, CP_START_HI, N)
cp_branch = RNG.choice(3, N, p=CP_BRANCH_P)
dI = np.where(cp_on, np.array(CP_DI)[cp_branch], 0.0)
dE = np.where(cp_on, np.array(CP_DE)[cp_branch], 0.0)

NW = 5
rI = np.empty((NW + 1, N)); rE = np.empty((NW + 1, N))
rI[0], rE[0] = rI0, rE0
for w in range(1, NW + 1):
    sh = np.where(cp_on & (cp_start <= w), 1.0, 0.0)
    rI[w] = np.clip(phi*rI[w-1] + (1-phi)*r_inf + _norm(RW_SD, N) + sh*dI, -R_CLIP, R_CLIP)
    rE[w] = np.clip(phi*rE[w-1] + (1-phi)*r_inf + _norm(RW_SD, N) + sh*dE, -R_CLIP, R_CLIP)

# weekly ascertainment random walks (persistent), weeks 1..NW
ascA = np.zeros((NW + 1, N)); ascD = np.zeros((NW + 1, N))
for w in range(1, NW + 1):
    ascA[w] = ascA[w-1] + _norm(ASC_SIG, N)
    ascD[w] = ascD[w-1] + _norm(ASC_D_SIG, N)

def cum_drift(t, r):
    """integral of the piecewise-constant weekly drift from 0 to t weeks.
    For t<0 the week-0 drift is extrapolated backwards."""
    t = np.asarray(t, float)
    out = np.zeros((t.size, N))
    for i, tt in enumerate(t):
        if tt <= 0:
            out[i] = r[0] * tt
        else:
            full = int(math.floor(tt)); acc = np.zeros(N)
            for w in range(1, min(full, NW) + 1):
                acc = acc + r[w]
            rem = tt - full
            if rem > 0:
                acc = acc + r[min(full + 1, NW)] * rem
            out[i] = acc
    return out

def cum_walk(t, a):
    """piecewise-linear interpolation of the weekly random walk; 0 for t<=0."""
    t = np.asarray(t, float); out = np.zeros((t.size, N))
    for i, tt in enumerate(t):
        if tt <= 0:
            continue
        full = int(math.floor(tt)); rem = tt - full
        lo = a[min(full, NW)]; hi = a[min(full + 1, NW)]
        out[i] = lo + (hi - lo) * rem
    return out

TW = (DAYS - 0.5) / 7.0                       # mid-day time in weeks
GI = cum_drift(TW, rI); GE = cum_drift(TW, rE)
AC = cum_walk(TW, ascA); AD = cum_walk(TW, ascD)

lamI = I0[None, :] * np.exp(GI)                       # (nD, N) latent Ituri /day
lamE = E0[None, :] * np.exp(GE)                       # latent extension /day
lamC = (lamI + lamE) * np.exp(AC)                     # REPORTED case intensity /day

rho0 = RHO0 * np.exp(_norm(RHO0_SD, N))
rho_drift = RNG.normal(RHO_DRIFT_MU, RHO_DRIFT_SD, N)
idx = {int(d): i for i, d in enumerate(DAYS)}
lamD = np.empty_like(lamC)
for i, d in enumerate(DAYS):
    j = idx.get(int(d) - 7)
    lag = lamC[j] if j is not None else lamC[0] * np.exp(rI[0] * (-7.0) / 7.0)
    lamD[i] = (rho0 * np.exp(rho_drift * (d - 0.5) / 7.0 + AD[i])
               * (W_SAME * lamC[i] + (1.0 - W_SAME) * lag))

# --- block integrals ---------------------------------------------------------
BLOCK_DAYS = []
s = 1
for L in BLOCK_LEN:
    BLOCK_DAYS.append(list(range(s, s + L))); s += L
latC = np.stack([lamC[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])   # (4,N)
latD = np.stack([lamD[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
# the anchor block (the 8 days ending at the anchor), used for the carry-in
anchor_blkC = lamC[[idx[d] for d in range(-7, 1)]].sum(0)
anchor_blkD = lamD[[idx[d] for d in range(-7, 1)]].sum(0)

def observe(lat, anchor_blk, sig, p_dump, dump_lo, dump_hi, harm=None):
    """block observation: lognormal noise + immaturity, deferral transfer,
    backlog dump, and (deaths only) the Ituri harmonisation step."""
    obs = np.empty_like(lat)
    for k in range(4):
        s_eff = math.sqrt(sig**2 * 7.0 / BLOCK_LEN[k] + IMMATURE[k]**2)
        obs[k] = lat[k] * np.exp(_norm(s_eff, N))
    # deferral: a fraction of block k slips into block k+1; the anchor block
    # carries the same draw IN to block 0.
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
        add = np.where(on & (blk == k), frac * obs[k], 0.0)
        obs[k] = obs[k] + add
    if harm is not None:
        hon, hblk, hsize, hsplit = harm
        first = np.where(hsplit, 0.60, 1.00) * hsize
        second = np.where(hsplit, 0.40, 0.00) * hsize
        for k in range(4):
            obs[k] = obs[k] + np.where(hon & (hblk == k), first, 0.0)
            if k >= 1:
                obs[k] = obs[k] + np.where(hon & (hblk == k - 1), second, 0.0)
            # a split whose second half would fall past +4 simply lands late
    return np.maximum(obs, 0.0)

harm_on = RNG.random(N) < P_HARM
harm_blk = RNG.choice(4, N, p=HARM_BLOCK_P)
harm_size = HARM_STEP * RNG.uniform(HARM_FRAC_LO, HARM_FRAC_HI, N)
harm_split = harm_on & (RNG.random(N) < P_HARM_SPLIT)

newC = observe(latC, anchor_blkC, SIG_C, P_DUMP_C, DUMP_LO_C, DUMP_HI_C)
newD = observe(latD, anchor_blkD, SIG_D, P_DUMP_D, DUMP_LO_D, DUMP_HI_D,
               harm=(harm_on, harm_blk, harm_size, harm_split))
newD_nh = observe(latD, anchor_blkD, SIG_D, P_DUMP_D, DUMP_LO_D, DUMP_HI_D)  # diagnostic only
cumC = ANCHOR_C + np.cumsum(newC, axis=0)
cumD = ANCHOR_D + np.cumsum(newD, axis=0)

def q(a): return np.percentile(a, QLEVELS)

# ============================================================================
# 4.  NUMBERS CSV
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
num_rows.sort(key=lambda r: (r[2], {"cases": 0, "deaths": 1}[r[4]], {"new": 0, "cumulative": 1}[r[5]]))
hdr_num = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
           "horizon_date," + ",".join(QCOLS)).split(",")
with open(OUT / "numbers" / "2026-11-03_full.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(hdr_num); w.writerows(num_rows)

# in-script assertion of the +1 identity at every level
for metric, nw, cm, anc in (("cases", newC[0], cumC[0], ANCHOR_C),
                            ("deaths", newD[0], cumD[0], ANCHOR_D)):
    assert np.all(np.round(q(cm)).astype(int) == anc + np.round(q(nw)).astype(int)), metric

# ============================================================================
# 5.  TURNING POINTS  (from the same paths)
# ============================================================================
# flow_k = the latent REPORTED weekly flow over the 7 days ending at horizon k.
# flow_0 = the same over the 7 days ending at the anchor -- the model's own
# anchor-week level, not the raw observed week, so the reference and the
# forecast are the same object.  One-off observation noise and the one-off
# harmonisation step are EXCLUDED: they shift the level of one reported week,
# not the dynamics, and the spec classifies on the NET change at the endpoint.
# The PERSISTENT ascertainment random walks ARE included, so a sustained
# reporting change can move the regime.
def flow7(lam, end_day):
    """instantaneous latent reported intensity at `end_day`, as a weekly rate.
    The spec classifies the NET change AT THE END of +k, so the endpoint rate --
    not an average over the preceding week -- is the right object; averaging over
    a trailing week would put half of the +1 comparison span before the anchor
    and mechanically damp the near-horizon change probabilities."""
    return 7.0 * lam[idx[end_day]]

flow0C, flow0D = flow7(lamC, 0), flow7(lamD, 0)
flowm7C, flowm7D = flow7(lamC, -7), flow7(lamD, -7)
C_ref_cases = np.log(flow0C / flowm7C)        # == the path's week-0 national drift
C_ref_deaths = np.log(flow0D / flowm7D)       # == that + rho_drift

EVENTS = ["continued_trend", "any_substantial_change", "plateau",
          "peak_decline", "reacceleration"]
tp_rows = []
tp_table = {}
for metric, lam, f0, Cref in (("cases", lamC, flow0C, C_ref_cases),
                              ("deaths", lamD, flow0D, C_ref_deaths)):
    for k in range(4):
        dk = DAYS_FROM_ANCHOR[k]
        lg = np.log(flow7(lam, dk) / f0) / (dk / 7.0)
        cont = np.abs(lg - Cref) <= TP_DELTA
        plat = (~cont) & (np.abs(lg) <= TP_DELTA)
        peak = (~cont) & (~plat) & (lg < Cref)
        reac = (~cont) & (~plat) & (lg >= Cref)
        p = {"continued_trend": cont.mean(), "plateau": plat.mean(),
             "peak_decline": peak.mean(), "reacceleration": reac.mean()}
        p["any_substantial_change"] = p["plateau"] + p["peak_decline"] + p["reacceleration"]
        # round to 2dp, then force the two identities on the WRITTEN values
        r = {e: round(p[e], 2) for e in EVENTS}
        r["any_substantial_change"] = round(r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
        tp_table[(metric, k)] = (p, r)
        for e in EVENTS:
            tp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            dk, COUNTRY, metric, e, f"+{k+1}",
                            HORIZON_DATES[k].isoformat(), f"{r[e]:.2f}"])
(OUT / "turning_points").mkdir(parents=True, exist_ok=True)
with open(OUT / "turning_points" / "2026-11-03_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability".split(","))
    w.writerows(tp_rows)

# ============================================================================
# 6.  SPILLOVER
# ============================================================================
# (A) zero-count posterior on the all-neighbour weekly hazard
zero_start = LAST_NEIGHBOUR_CASE + dt.timedelta(days=1)
nweeks_cal = (ANCHOR_DATE - LAST_NEIGHBOUR_CASE).days / 7.0
# exposure weighting: each elapsed week counts in proportion to that week's DRC
# confirmed cases relative to the anchor week.
expo = 0.0; d = ANCHOR_DATE
while d - dt.timedelta(days=7) >= zero_start - dt.timedelta(days=1):
    expo += wk(Ci, d) / wk(Ci, ANCHOR_DATE); d -= dt.timedelta(days=7)
tail = (d - zero_start).days + 1
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, ANCHOR_DATE))
EXPO_WEEKS = expo

mu = math.log(PRIOR_MED)
sig = (math.log(PRIOR_HI) - math.log(PRIOR_LO)) / (2 * 1.6449)
gl = RNG.lognormal(mu, sig, 2_000_000)
wgt = np.exp(-EXPO_WEEKS * gl)
LAM_A = float((gl * wgt).sum() / wgt.sum())

LAM_B = PRESENCE_RATE * P_PRESENCE_TO_CONFIRMED * OTHER_NEIGHBOUR_UPLIFT
LAM_ANY_TARGET = W_ZERO_RECORD * LAM_A + (1 - W_ZERO_RECORD) * LAM_B

E_i, S_i, Q_i = {}, {}, {}
for nb, (wts, m, qloc) in CORRIDOR.items():
    e = sum(wts.get(p, 0.0) * PROV_FLOW[p] for p in PROV_FLOW) * m
    E_i[nb] = e
    S_i[nb] = (wts.get("Ituri", 0.0) * PROV_FLOW["Ituri"] * m / e) if e > 0 else 0.0
    Q_i[nb] = qloc
share = {nb: E_i[nb] ** EXPO_POW for nb in E_i}
tot = sum(share.values())
LAM_I = {nb: LAM_ANY_TARGET * share[nb] / tot for nb in share}

M = np.exp(_norm(FRAILTY_SD, N) - 0.5 * FRAILTY_SD ** 2)
fdays = np.arange(1, D1 + 1)
lamI0 = lamI[idx[0]]; lamE0 = lamE[idx[0]]
traj = {}
for nb in CORRIDOR:
    s = S_i[nb]
    tr = np.empty((fdays.size, N))
    for i, d in enumerate(fdays):
        tr[i] = (s * lamI[idx[d]] / lamI0 + (1 - s) * lamE[idx[d]] / lamE0) ** TRAJ_POW
    traj[nb] = tr

H = {}; HL = {}
for nb in CORRIDOR:
    idio = np.exp(_norm(IDIO_SD, N) - 0.5 * IDIO_SD ** 2)
    base = LAM_I[nb] / 7.0 * M * idio
    haz = base[None, :] * traj[nb]
    cum = np.cumsum(haz, axis=0)
    H[nb] = cum
    lag = np.zeros_like(cum)
    lag[LOCAL_LAG_D:] = cum[:-LOCAL_LAG_D]
    HL[nb] = lag * Q_i[nb]
    assert np.all(HL[nb] <= cum + 1e-12)

sp_rows = []
p_imp = {}; p_loc = {}
for k, dk in enumerate(DAYS_FROM_ANCHOR):
    i = dk - 1
    tot_imp = np.zeros(N); tot_loc = np.zeros(N)
    for nb in CORRIDOR:
        p_imp[(nb, k)] = float((1 - np.exp(-H[nb][i])).mean())
        p_loc[(nb, k)] = float((1 - np.exp(-HL[nb][i])).mean())
        tot_imp += H[nb][i]; tot_loc += HL[nb][i]
    p_imp[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_imp)).mean())
    p_loc[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_loc)).mean())

def write_sp():
    names = NEIGHBOURS + ["ANY_NEIGHBOUR"]
    vals = {}
    for ev, src in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for nb in names:
            prev = 0.0
            for k in range(4):
                v = max(src[(nb, k)], prev); prev = v
                vals[(ev, nb, k)] = round(v, 3)
        # local <= imported, and the ANY bounds, on the WRITTEN (rounded) values
    for nb in names:
        for k in range(4):
            if vals[("local_transmission", nb, k)] > vals[("imported_case", nb, k)]:
                vals[("local_transmission", nb, k)] = vals[("imported_case", nb, k)]
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            indiv = [vals[(ev, nb, k)] for nb in NEIGHBOURS]
            lo, hi = max(indiv), min(1.0, sum(indiv))
            v = vals[(ev, "ANY_NEIGHBOUR", k)]
            vals[(ev, "ANY_NEIGHBOUR", k)] = round(min(max(v, lo), hi), 3)
    # re-impose monotonicity on ANY after clipping
    for ev in ("imported_case", "local_transmission"):
        prev = 0.0
        for k in range(4):
            vals[(ev, "ANY_NEIGHBOUR", k)] = max(vals[(ev, "ANY_NEIGHBOUR", k)], prev)
            prev = vals[(ev, "ANY_NEIGHBOUR", k)]
    rows = []
    for nb in names:
        for ev in ("imported_case", "local_transmission"):
            for k in range(4):
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             DAYS_FROM_ANCHOR[k], COUNTRY, nb, ev, f"+{k+1}",
                             HORIZON_DATES[k].isoformat(), f"{vals[(ev, nb, k)]:.3f}"])
    return rows, vals

sp_rows, sp_vals = write_sp()
(OUT / "spread").mkdir(parents=True, exist_ok=True)
with open(OUT / "spread" / "2026-11-03_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability".split(","))
    w.writerows(sp_rows)

# ============================================================================
# 7.  UNDERREPORTING  (present-state nowcast)
# ============================================================================
def logitn(med, s, n):
    l = math.log(med / (1 - med))
    return 1.0 / (1.0 + np.exp(-(l + RNG.normal(0.0, s, n))))

cfr_true = logitn(CFR_TRUE_MED, CFR_TRUE_SIG, N_UR)
rho_D = logitn(RHO_D_MED, RHO_D_SIG, N_UR)
cfr_obs = CFR_OBS * np.exp(RNG.normal(0.0, CFR_OBS_CV, N_UR))
rho_C = np.clip(rho_D * cfr_true / cfr_obs, 0.02, 1.0)

ur_rows = []
for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
    qr = np.percentile(rr, QLEVELS)
    rows = {
        "reporting_rate":      [f"{v:.3f}" for v in qr],
        "underreporting_rate": [f"{1.0 - v:.3f}" for v in qr[::-1]],
        "underreporting_factor": [f"{1.0 / v:.2f}" for v in qr[::-1]],
    }
    for qty in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
        ur_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                        COUNTRY, metric, qty] + rows[qty])
(OUT / "underreporting").mkdir(parents=True, exist_ok=True)
with open(OUT / "underreporting" / "2026-11-03_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","))
    w.writerows(ur_rows)
RHO_C_MED = float(np.percentile(rho_C, 50)); RHO_D_MED_SIM = float(np.percentile(rho_D, 50))

# ============================================================================
# 8.  LATE REPORTING  (recent-week backfill, cohort 2026-10-26..2026-11-01)
# ============================================================================
from math import lgamma
def gamma_cdf(x, mean, sd):
    """regularised lower incomplete gamma, vectorised over x (scalar shape/scale)."""
    k = (mean / sd) ** 2; th = sd ** 2 / mean
    z = np.asarray(x, float) / th
    out = np.zeros_like(z)
    pos = z > 0
    if not np.any(pos):
        return out
    zz = z[pos]
    # lower-incomplete-gamma series P(k,z) = z^k e^-z / Gamma(k+1) * sum_n z^n/((k+1)...(k+n))
    term = np.ones_like(zz) / k
    s = term.copy()
    for n in range(1, 2000):
        term = term * zz / (k + n)
        s = s + term
        if term.size == 0 or np.max(term) < 1e-15:
            break
    out[pos] = s * np.exp(-zz + k * np.log(zz) - lgamma(k))
    return np.clip(out, 0.0, 1.0)

def cohort_fracs(n, pm_share, m1, s1, m2, s2, admin_share, scen_sig):
    """Return (u0, late[4], still[4]) arrays of length n, exact per scenario."""
    mult = np.exp(RNG.normal(0.0, scen_sig, n))
    drag = np.where(RNG.random(n) < P_DRAG, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)
    mult = mult * drag
    R = np.zeros((5, n))          # R[j] = share reported by day index 6 + 7j
    for j in range(5):
        acc = np.zeros(n)
        for dday in range(7):      # onset on cohort day 0..6
            avail = (6 - dday) + 7 * j
            if avail < 0:
                continue
            a = gamma_cdf(avail / mult, m1, s1)
            b = gamma_cdf(avail / mult, m2, s2)
            c = gamma_cdf(avail / mult, ADMIN_MEAN, ADMIN_SD)
            main = pm_share * a + (1 - pm_share) * b
            acc += (1 - admin_share) * main + admin_share * c
        R[j] = acc / 7.0
    u0 = 1.0 - R[0]
    late = np.stack([R[j + 1] - R[j] for j in range(4)])
    still = np.stack([1.0 - R[j + 1] for j in range(4)])
    # identities, exactly, on every scenario
    assert np.max(np.abs(u0 - (late.sum(0) + still[3]))) < 1e-9
    for k in range(4):
        assert np.max(np.abs(still[k] - (u0 - late[:k + 1].sum(0)))) < 1e-9
    return u0, late, still

lr_rows = []
lr_med = {}
for metric, pm, m1, s1, m2, s2, adm, ssig in (
        ("cases", PM_SHARE_C, CASE_PM_MEAN, CASE_PM_SD, CASE_FAST_MEAN, CASE_FAST_SD,
         ADMIN_SHARE_C, SCEN_SIG_C),
        ("deaths", COMM_SHARE_D, DEATH_COMM_MEAN, DEATH_COMM_SD, DEATH_TC_MEAN, DEATH_TC_SD,
         ADMIN_SHARE_D, SCEN_SIG_D)):
    u0, late, still = cohort_fracs(N_LR, pm, m1, s1, m2, s2, adm, ssig)
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
            CURRENT_WEEK_ENDING.isoformat(), COUNTRY, metric]
    qq = np.percentile(u0, QLEVELS)
    lr_rows.append(base + ["unreported_this_week", "0", CURRENT_WEEK_ENDING.isoformat()]
                   + [f"{v:.3f}" for v in qq])
    lr_med[(metric, "u0")] = float(np.percentile(u0, 50))
    for k in range(4):
        hw = (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * (k + 1))).isoformat()
        qq = np.percentile(late[k], QLEVELS)
        lr_rows.append(base + ["late_report_fraction", f"+{k+1}", hw]
                       + [f"{v:.3f}" for v in qq])
        lr_med[(metric, "late", k)] = float(np.percentile(late[k], 50))
    for k in range(4):
        hw = (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * (k + 1))).isoformat()
        qq = np.percentile(still[k], QLEVELS)
        lr_rows.append(base + ["still_unreported_fraction", f"+{k+1}", hw]
                       + [f"{v:.3f}" for v in qq])
        lr_med[(metric, "still", k)] = float(np.percentile(still[k], 50))
(OUT / "future_underreporting").mkdir(parents=True, exist_ok=True)
with open(OUT / "future_underreporting" / "2026-11-03_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
                "horizon,horizon_week_ending," + ",".join(QCOLS)).split(","))
    w.writerows(lr_rows)

# ============================================================================
# 9.  DIAGNOSTIC PRINT-OUT  (everything the reasoning file quotes)
# ============================================================================
print("FRAME")
print(" forecast_date", FORECAST_DATE, " anchor_date", ANCHOR_DATE,
      " anchor", ANCHOR_C, "/", ANCHOR_D)
print(" days_from_anchor", DAYS_FROM_ANCHOR, " block_len", BLOCK_LEN,
      " current_week_ending", CURRENT_WEEK_ENDING)
print()
print("LEVEL  cases %.1f/wk (%.2f/day)  deaths %.1f/wk  RHO0 %.4f" %
      (LEVEL_FIT_C, LEVEL_FIT_C / 7, LEVEL_FIT_D, RHO0))
print("COMPONENTS  Ituri %.1f/wk  extension %.1f/wk   (fits: I4 %.1f sl %+.4f, I5 %.1f sl %+.4f;"
      " E4 %.1f sl %+.4f, E5 %.1f sl %+.4f)" %
      (LVL_I, LVL_E, endI4, slI4, endI5, slI5, endE4, slE4, endE5, slE5))
r0_nat = (LVL_I * R_I_MU + LVL_E * R_E_MU) / (LVL_I + LVL_E)
k_gi = (15.3 / 9.3) ** 2; th_gi = 9.3 ** 2 / 15.3
print("r0_national %+.5f/wk   Rt proxy %.3f   r_inf %+.3f (Rt %.3f)" %
      (r0_nat, (1 + r0_nat / 7 * th_gi) ** k_gi, R_INF_MU,
       (1 + R_INF_MU / 7 * th_gi) ** k_gi))
print()
print("NUMBERS medians")
for k in range(4):
    print("  +%d %s  block %dd  new cases %5d [%5d,%5d]  new deaths %4d [%4d,%4d]"
          "  cum cases %6d  cum deaths %6d" %
          (k + 1, HORIZON_DATES[k], BLOCK_LEN[k],
           round(np.percentile(newC[k], 50)), round(np.percentile(newC[k], 5)),
           round(np.percentile(newC[k], 95)),
           round(np.percentile(newD[k], 50)), round(np.percentile(newD[k], 5)),
           round(np.percentile(newD[k], 95)),
           round(np.percentile(cumC[k], 50)), round(np.percentile(cumD[k], 50))))
print(" 90%% width new cases  ", [int(round(np.percentile(newC[k], 95) - np.percentile(newC[k], 5))) for k in range(4)],
      " per day", [round((np.percentile(newC[k], 95) - np.percentile(newC[k], 5)) / BLOCK_LEN[k], 1) for k in range(4)])
print(" 90%% width new deaths ", [int(round(np.percentile(newD[k], 95) - np.percentile(newD[k], 5))) for k in range(4)],
      " per day", [round((np.percentile(newD[k], 95) - np.percentile(newD[k], 5)) / BLOCK_LEN[k], 1) for k in range(4)])
print(" 90%% width new deaths EXCLUDING the harmonisation branch",
      [int(round(np.percentile(newD_nh[k], 95) - np.percentile(newD_nh[k], 5))) for k in range(4)],
      " medians", [int(round(np.percentile(newD_nh[k], 50))) for k in range(4)])
print(" cumulative deaths medians EXCLUDING the harmonisation branch",
      [int(round(np.percentile(ANCHOR_D + np.cumsum(newD_nh, axis=0)[k], 50))) for k in range(4)])
print(" median latent daily case intensity at block midpoints",
      [round(float(np.percentile(lamC[idx[d]], 50)), 2) for d in (4, 12, 19, 26)])
print(" P(harmonisation step inside the window) = %.3f ; mean size %.0f" %
      (P_HARM, HARM_STEP * (HARM_FRAC_LO + HARM_FRAC_HI) / 2))
print()
print("TURNING POINTS (written)")
for metric in ("cases", "deaths"):
    for k in range(4):
        p, r = tp_table[(metric, k)]
        print("  %-6s +%d  cont %.2f  any %.2f  plat %.2f  peak %.2f  reac %.2f"
              % (metric, k + 1, r["continued_trend"], r["any_substantial_change"],
                 r["plateau"], r["peak_decline"], r["reacceleration"]))
print("  mean C_ref cases %+.5f  deaths %+.5f  TP_DELTA %.3f"
      % (C_ref_cases.mean(), C_ref_deaths.mean(), TP_DELTA))
print()
print("SPILLOVER")
print("  zero record: last neighbour case %s -> anchor = %.1f calendar weeks,"
      " %.2f anchor-equivalent (exposure-weighted) weeks"
      % (LAST_NEIGHBOUR_CASE, nweeks_cal, EXPO_WEEKS))
print("  lambda_A (zero-count posterior) %.4f/wk ; lambda_B (export channel) %.4f/wk ;"
      " blended %.4f/wk" % (LAM_A, LAM_B, LAM_ANY_TARGET))
print("  %-26s %8s %8s %7s %8s %6s" % ("neighbour", "E_i", "share", "lam_i", "Ituri s", "q"))
for nb in sorted(E_i, key=lambda x: -E_i[x]):
    print("  %-26s %8.1f %8.3f %7.4f %8.2f %6.2f"
          % (nb, E_i[nb], share[nb] / tot, LAM_I[nb], S_i[nb], Q_i[nb]))
for ev in ("imported_case", "local_transmission"):
    print("  %s:" % ev)
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        print("    %-26s " % nb + "  ".join("%.3f" % sp_vals[(ev, nb, k)] for k in range(4)))
print()
print("UNDERREPORTING  rho_C median %.3f  rho_D median %.3f  implied CFR_true %.3f"
      % (RHO_C_MED, RHO_D_MED_SIM, CFR_OBS * RHO_C_MED / RHO_D_MED_SIM))
print()
print("LATE REPORTING medians")
for metric in ("cases", "deaths"):
    print("  %-6s u0 %.3f | late %s | still %s" %
          (metric, lr_med[(metric, "u0")],
           " ".join("%.3f" % lr_med[(metric, "late", k)] for k in range(4)),
           " ".join("%.3f" % lr_med[(metric, "still", k)] for k in range(4))))
    s = sum(lr_med[(metric, "late", k)] for k in range(4)) + lr_med[(metric, "still", 3)]
    print("         median identity check: sum late + still_+4 = %.3f  vs u0 %.3f"
          % (s, lr_med[(metric, "u0")]))
print()
print("COHERENCE: implied share of the cohort's TRUE cases/deaths reported by +k")
for metric, rr in (("cases", RHO_C_MED), ("deaths", RHO_D_MED_SIM)):
    print("  %-6s " % metric + "  ".join(
        "%.3f" % (rr * (1 - lr_med[(metric, "still", k)])) for k in range(4))
        + "   (3.4 reporting_rate %.3f)" % rr)
print()
print("SCORING the 2026-10-27 run at its +1 (2026-11-01, 8-day block)")
obs_c = C[dt.date(2026, 10, 31)] - C[dt.date(2026, 10, 24)]
obs_d = D[dt.date(2026, 10, 31)] - D[dt.date(2026, 10, 24)]
prev = {r["metric"] + "|" + r["type"] + "|" + r["horizon"]: r
        for r in csv.DictReader(open(OUT / "numbers" / "2026-10-27_full.csv"))}
for metric, obs in (("cases", obs_c), ("deaths", obs_d)):
    row = prev[metric + "|new|+1"]
    grid = [float(row[c]) for c in QCOLS]
    eq = obs * 8 / 7
    pct = float(np.interp(eq, grid, QLEVELS))
    print("  %-6s observed 7 of 8 days %4d -> 8-day equivalent %6.1f ; prev median %s"
          " -> percentile reached %.1f" % (metric, obs, eq, row["median"], pct))
print()
print("WROTE 5 CSVs under", OUT)
