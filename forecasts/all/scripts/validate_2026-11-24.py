#!/usr/bin/env python3.13
"""
Self-check for the combined 2026-11-24 forecast set.  Every rule in the runtime contract is an
assertion here; the script prints the count and exits non-zero on the first failure.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/validate_2026-11-24.py
"""
from __future__ import annotations
import csv, datetime as dt, sys
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-11-24_full.csv"

FORECAST_DATE = "2026-11-24"
ANCHOR_DATE = "2026-11-20"
ANCHOR_C, ANCHOR_D = 11762, 5775
HORIZONS = ["+1", "+2", "+3", "+4"]
HDATES = ["2026-11-29", "2026-12-06", "2026-12-13", "2026-12-20"]
DFA = ["9", "16", "23", "30"]
CWE = "2026-11-22"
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
    # 90% interval width of `new` grows with the horizon, for BOTH metrics (as on 2026-11-17;
    # P_HARM is cut further to 0.09 this run, so the discrete harmonisation branch is an even
    # smaller part of the near-horizon upper tail).
    # The widths are compared RELATIVE to the median, not in absolute counts: the +1 block is
    # NINE days this run (anchor Friday 2026-11-20 -> horizon Sunday 2026-11-29) against seven
    # for +2..+4, so an absolute comparison would penalise the longer block for being longer.
    BLK = {"+1": 9, "+2": 7, "+3": 7, "+4": 7}
    w = [(new[h][18] - new[h][0]) / new[h][9] for h in HORIZONS]
    chk(w[0] <= w[1] <= w[2] <= w[3],
        f"{metric} new 90% width (as a share of the median) should widen with horizon: "
        + ", ".join(f"{x:.3f}" for x in w))
    wabs = [new[h][18] - new[h][0] for h in HORIZONS]
    chk(wabs[1] <= wabs[2] <= wabs[3],
        f"{metric} new 90% absolute width should widen across the three equal 7-day blocks: {wabs}")
    # cumulative medians must also be non-decreasing and consistent with the new medians
    cm = [cum[h][9] for h in HORIZONS]
    chk(cm[0] <= cm[1] <= cm[2] <= cm[3], f"{metric} cumulative medians non-decreasing")
    chk(cm[0] == anc + new["+1"][9], f"{metric} +1 cumulative median identity")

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

# ---------------------------------------------------------------------------
# Extra 2026-11-17 checks: reconciliation relationships that must hold between
# the five CSVs (Step 4 of the contract).
# ---------------------------------------------------------------------------
_, num2 = load("numbers")
_, ur2 = load("underreporting")
_, lr2 = load("future_underreporting")

# (a) Numbers <-> underreporting: the reported death-to-case ratio implied by the written
#     medians must stay inside a band around the anchor's reported ratio RHO0 = 0.5339 and the
#     28-day reported ratio 972/1886 = 0.5154, NOT around the true CFR.  The band is also
#     required to RISE weakly across horizons, which is the signature of a lagged death metric
#     while the case curve it follows is falling (LAG_D = 5 days in the model).
newmed = {(r["metric"], r["horizon"]): int(r["median"]) for r in num2 if r["type"] == "new"}
ratios = []
for h in HORIZONS:
    ratio = newmed[("deaths", h)] / newmed[("cases", h)]
    ratios.append(ratio)
    chk(0.47 <= ratio <= 0.58, f"implied reported D/C at {h} = {ratio:.3f} outside [0.47, 0.58]")
# tolerance 0.005: the ratios are formed from the WRITTEN integer medians, so a one-unit
# rounding of a ~200-count median moves the ratio by ~0.0015.
chk(all(a <= b + 0.005 for a, b in zip(ratios, ratios[1:])) and ratios[3] >= ratios[0] - 1e-9,
    "implied reported D/C should not fall across horizons (lagged deaths): "
    + ", ".join(f"{x:.4f}" for x in ratios))

# (b) Numbers <-> underreporting: implied TRUE weekly incidence at the anchor from the written
#     reporting_rate median must be finite and the level must be reproducible.
rr_c = float([r for r in ur2 if r["metric"] == "cases"
              and r["quantity"] == "reporting_rate"][0]["median"])
rr_d = float([r for r in ur2 if r["metric"] == "deaths"
              and r["quantity"] == "reporting_rate"][0]["median"])
chk(0.3 <= rr_c <= 0.8 and 0.4 <= rr_d <= 0.9, "underreporting medians in a plausible range")
chk(rr_c < rr_d, "case ascertainment must be below death ascertainment (CFR identity)")

# (c) Late reporting <-> underreporting: reporting_rate x (1 - still_unreported_+k) must rise in
#     k and converge on the reporting rate from BELOW, never exceeding it.
for metric, rr in (("cases", rr_c), ("deaths", rr_d)):
    still = {r["horizon"]: float(r["median"]) for r in lr2
             if r["metric"] == metric and r["quantity"] == "still_unreported_fraction"}
    prev = -1.0
    for h in HORIZONS:
        v = rr * (1.0 - still[h])
        chk(v > prev, f"implied cohort reporting share rises at {h} ({metric})")
        chk(v <= rr + 1e-12, f"implied cohort share <= reporting rate at {h} ({metric})")
        prev = v

# (d) Turning points <-> numbers: the regime with the largest written probability for cases at
#     +2..+4 must be continued_trend, because the median weekly-equivalent flow of the Numbers
#     paths sits inside the continued_trend band at those horizons.
_, tp2 = load("turning_points")
for h in ("+2", "+3", "+4"):
    g = {r["event"]: float(r["probability"]) for r in tp2
         if r["metric"] == "cases" and r["horizon"] == h}
    singles = {k: v for k, v in g.items() if k != "any_substantial_change"}
    chk(max(singles, key=singles.get) == "continued_trend",
        f"cases modal regime at {h} should be continued_trend, got {singles}")

# (e) Spillover <-> numbers: ANY_NEIGHBOUR imported must be strictly increasing across horizons
#     (the DRC epidemic is still running at ~446 confirmed cases/week, so the hazard is > 0).
_, sp2 = load("spread")
anyp = {r["horizon"]: float(r["probability"]) for r in sp2
        if r["neighbour_country"] == "ANY_NEIGHBOUR" and r["event"] == "imported_case"}
chk(anyp["+1"] < anyp["+2"] < anyp["+3"] < anyp["+4"], "ANY imported strictly increasing")
# local transmission at +1 must be 0.000 for every neighbour: the +1 block is 9 days and the
# import -> locally-acquired-confirmed-case lag used in the model is 11 days.
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    chk(float([r for r in sp2 if r["neighbour_country"] == nb
               and r["event"] == "local_transmission" and r["horizon"] == "+1"][0]["probability"])
        == 0.0, f"local_transmission at +1 must be 0.000 ({nb}; 9-day block < 11-day lag)")
chk(0.0 < anyp["+4"] < 0.5, "ANY imported +4 in a plausible range")
# Uganda must remain the highest-ranked neighbour on both events at +4
for ev in ("imported_case", "local_transmission"):
    byn = {r["neighbour_country"]: float(r["probability"]) for r in sp2
           if r["event"] == ev and r["horizon"] == "+4" and r["neighbour_country"] != "ANY_NEIGHBOUR"}
    chk(max(byn, key=byn.get) == "Uganda", f"Uganda should rank first on {ev} at +4")

# (f) Turning points <-> numbers, deaths: peak_decline must outrank reacceleration at every
#     horizon for BOTH metrics, because the Numbers medians fall across the window on both.
for metric in ("cases", "deaths"):
    for h in HORIZONS:
        g = {r["event"]: float(r["probability"]) for r in tp2
             if r["metric"] == metric and r["horizon"] == h}
        chk(g["peak_decline"] >= g["reacceleration"] - 1e-9,
            f"peak_decline should be >= reacceleration for {metric} at {h}: {g}")

# (g) Numbers: the written median weekly-equivalent flow must fall across the four blocks for
#     both metrics, matching R0_NATIONAL < 0.
BL = {"+1": 9, "+2": 7, "+3": 7, "+4": 7}
for metric in ("cases", "deaths"):
    wkeq = [newmed[(metric, h)] * 7.0 / BL[h] for h in HORIZONS]
    chk(all(a > b for a, b in zip(wkeq, wkeq[1:])),
        f"{metric} median weekly-equivalent flow should fall across horizons: {wkeq}")

print(f"OK - {n} assertions passed across the five CSVs (including the Step-4 reconciliation checks).")
