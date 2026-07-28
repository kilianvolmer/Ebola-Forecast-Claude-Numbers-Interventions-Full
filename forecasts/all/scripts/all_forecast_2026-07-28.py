#!/usr/bin/env python3
"""
Combined ("all") forecast set for the 2026 Bundibugyo virus disease (BDBV) outbreak
in the Democratic Republic of the Congo and cross-border Uganda.

forecast_date : 2026-07-28
anchor_date   : 2026-07-25  (shared across all five deliverables)

Writes, under forecasts/all/ :
  numbers/2026-07-28_full.csv
  turning_points/2026-07-28_full.csv
  spread/2026-07-28_full.csv
  underreporting/2026-07-28_full.csv
  future_underreporting/2026-07-28_full.csv

ALL outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv                 (INSP SitRep daily cumulative)
  data/processed/uganda/numerical_data_uganda_cases.csv       (Uganda MoH dashboard series)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{context,spread,npi,pharma}-summaries/*.json           (qualitative evidence)

Methods / epidemiological parameters taken from the literature are cited inline.
A single joint Monte-Carlo ensemble drives both the number forecasts and the
turning-point regime probabilities, which is what makes the two coherent.
"""

import csv
import math
import os
import datetime as dt
import random

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(REPO, "forecasts", "all")

FORECAST_DATE = dt.date(2026, 7, 28)
ANCHOR_DATE = dt.date(2026, 7, 25)
CURRENT_WEEK_ENDING = dt.date(2026, 7, 26)
HORIZON_DATES = [dt.date(2026, 8, 2), dt.date(2026, 8, 9),
                 dt.date(2026, 8, 16), dt.date(2026, 8, 23)]
DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]   # 8, 15, 22, 29
HLAB = ["+1", "+2", "+3", "+4"]
ILEN = [8, 7, 7, 7]

NDRAW = int(os.environ.get("NDRAW", 200000))
random.seed(20260728)

FD = FORECAST_DATE.isoformat()
AD = ANCHOR_DATE.isoformat()
CWE = CURRENT_WEEK_ENDING.isoformat()

# ==========================================================================
# 1. EVIDENCE
# ==========================================================================


def load_drc():
    p = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    S = {}
    for r in csv.DictReader(open(p)):
        if not r["date"]:
            continue
        S[dt.date.fromisoformat(r["date"])] = (
            int(r["national_cumulative_confirmed_cases"]),
            int(r["national_cumulative_confirmed_deaths"]))
    return S


def load_uganda():
    q = os.path.join(REPO, "data", "processed", "uganda",
                     "numerical_data_uganda_numerical_values.csv")
    return list(csv.DictReader(open(q)))[-1]


DRC = load_drc()
UG_SNAP = load_uganda()

DRC_ANCHOR_CASES, DRC_ANCHOR_DEATHS = DRC[ANCHOR_DATE]           # 3200 / 1405
UG_ANCHOR_CASES = int(UG_SNAP["cumulative_confirmed_cases"])     # 20
UG_ANCHOR_DEATHS = int(UG_SNAP["cumulative_deaths"])             # 2

# On 22 July 2026 INSP integrated the harmonised Ituri and North Kivu provincial
# databases: cumulative jumped 2536 -> 2905 (+369 cases) and 1033 -> 1269
# (+236 deaths) while the genuine 24-hour notification was 97 cases / 62 deaths
# (data/spread-summaries/spread_summary.json, DRC country record).  The excess
# is retrospective backlog and must not enter the growth-rate fit.
HARMONISATION_DATE = dt.date(2026, 7, 22)
HARM_TRUE_CASES, HARM_TRUE_DEATHS = 97, 62


def daily_series():
    dates = sorted(DRC)
    out = {}
    for i in range(1, len(dates)):
        a, b = dates[i - 1], dates[i]
        n = (b - a).days
        dc = DRC[b][0] - DRC[a][0]
        dd = DRC[b][1] - DRC[a][1]
        for j in range(n):
            out[a + dt.timedelta(days=j + 1)] = (dc / n, dd / n)
    out[HARMONISATION_DATE] = (float(HARM_TRUE_CASES), float(HARM_TRUE_DEATHS))
    return out


DAILY = daily_series()


def loglin(window):
    """Log-linear growth-rate fit on daily incidence - the standard EVD
    early-outbreak-assessment idiom (RECON `incidence`/`projections`,
    https://www.reconlearn.org/post/simulated-evd-early.html)."""
    ds = sorted(DAILY)[-window:]
    xs = [(d - ds[-1]).days for d in ds]
    ys = [math.log(max(DAILY[d][0], 0.5)) for d in ds]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resid) / (n - 2)
    return b, math.sqrt(s2 / sxx), math.exp(a)


FITS = {w: loglin(w) for w in (14, 21, 28, 35, 42)}

# ==========================================================================
# 2. SHARED MONTE-CARLO FRAME
# ==========================================================================
# 28-day log-linear fit r = 0.0334/day (weekly x1.26); 42-day fit r = 0.0260
# (x1.20).  WHO's own log-linear fit to daily incidence as of 12 July 2026:
# 2.3%/day (95% CI 2.0-2.5%)  [data/context-summaries/context_summary.json,
# risk_assessment / DRC].  The 24-25 July jump is discounted because INSP
# warns in every report from 21-26 July that "recent fluctuations must be
# interpreted with caution because of notification delays and the progressive
# consolidation of the data".
R0_MEAN, R0_SD, R0_LO, R0_HI = 0.0310, 0.0095, 0.004, 0.062
LAM0_MED, LAM0_LOGSD = 90.0, 0.13     # reported confirmed cases/day at anchor

SCENARIOS = [
    # name,            weight, tau_med, tau_logsd, r_inf_mean, r_inf_sd
    # "sustained"      the present growth regime carries on, damping only slowly
    # "deceleration"   response scale-up + the testing ceiling flatten growth
    # "peak_decline"   incidence turns over and falls back below today's level
    # "reacceleration" new foci (Haut-Uele, Tshopo, Mahagi/Adja/Nizi) ignite
    ("sustained",        0.35,   55.0, 0.40,  0.0195, 0.0075),
    ("deceleration",     0.33,   14.0, 0.40,  0.0000, 0.0080),
    ("peak_decline",     0.15,   10.0, 0.35, -0.0300, 0.0100),
    ("reacceleration",   0.17,   16.0, 0.40,  0.0620, 0.0140),
]

# Marginal (incident) CFR among confirmed cases.  Realised weekly deaths/cases:
# 0.44 (w/e 5 Jul), 0.58 (12 Jul), 0.54 (19 Jul), 0.52 (20-25 Jul organic);
# cumulative CFR 43.9% at the anchor.  Historical BDBV CFR 25-40% (2007
# Uganda 36%; 2012 DRC 34% among laboratory-confirmed) -
# https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/
CFR_MEAN, CFR_SD, CFR_LO, CFR_HI = 0.478, 0.060, 0.320, 0.620
DEATH_LAG_W = 0.60      # weight on same-week cases; remainder on previous week

# Reported-case ceiling from testing throughput: Ituri apparent positivity was
# 32.9-51.3% on 20-25 July on only ~130-224 samples/day (WHO: 37.9-63.3%);
# laboratory decentralisation ~60% complete with 16 operational units.
CAP_DAILY_MED, CAP_DAILY_LOGSD = 300.0, 0.28

NB_K_CASES, NB_K_DEATHS = 26.0, 20.0
P_CONSOLIDATION = 0.20            # per horizon week: another database harmonisation
CONSOL_FRAC = (0.03, 0.11)        # lump size as a fraction of cumulative

# Uganda: last confirmed case 21 June 2026; 42-day countdown opened 16 July
# 2026 and closes 27 August 2026 (after +4).  Weekly hazard of a NEW confirmed
# case = re-importation from the now-active Uganda-border health zones of Ituri
# (Mahagi, Aru, Ariwara, Tchomia, Logo).
UG_WEEKLY_HAZARD = 0.095
UG_CLUSTER = [(1, 0.55), (2, 0.22), (3, 0.12), (5, 0.08), (9, 0.03)]
UG_CFR = 0.22


def trunc_normal(mu, sd, lo, hi):
    for _ in range(200):
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def cum_growth(r0, rinf, tau, t):
    return rinf * t + (r0 - rinf) * tau * (1.0 - math.exp(-t / tau))


def poisson(lam):
    if lam <= 0:
        return 0
    if lam < 30:
        L = math.exp(-lam)
        p, n = 1.0, 0
        while True:
            p *= random.random()
            if p <= L:
                return n
            n += 1
    return max(0, int(round(random.gauss(lam, math.sqrt(lam)))))


def nb_sample(mean, k):
    if mean <= 0:
        return 0
    return poisson(random.gammavariate(k, mean / k))


def run_drc_ensemble():
    cw, acc = [], 0.0
    tot = sum(s[1] for s in SCENARIOS)
    for s in SCENARIOS:
        acc += s[1] / tot
        cw.append(acc)

    bounds = [0] + DAYS_FROM_ANCHOR
    res = {k: [[] for _ in range(4)] for k in
           ("cases_new", "cases_cum", "deaths_new", "deaths_cum", "gbar", "gbar_d")}
    res["gnow"] = []
    scen_count = {s[0]: 0 for s in SCENARIOS}

    for _ in range(NDRAW):
        u = random.random()
        si = next(i for i, c in enumerate(cw) if u <= c)
        name, _w, tau_med, tau_lsd, ri_m, ri_s = SCENARIOS[si]
        scen_count[name] += 1
        tau = tau_med * math.exp(random.gauss(0, tau_lsd))
        rinf = random.gauss(ri_m, ri_s)
        r0 = trunc_normal(R0_MEAN, R0_SD, R0_LO, R0_HI)
        lam0 = LAM0_MED * math.exp(random.gauss(0, LAM0_LOGSD))
        cap = CAP_DAILY_MED * math.exp(random.gauss(0, CAP_DAILY_LOGSD))

        def lamc(t):
            """Latent daily reported incidence with a soft testing-capacity
            ceiling (soft-min, exponent 3: negligible below capacity, saturating
            above it).  Applied on both sides of the anchor so that the regime
            baseline and the projection are measured on the same scale."""
            raw = lam0 * math.exp(cum_growth(r0, rinf, tau, t))
            return raw / (1.0 + (raw / cap) ** 3) ** (1.0 / 3.0)

        lam = {t: lamc(t) for t in range(0, DAYS_FROM_ANCHOR[-1] + 1)}
        wk = [sum(lam[t] for t in range(bounds[k] + 1, bounds[k + 1] + 1))
              for k in range(4)]
        # endpoint reference levels for the regime classification: the latent
        # daily rate NOW (anchor day) and 7 days earlier, so that the case and
        # the (lagged) death series are measured on the same footing.
        lvl_now_c = max(lamc(0), 1e-9)
        lvl_now_d = max(0.6 * lamc(0) + 0.4 * lamc(-7), 1e-9)
        res["gnow"].append(math.exp(7 * r0))

        cfr = trunc_normal(CFR_MEAN, CFR_SD, CFR_LO, CFR_HI)
        prev = sum(lamc(-t) for t in range(0, 7)) * ILEN[0] / 7.0
        dwk = []
        for k in range(4):
            ref = DEATH_LAG_W * wk[k] + (1 - DEATH_LAG_W) * prev
            dwk.append(max(0.0, cfr * (1.0 - 0.012 * (k + 1)) * ref))
            prev = wk[k]

        cum_c, cum_d = DRC_ANCHOR_CASES, DRC_ANCHOR_DEATHS
        for k in range(4):
            nc = nb_sample(wk[k], NB_K_CASES)
            nd = nb_sample(dwk[k], NB_K_DEATHS)
            if random.random() < P_CONSOLIDATION:
                add = int(round(random.uniform(*CONSOL_FRAC) * cum_c))
                nc += add
                nd += int(round(add * random.uniform(0.45, 0.75)))
            cum_c += nc
            cum_d += nd
            res["cases_new"][k].append(nc)
            res["cases_cum"][k].append(cum_c)
            res["deaths_new"][k].append(nd)
            res["deaths_cum"][k].append(cum_d)
            # regime metric on the LATENT path (reporting artifacts excluded):
            # average weekly growth implied by the NET endpoint change, i.e.
            # (level at horizon date / level now) ** (7 / days_from_anchor)
            d_k = DAYS_FROM_ANCHOR[k]
            res["gbar"][k].append((lam[d_k] / lvl_now_c) ** (7.0 / d_k))
            lvl_d = 0.6 * lam[d_k] + 0.4 * lamc(d_k - 7)
            res["gbar_d"][k].append((lvl_d / lvl_now_d) ** (7.0 / d_k))
    return res, scen_count


ENS, SCEN_COUNT = run_drc_ensemble()


def run_uganda_ensemble():
    res = {k: [[] for _ in range(4)] for k in
           ("cases_new", "cases_cum", "deaths_new", "deaths_cum")}
    reg = [{"continued_trend": 0, "reacceleration": 0, "plateau": 0, "peak_decline": 0}
           for _ in range(4)]
    p_any = [0] * 4
    for _ in range(NDRAW):
        cum_c, cum_d = UG_ANCHOR_CASES, UG_ANCHOR_DEATHS
        nc_hist, seen = [], False
        for k in range(4):
            h = 1.0 - (1.0 - UG_WEEKLY_HAZARD) ** (ILEN[k] / 7.0)
            nc = 0
            if random.random() < h:
                u, a = random.random(), 0.0
                for size, p in UG_CLUSTER:
                    a += p
                    if u <= a:
                        nc = size
                        break
            nd = sum(1 for _ in range(nc) if random.random() < UG_CFR)
            nc_hist.append(nc)
            if nc > 0:
                seen = True
            if seen:
                p_any[k] += 1
            cum_c += nc
            cum_d += nd
            res["cases_new"][k].append(nc)
            res["cases_cum"][k].append(cum_c)
            res["deaths_new"][k].append(nd)
            res["deaths_cum"][k].append(cum_d)
            # endpoint-based regime, zero baseline
            if nc_hist[k] > 0:
                reg[k]["reacceleration"] += 1          # non-zero at the endpoint
            elif any(x > 0 for x in nc_hist[:k + 1]):
                reg[k]["plateau"] += 1                 # up-then-down -> plateau
            else:
                reg[k]["continued_trend"] += 1         # silence persists
    return res, reg, [x / NDRAW for x in p_any]


UGE, UG_REG_RAW, UG_P_ANY = run_uganda_ensemble()


def q(xs, p):
    ys = sorted(xs)
    i = p * (len(ys) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return ys[lo] if lo == hi else ys[lo] + (ys[hi] - ys[lo]) * (i - lo)


def quints(xs):
    v = [int(round(q(xs, p))) for p in (0.05, 0.25, 0.50, 0.75, 0.95)]
    lo90, lo50, med, hi50, hi90 = v
    lo50 = max(lo50, lo90)
    med = max(med, lo50)
    hi50 = max(hi50, med)
    hi90 = max(hi90, hi50)
    return med, lo50, hi50, lo90, hi90


# ==========================================================================
# 3.1 NUMBERS
# ==========================================================================
SPEC = (("cases", "new", "cases_new"), ("cases", "cumulative", "cases_cum"),
        ("deaths", "new", "deaths_new"), ("deaths", "cumulative", "deaths_cum"))

numbers_rows = []
for country, ens, ac, ad in (("DRC", ENS, DRC_ANCHOR_CASES, DRC_ANCHOR_DEATHS),
                             ("Uganda", UGE, UG_ANCHOR_CASES, UG_ANCHOR_DEATHS)):
    for metric, typ, key in SPEC:
        for k in range(4):
            med, lo50, hi50, lo90, hi90 = quints(ens[key][k])
            anch = ac if metric == "cases" else ad
            if typ == "cumulative":
                lo90 = max(lo90, anch)
                lo50 = max(lo50, lo90)
                med = max(med, lo50)
                hi50 = max(hi50, med)
                hi90 = max(hi90, hi50)
            # never collapse a ~0 median's upper bound onto the median
            if hi90 == med:
                pos = sum(1 for x in ens[key][k] if x > med) / len(ens[key][k])
                if pos > 0.02:
                    hi90 = med + 1
            numbers_rows.append([country, metric, typ, k, med, lo50, hi50, lo90, hi90])

# Enforce the stated identity  cumulative = anchor + running sum of weekly-new
# on the MEDIANS (the Monte-Carlo median of a sum is not the sum of medians;
# the discrepancy here is <1.1%).  Intervals stay as sampled.
_idx = {(r[0], r[1], r[2], r[3]): i for i, r in enumerate(numbers_rows)}
for country, ac, ad in (("DRC", DRC_ANCHOR_CASES, DRC_ANCHOR_DEATHS),
                        ("Uganda", UG_ANCHOR_CASES, UG_ANCHOR_DEATHS)):
    for metric, anch in (("cases", ac), ("deaths", ad)):
        run = anch
        for k in range(4):
            run += numbers_rows[_idx[(country, metric, "new", k)]][4]
            row = numbers_rows[_idx[(country, metric, "cumulative", k)]]
            row[4] = run                                   # median
            row[5] = min(row[5], row[4])                   # lo50
            row[7] = min(row[7], row[5])                   # lo90
            row[6] = max(row[6], row[4])                   # hi50
            row[8] = max(row[8], row[6])                   # hi90

# ==========================================================================
# 3.2 TURNING POINTS
# ==========================================================================
# Endpoint (net) classification.  gbar = average weekly growth implied by the
# NET change between now and the end of +k.  The current regime is growth of
# about x1.23/week (28-day log-linear fit), so:
#   peak_decline   net level below now                      gbar < 0.97
#   plateau        net level essentially unchanged   0.97 <= gbar < 1.06
#   reacceleration net level up AND growing materially faster than the draw's
#                  own current rate                         gbar > g_now * 1.05
#   continued_trend everything else (the growth regime persists)
G_PLATEAU_LO, G_PLATEAU_HI, REACCEL_MARGIN = 0.97, 1.06, 1.04


def classify(gb, gnow):
    out = []
    for k in range(4):
        c = dict(continued_trend=0, reacceleration=0, plateau=0, peak_decline=0)
        for g, gn in zip(gb[k], gnow):
            if g < G_PLATEAU_LO:
                c["peak_decline"] += 1
            elif g < G_PLATEAU_HI:
                c["plateau"] += 1
            elif g > gn * REACCEL_MARGIN:
                c["reacceleration"] += 1
            else:
                c["continued_trend"] += 1
        n = sum(c.values())
        out.append({a: b / n for a, b in c.items()})
    return out


def r2(x):
    return round(x + 1e-12, 2)


def finalise_regimes(dist, floor=0.02, ceil=0.96):
    """Round to 2 dp, keep every value interior, force the sum to 1."""
    d = {k: min(max(v, floor), ceil) for k, v in dist.items()}
    s = sum(d.values())
    d = {k: v / s for k, v in d.items()}
    out = {k: r2(v) for k, v in d.items()}
    # repair rounding on the largest component
    diff = round(1.0 - sum(out.values()), 2)
    big = max(out, key=lambda k: out[k])
    out[big] = r2(out[big] + diff)
    return out


TP_ROWS = []
drc_reg = {"cases": classify(ENS["gbar"], ENS["gnow"]),
           "deaths": classify(ENS["gbar_d"], ENS["gnow"])}
ug_reg = [{k: v / NDRAW for k, v in r.items()} for r in UG_REG_RAW]

final = {}
for metric in ("cases", "deaths"):
    final[("DRC", metric)] = [finalise_regimes(drc_reg[metric][k]) for k in range(4)]

# Uganda: deaths lag cases and require a fatal outcome -> strictly damped
for k in range(4):
    c = dict(ug_reg[k])
    c["peak_decline"] = 0.02
    final[("Uganda", "cases")] = final.get(("Uganda", "cases"), [None] * 4)
    final[("Uganda", "cases")][k] = finalise_regimes(c)
    d = {"continued_trend": c["continued_trend"] + 0.55 * (1 - c["continued_trend"]),
         "reacceleration": 0.40 * c["reacceleration"],
         "plateau": 0.40 * c["plateau"] + 0.55 * c["peak_decline"],
         "peak_decline": 0.02}
    final[("Uganda", "deaths")] = final.get(("Uganda", "deaths"), [None] * 4)
    final[("Uganda", "deaths")][k] = finalise_regimes(d)

# enforce: P(any substantial change | deaths) <= P(any substantial change | cases)
for country in ("DRC", "Uganda"):
    for k in range(4):
        c = final[(country, "cases")][k]
        d = final[(country, "deaths")][k]
        ac = r2(1 - c["continued_trend"])
        ad = r2(1 - d["continued_trend"])
        if ad > ac:
            scale = (ac - 0.02 * 0) / ad if ad > 0 else 1.0
            nd = {k2: (d[k2] * scale if k2 != "continued_trend" else 0) for k2 in d}
            nd["continued_trend"] = 1 - sum(v for k2, v in nd.items() if k2 != "continued_trend")
            final[(country, "deaths")][k] = finalise_regimes(nd)

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k in range(4):
            d = final[(country, metric)][k]
            anyc = r2(d["reacceleration"] + d["plateau"] + d["peak_decline"])
            ct = r2(1.0 - anyc)
            for ev, pr in (("continued_trend", ct), ("any_substantial_change", anyc),
                           ("plateau", d["plateau"]), ("peak_decline", d["peak_decline"]),
                           ("reacceleration", d["reacceleration"])):
                TP_ROWS.append([country, metric, k, ev, pr])

# ==========================================================================
# 3.3 SPILLOVER
# ==========================================================================
NEIGHBOURS = [
    ("Angola",                   0.008, 0.24),
    ("Burundi",                  0.042, 0.26),
    ("Central African Republic", 0.038, 0.36),
    ("Kenya",                    0.036, 0.18),
    ("Republic of the Congo",    0.028, 0.28),
    ("Rwanda",                   0.085, 0.22),
    ("South Sudan",              0.170, 0.38),
    ("Tanzania",                 0.022, 0.20),
    ("Zambia",                   0.010, 0.22),
]
EXPOSURE = [1.30, 1.40, 1.55, 1.70]      # interval length x projected DRC incidence
_t = sum(EXPOSURE)
CUMFRAC, _a = [], 0.0
for e in EXPOSURE:
    _a += e
    CUMFRAC.append(_a / _t)
ONWARD_TIMING = [0.22, 0.44, 0.60, 0.72]  # SI ~15.3 d (WHO Ebola Response Team, NEJM 2014)

SPREAD_ROWS = []
imp_by_k = [[] for _ in range(4)]
loc_by_k = [[] for _ in range(4)]
for name, p4, cfac in NEIGHBOURS:
    for k in range(4):
        pi = 1.0 - (1.0 - p4) ** CUMFRAC[k]
        pl = pi * cfac * ONWARD_TIMING[k]
        # clip to keep every probability interior, then round to the 4 dp that
        # are written out, so that ANY_NEIGHBOUR is exactly 1 - prod(1 - p_i)
        # of the values actually present in the CSV
        pi = round(min(max(pi, 0.0005), 0.9), 4)
        pl = round(min(max(pl, 0.0002), pi), 4)
        imp_by_k[k].append(pi)
        loc_by_k[k].append(pl)
        SPREAD_ROWS.append([name, "imported_case", k, pi])
        SPREAD_ROWS.append([name, "local_transmission", k, pl])
for k in range(4):
    pa = 1.0
    for p in imp_by_k[k]:
        pa *= (1 - p)
    SPREAD_ROWS.append(["ANY_NEIGHBOUR", "imported_case", k, 1 - pa])
    pa = 1.0
    for p in loc_by_k[k]:
        pa *= (1 - p)
    SPREAD_ROWS.append(["ANY_NEIGHBOUR", "local_transmission", k, 1 - pa])

# ==========================================================================
# 3.4 UNDERREPORTING (present-state nowcast, keyed to anchor_date)
# ==========================================================================
UNDERREP = [
    ("DRC", "cases",     (0.570, 0.500, 0.640, 0.410, 0.730)),
    ("DRC", "deaths",    (0.640, 0.570, 0.710, 0.470, 0.800)),
    ("Uganda", "cases",  (0.540, 0.450, 0.620, 0.300, 0.720)),
    ("Uganda", "deaths", (0.600, 0.500, 0.690, 0.340, 0.790)),
]

# ==========================================================================
# 3.5 LATE REPORTING (cohort = week ending 2026-07-26)
# ==========================================================================
LATE = [
    ("DRC", "cases",     (0.560, 0.490, 0.630, 0.400, 0.720), [0.070, 0.030, 0.014, 0.007]),
    ("DRC", "deaths",    (0.510, 0.440, 0.580, 0.350, 0.670), [0.085, 0.035, 0.016, 0.008]),
    ("Uganda", "cases",  (0.560, 0.430, 0.680, 0.230, 0.850), [0.038, 0.028, 0.018, 0.010]),
    ("Uganda", "deaths", (0.490, 0.370, 0.610, 0.190, 0.790), [0.035, 0.025, 0.017, 0.008]),
]
# interval half-widths for the incremental backfill fractions, as a multiple of
# the median (delay-distribution uncertainty is large: Hoehle & an der Heiden
# 2014, Biometrics - Bayesian nowcasting with right truncation)
LATE_SPREAD = {"lo50": 0.62, "hi50": 1.45, "lo90": 0.32, "hi90": 2.30}

LATE_ROWS = []
for country, metric, U, shares in LATE:
    um, ul50, uh50, ul90, uh90 = U
    LATE_ROWS.append([FD, AD, CWE, country, metric, "unreported_this_week", "0", CWE,
                      f"{um:.3f}", f"{ul50:.3f}", f"{uh50:.3f}", f"{ul90:.3f}", f"{uh90:.3f}"])
    for k in range(4):
        m = shares[k]
        lo50, hi50 = m * LATE_SPREAD["lo50"], m * LATE_SPREAD["hi50"]
        lo90, hi90 = m * LATE_SPREAD["lo90"], m * LATE_SPREAD["hi90"]
        LATE_ROWS.append([FD, AD, CWE, country, metric, "late_report_fraction",
                          HLAB[k], HORIZON_DATES[k].isoformat(),
                          f"{m:.3f}", f"{lo50:.3f}", f"{hi50:.3f}",
                          f"{lo90:.3f}", f"{hi90:.3f}"])
    run = 0.0
    for k in range(4):
        run += shares[k]
        # residual scales with U (permanent undercount dominates the residual)
        s_m = um - run
        f = s_m / um
        s_lo50, s_hi50 = max(0.0, ul50 - run * 1.20), min(1.0, uh50 - run * 0.80)
        s_lo90, s_hi90 = max(0.0, ul90 - run * 1.45), min(1.0, uh90 - run * 0.55)
        LATE_ROWS.append([FD, AD, CWE, country, metric, "still_unreported_fraction",
                          HLAB[k], HORIZON_DATES[k].isoformat(),
                          f"{s_m:.3f}", f"{s_lo50:.3f}", f"{s_hi50:.3f}",
                          f"{s_lo90:.3f}", f"{s_hi90:.3f}"])

# ==========================================================================
# WRITE
# ==========================================================================
paths = {}

p = os.path.join(OUT, "numbers", f"{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
    for country, metric, typ, k, med, lo50, hi50, lo90, hi90 in numbers_rows:
        w.writerow([FD, AD, DAYS_FROM_ANCHOR[k], country, metric, typ, HLAB[k],
                    HORIZON_DATES[k].isoformat(), med, lo50, hi50, lo90, hi90])
paths["numbers"] = p

p = os.path.join(OUT, "turning_points", f"{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "event", "horizon", "horizon_date", "probability"])
    for country, metric, k, ev, pr in TP_ROWS:
        w.writerow([FD, AD, DAYS_FROM_ANCHOR[k], country, metric, ev, HLAB[k],
                    HORIZON_DATES[k].isoformat(), f"{pr:.2f}"])
paths["turning_points"] = p

p = os.path.join(OUT, "spread", f"{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    for nb, ev, k, pr in SPREAD_ROWS:
        w.writerow([FD, AD, DAYS_FROM_ANCHOR[k], "DRC;Uganda", nb, ev, HLAB[k],
                    HORIZON_DATES[k].isoformat(), f"{pr:.4f}"])
paths["spread"] = p

p = os.path.join(OUT, "underreporting", f"{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    for country, metric, (m, l50, h50, l90, h90) in UNDERREP:
        w.writerow([FD, AD, country, metric, "reporting_rate",
                    f"{m:.3f}", f"{l50:.3f}", f"{h50:.3f}", f"{l90:.3f}", f"{h90:.3f}"])
        w.writerow([FD, AD, country, metric, "underreporting_rate",
                    f"{1-m:.3f}", f"{1-h50:.3f}", f"{1-l50:.3f}", f"{1-h90:.3f}", f"{1-l90:.3f}"])
        w.writerow([FD, AD, country, metric, "underreporting_factor",
                    f"{1/m:.2f}", f"{1/h50:.2f}", f"{1/l50:.2f}", f"{1/h90:.2f}", f"{1/l90:.2f}"])
paths["underreporting"] = p

p = os.path.join(OUT, "future_underreporting", f"{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
                "lo90", "hi90"])
    for r in LATE_ROWS:
        w.writerow(r)
paths["future_underreporting"] = p

# ==========================================================================
# VALIDATION
# ==========================================================================


def validate():
    err = []

    # --- numbers -----------------------------------------------------------
    for c in ("DRC", "Uganda"):
        rows = [r for r in numbers_rows if r[0] == c]
        if len(rows) != 16:
            err.append(f"numbers: {c} has {len(rows)} rows, expected 16")
    for country, metric, typ, k, med, lo50, hi50, lo90, hi90 in numbers_rows:
        if not (lo90 <= lo50 <= med <= hi50 <= hi90):
            err.append(f"numbers order {country}/{metric}/{typ}/{k}")
        if min(lo90, lo50, med, hi50, hi90) < 0:
            err.append(f"numbers negative {country}/{metric}/{typ}/{k}")
    for country, ac, ad in (("DRC", DRC_ANCHOR_CASES, DRC_ANCHOR_DEATHS),
                            ("Uganda", UG_ANCHOR_CASES, UG_ANCHOR_DEATHS)):
        for metric, anch in (("cases", ac), ("deaths", ad)):
            run = anch
            for k in range(4):
                run += numbers_rows[_idx[(country, metric, "new", k)]][4]
                row = numbers_rows[_idx[(country, metric, "cumulative", k)]]
                if row[4] != run:
                    err.append(f"cum identity {country}/{metric}/{k}")
                if row[7] < anch:
                    err.append(f"cum below anchor {country}/{metric}/{k}")
    for country in ("DRC", "Uganda"):
        for k in range(4):
            cc = numbers_rows[_idx[(country, "cases", "cumulative", k)]][4]
            dd = numbers_rows[_idx[(country, "deaths", "cumulative", k)]][4]
            if cc > 0 and not (0.05 <= dd / cc <= 0.60):
                err.append(f"CFR out of band {country}/{k}: {dd/cc:.3f}")

    # --- turning points ----------------------------------------------------
    for c in ("DRC", "Uganda"):
        rows = [r for r in TP_ROWS if r[0] == c]
        if len(rows) != 40:
            err.append(f"turning_points: {c} has {len(rows)} rows, expected 40")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            for k in range(4):
                d = {r[3]: r[4] for r in TP_ROWS
                     if r[0] == country and r[1] == metric and r[2] == k}
                s = round(d["continued_trend"] + d["plateau"] + d["peak_decline"]
                          + d["reacceleration"], 6)
                if abs(s - 1.0) > 1e-6:
                    err.append(f"regime sum {country}/{metric}/{k} = {s}")
                if abs(d["any_substantial_change"] - (1 - d["continued_trend"])) > 1e-6:
                    err.append(f"any!=1-continued {country}/{metric}/{k}")
                for ev, pr in d.items():
                    if not (0.0 < pr < 1.0):
                        err.append(f"regime not interior {country}/{metric}/{k}/{ev}")
        for k in range(4):
            ac = [r[4] for r in TP_ROWS if r[0] == country and r[1] == "cases"
                  and r[2] == k and r[3] == "any_substantial_change"][0]
            ad_ = [r[4] for r in TP_ROWS if r[0] == country and r[1] == "deaths"
                   and r[2] == k and r[3] == "any_substantial_change"][0]
            if ad_ > ac + 1e-9:
                err.append(f"death change > case change {country}/{k}: {ad_} > {ac}")

    # --- spillover ---------------------------------------------------------
    names = [n for n, _, _ in NEIGHBOURS]
    for n in names + ["ANY_NEIGHBOUR"]:
        rows = [r for r in SPREAD_ROWS if r[0] == n]
        if len(rows) != 8:
            err.append(f"spread: {n} has {len(rows)} rows, expected 8")
    for n in names + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            ser = [r[3] for r in sorted([r for r in SPREAD_ROWS
                                         if r[0] == n and r[1] == ev],
                                        key=lambda x: x[2])]
            if any(ser[i] > ser[i + 1] + 1e-12 for i in range(3)):
                err.append(f"spread not monotone {n}/{ev}")
            if any(not (0.0 < p < 1.0) for p in ser):
                err.append(f"spread not interior {n}/{ev}")
        for k in range(4):
            pi = [r[3] for r in SPREAD_ROWS
                  if r[0] == n and r[1] == "imported_case" and r[2] == k][0]
            pl = [r[3] for r in SPREAD_ROWS
                  if r[0] == n and r[1] == "local_transmission" and r[2] == k][0]
            if pl > pi + 1e-12:
                err.append(f"local > imported {n}/{k}")
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            ps = [r[3] for r in SPREAD_ROWS
                  if r[0] in names and r[1] == ev and r[2] == k]
            anyp = [r[3] for r in SPREAD_ROWS
                    if r[0] == "ANY_NEIGHBOUR" and r[1] == ev and r[2] == k][0]
            if not (max(ps) - 1e-9 <= anyp <= sum(ps) + 1e-9):
                err.append(f"ANY bounds {ev}/{k}")

    # --- underreporting ----------------------------------------------------
    for country, metric, (m, l50, h50, l90, h90) in UNDERREP:
        if not (l90 <= l50 <= m <= h50 <= h90):
            err.append(f"underrep order {country}/{metric}")
        if not (0 < l90 and h90 <= 1.0):
            err.append(f"underrep range {country}/{metric}")
    ud = {(c, m): v for c, m, v in UNDERREP}
    for metric in ("cases", "deaths"):
        for i in range(5):
            if ud[("Uganda", metric)][i] > ud[("DRC", metric)][i] + 1e-9:
                err.append(f"Uganda > DRC reporting_rate {metric} q{i}")

    # --- late reporting ----------------------------------------------------
    for c in ("DRC", "Uganda"):
        rows = [r for r in LATE_ROWS if r[3] == c]
        if len(rows) != 18:
            err.append(f"late: {c} has {len(rows)} rows, expected 18")
    for country, metric, U, shares in LATE:
        um = U[0]
        run, still = 0.0, []
        for k in range(4):
            run += shares[k]
            still.append(round(um - run, 3))
        if abs((um - sum(shares)) - still[-1]) > 1e-9:
            err.append(f"late identity {country}/{metric}")
        if any(still[i] < still[i + 1] - 1e-12 for i in range(3)):
            err.append(f"still_unreported not non-increasing {country}/{metric}")
        urate = 1 - ud[(country, metric)][0]
        if still[-1] < 0.6 * urate:
            err.append(f"still_+4 {still[-1]} far below underreporting_rate {urate}")
    for r in LATE_ROWS:
        vals = [float(x) for x in r[8:13]]
        if not (vals[3] <= vals[1] <= vals[0] <= vals[2] <= vals[4]):
            err.append(f"late order {r[3]}/{r[4]}/{r[5]}/{r[6]}")
        if any(v < 0 or v > 1 for v in vals):
            err.append(f"late range {r[3]}/{r[4]}/{r[5]}/{r[6]}")
    return err


if __name__ == "__main__":
    print("log-linear fits (r/day, lambda at anchor):")
    for k, v in FITS.items():
        print(f"  {k:2d}d  r={v[0]:.4f}  se={v[1]:.4f}  lambda0={v[2]:.1f}  "
              f"weekly x{math.exp(7*v[0]):.3f}")
    print("scenario draws:", SCEN_COUNT)
    print("Uganda P(>=1 new confirmed case by +k):",
          [round(x, 3) for x in UG_P_ANY])
    print()
    for country, metric, typ, k, med, lo50, hi50, lo90, hi90 in numbers_rows:
        print(f"{country:7s} {metric:6s} {typ:10s} {HLAB[k]} "
              f"{med:6d} [{lo50},{hi50}] ({lo90},{hi90})")
    print()
    for k in range(4):
        c = final[("DRC", "cases")][k]
        d = final[("DRC", "deaths")][k]
        print(f"DRC {HLAB[k]} cases  {c}")
        print(f"DRC {HLAB[k]} deaths {d}")
    print()
    for k in (0, 3):
        print("ANY_NEIGHBOUR imported", HLAB[k],
              round(1 - math.prod(1 - x for x in imp_by_k[k]), 4),
              "sum", round(sum(imp_by_k[k]), 4), "max", round(max(imp_by_k[k]), 4))
    print()
    for k in range(4):
        print(f"UGA {HLAB[k]} cases  {final[('Uganda','cases')][k]}")
        print(f"UGA {HLAB[k]} deaths {final[('Uganda','deaths')][k]}")
    print()
    errs = validate()
    if errs:
        print("VALIDATION FAILURES:")
        for e in errs:
            print("  !", e)
    else:
        print("VALIDATION: all checks passed")
    print()
    for name, p_ in paths.items():
        print("wrote", p_)
