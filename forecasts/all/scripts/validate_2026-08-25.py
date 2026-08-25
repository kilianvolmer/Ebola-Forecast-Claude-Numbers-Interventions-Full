#!/usr/bin/env python3
"""Independent self-check: re-reads the five written CSVs from disk and asserts
every structural, ordering and cross-deliverable coherence rule.  Imports
nothing from the forecast script."""
import csv, math, os, sys

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = os.path.join(ROOT, "forecasts", "all")
FD, AD, CWE = "2026-08-25", "2026-08-22", "2026-08-23"
HZ = {"+1": (8, "2026-08-30"), "+2": (15, "2026-09-06"),
      "+3": (22, "2026-09-13"), "+4": (29, "2026-09-20")}
ANCHOR = {("DRC", "cases"): 5514, ("DRC", "deaths"): 2642,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGH = ["Uganda", "South Sudan", "Rwanda", "Central African Republic",
         "Republic of the Congo", "Burundi", "Kenya", "Tanzania", "Zambia", "Angola"]

fails = []
def chk(cond, msg):
    if not cond:
        fails.append(msg)

def read(p, header):
    with open(os.path.join(OUT, p)) as fh:
        rd = csv.reader(fh)
        h = next(rd)
        chk(h == header, f"{p}: header mismatch\n   got {h}\n   want {header}")
        return [dict(zip(h, r)) for r in rd]

def ordr(r, tag):
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(v[0] <= v[1] + 1e-9 <= v[2] + 2e-9 and v[2] <= v[3] + 1e-9 <= v[4] + 2e-9,
        f"{tag}: interval order violated {v}")

# ---------------------------------------------------------------- numbers ----
NUM = read(f"numbers/{FD}_full.csv",
           ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
            "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
for c in ("DRC", "Uganda"):
    rows = [r for r in NUM if r["country"] == c]
    chk(len(rows) == 16, f"numbers: {c} has {len(rows)} rows, want 16")
for r in NUM:
    tag = f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}"
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, tag + ": frame")
    chk((int(r["days_from_anchor"]), r["horizon_date"]) == HZ[r["horizon"]], tag + ": horizon geometry")
    ordr(r, tag)
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(float(r[k]) == int(float(r[k])) and float(r[k]) >= 0, tag + f": {k} not a non-negative integer")
    if r["type"] == "cumulative":
        chk(float(r["lo90"]) >= ANCHOR[(r["country"], r["metric"])],
            tag + ": cumulative lo90 below the anchor")
    chk(float(r["hi90"]) > 0, tag + ": hi90 collapsed to zero")
# cumulative median == anchor + running sum of weekly-new medians
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        run = ANCHOR[(c, m)]
        for h in ("+1", "+2", "+3", "+4"):
            new = next(float(r["median"]) for r in NUM if r["country"] == c and r["metric"] == m
                       and r["type"] == "new" and r["horizon"] == h)
            cum = next(float(r["median"]) for r in NUM if r["country"] == c and r["metric"] == m
                       and r["type"] == "cumulative" and r["horizon"] == h)
            run += new
            chk(abs(run - cum) < 1e-9, f"numbers {c}/{m}/{h}: cumulative {cum} != anchor+sum(new) {run}")
# CFR coherence for DRC
for h in ("+1", "+2", "+3", "+4"):
    nc = next(float(r["median"]) for r in NUM if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "new" and r["horizon"] == h)
    nk = next(float(r["median"]) for r in NUM if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "new" and r["horizon"] == h)
    cc = next(float(r["median"]) for r in NUM if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == h)
    ck = next(float(r["median"]) for r in NUM if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "cumulative" and r["horizon"] == h)
    chk(0.36 <= nk / nc <= 0.68, f"numbers DRC {h}: marginal CFR {nk/nc:.3f} outside [0.36,0.68]")
    chk(0.40 <= ck / cc <= 0.61, f"numbers DRC {h}: cumulative CFR {ck/cc:.3f} outside the BDBV band")

# --------------------------------------------------------- turning points ----
TP = read(f"turning_points/{FD}_full.csv",
          ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "event", "horizon", "horizon_date", "probability"])
for c in ("DRC", "Uganda"):
    chk(len([r for r in TP if r["country"] == c]) == 40,
        f"turning_points: {c} has {len([r for r in TP if r['country']==c])} rows, want 40")
for r in TP:
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"turning_points {r['country']}/{r['metric']}/{r['event']}/{r['horizon']}: p={p} not interior")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "turning_points: frame")
    chk((int(r["days_from_anchor"]), r["horizon_date"]) == HZ[r["horizon"]], "turning_points: horizon geometry")
def tp(c, m, h, e):
    return float(next(r["probability"] for r in TP if r["country"] == c and r["metric"] == m
                      and r["horizon"] == h and r["event"] == e))
for c in ("DRC", "Uganda"):
    for h in HZ:
        for m in ("cases", "deaths"):
            reg = sum(tp(c, m, h, e) for e in ("continued_trend", "plateau", "peak_decline", "reacceleration"))
            chk(abs(reg - 1.0) < 1e-9, f"turning_points {c}/{m}/{h}: regimes sum to {reg}")
            anyc = tp(c, m, h, "any_substantial_change")
            chk(abs(anyc - (tp(c, m, h, "plateau") + tp(c, m, h, "peak_decline")
                            + tp(c, m, h, "reacceleration"))) < 1e-9,
                f"turning_points {c}/{m}/{h}: any != sum of change regimes")
            chk(abs(tp(c, m, h, "continued_trend") + anyc - 1.0) < 1e-9,
                f"turning_points {c}/{m}/{h}: continued + any != 1")
        chk(tp(c, "deaths", h, "any_substantial_change") <= tp(c, "cases", h, "any_substantial_change") + 1e-9,
            f"turning_points {c}/{h}: death change exceeds case change")

# ---------------------------------------------------------------- spread -----
SP = read(f"spread/{FD}_full.csv",
          ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
           "neighbour_country", "event", "horizon", "horizon_date", "probability"])
chk(len(SP) == 8 * 11, f"spread: {len(SP)} rows, want 88")
for r in SP:
    chk(r["source_countries"] == "DRC", "spread: source_countries")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "spread: frame")
    chk((int(r["days_from_anchor"]), r["horizon_date"]) == HZ[r["horizon"]], "spread: horizon geometry")
    chk(0.0 < float(r["probability"]) < 1.0, f"spread {r['neighbour_country']}: not interior")
def sp(n, e, h):
    return float(next(r["probability"] for r in SP if r["neighbour_country"] == n
                      and r["event"] == e and r["horizon"] == h))
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    chk(len([r for r in SP if r["neighbour_country"] == n]) == 8, f"spread: {n} row count")
    for e in ("imported_case", "local_transmission"):
        vals = [sp(n, e, h) for h in ("+1", "+2", "+3", "+4")]
        chk(all(a <= b + 1e-12 for a, b in zip(vals, vals[1:])), f"spread {n}/{e}: not non-decreasing {vals}")
    for h in HZ:
        chk(sp(n, "local_transmission", h) <= sp(n, "imported_case", h) + 1e-12,
            f"spread {n}/{h}: local > imported")
for e in ("imported_case", "local_transmission"):
    for h in HZ:
        ps = [sp(n, e, h) for n in NEIGH]
        A = sp("ANY_NEIGHBOUR", e, h)
        chk(max(ps) <= A + 1e-9, f"spread {e}/{h}: ANY {A} < max_i {max(ps)}")
        chk(A <= sum(ps) + 1e-9, f"spread {e}/{h}: ANY {A} > sum {sum(ps)}")
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        chk(abs(A - (1 - prod)) < 1e-3, f"spread {e}/{h}: ANY {A} != 1-prod {1-prod:.4f}")

# -------------------------------------------------------- underreporting -----
UR = read(f"underreporting/{FD}_full.csv",
          ["forecast_date", "anchor_date", "country", "metric", "quantity",
           "median", "lo50", "hi50", "lo90", "hi90"])
for c in ("DRC", "Uganda"):
    chk(len([r for r in UR if r["country"] == c]) == 6, f"underreporting: {c} row count")
for r in UR:
    ordr(r, f"underreporting {r['country']}/{r['metric']}/{r['quantity']}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "underreporting: frame")
def ur(c, m, qn):
    r = next(x for x in UR if x["country"] == c and x["metric"] == m and x["quantity"] == qn)
    return {k: float(r[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")}
QP = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"), ("lo90", "hi90"), ("hi90", "lo90")]
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        rr, ura, urf = ur(c, m, "reporting_rate"), ur(c, m, "underreporting_rate"), ur(c, m, "underreporting_factor")
        for a, b in QP:
            chk(abs(ura[a] - (1 - rr[b])) < 5e-4, f"underreporting {c}/{m}: rate transform at {a}")
            chk(abs(urf[a] - 1 / rr[b]) < 5e-3, f"underreporting {c}/{m}: factor transform at {a}")
        chk(all(0 < v <= 1 for v in rr.values()), f"underreporting {c}/{m}: reporting_rate out of (0,1]")
        chk(rr["hi90"] < 1.0, f"underreporting {c}/{m}: hi90 reporting_rate reaches 1.0")
for m in ("cases", "deaths"):
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(ur("Uganda", m, "reporting_rate")[k] <= ur("DRC", m, "reporting_rate")[k] + 1e-12,
            f"underreporting {m}: Uganda > DRC at {k}")

# --------------------------------------------------------- late reporting ----
FU = read(f"future_underreporting/{FD}_full.csv",
          ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"])
for c in ("DRC", "Uganda"):
    chk(len([r for r in FU if r["country"] == c]) == 18, f"late_reporting: {c} row count")
for r in FU:
    ordr(r, f"late {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE,
        "late_reporting: frame")
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(0.0 <= float(r[k]) <= 1.0, f"late {r['country']}/{r['metric']}: fraction out of [0,1]")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "late: horizon-0 row")
    else:
        chk(r["horizon_week_ending"] == HZ[r["horizon"]][1], "late: horizon week-ending")
def fu(c, m, qn, h, k="median"):
    return float(next(r[k] for r in FU if r["country"] == c and r["metric"] == m
                      and r["quantity"] == qn and r["horizon"] == h))
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        u0 = fu(c, m, "unreported_this_week", "0")
        cum = 0.0
        for h in ("+1", "+2", "+3", "+4"):
            cum += fu(c, m, "late_report_fraction", h)
            chk(abs(fu(c, m, "still_unreported_fraction", h) - (u0 - cum)) < 1.5e-3,
                f"late {c}/{m}/{h}: residual identity")
        chk(abs(u0 - (cum + fu(c, m, "still_unreported_fraction", "+4"))) < 1.5e-3,
            f"late {c}/{m}: sum identity")
        for k in ("median", "lo50", "hi50", "lo90", "hi90"):
            vals = [fu(c, m, "still_unreported_fraction", h, k) for h in ("+1", "+2", "+3", "+4")]
            chk(all(a >= b - 1e-12 for a, b in zip(vals, vals[1:])),
                f"late {c}/{m}/{k}: still_unreported not non-increasing {vals}")
            # residual at +4 >= permanent underreporting_rate at the same quantile
            chk(vals[-1] >= ur(c, m, "underreporting_rate")[k] - 1e-9,
                f"late {c}/{m}/{k}: still_unreported_+4 {vals[-1]} < underreporting_rate")

# ------------------------------------------------------------ shared frame ---
tup = lambda rows: {(r["forecast_date"], r["anchor_date"], r["days_from_anchor"],
                     r["horizon"], r["horizon_date"]) for r in rows}
chk(tup(NUM) == tup(TP) == tup(SP),
    "shared frame: (forecast_date, anchor_date, days_from_anchor, horizon, horizon_date) differ across files")
chk(tup(NUM) == {(FD, AD, str(d), h, hd) for h, (d, hd) in HZ.items()}, "shared frame: unexpected tuples")

# -------------------------------------------------- Numbers <-> turning pts --
for h in HZ:
    grow = tp("DRC", "cases", h, "continued_trend") + tp("DRC", "cases", h, "reacceleration")
    chk(grow > tp("DRC", "cases", h, "peak_decline"),
        f"coherence {h}: peak_decline exceeds continued+reaccel while the median is near-flat")
ug_num = [1 - 0 for _ in HZ]
print(f"rows: numbers {len(NUM)}, turning_points {len(TP)}, spread {len(SP)}, "
      f"underreporting {len(UR)}, future_underreporting {len(FU)}")
if fails:
    print(f"VALIDATION FAILED - {len(fails)} problem(s):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("VALIDATION: all checks passed")
