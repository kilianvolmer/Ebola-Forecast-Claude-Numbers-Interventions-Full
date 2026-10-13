#!/usr/bin/env python3
"""
COMBINED (all-target) BDBV forecast set for DR Congo, run date 2026-10-13.

Writes the five CSVs under forecasts/all/:
    numbers/2026-10-13_full.csv               16 rows
    turning_points/2026-10-13_full.csv        40 rows
    spread/2026-10-13_full.csv                80 rows
    underreporting/2026-10-13_full.csv         6 rows
    future_underreporting/2026-10-13_full.csv 18 rows

ONE shared frame, ONE latent predictive distribution behind Numbers and Turning points.
Deterministic: numpy seed 20261013. Every judgement call is a NAMED PARAMETER below.

Current-outbreak figures come only from the repository (see diagnostics_2026-10-13.py for the
provenance and the five reconciliations). External sources are used for method, parameters and
external checks only and are listed in the reasoning file.
"""
import csv, json, math, os, datetime as dt
import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
D = lambda s: dt.date.fromisoformat(s)
RNG = np.random.default_rng(20261013)

# ============================================================================================
# 0.  SHARED FRAME  (derived once; identical in every CSV that carries these columns)
# ============================================================================================
FORECAST_DATE = D("2026-10-13")            # pipeline runtime contract (current UTC date)
CUTOFF        = "2026-10-13T00:00Z"        # pipeline runtime contract
COUNTRY       = "DRC"

cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))

ANCHOR_DATE = max(max(cases), max(deaths))          # latest date the series reports either metric
C0, DD0 = cases[ANCHOR_DATE], deaths[ANCHOR_DATE]
assert ANCHOR_DATE == D("2026-10-10") and (C0, DD0) == (8978, 4336)

# first four Sundays strictly after forecast_date
HZ = []
d = FORECAST_DATE + dt.timedelta(days=1)
while len(HZ) < 4:
    if d.weekday() == 6:
        HZ.append(d)
    d += dt.timedelta(days=1)
assert HZ == [D("2026-10-18"), D("2026-10-25"), D("2026-11-01"), D("2026-11-08")]
DFA = [(h - ANCHOR_DATE).days for h in HZ]                 # 8, 15, 22, 29
assert DFA == [8, 15, 22, 29]
HLAB = ["+1", "+2", "+3", "+4"]

# latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == D("2026-10-11")
HWE = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in (1, 2, 3, 4)]
assert HWE == HZ                                           # asserted, not assumed

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

QNAMES = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]) / 100.0

# ============================================================================================
# 1.  MEASURED INPUTS  (all from the repository; see diagnostics_2026-10-13.py)
# ============================================================================================
# anchor week = the seven PUBLISHED sitrep days 2026-10-04 .. 2026-10-10 (INSP n 143-149).
# Every one of these seven daily counts is corroborated by the same day's provincial laboratory
# table (positives == new confirmed cases on all 64 province-days checked).
ANCHOR_WEEK_CASES   = 434          # 59+62+63+59+58+69+64
ANCHOR_WEEK_DEATHS  = 222          # 34+30+27+37+33+40+21
ITURI_WEEK          = 212          # 23+30+33+29+20+47+30
EXT_WEEK            = ANCHOR_WEEK_CASES - ITURI_WEEK      # 222  (NK 187, HU 22, Tshopo 10, BU 3)
COMMUNITY_DEATHS_WK = 143          # community post-mortem-swab confirmed deaths, anchor week
INTRA_CTE_DEATHS_WK = 79
PREV_WEEK_CASES     = 477          # 2026-09-27..10-03, contains the 2026-10-03 residual (102)
assert ITURI_WEEK + EXT_WEEK == ANCHOR_WEEK_CASES
assert COMMUNITY_DEATHS_WK + INTRA_CTE_DEATHS_WK == ANCHOR_WEEK_DEATHS

LAM_I0_WEEK = ITURI_WEEK / 7.0     # 30.2857 /day
LAM_E0_WEEK = EXT_WEEK   / 7.0     # 31.7143 /day
LAM_0_WEEK  = ANCHOR_WEEK_CASES / 7.0   # 62.0000 /day

# generation interval (WHO Ebola Response Team, NEJM 2014;371:1481-95) -> Rt from r
GI_MEAN, GI_SD = 15.3, 9.3
GI_A, GI_B = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2
def Rt(r):
    v = 1.0 + r / GI_B
    return v ** GI_A if v > 0 else float("nan")

# ============================================================================================
# 2.  NAMED PARAMETERS OF THE LATENT MODEL  (Numbers + Turning points)
# ============================================================================================
NDRAW   = 300_000
NDAYS   = DFA[-1]                 # 29 forecast days, 2026-10-11 .. 2026-11-08

# --- component growth rates at the anchor -----------------------------------------------------
# Measured, split-invariant, published-day benchmarks (diagnostics section 5/6):
#   Ituri      r7 -0.02403  r14 -0.01148  midpoint -0.01775   positivity-adjusted r7 -0.02857
#   extension  r7 +0.02476  r14 +0.01640  midpoint +0.02058   positivity-adjusted r7 +0.01852
R_I_MU,  R_I_SD  = -0.0200, 0.0175      # between Ituri's 7d/14d midpoint and its adjusted rate
R_I_LO,  R_I_HI  = -0.055, 0.030
R_E_MU,  R_E_SD  = +0.0165, 0.0210      # just below the extension's midpoint AND its adjusted rate
R_E_LO,  R_E_HI  = -0.040, 0.060
# long-run rate the two components relax toward: the 28/35/42-day log-linear fits
# (+0.00172 / -0.00742 / -0.00766, mean -0.00446) and the 28d-on-28d level ratio (-0.00849)
R_INF_MU, R_INF_SD = -0.0060, 0.0115
R_INF_LO, R_INF_HI = -0.035, 0.020
TAU_LO, TAU_HI     = 10.0, 26.0         # relaxation time, days
CAP_MU, CAP_SD     = math.log(330.0), 0.32   # soft reporting ceiling, cases/day (network >4700/day)

# --- change point -----------------------------------------------------------------------------
P_CHANGE   = 0.56
CP_T_LO, CP_T_HI = 0.5, 24.0
BRANCHES = [
    # name,                 share of P_CHANGE,  d_Ituri,  d_extension
    ("control_consolidates",      0.24 / 0.56, -0.0220, -0.0300),
    ("north_kivu_escalation",     0.19 / 0.56, +0.0040, +0.0235),
    ("ituri_rebound",             0.13 / 0.56, +0.0400, +0.0040),
]
assert abs(sum(b[1] for b in BRANCHES) - 1.0) < 1e-12

# --- deaths ------------------------------------------------------------------------------------
W_SAME   = 0.655        # between the anchor week's community-swab share 0.6441 and the 14-day 0.6708
CFR_MU, CFR_SD = 0.4910, 0.0470     # blend-unit CFR: anchor wk 0.4946, prev wk 0.4747, 14 d 0.4856
CFR_LO, CFR_HI = 0.335, 0.660
CFR_BAND = (0.330, 0.548)           # BDBV confirmed-case reference band (MacNeil 2010; Kratz 2015)

# --- reporting noise ----------------------------------------------------------------------------
NB_K_C, NB_K_D = 19.0, 16.0         # window-level negative-binomial dispersion
RETRO_C, RETRO_D = 1.005, 1.008     # routine retrospective add-on
P_LUMP, LUMP_LO, LUMP_HI = 0.13, 0.006, 0.055   # lumpy harmonisation event
IMMATURITY = [0.013, 0.052, 0.100, 0.153]       # extra log-scale SD at +1..+4

# --- turning-point classification ---------------------------------------------------------------
TP_DELTA = 0.045        # "decisive turn" threshold: +/-4.5 % per week beyond BOTH references

# --- underreporting (present-state nowcast) ------------------------------------------------------
UR_MEDIAN_C, UR_SIGMA_C = 0.562, 0.462
UR_MEDIAN_D, UR_SIGMA_D = 0.640, 0.482

# --- late reporting --------------------------------------------------------------------------
LR_NSCEN   = 200_000
ADMIN_W    = 0.07                    # administrative / zone-reporting-gap arm
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0
C_ALIVE_MEAN, C_ALIVE_SD = 4.0, 3.0
C_DEAD_MEAN,  C_DEAD_SD  = 10.5, 4.5
D_CTE_MEAN,   D_CTE_SD   = 0.6, 0.8
D_COMM_MEAN,  D_COMM_SD  = 2.8, 2.6
LR_SIGMA_C, LR_SIGMA_D   = 0.33, 0.35
LR_P_LUMP, LR_LUMP_LO, LR_LUMP_HI = 0.19, 0.25, 0.90
POSTMORTEM_SHARE_CASES = COMMUNITY_DEATHS_WK / ANCHOR_WEEK_CASES     # 0.32949
COMMUNITY_SHARE_DEATHS = COMMUNITY_DEATHS_WK / ANCHOR_WEEK_DEATHS    # 0.64414

# --- spillover --------------------------------------------------------------------------------
OUTBREAK_START = D("2026-05-14")
UGANDA_LAST_CASE = D("2026-06-21")
SI_DETECT_LAG, SI_SCALE = 4.0, 18.5      # onward-generation-and-detection clock, days
UG_CORRIDOR   = 1.35          # Beni/Rwenzori corridor multiplier on Uganda's own Laplace hazard
UG_P_TRANSIT  = 0.075         # P(>=1 confirmed Ugandan case from the 2-3 Oct Kampala/Entebbe
                              #   transit of the Kenya case, or the 5 Oct PK5 driver), by +4
UG_FTRANSIT   = [0.45, 0.80, 0.95, 1.00]   # incubation+detection accrual of that one-off hazard
UG_TRANSIT_LOCAL_SHARE = 0.90 # share of transit-derived Ugandan cases that are locally ACQUIRED
# relative exposure weight of each never-affected neighbour against the Laplace frequency null
# (1.0 = an average never-affected neighbour at the outbreak's to-date mean intensity)
NB_W = {"South Sudan": 10.70,               # Haut-Uele/Dungu axis; Dungu silent 22 d, HU flat
        "Central African Republic": 6.20,   # Bas-Uele's new Dakwa zone; Buta origin of the Kenya
                                            #   case; Sud Ubangi in a 3-day data blackout
        "Rwanda": 5.60,                     # North Kivu +20%, but the active axis stays north
        "Republic of the Congo": 4.20,      # Ubangi river corridor + Tshopo doubling 5 -> 10
        "Burundi": 1.45, "Tanzania": 1.05,
        "Zambia": 0.48, "Angola": 0.40}
NB_C = {"Uganda": 0.28, "South Sudan": 0.38, "Rwanda": 0.18,
        "Central African Republic": 0.36, "Republic of the Congo": 0.30,
        "Burundi": 0.26, "Tanzania": 0.20, "Zambia": 0.22, "Angola": 0.24}
NB_PROFILE = {"Uganda": "const", "South Sudan": "slow", "Rwanda": "fast",
              "Central African Republic": "slow", "Republic of the Congo": "slow",
              "Burundi": "slow", "Tanzania": "fast", "Zambia": "fast", "Angola": "fast"}
P_FLOOR = 0.001

# ============================================================================================
# 3.  THE LATENT MODEL
# ============================================================================================
def tnorm(mu, sd, lo, hi, n):
    x = RNG.normal(mu, sd, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = RNG.normal(mu, sd, int(bad.sum()))
        bad = (x < lo) | (x > hi)
    return x

r_I   = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI, NDRAW)
r_E   = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI, NDRAW)
r_inf = tnorm(R_INF_MU, R_INF_SD, R_INF_LO, R_INF_HI, NDRAW)
tau   = RNG.uniform(TAU_LO, TAU_HI, NDRAW)
cap   = np.exp(RNG.normal(CAP_MU, CAP_SD, NDRAW))
cfr   = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI, NDRAW)

# change point
u = RNG.random(NDRAW)
has_cp = u < P_CHANGE
bsel = RNG.choice(len(BRANCHES), NDRAW, p=[b[1] for b in BRANCHES])
d_I = np.where(has_cp, np.array([b[2] for b in BRANCHES])[bsel], 0.0)
d_E = np.where(has_cp, np.array([b[3] for b in BRANCHES])[bsel], 0.0)
t_cp = np.where(has_cp, RNG.uniform(CP_T_LO, CP_T_HI, NDRAW), np.inf)

# week-centring: a week average belongs to the week's MIDPOINT, 3 days before the anchor day
lamI0 = LAM_I0_WEEK * np.exp(3.0 * r_I)
lamE0 = LAM_E0_WEEK * np.exp(3.0 * r_E)
lam0  = lamI0 + lamE0
r_pre = (lamI0 * r_I + lamE0 * r_E) / lam0          # path's own day-0 incidence-weighted rate
g_now = np.exp(7.0 * r_pre)                         # path's own current weekly growth factor

t_grid = np.arange(1, NDAYS + 1, dtype=float)
lam  = np.empty((NDRAW, NDAYS), dtype=np.float32)
logI = np.zeros(NDRAW); logE = np.zeros(NDRAW)
prev = 0.0
for j, t in enumerate(t_grid):
    rI = r_inf + (r_I - r_inf) * np.exp(-(t - 1.0) / tau) + np.where(t >= t_cp, d_I, 0.0)
    rE = r_inf + (r_E - r_inf) * np.exp(-(t - 1.0) / tau) + np.where(t >= t_cp, d_E, 0.0)
    dtstep = t - prev; prev = t
    logI += rI * dtstep
    logE += rE * dtstep
    tot = lamI0 * np.exp(logI) + lamE0 * np.exp(logE)
    lam[:, j] = tot / (1.0 + (tot / cap) ** 3) ** (1.0 / 3.0)       # soft ceiling
lam64 = lam.astype(np.float64)

# pre-anchor arm for the 7-day-lagged intra-CTE death component: the path's own smooth
# back-projection lam(s) = lam(0)*exp(s*r_pre) for s <= 0 (this deliberately does NOT import the
# 2026-10-03 residual, whose split is uncertain; over any 7-day window it reproduces the
# measured anchor-week mean of 62.00/day).
def lam_at(j):            # j = day index, 1-based; j<=0 -> back-projection
    if j >= 1:
        return lam64[:, j - 1]
    return lam0 * np.exp((j) * r_pre)

mu_death_daily = np.empty((NDRAW, NDAYS))
for j in range(1, NDAYS + 1):
    mu_death_daily[:, j - 1] = cfr * (W_SAME * lam_at(j) + (1.0 - W_SAME) * lam_at(j - 7))

# ---- window means ----------------------------------------------------------------------------
bnds = [(1, DFA[0])] + [(DFA[k - 1] + 1, DFA[k]) for k in range(1, 4)]
mu_c = np.column_stack([lam64[:, a - 1:b].sum(axis=1) for a, b in bnds])
mu_d = np.column_stack([mu_death_daily[:, a - 1:b].sum(axis=1) for a, b in bnds])

# ---- reporting noise -------------------------------------------------------------------------
lump_c = np.where(RNG.random(NDRAW) < P_LUMP, 1.0 + RNG.uniform(LUMP_LO, LUMP_HI, NDRAW), 1.0)
lump_d = np.where(RNG.random(NDRAW) < P_LUMP, 1.0 + RNG.uniform(LUMP_LO, LUMP_HI, NDRAW), 1.0)
z_imm_c, z_imm_d = RNG.standard_normal(NDRAW), RNG.standard_normal(NDRAW)

new_c = np.empty((NDRAW, 4), dtype=np.int64)
new_d = np.empty((NDRAW, 4), dtype=np.int64)
for k in range(4):
    s = IMMATURITY[k]
    mc = mu_c[:, k] * RETRO_C * lump_c * np.exp(s * z_imm_c - 0.5 * s * s)
    md = mu_d[:, k] * RETRO_D * lump_d * np.exp(s * z_imm_d - 0.5 * s * s)
    # negative binomial as gamma-Poisson at the window level
    gc = RNG.gamma(NB_K_C, mc / NB_K_C)
    gd = RNG.gamma(NB_K_D, md / NB_K_D)
    new_c[:, k] = RNG.poisson(gc)
    new_d[:, k] = RNG.poisson(gd)

cum_c = C0 + np.cumsum(new_c, axis=1)      # identity holds on EVERY path
cum_d = DD0 + np.cumsum(new_d, axis=1)

# ============================================================================================
# 4.  NUMBERS CSV
# ============================================================================================
def qrow(samples):
    return [int(round(v)) for v in np.quantile(samples, QP)]

num_rows = []
for k in range(4):
    for metric, nv, cv in (("cases", new_c[:, k], cum_c[:, k]),
                           ("deaths", new_d[:, k], cum_d[:, k])):
        for typ, arr in (("new", nv), ("cumulative", cv)):
            num_rows.append(dict(forecast_date=FORECAST_DATE, anchor_date=ANCHOR_DATE,
                                 days_from_anchor=DFA[k], country=COUNTRY, metric=metric,
                                 type=typ, horizon=HLAB[k], horizon_date=HZ[k],
                                 q=qrow(arr)))
# enforce the +1 identity exactly at every quantile (it already holds; assert rather than patch)
for metric, nv, cv in (("cases", new_c[:, 0], cum_c[:, 0]), ("deaths", new_d[:, 0], cum_d[:, 0])):
    a0 = C0 if metric == "cases" else DD0
    assert all(abs((a0 + qn) - qc) <= 0 for qn, qc in zip(qrow(nv), qrow(cv))), metric

NUM_HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
           "horizon","horizon_date"] + QNAMES
os.makedirs(f"{OUT}/numbers", exist_ok=True)
with open(f"{OUT}/numbers/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(NUM_HDR)
    order = [(k, m, t) for k in range(4) for m in ("cases", "deaths") for t in ("new", "cumulative")]
    for (k, m, t) in order:
        r = next(x for x in num_rows if x["horizon"] == HLAB[k] and x["metric"] == m and x["type"] == t)
        w.writerow([r["forecast_date"], r["anchor_date"], r["days_from_anchor"], r["country"],
                    r["metric"], r["type"], r["horizon"], r["horizon_date"]] + r["q"])

# ============================================================================================
# 5.  TURNING POINTS  (from the SAME latent paths)
# ============================================================================================
# endpoint weekly growth factor of each metric's OWN new-count flow
def classify(gbar, gnow):
    """Four mutually exclusive regimes from the net change at the endpoint of +k vs now.
       References: C = ln g_now (the current regime) and P = 0 (an exact plateau).
       reacceleration : ln gbar >  max(C,P) + TP_DELTA     (decisive upward turn)
       peak_decline   : ln gbar <  min(C,P) - TP_DELTA     (decisive downward turn)
       otherwise      : nearest reference wins -> continued_trend if |ln gbar - C| <= |ln gbar - P|
                        else plateau.
       This stays well defined when g_now is itself near 1 (as it is this week); the
       continued_trend / plateau boundary is then the geometric midpoint sqrt(g_now)."""
    lg, C = np.log(gbar), np.log(gnow)
    hi = np.maximum(C, 0.0) + TP_DELTA
    lo = np.minimum(C, 0.0) - TP_DELTA
    reacc = lg > hi
    peak  = lg < lo
    mid   = ~reacc & ~peak
    cont  = mid & (np.abs(lg - C) <= np.abs(lg))
    plat  = mid & ~cont
    return cont, plat, peak, reacc

tp_rows = []
TP = {}
for metric in ("cases", "deaths"):
    if metric == "cases":
        flow0 = lam0
        flow_k = [lam64[:, DFA[k] - 1] for k in range(4)]
        gnow = g_now
    else:
        # the DEATH regime is measured on the death flow mu(t) = W*lam(t) + (1-W)*lam(t-7),
        # against the same flow a week earlier -- i.e. each metric's regime comes from its OWN
        # series.  A change point therefore reaches the death series diluted by (1-W_SAME)
        # and delayed by seven days; no hand-set attenuation is applied.
        flow0 = W_SAME * lam_at(0) + (1.0 - W_SAME) * lam_at(-7)
        f_m7 = W_SAME * lam_at(-7) + (1.0 - W_SAME) * lam_at(-14)
        flow_k = [mu_death_daily[:, DFA[k] - 1] / cfr for k in range(4)]   # CFR cancels
        gnow = flow0 / f_m7
    for k in range(4):
        gbar = (flow_k[k] / flow0) ** (7.0 / DFA[k])
        cont, plat, peak, reacc = classify(gbar, gnow)
        p = dict(continued_trend=cont.mean(), plateau=plat.mean(),
                 peak_decline=peak.mean(), reacceleration=reacc.mean())
        # round to 2 dp, keep the partition exact after rounding
        rp = {kk: round(v, 2) for kk, v in p.items()}
        drift = round(1.0 - sum(rp.values()), 2)
        if abs(drift) >= 0.005:
            biggest = max(rp, key=lambda kk: p[kk])
            rp[biggest] = round(rp[biggest] + drift, 2)
        rp["any_substantial_change"] = round(rp["plateau"] + rp["peak_decline"]
                                             + rp["reacceleration"], 2)
        rp["continued_trend"] = round(1.0 - rp["any_substantial_change"], 2)
        TP[(metric, HLAB[k])] = rp
        for ev in ("continued_trend", "any_substantial_change", "plateau",
                   "peak_decline", "reacceleration"):
            tp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, metric, ev,
                            HLAB[k], HZ[k], f"{rp[ev]:.2f}"])

TP_HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
          "horizon","horizon_date","probability"]
os.makedirs(f"{OUT}/turning_points", exist_ok=True)
with open(f"{OUT}/turning_points/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(TP_HDR)
    for r in tp_rows:
        w.writerow(r)

# ============================================================================================
# 6.  SPILLOVER
# ============================================================================================
mean_path = lam64.mean(axis=0)
cum_flow = np.cumsum(mean_path)
F = [cum_flow[DFA[k] - 1] / cum_flow[-1] for k in range(4)]            # derived, not chosen
F_fast = [1.0 - (1.0 - f) ** 1.30 for f in F]
F_slow = [f ** 1.25 for f in F]
F_slow[-1] = F_fast[-1] = F[-1] = 1.0
PROFILES = {"const": F, "fast": F_fast, "slow": F_slow}
TAU_SI = [1.0 - math.exp(-max(0.0, t - SI_DETECT_LAG) / SI_SCALE) for t in DFA]

DAYS_SINCE_START = (ANCHOR_DATE - OUTBREAK_START).days                 # 149
INTENSITY = (ANCHOR_WEEK_CASES / 7.0) / (C0 / DAYS_SINCE_START)        # 1.0290
WEEKS_WINDOW = DFA[-1] / 7.0                                           # 4.142857

# Uganda: Laplace on its OWN realised silent period, scaled by intensity and the corridor factor
UG_SILENT_WEEKS = (ANCHOR_DATE - UGANDA_LAST_CASE).days / 7.0          # 15.857
h_ug = 0.5 / (UG_SILENT_WEEKS + 1.0) * INTENSITY * UG_CORRIDOR
p_ug_bg4 = 1.0 - (1.0 - h_ug) ** WEEKS_WINDOW

# the eight never-affected neighbours: Laplace frequency null x intensity x exposure weight
NEVER = [n for n in NEIGHBOURS if n != "Uganda"]
NULL_COUNTRY_WEEKS = len(NEVER) * DAYS_SINCE_START / 7.0               # 170.29
h_null = 0.5 / (NULL_COUNTRY_WEEKS + 1.0)                              # per country-week
LAM_BASE = h_null * INTENSITY * WEEKS_WINDOW

imported, local = {}, {}
for n in NEVER:
    p4 = 1.0 - math.exp(-LAM_BASE * NB_W[n])
    prof = PROFILES[NB_PROFILE[n]]
    imported[n] = [1.0 - (1.0 - p4) ** prof[k] for k in range(4)]
    local[n] = [imported[n][k] * NB_C[n] * TAU_SI[k] for k in range(4)]
prof = PROFILES[NB_PROFILE["Uganda"]]
imp_bg = [1.0 - (1.0 - p_ug_bg4) ** prof[k] for k in range(4)]
imp_tr = [UG_P_TRANSIT * UG_FTRANSIT[k] for k in range(4)]
imported["Uganda"] = [1.0 - (1.0 - imp_bg[k]) * (1.0 - imp_tr[k]) for k in range(4)]
loc_bg = [imp_bg[k] * NB_C["Uganda"] * TAU_SI[k] for k in range(4)]
loc_tr = [imp_tr[k] * UG_TRANSIT_LOCAL_SHARE for k in range(4)]
local["Uganda"] = [1.0 - (1.0 - loc_bg[k]) * (1.0 - loc_tr[k]) for k in range(4)]

for n in NEIGHBOURS:                                        # floors + monotone + local<=imported
    for k in range(4):
        imported[n][k] = max(P_FLOOR, imported[n][k])
        local[n][k] = max(P_FLOOR, min(local[n][k], imported[n][k]))
    for k in range(1, 4):
        imported[n][k] = max(imported[n][k], imported[n][k - 1])
        local[n][k] = max(local[n][k], local[n][k - 1])

# publish 3 dp first, then build ANY from the PUBLISHED values so the CSV is self-reproducible
imp3 = {n: [round(imported[n][k], 3) for k in range(4)] for n in NEIGHBOURS}
loc3 = {n: [round(local[n][k], 3) for k in range(4)] for n in NEIGHBOURS}
ANY_imp, ANY_loc = [], []
for k in range(4):
    pi = 1.0
    pl = 1.0
    for n in NEIGHBOURS:
        pi *= (1.0 - imp3[n][k]); pl *= (1.0 - loc3[n][k])
    ANY_imp.append(round(1.0 - pi, 3)); ANY_loc.append(round(1.0 - pl, 3))

SP_HDR = ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
          "event","horizon","horizon_date","probability"]
os.makedirs(f"{OUT}/spread", exist_ok=True)
order_n = sorted(NEIGHBOURS, key=lambda n: -imp3[n][3]) + ["ANY_NEIGHBOUR"]
with open(f"{OUT}/spread/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(SP_HDR)
    for n in order_n:
        for k in range(4):
            for ev, tbl in (("imported_case", imp3 if n != "ANY_NEIGHBOUR" else None),
                            ("local_transmission", loc3 if n != "ANY_NEIGHBOUR" else None)):
                if n == "ANY_NEIGHBOUR":
                    v = ANY_imp[k] if ev == "imported_case" else ANY_loc[k]
                else:
                    v = tbl[n][k]
                w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], COUNTRY, n, ev,
                            HLAB[k], HZ[k], f"{v:.3f}"])

# ============================================================================================
# 7.  UNDERREPORTING  (present-state nowcast, no horizons)
# ============================================================================================
from scipy.stats import norm
def logitnorm_q(med, sigma, p):
    mu = math.log(med / (1.0 - med))
    x = mu + sigma * norm.ppf(p)
    return 1.0 / (1.0 + math.exp(-x))

UR_HDR = ["forecast_date","anchor_date","country","metric","quantity"] + QNAMES
os.makedirs(f"{OUT}/underreporting", exist_ok=True)
ur_rows = []
for metric, med, sig in (("cases", UR_MEDIAN_C, UR_SIGMA_C), ("deaths", UR_MEDIAN_D, UR_SIGMA_D)):
    rr = [logitnorm_q(med, sig, p) for p in QP]                     # ascending
    ur = [1.0 - v for v in reversed(rr)]                            # bounds swap sides
    uf = [1.0 / v for v in reversed(rr)]
    ur_rows.append(["cases" if metric == "cases" else "deaths", "reporting_rate",
                    [f"{v:.3f}" for v in rr]])
    ur_rows.append([metric, "underreporting_rate", [f"{v:.3f}" for v in ur]])
    ur_rows.append([metric, "underreporting_factor", [f"{v:.2f}" for v in uf]])
    if metric == "cases":
        UR_MED_C = rr[9]
    else:
        UR_MED_D = rr[9]
with open(f"{OUT}/underreporting/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(UR_HDR)
    for metric, qty, vals in ur_rows:
        w.writerow([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, qty] + vals)

# ============================================================================================
# 8.  LATE REPORTING  (recent-week backfill, cohort week 2026-10-05 .. 2026-10-11)
# ============================================================================================
ARMS_C = [(0.93 * (1.0 - POSTMORTEM_SHARE_CASES), C_ALIVE_MEAN, C_ALIVE_SD),
          (0.93 * POSTMORTEM_SHARE_CASES,         C_DEAD_MEAN,  C_DEAD_SD),
          (ADMIN_W,                               ADMIN_MEAN,   ADMIN_SD)]
ARMS_D = [(0.93 * (1.0 - COMMUNITY_SHARE_DEATHS), D_CTE_MEAN,   D_CTE_SD),
          (0.93 * COMMUNITY_SHARE_DEATHS,         D_COMM_MEAN,  D_COMM_SD),
          (ADMIN_W,                               ADMIN_MEAN,   ADMIN_SD)]
assert abs(sum(a[0] for a in ARMS_C) - 1.0) < 1e-12
assert abs(sum(a[0] for a in ARMS_D) - 1.0) < 1e-12

def G_mix(x, arms, m):
    """mixture CDF of the reporting delay, with the whole delay scale multiplied by m"""
    out = np.zeros_like(m)
    for wgt, mu_, sd_ in arms:
        # lognormal with the given mean/SD, scaled by m
        s2 = math.log(1.0 + (sd_ / mu_) ** 2)
        mu_l = math.log(mu_) - 0.5 * s2
        out += wgt * norm.cdf((np.log(np.maximum(x, 1e-9) / m) - mu_l) / math.sqrt(s2))
    return out

def late_quantiles(arms, sigma):
    z = RNG.standard_normal(LR_NSCEN)
    lump = np.where(RNG.random(LR_NSCEN) < LR_P_LUMP,
                    1.0 + RNG.uniform(LR_LUMP_LO, LR_LUMP_HI, LR_NSCEN), 1.0)
    m = np.exp(sigma * z) * lump
    Phi = []
    for k in range(5):
        acc = np.zeros(LR_NSCEN)
        for a in range(7):
            acc += G_mix(np.full(LR_NSCEN, a + 0.5 + 7.0 * k), arms, m)
        Phi.append(acc / 7.0)
    u0 = 1.0 - Phi[0]
    latek = [Phi[k] - Phi[k - 1] for k in range(1, 5)]
    stillk = [1.0 - Phi[k] for k in range(1, 5)]
    # identities hold EXACTLY on every scenario:
    assert np.max(np.abs(u0 - (sum(latek) + stillk[-1]))) < 1e-9
    for k in range(4):
        assert np.max(np.abs(stillk[k] - (u0 - sum(latek[:k + 1])))) < 1e-9
    return (np.quantile(u0, QP),
            [np.quantile(x, QP) for x in latek],
            [np.quantile(x, QP) for x in stillk],
            float(np.median(u0)))

LR_HDR = ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
          "horizon","horizon_week_ending"] + QNAMES
os.makedirs(f"{OUT}/future_underreporting", exist_ok=True)
LR_SUM = {}
with open(f"{OUT}/future_underreporting/{FORECAST_DATE}_full.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(LR_HDR)
    for metric, arms, sig in (("cases", ARMS_C, LR_SIGMA_C), ("deaths", ARMS_D, LR_SIGMA_D)):
        u0q, lateq, stillq, u0med = late_quantiles(arms, sig)
        LR_SUM[metric] = dict(u0=u0q, late=lateq, still=stillq, u0med=u0med)
        w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                    "unreported_this_week", 0, CURRENT_WEEK_ENDING] + [f"{v:.3f}" for v in u0q])
        for k in range(4):
            w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "late_report_fraction", HLAB[k], HWE[k]] + [f"{v:.3f}" for v in lateq[k]])
        for k in range(4):
            w.writerow([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric,
                        "still_unreported_fraction", HLAB[k], HWE[k]]
                       + [f"{v:.3f}" for v in stillq[k]])

# ============================================================================================
# 9.  CONSOLE SUMMARY  (everything the reasoning file quotes)
# ============================================================================================
print("=" * 100)
print(f"SHARED FRAME  forecast_date {FORECAST_DATE}  cutoff {CUTOFF}  anchor {ANCHOR_DATE} "
      f"= {C0} cases / {DD0} deaths  (crude CFR {DD0/C0:.4f})")
print(f"  horizons {list(zip(HLAB, [str(h) for h in HZ], DFA))}   "
      f"current_week_ending {CURRENT_WEEK_ENDING}")
print(f"  anchor-week level {LAM_0_WEEK:.4f} cases/day (Ituri {LAM_I0_WEEK:.4f} + extension "
      f"{LAM_E0_WEEK:.4f}), {ANCHOR_WEEK_DEATHS/7:.4f} deaths/day")
print()
print("LATENT MODEL")
print(f"  r_I  ~ N({R_I_MU:+.4f}, {R_I_SD}) trunc   r_E ~ N({R_E_MU:+.4f}, {R_E_SD}) trunc")
print(f"  r_inf~ N({R_INF_MU:+.4f}, {R_INF_SD})     tau ~ U({TAU_LO},{TAU_HI})  cap ~ logN(log"
      f"{math.exp(CAP_MU):.0f},{CAP_SD})")
print(f"  incidence-weighted anchor rate r = "
      f"({LAM_I0_WEEK:.4f}*{R_I_MU:+.4f} + {LAM_E0_WEEK:.4f}*{R_E_MU:+.4f}) / {LAM_0_WEEK:.4f} = "
      f"{(LAM_I0_WEEK*R_I_MU + LAM_E0_WEEK*R_E_MU)/LAM_0_WEEK:+.5f}/day  "
      f"(x{math.exp(7*(LAM_I0_WEEK*R_I_MU + LAM_E0_WEEK*R_E_MU)/LAM_0_WEEK):.4f}/week, "
      f"Rt {Rt((LAM_I0_WEEK*R_I_MU + LAM_E0_WEEK*R_E_MU)/LAM_0_WEEK):.3f})")
print(f"  median day-0 level {np.median(lam0):.3f}/day = x{np.median(lam0)/LAM_0_WEEK:.4f} of the "
      f"week average;  median g_now {np.median(g_now):.4f}")
print(f"  change point p={P_CHANGE} at t~U({CP_T_LO},{CP_T_HI}); branches "
      + ", ".join(f"{b[0]} {b[1]*P_CHANGE:.2f} (dI {b[2]:+.4f}, dE {b[3]:+.4f} -> Ituri "
                  f"{R_I_MU+b[2]:+.4f}, ext {R_E_MU+b[3]:+.4f})" for b in BRANCHES))
print()
print("NUMBERS  (median path, per-window)")
print(f"  {'h':>3}{'win d':>7}{'new cases':>11}{'/day':>8}{'cum cases':>11}"
      f"{'new deaths':>12}{'/day':>8}{'cum deaths':>12}{'cumCFR':>9}{'margCFR':>9}")
wlen = [DFA[0]] + [7, 7, 7]
prev_cc, prev_cd = C0, DD0
for k in range(4):
    nc = int(np.median(new_c[:, k])); nd = int(np.median(new_d[:, k]))
    cc = int(np.median(cum_c[:, k])); cd = int(np.median(cum_d[:, k]))
    print(f"  {HLAB[k]:>3}{wlen[k]:>7}{nc:>11}{nc/wlen[k]:>8.1f}{cc:>11}"
          f"{nd:>12}{nd/wlen[k]:>8.1f}{cd:>12}{cd/cc:>9.4f}{nd/nc:>9.4f}")
w90c = [int(np.quantile(cum_c[:, k], .95) - np.quantile(cum_c[:, k], .05)) for k in range(4)]
w90n = [int(np.quantile(new_c[:, k], .95) - np.quantile(new_c[:, k], .05)) for k in range(4)]
rel = [w90n[k] / np.median(new_c[:, k]) for k in range(4)]
print(f"  90% width, cumulative cases: {w90c}")
print(f"  90% width, new cases: {w90n}   relative to median: "
      + " ".join(f"{100*r:.1f}%" for r in rel))

print()
print("BENCHMARK PLACEMENT of the +4 cumulative-case distribution")
def pct_in(v, arr):
    return 100.0 * float((arr <= v).mean())
bl = {}
for nm, r in (("14d-on-14d  +0.00354", 0.00354), ("28d-on-28d  -0.00849", -0.00849),
              ("28-day fit  +0.00172", 0.00172), ("35-day fit  -0.00742", -0.00742),
              ("42-day fit  -0.00766", -0.00766), ("positivity-adjusted -0.00767", -0.00767),
              ("component midpoints +0.00186", 0.00186),
              ("published-day w/w -0.00115", -0.00115),
              ("model anchor rate held constant",
               (LAM_I0_WEEK*R_I_MU + LAM_E0_WEEK*R_E_MU)/LAM_0_WEEK)):
    lv = LAM_0_WEEK * np.exp(3.0 * r)
    tot = sum(lv * math.exp(r * t) for t in range(1, NDAYS + 1))
    bl[nm] = C0 + tot
bl["flat baseline 62.00/day"] = C0 + LAM_0_WEEK * NDAYS
for nm in sorted(bl, key=lambda x: bl[x]):
    print(f"  {nm:<34}{bl[nm]:>9.0f}  pct {pct_in(bl[nm], cum_c[:, 3]):>5.1f}%")
print(f"  {'THIS RUN median':<34}{np.median(cum_c[:,3]):>9.0f}  pct  50.0%")
FLATPCT = pct_in(C0 + LAM_0_WEEK * NDAYS, cum_c[:, 3])
blD = DD0 + (ANCHOR_WEEK_DEATHS / 7.0) * NDAYS
print(f"  deaths flat baseline {ANCHOR_WEEK_DEATHS/7:.2f}/day -> {blD:.0f} at +4, "
      f"pct {pct_in(blD, cum_d[:,3]):.1f}%")

print()
print("TURNING POINTS")
for metric in ("cases", "deaths"):
    print(f"  {metric}:")
    for k in range(4):
        r = TP[(metric, HLAB[k])]
        print(f"    {HLAB[k]}  cont {r['continued_trend']:.2f}  plat {r['plateau']:.2f}  "
              f"peak {r['peak_decline']:.2f}  reacc {r['reacceleration']:.2f}  "
              f"ANY {r['any_substantial_change']:.2f}   "
              f"[decisive turn = peak+reacc {r['peak_decline']+r['reacceleration']:.2f}; "
              f"plat+peak {r['plateau']+r['peak_decline']:.2f}]")
print(f"  median g_now (cases) {np.median(g_now):.4f};  median gbar at +1..+4: "
      + " ".join(f"{np.median((lam64[:,DFA[k]-1]/lam0)**(7.0/DFA[k])):.4f}" for k in range(4)))
f_m7 = W_SAME * lam_at(-7) + (1.0 - W_SAME) * lam_at(-14)
f0d = W_SAME * lam_at(0) + (1.0 - W_SAME) * lam_at(-7)
print(f"  median g_now (deaths) {np.median(f0d/f_m7):.4f};  median gbar at +1..+4: "
      + " ".join(f"{np.median(((mu_death_daily[:,DFA[k]-1]/cfr)/f0d)**(7.0/DFA[k])):.4f}"
                 for k in range(4)))

print()
print("SPILLOVER")
print(f"  F (from the mean latent path) = " + " / ".join(f"{f:.3f}" for f in F)
      + f"   elapsed-time = " + " / ".join(f"{t/DFA[-1]:.3f}" for t in DFA))
print(f"  F_fast = " + " / ".join(f"{f:.3f}" for f in F_fast)
      + "   F_slow = " + " / ".join(f"{f:.3f}" for f in F_slow))
print(f"  tau_SI = " + " / ".join(f"{t:.3f}" for t in TAU_SI))
print(f"  intensity scale = {ANCHOR_WEEK_CASES/7:.4f} / ({C0}/{DAYS_SINCE_START}) = {INTENSITY:.5f}")
print(f"  Uganda: silent {UG_SILENT_WEEKS:.3f} wk -> Laplace {0.5/(UG_SILENT_WEEKS+1):.6f}/wk "
      f"x intensity x corridor {UG_CORRIDOR} = {h_ug:.6f}/wk -> background p(+4) {p_ug_bg4:.4f}; "
      f"transit p {UG_P_TRANSIT} -> total {imp3['Uganda'][3]:.3f}")
print(f"  Laplace frequency null for the 8 never-affected: 0.5/({NULL_COUNTRY_WEEKS:.2f}+1) = "
      f"{h_null:.6f}/country-week; LAM_BASE {LAM_BASE:.6f}")
print(f"  {'neighbour':<28}{'w':>7}{'imp +1':>9}{'+2':>8}{'+3':>8}{'+4':>8}"
      f"{'loc +4':>9}{'c_i':>6} {'profile'}")
for n in order_n[:-1]:
    wv = NB_W.get(n, float('nan'))
    print(f"  {n:<28}{wv:>7.2f}{imp3[n][0]:>9.3f}{imp3[n][1]:>8.3f}{imp3[n][2]:>8.3f}"
          f"{imp3[n][3]:>8.3f}{loc3[n][3]:>9.3f}{NB_C[n]:>6.2f} {NB_PROFILE[n]}")
print(f"  {'ANY_NEIGHBOUR':<28}{'':>7}{ANY_imp[0]:>9.3f}{ANY_imp[1]:>8.3f}{ANY_imp[2]:>8.3f}"
      f"{ANY_imp[3]:>8.3f}{ANY_loc[3]:>9.3f}")
eight = 1.0
for n in NEVER:
    eight *= (1.0 - imp3[n][3])
eight = 1.0 - eight
print(f"  eight never-affected neighbours imply P(any) = {eight:.4f} at +4")
for fac in (1.36, 2.12, 2.45, 2.80):
    lamf = h_null * fac * len(NEVER) * WEEKS_WINDOW
    print(f"    frequency-null benchmark x{fac:.2f}: expected {lamf:.4f} importations, "
          f"P(any) = {1-math.exp(-lamf):.3f}  -> margin {eight/(1-math.exp(-lamf))-1:+.1%}")

print()
print("UNDERREPORTING")
print(f"  cases  median {UR_MED_C:.3f}  50% {logitnorm_q(UR_MEDIAN_C,UR_SIGMA_C,.25):.3f}-"
      f"{logitnorm_q(UR_MEDIAN_C,UR_SIGMA_C,.75):.3f}  90% "
      f"{logitnorm_q(UR_MEDIAN_C,UR_SIGMA_C,.05):.3f}-{logitnorm_q(UR_MEDIAN_C,UR_SIGMA_C,.95):.3f}"
      f"  factor {1/UR_MED_C:.2f}")
print(f"  deaths median {UR_MED_D:.3f}  50% {logitnorm_q(UR_MEDIAN_D,UR_SIGMA_D,.25):.3f}-"
      f"{logitnorm_q(UR_MEDIAN_D,UR_SIGMA_D,.75):.3f}  90% "
      f"{logitnorm_q(UR_MEDIAN_D,UR_SIGMA_D,.05):.3f}-{logitnorm_q(UR_MEDIAN_D,UR_SIGMA_D,.95):.3f}"
      f"  factor {1/UR_MED_D:.2f}")
CFR_TRUE = (DD0 / C0) * UR_MED_C / UR_MED_D
print(f"  implied true CFR = {DD0/C0:.4f} x {UR_MED_C:.3f}/{UR_MED_D:.3f} = {CFR_TRUE:.4f}  "
      f"(BDBV band {CFR_BAND})")
print(f"  epiforecasts reconciliation: their reported share of INFECTIONS 8116/18000 ~ 0.451; "
      f"alpha = 1 - 0.451/{UR_MED_C:.3f} = {1-0.451/UR_MED_C:.3f}")

print()
print("LATE REPORTING  (cohort week 2026-10-05 .. 2026-10-11)")
for metric in ("cases", "deaths"):
    s = LR_SUM[metric]
    print(f"  {metric}: Phi0 = {1-s['u0'][9]:.3f}  unreported_this_week {s['u0'][9]:.3f} "
          f"(90% {s['u0'][0]:.3f}-{s['u0'][18]:.3f})")
    print(f"    late_report   +1..+4 : " + " / ".join(f"{s['late'][k][9]:.3f}" for k in range(4)))
    print(f"    still_unrep.  +1..+4 : " + " / ".join(f"{s['still'][k][9]:.3f}" for k in range(4)))
    ident = sum(s['late'][k][9] for k in range(4)) + s['still'][3][9]
    print(f"    median identity: sum(late)+still_+4 = {ident:.3f} vs u0 = {s['u0'][9]:.3f}")
    rr = UR_MED_C if metric == "cases" else UR_MED_D
    print(f"    implied share of the cohort's TRUE {metric} reported by +k = rate x (1-still): "
          + " / ".join(f"{rr*(1-s['still'][k][9]):.3f}" for k in range(4))
          + f"   (ceiling {rr:.3f})")

print()
print("WRITTEN:")
for p in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    print(f"  {OUT}/{p}/{FORECAST_DATE}_full.csv")
