#!/usr/bin/env python3.13
"""
Self-check for the combined forecast set of 2026-12-08.
Structural checks + the Step-4 reconciliation relationships.  Writes nothing.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/validate_2026-12-08.py
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-12-08_full.csv"
PREV = "2026-12-01_full.csv"

FD, AD = "2026-12-08", "2026-12-05"
CWE = "2026-12-06"          # ONE DAY PAST the anchor (the anchor is a Saturday)
HDATES = ["2026-12-13", "2026-12-20", "2026-12-27", "2027-01-03"]
DFA = [8, 15, 22, 29]    # the +1 bridging block is EIGHT days
BLOCK_LEN = [8, 7, 7, 7]
ANCHOR_C, ANCHOR_D = 12758, 6332
NEIGH = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
         "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
NC = 0


def ck(cond, msg):
    global NC
    NC += 1
    assert cond, "FAIL: " + msg


def load(sub):
    with open(OUT / sub / TAG, newline="") as f:
        rd = csv.DictReader(f)
        return rd.fieldnames, list(rd)


# ---------------------------------------------------------------- 0. anchor
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv", newline="") as f:
    ser = list(csv.DictReader(f))
have = [r for r in ser if (r["national_cumulative_confirmed_cases"].strip()
                           or r["national_cumulative_confirmed_deaths"].strip())
        and r["date"] <= FD]
ck(have[-1]["date"] == AD, "anchor_date is the latest reporting date on or before the cutoff")
ck(int(have[-1]["national_cumulative_confirmed_cases"]) == ANCHOR_C, "anchor cases")
ck(int(have[-1]["national_cumulative_confirmed_deaths"]) == ANCHOR_D, "anchor deaths")

# --------------------------------------------- 0b. headers vs the previous combined run
for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    with open(OUT / sub / TAG, newline="") as f:
        h_new = csv.DictReader(f).fieldnames
    with open(OUT / sub / PREV, newline="") as f:
        h_old = csv.DictReader(f).fieldnames
    ck(h_new == h_old, f"{sub} header identical to the {PREV[:10]} run")
    with open(OUT / sub / TAG, "rb") as f:
        first = f.readline()
    with open(OUT / sub / PREV, "rb") as f:
        first_old = f.readline()
    ck(first == first_old, f"{sub} header line byte-identical to the {PREV[:10]} run")

# ---------------------------------------------------------------- 1. numbers
hdr, num = load("numbers")
ck(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
           "horizon_date," + ",".join(QCOLS)).split(","), "numbers header")
with open(OUT / "numbers" / PREV, newline="") as f:
    ck(csv.DictReader(f).fieldnames == hdr, "numbers header identical to the previous run")
ck(len(num) == 16, "numbers 16 rows")
ck(len({(r["metric"], r["type"], r["horizon"]) for r in num}) == 16, "numbers keys unique")
NUM = {}
for r in num:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "numbers frame columns")
    k = int(r["horizon"][1:]) - 1
    ck(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == HDATES[k],
       "numbers horizon mapping")
    v = [int(r[c]) for c in QCOLS]
    ck(all(v[i] <= v[i + 1] for i in range(18)), f"numbers interval ordering {r['metric']} "
                                                 f"{r['type']} {r['horizon']}")
    ck(all(x >= 0 for x in v), "numbers non-negative")
    NUM[(r["metric"], r["type"], k)] = v
for m, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    ck(NUM[(m, "cumulative", 0)] == [anc + x for x in NUM[(m, "new", 0)]],
       f"+1 cumulative = anchor + +1 new at every quantile ({m})")
    for k in range(4):
        ck(all(x >= anc for x in NUM[(m, "cumulative", k)]), f"cumulative >= anchor ({m}, +{k+1})")
        if k:
            ck(all(a <= b for a, b in zip(NUM[(m, "cumulative", k - 1)],
                                          NUM[(m, "cumulative", k)])),
               f"cumulative non-decreasing across horizons at every quantile ({m})")
    w = [(NUM[(m, "new", k)][-1] - NUM[(m, "new", k)][0]) / NUM[(m, "new", k)][9]
         for k in range(4)]
    ck(all(w[k] < w[k + 1] for k in range(3)),
       f"new 90% width as a share of the median widens with the horizon ({m}): "
       + ", ".join(f"{100*x:.1f}%" for x in w))
    aw = [NUM[(m, "new", k)][-1] - NUM[(m, "new", k)][0] for k in range(4)]
    ck(all(aw[k] < aw[k + 1] for k in range(3)), f"absolute new widths widen ({m}) {aw}")
# median WEEKLY-EQUIVALENT flow (the +1 block is 8 days, the rest 7)
for m in ("cases", "deaths"):
    f7 = [NUM[(m, "new", k)][9] * 7.0 / BLOCK_LEN[k] for k in range(4)]
    # cases fall monotonically; deaths may edge up by <1% from +1 to +2 because the +1 block
    # is 8 days long and the 5-day death lag makes its average sit slightly early on the curve
    tol = 0.0 if m == "cases" else 0.01
    ck(all(f7[k + 1] <= f7[k] * (1.0 + tol) for k in range(3)),
       f"median weekly-equivalent flow does not rise materially across blocks ({m}) "
       + ", ".join(f"{x:.1f}" for x in f7))
    # the end-of-year holiday displacement must show up as a visible step down at +3
    ck(f7[2] < f7[1] * 0.985,
       f"the holiday blocks +3/+4 sit below +2 on the median ({m}) {f7[1]:.1f} -> {f7[2]:.1f}")
# the reported death-to-case relationship (RHO0 = 0.568 this run, not 0.522)
ratios = [NUM[("deaths", "new", k)][9] / NUM[("cases", "new", k)][9] for k in range(4)]
ck(all(0.52 <= x <= 0.64 for x in ratios), f"median reported deaths/cases in [0.52,0.64] {ratios}")
ck(all(0.549 <= x <= 0.628 for x in ratios),
   f"median reported deaths/cases inside the realised 28-day..7-day read span {ratios}")
ck(all(ratios[k] <= ratios[k + 1] + 0.005 for k in range(3)),
   f"reported deaths/cases does not fall across horizons (5-day death lag) {ratios}")

# ---------------------------------------------------------------- 2. turning points
hdr, tp = load("turning_points")
ck(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
           "horizon_date,probability").split(","), "turning-point header")
ck(len(tp) == 40, "turning points 40 rows")
EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
TP = {}
for r in tp:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "turning-point frame columns")
    k = int(r["horizon"][1:]) - 1
    ck(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == HDATES[k],
       "turning-point horizon mapping")
    ck(len(r["probability"].split(".")[1]) == 2, "turning-point probability 2 dp")
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "turning-point probability in [0,1]")
    TP[(r["metric"], r["event"], k)] = p
ck(len(TP) == 40, "turning-point keys unique")
for m in ("cases", "deaths"):
    for k in range(4):
        c, a = TP[(m, "continued_trend", k)], TP[(m, "any_substantial_change", k)]
        pl, pk, rc = (TP[(m, "plateau", k)], TP[(m, "peak_decline", k)],
                      TP[(m, "reacceleration", k)])
        ck(abs(c + a - 1.0) < 1e-9, f"continued + any = 1 ({m}, +{k+1})")
        ck(abs(pl + pk + rc - a) < 1e-9, f"any = plateau + peak + reac ({m}, +{k+1})")
# modal regime consistency with the Numbers median path (which is essentially flat)
for m in ("cases", "deaths"):
    for k in range(1, 4):
        ck(TP[(m, "continued_trend", k)] >= max(TP[(m, "plateau", k)], TP[(m, "peak_decline", k)],
                                                TP[(m, "reacceleration", k)]),
           f"continued_trend is the modal single regime at +{k+1} ({m})")
# the near-flat current regime collapses `plateau` into `continued_trend`
for m in ("cases", "deaths"):
    for k in range(4):
        ck(TP[(m, "plateau", k)] <= 0.05,
           f"plateau is a sliver because the current regime is itself flat ({m}, +{k+1})")
# the holiday displacement tilts the +3/+4 CASE regimes toward peak_decline
for k in (2, 3):
    ck(TP[("cases", "peak_decline", k)] > TP[("cases", "reacceleration", k)] + 0.08,
       f"holiday displacement tilts cases +{k+1} toward peak_decline "
       f"({TP[('cases','peak_decline',k)]} vs {TP[('cases','reacceleration',k)]})")

# ---------------------------------------------------------------- 3. spillover
hdr, sp = load("spread")
ck(hdr == ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
           "event,horizon,horizon_date,probability").split(","), "spillover header")
ck(len(sp) == 80, "spillover 80 rows")
SP = {}
for r in sp:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["source_countries"] == "DRC",
       "spillover frame columns")
    ck(r["neighbour_country"] != "DRC", "DRC never appears as a neighbour row")
    k = int(r["horizon"][1:]) - 1
    ck(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == HDATES[k],
       "spillover horizon mapping")
    ck(len(r["probability"].split(".")[1]) == 3, "spillover probability 3 dp")
    SP[(r["neighbour_country"], r["event"], k)] = float(r["probability"])
ck(len(SP) == 80, "spillover keys unique")
ck({r["neighbour_country"] for r in sp} == set(NEIGH) | {"ANY_NEIGHBOUR"}, "spillover neighbour set")
for nb in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = [SP[(nb, ev, k)] for k in range(4)]
        ck(all(0.0 <= x <= 1.0 for x in v), f"spillover probability in [0,1] ({nb}, {ev})")
        ck(all(v[k] <= v[k + 1] for k in range(3)), f"spillover non-decreasing ({nb}, {ev}) {v}")
    for k in range(4):
        ck(SP[(nb, "local_transmission", k)] <= SP[(nb, "imported_case", k)],
           f"local <= imported ({nb}, +{k+1})")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(SP[(nb, ev, k)] for nb in NEIGH)
        sm = sum(SP[(nb, ev, k)] for nb in NEIGH)
        a = SP[("ANY_NEIGHBOUR", ev, k)]
        ck(mx <= a + 1e-9, f"ANY >= max_i ({ev}, +{k+1}): {mx} vs {a}")
        ck(a <= min(1.0, sm) + 1e-9, f"ANY <= min(1, sum) ({ev}, +{k+1}): {a} vs {sm}")
for nb in NEIGH + ["ANY_NEIGHBOUR"]:
    ck(SP[(nb, "local_transmission", 0)] == 0.0,
       f"local_transmission is 0.000 at +1 ({nb}): the 8-day block is shorter than the 11-day "
       f"import->local lag")
ck(all(SP[("Uganda", ev, 3)] >= SP[(nb, ev, 3)] for ev in ("imported_case", "local_transmission")
       for nb in NEIGH), "Uganda ranks first on both events at +4")
ck(SP[("South Sudan", "imported_case", 3)] >= SP[("Rwanda", "imported_case", 3)]
   >= SP[("Burundi", "imported_case", 3)],
   "the published ranking South Sudan > Rwanda > Burundi is retained")
ck(all(SP[("ANY_NEIGHBOUR", "imported_case", k)] < SP[("ANY_NEIGHBOUR", "imported_case", k + 1)]
       for k in range(3)), "ANY imported strictly increasing")

# ---------------------------------------------------------------- 4. underreporting
hdr, ur = load("underreporting")
ck(hdr == ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","),
   "underreporting header")
with open(OUT / "underreporting" / PREV, newline="") as f:
    ck(csv.DictReader(f).fieldnames == hdr, "underreporting header identical to the previous run")
ck(len(ur) == 6, "underreporting 6 rows")
UR = {}
for r in ur:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "underreporting frame columns")
    ck("horizon" not in r and "days_from_anchor" not in r, "underreporting has no horizon columns")
    v = [float(r[c]) for c in QCOLS]
    ck(all(v[i] <= v[i + 1] for i in range(18)),
       f"underreporting interval ordering {r['metric']} {r['quantity']}")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    ck(all(len(r[c].split(".")[1]) == dp for c in QCOLS),
       f"underreporting decimal places ({r['quantity']})")
    UR[(r["metric"], r["quantity"])] = v
ck(len(UR) == 6, "underreporting keys unique")
for m in ("cases", "deaths"):
    rr = UR[(m, "reporting_rate")]
    ck(all(0.0 < x <= 1.0 for x in rr), f"reporting_rate in (0,1] ({m})")
    ck(UR[(m, "underreporting_rate")] == [round(1 - x, 3) for x in rr[::-1]],
       f"underreporting_rate = 1 - reporting_rate with bounds swapped ({m})")
    ck(UR[(m, "underreporting_factor")] == [round(1 / x, 2) for x in rr[::-1]],
       f"underreporting_factor = 1/reporting_rate with bounds swapped ({m})")
ck(UR[("cases", "reporting_rate")][9] < UR[("deaths", "reporting_rate")][9],
   "rho_C < rho_D (deaths are better ascertained than cases)")
CFR_OBS = 0.550
cfr_true = CFR_OBS * UR[("cases", "reporting_rate")][9] / UR[("deaths", "reporting_rate")][9]
ck(0.30 <= cfr_true <= 0.52, f"implied CFR_true inside the prior 90% band: {cfr_true:.4f}")

# ---------------------------------------------------------------- 5. late reporting
hdr, lr = load("future_underreporting")
ck(hdr == ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
           "horizon_week_ending," + ",".join(QCOLS)).split(","), "late-reporting header")
with open(OUT / "future_underreporting" / PREV, newline="") as f:
    ck(csv.DictReader(f).fieldnames == hdr, "late-reporting header identical to the previous run")
ck(len(lr) == 18, "late reporting 18 rows")
LR = {}
for r in lr:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC"
       and r["current_week_ending"] == CWE, "late-reporting frame columns")
    v = [float(r[c]) for c in QCOLS]
    ck(all(v[i] <= v[i + 1] for i in range(18)),
       f"late-reporting interval ordering {r['metric']} {r['quantity']} {r['horizon']}")
    ck(all(0.0 <= x <= 1.0 for x in v), "late-reporting fractions in [0,1]")
    ck(all(len(r[c].split(".")[1]) == 3 for c in QCOLS), "late-reporting 3 dp")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "unreported_this_week at 0")
    else:
        k = int(r["horizon"][1:]) - 1
        ck(r["horizon_week_ending"] == HDATES[k], "horizon_week_ending = horizon_date")
    LR[(r["metric"], r["quantity"], r["horizon"])] = v
ck(len(LR) == 18, "late-reporting keys unique")
for m in ("cases", "deaths"):
    u = LR[(m, "unreported_this_week", "0")]
    for k in range(4):
        s = LR[(m, "still_unreported_fraction", f"+{k+1}")]
        ck(all(a <= b for a, b in zip(s, u)), f"still_unreported <= unreported_this_week "
                                              f"at every quantile ({m}, +{k+1})")
        if k:
            sp_ = LR[(m, "still_unreported_fraction", f"+{k}")]
            ck(all(a <= b for a, b in zip(s, sp_)),
               f"still_unreported non-increasing in k at every quantile ({m}, +{k+1})")
    med_late = sum(LR[(m, "late_report_fraction", f"+{k+1}")][9] for k in range(4))
    med_still4 = LR[(m, "still_unreported_fraction", "+4")][9]
    ck(abs(med_late + med_still4 - u[9]) <= 0.015,
       f"median identity holds approximately ({m}): {med_late + med_still4:.3f} vs {u[9]:.3f}")
    rr = UR[(m, "reporting_rate")][9]
    imp = [rr * (1 - LR[(m, "still_unreported_fraction", f"+{k+1}")][9]) for k in range(4)]
    ck(all(imp[k] < imp[k + 1] for k in range(3)),
       f"reporting_rate x (1 - still_+k) rises in k ({m}) {imp}")
    ck(all(x <= rr + 1e-9 for x in imp),
       f"reporting_rate x (1 - still_+k) never exceeds the reporting rate ({m})")
    ck(rr * (1 - u[9]) < imp[0], f"the cohort's own-week share is the lowest ({m})")
ck(LR[("cases", "unreported_this_week", "0")][9] > LR[("deaths", "unreported_this_week", "0")][9],
   "the case cohort is far more right-truncated than the death cohort")

# ---------------------------------------------------------------- 6. shared frame
frames = set()
for sub, dcol in (("numbers", "days_from_anchor"), ("turning_points", "days_from_anchor"),
                  ("spread", "days_from_anchor")):
    _, rr_ = load(sub)
    frames.add(frozenset((r["horizon"], r[dcol], r["horizon_date"]) for r in rr_))
ck(len(frames) == 1, "shared frame identical across numbers, turning points and spillover")
ck(frames.pop() == frozenset({("+1", "8", "2026-12-13"), ("+2", "15", "2026-12-20"),
                              ("+3", "22", "2026-12-27"), ("+4", "29", "2027-01-03")}),
   "shared frame equals the run frame")
for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    _, rr_ = load(sub)
    ck(all(r["forecast_date"] == FD for r in rr_), f"forecast_date identical ({sub})")
    ck(all(r["anchor_date"] == AD for r in rr_), f"anchor_date identical ({sub})")

# ------------------------------------------- 7. this run's own frame peculiarities
ck(dt.date.fromisoformat(AD).strftime("%a") == "Sat", "the anchor is a Saturday")
ck(dt.date.fromisoformat(CWE) == dt.date.fromisoformat(AD) + dt.timedelta(1),
   "current_week_ending is one day PAST the anchor, so the last cohort day has no visible reports")
ck((dt.date.fromisoformat(HDATES[0]) - dt.date.fromisoformat(AD)).days == 8,
   "the +1 bridging interval is 8 days")
for k in range(4):
    ck(dt.date.fromisoformat(HDATES[k]).strftime("%a") == "Sun", f"horizon +{k+1} is a Sunday")
ck(dt.date.fromisoformat(HDATES[3]).year == 2027, "the +4 horizon falls in 2027")

print(f"validate_2026-12-08.py: {NC} assertions, all pass")
