#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease
outbreak, run date 2026-09-08.  One pass, one shared frame, five CSVs.

  forecasts/all/numbers/2026-09-08_full.csv
  forecasts/all/turning_points/2026-09-08_full.csv
  forecasts/all/spread/2026-09-08_full.csv
  forecasts/all/underreporting/2026-09-08_full.csv
  forecasts/all/future_underreporting/2026-09-08_full.csv

OUTBREAK FIGURES: in-repo only (see diagnostics_2026-09-08.py header).
METHOD / PARAMETERS from the literature (cited in the reasoning file):
  generation interval gamma, mean 15.3 d, SD 9.3 d
      WHO Ebola Response Team, NEJM 2014;371:1481 (verified at source this run)
  R = 1/M(-r), M the mgf of the generation interval
      Wallinga & Lipsitch, Proc R Soc B 2007;274:599 (verified at source)
  BDBV CFR band 40 % (MacNeil, EID 2010;16:1969, 17/43 acute-phase-confirmed)
      to 54.8 % (Kratz, PLOS ONE 2015;10:e0129333, 34/62 Isiro 2012)
  recent-seven-increment baseline best for cases (median APE 3.2/5.9/10.7 % at
      7/14/21 d), recalibrated Bayesian best for deaths (7.7/11.4/23.5 %),
      ensemble w ~ 0.8-0.9 on the baseline for cases and 0.5-0.6 for deaths,
      Gompertz worst-calibrated at every horizon (80 % coverage 25.9-34.1 %
      cases, 0.0-23.5 % deaths), 21 d recommended as the longest routine
      operational horizon
      Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159
  occurred-but-not-yet-reported / right-truncation framing and the warning that
      delay distributions are non-stationary and that delays "can create a
      misleading impression of declining trends"
      Hoehle & an der Heiden, Biometrics 2014;70:993; epinowcast baselinenowcast
  mobility-weighted importation risk = P(exportation) x destination detection
      Gomes et al., PLOS Currents Outbreaks 2014

Deterministic: seed 20260908, 200 000 draws.
"""
import csv, json, math, os, random, statistics as st, datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
SEED, NDRAW = 20260908, 200_000
random.seed(SEED)

FCAST_DATE = "2026-09-08"
ANCHOR_DATE = "2026-09-05"
CURRENT_WEEK_ENDING = "2026-09-06"          # anchor is 1 day short of it (6/7 days in hand)
HORIZONS = [("+1", "2026-09-13", 8), ("+2", "2026-09-20", 15),
            ("+3", "2026-09-27", 22), ("+4", "2026-10-04", 29)]

DRC_C0, DRC_D0 = 6604, 3175                  # triple-verified anchor
UG_C0, UG_D0 = 20, 2

# ---------------------------------------------------------------- latent model
LAM_I0 = 51.6667      # Ituri, 310 confirmations 31 Aug - 5 Sep (sitreps 109-114)
LAM_E0 = 32.3333      # extension = NK 27.33 + Haut-Uele 4.50 + Tshopo 0.50
LAM0 = LAM_I0 + LAM_E0

R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0020, 0.0150, -0.045, 0.030
R_E_MU, R_E_SD, R_E_LO, R_E_HI = +0.0230, 0.0200, -0.030, +0.062
R_INF_MU, R_INF_SD = 0.0040, 0.0130          # damping target for the extension
TAU_LO, TAU_HI = 10.0, 30.0

P_CHANGE = 0.56                              # unconditional P(change point in window)
BRANCH = [("consolidation", 0.24, -0.024, -0.024),
          ("nk_escalation", 0.22, +0.008, +0.032),
          ("ituri_rebound", 0.10, +0.022, +0.004)]
CP_MAX = 21.0

CAP_MED, CAP_LOGSD = 250.0, 0.34             # soft ceiling on reported confirmations/day

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.472, 0.055, 0.330, 0.660
CFR_DRIFT = 0.003                            # per horizon; rising North Kivu share
W_SAME = 0.760                               # community-swab share of confirmed deaths

RETRO_C, RETRO_D = 1.008, 1.015              # routine retrospective add-on
LUMP_P_C, LUMP_P_D = 0.16, 0.19
LUMP_LO, LUMP_HI = 0.008, 0.070
NB_K_C, NB_K_D = 30.0, 22.0
IMMAT = {1: 0.000, 2: 0.035, 3: 0.075, 4: 0.125}

GT_MEAN, GT_SD = 15.3, 9.3
GT_SHAPE = (GT_MEAN / GT_SD) ** 2
GT_RATE = GT_SHAPE / GT_MEAN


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
    """Daily integral of the two-component latent path to `upto` days, with a
    change point at cp_t, exponential damping of the extension toward r_inf,
    and a soft ceiling.  Returns (cumulative case flow list by day, lambda(t))."""
    flow, lam_series = [], []
    li, le = LAM_I0, LAM_E0
    for t in range(1, upto + 1):
        ri = r_i + (d_i if t > cp_t else 0.0)
        # extension rate relaxes from r_e toward r_inf with time-constant tau
        re_t = r_inf + (r_e - r_inf) * math.exp(-(t - 1) / tau) + (d_e if t > cp_t else 0.0)
        li *= math.exp(ri)
        le *= math.exp(re_t)
        raw = li + le
        lam = raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0)
        flow.append(lam)
        lam_series.append(lam)
    return flow, lam_series


def lam_at(flow, day):
    """lambda on `day` (1-indexed); day<=0 falls back to the anchor rate."""
    if day <= 0:
        return LAM0
    return flow[min(day, len(flow)) - 1]


MAXD = HORIZONS[-1][2]
draws = {("cases", "new"): [[] for _ in HORIZONS],
         ("deaths", "new"): [[] for _ in HORIZONS],
         ("cases", "cum"): [[] for _ in HORIZONS],
         ("deaths", "cum"): [[] for _ in HORIZONS]}
regime = {("cases", k): [] for k in range(4)}
regime.update({("deaths", k): [] for k in range(4)})
gnow_all, gbar_all = [], [[] for _ in HORIZONS]
gbar_d_all = [[] for _ in HORIZONS]

for _ in range(NDRAW):
    r_i = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI)
    r_e = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI)
    r_inf = tnorm(R_INF_MU, R_INF_SD, -0.030, 0.030)
    tau = random.uniform(TAU_LO, TAU_HI)
    cap = math.exp(math.log(CAP_MED) + random.gauss(0, CAP_LOGSD))
    d_i = d_e = 0.0
    cp_t = 1e9
    u = random.random()
    acc = 0.0
    for nm, p, di, de in BRANCH:
        acc += p
        if u < acc:
            d_i, d_e = di, de
            cp_t = random.uniform(0.5, CP_MAX)
            break
    flow, lam_series = integrate(r_i, r_e, r_inf, tau, cp_t, d_i, d_e, cap, MAXD)

    # currently observable regime = incidence-weighted pre-change-point rate
    r_pre = (LAM_I0 * r_i + LAM_E0 * r_e) / LAM0
    g_now = math.exp(7.0 * r_pre)
    gnow_all.append(g_now)

    cfr = tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI)
    cum_c = cum_d = 0.0
    prev_day = 0
    for hi_, (_, _, nd) in enumerate(HORIZONS):
        # ---- cases -------------------------------------------------------
        wc = sum(flow[prev_day:nd])
        wc *= RETRO_C
        wc *= nbinom_mult(NB_K_C)
        if IMMAT[hi_ + 1] > 0:
            wc *= math.exp(random.gauss(0, IMMAT[hi_ + 1]) - IMMAT[hi_ + 1] ** 2 / 2)
        # ---- deaths: mix of same-day (community swab) and 7-d-lagged flow --
        wd = 0.0
        for t in range(prev_day + 1, nd + 1):
            wd += W_SAME * lam_at(flow, t) + (1.0 - W_SAME) * lam_at(flow, t - 7)
        wd *= (cfr + CFR_DRIFT * hi_)
        wd *= RETRO_D
        wd *= nbinom_mult(NB_K_D)
        if IMMAT[hi_ + 1] > 0:
            wd *= math.exp(random.gauss(0, IMMAT[hi_ + 1]) - IMMAT[hi_ + 1] ** 2 / 2)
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

        # ---- regime classification on the LATENT path (no reporting noise) --
        gbar = (lam_series[nd - 1] / LAM0) ** (7.0 / nd)
        gbar_all[hi_].append(gbar)
        mu_now = W_SAME * LAM0 + (1.0 - W_SAME) * LAM0
        mu_h = W_SAME * lam_at(flow, nd) + (1.0 - W_SAME) * lam_at(flow, nd - 7)
        gbar_d_all[hi_].append((mu_h / mu_now) ** (7.0 / nd))
        prev_day = nd

TOL = math.log(1.07)


def classify(gbar, g_now):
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

# ============================================================= 3.1  NUMBERS
num_rows = []
print("=" * 78)
print("3.1 NUMBERS")
print("=" * 78)
print(f"{'h':>3} {'window':>7} {'new_c':>7} {'/day':>6} {'cum_c':>7} {'new_d':>7} "
      f"{'/day':>6} {'cum_d':>7} {'cumCFR':>7} {'margCFR':>8}")
med_new_c, med_new_d = [], []
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    nc = draws[("cases", "new")][hi_]
    ndd = draws[("deaths", "new")][hi_]
    med_new_c.append(round(q(nc, 0.5)))
    med_new_d.append(round(q(ndd, 0.5)))
cum_c_med = [DRC_C0 + sum(med_new_c[:i + 1]) for i in range(4)]
cum_d_med = [DRC_D0 + sum(med_new_d[:i + 1]) for i in range(4)]
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    win = nd - (HORIZONS[hi_ - 1][2] if hi_ else 0)
    print(f"{hlab:>3} {win:7d} {med_new_c[hi_]:7d} {med_new_c[hi_]/win:6.1f} "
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
        lo90, lo50, _, hi50, hi90 = [q(xs, p) for p in QS]
        vals = [round(lo90), round(lo50), med, round(hi50), round(hi90)]
        if typ == "cumulative":                       # cumulative >= anchor
            floor = DRC_C0 if metric == "cases" else DRC_D0
            vals = [max(v, floor) for v in vals]
        vals = [max(v, 0) for v in vals]
        vals[0] = min(vals[0], vals[1]); vals[1] = min(vals[1], vals[2])
        vals[3] = max(vals[3], vals[2]); vals[4] = max(vals[4], vals[3])
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, "DRC", metric, typ, hlab, hdate] + vals)

# ---- Uganda: re-introduction watch (its numbers forecast IS its import hazard)
UG_HAZ = 0.04845          # weekly; Laplace on the silent period x current intensity
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _, _, nd in HORIZONS]
UG_CLUSTER = {1: 0.55, 2: 0.22, 3: 0.12, 5: 0.08, 9: 0.03}
UG_CFR = 0.30
print("\nUganda cumulative P(>=1 new confirmed case):",
      [f"{p:.4f}" for p in UG_P])
p_ge2 = sum(w for k, w in UG_CLUSTER.items() if k >= 2)
p_death = sum(w * (1 - (1 - UG_CFR) ** k) for k, w in UG_CLUSTER.items())
print(f"  P(cluster>=2)={p_ge2:.3f}  P(>=1 death | importation)={p_death:.3f}")
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    p = UG_P[hi_]
    hi90_new_c = 1 if p >= 0.05 else 0
    add2 = 1 if p * p_ge2 >= 0.05 else 0
    hi90_cum_c = UG_C0 + hi90_new_c + add2
    hi50_cum_c = UG_C0 + (1 if p >= 0.25 else 0)
    # deaths: strict 95th percentile is 0 at the near horizons; floored at 1 and
    # flagged in the reasoning file rather than collapsed to zero
    hi90_new_d, hi90_cum_d = 1, UG_D0 + 1
    for metric, typ, vals in (
            ("cases", "new", [0, 0, 0, 0, hi90_new_c]),
            ("cases", "cumulative", [UG_C0, UG_C0, UG_C0, hi50_cum_c, hi90_cum_c]),
            ("deaths", "new", [0, 0, 0, 0, hi90_new_d]),
            ("deaths", "cumulative", [UG_D0, UG_D0, UG_D0, UG_D0, hi90_cum_d])):
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, "Uganda", metric, typ, hlab, hdate] + vals)

# ======================================================= 3.2  TURNING POINTS
print()
print("=" * 78)
print("3.2 TURNING POINTS")
print("=" * 78)
EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
S_LAG = [0.65, 0.80, 0.89, 0.95]          # death-series regime maturity


def round_to_one(p):
    """Round a 4-vector of probabilities to 2 dp so they sum to exactly 1.00."""
    r = [round(x, 2) for x in p]
    diff = round(1.0 - sum(r), 2)
    if abs(diff) >= 0.005:
        j = max(range(4), key=lambda i: p[i])
        r[j] = round(r[j] + diff, 2)
    return r


tp_rows = []
tp_case_any = []
for hi_ in range(4):
    cnt = {"continued_trend": 0, "plateau": 0, "peak_decline": 0, "reacceleration": 0}
    for g, gn in zip(gbar_all[hi_], gnow_all):
        cnt[classify(g, gn)] += 1
    n = len(gbar_all[hi_])
    p = [cnt["continued_trend"] / n, cnt["reacceleration"] / n,
         cnt["plateau"] / n, cnt["peak_decline"] / n]
    p = [max(x, 0.01) for x in p]
    s = sum(p); p = [x / s for x in p]
    ct, ra, pl, pd = round_to_one(p)
    any_ = round(ra + pl + pd, 2)
    ct = round(1.0 - any_, 2)
    tp_case_any.append(any_)
    print(f"  cases {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f}  "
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
    s = S_LAG[hi_]
    raw = [x * s for x in raw]                        # lag attenuation
    tot = sum(raw)
    capv = 0.95 * tp_case_any[hi_]
    if tot > capv and tot > 0:
        raw = [x * capv / tot for x in raw]
    ra, pl, pd = [max(x, 0.01) for x in raw]
    ct = 1.0 - (ra + pl + pd)
    ct, ra, pl, pd = round_to_one([ct, ra, pl, pd])
    any_ = round(ra + pl + pd, 2)
    # repair loop: enforce death change <= case change AFTER rounding
    guard = 0
    while any_ > tp_case_any[hi_] and guard < 40:
        j = max(range(3), key=lambda i: [ra, pl, pd][i])
        if j == 0: ra = round(ra - 0.01, 2)
        elif j == 1: pl = round(pl - 0.01, 2)
        else: pd = round(pd - 0.01, 2)
        ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
        any_ = round(ra + pl + pd, 2)
        guard += 1
    ct = round(1.0 - any_, 2)
    print(f"  deaths {HORIZONS[hi_][0]} continued {ct:.2f}  reaccel {ra:.2f}  "
          f"plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f}  "
          f"(<= cases {tp_case_any[hi_]:.2f})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "DRC", "deaths",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

# ---- Uganda turning points: defined off a zero baseline, outbreak closed
print()
for metric, probs in (("cases", UG_P), ("deaths", [p * p_death for p in UG_P])):
    for hi_ in range(4):
        p = probs[hi_]
        ra, pl, pd = 0.70 * p, 0.30 * p, 0.01
        ct = 1.0 - (ra + pl + pd)
        ct, ra, pl, pd = round_to_one([ct, ra, pl, pd])
        ra, pl, pd = max(ra, 0.01), max(pl, 0.01), max(pd, 0.01)
        any_ = round(ra + pl + pd, 2)
        ct = round(1.0 - any_, 2)
        print(f"  Uganda {metric} {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f} "
              f" plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f}")
        for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                        ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
            tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "Uganda", metric,
                            ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

# ============================================================= 3.3  SPILLOVER
print()
print("=" * 78)
print("3.3 SPILLOVER")
print("=" * 78)
R_BLEND = (LAM_I0 * R_I_MU + LAM_E0 * R_E_MU) / LAM0
print(f"  blended anchor growth r = {R_BLEND:+.5f}/day = x{math.exp(7*R_BLEND):.4f}/week, "
      f"Rt = {Rt(R_BLEND):.3f}")


def hazard_profile(r):
    """Fraction of the 29-day exportation hazard elapsed by each horizon,
    derived from the numbers path (not chosen)."""
    def I(t):
        return (math.exp(r * t) - 1.0) / r if abs(r) > 1e-9 else t
    tot = I(29)
    return [I(nd) / tot for _, _, nd in HORIZONS]


F_DERIVED = hazard_profile(R_BLEND)
F_FAST = [0.300, 0.545, 0.775, 1.000]
F_SLOW = [0.215, 0.445, 0.710, 1.000]
print(f"  derived profile   {[f'{x:.3f}' for x in F_DERIVED]}   "
      f"(elapsed time alone {[f'{nd/29:.3f}' for _,_,nd in HORIZONS]})")
print(f"  F_fast {F_FAST}   F_slow {F_SLOW}")

TAU_LOCAL = [0.24, 0.45, 0.62, 0.75]

NEIGH = [
    # name,                        p_imported(+4), c_i,  profile
    ("Uganda",                     0.186, 0.30, "fast"),
    ("South Sudan",                0.150, 0.38, "slow"),
    ("Rwanda",                     0.110, 0.20, "fast"),
    ("Central African Republic",   0.067, 0.36, "slow"),
    ("Republic of the Congo",      0.037, 0.28, "fast"),
    ("Burundi",                    0.029, 0.26, "slow"),
    ("Kenya",                      0.027, 0.16, "fast"),
    ("Tanzania",                   0.021, 0.20, "fast"),
    ("Zambia",                     0.008, 0.22, "fast"),
    ("Angola",                     0.007, 0.24, "fast"),
]
SRC = "DRC"

sp_rows, imp_by_h, loc_by_h = [], [[] for _ in HORIZONS], [[] for _ in HORIZONS]
for name, p4, c_i, prof in NEIGH:
    F = F_FAST if prof == "fast" else F_SLOW
    for hi_ in range(4):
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
for hi_ in range(4):
    for ev, lst in (("imported_case", imp_by_h[hi_]), ("local_transmission", loc_by_h[hi_])):
        anyp = 1.0
        for p in lst:
            anyp *= (1.0 - p)
        anyp = min(max(round(1.0 - anyp, 3), max(lst)), min(sum(lst), 0.999))
        sp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], SRC, "ANY_NEIGHBOUR",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{anyp:.3f}"])
        print(f"  ANY {ev:<19} {HORIZONS[hi_][0]}  {anyp:.3f}   "
              f"(max {max(lst):.3f} <= ANY <= sum {sum(lst):.3f})")
nine = [p for (n, _, _, _), p in zip(NEIGH, imp_by_h[3]) if n != "Uganda"]
pn = 1.0
for p in nine:
    pn *= (1 - p)
print(f"  P(any of the nine non-Uganda neighbours, +4) = {1-pn:.3f}")

# ========================================================= 3.4  UNDERREPORTING
print()
print("=" * 78)
print("3.4 UNDERREPORTING (present-state nowcast)")
print("=" * 78)
#                       median  lo50   hi50   lo90   hi90     (reporting_rate)
RR = {("DRC", "cases"):    (0.585, 0.512, 0.658, 0.410, 0.748),
      ("DRC", "deaths"):   (0.620, 0.547, 0.692, 0.444, 0.784),
      ("Uganda", "cases"): (0.555, 0.454, 0.641, 0.324, 0.741),
      ("Uganda", "deaths"):(0.585, 0.484, 0.676, 0.336, 0.772)}
ur_rows = []
for (ctry, metric), (med, lo50, hi50, lo90, hi90) in RR.items():
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "reporting_rate",
                    f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}", f"{lo90:.3f}", f"{hi90:.3f}"])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_rate",
                    f"{1-med:.3f}", f"{1-hi50:.3f}", f"{1-lo50:.3f}",
                    f"{1-hi90:.3f}", f"{1-lo90:.3f}"])
    ur_rows.append([FCAST_DATE, ANCHOR_DATE, ctry, metric, "underreporting_factor",
                    f"{1/med:.2f}", f"{1/hi50:.2f}", f"{1/lo50:.2f}",
                    f"{1/hi90:.2f}", f"{1/lo90:.2f}"])
    print(f"  {ctry:<7} {metric:<6} rate {med:.3f} [50% {lo50:.3f}-{hi50:.3f}] "
          f"[90% {lo90:.3f}-{hi90:.3f}]  factor {1/med:.2f} ({1/hi90:.2f}-{1/lo90:.2f})")
print(f"  implied CFR_true (DRC) = {DRC_D0/DRC_C0:.4f} x {RR[('DRC','cases')][0]:.3f}/"
      f"{RR[('DRC','deaths')][0]:.3f} = "
      f"{DRC_D0/DRC_C0*RR[('DRC','cases')][0]/RR[('DRC','deaths')][0]:.4f}")

# ====================================================== 3.5  LATE REPORTING
print()
print("=" * 78)
print("3.5 LATE REPORTING (cohort week ending 2026-09-06, 6 of 7 days in hand)")
print("=" * 78)
DAYCOUNT = 6.0 / 7.0
PHI_ONYR = {("DRC", "cases"): 0.885, ("DRC", "deaths"): 0.820,
            ("Uganda", "cases"): 0.760, ("Uganda", "deaths"): 0.775}
SHAPE_W = {("DRC", "cases"): [0.695, 0.170, 0.085, 0.050],
           ("DRC", "deaths"): [0.608, 0.206, 0.114, 0.072],
           ("Uganda", "cases"): [0.568, 0.232, 0.124, 0.076],
           ("Uganda", "deaths"): [0.570, 0.229, 0.127, 0.074]}
MQ = [0.28, 0.58, 1.00, 1.55, 2.60]        # delay-shape multiplier at the 5 quantiles
CAP_FRAC = 0.940
LR_HORIZ = [("+1", "2026-09-13"), ("+2", "2026-09-20"),
            ("+3", "2026-09-27"), ("+4", "2026-10-04")]

fu_rows = []
for ctry in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rq = RR[(ctry, metric)]                       # med, lo50, hi50, lo90, hi90
        # antithetic pairing: slow backfill <-> low reporting rate
        rho = [rq[3], rq[1], rq[0], rq[2], rq[4]]     # ascending reporting rate
        rho_q = [rho[4], rho[3], rho[2], rho[1], rho[0]]   # lo90..hi90 of *unreported*
        phi = DAYCOUNT * PHI_ONYR[(ctry, metric)]
        rho_med = rq[0]
        recov = (1.0 - phi) * rho_med
        shape = [w * recov for w in SHAPE_W[(ctry, metric)]]
        assert abs(sum(shape) - recov) < 1e-9
        # per-quantile combined scale
        s_q = [MQ[i] * rho_q[i] / rho_med for i in range(5)]
        perm_q = [1.0 - rho_q[i] for i in range(5)]
        u0 = [min(perm_q[i] + recov * s_q[i], CAP_FRAC) for i in range(5)]
        u0 = sorted(u0)
        rows = [("unreported_this_week", 0, CURRENT_WEEK_ENDING, u0)]
        for k in range(4):
            late = sorted(min(shape[k] * s_q[i], CAP_FRAC) for i in range(5))
            rows.append((f"late_report_fraction", k + 1, LR_HORIZ[k][1], late))
        for k in range(4):
            still = sorted(min(max(perm_q[i] + s_q[i] * (recov - sum(shape[:k + 1])), 0.0),
                               CAP_FRAC) for i in range(5))
            rows.append((f"still_unreported_fraction", k + 1, LR_HORIZ[k][1], still))
        for qty, h, hwe, vals in rows:
            hlab = "0" if h == 0 else f"+{h}"
            fu_rows.append([FCAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, metric, qty,
                            hlab, hwe] + [f"{v:.3f}" for v in
                                          (vals[0], vals[1], vals[2], vals[3], vals[4])])
        print(f"  {ctry:<7} {metric:<6} phi={phi:.4f} rho={rho_med:.3f}  "
              f"u0={u0[2]:.3f}  recoverable={recov:.4f}  "
              f"shape={[round(x,3) for x in shape]}  "
              f"still+4={perm_q[2]+ (recov-sum(shape)):.3f}  perm={1-rho_med:.3f}")

# ================================================================== WRITE
def write(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {path}  ({len(rows)} data rows)")


print()
print("=" * 78)
print("WRITING")
print("=" * 78)
write(f"{REPO}/forecasts/all/numbers/{FCAST_DATE}_full.csv",
      ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
       "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"], num_rows)
write(f"{REPO}/forecasts/all/turning_points/{FCAST_DATE}_full.csv",
      ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
       "horizon", "horizon_date", "probability"], tp_rows)
write(f"{REPO}/forecasts/all/spread/{FCAST_DATE}_full.csv",
      ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"], sp_rows)
write(f"{REPO}/forecasts/all/underreporting/{FCAST_DATE}_full.csv",
      ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"], ur_rows)
write(f"{REPO}/forecasts/all/future_underreporting/{FCAST_DATE}_full.csv",
      ["forecast_date", "anchor_date", "current_week_ending", "country", "metric", "quantity",
       "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"], fu_rows)

# ---------------------------------------------------- benchmark placement
print()
print("=" * 78)
print("BENCHMARK PLACEMENT of the +4 cumulative case distribution")
print("=" * 78)
xs4 = sorted(draws[("cases", "cum")][3])


def pct(v):
    import bisect
    return bisect.bisect_left(xs4, v) / len(xs4)


for lab, rate_or_val in (
        ("flat 7-increment baseline (80.43/d)", DRC_C0 + 80.43 * 29),
        ("flat 6-day organic (84.0/d)", DRC_C0 + 84.0 * 29),
        ("13-day component blend r=+0.0037", DRC_C0 + 84.0 * (math.exp(0.0037 * 29) - 1) / 0.0037),
        ("14-day fit r=+0.0191", DRC_C0 + 84.0 * (math.exp(0.0191 * 29) - 1) / 0.0191),
        ("21-day fit r=+0.0017", DRC_C0 + 84.0 * (math.exp(0.0017 * 29) - 1) / 0.0017),
        ("28-day fit r=-0.0049", DRC_C0 + 84.0 * (1 - math.exp(-0.0049 * 29)) / 0.0049),
        ("medRxiv ensemble w=0.85 on baseline",
         0.85 * (DRC_C0 + 80.43 * 29) + 0.15 * (DRC_C0 + 84.0 * (math.exp(0.0191 * 29) - 1) / 0.0191)),
        ("this run median", cum_c_med[3])):
    print(f"  {lab:<40} {rate_or_val:8.0f}   percentile {pct(rate_or_val):6.1%}")
print(f"  90% band +4 cumulative cases: {q(xs4,0.05):.0f} - {q(xs4,0.95):.0f}")
xs4d = sorted(draws[("deaths", "cum")][3])
print(f"  90% band +4 cumulative deaths: {q(xs4d,0.05):.0f} - {q(xs4d,0.95):.0f}")
for lab, v in (("flat death baseline 37.71/d", DRC_D0 + 37.71 * 29 * RETRO_D),
               ("21-day death fit r=-0.0142",
                DRC_D0 + 37.5 * (1 - math.exp(-0.0142 * 29)) / 0.0142)):
    import bisect
    print(f"  {lab:<40} {v:8.0f}   percentile "
          f"{bisect.bisect_left(xs4d, v)/len(xs4d):6.1%}")
print("\nmodel complete")
