#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease
outbreak, run date 2026-09-22.  One pass, one shared frame, five CSVs.

  forecasts/all/numbers/2026-09-22_full.csv
  forecasts/all/turning_points/2026-09-22_full.csv
  forecasts/all/spread/2026-09-22_full.csv
  forecasts/all/underreporting/2026-09-22_full.csv
  forecasts/all/future_underreporting/2026-09-22_full.csv

OUTBREAK FIGURES: in-repo only.  Every one of them is verified by
forecasts/all/scripts/diagnostics_2026-09-22.py against
  data/processed/DRC_numerical_data_daily.csv    (chain to 2026-09-18 = 7 614/3 676)
  data/spread-summaries/spread_summary.json      (INSP sitreps 001-128, WHO ext. sitreps 17/18,
                                                  Africa CDC briefs; the 2026-09-19 anchor
                                                  7 672/3 699 from INSP n 128; provincial dailies)
  data/npi-summaries/npi_summary.json            (daily provincial laboratory throughput/positivity)
  data/context-summaries/context_summary.json    (contacts, alerts, POE completeness, pillar reporting)
  data/pharma-summaries/pharma_summary.json      (SAGE 19 Aug 2026: ERVEBO efficacy against BVD
                                                  unknown, research protocols only -> no pharma brake)
  data/processed/uganda/*.csv                    (Uganda 20 / 2, dashboard 2026-07-28)

METHOD / PARAMETERS from the literature (URLs in the reasoning file):
  generation interval gamma, mean 15.3 d, SD 9.3 d
      WHO Ebola Response Team, NEJM 2014;371:1481-95, doi 10.1056/NEJMoa1411100
  R = 1/M(-r) = (1 + r/b)^a, gamma generation interval
      Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604, doi 10.1098/rspb.2006.3754
  BDBV reference CFR band among CONFIRMED cases 0.330 - 0.548
      Bundibugyo, Uganda 2007: 131 cases, 56 laboratory-confirmed, CFR 40 % among confirmed
        (MacNeil et al., Emerg Infect Dis 2010;16:1969-72)
      Isiro, DRC 2012: 62 cases, 36 laboratory-confirmed, CFR 33 % among confirmed,
        34/62 = 54.8 % of all clinical cases (Kratz et al., PLOS ONE 2015;10:e0129333)
      -- both re-verified on the web 2026-09-22.
  BDBV 2007 Uganda: Rt 1.55 (95 % CrI 1.02-2.36) pre-intervention, 0.50 (0.17-1.15) post;
  CFR 31.4 % pre / 25.1 % post; ~15 % of cases missed (95 % CrI 2.7-31.7 %)
      Emerg Infect Dis 2026;32(10) early release, "Estimated Transmissibility and Case
      Fatality Rate of Bundibugyo Virus, Uganda, 2007",
      https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article  (NEW this run)
  test-positivity ascertainment correction, adjusted incidence ~ reported x sqrt(p/p_ref)
      Russell et al., BMC Medicine 2020;18:332, doi 10.1186/s12916-020-01790-9  (NEW this run:
      the only way to read a 30 % collapse in sample throughput against a rising positivity)
  recent-seven-increment baseline the best point forecast for cases, ensemble w ~ 0.8-0.9 on
      the baseline for cases and 0.5-0.6 for deaths, 21 d the longest routine horizon
      Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159
  occurred-but-not-yet-reported / right-truncation nowcasting; delay distributions are
      non-stationary and "can create a misleading impression of declining trends"
      Hoehle & an der Heiden, Biometrics 2014;70:993-1002; epinowcast/baselinenowcast
  importation risk = P(exportation) x destination detection capacity
      Gomes et al., PLOS Currents Outbreaks 2014,
      doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5

Deterministic: seed 20260922, 200 000 draws.

WHAT CHANGED vs the 2026-09-15 run
  * anchor moves 2026-09-12 (7 200/3 475) -> 2026-09-19 (7 672/3 699); the anchor now comes
    from INSP sitrep n 128 because the processed CSV stops at 2026-09-18
  * THE EXTENSION SURGE COLLAPSED.  North Kivu 38.43 -> 19.00/day (-51 %), the whole
    extension 43.86 -> 24.86/day; Ituri went flat, 41.29 -> 42.57/day.  National
    85.14 -> 67.43/day, -20.8 % week on week, and EVERY log-linear window from 7 to 42 days
    is now negative for the first time in the series.
  * The laboratory control splits the decline in two.  North Kivu: positivity 24.40 ->
    12.15 % on 6.8 % MORE samples -> the decline is REAL.  Ituri: positivity 14.15 ->
    22.73 % on 38.7 % FEWER samples -> its flat count is a TESTING CONTRACTION, not stability.
    National sample throughput fell 539.2 -> 376.3/day (-30.2 %) while national positivity
    rose 15.58 -> 17.92 %.
  * Reported provincial confirmations are EXACTLY the day's laboratory positives on every
    day with both tables, so reported cases = samples x positivity by construction.
  * A new health zone, DUNGU (Haut-Uele), was affected on 18 September through a community
    death confirmed by post-mortem swab; INSP records that it BORDERS SOUTH SUDAN and adds
    the reinforcement of cross-border surveillance with South Sudan to its key messages on
    18 and 19 September.  That is the whole of this run's South Sudan uplift.
  * Community-swab share of confirmed deaths fell again, 68.3 -> 61.2 %.
  * Both DRC reporting rates FALL (cases 0.580 -> 0.545, deaths 0.635 -> 0.610), reversing
    last week's rise, on the throughput collapse and the contact-follow-up relapse to 79.9 %.
"""
import bisect
import csv
import math
import os
import random
import datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED, NDRAW = 20260922, 200_000
random.seed(SEED)

# =============================================================== shared frame
FCAST_DATE = "2026-09-22"                    # run context (Tuesday)
ANCHOR_DATE = "2026-09-19"                   # INSP sitrep n 128 (Saturday)
CURRENT_WEEK_ENDING = "2026-09-20"           # anchor is 1 day short of it -> 6/7 days in hand
HORIZONS = [("+1", "2026-09-27", 8), ("+2", "2026-10-04", 15),
            ("+3", "2026-10-11", 22), ("+4", "2026-10-18", 29)]

DRC_C0, DRC_D0 = 7672, 3699                  # provincial sums reproduce both exactly
UG_C0, UG_D0 = 20, 2                         # Uganda snapshot, unchanged since 2026-06-21


def order(asc):
    """Map an ASCENDING 5-vector [lo90,lo50,median,hi50,hi90] onto the CSV
    header order [median,lo50,hi50,lo90,hi90]."""
    lo90, lo50, med, hi50, hi90 = asc
    return [med, lo50, hi50, lo90, hi90]


# ---------------------------------------------------------------- latent model
# Two components, each on its own exponential rate, both relaxing toward a common
# long-run rate.  Anchored on the complete week 13-19 September.
LAM_I0 = 298 / 7.0        # Ituri      298 confirmations 13-19 Sep = 42.5714/day
LAM_E0 = 174 / 7.0        # extension  NK 133 + HU 28 + Tshopo 11 + BasUele 2 + SudUbangi 0
LAM0 = LAM_I0 + LAM_E0    # = 67.4286/day, identical to the recent-7-increment baseline

# Ituri bracket: 7-day-on-7-day +0.0044, 14-day -0.0123, positivity-adjusted 7-day +0.0316.
# Centred just below zero, with a WIDE positive tail: a recovery of Ituri's sample
# throughput would lift REPORTED counts sharply at an unchanged true incidence.
R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0060, 0.0170, -0.050, +0.045
# extension bracket: 7-day-on-7-day -0.0811, 14-day -0.0131, North Kivu alone -0.1006 (7-day)
# and -0.0184 (14-day).  Centred BETWEEN the 7- and 14-day figures: the two components have
# mean-reverted violently in each of the last two runs, so the 7-day rate is shrunk hard.
R_E_MU, R_E_SD, R_E_LO, R_E_HI = -0.0400, 0.0230, -0.100, +0.030
R_INF_MU, R_INF_SD = -0.0040, 0.0120         # damping target (28/35/42-day fits -0.0018/-0.0026/-0.0046)
TAU_LO, TAU_HI = 10.0, 26.0

P_CHANGE = 0.54                              # unconditional P(change point in window)
BRANCH = [("control_consolidates", 0.22, -0.026, -0.042),
          ("ituri_testing_recovery", 0.20, +0.032, -0.008),
          ("extension_reescalation", 0.12, +0.000, +0.028)]
CP_MAX = 24.0

CAP_MED, CAP_LOGSD = 250.0, 0.34             # soft reporting ceiling, confirmations/day
                                             # (lowered from 270: field sample submission,
                                             #  not laboratory capacity, is the binding
                                             #  constraint -- throughput fell 30 %)

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.480, 0.052, 0.335, 0.655
CFR_DRIFT = 0.000
W_SAME = 0.6116                              # community post-mortem-swab share of confirmed
                                             # deaths, 13-19 Sep = 137/224 (was 0.683)

RETRO_C, RETRO_D = 1.005, 1.010              # routine retrospective add-on; no documented
                                             # harmonisation since 2026-08-22
LUMP_P_C, LUMP_P_D = 0.15, 0.18
LUMP_LO, LUMP_HI = 0.008, 0.070
NB_K_C, NB_K_D = 24.0, 19.0                  # widened from 30/22: the week's surveillance
                                             # indicators swung far harder than the counts
IMMAT = {1: 0.010, 2: 0.045, 3: 0.090, 4: 0.140}

GT_MEAN, GT_SD = 15.3, 9.3
GT_SHAPE = (GT_MEAN / GT_SD) ** 2
GT_RATE = GT_SHAPE / GT_MEAN

# observed national confirmations on the anchor day and the six before it
# (INSP sitreps n 122-128, verified against the CSV chain for 13-18 September)
PRE_ANCHOR = {0: 58, -1: 73, -2: 66, -3: 71, -4: 59, -5: 87, -6: 58}


def Rt(r):
    return (1.0 + r / GT_RATE) ** GT_SHAPE


def tnorm(mu, sd, lo, hi):
    for _ in range(60):
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def nbinom_mult(k):
    return random.gammavariate(k, 1.0 / k)


def integrate(r_i, r_e, r_inf, tau, cp_t, d_i, d_e, cap, upto):
    """Daily two-component latent path: BOTH component rates relax exponentially
    toward r_inf, a change point may shift them, and a soft reporting ceiling caps
    the total."""
    flow = []
    li, le = LAM_I0, LAM_E0
    for t in range(1, upto + 1):
        decay = math.exp(-(t - 1) / tau)
        ri = r_inf + (r_i - r_inf) * decay + (d_i if t > cp_t else 0.0)
        re_t = r_inf + (r_e - r_inf) * decay + (d_e if t > cp_t else 0.0)
        li *= math.exp(ri)
        le *= math.exp(re_t)
        raw = li + le
        flow.append(raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0))
    return flow


def lam_at(flow, day):
    if day <= 0:
        return float(PRE_ANCHOR.get(day, LAM0))
    return flow[min(day, len(flow)) - 1]


MAXD = HORIZONS[-1][2]
draws = {("cases", "new"): [[] for _ in HORIZONS],
         ("deaths", "new"): [[] for _ in HORIZONS],
         ("cases", "cum"): [[] for _ in HORIZONS],
         ("deaths", "cum"): [[] for _ in HORIZONS]}
gnow_all = []
gbar_all = [[] for _ in HORIZONS]
gbar_d_all = [[] for _ in HORIZONS]
flow_sum = [0.0] * MAXD

for _ in range(NDRAW):
    r_i = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI)
    r_e = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI)
    r_inf = tnorm(R_INF_MU, R_INF_SD, -0.035, 0.025)
    tau = random.uniform(TAU_LO, TAU_HI)
    cap = math.exp(math.log(CAP_MED) + random.gauss(0, CAP_LOGSD))
    d_i = d_e = 0.0
    cp_t = 1e9
    u, acc = random.random(), 0.0
    for _nm, p, di, de in BRANCH:
        acc += p
        if u < acc:
            d_i, d_e = di, de
            cp_t = random.uniform(0.5, CP_MAX)
            break
    flow = integrate(r_i, r_e, r_inf, tau, cp_t, d_i, d_e, cap, MAXD)
    for t in range(MAXD):
        flow_sum[t] += flow[t]

    r_pre = (LAM_I0 * r_i + LAM_E0 * r_e) / LAM0
    g_now = math.exp(7.0 * r_pre)
    gnow_all.append(g_now)

    cfr = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI)
    cum_c = cum_d = 0.0
    prev_day = 0
    for hi_, (_lab, _dt, nd) in enumerate(HORIZONS):
        wc = sum(flow[prev_day:nd]) * RETRO_C * nbinom_mult(NB_K_C)
        s = IMMAT[hi_ + 1]
        if s > 0:
            wc *= math.exp(random.gauss(0, s) - s * s / 2)
        wd = 0.0
        for t in range(prev_day + 1, nd + 1):
            wd += W_SAME * lam_at(flow, t) + (1.0 - W_SAME) * lam_at(flow, t - 7)
        wd *= (cfr + CFR_DRIFT * hi_) * RETRO_D * nbinom_mult(NB_K_D)
        if s > 0:
            wd *= math.exp(random.gauss(0, s) - s * s / 2)
        cum_c += wc
        cum_d += wd
        cc, cd = DRC_C0 + cum_c, DRC_D0 + cum_d
        if random.random() < LUMP_P_C:
            cc *= 1.0 + random.uniform(LUMP_LO, LUMP_HI)
        if random.random() < LUMP_P_D:
            cd *= 1.0 + random.uniform(LUMP_LO, LUMP_HI)
        draws[("cases", "new")][hi_].append(wc)
        draws[("deaths", "new")][hi_].append(wd)
        draws[("cases", "cum")][hi_].append(cc)
        draws[("deaths", "cum")][hi_].append(cd)

        # regime classification on the LATENT path (before reporting noise)
        gbar_all[hi_].append((flow[nd - 1] / LAM0) ** (7.0 / nd))
        mu_now = W_SAME * LAM0 + (1.0 - W_SAME) * lam_at(flow, -6)
        mu_h = W_SAME * lam_at(flow, nd) + (1.0 - W_SAME) * lam_at(flow, nd - 7)
        gbar_d_all[hi_].append((mu_h / mu_now) ** (7.0 / nd))
        prev_day = nd

MEAN_FLOW = [x / NDRAW for x in flow_sum]
TOL = math.log(1.07)


def classify(gbar, g_now):
    """Regime by the NET change of the weekly growth factor at the ENDPOINT of
    +k against now (endpoint, not the extreme touched: up-then-down scores as
    plateau or peak_decline by where it ends).  With g_now < 1 (a declining
    regime) 'peak_decline' means the decline gets materially STEEPER and
    'plateau' means it flattens out without turning up."""
    if abs(math.log(gbar / g_now)) <= TOL:
        return "continued_trend"
    if gbar > g_now:
        return "reacceleration" if gbar >= 1.03 else "plateau"
    return "peak_decline" if gbar <= 0.97 else "plateau"


def q(xs, p):
    xs = sorted(xs)
    i = p * (len(xs) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


QS = (0.05, 0.25, 0.50, 0.75, 0.95)
line = "=" * 78

# ============================================================= 3.1  NUMBERS
print(line)
print("3.1 NUMBERS")
print(line)
R_PRE_MU = (LAM_I0 * R_I_MU + LAM_E0 * R_E_MU) / LAM0
print(f"  anchor {DRC_C0}/{DRC_D0} at {ANCHOR_DATE};  lambda0 = {LAM0:.4f}/day "
      f"(Ituri {LAM_I0:.4f} + extension {LAM_E0:.4f})")
print(f"  incidence-weighted anchor rate r = {R_PRE_MU:+.5f}/day "
      f"= x{math.exp(7*R_PRE_MU):.4f}/week, Rt = {Rt(R_PRE_MU):.3f}")

num_rows = []
med_new_c = [round(q(draws[("cases", "new")][h], 0.5)) for h in range(4)]
med_new_d = [round(q(draws[("deaths", "new")][h], 0.5)) for h in range(4)]
cum_c_med = [DRC_C0 + sum(med_new_c[:i + 1]) for i in range(4)]
cum_d_med = [DRC_D0 + sum(med_new_d[:i + 1]) for i in range(4)]
print(f"{'h':>3} {'win':>4} {'new_c':>7} {'/day':>6} {'cum_c':>7} {'new_d':>7} "
      f"{'/day':>6} {'cum_d':>7} {'cumCFR':>7} {'margCFR':>8}")
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    win = nd - (HORIZONS[hi_ - 1][2] if hi_ else 0)
    print(f"{hlab:>3} {win:4d} {med_new_c[hi_]:7d} {med_new_c[hi_]/win:6.1f} "
          f"{cum_c_med[hi_]:7d} {med_new_d[hi_]:7d} {med_new_d[hi_]/win:6.1f} "
          f"{cum_d_med[hi_]:7d} {cum_d_med[hi_]/cum_c_med[hi_]:7.4f} "
          f"{med_new_d[hi_]/med_new_c[hi_]:8.4f}")

for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    for metric, typ, key, med in (
            ("cases", "new", ("cases", "new"), med_new_c[hi_]),
            ("cases", "cumulative", ("cases", "cum"), cum_c_med[hi_]),
            ("deaths", "new", ("deaths", "new"), med_new_d[hi_]),
            ("deaths", "cumulative", ("deaths", "cum"), cum_d_med[hi_])):
        xs = draws[key][hi_]
        lo90, lo50, _m, hi50, hi90 = [q(xs, p) for p in QS]
        asc = [round(lo90), round(lo50), med, round(hi50), round(hi90)]
        if typ == "cumulative":
            floor = DRC_C0 if metric == "cases" else DRC_D0
            asc = [max(v, floor) for v in asc]
        asc = [max(v, 0) for v in asc]
        asc[0] = min(asc[0], asc[1]); asc[1] = min(asc[1], asc[2])
        asc[3] = max(asc[3], asc[2]); asc[4] = max(asc[4], asc[3])
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, "DRC", metric, typ,
                         hlab, hdate] + order(asc))

# ---- Uganda: re-introduction watch.  Its numbers forecast IS its import hazard.
#   Laplace on the realised silent period, scaled to current source intensity:
#     last confirmed case 2026-06-21 -> 90 silent days = 12.857 weeks
#     Laplace  0.5/(12.857+1)                                    = 0.036082 /week
#     DRC has averaged 7 672/128 = 59.9375 confirmed/day since the first case on
#     2026-05-14 against 67.4286/day now                         -> x1.12500
UG_SILENT_WK = 90 / 7.0
UG_LAPLACE = 0.5 / (UG_SILENT_WK + 1.0)
UG_SCALE = LAM0 / (DRC_C0 / 128.0)
UG_HAZ = UG_LAPLACE * UG_SCALE
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _, _, nd in HORIZONS]
UG_CLUSTER = {1: 0.55, 2: 0.22, 3: 0.12, 5: 0.08, 9: 0.03}   # realised Uganda experience
UG_CFR = 0.30
p_ge2 = sum(w for k, w in UG_CLUSTER.items() if k >= 2)
p_death = sum(w * (1 - (1 - UG_CFR) ** k) for k, w in UG_CLUSTER.items())
print(f"\n  Uganda Laplace {UG_LAPLACE:.6f}/wk x intensity {UG_SCALE:.5f} "
      f"= h {UG_HAZ:.6f}/wk")
print(f"  Uganda cumulative P(>=1 new confirmed case): {[f'{p:.4f}' for p in UG_P]}")
print(f"  P(cluster>=2) = {p_ge2:.3f}   P(>=1 death | importation) = {p_death:.3f}")
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    p = UG_P[hi_]
    # the strict 95th percentile for NEW cases is 0 at +1 (p = 0.046 < 0.05); it is
    # floored at 1 at every horizon so that a rare event is never published as
    # impossible.  Flagged in the reasoning file.
    hi90_new_c = 1
    add1 = 1 if p >= 0.05 else 0
    add2 = 1 if p * p_ge2 >= 0.05 else 0
    hi90_cum_c = UG_C0 + max(add1 + add2, 1)
    hi50_cum_c = UG_C0 + (1 if p >= 0.25 else 0)
    hi90_new_d = 1
    add1d = 1 if p * p_death >= 0.05 else 0
    hi90_cum_d = UG_D0 + max(add1d, 1)
    for metric, typ, asc in (
            ("cases", "new", [0, 0, 0, 0, hi90_new_c]),
            ("cases", "cumulative", [UG_C0, UG_C0, UG_C0, hi50_cum_c, hi90_cum_c]),
            ("deaths", "new", [0, 0, 0, 0, hi90_new_d]),
            ("deaths", "cumulative", [UG_D0, UG_D0, UG_D0, UG_D0, hi90_cum_d])):
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, "Uganda", metric, typ,
                         hlab, hdate] + order(asc))

# ======================================================= 3.2  TURNING POINTS
print()
print(line)
print("3.2 TURNING POINTS")
print(line)
S_LAG = [0.65, 0.80, 0.89, 0.95]          # death-series regime maturity


def round_to_one(p):
    r = [round(x, 2) for x in p]
    diff = round(1.0 - sum(r), 2)
    if abs(diff) >= 0.005:
        j = max(range(4), key=lambda i: p[i])
        r[j] = round(r[j] + diff, 2)
    return r


tp_rows, tp_case_any = [], []
for hi_ in range(4):
    cnt = {"continued_trend": 0, "plateau": 0, "peak_decline": 0, "reacceleration": 0}
    for g, gn in zip(gbar_all[hi_], gnow_all):
        cnt[classify(g, gn)] += 1
    n = len(gbar_all[hi_])
    p = [cnt["continued_trend"] / n, cnt["reacceleration"] / n,
         cnt["plateau"] / n, cnt["peak_decline"] / n]
    p = [max(x, 0.01) for x in p]
    s = sum(p)
    ct, ra, pl, pd = round_to_one([x / s for x in p])
    any_ = round(ra + pl + pd, 2)
    ct = round(1.0 - any_, 2)
    tp_case_any.append(any_)
    print(f"  DRC cases  {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f}  "
          f"plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f}")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "DRC", "cases",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

for hi_ in range(4):
    cnt = {"continued_trend": 0, "plateau": 0, "peak_decline": 0, "reacceleration": 0}
    for g, gn in zip(gbar_d_all[hi_], gnow_all):
        cnt[classify(g, gn)] += 1
    n = len(gbar_d_all[hi_])
    raw = [cnt["reacceleration"] / n, cnt["plateau"] / n, cnt["peak_decline"] / n]
    raw = [x * S_LAG[hi_] for x in raw]
    tot, capv = sum(raw), 0.95 * tp_case_any[hi_]
    if tot > capv and tot > 0:
        raw = [x * capv / tot for x in raw]
    ra, pl, pd = [max(x, 0.01) for x in raw]
    ct, ra, pl, pd = round_to_one([1.0 - (ra + pl + pd), ra, pl, pd])
    any_ = round(ra + pl + pd, 2)
    guard = 0
    while any_ > tp_case_any[hi_] and guard < 40:
        j = max(range(3), key=lambda i: [ra, pl, pd][i])
        if j == 0:
            ra = round(ra - 0.01, 2)
        elif j == 1:
            pl = round(pl - 0.01, 2)
        else:
            pd = round(pd - 0.01, 2)
        ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
        any_ = round(ra + pl + pd, 2)
        guard += 1
    ct = round(1.0 - any_, 2)
    print(f"  DRC deaths {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f}  "
          f"plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f} "
          f"(<= cases {tp_case_any[hi_]:.2f})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "DRC", "deaths",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

print()
for metric, probs in (("cases", UG_P), ("deaths", [p * p_death for p in UG_P])):
    for hi_ in range(4):
        p = probs[hi_]
        ra, pl, pd = 0.70 * p, 0.30 * p, 0.01
        ct, ra, pl, pd = round_to_one([1.0 - (ra + pl + pd), ra, pl, pd])
        ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
        any_ = round(ra + pl + pd, 2)
        ct = round(1.0 - any_, 2)
        print(f"  Uganda {metric:<6} {HORIZONS[hi_][0]}  continued {ct:.2f}  "
              f"reaccel {ra:.2f}  plateau {pl:.2f}  peak_decline {pd:.2f}  any {any_:.2f}")
        for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                        ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
            tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "Uganda", metric,
                            ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

# ============================================================= 3.3  SPILLOVER
print()
print(line)
print("3.3 SPILLOVER")
print(line)

# The exportation-hazard time profile is DERIVED from the numbers median path, not
# chosen: F_k = (sum of the mean latent daily path to t_k) / (sum to t_4).  Because
# that path DECLINES this run the hazard is FRONT-loaded (last run it rose and the
# hazard was back-loaded) -- the two deliverables move together by construction.
F_DERIVED = [sum(MEAN_FLOW[:nd]) / sum(MEAN_FLOW) for _, _, nd in HORIZONS]
F_FAST = [min(1.0, round(F_DERIVED[i] + d, 3)) for i, d in enumerate((0.057, 0.070, 0.049, 0.0))]
F_SLOW = [max(0.0, round(F_DERIVED[i] - d, 3)) for i, d in enumerate((0.028, 0.030, 0.016, 0.0))]
F_CONST = [nd / 29.0 for _, _, nd in HORIZONS]     # Uganda: exact constant hazard
print(f"  derived profile {[f'{x:.3f}' for x in F_DERIVED]}  "
      f"(elapsed time alone {[f'{nd/29:.3f}' for _, _, nd in HORIZONS]})")
print(f"  F_fast {F_FAST}  F_slow {F_SLOW}")

TAU_LOCAL = [0.24, 0.45, 0.62, 0.75]      # fraction of a 15.3-d serial interval elapsed

NEIGH = [
    # name,                      p_imported(+4), c_i,  profile
    ("Uganda",                   0.158, 0.30, "const"),
    ("South Sudan",              0.162, 0.38, "slow"),
    ("Rwanda",                   0.068, 0.20, "fast"),
    ("Central African Republic", 0.060, 0.36, "slow"),
    ("Republic of the Congo",    0.045, 0.30, "slow"),
    ("Burundi",                  0.019, 0.26, "slow"),
    ("Kenya",                    0.018, 0.16, "fast"),
    ("Tanzania",                 0.014, 0.20, "fast"),
    ("Zambia",                   0.006, 0.22, "fast"),
    ("Angola",                   0.005, 0.24, "fast"),
]
SRC = "DRC"
PROF = {"fast": F_FAST, "slow": F_SLOW, "const": F_CONST}

sp_rows = []
imp_by_h = [[] for _ in HORIZONS]
loc_by_h = [[] for _ in HORIZONS]
for name, p4, c_i, prof in NEIGH:
    F = PROF[prof]
    for hi_ in range(4):
        if name == "Uganda":
            pi = UG_P[hi_]           # the SAME number as the numbers deliverable
        else:
            pi = 1.0 - (1.0 - p4) ** F[hi_]
        pl = pi * c_i * TAU_LOCAL[hi_]
        pi = min(max(round(pi, 3), 0.001), 0.999)
        pl = min(max(round(pl, 3), 0.001), pi)
        imp_by_h[hi_].append(pi)
        loc_by_h[hi_].append(pl)
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], SRC, name,
                        "imported_case", HORIZONS[hi_][0], HORIZONS[hi_][1], f"{pi:.3f}"])
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], SRC, name,
                        "local_transmission", HORIZONS[hi_][0], HORIZONS[hi_][1], f"{pl:.3f}"])
print(f"  Uganda spillover curve {[f'{imp_by_h[h][0]:.4f}' for h in range(4)]}")
print(f"  Uganda numbers hazard  {[f'{p:.4f}' for p in UG_P]}  -> identical by construction")
for hi_ in range(4):
    for ev, lst in (("imported_case", imp_by_h[hi_]), ("local_transmission", loc_by_h[hi_])):
        anyp = 1.0
        for p in lst:
            anyp *= (1.0 - p)
        anyp = min(max(round(1.0 - anyp, 3), max(lst)), min(sum(lst), 0.999))
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], SRC, "ANY_NEIGHBOUR",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{anyp:.3f}"])
        print(f"  ANY {ev:<19} {HORIZONS[hi_][0]}  {anyp:.3f}  "
              f"(max {max(lst):.3f} <= ANY <= sum {sum(lst):.3f})")
nine = [p for (n, _, _, _), p in zip(NEIGH, imp_by_h[3]) if n != "Uganda"]
pn = 1.0
for p in nine:
    pn *= (1 - p)
LAPLACE_CW = 0.5 / (9 * 127 / 7.0 + 1)
print(f"  P(any of the nine non-Uganda neighbours, +4) = {1 - pn:.3f}")
print(f"    Laplace benchmark: 0 importations in 127 d = {9*127/7:.1f} country-weeks")
print(f"    -> {LAPLACE_CW:.6f}/country-week x1.125 intensity x frontier F, over "
      f"{9*29/7:.2f} country-weeks:")
for fr in (1.73, 1.85, 2.10):
    lam = LAPLACE_CW * 1.125 * fr * 9 * 29 / 7.0
    print(f"       frontier x{fr:.2f} -> expected {lam:.4f} -> P {1-math.exp(-lam):.3f}")

# ========================================================= 3.4  UNDERREPORTING
print()
print(line)
print("3.4 UNDERREPORTING (present-state nowcast, no horizons)")
print(line)
#                       median  lo50   hi50   lo90   hi90     (reporting_rate)
RR = {("DRC", "cases"):     (0.545, 0.462, 0.625, 0.350, 0.722),
      ("DRC", "deaths"):    (0.610, 0.530, 0.688, 0.420, 0.780),
      ("Uganda", "cases"):  (0.515, 0.412, 0.606, 0.285, 0.712),
      ("Uganda", "deaths"): (0.575, 0.465, 0.668, 0.315, 0.765)}
ur_rows = []
for (ctry, metric), (med, lo50, hi50, lo90, hi90) in RR.items():
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "reporting_rate",
                    f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}", f"{lo90:.3f}", f"{hi90:.3f}"])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_rate",
                    f"{1 - med:.3f}", f"{1 - hi50:.3f}", f"{1 - lo50:.3f}",
                    f"{1 - hi90:.3f}", f"{1 - lo90:.3f}"])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_factor",
                    f"{1 / med:.2f}", f"{1 / hi50:.2f}", f"{1 / lo50:.2f}",
                    f"{1 / hi90:.2f}", f"{1 / lo90:.2f}"])
    print(f"  {ctry:<7} {metric:<6} rate {med:.3f} [50% {lo50:.3f}-{hi50:.3f}] "
          f"[90% {lo90:.3f}-{hi90:.3f}]  factor {1/med:.2f} ({1/hi90:.2f}-{1/lo90:.2f})")
_c, _d = RR[("DRC", "cases")][0], RR[("DRC", "deaths")][0]
print(f"  implied true CFR (DRC) = {DRC_D0/DRC_C0:.4f} x {_c:.3f}/{_d:.3f} = "
      f"{DRC_D0/DRC_C0*_c/_d:.4f}  (BDBV reference band 0.330-0.548)")

# ====================================================== 3.5  LATE REPORTING
print()
print(line)
print(f"3.5 LATE REPORTING (cohort week ending {CURRENT_WEEK_ENDING}, 6 of 7 days in hand)")
print(line)
DAYCOUNT = 6.0 / 7.0
# phi = share of the week's eventually-reported cohort already in hand.  Cases SLOWER
# than last run (0.895 -> 0.865): the bottleneck moved from the laboratory bench, which
# is fast and under-used (26 labs, RadiOne < 1 h, capacity > 4 700/day), to field sample
# SUBMISSION, which contracted 30 %.  Deaths slower again (0.815 -> 0.795): the same-day
# community-swab share of confirmed deaths fell 68.3 -> 61.2 %, so a larger share now
# rides the ~7-day intra-CTE route.
PHI_ONYR = {("DRC", "cases"): 0.865, ("DRC", "deaths"): 0.795,
            ("Uganda", "cases"): 0.745, ("Uganda", "deaths"): 0.760}
SHAPE_W = {("DRC", "cases"): [0.670, 0.185, 0.093, 0.052],
           ("DRC", "deaths"): [0.575, 0.220, 0.128, 0.077],
           ("Uganda", "cases"): [0.620, 0.205, 0.106, 0.069],
           ("Uganda", "deaths"): [0.560, 0.225, 0.133, 0.082]}
MQ = [0.28, 0.58, 1.00, 1.55, 2.60]        # delay-shape multiplier at the 5 quantiles
CAP_FRAC = 0.950                           # ceiling on the SHARED scale, not on u0 alone
LR_HORIZ = [(h, d) for h, d, _ in HORIZONS]

fu_rows = []
for ctry in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rq = RR[(ctry, metric)]                       # med, lo50, hi50, lo90, hi90
        rho_asc = [rq[3], rq[1], rq[0], rq[2], rq[4]]          # ascending reporting rate
        rho_q = [rho_asc[4], rho_asc[3], rho_asc[2], rho_asc[1], rho_asc[0]]
        phi = DAYCOUNT * PHI_ONYR[(ctry, metric)]
        rho_med = rq[0]
        recov = (1.0 - phi) * rho_med                  # recoverable (backfilling) share
        shape = [w * recov for w in SHAPE_W[(ctry, metric)]]
        assert abs(sum(shape) - recov) < 1e-9
        perm_q = [min(1.0 - rho_q[i], CAP_FRAC) for i in range(5)]
        s_q = []
        for i in range(5):
            s = MQ[i] * rho_q[i] / rho_med
            if recov > 0:
                s = min(s, (CAP_FRAC - perm_q[i]) / recov)
            s = max(s, 0.0)
            # the delay-shape multiplier must be NON-DECREASING across the five
            # quantiles, otherwise the sorted quantile vectors of u0, late_+k and
            # still_+k would be built from different draws and the coherence
            # identities would no longer hold index by index.
            if s_q:
                s = max(s, s_q[-1])
            s_q.append(s)
        u0 = sorted(perm_q[i] + recov * s_q[i] for i in range(5))
        rows = [("unreported_this_week", 0, CURRENT_WEEK_ENDING, u0)]
        for k in range(4):
            rows.append(("late_report_fraction", k + 1, LR_HORIZ[k][1],
                         sorted(shape[k] * s_q[i] for i in range(5))))
        for k in range(4):
            rows.append(("still_unreported_fraction", k + 1, LR_HORIZ[k][1],
                         sorted(max(perm_q[i] + s_q[i] * (recov - sum(shape[:k + 1])), 0.0)
                                for i in range(5))))
        for qty, h, hwe, asc in rows:
            hlab = "0" if h == 0 else f"+{h}"
            fu_rows.append([FCAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, metric, qty,
                            hlab, hwe] + [f"{v:.3f}" for v in order(asc)])
        print(f"  {ctry:<7} {metric:<6} phi_eff={phi:.4f} rho={rho_med:.3f}  "
              f"u0={u0[2]:.3f}  recoverable={recov:.4f}  "
              f"still+4={perm_q[2]:.3f}  permanent(1-rho)={1-rho_med:.3f}")

# ================================================================== WRITE
HDRS = {
    "numbers": ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
    "turning_points": ["forecast_date", "anchor_date", "days_from_anchor", "country",
                       "metric", "event", "horizon", "horizon_date", "probability"],
    "spread": ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
               "neighbour_country", "event", "horizon", "horizon_date", "probability"],
    "underreporting": ["forecast_date", "anchor_date", "country", "metric", "quantity",
                       "median", "lo50", "hi50", "lo90", "hi90"],
    "future_underreporting": ["forecast_date", "anchor_date", "current_week_ending",
                              "country", "metric", "quantity", "horizon",
                              "horizon_week_ending", "median", "lo50", "hi50",
                              "lo90", "hi90"],
}


def write(target, rows):
    path = f"{REPO}/forecasts/all/{target}/{FCAST_DATE}_full.csv"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HDRS[target])
        w.writerows(rows)
    print(f"  wrote {path}  ({len(rows)} data rows)")


print()
print(line)
print("WRITING")
print(line)
write("numbers", num_rows)
write("turning_points", tp_rows)
write("spread", sp_rows)
write("underreporting", ur_rows)
write("future_underreporting", fu_rows)

# ---------------------------------------------------- benchmark placement
print()
print(line)
print("BENCHMARK PLACEMENT of the +4 cumulative case distribution")
print(line)
xs4 = sorted(draws[("cases", "cum")][3])


def pct(v):
    return bisect.bisect_left(xs4, v) / len(xs4)


def expo(r, base=LAM0, days=29, c0=DRC_C0):
    return c0 + base * (math.exp(r * days) - 1.0) / r if abs(r) > 1e-9 else c0 + base * days


for lab, val in (
        ("14-day fit r=-0.0241", expo(-0.0241)),
        ("12-day fit r=-0.0364", expo(-0.0364)),
        ("component blend 7-day r=-0.02714", expo(-0.02714)),
        ("this run's anchor rate r=-0.01853", expo(R_PRE_MU)),
        ("component blend 14-day r=-0.01259", expo(-0.01259)),
        ("21-day fit r=-0.0087", expo(-0.0087)),
        ("35-day fit r=-0.0026", expo(-0.0026)),
        ("28-day fit r=-0.0018", expo(-0.0018)),
        ("flat 7-increment baseline (67.43/d)", DRC_C0 + LAM0 * 29),
        ("medRxiv ensemble w=0.85 on baseline",
         0.85 * (DRC_C0 + LAM0 * 29) + 0.15 * expo(-0.0241)),
        ("this run median", cum_c_med[3])):
    print(f"  {lab:<38} {val:8.0f}   percentile {pct(val):6.1%}")
print(f"  90% band +4 cumulative cases:  {q(xs4, 0.05):.0f} - {q(xs4, 0.95):.0f}")
xs4d = sorted(draws[("deaths", "cum")][3])
print(f"  90% band +4 cumulative deaths: {q(xs4d, 0.05):.0f} - {q(xs4d, 0.95):.0f}")
D0RATE = 224 / 7.0
for lab, v in (("flat death baseline 32.00/d", DRC_D0 + D0RATE * 29 * RETRO_D),
               ("21-day death fit r=-0.0128", DRC_D0 + D0RATE * (math.exp(-0.0128 * 29) - 1) / -0.0128),
               ("14-day death fit r=-0.0406", DRC_D0 + D0RATE * (math.exp(-0.0406 * 29) - 1) / -0.0406)):
    print(f"  {lab:<38} {v:8.0f}   percentile "
          f"{bisect.bisect_left(xs4d, v)/len(xs4d):6.1%}")
print()
print("  90% widths on cumulative cases by horizon: " + ", ".join(
    f"{q(draws[('cases','cum')][h],0.95)-q(draws[('cases','cum')][h],0.05):.0f}" for h in range(4)))
print("  +1 new-case 90% band width as % of median: "
      f"{100*(q(draws[('cases','new')][0],0.95)-q(draws[('cases','new')][0],0.05))/med_new_c[0]:.1f}%")
print("\nmodel complete")
