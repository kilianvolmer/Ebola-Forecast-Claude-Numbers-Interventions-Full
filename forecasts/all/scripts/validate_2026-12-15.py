#!/usr/bin/env python3.13
"""
Self-check for the combined forecast set of 2026-12-15.
Structural checks + the Step-4 reconciliation relationships.  Writes nothing.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/validate_2026-12-15.py
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-12-15_full.csv"
PREV = "2026-12-08_full.csv"

FD, AD = "2026-12-15", "2026-12-12"
CWE = "2026-12-13"          # ONE DAY PAST the anchor (the anchor is a Saturday)
HDATES = ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10"]
DFA = [8, 15, 22, 29]    # the +1 bridging block is EIGHT days
BLOCK_LEN = [8, 7, 7, 7]
ANCHOR_C, ANCHOR_D = 13210, 6598
# the three realised flow reads of the reported death-to-case ratio at the anchor
CFR_7D, CFR_14D, CFR_28D = 266 / 452, 542 / 892, 1030 / 1834      # .58850 .60762 .56161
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
ck(int(have[-1]["national_cumulative_recovered_cases"]) == 3721, "anchor recovered")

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
ck(len(num) == 16, "numbers 16 rows")
ck(len({(r["metric"], r["type"], r["horizon"]) for r in num}) == 16, "numbers keys unique")
NUM = {}
for r in num:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "numbers frame columns")
    ck(r["metric"] in ("cases", "deaths") and r["type"] in ("new", "cumulative"),
       "numbers metric/type vocabulary")
    k = int(r["horizon"][1:]) - 1
    ck(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == HDATES[k],
       "numbers horizon mapping")
    ck(all(r[c].lstrip("-").isdigit() for c in QCOLS), "numbers values are integers")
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
    # cumulative quantiles are NOT the sum of the new quantiles beyond +1
    ck(NUM[(m, "cumulative", 3)][0] > anc + sum(NUM[(m, "new", k)][0] for k in range(4)),
       f"cumulative lo90 exceeds the sum of the new lo90s ({m}) -- quantiles do not add")
    w = [(NUM[(m, "new", k)][-1] - NUM[(m, "new", k)][0]) / NUM[(m, "new", k)][9]
         for k in range(4)]
    ck(all(w[k] < w[k + 1] for k in range(3)),
       f"new 90% width as a share of the median widens with the horizon ({m}): "
       + ", ".join(f"{100*x:.1f}%" for x in w))
    aw = [NUM[(m, "new", k)][-1] - NUM[(m, "new", k)][0] for k in range(4)]
    ck(all(aw[k] < aw[k + 1] for k in range(3)), f"absolute new widths widen ({m}) {aw}")
# median WEEKLY-EQUIVALENT flow (the +1 block is 8 days, the rest 7).
# THIS RUN'S CALENDAR: +2 is the Christmas week, +3 the New Year week and +4 the POST-HOLIDAY
# RECOVERY week, which RECEIVES what the two holiday weeks shed.  The median flow is therefore
# NOT monotone -- it dips at +2/+3 and rebounds at +4, by construction and by design.
for m in ("cases", "deaths"):
    f7 = [NUM[(m, "new", k)][9] * 7.0 / BLOCK_LEN[k] for k in range(4)]
    ck(f7[1] < f7[0] * 0.99, f"Christmas week +2 sits below +1 on the median ({m}) "
                             f"{f7[0]:.1f} -> {f7[1]:.1f}")
    ck(f7[2] < f7[0] * 0.99, f"New Year week +3 sits below +1 on the median ({m}) "
                             f"{f7[0]:.1f} -> {f7[2]:.1f}")
    ck(f7[3] > f7[1] and f7[3] > f7[2],
       f"the post-holiday recovery week +4 sits above both holiday weeks ({m}) "
       + ", ".join(f"{x:.1f}" for x in f7))
    ck(f7[3] < f7[0] * 1.08,
       f"the +4 rebound stays within 8% of the +1 level ({m}) {f7[0]:.1f} -> {f7[3]:.1f}")
# the reported death-to-case relationship (RHO0 = 0.5896 this run)
ratios = [NUM[("deaths", "new", k)][9] / NUM[("cases", "new", k)][9] for k in range(4)]
ck(all(0.52 <= x <= 0.64 for x in ratios), f"median reported deaths/cases in [0.52,0.64] {ratios}")
lo, hi = min(CFR_7D, CFR_14D, CFR_28D), max(CFR_7D, CFR_14D, CFR_28D)
ck(all(lo <= x <= hi for x in ratios),
   f"median reported deaths/cases inside the realised 28-day..14-day read span "
   f"[{lo:.4f},{hi:.4f}] {ratios}")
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
    ck(r["event"] in EV, "turning-point event vocabulary")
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
# the near-flat current regime collapses `plateau` into `continued_trend`; the sliver is
# TP_DELTA - (C + TP_DELTA) = -C, i.e. 0.0117/wk for cases and 0.0067/wk for deaths
for m in ("cases", "deaths"):
    for k in range(4):
        ck(TP[(m, "plateau", k)] <= 0.07,
           f"plateau is a sliver because the current regime is itself flat ({m}, +{k+1})")
    ck(all(TP[("cases", "plateau", k)] >= TP[("deaths", "plateau", k)] for k in range(4)),
       "the case plateau sliver is wider than the death one (|C_cases| > |C_deaths|)")
# the holiday displacement tilts the +2/+3 regimes toward peak_decline and the +4 RECOVERY
# week back toward reacceleration -- the clearest reporting-artifact signature in this task
for k in (1, 2):
    for m in ("cases", "deaths"):
        ck(TP[(m, "peak_decline", k)] > TP[(m, "reacceleration", k)] + 0.07,
           f"holiday displacement tilts {m} +{k+1} toward peak_decline "
           f"({TP[(m,'peak_decline',k)]} vs {TP[(m,'reacceleration',k)]})")
for m in ("cases", "deaths"):
    ck(TP[(m, "reacceleration", 3)] > TP[(m, "peak_decline", 3)] + 0.07,
       f"the post-holiday catch-up tilts {m} +4 toward reacceleration "
       f"({TP[(m,'reacceleration',3)]} vs {TP[(m,'peak_decline',3)]})")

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
    ck(r["event"] in ("imported_case", "local_transmission"), "spillover event vocabulary")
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
# continuity with the previous run: one more week of zero must not RAISE the weekly hazard
with open(OUT / "spread" / PREV, newline="") as f:
    prev_any = {(r["event"], r["horizon"]): float(r["probability"])
                for r in csv.DictReader(f) if r["neighbour_country"] == "ANY_NEIGHBOUR"}
h_now = -math.log(1 - SP[("ANY_NEIGHBOUR", "imported_case", 3)]) / (DFA[3] / 7)
h_prev = -math.log(1 - prev_any[("imported_case", "+4")]) / (29 / 7)
ck(h_now < h_prev, f"the implied weekly all-neighbour hazard falls after another week of zero: "
                   f"{h_now:.5f} vs {h_prev:.5f}")

# ---------------------------------------------------------------- 4. underreporting
hdr, ur = load("underreporting")
ck(hdr == ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","),
   "underreporting header")
ck(len(ur) == 6, "underreporting 6 rows")
UR = {}
for r in ur:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
       "underreporting frame columns")
    ck("horizon" not in r and "days_from_anchor" not in r, "underreporting has no horizon columns")
    ck(r["quantity"] in ("reporting_rate", "underreporting_rate", "underreporting_factor"),
       "underreporting quantity vocabulary")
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
CFR_OBS = 0.565
cfr_true = CFR_OBS * UR[("cases", "reporting_rate")][9] / UR[("deaths", "reporting_rate")][9]
ck(0.30 <= cfr_true <= 0.52, f"implied CFR_true inside the prior 90% band: {cfr_true:.4f}")
ck(abs(cfr_true - 0.408) < 0.03, f"implied CFR_true near the prior median: {cfr_true:.4f}")
# the nowcast CFR_OBS must sit between the published cumulative and the outcome-known ratio
ck(ANCHOR_D / ANCHOR_C < CFR_OBS < ANCHOR_D / (ANCHOR_D + 3721),
   "CFR_OBS sits between the published cumulative ratio and the outcome-known ceiling")

# ---------------------------------------------------------------- 5. late reporting
hdr, lr = load("future_underreporting")
ck(hdr == ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
           "horizon_week_ending," + ",".join(QCOLS)).split(","), "late-reporting header")
ck(len(lr) == 18, "late reporting 18 rows")
LR = {}
for r in lr:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC"
       and r["current_week_ending"] == CWE, "late-reporting frame columns")
    ck(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                         "still_unreported_fraction"), "late-reporting quantity vocabulary")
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
# the shorter post-mortem arm this week must LOWER the case cohort's outstanding share
with open(OUT / "future_underreporting" / PREV, newline="") as f:
    prev_u = {(r["metric"], r["quantity"], r["horizon"]): float(r["median"])
              for r in csv.DictReader(f)}
ck(LR[("cases", "unreported_this_week", "0")][9]
   < prev_u[("cases", "unreported_this_week", "0")],
   "the case cohort is LESS right-truncated than last week (PM_SHARE_C 0.400 -> 0.340)")

# ---------------------------------------------------------------- 6. shared frame
frames = set()
for sub in ("numbers", "turning_points", "spread"):
    _, rr_ = load(sub)
    frames.add(frozenset((r["horizon"], r["days_from_anchor"], r["horizon_date"]) for r in rr_))
ck(len(frames) == 1, "shared frame identical across numbers, turning points and spillover")
ck(frames.pop() == frozenset({("+1", "8", "2026-12-20"), ("+2", "15", "2026-12-27"),
                              ("+3", "22", "2027-01-03"), ("+4", "29", "2027-01-10")}),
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
ck(dt.date.fromisoformat(HDATES[2]).year == 2027 and dt.date.fromisoformat(HDATES[3]).year == 2027,
   "the +3 and +4 horizons fall in 2027")
# the calendar moved one block closer than last run: Christmas is now in +2, New Year in +3
ck(dt.date(2026, 12, 25) > dt.date.fromisoformat(HDATES[0])
   and dt.date(2026, 12, 25) <= dt.date.fromisoformat(HDATES[1]), "Christmas falls in block +2")
ck(dt.date(2027, 1, 1) > dt.date.fromisoformat(HDATES[1])
   and dt.date(2027, 1, 1) <= dt.date.fromisoformat(HDATES[2]), "New Year falls in block +3")
ck(dt.date.fromisoformat(HDATES[3]) - dt.timedelta(6) > dt.date(2027, 1, 1),
   "block +4 lies entirely after New Year -- the post-holiday recovery week")

print(f"validate_2026-12-15.py: {NC} assertions, all pass")
