#!/usr/bin/env python3
"""
Combined forecast set, 2026 Bundibugyo virus disease outbreak, run of 2026-09-01.

ONE Monte-Carlo ensemble produces all five deliverables, so numbers, turning points,
spillover, underreporting and late reporting are coherent by construction rather than
by adjustment.

Outputs (forecasts/all/...):
    numbers/2026-09-01_full.csv
    turning_points/2026-09-01_full.csv
    spread/2026-09-01_full.csv
    underreporting/2026-09-01_full.csv
    future_underreporting/2026-09-01_full.csv

Outbreak figures: repository only (see diagnostics_2026-09-01.py for the full provenance
and the sixteen documented data repairs).  Methods/parameters from the literature are
cited in forecasts/all/reasoning/2026-09-01_all-forecast-full.md.
"""
import csv, math, os, random, datetime as dt

SEED = 20260901
NDRAW = 200_000
random.seed(SEED)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = os.path.join(ROOT, "forecasts", "all")

# ======================================================================================
# SHARED FRAME  (identical in every CSV that carries these columns)
# ======================================================================================
FORECAST_DATE = "2026-09-01"
ANCHOR_DATE = "2026-08-30"
CURRENT_WEEK_ENDING = "2026-08-30"      # the anchor IS a Sunday week-ending
HORIZ = [("+1", "2026-09-06", 7), ("+2", "2026-09-13", 14),
         ("+3", "2026-09-20", 21), ("+4", "2026-09-27", 28)]
SOURCE_COUNTRIES = "DRC"

DRC_C0, DRC_D0 = 6100, 2950             # INSP sitrep n0108, reporting day 30 Aug 2026
UG_C0, UG_D0 = 20, 2                    # Uganda dashboard 2026-07-28, carried to the anchor

# ======================================================================================
# LATENT EPIDEMIC MODEL  (DRC), two components, calibrated on the anchor week 24-30 Aug
# ======================================================================================
LAM_I0 = 51.6      # 361 Ituri confirmations / 7 d  (INSP sitreps n0102-n0108)
LAM_E0 = 22.4      # 155 extension confirmations / 7 d = 22.1, + 0.3/d for Tshopo & Bas-Uele
                   # whose laboratories analysed 1-12 and 1-3 samples/day in the anchor week
R_I_MU, R_I_SD, R_I_LO, R_I_HI = -0.0120, 0.0165, -0.050, 0.025
R_E_MU, R_E_SD, R_E_LO, R_E_HI = 0.0005, 0.0180, -0.040, 0.045
R_INF_MU, R_INF_SD = 0.002, 0.011
P_CHANGE = 0.59
BR_CONSOLIDATION, BR_ESCALATION, BR_ITURI_REBOUND = 0.30, 0.20, 0.09
CP_LATEST = 21.0   # regime shifts in this outbreak have arrived at roughly weekly intervals
CAP_MEDIAN, CAP_LOGSD = 235.0, 0.34

CFR_MU, CFR_SD, CFR_LO, CFR_HI = 0.516, 0.052, 0.36, 0.68
CFR_DRIFT = 0.001
SAME_SWAB = 0.633                       # community deaths / confirmed deaths, 24-30 Aug: 171/270
LAGGED = 1.0 - SAME_SWAB
PRE_ANCHOR_RATE = 80.1                  # organic cases/day in w/e 2026-08-23 (561/7)

RETRO_CASES, RETRO_DEATHS = 1.008, 1.015     # routine harmonisation add-on
NB_K_CASES, NB_K_DEATHS = 30.0, 22.0
LUMP_P_CASES, LUMP_P_DEATHS = 0.15, 0.18
LUMP_LO, LUMP_HI = 0.008, 0.070
IMMATURITY = [0.000, 0.030, 0.065, 0.115]    # extra log-sd at +1..+4

TOL = math.log(1.07)                    # regime tolerance, unchanged from the four prior runs


def tnorm(mu, sd, lo, hi):
    for _ in range(200):
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def nbinom(mean, k):
    """Negative binomial via gamma-Poisson mixture (mean, dispersion k)."""
    if mean <= 0:
        return 0
    shape = k
    scale = mean / k
    lam = random.gammavariate(shape, scale)
    # Poisson draw (normal approx above 60 for speed, exact below)
    if lam < 60:
        L, p, n = math.exp(-lam), 1.0, 0
        while True:
            p *= random.random()
            if p <= L:
                return n
            n += 1
            if n > 400:
                return n
    v = random.gauss(lam, math.sqrt(lam))
    return max(0, int(round(v)))


def cap(raw, c):
    """Soft ceiling on REPORTED confirmations from documented laboratory throughput."""
    return raw / (1.0 + (raw / c) ** 3) ** (1.0 / 3.0)


def simulate():
    """One draw. Returns weekly-new cases/deaths (4), latent weekly totals, and the
       regime diagnostics used by the turning-point classifier."""
    rI = tnorm(R_I_MU, R_I_SD, R_I_LO, R_I_HI)
    rE = tnorm(R_E_MU, R_E_SD, R_E_LO, R_E_HI)
    rinf = random.gauss(R_INF_MU, R_INF_SD)
    tau = random.uniform(14.0, 40.0)
    c = math.exp(math.log(CAP_MEDIAN) + random.gauss(0.0, CAP_LOGSD))

    # within-window regime change.  The three branch weights are UNCONDITIONAL and sum to
    # P_CHANGE; the residual 1 - P_CHANGE is "no change".
    tcp, dI, dE = 1e9, 0.0, 0.0
    u = random.random()
    if u < BR_CONSOLIDATION:
        tcp, dI, dE = random.uniform(0.5, CP_LATEST), -0.026, -0.026
    elif u < BR_CONSOLIDATION + BR_ESCALATION:
        tcp, dI, dE = random.uniform(0.5, CP_LATEST), 0.014, 0.030
    elif u < P_CHANGE:
        tcp, dI = random.uniform(0.5, CP_LATEST), 0.024

    # pre-change-point, incidence-weighted instantaneous national rate = "now"
    r_now = (LAM_I0 * rI + LAM_E0 * rE) / (LAM_I0 + LAM_E0)

    # integrate the latent path on a daily grid, plus 7 days of pre-anchor history
    lam = {}
    for t in range(-7, 29):
        if t < 0:
            lam[t] = PRE_ANCHOR_RATE
            continue
        ri = rI + (dI if t >= tcp else 0.0)
        re_ = rE + (dE if t >= tcp else 0.0)
        # damping of the extension rate toward its long-run level
        w = math.exp(-t / tau)
        re_eff = re_ * w + rinf * (1.0 - w)
        li = LAM_I0 * math.exp(ri * t) if t < tcp else LAM_I0 * math.exp(rI * tcp + ri * (t - tcp))
        le = LAM_E0 * math.exp(re_eff * t)
        lam[t] = cap(li + le, c)

    weeks_c, weeks_d = [], []
    for k in range(4):
        a, b = 7 * k, 7 * (k + 1)
        wc = sum(0.5 * (lam[t] + lam[t + 1]) for t in range(a, b))
        wl = sum(0.5 * (lam[t - 7] + lam[t - 6]) for t in range(a, b))
        cfr = min(max(tnorm(CFR_MU, CFR_SD, CFR_LO, CFR_HI) + CFR_DRIFT * k, CFR_LO), CFR_HI)
        wd = cfr * (SAME_SWAB * wc + LAGGED * wl)
        weeks_c.append(wc)
        weeks_d.append(wd)

    return weeks_c, weeks_d, r_now, lam


def observe(weeks_c, weeks_d):
    """Reporting layer: negative-binomial noise, routine retrospective add-on,
       database-harmonisation lumps, forecast-immaturity inflation."""
    out_c, out_d = [], []
    cum_c, cum_d = DRC_C0, DRC_D0
    for k in range(4):
        mc = weeks_c[k] * RETRO_CASES * math.exp(random.gauss(0.0, IMMATURITY[k]) -
                                                 0.5 * IMMATURITY[k] ** 2)
        md = weeks_d[k] * RETRO_DEATHS * math.exp(random.gauss(0.0, IMMATURITY[k]) -
                                                  0.5 * IMMATURITY[k] ** 2)
        nc = nbinom(mc, NB_K_CASES)
        nd = nbinom(md, NB_K_DEATHS)
        if random.random() < LUMP_P_CASES:
            nc += int(round(cum_c * random.uniform(LUMP_LO, LUMP_HI)))
        if random.random() < LUMP_P_DEATHS:
            nd += int(round(cum_d * random.uniform(LUMP_LO, LUMP_HI)))
        cum_c += nc
        cum_d += nd
        out_c.append((nc, cum_c))
        out_d.append((nd, cum_d))
    return out_c, out_d


def classify(r_now, lam):
    """Four mutually exclusive regimes from the NET endpoint change at +k vs now."""
    g_now = math.exp(7.0 * r_now)
    regs = []
    for k, (_h, _d, days) in enumerate(HORIZ):
        gbar = (lam[days] / lam[0]) ** (7.0 / days)
        lr = math.log(gbar / g_now)
        if abs(lr) <= TOL:
            regs.append("continued_trend")
        elif gbar > g_now:
            regs.append("reacceleration" if gbar >= 1.03 else "plateau")
        else:
            regs.append("peak_decline" if gbar <= 0.97 else "plateau")
    return regs


# --------------------------------------------------------------------------------------
print("running", NDRAW, "draws ...")
CN = [[] for _ in range(4)]
CC = [[] for _ in range(4)]
DN = [[] for _ in range(4)]
DC = [[] for _ in range(4)]
LATC = [[] for _ in range(4)]
LATD = [[] for _ in range(4)]
REG = [{} for _ in range(4)]
REG_D = [{} for _ in range(4)]
CFR_REAL = []

for _ in range(NDRAW):
    wc, wd, r_now, lam = simulate()
    oc, od = observe(wc, wd)
    for k in range(4):
        CN[k].append(oc[k][0]); CC[k].append(oc[k][1])
        DN[k].append(od[k][0]); DC[k].append(od[k][1])
        LATC[k].append(wc[k]); LATD[k].append(wd[k])
    regs = classify(r_now, lam)
    # death-side regimes: classify the lagged death flow mu(t)
    mu = {t: SAME_SWAB * lam[t] + LAGGED * lam[t - 7] for t in range(0, 29)}
    g_now = math.exp(7.0 * r_now)
    regs_d = []
    for k, (_h, _d, days) in enumerate(HORIZ):
        gbar = (mu[days] / mu[0]) ** (7.0 / days)
        lr = math.log(gbar / g_now)
        if abs(lr) <= TOL:
            regs_d.append("continued_trend")
        elif gbar > g_now:
            regs_d.append("reacceleration" if gbar >= 1.03 else "plateau")
        else:
            regs_d.append("peak_decline" if gbar <= 0.97 else "plateau")
    for k in range(4):
        REG[k][regs[k]] = REG[k].get(regs[k], 0) + 1
        REG_D[k][regs_d[k]] = REG_D[k].get(regs_d[k], 0) + 1

QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q(v, p):
    s = sorted(v)
    i = p * (len(s) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (i - lo)


def band(v, integer=True):
    lo90, lo50, med, hi50, hi90 = (q(v, p) for p in QS)
    vals = [lo90, lo50, med, hi50, hi90]
    if integer:
        vals = [int(round(x)) for x in vals]
    for i in range(1, 5):
        if vals[i] < vals[i - 1]:
            vals[i] = vals[i - 1]
    return vals


# ======================================================================================
# 3.1  NUMBERS
# ======================================================================================
med_new_c = [int(round(q(LATC[k], 0.50) * RETRO_CASES)) for k in range(4)]
med_new_d = [int(round(q(LATD[k], 0.50) * RETRO_DEATHS)) for k in range(4)]
cum_c_med, cum_d_med = [], []
cc, cd = DRC_C0, DRC_D0
for k in range(4):
    cc += med_new_c[k]; cd += med_new_d[k]
    cum_c_med.append(cc); cum_d_med.append(cd)

rows_numbers = []


def add_num(country, metric, typ, k, vals):
    h, hd, days = HORIZ[k]
    rows_numbers.append([FORECAST_DATE, ANCHOR_DATE, days, country, metric, typ, h, hd] +
                        [int(v) for v in vals])


for k in range(4):
    b = band(CN[k]); b[2] = med_new_c[k]
    b = sorted(b)
    add_num("DRC", "cases", "new", k, b)
    b = band(CC[k]); b[2] = cum_c_med[k]
    b = [max(x, DRC_C0) for x in sorted(b)]
    add_num("DRC", "cases", "cumulative", k, b)
    b = band(DN[k]); b[2] = med_new_d[k]
    b = sorted(b)
    add_num("DRC", "deaths", "new", k, b)
    b = band(DC[k]); b[2] = cum_d_med[k]
    b = [max(x, DRC_D0) for x in sorted(b)]
    add_num("DRC", "deaths", "cumulative", k, b)

# ---- Uganda: a post-declaration re-importation watch ---------------------------------
UG_HAZ = 0.0464            # per week; Laplace on 70 silent days scaled by present DRC intensity
UG_CLUSTER = [(1, 0.55), (2, 0.22), (3, 0.12), (5, 0.08), (9, 0.03)]
UG_CFR = 0.30
ug_p_any = [1.0 - (1.0 - UG_HAZ) ** (k + 1) for k in range(4)]

UGN = [[] for _ in range(4)]
UGC = [[] for _ in range(4)]
UGDN = [[] for _ in range(4)]
UGDC = [[] for _ in range(4)]
random.seed(SEED + 1)
for _ in range(NDRAW):
    cum_c, cum_d = UG_C0, UG_D0
    for k in range(4):
        nc = nd = 0
        if random.random() < UG_HAZ:
            u, sz = random.random(), 1
            acc = 0.0
            for s, p in UG_CLUSTER:
                acc += p
                if u <= acc:
                    sz = s
                    break
            nc = sz
            nd = sum(1 for _ in range(sz) if random.random() < UG_CFR)
        cum_c += nc; cum_d += nd
        UGN[k].append(nc); UGC[k].append(cum_c)
        UGDN[k].append(nd); UGDC[k].append(cum_d)

for k in range(4):
    b = band(UGN[k])
    if b[4] < 1:
        b[4] = 1                       # do not collapse a ~0 median's upper bound to zero
    add_num("Uganda", "cases", "new", k, b)
    b = band(UGC[k])
    b[4] = max(b[4], UG_C0 + 1)
    b = [max(x, UG_C0) for x in b]
    add_num("Uganda", "cases", "cumulative", k, b)
    b = band(UGDN[k])
    if b[4] < 1:
        b[4] = 1                       # documented deviation: strict p95 is 0 at every horizon
    add_num("Uganda", "deaths", "new", k, b)
    b = band(UGDC[k])
    b[4] = max(b[4], UG_D0 + 1)
    b = [max(x, UG_D0) for x in b]
    add_num("Uganda", "deaths", "cumulative", k, b)

# ======================================================================================
# 3.2  TURNING POINTS
# ======================================================================================
EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
FLOOR = 0.01


def normalise(p):
    """Round to 2 dp keeping the four regimes summing to 1 and every value interior."""
    keys = ["continued_trend", "reacceleration", "plateau", "peak_decline"]
    v = {k: max(p.get(k, 0.0), FLOOR) for k in keys}
    s = sum(v.values())
    v = {k: v[k] / s for k in keys}
    r = {k: round(v[k], 2) for k in keys}
    for k in keys:
        r[k] = min(max(r[k], FLOOR), 0.99)
    diff = round(1.0 - sum(r.values()), 2)
    if abs(diff) >= 0.005:
        order = sorted(keys, key=lambda k: -r[k])
        for k in order:
            if 0.01 <= r[k] + diff <= 0.99:
                r[k] = round(r[k] + diff, 2)
                break
    return r


tp_drc_c, tp_drc_d = [], []
for k in range(4):
    p = {kk: vv / NDRAW for kk, vv in REG[k].items()}
    tp_drc_c.append(normalise(p))
# death-side: lag attenuation - a share s_k of draws is still tracking the pre-anchor
# case regime (15.3-day serial interval + post-mortem confirmation delay)
S_LAG = [0.62, 0.78, 0.88, 0.94]
for k in range(4):
    p = {kk: vv / NDRAW for kk, vv in REG_D[k].items()}
    tot = sum(p.values())
    p = {kk: vv / tot for kk, vv in p.items()}
    att = {kk: (vv * S_LAG[k] if kk != "continued_trend" else
                vv * S_LAG[k] + (1.0 - S_LAG[k])) for kk, vv in p.items()}
    tp_drc_d.append(normalise(att))

# enforce death change <= case change at every horizon, after 2-dp rounding
for k in range(4):
    ac = round(1.0 - tp_drc_c[k]["continued_trend"], 2)
    ad = round(1.0 - tp_drc_d[k]["continued_trend"], 2)
    guard = 0
    while ad > 0.95 * ac and guard < 60:
        big = max(("reacceleration", "plateau", "peak_decline"), key=lambda x: tp_drc_d[k][x])
        if tp_drc_d[k][big] <= FLOOR:
            break
        tp_drc_d[k][big] = round(tp_drc_d[k][big] - 0.01, 2)
        tp_drc_d[k]["continued_trend"] = round(tp_drc_d[k]["continued_trend"] + 0.01, 2)
        ad = round(1.0 - tp_drc_d[k]["continued_trend"], 2)
        guard += 1

# Uganda: zero baseline, outbreak declared over 2026-07-28
UG_CARRY = 0.35
tp_ug_c, tp_ug_d = [], []
for k in range(4):
    imported = ug_p_any[k]
    reac = imported * (1.0 - 0.30)            # a live chain in the endpoint week
    plat = imported * 0.30                    # imported and already closed out (up-then-down)
    peak = FLOOR
    cont = 1.0 - (reac + plat + peak)
    tp_ug_c.append(normalise({"continued_trend": cont, "reacceleration": reac,
                              "plateau": plat, "peak_decline": peak}))
    dmp = 0.60                                # a death additionally needs a fatal outcome + confirmation
    reac_d, plat_d = reac * dmp, plat * dmp
    tp_ug_d.append(normalise({"continued_trend": 1.0 - (reac_d + plat_d + FLOOR),
                              "reacceleration": reac_d, "plateau": plat_d,
                              "peak_decline": FLOOR}))
for k in range(4):
    ac = round(1.0 - tp_ug_c[k]["continued_trend"], 2)
    ad = round(1.0 - tp_ug_d[k]["continued_trend"], 2)
    guard = 0
    while ad > ac and guard < 60:
        big = max(("reacceleration", "plateau", "peak_decline"), key=lambda x: tp_ug_d[k][x])
        if tp_ug_d[k][big] <= FLOOR:
            break
        tp_ug_d[k][big] = round(tp_ug_d[k][big] - 0.01, 2)
        tp_ug_d[k]["continued_trend"] = round(tp_ug_d[k]["continued_trend"] + 0.01, 2)
        ad = round(1.0 - tp_ug_d[k]["continued_trend"], 2)
        guard += 1

rows_tp = []
for country, cases, deaths in (("DRC", tp_drc_c, tp_drc_d), ("Uganda", tp_ug_c, tp_ug_d)):
    for metric, tab in (("cases", cases), ("deaths", deaths)):
        for k, (h, hd, days) in enumerate(HORIZ):
            p = tab[k]
            anyc = round(p["reacceleration"] + p["plateau"] + p["peak_decline"], 2)
            vals = {"continued_trend": p["continued_trend"], "any_substantial_change": anyc,
                    "plateau": p["plateau"], "peak_decline": p["peak_decline"],
                    "reacceleration": p["reacceleration"]}
            for ev in EVENTS:
                rows_tp.append([FORECAST_DATE, ANCHOR_DATE, days, country, metric, ev, h, hd,
                                f"{vals[ev]:.2f}"])

# ======================================================================================
# 3.3  SPILLOVER
# ======================================================================================
# horizon geometry DERIVED from the numbers path: the exportation hazard shrinks with the
# median incidence path, r_bar = -0.00825/day, so F_k = int_0^t e^{-rs}ds / int_0^28
RBAR = 0.00825
_int = lambda t: (1.0 - math.exp(-RBAR * t)) / RBAR
F_DERIVED = [_int(t) / _int(28) for t in (7, 14, 21, 28)]
F_FAST = [0.285, 0.545, 0.780, 1.000]
F_SLOW = [0.235, 0.475, 0.740, 1.000]
TAU = [0.22, 0.43, 0.61, 0.74]          # time for an import to yield a DETECTED onward generation

NEIGH = [
    # name,                        p_imported(+4), c_i , profile
    ("Uganda",                     0.173, 0.30, F_FAST),
    ("South Sudan",                0.146, 0.38, F_SLOW),
    ("Rwanda",                     0.078, 0.20, F_FAST),
    ("Central African Republic",   0.065, 0.36, F_SLOW),
    ("Republic of the Congo",      0.033, 0.28, F_FAST),
    ("Burundi",                    0.025, 0.26, F_SLOW),
    ("Kenya",                      0.023, 0.16, F_FAST),
    ("Tanzania",                   0.018, 0.20, F_FAST),
    ("Zambia",                     0.007, 0.22, F_FAST),
    ("Angola",                     0.006, 0.24, F_FAST),
]

rows_spread = []
imp_tab, loc_tab = {}, {}
for name, p4, ci, prof in NEIGH:
    imp = [max(0.001, round(1.0 - (1.0 - p4) ** f, 3)) for f in prof]
    loc = [max(0.001, round(imp[k] * ci * TAU[k], 3)) for k in range(4)]
    for k in range(4):
        imp[k] = max(imp[k], imp[k - 1] if k else 0.0)
        loc[k] = min(max(loc[k], loc[k - 1] if k else 0.0), imp[k])
    imp_tab[name], loc_tab[name] = imp, loc

any_imp, any_loc = [], []
for k in range(4):
    pi = 1.0
    pl = 1.0
    for name, *_ in NEIGH:
        pi *= (1.0 - imp_tab[name][k])
        pl *= (1.0 - loc_tab[name][k])
    any_imp.append(round(1.0 - pi, 3))
    any_loc.append(round(1.0 - pl, 3))

for name, *_ in NEIGH:
    for ev, tab in (("imported_case", imp_tab[name]), ("local_transmission", loc_tab[name])):
        for k, (h, hd, days) in enumerate(HORIZ):
            rows_spread.append([FORECAST_DATE, ANCHOR_DATE, days, SOURCE_COUNTRIES, name, ev,
                                h, hd, f"{tab[k]:.3f}"])
for ev, tab in (("imported_case", any_imp), ("local_transmission", any_loc)):
    for k, (h, hd, days) in enumerate(HORIZ):
        rows_spread.append([FORECAST_DATE, ANCHOR_DATE, days, SOURCE_COUNTRIES, "ANY_NEIGHBOUR",
                            ev, h, hd, f"{tab[k]:.3f}"])

# ======================================================================================
# 3.4  UNDERREPORTING  (present-state nowcast)
# ======================================================================================
#   reporting_rate quantiles: lo90, lo50, median, hi50, hi90
RR = {
    ("DRC", "cases"):     [0.417, 0.518, 0.590, 0.662, 0.752],
    ("DRC", "deaths"):    [0.467, 0.569, 0.640, 0.711, 0.802],
    ("Uganda", "cases"):  [0.330, 0.460, 0.560, 0.645, 0.745],
    ("Uganda", "deaths"): [0.350, 0.500, 0.600, 0.690, 0.785],
}
rows_ur = []
for (country, metric), qv in RR.items():
    lo90, lo50, med, hi50, hi90 = qv
    rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "reporting_rate",
                    f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}", f"{lo90:.3f}", f"{hi90:.3f}"])
    rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_rate",
                    f"{1-med:.3f}", f"{1-hi50:.3f}", f"{1-lo50:.3f}",
                    f"{1-hi90:.3f}", f"{1-lo90:.3f}"])
    rows_ur.append([FORECAST_DATE, ANCHOR_DATE, country, metric, "underreporting_factor",
                    f"{1/med:.2f}", f"{1/hi50:.2f}", f"{1/lo50:.2f}",
                    f"{1/hi90:.2f}", f"{1/lo90:.2f}"])

# ======================================================================================
# 3.5  LATE REPORTING  (cohort week ending 2026-08-30 = the anchor day)
# ======================================================================================
# phi = (day-count completeness) x (occurred-but-not-yet-reported completeness)
# The anchor IS the cohort week-ending, so the day-count factor is 7/7 = 1.000.
PHI_ONYR = {("DRC", "cases"): 0.898, ("DRC", "deaths"): 0.845,
            ("Uganda", "cases"): 0.775, ("Uganda", "deaths"): 0.790}
DAYCOUNT = 1.000
SHAPE = {("DRC", "cases"): [0.030, 0.016, 0.009, 0.005],
         ("DRC", "deaths"): [0.050, 0.026, 0.015, 0.008],
         ("Uganda", "cases"): [0.052, 0.036, 0.023, 0.015],
         ("Uganda", "deaths"): [0.052, 0.036, 0.023, 0.015]}
# Multiplicative delay-shape uncertainty (reporting-delay distributions are NON-stationary,
# Hoehle & an der Heiden 2014 / epinowcast).  m_q is the delay-speed multiplier at quantile q,
# antithetically PAIRED with the reporting-rate quantile of 3.4: a slow backfill is paired with
# a low reporting rate, a fast backfill with a high one.  The combined scale is
#       s_q = m_q * rho_q / rho_med
# and every quantity is then built from the SAME s_q, which makes
#       u0            = perm + recov * s_q
#       late_+k       = shape_k * s_q
#       still_+k      = perm + s_q * (recov - sum_{j<=k} shape_j)
# so the two coherence identities hold EXACTLY at every one of the five quantiles, not only
# at the median, and still_+4 == underreporting_rate at every quantile by construction.
QLAB = ("lo90", "lo50", "med", "hi50", "hi90")
MULT = {"lo90": 0.28, "lo50": 0.58, "med": 1.00, "hi50": 1.55, "hi90": 2.60}
RHO_PAIR = {"lo90": 4, "lo50": 3, "med": 2, "hi50": 1, "hi90": 0}   # index into RR (antithetic)
FRAC_CAP = 0.940

rows_lr = []
WEEKENDS = ["2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"]
for (country, metric), phi_onyr in PHI_ONYR.items():
    phi = DAYCOUNT * phi_onyr
    rr = RR[(country, metric)]                 # [lo90, lo50, med, hi50, hi90] reporting rates
    rho = rr[2]
    recov = (1.0 - phi) * rho                  # recoverable share of the week's TRUE cases
    perm = {lab: 1.0 - rr[RHO_PAIR[lab]] for lab in QLAB}      # permanent undercount, matched
    scale = {lab: MULT[lab] * rr[RHO_PAIR[lab]] / rho for lab in QLAB}

    shape = SHAPE[(country, metric)]
    _s = sum(shape)
    shape = [x * recov / _s for x in shape]    # recovers EXACTLY the recoverable share
    assert abs(sum(shape) - recov) < 1e-12, (country, metric, sum(shape), recov)
    assert abs((1.0 - phi * rho) - (perm["med"] + recov)) < 1e-12, (country, metric)

    clip = lambda x: min(FRAC_CAP, max(0.001, x))

    u0 = {lab: clip(perm[lab] + recov * scale[lab]) for lab in QLAB}
    rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                    "unreported_this_week", "0", CURRENT_WEEK_ENDING,
                    f"{u0['med']:.3f}", f"{u0['lo50']:.3f}", f"{u0['hi50']:.3f}",
                    f"{u0['lo90']:.3f}", f"{u0['hi90']:.3f}"])

    for k in range(4):
        v = {lab: clip(shape[k] * scale[lab]) for lab in QLAB}
        rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                        "late_report_fraction", f"+{k+1}", WEEKENDS[k],
                        f"{v['med']:.3f}", f"{v['lo50']:.3f}", f"{v['hi50']:.3f}",
                        f"{v['lo90']:.3f}", f"{v['hi90']:.3f}"])

    for k in range(4):
        left = recov - sum(shape[:k + 1])
        v = {lab: clip(perm[lab] + scale[lab] * left) for lab in QLAB}
        rows_lr.append([FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, country, metric,
                        "still_unreported_fraction", f"+{k+1}", WEEKENDS[k],
                        f"{v['med']:.3f}", f"{v['lo50']:.3f}", f"{v['hi50']:.3f}",
                        f"{v['lo90']:.3f}", f"{v['hi90']:.3f}"])

# ======================================================================================
# WRITE
# ======================================================================================
def write(sub, header, rows):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{FORECAST_DATE}_full.csv")
    with open(p, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", p, f"({len(rows)} rows)")


write("numbers",
      ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
       "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
      [r[:8] + [r[10], r[9], r[11], r[8], r[12]] for r in rows_numbers])
write("turning_points",
      ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
       "horizon", "horizon_date", "probability"], rows_tp)
write("spread",
      ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
       "neighbour_country", "event", "horizon", "horizon_date", "probability"], rows_spread)
write("underreporting",
      ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"], rows_ur)
write("future_underreporting",
      ["forecast_date", "anchor_date", "current_week_ending", "country", "metric", "quantity",
       "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"], rows_lr)

# ======================================================================================
# console summary
# ======================================================================================
print()
print("DRC median path (weekly-new / cumulative):")
for k in range(4):
    print(f"  {HORIZ[k][0]} {HORIZ[k][1]}  cases {med_new_c[k]:>5} -> {cum_c_med[k]:>6} "
          f"({med_new_c[k]/7:5.1f}/d)   deaths {med_new_d[k]:>4} -> {cum_d_med[k]:>5}"
          f"   marg d/c {med_new_d[k]/med_new_c[k]:.3f}   cum CFR {100*cum_d_med[k]/cum_c_med[k]:.2f}%")
print()
print("Turning points, DRC cases  :", [f"{tp_drc_c[k]['continued_trend']:.2f}" for k in range(4)],
      "any:", [f"{round(1-tp_drc_c[k]['continued_trend'],2):.2f}" for k in range(4)])
print("Turning points, DRC deaths :", [f"{tp_drc_d[k]['continued_trend']:.2f}" for k in range(4)],
      "any:", [f"{round(1-tp_drc_d[k]['continued_trend'],2):.2f}" for k in range(4)])
print("DRC regime detail (cases):")
for k in range(4):
    p = tp_drc_c[k]
    print(f"   {HORIZ[k][0]}  cont {p['continued_trend']:.2f}  reac {p['reacceleration']:.2f}"
          f"  plat {p['plateau']:.2f}  peak {p['peak_decline']:.2f}")
print("DRC regime detail (deaths):")
for k in range(4):
    p = tp_drc_d[k]
    print(f"   {HORIZ[k][0]}  cont {p['continued_trend']:.2f}  reac {p['reacceleration']:.2f}"
          f"  plat {p['plateau']:.2f}  peak {p['peak_decline']:.2f}")
print()
print("F derived from the numbers path:", [f"{f:.3f}" for f in F_DERIVED],
      "(elapsed time would be 0.250/0.500/0.750/1.000)")
print("ANY_NEIGHBOUR imported:", any_imp, " local:", any_loc)
print("bounds at +4:  max p_i =", max(imp_tab[n][3] for n, *_ in NEIGH),
      " ANY =", any_imp[3], " sum p_i =", round(sum(imp_tab[n][3] for n, *_ in NEIGH), 3))
print("Uganda P(>=1 new confirmed case) by horizon:", [f"{p:.3f}" for p in ug_p_any])
print()
print("Benchmark placement of the +4 cumulative case forecast:")
for lab, r in (("17-day fit r=-0.0216 (Rt 0.70)", -0.0216),
               ("14-day fit r=-0.0147 (Rt 0.79)", -0.0147),
               ("21-day fit r=-0.0142 (Rt 0.80)", -0.0142),
               ("1-week component blend r=-0.0119", -0.0119),
               ("28-day fit r=-0.0069 (Rt 0.90)", -0.0069),
               ("flat baseline 73.7/d (best medRxiv point forecast)", 0.0),
               ("10-day fit r=+0.0112 (Rt 1.18)", 0.0112)):
    integ = (73.7 * (math.exp(r * 28) - 1.0) / r) if r else 73.7 * 28
    tot = DRC_C0 + integ * RETRO_CASES
    pct = 100.0 * sum(1 for v in CC[3] if v <= tot) / NDRAW
    print(f"   {lab:<52} +4 cumulative {tot:8.0f}   percentile {pct:5.1f}%")
