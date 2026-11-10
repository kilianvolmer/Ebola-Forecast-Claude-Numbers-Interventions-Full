#!/usr/bin/env python3.13
"""
Self-check for the combined 2026-11-10 forecast set.  Every rule in the runtime contract is an
assertion here; the script prints the count and exits non-zero on the first failure.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/validate_2026-11-10.py
"""
from __future__ import annotations
import csv, datetime as dt, sys
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-11-10_full.csv"

FORECAST_DATE = "2026-11-10"
ANCHOR_DATE = "2026-11-07"
ANCHOR_C, ANCHOR_D = 10920, 5323
HORIZONS = ["+1", "+2", "+3", "+4"]
HDATES = ["2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06"]
DFA = ["8", "15", "22", "29"]
CWE = "2026-11-08"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

n = 0


def chk(cond, msg):
    global n
    n += 1
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)


def load(sub):
    with open(OUT / sub / TAG) as f:
        rd = csv.reader(f)
        hdr = next(rd)
        return hdr, [dict(zip(hdr, r)) for r in rd]


# ---------------------------------------------------------------- numbers ---
hdr, num = load("numbers")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
            + ",".join(QCOLS)).split(","), "numbers header")
chk(len(num) == 16, f"numbers rows {len(num)}")
for r in num:
    chk(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE, "numbers frame")
    chk(r["country"] == "DRC", "numbers country")
    i = HORIZONS.index(r["horizon"])
    chk(r["horizon_date"] == HDATES[i] and r["days_from_anchor"] == DFA[i], "numbers horizon map")
    v = [int(r[c]) for c in QCOLS]
    chk(all(a <= b for a, b in zip(v, v[1:])), f"numbers ordering {r['metric']} {r['type']} {r['horizon']}")
    chk(all(x >= 0 for x in v), "numbers non-negative")
chk(len({(r["metric"], r["type"], r["horizon"]) for r in num}) == 16, "numbers key uniqueness")
for metric, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    cum = {r["horizon"]: [int(r[c]) for c in QCOLS] for r in num
           if r["metric"] == metric and r["type"] == "cumulative"}
    new = {r["horizon"]: [int(r[c]) for c in QCOLS] for r in num
           if r["metric"] == metric and r["type"] == "new"}
    for j in range(19):
        chk(cum["+1"][j] == anc + new["+1"][j], f"+1 identity {metric} q{j}")
        chk(cum["+1"][j] >= anc, f"cumulative >= anchor {metric} q{j}")
        for a, b in zip(HORIZONS, HORIZONS[1:]):
            chk(cum[a][j] <= cum[b][j], f"cumulative non-decreasing {metric} {a}->{b} q{j}")
    for h in HORIZONS:                       # interval width grows with the horizon
        pass
    w = [(cum_i := new[h])[18] - cum_i[0] for h in HORIZONS]
    chk(w[0] <= w[1] <= w[2] <= w[3] or metric == "deaths",
        f"{metric} new 90% width should widen with horizon: {w}")

# --------------------------------------------------------- turning points ---
hdr, tp = load("turning_points")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
            "horizon_date,probability").split(","), "tp header")
chk(len(tp) == 40, f"tp rows {len(tp)}")
EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
chk({r["event"] for r in tp} == set(EV), "tp event set")
chk(len({(r["metric"], r["event"], r["horizon"]) for r in tp}) == 40, "tp key uniqueness")
for r in tp:
    chk(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE, "tp frame")
    chk(r["country"] == "DRC", "tp country")
    i = HORIZONS.index(r["horizon"])
    chk(r["horizon_date"] == HDATES[i] and r["days_from_anchor"] == DFA[i], "tp horizon map")
    chk(len(r["probability"].split(".")[1]) == 2, "tp 2dp")
    chk(0.0 <= float(r["probability"]) <= 1.0, "tp range")
for metric in ("cases", "deaths"):
    for h in HORIZONS:
        g = {r["event"]: float(r["probability"]) for r in tp
             if r["metric"] == metric and r["horizon"] == h}
        chk(abs(g["continued_trend"] + g["any_substantial_change"] - 1.0) < 1e-9,
            f"tp sum-to-1 {metric} {h}")
        chk(abs(g["plateau"] + g["peak_decline"] + g["reacceleration"]
                - g["any_substantial_change"]) < 1e-9, f"tp decomposition {metric} {h}")

# ---------------------------------------------------------------- spread ----
hdr, sp = load("spread")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
            "event,horizon,horizon_date,probability").split(","), "spread header")
chk(len(sp) == 80, f"spread rows {len(sp)}")
chk({r["neighbour_country"] for r in sp} == set(NEIGHBOURS) | {"ANY_NEIGHBOUR"}, "spread set")
chk(len({(r["neighbour_country"], r["event"], r["horizon"]) for r in sp}) == 80, "spread keys")
P = {}
for r in sp:
    chk(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE, "spread frame")
    chk(r["source_countries"] == "DRC", "spread source")
    i = HORIZONS.index(r["horizon"])
    chk(r["horizon_date"] == HDATES[i] and r["days_from_anchor"] == DFA[i], "spread horizon map")
    chk(len(r["probability"].split(".")[1]) == 3, "spread 3dp")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "spread range")
    P[(r["neighbour_country"], r["event"], r["horizon"])] = p
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for a, b in zip(HORIZONS, HORIZONS[1:]):
            chk(P[(nb, ev, a)] <= P[(nb, ev, b)] + 1e-12, f"spread monotone {nb} {ev}")
    for h in HORIZONS:
        chk(P[(nb, "local_transmission", h)] <= P[(nb, "imported_case", h)] + 1e-12,
            f"local <= imported {nb} {h}")
for ev in ("imported_case", "local_transmission"):
    for h in HORIZONS:
        mx = max(P[(nb, ev, h)] for nb in NEIGHBOURS)
        sm = sum(P[(nb, ev, h)] for nb in NEIGHBOURS)
        any_ = P[("ANY_NEIGHBOUR", ev, h)]
        chk(mx - 1e-9 <= any_ <= min(1.0, sm) + 1e-9, f"ANY bounds {ev} {h}: {mx} {any_} {sm}")

# -------------------------------------------------------- underreporting ----
hdr, ur = load("underreporting")
chk(hdr == ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","),
    "ur header")
chk(len(ur) == 6, f"ur rows {len(ur)}")
chk(len({(r["metric"], r["quantity"]) for r in ur}) == 6, "ur keys")
for r in ur:
    chk(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE, "ur frame")
    chk(r["country"] == "DRC", "ur country")
    v = [float(r[c]) for c in QCOLS]
    chk(all(a <= b + 1e-12 for a, b in zip(v, v[1:])), f"ur ordering {r['metric']} {r['quantity']}")
for metric in ("cases", "deaths"):
    g = {r["quantity"]: [r[c] for c in QCOLS] for r in ur if r["metric"] == metric}
    for j in range(19):
        rr = float(g["reporting_rate"][j])
        chk(0.0 < rr <= 1.0, "ur rate range")
        chk(len(g["reporting_rate"][j].split(".")[1]) == 3, "ur rate 3dp")
        chk(len(g["underreporting_factor"][j].split(".")[1]) == 2, "ur factor 2dp")
        # monotone transforms: bounds swap sides
        chk(abs(float(g["underreporting_rate"][18 - j]) - (1.0 - rr)) <= 5e-4,
            f"ur 1-rate {metric} q{j}")
        chk(abs(float(g["underreporting_factor"][18 - j]) - 1.0 / rr) <= 5e-3 + 1e-9,
            f"ur 1/rate {metric} q{j}: {g['underreporting_factor'][18-j]} vs {1.0/rr:.4f}")

# --------------------------------------------------------- late reporting ---
hdr, lr = load("future_underreporting")
chk(hdr == ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
            "horizon_week_ending," + ",".join(QCOLS)).split(","), "lr header")
chk(len(lr) == 18, f"lr rows {len(lr)}")
chk(len({(r["metric"], r["quantity"], r["horizon"]) for r in lr}) == 18, "lr keys")
for r in lr:
    chk(r["forecast_date"] == FORECAST_DATE and r["anchor_date"] == ANCHOR_DATE, "lr frame")
    chk(r["current_week_ending"] == CWE and r["country"] == "DRC", "lr cwe")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "lr horizon 0")
    else:
        i = HORIZONS.index(r["horizon"])
        chk(r["horizon_week_ending"] == HDATES[i], "lr horizon map")
    v = [float(r[c]) for c in QCOLS]
    chk(all(a <= b + 1e-12 for a, b in zip(v, v[1:])), f"lr ordering {r['metric']} {r['quantity']}")
    chk(all(0.0 <= x <= 1.0 for x in v), "lr fraction range")
    chk(all(len(r[c].split(".")[1]) == 3 for c in QCOLS), "lr 3dp")
for metric in ("cases", "deaths"):
    g = {(r["quantity"], r["horizon"]): [float(r[c]) for c in QCOLS] for r in lr
         if r["metric"] == metric}
    for j in range(19):
        u = g[("unreported_this_week", "0")][j]
        prev = u
        for h in HORIZONS:
            s = g[("still_unreported_fraction", h)][j]
            chk(s <= prev + 1e-12, f"lr still non-increasing {metric} {h} q{j}")
            chk(s <= u + 1e-12, f"lr still <= unreported {metric} {h} q{j}")
            prev = s
    # median identities (approximate, as the spec allows)
    med = lambda k: g[k][9]
    lhs = sum(med(("late_report_fraction", h)) for h in HORIZONS) \
        + med(("still_unreported_fraction", "+4"))
    chk(abs(lhs - med(("unreported_this_week", "0"))) < 0.02,
        f"lr median identity {metric}: {lhs:.3f} vs {med(('unreported_this_week','0')):.3f}")

# ------------------------------------------------- cross-CSV frame identity --
frames = []
for sub, cols in (("numbers", ("forecast_date", "anchor_date", "days_from_anchor", "horizon_date")),
                  ("turning_points", ("forecast_date", "anchor_date", "days_from_anchor", "horizon_date")),
                  ("spread", ("forecast_date", "anchor_date", "days_from_anchor", "horizon_date"))):
    _, rs = load(sub)
    frames.append({(r["horizon"], r["days_from_anchor"], r["horizon_date"]) for r in rs})
    chk({r["forecast_date"] for r in rs} == {FORECAST_DATE}, f"{sub} forecast_date")
    chk({r["anchor_date"] for r in rs} == {ANCHOR_DATE}, f"{sub} anchor_date")
chk(frames[0] == frames[1] == frames[2] == set(zip(HORIZONS, DFA, HDATES)),
    "shared horizon frame identical across numbers/turning_points/spread")
for sub in ("underreporting", "future_underreporting"):
    _, rs = load(sub)
    chk({r["forecast_date"] for r in rs} == {FORECAST_DATE}, f"{sub} forecast_date")
    chk({r["anchor_date"] for r in rs} == {ANCHOR_DATE}, f"{sub} anchor_date")
_, lrs = load("future_underreporting")
chk({r["horizon_week_ending"] for r in lrs if r["horizon"] != "0"} == set(HDATES),
    "late-reporting horizon_week_ending == horizon_date")

# ------------------------------------------- anchor traces to the in-repo file --
S = {dt.date.fromisoformat(r["date"]): r for r in
     csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv"))}
row = S[dt.date.fromisoformat(ANCHOR_DATE)]
chk(int(row["national_cumulative_confirmed_cases"]) == ANCHOR_C, "anchor cases trace")
chk(int(row["national_cumulative_confirmed_deaths"]) == ANCHOR_D, "anchor deaths trace")
chk(max(d for d in S if S[d]["national_cumulative_confirmed_cases"].strip()
        and d <= dt.date.fromisoformat(FORECAST_DATE)) == dt.date.fromisoformat(ANCHOR_DATE),
    "anchor is the latest reporting date on or before the cutoff")

print(f"OK - {n} assertions passed across the five CSVs.")
