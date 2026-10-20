#!/usr/bin/env python3
"""
COMBINED (all-target) BDBV forecast set for DR Congo, run date 2026-10-20.

Writes the five CSVs under forecasts/all/:
    numbers/2026-10-20_full.csv                16 rows
    turning_points/2026-10-20_full.csv         40 rows
    spread/2026-10-20_full.csv                 80 rows
    underreporting/2026-10-20_full.csv          6 rows
    future_underreporting/2026-10-20_full.csv  18 rows

ONE shared frame.  Numbers and Turning points come from the SAME simulated paths; Spillover is
driven by those same paths through a border-exposure index; Underreporting and Late reporting
partition the missing reports (never-arriving vs merely-delayed).

Deterministic: numpy seed 20261020.  Every judgement call is a NAMED PARAMETER below, and every
measured input is printed by 2026-10-20_diagnostics.py with its in-repo provenance.
"""
import csv, math, os, datetime as dt
import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
D = lambda s: dt.date.fromisoformat(s)
RNG = np.random.default_rng(20261020)

# =============================================================================================
# 0.  SHARED FRAME   (derived once; identical in every CSV that carries these columns)
# =============================================================================================
FORECAST_DATE = D("2026-10-20")          # pipeline runtime contract (current UTC date, Tuesday)
CUTOFF        = "2026-10-20T00:00Z"      # pipeline runtime contract
COUNTRY       = "DRC"

cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))

ANCHOR_DATE = max(max(cases), max(deaths))      # latest date the series reports either metric
C0, DD0 = cases[ANCHOR_DATE], deaths[ANCHOR_DATE]
assert ANCHOR_DATE == D("2026-10-18") and (C0, DD0) == (9552, 4602)

HZ = []                                          # first four Sundays strictly after forecast_date
d = FORECAST_DATE + dt.timedelta(days=1)
while len(HZ) < 4:
    if d.weekday() == 6:
        HZ.append(d)
    d += dt.timedelta(days=1)
assert HZ == [D("2026-10-25"), D("2026-11-01"), D("2026-11-08"), D("2026-11-15")]
DFA = [(h - ANCHOR_DATE).days for h in HZ]
assert DFA == [7, 14, 21, 28]                    # every horizon is an exact 7-day step this week
HLAB = ["+1", "+2", "+3", "+4"]

CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == D("2026-10-18") == ANCHOR_DATE
HWE = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in (1, 2, 3, 4)]
assert HWE == HZ

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

QNAMES = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

# =============================================================================================
# 1.  MEASURED INPUTS   (every number here is printed by 2026-10-20_diagnostics.py)
# =============================================================================================
WEEK_CASES  = [475.0, 383.0, 487.0, 463.0, 486.0]      # weeks ending 09-20 .. 10-18
WEEK_DEATHS = [222.0, 192.0, 224.0, 233.0, 221.0]
WEEK_ITURI  = [235.0, 261.0, 245.0, 266.0]             # weeks ending 09-27 .. 10-18
WEEK_EXT    = [148.0, 226.0, 218.0, 220.0]

LEVEL_FIT_C   = 479.1     # 5-week log-linear fit, cases, at the anchor week
LEVEL_FIT_D   = 226.1     # 5-week log-linear fit, deaths, at the anchor week
SLOPE_FIT_C   = 0.02355   # per week
SLOPE_FIT_D   = 0.01845
RESID_SD_C    = 0.1082    # weekly log residual sd about that fit (df 3)
RESID_SD_D    = 0.0783

COMM_DEATHS_WK, CTE_DEATHS_WK = 135.0, 86.0            # anchor week, post-mortem swab vs in-CTE
COMM_SHARE_WK   = COMM_DEATHS_WK / (COMM_DEATHS_WK + CTE_DEATHS_WK)      # 0.6109
COMM_SHARE_14   = 292.0 / 454.0                                           # 0.6432
POSTMORTEM_SHARE_CASES = COMM_DEATHS_WK / WEEK_CASES[-1]                  # 0.2778

CFR_OBS_CUM, CFR_OBS_28, CFR_OBS_28L7 = 0.4818, 0.4783, 0.4812
LAB_WK = (3147, 485, 0.1541)        # anchor week: samples, positives, positivity
LAB_PW = (2916, 463, 0.1588)        # previous week

# 4-week average weekly cases by province; the named provinces are rescaled so that they sum to
# the extension total (the 2026-10-03 residual has no province attribution in the sitrep text).
P4_NAMED = dict(NorthKivu=155.00, HautUele=24.75, Tshopo=8.25, BasUele=1.50, Ubangi=0.75)
P4_ITURI, P4_TOTAL = 251.75, 454.75
_scale = (P4_TOTAL - P4_ITURI) / sum(P4_NAMED.values())
P4 = {k: v * _scale for k, v in P4_NAMED.items()}
P4["Ituri"] = P4_ITURI

# generation interval (WHO Ebola Response Team, NEJM 2014;371:1481-95) -> Rt from r, for reporting
GI_MEAN, GI_SD = 15.3, 9.3
GI_A, GI_B = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2
Rt = lambda r: (1.0 + r / GI_B) ** GI_A if 1.0 + r / GI_B > 0 else float("nan")

# =============================================================================================
# 2.  NAMED PARAMETERS OF THE LATENT WEEKLY MODEL   (Numbers + Turning points)
# =============================================================================================
NDRAW = 300_000

# --- level at the anchor week ---------------------------------------------------------------
# components fitted separately over their four observed weeks, then rescaled so that the two
# sum to the (more robust) five-week national fit LEVEL_FIT_C.
def _loglin(ys):
    n = len(ys); xb = (n - 1) / 2.0
    ly = [math.log(y) for y in ys]; yb = sum(ly) / n
    s = sum((i - xb) * (v - yb) for i, v in enumerate(ly)) / sum((i - xb) ** 2 for i in range(n))
    return math.exp(yb + (n - 1 - xb) * s), s
_i_fit, _i_slope = _loglin(WEEK_ITURI)          # 263.2, +0.0309/week
_e_fit, _e_slope = _loglin(WEEK_EXT)            # 238.0, +0.1153/week  (driven by the 09-27 dip)
_k = LEVEL_FIT_C / (_i_fit + _e_fit)
I0_MU, E0_MU = _i_fit * _k, _e_fit * _k         # 251.6, 227.5
L0_SD = 0.045            # log sd on the anchor-week level (5 weekly points, residual sd 0.108)

# --- growth at the anchor (per week, log scale) ----------------------------------------------
# Ituri reads: 4-week slope +0.0309, 3-week slope +0.0095, 7-on-7 +0.0822  -> central +0.025
R_I_MU, R_I_SD = +0.025, 0.050
# extension reads: 4-week slope +0.1153 (dip-driven), 3-week slope -0.0131, 7-on-7 +0.0092
R_E_MU, R_E_SD = +0.010, 0.055
R_CLIP = 0.16            # |r| cap per week on the anchor rate

# --- the rate the two components relax toward ------------------------------------------------
# National sample throughput rose 416.6 -> 449.6/day (+7.9%) while positivity fell 15.88% ->
# 15.41% (-3.0%).  Reported cases = samples x positivity: throughput growth cannot persist
# (laboratory capacity), so the long-run reported drift is taken from the positivity trend,
# and is corroborated by the 28-on-28 level ratio (-0.0417/week) and the 8-week slope (-0.0273).
R_INF_MU, R_INF_SD = -0.030, 0.040
R_INF_CLIP = 0.10
PHI_LO, PHI_HI = 0.55, 0.85       # weekly AR relaxation of r toward r_inf
SIG_R = 0.035                     # process noise on the weekly drift

# --- change point -----------------------------------------------------------------------------
# A smooth AR relaxation alone cannot produce the step changes this outbreak has shown (the
# step down from ~580/week in early September, the 2026-09-21..27 dip, North Kivu's rise from
# 116 to ~180 cases/week in late September).  Three named branches, each a sustained additive
# shift to the weekly drift of one or both components from a randomly timed week onward.
P_CHANGE = 0.40
CP_W_LO, CP_W_HI = 0.3, 3.5       # week index at which the shift starts
BRANCHES = [   # name, share of P_CHANGE, d_Ituri, d_extension
    ("control_consolidates", 0.45, -0.055, -0.055),   # follow-up and SDB performance recover
    ("extension_escalation", 0.33, +0.010, +0.075),   # North Kivu / Haut-Uele / new provinces
    ("ituri_rebound",        0.22, +0.080, +0.010),   # Bunia follow-up at 26% lets chains run
]
assert abs(sum(b[1] for b in BRANCHES) - 1.0) < 1e-12

# --- deaths ----------------------------------------------------------------------------------
# 61.1% of the anchor week's confirmed deaths were community deaths confirmed by post-mortem
# swab, i.e. the death IS the detection event and moves with the case flow of the SAME week;
# the rest are in-centre deaths, which follow the case flow of the PREVIOUS week.
W_SAME   = 0.63                   # between the anchor week 0.6109 and the 14-day 0.6432
RHO0     = LEVEL_FIT_D / LEVEL_FIT_C                      # 0.4720 reported deaths per case
RHO_DRIFT_MU, RHO_DRIFT_SD = -0.008, 0.012                # per week, log scale
# ratio history 0.573 -> 0.455 over ten weeks (-0.018/week) but flat over the last five

# --- reporting noise --------------------------------------------------------------------------
SIG_OBS_C = 0.105        # weekly log observation noise, cases (persistence errors sd 0.153;
SIG_OBS_D = 0.058        # a trend-aware model keeps part of that) / deaths, given the case flow
# PERSISTENT reporting-intensity drift: the testing frame and the completeness of the pillars
# move week to week and the moves stick (throughput 371 -> 417 -> 450 samples/day over three
# weeks; contact follow-up 79.1 -> 80.0 -> 76.9% in three days; bodies swabbed 82.3% -> 76.1%).
# This sits INSIDE the latent reported flow, so a sustained ascertainment shift can change the
# turning-point regime, while one noisy week cannot.
ASC_SIG   = 0.020        # shared weekly random-walk sd on reported ascertainment
ASC_D_SIG = 0.015        # extra, death-specific (post-mortem swab coverage)
IMMATURITY = [0.010, 0.030, 0.050, 0.070]   # extra log sd at +1..+4 (horizon-date report risk)
P_DEFER, DEFER_LO, DEFER_HI = 0.12, 0.04, 0.20   # a week's reports slipping into the next week
P_DUMP,  DUMP_LO,  DUMP_HI  = 0.055, 0.10, 0.55  # a harmonisation backlog landing in one week

# --- turning-point classification ---------------------------------------------------------------
TP_DELTA = 0.045         # "decisive turn": +/-4.5 % per week beyond the reference

# --- underreporting (present-state nowcast) -------------------------------------------------------
# rho_C is DERIVED from rho_D and the true CFR:  CFR_obs = CFR_true * rho_D / rho_C.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.405, 0.255    # logit-normal; BDBV history 0.25-0.40, poor access
RHO_D_MED,    RHO_D_SIG    = 0.652, 0.470    # logit-normal; deaths ever confirmed / true deaths
CFR_OBS_CV = 0.025                            # uncertainty on the observed confirmed-case CFR

# --- late reporting (recoverable delay only) ---------------------------------------------------
LR_NSCEN = 120_000
ADMIN_W, ADMIN_MEAN, ADMIN_SD = 0.07, 14.0, 9.0     # zone/administrative reporting-gap arm
C_ALIVE_MEAN, C_ALIVE_SD = 4.2, 3.0    # onset -> confirmed report, living case
C_DEAD_MEAN,  C_DEAD_SD  = 10.5, 4.5   # onset -> death -> post-mortem swab -> report
D_CTE_MEAN,   D_CTE_SD   = 0.6, 0.8    # death in a treatment centre -> report
D_COMM_MEAN,  D_COMM_SD  = 2.9, 2.6    # community death -> swab -> report
LR_SIGMA_C, LR_SIGMA_D = 0.33, 0.35    # scenario-level multiplicative spread on the mean delay
LR_P_LUMP, LR_LUMP_LO, LR_LUMP_HI = 0.19, 0.25, 0.90   # a dragged-backlog scenario

# --- spillover ----------------------------------------------------------------------------------
# Weekly importation hazards for the ANCHOR week, then scaled by the simulated DRC trajectory.
# Calibration: ZERO confirmed BDBV cases in any land neighbour over the 17 complete weeks
# 2026-06-22..2026-10-18 (17.50 anchor-equivalent exposure weeks).  A lognormal prior on the
# all-neighbour weekly hazard with median 0.10 and 90% CI [0.02, 0.40] (WHO's "high" risk for
# bordering countries) updated by exp(-17.5*lambda) gives a posterior centred near 0.055-0.060.
LAM_ANY_TARGET = 0.058        # all-neighbour weekly importation hazard at the anchor week
LAM_SIG = 0.55                # posterior log sd, carried as a SHARED frailty across neighbours
EXPO_ETA = 0.90               # elasticity of the hazard to the DRC trajectory over the window
EXPO_POW = 0.75               # flattening of the cross-neighbour allocation: corridor-model
                              # uncertainty means the allocation should be less concentrated
                              # than the reported case counts alone imply
UNDETECTED_FLOOR = 3.0        # cases/week added to every AFFECTED province's reported flow:
                              # a province with 0-2 reported cases/week (Bas-Uele, the Ubangis)
                              # still has live chains that its weak surveillance does not see
# per-neighbour exposure weights w[neighbour][province]
EXPO_W = {
    "Uganda":                   dict(Ituri=0.60, NorthKivu=0.75, HautUele=0.25, Tshopo=0.05),
    "South Sudan":              dict(Ituri=0.25, HautUele=0.65, BasUele=0.35, Tshopo=0.02),
    "Central African Republic": dict(HautUele=0.10, BasUele=0.60, Ubangi=0.85, Tshopo=0.03),
    "Rwanda":                   dict(Ituri=0.03, NorthKivu=0.10),
    "Republic of the Congo":    dict(Ubangi=0.45, Tshopo=0.10),
    "Burundi":                  dict(NorthKivu=0.05),
    "Tanzania":                 dict(NorthKivu=0.02),
    "Zambia":                   dict(NorthKivu=0.010),
    "Angola":                   dict(Ituri=0.002, NorthKivu=0.002),
}
# detection-and-connectivity multiplier: formal-crossing volume, health-care-seeking corridors
# and the probability that an arriving infection is actually confirmed in that country.
EXPO_MULT = {"Uganda": 1.00, "South Sudan": 0.85, "Central African Republic": 0.95,
             "Rwanda": 0.75, "Republic of the Congo": 0.85, "Burundi": 0.70,
             "Tanzania": 0.60, "Zambia": 0.55, "Angola": 0.55}
# P(an importation produces at least one CONFIRMED locally acquired case)
Q_LOCAL = {"Uganda": 0.36, "South Sudan": 0.45, "Central African Republic": 0.45,
           "Rwanda": 0.18, "Republic of the Congo": 0.35, "Burundi": 0.35,
           "Tanzania": 0.30, "Zambia": 0.25, "Angola": 0.25}
LOCAL_LAG_W = 1.6             # weeks from importation to a confirmed local case (incubation +
                              # onset + confirmation; Uganda May 2026: index 11 May, first
                              # secondary cases confirmed in the 48 h to 29 May)

# =============================================================================================
# 3.  SIMULATE THE LATENT WEEKLY PATHS
# =============================================================================================
N = NDRAW
tnorm = lambda mu, sd, lo, hi: np.clip(RNG.normal(mu, sd, N), lo, hi)

I0 = I0_MU * np.exp(RNG.normal(0.0, L0_SD, N))
E0 = E0_MU * np.exp(RNG.normal(0.0, L0_SD, N))
rI = tnorm(R_I_MU, R_I_SD, -R_CLIP, R_CLIP)
rE = tnorm(R_E_MU, R_E_SD, -R_CLIP, R_CLIP)
rinf = tnorm(R_INF_MU, R_INF_SD, -R_INF_CLIP, R_INF_CLIP)
phi = RNG.uniform(PHI_LO, PHI_HI, N)

L0 = I0 + E0                                   # latent weekly case flow at the anchor week
r0 = (I0 * rI + E0 * rE) / L0                  # national anchor growth, per draw

# change-point branch assignment
u_br = RNG.random(N)
cp_week = RNG.uniform(CP_W_LO, CP_W_HI, N)
dI = np.zeros(N); dE = np.zeros(N)
acc = 0.0
for name, share, di, de in BRANCHES:
    sel = (u_br >= acc * P_CHANGE) & (u_br < (acc + share) * P_CHANGE)
    dI[sel], dE[sel] = di, de
    acc += share
has_cp = u_br < P_CHANGE

Ik = np.empty((N, 4)); Ek = np.empty((N, 4))
rIk, rEk = rI.copy(), rE.copy()
Ic, Ec = I0.copy(), E0.copy()
for k in range(4):
    eps = RNG.normal(0.0, SIG_R, N)
    rIk = phi * rIk + (1 - phi) * rinf + eps
    rEk = phi * rEk + (1 - phi) * rinf + eps * 0.7 + RNG.normal(0.0, SIG_R * 0.714, N)
    # the branch shift ramps in over the week it starts and is then sustained
    frac_on = np.clip((k + 1) - cp_week, 0.0, 1.0) * has_cp
    Ic = Ic * np.exp(rIk + dI * frac_on); Ec = Ec * np.exp(rEk + dE * frac_on)
    Ik[:, k], Ek[:, k] = Ic, Ec
# persistent reporting-intensity random walk (shared by both metrics)
ASC = np.cumsum(RNG.normal(0.0, ASC_SIG, (N, 4)), axis=1)
Ik *= np.exp(ASC); Ek *= np.exp(ASC)
LAT = Ik + Ek                                  # latent weekly REPORTED case flow at +1..+4

# --- deaths: lagged mixture of the case flow, times a slowly drifting ratio -------------------
rho_drift = RNG.normal(RHO_DRIFT_MU, RHO_DRIFT_SD, N)
ASC_D = np.cumsum(RNG.normal(0.0, ASC_D_SIG, (N, 4)), axis=1)     # swab-coverage drift
LATD = np.empty((N, 4))
for k in range(4):
    prev = L0 if k == 0 else LAT[:, k - 1]
    LATD[:, k] = (RHO0 * np.exp(rho_drift * (k + 1) + ASC_D[:, k])
                  * (W_SAME * LAT[:, k] + (1 - W_SAME) * prev))
LATD0 = RHO0 * (W_SAME * L0 + (1 - W_SAME) * L0 / np.exp(r0))     # anchor-week death flow
LATD_M1 = RHO0 * np.exp(-rho_drift) * (W_SAME * L0 / np.exp(r0)
                                       + (1 - W_SAME) * L0 / np.exp(2 * r0))

# --- observation layer: noise, deferral between weeks, backlog dumps ---------------------------
base_c = LAT * np.exp(RNG.normal(0.0, SIG_OBS_C, (N, 4))
                      + RNG.normal(0.0, 1.0, (N, 4)) * np.array(IMMATURITY))
base_d = LATD * np.exp(RNG.normal(0.0, SIG_OBS_D, (N, 4))
                       + RNG.normal(0.0, 1.0, (N, 4)) * np.array(IMMATURITY) * 0.7)

defer = np.where(RNG.random((N, 4)) < P_DEFER, RNG.uniform(DEFER_LO, DEFER_HI, (N, 4)), 0.0)
dump_c = np.where(RNG.random((N, 4)) < P_DUMP, RNG.uniform(DUMP_LO, DUMP_HI, (N, 4)), 0.0)

new_c = np.empty((N, 4)); new_d = np.empty((N, 4))
# the ANCHOR week can itself have deferred reports into the +1 window; the anchor's observed
# 486/221 are already net of that deferral, so the carry-in is an addition, not a transfer.
defer0 = np.where(RNG.random(N) < P_DEFER, RNG.uniform(DEFER_LO, DEFER_HI, N), 0.0)
carry_c = defer0 * L0
carry_d = defer0 * LATD0
for k in range(4):
    kept_c = base_c[:, k] * (1 - defer[:, k]); held_c = base_c[:, k] * defer[:, k]
    kept_d = base_d[:, k] * (1 - defer[:, k]); held_d = base_d[:, k] * defer[:, k]
    new_c[:, k] = kept_c + carry_c + dump_c[:, k] * base_c[:, k]
    new_d[:, k] = kept_d + carry_d + dump_c[:, k] * base_d[:, k] * 0.55
    carry_c, carry_d = held_c, held_d

new_c = np.rint(np.maximum(new_c, 0.0))
new_d = np.rint(np.maximum(new_d, 0.0))
cum_c = C0 + np.cumsum(new_c, axis=1)
cum_d = DD0 + np.cumsum(new_d, axis=1)

qrow = lambda a: [int(round(v)) for v in np.quantile(a, QP)]

# =============================================================================================
# 4.  NUMBERS
# =============================================================================================
NUM_HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
           "horizon","horizon_date"] + QNAMES
os.makedirs(f"{OUT}/numbers", exist_ok=True)
with open(f"{OUT}/numbers/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(NUM_HDR)
    for k in range(4):
        for metric, nv, cv in (("cases", new_c[:, k], cum_c[:, k]),
                               ("deaths", new_d[:, k], cum_d[:, k])):
            for typ, arr in (("new", nv), ("cumulative", cv)):
                w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, metric, typ,
                            HLAB[k], HZ[k]] + qrow(arr))
# the +1 identity holds exactly at every quantile because cum = anchor + new on every path
for a0, nv, cv in ((C0, new_c[:, 0], cum_c[:, 0]), (DD0, new_d[:, 0], cum_d[:, 0])):
    assert [a0 + q for q in qrow(nv)] == qrow(cv)

# =============================================================================================
# 5.  TURNING POINTS   (same paths; classified on each metric's OWN latent flow)
# =============================================================================================
# Net change at the endpoint of +k vs now, expressed as the geometric-mean weekly log change
# lg = ln(flow_k / flow_0) / k, against TWO references: the path's own current regime C = r_0,
# and an exact plateau P = 0.
#   continued_trend : |lg - C| <= TP_DELTA                      (the current regime persists)
#   plateau         : otherwise and |lg| <= TP_DELTA            (net near-zero, but a change)
#   reacceleration  : otherwise and lg > C                      (decisive net upward turn)
#   peak_decline    : otherwise and lg < C                      (decisive net downward turn)
# continued_trend takes precedence over plateau because this week the current regime is itself
# close to flat (r_0 ~ +1.8 %/week): a net-zero endpoint is then the SAME event as the current
# regime persisting, and calling it a "substantial change" would be wrong.  The 2026-10-13 run
# used a nearest-reference rule, which degenerates when C is near 0; see the reasoning file.
def classify(lg, C):
    near_cur = np.abs(lg - C) <= TP_DELTA
    near_zero = np.abs(lg) <= TP_DELTA
    cont = near_cur
    plat = (~near_cur) & near_zero
    rest = (~near_cur) & (~near_zero)
    reacc = rest & (lg > C)
    peak = rest & (lg < C)
    return cont, plat, peak, reacc

tp_rows, TP = [], {}
for metric in ("cases", "deaths"):
    if metric == "cases":
        flow0, flow_k, C = L0, LAT, r0
    else:
        flow0, flow_k = LATD0, LATD
        C = np.log(LATD0 / LATD_M1)
    for k in range(4):
        lg = np.log(flow_k[:, k] / flow0) / (k + 1)
        cont, plat, peak, reacc = classify(lg, C)
        p = dict(continued_trend=cont.mean(), plateau=plat.mean(),
                 peak_decline=peak.mean(), reacceleration=reacc.mean())
        rp = {kk: round(v, 2) for kk, v in p.items()}
        drift = round(1.0 - sum(rp.values()), 2)
        if abs(drift) >= 0.005:
            rp[max(rp, key=lambda kk: p[kk])] = round(rp[max(rp, key=lambda kk: p[kk])] + drift, 2)
        rp["any_substantial_change"] = round(rp["plateau"] + rp["peak_decline"]
                                             + rp["reacceleration"], 2)
        rp["continued_trend"] = round(1.0 - rp["any_substantial_change"], 2)
        TP[(metric, HLAB[k])] = rp
        for ev in ("continued_trend", "any_substantial_change", "plateau",
                   "peak_decline", "reacceleration"):
            tp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, metric, ev,
                            HLAB[k], HZ[k], f"{rp[ev]:.2f}"])

os.makedirs(f"{OUT}/turning_points", exist_ok=True)
with open(f"{OUT}/turning_points/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","country","metric","event",
                "horizon","horizon_date","probability"])
    for r in tp_rows:
        w.writerow(r)

# =============================================================================================
# 6.  SPILLOVER
# =============================================================================================
# exposure index of each neighbour at the anchor week, from the four-week province averages
# raised by the undetected-incidence floor of every affected province
P4E = {p: v + UNDETECTED_FLOOR for p, v in P4.items()}
EXPO0 = {}
for nb, wmap in EXPO_W.items():
    EXPO0[nb] = sum(P4E[p] * wv for p, wv in wmap.items()) * EXPO_MULT[nb]
_w = {nb: EXPO0[nb] ** EXPO_POW for nb in NEIGHBOURS}
_tot = sum(_w.values())
LAM0 = {nb: LAM_ANY_TARGET * _w[nb] / _tot for nb in NEIGHBOURS}

# Ituri share of each neighbour's exposure -> which simulated component drives its trajectory
S_ITURI = {nb: (P4E["Ituri"] * EXPO_W[nb].get("Ituri", 0.0)) /
               max(sum(P4E[p] * wv for p, wv in EXPO_W[nb].items()), 1e-9) for nb in NEIGHBOURS}

# shared frailty: the nine hazards move together (one DRC epidemic, one regional mobility field)
M = np.exp(RNG.normal(-0.5 * LAM_SIG ** 2, LAM_SIG, N))
IDIO = 0.30                                        # per-neighbour idiosyncratic log sd

traj_I = np.concatenate([np.ones((N, 1)), Ik / I0[:, None]], axis=1)      # weeks 0..4
traj_E = np.concatenate([np.ones((N, 1)), Ek / E0[:, None]], axis=1)

PIMP, PLOC = {}, {}                       # posterior means, per neighbour and horizon
H_any = np.zeros((N, 4)); HL_any = np.zeros((N, 4))
for nb in NEIGHBOURS:
    s = S_ITURI[nb]
    traj = (s * traj_I + (1 - s) * traj_E) ** EXPO_ETA                     # (N,5), week 0..4
    eps = np.exp(RNG.normal(-0.5 * IDIO ** 2, IDIO, N))
    lam = LAM0[nb] * M * eps                                               # anchor-week hazard
    # importation hazard accumulated over the forecast weeks 1..4 (trajectory at week k)
    H = np.cumsum(lam[:, None] * traj[:, 1:], axis=1)
    # local transmission: an importation can be followed by a CONFIRMED local case only after
    # LOCAL_LAG_W weeks, so only the matured part of each week's importation hazard contributes.
    HL = np.zeros((N, 4)); acc = np.zeros(N)
    for k in range(4):
        # weeks of importation hazard that have had time to mature into a confirmed local case
        frac = max(0.0, (k + 1) - LOCAL_LAG_W) - max(0.0, k - LOCAL_LAG_W)
        acc = acc + lam * traj[:, k + 1] * frac * Q_LOCAL[nb]
        HL[:, k] = acc
    PIMP[nb] = (1.0 - np.exp(-H)).mean(axis=0)
    PLOC[nb] = (1.0 - np.exp(-HL)).mean(axis=0)
    assert np.all(HL <= H + 1e-12)
    H_any += H; HL_any += HL
    del traj, eps, lam, H, HL, acc
PIMP["ANY_NEIGHBOUR"] = (1.0 - np.exp(-H_any)).mean(axis=0)
PLOC["ANY_NEIGHBOUR"] = (1.0 - np.exp(-HL_any)).mean(axis=0)
del H_any, HL_any, traj_I, traj_E, M

os.makedirs(f"{OUT}/spread", exist_ok=True)
ORDER = sorted(NEIGHBOURS, key=lambda nb: -LAM0[nb]) + ["ANY_NEIGHBOUR"]
# Round to 3 dp FIRST, then re-impose max_i <= ANY <= min(1, sum_i) on the ROUNDED values:
# with hazards this small, rounding nine neighbours down can push the written sum below the
# exactly computed ANY.  Only the ANY row is adjusted, by at most one unit in the last place.
SP = {}
for nb in ORDER:
    for k in range(4):
        for ev, arr in (("imported_case", PIMP[nb]), ("local_transmission", PLOC[nb])):
            SP[(nb, ev, k)] = round(float(arr[k]), 3)
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(SP[(nb, ev, k)] for nb in NEIGHBOURS)
        sm = min(1.0, round(sum(SP[(nb, ev, k)] for nb in NEIGHBOURS), 3))
        SP[("ANY_NEIGHBOUR", ev, k)] = round(min(max(SP[("ANY_NEIGHBOUR", ev, k)], mx), sm), 3)
for ev in ("imported_case", "local_transmission"):      # keep cumulative monotonicity after it
    for k in range(1, 4):
        SP[("ANY_NEIGHBOUR", ev, k)] = max(SP[("ANY_NEIGHBOUR", ev, k)],
                                           SP[("ANY_NEIGHBOUR", ev, k - 1)])
with open(f"{OUT}/spread/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","source_countries",
                "neighbour_country","event","horizon","horizon_date","probability"])
    for nb in ORDER:
        for k in range(4):
            for ev in ("imported_case", "local_transmission"):
                w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, nb, ev,
                            HLAB[k], HZ[k], f"{SP[(nb, ev, k)]:.3f}"])

# =============================================================================================
# 7.  UNDERREPORTING   (present-state nowcast to the anchor; no horizons)
# =============================================================================================
NU = 400_000
lg = lambda p: math.log(p / (1 - p))
inv = lambda x: 1.0 / (1.0 + np.exp(-x))
cfr_true = inv(RNG.normal(lg(CFR_TRUE_MED), CFR_TRUE_SIG, NU))
rho_D = inv(RNG.normal(lg(RHO_D_MED), RHO_D_SIG, NU))
cfr_obs = CFR_OBS_28L7 * np.exp(RNG.normal(0.0, CFR_OBS_CV, NU))
rho_C = np.clip(rho_D * cfr_true / cfr_obs, 0.02, 1.0)

os.makedirs(f"{OUT}/underreporting", exist_ok=True)
UR = {}
with open(f"{OUT}/underreporting/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date","anchor_date","country","metric","quantity"] + QNAMES)
    for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
        q = np.quantile(rr, QP)
        UR[metric] = q
        w.writerow([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                   + [f"{v:.3f}" for v in q])
        w.writerow([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                   + [f"{v:.3f}" for v in (1.0 - q[::-1])])
        w.writerow([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                   + [f"{v:.2f}" for v in (1.0 / q[::-1])])

# =============================================================================================
# 8.  LATE REPORTING   (recent-week backfill; cohort = the 7 days ending 2026-10-18)
# =============================================================================================
S = LR_NSCEN

def _gammainc(a, x, nit=400):
    """Regularised lower incomplete gamma P(a, x), vectorised in x for a scalar shape a.
       Series for x < a+1, continued fraction otherwise (Numerical Recipes 6.2)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    gln = math.lgamma(a)
    small = x < a + 1.0
    # --- series ---
    xs = x[small]
    if xs.size:
        ap = np.full(xs.shape, a); dl = np.full(xs.shape, 1.0 / a); s = dl.copy()
        for _ in range(nit):
            ap += 1.0; dl *= xs / ap; s += dl
        out[small] = s * np.exp(-xs + a * np.log(np.maximum(xs, 1e-300)) - gln)
    # --- continued fraction (gives Q = 1 - P) ---
    xb = x[~small]
    if xb.size:
        FP = 1e-300
        b = xb + 1.0 - a; c = np.full(xb.shape, 1.0 / FP); d = 1.0 / b; h = d.copy()
        for i in range(1, nit + 1):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b; d = np.where(np.abs(d) < FP, FP, d)
            c = b + an / c; c = np.where(np.abs(c) < FP, FP, c)
            d = 1.0 / d; h *= d * c
        out[~small] = 1.0 - np.exp(-xb + a * np.log(xb) - gln) * h
    return np.clip(out, 0.0, 1.0)

def _gcdf(t, mean, sd, scale):
    """Gamma CDF at t for a distribution with the given mean/sd, stretched by `scale`."""
    k = (mean / sd) ** 2
    theta = (sd ** 2 / mean) * scale          # scale array, one per scenario
    return np.where(t <= 0.0, 0.0, _gammainc(k, np.maximum(t, 0.0) / theta))

def cohort(metric):
    """Fractions of the EVENTUALLY-REPORTED cohort (onsets/deaths 2026-10-12..2026-10-18),
       computed exactly per scenario from the mixture delay CDF (no member-level sampling)."""
    sig = LR_SIGMA_C if metric == "cases" else LR_SIGMA_D
    scale = np.exp(RNG.normal(0.0, sig, S))
    lump = RNG.random(S) < LR_P_LUMP
    scale = np.where(lump, scale * (1.0 + RNG.uniform(LR_LUMP_LO, LR_LUMP_HI, S)), scale)
    if metric == "cases":
        sh = POSTMORTEM_SHARE_CASES                     # confirmed only at/after death
        a_mean, a_sd, b_mean, b_sd = C_ALIVE_MEAN, C_ALIVE_SD, C_DEAD_MEAN, C_DEAD_SD
    else:
        sh = COMM_SHARE_WK                              # community death -> post-mortem swab
        a_mean, a_sd, b_mean, b_sd = D_CTE_MEAN, D_CTE_SD, D_COMM_MEAN, D_COMM_SD

    def R(T):
        """Share of the cohort reported by day index T, onsets uniform over days 0..6."""
        tot = np.zeros(S)
        for dd in range(7):
            t = T - dd
            main = (1 - sh) * _gcdf(t, a_mean, a_sd, scale) + sh * _gcdf(t, b_mean, b_sd, scale)
            adm = _gcdf(t, ADMIN_MEAN, ADMIN_SD, scale)
            tot += (1 - ADMIN_W) * main + ADMIN_W * adm
        return tot / 7.0

    Rv = [R(6.0 + 7.0 * k) for k in range(5)]           # by 10-18, 10-25, 11-01, 11-08, 11-15
    unrep = 1.0 - Rv[0]
    late = np.stack([Rv[k + 1] - Rv[k] for k in range(4)], axis=1)
    still = np.stack([1.0 - Rv[k + 1] for k in range(4)], axis=1)
    assert np.allclose(unrep, late.sum(axis=1) + still[:, 3], atol=1e-9)
    for k in range(4):
        assert np.allclose(still[:, k], unrep - late[:, :k + 1].sum(axis=1), atol=1e-9)
    return unrep, late, still

os.makedirs(f"{OUT}/future_underreporting", exist_ok=True)
LRQ = {}
with open(f"{OUT}/future_underreporting/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date","anchor_date","current_week_ending","country","metric",
                "quantity","horizon","horizon_week_ending"] + QNAMES)
    for metric in ("cases", "deaths"):
        unrep, late, still = cohort(metric)
        LRQ[metric] = (np.quantile(unrep, QP), np.quantile(late, QP, axis=0),
                       np.quantile(still, QP, axis=0))
        w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                    "unreported_this_week", 0, CURRENT_WEEK_ENDING]
                   + [f"{v:.3f}" for v in np.quantile(unrep, QP)])
        for k in range(4):
            w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "late_report_fraction", HLAB[k], HWE[k]]
                       + [f"{v:.3f}" for v in np.quantile(late[:, k], QP)])
        for k in range(4):
            w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "still_unreported_fraction", HLAB[k], HWE[k]]
                       + [f"{v:.3f}" for v in np.quantile(still[:, k], QP)])

# =============================================================================================
# 9.  CONSOLE SUMMARY
# =============================================================================================
print("=" * 96)
print(f"forecast_date {FORECAST_DATE}   anchor {ANCHOR_DATE}  {C0} cases / {DD0} deaths   "
      f"cutoff {CUTOFF}")
print(f"anchor-week latent level: Ituri {I0_MU:.1f} + extension {E0_MU:.1f} = {I0_MU+E0_MU:.1f} "
      f"cases/week; death ratio rho0 {RHO0:.4f}")
print(f"anchor growth r0 (national, per week): mean {r0.mean():+.5f}  "
      f"[{np.quantile(r0,0.05):+.4f},{np.quantile(r0,0.95):+.4f}]   "
      f"Rt proxy {Rt(r0.mean()/7):.3f}")
print(f"relaxation target r_inf {R_INF_MU:+.3f}/week (Rt {Rt(R_INF_MU/7):.3f}), phi ~ U"
      f"({PHI_LO},{PHI_HI})")
print("\nNUMBERS (median [lo90, hi90])")
for k in range(4):
    print(f"  {HLAB[k]} {HZ[k]} (+{DFA[k]}d)  new cases {np.median(new_c[:,k]):6.0f} "
          f"[{np.quantile(new_c[:,k],0.05):5.0f},{np.quantile(new_c[:,k],0.95):5.0f}]   "
          f"new deaths {np.median(new_d[:,k]):5.0f} "
          f"[{np.quantile(new_d[:,k],0.05):4.0f},{np.quantile(new_d[:,k],0.95):4.0f}]   "
          f"cum cases {np.median(cum_c[:,k]):6.0f}  cum deaths {np.median(cum_d[:,k]):6.0f}")
print("\nTURNING POINTS")
for metric in ("cases", "deaths"):
    for k in range(4):
        r = TP[(metric, HLAB[k])]
        print(f"  {metric:6s} {HLAB[k]}  cont {r['continued_trend']:.2f}  any {r['any_substantial_change']:.2f}"
              f"  (plateau {r['plateau']:.2f}, peak_decline {r['peak_decline']:.2f}, "
              f"reacc {r['reacceleration']:.2f})")
print("\nSPILLOVER  anchor-week weekly importation hazard and cumulative P(imported)")
for nb in ORDER:
    if nb == "ANY_NEIGHBOUR":
        print(f"  {nb:26s} hazard   -     " +
              "  ".join(f"{SP[(nb,'imported_case',k)]:.3f}" for k in range(4)) +
              "   local " + "  ".join(f"{SP[(nb,'local_transmission',k)]:.3f}" for k in range(4)))
    else:
        print(f"  {nb:26s} lam {LAM0[nb]:.4f}  " +
              "  ".join(f"{SP[(nb,'imported_case',k)]:.3f}" for k in range(4)) +
              "   local " + "  ".join(f"{SP[(nb,'local_transmission',k)]:.3f}" for k in range(4)))
print(f"  bounds at +4: max_i {max(SP[(nb,'imported_case',3)] for nb in NEIGHBOURS):.3f} "
      f"<= ANY {SP[('ANY_NEIGHBOUR','imported_case',3)]:.3f} <= sum "
      f"{min(1.0,sum(SP[(nb,'imported_case',3)] for nb in NEIGHBOURS)):.3f}")
print("\nUNDERREPORTING (reporting_rate median [lo90,hi90]; factor median)")
for metric in ("cases", "deaths"):
    q = UR[metric]
    print(f"  {metric:6s} rate {q[9]:.3f} [{q[0]:.3f},{q[18]:.3f}]   "
          f"underreporting_rate {1-q[9]:.3f}   factor {1/q[9]:.2f}")
print("\nLATE REPORTING (medians)")
for metric in ("cases", "deaths"):
    u, la, st = LRQ[metric]
    print(f"  {metric:6s} unreported_this_week {u[9]:.3f}   late +1..+4 " +
          " ".join(f"{la[9][k]:.3f}" for k in range(4)) +
          "   still +1..+4 " + " ".join(f"{st[9][k]:.3f}" for k in range(4)))
    print(f"         implied share of the cohort's TRUE {metric} reported by +k: " +
          " ".join(f"{UR[metric][9]*(1-st[9][k]):.3f}" for k in range(4)))
print("=" * 96)
