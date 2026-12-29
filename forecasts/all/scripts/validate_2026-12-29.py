#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Self-check for the five CSVs of the 2026-12-29 combined run.

Checks, per deliverable:
  * exact header, exact row count, exact key set
  * interval ordering (lo90 <= lo80 <= ... <= median <= ... <= hi90) everywhere
  * NUMBERS       cumulative >= anchor, non-decreasing across horizons at EVERY quantile,
                  +1 cumulative == anchor + +1 new at EVERY quantile, non-negative integers
  * TURNING POINTS continued + any == 1 and any == plateau + peak + reacceleration, 2 dp,
                  probabilities in [0, 1]
  * SPILLOVER     non-decreasing in k, local <= imported, Frechet bounds on ANY_NEIGHBOUR,
                  the neighbour set, the documented ranking South Sudan > Rwanda > Burundi
  * UNDERREPORTING coherent monotone transforms of the written reporting_rate
  * LATE REPORTING still_unreported non-increasing in k and <= unreported_this_week at every
                  quantile level; fractions in [0, 1]
  * SHARED FRAME  forecast_date / anchor_date / days_from_anchor / horizon_date identical
                  across every CSV that carries them

Run:  python3 -I forecasts/all/scripts/validate_2026-12-29.py
"""
import csv
import datetime as dt
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
TAG = "2026-12-29_full.csv"

FORECAST_DATE = "2026-12-29"
ANCHOR_DATE = "2026-12-25"
ANCHOR = {"cases": 14001, "deaths": 7066}
HORIZONS = ["2027-01-03", "2027-01-10", "2027-01-17", "2027-01-24"]
DFA = ["9", "16", "23", "30"]
CURRENT_WEEK_ENDING = "2026-12-27"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

FAIL = []


def chk(cond, msg):
    if cond:
        print("  ok   %s" % msg)
    else:
        print("  FAIL %s" % msg)
        FAIL.append(msg)


def load(sub, header):
    p = OUT / sub / TAG
    raw = p.read_text().splitlines()
    chk(raw[0] == header, "%s header byte-identical" % sub)
    return list(csv.DictReader(raw))


print("=" * 74)
print("1. NUMBERS")
NUM_H = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
         "horizon_date," + ",".join(QN))
rows = load("numbers", NUM_H)
chk(len(rows) == 16, "16 rows (got %d)" % len(rows))
keys = {(r["metric"], r["type"], r["horizon"]) for r in rows}
chk(keys == {(m, t, f"+{k+1}") for m in ("cases", "deaths")
             for t in ("new", "cumulative") for k in range(4)}, "exact key set")
ok_int = ok_ord = True
for r in rows:
    v = [r[q] for q in QN]
    ok_int &= all(x.lstrip("-").isdigit() and int(x) >= 0 for x in v)
    ok_ord &= all(int(v[i]) <= int(v[i + 1]) for i in range(len(v) - 1))
chk(ok_int, "all values non-negative integers")
chk(ok_ord, "interval ordering lo90 <= ... <= hi90 in all 16 rows")
by = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
ok = True
for m in ("cases", "deaths"):
    for q in QN:
        ok &= int(by[(m, "cumulative", "+1")][q]) == ANCHOR[m] + int(by[(m, "new", "+1")][q])
chk(ok, "+1 cumulative == anchor + +1 new at every one of the 19 quantile levels")
ok = True
for m in ("cases", "deaths"):
    for k in range(4):
        for q in QN:
            ok &= int(by[(m, "cumulative", f"+{k+1}")][q]) >= ANCHOR[m]
            if k:
                ok &= (int(by[(m, "cumulative", f"+{k+1}")][q])
                       >= int(by[(m, "cumulative", f"+{k}")][q]))
chk(ok, "cumulative >= anchor and non-decreasing across horizons at every quantile")
chk(all(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE
        and r["country"] == "DRC" for r in rows), "frame columns constant")
chk(all(r["horizon_date"] == HORIZONS[int(r["horizon"][1:]) - 1]
        and r["days_from_anchor"] == DFA[int(r["horizon"][1:]) - 1] for r in rows),
    "horizon_date / days_from_anchor match the shared frame")

print("\n2. TURNING POINTS")
TP_H = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
        "horizon_date,probability")
tp = load("turning_points", TP_H)
chk(len(tp) == 40, "40 rows (got %d)" % len(tp))
EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
chk({(r["metric"], r["event"], r["horizon"]) for r in tp}
    == {(m, e, f"+{k+1}") for m in ("cases", "deaths") for e in EV for k in range(4)},
    "exact key set")
chk(all(len(r["probability"].split(".")[1]) == 2 for r in tp), "probabilities to 2 dp")
chk(all(0.0 <= float(r["probability"]) <= 1.0 for r in tp), "probabilities in [0, 1]")
P = {(r["metric"], r["event"], r["horizon"]): float(r["probability"]) for r in tp}
ok1 = ok2 = True
for m in ("cases", "deaths"):
    for k in range(4):
        h = f"+{k+1}"
        ok1 &= abs(P[(m, "continued_trend", h)] + P[(m, "any_substantial_change", h)] - 1) < 1e-9
        ok2 &= abs(P[(m, "any_substantial_change", h)]
                   - (P[(m, "plateau", h)] + P[(m, "peak_decline", h)]
                      + P[(m, "reacceleration", h)])) < 1e-9
chk(ok1, "continued_trend + any_substantial_change == 1 for all 8 metric-horizons")
chk(ok2, "any_substantial_change == plateau + peak_decline + reacceleration")
chk(all(r["anchor_date"] == ANCHOR_DATE and r["forecast_date"] == FORECAST_DATE for r in tp)
    and all(r["horizon_date"] == HORIZONS[int(r["horizon"][1:]) - 1] for r in tp),
    "frame columns identical to NUMBERS")

print("\n3. SPILLOVER")
SP_H = ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
        "event,horizon,horizon_date,probability")
sp = load("spread", SP_H)
chk(len(sp) == 80, "80 rows (got %d)" % len(sp))
chk({r["neighbour_country"] for r in sp} == set(NEIGHBOURS) | {"ANY_NEIGHBOUR"},
    "neighbour set = the nine land neighbours + ANY_NEIGHBOUR")
chk(all(r["source_countries"] == "DRC" for r in sp), "source_countries == DRC")
chk(all(len(r["probability"].split(".")[1]) == 3 for r in sp), "probabilities to 3 dp")
S = {(r["neighbour_country"], r["event"], int(r["horizon"][1:])): float(r["probability"])
     for r in sp}
ok1 = ok2 = True
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(1, 5):
            if k > 1:
                ok1 &= S[(nb, ev, k)] >= S[(nb, ev, k - 1)] - 1e-12
        for k in range(1, 5):
            ok2 &= S[(nb, "local_transmission", k)] <= S[(nb, "imported_case", k)] + 1e-12
chk(ok1, "cumulative probabilities non-decreasing across +1..+4")
chk(ok2, "local_transmission <= imported_case everywhere")
ok = True
for ev in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        mx = max(S[(nb, ev, k)] for nb in NEIGHBOURS)
        sm = min(1.0, sum(S[(nb, ev, k)] for nb in NEIGHBOURS))
        ok &= mx - 1e-12 <= S[("ANY_NEIGHBOUR", ev, k)] <= sm + 1e-12
chk(ok, "max_i p_i <= ANY_NEIGHBOUR <= min(1, sum_i p_i) at every horizon and event")
chk(all(S[("South Sudan", "imported_case", k)] >= S[("Rwanda", "imported_case", k)]
        >= S[("Burundi", "imported_case", k)] for k in range(1, 5)),
    "documented ranking South Sudan >= Rwanda >= Burundi holds at every horizon")
chk(all(S[("Uganda", "imported_case", k)] == max(S[(nb, "imported_case", k)]
                                                 for nb in NEIGHBOURS) for k in range(1, 5)),
    "Uganda is the leading neighbour at every horizon")
chk(all(r["anchor_date"] == ANCHOR_DATE and r["forecast_date"] == FORECAST_DATE for r in sp)
    and all(r["horizon_date"] == HORIZONS[int(r["horizon"][1:]) - 1]
            and r["days_from_anchor"] == DFA[int(r["horizon"][1:]) - 1] for r in sp),
    "frame columns identical to NUMBERS")

print("\n4. UNDERREPORTING")
UR_H = "forecast_date,anchor_date,country,metric,quantity," + ",".join(QN)
ur = load("underreporting", UR_H)
chk(len(ur) == 6, "6 rows (got %d)" % len(ur))
chk({(r["metric"], r["quantity"]) for r in ur}
    == {(m, q) for m in ("cases", "deaths")
        for q in ("reporting_rate", "underreporting_rate", "underreporting_factor")},
    "exact key set")
U = {(r["metric"], r["quantity"]): r for r in ur}
ok_ord = True
for r in ur:
    v = [float(r[q]) for q in QN]
    ok_ord &= all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1))
chk(ok_ord, "interval ordering in all 6 rows")
ok1 = ok2 = ok3 = True
for m in ("cases", "deaths"):
    rr = [float(U[(m, "reporting_rate")][q]) for q in QN]
    ura = [float(U[(m, "underreporting_rate")][q]) for q in QN]
    uf = [float(U[(m, "underreporting_factor")][q]) for q in QN]
    ok1 &= all(0 < x <= 1 for x in rr)
    for i in range(19):
        ok2 &= abs(ura[i] - (1 - rr[18 - i])) < 5e-4
        ok3 &= abs(uf[i] - round(1 / rr[18 - i], 2)) < 5e-3
chk(ok1, "reporting_rate in (0, 1]")
chk(ok2, "underreporting_rate[q] == 1 - reporting_rate[mirror q] at all 19 levels")
chk(ok3, "underreporting_factor[q] == 1 / reporting_rate[mirror q] at all 19 levels")
chk(all(r["anchor_date"] == ANCHOR_DATE and r["forecast_date"] == FORECAST_DATE
        and r["country"] == "DRC" for r in ur), "frame columns identical to NUMBERS")
chk(not any("horizon" in k for k in ur[0]), "no horizon columns in the nowcast")

print("\n5. LATE REPORTING")
LR_H = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
        "horizon_week_ending," + ",".join(QN))
lr = load("future_underreporting", LR_H)
chk(len(lr) == 18, "18 rows (got %d)" % len(lr))
chk({(r["metric"], r["quantity"], r["horizon"]) for r in lr}
    == {(m, "unreported_this_week", "0") for m in ("cases", "deaths")}
    | {(m, q, f"+{k+1}") for m in ("cases", "deaths")
       for q in ("late_report_fraction", "still_unreported_fraction") for k in range(4)},
    "exact key set (9 rows per metric)")
ok_ord = ok_rng = True
for r in lr:
    v = [float(r[q]) for q in QN]
    ok_ord &= all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1))
    ok_rng &= all(0.0 <= x <= 1.0 for x in v)
chk(ok_ord, "interval ordering in all 18 rows")
chk(ok_rng, "all fractions in [0, 1]")
chk(all(len(r[q].split(".")[1]) == 3 for r in lr for q in QN), "fractions to 3 dp")
L = {(r["metric"], r["quantity"], r["horizon"]): r for r in lr}
ok1 = ok2 = True
for m in ("cases", "deaths"):
    unrep = [float(L[(m, "unreported_this_week", "0")][q]) for q in QN]
    prev = unrep
    for k in range(4):
        cur = [float(L[(m, "still_unreported_fraction", f"+{k+1}")][q]) for q in QN]
        for i in range(19):
            ok1 &= cur[i] <= prev[i] + 1e-12
            ok2 &= cur[i] <= unrep[i] + 1e-12
        prev = cur
chk(ok1, "still_unreported non-increasing in k at every quantile level")
chk(ok2, "still_unreported <= unreported_this_week at every quantile level")
chk(all(r["current_week_ending"] == CURRENT_WEEK_ENDING for r in lr),
    "current_week_ending == %s" % CURRENT_WEEK_ENDING)
chk(all(r["horizon_week_ending"] == HORIZONS[int(r["horizon"][1:]) - 1]
        for r in lr if r["horizon"] != "0"),
    "horizon_week_ending == the shared-frame horizon_date at the same +k")
chk(all(r["anchor_date"] == ANCHOR_DATE and r["forecast_date"] == FORECAST_DATE for r in lr),
    "frame columns identical to NUMBERS")
# the identities hold on the scenarios, so only approximately on the medians
for m in ("cases", "deaths"):
    u = float(L[(m, "unreported_this_week", "0")]["median"])
    s = sum(float(L[(m, "late_report_fraction", f"+{k+1}")]["median"]) for k in range(4)) \
        + float(L[(m, "still_unreported_fraction", "+4")]["median"])
    print("  info %-6s median identity: unreported %.3f vs sum of medians %.3f (gap %+.3f)"
          % (m, u, s, s - u))

print("\n6. CROSS-DELIVERABLE COHERENCE")
rr_c = float(U[("cases", "reporting_rate")]["median"])
rr_d = float(U[("deaths", "reporting_rate")]["median"])
for m, rr in (("cases", rr_c), ("deaths", rr_d)):
    vals = [rr * (1 - float(L[(m, "still_unreported_fraction", f"+{k+1}")]["median"]))
            for k in range(4)]
    chk(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(3)) and vals[3] <= rr + 1e-12,
        "%s: reporting_rate x (1 - still_+k) rises to the cumulative rate (%s -> %.3f)"
        % (m, [round(v, 3) for v in vals], rr))
med_new_c = [int(by[("cases", "new", f"+{k+1}")]["median"]) for k in range(4)]
med_new_d = [int(by[("deaths", "new", f"+{k+1}")]["median"]) for k in range(4)]
ratio = [d / c for c, d in zip(med_new_c, med_new_d)]
chk(all(0.50 < x < 0.68 for x in ratio),
    "implied reported death-to-case ratio on the medians stays in the observed band "
    "(%s; 28-day read 0.596)" % [round(x, 3) for x in ratio])
chk(abs(float(S[("Uganda", "imported_case", 4)])
        - max(S[(nb, "imported_case", 4)] for nb in NEIGHBOURS)) < 1e-12,
    "spillover is led by the neighbour bordering the dominant hotspot province")

print("\n" + "=" * 74)
if FAIL:
    print("FAILURES: %d" % len(FAIL))
    for f in FAIL:
        print("  - %s" % f)
    sys.exit(1)
print("ALL CHECKS PASSED")
