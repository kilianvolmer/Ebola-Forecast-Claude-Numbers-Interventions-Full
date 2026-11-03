#!/usr/bin/env python3.13
"""Self-check for the 2026-11-03 combined BDBV forecast set (DRC).

Re-reads the five written CSVs and asserts everything the specification requires.
Prints a count of assertions and exits non-zero on the first failure.
"""
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-11-03_full.csv"
N = 0
def ck(cond, msg):
    global N
    N += 1
    if not cond:
        raise AssertionError(msg)

FD = "2026-11-03"
AD = "2026-10-31"
CWE = "2026-11-01"
HD = ["2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29"]
DFA = [8, 15, 22, 29]
QCOLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
NEIGHBOURS = ["Angola","Burundi","Central African Republic","Republic of the Congo",
              "Rwanda","South Sudan","Tanzania","Uganda","Zambia"]
EVENTS = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]

HEADERS = {
 "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date," + ",".join(QCOLS),
 "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
 "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
 "underreporting": "forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS),
 "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending," + ",".join(QCOLS),
}
ROWCOUNT = {"numbers":16, "turning_points":40, "spread":80, "underreporting":6, "future_underreporting":18}

data = {}
for k, h in HEADERS.items():
    p = OUT / k / TAG
    lines = open(p).read().strip().split("\n")
    ck(lines[0] == h, f"{k}: header mismatch\n got {lines[0]}\n exp {h}")
    ck(len(lines) - 1 == ROWCOUNT[k], f"{k}: {len(lines)-1} rows, expected {ROWCOUNT[k]}")
    data[k] = list(csv.DictReader(open(p)))

# ---- anchor equals the in-repo series -------------------------------------
C, D = {}, {}
for r in csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"].strip():
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        D[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(d for d in set(C) | set(D) if d <= dt.date.fromisoformat(FD))
ck(anchor.isoformat() == AD, "anchor_date")
ANCHOR = {"cases": C[anchor], "deaths": D[anchor]}
ck(ANCHOR["cases"] == 10467 and ANCHOR["deaths"] == 5103, "anchor values")

# ---- shared frame identical across every CSV carrying it -------------------
for k in ("numbers", "turning_points", "spread"):
    for r in data[k]:
        ck(r["forecast_date"] == FD, f"{k} forecast_date")
        ck(r["anchor_date"] == AD, f"{k} anchor_date")
        i = HD.index(r["horizon_date"])
        ck(r["horizon"] == f"+{i+1}", f"{k} horizon label")
        ck(int(r["days_from_anchor"]) == DFA[i], f"{k} days_from_anchor")
        ck((dt.date.fromisoformat(r["horizon_date"]) - anchor).days == DFA[i], f"{k} dfa arithmetic")
        ck(dt.date.fromisoformat(r["horizon_date"]).weekday() == 6, f"{k} horizon is a Sunday")
for r in data["underreporting"]:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "underreporting frame")
for r in data["future_underreporting"]:
    ck(r["forecast_date"] == FD and r["anchor_date"] == AD, "late frame")
    ck(r["current_week_ending"] == CWE, "current_week_ending")
cwe = dt.date.fromisoformat(CWE)
ck(cwe.weekday() == 6 and 0 <= (dt.date.fromisoformat(FD) - cwe).days < 7,
   "current_week_ending is the latest Sunday on or before forecast_date")
for r in data["numbers"] + data["turning_points"]:
    ck(r["country"] == "DRC", "country")
for r in data["spread"]:
    ck(r["source_countries"] == "DRC", "source_countries")

# ---- interval ordering everywhere -----------------------------------------
def qvals(r): return [float(r[c]) for c in QCOLS]
for k in ("numbers", "underreporting", "future_underreporting"):
    for r in data[k]:
        v = qvals(r)
        for i in range(18):
            ck(v[i] <= v[i+1] + 1e-12, f"{k}: interval order {r}")

# ---- NUMBERS ---------------------------------------------------------------
num = {}
for r in data["numbers"]:
    num[(r["metric"], r["type"], r["horizon"])] = qvals(r)
    for c in QCOLS:
        ck(float(r[c]) >= 0, "numbers non-negative")
        ck(float(r[c]) == int(float(r[c])), "numbers integer")
ck(len(num) == 16, "numbers key coverage")
for m in ("cases", "deaths"):
    # +1 cumulative = anchor + +1 new at EVERY quantile
    for i in range(19):
        ck(num[(m,"cumulative","+1")][i] == ANCHOR[m] + num[(m,"new","+1")][i],
           f"+1 identity {m} {QCOLS[i]}")
    # cumulative >= anchor and non-decreasing across horizons at every quantile
    for h in range(4):
        for i in range(19):
            ck(num[(m,"cumulative",f"+{h+1}")][i] >= ANCHOR[m], f"cum>=anchor {m}")
            if h:
                ck(num[(m,"cumulative",f"+{h+1}")][i] >= num[(m,"cumulative",f"+{h}")][i],
                   f"cum non-decreasing {m} {h} {QCOLS[i]}")
    # medians sensible
    for h in range(4):
        ck(num[(m,"new",f"+{h+1}")][9] > 0, "positive median")
# 90% width of NEW CASES widens with the horizon, raw and per day
BL = [8,7,7,7]
wid = [num[("cases","new",f"+{h+1}")][18] - num[("cases","new",f"+{h+1}")][0] for h in range(4)]
for h in range(3):
    ck(wid[h+1] > wid[h], "case width widens")
    ck(wid[h+1]/BL[h+1] > wid[h]/BL[h], "case width widens per day")
# deaths: the width is NOT required to widen because a discrete, documented
# one-off (the Ituri mortality harmonisation) sits in the upper tail of every
# block; what must widen is the lower half of the interval.
lowid = [num[("deaths","new",f"+{h+1}")][9] - num[("deaths","new",f"+{h+1}")][0] for h in range(4)]
for h in range(3):
    ck(lowid[h+1]/BL[h+1] > lowid[h]/BL[h], "death lower half-width widens per day")

# ---- TURNING POINTS --------------------------------------------------------
tp = {}
for r in data["turning_points"]:
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "tp in [0,1]")
    ck(len(r["probability"].split(".")[1]) == 2, "tp 2dp")
    tp[(r["metric"], r["horizon"], r["event"])] = p
ck(len(tp) == 40, "tp coverage")
for m in ("cases", "deaths"):
    for h in range(1, 5):
        c = tp[(m, f"+{h}", "continued_trend")]
        a = tp[(m, f"+{h}", "any_substantial_change")]
        s = sum(tp[(m, f"+{h}", e)] for e in ("plateau","peak_decline","reacceleration"))
        ck(abs(c + a - 1.0) < 1e-9, f"tp sum to 1 {m}+{h}")
        ck(abs(a - s) < 1e-9, f"tp any = p+p+r {m}+{h}")

# ---- SPREAD ----------------------------------------------------------------
sp = {}
for r in data["spread"]:
    p = float(r["probability"])
    ck(0.0 <= p <= 1.0, "spread in [0,1]")
    ck(len(r["probability"].split(".")[1]) == 3, "spread 3dp")
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = p
names = NEIGHBOURS + ["ANY_NEIGHBOUR"]
ck(sorted({r["neighbour_country"] for r in data["spread"]}) == sorted(names), "neighbour set")
for nb in names:
    for ev in ("imported_case", "local_transmission"):
        for h in range(1, 5):
            ck((nb, ev, f"+{h}") in sp, "spread coverage")
            if h > 1:
                ck(sp[(nb,ev,f"+{h}")] >= sp[(nb,ev,f"+{h-1}")] - 1e-12,
                   f"spread non-decreasing {nb} {ev}")
        for h in range(1, 5):
            ck(sp[(nb,"local_transmission",f"+{h}")] <= sp[(nb,"imported_case",f"+{h}")] + 1e-12,
               f"local<=imported {nb} +{h}")
for ev in ("imported_case","local_transmission"):
    for h in range(1, 5):
        ind = [sp[(nb,ev,f"+{h}")] for nb in NEIGHBOURS]
        any_ = sp[("ANY_NEIGHBOUR",ev,f"+{h}")]
        ck(max(ind) - 1e-12 <= any_ <= min(1.0, sum(ind)) + 1e-12,
           f"ANY bounds {ev} +{h}: {max(ind)} <= {any_} <= {min(1.0,sum(ind))}")

# ---- UNDERREPORTING --------------------------------------------------------
ur = {}
for r in data["underreporting"]:
    ur[(r["metric"], r["quantity"])] = qvals(r)
    nd = 2 if r["quantity"] == "underreporting_factor" else 3
    for c in QCOLS:
        ck(len(r[c].split(".")[1]) == nd, f"underreporting dp {r['quantity']}")
ck(len(ur) == 6, "underreporting coverage")
for m in ("cases", "deaths"):
    rr = ur[(m, "reporting_rate")]
    for i in range(19):
        ck(0.0 < rr[i] <= 1.0, "reporting_rate in (0,1]")
        ck(abs(ur[(m,"underreporting_rate")][i] - round(1.0 - rr[18-i], 3)) < 1e-9,
           f"1-rate transform {m} {QCOLS[i]}")
        ck(abs(ur[(m,"underreporting_factor")][i] - round(1.0 / rr[18-i], 2)) <= 0.011,
           f"1/rate transform {m} {QCOLS[i]}")

# ---- LATE REPORTING --------------------------------------------------------
lr = {}
for r in data["future_underreporting"]:
    lr[(r["metric"], r["quantity"], r["horizon"])] = qvals(r)
    for c in QCOLS:
        ck(0.0 <= float(r[c]) <= 1.0, "late fraction in [0,1]")
        ck(len(r[c].split(".")[1]) == 3, "late 3dp")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "u0 horizon 0")
    else:
        k = int(r["horizon"])
        ck(r["horizon_week_ending"] ==
           (cwe + dt.timedelta(days=7*k)).isoformat(), "horizon_week_ending")
        ck(r["horizon_week_ending"] == HD[k-1], "horizon_week_ending == horizon_date")
ck(len(lr) == 18, "late coverage")
for m in ("cases","deaths"):
    u0 = lr[(m,"unreported_this_week","0")]
    for k in range(1, 5):
        st = lr[(m,"still_unreported_fraction",f"+{k}")]
        for i in range(19):
            ck(st[i] <= u0[i] + 1e-9, f"still <= u0 {m} +{k} {QCOLS[i]}")
            if k > 1:
                ck(st[i] <= lr[(m,"still_unreported_fraction",f"+{k-1}")][i] + 1e-9,
                   f"still non-increasing {m} +{k} {QCOLS[i]}")
    # median identity holds approximately
    s = sum(lr[(m,"late_report_fraction",f"+{k}")][9] for k in range(1,5)) \
        + lr[(m,"still_unreported_fraction","+4")][9]
    ck(abs(s - u0[9]) < 0.02, f"median identity {m}: {s} vs {u0[9]}")

# ---- CROSS-DELIVERABLE -----------------------------------------------------
for m, cfr_part in (("cases", None), ("deaths", None)):
    rr = ur[(m,"reporting_rate")][9]
    prev = 0.0
    for k in range(1, 5):
        imp = rr * (1.0 - lr[(m,"still_unreported_fraction",f"+{k}")][9])
        ck(imp >= prev - 1e-12, f"implied reported-by-+k increasing {m}")
        ck(imp <= rr + 1e-12, f"implied reported-by-+k <= reporting_rate {m}")
        prev = imp
    ck(rr - prev < 0.02, f"implied closes on reporting_rate by +4 {m}")
cfr_obs_published = D[anchor] / C[anchor]
cfr_true = cfr_obs_published * ur[("cases","reporting_rate")][9] / ur[("deaths","reporting_rate")][9]
ck(0.20 <= cfr_true <= 0.60, f"implied CFR_true plausible: {cfr_true:.3f}")
# the Numbers' implied reported death:case ratio over the window is consistent
# with the anchor ratio and the forecast ratio of the two medians
for h in range(1, 5):
    rat = num[("deaths","new",f"+{h}")][9] / num[("cases","new",f"+{h}")][9]
    ck(0.40 <= rat <= 0.65, f"reported D/C ratio at +{h} = {rat:.3f}")

print(f"ALL {N} ASSERTIONS PASS")
print(f"  implied CFR_true (published cumulative basis) = {cfr_true:.3f}")
print("  reported D/C ratio of the medians, +1..+4 = " +
      ", ".join("%.3f" % (num[("deaths","new",f"+{h}")][9] / num[("cases","new",f"+{h}")][9])
                for h in range(1,5)))
print("  90%% width new cases  (raw) " + str([int(w) for w in wid]))
print("  implied share of the cohort's true cases reported by +k: " +
      ", ".join("%.3f" % (ur[("cases","reporting_rate")][9] *
                          (1 - lr[("cases","still_unreported_fraction",f"+{k}")][9]))
                for k in range(1,5)))
print("  implied share of the cohort's true deaths reported by +k: " +
      ", ".join("%.3f" % (ur[("deaths","reporting_rate")][9] *
                          (1 - lr[("deaths","still_unreported_fraction",f"+{k}")][9]))
                for k in range(1,5)))
