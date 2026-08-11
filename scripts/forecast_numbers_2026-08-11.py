#!/usr/bin/env python3
"""
Four-week probabilistic forecast of REPORTED laboratory-CONFIRMED cases and deaths
for the 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda).

forecast_date : 2026-08-11 (Tuesday, from the run context)
output        : forecasts/numbers/2026-08-11_full.csv
reasoning     : reasoning/2026-08-11_numbers-forecast-full.md

All outbreak figures come from the repository:
  data/processed/DRC_numerical_data_daily.csv          (INSP daily national cumulatives)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance / INSP SitRep URLs)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{spread,context,npi,pharma}-summaries/*.json     (INSP / WHO / Africa CDC narrative)

Method parameters taken from the literature are cited in the reasoning file
(Nash et al. Lancet Infect Dis 2024; Funk et al. PLOS Comput Biol 2019;
Wallinga & Lipsitch Proc R Soc B 2007).

Deterministic seed; prints the full derivation and runs the self-check at the end.
"""

import csv
import json
import math
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORECAST_DATE = date(2026, 8, 11)
OUT_CSV = os.path.join(REPO, "forecasts", "numbers", "2026-08-11_full.csv")
SEED = 20260811
NDRAW = 400_000
rng = np.random.default_rng(SEED)

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

# ----------------------------------------------------------------------------------
# 1. Load the DRC daily series, with the two documented data-quality repairs
# ----------------------------------------------------------------------------------
drc_path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
raw = {}
with open(drc_path) as fh:
    for row in csv.DictReader(fh):
        c = row["national_cumulative_confirmed_cases"]
        d = row["national_cumulative_confirmed_deaths"]
        if c == "" or d == "":
            continue
        raw[date.fromisoformat(row["date"])] = (int(c), int(d))

# (a) 2026-08-06 row reads 5 cases / 53 deaths.  This is a mis-parse of INSP SitRep
#     N-084's header ("5 provinces / 53 health zones"), not a cumulative count
#     (INSP N-084 for reporting day 6 Aug gives 4 120 / 1 887).  Drop it.
ARTIFACT = date(2026, 8, 6)
assert raw[ARTIFACT] == (5, 53), "expected the known 2026-08-06 mis-parse"
del raw[ARTIFACT]

# (b) The last row is labelled 2026-08-08 with 4 209 / 1 916.  INSP SitRep N-085
#     (insp.cd/sitrep-n085-mvebdb-07-08-2026) and Africa CDC brief No. 82 both give
#     these as the REPORTING DAY 2026-08-07 figures; the pharma summary states
#     verbatim "INSP reported for 7 August 2026 (reported 8 August 2026)".
#     Arithmetic proof: INSP's own daily new confirmations 3-7 Aug
#     (72 + 99 + 80 + 67 + 89 = 407) equal 4 209 - 3 802 exactly, and the daily new
#     confirmed deaths (44 + 50 + 49 + 37 + 29 = 209) equal 1 916 - 1 707 exactly.
#     So the counts run through 7 Aug, and the CSV date label is the publication date.
MISLABELLED, TRUEDATE = date(2026, 8, 8), date(2026, 8, 7)
assert raw[MISLABELLED] == (4209, 1916)
assert TRUEDATE not in raw
raw[TRUEDATE] = raw.pop(MISLABELLED)

series = dict(sorted(raw.items()))
ANCHOR_DATE = max(series)
ANCHOR_CASES, ANCHOR_DEATHS = series[ANCHOR_DATE]

print("=" * 96)
print("DRC anchor:", ANCHOR_DATE, ANCHOR_CASES, "confirmed cases /", ANCHOR_DEATHS, "confirmed deaths")
print("cumulative CFR at anchor: %.4f" % (ANCHOR_DEATHS / ANCHOR_CASES))
print("daily-new arithmetic check 03-07 Aug: cases %d, deaths %d"
      % (ANCHOR_CASES - series[date(2026, 8, 2)][0],
         ANCHOR_DEATHS - series[date(2026, 8, 2)][1]))


def cum_on(d):
    """Cumulative (cases, deaths) on date d, linearly interpolated between sitreps."""
    if d in series:
        return series[d]
    before = [k for k in series if k < d]
    after = [k for k in series if k > d]
    if not before:
        return series[min(series)]
    if not after:
        return series[max(series)]
    a, b = max(before), min(after)
    w = (d - a).days / (b - a).days
    return tuple(series[a][i] + w * (series[b][i] - series[a][i]) for i in (0, 1))


# ----------------------------------------------------------------------------------
# 2. Weekly (Sunday week-ending) reported-new series, with the WHO backlog adjustment
# ----------------------------------------------------------------------------------
# WHO weekly external situation report 11 (data as of 2026-07-26, recorded in
# data/spread-summaries/spread_summary.json): of the 839 additional confirmed cases
# and 470 additional confirmed deaths since 19 July, 272 cases and 174 deaths were
# "identified through retrospective data reconciliation".  Removed from that week only.
BACKLOG_WEEK, BACKLOG_C, BACKLOG_D = date(2026, 7, 26), 272, 174

sundays = []
d = date(2026, 5, 31)
while d <= date(2026, 8, 2):
    sundays.append(d)
    d += timedelta(days=7)

print("\nweek ending    cases  deaths   adj.cases  adj.deaths  ratio    psi")
weekly = []
for i, s in enumerate(sundays):
    c1, d1 = cum_on(s)
    c0, d0 = cum_on(s - timedelta(days=7))
    nc, nd = c1 - c0, d1 - d0
    ac, ad = (nc - BACKLOG_C, nd - BACKLOG_D) if s == BACKLOG_WEEK else (nc, nd)
    ratio = ac / weekly[-1][1] if weekly else float("nan")
    weekly.append((s, ac, ad))
    print("%s  %7.0f %7.0f    %7.0f     %7.0f   %6.3f  %6.3f"
          % (s, nc, nd, ac, ad, ratio, ad / ac))

# partial current week 2026-08-03 .. 2026-08-07 (5 of 7 days)
pc = ANCHOR_CASES - cum_on(date(2026, 8, 2))[0]
pd_ = ANCHOR_DEATHS - cum_on(date(2026, 8, 2))[1]
print("\npartial week 03-07 Aug (5 d): %d cases (%.1f/d), %d deaths (%.1f/d), psi %.3f"
      % (pc, pc / 5, pd_, pd_ / 5, pd_ / pc))

logr = np.diff(np.log([w[1] for w in weekly]))
print("weekly log-ratio sd over the fitting window: %.3f" % logr.std(ddof=1))

# ----------------------------------------------------------------------------------
# 3. Level and trend at the anchor -- four reconciled reads of the daily flow
# ----------------------------------------------------------------------------------
reads = {
    "(a) last 7 reported days 01-07 Aug":
        (ANCHOR_CASES - cum_on(date(2026, 7, 31))[0]) / 7,
    "(b) last 5 reported days 03-07 Aug": pc / 5,
    "(c) last 11 days 28 Jul-07 Aug":
        (ANCHOR_CASES - cum_on(date(2026, 7, 27))[0]) / 11,
    "(d) last full Sunday week (w/e 02 Aug)": weekly[-1][1] / 7,
}
print("\nreads of the current daily flow of new confirmed cases")
for k, v in reads.items():
    print("   %-40s %6.2f /day  (%5.0f /week)" % (k, v, v * 7))

# (e) bottom-up provincial recomposition, from data/spread-summaries/spread_summary.json
#     provincial cumulative confirmed cases (INSP N-080 for 02 Aug, N-085 for 07 Aug)
prov = {"Ituri": (3317, 3636), "North Kivu": (414, 470), "Haut-Uele": (61, 91),
        "Tshopo": (7, 9), "South Kivu": (3, 3)}
assert sum(v[0] for v in prov.values()) == series[date(2026, 8, 2)][0]
assert sum(v[1] for v in prov.values()) == ANCHOR_CASES
print("\n(e) provincial recomposition 02 Aug -> 07 Aug (5 days)")
tot = 0.0
for p, (a, b) in prov.items():
    print("   %-11s %5d -> %5d  %+5d  (%5.2f /day)" % (p, a, b, b - a, (b - a) / 5))
    tot += (b - a) / 5
print("   %-11s %25.2f /day  (%5.0f /week)" % ("total", tot, tot * 7))

LAMBDA0 = 79.5            # central daily rate of new confirmed cases at the anchor
WEEKLY_RATIO = 0.99       # central weekly multiplicative trend (plateau, tilting down)
PSI = 0.510               # central incident deaths-per-case operator
print("\nCENTRAL: lambda0 = %.1f cases/day (%.0f/week), weekly ratio = %.3f, psi = %.3f"
      % (LAMBDA0, LAMBDA0 * 7, WEEKLY_RATIO, PSI))

# R_eff diagnostic (Wallinga & Lipsitch 2007) with a gamma generation interval
GI_MEAN, GI_SD = 15.4, 9.3          # Nash et al. 2024 serial interval
def reff(weekly_ratio):
    r = math.log(weekly_ratio) / 7.0
    return (1 + r * GI_SD ** 2 / GI_MEAN) ** (GI_MEAN ** 2 / GI_SD ** 2)
print("\nR_eff diagnostic (gamma GI mean %.1f d, sd %.1f d):" % (GI_MEAN, GI_SD))
for lbl, rr in [("w/e 07-26 (adj) ratio 1.233", 567 / 460),
                ("w/e 08-02 ratio 0.952", 540 / 567),
                ("current 5-day flow vs w/e 08-02", (pc / 5) / (weekly[-1][1] / 7)),
                ("3-week average", ((pc / 5 * 7) / 460) ** (1 / 3)),
                ("central path %.3f" % WEEKLY_RATIO, WEEKLY_RATIO)]:
    print("   %-38s ratio %6.3f -> R_eff %5.3f" % (lbl, rr, reff(rr)))

# ----------------------------------------------------------------------------------
# 4. Horizons
# ----------------------------------------------------------------------------------
HORIZ = [date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30), date(2026, 9, 6)]
assert all(h.weekday() == 6 for h in HORIZ)            # Sunday reporting week-ending
assert HORIZ[0] >= FORECAST_DATE
span = [(HORIZ[0] - ANCHOR_DATE).days] + [7, 7, 7]     # 9, 7, 7, 7 days
print("\nhorizons:", [(h.isoformat(), (h - ANCHOR_DATE).days) for h in HORIZ],
      "  window lengths (days):", span)

# central increments: integrate the exponential daily-rate path over each window
gdaily = math.log(WEEKLY_RATIO) / 7.0
central, k = [], 0
for L in span:
    central.append(sum(LAMBDA0 * math.exp(gdaily * (k + j)) for j in range(1, L + 1)))
    k += L
print("central case increments:", ["%.0f" % c for c in central],
      " cumulative:", ["%.0f" % v for v in np.cumsum(central) + ANCHOR_CASES])

# ----------------------------------------------------------------------------------
# 5. Monte Carlo -- DRC
# ----------------------------------------------------------------------------------
# log-level random walk on the transmission term (Funk et al. 2019), negative-binomial
# observation, plus three explicitly-priced mixture components.
# step-1 and per-step log-level uncertainty.  SDSTEP > SD1 because (i) the empirical
# sd of weekly log-ratios over the fitting window is 0.126 and the ratio has swung
# between 0.95 and 1.36 within four weeks, and (ii) Funk et al. 2019 find probabilistic
# calibration deteriorates rapidly beyond two weeks, which mandates extra widening.
# It also keeps the *absolute* width of the weekly-new bands increasing with the
# horizon even though the +1 window spans 9 days and the later ones only 7.
SD1, SDSTEP = 0.14, 0.16
NB_C, NB_D = 100.0, 80.0          # negative-binomial sizes (cases, deaths)
P_DUMP, DUMP_MED, DUMP_SIG, DUMP_CFR = 0.12, 120.0, 0.65, 0.55
P_CTRL, CTRL_G = 0.15, -0.10      # "control takes hold" regime, extra log-growth/week
P_EXPN, EXPN_G = 0.10, +0.07      # "renewed expansion" regime
PSI_SIG, PSI_RW, PSI_DRIFT = 0.095, 0.055, 0.003
CFR_LO, CFR_HI = 0.41, 0.56       # guard rail on cumulative CFR

n = NDRAW
u = np.zeros(n)
ctrl = rng.random(n) < P_CTRL
expn = (~ctrl) & (rng.random(n) < P_EXPN)
psi = np.exp(np.log(PSI) + PSI_SIG * rng.standard_normal(n))

# previous-window daily case rate, for the lagged part of the death operator
prev_rate = (ANCHOR_CASES - cum_on(ANCHOR_DATE - timedelta(days=9))[0]) / 9.0
print("\nprevious 9-day daily case rate (for the lagged death term): %.2f /day" % prev_rate)

cases = np.zeros((4, n), dtype=np.int64)
deaths = np.zeros((4, n), dtype=np.int64)
cum_c = np.full(n, float(ANCHOR_CASES))
cum_d = np.full(n, float(ANCHOR_DEATHS))
last_rate = np.full(n, prev_rate)

for t in range(4):
    u = u + (SD1 if t == 0 else SDSTEP) * rng.standard_normal(n)
    if t >= 1:                                   # regimes engage from +2 onwards
        u = u + ctrl * CTRL_G * t + expn * EXPN_G * t - (
            ctrl * CTRL_G * (t - 1) + expn * EXPN_G * (t - 1))
    lam = central[t] * np.exp(u)
    lam = np.maximum(lam, 1e-6)
    c = rng.negative_binomial(NB_C, NB_C / (NB_C + lam))

    dump = (rng.random(n) < P_DUMP * span[t] / 7.0)
    extra = np.where(dump, np.exp(np.log(DUMP_MED) + DUMP_SIG * rng.standard_normal(n)), 0.0)
    extra = np.round(extra).astype(np.int64)
    c = c + extra

    rate = c / span[t]
    psi = psi * np.exp(PSI_RW * rng.standard_normal(n) + PSI_DRIFT)
    mu_d = psi * (0.6 * rate + 0.4 * last_rate) * span[t]
    mu_d = np.maximum(mu_d, 1e-6)
    dd = rng.negative_binomial(NB_D, NB_D / (NB_D + mu_d))
    dd = dd + np.round(extra * DUMP_CFR).astype(np.int64)

    cum_c = cum_c + c
    cum_d = np.minimum(np.maximum(cum_d + dd, CFR_LO * cum_c), CFR_HI * cum_c)
    cum_d = np.maximum(cum_d, ANCHOR_DEATHS)
    dd = np.maximum(np.round(cum_d).astype(np.int64) -
                    (np.round(cum_d - dd).astype(np.int64)), 0)

    cases[t], deaths[t] = c, dd
    last_rate = rate

cum_cases = ANCHOR_CASES + np.cumsum(cases, axis=0)
cum_deaths = np.minimum(np.maximum(ANCHOR_DEATHS + np.cumsum(deaths, axis=0),
                                   np.round(CFR_LO * cum_cases)),
                        np.round(CFR_HI * cum_cases)).astype(np.int64)

QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q(a):
    lo90, lo50, med, hi50, hi90 = np.quantile(a, QS)
    return [int(round(med)), int(round(lo50)), int(round(hi50)),
            int(round(lo90)), int(round(hi90))]


rows = []
for t in range(4):
    rows.append(("DRC", "cases", "new", t, q(cases[t])))
for t in range(4):
    rows.append(("DRC", "cases", "cumulative", t, q(cum_cases[t])))
for t in range(4):
    rows.append(("DRC", "deaths", "new", t, q(deaths[t])))
for t in range(4):
    rows.append(("DRC", "deaths", "cumulative", t, q(cum_deaths[t])))

# force exact internal coherence of the reported medians:
# cumulative median = anchor + running sum of weekly-new medians
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    news = [r[4][0] for r in rows if r[1] == metric and r[2] == "new"]
    run = anchor
    for t in range(4):
        run += news[t]
        for r in rows:
            if r[1] == metric and r[2] == "cumulative" and r[3] == t:
                r[4][0] = run
                r[4][1] = min(r[4][1], run)
                r[4][2] = max(r[4][2], run)
                r[4][3] = min(r[4][3], r[4][1])
                r[4][4] = max(r[4][4], r[4][2])

print("\nDRC results")
for r in rows:
    print("   %-7s %-11s +%d  median %6d  50%% [%6d %6d]  90%% [%6d %6d]"
          % (r[1], r[2], r[3] + 1, r[4][0], r[4][1], r[4][2], r[4][3], r[4][4]))
cc = [r[4][0] for r in rows if r[1] == "cases" and r[2] == "cumulative"]
dd_ = [r[4][0] for r in rows if r[1] == "deaths" and r[2] == "cumulative"]
print("   implied cumulative CFR on the median path:",
      ["%.3f" % (a / b) for a, b in zip(dd_, cc)])

# ----------------------------------------------------------------------------------
# 6. Monte Carlo -- Uganda (re-introduction hazard; the outbreak was declared over)
# ----------------------------------------------------------------------------------
UG_ANCHOR_DATE = date(2026, 8, 7)      # value corroborated unchanged by Africa CDC No.82
UG_CASES, UG_DEATHS = 20, 2
UG_HAZ_MED, UG_HAZ_SIG = 0.08, 0.50    # weekly probability of >=1 new confirmation
UG_CFR = 0.10                          # Uganda's own realised CFR, 2/20
CLUSTER = np.array([1, 2, 3, 4, 5, 6, 8, 12])
CLUSTER_P = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])

haz = np.exp(np.log(UG_HAZ_MED) + UG_HAZ_SIG * rng.standard_normal(n))
haz = np.clip(haz, 0.0, 0.9)
ug_c = np.zeros((4, n), dtype=np.int64)
ug_d = np.zeros((4, n), dtype=np.int64)
carry = np.zeros(n, dtype=np.int64)
for t in range(4):
    p_t = 1.0 - (1.0 - haz) ** (span[t] / 7.0)
    intro = rng.random(n) < p_t
    size = rng.choice(CLUSTER, size=n, p=CLUSTER_P) * intro
    now = np.round(size * 0.6).astype(np.int64) + carry
    carry = size - np.round(size * 0.6).astype(np.int64)
    ug_c[t] = now
    ug_d[t] = rng.binomial(now, UG_CFR)
ug_cum_c = UG_CASES + np.cumsum(ug_c, axis=0)
ug_cum_d = UG_DEATHS + np.cumsum(ug_d, axis=0)

print("\nUganda: P(>=1 newly confirmed case within the 4 weeks) = %.3f"
      % (ug_cum_c[3] > UG_CASES).mean())
print("        E[weekly hazard] = %.4f, 95th pct = %.4f" % (haz.mean(), np.quantile(haz, 0.95)))

ug_rows = []
for t in range(4):
    ug_rows.append(("Uganda", "cases", "new", t, q(ug_c[t])))
for t in range(4):
    ug_rows.append(("Uganda", "cases", "cumulative", t, q(ug_cum_c[t])))
for t in range(4):
    ug_rows.append(("Uganda", "deaths", "new", t, q(ug_d[t])))
for t in range(4):
    ug_rows.append(("Uganda", "deaths", "cumulative", t, q(ug_cum_d[t])))

# Reporting floors, stated explicitly in the reasoning file (not raw MC quantiles):
# integer granularity would otherwise collapse the upside to zero.
for r in ug_rows:
    if r[1] == "cases" and r[2] == "new":
        r[4][4] = max(r[4][4], 1)
    if r[1] == "cases" and r[2] == "cumulative":
        r[4][4] = max(r[4][4], UG_CASES + 1 + r[3])       # 21, 22, 23, 24
    if r[1] == "deaths" and r[2] == "new":
        r[4][4] = max(r[4][4], 1)
    if r[1] == "deaths" and r[2] == "cumulative":
        r[4][4] = max(r[4][4], UG_DEATHS + 1)             # 3

print("\nUganda results")
for r in ug_rows:
    print("   %-7s %-11s +%d  median %5d  50%% [%5d %5d]  90%% [%5d %5d]"
          % (r[1], r[2], r[3] + 1, r[4][0], r[4][1], r[4][2], r[4][3], r[4][4]))

# ----------------------------------------------------------------------------------
# 7. Write the CSV
# ----------------------------------------------------------------------------------
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    for country, anchor_date, rr in (("DRC", ANCHOR_DATE, rows),
                                     ("Uganda", UG_ANCHOR_DATE, ug_rows)):
        for _, metric, typ, t, vals in rr:
            h = HORIZ[t]
            w.writerow([FORECAST_DATE.isoformat(), anchor_date.isoformat(),
                        (h - anchor_date).days, country, metric, typ,
                        "+%d" % (t + 1), h.isoformat(), *vals])
print("\nwrote", OUT_CSV)

# ----------------------------------------------------------------------------------
# 8. Self-check
# ----------------------------------------------------------------------------------
print("\n" + "=" * 96)
print("SELF-CHECK")
ok = True
with open(OUT_CSV) as fh:
    rd = list(csv.DictReader(fh))
    fh.seek(0)
    hdr = fh.readline().strip().split(",")


def chk(label, cond):
    global ok
    ok &= bool(cond)
    print("   %-64s %s" % (label, "PASS" if cond else "FAIL"))


chk("header matches the 13-column schema", hdr == HEADER)
chk("32 rows (16 per country)", len(rd) == 32 and
    sum(r["country"] == "DRC" for r in rd) == 16 and
    sum(r["country"] == "Uganda" for r in rd) == 16)
chk("no duplicate country x metric x type x horizon",
    len({(r["country"], r["metric"], r["type"], r["horizon"]) for r in rd}) == 32)
chk("lo90 <= lo50 <= median <= hi50 <= hi90 on every row",
    all(int(r["lo90"]) <= int(r["lo50"]) <= int(r["median"]) <= int(r["hi50"]) <= int(r["hi90"])
        for r in rd))
chk("all values are non-negative integers",
    all(int(r[k]) >= 0 for r in rd for k in ("median", "lo50", "hi50", "lo90", "hi90")))
chk("horizon_date is a Sunday on/after forecast_date",
    all(date.fromisoformat(r["horizon_date"]).weekday() == 6 and
        date.fromisoformat(r["horizon_date"]) >= FORECAST_DATE for r in rd))
chk("days_from_anchor = horizon_date - anchor_date",
    all(int(r["days_from_anchor"]) ==
        (date.fromisoformat(r["horizon_date"]) - date.fromisoformat(r["anchor_date"])).days
        for r in rd))

anchors = {("DRC", "cases"): ANCHOR_CASES, ("DRC", "deaths"): ANCHOR_DEATHS,
           ("Uganda", "cases"): UG_CASES, ("Uganda", "deaths"): UG_DEATHS}
good_cum, good_sum, good_wide = True, True, True
for (ctry, met), a in anchors.items():
    sel = {r["horizon"]: r for r in rd if r["country"] == ctry and r["metric"] == met}
    new = {r["horizon"]: r for r in rd if r["country"] == ctry and r["metric"] == met
           and r["type"] == "new"}
    cum = {r["horizon"]: r for r in rd if r["country"] == ctry and r["metric"] == met
           and r["type"] == "cumulative"}
    run = a
    prev50 = prev90 = -1
    for hh in ("+1", "+2", "+3", "+4"):
        run += int(new[hh]["median"])
        good_sum &= int(cum[hh]["median"]) == run
        good_cum &= all(int(cum[hh][k]) >= a for k in ("median", "lo50", "hi50", "lo90", "hi90"))
        w50 = int(cum[hh]["hi50"]) - int(cum[hh]["lo50"])
        w90 = int(cum[hh]["hi90"]) - int(cum[hh]["lo90"])
        good_wide &= (w50 >= prev50 and w90 >= prev90)
        prev50, prev90 = w50, w90
chk("cumulative >= anchor on every quantile", good_cum)
chk("cumulative median = anchor + running sum of weekly-new medians", good_sum)
chk("cumulative 50%/90% interval widths non-decreasing in horizon", good_wide)

wide_all = True
for ctry in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            p50 = p90 = -1
            for hh in ("+1", "+2", "+3", "+4"):
                r = [x for x in rd if x["country"] == ctry and x["metric"] == met
                     and x["type"] == typ and x["horizon"] == hh][0]
                w50 = int(r["hi50"]) - int(r["lo50"])
                w90 = int(r["hi90"]) - int(r["lo90"])
                wide_all &= (w50 >= p50 and w90 >= p90)
                p50, p90 = w50, w90
chk("ALL 8 series: 50%/90% widths non-decreasing in horizon", wide_all)

cfr = []
for hh in ("+1", "+2", "+3", "+4"):
    c = [r for r in rd if r["country"] == "DRC" and r["metric"] == "cases"
         and r["type"] == "cumulative" and r["horizon"] == hh][0]
    dz = [r for r in rd if r["country"] == "DRC" and r["metric"] == "deaths"
          and r["type"] == "cumulative" and r["horizon"] == hh][0]
    cfr.append(int(dz["median"]) / int(c["median"]))
chk("implied DRC cumulative CFR in [0.44, 0.50] (anchor %.3f)"
    % (ANCHOR_DEATHS / ANCHOR_CASES), all(0.44 <= x <= 0.50 for x in cfr))
print("   implied CFR path:", ["%.4f" % x for x in cfr])
print("\nOVERALL:", "PASS" if ok else "FAIL")
