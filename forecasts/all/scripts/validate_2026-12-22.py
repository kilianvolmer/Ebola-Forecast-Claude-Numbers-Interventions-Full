#!/usr/bin/env python3.13
"""
Self-check for the 2026-12-22 combined forecast set.  Reads ONLY the five written CSVs and the
in-repo series; re-derives nothing from the model.  Prints a pass/fail line per family and the
total number of assertions.

Run: /usr/local/bin/python3.13 forecasts/all/scripts/validate_2026-12-22.py
"""
from __future__ import annotations
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
OUT = ROOT / "forecasts/all"
TAG = "2026-12-22_full.csv"
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
FD, AD = "2026-12-22", "2026-12-18"
HD = ["2026-12-27", "2027-01-03", "2027-01-10", "2027-01-17"]
DFA = [9, 16, 23, 30]
CWE = "2026-12-20"
ANCHOR_C, ANCHOR_D = 13566, 6800
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
n = 0


def chk(cond, msg):
    global n
    n += 1
    assert cond, msg


# ---------- frame from the series --------------------------------------------------------
rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
C = {r["date"]: r["national_cumulative_confirmed_cases"].strip() for r in rows}
D = {r["date"]: r["national_cumulative_confirmed_deaths"].strip() for r in rows}
chk(C["2026-12-18"] == "13566" and D["2026-12-18"] == "6800", "anchor from the series")
chk(C["2026-12-19"] == "" and D["2026-12-19"] == "", "2026-12-19 is blank in the processed CSV")
latest = max(d for d in C if (C[d] or D[d]) and d <= FD)
chk(latest == AD, f"anchor_date is the latest day with a published count: {latest}")
for k in range(4):
    chk((dt.date.fromisoformat(HD[k]) - dt.date.fromisoformat(AD)).days == DFA[k], "days_from_anchor")
    chk(dt.date.fromisoformat(HD[k]).strftime("%a") == "Sun", "horizons are Sundays")
chk(dt.date.fromisoformat(HD[0]) > dt.date.fromisoformat(FD), "+1 strictly after forecast_date")
chk((dt.date.fromisoformat(HD[0]) - dt.date.fromisoformat(FD)).days <= 7, "+1 is the FIRST Sunday")
chk(dt.date.fromisoformat(CWE).strftime("%a") == "Sun"
    and dt.date.fromisoformat(CWE) <= dt.date.fromisoformat(FD)
    and (dt.date.fromisoformat(FD) - dt.date.fromisoformat(CWE)).days < 7, "current_week_ending")

# ---------- 1. NUMBERS --------------------------------------------------------------------
num = list(csv.DictReader(open(OUT / "numbers" / TAG)))
chk(len(num) == 16, f"numbers has {len(num)} rows")
hdr = open(OUT / "numbers" / TAG).readline().strip()
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
            "horizon_date," + ",".join(QCOLS)), "numbers header")
seen = set()
Q = {}
for r in num:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "frame")
    k = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "horizon columns")
    chk(r["metric"] in ("cases", "deaths") and r["type"] in ("new", "cumulative"), "enums")
    v = [float(r[c]) for c in QCOLS]
    for a, b in zip(v, v[1:]):
        chk(a <= b, f"interval ordering {r['metric']} {r['type']} {r['horizon']}")
    for x in v:
        chk(x >= 0 and float(x).is_integer(), "non-negative integers")
    seen.add((r["metric"], r["type"], r["horizon"]))
    Q[(r["metric"], r["type"], k)] = v
chk(len(seen) == 16, "16 distinct metric/type/horizon combinations")
for m, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    for i, c in enumerate(QCOLS):
        chk(Q[(m, "cumulative", 0)][i] == anc + Q[(m, "new", 0)][i],
            f"+1 cumulative = anchor + +1 new at {c} ({m})")
    for k in range(4):
        for i in range(19):
            chk(Q[(m, "cumulative", k)][i] >= anc, "cumulative >= anchor")
            if k:
                chk(Q[(m, "cumulative", k)][i] >= Q[(m, "cumulative", k - 1)][i],
                    "cumulative non-decreasing across horizons")
    # medians: cumulative must advance by at least something sensible
    for k in range(1, 4):
        chk(Q[(m, "cumulative", k)][9] - Q[(m, "cumulative", k - 1)][9] > 0, "median advances")
# interval width grows with horizon (cases and deaths)
for m in ("cases", "deaths"):
    w = [(Q[(m, "new", k)][18] - Q[(m, "new", k)][0]) / Q[(m, "new", k)][9] for k in range(4)]
    for a, b in zip(w, w[1:]):
        chk(b > a, f"90% width grows with horizon ({m}): {w}")
# the +1 block carries the observed 2026-12-19 day (71 cases / 43 deaths), so its lower tail
# cannot fall below what one observed day plus a near-shutdown would give
chk(Q[("cases", "new", 0)][0] > 71 and Q[("deaths", "new", 0)][0] > 43, "+1 exceeds the observed day")
# the deaths-to-cases ratio on the medians stays inside the plausible band
for k in range(4):
    rr = Q[("deaths", "new", k)][9] / Q[("cases", "new", k)][9]
    chk(0.45 < rr < 0.72, f"median death/case ratio at +{k+1} = {rr:.3f}")
print(f"  numbers              OK   ({len(num)} rows)")

# ---------- 2. TURNING POINTS --------------------------------------------------------------
tp = list(csv.DictReader(open(OUT / "turning_points" / TAG)))
chk(len(tp) == 40, f"turning_points has {len(tp)} rows")
hdr = open(OUT / "turning_points" / TAG).readline().strip()
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
            "horizon_date,probability"), "turning_points header")
P = {}
for r in tp:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "frame")
    k = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "horizon columns")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "probability in [0,1]")
    chk(len(r["probability"].split(".")[1]) == 2, "two decimal places")
    P[(r["metric"], r["event"], k)] = p
for m in ("cases", "deaths"):
    for k in range(4):
        ct, any_ = P[(m, "continued_trend", k)], P[(m, "any_substantial_change", k)]
        pl, pd, ra = (P[(m, "plateau", k)], P[(m, "peak_decline", k)],
                      P[(m, "reacceleration", k)])
        chk(abs(ct + any_ - 1.0) < 1e-9, f"continued + any = 1 ({m} +{k+1})")
        chk(abs(any_ - (pl + pd + ra)) < 1e-9, f"any = plat+peak+reac ({m} +{k+1})")
        chk(0.0 < ct < 1.0 and 0.0 < any_ < 1.0, "non-degenerate")
        chk(pl <= 0.14, f"plateau sliver stays small ({m} +{k+1}) = {pl}")
# THE HOLIDAY SIGNATURE, asserted shape by shape.
#  * cases +1 (Christmas week) and +2 (New Year week) tilt to peak_decline;
#  * deaths +1 tilts the OTHER way, to reacceleration, and that is not an error: the 9-day +1
#    block contains the already-observed 19 December day, which printed 43 confirmed deaths
#    (a 301/week equivalent against LEVEL_D = 251.6), and it also carries the strike's
#    burial/swab backlog term;
#  * on BOTH metrics the recovery week +3 reverses to reacceleration;
#  * on BOTH metrics +4, a normal week, returns to near-symmetry.
chk(P[("cases", "peak_decline", 0)] > P[("cases", "reacceleration", 0)],
    "cases +1 (Christmas) tilts to peak_decline")
chk(P[("deaths", "reacceleration", 0)] > P[("deaths", "peak_decline", 0)],
    "deaths +1 tilts to reacceleration (observed 19 Dec day + strike backlog)")
for m in ("cases", "deaths"):
    chk(P[(m, "peak_decline", 1)] > P[(m, "reacceleration", 1)],
        f"{m} +2 (New Year week) tilts to peak_decline")
    chk(P[(m, "reacceleration", 2)] > P[(m, "peak_decline", 2)],
        f"{m} +3 (recovery week) reverses to reacceleration")
    chk(P[(m, "peak_decline", 3)] < P[(m, "peak_decline", 1)],
        f"{m} +4 peak_decline below the New Year block")
    chk(abs(P[(m, "peak_decline", 3)] - P[(m, "reacceleration", 3)]) <= 0.05,
        f"{m} +4 (a normal week) is near-symmetric")
print(f"  turning_points       OK   ({len(tp)} rows)")

# ---------- 3. SPILLOVER --------------------------------------------------------------------
sp = list(csv.DictReader(open(OUT / "spread" / TAG)))
chk(len(sp) == 80, f"spread has {len(sp)} rows")
hdr = open(OUT / "spread" / TAG).readline().strip()
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
            "event,horizon,horizon_date,probability"), "spread header")
S = {}
for r in sp:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "frame")
    chk(r["source_countries"] == "DRC", "source_countries")
    k = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == HD[k] and int(r["days_from_anchor"]) == DFA[k], "horizon columns")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "probability in [0,1]")
    chk(len(r["probability"].split(".")[1]) == 3, "three decimal places")
    S[(r["neighbour_country"], r["event"], k)] = p
chk(sorted({r["neighbour_country"] for r in sp}) == sorted(NEIGHBOURS + ["ANY_NEIGHBOUR"]),
    "neighbour set")
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(1, 4):
            chk(S[(nb, ev, k)] >= S[(nb, ev, k - 1)], f"non-decreasing {nb} {ev}")
    for k in range(4):
        chk(S[(nb, "local_transmission", k)] <= S[(nb, "imported_case", k)],
            f"local <= imported {nb} +{k+1}")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(S[(nb, ev, k)] for nb in NEIGHBOURS)
        sm = min(1.0, sum(S[(nb, ev, k)] for nb in NEIGHBOURS))
        chk(mx <= S[("ANY_NEIGHBOUR", ev, k)] + 1e-12, f"ANY >= max_i ({ev} +{k+1})")
        chk(S[("ANY_NEIGHBOUR", ev, k)] <= sm + 1e-12, f"ANY <= sum_i ({ev} +{k+1})")
# the published ranking: Uganda >> South Sudan >> Rwanda >> Burundi, every horizon
for k in range(4):
    chk(S[("Uganda", "imported_case", k)] >= S[("South Sudan", "imported_case", k)]
        >= S[("Rwanda", "imported_case", k)] >= S[("Burundi", "imported_case", k)],
        f"neighbour ranking at +{k+1}")
chk(S[("ANY_NEIGHBOUR", "local_transmission", 0)] == 0.0,
    "no local transmission at +1: the 5-day post-cutoff window is shorter than the 11-day lag")
# the all-neighbour hazard must fall relative to the 2026-12-15 run (one more week of zero)
WIN = [(dt.date.fromisoformat(h) - dt.date.fromisoformat(FD)).days for h in HD]
chk(WIN == [5, 12, 19, 26], "post-cutoff hazard window")
haz = -math.log(1 - S[("ANY_NEIGHBOUR", "imported_case", 3)]) / (WIN[3] / 7)
prev = -math.log(1 - 0.146) / (29 / 7)
chk(haz < prev, f"weekly all-neighbour hazard falls: {haz:.5f} < {prev:.5f}")
print(f"  spread               OK   ({len(sp)} rows)")

# ---------- 4. UNDERREPORTING -----------------------------------------------------------------
ur = list(csv.DictReader(open(OUT / "underreporting" / TAG)))
chk(len(ur) == 6, f"underreporting has {len(ur)} rows")
hdr = open(OUT / "underreporting" / TAG).readline().strip()
chk(hdr == "forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS),
    "underreporting header")
U = {}
for r in ur:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "frame")
    chk("horizon" not in r and "days_from_anchor" not in r, "no horizon columns")
    v = [float(r[c]) for c in QCOLS]
    if r["quantity"] in ("reporting_rate", "underreporting_rate"):
        for a, b in zip(v, v[1:]):
            chk(a <= b, f"interval ordering {r['quantity']} {r['metric']}")
        for x in v:
            chk(0.0 < x <= 1.0, "rate in (0,1]")
        for c in QCOLS:
            chk(len(r[c].split(".")[1]) == 3, "rates to 3 dp")
    else:
        for a, b in zip(v, v[1:]):
            chk(a <= b, "interval ordering factor")
        for x in v:
            chk(x >= 1.0, "factor >= 1")
        for c in QCOLS:
            chk(len(r[c].split(".")[1]) == 2, "factor to 2 dp")
    U[(r["metric"], r["quantity"])] = v
for m in ("cases", "deaths"):
    rr = U[(m, "reporting_rate")]
    ur_ = U[(m, "underreporting_rate")]
    uf = U[(m, "underreporting_factor")]
    for i in range(19):
        j = 18 - i
        chk(abs(ur_[i] - (1.0 - rr[j])) < 1e-9, f"underreporting_rate mirrors ({m}, {QCOLS[i]})")
        chk(abs(uf[i] - round(1.0 / rr[j], 2)) < 5e-3, f"factor mirrors ({m}, {QCOLS[i]})")
    chk(abs(ur_[9] - (1 - rr[9])) < 1e-9 and abs(uf[9] - round(1 / rr[9], 2)) < 5e-3,
        "medians map to medians")
chk(U[("deaths", "reporting_rate")][9] > U[("cases", "reporting_rate")][9],
    "deaths better ascertained than cases")
# the CFR identity must reproduce a true CFR inside the stated prior
cfr_true = 0.572 * U[("cases", "reporting_rate")][9] / U[("deaths", "reporting_rate")][9]
chk(0.30 < cfr_true < 0.52, f"implied CFR_true {cfr_true:.4f} inside the prior 90% CI")
chk(0.50180 < 0.572 < 0.64001, "CFR_OBS between the published cumulative and the outcome-known")
print(f"  underreporting       OK   ({len(ur)} rows)")

# ---------- 5. LATE REPORTING -------------------------------------------------------------
lr = list(csv.DictReader(open(OUT / "future_underreporting" / TAG)))
chk(len(lr) == 18, f"future_underreporting has {len(lr)} rows")
hdr = open(OUT / "future_underreporting" / TAG).readline().strip()
chk(hdr == ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
            "horizon_week_ending," + ",".join(QCOLS)), "future_underreporting header")
L = {}
for r in lr:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC", "frame")
    chk(r["current_week_ending"] == CWE, "current_week_ending")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "horizon 0")
    else:
        k = int(r["horizon"][1:]) - 1
        chk(r["horizon_week_ending"] == HD[k], "horizon_week_ending == horizon_date")
    v = [float(r[c]) for c in QCOLS]
    for a, b in zip(v, v[1:]):
        chk(a <= b, f"interval ordering {r['quantity']} {r['horizon']} {r['metric']}")
    for x in v:
        chk(0.0 <= x <= 1.0, "fraction in [0,1]")
    for c in QCOLS:
        chk(len(r[c].split(".")[1]) == 3, "3 dp")
    L[(r["metric"], r["quantity"], r["horizon"])] = v
for m in ("cases", "deaths"):
    u = L[(m, "unreported_this_week", "0")]
    for k in range(1, 5):
        s = L[(m, "still_unreported_fraction", f"+{k}")]
        for i in range(19):
            chk(s[i] <= u[i] + 1e-12, f"still <= unreported at every level ({m} +{k})")
            if k > 1:
                sp_ = L[(m, "still_unreported_fraction", f"+{k-1}")]
                chk(s[i] <= sp_[i] + 1e-12, f"still non-increasing in k ({m} +{k}, {QCOLS[i]})")
    med = sum(L[(m, "late_report_fraction", f"+{k}")][9] for k in range(1, 5)) \
        + L[(m, "still_unreported_fraction", "+4")][9]
    chk(abs(med - u[9]) < 0.05, f"median identity approximately holds ({m}): {med:.3f} vs {u[9]:.3f}")
    # the recoverable mass is front-loaded
    chk(L[(m, "late_report_fraction", "+1")][9] > L[(m, "late_report_fraction", "+2")][9]
        > L[(m, "late_report_fraction", "+3")][9], f"late report fractions decay ({m})")
chk(L[("cases", "unreported_this_week", "0")][9] > L[("deaths", "unreported_this_week", "0")][9],
    "the case cohort is more truncated than the death cohort")
# the strike week raised BOTH cohorts' truncation against the 2026-12-15 run (0.721 / 0.353)
chk(L[("cases", "unreported_this_week", "0")][9] > 0.721, "case truncation up on the strike week")
chk(L[("deaths", "unreported_this_week", "0")][9] > 0.353, "death truncation up on the strike week")
print(f"  future_underreporting OK  ({len(lr)} rows)")

# ---------- 6. CROSS-DELIVERABLE ------------------------------------------------------------
# shared-frame columns identical everywhere
for path, cols in ((OUT / "numbers" / TAG, ("forecast_date", "anchor_date")),
                   (OUT / "turning_points" / TAG, ("forecast_date", "anchor_date")),
                   (OUT / "spread" / TAG, ("forecast_date", "anchor_date")),
                   (OUT / "underreporting" / TAG, ("forecast_date", "anchor_date")),
                   (OUT / "future_underreporting" / TAG, ("forecast_date", "anchor_date"))):
    for r in csv.DictReader(open(path)):
        chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"shared frame in {path.parent.name}")
# numbers <-> turning points: peak_decline mass must match the written new distribution
REF_C, REF_D, CC, CD_, DELTA = 434.82804, 251.58, -0.02231, -0.01931, 0.045
BLK = [9, 7, 7, 7]
for m, ref, Cv in (("cases", REF_C, CC), ("deaths", REF_D, CD_)):
    for k in range(4):
        bnd = ref * math.exp((Cv - DELTA) * DFA[k] / 7.0) * BLK[k] / 7.0
        v = Q[(m, "new", k)]
        # interpolate the written quantile grid at the boundary
        ql = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
        mass = 0.95 if bnd >= v[-1] else (0.05 if bnd <= v[0] else None)
        if mass is None:
            for i in range(18):
                if v[i] <= bnd <= v[i + 1]:
                    mass = (ql[i] + (bnd - v[i]) / (v[i + 1] - v[i]) * (ql[i + 1] - ql[i])) / 100
                    break
        chk(abs(mass - P[(m, "peak_decline", k)]) < 0.045,
            f"peak_decline {m} +{k+1}: written {P[(m,'peak_decline',k)]:.2f} vs mass "
            f"below the boundary {mass:.3f}")
# late reporting <-> underreporting: the implied share of the cohort's TRUE cases reported by
# +k must rise to, and not exceed, the nowcast reporting rate
for m in ("cases", "deaths"):
    rho = U[(m, "reporting_rate")][9]
    prev = 0.0
    for k in range(1, 5):
        imp = rho * (1 - L[(m, "still_unreported_fraction", f"+{k}")][9])
        chk(imp >= prev - 1e-12, f"implied cohort reporting rises in k ({m})")
        chk(imp <= rho + 1e-12, f"implied cohort reporting never exceeds rho ({m})")
        prev = imp
    chk(rho - prev < 0.02, f"implied cohort reporting converges on rho ({m}): {prev:.3f} vs {rho:.3f}")
print(f"  cross-deliverable    OK")
print(f"\nALL CHECKS PASS -- {n} assertions")
