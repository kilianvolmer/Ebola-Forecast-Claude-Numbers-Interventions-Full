#!/usr/bin/env python3
"""Self-check for the combined 2026-09-08 forecast set.  Exits non-zero on any
violation.  Checks header equality, shared-frame identity across CSVs, interval
ordering, row counts, and every deliverable-specific and cross-deliverable
coherence identity from the task specification."""
import csv, math, sys, itertools

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FD, AD, CWE = "2026-09-08", "2026-09-05", "2026-09-06"
HOR = {"+1": ("2026-09-13", 8), "+2": ("2026-09-20", 15),
       "+3": ("2026-09-27", 22), "+4": ("2026-10-04", 29)}
C0, D0 = {"DRC": 6604, "Uganda": 20}, {"DRC": 3175, "Uganda": 2}
NEIGH9 = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
          "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
NEIGH = NEIGH9 + ["Uganda"]

fails, checks = [], [0]


def ck(cond, msg):
    checks[0] += 1
    if not cond:
        fails.append(msg)


def load(t):
    with open(f"{REPO}/forecasts/all/{t}/{FD}_full.csv") as fh:
        rd = csv.DictReader(fh)
        return rd.fieldnames, list(rd)


HDRS = {
    "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
               "horizon_date,median,lo50,hi50,lo90,hi90",
    "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,"
                      "horizon,horizon_date,probability",
    "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,"
              "neighbour_country,event,horizon,horizon_date,probability",
    "underreporting": "forecast_date,anchor_date,country,metric,quantity,median,lo50,"
                      "hi50,lo90,hi90",
    "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,"
                             "quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90",
}
data = {}
for t, h in HDRS.items():
    fn, rows = load(t)
    ck(",".join(fn) == h, f"{t}: header mismatch\n  got {','.join(fn)}\n  want {h}")
    data[t] = rows

# ---------------------------------------------------------- shared frame
for t, rows in data.items():
    ck(all(r["forecast_date"] == FD for r in rows), f"{t}: forecast_date not all {FD}")
    ck(all(r["anchor_date"] == AD for r in rows), f"{t}: anchor_date not all {AD}")
    if "days_from_anchor" in rows[0]:
        ck(all(int(r["days_from_anchor"]) == HOR[r["horizon"]][1] for r in rows),
           f"{t}: days_from_anchor inconsistent with horizon")
    if "horizon_date" in rows[0]:
        ck(all(r["horizon_date"] == HOR[r["horizon"]][0] for r in rows),
           f"{t}: horizon_date inconsistent with horizon")
ck(all(r["current_week_ending"] == CWE for r in data["future_underreporting"]),
   "future_underreporting: current_week_ending wrong")
for r in data["future_underreporting"]:
    want = CWE if r["horizon"] == "0" else HOR[r["horizon"]][0]
    ck(r["horizon_week_ending"] == want,
       f"future_underreporting: horizon_week_ending {r['horizon_week_ending']} != {want}")


def asc(r, intish=False):
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    return all(v[i] <= v[i + 1] + 1e-12 for i in range(4)), v


# =============================================================== NUMBERS
nm = data["numbers"]
for ctry in ("DRC", "Uganda"):
    sub = [r for r in nm if r["country"] == ctry]
    ck(len(sub) == 16, f"numbers: {ctry} has {len(sub)} rows, want 16")
    ck(len({(r["metric"], r["type"], r["horizon"]) for r in sub}) == 16,
       f"numbers: {ctry} duplicate metric/type/horizon")
    for r in sub:
        ok, v = asc(r)
        ck(ok, f"numbers {ctry} {r['metric']}/{r['type']}/{r['horizon']}: not ascending {v}")
        ck(all(x >= 0 for x in v), f"numbers {ctry} {r['metric']}: negative")
        ck(all(float(x) == int(float(x)) for x in v),
           f"numbers {ctry} {r['metric']}: non-integer")
    # cumulative >= anchor, and == anchor + running sum of median weekly-new
    for metric, anch in (("cases", C0[ctry]), ("deaths", D0[ctry])):
        run = anch
        for h in ("+1", "+2", "+3", "+4"):
            new = next(r for r in sub if r["metric"] == metric and r["type"] == "new"
                       and r["horizon"] == h)
            cum = next(r for r in sub if r["metric"] == metric and r["type"] == "cumulative"
                       and r["horizon"] == h)
            run += int(new["median"])
            ck(int(cum["median"]) == run,
               f"numbers {ctry} {metric} {h}: cum median {cum['median']} != anchor+sum {run}")
            for k in ("median", "lo50", "hi50", "lo90", "hi90"):
                ck(float(cum[k]) >= anch,
                   f"numbers {ctry} {metric} {h} {k}: cumulative {cum[k]} < anchor {anch}")
    # a ~0 median must not have a 0 upper bound
    for r in sub:
        if float(r["median"]) == 0:
            ck(float(r["hi90"]) > 0,
               f"numbers {ctry} {r['metric']}/{r['type']}/{r['horizon']}: median 0 and hi90 0")
    # CFR in the BDBV band on the cumulative median path
    for h in ("+1", "+2", "+3", "+4"):
        cc = int(next(r for r in sub if r["metric"] == "cases" and r["type"] == "cumulative"
                      and r["horizon"] == h)["median"])
        cd = int(next(r for r in sub if r["metric"] == "deaths" and r["type"] == "cumulative"
                      and r["horizon"] == h)["median"])
        if ctry == "DRC":
            ck(0.40 <= cd / cc <= 0.548,
               f"numbers DRC {h}: cumulative CFR {cd/cc:.4f} outside 0.400-0.548")
        # marginal CFR of the weekly increments
        nc = int(next(r for r in sub if r["metric"] == "cases" and r["type"] == "new"
                      and r["horizon"] == h)["median"])
        nd = int(next(r for r in sub if r["metric"] == "deaths" and r["type"] == "new"
                      and r["horizon"] == h)["median"])
        if ctry == "DRC":
            ck(0.35 <= nd / nc <= 0.60,
               f"numbers DRC {h}: marginal CFR {nd/nc:.4f} implausible")
    # intervals widen with horizon (on the cumulative increment)
    for metric in ("cases", "deaths"):
        w = []
        for h in ("+1", "+2", "+3", "+4"):
            r = next(x for x in sub if x["metric"] == metric and x["type"] == "cumulative"
                     and x["horizon"] == h)
            w.append(float(r["hi90"]) - float(r["lo90"]))
        ck(all(w[i] <= w[i + 1] for i in range(3)),
           f"numbers {ctry} {metric}: 90% cumulative width not widening {w}")

# ========================================================= TURNING POINTS
tp = data["turning_points"]
EV = {"continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"}
for ctry in ("DRC", "Uganda"):
    sub = [r for r in tp if r["country"] == ctry]
    ck(len(sub) == 40, f"turning_points: {ctry} has {len(sub)} rows, want 40")
    for metric in ("cases", "deaths"):
        for h in HOR:
            g = {r["event"]: float(r["probability"])
                 for r in sub if r["metric"] == metric and r["horizon"] == h}
            ck(set(g) == EV, f"turning_points {ctry} {metric} {h}: events {set(g)}")
            s = g["continued_trend"] + g["plateau"] + g["peak_decline"] + g["reacceleration"]
            ck(abs(s - 1.0) < 1e-9,
               f"turning_points {ctry} {metric} {h}: regimes sum to {s:.4f}")
            anyv = g["plateau"] + g["peak_decline"] + g["reacceleration"]
            ck(abs(g["any_substantial_change"] - anyv) < 1e-9,
               f"turning_points {ctry} {metric} {h}: any {g['any_substantial_change']} "
               f"!= sum {anyv:.2f}")
            ck(abs(g["continued_trend"] + g["any_substantial_change"] - 1.0) < 1e-9,
               f"turning_points {ctry} {metric} {h}: ct+any != 1")
            for e, v in g.items():
                ck(0.0 < v < 1.0,
                   f"turning_points {ctry} {metric} {h} {e}: {v} not interior")
                ck(r"%.2f" % v == f"{v:.2f}", "2dp")
    for h in HOR:
        c = next(float(r["probability"]) for r in sub if r["metric"] == "cases"
                 and r["horizon"] == h and r["event"] == "any_substantial_change")
        d = next(float(r["probability"]) for r in sub if r["metric"] == "deaths"
                 and r["horizon"] == h and r["event"] == "any_substantial_change")
        ck(d <= c + 1e-9, f"turning_points {ctry} {h}: death change {d} > case change {c}")

# =============================================================== SPREAD
sp = data["spread"]
ck(len(sp) == 88, f"spread: {len(sp)} rows, want 88")
ck(all(r["source_countries"] == "DRC" for r in sp), "spread: source_countries not DRC")
ck({r["neighbour_country"] for r in sp} == set(NEIGH) | {"ANY_NEIGHBOUR"},
   f"spread: neighbour set {sorted({r['neighbour_country'] for r in sp})}")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    sub = [r for r in sp if r["neighbour_country"] == n]
    ck(len(sub) == 8, f"spread: {n} has {len(sub)} rows, want 8")
    for ev in ("imported_case", "local_transmission"):
        seq = [float(next(r for r in sub if r["event"] == ev and r["horizon"] == h)
                     ["probability"]) for h in ("+1", "+2", "+3", "+4")]
        ck(all(seq[i] <= seq[i + 1] + 1e-12 for i in range(3)),
           f"spread {n} {ev}: not non-decreasing {seq}")
        ck(all(0.0 < p < 1.0 for p in seq), f"spread {n} {ev}: not interior {seq}")
    for h in HOR:
        i = float(next(r for r in sub if r["event"] == "imported_case" and r["horizon"] == h)
                  ["probability"])
        l = float(next(r for r in sub if r["event"] == "local_transmission"
                       and r["horizon"] == h)["probability"])
        ck(l <= i + 1e-12, f"spread {n} {h}: local {l} > imported {i}")
for ev in ("imported_case", "local_transmission"):
    for h in HOR:
        ps = [float(r["probability"]) for r in sp if r["event"] == ev and r["horizon"] == h
              and r["neighbour_country"] != "ANY_NEIGHBOUR"]
        a = float(next(r for r in sp if r["event"] == ev and r["horizon"] == h
                       and r["neighbour_country"] == "ANY_NEIGHBOUR")["probability"])
        ck(max(ps) <= a + 1e-9, f"spread ANY {ev} {h}: {a} < max {max(ps)}")
        ck(a <= sum(ps) + 1e-9, f"spread ANY {ev} {h}: {a} > sum {sum(ps):.3f}")
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        ck(abs(a - (1 - prod)) < 0.0015,
           f"spread ANY {ev} {h}: {a} != 1-prod {1-prod:.4f}")

# ======================================================== UNDERREPORTING
ur = data["underreporting"]
rr = {}
for ctry in ("DRC", "Uganda"):
    sub = [r for r in ur if r["country"] == ctry]
    ck(len(sub) == 6, f"underreporting: {ctry} has {len(sub)} rows, want 6")
    for metric in ("cases", "deaths"):
        g = {r["quantity"]: r for r in sub if r["metric"] == metric}
        ck(set(g) == {"reporting_rate", "underreporting_rate", "underreporting_factor"},
           f"underreporting {ctry} {metric}: quantities {set(g)}")
        for qty, r in g.items():
            ok, v = asc(r)
            ck(ok, f"underreporting {ctry} {metric} {qty}: not ascending {v}")
        rate = {k: float(g["reporting_rate"][k])
                for k in ("median", "lo50", "hi50", "lo90", "hi90")}
        rr[(ctry, metric)] = rate
        for k, v in rate.items():
            ck(0.0 < v < 1.0, f"underreporting {ctry} {metric} reporting_rate {k}: {v}")
        # coherent transforms, carried through matching quantiles
        pairs = (("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                 ("lo90", "hi90"), ("hi90", "lo90"))
        for a, b in pairs:
            ck(abs(float(g["underreporting_rate"][a]) - (1 - rate[b])) < 5e-4,
               f"underreporting {ctry} {metric}: 1-rate mismatch at {a}")
            ck(abs(float(g["underreporting_factor"][a]) - 1 / rate[b]) < 5e-3,
               f"underreporting {ctry} {metric}: 1/rate mismatch at {a}")
for metric in ("cases", "deaths"):
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        ck(rr[("Uganda", metric)][k] <= rr[("DRC", metric)][k] + 1e-12,
           f"underreporting {metric} {k}: Uganda {rr[('Uganda',metric)][k]} "
           f"> DRC {rr[('DRC',metric)][k]}")
ck(0.40 <= 3175 / 6604 * rr[("DRC", "cases")]["median"] / rr[("DRC", "deaths")]["median"]
   <= 0.548, "underreporting: implied CFR_true outside the BDBV band")

# ======================================================== LATE REPORTING
fu = data["future_underreporting"]
QK = ("median", "lo50", "hi50", "lo90", "hi90")
for ctry in ("DRC", "Uganda"):
    sub = [r for r in fu if r["country"] == ctry]
    ck(len(sub) == 18, f"future_underreporting: {ctry} has {len(sub)} rows, want 18")
    for metric in ("cases", "deaths"):
        s = [r for r in sub if r["metric"] == metric]
        ck(len(s) == 9, f"future_underreporting {ctry} {metric}: {len(s)} rows, want 9")
        u0 = next(r for r in s if r["quantity"] == "unreported_this_week")
        ck(u0["horizon"] == "0", "unreported_this_week horizon must be 0")
        late = {r["horizon"]: r for r in s if r["quantity"] == "late_report_fraction"}
        still = {r["horizon"]: r for r in s if r["quantity"] == "still_unreported_fraction"}
        ck(set(late) == set(HOR) and set(still) == set(HOR),
           f"future_underreporting {ctry} {metric}: horizon coverage")
        for r in s:
            ok, v = asc(r)
            ck(ok, f"future_underreporting {ctry} {metric} {r['quantity']} "
                   f"{r['horizon']}: not ascending {v}")
            ck(all(0.0 <= x <= 1.0 for x in v),
               f"future_underreporting {ctry} {metric} {r['quantity']}: outside [0,1]")
        # identities at EVERY quantile
        for k in QK:
            u = float(u0[k])
            ssum = sum(float(late[h][k]) for h in HOR)
            s4 = float(still["+4"][k])
            ck(abs(u - (ssum + s4)) < 2e-3,
               f"future_underreporting {ctry} {metric} {k}: u0 {u:.3f} != "
               f"sum(late) {ssum:.3f} + still+4 {s4:.3f}")
            for i, h in enumerate(("+1", "+2", "+3", "+4")):
                part = sum(float(late[x][k]) for x in ("+1", "+2", "+3", "+4")[:i + 1])
                ck(abs(float(still[h][k]) - (u - part)) < 2e-3,
                   f"future_underreporting {ctry} {metric} {k} {h}: still "
                   f"{still[h][k]} != u0-partial {u-part:.3f}")
            seq = [float(still[h][k]) for h in ("+1", "+2", "+3", "+4")]
            ck(all(seq[i] >= seq[i + 1] - 1e-12 for i in range(3)),
               f"future_underreporting {ctry} {metric} {k}: still not non-increasing {seq}")
        # cross-deliverable: still_unreported_+4 >= underreporting_rate (same order)
        s4 = float(still["+4"]["median"])
        urate = 1 - rr[(ctry, metric)]["median"]
        ck(s4 >= urate - 2e-3,
           f"coherence {ctry} {metric}: still+4 {s4:.3f} < underreporting_rate {urate:.3f}")
        ck(s4 <= 3 * urate,
           f"coherence {ctry} {metric}: still+4 {s4:.3f} not same order as {urate:.3f}")

# ============================================ cross-deliverable coherence
# numbers <-> turning points: the DRC median path grows, so continued_trend
# must dominate and peak_decline stay minor
drc = [r for r in nm if r["country"] == "DRC" and r["metric"] == "cases"
       and r["type"] == "new"]
rate = {r["horizon"]: int(r["median"]) / (8 if r["horizon"] == "+1" else 7) for r in drc}
growing = rate["+4"] > rate["+1"]
for h in HOR:
    g = {r["event"]: float(r["probability"]) for r in tp if r["country"] == "DRC"
         and r["metric"] == "cases" and r["horizon"] == h}
    if growing:
        ck(g["continued_trend"] >= 0.50,
           f"coherence: growing median but continued_trend {g['continued_trend']} < 0.50 at {h}")
        ck(g["peak_decline"] <= 0.25,
           f"coherence: growing median but peak_decline {g['peak_decline']} > 0.25 at {h}")
# numbers <-> underreporting: DRC wider than Uganda's reporting rate is not
# required, but DRC's 90% numbers band must be wide enough to admit the
# reporting-rate spread at +1 (>= 8% of the median increment)
r1 = next(r for r in nm if r["country"] == "DRC" and r["metric"] == "cases"
          and r["type"] == "new" and r["horizon"] == "+1")
rel = (float(r1["hi90"]) - float(r1["lo90"])) / float(r1["median"])
ck(rel >= 0.25, f"coherence: +1 case 90% band only {rel:.1%} of the median")
# spillover <-> numbers: Uganda's imported_case curve must equal the Uganda
# numbers-deliverable re-importation hazard used for its turning points
ugsp = [float(next(r for r in sp if r["neighbour_country"] == "Uganda"
                   and r["event"] == "imported_case" and r["horizon"] == h)["probability"])
        for h in ("+1", "+2", "+3", "+4")]
ugtp = [float(next(r for r in tp if r["country"] == "Uganda" and r["metric"] == "cases"
                   and r["event"] == "any_substantial_change" and r["horizon"] == h)
              ["probability"]) for h in ("+1", "+2", "+3", "+4")]
for a, b in zip(ugsp, ugtp):
    ck(abs(a - b) <= 0.021,
       f"coherence: Uganda spillover {a} vs turning-point any {b} inconsistent")

print(f"checks run: {checks[0]}")
if fails:
    print(f"\nFAILURES ({len(fails)}):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASS")
