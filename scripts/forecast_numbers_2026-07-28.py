#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED CONFIRMED cases and deaths
for the 2026 Bundibugyo virus disease (BDBV) outbreak: DR Congo and Uganda.

forecast_date : 2026-07-28

DATA (all in-repo; no remembered numbers)
  DRC    : data/processed/DRC_numerical_data_daily.csv
           (INSP/COUSP national sitreps mirrored from
            https://github.com/INRB-UMIE/BDBV2026-Data ; see
            data/processed/DRC_numerical_data_daily_metadata.json)
  Uganda : data/processed/uganda/numerical_data_uganda_cases.csv
           data/processed/uganda/numerical_data_uganda_numerical_values.csv
           (Uganda MoH Ebola dashboard, as-of 2026-07-21)
  Qualitative: data/{context,spread,npi,pharma}-summaries/*.json

METHOD (external, cited in the reasoning file)
  * Log-linear (exponential) growth fitted to weekly reported confirmed cases,
    then stochastic forward simulation of a daily rate with a damping weekly
    log-growth AR(1) and negative-binomial observation noise.
    -- log-linear growth + simulation of future incidence:
       Nouvellet et al., Epidemics 2018;22:29-35, doi:10.1016/j.epidem.2017.02.012
    -- negative-binomial autoregression at 1/2/4/8-week horizons for EVD in DRC:
       Kelly et al., PLoS Negl Trop Dis 2019;13(8):e0007512
    -- reporting-delay / right-truncation caution and interval widening beyond
       2 weeks: Funk et al., Epidemics 2019 (N Kivu real-time forecasting)
  * r -> R conversion with a gamma generation interval
    (mean 15.4 d, sd 9.3 d; Nash et al., Lancet Infect Dis 2024 systematic
     review, PMC7616620) -- diagnostic only, not used to drive the forecast.
  * Deaths projected from cases with a data-estimated weekly incident
    case-fatality ratio (new deaths / new cases in the same reporting week);
    naive real-time cumulative CFR is known to under-estimate the true CFR
    (Nishiura/CFR-delay literature, e.g. cfr R package vignette).

OUTPUT
  forecasts/numbers/2026-07-28_full.csv
"""

import csv, math, bisect, datetime as dt, os, sys
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
RNG = np.random.default_rng(20260728)
NSIM = 200_000

FORECAST_DATE = dt.date(2026, 7, 28)
HORIZON_DATES = [dt.date(2026, 8, 2), dt.date(2026, 8, 9),
                 dt.date(2026, 8, 16), dt.date(2026, 8, 23)]  # Sunday week-endings

# ----------------------------------------------------------------------------
# 1. DRC evidence
# ----------------------------------------------------------------------------
rows = list(csv.DictReader(open(f"{ROOT}/data/processed/DRC_numerical_data_daily.csv")))
obs = {dt.date.fromisoformat(r["date"]):
       (int(r["national_cumulative_confirmed_cases"]),
        int(r["national_cumulative_confirmed_deaths"])) for r in rows}
days = sorted(obs)
d_first, DRC_ANCHOR_DATE = days[0], days[-1]
DRC_C0, DRC_D0 = obs[DRC_ANCHOR_DATE]

# linear interpolation across the 6 missing sitrep days
full, cur = {}, d_first
while cur <= DRC_ANCHOR_DATE:
    if cur in obs:
        full[cur] = obs[cur]
    else:
        i = bisect.bisect_left(days, cur); a, b = days[i-1], days[i]
        f = (cur - a).days / (b - a).days
        full[cur] = (obs[a][0] + f*(obs[b][0]-obs[a][0]),
                     obs[a][1] + f*(obs[b][1]-obs[a][1]))
    cur += dt.timedelta(days=1)


def week_new(sun_end):
    a = full[sun_end - dt.timedelta(days=7)]; b = full[sun_end]
    return b[0]-a[0], b[1]-a[1]


# Weekly (Mon-Sun) reported new confirmed cases/deaths, ending before the
# 22 Jul 2026 database harmonisation.
WEEK_ENDS = [dt.date(2026, 6, 7) + dt.timedelta(days=7*k) for k in range(7)]
wk_cases = np.array([week_new(w)[0] for w in WEEK_ENDS])
wk_deaths = np.array([week_new(w)[1] for w in WEEK_ENDS])

x = np.arange(len(wk_cases)); y = np.log(wk_cases)
b1, b0 = np.polyfit(x, y, 1)
resid = y - (b0 + b1*x)
s_res = float(np.sqrt((resid**2).sum() / (len(x)-2)))
se_b1 = s_res / math.sqrt(((x - x.mean())**2).sum())
r_day = b1 / 7.0
gi_mu, gi_sd = 15.4, 9.3                       # Nash et al. serial interval
a_gi, sc_gi = (gi_mu/gi_sd)**2, gi_sd**2/gi_mu
R_eff = (1 - r_day*sc_gi)**(-a_gi)

# --- 22 Jul 2026 harmonisation (Ituri + North Kivu provincial databases) -----
c21, d21 = full[dt.date(2026, 7, 21)]
c22, d22 = full[dt.date(2026, 7, 22)]
ord22_c = (full[dt.date(2026,7,21)][0]-full[dt.date(2026,7,20)][0]
           + full[dt.date(2026,7,23)][0]-c22) / 2
lump_c = (c22 - c21) - ord22_c
uplift_all = c22 / c21                                   # whole-outbreak basis
flow_4wk = c21 - full[dt.date(2026, 6, 23)][0]
uplift_4wk = 1 + lump_c / flow_4wk                       # last-4-week basis

# --- current weekly level ----------------------------------------------------
# (a) post-harmonisation running rate, corrected for day-of-week
dow = {i: [] for i in range(7)}
cur = dt.date(2026, 6, 22)
while cur <= DRC_ANCHOR_DATE:
    if cur != dt.date(2026, 7, 22):
        p = full[cur - dt.timedelta(days=1)]
        dow[cur.weekday()].append(full[cur][0] - p[0])
    cur += dt.timedelta(days=1)
allv = [v for L in dow.values() for v in L]
gmean = np.mean(allv)
tfs = np.mean([np.mean(dow[3]), np.mean(dow[4]), np.mean(dow[5])]) / gmean
post = full[dt.date(2026, 7, 25)][0] - full[dt.date(2026, 7, 22)][0]
lvl_a = post / 3 * 7 / tfs
# (b) last complete pre-harmonisation week, completeness-uplifted, grown 1 week
lvl_b = wk_cases[-1] * uplift_4wk * math.exp(b1)
lvl_c = wk_cases[-1] * uplift_all * math.exp(b1)
LVL_REF = float(np.mean([lvl_a, lvl_b, lvl_c]))          # cases / week
REF_DATE = dt.date(2026, 7, 23)                          # midpoint of 20-26 Jul

# --- weekly incident CFR -----------------------------------------------------
psi_weeks = wk_deaths[-4:] / wk_cases[-4:]
psi_post = (full[dt.date(2026,7,25)][1]-full[dt.date(2026,7,22)][1]) / post
PSI_REF = 0.48                    # centred between the 4-week mean and the
                                  # post-harmonisation 3-day ratio (see below)
LUMP_PSI = (d22 - d21 - (psi_weeks.mean()*ord22_c)) / lump_c  # harmonisation lump CFR

# ----------------------------------------------------------------------------
# 2. DRC simulation
# ----------------------------------------------------------------------------
BLOCKS = []
start = DRC_ANCHOR_DATE + dt.timedelta(days=1)
for h in HORIZON_DATES:
    BLOCKS.append((start, h, (h - start).days + 1))
    start = h + dt.timedelta(days=1)

MU_REF_SD   = 0.11     # log-sd on the current weekly level
G1_MEAN     = math.log(1.09)   # week-1 weekly growth factor (central)
G1_SD       = 0.11
G_DAMP      = 0.85     # AR(1) damping of weekly log-growth toward 0
G_EPS       = 0.085    # innovation sd on weekly log-growth
NB_SIZE_C   = 118      # obs. overdispersion, cases   (CV ~ 10% at mu=650)
NB_SIZE_D   = 90       # obs. overdispersion, deaths
P_DUMP      = 0.20     # per-block prob. of a further harmonisation backlog dump
DUMP_MED    = 100.0
DUMP_LSD    = 0.90
P_TURN      = 0.12     # prob. the response takes hold and the curve turns
TURN_MEAN   = -0.22    # extra weekly log-growth from block 2 in that regime
TURN_SD     = 0.08
PSI_LSD     = 0.12     # between-sim level uncertainty on the incident CFR
PSI_WK_LSD  = 0.09     # within-sim week-to-week wobble
PSI_LO, PSI_HI = 0.33, 0.70


def nbinom(mu, size, rng):
    """Negative binomial with mean mu and dispersion `size` (gamma-Poisson)."""
    mu = np.maximum(mu, 1e-9)
    lam = rng.gamma(shape=size, scale=mu/size)
    return rng.poisson(lam)


mu_ref_day = LVL_REF/7 * np.exp(RNG.normal(0, MU_REF_SD, NSIM))
g = np.empty((NSIM, 4))
g[:, 0] = RNG.normal(G1_MEAN, G1_SD, NSIM)
for k in range(1, 4):
    g[:, k] = G_DAMP*g[:, k-1] + RNG.normal(0, G_EPS, NSIM)
# minority "control takes hold" regime: fattens the lower tail without moving
# the median, so a genuine turning point inside the horizon is not excluded.
turn = RNG.random(NSIM) < P_TURN
shift = np.where(turn, RNG.normal(TURN_MEAN, TURN_SD, NSIM), 0.0)
for k in range(1, 4):
    g[:, k] += shift*k/3.0

psi_lvl = np.clip(PSI_REF*np.exp(RNG.normal(0, PSI_LSD, NSIM)), PSI_LO, PSI_HI)

new_c = np.zeros((NSIM, 4)); new_d = np.zeros((NSIM, 4))
logmul = np.zeros(NSIM)          # cumulative daily log-growth since REF_DATE
day = REF_DATE
# advance the multiplier from REF_DATE to the day before the first block
while day < BLOCKS[0][0]:
    logmul += g[:, 0]/7.0
    day += dt.timedelta(days=1)

for k, (bs, be, n) in enumerate(BLOCKS):
    exp_c = np.zeros(NSIM)
    d = bs
    while d <= be:
        exp_c += mu_ref_day*np.exp(logmul)
        logmul += g[:, k]/7.0
        d += dt.timedelta(days=1)
    c = nbinom(exp_c, NB_SIZE_C, RNG).astype(float)
    psi_k = np.clip(psi_lvl*np.exp(RNG.normal(0, PSI_WK_LSD, NSIM)), PSI_LO, PSI_HI)
    dd = nbinom(psi_k*c, NB_SIZE_D, RNG).astype(float)
    # further retrospective harmonisation / backlog integration
    dump = RNG.random(NSIM) < P_DUMP
    lump = np.where(dump, RNG.lognormal(math.log(DUMP_MED), DUMP_LSD, NSIM), 0.0)
    lump = np.round(lump)
    lump_d = np.round(lump*np.clip(RNG.normal(0.60, 0.10, NSIM), 0.25, 0.90))
    new_c[:, k] = c + lump
    new_d[:, k] = dd + lump_d

cum_c = DRC_C0 + np.cumsum(new_c, axis=1)
cum_d = DRC_D0 + np.cumsum(new_d, axis=1)
# deaths can never exceed cases
cum_d = np.minimum(cum_d, cum_c)
new_d = np.diff(np.concatenate([np.full((NSIM, 1), DRC_D0), cum_d], axis=1), axis=1)

# ----------------------------------------------------------------------------
# 3. Uganda
# ----------------------------------------------------------------------------
ug_rows = list(csv.DictReader(open(
    f"{ROOT}/data/processed/uganda/numerical_data_uganda_cases.csv")))
ug_snap = list(csv.DictReader(open(
    f"{ROOT}/data/processed/uganda/numerical_data_uganda_numerical_values.csv")))[0]
UG_ANCHOR_DATE = dt.date.fromisoformat(ug_snap["date"])
UG_C0 = int(ug_snap["cumulative_confirmed_cases"])
UG_D0 = int(ug_snap["cumulative_deaths"])
UG_LAST_CASE = max(dt.date.fromisoformat(r["date"]) for r in ug_rows
                   if int(r["new_confirmed_cases"]) > 0)

UG_BLOCKS = []
start = UG_ANCHOR_DATE + dt.timedelta(days=1)
for h in HORIZON_DATES:
    UG_BLOCKS.append((start, h, (h - start).days + 1))
    start = h + dt.timedelta(days=1)

# importation hazard per week (see reasoning): 1 importation in the ~8 weeks
# since Uganda's border package took effect -> ~0.12/wk; scaled down slightly
# for 0 events in the last 4.3 wk and up across the horizon for the growing
# DRC border-zone incidence (Mahagi/Ariwara/Aru/Tchomia/Boga all active).
UG_LAM_WK = [0.09, 0.10, 0.11, 0.12]
UG_CLUST_MEAN, UG_CLUST_SIZE = 1.5, 0.4     # secondary cases per importation
# per-case death probability: 60% Uganda's own record - Beta(2+.5, 18+.5)
# posterior on 2/20, achieved with early isolation at the Mulago ETU - and 40%
# the historical BDBV range (32% Uganda 2007, 55% DRC 2012; CDC outbreak
# history), because a fresh importation may present late.
_mix = RNG.random(NSIM) < 0.60
UG_P_DEATH = np.where(_mix, RNG.beta(2.5, 18.5, NSIM), RNG.beta(3.2, 4.8, NSIM))

ug_new_c = np.zeros((NSIM, 4)); ug_new_d = np.zeros((NSIM, 4))
for k, (bs, be, n) in enumerate(UG_BLOCKS):
    lam = UG_LAM_WK[k]*n/7.0
    ev = RNG.poisson(lam, NSIM)
    tot = np.zeros(NSIM)
    m = ev.max()
    for j in range(1, m+1):
        sel = ev >= j
        sec = nbinom(np.full(sel.sum(), UG_CLUST_MEAN), UG_CLUST_SIZE, RNG)
        tot[sel] += 1 + sec
    ug_new_c[:, k] = tot
    ug_new_d[:, k] = RNG.binomial(tot.astype(int), UG_P_DEATH)

ug_cum_c = UG_C0 + np.cumsum(ug_new_c, axis=1)
ug_cum_d = UG_D0 + np.cumsum(ug_new_d, axis=1)
ug_cum_d = np.minimum(ug_cum_d, ug_cum_c)
ug_new_d = np.diff(np.concatenate([np.full((NSIM, 1), UG_D0), ug_cum_d], axis=1), axis=1)

# ----------------------------------------------------------------------------
# 4. Write CSV
# ----------------------------------------------------------------------------
QS = [0.50, 0.25, 0.75, 0.05, 0.95]


def q(arr):
    v = np.quantile(arr, QS)
    v = np.round(v).astype(int)
    med, lo50, hi50, lo90, hi90 = v
    lo90 = min(lo90, lo50); lo50 = min(lo50, med)
    hi50 = max(hi50, med);  hi90 = max(hi90, hi50)
    return [max(0, int(z)) for z in (med, lo50, hi50, lo90, hi90)]


HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
          "horizon,horizon_date,median,lo50,hi50,lo90,hi90").split(",")


def order(v):
    med, lo50, hi50, lo90, hi90 = v
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    return [max(0, int(z)) for z in (med, lo50, hi50, lo90, hi90)]


out = []
spec = [("DRC", DRC_ANCHOR_DATE, DRC_C0, DRC_D0, new_c, cum_c, new_d, cum_d),
        ("Uganda", UG_ANCHOR_DATE, UG_C0, UG_D0,
         ug_new_c, ug_cum_c, ug_new_d, ug_cum_d)]
for country, anchor, c0, d0, nc, cc, nd, cd in spec:
    for metric, a0, (narr, carr) in [("cases", c0, (nc, cc)),
                                     ("deaths", d0, (nd, cd))]:
        qn = [q(narr[:, k]) for k in range(4)]
        qc = [q(carr[:, k]) for k in range(4)]

        # (i) intervals on the weekly increment must never narrow with horizon
        for k in range(1, 4):
            qn[k][1] = min(qn[k][1], qn[k-1][1])      # lo50 running min
            qn[k][3] = min(qn[k][3], qn[k-1][3])      # lo90 running min
            qn[k][2] = max(qn[k][2], qn[k-1][2])      # hi50 running max
            qn[k][4] = max(qn[k][4], qn[k-1][4])      # hi90 running max
        qn = [order(v) for v in qn]

        # (ii) cumulative median == anchor + running sum of weekly-new medians
        run = a0
        for k in range(4):
            run += qn[k][0]
            qc[k][0] = run
        # (iii) cumulative bounds: >= anchor, correctly ordered, monotone in
        #       horizon, and never narrower than at the previous horizon
        for k in range(4):
            qc[k] = order(qc[k])
            qc[k] = [max(a0, z) for z in qc[k]]
        for k in range(1, 4):
            qc[k][3] = max(qc[k][3], a0)
            for j in (1, 2, 3, 4):
                qc[k][j] = max(qc[k][j], 0)
            # widths must not shrink
            if qc[k][2]-qc[k][1] < qc[k-1][2]-qc[k-1][1]:
                qc[k][2] = qc[k][1] + (qc[k-1][2]-qc[k-1][1])
            if qc[k][4]-qc[k][3] < qc[k-1][4]-qc[k-1][3]:
                qc[k][4] = qc[k][3] + (qc[k-1][4]-qc[k-1][3])
            qc[k] = order(qc[k])

        for typ, qq in [("new", qn), ("cumulative", qc)]:
            for k, h in enumerate(HORIZON_DATES):
                out.append([FORECAST_DATE.isoformat(), anchor.isoformat(),
                            (h - anchor).days, country, metric, typ,
                            f"+{k+1}", h.isoformat()] + qq[k])

path = f"{ROOT}/forecasts/numbers/{FORECAST_DATE.isoformat()}_full.csv"
with open(path, "w", newline="") as f:
    w = csv.writer(f); w.writerow(HEADER); w.writerows(out)

# ---------------------------- self-check ------------------------------------
def selfcheck(csv_path):
    rr = list(csv.DictReader(open(csv_path)))
    errs = []
    hdr = ",".join(HEADER)
    with open(csv_path) as f:
        if f.readline().strip() != hdr:
            errs.append("header mismatch")
    anchors = {"DRC": (DRC_C0, DRC_D0), "Uganda": (UG_C0, UG_D0)}
    for c in anchors:
        n = sum(1 for r in rr if r["country"] == c)
        if n != 16:
            errs.append(f"{c}: {n} rows (expect 16)")
    for r in rr:
        v = [int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
        if any(z < 0 for z in v):
            errs.append(f"negative: {r}")
        if not (v[0] <= v[1] <= v[2] <= v[3] <= v[4]):
            errs.append(f"order: {r}")
    for c in anchors:
        for metric in ("cases", "deaths"):
            a0 = anchors[c][0 if metric == "cases" else 1]
            nw = [int(x["median"]) for x in rr if x["country"] == c
                  and x["metric"] == metric and x["type"] == "new"]
            cu = [int(x["median"]) for x in rr if x["country"] == c
                  and x["metric"] == metric and x["type"] == "cumulative"]
            run = a0
            for k in range(4):
                run += nw[k]
                if cu[k] != run:
                    errs.append(f"{c}/{metric} cum!=anchor+sum at +{k+1}: "
                                f"{cu[k]} vs {run}")
            lows = [int(x["lo90"]) for x in rr if x["country"] == c
                    and x["metric"] == metric and x["type"] == "cumulative"]
            if any(z < a0 for z in lows):
                errs.append(f"{c}/{metric} cumulative lo90 < anchor")
            for typ in ("new", "cumulative"):
                w90 = [int(x["hi90"])-int(x["lo90"]) for x in rr
                       if x["country"] == c and x["metric"] == metric
                       and x["type"] == typ]
                w50 = [int(x["hi50"])-int(x["lo50"]) for x in rr
                       if x["country"] == c and x["metric"] == metric
                       and x["type"] == typ]
                for w, nm in ((w90, "90%"), (w50, "50%")):
                    if any(w[k] < w[k-1] for k in range(1, 4)):
                        errs.append(f"{c}/{metric}/{typ} {nm} band narrows: {w}")
    # implied cumulative CFR band
    for c in anchors:
        cc = {x["horizon"]: x for x in rr if x["country"] == c
              and x["metric"] == "cases" and x["type"] == "cumulative"}
        dd = {x["horizon"]: x for x in rr if x["country"] == c
              and x["metric"] == "deaths" and x["type"] == "cumulative"}
        for h in ("+1", "+2", "+3", "+4"):
            print(f"  implied cum CFR {c} {h}: median "
                  f"{int(dd[h]['median'])/int(cc[h]['median']):.3f}  "
                  f"(hi90 deaths / lo90 cases "
                  f"{int(dd[h]['hi90'])/int(cc[h]['lo90']):.3f}; "
                  f"lo90 deaths / hi90 cases "
                  f"{int(dd[h]['lo90'])/int(cc[h]['hi90']):.3f})")
    return errs


print("\n--- self-check ---")
problems = selfcheck(path)
print("  PASS" if not problems else "  FAIL:\n   " + "\n   ".join(problems))

# ----------------------------------------------------------------------------
# 5. Diagnostics
# ----------------------------------------------------------------------------
print("="*78)
print("DRC evidence")
print(f"  anchor {DRC_ANCHOR_DATE}: confirmed cases {DRC_C0}, deaths {DRC_D0}, "
      f"cum CFR {DRC_D0/DRC_C0:.3f}")
print(f"  weekly new confirmed cases (Mon-Sun), wk-ends {WEEK_ENDS[0]}..{WEEK_ENDS[-1]}:")
print("   ", [round(float(v),1) for v in wk_cases])
print(f"  log-linear slope {b1:.4f}/wk (SE {se_b1:.4f}) -> factor "
      f"{math.exp(b1):.3f} [{math.exp(b1-1.96*se_b1):.3f},{math.exp(b1+1.96*se_b1):.3f}]"
      f"; r={r_day:.4f}/d; Td={math.log(2)/r_day:.1f} d; resid log-sd {s_res:.3f}")
print(f"  R_eff (gamma GI mean {gi_mu} sd {gi_sd}) = {R_eff:.2f}")
print(f"  22 Jul harmonisation: +{c22-c21:.0f} cases / +{d22-d21:.0f} deaths; "
      f"imputed ordinary day {ord22_c:.0f} -> backlog lump {lump_c:.0f} cases "
      f"(lump CFR {LUMP_PSI:.2f})")
print(f"  completeness uplift: whole-outbreak {uplift_all:.3f}, last-4-wk {uplift_4wk:.3f}")
print(f"  DOW factor Thu/Fri/Sat = {tfs:.3f}")
print(f"  current weekly level estimates: (a) post-harm DOW-corr {lvl_a:.0f}, "
      f"(b) 4wk-uplift x growth {lvl_b:.0f}, (c) all-uplift x growth {lvl_c:.0f} "
      f"-> LVL_REF {LVL_REF:.0f}/wk at {REF_DATE}")
print(f"  weekly incident CFR last 4 pre-harm weeks {np.round(psi_weeks,3)} "
      f"(mean {psi_weeks.mean():.3f}); post-harm 3-day {psi_post:.3f}; used {PSI_REF}")
print(f"  central weekly growth factors: "
      f"{[round(float(np.exp(np.mean(g[:,k]))),3) for k in range(4)]}")
print("\nDRC blocks:", [(str(a), str(b), n) for a, b, n in BLOCKS])
for k, h in enumerate(HORIZON_DATES):
    print(f"  +{k+1} {h}  newC {q(new_c[:,k])}  cumC {q(cum_c[:,k])} | "
          f"newD {q(new_d[:,k])}  cumD {q(cum_d[:,k])} | "
          f"implied cum CFR med {np.median(cum_d[:,k]/cum_c[:,k]):.3f} "
          f"[{np.quantile(cum_d[:,k]/cum_c[:,k],0.05):.3f},"
          f"{np.quantile(cum_d[:,k]/cum_c[:,k],0.95):.3f}]")
print("\nUganda")
print(f"  anchor {UG_ANCHOR_DATE}: cases {UG_C0}, deaths {UG_D0}; "
      f"last confirmed case {UG_LAST_CASE}; 42-day countdown from 2026-07-16")
print(f"  P(>=1 new confirmed case by +4) = "
      f"{float((ug_cum_c[:,3] > UG_C0).mean()):.3f}")
for k, h in enumerate(HORIZON_DATES):
    print(f"  +{k+1} {h}  newC {q(ug_new_c[:,k])}  cumC {q(ug_cum_c[:,k])} | "
          f"newD {q(ug_new_d[:,k])}  cumD {q(ug_cum_d[:,k])}")
print(f"\nwrote {path}  ({len(out)} rows)")
