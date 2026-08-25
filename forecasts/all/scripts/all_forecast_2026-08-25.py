#!/usr/bin/env python3
"""
Combined five-deliverable forecast set for the 2026 Bundibugyo virus disease
outbreak (DR Congo; Uganda as a post-declaration re-introduction watch).

forecast_date 2026-08-25 · anchor_date 2026-08-22 · current_week_ending 2026-08-23

Writes, all under forecasts/all/ :
    numbers/2026-08-25_full.csv
    turning_points/2026-08-25_full.csv
    spread/2026-08-25_full.csv
    underreporting/2026-08-25_full.csv
    future_underreporting/2026-08-25_full.csv

Every outbreak figure traces to the repository (see
forecasts/all/scripts/diagnostics_2026-08-25.py for the data repairs and the
growth diagnostics, and forecasts/all/reasoning/2026-08-25_all-forecast-full.md
for the full source list). Method parameters taken from the literature are
cited in the reasoning file.

Deterministic: seed 20260825, 200 000 Monte-Carlo draws.
"""
import csv, math, os, random, statistics as st
import datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = os.path.join(ROOT, "forecasts", "all")
SEED = 20260825
NDRAW = 200_000
D = dt.date.fromisoformat

# ============================================================== shared frame ==
FORECAST_DATE = "2026-08-25"
ANCHOR_DATE = "2026-08-22"
CURRENT_WEEK_ENDING = "2026-08-23"
HORIZONS = [("+1", 8, "2026-08-30"), ("+2", 15, "2026-09-06"),
            ("+3", 22, "2026-09-13"), ("+4", 29, "2026-09-20")]
WINDOW_DAYS = [8, 7, 7, 7]                       # length of each weekly-new window

ANCHOR = {"DRC": {"cases": 5514, "deaths": 2642},
          "Uganda": {"cases": 20, "deaths": 2}}
COUNTRIES = ["DRC", "Uganda"]

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Central African Republic",
              "Republic of the Congo", "Burundi", "Kenya", "Tanzania",
              "Zambia", "Angola"]
SOURCE_COUNTRIES = "DRC"

# ---------------------------------------------------------- epi parameters ---
GT_MEAN, GT_SD = 15.3, 9.3                       # WHO Ebola Response Team, NEJM 2014
GT_SHAPE = (GT_MEAN / GT_SD) ** 2                # = 2.7069

def rt_from_r(r):
    """Wallinga & Lipsitch 2007 gamma-generation-interval corollary."""
    b = 1.0 + r * GT_MEAN / GT_SHAPE
    return b ** GT_SHAPE if b > 0 else 0.0

# --------------------------------------------- two-component latent model ----
LAM_I0 = 58.3        # Ituri, INSP provincial confirmations 17-22 Aug, 350/6
LAM_E0 = 24.0        # extension provinces 141/6 = 23.5, +0.5 for Tshopo/Bas-Uele silence
R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.014, 0.019, -0.058, 0.035
R_E_MU, R_E_SD, R_E_LO, R_E_HI = 0.014, 0.020, -0.030, 0.060
RINF_MU, RINF_SD = 0.004, 0.012
TAU_LO, TAU_HI = 14.0, 40.0

P_CHANGE = 0.60
BR_CONSOLIDATION, BR_ESCALATION, BR_ITURI_REBOUND = 0.27, 0.23, 0.10
CP_CONSOLIDATION = -0.022          # added to BOTH component rates
CP_ESC_EXT, CP_ESC_ITURI = 0.026, 0.016
CP_REBOUND_ITURI = 0.022

CAP_MED, CAP_LOGSD = 245.0, 0.34   # soft ceiling on reported confirmations/day

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.524, 0.055, 0.360, 0.680
CFR_DRIFT = 0.002                  # per horizon (extension share rises; NK marginal CFR high)
SAME_SWAB_W = 0.58                 # community-death share of confirmed deaths, 16-22 Aug

RETRO_MULT_C, RETRO_MULT_K = 1.010, 1.020
LUMP_P_C, LUMP_P_K = 0.18, 0.22
LUMP_LO, LUMP_HI = 0.008, 0.075
NB_K_C, NB_K_K = 30.0, 22.0
IMMATURITY = [0.000, 0.030, 0.065, 0.110]

# ------------------------------------------------------------- Uganda watch --
UG_HAZARD_WK = 0.058
UG_CLUSTER = [(1, 0.55), (2, 0.22), (3, 0.12), (5, 0.08), (9, 0.03)]
UG_CFR = 0.30

# ------------------------------------------------------------- 3.4 / 3.5 -----
REPORTING = {  # (median, lo50, hi50, lo90, hi90) of reporting_rate = reported/true
    ("DRC", "cases"):     (0.585, 0.513, 0.657, 0.412, 0.748),
    ("DRC", "deaths"):    (0.650, 0.579, 0.721, 0.477, 0.812),
    ("Uganda", "cases"):  (0.555, 0.455, 0.640, 0.325, 0.740),
    ("Uganda", "deaths"): (0.610, 0.510, 0.700, 0.360, 0.795),
}
PHI_DAYS = 6.0 / 7.0            # anchor 22 Aug covers 6 of the 7 days of w/e 23 Aug
PHI_ONYR = {("DRC", "cases"): 0.905, ("DRC", "deaths"): 0.860,
            ("Uganda", "cases"): 0.780, ("Uganda", "deaths"): 0.800}
BACKFILL_SHAPE = {("DRC", "cases"):     [0.700, 0.175, 0.078, 0.047],
                  ("DRC", "deaths"):    [0.680, 0.182, 0.086, 0.052],
                  ("Uganda", "cases"):  [0.413, 0.288, 0.180, 0.119],
                  ("Uganda", "deaths"): [0.413, 0.288, 0.183, 0.116]}
DELAY_F50 = (0.62, 1.45)        # multiplicative uncertainty on each late-report increment
DELAY_F90 = (0.32, 2.30)

# ===================================================================== utils ==
def tnorm(rng, mu, sd, lo, hi):
    for _ in range(50):
        x = rng.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(rng.gauss(mu, sd), lo), hi)

def nbinom(rng, mean, k):
    """Negative binomial via gamma-Poisson; returns a non-negative integer."""
    if mean <= 0:
        return 0
    shape = k
    scale = mean / k
    lam = rng.gammavariate(shape, scale)
    # Poisson (normal approximation above 30 for speed, exact below)
    if lam < 30:
        L, p, n = math.exp(-lam), 1.0, 0
        while True:
            p *= rng.random()
            if p <= L:
                return n
            n += 1
            if n > 400:
                return n
    v = rng.gauss(lam, math.sqrt(lam))
    return max(0, int(round(v)))

def q(sorted_vals, p):
    n = len(sorted_vals)
    if n == 1:
        return sorted_vals[0]
    i = p * (n - 1)
    lo = int(math.floor(i)); hi = min(lo + 1, n - 1)
    f = i - lo
    return sorted_vals[lo] * (1 - f) + sorted_vals[hi] * f

def qs(vals):
    v = sorted(vals)
    return (q(v, .5), q(v, .25), q(v, .75), q(v, .05), q(v, .95))

def order_ok(m, l5, h5, l9, h9, tol=1e-9):
    return l9 <= l5 + tol and l5 <= m + tol and m <= h5 + tol and h5 <= h9 + tol

# ============================================== latent-path simulation ========
def simulate(rng):
    """One draw. Returns dict with latent weekly integrals and regime metadata."""
    r_i = tnorm(rng, R_I_MU, R_I_SD, R_I_LO, R_I_HI)
    r_e = tnorm(rng, R_E_MU, R_E_SD, R_E_LO, R_E_HI)
    r_inf = rng.gauss(RINF_MU, RINF_SD)
    tau = rng.uniform(TAU_LO, TAU_HI)
    cap = math.exp(math.log(CAP_MED) + rng.gauss(0, CAP_LOGSD))

    # regime change inside the window
    u = rng.random()
    d_i = d_e = 0.0
    t_cp = 1e9
    if u < P_CHANGE:
        t_cp = rng.uniform(0.5, 25.0)
        v = rng.random() * P_CHANGE
        if v < BR_CONSOLIDATION:
            d_i = d_e = CP_CONSOLIDATION
        elif v < BR_CONSOLIDATION + BR_ESCALATION:
            d_i, d_e = CP_ESC_ITURI, CP_ESC_EXT
        elif v < BR_CONSOLIDATION + BR_ESCALATION + BR_ITURI_REBOUND:
            d_i = CP_REBOUND_ITURI

    def lam_parts(t, pre_only=False):
        """Latent daily reported-confirmation rate at day t from the anchor."""
        shift_i = d_i if (t >= t_cp and not pre_only) else 0.0
        shift_e = d_e if (t >= t_cp and not pre_only) else 0.0
        # Ituri: constant rate (+ any post-change-point shift)
        li = LAM_I0 * math.exp((r_i + shift_i) * t)
        # extension: growth damped toward r_inf with timescale tau
        if t >= 0:
            integ = r_inf * t + (r_e - r_inf) * tau * (1 - math.exp(-t / tau))
        else:
            integ = r_e * t          # backward extension at the observed rate
        if t >= t_cp and not pre_only:
            integ += shift_e * (t - t_cp)
        le = LAM_E0 * math.exp(integ)
        return li, le

    def lam(t, pre_only=False):
        li, le = lam_parts(t, pre_only)
        raw = li + le
        return raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0)

    # weekly integrals of the latent case flow and of the lagged death flow
    weekly_cases, weekly_deaths_flow = [], []
    t = 0
    for w, nd in enumerate(WINDOW_DAYS):
        ic = 0.0; ik = 0.0
        for _ in range(nd):
            t += 1
            tc = t - 0.5
            ic += lam(tc)
            ik += SAME_SWAB_W * lam(tc) + (1 - SAME_SWAB_W) * lam(tc - 7.0)
        weekly_cases.append(ic)
        weekly_deaths_flow.append(ik)

    # regime descriptors (latent, noise-free) for the turning-point deliverable
    li0, le0 = lam_parts(0.0, pre_only=True)
    r_pre = (li0 * r_i + le0 * r_e) / (li0 + le0)
    g_now = math.exp(7.0 * r_pre)
    g_case, g_death = [], []
    for (_, dfa, _) in HORIZONS:
        gk = (lam(float(dfa)) / lam(0.0)) ** (7.0 / dfa)
        g_case.append(gk)
        mu_h = SAME_SWAB_W * lam(float(dfa)) + (1 - SAME_SWAB_W) * lam(dfa - 7.0)
        mu_0 = SAME_SWAB_W * lam(0.0) + (1 - SAME_SWAB_W) * lam(-7.0)
        g_death.append((mu_h / mu_0) ** (7.0 / dfa))

    cfr = tnorm(rng, CFR_MU, CFR_SD, CFR_LO, CFR_HI)
    return weekly_cases, weekly_deaths_flow, cfr, g_now, g_case, g_death

def observe(rng, weekly_cases, weekly_flow, cfr):
    """Latent -> reported weekly-new cases and deaths for one draw."""
    new_c, new_k = [], []
    cum_c, cum_k = ANCHOR["DRC"]["cases"], ANCHOR["DRC"]["deaths"]
    for w in range(4):
        mc = weekly_cases[w] * RETRO_MULT_C
        mk = weekly_flow[w] * (cfr + CFR_DRIFT * (w + 1)) * RETRO_MULT_K
        s = IMMATURITY[w]
        if s > 0:
            mc *= math.exp(rng.gauss(0, s) - s * s / 2)
            mk *= math.exp(rng.gauss(0, s) - s * s / 2)
        c = nbinom(rng, mc, NB_K_C)
        k = nbinom(rng, mk, NB_K_K)
        if rng.random() < LUMP_P_C:
            c += int(round(cum_c * rng.uniform(LUMP_LO, LUMP_HI)))
        if rng.random() < LUMP_P_K:
            k += int(round(cum_k * rng.uniform(LUMP_LO, LUMP_HI)))
        cum_c += c; cum_k += k
        new_c.append(c); new_k.append(k)
    return new_c, new_k

# ------------------------------------------------------ regime classification
TOL = math.log(1.07)      # a >7%/week change in net growth is a change of regime
                          # (same tolerance as the four prior runs of this series)
UP_THR, DOWN_THR = 1.03, 0.97

def classify(g_now, g_k):
    if abs(math.log(g_k / g_now)) <= TOL:
        return "continued_trend"
    if g_k > g_now:
        return "reacceleration" if g_k >= UP_THR else "plateau"
    return "peak_decline" if g_k <= DOWN_THR else "plateau"

# ================================================================= main run ===
def main():
    rng = random.Random(SEED)
    new_c = [[] for _ in range(4)]; new_k = [[] for _ in range(4)]
    cum_c = [[] for _ in range(4)]; cum_k = [[] for _ in range(4)]
    reg_c = [dict.fromkeys(("continued_trend", "reacceleration", "plateau", "peak_decline"), 0)
             for _ in range(4)]
    reg_k = [dict.fromkeys(("continued_trend", "reacceleration", "plateau", "peak_decline"), 0)
             for _ in range(4)]
    marg_cfr = [[] for _ in range(4)]
    rt_now = []

    for _ in range(NDRAW):
        wc, wf, cfr, g_now, gc, gk = simulate(rng)
        rt_now.append(g_now)
        nc, nk = observe(rng, wc, wf, cfr)
        cc, kk = ANCHOR["DRC"]["cases"], ANCHOR["DRC"]["deaths"]
        for w in range(4):
            cc += nc[w]; kk += nk[w]
            new_c[w].append(nc[w]); new_k[w].append(nk[w])
            cum_c[w].append(cc); cum_k[w].append(kk)
            if nc[w] > 0:
                marg_cfr[w].append(nk[w] / nc[w])
            reg_c[w][classify(g_now, gc[w])] += 1
            reg_k[w][classify(g_now, gk[w])] += 1

    # ---------------------------------------------------------------- 3.1 -----
    rows_numbers = []
    med_new_c = [int(round(q(sorted(new_c[w]), .5))) for w in range(4)]
    med_new_k = [int(round(q(sorted(new_k[w]), .5))) for w in range(4)]
    run_c, run_k = ANCHOR["DRC"]["cases"], ANCHOR["DRC"]["deaths"]
    med_cum_c, med_cum_k = [], []
    for w in range(4):
        run_c += med_new_c[w]; run_k += med_new_k[w]
        med_cum_c.append(run_c); med_cum_k.append(run_k)

    def add(country, metric, typ, w, med, l5, h5, l9, h9, floor=None):
        vals = [med, l5, h5, l9, h9]
        vals = [int(round(v)) for v in vals]
        if floor is not None:
            vals = [max(v, floor) for v in vals]
        m, a, b, c, d = vals
        c = min(c, a, m); a = min(a, m); b = max(b, m); d = max(d, b)
        h, dfa, hd = HORIZONS[w]
        rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, dfa, country, metric, typ,
                             h, hd, m, a, b, c, d])

    for w in range(4):
        _, l5, h5, l9, h9 = qs(new_c[w])
        add("DRC", "cases", "new", w, med_new_c[w], l5, h5, l9, h9, floor=0)
        _, l5, h5, l9, h9 = qs(new_k[w])
        add("DRC", "deaths", "new", w, med_new_k[w], l5, h5, l9, h9, floor=0)
        _, l5, h5, l9, h9 = qs(cum_c[w])
        add("DRC", "cases", "cumulative", w, med_cum_c[w], l5, h5, l9, h9,
            floor=ANCHOR["DRC"]["cases"])
        _, l5, h5, l9, h9 = qs(cum_k[w])
        add("DRC", "deaths", "cumulative", w, med_cum_k[w], l5, h5, l9, h9,
            floor=ANCHOR["DRC"]["deaths"])

    # ------------------------------------------------------------ Uganda ------
    ug_p = [1 - math.exp(-UG_HAZARD_WK * dfa / 7.0) for (_, dfa, _) in HORIZONS]
    rng2 = random.Random(SEED + 7)
    ug_new_c = [[] for _ in range(4)]; ug_new_k = [[] for _ in range(4)]
    ug_cum_c = [[] for _ in range(4)]; ug_cum_k = [[] for _ in range(4)]
    for _ in range(NDRAW):
        cc, kk = ANCHOR["Uganda"]["cases"], ANCHOR["Uganda"]["deaths"]
        for w in range(4):
            pw = 1 - math.exp(-UG_HAZARD_WK * WINDOW_DAYS[w] / 7.0)
            n = 0
            if rng2.random() < pw:
                u = rng2.random(); acc = 0
                for size, pr in UG_CLUSTER:
                    acc += pr
                    if u <= acc:
                        n = size; break
                else:
                    n = 1
            dd = sum(1 for _ in range(n) if rng2.random() < UG_CFR)
            cc += n; kk += dd
            ug_new_c[w].append(n); ug_new_k[w].append(dd)
            ug_cum_c[w].append(cc); ug_cum_k[w].append(kk)

    ug_med_new_c = [int(round(q(sorted(ug_new_c[w]), .5))) for w in range(4)]
    ug_med_new_k = [int(round(q(sorted(ug_new_k[w]), .5))) for w in range(4)]
    r1, r2 = ANCHOR["Uganda"]["cases"], ANCHOR["Uganda"]["deaths"]
    ug_med_cum_c, ug_med_cum_k = [], []
    for w in range(4):
        r1 += ug_med_new_c[w]; r2 += ug_med_new_k[w]
        ug_med_cum_c.append(r1); ug_med_cum_k.append(r2)

    for w in range(4):
        _, l5, h5, l9, h9 = qs(ug_new_c[w])
        add("Uganda", "cases", "new", w, ug_med_new_c[w], l5, h5, max(l9, 0), max(h9, 1), floor=0)
        _, l5, h5, l9, h9 = qs(ug_new_k[w])
        # documented deviation: hi90 floored at 1 so the row is not degenerate
        add("Uganda", "deaths", "new", w, ug_med_new_k[w], l5, h5, max(l9, 0), max(h9, 1), floor=0)
        _, l5, h5, l9, h9 = qs(ug_cum_c[w])
        add("Uganda", "cases", "cumulative", w, ug_med_cum_c[w], l5, h5, l9,
            max(h9, ANCHOR["Uganda"]["cases"] + 1), floor=ANCHOR["Uganda"]["cases"])
        _, l5, h5, l9, h9 = qs(ug_cum_k[w])
        add("Uganda", "deaths", "cumulative", w, ug_med_cum_k[w], l5, h5, l9,
            max(h9, ANCHOR["Uganda"]["deaths"] + 1), floor=ANCHOR["Uganda"]["deaths"])

    # ---------------------------------------------------------------- 3.2 -----
    rows_tp = []

    def emit_tp(country, metric, w, probs):
        h, dfa, hd = HORIZONS[w]
        anyc = round(probs["reacceleration"] + probs["plateau"] + probs["peak_decline"], 2)
        cont = round(1.0 - anyc, 2)
        for ev, p in (("continued_trend", cont), ("any_substantial_change", anyc),
                      ("plateau", probs["plateau"]), ("peak_decline", probs["peak_decline"]),
                      ("reacceleration", probs["reacceleration"])):
            rows_tp.append([FORECAST_DATE, ANCHOR_DATE, dfa, country, metric, ev,
                            h, hd, f"{p:.2f}"])

    def norm2dp(d, floor=0.01):
        """Round the three change regimes to 2 dp keeping them interior."""
        out = {k: max(floor, round(v, 2)) for k, v in d.items()}
        return out

    # lag attenuation for the death series (serial interval + post-mortem swab)
    S_LAG = [0.62, 0.78, 0.88, 0.94]
    drc_case_probs, drc_death_probs = [], []
    for w in range(4):
        tot = sum(reg_c[w].values())
        pc = {k: v / tot for k, v in reg_c[w].items()}
        pc = norm2dp({k: pc[k] for k in ("reacceleration", "plateau", "peak_decline")})
        drc_case_probs.append(pc)
        tot = sum(reg_k[w].values())
        pk = {k: v / tot for k, v in reg_k[w].items()}
        pk = {k: pk[k] * S_LAG[w] for k in ("reacceleration", "plateau", "peak_decline")}
        a_c = sum(pc.values())
        a_k = sum(pk.values())
        if a_k > 0.95 * a_c:
            sc = 0.95 * a_c / a_k
            pk = {k: v * sc for k, v in pk.items()}
        pk = norm2dp(pk)
        # re-check after rounding
        for _ in range(20):
            if sum(pk.values()) <= sum(pc.values()) - 0.005:
                break
            big = max(pk, key=lambda k: pk[k])
            if pk[big] <= 0.01:
                break
            pk[big] = round(pk[big] - 0.01, 2)
        drc_death_probs.append(pk)
        emit_tp("DRC", "cases", w, pc)
        emit_tp("DRC", "deaths", w, pk)

    # Uganda: zero baseline, outbreak closed 2026-07-28
    UG_CARRY = 0.35
    ug_case_any, ug_death_any = [], []
    for w in range(4):
        dfa = HORIZONS[w][1]
        p_any = ug_p[w]
        # probability of confirmed incidence IN the endpoint week
        p_end = 1 - math.exp(-UG_HAZARD_WK * 7.0 / 7.0)
        p_end = p_end + UG_CARRY * (1 - math.exp(-UG_HAZARD_WK * max(dfa - 7, 0) / 7.0)) * 0.5
        p_end = min(p_end, p_any)
        reac = round(max(0.01, p_end), 2)
        plat = round(max(0.01, p_any - p_end), 2)
        peak = 0.01
        pc = {"reacceleration": reac, "plateau": plat, "peak_decline": peak}
        emit_tp("Uganda", "cases", w, pc)
        ug_case_any.append(sum(pc.values()))
        pk = {"reacceleration": round(max(0.01, reac * 0.55), 2),
              "plateau": round(max(0.01, plat * 0.55), 2), "peak_decline": 0.01}
        while sum(pk.values()) > sum(pc.values()) - 0.005:
            big = max(pk, key=lambda k: pk[k])
            if pk[big] <= 0.01:
                break
            pk[big] = round(pk[big] - 0.01, 2)
        emit_tp("Uganda", "deaths", w, pk)
        ug_death_any.append(sum(pk.values()))

    # ---------------------------------------------------------------- 3.3 -----
    # Cumulative P(>=1 confirmed imported case) by +4, per neighbour.  Trimmed
    # from the first pass so that the nine non-Uganda neighbours sit ~10% above
    # the Laplace calibration benchmark of the reasoning file, not ~37% above.
    P4 = {"Uganda": 0.214, "South Sudan": 0.176, "Rwanda": 0.098,
          "Central African Republic": 0.072, "Republic of the Congo": 0.041,
          "Burundi": 0.033, "Kenya": 0.030, "Tanzania": 0.023,
          "Zambia": 0.010, "Angola": 0.008}
    C_LOCAL = {"Uganda": 0.30, "South Sudan": 0.38, "Rwanda": 0.20,
               "Central African Republic": 0.36, "Republic of the Congo": 0.28,
               "Burundi": 0.26, "Kenya": 0.16, "Tanzania": 0.20,
               "Zambia": 0.22, "Angola": 0.24}
    F_FAST = [0.27, 0.51, 0.75, 1.00]
    F_SLOW = [0.22, 0.45, 0.72, 1.00]
    SLOW = {"South Sudan", "Central African Republic", "Republic of the Congo",
            "Burundi", "Angola"}
    TAU_LOCAL = [0.22, 0.43, 0.61, 0.74]

    rows_spread = []
    imported = {}; local = {}
    for nb in NEIGHBOURS:
        F = F_SLOW if nb in SLOW else F_FAST
        p4 = P4[nb]
        imported[nb] = [max(0.001, round(1 - (1 - p4) ** F[w], 3)) for w in range(4)]
        local[nb] = [max(0.001, round(imported[nb][w] * C_LOCAL[nb] * TAU_LOCAL[w], 3))
                     for w in range(4)]
        # enforce monotone + local <= imported after rounding
        for w in range(1, 4):
            imported[nb][w] = max(imported[nb][w], imported[nb][w - 1])
            local[nb][w] = max(local[nb][w], local[nb][w - 1])
        for w in range(4):
            local[nb][w] = min(local[nb][w], imported[nb][w])

    any_imp, any_loc = [], []
    for w in range(4):
        pi = 1.0; pl = 1.0
        for nb in NEIGHBOURS:
            pi *= (1 - imported[nb][w]); pl *= (1 - local[nb][w])
        any_imp.append(round(1 - pi, 3)); any_loc.append(round(1 - pl, 3))
    for w in range(1, 4):
        any_imp[w] = max(any_imp[w], any_imp[w - 1])
        any_loc[w] = max(any_loc[w], any_loc[w - 1])
    for w in range(4):
        any_loc[w] = min(any_loc[w], any_imp[w])

    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            src = imported if ev == "imported_case" else local
            for w in range(4):
                h, dfa, hd = HORIZONS[w]
                p = (any_imp[w] if ev == "imported_case" else any_loc[w]) \
                    if nb == "ANY_NEIGHBOUR" else src[nb][w]
                rows_spread.append([FORECAST_DATE, ANCHOR_DATE, dfa, SOURCE_COUNTRIES,
                                    nb, ev, h, hd, f"{p:.3f}"])

    # ---------------------------------------------------------------- 3.4 -----
    rows_ur = []
    for c in COUNTRIES:
        for m in ("cases", "deaths"):
            med, l5, h5, l9, h9 = REPORTING[(c, m)]
            rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, m, "reporting_rate",
                            f"{med:.3f}", f"{l5:.3f}", f"{h5:.3f}", f"{l9:.3f}", f"{h9:.3f}"])
            rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, m, "underreporting_rate",
                            f"{1-med:.3f}", f"{1-h5:.3f}", f"{1-l5:.3f}",
                            f"{1-h9:.3f}", f"{1-l9:.3f}"])
            rows_ur.append([FORECAST_DATE, ANCHOR_DATE, c, m, "underreporting_factor",
                            f"{1/med:.2f}", f"{1/h5:.2f}", f"{1/l5:.2f}",
                            f"{1/h9:.2f}", f"{1/l9:.2f}"])

    # ---------------------------------------------------------------- 3.5 -----
    rows_fu = []
    HW = ["2026-08-30", "2026-09-06", "2026-09-13", "2026-09-20"]
    for c in COUNTRIES:
        for m in ("cases", "deaths"):
            rmed, rl5, rh5, rl9, rh9 = REPORTING[(c, m)]
            phi = PHI_DAYS * PHI_ONYR[(c, m)]
            unrep = 1.0 - phi * rmed                      # median
            recov = (1.0 - phi) * rmed
            shape = BACKFILL_SHAPE[(c, m)]
            inc = [recov * s for s in shape]
            # quantiles of unreported_this_week: driven by reporting-rate spread
            u_q = [1 - phi * x for x in (rmed, rh5, rl5, rh9, rl9)]   # med, lo50, hi50, lo90, hi90
            rows_fu.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, m,
                            "unreported_this_week", "0", CURRENT_WEEK_ENDING] +
                           [f"{v:.3f}" for v in u_q])
            # late_report_fraction: median * multiplicative delay-shape uncertainty
            cum_inc = [0.0] * 5
            for w in range(4):
                v = inc[w]
                lr = (v, v * DELAY_F50[0], v * DELAY_F50[1], v * DELAY_F90[0], v * DELAY_F90[1])
                rows_fu.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, m,
                                "late_report_fraction", HORIZONS[w][0], HW[w]] +
                               [f"{x:.3f}" for x in lr])
                for j, x in enumerate(lr):
                    cum_inc[j] += x
                # still_unreported: the median satisfies the identity exactly.
                # The quantiles are ANTITHETIC: a low residual pairs a low
                # initial undercount with a FAST backfill, a high residual pairs
                # a high initial undercount with a SLOW backfill.  Every
                # quantile is floored at the matching quantile of the permanent
                # underreporting_rate - the residual can never fall below the
                # part of the shortfall that is never recovered.
                #   u_q  index: 0 med, 1 lo50, 2 hi50, 3 lo90, 4 hi90
                #   cum_inc idx: 0 med, 1 slow(x0.62), 2 fast(x1.45),
                #                3 slowest(x0.32), 4 fastest(x2.30)
                perm = (1 - rmed, 1 - rh5, 1 - rl5, 1 - rh9, 1 - rl9)
                PAIR = {0: 0, 1: 2, 2: 1, 3: 4, 4: 3}
                res = [max(u_q[j] - cum_inc[PAIR[j]], perm[j]) for j in range(5)]
                # ordering
                m0, a, b, cc2, d = res
                a = min(a, m0); b = max(b, m0); cc2 = min(cc2, a); d = max(d, b)
                rows_fu.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, c, m,
                                "still_unreported_fraction", HORIZONS[w][0], HW[w]] +
                               [f"{x:.3f}" for x in (m0, a, b, cc2, d)])

    # ================================================================ write ===
    def write(path, header, rows):
        p = os.path.join(OUT, path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        return p

    p1 = write(f"numbers/{FORECAST_DATE}_full.csv",
               ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
               rows_numbers)
    p2 = write(f"turning_points/{FORECAST_DATE}_full.csv",
               ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "event", "horizon", "horizon_date", "probability"], rows_tp)
    p3 = write(f"spread/{FORECAST_DATE}_full.csv",
               ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"],
               rows_spread)
    p4p = write(f"underreporting/{FORECAST_DATE}_full.csv",
                ["forecast_date", "anchor_date", "country", "metric", "quantity",
                 "median", "lo50", "hi50", "lo90", "hi90"], rows_ur)
    p5 = write(f"future_underreporting/{FORECAST_DATE}_full.csv",
               ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                "quantity", "horizon", "horizon_week_ending",
                "median", "lo50", "hi50", "lo90", "hi90"], rows_fu)

    # ================================================================ report ==
    print(f"anchor {ANCHOR_DATE}: DRC {ANCHOR['DRC']['cases']}/{ANCHOR['DRC']['deaths']}"
          f"  crude CFR {ANCHOR['DRC']['deaths']/ANCHOR['DRC']['cases']:.3%}")
    rt_now.sort()
    r_med = math.log(q(rt_now, .5)) / 7
    print(f"latent regime at anchor: x{q(rt_now,.5):.4f}/week  r={r_med:+.5f}/day  "
          f"Rt={rt_from_r(r_med):.3f}   [90% x{q(rt_now,.05):.3f} - x{q(rt_now,.95):.3f}]")
    print("\nDRC central path")
    print(f"{'h':>4}{'days':>6}{'new cases':>11}{'/day':>8}{'cum cases':>11}"
          f"{'new deaths':>12}{'/day':>8}{'cum deaths':>12}{'cum CFR':>9}{'marg CFR':>10}")
    for w in range(4):
        mcfr = q(sorted(marg_cfr[w]), .5)
        print(f"{HORIZONS[w][0]:>4}{WINDOW_DAYS[w]:>6}{med_new_c[w]:>11}"
              f"{med_new_c[w]/WINDOW_DAYS[w]:>8.1f}{med_cum_c[w]:>11}{med_new_k[w]:>12}"
              f"{med_new_k[w]/WINDOW_DAYS[w]:>8.1f}{med_cum_k[w]:>12}"
              f"{med_cum_k[w]/med_cum_c[w]:>9.3%}{mcfr:>10.3f}")
    print("\nDRC +4 cumulative cases 90%: "
          f"{int(round(q(sorted(cum_c[3]),.05)))} - {int(round(q(sorted(cum_c[3]),.95)))}"
          f"  (median {med_cum_c[3]})")
    for name, r in (("flat baseline 82.3/d", 0.0), ("21-day fit", 0.0053),
                    ("14-day fit", -0.0149), ("10-day fit", -0.0239),
                    ("28-day fit", 0.0043)):
        lam0 = LAM_I0 + LAM_E0
        integ = 29 * lam0 if r == 0 else lam0 * (math.exp(r * 29) - 1) / r
        val = ANCHOR["DRC"]["cases"] + integ * RETRO_MULT_C
        pct = sum(1 for x in cum_c[3] if x <= val) / len(cum_c[3])
        print(f"    benchmark {name:<22} -> {val:8.0f}  = {pct:5.1%} percentile")
    print("\nDRC turning points (cases | deaths), 2 dp")
    for w in range(4):
        pc, pk = drc_case_probs[w], drc_death_probs[w]
        print(f"  {HORIZONS[w][0]}  cases  cont={1-sum(pc.values()):.2f} "
              f"reac={pc['reacceleration']:.2f} plat={pc['plateau']:.2f} "
              f"peak={pc['peak_decline']:.2f} any={sum(pc.values()):.2f}   |   "
              f"deaths any={sum(pk.values()):.2f} "
              f"(reac={pk['reacceleration']:.2f} plat={pk['plateau']:.2f} peak={pk['peak_decline']:.2f})")
    print("\nUganda P(>=1 new confirmed case) = " +
          " / ".join(f"{p:.3f}" for p in ug_p))
    print("spillover ANY imported = " + " / ".join(f"{p:.3f}" for p in any_imp))
    print("spillover ANY local    = " + " / ".join(f"{p:.3f}" for p in any_loc))
    print(f"    bounds at +4: max_i={max(imported[n][3] for n in NEIGHBOURS):.3f} "
          f"<= ANY={any_imp[3]:.3f} <= sum={sum(imported[n][3] for n in NEIGHBOURS):.3f}")
    print("\nwritten:")
    for p in (p1, p2, p3, p4p, p5):
        print("   ", p)
    return p1, p2, p3, p4p, p5


if __name__ == "__main__":
    main()
