#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease outbreak
in the DEMOCRATIC REPUBLIC OF THE CONGO, run date 2026-10-06.  One pass, one shared
frame, five CSVs, all under forecasts/all/:

  numbers/2026-10-06_full.csv               16 rows  (2 metrics x 2 types x 4 horizons)
  turning_points/2026-10-06_full.csv        40 rows  (2 metrics x 5 events x 4 horizons)
  spread/2026-10-06_full.csv                80 rows  (9 neighbours + ANY) x 2 events x 4 horizons
  underreporting/2026-10-06_full.csv         6 rows  (3 quantities x 2 metrics)
  future_underreporting/2026-10-06_full.csv 18 rows  (9 per metric)

All 19 quantile columns: lo90 lo80 ... lo10 median hi10 ... hi90
                       = percentiles 5 10 15 20 25 30 35 40 45 50 55 ... 95.

CURRENT-OUTBREAK FIGURES: in-repository only.  Every one is reconciled in
forecasts/all/scripts/diagnostics_2026-10-06.py against
  data/processed/DRC_numerical_data_daily.csv    chain to 2026-10-02 = 8 442 / 4 080 (the anchor)
  data/spread-summaries/spread_summary.json      INSP sitreps n 001-141, WHO ext. sitreps 11-19,
                                                 Africa CDC briefs -- daily national AND provincial
                                                 confirmations, community-vs-intra-CTE death split,
                                                 Alimbongo (new NK health zone, 2026-10-02)
  data/npi-summaries/npi_summary.json            daily provincial laboratory throughput / positivity
  data/context-summaries/context_summary.json    contact follow-up, alert cascade, POE completeness,
                                                 ring opening, body swabbing, pillar reporting gaps
  data/pharma-summaries/pharma_summary.json      ERVEBO (research protocol only), CTE build-out,
                                                 stock-outs (Ituri 30 Sep-1 Oct, Tshopo, Bas-Uele)
  data/processed/uganda/*.csv|json               Uganda 20 / 2, last confirmed case 2026-06-21

EXTERNAL SOURCES -- METHOD, PARAMETERS AND EXTERNAL CHECKS ONLY (never outbreak counts):
  generation interval gamma mean 15.3 d SD 9.3 d; onset-to-death ~8-9 d
      WHO Ebola Response Team, NEJM 2014;371:1481-95, doi 10.1056/NEJMoa1411100
  R = 1/M(-r) = (1 + r/b)^a          Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548
      MacNeil et al., Emerg Infect Dis 2010;16:1969-72;  Kratz et al., PLOS ONE 2015;10:e0129333
  BDBV 2007 Rt 1.55 pre / 0.50 post; ~15 % of cases missed (2.7-31.7 %)
      de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175
  test-positivity ascertainment correction, adjusted ~ reported x sqrt(p/p_ref)
      Russell et al., BMC Medicine 2020;18:332, doi 10.1186/s12916-020-01790-9
  right-truncation / occurred-but-not-yet-reported nowcasting; delays are non-stationary
      Hoehle & an der Heiden, Biometrics 2014;70:993-1002
  recent-increment baseline the best point forecast (ensemble w ~ 0.8-0.9 cases)
      medRxiv 2026, doi 10.64898/2026.07.28.26359159
  importation risk = P(exportation) x destination detection capacity
      Gomes et al., PLOS Currents Outbreaks 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5
  EXTERNAL CHECK (fetched 2026-10-06; release dated 2026-10-01, data cutoff 2026-09-27):
      epiforecasts "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"
      https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national
        cumulative infections 30 % 16 297-19 667, 60 % 14 801-21 712, 90 % 12 196-25 514
        against 8 116 laboratory-confirmed -> central reported share ~0.453; factor stated 1.5-3.1x
        latest R_t 30 % 0.74-0.86, 60 % 0.67-0.93, 90 % 0.56-1.05;  R0 30 % 1.81-2.04
      https://epiforecasts.io/BVDOutbreakSize/stable/forecasts/national
        one-week-ahead to 2026-10-04: 446 confirmed cases (90 % 312-615), 238 deaths (90 % 177-309),
        667 infections (90 % 328-1 235), Rt 0.82 (90 % 0.55-1.15) on 2026-10-04
  EXTERNAL SCENARIO PROJECTION (older, background only): CDC MMWR 2026;75(22) mm7522e1,
      published 2026-06-11, data cutoff 2026-05-24, branching-process scenarios by isolation level
  EXTERNAL SPILLOVER MODEL: Chamla et al., Lancet Infect Dis 2026, doi 10.1016/S1473-3099(26)00320-8,
      cutoff 2026-06-22, 12-week horizon: South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 %

WHAT CHANGED vs the 2026-09-29 run  (see forecasts/all/reasoning/2026-10-06_all-forecast-full.md)
  * anchor 2026-09-26 (8 067/3 901) -> 2026-10-02 (8 442/4 080).  +1 of the prior run realised at
    about its 87th percentile for cases and 75th for deaths: the prior run's decline was too steep.
  * THE DECLINE STALLED AND REVERSED.  Rolling 7-day confirmations 591 -> 501 -> 375 -> 453
    (84.43 -> 71.57 -> 53.57 -> 64.71/day, +20.8 % week on week); deaths 303 -> 239 -> 176 -> 228
    (+29.5 %).  National sample throughput FELL 395.9 -> 378.4/day (-4.4 %) while positivity ROSE
    13.50 % -> 17.10 %.  More cases on fewer samples at higher positivity: the reported rise is
    laboratory-corroborated and the positivity-adjusted rate (+0.0443/day) is STEEPER than the
    reported one (+0.0270/day).  This is the mirror image of the 2026-09-29 run.
  * NORTH KIVU is the engine: 118 -> 151 confirmations (16.86 -> 21.57/day, +28.0 %) on 11.1 %
    FEWER samples with positivity 10.09 % -> 14.52 % (adjusted +0.0613/day); ALIMBONGO became the
    country's first newly affected health zone in a fortnight on 2 October (4 cases, 2 deaths),
    taking North Kivu to 17 of 34 zones; on 2 October North Kivu's positivity was 28.4 % and its
    contact follow-up 60.2 %, the weakest nationally, with 33 confirmations against Ituri's 28.
  * Ituri also rose (223 -> 272, 31.86 -> 38.86/day) with positivity 15.89 % -> 19.50 %, but its
    last day fell back to 28 at 16.4 % positivity.
  * The medium-term picture is still DOWN: 14-day-on-14-day -0.0198/day for cases and -0.0210 for
    deaths; the 28/35/42-day log-linear fits are -0.0149/-0.0128/-0.0070.  The 12- and 14-day fits
    are POSITIVE (+0.0364, +0.0213).  The model therefore centres on a near-flat regime.
  * Deaths: the community post-mortem-swab share of confirmed deaths rose 60.2 % -> 70.2 % and the
    post-mortem share of newly confirmed CASES rose 28.3 % -> 35.3 % -- a direct ascertainment loss.
  * Underreporting revised DOWN on (a) the throughput/positivity reversal, (b) the post-mortem
    share, (c) contact follow-up at 73.1 % (North Kivu 60.2 %), (d) the independent epiforecasts
    release of 2026-10-01, whose implied reported share of INFECTIONS fell 0.599 -> ~0.453.
  * Turning-point tolerance narrowed from +/-7 % to +/-5 % because g_now is itself only about
    +6 %/week this run: a +/-7 % band around it would absorb a genuine plateau.
"""
import csv, math, os
import numpy as np
from scipy import stats

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED, NDRAW = 20261006, 300_000
rng = np.random.default_rng(SEED)

# ============================================================== SHARED FRAME
FCAST_DATE = "2026-10-06"                 # pipeline runtime contract (Tuesday, UTC)
ANCHOR_DATE = "2026-10-02"                # latest date the DRC series reports either metric
CURRENT_WEEK_ENDING = "2026-10-04"        # latest Sunday on or before forecast_date
HORIZONS = [("+1", "2026-10-11", 9), ("+2", "2026-10-18", 16),
            ("+3", "2026-10-25", 23), ("+4", "2026-11-01", 30)]
COUNTRY = "DRC"
C0, D0 = 8442, 4080                       # anchor; provincial cumulatives sum to both exactly
DAYS_SINCE_START = 141                    # 2026-05-14 .. 2026-10-02

PCTS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
        0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

# ===================================================== 1. LATENT TRANSMISSION
# Two components, each on its own exponential rate, both relaxing toward a common long-run
# rate, under a soft reporting ceiling.  Anchored on the complete week 26 Sep - 2 Oct.
LAM_I0 = 272 / 7.0        # Ituri      272 confirmations 26 Sep - 2 Oct = 38.8571/day
LAM_E0 = 181 / 7.0        # extension  NK 151 + Haut-Uele 24 + Tshopo 5 + Bas-Uele 1 = 25.8571/day
LAM0 = LAM_I0 + LAM_E0    # = 64.7143/day = the recent-7-increment (flat) baseline

# ---- named judgement calls (each documented in the reasoning file) --------------------
# Ituri: 7-day-on-7-day +0.02838, 14-day -0.00794, positivity-adjusted 7-day +0.04297.
# Mean-reversion discipline = centre between the 7- and 14-day figures (+0.01022); shaded DOWN
# because Ituri's final day fell to 28 confirmations at 16.4 % positivity from 49 at 16.8 %, and
# because its share of cumulative cases keeps falling (76.3 % -> 75.5 %).
R_I_MU, R_I_SD, R_I_LO, R_I_HI = +0.0075, 0.0185, -0.042, +0.052
# extension: 7-day +0.02495, 14-day -0.00605 (midpoint +0.00945).  Shaded UP because the whole
# of the extension's movement is North Kivu, whose own laboratory-adjusted rate is +0.0613, which
# added Alimbongo on 2 October and whose control indicators (contact follow-up 60.2 %, community
# alerts 39-43 %, household decontamination 23 %, frontline vaccination not started) deteriorated;
# capped because Haut-Uele (-0.0114), Tshopo (flat, "lull") and Bas-Uele (-0.099) are not rising
# and Sud Ubangi has been silent since 22 September.
R_E_MU, R_E_SD, R_E_LO, R_E_HI = +0.0105, 0.0225, -0.048, +0.066
# damping target: the 28 / 35 / 42-day log-linear fits (-0.01494 / -0.01280 / -0.00698), mean
# -0.0116; centred just above that, between the 42-day fit and the 28/35-day pair.
R_INF_MU, R_INF_SD, R_INF_LO, R_INF_HI = -0.0105, 0.0130, -0.042, +0.022
TAU_LO, TAU_HI = 10.0, 26.0               # relaxation time (days)
# WEEK-CENTRING CORRECTION (introduced 2026-09-29, retained).  LAM_I0/LAM_E0 are the anchor
# WEEK's AVERAGE daily confirmations, which belong to the week's midpoint, 3 days before the
# anchor day.  Each component is back-projected to the anchor day with its own rate.  With a
# POSITIVE rate this RAISES the day-0 level, consistent with the observed last three days
# (76, 76, 66 = 72.67/day against the week's 64.71/day).
WEEK_CENTRE = 3.0

# change point: three evidence-named branches (total 0.56)
P_CHANGE = 0.56
# Branch magnitudes are set against MEASURED rates, not chosen freely:
#   control_consolidates  d = -0.032 -> Ituri -0.0245, extension -0.0215, i.e. about the
#       14-day-on-14-day rate (-0.0198) and well short of the sharpest observed week (-0.0414).
#   north_kivu_escalation d_E = +0.042 -> extension +0.0525, between North Kivu's own reported
#       7-day rate (+0.0352) and its positivity-adjusted rate (+0.0613).
#   ituri_mandima_rebound d_I = +0.034 -> Ituri +0.0415, about its positivity-adjusted +0.0430.
BRANCH = [("control_consolidates",     0.22, -0.032, -0.032),
          ("north_kivu_escalation",    0.19, +0.004, +0.042),
          ("ituri_mandima_rebound",    0.15, +0.034, +0.006)]
CP_MAX = 24.0
# soft reporting ceiling on total daily confirmations: throughput 378/day against a laboratory
# network capacity above 4 700/day, so this binds only in the far upper tail.
CAP_MED, CAP_LOGSD = 320.0, 0.32

# deaths.  The death flow is W_SAME x lambda(t) + (1-W_SAME) x lambda(t-7): community post-mortem
# swabs confirm the death the same day the case is confirmed, intra-CTE deaths lag by ~7 days.
# W_SAME measured in repo: anchor week 160/228 = 0.70175, previous week 106/176 = 0.60227,
# 14-day 266/404 = 0.65842.  Set between the anchor week and the 14-day value.
W_SAME = 0.680
# CFR in the model's blend units: over 14 days deaths 404 against 0.68 x 828 + 0.32 x 876 = 843.36
# -> 0.4791; over the anchor week 228 against 428.04 -> 0.5327; over the previous week 0.4237.
CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.4950, 0.0500, 0.335, 0.660
CFR_DRIFT = 0.0
# reporting noise
RETRO_C, RETRO_D = 1.005, 1.008           # routine retrospective drip; no harmonisation event
                                          # documented since 2026-08-22
LUMP_P_C, LUMP_P_D = 0.14, 0.16
LUMP_LO, LUMP_HI = 0.006, 0.060
NB_K_C, NB_K_D = 18.0, 15.0               # window-level negative-binomial overdispersion, widened
                                          # from 20/16: the daily series ran 49-76 inside the new
                                          # week and the 12/14-day fits (+0.036/+0.021) disagree
                                          # with the 28-day fit (-0.015)
IMMAT = {1: 0.015, 2: 0.055, 3: 0.105, 4: 0.160}   # model-immaturity log-SD inflation

GT_MEAN, GT_SD = 15.3, 9.3
GT_SHAPE = (GT_MEAN / GT_SD) ** 2
GT_RATE = GT_SHAPE / GT_MEAN
def Rt(r): return (1.0 + r / GT_RATE) ** GT_SHAPE

# observed national confirmations on the anchor day and the six before it (INSP n 135-141,
# every one reconciled against the CSV chain in diagnostics_2026-10-06.py)
PRE_ANCHOR = {0: 66, -1: 76, -2: 76, -3: 53, -4: 55, -5: 49, -6: 78}

MAXD = HORIZONS[-1][2]
N = NDRAW

def tnorm(mu, sd, lo, hi, n):
    a, b = (lo - mu) / sd, (hi - mu) / sd
    return stats.truncnorm.rvs(a, b, loc=mu, scale=sd, size=n, random_state=rng)

r_i   = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI, N)
r_e   = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI, N)
r_inf = tnorm(R_INF_MU, R_INF_SD, R_INF_LO, R_INF_HI, N)
tau   = rng.uniform(TAU_LO, TAU_HI, N)
cap   = np.exp(math.log(CAP_MED) + rng.normal(0, CAP_LOGSD, N))

u = rng.random(N)
d_i = np.zeros(N); d_e = np.zeros(N); cp_t = np.full(N, 1e9)
acc = 0.0
for _nm, p, di, de in BRANCH:
    sel = (u >= acc) & (u < acc + p)
    d_i[sel] = di; d_e[sel] = de
    cp_t[sel] = rng.uniform(0.5, CP_MAX, sel.sum())
    acc += p
assert abs(acc - P_CHANGE) < 1e-12

flow = np.empty((N, MAXD))
li0 = LAM_I0 * np.exp(WEEK_CENTRE * r_i)      # component level ON the anchor day
le0 = LAM_E0 * np.exp(WEEK_CENTRE * r_e)
LAM_ANCHOR = li0 + le0
li = li0.copy(); le = le0.copy()
for t in range(1, MAXD + 1):
    decay = np.exp(-(t - 1) / tau)
    shift = (t > cp_t)
    ri = r_inf + (r_i - r_inf) * decay + np.where(shift, d_i, 0.0)
    re = r_inf + (r_e - r_inf) * decay + np.where(shift, d_e, 0.0)
    li = li * np.exp(ri); le = le * np.exp(re)
    raw = li + le
    flow[:, t - 1] = raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0)

MEAN_FLOW = flow.mean(axis=0)
r_pre = (LAM_I0 * r_i + LAM_E0 * r_e) / LAM0
g_now = np.exp(7.0 * r_pre)

def lam_at(day):
    if day <= 0:
        return np.full(N, float(PRE_ANCHOR[day]))
    return flow[:, min(day, MAXD) - 1]

cfr = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI, N)
new_c = np.empty((N, 4)); new_d = np.empty((N, 4))
prev = 0
for k, (_l, _d, nd) in enumerate(HORIZONS):
    wc = flow[:, prev:nd].sum(axis=1) * RETRO_C * rng.gamma(NB_K_C, 1.0 / NB_K_C, N)
    s = IMMAT[k + 1]
    wc = wc * np.exp(rng.normal(0, s, N) - s * s / 2)
    wc = wc * np.where(rng.random(N) < LUMP_P_C, 1.0 + rng.uniform(LUMP_LO, LUMP_HI, N), 1.0)
    wd = np.zeros(N)
    for t in range(prev + 1, nd + 1):
        wd += W_SAME * lam_at(t) + (1.0 - W_SAME) * lam_at(t - 7)
    wd = wd * (cfr + CFR_DRIFT * k) * RETRO_D * rng.gamma(NB_K_D, 1.0 / NB_K_D, N)
    wd = wd * np.exp(rng.normal(0, s, N) - s * s / 2)
    wd = wd * np.where(rng.random(N) < LUMP_P_D, 1.0 + rng.uniform(LUMP_LO, LUMP_HI, N), 1.0)
    new_c[:, k] = wc; new_d[:, k] = wd
    prev = nd
cum_c = C0 + np.cumsum(new_c, axis=1)     # cumulative = anchor + sum of new ON EVERY PATH
cum_d = D0 + np.cumsum(new_d, axis=1)

line = "=" * 82
print(line); print("SHARED FRAME"); print(line)
print(f"  forecast_date {FCAST_DATE}   anchor {ANCHOR_DATE}  {C0} cases / {D0} deaths "
      f"(crude CFR {D0/C0:.4f})")
print(f"  horizons {[(h,d,n) for h,d,n in HORIZONS]}   current_week_ending {CURRENT_WEEK_ENDING}")
R_PRE_MU = (LAM_I0 * R_I_MU + LAM_E0 * R_E_MU) / LAM0
print(f"  lambda0 (anchor-WEEK average) = {LAM0:.4f}/day "
      f"(Ituri {LAM_I0:.4f} + extension {LAM_E0:.4f})")
print(f"  week-centred level ON the anchor day: median {float(np.median(LAM_ANCHOR)):.4f}/day "
      f"(x{float(np.median(LAM_ANCHOR))/LAM0:.4f} of the week average; observed last 3 days 72.67)")
print(f"  incidence-weighted anchor rate r = {R_PRE_MU:+.5f}/day = x{math.exp(7*R_PRE_MU):.4f}/week,"
      f" Rt = {Rt(R_PRE_MU):.3f}   (median g_now = {np.median(g_now):.4f})")

# ============================================================== 3.1 NUMBERS
print(); print(line); print("3.1 NUMBERS"); print(line)
def qv(x, p): return float(np.quantile(x, p))
med_new_c = [int(round(qv(new_c[:, k], 0.5))) for k in range(4)]
med_new_d = [int(round(qv(new_d[:, k], 0.5))) for k in range(4)]
med_cum_c = [C0 + sum(med_new_c[:k + 1]) for k in range(4)]
med_cum_d = [D0 + sum(med_new_d[:k + 1]) for k in range(4)]
print(f"{'h':>3} {'win':>4} {'new_c':>7} {'/day':>6} {'cum_c':>7} {'new_d':>7} {'/day':>6} "
      f"{'cum_d':>7} {'cumCFR':>7} {'margCFR':>8}")
for k, (hl, hd, nd) in enumerate(HORIZONS):
    win = nd - (HORIZONS[k - 1][2] if k else 0)
    print(f"{hl:>3} {win:4d} {med_new_c[k]:7d} {med_new_c[k]/win:6.1f} {med_cum_c[k]:7d} "
          f"{med_new_d[k]:7d} {med_new_d[k]/win:6.1f} {med_cum_d[k]:7d} "
          f"{med_cum_d[k]/med_cum_c[k]:7.4f} {med_new_d[k]/med_new_c[k]:8.4f}")

def qrow(x, floor=None, med_override=None):
    v = [int(round(qv(x, p))) for p in PCTS]
    if med_override is not None:
        v[9] = med_override
    if floor is not None:
        v = [max(z, floor) for z in v]
    v = [max(z, 0) for z in v]
    for i in range(1, 19):
        if v[i] < v[i - 1]:
            v[i] = v[i - 1]
    return v

num_rows = []
QNEW_C = [qrow(new_c[:, k], floor=0, med_override=med_new_c[k]) for k in range(4)]
QNEW_D = [qrow(new_d[:, k], floor=0, med_override=med_new_d[k]) for k in range(4)]
QCUM_C = [qrow(cum_c[:, k], floor=C0) for k in range(4)]
QCUM_D = [qrow(cum_d[:, k], floor=D0) for k in range(4)]
QCUM_C[0] = [C0 + z for z in QNEW_C[0]]
QCUM_D[0] = [D0 + z for z in QNEW_D[0]]
for k in range(1, 4):
    QCUM_C[k] = [max(a, b) for a, b in zip(QCUM_C[k], QCUM_C[k - 1])]
    QCUM_D[k] = [max(a, b) for a, b in zip(QCUM_D[k], QCUM_D[k - 1])]
for k, (hl, hd, nd) in enumerate(HORIZONS):
    for metric, typ, v in (("cases", "new", QNEW_C[k]), ("cases", "cumulative", QCUM_C[k]),
                           ("deaths", "new", QNEW_D[k]), ("deaths", "cumulative", QCUM_D[k])):
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, COUNTRY, metric, typ, hl, hd] + v)

print("\n  90 % interval widths (lo90-hi90):")
for k, (hl, _d, _n) in enumerate(HORIZONS):
    wn = QNEW_C[k][18] - QNEW_C[k][0]
    print(f"   {hl}  new cases {QNEW_C[k][0]:5d}-{QNEW_C[k][18]:5d} (w {wn:5d}, "
          f"{wn/QNEW_C[k][9]:5.1%} of median)   cum cases {QCUM_C[k][0]:5d}-{QCUM_C[k][18]:5d} "
          f"(w {QCUM_C[k][18]-QCUM_C[k][0]:5d})   new deaths {QNEW_D[k][0]:4d}-{QNEW_D[k][18]:4d}"
          f"   cum deaths {QCUM_D[k][0]:5d}-{QCUM_D[k][18]:5d}")

# ======================================================== 3.2 TURNING POINTS
print(); print(line); print("3.2 TURNING POINTS"); print(line)
# Tolerance narrowed from +/-7 % (2026-09-29) to +/-5 %: g_now is itself only about +6 %/week this
# run, so a +/-7 % band around it would absorb a genuine plateau (gbar = 1.00) into continued_trend.
TOL = math.log(1.05)
S_LAG = [1.0, 1.0, 1.0, 1.0]     # the death lag is carried structurally by the W_SAME blend

def classify(gbar, gn):
    """Regime by the NET change of the weekly growth factor at the ENDPOINT of +k against now
    (endpoint, not the extreme touched: up-then-down scores by where it ends).  g_now > 1 this
    run, so continued_trend = the mild rise of about +6 %/week persists, plateau = the growth
    stops without the curve turning materially down, peak_decline = the curve turns DOWN by at
    least 3 %/week, reacceleration = the rise becomes materially steeper."""
    out = np.empty(len(gbar), dtype=object)
    ratio = np.log(gbar / gn)
    out[:] = "continued_trend"
    up = ratio > TOL
    dn = ratio < -TOL
    out[up] = np.where(gbar[up] >= 1.03, "reacceleration", "plateau")
    out[dn] = np.where(gbar[dn] <= 0.97, "peak_decline", "plateau")
    return out

def round_to_one(p):
    r = [round(x, 2) for x in p]
    diff = round(1.0 - sum(r), 2)
    if abs(diff) >= 0.005:
        j = max(range(4), key=lambda i: p[i])
        r[j] = round(r[j] + diff, 2)
    return r

tp_rows, case_any = [], []
gbar_c, gbar_d = [], []
lam_m7 = li0 * np.exp(-7.0 * r_i) + le0 * np.exp(-7.0 * r_e)
mu_now = W_SAME * LAM_ANCHOR + (1.0 - W_SAME) * lam_m7
def lam_mod(day):
    if day <= 0:
        return li0 * np.exp(day * r_i) + le0 * np.exp(day * r_e)
    return flow[:, min(day, MAXD) - 1]
for k, (_l, _d, nd) in enumerate(HORIZONS):
    gbar_c.append((flow[:, nd - 1] / LAM_ANCHOR) ** (7.0 / nd))
    mu_h = W_SAME * lam_mod(nd) + (1.0 - W_SAME) * lam_mod(nd - 7)
    gbar_d.append((mu_h / mu_now) ** (7.0 / nd))

for k in range(4):
    lab = classify(gbar_c[k], g_now)
    cnt = {e: float((lab == e).sum()) / N for e in
           ("continued_trend", "reacceleration", "plateau", "peak_decline")}
    raw_print = "  ".join(f"{e} {cnt[e]:.3f}" for e in
                          ("continued_trend", "reacceleration", "plateau", "peak_decline"))
    p = [max(cnt[e], 0.01) for e in ("continued_trend", "reacceleration", "plateau", "peak_decline")]
    s = sum(p)
    ct, ra, pl, pd = round_to_one([x / s for x in p])
    any_ = round(ra + pl + pd, 2); ct = round(1.0 - any_, 2)
    case_any.append(any_)
    print(f"  cases  {HORIZONS[k][0]}  continued {ct:.2f}  reaccel {ra:.2f}  plateau {pl:.2f}  "
          f"peak_decline {pd:.2f}   any {any_:.2f}   (raw {raw_print})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], COUNTRY, "cases", ev,
                        HORIZONS[k][0], HORIZONS[k][1], f"{val:.2f}"])

for k in range(4):
    lab = classify(gbar_d[k], g_now)
    cnt = {e: float((lab == e).sum()) / N for e in
           ("continued_trend", "reacceleration", "plateau", "peak_decline")}
    raw_print = "  ".join(f"{e} {cnt[e]:.3f}" for e in
                          ("continued_trend", "reacceleration", "plateau", "peak_decline"))
    p = [max(cnt[e], 0.01) for e in ("continued_trend", "reacceleration", "plateau", "peak_decline")]
    s = sum(p)
    ct, ra, pl, pd = round_to_one([x / s for x in p])
    any_ = round(ra + pl + pd, 2); ct = round(1.0 - any_, 2)
    print(f"  deaths {HORIZONS[k][0]}  continued {ct:.2f}  reaccel {ra:.2f}  plateau {pl:.2f}  "
          f"peak_decline {pd:.2f}   any {any_:.2f}   (raw {raw_print})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], COUNTRY, "deaths", ev,
                        HORIZONS[k][0], HORIZONS[k][1], f"{val:.2f}"])

# ============================================================= 3.3 SPILLOVER
print(); print(line); print("3.3 SPILLOVER"); print(line)
F_DER = [float(MEAN_FLOW[:nd].sum() / MEAN_FLOW.sum()) for _l, _d, nd in HORIZONS]
F_FAST = [min(1.0, round(F_DER[i] + d, 3)) for i, d in enumerate((0.057, 0.070, 0.049, 0.0))]
F_SLOW = [max(0.0, round(F_DER[i] - d, 3)) for i, d in enumerate((0.028, 0.030, 0.016, 0.0))]
F_CONST = [nd / float(MAXD) for _l, _d, nd in HORIZONS]
print(f"  derived F {[f'{x:.3f}' for x in F_DER]}   elapsed-time-only "
      f"{[f'{nd/MAXD:.3f}' for _l,_d,nd in HORIZONS]}")
print(f"  F_fast {F_FAST}   F_slow {F_SLOW}   F_const {[f'{x:.3f}' for x in F_CONST]}")
TAU_LOCAL = [0.26, 0.47, 0.63, 0.76]      # fraction of a 15.3-d serial interval elapsed by +k

UG_SILENT_WK = 103 / 7.0                  # last Ugandan confirmed case 2026-06-21 -> 103 days
UG_LAPLACE = 0.5 / (UG_SILENT_WK + 1.0)
UG_TODATE = C0 / float(DAYS_SINCE_START)  # 8 442 confirmations over 141 days since 2026-05-14
UG_SCALE = LAM0 / UG_TODATE               # current intensity vs the outbreak-to-date mean
# corridor factor: North Kivu's Rwenzori axis (Beni, Mutwanga, Kyondo, Oicha, Mabalako) faces the
# Kasindi/Mpondwe crossing and every one of those zones was active to 1-2 October while the
# province rose 28 %; North Kivu's point-of-entry reporting completeness fell to 81.0 % on
# 2 October, the weakest nationally; a validated live suspect refused transfer at the Mankoko 2
# point of control (Mambasa) on 2 October.  Damped because Ituri's Uganda-facing zones are all
# silent (Aru 28 Aug, Aungba 20 Aug, Ariwara 17 Aug, Mahagi ended 27 Jul, Boga 24 Aug) and
# 97.0-97.9 % of travellers were screened at the monitored crossings every day of the week.
UG_CORRIDOR = 1.22
UG_HAZ = UG_LAPLACE * UG_SCALE * UG_CORRIDOR
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _l, _d, nd in HORIZONS]
print(f"  Uganda: silent {UG_SILENT_WK:.3f} wk -> Laplace {UG_LAPLACE:.6f}/wk"
      f" x intensity {UG_SCALE:.5f} x corridor {UG_CORRIDOR:.2f} = h {UG_HAZ:.6f}/wk")
print(f"  Uganda cumulative P(imported) {[f'{p:.4f}' for p in UG_P]}")

NEIGH = [   # name,                        p_imported(+4), c_i,   profile
    ("Uganda",                   None,  0.28, "const"),
    ("South Sudan",              0.132, 0.38, "slow"),
    ("Rwanda",                   0.064, 0.18, "fast"),
    ("Central African Republic", 0.062, 0.36, "slow"),
    ("Republic of the Congo",    0.046, 0.30, "slow"),
    ("Burundi",                  0.017, 0.26, "slow"),
    ("Tanzania",                 0.013, 0.20, "fast"),
    ("Zambia",                   0.006, 0.22, "fast"),
    ("Angola",                   0.005, 0.24, "fast"),
]
PROF = {"fast": F_FAST, "slow": F_SLOW, "const": F_CONST}
SRC = "DRC"
sp_rows = []
imp_h = [[] for _ in HORIZONS]; loc_h = [[] for _ in HORIZONS]; names = []
for name, p4, c_i, prof in NEIGH:
    names.append(name)
    F = PROF[prof]
    for k in range(4):
        pi = UG_P[k] if name == "Uganda" else 1.0 - (1.0 - p4) ** F[k]
        pl = pi * c_i * TAU_LOCAL[k]
        pi = min(max(round(pi, 3), 0.001), 0.999)
        pl = min(max(round(pl, 3), 0.001), pi)
        imp_h[k].append(pi); loc_h[k].append(pl)
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], SRC, name, "imported_case",
                        HORIZONS[k][0], HORIZONS[k][1], f"{pi:.3f}"])
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], SRC, name, "local_transmission",
                        HORIZONS[k][0], HORIZONS[k][1], f"{pl:.3f}"])
for k in range(4):
    for ev, lst in (("imported_case", imp_h[k]), ("local_transmission", loc_h[k])):
        prod = 1.0
        for p in lst: prod *= (1.0 - p)
        a = min(max(round(1.0 - prod, 3), max(lst)), min(sum(lst), 0.999))
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], SRC, "ANY_NEIGHBOUR", ev,
                        HORIZONS[k][0], HORIZONS[k][1], f"{a:.3f}"])
        print(f"  ANY {ev:<19} {HORIZONS[k][0]}  {a:.3f}   (max {max(lst):.3f} <= ANY <= "
              f"sum {sum(lst):.3f})")
print("  +4 by neighbour: " + ", ".join(f"{n} {p:.3f}" for n, p in zip(names, imp_h[3])))

eight = [p for n, p in zip(names, imp_h[3]) if n != "Uganda"]
pr = 1.0
for p in eight: pr *= (1 - p)
P_EIGHT = 1 - pr
CW_PAST = 8 * DAYS_SINCE_START / 7.0
LAP = 0.5 / (CW_PAST + 1.0)
CW_FUT = 8 * MAXD / 7.0
print(f"\n  P(any of the eight never-affected neighbours, +4) = {P_EIGHT:.3f}")
print(f"    Laplace null: 0 importations in {DAYS_SINCE_START} d = {CW_PAST:.1f} country-weeks -> "
      f"{LAP:.6f}/country-week; intensity x{UG_SCALE:.4f}; {CW_FUT:.2f} country-weeks ahead")
BEST = None
for fr, why in ((1.39, "measured northern-frontier intensification (Haut-Uele+Bas-Uele 3.571 vs 2.567/d)"),
                (1.84, "measured eastern-frontier intensification (North Kivu 21.571 vs 11.752/d)"),
                (2.15, "plus Sud Ubangi's arrival on the CAR / RoC frontier"),
                (2.45, "plus the documented swabbing / POE / referral ascertainment failures")):
    lam = LAP * UG_SCALE * fr * CW_FUT
    P = 1 - math.exp(-lam); BEST = P
    print(f"      frontier x{fr:.2f} -> expected {lam:.4f} -> P {P:.3f}   ({why})")
print(f"    margin of the published eight-neighbour aggregate over the most generous benchmark: "
      f"{P_EIGHT/BEST - 1:+.1%}")

# ========================================================= 3.4 UNDERREPORTING
print(); print(line); print("3.4 UNDERREPORTING (present-state nowcast, keyed to the anchor)"); print(line)
# ONE reporting-rate distribution per metric: logit-normal, carried through into
# underreporting_rate = 1 - r (bounds swap) and underreporting_factor = 1/r (bounds swap).
# Both medians cut from the 2026-09-29 run (0.580 / 0.648) on four signals, all documented in
# the reasoning file: the throughput/positivity reversal, the post-mortem share of confirmed
# cases rising 28.3 % -> 35.3 %, contact follow-up at 73.1 % (North Kivu 60.2 %), and the
# independent epiforecasts release of 2026-10-01.
RR_PAR = {"cases":  (0.545, 0.470),       # median, logit-scale SD
          "deaths": (0.620, 0.490)}
ASYMP_SHARE = 0.169   # share of INFECTIONS that never become a case by symptom onset; the value
                      # that maps the epiforecasts central reported share of infections (0.453)
                      # onto this deliverable's case reporting rate (0.545).  Stated, not fitted.
def logit(p): return math.log(p / (1 - p))
def rr_quantiles(metric):
    med, sd = RR_PAR[metric]
    mu = logit(med)
    z = stats.norm.ppf(PCTS)
    return 1.0 / (1.0 + np.exp(-(mu + sd * z)))
RR_Q = {m: rr_quantiles(m) for m in ("cases", "deaths")}
ur_rows = []
for m in ("cases", "deaths"):
    r = RR_Q[m]
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, COUNTRY, m, "reporting_rate"] +
                   [f"{v:.3f}" for v in r])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, COUNTRY, m, "underreporting_rate"] +
                   [f"{1 - v:.3f}" for v in r[::-1]])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, COUNTRY, m, "underreporting_factor"] +
                   [f"{1 / v:.2f}" for v in r[::-1]])
    print(f"  {m:<6} reporting_rate median {r[9]:.3f}  50 % [{r[4]:.3f}, {r[14]:.3f}]  "
          f"90 % [{r[0]:.3f}, {r[18]:.3f}]  factor {1/r[9]:.2f} ({1/r[18]:.2f}-{1/r[0]:.2f})")
RC, RD = RR_Q["cases"][9], RR_Q["deaths"][9]
print(f"  implied true CFR = {D0/C0:.4f} x {RC:.3f}/{RD:.3f} = {D0/C0*RC/RD:.4f}"
      f"   (BDBV reference band 0.330-0.548)")
print(f"  external check: epiforecasts (cutoff 2026-09-27) 8 116 confirmed, infections 30 % "
      f"16 297-19 667 -> reported share of INFECTIONS ~{8116/17982:.3f};")
print(f"    mapped onto cases by symptom onset at an asymptomatic share of {ASYMP_SHARE:.3f}: "
      f"{8116/17982/(1-ASYMP_SHARE):.3f}  vs this run's case median {RC:.3f}")

# ======================================================== 3.5 LATE REPORTING
print(); print(line)
print(f"3.5 LATE REPORTING (cohort week {CURRENT_WEEK_ENDING}, onsets/deaths 2026-09-28..10-04)")
print(line)
# Mixture weights measured in repo on the anchor week 2026-09-26..10-02:
#   cases : 160 of the week's 453 new confirmed cases (35.32 %) were community deaths confirmed by
#           post-mortem swab, i.e. never detected alive (28.27 % the previous week)
#   deaths: 68 of 228 (29.83 %) were intra-CTE deaths, reported the day they occur;
#           160 of 228 (70.18 %) were community deaths needing interception and a post-mortem swab
# Administrative arm raised 0.06 -> 0.07: on 2 October the security pillar's section carried its
# heading with no activity at all, only 4 of Haut-Uele's 7 health zones reported infection
# prevention, Ituri's community-engagement reporting covered 9 of its 28 affected zones, only 2 of
# the 7 provincial health divisions reported safeguarding, South Kivu transmitted no alert data,
# and on 30 September alert verification fell to 57.9 %, leaving more than a thousand alerts
# raised that day unverified.
PM_SHARE_CASES = 160 / 453.0
INTRA_SHARE_DEATHS = 68 / 228.0
COMM_SHARE_DEATHS = 160 / 228.0
W_ADMIN = 0.07
ADMIN_ARM = (W_ADMIN, 14.0, 9.0)
DELAY = {
    "cases":  [((1 - W_ADMIN) * (1 - PM_SHARE_CASES), 4.0, 3.0),
               ((1 - W_ADMIN) * PM_SHARE_CASES,      10.5, 4.5),
               ADMIN_ARM],
    "deaths": [((1 - W_ADMIN) * INTRA_SHARE_DEATHS,   0.6, 0.8),
               ((1 - W_ADMIN) * COMM_SHARE_DEATHS,    2.8, 2.6),
               ADMIN_ARM],
}
SIGMA_M = {"cases": 0.33, "deaths": 0.35}
LUMP_DELAY_P, LUMP_DELAY_LO, LUMP_DELAY_HI = 0.19, 0.25, 0.90
SHAPE_CAP = 0.999
NS = 200_000
rng2 = np.random.default_rng(SEED + 1)

def Phi(metric, m, k):
    tot = np.zeros_like(m)
    for a in range(7):
        x = (a + 0.5 + 7 * k)
        for w, mean, sd in DELAY[metric]:
            sh = (mean / sd) ** 2; sc = sd * sd / mean
            tot += w * stats.gamma.cdf(x / m, a=sh, scale=sc)
    return tot / 7.0

fu_rows = []
LR_H = [(h, d) for h, d, _ in HORIZONS]
LATE_MED = {}
for metric in ("cases", "deaths"):
    z = rng2.standard_normal(NS)
    m = np.exp(SIGMA_M[metric] * z)
    m = m * np.where(rng2.random(NS) < LUMP_DELAY_P,
                     1.0 + rng2.uniform(LUMP_DELAY_LO, LUMP_DELAY_HI, NS), 1.0)
    P = [Phi(metric, m, k) for k in range(5)]
    u0 = np.clip(1.0 - P[0], 0.0, SHAPE_CAP)
    late = [np.clip(P[k + 1] - P[k], 0.0, 1.0) for k in range(4)]
    still = [np.clip(1.0 - P[k + 1], 0.0, 1.0) for k in range(4)]
    assert np.max(np.abs(u0 - (sum(late) + still[3]))) < 1e-9
    for k in range(4):
        assert np.max(np.abs(still[k] - (u0 - sum(late[:k + 1])))) < 1e-9
    blocks = [("unreported_this_week", "0", CURRENT_WEEK_ENDING, u0)]
    for k in range(4):
        blocks.append(("late_report_fraction", f"+{k+1}", LR_H[k][1], late[k]))
    for k in range(4):
        blocks.append(("still_unreported_fraction", f"+{k+1}", LR_H[k][1], still[k]))
    qs = {}
    for qty, h, hwe, arr in blocks:
        v = [float(np.quantile(arr, p)) for p in PCTS]
        for i in range(1, 19):
            if v[i] < v[i - 1]: v[i] = v[i - 1]
        v = [min(max(x, 0.0), 1.0) for x in v]
        qs[(qty, h)] = v
        fu_rows.append([FCAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY, metric, qty,
                        h, hwe] + [f"{x:.3f}" for x in v])
    LATE_MED[metric] = qs
    rr = RR_Q[metric][9]
    print(f"  {metric:<6} Phi_0 (reported by the week's end) = {float(np.median(P[0])):.4f}"
          f"   -> unreported_this_week median {qs[('unreported_this_week','0')][9]:.3f}")
    print(f"         late_report medians  " +
          "  ".join(f"+{k+1} {qs[('late_report_fraction', f'+{k+1}')][9]:.3f}" for k in range(4)))
    print(f"         still_unreported     " +
          "  ".join(f"+{k+1} {qs[('still_unreported_fraction', f'+{k+1}')][9]:.3f}" for k in range(4)))
    print(f"         implied share of the cohort's TRUE {metric} reported by +k = "
          f"reporting_rate {rr:.3f} x (1 - still_+k): " +
          "  ".join(f"+{k+1} {rr*(1-qs[('still_unreported_fraction', f'+{k+1}')][9]):.3f}"
                    for k in range(4)) +
          f"   (ever-reported ceiling {rr:.3f})")
    s = sum(qs[("late_report_fraction", f"+{k+1}")][9] for k in range(4)) + \
        qs[("still_unreported_fraction", "+4")][9]
    print(f"         median identity check: sum(late)+still_+4 = {s:.3f}  vs u0 "
          f"{qs[('unreported_this_week','0')][9]:.3f}")

# ==================================================================== WRITE
HDRS = {
    "numbers": ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date"] + QCOLS,
    "turning_points": ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                       "event", "horizon", "horizon_date", "probability"],
    "spread": ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
               "neighbour_country", "event", "horizon", "horizon_date", "probability"],
    "underreporting": ["forecast_date", "anchor_date", "country", "metric", "quantity"] + QCOLS,
    "future_underreporting": ["forecast_date", "anchor_date", "current_week_ending", "country",
                              "metric", "quantity", "horizon", "horizon_week_ending"] + QCOLS,
}
def write(target, rows):
    path = f"{REPO}/forecasts/all/{target}/{FCAST_DATE}_full.csv"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(HDRS[target]); w.writerows(rows)
    print(f"  wrote {path}  ({len(rows)} data rows)")

print(); print(line); print("WRITING"); print(line)
write("numbers", num_rows)
write("turning_points", tp_rows)
write("spread", sp_rows)
write("underreporting", ur_rows)
write("future_underreporting", fu_rows)

# ------------------------------------------------- benchmark placement
print(); print(line); print("BENCHMARK PLACEMENT of the +4 cumulative case distribution"); print(line)
xs4 = np.sort(cum_c[:, 3])
def pct(v): return float(np.searchsorted(xs4, v)) / len(xs4)
LAM_A_MED = float(np.median(LAM_ANCHOR))
def expo(r, base=LAM_A_MED, days=MAXD, c0=C0):
    return c0 + (base * (math.exp(r * days) - 1.0) / r if abs(r) > 1e-9 else base * days)
for lab, val in (
        ("28-day fit r=-0.01494", expo(-0.01494)),
        ("35-day fit r=-0.01280", expo(-0.01280)),
        ("14d-on-14d r=-0.01977", expo(-0.01977)),
        ("42-day fit r=-0.00698", expo(-0.00698)),
        ("21-day fit r=-0.00705", expo(-0.00705)),
        ("component blend 14-day r=-0.00719", expo(-0.00719)),
        ("17-day fit r=+0.00224", expo(+0.00224)),
        ("this run's anchor rate r=+0.00870 held constant", expo(R_PRE_MU)),
        ("flat 7-increment baseline 64.71/d (no change at all)", C0 + LAM0 * MAXD),
        ("14-day fit r=+0.02133", expo(+0.02133)),
        ("week-on-week / component blend 7-day r=+0.02700", expo(+0.02700)),
        ("positivity-adjusted r=+0.04428", expo(+0.04428)),
        ("medRxiv ensemble w=0.85 on the flat baseline",
         0.85 * (C0 + LAM0 * MAXD) + 0.15 * expo(-0.00705)),
        ("this run median", med_cum_c[3])):
    print(f"  {lab:<52} {val:8.0f}   percentile {pct(val):6.1%}")
print(f"  90 % band +4 cumulative cases  {QCUM_C[3][0]}-{QCUM_C[3][18]}")
xs4d = np.sort(cum_d[:, 3])
D0RATE = 228 / 7.0
D0A = D0RATE * math.exp(WEEK_CENTRE * R_PRE_MU)
for lab, v in (("flat death baseline 32.57/d", D0 + D0RATE * MAXD * RETRO_D),
               ("21-day death fit r=-0.00693", D0 + D0A * (math.exp(-0.00693*MAXD)-1)/-0.00693),
               ("28-day death fit r=-0.01799", D0 + D0A * (math.exp(-0.01799*MAXD)-1)/-0.01799),
               ("week-on-week death r=+0.03698", D0 + D0A * (math.exp(0.03698*MAXD)-1)/0.03698)):
    print(f"  {lab:<52} {v:8.0f}   percentile "
          f"{float(np.searchsorted(xs4d, v))/len(xs4d):6.1%}")
print("\nmodel complete")
