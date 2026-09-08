#!/usr/bin/env python3
"""
Combined (all-target) forecast set for the 2026 Bundibugyo virus disease
outbreak, run date 2026-09-08.  One pass, one shared frame, five CSVs.

  forecasts/all/numbers/2026-09-08_full.csv
  forecasts/all/turning_points/2026-09-08_full.csv
  forecasts/all/spread/2026-09-08_full.csv
  forecasts/all/underreporting/2026-09-08_full.csv
  forecasts/all/future_underreporting/2026-09-08_full.csv

OUTBREAK FIGURES: in-repo only (see diagnostics_2026-09-08.py header, which
verifies every one of them against data/processed/DRC_numerical_data_daily.csv,
data/spread-summaries/spread_summary.json, data/npi-summaries/npi_summary.json,
data/context-summaries/context_summary.json and data/processed/uganda/*.csv).

METHOD / PARAMETERS from the literature (cited in the reasoning file):
  generation interval gamma, mean 15.3 d, SD 9.3 d
      WHO Ebola Response Team, NEJM 2014;371:1481
  R = 1/M(-r), M the mgf of the generation interval
      Wallinga & Lipsitch, Proc R Soc B 2007;274:599
  BDBV CFR band 40 % (MacNeil, EID 2010;16:1969, 17/43 acute-phase-confirmed)
      to 54.8 % (Kratz, PLOS ONE 2015;10:e0129333, 34/62 Isiro 2012)
  recent-seven-increment baseline best for cases, recalibrated Bayesian best
      for deaths, ensemble w ~ 0.8-0.9 on the baseline for cases and 0.5-0.6
      for deaths, Gompertz worst-calibrated at every horizon, 21 d the longest
      routine operational horizon
      Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159
  occurred-but-not-yet-reported / right-truncation framing; delay distributions
      are non-stationary and "can create a misleading impression of declining
      trends"   Hoehle & an der Heiden, Biometrics 2014;70:993; epinowcast
  mobility-weighted importation risk = P(exportation) x destination detection
      Gomes et al., PLOS Currents Outbreaks 2014

Deterministic: seed 20260908, 200 000 draws.

CHANGE THIS RUN vs the 2026-09-01 partial draft of this script: the five
column-order defects that wrote ascending [lo90,lo50,med,hi50,hi90] tuples into
the [median,lo50,hi50,lo90,hi90] header have been fixed (see `order()`), the
reporting-rate table has been re-estimated for the new evidence, and Uganda's
spillover profile is now the exact constant-hazard profile so that its
`imported_case` row and its numbers-deliverable re-importation hazard are the
same number by construction.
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


def order(asc):
    """Map an ASCENDING 5-vector [lo90,lo50,median,hi50,hi90] onto the CSV
    header order [median,lo50,hi50,lo90,hi90].  Every quantile block in this
    script is built ascending and passed through here exactly once."""
    lo90, lo50, med, hi50, hi90 = asc
    return [med, lo50, hi50, lo90, hi90]


# ---------------------------------------------------------------- latent model
LAM_I0 = 51.6667      # Ituri, 310 confirmations 31 Aug - 5 Sep (sitreps 109-114)
LAM_E0 = 32.3333      # extension = NK 27.33 + Haut-Uele 4.50 + Tshopo 0.50
LAM0 = LAM_I0 + LAM_E0

R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0020, 0.0150, -0.045, 0.030
R_E_MU, R_E_SD, R_E_LO, R_E_HI = +0.0205, 0.0200, -0.030, +0.062
R_INF_MU, R_INF_SD = 0.0040, 0.0130          # damping target for the extension
TAU_LO, TAU_HI = 8.0, 24.0                   # faster relaxation of a 6-day-old surge

P_CHANGE = 0.56                              # unconditional P(change point in window)
BRANCH = [("consolidation", 0.24, -0.024, -0.024),
          ("nk_escalation", 0.22, +0.008, +0.032),
          ("ituri_rebound", 0.10, +0.022, +0.004)]
CP_MAX = 21.0

CAP_MED, CAP_LOGSD = 250.0, 0.34             # soft ceiling on reported confirmations/day

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.466, 0.055, 0.330, 0.660
CFR_DRIFT = 0.004                            # per horizon; rising North Kivu share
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
    and a soft ceiling.  Returns (daily flow list, lambda(t) series)."""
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
        mu_now = LAM0
        mu_h = W_SAME * lam_at(flow, nd) + (1.0 - W_SAME) * lam_at(flow, nd - 7)
        gbar_d_all[hi_].append((mu_h / mu_now) ** (7.0 / nd))
        prev_day = nd

TOL = math.log(1.07)


def classify(gbar, g_now):
    """Regime by the NET change of the weekly growth factor at the endpoint of
    +k against now (endpoint, not the extreme touched)."""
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
    med_new_c.append(round(q(draws[("cases", "new")][hi_], 0.5)))
    med_new_d.append(round(q(draws[("deaths", "new")][hi_], 0.5)))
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
        asc = [round(lo90), round(lo50), med, round(hi50), round(hi90)]
        if typ == "cumulative":                       # cumulative >= anchor
            floor = DRC_C0 if metric == "cases" else DRC_D0
            asc = [max(v, floor) for v in asc]
        asc = [max(v, 0) for v in asc]
        asc[0] = min(asc[0], asc[1]); asc[1] = min(asc[1], asc[2])
        asc[3] = max(asc[3], asc[2]); asc[4] = max(asc[4], asc[3])
        num_rows.append([FCAST_DATE, ANCHOR_DATE, nd, "DRC", metric, typ,
                         hlab, hdate] + order(asc))

# ---- Uganda: re-introduction watch (its numbers forecast IS its import hazard)
UG_HAZ = 0.04845          # weekly; Laplace on the silent period x current intensity
UG_P = [1 - (1 - UG_HAZ) ** (nd / 7.0) for _, _, nd in HORIZONS]
UG_CLUSTER = {1: 0.55, 2: 0.22, 3: 0.12, 5: 0.08, 9: 0.03}
UG_CFR = 0.30
print("\nUganda cumulative P(>=1 new confirmed case):", [f"{p:.4f}" for p in UG_P])
p_ge2 = sum(w for k, w in UG_CLUSTER.items() if k >= 2)
p_death = sum(w * (1 - (1 - UG_CFR) ** k) for k, w in UG_CLUSTER.items())
print(f"  P(cluster>=2)={p_ge2:.3f}  P(>=1 death | importation)={p_death:.3f}")
for hi_, (hlab, hdate, nd) in enumerate(HORIZONS):
    p = UG_P[hi_]
    hi90_new_c = 1 if p >= 0.05 else 0
    add2 = 1 if p * p_ge2 >= 0.05 else 0
    hi90_cum_c = UG_C0 + hi90_new_c + add2
    hi50_cum_c = UG_C0 + (1 if p >= 0.25 else 0)
    # deaths: the strict 95th percentile is 0 at every horizon (p*p_death < 0.05);
    # floored at 1 so a rare event is not stated as impossible, and flagged in
    # the reasoning file rather than collapsed to zero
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
print("=" * 78)
print("3.2 TURNING POINTS")
print("=" * 78)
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
    print(f"  cases  {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f}  "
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
    raw = [x * S_LAG[hi_] for x in raw]               # lag attenuation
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
    print(f"  deaths {HORIZONS[hi_][0]}  continued {ct:.2f}  reaccel {ra:.2f}  "
          f"plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f}  "
          f"(<= cases {tp_case_any[hi_]:.2f})")
    for ev, val in (("continued_trend", ct), ("any_substantial_change", any_),
                    ("plateau", pl), ("peak_decline", pd), ("reacceleration", ra)):
        tp_rows.append([FCAST_DATE, ANCHOR_DATE, HORIZONS[hi_][2], "DRC", "deaths",
                        ev, HORIZONS[hi_][0], HORIZONS[hi_][1], f"{val:.2f}"])

# ---- Uganda turning points: defined off a zero baseline, outbreak declared over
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
        print(f"  Uganda {metric:<6} {HORIZONS[hi_][0]}  continued {ct:.2f}  "
              f"reaccel {ra:.2f}  plateau {pl:.2f}  peak_decline {pd:.2f}   any {any_:.2f}")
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
    DERIVED from the numbers path (not chosen)."""
    def I(t):
        return (math.exp(r * t) - 1.0) / r if abs(r) > 1e-9 else t
    tot = I(29)
    return [I(nd) / tot for _, _, nd in HORIZONS]


F_DERIVED = hazard_profile(R_BLEND)
F_FAST = [0.300, 0.545, 0.775, 1.000]
F_SLOW = [0.215, 0.445, 0.710, 1.000]
# Uganda alone uses the exact constant-hazard profile, so that
# 1-(1-p4)^(nd/29) == 1-(1-UG_HAZ)^(nd/7) identically (see reasoning 4.5)
F_CONST = [nd / 29.0 for _, _, nd in HORIZONS]
print(f"  derived profile   {[f'{x:.3f}' for x in F_DERIVED]}   "
      f"(elapsed time alone {[f'{nd/29:.3f}' for _,_,nd in HORIZONS]})")
print(f"  F_fast {F_FAST}   F_slow {F_SLOW}   F_const {[round(x,3) for x in F_CONST]}")

TAU_LOCAL = [0.24, 0.45, 0.62, 0.75]

NEIGH = [
    # name,                        p_imported(+4), c_i,  profile
    ("Uganda",                     0.186, 0.30, "const"),
    ("South Sudan",                0.146, 0.38, "slow"),
    ("Rwanda",                     0.098, 0.20, "fast"),
    ("Central African Republic",   0.064, 0.36, "slow"),
    ("Republic of the Congo",      0.034, 0.28, "fast"),
    ("Burundi",                    0.026, 0.26, "slow"),
    ("Kenya",                      0.025, 0.16, "fast"),
    ("Tanzania",                   0.019, 0.20, "fast"),
    ("Zambia",                     0.007, 0.22, "fast"),
    ("Angola",                     0.006, 0.24, "fast"),
]
SRC = "DRC"
PROF = {"fast": F_FAST, "slow": F_SLOW, "const": F_CONST}

sp_rows, imp_by_h, loc_by_h = [], [[] for _ in HORIZONS], [[] for _ in HORIZONS]
for name, p4, c_i, prof in NEIGH:
    F = PROF[prof]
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
print(f"  Uganda imported row  {[f'{p:.4f}' for p in imp_by_h[0][:1]]} ... "
      f"full curve {[f'{imp_by_h[h][0]:.4f}' for h in range(4)]}")
print(f"  Uganda numbers hazard{'':>1} {[f'{p:.4f}' for p in UG_P]}   "
      f"-> identical by construction")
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
print(f"  P(any of the nine non-Uganda neighbours, +4) = {1-pn:.3f}   "
      f"(Laplace benchmark 0.297 at frontier x2.03, 0.335 at x2.35)")

# ========================================================= 3.4  UNDERREPORTING
print()
print("=" * 78)
print("3.4 UNDERREPORTING (present-state nowcast)")
print("=" * 78)
#                       median  lo50   hi50   lo90   hi90     (reporting_rate)
RR = {("DRC", "cases"):     (0.570, 0.495, 0.643, 0.392, 0.735),
      ("DRC", "deaths"):    (0.615, 0.540, 0.688, 0.436, 0.780),
      ("Uganda", "cases"):  (0.540, 0.437, 0.628, 0.308, 0.728),
      ("Uganda", "deaths"): (0.580, 0.477, 0.672, 0.330, 0.768)}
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
      f"{DRC_D0/DRC_C0*RR[('DRC','cases')][0]/RR[('DRC','deaths')][0]:.4f}  "
      f"(BDBV band 0.400-0.548)")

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
        rho_asc = [rq[3], rq[1], rq[0], rq[2], rq[4]]      # ascending reporting rate
        rho_q = [rho_asc[4], rho_asc[3], rho_asc[2],
                 rho_asc[1], rho_asc[0]]                  # ascending in "unreported-ness"
        phi = DAYCOUNT * PHI_ONYR[(ctry, metric)]
        rho_med = rq[0]
        recov = (1.0 - phi) * rho_med
        shape = [w * recov for w in SHAPE_W[(ctry, metric)]]
        assert abs(sum(shape) - recov) < 1e-9
        perm_q = [min(1.0 - rho_q[i], CAP_FRAC) for i in range(5)]
        # The 0.940 ceiling is imposed on the SHARED SCALE, not on
        # unreported_this_week alone: capping the total while leaving its
        # components uncapped broke u0 = sum(late) + still_+4 at Uganda's 95th
        # percentile (found by validate_2026-09-08.py).  Capping s_q keeps all
        # three quantities built from one number, so the identities hold
        # exactly at all five quantiles.
        s_q = []
        for i in range(5):
            s = MQ[i] * rho_q[i] / rho_med
            if recov > 0:
                s = min(s, (CAP_FRAC - perm_q[i]) / recov)
            s_q.append(max(s, 0.0))
        u0 = sorted(perm_q[i] + recov * s_q[i] for i in range(5))
        rows = [("unreported_this_week", 0, CURRENT_WEEK_ENDING, u0)]
        for k in range(4):
            late = sorted(shape[k] * s_q[i] for i in range(5))
            rows.append(("late_report_fraction", k + 1, LR_HORIZ[k][1], late))
        for k in range(4):
            still = sorted(max(perm_q[i] + s_q[i] * (recov - sum(shape[:k + 1])), 0.0)
                           for i in range(5))
            rows.append(("still_unreported_fraction", k + 1, LR_HORIZ[k][1], still))
        for qty, h, hwe, asc in rows:
            hlab = "0" if h == 0 else f"+{h}"
            fu_rows.append([FCAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, ctry, metric, qty,
                            hlab, hwe] + [f"{v:.3f}" for v in order(asc)])
        print(f"  {ctry:<7} {metric:<6} phi={phi:.4f} rho={rho_med:.3f}  "
              f"u0={u0[2]:.3f}  recoverable={recov:.4f}  "
              f"shape={[round(x,4) for x in shape]}  "
              f"still+4={perm_q[2] + (recov - sum(shape)):.3f}  perm={1-rho_med:.3f}")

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
print("=" * 78)
print("WRITING")
print("=" * 78)
write("numbers", num_rows)
write("turning_points", tp_rows)
write("spread", sp_rows)
write("underreporting", ur_rows)
write("future_underreporting", fu_rows)

# ---------------------------------------------------- benchmark placement
print()
print("=" * 78)
print("BENCHMARK PLACEMENT of the +4 cumulative case distribution")
print("=" * 78)
import bisect
xs4 = sorted(draws[("cases", "cum")][3])


def pct(v):
    return bisect.bisect_left(xs4, v) / len(xs4)


for lab, val in (
        ("flat 7-increment baseline (80.43/d)", DRC_C0 + 80.43 * 29),
        ("flat 6-day organic (84.0/d)", DRC_C0 + 84.0 * 29),
        ("13-day component blend r=+0.0037", DRC_C0 + 84.0 * (math.exp(0.0037 * 29) - 1) / 0.0037),
        ("14-day fit r=+0.0191", DRC_C0 + 84.0 * (math.exp(0.0191 * 29) - 1) / 0.0191),
        ("21-day fit r=+0.0017", DRC_C0 + 84.0 * (math.exp(0.0017 * 29) - 1) / 0.0017),
        ("28-day fit r=-0.0049", DRC_C0 + 84.0 * (1 - math.exp(-0.0049 * 29)) / 0.0049),
        ("medRxiv ensemble w=0.85 on baseline",
         0.85 * (DRC_C0 + 80.43 * 29) + 0.15 * (DRC_C0 + 84.0 * (math.exp(0.0191 * 29) - 1) / 0.0191)),
        ("this run median", cum_c_med[3])):
    print(f"  {lab:<40} {val:8.0f}   percentile {pct(val):6.1%}")
print(f"  90% band +4 cumulative cases: {q(xs4,0.05):.0f} - {q(xs4,0.95):.0f}")
xs4d = sorted(draws[("deaths", "cum")][3])
print(f"  90% band +4 cumulative deaths: {q(xs4d,0.05):.0f} - {q(xs4d,0.95):.0f}")
for lab, v in (("flat death baseline 37.71/d", DRC_D0 + 37.71 * 29 * RETRO_D),
               ("21-day death fit r=-0.0142",
                DRC_D0 + 37.5 * (1 - math.exp(-0.0142 * 29)) / 0.0142)):
    print(f"  {lab:<40} {v:8.0f}   percentile "
          f"{bisect.bisect_left(xs4d, v)/len(xs4d):6.1%}")
print("\nmodel complete")
