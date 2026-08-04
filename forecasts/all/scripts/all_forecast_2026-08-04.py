#!/usr/bin/env python3
"""
Combined (one-pass) forecast set for the 2026 Bundibugyo virus disease (BDBV) outbreak
in the Democratic Republic of the Congo, with Uganda carried as a post-declaration
re-introduction watch country.

forecast_date 2026-08-04 | anchor_date 2026-08-02 | current_week_ending 2026-08-02

Produces, in ONE shared frame and from ONE Monte-Carlo ensemble:
  forecasts/all/numbers/2026-08-04_full.csv
  forecasts/all/turning_points/2026-08-04_full.csv
  forecasts/all/spread/2026-08-04_full.csv
  forecasts/all/underreporting/2026-08-04_full.csv
  forecasts/all/future_underreporting/2026-08-04_full.csv

ALL outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv          (INSP SitRep series, via INRB-UMIE/BDBV2026-Data)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{context,spread,npi,pharma}-summaries/*.json    (qualitative, report dates to 2026-08-03)
Methods / epidemiological parameters come from the literature cited in
  forecasts/all/reasoning/2026-08-04_all-forecast-full.md
No outbreak number in this script was taken from the web.

Run:  python3 forecasts/all/scripts/all_forecast_2026-08-04.py
"""
import csv, math, os, datetime as dt
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
OUT = os.path.join(REPO, 'forecasts', 'all')
SEED = 20260804
NDRAW = 200_000
rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------------------
# 1. SHARED FRAME
# ----------------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 8, 4)
ANCHOR_DATE   = dt.date(2026, 8, 2)          # latest reliable cumulative, both countries
CURRENT_WEEK_ENDING = dt.date(2026, 8, 2)    # reporting week ends Sunday (verified below)
HORIZONS = [(f'+{k}', ANCHOR_DATE + dt.timedelta(7 * k), 7 * k) for k in (1, 2, 3, 4)]

AFFECTED = ['DRC']                # Uganda's outbreak was declared over on 2026-07-28
REPORT_COUNTRIES = ['DRC', 'Uganda']
NEIGHBOURS = ['Uganda', 'South Sudan', 'Rwanda', 'Burundi',
              'Central African Republic', 'Republic of the Congo', 'Kenya',
              'Tanzania', 'Zambia', 'Angola']

Q = [5, 25, 50, 75, 95]

# ----------------------------------------------------------------------------------
# 2. EVIDENCE: build the DRC series, strip documented retrospective (batch) reporting
# ----------------------------------------------------------------------------------
drc = {}
with open(os.path.join(REPO, 'data/processed/DRC_numerical_data_daily.csv')) as fh:
    for r in csv.DictReader(fh):
        drc[dt.date.fromisoformat(r['date'])] = (
            int(r['national_cumulative_confirmed_cases']),
            int(r['national_cumulative_confirmed_deaths']))
days = sorted(drc)
assert days[-1] == ANCHOR_DATE, days[-1]
ANCHOR_C, ANCHOR_D = drc[ANCHOR_DATE]          # 3802 confirmed cases / 1707 confirmed deaths

# daily increments, gaps spread evenly over the missing days
daily = {}
for a, b in zip(days, days[1:]):
    n = (b - a).days
    dc = (drc[b][0] - drc[a][0]) / n
    dd = (drc[b][1] - drc[a][1]) / n
    for k in range(1, n + 1):
        daily[a + dt.timedelta(k)] = [dc, dd]

# Retrospective / harmonisation components documented in the repo qualitative summaries.
#  2026-07-22  +272 cases, +174 deaths  (WHO: of the 839 cases / 470 deaths added in the
#              week to 26 Jul, 272 / 174 came from retrospective data reconciliation;
#              INSP's genuine 24-h notification that day was 97 cases -> 369-272 = 97)
#  2026-07-27  +11 deaths   (INSP harmonisation of North Kivu deaths by health zone)
#  2026-07-30  +7  deaths   (7 Haut-Uele deaths under harmonisation integrated)
#  2026-08-02  +5  cases, +13 deaths (North Kivu retrospective reclassification
#              Katwa +6/+14 and Butembo -1/+2 -> 9 earlier deaths attached
#              retrospectively; Haut-Uele cumulative deaths 30 -> 34)
RETRO_C = {dt.date(2026, 7, 22): 272.0, dt.date(2026, 8, 2): 5.0}
RETRO_D = {dt.date(2026, 7, 22): 174.0, dt.date(2026, 7, 27): 11.0,
           dt.date(2026, 7, 30): 7.0,   dt.date(2026, 8, 2): 13.0}
org = {d: [max(0.0, v[0] - RETRO_C.get(d, 0.0)), max(0.0, v[1] - RETRO_D.get(d, 0.0))]
       for d, v in daily.items()}


def wsum(end, key, src):
    return sum(src[end - dt.timedelta(i)][key] for i in range(7))


WEEKS = []
w = dt.date(2026, 5, 31)
while w <= ANCHOR_DATE:
    WEEKS.append((w, wsum(w, 0, daily), wsum(w, 0, org), wsum(w, 1, daily), wsum(w, 1, org)))
    w += dt.timedelta(7)

REP_C_WK, ORG_C_WK = WEEKS[-1][1], WEEKS[-1][2]     # 540 reported / 535 organic cases
REP_D_WK, ORG_D_WK = WEEKS[-1][3], WEEKS[-1][4]     # 270 reported / 239 organic deaths


def loglin(nd, key):
    """least squares on log organic daily incidence; x = 0 at ANCHOR_DATE"""
    xs, ys = [], []
    for i in range(nd):
        d = ANCHOR_DATE - dt.timedelta(i)
        if org[d][key] > 0:
            xs.append(-i); ys.append(math.log(org[d][key]))
    xs = np.array(xs, float); ys = np.array(ys)
    sx, sy = xs.mean(), ys.mean()
    b = ((xs - sx) * (ys - sy)).sum() / ((xs - sx) ** 2).sum()
    a = sy - b * sx
    res = ys - (a + b * xs)
    se = math.sqrt((res ** 2).sum() / (len(xs) - 2) / ((xs - sx) ** 2).sum())
    return b, se, math.exp(a)


FITS = {nd: loglin(nd, 0) for nd in (10, 14, 17, 21, 28, 35, 42)}

# Wallinga & Lipsitch (2007) r -> Rt, gamma generation interval mean 15.3 d, SD 9.3 d
# (WHO Ebola Response Team, NEJM 2014)
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2


def Rt_of_r(r):
    base = 1.0 + r * GI_MEAN / GI_SHAPE
    return base ** GI_SHAPE if base > 0 else float('nan')


# Uganda evidence
ug = list(csv.DictReader(open(os.path.join(
    REPO, 'data/processed/uganda/numerical_data_uganda_cases.csv'))))
UG_C = int(ug[-1]['cumulative_confirmed_cases'])          # 20
UG_LAST_CASE = max(dt.date.fromisoformat(r['date']) for r in ug
                   if int(r['new_confirmed_cases']) > 0)  # 2026-06-21
ugv = list(csv.DictReader(open(os.path.join(
    REPO, 'data/processed/uganda/numerical_data_uganda_numerical_values.csv'))))
UG_D = int(ugv[-1]['cumulative_deaths'])                  # 2
UG_TESTED = int(ugv[-1]['total_persons_tested'])          # 2482
UG_IMPORTED = int(ugv[-1]['imported_cases'])              # 15
UG_LOCAL = int(ugv[-1]['local_cases'])                    # 5

# ----------------------------------------------------------------------------------
# 3. TWO-COMPONENT LATENT MODEL  (Ituri epicentre declining, extension provinces rising)
# ----------------------------------------------------------------------------------
# Ituri share of the day's national confirmations, INSP, 30 Jul - 2 Aug:
# 71.2 %, 76.8 %, 66.2 %, 67.2 %  -> mean 0.704
ITURI_SHARE = 0.704
LAM_I0 = ORG_C_WK / 7.0 * ITURI_SHARE          # ~53.8 confirmed/day  (Ituri)
LAM_R0 = ORG_C_WK / 7.0 * (1 - ITURI_SHARE)    # ~22.6 confirmed/day  (NK + HU + Tshopo + SK)

R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.024, 0.020, -0.080, 0.026
R_R_MU, R_R_SD, R_R_LO, R_R_HI = +0.030, 0.021, -0.025, 0.085
P_ITURI_STALL = 0.30            # Ituri decline stalls (reverts to 0) with tau ~ 18 d
CAP_MED, CAP_LSD = 175.0, 0.32  # soft ceiling on reported confirmations/day (lab throughput)
ROUTINE_C, ROUTINE_D = 1.020, 1.05   # routine (non-lump) retrospective add-on, reported basis
CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.500, 0.055, 0.335, 0.650
CFR_DRIFT = 0.005               # per horizon: North Kivu (CFR ~69 %) gains share on Ituri (~42 %)
LAG_W = 0.62                    # weekly deaths = CFR * (0.62*cases_k + 0.38*cases_{k-1})
NB_K_C, NB_K_D = 30.0, 22.0     # negative-binomial dispersion on weekly reported totals
P_LUMP_C, LUMP_C = 0.22, (0.015, 0.085)   # database-harmonisation lump, share of cumulative
P_LUMP_D, LUMP_D = 0.26, (0.015, 0.075)


def tnorm(mu, sd, lo, hi, n):
    x = rng.normal(mu, sd, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = rng.normal(mu, sd, bad.sum())
        bad = (x < lo) | (x > hi)
    return x


N = NDRAW
r_I0 = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI, N)
r_R0 = tnorm(R_R_MU, R_R_SD, R_R_LO, R_R_HI, N)
r_Rinf = np.minimum(r_R0, tnorm(0.010, 0.013, -0.030, 0.050, N))
tau_R = rng.uniform(14.0, 40.0, N)
stall = rng.random(N) < P_ITURI_STALL
tau_I = rng.uniform(12.0, 26.0, N)

# ---- within-window regime change (a real epidemic does not keep one growth rate) --------
# no_shift 0.40 | control_consolidation 0.28 | escalation 0.20 | ituri_rebound 0.12
#  control       : contact follow-up recovering 75.3 -> 80.1 %, 19 laboratories, IPC rings,
#                  1 050 beds, Isiro CTE opened 2 Aug, safe-burial teams scaling, free care
#  escalation    : North Kivu alert flow doubled in a day and passed 400 confirmed cases at
#                  68.8 % CFR (very late detection), 2 new health zones on 2 Aug, Haut-Uele
#                  1 of 13 laboratories, Tshopo transmitting no deck, no BDBV vaccine
#  ituri_rebound : the Ituri fall may be an artefact of falling reporting completeness
#                  (16 of 32 health zones on burials; Kambala/Logo/Damas list no contacts
#                  although they carry cumulative cases; 3 zones at 0 % follow-up)
SC_W = np.array([0.38, 0.28, 0.20, 0.14])
sc = rng.choice(4, size=N, p=SC_W)
t_cp = rng.uniform(0.5, 26.0, N)
dI = np.zeros(N); dR = np.zeros(N)
m = sc == 1
dI[m] = -rng.gamma(3.0, 0.014, m.sum()); dR[m] = -rng.gamma(3.0, 0.014, m.sum())
m = sc == 2
esc = rng.gamma(3.0, 0.013, m.sum())
dR[m] = esc; dI[m] = esc * 0.7 * (rng.random(m.sum()) < 0.5)
m = sc == 3
dI[m] = tnorm(0.050, 0.024, 0.010, 0.110, m.sum())
r_I_eff = np.clip(r_I0 + dI, -0.090, 0.060); dI = r_I_eff - r_I0
r_R_eff = np.clip(r_R0 + dR, -0.060, 0.100); dR = r_R_eff - r_R0
lam_I0 = LAM_I0 * np.exp(rng.normal(0, 0.12, N) - 0.5 * 0.12 ** 2)
lam_R0 = LAM_R0 * np.exp(rng.normal(0, 0.19, N) - 0.5 * 0.19 ** 2)
cap = CAP_MED * np.exp(rng.normal(0, CAP_LSD, N))
cfr = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI, N)


def cum_r(r0, rinf, tau, t):
    """integral of r(s) = rinf + (r0-rinf) exp(-s/tau) from 0 to t"""
    return rinf * t + (r0 - rinf) * tau * (1.0 - np.exp(-t / tau))


def shift(t):
    """extra cumulative growth contributed by the change point"""
    return np.maximum(0.0, t - t_cp)


def lam_ituri(t):
    base = np.where(stall, cum_r(r_I0, np.zeros(N), tau_I, t), r_I0 * t)
    return lam_I0 * np.exp(base + dI * shift(t))


def lam_rest(t):
    return lam_R0 * np.exp(cum_r(r_R0, r_Rinf, tau_R, t) + dR * shift(t))


def lam_nat(t):
    raw = lam_ituri(t) + lam_rest(t)
    return raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0)     # soft cap


GRID = 0.25
def week_total(k):
    """latent reported cases in horizon-week k (t in ((k-1)*7, k*7])"""
    ts = np.arange((k - 1) * 7 + GRID, k * 7 + 1e-9, GRID)
    tot = np.zeros(N)
    for t in ts:
        tot += lam_nat(t) * GRID
    return tot


LATENT_W = {k: week_total(k) for k in (1, 2, 3, 4)}
LATENT_W0 = float(ORG_C_WK)          # anchor week, organic


def nbinom(mean, k):
    mean = np.maximum(mean, 1e-9)
    p = k / (k + mean)
    return rng.negative_binomial(k, p)


# cases: latent -> routine retrospective add -> NB observation -> harmonisation lump
new_c = {}
cum_c = np.full(N, float(ANCHOR_C))
for k in (1, 2, 3, 4):
    base = LATENT_W[k] * ROUTINE_C
    obs = nbinom(base, NB_K_C).astype(float)
    lump = (rng.random(N) < P_LUMP_C) * rng.uniform(*LUMP_C, N) * cum_c
    obs = obs + np.round(lump)
    new_c[k] = obs
    cum_c = cum_c + obs
CUM_C = {}
cc = np.full(N, float(ANCHOR_C))
for k in (1, 2, 3, 4):
    cc = cc + new_c[k]
    CUM_C[k] = cc.copy()

# deaths: CFR (with composition drift) on lagged case flow, then NB + lump
new_d = {}
CUM_D = {}
cd = np.full(N, float(ANCHOR_D))
prev_latent = np.full(N, LATENT_W0)
for k in (1, 2, 3, 4):
    eff = LAG_W * LATENT_W[k] + (1 - LAG_W) * prev_latent
    base = np.minimum(cfr + CFR_DRIFT * k, CFR_HI) * eff * ROUTINE_D
    obs = nbinom(base, NB_K_D).astype(float)
    lump = (rng.random(N) < P_LUMP_D) * rng.uniform(*LUMP_D, N) * cd
    obs = obs + np.round(lump)
    new_d[k] = obs
    cd = cd + obs
    CUM_D[k] = cd.copy()
    prev_latent = LATENT_W[k]

# ----------------------------------------------------------------------------------
# 4. UGANDA: post-declaration re-introduction hazard (shared with the spillover model)
# ----------------------------------------------------------------------------------
UG_HAZ_WEEK = 0.075            # weekly hazard of >=1 confirmed imported case
UG_F = (0.24, 0.49, 0.74, 1.00)  # fast detection profile (POE screening, Bwera/Arua labs)
UG_P4 = 1 - (1 - UG_HAZ_WEEK) ** 4
UG_PIMP = tuple(1 - (1 - UG_P4) ** f for f in UG_F)
UG_CLUSTER = ([1, 2, 3, 5, 9], [0.55, 0.22, 0.12, 0.08, 0.03])
UG_CFR = 0.30                  # a re-importation after the end-of-outbreak declaration is
                               # likelier to be detected late than the May-June cases were

ug_new_c = {k: np.zeros(N) for k in (1, 2, 3, 4)}
ug_new_d = {k: np.zeros(N) for k in (1, 2, 3, 4)}
prev_p = 0.0
for i, k in enumerate((1, 2, 3, 4)):
    inc = (UG_PIMP[i] - prev_p) / (1 - prev_p) if prev_p < 1 else 0.0
    prev_p = UG_PIMP[i]
    hit = rng.random(N) < inc
    size = rng.choice(UG_CLUSTER[0], size=N, p=UG_CLUSTER[1])
    ug_new_c[k] = hit * size
    ug_new_d[k] = hit * rng.binomial(np.maximum(size, 1), UG_CFR) * hit
UG_CUM_C, UG_CUM_D = {}, {}
a, b = np.full(N, float(UG_C)), np.full(N, float(UG_D))
for k in (1, 2, 3, 4):
    a = a + ug_new_c[k]; b = b + ug_new_d[k]
    UG_CUM_C[k] = a.copy(); UG_CUM_D[k] = b.copy()

# ----------------------------------------------------------------------------------
# 5. NUMBERS CSV
# ----------------------------------------------------------------------------------
def qs(arr):
    return [float(np.percentile(arr, q)) for q in Q]


def med_int(arr, floor=None, hi_floor=None):
    lo90, lo50, med, hi50, hi90 = [int(round(v)) for v in qs(arr)]
    v = [lo90, lo50, med, hi50, hi90]
    for i in range(1, 5):
        v[i] = max(v[i], v[i - 1])
    v = [max(0, x) for x in v]
    if floor is not None:
        v = [max(x, floor) for x in v]
    if hi_floor is not None and v[4] < hi_floor:
        v[4] = hi_floor
        v[3] = min(v[3], v[4])
    return v


numbers_rows = []
# medians of the cumulative are forced to anchor + running sum of the weekly-new medians
med_new_c = [int(round(np.percentile(new_c[k], 50))) for k in (1, 2, 3, 4)]
med_new_d = [int(round(np.percentile(new_d[k], 50))) for k in (1, 2, 3, 4)]
run_c, run_d = ANCHOR_C, ANCHOR_D
for i, (hz, hd, dfa) in enumerate(HORIZONS):
    k = i + 1
    for metric, typ, arr, forced in (
            ('cases', 'new', new_c[k], med_new_c[i]),
            ('deaths', 'new', new_d[k], med_new_d[i]),
    ):
        v = med_int(arr)
        v[2] = forced
        v[1] = min(v[1], v[2]); v[0] = min(v[0], v[1])
        v[3] = max(v[3], v[2]); v[4] = max(v[4], v[3])
        numbers_rows.append(['DRC', metric, typ, hz, hd, dfa] + v)
    run_c += med_new_c[i]; run_d += med_new_d[i]
    for metric, arr, forced, anch in (('cases', CUM_C[k], run_c, ANCHOR_C),
                                      ('deaths', CUM_D[k], run_d, ANCHOR_D)):
        v = med_int(arr, floor=anch)
        v[2] = forced
        v[1] = min(v[1], v[2]); v[0] = min(v[0], v[1]); v[0] = max(v[0], anch)
        v[1] = max(v[1], v[0])
        v[3] = max(v[3], v[2]); v[4] = max(v[4], v[3])
        numbers_rows.append(['DRC', metric, 'cumulative', hz, hd, dfa] + v)

for i, (hz, hd, dfa) in enumerate(HORIZONS):
    k = i + 1
    for metric, typ, arr, anch in (('cases', 'new', ug_new_c[k], None),
                                   ('deaths', 'new', ug_new_d[k], None),
                                   ('cases', 'cumulative', UG_CUM_C[k], UG_C),
                                   ('deaths', 'cumulative', UG_CUM_D[k], UG_D)):
        hf = 1 if typ == 'new' else anch + 1
        v = med_int(arr, floor=anch, hi_floor=hf)
        numbers_rows.append(['Uganda', metric, typ, hz, hd, dfa] + v)

# ----------------------------------------------------------------------------------
# 6. TURNING POINTS  (classification of the SAME latent paths)
# ----------------------------------------------------------------------------------
DELTA = math.log(1.070)     # "substantial change in dynamics" band around the current regime
UP_REACC, DOWN_PEAK = 1.03, 0.97

lam_now = lam_nat(0.0)
# g_now = the CURRENTLY OBSERVABLE regime: weekly growth implied by the draw's pre-anchor
# instantaneous rates (not the growth over the first forecast week, which would make the
# +1 classification degenerate by construction).
r_pre = (lam_I0 * r_I0 + lam_R0 * r_R0) / (lam_I0 + lam_R0)
g_now = np.exp(7.0 * r_pre)
# death flow: mu(t) ~ 0.62 lam(t) + 0.38 lam(t-7); the observed organic anchor week is used
# for t < 7 so that nothing depends on extrapolating the latent path backwards in time
W_PREV = float(WEEKS[-2][2])                      # organic cases, week ending 2026-07-26
lam_pre7 = lam_I0 * np.exp(-7.0 * r_I0) + lam_R0 * np.exp(-7.0 * r_R0)   # draw-consistent
mu_now = LAG_W * lam_now + (1 - LAG_W) * lam_pre7


def mu_at(t):
    return LAG_W * lam_nat(t) + (1 - LAG_W) * (lam_nat(t - 7.0) if t >= 7.0 else lam_pre7)


mu_g_now = g_now       # the current regime is one thing; only the response speed differs
# lag attenuation: share of the death flow at horizon k that already reflects the
# post-anchor case regime (a 15.3-day serial interval plus post-mortem confirmation delay
# means the death series tracks the pre-anchor regime for part of the window)
S_LAG = {1: 0.62, 2: 0.78, 3: 0.88, 4: 0.94}


def regimes(gbar, gcur):
    ln = np.log(gbar / gcur)
    cont = np.abs(ln) <= DELTA
    up = (~cont) & (ln > 0)
    dn = (~cont) & (ln < 0)
    reacc = up & (gbar >= UP_REACC)
    peak = dn & (gbar < DOWN_PEAK)
    plat = (~cont) & (~reacc) & (~peak)
    return (cont.mean(), reacc.mean(), plat.mean(), peak.mean())


tp = {}
for i, (hz, hd, dfa) in enumerate(HORIZONS):
    t = float(dfa)
    k = i + 1
    gbar_c = (lam_nat(t) / lam_now) ** (7.0 / t)
    gbar_d = (mu_at(t) / mu_now) ** (7.0 / t)
    rc = regimes(gbar_c, g_now)
    rd = regimes(gbar_d, mu_g_now)
    A_c, A_d = 1.0 - rc[0], 1.0 - rd[0]
    s = S_LAG[k]
    if A_d > 1e-9:
        s = min(s, 0.95 * A_c / A_d)          # honour "death change <= case change"
    rd = (1.0 - s * A_d, s * rd[1], s * rd[2], s * rd[3])
    tp[('DRC', 'cases', hz)] = rc
    tp[('DRC', 'deaths', hz)] = rd

# Uganda: zero baseline, outbreak declared over 2026-07-28.
#   continued_trend = silence persists; reacceleration = confirmed incidence at the endpoint
#   week; plateau = a transient importation resolved by the endpoint week; peak_decline is
#   not constructible from zero and is held at the interior floor.
#   reacceleration(+k) = P(confirmed incidence in the endpoint week) = weekly hazard 0.075
#     plus the carry-over of an importation of the preceding week (~0.10 in steady state);
#   plateau(+k)         = P(>=1 case by +k) - P(incidence in the endpoint week), i.e. an
#     importation that has already been closed out by the endpoint week.
UG_TP = {  # (continued, reacceleration, plateau, peak_decline)
    ('cases', '+1'):  (0.91, 0.07, 0.01, 0.01),
    ('cases', '+2'):  (0.85, 0.10, 0.04, 0.01),
    ('cases', '+3'):  (0.79, 0.10, 0.10, 0.01),
    ('cases', '+4'):  (0.73, 0.10, 0.16, 0.01),
    ('deaths', '+1'): (0.96, 0.02, 0.01, 0.01),
    ('deaths', '+2'): (0.94, 0.04, 0.01, 0.01),
    ('deaths', '+3'): (0.91, 0.04, 0.04, 0.01),
    ('deaths', '+4'): (0.88, 0.04, 0.07, 0.01),
}


def round_to_one(vals, floor=0.01, cap_=0.97):
    """2-dp, interior, exactly summing to 1.00"""
    v = [min(max(x, floor), cap_) for x in vals]
    s = sum(v); v = [x / s for x in v]
    r = [round(x, 2) for x in v]
    r = [min(max(x, floor), cap_) for x in r]
    d = round(1.0 - sum(r), 2)
    if abs(d) > 1e-9:
        j = max(range(4), key=lambda i: r[i])
        r[j] = round(r[j] + d, 2)
    return r


ROUNDED = {}
for country in REPORT_COUNTRIES:
    for metric in ('cases', 'deaths'):
        for hz, hd, dfa in HORIZONS:
            raw = tp[(country, metric, hz)] if country == 'DRC' else UG_TP[(metric, hz)]
            ROUNDED[(country, metric, hz)] = round_to_one(raw)

# enforce "a death regime change <= the case one at the same horizon" after rounding
for country in REPORT_COUNTRIES:
    for hz, _, _ in HORIZONS:
        while True:
            cont_c, *ch_c = ROUNDED[(country, 'cases', hz)]
            cont_d, *ch_d = ROUNDED[(country, 'deaths', hz)]
            ac, ad = round(sum(ch_c), 2), round(sum(ch_d), 2)
            if ad <= ac + 1e-9:
                break
            j = max(range(3), key=lambda i: ch_d[i])
            ch_d[j] = round(ch_d[j] - 0.01, 2)
            ROUNDED[(country, 'deaths', hz)] = [round(1.0 - sum(ch_d), 2)] + ch_d

tp_rows = []
for country in REPORT_COUNTRIES:
    for metric in ('cases', 'deaths'):
        for hz, hd, dfa in HORIZONS:
            cont, reacc, plat, peak = ROUNDED[(country, metric, hz)]
            any_ch = round(reacc + plat + peak, 2)
            cont = round(1.0 - any_ch, 2)
            for ev, p in (('continued_trend', cont), ('any_substantial_change', any_ch),
                          ('plateau', plat), ('peak_decline', peak),
                          ('reacceleration', reacc)):
                tp_rows.append([country, metric, ev, hz, hd, dfa, f'{p:.2f}'])

# ----------------------------------------------------------------------------------
# 7. SPILLOVER
# ----------------------------------------------------------------------------------
F_FAST = (0.24, 0.49, 0.74, 1.00)   # documented readiness / fast confirmation
F_SLOW = (0.19, 0.44, 0.71, 1.00)   # weak point-of-entry and laboratory coverage
TAU = (0.20, 0.42, 0.60, 0.72)      # time for an imported case to yield a *detected* onward
                                    # generation, given a 15.3-day serial interval
SPILL = {   # neighbour: (p_imported_at_+4, conditional onward-transmission factor, F profile)
    'Uganda':                   (0.268, 0.30, F_FAST),
    'South Sudan':              (0.155, 0.38, F_SLOW),
    'Rwanda':                   (0.095, 0.20, F_FAST),
    'Burundi':                  (0.048, 0.26, F_SLOW),
    'Central African Republic': (0.042, 0.36, F_SLOW),
    'Republic of the Congo':    (0.032, 0.28, F_SLOW),
    'Kenya':                    (0.032, 0.16, F_FAST),
    'Tanzania':                 (0.022, 0.20, F_FAST),
    'Zambia':                   (0.010, 0.22, F_SLOW),
    'Angola':                   (0.008, 0.24, F_SLOW),
}
spill_p = {}
for nb, (p4, c, F) in SPILL.items():
    for i in range(4):
        imp = 1 - (1 - p4) ** F[i]
        spill_p[(nb, 'imported_case', i)] = imp
        spill_p[(nb, 'local_transmission', i)] = imp * c * TAU[i]
for ev in ('imported_case', 'local_transmission'):
    for i in range(4):
        pr = 1.0
        for nb in SPILL:
            pr *= (1 - spill_p[(nb, ev, i)])
        spill_p[('ANY_NEIGHBOUR', ev, i)] = 1 - pr

SRC = ';'.join(AFFECTED)
spread_rows = []
for nb in NEIGHBOURS + ['ANY_NEIGHBOUR']:
    for ev in ('imported_case', 'local_transmission'):
        for i, (hz, hd, dfa) in enumerate(HORIZONS):
            p = min(max(spill_p[(nb, ev, i)], 0.001), 0.98)
            spread_rows.append([SRC, nb, ev, hz, hd, dfa, f'{p:.3f}'])

# ----------------------------------------------------------------------------------
# 8. UNDERREPORTING (present-state nowcast)
# ----------------------------------------------------------------------------------
#             reporting_rate:  lo90,  lo50,  median, hi50,  hi90
UR = {
    ('DRC', 'cases'):     (0.420, 0.520, 0.590, 0.660, 0.750),
    ('DRC', 'deaths'):    (0.485, 0.585, 0.655, 0.725, 0.815),
    ('Uganda', 'cases'):  (0.330, 0.470, 0.560, 0.640, 0.740),
    ('Uganda', 'deaths'): (0.370, 0.520, 0.620, 0.705, 0.800),
}
ur_rows = []
for country in REPORT_COUNTRIES:
    for metric in ('cases', 'deaths'):
        lo90, lo50, med, hi50, hi90 = UR[(country, metric)]
        ur_rows.append([country, metric, 'reporting_rate',
                        f'{med:.3f}', f'{lo50:.3f}', f'{hi50:.3f}', f'{lo90:.3f}', f'{hi90:.3f}'])
        ur_rows.append([country, metric, 'underreporting_rate',
                        f'{1-med:.3f}', f'{1-hi50:.3f}', f'{1-lo50:.3f}',
                        f'{1-hi90:.3f}', f'{1-lo90:.3f}'])
        ur_rows.append([country, metric, 'underreporting_factor',
                        f'{1/med:.2f}', f'{1/hi50:.2f}', f'{1/lo50:.2f}',
                        f'{1/hi90:.2f}', f'{1/lo90:.2f}'])

# ----------------------------------------------------------------------------------
# 9. LATE REPORTING (recent-week backfill, cohort = week ending 2026-08-02)
# ----------------------------------------------------------------------------------
# phi = share of the cohort week's EVENTUAL reports already in hand at the anchor.
# The cohort week is complete in day-count terms (cumulative available at both week ends),
# so the truncation is purely occurred-but-not-yet-reported: samples pending analysis,
# provincial -> national harmonisation (Wanie-Rukula's 7th Tshopo case of 29 Jul still
# excluded pending harmonisation; Haut-Uele deaths harmonised +7 then +4; North Kivu
# reclassifications), and non-reporting units (Tshopo sent no deck on 2 Aug, Haut-Uele no
# alert slide, North Kivu 25/34 health zones, Ituri 16/32 for burials).
LATE = {                       # (phi, reporting_rate, incremental backfill shape +1..+4)
    ('DRC', 'cases'):     (0.900, 0.590, (0.032, 0.014, 0.007, 0.004)),
    ('DRC', 'deaths'):    (0.860, 0.655, (0.048, 0.024, 0.012, 0.006)),
    ('Uganda', 'cases'):  (0.780, 0.560, (0.045, 0.036, 0.024, 0.014)),
    ('Uganda', 'deaths'): (0.800, 0.620, (0.050, 0.036, 0.022, 0.013)),
}
# delay-shape uncertainty, multiplicative on each incremental fraction
INC_F = {5: 0.32, 25: 0.62, 50: 1.00, 75: 1.45, 95: 2.30}
# uncertainty on unreported_this_week (drives the residual bands)
UTW_F = {5: 0.66, 25: 0.85, 50: 1.00, 75: 1.15, 95: 1.34}

fu_rows = []
for country in REPORT_COUNTRIES:
    for metric in ('cases', 'deaths'):
        phi, rate, shape = LATE[(country, metric)]
        utw = 1.0 - phi * rate
        u = {q: min(0.995, max(0.005, utw * f)) for q, f in UTW_F.items()}
        fu_rows.append([country, metric, 'unreported_this_week', 0, CURRENT_WEEK_ENDING,
                        u[50], u[25], u[75], u[5], u[95]])
        for i, (hz, hd, dfa) in enumerate(HORIZONS):
            inc = shape[i]
            vals = {q: min(0.99, inc * f) for q, f in INC_F.items()}
            fu_rows.append([country, metric, 'late_report_fraction', hz, hd,
                            vals[50], vals[25], vals[75], vals[5], vals[95]])
        # residual = unreported_this_week - cumulative backfill, quantile-by-quantile.
        # Floor: the residual can never fall below the PERMANENT undercount of section 3.4
        # at the matching quantile (backfill recovers delay, never the permanent shortfall).
        lo90r, lo50r, medr, hi50r, hi90r = UR[(country, metric)]
        ur_q = {5: 1 - hi90r, 25: 1 - hi50r, 50: 1 - medr, 75: 1 - lo50r, 95: 1 - lo90r}
        for i, (hz, hd, dfa) in enumerate(HORIZONS):
            csum = sum(shape[:i + 1])
            row = {}
            for q in Q:
                # a high residual pairs a high initial undercount with slow backfill
                fq = {5: 0.32, 25: 0.62, 50: 1.00, 75: 1.45, 95: 2.30}[
                    {5: 95, 25: 75, 50: 50, 75: 25, 95: 5}[q]]
                row[q] = max(0.005, u[q] - csum * fq, ur_q[q])
            fu_rows.append([country, metric, 'still_unreported_fraction', hz, hd,
                            row[50], row[25], row[75], row[5], row[95]])

# ----------------------------------------------------------------------------------
# 10. WRITE
# ----------------------------------------------------------------------------------
def write(sub, header, rows):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f'{FORECAST_DATE}_full.csv')
    with open(p, 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)
    return p


paths = {}
paths['numbers'] = write('numbers',
    ['forecast_date', 'anchor_date', 'days_from_anchor', 'country', 'metric', 'type',
     'horizon', 'horizon_date', 'median', 'lo50', 'hi50', 'lo90', 'hi90'],
    [[FORECAST_DATE, ANCHOR_DATE, dfa, c, m, t, hz, hd, v[2], v[1], v[3], v[0], v[4]]
     for c, m, t, hz, hd, dfa, *v in numbers_rows])

paths['turning_points'] = write('turning_points',
    ['forecast_date', 'anchor_date', 'days_from_anchor', 'country', 'metric', 'event',
     'horizon', 'horizon_date', 'probability'],
    [[FORECAST_DATE, ANCHOR_DATE, dfa, c, m, ev, hz, hd, p]
     for c, m, ev, hz, hd, dfa, p in tp_rows])

paths['spread'] = write('spread',
    ['forecast_date', 'anchor_date', 'days_from_anchor', 'source_countries',
     'neighbour_country', 'event', 'horizon', 'horizon_date', 'probability'],
    [[FORECAST_DATE, ANCHOR_DATE, dfa, src, nb, ev, hz, hd, p]
     for src, nb, ev, hz, hd, dfa, p in spread_rows])

paths['underreporting'] = write('underreporting',
    ['forecast_date', 'anchor_date', 'country', 'metric', 'quantity',
     'median', 'lo50', 'hi50', 'lo90', 'hi90'],
    [[FORECAST_DATE, ANCHOR_DATE, c, m, q, med, lo50, hi50, lo90, hi90]
     for c, m, q, med, lo50, hi50, lo90, hi90 in ur_rows])

paths['future_underreporting'] = write('future_underreporting',
    ['forecast_date', 'anchor_date', 'current_week_ending', 'country', 'metric', 'quantity',
     'horizon', 'horizon_week_ending', 'median', 'lo50', 'hi50', 'lo90', 'hi90'],
    [[FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, m, q, h, hw,
      f'{med:.3f}', f'{lo50:.3f}', f'{hi50:.3f}', f'{lo90:.3f}', f'{hi90:.3f}']
     for c, m, q, h, hw, med, lo50, hi50, lo90, hi90 in fu_rows])

# ----------------------------------------------------------------------------------
# 11. SELF-CHECK
# ----------------------------------------------------------------------------------
def validate():
    err = []
    # -- numbers
    rows = list(csv.DictReader(open(paths['numbers'])))
    assert len(rows) == 32, len(rows)
    for c in REPORT_COUNTRIES:
        assert sum(1 for r in rows if r['country'] == c) == 16
    for r in rows:
        v = [float(r[k]) for k in ('lo90', 'lo50', 'median', 'hi50', 'hi90')]
        if any(v[i] > v[i + 1] + 1e-9 for i in range(4)):
            err.append(f'numbers order {r}')
        if any(x < 0 for x in v) or any(abs(x - round(x)) > 1e-9 for x in v):
            err.append(f'numbers int/neg {r}')
        if r['forecast_date'] != str(FORECAST_DATE) or r['anchor_date'] != str(ANCHOR_DATE):
            err.append('numbers frame')
    for c, anch in (('DRC', (ANCHOR_C, ANCHOR_D)), ('Uganda', (UG_C, UG_D))):
        for mi, m in enumerate(('cases', 'deaths')):
            run = anch[mi]
            for k in (1, 2, 3, 4):
                nw = [r for r in rows if r['country'] == c and r['metric'] == m
                      and r['type'] == 'new' and r['horizon'] == f'+{k}'][0]
                cu = [r for r in rows if r['country'] == c and r['metric'] == m
                      and r['type'] == 'cumulative' and r['horizon'] == f'+{k}'][0]
                run += int(nw['median'])
                if int(cu['median']) != run:
                    err.append(f'cum median != anchor+sum new {c} {m} +{k}')
                if int(cu['lo90']) < anch[mi]:
                    err.append(f'cum lo90 < anchor {c} {m} +{k}')
                if float(nw['hi90']) <= 0:
                    err.append(f'zero upper bound {c} {m} +{k}')
    for k in (1, 2, 3, 4):
        cc = int([r for r in rows if r['country'] == 'DRC' and r['metric'] == 'cases'
                  and r['type'] == 'cumulative' and r['horizon'] == f'+{k}'][0]['median'])
        dd = int([r for r in rows if r['country'] == 'DRC' and r['metric'] == 'deaths'
                  and r['type'] == 'cumulative' and r['horizon'] == f'+{k}'][0]['median'])
        if not (0.40 <= dd / cc <= 0.55):
            err.append(f'implied cumulative CFR out of band +{k}: {dd/cc:.3f}')
    # -- turning points
    rows = list(csv.DictReader(open(paths['turning_points'])))
    assert len(rows) == 40 * 2, len(rows)
    for c in REPORT_COUNTRIES:
        assert sum(1 for r in rows if r['country'] == c) == 40
        for m in ('cases', 'deaths'):
            for k in (1, 2, 3, 4):
                g = {r['event']: float(r['probability']) for r in rows
                     if r['country'] == c and r['metric'] == m and r['horizon'] == f'+{k}'}
                s = g['continued_trend'] + g['reacceleration'] + g['plateau'] + g['peak_decline']
                if abs(s - 1.0) > 1e-9:
                    err.append(f'regimes sum {c} {m} +{k} = {s}')
                if abs(g['any_substantial_change'] -
                       (g['reacceleration'] + g['plateau'] + g['peak_decline'])) > 1e-9:
                    err.append(f'any != sum {c} {m} +{k}')
                if abs(g['continued_trend'] + g['any_substantial_change'] - 1.0) > 1e-9:
                    err.append(f'cont+any != 1 {c} {m} +{k}')
                for e, p in g.items():
                    if not (0.0 < p < 1.0):
                        err.append(f'not interior {c} {m} +{k} {e} {p}')
        for k in (1, 2, 3, 4):
            ac = [float(r['probability']) for r in rows if r['country'] == c
                  and r['metric'] == 'cases' and r['event'] == 'any_substantial_change'
                  and r['horizon'] == f'+{k}'][0]
            ad = [float(r['probability']) for r in rows if r['country'] == c
                  and r['metric'] == 'deaths' and r['event'] == 'any_substantial_change'
                  and r['horizon'] == f'+{k}'][0]
            if ad > ac + 1e-9:
                err.append(f'death change > case change {c} +{k}')
    # -- spillover
    rows = list(csv.DictReader(open(paths['spread'])))
    assert len(rows) == 8 * (len(NEIGHBOURS) + 1), len(rows)
    for nb in NEIGHBOURS + ['ANY_NEIGHBOUR']:
        assert sum(1 for r in rows if r['neighbour_country'] == nb) == 8
        for ev in ('imported_case', 'local_transmission'):
            ps = [float([r for r in rows if r['neighbour_country'] == nb
                         and r['event'] == ev and r['horizon'] == f'+{k}'][0]['probability'])
                  for k in (1, 2, 3, 4)]
            if any(ps[i] > ps[i + 1] + 1e-9 for i in range(3)):
                err.append(f'spillover not non-decreasing {nb} {ev}')
            if any(not (0.0 < p < 1.0) for p in ps):
                err.append(f'spillover not interior {nb} {ev}')
        for k in (1, 2, 3, 4):
            imp = float([r for r in rows if r['neighbour_country'] == nb
                         and r['event'] == 'imported_case' and r['horizon'] == f'+{k}'][0]['probability'])
            loc = float([r for r in rows if r['neighbour_country'] == nb
                         and r['event'] == 'local_transmission' and r['horizon'] == f'+{k}'][0]['probability'])
            if loc > imp + 1e-9:
                err.append(f'local > imported {nb} +{k}')
    for ev in ('imported_case', 'local_transmission'):
        for k in (1, 2, 3, 4):
            ps = [float([r for r in rows if r['neighbour_country'] == nb and r['event'] == ev
                         and r['horizon'] == f'+{k}'][0]['probability']) for nb in NEIGHBOURS]
            any_p = float([r for r in rows if r['neighbour_country'] == 'ANY_NEIGHBOUR'
                           and r['event'] == ev and r['horizon'] == f'+{k}'][0]['probability'])
            if not (max(ps) - 1e-9 <= any_p <= sum(ps) + 1e-9):
                err.append(f'ANY bounds {ev} +{k}: {max(ps)} {any_p} {sum(ps)}')
    # -- underreporting
    rows = list(csv.DictReader(open(paths['underreporting'])))
    assert len(rows) == 12, len(rows)
    for c in REPORT_COUNTRIES:
        assert sum(1 for r in rows if r['country'] == c) == 6
    for r in rows:
        v = [float(r[k]) for k in ('lo90', 'lo50', 'median', 'hi50', 'hi90')]
        if any(v[i] > v[i + 1] + 1e-9 for i in range(4)):
            err.append(f'ur order {r}')
    for m in ('cases', 'deaths'):
        d = {r['quantity']: r for r in rows if r['country'] == 'DRC' and r['metric'] == m}
        u = {r['quantity']: r for r in rows if r['country'] == 'Uganda' and r['metric'] == m}
        for col in ('median', 'lo50', 'hi50', 'lo90', 'hi90'):
            rr = float(d['reporting_rate'][col])
            if abs(float(d['underreporting_rate'][
                    {'median': 'median', 'lo50': 'hi50', 'hi50': 'lo50',
                     'lo90': 'hi90', 'hi90': 'lo90'}[col]]) - (1 - rr)) > 5e-4:
                err.append(f'ur transform rate {m} {col}')
            if abs(float(d['underreporting_factor'][
                    {'median': 'median', 'lo50': 'hi50', 'hi50': 'lo50',
                     'lo90': 'hi90', 'hi90': 'lo90'}[col]]) - 1 / rr) > 5e-3:
                err.append(f'ur transform factor {m} {col}')
            if float(u['reporting_rate'][col]) > float(d['reporting_rate'][col]) + 1e-9:
                err.append(f'Uganda > DRC reporting_rate {m} {col}')
        if float(d['reporting_rate']['hi90']) >= 1.0:
            err.append('reporting rate hits 1.0')
    # -- late reporting
    rows = list(csv.DictReader(open(paths['future_underreporting'])))
    assert len(rows) == 18 * 2, len(rows)
    for c in REPORT_COUNTRIES:
        assert sum(1 for r in rows if r['country'] == c) == 18
        for m in ('cases', 'deaths'):
            utw = float([r for r in rows if r['country'] == c and r['metric'] == m
                         and r['quantity'] == 'unreported_this_week'][0]['median'])
            inc = [float([r for r in rows if r['country'] == c and r['metric'] == m
                          and r['quantity'] == 'late_report_fraction'
                          and r['horizon'] == f'+{k}'][0]['median']) for k in (1, 2, 3, 4)]
            res = [float([r for r in rows if r['country'] == c and r['metric'] == m
                          and r['quantity'] == 'still_unreported_fraction'
                          and r['horizon'] == f'+{k}'][0]['median']) for k in (1, 2, 3, 4)]
            for k in range(4):
                if abs(res[k] - (utw - sum(inc[:k + 1]))) > 1.5e-3:
                    err.append(f'late identity {c} {m} +{k+1}')
            if abs(utw - (sum(inc) + res[3])) > 1.5e-3:
                err.append(f'late total identity {c} {m}')
            if any(res[i] < res[i + 1] - 1e-9 for i in range(3)):
                err.append(f'residual not non-increasing {c} {m}')
    for r in rows:
        v = [float(r[k]) for k in ('lo90', 'lo50', 'median', 'hi50', 'hi90')]
        if any(v[i] > v[i + 1] + 1e-9 for i in range(4)):
            err.append(f'late order {r}')
        if any(x < 0 or x > 1 for x in v):
            err.append(f'late out of [0,1] {r}')
    # -- late reporting vs underreporting: the residual must dominate the permanent
    #    undercount at EVERY quantile and EVERY horizon
    for c in REPORT_COUNTRIES:
        for m in ('cases', 'deaths'):
            lo90r, lo50r, medr, hi50r, hi90r = UR[(c, m)]
            floor = {'lo90': 1 - hi90r, 'lo50': 1 - hi50r, 'median': 1 - medr,
                     'hi50': 1 - lo50r, 'hi90': 1 - lo90r}
            for k in (1, 2, 3, 4):
                row = [r for r in rows if r['country'] == c and r['metric'] == m
                       and r['quantity'] == 'still_unreported_fraction'
                       and r['horizon'] == f'+{k}'][0]
                for col, f in floor.items():
                    if float(row[col]) < f - 1e-9:
                        err.append(f'still_unreported < underreporting_rate {c} {m} +{k} {col}')
    # -- shared frame identical across files
    frames = {}
    for key, cols in (('numbers', ('forecast_date', 'anchor_date', 'days_from_anchor',
                                   'horizon', 'horizon_date')),
                      ('turning_points', ('forecast_date', 'anchor_date', 'days_from_anchor',
                                          'horizon', 'horizon_date')),
                      ('spread', ('forecast_date', 'anchor_date', 'days_from_anchor',
                                  'horizon', 'horizon_date'))):
        s = set()
        for r in csv.DictReader(open(paths[key])):
            s.add(tuple(r[c] for c in cols))
        frames[key] = s
    if not (frames['numbers'] == frames['turning_points'] == frames['spread']):
        err.append('shared frame mismatch')
    for key in ('underreporting', 'future_underreporting'):
        for r in csv.DictReader(open(paths[key])):
            if r['forecast_date'] != str(FORECAST_DATE) or r['anchor_date'] != str(ANCHOR_DATE):
                err.append(f'{key} frame')
    return err


if __name__ == '__main__':
    print('=' * 78)
    print(f'forecast_date {FORECAST_DATE} | anchor {ANCHOR_DATE} '
          f'| DRC {ANCHOR_C}/{ANCHOR_D} (crude CFR {ANCHOR_D/ANCHOR_C:.3f}) '
          f'| Uganda {UG_C}/{UG_D}')
    print(f'Uganda last confirmed case {UG_LAST_CASE}; tested {UG_TESTED}; '
          f'imported {UG_IMPORTED} local {UG_LOCAL}')
    print('week-ending  rep_cases org_cases  rep_deaths org_deaths')
    for w, rc, oc, rd, od in WEEKS:
        print(f'  {w}  {rc:8.0f} {oc:9.0f} {rd:11.0f} {od:10.0f}')
    print('\nlog-linear fits on organic daily cases: win r/day se weekly Rt level@anchor')
    for nd, (b, se, lv) in FITS.items():
        print(f'  {nd:3d} {b:+8.4f} {se:7.4f}  x{math.exp(7*b):.3f}  Rt={Rt_of_r(b):.3f}  {lv:6.1f}')
    print(f'\nlatent split at anchor: Ituri {LAM_I0:.1f}/d, extension provinces {LAM_R0:.1f}/d')
    print('median weekly new cases :', med_new_c)
    print('median weekly new deaths:', med_new_d)
    run_c, run_d = ANCHOR_C, ANCHOR_D
    for i in range(4):
        run_c += med_new_c[i]; run_d += med_new_d[i]
        print(f'  {HORIZONS[i][0]} {HORIZONS[i][1]}  cum cases {run_c}  cum deaths {run_d}'
              f'  implied cumulative CFR {run_d/run_c:.3f}')
    print('\nDRC regimes (continued / reacc / plateau / peak_decline):')
    for m in ('cases', 'deaths'):
        for hz, _, _ in HORIZONS:
            c, r, p, k = tp[('DRC', m, hz)]
            print(f'  {m:6s} {hz}  {c:.3f} {r:.3f} {p:.3f} {k:.3f}   any={1-c:.3f}')
    print('\nspillover +4:', {nb: round(spill_p[(nb, "imported_case", 3)], 3)
                              for nb in NEIGHBOURS})
    print('ANY imported:', [round(spill_p[('ANY_NEIGHBOUR', 'imported_case', i)], 3) for i in range(4)])
    print('ANY local   :', [round(spill_p[('ANY_NEIGHBOUR', 'local_transmission', i)], 3) for i in range(4)])
    print('\nwritten:')
    for k, v in paths.items():
        print('  ', v)
    e = validate()
    print('\nVALIDATION:', 'all checks passed' if not e else 'FAILURES')
    for x in e:
        print('   !', x)
