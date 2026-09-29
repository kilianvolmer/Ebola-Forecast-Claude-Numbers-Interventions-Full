#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease outbreak
in the DEMOCRATIC REPUBLIC OF THE CONGO, run date 2026-09-29.  One pass, one shared
frame, five CSVs, all under forecasts/all/:

  numbers/2026-09-29_full.csv               16 rows  (2 metrics x 2 types x 4 horizons)
  turning_points/2026-09-29_full.csv        40 rows  (2 metrics x 5 events x 4 horizons)
  spread/2026-09-29_full.csv                80 rows  (9 neighbours + ANY) x 2 events x 4 horizons
  underreporting/2026-09-29_full.csv         6 rows  (3 quantities x 2 metrics)
  future_underreporting/2026-09-29_full.csv 18 rows  (9 per metric)

All 19 quantile columns: lo90 lo80 ... lo10 median hi10 ... hi90
                       = percentiles 5 10 15 20 25 30 35 40 45 50 55 ... 95.

CURRENT-OUTBREAK FIGURES: in-repository only.  Every one is reconciled in
forecasts/all/scripts/diagnostics_2026-09-29.py against
  data/processed/DRC_numerical_data_daily.csv    chain to 2026-09-26 = 8 067 / 3 901  (the anchor)
  data/spread-summaries/spread_summary.json      INSP sitreps n 001-135, WHO ext. sitreps 17-19,
                                                 Africa CDC briefs -- daily national AND provincial
                                                 confirmations, community-vs-intra-CTE death split
  data/npi-summaries/npi_summary.json            daily provincial laboratory throughput / positivity
  data/context-summaries/context_summary.json    contact follow-up, alert cascade, POE completeness,
                                                 pillar-reporting gaps, WHO readiness categorisation
  data/pharma-summaries/pharma_summary.json      ERVEBO: research protocol only (SAGE 19 Aug 2026)
  data/processed/uganda/*.csv|json               Uganda 20 / 2, last confirmed case 2026-06-21

EXTERNAL SOURCES -- METHOD, PARAMETERS AND EXTERNAL CHECKS ONLY (never outbreak counts):
  generation interval gamma mean 15.3 d SD 9.3 d; onset-to-death ~8-9 d
      WHO Ebola Response Team, NEJM 2014;371:1481-95, doi 10.1056/NEJMoa1411100
  R = 1/M(-r) = (1 + r/b)^a          Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548
      MacNeil et al., Emerg Infect Dis 2010;16:1969-72 (Bundibugyo 2007, 40 % among confirmed)
      Kratz et al., PLOS ONE 2015;10:e0129333        (Isiro 2012, 33 % among confirmed, 54.8 % clinical)
  BDBV 2007 Rt 1.55 (1.02-2.36) pre / 0.50 (0.17-1.15) post; CFR 31.4 % / 25.1 %; ~15 % of
  cases missed (2.7-31.7 %)
      de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175
      https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article        (re-verified 2026-09-29)
  test-positivity ascertainment correction, adjusted ~ reported x sqrt(p/p_ref)
      Russell et al., BMC Medicine 2020;18:332, doi 10.1186/s12916-020-01790-9
  occurred-but-not-yet-reported / right-truncation nowcasting; delay distributions are
  non-stationary and "can create a misleading impression of declining trends"
      Hoehle & an der Heiden, Biometrics 2014;70:993-1002
  recent-increment baseline the best point forecast for cases (ensemble w ~ 0.8-0.9 cases,
  0.5-0.6 deaths); 21 d the longest routine horizon
      medRxiv 2026, doi 10.64898/2026.07.28.26359159
  importation risk = P(exportation) x destination detection capacity
      Gomes et al., PLOS Currents Outbreaks 2014,
      doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5
  EXTERNAL CHECK on 3.4 (new this run): epiforecasts "Estimating the current size of the 2026 DRC
      Bundibugyo virus outbreak", https://epiforecasts.io/BVDOutbreakSize/stable/ , data cutoff
      2026-09-16, page updated 2026-09-21: cumulative infections 12 473 (90 % 10 106-20 113)
      against 7 475 laboratory-confirmed -> central reporting share 0.599, stated underreporting
      factor 1.4-2.7x; latest R 1.03 (90 % 0.92-1.34).       (fetched 2026-09-29)
  EXTERNAL CHECK on 3.3 (new this run): Chamla et al., "Size of the 2026 Ebola outbreak and risk of
      cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo", Lancet Infect Dis
      2026, doi 10.1016/S1473-3099(26)00320-8, PMID 42349475; press summary
      https://www.eurekalert.org/news-releases/1133585 -- stochastic SEIRD ensemble, data cutoff
      2026-06-22, 12-week horizon: South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 %; central
      trajectory "around 8 210 confirmed cases by September 2026".   (fetched 2026-09-29)

WHAT CHANGED vs the 2026-09-22 run
  * anchor 2026-09-19 (7 672/3 699) -> 2026-09-26 (8 067/3 901), taken from the processed CSV,
    which has caught up and now runs to the anchor day.
  * THE DECLINE CONTINUED AND IS NOW LABORATORY-CORROBORATED.  Weekly confirmations
    596 -> 472 -> 395 (85.14 -> 67.43 -> 56.43/day).  National sample throughput ROSE
    376.3 -> 414.4/day (+10.1 %) while national positivity FELL 17.92 -> 13.58 %.  Fewer cases
    on more tests at lower positivity is a real decline; the positivity-adjusted rate
    (-0.0456/day) is STEEPER than the reported one (-0.0254/day).  This is the exact reverse of
    last week, when a 30 % throughput collapse made a third of the fall an artefact.
  * The components converged: Ituri 42.57 -> 34.57/day (r7 -0.0297), extension 24.86 -> 21.86
    (r7 -0.0184).  Last week they were 0.085/day apart; now 0.011.
  * The 7-day log-linear fit is +0.0378 (s.e. 0.0491) because of a single high day, 26 September
    (78 cases, Ituri 57 at 26.9 % positivity, INSP: "most marked in Mandima").  The 17- and
    21-day fits (-0.0275 +/- 0.0103, -0.0258 +/- 0.0071) are the tightest and clearly negative.
  * Sud Ubangi notified a SECOND confirmed case on 22 September, a LIVING case -> onward
    transmission in Bulu health zone, in the province bordering CAR and the Republic of the Congo.
  * North Kivu's bed constraint was relieved: the Matanda and ITAV treatment centres were opened
    and handed over on 21 September in Butembo/Katwa, where there had been no bed at all.
  * Surveillance: contact follow-up fell to 74.7 % (26 Sep), a series low; POE reporting
    completeness rose to 98-99 %; an armed incursion killed a screening provider at the Vulemba
    point of control (North Kivu) on 26 September; a body from Uganda intercepted at Dele
    (Rwampara, Ituri) on 26 September could not be swabbed (0 % of bodies swabbed that day);
    a fire at Mambasa general referral hospital sent 6 suspected cases back into the community
    untested on 22 September.
  * METHOD CORRECTION in 3.5.  The late-reporting cohort is defined by SYMPTOM ONSET (cases) and
    DATE OF DEATH (deaths).  This run builds the backfill from an explicit onset-to-report and
    death-to-report delay distribution, whose mixture weights are the measured community
    post-mortem-swab shares, instead of from an assumed "share already in hand".  Because
    62.9 % of confirmed deaths are community post-mortem swabs (confirmed within days of death)
    and 37.1 % are intra-CTE deaths (reported the same day), the DEATH cohort backfills much
    FASTER than the case cohort -- the reverse of the previous runs' ordering, which had
    (incorrectly for this deliverable) used the case-to-death lag rather than the
    death-to-report delay.
"""
import csv, math, os, bisect
import numpy as np
from scipy import stats

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED, NDRAW = 20260929, 300_000
rng = np.random.default_rng(SEED)

# ============================================================== SHARED FRAME
FCAST_DATE = "2026-09-29"                 # pipeline runtime contract (Tuesday, UTC)
ANCHOR_DATE = "2026-09-26"                # latest date the DRC series reports either metric
CURRENT_WEEK_ENDING = "2026-09-27"        # latest Sunday on or before forecast_date
HORIZONS = [("+1", "2026-10-04", 8), ("+2", "2026-10-11", 15),
            ("+3", "2026-10-18", 22), ("+4", "2026-10-25", 29)]
COUNTRY = "DRC"
C0, D0 = 8067, 3901                       # anchor; provincial cumulatives sum to both exactly

# 19 quantile levels, in CSV column order
PCTS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
        0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

# ===================================================== 1. LATENT TRANSMISSION
# Two components on their own exponential rates, both relaxing toward a common long-run
# rate, with a soft reporting ceiling.  Anchored on the complete week 20-26 September.
LAM_I0 = 242 / 7.0        # Ituri      242 confirmations 20-26 Sep = 34.5714/day
LAM_E0 = 153 / 7.0        # extension  NK 121 + HU 24 + Tshopo 4 + Bas-Uele 3 + Sud Ubangi 1
LAM0 = LAM_I0 + LAM_E0    # = 56.4286/day = the recent-7-increment baseline

# ---- named judgement calls (each documented in the reasoning file) --------------------
# Ituri: 7-day-on-7-day -0.0297, 14-day -0.0127, positivity-adjusted 7-day -0.0525.
# Centred between the 7- and 14-day figures and shaded DOWN (not up) because the positivity
# correction now supports the decline; the positive tail carries the 26 September Mandima day.
R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0230, 0.0176, -0.060, +0.030
# extension: 7-day -0.0184, 14-day -0.0497.  The 14-day figure is contaminated by the one-off
# North Kivu collapse (38.43 -> 19.00) which has now STOPPED (19.00 -> 17.29, r7 -0.0135), so the
# 7-day figure is the more informative one here; centred just below it.
R_E_MU, R_E_SD, R_E_LO, R_E_HI = -0.0210, 0.0222, -0.072, +0.036
# damping target: the 28 / 35 / 42-day fits (-0.0165 / -0.0095 / -0.0080)
R_INF_MU, R_INF_SD, R_INF_LO, R_INF_HI = -0.0090, 0.0126, -0.040, +0.024
TAU_LO, TAU_HI = 10.0, 26.0               # relaxation time (days)
# WEEK-CENTRING CORRECTION (the main methodological change of this run).  LAM_I0/LAM_E0 are the
# ANCHOR WEEK's AVERAGE daily confirmations, which belong to the week's midpoint, 3 days before
# the anchor day, not to the anchor day itself.  Integrating forward from the week average as
# though it were the day-0 level over-states the starting level by exp(3|r|) ~ 7 %.  The
# 2026-09-22 run made exactly that error and its +1 median came in 9.4 % HIGH (494 over 8 days
# against a realised 56.43/day, i.e. ~451).  Back-projecting each component's week average to
# the anchor day with its own rate removes the bias; it also makes the model reproduce the
# observed week-on-week ratio when the fitted rate is held constant.
WEEK_CENTRE = 3.0

# change point: three evidence-named branches
P_CHANGE = 0.54
BRANCH = [("control_consolidates",      0.24, -0.020, -0.020),
          ("ituri_mandima_rebound",     0.18, +0.034, +0.006),
          ("extension_reescalation",    0.12, +0.000, +0.043)]
CP_MAX = 24.0
# soft reporting ceiling on total daily confirmations.  Raised 250 -> 300: sample submission
# recovered to 414/day against a laboratory network capacity above 4 700/day.
CAP_MED, CAP_LOGSD = 300.0, 0.32

# deaths
CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.492, 0.050, 0.335, 0.655   # 14-day marginal CFR 13-26 Sep = 0.4913
CFR_DRIFT = 0.0
W_SAME = 127 / 202.0                      # community post-mortem-swab share of confirmed deaths,
                                          # 20-26 Sep = 0.62871 (61.16 % last week, 68.27 % before)
# reporting noise
RETRO_C, RETRO_D = 1.005, 1.008           # routine retrospective drip; no documented
                                          # harmonisation event since 2026-08-22
LUMP_P_C, LUMP_P_D = 0.14, 0.16
LUMP_LO, LUMP_HI = 0.006, 0.060
NB_K_C, NB_K_D = 20.0, 16.0               # window-level negative-binomial overdispersion,
                                          # widened from 24/19: the daily series ran 40-78 inside
                                          # the anchor week and the 7-day fit is +0.038 against a
                                          # 21-day fit of -0.026
IMMAT = {1: 0.012, 2: 0.050, 3: 0.098, 4: 0.150}   # model-immaturity log-SD inflation

GT_MEAN, GT_SD = 15.3, 9.3
GT_SHAPE = (GT_MEAN / GT_SD) ** 2
GT_RATE = GT_SHAPE / GT_MEAN
def Rt(r): return (1.0 + r / GT_RATE) ** GT_SHAPE

# observed national confirmations on the anchor day and the six before it (INSP n 129-135,
# every one reconciled against the CSV chain)
PRE_ANCHOR = {0: 78, -1: 43, -2: 56, -3: 70, -4: 47, -5: 40, -6: 61}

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

# integrate the two-component latent daily path
flow = np.empty((N, MAXD))
li0 = LAM_I0 * np.exp(WEEK_CENTRE * r_i)      # component level ON the anchor day
le0 = LAM_E0 * np.exp(WEEK_CENTRE * r_e)
LAM_ANCHOR = li0 + le0                        # model day-0 level (per draw)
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
    """latent (or observed, for day <= 0) daily confirmations, vectorised over draws."""
    if day <= 0:
        return np.full(N, float(PRE_ANCHOR[day]))
    return flow[:, min(day, MAXD) - 1]

# per-window new reported counts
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

line = "=" * 80
print(line); print("SHARED FRAME"); print(line)
print(f"  forecast_date {FCAST_DATE}   anchor {ANCHOR_DATE}  {C0} cases / {D0} deaths "
      f"(crude CFR {D0/C0:.4f})")
print(f"  horizons {[(h,d,n) for h,d,n in HORIZONS]}   current_week_ending {CURRENT_WEEK_ENDING}")
R_PRE_MU = (LAM_I0 * R_I_MU + LAM_E0 * R_E_MU) / LAM0
print(f"  lambda0 (anchor-WEEK average) = {LAM0:.4f}/day "
      f"(Ituri {LAM_I0:.4f} + extension {LAM_E0:.4f})")
print(f"  week-centred level ON the anchor day: median {float(np.median(LAM_ANCHOR)):.4f}/day "
      f"(x{float(np.median(LAM_ANCHOR))/LAM0:.4f} of the week average)")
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
    for i in range(1, 19):                     # enforce ascending
        if v[i] < v[i - 1]:
            v[i] = v[i - 1]
    return v

num_rows = []
QNEW_C = [qrow(new_c[:, k], floor=0, med_override=med_new_c[k]) for k in range(4)]
QNEW_D = [qrow(new_d[:, k], floor=0, med_override=med_new_d[k]) for k in range(4)]
# cumulative quantiles are the quantiles of the cumulative DISTRIBUTION -- they do not add,
# except at +1 where cumulative is a monotone function of the +1 new count (enforced below).
QCUM_C = [qrow(cum_c[:, k], floor=C0) for k in range(4)]
QCUM_D = [qrow(cum_d[:, k], floor=D0) for k in range(4)]
# +1 cumulative MUST equal anchor + (+1) new at EVERY quantile (identity on every path)
QCUM_C[0] = [C0 + z for z in QNEW_C[0]]
QCUM_D[0] = [D0 + z for z in QNEW_D[0]]
# cumulative non-decreasing across horizons at every quantile
for k in range(1, 4):
    QCUM_C[k] = [max(a, b) for a, b in zip(QCUM_C[k], QCUM_C[k - 1])]
    QCUM_D[k] = [max(a, b) for a, b in zip(QCUM_D[k], QCUM_D[k - 1])]

for k, (hl, hd, nd) in enumerate(HORIZONS):
    for metric, typ, v in (("cases", "new", QNEW_C[k]), ("cases", "cumulative", QCUM_C[k]),
                           ("deaths", "new", QNEW_D[k]), ("deaths", "cumulative", QCUM_D[k])):
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, COUNTRY, metric, typ, hl, hd] + v)

print("\n  90 % interval widths (lo90-hi90):")
for k, (hl, _d, _n) in enumerate(HORIZONS):
    print(f"   {hl}  new cases {QNEW_C[k][0]:5d}-{QNEW_C[k][18]:5d} (w {QNEW_C[k][18]-QNEW_C[k][0]:5d})"
          f"   cum cases {QCUM_C[k][0]:5d}-{QCUM_C[k][18]:5d} (w {QCUM_C[k][18]-QCUM_C[k][0]:5d})"
          f"   new deaths {QNEW_D[k][0]:4d}-{QNEW_D[k][18]:4d}"
          f"   cum deaths {QCUM_D[k][0]:5d}-{QCUM_D[k][18]:5d}")

# ======================================================== 3.2 TURNING POINTS
print(); print(line); print("3.2 TURNING POINTS"); print(line)
TOL = math.log(1.07)
# No extra death-regime attenuation is applied this run.  In previous runs S_LAG discounted the
# death regime by hand because 37 % of confirmed deaths lag the case they belong to by ~7 days.
# That lag is now carried STRUCTURALLY: the death level is the W_SAME/(1-W_SAME) blend of the
# latent path at t and at t-7, and both the "now" and the "+k" reference levels are built from
# the same blend, so a change point reaches the death series diluted by (1 - W_SAME) = 0.371 on
# its own.  Applying S_LAG as well would double-count it.
S_LAG = [1.0, 1.0, 1.0, 1.0]

def classify(gbar, gn):
    """Regime by the NET change of the weekly growth factor at the ENDPOINT of +k against
    now (endpoint, not the extreme touched: up-then-down scores by where it ends).
    g_now < 1 here, so continued_trend = the decline continues at about -14 %/week,
    peak_decline = the decline becomes materially STEEPER, plateau = it flattens out,
    reacceleration = the curve turns UP."""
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
for k, (_l, _d, nd) in enumerate(HORIZONS):
    # regimes are measured against the MODEL's own day-0 level, week-centred, so the
    # comparison is like-for-like (a week average against a point level would bias gbar).
    gbar_c.append((flow[:, nd - 1] / LAM_ANCHOR) ** (7.0 / nd))
    lam_m7 = li0 * np.exp(-7.0 * r_i) + le0 * np.exp(-7.0 * r_e)   # model level at day -7
    mu_now = W_SAME * LAM_ANCHOR + (1.0 - W_SAME) * lam_m7
    def lam_mod(day):
        if day <= 0:
            return li0 * np.exp(day * r_i) + le0 * np.exp(day * r_e)
        return flow[:, min(day, MAXD) - 1]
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
    raw = [float((lab == e).sum()) / N for e in ("reacceleration", "plateau", "peak_decline")]
    raw = [x * S_LAG[k] for x in raw]
    tot, capv = sum(raw), 0.97 * case_any[k]
    if tot > capv and tot > 0:
        raw = [x * capv / tot for x in raw]
    ra, pl, pd = [max(x, 0.01) for x in raw]
    ct, ra, pl, pd = round_to_one([1.0 - (ra + pl + pd), ra, pl, pd])
    ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
    any_ = round(ra + pl + pd, 2)
    guard = 0
    while any_ > case_any[k] and guard < 60:
        j = int(np.argmax([ra, pl, pd]))
        if j == 0: ra = round(ra - 0.01, 2)
        elif j == 1: pl = round(pl - 0.01, 2)
        else: pd = round(pd - 0.01, 2)
        ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
        any_ = round(ra + pl + pd, 2); guard += 1
    ct = round(1.0 - any_, 2)
    print(f"  deaths {HORIZONS[k][0]}  continued {ct:.2f}  reaccel {ra:.2f}  plateau {pl:.2f}  "
          f"peak_decline {pd:.2f}   any {any_:.2f}  (<= cases {case_any[k]:.2f})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[k][2], COUNTRY, "deaths", ev,
                        HORIZONS[k][0], HORIZONS[k][1], f"{val:.2f}"])

# ============================================================= 3.3 SPILLOVER
print(); print(line); print("3.3 SPILLOVER"); print(line)
# The exportation-hazard time profile is DERIVED from the numbers mean latent path, not chosen:
# F_k = (sum of the mean path to t_k) / (sum to t_4).  A declining path FRONT-loads the hazard.
F_DER = [float(MEAN_FLOW[:nd].sum() / MEAN_FLOW.sum()) for _l, _d, nd in HORIZONS]
F_FAST = [min(1.0, round(F_DER[i] + d, 3)) for i, d in enumerate((0.057, 0.070, 0.049, 0.0))]
F_SLOW = [max(0.0, round(F_DER[i] - d, 3)) for i, d in enumerate((0.028, 0.030, 0.016, 0.0))]
F_CONST = [nd / 29.0 for _l, _d, nd in HORIZONS]
print(f"  derived F {[f'{x:.3f}' for x in F_DER]}   elapsed-time-only "
      f"{[f'{nd/29:.3f}' for _l,_d,nd in HORIZONS]}")
print(f"  F_fast {F_FAST}   F_slow {F_SLOW}   F_const {[f'{x:.3f}' for x in F_CONST]}")
TAU_LOCAL = [0.24, 0.45, 0.62, 0.75]      # fraction of a 15.3-d serial interval elapsed by +k

# Uganda: Laplace on the realised silent period, scaled to current source intensity, times a
# documented corridor factor.  Last confirmed Ugandan case 2026-06-21 -> 97 silent days.
UG_SILENT_WK = 97 / 7.0
UG_LAPLACE = 0.5 / (UG_SILENT_WK + 1.0)
UG_TODATE = C0 / 135.0                    # 8 067 confirmations over 135 days since 2026-05-14
UG_SCALE = LAM0 / UG_TODATE               # current intensity vs the outbreak-to-date mean
UG_CORRIDOR = 1.12                        # the 26 September Dele interception: a body coming FROM
                                          # UGANDA could not be swabbed and 0 % of bodies
                                          # intercepted at Ituri's crossings were swabbed that day
UG_HAZ = UG_LAPLACE * UG_SCALE * UG_CORRIDOR
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _l, _d, nd in HORIZONS]
print(f"  Uganda: silent {UG_SILENT_WK:.3f} wk -> Laplace {UG_LAPLACE:.6f}/wk"
      f" x intensity {UG_SCALE:.5f} x corridor {UG_CORRIDOR:.2f} = h {UG_HAZ:.6f}/wk")
print(f"  Uganda cumulative P(imported) {[f'{p:.4f}' for p in UG_P]}")

NEIGH = [   # name,                        p_imported(+4), c_i,   profile
    ("South Sudan",              0.142, 0.38, "slow"),
    ("Uganda",                   None,  0.28, "const"),
    ("Central African Republic", 0.068, 0.36, "slow"),
    ("Rwanda",                   0.052, 0.18, "fast"),
    ("Republic of the Congo",    0.050, 0.30, "slow"),
    ("Burundi",                  0.015, 0.26, "slow"),
    ("Tanzania",                 0.011, 0.20, "fast"),
    ("Zambia",                   0.005, 0.22, "fast"),
    ("Angola",                   0.004, 0.24, "fast"),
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
# ANY_NEIGHBOUR under INDEPENDENCE across neighbours, computed from the PUBLISHED 3-dp values.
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

# Laplace frequency benchmark on the eight never-affected neighbours
eight = [p for n, p in zip(names, imp_h[3]) if n != "Uganda"]
pr = 1.0
for p in eight: pr *= (1 - p)
P_EIGHT = 1 - pr
CW_PAST = 8 * 135 / 7.0
LAP = 0.5 / (CW_PAST + 1.0)
CW_FUT = 8 * 29 / 7.0
print(f"\n  P(any of the eight never-affected neighbours, +4) = {P_EIGHT:.3f}")
print(f"    Laplace null: 0 importations in 135 d = {CW_PAST:.1f} country-weeks -> "
      f"{LAP:.6f}/country-week; intensity x{UG_SCALE:.4f}; {CW_FUT:.2f} country-weeks ahead")
for fr, why in ((1.53, "measured provincial intensification (north x1.528, east x1.533)"),
                (1.85, "plus Sud Ubangi's arrival on the CAR/RoC frontier"),
                (2.10, "plus Dungu's arrival on the South Sudan frontier"),
                (2.40, "plus the documented swabbing/POE ascertainment failures")):
    lam = LAP * UG_SCALE * fr * CW_FUT
    print(f"      frontier x{fr:.2f} -> expected {lam:.4f} -> P {1-math.exp(-lam):.3f}   ({why})")

# ========================================================= 3.4 UNDERREPORTING
print(); print(line); print("3.4 UNDERREPORTING (present-state nowcast, keyed to the anchor)"); print(line)
# ONE reporting-rate distribution per metric: logit-normal, carried through into
# underreporting_rate = 1 - r (bounds swap) and underreporting_factor = 1/r (bounds swap).
RR_PAR = {"cases":  (0.580, 0.449),       # median, logit-scale SD
          "deaths": (0.648, 0.480)}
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
print(f"  external check: epiforecasts nowcast (cutoff 2026-09-16) 7 475 confirmed / 12 473 "
      f"infections = {7475/12473:.3f}; stated factor 1.4-2.7x -> rate 0.370-0.714")

# ======================================================== 3.5 LATE REPORTING
print(); print(line)
print(f"3.5 LATE REPORTING (cohort week {CURRENT_WEEK_ENDING}, onsets/deaths 2026-09-21..27)")
print(line)
# The cohort is the cases (BY SYMPTOM ONSET) and deaths (BY DATE OF DEATH) of that week that
# will EVENTUALLY be reported as confirmed.  Everything below is a share of that cohort, so
# the never-reported share (3.4) is excluded by construction.
#
# Delay distributions, built from IN-REPO measured mixture weights:
#   cases  : 127/395 = 32.15 % of the week's new confirmed cases were community deaths confirmed
#            by post-mortem swab, i.e. never detected alive -> onset-to-report = onset-to-death
#            (~8-9 d, NEJM 2014) + swab/confirmation.  The other 67.85 % are detected alive.
#   deaths : 75/202 = 37.13 % were intra-CTE deaths, reported the same day they occur (the
#            patient was already confirmed); 127/202 = 62.87 % were community deaths, which need
#            interception and a post-mortem swab.
# A third, "administrative" arm carries the health zones whose pillar reporting is
# intermittent and resolves only over weeks: on 26 September case-management data were missing
# for Mabalako and Mutwanga (North Kivu), Haut-Uele, Bas-Uele, South Kivu and Sud Ubangi were
# absent from the point-of-entry table, neither Ituri nor Haut-Uele transmitted any
# infection-prevention or safe-burial data, and INSP records that only three of Haut-Uele's
# seven health zones transmit their reports regularly.  W_ADMIN = 0.06 of the cohort.
W_ADMIN = 0.06
ADMIN_ARM = (W_ADMIN, 14.0, 9.0)
DELAY = {
    "cases":  [((1 - W_ADMIN) * (1 - 127 / 395), 4.0, 3.0),   # detected alive:  mean 4.0 d SD 3.0
               ((1 - W_ADMIN) * (127 / 395),    10.5, 4.5),   # found only at death: mean 10.5 SD 4.5
               ADMIN_ARM],
    "deaths": [((1 - W_ADMIN) * (75 / 202),      0.6, 0.8),   # intra-CTE: same-day
               ((1 - W_ADMIN) * (127 / 202),     2.8, 2.6),   # community post-mortem swab
               ADMIN_ARM],
}
SIGMA_M = {"cases": 0.32, "deaths": 0.34}     # log-SD of the delay-SCALE (non-stationarity)
LUMP_DELAY_P, LUMP_DELAY_LO, LUMP_DELAY_HI = 0.18, 0.25, 0.90
SHAPE_CAP = 0.999
NS = 200_000
rng2 = np.random.default_rng(SEED + 1)

def Phi(metric, m, k):
    """Share of the cohort reported by the end of week +k, for delay-scale multiplier m
    (array).  Onsets/deaths are spread over the 7 days a = 0..6 before the week's end and
    taken at mid-day, so the elapsed time is a + 0.5 + 7k days."""
    tot = np.zeros_like(m)
    for a in range(7):
        x = (a + 0.5 + 7 * k)
        for w, mean, sd in DELAY[metric]:
            sh = (mean / sd) ** 2; sc = sd * sd / mean
            tot += w * stats.gamma.cdf(x / m, a=sh, scale=sc)
    return tot / 7.0

fu_rows = []
LR_H = [(h, d) for h, d, _ in HORIZONS]
for metric in ("cases", "deaths"):
    z = rng2.standard_normal(NS)
    m = np.exp(SIGMA_M[metric] * z)
    m = m * np.where(rng2.random(NS) < LUMP_DELAY_P,
                     1.0 + rng2.uniform(LUMP_DELAY_LO, LUMP_DELAY_HI, NS), 1.0)
    P = [Phi(metric, m, k) for k in range(5)]          # P[0] = by the week's end
    u0 = np.clip(1.0 - P[0], 0.0, SHAPE_CAP)
    late = [np.clip(P[k + 1] - P[k], 0.0, 1.0) for k in range(4)]
    still = [np.clip(1.0 - P[k + 1], 0.0, 1.0) for k in range(4)]
    # identities hold EXACTLY on every scenario:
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
def expo(r, base=LAM_A_MED, days=29, c0=C0):
    return c0 + (base * (math.exp(r * days) - 1.0) / r if abs(r) > 1e-9 else base * days)
for lab, val in (
        ("17-day fit r=-0.0275", expo(-0.0275)),
        ("21-day fit r=-0.0258", expo(-0.0258)),
        ("week-on-week r=-0.02544", expo(-0.02544)),
        ("component blend 14-day r=-0.02703", expo(-0.02703)),
        ("component blend 7-day r=-0.02534", expo(-0.02534)),
        ("this run's anchor rate r=-0.02222 held constant", expo(R_PRE_MU)),
        ("28-day fit r=-0.0165", expo(-0.0165)),
        ("14-day fit r=-0.0174", expo(-0.0174)),
        ("35-day fit r=-0.0095", expo(-0.0095)),
        ("42-day fit r=-0.0080", expo(-0.0080)),
        ("flat 7-increment baseline 56.43/d (no decline at all)", C0 + LAM0 * 29),
        ("medRxiv ensemble w=0.85 on the flat baseline",
         0.85 * (C0 + LAM0 * 29) + 0.15 * expo(-0.0258)),
        ("week-on-week r=-0.02544 WITHOUT the week-centring correction",
         C0 + LAM0 * (math.exp(-0.02544 * 29) - 1.0) / -0.02544),
        ("this run median", med_cum_c[3])):
    print(f"  {lab:<48} {val:8.0f}   percentile {pct(val):6.1%}")
print(f"  90 % band +4 cumulative cases  {QCUM_C[3][0]}-{QCUM_C[3][18]}")
xs4d = np.sort(cum_d[:, 3])
D0RATE = 202 / 7.0
D0A = D0RATE * math.exp(WEEK_CENTRE * R_PRE_MU)
for lab, v in (("flat death baseline 28.86/d", D0 + D0RATE * 29 * RETRO_D),
               ("21-day death fit r=-0.0295", D0 + D0A * (math.exp(-0.0295*29)-1)/-0.0295),
               ("week-on-week death r=-0.01477", D0 + D0A * (math.exp(-0.01477*29)-1)/-0.01477)):
    print(f"  {lab:<48} {v:8.0f}   percentile "
          f"{float(np.searchsorted(xs4d, v))/len(xs4d):6.1%}")
print("\nmodel complete")
