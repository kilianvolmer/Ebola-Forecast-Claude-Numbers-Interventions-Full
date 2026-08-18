#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED laboratory-CONFIRMED cases and
confirmed deaths for the 2026 Bundibugyo virus disease (BDBV) outbreak.

forecast_date : 2026-08-18 (Tuesday, from the run context)
Countries     : DRC (ongoing transmission) and Uganda (closed 2026-07-28 -> re-introduction hazard)
Output        : forecasts/numbers/2026-08-18_full.csv
Reasoning     : reasoning/2026-08-18_numbers-forecast-full.md

ALL outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv          (INSP sitrep daily cumulative series)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance / INSP post + PDF URLs)
  data/spread-summaries/spread_summary.json            (INSP N deg 080-093, Africa CDC No. 74-85, WHO 11-12)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
Method/parameters from the literature are cited in the reasoning file.  No current-outbreak
number is taken from the web and no number is taken from memory.

Run:  python3 forecasts/numbers/2026-08-18_numbers_model.py
"""

import csv
import json
import os
import sys
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = date(2026, 8, 18)
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-08-18_full.csv")
SEED = 20260818
NDRAW = 400_000

rng = np.random.default_rng(SEED)


def hr(t=""):
    print("\n" + "=" * 100)
    if t:
        print(t)
        print("=" * 100)


# ----------------------------------------------------------------------------------------------
# 1. DRC daily cumulative CONFIRMED cases / deaths, with the repository's own repairs
# ----------------------------------------------------------------------------------------------
hr("1. DRC daily series: load, repair, verify")

raw = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        d = date.fromisoformat(row["date"])
        raw[d] = row

# (a) 2026-08-06 is a mis-parse of INSP N deg 084's header grid (5 provinces / 53 health zones /
#     3 / 4 / 2), not cumulative counts.  Dropped.  True 6 Aug values recovered in (d).
DROP = [date(2026, 8, 6)]

# (b) The row labelled 2026-08-08 carries 4209/1916/828, which spread_summary.json attributes to
#     INSP N deg 085 "for the reporting day of 7 August 2026" (and Africa CDC brief No. 82, same
#     reporting date).  8 August is 4294/1960 (INSP N deg 086 / Africa CDC No. 83).  Re-date it.
# (c) 2026-08-12/13/14: the columns national_cumulative_confirmed_deaths and
#     national_cumulative_recovered_cases are swapped in the scrape (634/749/777 in the deaths slot,
#     2184/2214/2272 in the recovered slot).  spread_summary.json gives INSP N deg 090/091/092
#     national confirmed deaths as 2184 / 2214 / 2272 exactly, and they interpolate 2128 (11 Aug)
#     -> 2325 (15 Aug) monotonically.  Use the swapped values as deaths.
# (d) Gap fills, every value quoted verbatim from spread_summary.json:
#       5 Aug  INSP N deg 083 / Africa CDC No. 80 : 4053 / 1850   (Africa CDC prints 1851; INSP used)
#       6 Aug  INSP N deg 084 / Africa CDC No. 81 : 4120 / 1887
#       8 Aug  INSP N deg 086 / Africa CDC No. 83 : 4294 / 1960
CASES = {}
DEATHS = {}
for d, row in raw.items():
    if d in DROP:
        continue
    c = row["national_cumulative_confirmed_cases"]
    k = row["national_cumulative_confirmed_deaths"]
    r = row["national_cumulative_recovered_cases"]
    if d in (date(2026, 8, 12), date(2026, 8, 13), date(2026, 8, 14)):
        k = r  # repair (c)
    if d == date(2026, 8, 8):
        d = date(2026, 8, 7)  # repair (b)
    if c:
        CASES[d] = int(c)
    if k:
        DEATHS[d] = int(k)

for d, c, k in [(date(2026, 8, 5), 4053, 1850),
                (date(2026, 8, 6), 4120, 1887),
                (date(2026, 8, 8), 4294, 1960)]:
    CASES[d], DEATHS[d] = c, k

ANCHOR_DATE = max(CASES)
ANCHOR_CASES = CASES[ANCHOR_DATE]
ANCHOR_DEATHS = DEATHS[ANCHOR_DATE]
assert ANCHOR_DATE == date(2026, 8, 15), ANCHOR_DATE
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (4945, 2325)

# Provincial recomposition at the anchor (INSP N deg 093, reporting day 15 Aug, via spread_summary.json)
PROV = {  # province: (cases, deaths) at 2026-08-15
    "Ituri": (4194, 1838), "North Kivu": (596, 417), "Haut-Uele": (138, 62),
    "Tshopo": (13, 6), "South Kivu": (3, 1), "Bas Uele": (1, 1),
}
assert sum(v[0] for v in PROV.values()) == ANCHOR_CASES
assert sum(v[1] for v in PROV.values()) == ANCHOR_DEATHS
print(f"anchor {ANCHOR_DATE}  cases={ANCHOR_CASES}  deaths={ANCHOR_DEATHS}  "
      f"cumulative CFR={ANCHOR_DEATHS/ANCHOR_CASES:.3%}")
print("provincial sums check OK:", {k: v for k, v in PROV.items()})

# Daily new (cumulative differences) over the reconstructed run 2026-08-02 .. 2026-08-15
print("\nreporting day |  cum cases  new | cum deaths  new")
days = [d for d in sorted(CASES) if d >= date(2026, 8, 2)]
daily_new_cases, daily_new_deaths = {}, {}
for i, d in enumerate(days):
    if i:
        p = days[i - 1]
        daily_new_cases[d] = CASES[d] - CASES[p]
        daily_new_deaths[d] = DEATHS[d] - DEATHS[p]
        print(f"  {d}  |   {CASES[d]:5d} {daily_new_cases[d]:4d} |    {DEATHS[d]:5d} {daily_new_deaths[d]:4d}")
    else:
        print(f"  {d}  |   {CASES[d]:5d}    - |    {DEATHS[d]:5d}    -")
assert min(daily_new_cases.values()) >= 0 and min(daily_new_deaths.values()) >= 0

# ----------------------------------------------------------------------------------------------
# 2. Frame: Sunday week-endings, horizons, anchors
# ----------------------------------------------------------------------------------------------
hr("2. Frame")

# Reporting week-ending is Sunday: WHO's weekly external situation reports carry data "as of"
# 19 Jul, 26 Jul (report 11) and 2 Aug 2026 (report 12) - all Sundays.
h = FORECAST_DATE
while h.weekday() != 6:
    h += timedelta(days=1)
HORIZON_DATES = [h + timedelta(days=7 * i) for i in range(4)]
for d in HORIZON_DATES:
    assert d.weekday() == 6 and d >= FORECAST_DATE
print("forecast_date", FORECAST_DATE, "(weekday", FORECAST_DATE.weekday(), "= Tuesday)")
print("horizon dates ", [str(d) for d in HORIZON_DATES])

DRC_SPANS = [(HORIZON_DATES[0] - ANCHOR_DATE).days] + [7, 7, 7]
DRC_DFA = [(d - ANCHOR_DATE).days for d in HORIZON_DATES]
print(f"DRC   anchor {ANCHOR_DATE}: days_from_anchor {DRC_DFA}, window spans {DRC_SPANS} d")

# Uganda: MoH dashboard as-of 2026-07-28 gives 20 confirmed cases / 2 confirmed deaths; Africa CDC
# executive brief No. 83 for the reporting date 2026-08-08 gives continental totals 4314 cases /
# 1962 deaths = DRC 4294/1960 + Uganda 20/2, so the level is verified current to 2026-08-08.
UG_ANCHOR_DATE = date(2026, 8, 8)
UG_CASES, UG_DEATHS = 20, 2
assert 4294 + UG_CASES == 4314 and 1960 + UG_DEATHS == 1962
UG_SPANS = [(HORIZON_DATES[0] - UG_ANCHOR_DATE).days] + [7, 7, 7]
UG_DFA = [(d - UG_ANCHOR_DATE).days for d in HORIZON_DATES]
print(f"Uganda anchor {UG_ANCHOR_DATE}: {UG_CASES} cases / {UG_DEATHS} deaths, "
      f"days_from_anchor {UG_DFA}, window spans {UG_SPANS} d")

# ----------------------------------------------------------------------------------------------
# 3. DRC growth read
# ----------------------------------------------------------------------------------------------
hr("3. DRC growth and CFR read")


def cum_on(d, series):
    """Cumulative on date d, linearly interpolated across missing sitrep days."""
    ks = sorted(series)
    if d in series:
        return float(series[d])
    lo = max([k for k in ks if k < d], default=None)
    hi = min([k for k in ks if k > d], default=None)
    if lo is None or hi is None:
        return float("nan")
    f = (d - lo).days / (hi - lo).days
    return series[lo] + f * (series[hi] - series[lo])


WEEK_ENDS = [date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2), date(2026, 8, 9)]
# WHO weekly external situation report 11 flagged 272 retrospective cases / 174 retrospective
# deaths inside the week ending 2026-07-26 (the 22 July DHIS2 harmonisation).  Removed from that
# week only; report 12 recorded 540/270 for the following week with NO retrospective component.
BACKLOG = {date(2026, 7, 26): (272, 174)}

print("week ending    new cases  new deaths   adj.cases  adj.deaths   ratio    psi")
wk_c, wk_k, rows = [], [], []
for we in WEEK_ENDS:
    c = cum_on(we, CASES) - cum_on(we - timedelta(days=7), CASES)
    k = cum_on(we, DEATHS) - cum_on(we - timedelta(days=7), DEATHS)
    ac, ak = c - BACKLOG.get(we, (0, 0))[0], k - BACKLOG.get(we, (0, 0))[1]
    ratio = ac / wk_c[-1] if wk_c else float("nan")
    wk_c.append(ac); wk_k.append(ak)
    rows.append((we, c, k, ac, ak, ratio, ak / ac))
    print(f"  {we}     {c:6.0f}      {k:6.0f}      {ac:6.0f}      {ak:6.0f}   {ratio:6.3f}  {ak/ac:6.3f}")

# Partial week ending 2026-08-16: 6 of 7 days observed (10-15 Aug), scaled to 7 days.
part_c = CASES[ANCHOR_DATE] - CASES[date(2026, 8, 9)]
part_k = DEATHS[ANCHOR_DATE] - DEATHS[date(2026, 8, 9)]
scal_c, scal_k = part_c * 7 / 6, part_k * 7 / 6
print(f"  2026-08-16 (6 d observed) {part_c:4.0f} cases {part_k:4.0f} deaths -> 7-day scaled "
      f"{scal_c:6.1f} / {scal_k:6.1f}   ratio {scal_c/wk_c[-1]:6.3f}  psi {scal_k/scal_c:6.3f}")
wk_c.append(scal_c); wk_k.append(scal_k)

# (i) log-linear fit on the 5 weekly values
x = np.arange(len(wk_c), dtype=float)
y = np.log(np.array(wk_c))
sw = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
iw = y.mean() - sw * x.mean()
res = y - (iw + sw * x)
mse = (res ** 2).sum() / (len(x) - 2)
se_w = np.sqrt(mse / ((x - x.mean()) ** 2).sum())
print(f"\n(i)  weekly log-linear fit: slope {sw:+.5f}/week (SE {se_w:.5f}) -> ratio "
      f"{np.exp(sw):.4f}/week, 95% CI [{np.exp(sw-3.182*se_w):.3f}, {np.exp(sw+3.182*se_w):.3f}]")
print(f"     fitted weekly level at w/e 2026-08-16: {np.exp(iw + sw*4):.0f} cases/week "
      f"({np.exp(iw + sw*4)/7:.1f}/day, centred on 2026-08-13)")

# (ii) log-linear fit on the 13 daily new-case counts 3-15 Aug
dd = sorted(daily_new_cases)
xd = np.array([(d - dd[0]).days for d in dd], dtype=float)
yd = np.log(np.array([daily_new_cases[d] for d in dd], dtype=float))
sd_ = ((xd - xd.mean()) * (yd - yd.mean())).sum() / ((xd - xd.mean()) ** 2).sum()
id_ = yd.mean() - sd_ * xd.mean()
resd = yd - (id_ + sd_ * xd)
msed = (resd ** 2).sum() / (len(xd) - 2)
se_d = np.sqrt(msed / ((xd - xd.mean()) ** 2).sum())
print(f"(ii) daily log-linear fit (13 pts, 3-15 Aug): slope {sd_:+.5f}/day (SE {se_d:.5f}) -> "
      f"{np.exp(7*sd_):.4f}/week, 95% CI [{np.exp(7*(sd_-2.201*se_d)):.3f}, "
      f"{np.exp(7*(sd_+2.201*se_d)):.3f}]; residual sd {np.sqrt(msed):.3f}")
print(f"     fitted daily rate on {ANCHOR_DATE}: {np.exp(id_ + sd_*xd[-1]):.1f} cases/day")

# (iii) level reads
lv = {
    "last 7 reported days 9-15 Aug": (CASES[ANCHOR_DATE] - CASES[date(2026, 8, 8)]) / 7,
    "last 6 days 10-15 Aug": part_c / 6,
    "last 4 days 12-15 Aug": (CASES[ANCHOR_DATE] - CASES[date(2026, 8, 11)]) / 4,
    "last 13 days 3-15 Aug": (CASES[ANCHOR_DATE] - CASES[date(2026, 8, 2)]) / 13,
    "weekly fit advanced to 15 Aug": np.exp(iw + sw * 4) / 7 * np.exp(sw * 2 / 7),
    "daily fit at 15 Aug": np.exp(id_ + sd_ * xd[-1]),
}
print("\n(iii) level reads (confirmed cases/day):")
for k_, v_ in lv.items():
    print(f"      {k_:34s} {v_:6.2f}")
# provincial recomposition 7 -> 15 Aug (8 days), endpoints both INSP and both summing to national
P7 = {"Ituri": 3636, "North Kivu": 470, "Haut-Uele": 91, "Tshopo": 9, "South Kivu": 3, "Bas Uele": 0}
assert sum(P7.values()) == 4209
print("      provincial recomposition 2026-08-07 -> 2026-08-15 (8 d):")
for p in PROV:
    print(f"        {p:12s} {P7[p]:5d} -> {PROV[p][0]:5d}  +{PROV[p][0]-P7[p]:4d}  "
          f"{(PROV[p][0]-P7[p])/8:6.2f}/day")
print(f"        {'TOTAL':12s} {4209:5d} -> {ANCHOR_CASES:5d}  +{ANCHOR_CASES-4209:4d}  "
      f"{(ANCHOR_CASES-4209)/8:6.2f}/day")

# Adopted central level and damped-trend growth.
LAM0 = 94.5            # confirmed cases/day, instantaneous, on 2026-08-15
R_WEEK = np.log(1.065)  # central weekly log-growth, damped from the fitted 1.0765 / 1.1379
PHI = 0.85              # damped-trend factor (Gardner & McKenzie 1985; usual range 0.80-0.98)
R_STEP = np.array([R_WEEK * PHI ** i for i in range(4)])
print(f"\nADOPTED  lambda_0 = {LAM0:.1f} cases/day on {ANCHOR_DATE}")
print(f"ADOPTED  central weekly growth {np.exp(R_WEEK):.4f}, damped by phi={PHI}: "
      f"{[round(float(np.exp(r)), 4) for r in R_STEP]}")

# central case path (daily integration)
def central_case_path(lam0, r_step, spans):
    out, lam = [], lam0
    for k, sp in enumerate(spans):
        g = r_step[k] / 7.0
        tot = 0.0
        for _ in range(sp):
            lam *= np.exp(g)
            tot += lam
        out.append(tot)
    return np.array(out)


CENTRAL = central_case_path(LAM0, R_STEP, DRC_SPANS)
print("central weekly-new cases:", np.round(CENTRAL, 1),
      "-> cumulative", np.round(ANCHOR_CASES + np.cumsum(CENTRAL), 0))

# R_eff diagnostic: Wallinga & Lipsitch 2007 Euler-Lotka relation R = 1/M(-r); gamma
# specialisation R = (1 + r*sd^2/mu)^(mu^2/sd^2)  (Park et al. 2019).
GI_MU, GI_SD = 15.4, 9.3   # serial interval used as generation interval (Nash et al. 2024)
def R_of(ratio_week):
    r = np.log(ratio_week) / 7.0
    return (1 + r * GI_SD ** 2 / GI_MU) ** (GI_MU ** 2 / GI_SD ** 2)


print("\nR_eff diagnostic (gamma GI mean 15.4 d, sd 9.3 d):")
for lab, rr in [("w/e 08-02 ratio 0.952", wk_c[2] / wk_c[1]),
                ("w/e 08-09 ratio", wk_c[3] / wk_c[2]),
                ("w/e 08-16 (scaled) ratio", wk_c[4] / wk_c[3]),
                ("weekly-fit slope", float(np.exp(sw))),
                ("daily-fit slope", float(np.exp(7 * sd_))),
                ("central path step 1", float(np.exp(R_WEEK)))]:
    print(f"   {lab:28s} ratio {rr:6.3f}  R_eff {R_of(rr):5.2f}")

# ---- CFR / incident death-to-case ratio -------------------------------------------------------
print("\nIncident death:case ratio psi (same window) and the lag-blended psi' used forward:")
BLEND = (0.65, 0.35)   # weight on current vs previous 7-day case rate
psis, psip = [], []
for i in range(1, len(wk_c)):
    blended = BLEND[0] * wk_c[i] + BLEND[1] * wk_c[i - 1]
    psis.append(wk_k[i] / wk_c[i])
    psip.append(wk_k[i] / blended)
    print(f"   week {i}: psi {wk_k[i]/wk_c[i]:.4f}   psi' (blended) {wk_k[i]/blended:.4f}")
for lab, a, b in [("last 7 d 9-15 Aug", date(2026, 8, 8), ANCHOR_DATE),
                  ("last 6 d 10-15 Aug", date(2026, 8, 9), ANCHOR_DATE),
                  ("last 4 d 12-15 Aug", date(2026, 8, 11), ANCHOR_DATE),
                  ("last 13 d 3-15 Aug", date(2026, 8, 2), ANCHOR_DATE)]:
    print(f"   {lab:20s} psi {(DEATHS[b]-DEATHS[a])/(CASES[b]-CASES[a]):.4f}")
PSI0 = 0.555
print(f"ADOPTED psi' = {PSI0:.3f}  (last two weekly psi' {psip[-2]:.3f}, {psip[-1]:.3f}; "
      f"three-week mean {np.mean(psip[-3:]):.3f})")
print(f"resolved-outcome CFR at anchor: {ANCHOR_DEATHS}/({ANCHOR_DEATHS}+1040) = "
      f"{ANCHOR_DEATHS/(ANCHOR_DEATHS+1040):.1%}  "
      f"({ANCHOR_CASES-ANCHOR_DEATHS-1040} confirmed cases with no recorded outcome)")

# ----------------------------------------------------------------------------------------------
# 4. DRC Monte-Carlo
# ----------------------------------------------------------------------------------------------
hr("4. DRC Monte-Carlo")

N = NDRAW
SD_STEP1 = 0.130     # step-1 log-level uncertainty
SD_RW = 0.130        # per-step random-walk innovation on log transmission (Funk et al. 2019)
SD_GROWTH = 0.040    # persistent per-path weekly growth-rate offset (fitted-slope SE ~0.021-0.105)
P_CTRL, D_CTRL = 0.15, -0.09   # "control takes hold" regime, from horizon +2
P_EXP, D_EXP = 0.12, +0.06     # "renewed expansion / urban seeding" regime, from horizon +2
P_DUMP, DUMP_MED, DUMP_SIG, DUMP_CFR = 0.12, 130.0, 0.70, 0.55
NB_CASES, NB_DEATHS = 100.0, 80.0
PSI_SD, PSI_RW, PSI_DRIFT = 0.09, 0.055, 0.004
CFR_LO, CFR_HI = 0.42, 0.57

gr_off = rng.normal(0.0, SD_GROWTH, N)
ctrl = rng.random(N) < P_CTRL
expa = (~ctrl) & (rng.random(N) < P_EXP / (1 - P_CTRL))
u = rng.normal(0.0, SD_STEP1, N)
psi = np.exp(np.log(PSI0) + rng.normal(0.0, PSI_SD, N))

# observed daily case rate over the 7 days before the anchor, for the death lag blend
prev_rate = (CASES[ANCHOR_DATE] - CASES[date(2026, 8, 8)]) / 7.0

lam = np.full(N, LAM0)
new_c = np.zeros((4, N))
new_k = np.zeros((4, N))
rate_prev = np.full(N, prev_rate)
cum_c = np.full(N, float(ANCHOR_CASES))
cum_k = np.full(N, float(ANCHOR_DEATHS))
CUM_C, CUM_K = np.zeros((4, N)), np.zeros((4, N))

for k in range(4):
    sp = DRC_SPANS[k]
    u = u + rng.normal(0.0, SD_RW, N) if k > 0 else u
    r = R_STEP[k] + gr_off
    if k >= 1:
        r = r + np.where(ctrl, D_CTRL, 0.0) + np.where(expa, D_EXP, 0.0)
    g = r / 7.0
    tot = np.zeros(N)
    for _ in range(sp):
        lam = lam * np.exp(g)
        tot += lam
    mean_c = tot * np.exp(u)

    # consolidation / backlog dump
    nd = rng.poisson(P_DUMP * sp / 7.0, N)
    dump = np.where(nd > 0, np.exp(np.log(DUMP_MED) + rng.normal(0, DUMP_SIG, N)) * nd, 0.0)
    mean_c = mean_c + dump

    obs_c = rng.negative_binomial(NB_CASES, NB_CASES / (NB_CASES + np.maximum(mean_c, 1e-9)))

    # deaths: psi' applied to the lag-blended case rate, plus dump-associated deaths
    psi = psi * np.exp(rng.normal(PSI_DRIFT, PSI_RW, N)) if k > 0 else psi
    rate_cur = np.maximum(obs_c - dump, 0.0) / sp
    mean_k = psi * (BLEND[0] * rate_cur + BLEND[1] * rate_prev) * sp + DUMP_CFR * dump
    obs_k = rng.negative_binomial(NB_DEATHS, NB_DEATHS / (NB_DEATHS + np.maximum(mean_k, 1e-9)))
    rate_prev = rate_cur

    cum_c = cum_c + obs_c
    cum_k = cum_k + obs_k
    # guard rail: cumulative reported CFR inside a data-supported band, deaths non-decreasing
    cum_k = np.clip(cum_k, np.maximum(CFR_LO * cum_c, CUM_K[k - 1] if k else ANCHOR_DEATHS),
                    CFR_HI * cum_c)
    cum_k = np.maximum(cum_k, CUM_K[k - 1] if k else ANCHOR_DEATHS)
    new_k[k] = cum_k - (CUM_K[k - 1] if k else ANCHOR_DEATHS)
    new_c[k] = obs_c
    CUM_C[k], CUM_K[k] = cum_c, cum_k

Q = [5, 25, 50, 75, 95]
print("horizon  span      new cases (5/25/50/75/95)              cum cases                 "
      "new deaths                 cum deaths            implied CFR")
drc = {}
for k in range(4):
    qc, qC = np.percentile(new_c[k], Q), np.percentile(CUM_C[k], Q)
    qk, qK = np.percentile(new_k[k], Q), np.percentile(CUM_K[k], Q)
    drc[k] = dict(nc=qc, cc=qC, nk=qk, ck=qK)
    print(f"  +{k+1}    {DRC_SPANS[k]}d  {np.round(qc,0)}  {np.round(qC,0)}  "
          f"{np.round(qk,0)}  {np.round(qK,0)}   {qK[2]/qC[2]:.1%}")

# ----------------------------------------------------------------------------------------------
# 5. Uganda: re-introduction hazard model
# ----------------------------------------------------------------------------------------------
hr("5. Uganda re-introduction hazard model")

HAZ_MED, HAZ_SIG = 0.085, 0.50     # weekly probability of >=1 newly confirmed case
CLUST = np.array([1, 2, 3, 4, 5, 6, 8, 12])
CLUSTP = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])
SPLIT = 0.60                       # share of a cluster confirmed in the introduction window
UG_CFR = 0.10                      # Uganda's own realised CFR, 2/20
assert abs(CLUSTP.sum() - 1) < 1e-12
print(f"weekly hazard LogNormal(median {HAZ_MED}, sigma {HAZ_SIG}) -> mean "
      f"{HAZ_MED*np.exp(HAZ_SIG**2/2):.4f}/week, 95th pct "
      f"{HAZ_MED*np.exp(1.645*HAZ_SIG):.4f}/week")
CASE_FREE_DAYS = (FORECAST_DATE - date(2026, 6, 21)).days
print(f"calibration: 0 importation-derived confirmations in the {CASE_FREE_DAYS} days since "
      f"Uganda's last confirmed case (2026-06-21) = {CASE_FREE_DAYS/7:.2f} weeks; "
      f"rule-of-three upper bound 3/{CASE_FREE_DAYS/7:.2f} = {3/(CASE_FREE_DAYS/7):.3f}/week")
print(f"E[cluster size] {float((CLUST*CLUSTP).sum()):.2f}; deaths ~ Binomial(cases, {UG_CFR})")

hz = np.exp(np.log(HAZ_MED) + rng.normal(0, HAZ_SIG, N))
ug_new_c = np.zeros((4, N))
carry = np.zeros(N)
for k in range(4):
    n_int = rng.poisson(np.minimum(hz * UG_SPANS[k] / 7.0, 5.0), N)
    size = np.zeros(N)
    mx = int(n_int.max())
    for j in range(1, mx + 1):
        m = n_int >= j
        size[m] += rng.choice(CLUST, size=m.sum(), p=CLUSTP)
    now = rng.binomial(size.astype(int), SPLIT)
    ug_new_c[k] = now + carry
    carry = size - now
ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=0)
ug_new_k = rng.binomial(ug_new_c.astype(int), UG_CFR)
ug_cum_k = UG_DEATHS + np.cumsum(ug_new_k, axis=0)

print("\nhorizon span   P(>=1 new case)  new cases q(5/25/50/75/95)  cum cases       "
      "new deaths        cum deaths")
ug = {}
for k in range(4):
    ug[k] = dict(nc=np.percentile(ug_new_c[k], Q), cc=np.percentile(ug_cum_c[k], Q),
                 nk=np.percentile(ug_new_k[k], Q), ck=np.percentile(ug_cum_k[k], Q))
    print(f"  +{k+1}   {UG_SPANS[k]:2d}d      {(ug_new_c[k]>0).mean():.4f}        "
          f"{np.round(ug[k]['nc'],0)} {np.round(ug[k]['cc'],0)} "
          f"{np.round(ug[k]['nk'],0)} {np.round(ug[k]['ck'],0)}")
print(f"P(Uganda reports any newly confirmed case within the four weeks) = "
      f"{(ug_cum_c[3] > UG_CASES).mean():.3f}")

# ----------------------------------------------------------------------------------------------
# 6. Assemble the CSV
# ----------------------------------------------------------------------------------------------
hr("6. Assemble CSV")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
          "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]


def order(v):
    """(median, lo50, hi50, lo90, hi90) from a 5/25/50/75/95 quantile vector, ascending, >=0 int."""
    lo90, lo50, med, hi50, hi90 = [int(round(max(0.0, q))) for q in v]
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    return med, lo50, hi50, lo90, hi90


def build(country, anchor_date, dfa, spans, anchor_c, anchor_k, q, floors=None):
    """floors: {(metric,type): [hi90 floor per horizon]} for explicitly-stated upside floors."""
    out = []
    # weekly-new medians first, so that cumulative = anchor + running sum of them exactly
    med_new = {"cases": [], "deaths": []}
    for metric, kc in (("cases", "nc"), ("deaths", "nk")):
        for k in range(4):
            med, lo50, hi50, lo90, hi90 = order(q[k][kc])
            if floors and (metric, "new") in floors:
                hi90 = max(hi90, floors[(metric, "new")][k]); hi50 = min(hi50, hi90)
            med_new[metric].append(med)
            out.append([str(FORECAST_DATE), str(anchor_date), dfa[k], country, metric, "new",
                        f"+{k+1}", str(HORIZON_DATES[k]), med, lo50, hi50, lo90, hi90])
    for metric, kc, base in (("cases", "cc", anchor_c), ("deaths", "ck", anchor_k)):
        run = base
        for k in range(4):
            run += med_new[metric][k]
            _, lo50, hi50, lo90, hi90 = order(q[k][kc])
            med = run                                   # exact identity with the weekly-new medians
            lo50 = min(lo50, med); lo90 = min(lo90, lo50)
            hi50 = max(hi50, med); hi90 = max(hi90, hi50)
            lo90 = max(lo90, base if k == 0 else base)  # cumulative >= anchor
            lo50 = max(lo50, lo90)
            if floors and (metric, "cumulative") in floors:
                hi90 = max(hi90, floors[(metric, "cumulative")][k]); hi50 = min(hi50, hi90)
            out.append([str(FORECAST_DATE), str(anchor_date), dfa[k], country, metric, "cumulative",
                        f"+{k+1}", str(HORIZON_DATES[k]), med, lo50, hi50, lo90, hi90])
    return out


rows_out = build("DRC", ANCHOR_DATE, DRC_DFA, DRC_SPANS, ANCHOR_CASES, ANCHOR_DEATHS, drc)
# Uganda: explicit upside floors where the raw quantile is degenerate at 0 (a single imported
# severe case would produce one death); stated as a floor, not as a calibrated quantile.
rows_out += build("Uganda", UG_ANCHOR_DATE, UG_DFA, UG_SPANS, UG_CASES, UG_DEATHS, ug,
                  floors={("cases", "new"): [1, 1, 1, 1], ("deaths", "new"): [1, 1, 1, 1],
                          ("cases", "cumulative"): [21, 22, 23, 24],
                          ("deaths", "cumulative"): [3, 3, 3, 3]})

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows_out)
print("wrote", OUT_CSV, f"({len(rows_out)} rows)")

# ----------------------------------------------------------------------------------------------
# 7. Self-check
# ----------------------------------------------------------------------------------------------
hr("7. Self-check")

with open(OUT_CSV) as fh:
    rd = list(csv.DictReader(fh))
    assert list(rd[0].keys()) == HEADER, "header mismatch"

fail = []
for r in rd:
    v = [int(r[c]) for c in ("lo90", "lo50", "median", "hi50", "hi90")]
    if not all(a <= b for a, b in zip(v, v[1:])):
        fail.append(("ordering", r))
    if min(v) < 0:
        fail.append(("negative", r))

for country in ("DRC", "Uganda"):
    sub = [r for r in rd if r["country"] == country]
    assert len(sub) == 16, f"{country} has {len(sub)} rows"
    for metric in ("cases", "deaths"):
        base = {"DRC": {"cases": ANCHOR_CASES, "deaths": ANCHOR_DEATHS},
                "Uganda": {"cases": UG_CASES, "deaths": UG_DEATHS}}[country][metric]
        nw = [int(r["median"]) for r in sub if r["metric"] == metric and r["type"] == "new"]
        cm = [int(r["median"]) for r in sub if r["metric"] == metric and r["type"] == "cumulative"]
        assert cm == list(np.cumsum(nw) + base), f"{country}/{metric} cumulative != anchor+sum(new)"
        assert all(c >= base for c in cm), f"{country}/{metric} cumulative < anchor"
        for t in ("new", "cumulative"):
            wd = [int(r["hi90"]) - int(r["lo90"])
                  for r in sub if r["metric"] == metric and r["type"] == t]
            if not all(a <= b for a, b in zip(wd, wd[1:])):
                fail.append((f"{country}/{metric}/{t} 90% width not widening: {wd}", None))
            wd5 = [int(r["hi50"]) - int(r["lo50"])
                   for r in sub if r["metric"] == metric and r["type"] == t]
            if not all(a <= b for a, b in zip(wd5, wd5[1:])):
                fail.append((f"{country}/{metric}/{t} 50% width not widening: {wd5}", None))

print("implied cumulative CFR on the median path:")
for country in ("DRC", "Uganda"):
    sub = [r for r in rd if r["country"] == country and r["type"] == "cumulative"]
    cc = [int(r["median"]) for r in sub if r["metric"] == "cases"]
    ck = [int(r["median"]) for r in sub if r["metric"] == "deaths"]
    print(f"  {country:7s}", [f"{a/b:.1%}" for a, b in zip(ck, cc)])
    if country == "DRC":
        for a, b in zip(ck, cc):
            assert CFR_LO <= a / b <= CFR_HI, f"CFR {a/b:.3f} outside guard rail"

if fail:
    print("\nSELF-CHECK FAILURES:")
    for f_ in fail:
        print("  ", f_[0], f_[1] or "")
    sys.exit(1)
print("\nALL SELF-CHECKS PASSED "
      f"({len(rd)} rows, 16 per country, header matches, ordering / non-negativity / widening / "
      "cumulative identity / CFR guard rail)")
