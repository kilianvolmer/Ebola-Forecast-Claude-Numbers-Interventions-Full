#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease
outbreak, run date 2026-09-15.  One pass, one shared frame, five CSVs.

  forecasts/all/numbers/2026-09-15_full.csv
  forecasts/all/turning_points/2026-09-15_full.csv
  forecasts/all/spread/2026-09-15_full.csv
  forecasts/all/underreporting/2026-09-15_full.csv
  forecasts/all/future_underreporting/2026-09-15_full.csv

OUTBREAK FIGURES: in-repo only.  Every one of them is verified by
forecasts/all/scripts/diagnostics_2026-09-15.py against
  data/processed/DRC_numerical_data_daily.csv        (anchor 7 200 / 3 475 at 2026-09-12)
  data/spread-summaries/spread_summary.json          (INSP sitreps 001-121, WHO ext. sitrep 17,
                                                      Africa CDC briefs; provincial dailies)
  data/npi-summaries/npi_summary.json                (daily provincial laboratory throughput/positivity)
  data/context-summaries/context_summary.json        (contacts, alerts, POE completeness, community deaths)
  data/pharma-summaries/pharma_summary.json          (no BDBV vaccine/therapeutic with in-window efficacy)
  data/processed/uganda/*.csv                        (Uganda 20 / 2, dashboard 2026-07-28)

METHOD / PARAMETERS from the literature (URLs in the reasoning file):
  generation interval gamma, mean 15.3 d, SD 9.3 d
      WHO Ebola Response Team, NEJM 2014;371:1481-95, doi 10.1056/NEJMoa1411100
      (re-verified on the web 2026-09-15: "estimated mean (+-SD) serial interval
       15.3 +- 9.3 days, the same as the estimated mean generation time")
  R = 1/M(-r) = (1 + r/b)^a, gamma generation interval
      Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604, doi 10.1098/rspb.2006.3754
  BDBV reference CFR band among CONFIRMED cases 0.33 - 0.40, and 0.548 for all
  clinical cases at Isiro
      Bundibugyo, Uganda 2007: 131 cases, 56 laboratory-confirmed, CFR 40 % among
        confirmed   (MacNeil et al., Emerg Infect Dis 2010;16:1969-72)
      Isiro, DRC 2012: 62 cases, 36-38 laboratory-confirmed, CFR 33-34 % among
        confirmed, 34/62 = 54.8 % of all clinical cases
        (Kratz et al., PLOS ONE 2015;10:e0129333)
      -- re-verified on the web 2026-09-15; NOTE this band is LOWER than the
      0.40-0.548 used in the 2026-09-08 run, which is why the case reporting
      rate is NOT lifted as far as the improving surveillance signals alone
      would suggest (see reasoning section 3.4).
  recent-seven-increment baseline best point forecast for cases, ensemble
      w ~ 0.8-0.9 on the baseline for cases and 0.5-0.6 for deaths, Gompertz
      worst-calibrated at every horizon, 21 d the longest routine operational
      horizon
      Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159
  occurred-but-not-yet-reported / right-truncation nowcasting; delay
      distributions are non-stationary and "can create a misleading impression
      of declining trends"
      Hoehle & an der Heiden, Biometrics 2014;70:993-1002; epinowcast/baselinenowcast
  importation risk = P(exportation) x destination detection capacity
      Gomes et al., PLOS Currents Outbreaks 2014,
      doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5

Deterministic: seed 20260915, 200 000 draws.

WHAT CHANGED vs the 2026-09-08 run
  * anchor moves 2026-09-05 (6 604/3 175) -> 2026-09-12 (7 200/3 475)
  * the composition hand-over has gone two weeks, not one: Ituri 51.7 -> 41.3/day
    while the extension 29.9 -> 43.9/day, so the extension is now the LARGER
    component (51.5 % of national incidence) for the first time
  * a SEVENTH province, Sud Ubangi, was reached on 10 September (Bulu HZ) across
    the river corridor - the whole of the Republic-of-the-Congo / CAR spillover
    uplift comes from this
  * surveillance improved nationally (testing +11.9 %, national positivity
    17.40 -> 15.58 %, POE completeness 78.9 -> 90.6 %, community-death share
    76.0 -> 68.3 %) but deteriorated in the growth pole (North Kivu positivity
    18.1 -> 24.4 % on 3 % fewer samples)
  * the BDBV reference CFR band was re-verified and is lower than last run's,
    which caps how far the case reporting rate may be lifted
"""
import bisect
import csv
import math
import os
import random
import datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED, NDRAW = 20260915, 200_000
random.seed(SEED)

# =============================================================== shared frame
FCAST_DATE = "2026-09-15"                    # run context (Tuesday)
ANCHOR_DATE = "2026-09-12"                   # last day of the DRC daily series
CURRENT_WEEK_ENDING = "2026-09-13"           # anchor is 1 day short of it -> 6/7 days in hand
HORIZONS = [("+1", "2026-09-20", 8), ("+2", "2026-09-27", 15),
            ("+3", "2026-10-04", 22), ("+4", "2026-10-11", 29)]

DRC_C0, DRC_D0 = 7200, 3475                  # provincial sums reproduce both exactly
UG_C0, UG_D0 = 20, 2                         # Uganda snapshot, unchanged since 2026-06-21


def order(asc):
    """Map an ASCENDING 5-vector [lo90,lo50,median,hi50,hi90] onto the CSV
    header order [median,lo50,hi50,lo90,hi90].  Every quantile block in this
    script is built ascending and passed through here exactly once."""
    lo90, lo50, med, hi50, hi90 = asc
    return [med, lo50, hi50, lo90, hi90]


# ---------------------------------------------------------------- latent model
# Two components on their own exponential rates, the extension's rate relaxing
# toward a common long-run rate.  Anchored on the complete week 09-06..09-12.
LAM_I0 = 289 / 7.0        # Ituri      289 confirmations 6-12 Sep  = 41.2857/day
LAM_E0 = 307 / 7.0        # extension  NK 269 + HU 30 + Tshopo 6 + BasUele 1 + SudUbangi 1
LAM0 = LAM_I0 + LAM_E0    # = 85.1429/day, identical to the recent-7-increment baseline

# Ituri bracket: 7-day-on-7-day -0.0290, 14-day -0.0159, 6-day-on-6-day -0.0345
R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0240, 0.0150, -0.055, +0.020
# extension bracket: 7-day-on-7-day +0.0549, 14-day +0.0490, 6-day-on-6-day +0.0440
# centred below the 14-day figure: part of the rise is North Kivu detection catching up
R_E_MU, R_E_SD, R_E_LO, R_E_HI = +0.0455, 0.0180, -0.020, +0.075
R_INF_MU, R_INF_SD = +0.0035, 0.0130         # damping target (28/35-day national fits ~0)
TAU_LO, TAU_HI = 10.0, 28.0                  # slower relaxation: the surge is 2 weeks old

P_CHANGE = 0.58                              # unconditional P(change point in window)
BRANCH = [("consolidation", 0.28, -0.026, -0.030),
          ("nk_escalation", 0.19, +0.008, +0.026),
          ("ituri_rebound", 0.11, +0.026, +0.004)]
CP_MAX = 21.0

CAP_MED, CAP_LOGSD = 270.0, 0.34             # soft reporting ceiling, confirmations/day
                                             # (raised from 250: throughput +11.9 %)

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.492, 0.052, 0.340, 0.660
CFR_DRIFT = 0.000                            # North Kivu's MARGINAL CFR (0.472) is now
                                             # BELOW Ituri's (0.557): the compositional
                                             # drift of the last run no longer applies
W_SAME = 0.683                               # community post-mortem-swab share of confirmed
                                             # deaths, 7-12 Sep = 170/249 (was 0.760)

RETRO_C, RETRO_D = 1.005, 1.010              # routine retrospective add-on; no documented
                                             # harmonisation since 2026-08-22
LUMP_P_C, LUMP_P_D = 0.15, 0.18
LUMP_LO, LUMP_HI = 0.008, 0.070
NB_K_C, NB_K_D = 30.0, 22.0
IMMAT = {1: 0.000, 2: 0.035, 3: 0.075, 4: 0.125}

GT_MEAN, GT_SD = 15.3, 9.3
GT_SHAPE = (GT_MEAN / GT_SD) ** 2
GT_RATE = GT_SHAPE / GT_MEAN

# observed national confirmations on the six days before the anchor, used as the
# t<0 arm of the lagged-death construction (INSP sitreps 115-121, verified)
PRE_ANCHOR = {0: 87, -1: 91, -2: 80, -3: 99, -4: 86, -5: 71, -6: 82}


def Rt(r):
    return (1.0 + r / GT_RATE) ** GT_SHAPE


def tnorm(mu, sd, lo, hi):
    for _ in range(60):
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def nbinom_mult(k):
    """Negative-binomial overdispersion as a gamma multiplier with mean 1."""
    return random.gammavariate(k, 1.0 / k)


def integrate(r_i, r_e, r_inf, tau, cp_t, d_i, d_e, cap, upto):
    """Daily two-component latent path with a change point at cp_t, exponential
    damping of the extension rate toward r_inf, and a soft reporting ceiling."""
    flow = []
    li, le = LAM_I0, LAM_E0
    for t in range(1, upto + 1):
        ri = r_i + (d_i if t > cp_t else 0.0)
        re_t = r_inf + (r_e - r_inf) * math.exp(-(t - 1) / tau) + (d_e if t > cp_t else 0.0)
        li *= math.exp(ri)
        le *= math.exp(re_t)
        raw = li + le
        flow.append(raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0))
    return flow


def lam_at(flow, day):
    """lambda on `day` (1-indexed).  day<=0 uses the OBSERVED pre-anchor series."""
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

for _ in range(NDRAW):
    r_i = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI)
    r_e = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI)
    r_inf = tnorm(R_INF_MU, R_INF_SD, -0.030, 0.030)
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

    # currently observable regime = incidence-weighted pre-change-point rate
    r_pre = (LAM_I0 * r_i + LAM_E0 * r_e) / LAM0
    g_now = math.exp(7.0 * r_pre)
    gnow_all.append(g_now)

    cfr = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI)
    cum_c = cum_d = 0.0
    prev_day = 0
    for hi_, (_lab, _dt, nd) in enumerate(HORIZONS):
        wc = sum(flow[prev_day:nd]) * RETRO_C * nbinom_mult(NB_K_C)
        if IMMAT[hi_ + 1] > 0:
            s = IMMAT[hi_ + 1]
            wc *= math.exp(random.gauss(0, s) - s * s / 2)
        wd = 0.0
        for t in range(prev_day + 1, nd + 1):
            wd += W_SAME * lam_at(flow, t) + (1.0 - W_SAME) * lam_at(flow, t - 7)
        wd *= (cfr + CFR_DRIFT * hi_) * RETRO_D * nbinom_mult(NB_K_D)
        if IMMAT[hi_ + 1] > 0:
            s = IMMAT[hi_ + 1]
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

TOL = math.log(1.07)


def classify(gbar, g_now):
    """Regime by the NET change of the weekly growth factor at the ENDPOINT of
    +k against now (endpoint, not the extreme touched: up-then-down scores as
    plateau or peak_decline by where it ends)."""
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
#     last confirmed case 2026-06-21 -> 83 silent days = 11.857 weeks
#     Laplace  0.5/(11.857+1)                                    = 0.038889 /week
#     DRC averaged 6 152/83 = 74.12 confirmed/day over that period against
#     85.14/day now                                              -> x1.14871
UG_SILENT_WK = 83 / 7.0
UG_LAPLACE = 0.5 / (UG_SILENT_WK + 1.0)
UG_SCALE = 85.142857 / 74.120482
UG_HAZ = UG_LAPLACE * UG_SCALE                       # = 0.044672 /week
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _, _, nd in HORIZONS]
UG_CLUSTER = {1: 0.55, 2: 0.22, 3: 0.12, 5: 0.08, 9: 0.03}   # realised Uganda experience
UG_CFR = 0.30
p_ge2 = sum(w for k, w in UG_CLUSTER.items() if k >= 2)
p_death = sum(w * (1 - (1 - UG_CFR) ** k) for k, w in UG_CLUSTER.items())
print(f"\n  Uganda Laplace {UG_LAPLACE:.5f}/wk x intensity {UG_SCALE:.5f} "
      f"= h {UG_HAZ:.5f}/wk")
print(f"  Uganda cumulative P(>=1 new confirmed case): {[f'{p:.4f}' for p in UG_P]}")
print(f"  P(cluster>=2) = {p_ge2:.3f}   P(>=1 death | importation) = {p_death:.3f}")
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    p = UG_P[hi_]
    hi90_new_c = 1 if p >= 0.05 else 0
    add2 = 1 if p * p_ge2 >= 0.05 else 0
    hi90_cum_c = UG_C0 + hi90_new_c + add2
    hi50_cum_c = UG_C0 + (1 if p >= 0.25 else 0)
    # the strict 95th percentile for DEATHS is 0 at every horizon
    # (p x P(>=1 death | importation) < 0.05); floored at 1 so that a rare event
    # is not published as impossible.  Flagged in the reasoning file.
    hi90_new_d, hi90_cum_d = 1, UG_D0 + 1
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


def hazard_profile(r):
    """Fraction of the 29-day exportation hazard elapsed by each horizon,
    DERIVED from the numbers path rather than chosen."""
    def I(t):
        return (math.exp(r * t) - 1.0) / r if abs(r) > 1e-9 else t
    tot = I(29)
    return [I(nd) / tot for _, _, nd in HORIZONS]


F_DERIVED = hazard_profile(R_PRE_MU)
F_FAST = [0.300, 0.545, 0.775, 1.000]
F_SLOW = [0.215, 0.445, 0.710, 1.000]
F_CONST = [nd / 29.0 for _, _, nd in HORIZONS]     # Uganda: exact constant hazard
print(f"  derived profile {[f'{x:.3f}' for x in F_DERIVED]}  "
      f"(elapsed time alone {[f'{nd/29:.3f}' for _, _, nd in HORIZONS]})")
print(f"  F_fast {F_FAST}  F_slow {F_SLOW}  F_const {[round(x, 3) for x in F_CONST]}")

TAU_LOCAL = [0.24, 0.45, 0.62, 0.75]      # fraction of a 15.3-d serial interval elapsed

NEIGH = [
    # name,                      p_imported(+4), c_i,  profile
    ("Uganda",                   0.172, 0.30, "const"),
    ("South Sudan",              0.145, 0.38, "slow"),
    ("Rwanda",                   0.108, 0.20, "fast"),
    ("Central African Republic", 0.072, 0.36, "slow"),
    ("Republic of the Congo",    0.055, 0.30, "slow"),
    ("Burundi",                  0.026, 0.26, "slow"),
    ("Kenya",                    0.024, 0.16, "fast"),
    ("Tanzania",                 0.019, 0.20, "fast"),
    ("Zambia",                   0.008, 0.22, "fast"),
    ("Angola",                   0.006, 0.24, "fast"),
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
            # taken straight from the numbers-deliverable weekly hazard, so that
            # the two deliverables publish the SAME number, not two roundings of it
            pi = UG_P[hi_]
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
print(f"  P(any of the nine non-Uganda neighbours, +4) = {1 - pn:.3f}")
print("    Laplace benchmark: 0 importations in 120 d = 154.3 country-weeks")
print("    -> 0.003220/country-week x1.431 intensity x frontier 2.03 = P 0.295")
print("    -> ... x frontier 2.50 (eastern x3.62, northern x1.90, new NW frontier) = P 0.349")

# ========================================================= 3.4  UNDERREPORTING
print()
print(line)
print("3.4 UNDERREPORTING (present-state nowcast, no horizons)")
print(line)
#                       median  lo50   hi50   lo90   hi90     (reporting_rate)
RR = {("DRC", "cases"):     (0.580, 0.505, 0.653, 0.400, 0.745),
      ("DRC", "deaths"):    (0.635, 0.560, 0.708, 0.455, 0.796),
      ("Uganda", "cases"):  (0.548, 0.445, 0.635, 0.314, 0.735),
      ("Uganda", "deaths"): (0.598, 0.492, 0.688, 0.342, 0.784)}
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
# phi = share of the week's eventually-reported cohort already in hand given the
# days in hand.  Cases faster than last run (throughput +11.9 %, verification
# recovered to 91.1 %); deaths slower (the same-day community-swab share fell
# 76.0 -> 68.3 %, so more of the week's deaths ride the ~7-day CTE route).
PHI_ONYR = {("DRC", "cases"): 0.895, ("DRC", "deaths"): 0.815,
            ("Uganda", "cases"): 0.760, ("Uganda", "deaths"): 0.775}
SHAPE_W = {("DRC", "cases"): [0.710, 0.165, 0.080, 0.045],
           ("DRC", "deaths"): [0.595, 0.210, 0.117, 0.078],
           ("Uganda", "cases"): [0.568, 0.232, 0.124, 0.076],
           ("Uganda", "deaths"): [0.570, 0.229, 0.127, 0.074]}
MQ = [0.28, 0.58, 1.00, 1.55, 2.60]        # delay-shape multiplier at the 5 quantiles
CAP_FRAC = 0.940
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
            s_q.append(max(s, 0.0))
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


def expo(r, base=LAM0, days=29):
    return DRC_C0 + base * (math.exp(r * days) - 1.0) / r if abs(r) > 1e-9 \
        else DRC_C0 + base * days


for lab, val in (
        ("flat 7-increment baseline (85.14/d)", DRC_C0 + 85.142857 * 29),
        ("35-day fit r=-0.0010", expo(-0.0010)),
        ("28-day fit r=+0.0045", expo(+0.0045)),
        ("component blend r=+0.00766 (6-day)", expo(+0.00766)),
        ("this run's anchor rate r=+0.0118", expo(R_PRE_MU)),
        ("21-day fit r=+0.0127", expo(+0.0127)),
        ("14-day fit r=+0.0158", expo(+0.0158)),
        ("medRxiv ensemble w=0.85 on baseline",
         0.85 * (DRC_C0 + 85.142857 * 29) + 0.15 * expo(+0.0158)),
        ("this run median", cum_c_med[3])):
    print(f"  {lab:<38} {val:8.0f}   percentile {pct(val):6.1%}")
print(f"  90% band +4 cumulative cases:  {q(xs4, 0.05):.0f} - {q(xs4, 0.95):.0f}")
xs4d = sorted(draws[("deaths", "cum")][3])
print(f"  90% band +4 cumulative deaths: {q(xs4d, 0.05):.0f} - {q(xs4d, 0.95):.0f}")
for lab, v in (("flat death baseline 42.86/d", DRC_D0 + 42.857143 * 29 * RETRO_D),
               ("21-day death fit r=+0.0065",
                DRC_D0 + 42.857143 * (math.exp(0.0065 * 29) - 1) / 0.0065)):
    print(f"  {lab:<38} {v:8.0f}   percentile "
          f"{bisect.bisect_left(xs4d, v)/len(xs4d):6.1%}")
print("\nmodel complete")
