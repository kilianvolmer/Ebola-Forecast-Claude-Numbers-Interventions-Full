#!/usr/bin/env python3
"""Self-check for the combined forecast set of 2026-10-06.  Re-derives the shared frame from the
repository and asserts every structural and cross-deliverable constraint.  Writes nothing."""
import csv, math, datetime as dt
from collections import defaultdict

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
F = "2026-10-06"
D = lambda s: dt.date.fromisoformat(s)
NA = 0
def ck(cond, msg):
    global NA
    NA += 1
    if not cond:
        raise AssertionError(msg)

QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HDRS = {
 "numbers": ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
             "horizon","horizon_date"]+QCOLS,
 "turning_points": ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
                    "horizon","horizon_date","probability"],
 "spread": ["forecast_date","anchor_date","days_from_anchor","source_countries",
            "neighbour_country","event","horizon","horizon_date","probability"],
 "underreporting": ["forecast_date","anchor_date","country","metric","quantity"]+QCOLS,
 "future_underreporting": ["forecast_date","anchor_date","current_week_ending","country","metric",
                           "quantity","horizon","horizon_week_ending"]+QCOLS,
}

# ---------------------------------------------------------- shared frame from the repository
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for r in csv.DictReader(fh):
        d = D(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(r["national_cumulative_confirmed_cases"]))
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(r["national_cumulative_confirmed_deaths"]))
FC = D(F)
ANCHOR = max(max(cases), max(deaths))
ck(str(ANCHOR) == "2026-10-02", "anchor_date")
C0, D0 = cases[ANCHOR], deaths[ANCHOR]
ck((C0, D0) == (8442, 4080), f"anchor values {C0}/{D0}")
hh, HOR = FC, []
while len(HOR) < 4:
    hh += dt.timedelta(days=1)
    if hh.weekday() == 6: HOR.append(hh)
ck([str(x) for x in HOR] == ["2026-10-11","2026-10-18","2026-10-25","2026-11-01"], "horizons")
DFA = [(x - ANCHOR).days for x in HOR]
ck(DFA == [9,16,23,30], f"days_from_anchor {DFA}")
CWE = FC
while CWE.weekday() != 6: CWE -= dt.timedelta(days=1)
ck(str(CWE) == "2026-10-04", "current_week_ending")
for k, h in enumerate(HOR, 1):
    ck(h == CWE + dt.timedelta(days=7*k), f"horizon_week_ending {k}")
# anchor-week increments quoted throughout the reasoning file
ck(cases[ANCHOR]-cases[ANCHOR-dt.timedelta(days=7)] == 453, "anchor-week new cases 453")
ck(deaths[ANCHOR]-deaths[ANCHOR-dt.timedelta(days=7)] == 228, "anchor-week new deaths 228")
ck(cases[ANCHOR-dt.timedelta(days=7)]-cases[ANCHOR-dt.timedelta(days=14)] == 375, "prev week 375")
ck(deaths[ANCHOR-dt.timedelta(days=7)]-deaths[ANCHOR-dt.timedelta(days=14)] == 176, "prev week 176")

def load(t):
    p = f"{REPO}/forecasts/all/{t}/{F}_full.csv"
    with open(p) as fh:
        rd = list(csv.reader(fh))
    ck(rd[0] == HDRS[t], f"{t}: header mismatch\n got {rd[0]}\n exp {HDRS[t]}")
    return [dict(zip(rd[0], r)) for r in rd[1:]]

NUM, TP, SP, UR, FU = (load(t) for t in
    ("numbers","turning_points","spread","underreporting","future_underreporting"))
ck(len(NUM) == 16, f"numbers rows {len(NUM)}")
ck(len(TP) == 40, f"turning_points rows {len(TP)}")
ck(len(SP) == 80, f"spread rows {len(SP)}")
ck(len(UR) == 6, f"underreporting rows {len(UR)}")
ck(len(FU) == 18, f"future_underreporting rows {len(FU)}")

def asc(row, tag, dp=None):
    v = [float(row[c]) for c in QCOLS]
    for i in range(1, 19):
        ck(v[i] >= v[i-1]-1e-12, f"{tag}: not ascending at {QCOLS[i]} ({v[i-1]} > {v[i]})")
    if dp is not None:
        for c in QCOLS:
            s = row[c]
            ck("." not in s or len(s.split(".")[1]) == dp, f"{tag}: {c}='{s}' not {dp} dp")
    return v

# ================================================================= NUMBERS
seen = set()
Q = {}
for r in NUM:
    ck(r["forecast_date"] == F and r["anchor_date"] == str(ANCHOR), "numbers: frame")
    ck(r["country"] == "DRC", "numbers: country")
    ck(r["metric"] in ("cases","deaths") and r["type"] in ("new","cumulative"), "numbers: enum")
    i = ["+1","+2","+3","+4"].index(r["horizon"])
    ck(r["horizon_date"] == str(HOR[i]) and int(r["days_from_anchor"]) == DFA[i],
       f"numbers: horizon triple {r['horizon']}")
    key = (r["metric"], r["type"], r["horizon"]); ck(key not in seen, f"numbers: dup {key}")
    seen.add(key)
    v = asc(r, f"numbers {key}")
    for c in QCOLS:
        ck(float(r[c]) == int(float(r[c])) and float(r[c]) >= 0, f"numbers {key} {c}: not a non-negative integer")
    Q[key] = v
ck(len(seen) == 16, "numbers: 16 distinct keys")
for m, a in (("cases", C0), ("deaths", D0)):
    # +1 cumulative = anchor + +1 new at EVERY quantile
    for j, c in enumerate(QCOLS):
        ck(Q[(m,"cumulative","+1")][j] == a + Q[(m,"new","+1")][j],
           f"numbers {m}: +1 cumulative != anchor + new at {c}")
    prev = None
    for h in ("+1","+2","+3","+4"):
        cu = Q[(m,"cumulative",h)]
        for j, c in enumerate(QCOLS):
            ck(cu[j] >= a, f"numbers {m} {h} {c}: cumulative below anchor")
            if prev is not None:
                ck(cu[j] >= prev[j], f"numbers {m} {h} {c}: cumulative decreased")
        prev = cu
# cumulative 90 % widths strictly widening; relative new-case 90 % widths strictly widening
w = [Q[("cases","cumulative",h)][18]-Q[("cases","cumulative",h)][0] for h in ("+1","+2","+3","+4")]
ck(all(w[i] < w[i+1] for i in range(3)), f"numbers: cumulative 90% widths not widening {w}")
rw = [(Q[("cases","new",h)][18]-Q[("cases","new",h)][0])/Q[("cases","new",h)][9]
      for h in ("+1","+2","+3","+4")]
ck(all(rw[i] < rw[i+1] for i in range(3)), f"numbers: relative new-case widths not widening {rw}")
# CFR inside the BDBV reference band at every horizon, cumulative and marginal
for h in ("+1","+2","+3","+4"):
    cc = Q[("cases","cumulative",h)][9]; cd = Q[("deaths","cumulative",h)][9]
    nc = Q[("cases","new",h)][9];        nd = Q[("deaths","new",h)][9]
    ck(0.330 <= cd/cc <= 0.548, f"numbers {h}: cumulative CFR {cd/cc:.4f} outside band")
    ck(0.330 <= nd/nc <= 0.548, f"numbers {h}: marginal CFR {nd/nc:.4f} outside band")
MEDPATH = [Q[("cases","new",h)][9]/d for h, d in zip(("+1","+2","+3","+4"), (9,7,7,7))]

# ========================================================== TURNING POINTS
EV = ("continued_trend","any_substantial_change","plateau","peak_decline","reacceleration")
P = {}
for r in TP:
    ck(r["forecast_date"] == F and r["anchor_date"] == str(ANCHOR), "tp: frame")
    ck(r["country"] == "DRC" and r["metric"] in ("cases","deaths"), "tp: enum")
    ck(r["event"] in EV, f"tp: event {r['event']}")
    i = ["+1","+2","+3","+4"].index(r["horizon"])
    ck(r["horizon_date"] == str(HOR[i]) and int(r["days_from_anchor"]) == DFA[i], "tp: triple")
    s = r["probability"]
    ck(len(s.split(".")[1]) == 2, f"tp: {s} not 2 dp")
    p = float(s); ck(0.0 <= p <= 1.0, "tp: range")
    ck(0.0 < p < 1.0, f"tp: {r['metric']} {r['event']} {r['horizon']} not interior ({p})")
    P[(r["metric"], r["event"], r["horizon"])] = p
ck(len(P) == 40, "tp: 40 distinct keys")
for m in ("cases","deaths"):
    for h in ("+1","+2","+3","+4"):
        ct, an = P[(m,"continued_trend",h)], P[(m,"any_substantial_change",h)]
        pl, pd, ra = P[(m,"plateau",h)], P[(m,"peak_decline",h)], P[(m,"reacceleration",h)]
        ck(abs(ct+an-1.0) < 1e-9, f"tp {m}{h}: continued+any != 1 ({ct}+{an})")
        ck(abs(an-(pl+pd+ra)) < 1e-9, f"tp {m}{h}: any != pl+pd+ra")
        ck(abs(ct+pl+pd+ra-1.0) < 1e-9, f"tp {m}{h}: four regimes != 1")
for h in ("+1","+2","+3","+4"):
    ck(P[("deaths","any_substantial_change",h)] <= P[("cases","any_substantial_change",h)]+1e-9,
       f"tp {h}: death any > case any")
    ck(P[("cases","reacceleration",h)] < P[("cases","continued_trend",h)], f"tp {h}: cases reaccel")
    ck(P[("deaths","reacceleration",h)] < P[("deaths","continued_trend",h)], f"tp {h}: deaths reaccel")

# ================================================================ SPREAD
NEIGH = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
         "South Sudan","Tanzania","Uganda","Zambia"]
S = defaultdict(dict)
for r in SP:
    ck(r["forecast_date"] == F and r["anchor_date"] == str(ANCHOR), "spread: frame")
    ck(r["source_countries"] == "DRC", "spread: source")
    ck(r["event"] in ("imported_case","local_transmission"), "spread: event")
    i = ["+1","+2","+3","+4"].index(r["horizon"])
    ck(r["horizon_date"] == str(HOR[i]) and int(r["days_from_anchor"]) == DFA[i], "spread: triple")
    s = r["probability"]; ck(len(s.split(".")[1]) == 3, f"spread: {s} not 3 dp")
    p = float(s); ck(0.0 <= p <= 1.0, "spread: range")
    S[(r["neighbour_country"], r["event"])][r["horizon"]] = p
ck(sorted(set(n for n, _ in S)) == sorted(NEIGH+["ANY_NEIGHBOUR"]), "spread: neighbour set")
ck(len(S) == 20, "spread: 20 (country,event) pairs")
for (n, e), d in S.items():
    ck(len(d) == 4, f"spread {n} {e}: 4 horizons")
    v = [d[h] for h in ("+1","+2","+3","+4")]
    for i in range(3):
        ck(v[i] <= v[i+1]+1e-12, f"spread {n} {e}: not non-decreasing {v}")
for n in NEIGH+["ANY_NEIGHBOUR"]:
    for h in ("+1","+2","+3","+4"):
        ck(S[(n,"local_transmission")][h] <= S[(n,"imported_case")][h]+1e-12,
           f"spread {n} {h}: local > imported")
for e in ("imported_case","local_transmission"):
    for h in ("+1","+2","+3","+4"):
        ps = [S[(n,e)][h] for n in NEIGH]
        a = S[("ANY_NEIGHBOUR",e)][h]
        ck(max(ps)-1e-12 <= a <= min(1.0, sum(ps))+1e-12, f"spread ANY {e} {h}: bounds")
        prod = 1.0
        for p in ps: prod *= (1-p)
        ck(abs(a-(1-prod)) < 0.0015, f"spread ANY {e} {h}: independence {a} vs {1-prod:.4f}")

# ========================================================= UNDERREPORTING
U = {}
for r in UR:
    ck(r["forecast_date"] == F and r["anchor_date"] == str(ANCHOR), "ur: frame")
    ck(r["country"] == "DRC" and r["metric"] in ("cases","deaths"), "ur: enum")
    ck(r["quantity"] in ("reporting_rate","underreporting_rate","underreporting_factor"), "ur: qty")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    U[(r["metric"], r["quantity"])] = asc(r, f"ur {r['metric']} {r['quantity']}", dp=dp)
ck(len(U) == 6, "ur: 6 keys")
ck("horizon" not in UR[0] and "days_from_anchor" not in UR[0], "ur: stray columns")
for m in ("cases","deaths"):
    rr = U[(m,"reporting_rate")]
    for j in range(19):
        ck(0.0 < rr[j] < 1.0, f"ur {m}: reporting_rate at {QCOLS[j]} not in (0,1)")
        ck(abs(U[(m,"underreporting_rate")][18-j]-round(1-rr[j],3)) < 5e-4,
           f"ur {m}: 1-r mismatch at {QCOLS[j]}")
        # The published factor is 1/r computed from the FULL-precision reporting rate and then
        # rounded to 2 dp, while rr[j] here is the rate already rounded to 3 dp.  The admissible
        # double-rounding gap is |d(1/r)| = 0.0005/r^2 (the rate's own rounding) plus 0.005
        # (the factor's own rounding).
        tol = 0.0005/(rr[j]**2) + 0.005 + 1e-9
        ck(abs(U[(m,"underreporting_factor")][18-j]-1.0/rr[j]) < tol,
           f"ur {m}: 1/r mismatch at {QCOLS[j]} "
           f"({U[(m,'underreporting_factor')][18-j]} vs {1.0/rr[j]:.4f}, tol {tol:.4f})")
RC, RD = U[("cases","reporting_rate")][9], U[("deaths","reporting_rate")][9]
ck(RC < RD, "ur: case rate not below death rate")
ck(0.330 <= (D0/C0)*RC/RD <= 0.548, f"ur: implied true CFR {(D0/C0)*RC/RD:.4f} outside band")

# ========================================================= LATE REPORTING
L = {}
for r in FU:
    ck(r["forecast_date"] == F and r["anchor_date"] == str(ANCHOR), "fu: frame")
    ck(r["current_week_ending"] == str(CWE), "fu: current_week_ending")
    ck(r["country"] == "DRC" and r["metric"] in ("cases","deaths"), "fu: enum")
    q = r["quantity"]
    ck(q in ("unreported_this_week","late_report_fraction","still_unreported_fraction"), "fu: qty")
    if q == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == str(CWE), "fu: horizon 0")
    else:
        i = ["+1","+2","+3","+4"].index(r["horizon"])
        ck(r["horizon_week_ending"] == str(HOR[i]), "fu: horizon_week_ending")
    v = asc(r, f"fu {r['metric']} {q} {r['horizon']}", dp=3)
    for x in v: ck(0.0 <= x <= 1.0, "fu: fraction out of [0,1]")
    L[(r["metric"], q, r["horizon"])] = v
ck(len(L) == 18, "fu: 18 keys")
for m in ("cases","deaths"):
    u0 = L[(m,"unreported_this_week","0")]
    prev = u0
    for h in ("+1","+2","+3","+4"):
        st = L[(m,"still_unreported_fraction",h)]
        for j in range(19):
            ck(st[j] <= prev[j]+1e-9, f"fu {m} {h} {QCOLS[j]}: still_unreported increased")
            ck(st[j] <= u0[j]+1e-9, f"fu {m} {h} {QCOLS[j]}: still > unreported_this_week")
        prev = st
    s = sum(L[(m,"late_report_fraction",h)][9] for h in ("+1","+2","+3","+4")) \
        + L[(m,"still_unreported_fraction","+4")][9]
    ck(abs(s-u0[9]) < 0.02, f"fu {m}: median identity {s:.3f} vs {u0[9]:.3f}")
    rr = U[(m,"reporting_rate")][9]
    imp = [rr*(1-L[(m,"still_unreported_fraction",h)][9]) for h in ("+1","+2","+3","+4")]
    for i in range(3):
        ck(imp[i] <= imp[i+1]+1e-9, f"fu {m}: implied share not rising")
    ck(imp[3] <= rr+1e-9, f"fu {m}: implied share exceeds the ever-reported ceiling")
    ck(L[(m,"still_unreported_fraction","+4")][9] < 1-rr,
       f"fu {m}: still_+4 not below the never-reported share")

# ================================================== cross-deliverable frame
for name, rows, cols in (("numbers", NUM, ("horizon","days_from_anchor","horizon_date")),
                         ("turning_points", TP, ("horizon","days_from_anchor","horizon_date")),
                         ("spread", SP, ("horizon","days_from_anchor","horizon_date"))):
    trip = sorted({(r["horizon"], r["days_from_anchor"], r["horizon_date"]) for r in rows})
    ck(trip == [("+1","9","2026-10-11"),("+2","16","2026-10-18"),
                ("+3","23","2026-10-25"),("+4","30","2026-11-01")], f"{name}: horizon triples")
for name, rows in (("numbers",NUM),("turning_points",TP),("spread",SP),
                   ("underreporting",UR),("future_underreporting",FU)):
    ck(all(r["forecast_date"] == F for r in rows), f"{name}: forecast_date")
    ck(all(r["anchor_date"] == str(ANCHOR) for r in rows), f"{name}: anchor_date")

print(f"shared frame   forecast_date {F}  anchor {ANCHOR} = {C0}/{D0}  "
      f"horizons {[str(x) for x in HOR]}  days {DFA}  current_week_ending {CWE}")
print(f"median new-case path per day  {['%.1f'%x for x in MEDPATH]}  "
      f"(anchor week 64.71/day)")
print(f"cases  any_substantial_change  {[P[('cases','any_substantial_change',h)] for h in ('+1','+2','+3','+4')]}")
print(f"deaths any_substantial_change  {[P[('deaths','any_substantial_change',h)] for h in ('+1','+2','+3','+4')]}")
print(f"ANY_NEIGHBOUR imported {[S[('ANY_NEIGHBOUR','imported_case')][h] for h in ('+1','+2','+3','+4')]}  "
      f"local {[S[('ANY_NEIGHBOUR','local_transmission')][h] for h in ('+1','+2','+3','+4')]}")
print(f"reporting_rate medians  cases {RC}  deaths {RD}   implied true CFR {(D0/C0)*RC/RD:.4f}")
print(f"unreported_this_week medians  cases {L[('cases','unreported_this_week','0')][9]}  "
      f"deaths {L[('deaths','unreported_this_week','0')][9]}")
print(f"\nALL {NA} ASSERTIONS PASS")
