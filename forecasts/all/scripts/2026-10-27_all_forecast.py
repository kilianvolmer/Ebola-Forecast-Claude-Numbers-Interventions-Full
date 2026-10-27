#!/usr/bin/env python3
"""
COMBINED (all-target) BDBV forecast set for DR Congo, run date 2026-10-27.

Writes the five CSVs under forecasts/all/:
    numbers/2026-10-27_full.csv                16 rows
    turning_points/2026-10-27_full.csv         40 rows
    spread/2026-10-27_full.csv                 80 rows
    underreporting/2026-10-27_full.csv          6 rows
    future_underreporting/2026-10-27_full.csv  18 rows

ONE shared frame.  Numbers and Turning points come from the SAME simulated paths; Spillover is
driven by those same paths through a border-exposure index; Underreporting and Late reporting
partition the missing reports (never-arriving vs merely-delayed).

Structural change from the 2026-10-20 run: the anchor (2026-10-24, a Saturday) no longer falls
on a Sunday, so the +1 horizon is an EIGHT-day bridging interval (2026-10-25..2026-11-01) and
+2..+4 are ordinary 7-day weeks.  The latent process is therefore simulated on a DAILY grid
(days 1..29 from the anchor) with weekly log-growth drift, and the horizon blocks are integrals
of that daily intensity.  This also makes the turning-point classification exact at non-integer
week offsets.

Deterministic: numpy seed 20261027.  Every judgement call is a NAMED PARAMETER below, and every
measured input is printed by 2026-10-27_diagnostics.py with its in-repo provenance.

Run with /usr/bin/python3.13 (the interpreter in this image that carries numpy).
"""
import csv, math, os, datetime as dt
import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
D = lambda s: dt.date.fromisoformat(s)
RNG = np.random.default_rng(20261027)

# =============================================================================================
# 0.  SHARED FRAME   (derived once; identical in every CSV that carries these columns)
# =============================================================================================
FORECAST_DATE = D("2026-10-27")          # pipeline runtime contract (current UTC date, Tuesday)
CUTOFF        = "2026-10-27T00:00Z"      # pipeline runtime contract (shared issue time)
COUNTRY       = "DRC"

cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))

ANCHOR_DATE = max(d for d in set(cases) | set(deaths) if d <= FORECAST_DATE)
C0, DD0 = cases[ANCHOR_DATE], deaths[ANCHOR_DATE]
assert ANCHOR_DATE == D("2026-10-24") and (C0, DD0) == (9964, 4841)

HZ = []                                          # first four Sundays strictly after forecast_date
d = FORECAST_DATE + dt.timedelta(days=1)
while len(HZ) < 4:
    if d.weekday() == 6:
        HZ.append(d)
    d += dt.timedelta(days=1)
assert HZ == [D("2026-11-01"), D("2026-11-08"), D("2026-11-15"), D("2026-11-22")]
DFA = [(h - ANCHOR_DATE).days for h in HZ]
assert DFA == [8, 15, 22, 29]                    # the +1 bridging interval is EIGHT days
HLAB = ["+1", "+2", "+3", "+4"]
BLOCK_LEN = [8, 7, 7, 7]                         # days covered by each horizon's "new" count

CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == D("2026-10-25") == ANCHOR_DATE + dt.timedelta(days=1)
HWE = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in (1, 2, 3, 4)]
assert HWE == HZ

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

QNAMES = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

# =============================================================================================
# 1.  MEASURED INPUTS   (every number here is printed by 2026-10-27_diagnostics.py)
# =============================================================================================
# anchor-aligned weekly totals (weeks ending Saturday), cases and deaths, last five weeks
WEEK_CASES  = [395.0, 477.0, 434.0, 477.0, 509.0]     # weeks ending 09-26 .. 10-24
WEEK_DEATHS = [202.0, 213.0, 222.0, 225.0, 280.0]
# province weekly series: four Sunday weeks + the 7-day-equivalent of the 6 observed days
# 2026-10-19..24.  Totals are forced to the authoritative cumulative series; the extension is
# total - Ituri, so the 2026-10-03 sitrep gap (no INSP N142 exists) stays inside the extension.
WEEK_TOT_SUN = [383.0, 487.0, 463.0, 486.0, 480.7]    # weeks ending 09-27,10-04,10-11,10-18,part
WEEK_ITURI   = [235.0, 261.0, 245.0, 266.0, 249.4]
WEEK_EXT     = [t - i for t, i in zip(WEEK_TOT_SUN, WEEK_ITURI)]   # 148,226,218,220,231.3
# named extension provinces in the same five windows, rescaled so each week sums to WEEK_EXT
PROV_EXT_RAW = {
    "NorthKivu": [116.0, 149.0, 182.0, 173.0, 201.6],
    "HautUele":  [ 24.0,  19.0,  24.0,  32.0,  23.9],
    "Tshopo":    [  4.0,   6.0,   9.0,  14.0,   4.6],
    "BasUele":   [  3.0,   0.0,   3.0,   0.0,   0.0],
    "Ubangi":    [  1.0,   0.0,   0.0,   2.0,   1.1],
}

# log-linear fits on the anchor-aligned weekly series (2026-10-27_diagnostics.py)
FIT4_C, SL4_C = 494.5, +0.02893
FIT5_C, SL5_C = 505.4, +0.05071
FIT4_D, FIT5_D = 264.8, 261.4
MEAN4_C, MEAN4_D = 474.25, 235.0          # four-week means, the most conservative level read
RESID_SD_C, RESID_SD_D = 0.0670, 0.0637   # 5-week residual log sd
SE_LEVEL_C = 0.0519                       # standard error of the 5-week fitted endpoint

# death composition, reporting days 2026-10-19..24 (INSP N158-163)
COMM_DEATHS_WIN, CTE_DEATHS_WIN = 144.0, 96.0
COMM_SHARE_WIN = COMM_DEATHS_WIN / (COMM_DEATHS_WIN + CTE_DEATHS_WIN)      # 0.6000
POSTMORTEM_SHARE_CASES = COMM_DEATHS_WIN / 412.0                           # 0.3495

CFR_OBS_CUM, CFR_OBS_28, CFR_OBS_28L7 = 0.4858, 0.4955, 0.5272
LAB_WIN = (3063, 422, 510.5, 0.1378)      # samples, positives, samples/day, positivity 19-24 Oct
LAB_PREV = (3147, 485, 449.6, 0.1541)     # previous week, from the 2026-10-20 run

# generation interval (WHO Ebola Response Team, NEJM 2014;371:1481-95) -> Rt from r, for reporting
GI_MEAN, GI_SD = 15.3, 9.3
GI_A, GI_B = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2
Rt = lambda r: (1.0 + r / GI_B) ** GI_A if 1.0 + r / GI_B > 0 else float("nan")

# =============================================================================================
# 2.  NAMED PARAMETERS OF THE LATENT DAILY MODEL   (Numbers + Turning points)
# =============================================================================================
NDRAW = 250_000
NDAYS = 29                                 # days 1..29 from the anchor; day 29 = 2026-11-22
NWEEK = 5                                  # weekly drift blocks covering days 1..35

# --- level at the anchor -----------------------------------------------------------------------
# The two calendars disagree about the trend: on the ANCHOR-ALIGNED calendar the last four weeks
# are 477,434,477,509 (slope +2.9%/wk) while on the SUNDAY calendar they are 487,463,486,480.7
# (slope +0.1%/wk).  The difference is pure alignment - 2026-10-18 (97 cases) sits at the end of
# one and inside the other.  The level is therefore a weighted blend that pulls the two fitted
# endpoints back toward the plain four-week mean, which no alignment choice can inflate.
W_FIT4, W_FIT5, W_MEAN4 = 0.40, 0.40, 0.20
LEVEL_FIT_C = W_FIT4 * FIT4_C + W_FIT5 * FIT5_C + W_MEAN4 * MEAN4_C        # 494.9 cases/week
LEVEL_FIT_D = W_FIT4 * FIT4_D + W_FIT5 * FIT5_D + W_MEAN4 * MEAN4_D        # 257.5 deaths/week
L0_SD = 0.052            # = se of the 5-week fitted endpoint (resid sd 0.067, 5 points)

# --- growth at the anchor (per week, log scale) --------------------------------------------------
# Ituri reads: 4-week slope -0.0054, 5-week +0.0138, 7-on-7 -0.0643  -> central ~0, nudged up a
# touch because Mahagi re-ignited on 21 Oct after three months and Mandima posted 15 and 20 cases
# on 23-24 Oct; the 7-on-7 read is computed on a six-day partial window.
R_I_MU, R_I_SD = +0.005, 0.050
# extension reads: 4-week slope +0.0079, 5-week +0.1131 (dip-driven), 7-on-7 +0.0501.  North Kivu
# has gone 116 -> 149 -> 182 -> 173 -> 202 cases/week over the five windows.
R_E_MU, R_E_SD = +0.047, 0.055
R_CLIP = 0.16            # |r| cap per week on the anchor rate
# resulting national r0 has mean ~ +0.025/wk; national reads for comparison: 7-on-7 +0.0649,
# 14-on-14 +0.0396, 28-on-28 -0.0165, 4-wk fit +0.0289, 5-wk fit +0.0507, 8-wk fit -0.0224,
# and WHO external sitrep 23's 21-on-21 comparison +10.4% over three weeks = +0.0330/wk.

# --- the rate the two components relax toward ----------------------------------------------------
# National sample throughput rose 449.6 -> 510.5/day (+13.5%) while positivity fell 15.41% ->
# 13.78% (-10.6% relative).  Reported cases = samples x positivity; throughput cannot keep
# growing at 13%/week, so the long-run reported drift is taken from the positivity trend, shrunk
# hard because one week of positivity is noisy, and corroborated by the 28-on-28 rate (-0.0165)
# and the 8-week slope (-0.0224).
R_INF_MU, R_INF_SD = -0.035, 0.045
R_INF_CLIP = 0.10
PHI_LO, PHI_HI = 0.55, 0.85       # weekly AR relaxation of r toward r_inf
SIG_R = 0.035                     # process noise on the weekly drift

# --- change point ---------------------------------------------------------------------------------
# A smooth AR relaxation cannot produce the step changes this series has shown (the step down
# from ~580/week in early September, the 2026-09-21..27 dip, North Kivu 116 -> 202 cases/week).
P_CHANGE = 0.42
CP_W_LO, CP_W_HI = 0.3, 3.5       # week index at which the shift starts
BRANCHES = [   # name, share of P_CHANGE, d_Ituri, d_extension
    # contact follow-up 76.9% -> 87.1%, transfer of validated suspects 49.6% -> 63.2%, a new
    # transit centre at Bafwambaya, 88-100% household decontamination in three provinces
    ("control_consolidates", 0.40, -0.055, -0.055),
    # North Kivu 44.3% of the day's cases on 24 Oct, 626 of 2 074 alerts unverified on 23 Oct,
    # suspect beds 97.9% saturated, Nord-Ubangi's 2nd case absconded from isolation
    ("extension_escalation", 0.38, +0.010, +0.075),
    # Bunia psychosocial coverage 38%, Lita 32.5% / Bambu 28.0% contact follow-up, burial
    # resistance at Bambu, Mangala, Fataki, Mandima, Mahagi re-ignited
    ("ituri_rebound",        0.22, +0.080, +0.010),
]
assert abs(sum(b[1] for b in BRANCHES) - 1.0) < 1e-12

# --- deaths -----------------------------------------------------------------------------------------
# 60.0% of the window's confirmed deaths were community deaths confirmed by post-mortem swab,
# i.e. the death IS the detection event and moves with the case flow of the SAME day; the rest
# are in-centre deaths, which follow the case flow of about a week earlier.
W_SAME   = 0.62                   # 0.62*494.9 + 0.38*(prev week) reproduces the 168/112 split
LAG_DAYS = 7                      # in-centre deaths track the case flow seven days earlier
RHO0     = LEVEL_FIT_D / LEVEL_FIT_C                      # 0.5203 reported deaths per case
# THE BIG REVISION OF THIS RUN.  The 2026-10-20 model used RHO0 = 0.472, RHO_DRIFT_MU = -0.008
# and SIG_OBS_D = 0.058; the realised 7-day-equivalent of 278.8 deaths landed ABOVE its hi90 of
# 270.  The weekly ratio has run 0.511, 0.447, 0.512, 0.472, 0.550 - it is not a smooth, slowly
# falling quantity, and the level itself is uncertain, so RHO0 now carries its own log sd.
RHO0_SD  = 0.055                  # 90% band on the anchor ratio roughly 0.475 - 0.570
RHO_DRIFT_MU, RHO_DRIFT_SD = -0.004, 0.016                # per week, log scale
# ratio history: 8-week slope -0.012/wk, WHO's 21-on-21 deaths +7.5% vs cases +10.4% (so the
# ratio fell over that window), against a 7-on-7 ratio jump 0.472 -> 0.550.  Centre just below 0.

# --- reporting noise ----------------------------------------------------------------------------------
SIG_OBS_C = 0.100        # weekly log observation noise on cases, scaled by sqrt(7/block length)
SIG_OBS_D = 0.075        # deaths GIVEN the case flow; raised from 0.058 after this week's miss
# PERSISTENT reporting-intensity drift: the testing frame and the completeness of the pillars
# move week to week and the moves stick (throughput 417 -> 450 -> 510 samples/day over three
# weeks; contact follow-up 76.9% -> 87.1%; Bas-Uele and Tshopo transmitted no alert data at all
# for 24 Oct).  This sits INSIDE the latent reported flow, so a sustained ascertainment shift can
# change the turning-point regime, while one noisy day cannot.
ASC_SIG   = 0.022        # shared weekly random-walk sd on reported ascertainment
ASC_D_SIG = 0.022        # extra, death-specific (post-mortem swab coverage: the post-mortem
                         # share of new cases moved 27.8% -> 35.0% in one week)
IMMATURITY = [0.010, 0.030, 0.050, 0.070]   # extra log sd at +1..+4 (horizon-date report risk)
P_DEFER, DEFER_LO, DEFER_HI = 0.12, 0.04, 0.20   # a block's reports slipping into the next block
P_DUMP,  DUMP_LO,  DUMP_HI  = 0.055, 0.10, 0.55  # a harmonisation backlog landing in one block

# --- turning-point classification -------------------------------------------------------------------
TP_DELTA = 0.045         # "decisive turn": +/-4.5 % per week beyond the reference

# --- underreporting (present-state nowcast) ------------------------------------------------------------
# rho_C is DERIVED from rho_D and the true CFR:  CFR_obs = CFR_true * rho_D / rho_C.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.405, 0.255    # logit-normal; BDBV history 0.25-0.40, poor access
RHO_D_MED,    RHO_D_SIG    = 0.645, 0.470    # logit-normal; deaths ever confirmed / true deaths
CFR_OBS_USE = 0.498                           # between the 28-day 0.4955 and the cumulative
CFR_OBS_CV  = 0.030                           # 0.4858; the 7-day-lagged read is 0.5272

# --- late reporting (recoverable delay only) -------------------------------------------------------
LR_NSCEN = 120_000
ADMIN_W, ADMIN_MEAN, ADMIN_SD = 0.08, 14.0, 9.0     # zone/administrative reporting-gap arm
C_ALIVE_MEAN, C_ALIVE_SD = 4.2, 3.0    # onset -> confirmed report, living case
C_DEAD_MEAN,  C_DEAD_SD  = 10.5, 4.5   # onset -> death -> post-mortem swab -> report
D_CTE_MEAN,   D_CTE_SD   = 0.6, 0.8    # death in a treatment centre -> report
D_COMM_MEAN,  D_COMM_SD  = 2.9, 2.6    # community death -> swab -> result -> report
LR_SIGMA_C, LR_SIGMA_D = 0.33, 0.35    # scenario-level multiplicative spread on the mean delay
LR_P_LUMP, LR_LUMP_LO, LR_LUMP_HI = 0.19, 0.25, 0.90   # a dragged-backlog scenario

# --- spillover ------------------------------------------------------------------------------------------
# Weekly importation hazard for the ANCHOR week, then scaled by the simulated DRC trajectory.
# TWO-COMPONENT POSTERIOR, because the two strands of evidence now point in opposite directions:
#  (A) the zero-count record: still ZERO confirmed BDBV cases in any of DRC's nine LAND
#      neighbours over 2026-06-22..2026-10-24 (18.0 complete weeks).  Lognormal prior on the
#      all-neighbour weekly hazard, median 0.10, 90% CI [0.02, 0.40] (brackets WHO's "high" risk
#      for bordering countries), updated by the Poisson-zero likelihood exp(-T*lambda).
#  (B) the export channel is demonstrably LIVE: inside four weeks, TWO BDBV-infectious travellers
#      are documented to have been physically present in Uganda - the Kenya index case (road
#      Beni -> Kampala 2 Oct, Entebbe -> Nairobi 3 Oct) and the Nigeria case (Uganda -> Abuja
#      3 Oct, onset 7 Oct, confirmed 20 Oct).  Each was detected only after leaving.  That is
#      ~0.5 documented infectious presences per week in ONE neighbour, and only those revealed by
#      downstream confirmation.  P(such a presence yields a case confirmed IN the neighbour) is
#      taken as 0.25 - low because a transit traveller leaves before becoming confirmable, where
#      a resident or care-seeking crosser would be far higher - and raised by 10% for the other
#      eight neighbours.
LAM_ZERO_PRIOR_MED, LAM_ZERO_PRIOR_HI90 = 0.10, 0.40
PRESENCE_RATE   = 0.50     # documented infectious presences per week in a land neighbour
P_CONFIRM_THERE = 0.25     # P(confirmed case reported IN the neighbour | such a presence)
OTHER_NB_UPLIFT = 1.10     # the other eight neighbours together
W_ZERO = 0.60              # weight on the zero-count posterior vs the export-channel component
LAM_SIG = 0.55             # posterior log sd, carried as a SHARED frailty across neighbours
EXPO_ETA = 0.90            # elasticity of the hazard to the DRC trajectory over the window
EXPO_POW = 0.75            # flattening of the cross-neighbour allocation: corridor-model
                           # uncertainty means the allocation should be less concentrated than
                           # the reported case counts alone imply
UNDETECTED_FLOOR = 3.0     # cases/week added to every AFFECTED province's reported flow: a
                           # province reporting 0-2 cases/week still has chains it cannot see
EXPO_W = {                 # per-neighbour corridor weights by province
    # Ituri and North Kivu weights raised this week: the confirmed-positive body of a one-year-old
    # was intercepted on 22 Oct at the Foner Kasindi point of control in a vehicle from Mutwanga
    # heading for the Ugandan crossing; Mahagi (Lake Albert) reported its first case since July
    # on 21 Oct; Aru and Tchomia active through 24 Oct; and both October exports transited Uganda.
    "Uganda":                   dict(Ituri=0.62, NorthKivu=0.80, HautUele=0.25, Tshopo=0.05),
    "South Sudan":              dict(Ituri=0.25, HautUele=0.65, BasUele=0.35, Tshopo=0.02),
    "Central African Republic": dict(HautUele=0.10, BasUele=0.60, Ubangi=0.85, Tshopo=0.03),
    "Rwanda":                   dict(Ituri=0.03, NorthKivu=0.10),
    "Republic of the Congo":    dict(Ubangi=0.45, Tshopo=0.10),
    "Burundi":                  dict(NorthKivu=0.05),
    "Tanzania":                 dict(NorthKivu=0.02),
    "Zambia":                   dict(NorthKivu=0.010),
    "Angola":                   dict(Ituri=0.002, NorthKivu=0.002),
}
EXPO_MULT = {"Uganda": 1.00, "South Sudan": 0.85, "Central African Republic": 0.95,
             "Rwanda": 0.75, "Republic of the Congo": 0.85, "Burundi": 0.70,
             "Tanzania": 0.60, "Zambia": 0.55, "Angola": 0.55}
# P(an importation produces at least one CONFIRMED locally acquired case).  RAISED this week:
# Kenya's single importation produced EIGHT confirmed secondary cases (four family members, four
# hospital staff), all infected before the index case was recognised; Nigeria's case was
# confirmed thirteen days after onset with 44 contacts listed.  Even a well-prepared country
# that detects an import commonly confirms at least one case infected before recognition.
Q_LOCAL = {"Uganda": 0.45, "South Sudan": 0.55, "Central African Republic": 0.55,
           "Rwanda": 0.25, "Republic of the Congo": 0.45, "Burundi": 0.45,
           "Tanzania": 0.40, "Zambia": 0.35, "Angola": 0.35}
LOCAL_LAG_D = 11              # days from importation to a CONFIRMED local case (incubation +
                              # onset + confirmation).  Uganda May 2026: index admitted 11 May,
                              # first secondary cases confirmed in the 48 h to 29 May.

# =============================================================================================
# 3.  SIMULATE THE LATENT DAILY PATHS
# =============================================================================================
N = NDRAW
tnorm = lambda mu, sd, lo, hi: np.clip(RNG.normal(mu, sd, N), lo, hi)

def _loglin(ys):
    n = len(ys); xb = (n - 1) / 2.0
    ly = [math.log(y) for y in ys]; yb = sum(ly) / n
    s = sum((i - xb) * (v - yb) for i, v in enumerate(ly)) / sum((i - xb) ** 2 for i in range(n))
    return math.exp(yb + (n - 1 - xb) * s), s

# components fitted over their four most recent windows, then rescaled so the two sum to the
# blended national level LEVEL_FIT_C
_i_fit, _i_slope = _loglin(WEEK_ITURI[-4:])
_e_fit, _e_slope = _loglin(WEEK_EXT[-4:])
_k = LEVEL_FIT_C / (_i_fit + _e_fit)
I0_MU, E0_MU = _i_fit * _k, _e_fit * _k

I0 = I0_MU * np.exp(RNG.normal(0.0, L0_SD, N)) / 7.0      # DAILY latent reported case rate
E0 = E0_MU * np.exp(RNG.normal(0.0, L0_SD, N)) / 7.0
rI = tnorm(R_I_MU, R_I_SD, -R_CLIP, R_CLIP)
rE = tnorm(R_E_MU, R_E_SD, -R_CLIP, R_CLIP)
rinf = tnorm(R_INF_MU, R_INF_SD, -R_INF_CLIP, R_INF_CLIP)
phi = RNG.uniform(PHI_LO, PHI_HI, N)

L0 = I0 + E0                                   # latent DAILY case rate at the anchor
r0 = (I0 * rI + E0 * rE) / L0                  # national anchor growth per week, per draw

u_br = RNG.random(N)
cp_week = RNG.uniform(CP_W_LO, CP_W_HI, N)
dI = np.zeros(N); dE = np.zeros(N)
acc = 0.0
for name, share, di, de in BRANCHES:
    sel = (u_br >= acc * P_CHANGE) & (u_br < (acc + share) * P_CHANGE)
    dI[sel], dE[sel] = di, de
    acc += share
has_cp = (u_br < P_CHANGE).astype(float)

# weekly drift sequence r_w, w = 1..NWEEK, for each component, plus the shared ascertainment walk
rIw = np.empty((NWEEK, N)); rEw = np.empty((NWEEK, N))
_rI, _rE = rI.copy(), rE.copy()
for w in range(NWEEK):
    eps = RNG.normal(0.0, SIG_R, N)
    _rI = phi * _rI + (1 - phi) * rinf + eps
    _rE = phi * _rE + (1 - phi) * rinf + eps * 0.7 + RNG.normal(0.0, SIG_R * 0.714, N)
    frac_on = np.clip((w + 1) - cp_week, 0.0, 1.0) * has_cp
    rIw[w] = _rI + dI * frac_on
    rEw[w] = _rE + dE * frac_on
del _rI, _rE, eps
ASCw = np.cumsum(RNG.normal(0.0, ASC_SIG, (NWEEK, N)), axis=0)     # shared, persistent
ASCDw = np.cumsum(RNG.normal(0.0, ASC_D_SIG, (NWEEK, N)), axis=0)  # death-specific
rho_drift = RNG.normal(RHO_DRIFT_MU, RHO_DRIFT_SD, N)
rho0 = RHO0 * np.exp(RNG.normal(0.0, RHO0_SD, N))

def _cumG(u, rw, ascw):
    """Cumulative log growth (drift + persistent ascertainment) at continuous week offset u>=0,
       piecewise linear in u over the weekly blocks."""
    w = int(math.floor(u))                       # completed whole weeks
    frac = u - w
    g = np.zeros(N)
    for j in range(min(w, NWEEK)):
        g = g + rw[j] + (ascw[j] - (ascw[j - 1] if j else 0.0))
    if w < NWEEK and frac > 0:
        inc_asc = ascw[w] - (ascw[w - 1] if w else 0.0)
        g = g + frac * (rw[w] + inc_asc)
    return g

# --- the daily intensity, days -LAG_DAYS+1 .. NDAYS -------------------------------------------
# For d <= 0 the latent rate is extrapolated backwards at the path's own anchor rate r0.
lamC = {}                                        # day -> latent daily reported case rate
for d in range(-2 * LAG_DAYS, 1):
    u = (d - 0.5) / 7.0
    lamC[d] = L0 * np.exp(r0 * u)
lamI = {0: I0.copy()}; lamE = {0: E0.copy()}
for d in range(1, NDAYS + 1):
    u = (d - 0.5) / 7.0
    gI = _cumG(u, rIw, ASCw); gE = _cumG(u, rEw, ASCw)
    lamI[d] = I0 * np.exp(gI); lamE[d] = E0 * np.exp(gE)
    lamC[d] = lamI[d] + lamE[d]

# --- deaths: lagged mixture of the case flow, times a slowly drifting ratio ---------------------
def _interp_cum(u, cw):
    """Piecewise-linear interpolation at continuous week offset u of a weekly CUMULATIVE
       random walk cw (cw[j] = value at the end of week j+1); zero at and before u = 0."""
    if u <= 0:
        return np.zeros(N)
    w = int(math.floor(u)); frac = u - w
    if w >= NWEEK:
        return cw[NWEEK - 1]
    base = cw[w - 1] if w >= 1 else np.zeros(N)
    return base + frac * (cw[w] - base)

def lamD(d):
    u = (d - 0.5) / 7.0
    asc_d = _interp_cum(u, ASCDw)
    return rho0 * np.exp(rho_drift * u + asc_d) * (
        W_SAME * lamC[d] + (1 - W_SAME) * lamC[d - LAG_DAYS])

# --- block sums (the "new" counts before the observation layer) --------------------------------
lat_c = np.zeros((N, 4)); lat_d = np.zeros((N, 4))
bounds = [(1, 8), (9, 15), (16, 22), (23, 29)]
for k, (a, b) in enumerate(bounds):
    for d in range(a, b + 1):
        lat_c[:, k] += lamC[d]
        lat_d[:, k] += lamD(d)
assert bounds[0][1] - bounds[0][0] + 1 == 8 and all(b - a + 1 == 7 for a, b in bounds[1:])

# endpoint flows for the turning-point classification (7-day-equivalent latent reported flow)
FLOW_C = np.stack([7.0 * lamC[dd] for dd in DFA], axis=1)
FLOW_C0 = 7.0 * lamC[0]
FLOW_D = np.stack([7.0 * lamD(dd) for dd in DFA], axis=1)
FLOW_D0 = 7.0 * lamD(0); FLOW_Dm1 = 7.0 * lamD(-7)

# --- observation layer: noise, deferral between blocks, backlog dumps ---------------------------
blk = np.sqrt(7.0 / np.array(BLOCK_LEN, dtype=float))     # noise scales with 1/sqrt(window)
base_c = lat_c * np.exp(RNG.normal(0.0, 1.0, (N, 4)) * (SIG_OBS_C * blk)
                        + RNG.normal(0.0, 1.0, (N, 4)) * np.array(IMMATURITY))
base_d = lat_d * np.exp(RNG.normal(0.0, 1.0, (N, 4)) * (SIG_OBS_D * blk)
                        + RNG.normal(0.0, 1.0, (N, 4)) * np.array(IMMATURITY) * 0.7)

defer = np.where(RNG.random((N, 4)) < P_DEFER, RNG.uniform(DEFER_LO, DEFER_HI, (N, 4)), 0.0)
dump_c = np.where(RNG.random((N, 4)) < P_DUMP, RNG.uniform(DUMP_LO, DUMP_HI, (N, 4)), 0.0)

new_c = np.empty((N, 4)); new_d = np.empty((N, 4))
# the ANCHOR window can itself have deferred reports into the +1 window; the anchor's observed
# counts are already net of that deferral, so the carry-in is an addition, not a transfer.
defer0 = np.where(RNG.random(N) < P_DEFER, RNG.uniform(DEFER_LO, DEFER_HI, N), 0.0)
carry_c = defer0 * 7.0 * L0
carry_d = defer0 * FLOW_D0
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
for a0, nv, cv in ((C0, new_c[:, 0], cum_c[:, 0]), (DD0, new_d[:, 0], cum_d[:, 0])):
    assert [a0 + q for q in qrow(nv)] == qrow(cv)      # exact at +1, at every quantile

# =============================================================================================
# 5.  TURNING POINTS   (same paths; classified on each metric's OWN latent flow)
# =============================================================================================
# Net change at the ENDPOINT of +k against now, as a geometric-mean weekly log change
#     lg = ln(flow_k / flow_0) / (days_from_anchor_k / 7),
# against the path's OWN current regime C (r_0 for cases; the one-week log change of the latent
# death flow for deaths).  continued_trend takes precedence over plateau inside +/-TP_DELTA of C.
def classify(lg, C):
    near_cur = np.abs(lg - C) <= TP_DELTA
    near_zero = np.abs(lg) <= TP_DELTA
    cont = near_cur
    plat = (~near_cur) & near_zero
    rest = (~near_cur) & (~near_zero)
    return cont, plat, rest & (lg < C), rest & (lg > C)

tp_rows, TP = [], {}
C_CASES = r0
C_DEATHS = np.log(FLOW_D0 / FLOW_Dm1)
for metric in ("cases", "deaths"):
    flow0, flowk, C = ((FLOW_C0, FLOW_C, C_CASES) if metric == "cases"
                       else (FLOW_D0, FLOW_D, C_DEATHS))
    for k in range(4):
        lg = np.log(flowk[:, k] / flow0) / (DFA[k] / 7.0)
        cont, plat, peak, reacc = classify(lg, C)
        p = dict(continued_trend=cont.mean(), plateau=plat.mean(),
                 peak_decline=peak.mean(), reacceleration=reacc.mean())
        rp = {kk: round(v, 2) for kk, v in p.items()}
        drift = round(1.0 - sum(rp.values()), 2)
        if abs(drift) >= 0.005:
            big = max(rp, key=lambda kk: p[kk])
            rp[big] = round(rp[big] + drift, 2)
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
# --- (A) zero-count posterior on the all-neighbour weekly importation hazard -------------------
# exposure-weighted zero-run length: weekly DRC confirmed cases over 2026-06-22..2026-10-24,
# divided by the anchor-week level, so a week with twice the epidemic counts twice.
_wk = []
_d = D("2026-06-28")
while _d <= ANCHOR_DATE:
    b = _d - dt.timedelta(days=7)
    kb = max(x for x in cases if x <= b); ke = max(x for x in cases if x <= _d)
    _wk.append(cases[ke] - cases[kb]); _d += dt.timedelta(days=7)
T_EXPOSURE = sum(_wk) / WEEK_CASES[-1]
_sig = math.log(LAM_ZERO_PRIOR_HI90 / LAM_ZERO_PRIOR_MED) / 1.6449
_grid = np.exp(np.linspace(math.log(1e-4), math.log(3.0), 6000))
_prior = np.exp(-0.5 * ((np.log(_grid) - math.log(LAM_ZERO_PRIOR_MED)) / _sig) ** 2) / _grid
_post = _prior * np.exp(-T_EXPOSURE * _grid)
LAM_A = float(np.trapezoid(_post * _grid, _grid) / np.trapezoid(_post, _grid))
# --- (B) export-channel-live component ---------------------------------------------------------
LAM_B = PRESENCE_RATE * P_CONFIRM_THERE * OTHER_NB_UPLIFT
LAM_ANY_TARGET = W_ZERO * LAM_A + (1 - W_ZERO) * LAM_B

# --- exposure index per neighbour --------------------------------------------------------------
PROV_EXT = {}
for p, s in PROV_EXT_RAW.items():
    PROV_EXT[p] = list(s)
for i in range(5):
    tot = sum(PROV_EXT[p][i] for p in PROV_EXT)
    sc = WEEK_EXT[i] / tot if tot > 0 else 0.0
    for p in PROV_EXT:
        PROV_EXT[p][i] *= sc
P4 = {p: sum(v[-4:]) / 4.0 for p, v in PROV_EXT.items()}
P4["Ituri"] = sum(WEEK_ITURI[-4:]) / 4.0
P4E = {p: v + UNDETECTED_FLOOR for p, v in P4.items()}      # undetected-incidence floor

EXPO0 = {nb: sum(P4E[p] * wv for p, wv in wm.items()) * EXPO_MULT[nb]
         for nb, wm in EXPO_W.items()}
_w = {nb: EXPO0[nb] ** EXPO_POW for nb in NEIGHBOURS}
_tot = sum(_w.values())
LAM0 = {nb: LAM_ANY_TARGET * _w[nb] / _tot for nb in NEIGHBOURS}
S_ITURI = {nb: (P4E["Ituri"] * EXPO_W[nb].get("Ituri", 0.0)) /
               max(sum(P4E[p] * wv for p, wv in EXPO_W[nb].items()), 1e-9) for nb in NEIGHBOURS}

# shared frailty: the nine hazards move together (one DRC epidemic, one regional mobility field,
# one shared set of control measures), so ANY sits BELOW the independence value
M = np.exp(RNG.normal(-0.5 * LAM_SIG ** 2, LAM_SIG, N))
IDIO = 0.30
EPS = {nb: np.exp(RNG.normal(-0.5 * IDIO ** 2, IDIO, N)) for nb in NEIGHBOURS}

H = {nb: np.zeros(N) for nb in NEIGHBOURS}
HL = {nb: np.zeros(N) for nb in NEIGHBOURS}
H_any = np.zeros(N); HL_any = np.zeros(N)
PIMP = {nb: np.zeros(4) for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]}
PLOC = {nb: np.zeros(4) for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]}
kh = 0
for d in range(1, NDAYS + 1):
    tI = lamI[d] / I0; tE = lamE[d] / E0
    dayH = np.zeros(N); dayHL = np.zeros(N)
    for nb in NEIGHBOURS:
        s = S_ITURI[nb]
        traj = (s * tI + (1 - s) * tE) ** EXPO_ETA
        lam_day = (LAM0[nb] / 7.0) * M * EPS[nb] * traj
        H[nb] += lam_day
        dayH += lam_day
    # only importation hazard that has matured LOCAL_LAG_D days can have produced a CONFIRMED
    # locally acquired case by this horizon; it does so with probability Q_LOCAL[nb]
    for nb in NEIGHBOURS:
        dm = d - LOCAL_LAG_D
        if dm >= 1:
            s = S_ITURI[nb]
            trajm = (s * (lamI[dm] / I0) + (1 - s) * (lamE[dm] / E0)) ** EXPO_ETA
            lam_m = (LAM0[nb] / 7.0) * M * EPS[nb] * trajm * Q_LOCAL[nb]
            HL[nb] += lam_m
            dayHL += lam_m
    H_any += dayH; HL_any += dayHL
    if kh < 4 and d == DFA[kh]:
        for nb in NEIGHBOURS:
            PIMP[nb][kh] = float((1.0 - np.exp(-H[nb])).mean())
            PLOC[nb][kh] = float((1.0 - np.exp(-HL[nb])).mean())
            assert np.all(HL[nb] <= H[nb] + 1e-12)
        PIMP["ANY_NEIGHBOUR"][kh] = float((1.0 - np.exp(-H_any)).mean())
        PLOC["ANY_NEIGHBOUR"][kh] = float((1.0 - np.exp(-HL_any)).mean())
        kh += 1
assert kh == 4

os.makedirs(f"{OUT}/spread", exist_ok=True)
ORDER = sorted(NEIGHBOURS, key=lambda nb: -LAM0[nb]) + ["ANY_NEIGHBOUR"]
SP = {}
for nb in ORDER:
    for k in range(4):
        SP[(nb, "imported_case", k)] = round(float(PIMP[nb][k]), 3)
        SP[(nb, "local_transmission", k)] = round(float(PLOC[nb][k]), 3)
# round first, then re-impose max_i <= ANY <= min(1, sum_i) on the WRITTEN values
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(SP[(nb, ev, k)] for nb in NEIGHBOURS)
        sm = min(1.0, round(sum(SP[(nb, ev, k)] for nb in NEIGHBOURS), 3))
        SP[("ANY_NEIGHBOUR", ev, k)] = round(min(max(SP[("ANY_NEIGHBOUR", ev, k)], mx), sm), 3)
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
lg_ = lambda p: math.log(p / (1 - p))
inv = lambda x: 1.0 / (1.0 + np.exp(-x))
cfr_true = inv(RNG.normal(lg_(CFR_TRUE_MED), CFR_TRUE_SIG, NU))
rho_D = inv(RNG.normal(lg_(RHO_D_MED), RHO_D_SIG, NU))
cfr_obs = CFR_OBS_USE * np.exp(RNG.normal(0.0, CFR_OBS_CV, NU))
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
# 8.  LATE REPORTING   (recent-week backfill; cohort = the 7 days ending 2026-10-25)
# =============================================================================================
S = LR_NSCEN

def _gammainc(a, x, nit=400):
    """Regularised lower incomplete gamma P(a, x), vectorised in x for a scalar shape a.
       Series for x < a+1, continued fraction otherwise (Numerical Recipes 6.2)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    gln = math.lgamma(a)
    small = x < a + 1.0
    xs = x[small]
    if xs.size:
        ap = np.full(xs.shape, a); dl = np.full(xs.shape, 1.0 / a); s = dl.copy()
        for _ in range(nit):
            ap += 1.0; dl *= xs / ap; s += dl
        out[small] = s * np.exp(-xs + a * np.log(np.maximum(xs, 1e-300)) - gln)
    xb = x[~small]
    if xb.size:
        FP = 1e-300
        b = xb + 1.0 - a; c = np.full(xb.shape, 1.0 / FP); dd = 1.0 / b; h = dd.copy()
        for i in range(1, nit + 1):
            an = -i * (i - a)
            b += 2.0
            dd = an * dd + b; dd = np.where(np.abs(dd) < FP, FP, dd)
            c = b + an / c; c = np.where(np.abs(c) < FP, FP, c)
            dd = 1.0 / dd; h *= dd * c
        out[~small] = 1.0 - np.exp(-xb + a * np.log(xb) - gln) * h
    return np.clip(out, 0.0, 1.0)

def _gcdf(t, mean, sd, scale):
    k = (mean / sd) ** 2
    theta = (sd ** 2 / mean) * scale
    return np.where(t <= 0.0, 0.0, _gammainc(k, np.maximum(t, 0.0) / theta))

def cohort(metric):
    """Fractions of the EVENTUALLY-REPORTED cohort (onsets / dates of death 2026-10-19..10-25),
       computed exactly per scenario from the mixture delay CDF (no member-level sampling)."""
    sig = LR_SIGMA_C if metric == "cases" else LR_SIGMA_D
    scale = np.exp(RNG.normal(0.0, sig, S))
    lump = RNG.random(S) < LR_P_LUMP
    scale = np.where(lump, scale * (1.0 + RNG.uniform(LR_LUMP_LO, LR_LUMP_HI, S)), scale)
    if metric == "cases":
        sh = POSTMORTEM_SHARE_CASES                     # confirmed only at or after death
        a_mean, a_sd, b_mean, b_sd = C_ALIVE_MEAN, C_ALIVE_SD, C_DEAD_MEAN, C_DEAD_SD
    else:
        sh = COMM_SHARE_WIN                             # community death -> post-mortem swab
        a_mean, a_sd, b_mean, b_sd = D_CTE_MEAN, D_CTE_SD, D_COMM_MEAN, D_COMM_SD

    def R(T):
        tot = np.zeros(S)
        for dd in range(7):
            t = T - dd
            main = (1 - sh) * _gcdf(t, a_mean, a_sd, scale) + sh * _gcdf(t, b_mean, b_sd, scale)
            adm = _gcdf(t, ADMIN_MEAN, ADMIN_SD, scale)
            tot += (1 - ADMIN_W) * main + ADMIN_W * adm
        return tot / 7.0

    Rv = [R(6.0 + 7.0 * k) for k in range(5)]      # by 10-25, 11-01, 11-08, 11-15, 11-22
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
print("=" * 100)
print(f"forecast_date {FORECAST_DATE}   anchor {ANCHOR_DATE}  {C0} cases / {DD0} deaths   "
      f"cutoff {CUTOFF}")
print(f"anchor-week latent level: Ituri {I0_MU:.1f} + extension {E0_MU:.1f} = "
      f"{I0_MU+E0_MU:.1f} cases/week ({(I0_MU+E0_MU)/7:.2f}/day); death ratio rho0 {RHO0:.4f} "
      f"(level {LEVEL_FIT_D:.1f} deaths/week)")
print(f"anchor growth r0 (national, per week): mean {r0.mean():+.5f}  "
      f"[{np.quantile(r0,0.05):+.4f},{np.quantile(r0,0.95):+.4f}]   Rt proxy {Rt(r0.mean()/7):.3f}")
print(f"relaxation target r_inf {R_INF_MU:+.3f}/week (Rt {Rt(R_INF_MU/7):.3f}), "
      f"phi ~ U({PHI_LO},{PHI_HI})")
print("\nNUMBERS (median [lo90, hi90])")
for k in range(4):
    print(f"  {HLAB[k]} {HZ[k]} (+{DFA[k]} d, block {BLOCK_LEN[k]} d)  "
          f"new cases {np.median(new_c[:,k]):6.0f} "
          f"[{np.quantile(new_c[:,k],0.05):5.0f},{np.quantile(new_c[:,k],0.95):5.0f}]   "
          f"new deaths {np.median(new_d[:,k]):5.0f} "
          f"[{np.quantile(new_d[:,k],0.05):4.0f},{np.quantile(new_d[:,k],0.95):4.0f}]   "
          f"cum cases {np.median(cum_c[:,k]):6.0f}  cum deaths {np.median(cum_d[:,k]):6.0f}")
print("\nTURNING POINTS")
for metric in ("cases", "deaths"):
    for k in range(4):
        r = TP[(metric, HLAB[k])]
        print(f"  {metric:6s} {HLAB[k]}  cont {r['continued_trend']:.2f}  "
              f"any {r['any_substantial_change']:.2f}  (plateau {r['plateau']:.2f}, "
              f"peak_decline {r['peak_decline']:.2f}, reacc {r['reacceleration']:.2f})")
print(f"\nSPILLOVER  exposure-weighted zero-run {T_EXPOSURE:.2f} weeks -> zero-count posterior "
      f"mean lambda_A {LAM_A:.4f}/wk; export-channel component lambda_B {LAM_B:.4f}/wk; "
      f"blend ({W_ZERO:.2f}/{1-W_ZERO:.2f}) LAM_ANY_TARGET {LAM_ANY_TARGET:.4f}/wk")
for nb in ORDER:
    lam = f"lam {LAM0[nb]:.4f}" if nb != "ANY_NEIGHBOUR" else "hazard  -   "
    print(f"  {nb:26s} {lam}  imported " +
          "  ".join(f"{SP[(nb,'imported_case',k)]:.3f}" for k in range(4)) +
          "   local " + "  ".join(f"{SP[(nb,'local_transmission',k)]:.3f}" for k in range(4)))
for ev in ("imported_case", "local_transmission"):
    print(f"  bounds at +4 [{ev}]: max_i {max(SP[(nb,ev,3)] for nb in NEIGHBOURS):.3f} <= ANY "
          f"{SP[('ANY_NEIGHBOUR',ev,3)]:.3f} <= sum "
          f"{min(1.0,sum(SP[(nb,ev,3)] for nb in NEIGHBOURS)):.3f}")
print("\nUNDERREPORTING (reporting_rate median [lo90,hi90]; factor median)")
for metric in ("cases", "deaths"):
    q = UR[metric]
    print(f"  {metric:6s} rate {q[9]:.3f} [{q[0]:.3f},{q[18]:.3f}]   "
          f"underreporting_rate {1-q[9]:.3f}   factor {1/q[9]:.2f}")
print(f"  implied CFR_true = CFR_obs * rho_C/rho_D = {CFR_OBS_USE:.4f} * "
      f"{UR['cases'][9]:.3f}/{UR['deaths'][9]:.3f} = "
      f"{CFR_OBS_USE*UR['cases'][9]/UR['deaths'][9]:.3f}")
print("\nLATE REPORTING (medians)")
for metric in ("cases", "deaths"):
    u, la, st = LRQ[metric]
    print(f"  {metric:6s} unreported_this_week {u[9]:.3f}   late +1..+4 " +
          " ".join(f"{la[9][k]:.3f}" for k in range(4)) +
          "   still +1..+4 " + " ".join(f"{st[9][k]:.3f}" for k in range(4)))
    print(f"         sum of medians {la[9].sum()+st[9][3]:.3f} vs unreported {u[9]:.3f}")
    print(f"         implied share of the cohort's TRUE {metric} reported by +k: " +
          " ".join(f"{UR[metric][9]*(1-st[9][k]):.3f}" for k in range(4)))
print("=" * 100)
