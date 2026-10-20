#!/usr/bin/env python3
"""Self-check for the five CSVs of the 2026-10-20 combined run.  Writes nothing."""
import csv, itertools, sys

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
FD, AD, CWE = "2026-10-20", "2026-10-18", "2026-10-18"
C0, DD0 = 9552, 4602
HZ = ["2026-10-25", "2026-11-01", "2026-11-08", "2026-11-15"]
DFA = ["7", "14", "21", "28"]
HLAB = ["+1", "+2", "+3", "+4"]
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
NEI = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
       "South Sudan","Tanzania","Uganda","Zambia"]

n = 0
def ok(cond, msg):
    global n
    n += 1
    if not cond:
        print("FAIL:", msg); sys.exit(1)

def load(p):
    with open(p) as fh:
        rd = csv.reader(fh); hdr = next(rd); return hdr, [r for r in rd]

# ---------------------------------------------------------------- 1. NUMBERS
hdr, rows = load(f"{OUT}/numbers/{FD}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
           "horizon","horizon_date"] + Q, "numbers header")
ok(len(rows) == 16, f"numbers rows {len(rows)}")
NUM = {}
for r in rows:
    ok(r[0] == FD and r[1] == AD and r[3] == "DRC", "numbers frame")
    ok(r[2] == DFA[HLAB.index(r[6])] and r[7] == HZ[HLAB.index(r[6])], "numbers horizon cols")
    v = [int(x) for x in r[8:]]
    ok(all(a <= b for a, b in zip(v, v[1:])), f"numbers interval order {r[4]} {r[5]} {r[6]}")
    ok(all(x >= 0 for x in v), "numbers non-negative")
    NUM[(r[4], r[5], r[6])] = v
ok(len(NUM) == 16, "numbers key set")
for m, a0 in (("cases", C0), ("deaths", DD0)):
    ok([a0 + x for x in NUM[(m, "new", "+1")]] == NUM[(m, "cumulative", "+1")],
       f"+1 cumulative identity {m}")
    for k in range(4):
        ok(all(x >= a0 for x in NUM[(m, "cumulative", HLAB[k])]), f"cum >= anchor {m} {HLAB[k]}")
    for k in range(3):
        ok(all(x <= y for x, y in zip(NUM[(m, "cumulative", HLAB[k])],
                                      NUM[(m, "cumulative", HLAB[k+1])])),
           f"cumulative non-decreasing across horizons {m} {HLAB[k]}")
    # interval width must widen with horizon
    w = [NUM[(m, "new", h)][18] - NUM[(m, "new", h)][0] for h in HLAB]
    ok(all(a < b for a, b in zip(w, w[1:])), f"new 90% width widens with horizon {m}: {w}")

# ---------------------------------------------------------------- 2. TURNING POINTS
hdr, rows = load(f"{OUT}/turning_points/{FD}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
           "horizon","horizon_date","probability"], "tp header")
ok(len(rows) == 40, f"tp rows {len(rows)}")
TP = {}
for r in rows:
    ok(r[0] == FD and r[1] == AD and r[3] == "DRC", "tp frame")
    ok(r[2] == DFA[HLAB.index(r[6])] and r[7] == HZ[HLAB.index(r[6])], "tp horizon cols")
    ok(len(r[8].split(".")[1]) == 2, f"tp 2dp {r[8]}")
    p = float(r[8]); ok(0.0 <= p <= 1.0, "tp in [0,1]")
    TP[(r[4], r[5], r[6])] = p
for m in ("cases", "deaths"):
    for h in HLAB:
        c = TP[(m, "continued_trend", h)]; a = TP[(m, "any_substantial_change", h)]
        pl, pk, rc = (TP[(m, "plateau", h)], TP[(m, "peak_decline", h)],
                      TP[(m, "reacceleration", h)])
        ok(abs(c + a - 1.0) < 1e-9, f"tp cont+any=1 {m} {h}")
        ok(abs(a - (pl + pk + rc)) < 1e-9, f"tp any=pl+pk+rc {m} {h}")
ok(len(TP) == 40, "tp key set")

# ---------------------------------------------------------------- 3. SPREAD
hdr, rows = load(f"{OUT}/spread/{FD}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries",
           "neighbour_country","event","horizon","horizon_date","probability"], "spread header")
ok(len(rows) == 80, f"spread rows {len(rows)}")
SP = {}
for r in rows:
    ok(r[0] == FD and r[1] == AD and r[3] == "DRC", "spread frame")
    ok(r[2] == DFA[HLAB.index(r[6])] and r[7] == HZ[HLAB.index(r[6])], "spread horizon cols")
    ok(len(r[8].split(".")[1]) == 3, f"spread 3dp {r[8]}")
    SP[(r[4], r[5], r[6])] = float(r[8])
ok(sorted({k[0] for k in SP}) == sorted(NEI + ["ANY_NEIGHBOUR"]), "spread neighbour set")
for nb in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = [SP[(nb, ev, h)] for h in HLAB]
        ok(all(a <= b for a, b in zip(v, v[1:])), f"spread non-decreasing {nb} {ev} {v}")
        ok(all(0.0 <= x <= 1.0 for x in v), "spread in [0,1]")
    for h in HLAB:
        ok(SP[(nb, "local_transmission", h)] <= SP[(nb, "imported_case", h)],
           f"local <= imported {nb} {h}")
for ev in ("imported_case", "local_transmission"):
    for h in HLAB:
        mx = max(SP[(nb, ev, h)] for nb in NEI)
        sm = min(1.0, sum(SP[(nb, ev, h)] for nb in NEI))
        a = SP[("ANY_NEIGHBOUR", ev, h)]
        ok(mx - 1e-9 <= a <= sm + 1e-9, f"ANY bounds {ev} {h}: {mx} <= {a} <= {sm}")

# ---------------------------------------------------------------- 4. UNDERREPORTING
hdr, rows = load(f"{OUT}/underreporting/{FD}_full.csv")
ok(hdr == ["forecast_date","anchor_date","country","metric","quantity"] + Q, "ur header")
ok(len(rows) == 6, f"ur rows {len(rows)}")
UR = {}
for r in rows:
    ok(r[0] == FD and r[1] == AD and r[2] == "DRC", "ur frame")
    v = [float(x) for x in r[5:]]
    ok(all(a <= b for a, b in zip(v, v[1:])), f"ur interval order {r[3]} {r[4]}")
    dp = 2 if r[4] == "underreporting_factor" else 3
    ok(all(len(x.split(".")[1]) == dp for x in r[5:]), f"ur decimals {r[4]}")
    UR[(r[3], r[4])] = v
for m in ("cases", "deaths"):
    rr = UR[(m, "reporting_rate")]
    ok(all(0.0 < x <= 1.0 for x in rr), "reporting_rate in (0,1]")
    urr = UR[(m, "underreporting_rate")]; fac = UR[(m, "underreporting_factor")]
    for i in range(19):
        # tolerances absorb the published rounding (rates 3 dp, factor 2 dp); the factor
        # tolerance also carries the 1/r^2 amplification of the rate's own rounding
        ok(abs(urr[i] - (1.0 - rr[18 - i])) <= 1e-3, f"ur = 1-rr mirrored {m} {i}")
        tol = 5e-3 + 5e-4 / rr[18 - i] ** 2
        ok(abs(fac[i] - (1.0 / rr[18 - i])) <= tol, f"factor = 1/rr mirrored {m} {i}")
    ok(abs(urr[9] - (1 - rr[9])) <= 1e-3 and abs(fac[9] - 1 / rr[9]) <= 6e-3, f"median map {m}")
    ok(all(a >= b for a, b in zip(fac, fac[1:])) is False, f"factor ascending {m}")

# ---------------------------------------------------------------- 5. LATE REPORTING
hdr, rows = load(f"{OUT}/future_underreporting/{FD}_full.csv")
ok(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
           "horizon","horizon_week_ending"] + Q, "lr header")
ok(len(rows) == 18, f"lr rows {len(rows)}")
LR = {}
for r in rows:
    ok(r[0] == FD and r[1] == AD and r[2] == CWE and r[3] == "DRC", "lr frame")
    if r[5] == "unreported_this_week":
        ok(r[6] == "0" and r[7] == CWE, "lr horizon-0 cols")
    else:
        ok(r[7] == HZ[HLAB.index(r[6])], "lr horizon cols")
    v = [float(x) for x in r[8:]]
    ok(all(a <= b for a, b in zip(v, v[1:])), f"lr interval order {r[4]} {r[5]} {r[6]}")
    ok(all(0.0 <= x <= 1.0 for x in v), "lr fractions in [0,1]")
    ok(all(len(x.split(".")[1]) == 3 for x in r[8:]), "lr 3dp")
    LR[(r[4], r[5], r[6])] = v
for m in ("cases", "deaths"):
    u = LR[(m, "unreported_this_week", "0")]
    st = [LR[(m, "still_unreported_fraction", h)] for h in HLAB]
    for k in range(4):
        ok(all(a <= b + 1e-9 for a, b in zip(st[k], u)), f"still <= unreported {m} {HLAB[k]}")
    for k in range(3):
        ok(all(a >= b - 1e-9 for a, b in zip(st[k], st[k + 1])),
           f"still non-increasing in k {m} {HLAB[k]}")
    la = [LR[(m, "late_report_fraction", h)] for h in HLAB]
    s = sum(x[9] for x in la) + st[3][9]
    ok(abs(s - u[9]) < 0.02, f"median identity approx {m}: {s:.3f} vs {u[9]:.3f}")
ok(len(LR) == 18, "lr key set")

# ---------------------------------------------------------------- 6. SHARED FRAME ACROSS CSVs
seen = set()
for p, cols in ((f"{OUT}/numbers/{FD}_full.csv", (0, 1, 2, 7)),
                (f"{OUT}/turning_points/{FD}_full.csv", (0, 1, 2, 7)),
                (f"{OUT}/spread/{FD}_full.csv", (0, 1, 2, 7))):
    _, rr = load(p)
    seen |= {tuple(r[c] for c in cols) for r in rr}
ok(seen == {(FD, AD, DFA[k], HZ[k]) for k in range(4)}, f"shared frame identical: {sorted(seen)}")
_, rr = load(f"{OUT}/underreporting/{FD}_full.csv")
ok({(r[0], r[1]) for r in rr} == {(FD, AD)}, "underreporting frame")
_, rr = load(f"{OUT}/future_underreporting/{FD}_full.csv")
ok({(r[0], r[1], r[2]) for r in rr} == {(FD, AD, CWE)}, "late-reporting frame")

print(f"ALL CHECKS PASS  ({n} assertions)")
print(f"  numbers 16 rows | turning_points 40 | spread 80 | underreporting 6 | late reporting 18")
print(f"  anchor {AD}  {C0} cases / {DD0} deaths;  horizons {HZ} at +{DFA} days")
