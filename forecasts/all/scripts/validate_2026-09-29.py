#!/usr/bin/env python3
"""
Self-check for the combined (all-target) BDBV forecast set, run date 2026-09-29.
Re-derives the shared frame from the repository, then asserts every structural, internal
and cross-deliverable requirement of the five CSVs.  Prints a count of assertions.
"""
import csv, math, os, datetime as dt
import numpy as np
from scipy import stats

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)
FD = "2026-09-29"
NA = 0
def ok(cond, msg):
    global NA
    NA += 1
    if not cond:
        raise AssertionError(msg)

# ------------------------------------------------- 0. shared frame from the repo
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))
FCAST = D(FD)
ANCHOR = max(max(cases), max(deaths))
ok(str(ANCHOR) == "2026-09-26", "anchor_date must be the latest date the series reports either metric")
C0, D0 = cases[ANCHOR], deaths[ANCHOR]
ok((C0, D0) == (8067, 3901), f"anchor values {C0}/{D0}")
hh, HOR = FCAST, []
while len(HOR) < 4:
    hh += dt.timedelta(days=1)
    if hh.weekday() == 6:
        HOR.append(hh)
ok([str(x) for x in HOR] == ["2026-10-04", "2026-10-11", "2026-10-18", "2026-10-25"], "horizons")
DFA = [(x - ANCHOR).days for x in HOR]
ok(DFA == [8, 15, 22, 29], f"days_from_anchor {DFA}")
CWE = FCAST
while CWE.weekday() != 6:
    CWE -= dt.timedelta(days=1)
ok(str(CWE) == "2026-09-27", "current_week_ending")
for k in range(4):
    ok(HOR[k] == CWE + dt.timedelta(days=7 * (k + 1)), "horizon_week_ending == horizon_date")
# the anchor-week increments the model is built on
W_NOW_C = cases[ANCHOR] - cases[D("2026-09-19")]
W_NOW_D = deaths[ANCHOR] - deaths[D("2026-09-19")]
ok((W_NOW_C, W_NOW_D) == (395, 202), f"anchor week {W_NOW_C}/{W_NOW_D}")
W_PREV_C = cases[D("2026-09-19")] - cases[D("2026-09-12")]
ok(W_PREV_C == 472, "previous week cases")

QC = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HDRS = {
 "numbers": ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
             "horizon","horizon_date"] + QC,
 "turning_points": ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
                    "horizon","horizon_date","probability"],
 "spread": ["forecast_date","anchor_date","days_from_anchor","source_countries",
            "neighbour_country","event","horizon","horizon_date","probability"],
 "underreporting": ["forecast_date","anchor_date","country","metric","quantity"] + QC,
 "future_underreporting": ["forecast_date","anchor_date","current_week_ending","country","metric",
                           "quantity","horizon","horizon_week_ending"] + QC,
}
NROWS = {"numbers":16,"turning_points":40,"spread":80,"underreporting":6,"future_underreporting":18}
T = {}
for t in HDRS:
    p = f"{REPO}/forecasts/all/{t}/{FD}_full.csv"
    ok(os.path.exists(p), f"missing {p}")
    with open(p) as fh:
        rd = csv.reader(fh); head = next(rd); rows = [r for r in rd]
    ok(head == HDRS[t], f"{t}: header mismatch\n got {head}\n exp {HDRS[t]}")
    ok(len(rows) == NROWS[t], f"{t}: {len(rows)} rows, expected {NROWS[t]}")
    T[t] = [dict(zip(head, r)) for r in rows]
print(f"headers and row counts OK  ({NA} assertions so far)")

def dp(s, n):
    """value is written with exactly n decimal places"""
    return "." in s and len(s.split(".")[1]) == n

# --------------------------------------------------------------- 1. NUMBERS
num = T["numbers"]
seen = set()
for r in num:
    ok(r["forecast_date"] == FD and r["anchor_date"] == str(ANCHOR), "numbers: frame columns")
    ok(r["country"] == "DRC", "numbers: country must be DRC")
    k = ["+1","+2","+3","+4"].index(r["horizon"])
    ok(r["horizon_date"] == str(HOR[k]) and int(r["days_from_anchor"]) == DFA[k],
       "numbers: horizon/date/days triple")
    v = [r[c] for c in QC]
    ok(all(x.lstrip("-").isdigit() for x in v), "numbers: values must be integers")
    vi = [int(x) for x in v]
    ok(all(x >= 0 for x in vi), "numbers: non-negative")
    ok(all(vi[i] <= vi[i+1] for i in range(18)), f"numbers: ascending {r['metric']}/{r['type']}/{r['horizon']}")
    seen.add((r["metric"], r["type"], r["horizon"]))
ok(len(seen) == 16, "numbers: 2 metrics x 2 types x 4 horizons")
def grab(metric, typ, h):
    for r in num:
        if r["metric"] == metric and r["type"] == typ and r["horizon"] == h:
            return [int(r[c]) for c in QC]
for metric, anc in (("cases", C0), ("deaths", D0)):
    prev = None
    for k, h in enumerate(["+1","+2","+3","+4"]):
        cum = grab(metric, "cumulative", h); new = grab(metric, "new", h)
        ok(all(x >= anc for x in cum), f"{metric}: cumulative >= anchor at {h}")
        if k == 0:
            ok(cum == [anc + x for x in new],
               f"{metric}: +1 cumulative must equal anchor + (+1) new at EVERY quantile")
        if prev is not None:
            ok(all(a >= b for a, b in zip(cum, prev)),
               f"{metric}: cumulative non-decreasing across horizons at {h}")
        prev = cum
# widths widen with horizon (cumulative, absolute; new, relative to its own median)
wc = [grab("cases","cumulative",h)[18]-grab("cases","cumulative",h)[0] for h in ["+1","+2","+3","+4"]]
ok(all(wc[i] < wc[i+1] for i in range(3)), f"cumulative 90 % widths must widen: {wc}")
wn = [(grab("cases","new",h)[18]-grab("cases","new",h)[0])/grab("cases","new",h)[9]
      for h in ["+1","+2","+3","+4"]]
ok(all(wn[i] < wn[i+1] for i in range(3)), f"relative new-case 90 % widths must widen: {wn}")
# CFR inside the BDBV reference band at every horizon, cumulative and marginal
for k, h in enumerate(["+1","+2","+3","+4"]):
    cc, cd = grab("cases","cumulative",h)[9], grab("deaths","cumulative",h)[9]
    nc, nd_ = grab("cases","new",h)[9], grab("deaths","new",h)[9]
    ok(0.330 <= cd/cc <= 0.548, f"cumulative CFR {cd/cc:.4f} outside band at {h}")
    ok(0.330 <= nd_/nc <= 0.548, f"marginal CFR {nd_/nc:.4f} outside band at {h}")
# the median path must decline and lie below the anchor-week rate
rate = [grab("cases","new","+1")[9]/8] + [grab("cases","new",h)[9]/7 for h in ["+2","+3","+4"]]
ok(all(rate[i] > rate[i+1] for i in range(3)), f"median per-day path must fall: {rate}")
ok(rate[0] < W_NOW_C/7, "median +1 per-day rate must be below the anchor-week rate")
print(f"numbers OK  ({NA} assertions so far)   median/day {['%.1f'%x for x in rate]}")

# -------------------------------------------------------- 2. TURNING POINTS
tp = T["turning_points"]
P = {}
for r in tp:
    ok(r["forecast_date"] == FD and r["anchor_date"] == str(ANCHOR), "tp: frame")
    ok(r["country"] == "DRC", "tp: country")
    k = ["+1","+2","+3","+4"].index(r["horizon"])
    ok(r["horizon_date"] == str(HOR[k]) and int(r["days_from_anchor"]) == DFA[k], "tp: triple")
    ok(dp(r["probability"], 2), f"tp: 2 dp required, got {r['probability']}")
    x = float(r["probability"])
    ok(0.0 <= x <= 1.0, "tp: probability in [0,1]")
    P[(r["metric"], r["event"], r["horizon"])] = x
EV = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]
for m in ("cases","deaths"):
    for h in ["+1","+2","+3","+4"]:
        for e in EV:
            ok((m, e, h) in P, f"tp: missing {m}/{e}/{h}")
        ct, an = P[(m,"continued_trend",h)], P[(m,"any_substantial_change",h)]
        pl, pd_, ra = P[(m,"plateau",h)], P[(m,"peak_decline",h)], P[(m,"reacceleration",h)]
        ok(abs(ct + an - 1.0) < 1e-9, f"tp: continued+any != 1 at {m}/{h}")
        ok(abs(an - (pl + pd_ + ra)) < 1e-9, f"tp: any != plateau+peak+reaccel at {m}/{h}")
        ok(abs(ct + pl + pd_ + ra - 1.0) < 1e-9, f"tp: four regimes must sum to 1 at {m}/{h}")
        ok(min(ct, pl, pd_, ra) > 0.0, f"tp: all regimes strictly positive at {m}/{h}")
        # a DECLINING median: the two regimes meaning "the decline holds or deepens" must
        # carry a majority, and reacceleration must stay below continued_trend
        ok(ct + pd_ > 0.50, f"tp: continued+peak_decline must exceed 0.50 at {m}/{h}")
        ok(ra < ct, f"tp: reacceleration must stay below continued_trend at {m}/{h}")
    for h in ["+1","+2","+3","+4"]:
        ok(P[("deaths","any_substantial_change",h)] <= P[("cases","any_substantial_change",h)],
           f"tp: death 'any' must not exceed case 'any' at {h}")
print(f"turning points OK  ({NA} assertions so far)")

# -------------------------------------------------------------- 3. SPREAD
sp = T["spread"]
NEIGH = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
         "South Sudan","Tanzania","Uganda","Zambia"]
S = {}
for r in sp:
    ok(r["forecast_date"] == FD and r["anchor_date"] == str(ANCHOR), "spread: frame")
    ok(r["source_countries"] == "DRC", "spread: source_countries")
    k = ["+1","+2","+3","+4"].index(r["horizon"])
    ok(r["horizon_date"] == str(HOR[k]) and int(r["days_from_anchor"]) == DFA[k], "spread: triple")
    ok(dp(r["probability"], 3), f"spread: 3 dp required, got {r['probability']}")
    S[(r["neighbour_country"], r["event"], r["horizon"])] = float(r["probability"])
got = sorted({r["neighbour_country"] for r in sp})
ok(got == sorted(NEIGH + ["ANY_NEIGHBOUR"]), f"spread: neighbour set {got}")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        seq = [S[(n, ev, h)] for h in ["+1","+2","+3","+4"]]
        ok(all(seq[i] <= seq[i+1] for i in range(3)), f"spread: {n}/{ev} must be non-decreasing {seq}")
        ok(all(0.0 <= x <= 1.0 for x in seq), "spread: probability in [0,1]")
    for h in ["+1","+2","+3","+4"]:
        ok(S[(n,"local_transmission",h)] <= S[(n,"imported_case",h)],
           f"spread: local > imported at {n}/{h}")
for ev in ("imported_case","local_transmission"):
    for h in ["+1","+2","+3","+4"]:
        ps = [S[(n, ev, h)] for n in NEIGH]
        a = S[("ANY_NEIGHBOUR", ev, h)]
        ok(max(ps) <= a + 1e-9, f"ANY < max p_i at {ev}/{h}")
        ok(a <= min(1.0, sum(ps)) + 1e-9, f"ANY > min(1, sum p_i) at {ev}/{h}")
        prod = 1.0
        for x in ps: prod *= (1 - x)
        ok(abs(a - (1 - prod)) < 0.0015,
           f"ANY must reproduce 1-prod(1-p_i) from the published 3-dp values at {ev}/{h}")
print(f"spread OK  ({NA} assertions so far)   ANY imported "
      f"{[S[('ANY_NEIGHBOUR','imported_case',h)] for h in ['+1','+2','+3','+4']]}")

# ------------------------------------------------------- 4. UNDERREPORTING
ur = T["underreporting"]
U = {}
for r in ur:
    ok(r["forecast_date"] == FD and r["anchor_date"] == str(ANCHOR), "ur: frame")
    ok(r["country"] == "DRC", "ur: country")
    ok("horizon" not in r and "days_from_anchor" not in r, "ur: must carry no horizon columns")
    U[(r["metric"], r["quantity"])] = [float(r[c]) for c in QC]
    vals = [r[c] for c in QC]
    n = 2 if r["quantity"] == "underreporting_factor" else 3
    ok(all(dp(x, n) for x in vals), f"ur: {r['quantity']} needs {n} dp")
    fv = [float(x) for x in vals]
    ok(all(fv[i] <= fv[i+1] for i in range(18)), f"ur: ascending {r['metric']}/{r['quantity']}")
for m in ("cases","deaths"):
    rr = U[(m,"reporting_rate")]; un = U[(m,"underreporting_rate")]; fa = U[(m,"underreporting_factor")]
    ok(all(0.0 < x <= 1.0 for x in rr), "ur: reporting_rate in (0,1]")
    ok(max(rr) < 1.0, "ur: no reporting_rate quantile at 1.0")
    for i in range(19):
        j = 18 - i
        ok(abs(un[i] - (1 - rr[j])) < 0.0011, f"ur: underreporting_rate must be 1-rate reversed ({m},{i})")
        ok(abs(fa[i] - (1 / rr[j])) < 0.011, f"ur: factor must be 1/rate reversed ({m},{i})")
ok(U[("cases","reporting_rate")][9] < U[("deaths","reporting_rate")][9],
   "ur: case ascertainment must sit below death ascertainment")
tc = (D0 / C0) * U[("cases","reporting_rate")][9] / U[("deaths","reporting_rate")][9]
ok(0.330 <= tc <= 0.548, f"ur: implied true CFR {tc:.4f} outside the BDBV band")
print(f"underreporting OK  ({NA} assertions so far)   implied true CFR {tc:.4f}")

# ------------------------------------------------------- 5. LATE REPORTING
fu = T["future_underreporting"]
F = {}
for r in fu:
    ok(r["forecast_date"] == FD and r["anchor_date"] == str(ANCHOR), "fu: frame")
    ok(r["current_week_ending"] == str(CWE), "fu: current_week_ending")
    ok(r["country"] == "DRC", "fu: country")
    if r["quantity"] == "unreported_this_week":
        ok(r["horizon"] == "0" and r["horizon_week_ending"] == str(CWE), "fu: horizon 0 row")
    else:
        k = ["+1","+2","+3","+4"].index(r["horizon"])
        ok(r["horizon_week_ending"] == str(HOR[k]), "fu: horizon_week_ending")
    v = [r[c] for c in QC]
    ok(all(dp(x, 3) for x in v), "fu: 3 dp required")
    fv = [float(x) for x in v]
    ok(all(0.0 <= x <= 1.0 for x in fv), "fu: fractions in [0,1]")
    ok(all(fv[i] <= fv[i+1] for i in range(18)), f"fu: ascending {r['metric']}/{r['quantity']}/{r['horizon']}")
    F[(r["metric"], r["quantity"], r["horizon"])] = fv
for m in ("cases","deaths"):
    u0 = F[(m,"unreported_this_week","0")]
    for i in range(19):
        st = [F[(m,"still_unreported_fraction",f"+{k}")][i] for k in (1,2,3,4)]
        ok(all(st[j] >= st[j+1] - 1e-9 for j in range(3)),
           f"fu: still_unreported must be non-increasing in k at quantile {i} ({m})")
        ok(st[0] <= u0[i] + 1e-9, f"fu: still_+1 must not exceed unreported_this_week ({m}, q{i})")
    la = [F[(m,"late_report_fraction",f"+{k}")][9] for k in (1,2,3,4)]
    st4 = F[(m,"still_unreported_fraction","+4")][9]
    ok(abs(u0[9] - (sum(la) + st4)) < 0.02,
       f"fu: median identity u0 = sum(late) + still_+4 within 0.02 ({m}): "
       f"{u0[9]:.3f} vs {sum(la)+st4:.3f}")
    rr = U[(m,"reporting_rate")][9]
    for k in (1,2,3,4):
        share = rr * (1 - F[(m,"still_unreported_fraction",f"+{k}")][9])
        ok(0.0 < share <= rr + 1e-9,
           f"fu: implied share of TRUE {m} reported by +{k} must not exceed the ever-reported rate")
print(f"late reporting OK  ({NA} assertions so far)")

# ---- the identities hold EXACTLY on the scenarios: re-derive them independently
W_ADMIN = 0.06
DELAY = {"cases": [((1-W_ADMIN)*(1-127/395), 4.0, 3.0), ((1-W_ADMIN)*(127/395), 10.5, 4.5),
                   (W_ADMIN, 14.0, 9.0)],
         "deaths": [((1-W_ADMIN)*(75/202), 0.6, 0.8), ((1-W_ADMIN)*(127/202), 2.8, 2.6),
                    (W_ADMIN, 14.0, 9.0)]}
rng2 = np.random.default_rng(20260929 + 1)
for metric in ("cases","deaths"):
    sm = {"cases":0.32,"deaths":0.34}[metric]
    z = rng2.standard_normal(20000)
    m = np.exp(sm*z) * np.where(rng2.random(20000) < 0.18, 1+rng2.uniform(0.25,0.90,20000), 1.0)
    def Phi(k):
        tot = np.zeros_like(m)
        for a in range(7):
            x = a + 0.5 + 7*k
            for w, mean, sd in DELAY[metric]:
                tot += w*stats.gamma.cdf(x/m, a=(mean/sd)**2, scale=sd*sd/mean)
        return tot/7.0
    Pk = [Phi(k) for k in range(5)]
    u0s = 1-Pk[0]; lates = [Pk[k+1]-Pk[k] for k in range(4)]; stills = [1-Pk[k+1] for k in range(4)]
    ok(float(np.max(np.abs(u0s - (sum(lates)+stills[3])))) < 1e-9,
       f"fu: scenario identity u0 = sum(late)+still_+4 ({metric})")
    for k in range(4):
        ok(float(np.max(np.abs(stills[k] - (u0s - sum(lates[:k+1]))))) < 1e-9,
           f"fu: scenario identity still_+k = u0 - cum(late) ({metric})")
print(f"late-reporting scenario identities OK  ({NA} assertions so far)")

# ------------------------------------------------------ 6. CROSS-DELIVERABLE
fds = {r["forecast_date"] for t in T for r in T[t]}
ads = {r["anchor_date"] for t in T for r in T[t]}
ok(fds == {FD}, f"forecast_date must be identical across all five CSVs: {fds}")
ok(ads == {str(ANCHOR)}, f"anchor_date must be identical across all five CSVs: {ads}")
trip = {}
for t in ("numbers","turning_points","spread"):
    trip[t] = sorted({(r["horizon"], r["days_from_anchor"], r["horizon_date"]) for r in T[t]})
ok(trip["numbers"] == trip["turning_points"] == trip["spread"],
   "(horizon, days_from_anchor, horizon_date) triples must be identical across CSVs")
ok(sorted({(r["horizon"], r["horizon_week_ending"]) for r in T["future_underreporting"]
           if r["horizon"] != "0"}) ==
   sorted({(h, str(HOR[k])) for k, h in enumerate(["+1","+2","+3","+4"])}),
   "late-reporting horizon weeks must match the horizon dates")
# still_+4 (share arriving after four weeks) must be strictly SMALLER than the never-reported
# share of 3.4 -- the two are different quantities and must not be confused
for m in ("cases","deaths"):
    ok(F[(m,"still_unreported_fraction","+4")][9] < U[(m,"underreporting_rate")][9],
       f"fu/ur: still_+4 ({m}) must be well below the never-reported share")
print(f"cross-deliverable OK  ({NA} assertions so far)")
print(f"\nALL {NA} ASSERTIONS PASS")
