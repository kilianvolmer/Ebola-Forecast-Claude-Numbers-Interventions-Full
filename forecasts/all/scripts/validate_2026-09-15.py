#!/usr/bin/env python3
"""
Self-check for the combined (all-target) forecast set of 2026-09-15.

Re-reads the five published CSVs from disk (not the model's in-memory objects)
and asserts every structural, ordering, arithmetic and cross-deliverable
coherence requirement.  Also re-derives the anchor straight from
data/processed/DRC_numerical_data_daily.csv so that a mis-typed anchor cannot
pass.  Prints a PASS/FAIL line per check group and the total assertion count.

Run:  python3 forecasts/all/scripts/validate_2026-09-15.py
"""
import csv
import datetime as dt
import math

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FC = "2026-09-15"
ANCHOR = "2026-09-12"
CWE = "2026-09-13"
HOR = [("+1", "2026-09-20", 8), ("+2", "2026-09-27", 15),
       ("+3", "2026-10-04", 22), ("+4", "2026-10-11", 29)]
COUNTRIES = ["DRC", "Uganda"]
NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Central African Republic",
              "Republic of the Congo", "Burundi", "Kenya", "Tanzania",
              "Zambia", "Angola"]

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


def load(target):
    with open(f"{REPO}/forecasts/all/{target}/{FC}_full.csv") as fh:
        rd = csv.DictReader(fh)
        return rd.fieldnames, list(rd)


def asc5(r, keys=("lo90", "lo50", "median", "hi50", "hi90")):
    return [float(r[k]) for k in keys]


# ------------------------------------------------- anchor re-derived from source
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        if row["national_cumulative_confirmed_cases"].strip():
            cases[row["date"]] = int(row["national_cumulative_confirmed_cases"])
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[row["date"]] = int(row["national_cumulative_confirmed_deaths"])
C0, D0 = cases[ANCHOR], deaths[ANCHOR]
ck(C0 == 7200, f"anchor cases {C0} != 7200")
ck(D0 == 3475, f"anchor deaths {D0} != 3475")
ck(max(cases) == ANCHOR, f"latest date in series is {max(cases)}, not the anchor")
ck(dt.date.fromisoformat(ANCHOR).weekday() == 5, "anchor is not a Saturday")
ck(dt.date.fromisoformat(CWE).weekday() == 6, "current_week_ending is not a Sunday")
for _, hd, nd in HOR:
    ck(dt.date.fromisoformat(hd).weekday() == 6, f"{hd} is not a Sunday")
    ck((dt.date.fromisoformat(hd) - dt.date.fromisoformat(ANCHOR)).days == nd,
       f"days_from_anchor wrong for {hd}")
    ck(dt.date.fromisoformat(hd) >= dt.date.fromisoformat(FC),
       f"{hd} is before the forecast date")
print(f"[ok] anchor re-derived from source: {C0} cases / {D0} deaths at {ANCHOR}")

# ================================================================= 1. NUMBERS
hdr, num = load("numbers")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
   "numbers header mismatch")
ck(len(num) == 32, f"numbers has {len(num)} rows, expected 32")
for c in COUNTRIES:
    ck(len([r for r in num if r["country"] == c]) == 16, f"numbers: {c} != 16 rows")
CFR_LO, CFR_HI = 0.330, 0.548
for r in num:
    tag = f"numbers {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}"
    ck(r["forecast_date"] == FC, tag + " forecast_date")
    ck(r["anchor_date"] == ANCHOR, tag + " anchor_date")
    v = asc5(r)
    ck(all(v[i] <= v[i + 1] for i in range(4)), tag + f" interval order {v}")
    ck(all(x >= 0 for x in v), tag + " negative value")
    ck(all(float(x) == int(float(x)) for x in v), tag + " non-integer")
    nd = dict((h, d) for h, _, d in HOR)[r["horizon"]]
    ck(int(r["days_from_anchor"]) == nd, tag + " days_from_anchor")
    ck(r["horizon_date"] == dict((h, d) for h, d, _ in HOR)[r["horizon"]], tag + " horizon_date")
    if r["type"] == "cumulative":
        floor = (C0 if r["metric"] == "cases" else D0) if r["country"] == "DRC" \
            else (20 if r["metric"] == "cases" else 2)
        ck(min(v) >= floor, tag + f" cumulative below anchor ({min(v)} < {floor})")

# cumulative == anchor + running sum of the weekly-new medians, exactly
for ctry, c0, d0 in (("DRC", C0, D0), ("Uganda", 20, 2)):
    for metric, base in (("cases", c0), ("deaths", d0)):
        run = base
        for h, hd, nd in HOR:
            new = float(next(r["median"] for r in num if r["country"] == ctry
                             and r["metric"] == metric and r["type"] == "new"
                             and r["horizon"] == h))
            cum = float(next(r["median"] for r in num if r["country"] == ctry
                             and r["metric"] == metric and r["type"] == "cumulative"
                             and r["horizon"] == h))
            run += new
            ck(abs(run - cum) < 1e-9,
               f"numbers {ctry}/{metric} {h}: cum {cum} != anchor+sum(new) {run}")

# intervals widen with horizon (banded on the cumulative increment)
for metric in ("cases", "deaths"):
    w = []
    for h, _, _ in HOR:
        r = next(r for r in num if r["country"] == "DRC" and r["metric"] == metric
                 and r["type"] == "cumulative" and r["horizon"] == h)
        w.append(float(r["hi90"]) - float(r["lo90"]))
    ck(all(w[i] < w[i + 1] for i in range(3)), f"numbers DRC/{metric} 90% width not widening {w}")

# CFR of the median path inside the BDBV reference band, cumulative and marginal
for h, _, _ in HOR:
    cc = float(next(r["median"] for r in num if r["country"] == "DRC" and r["metric"] == "cases"
                    and r["type"] == "cumulative" and r["horizon"] == h))
    cd = float(next(r["median"] for r in num if r["country"] == "DRC" and r["metric"] == "deaths"
                    and r["type"] == "cumulative" and r["horizon"] == h))
    nc = float(next(r["median"] for r in num if r["country"] == "DRC" and r["metric"] == "cases"
                    and r["type"] == "new" and r["horizon"] == h))
    ndd = float(next(r["median"] for r in num if r["country"] == "DRC" and r["metric"] == "deaths"
                     and r["type"] == "new" and r["horizon"] == h))
    ck(CFR_LO <= cd / cc <= CFR_HI, f"numbers cumulative CFR {cd/cc:.4f} out of band at {h}")
    ck(CFR_LO <= ndd / nc <= CFR_HI, f"numbers marginal CFR {ndd/nc:.4f} out of band at {h}")
# a ~0 median must not have a zero upper bound
for r in num:
    if r["type"] == "new" and float(r["median"]) == 0:
        ck(float(r["hi90"]) >= 1, f"numbers {r['country']}/{r['metric']} {r['horizon']}: hi90 collapsed to 0")
print(f"[ok] numbers: 32 rows, 16/country, ordering, cumulative identity, CFR in band")

# ========================================================== 2. TURNING POINTS
hdr, tp = load("turning_points")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "event", "horizon", "horizon_date", "probability"], "turning_points header mismatch")
ck(len(tp) == 80, f"turning_points has {len(tp)} rows, expected 80")
for c in COUNTRIES:
    ck(len([r for r in tp if r["country"] == c]) == 40, f"turning_points: {c} != 40 rows")


def P(ctry, metric, ev, h):
    return float(next(r["probability"] for r in tp if r["country"] == ctry
                      and r["metric"] == metric and r["event"] == ev and r["horizon"] == h))


for ctry in COUNTRIES:
    for metric in ("cases", "deaths"):
        for h, hd, nd in HOR:
            ct = P(ctry, metric, "continued_trend", h)
            an = P(ctry, metric, "any_substantial_change", h)
            pl = P(ctry, metric, "plateau", h)
            pk = P(ctry, metric, "peak_decline", h)
            ra = P(ctry, metric, "reacceleration", h)
            tag = f"tp {ctry}/{metric}/{h}"
            ck(abs(ct + an - 1.0) < 1e-9, tag + f" continued+any != 1 ({ct}+{an})")
            ck(abs(ra + pl + pk - an) < 1e-9, tag + f" components != any ({ra}+{pl}+{pk} vs {an})")
            ck(abs(ct + ra + pl + pk - 1.0) < 1e-9, tag + " four regimes do not sum to 1")
            for nm, v in (("ct", ct), ("any", an), ("pl", pl), ("pk", pk), ("ra", ra)):
                ck(0.0 < v < 1.0, tag + f" {nm}={v} not interior")
            row = next(r for r in tp if r["country"] == ctry and r["metric"] == metric
                       and r["event"] == "continued_trend" and r["horizon"] == h)
            ck(row["forecast_date"] == FC and row["anchor_date"] == ANCHOR, tag + " frame")
            ck(int(row["days_from_anchor"]) == nd and row["horizon_date"] == hd, tag + " horizon cols")
            ck(len(row["probability"].split(".")[1]) == 2, tag + " not 2 dp")
    for h, _, _ in HOR:
        ck(P(ctry, "deaths", "any_substantial_change", h)
           <= P(ctry, "cases", "any_substantial_change", h) + 1e-9,
           f"tp {ctry} {h}: death change > case change")
print(f"[ok] turning_points: 80 rows, 40/country, regimes sum to 1, death <= case, interior")

# =============================================================== 3. SPILLOVER
hdr, sp = load("spread")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
           "neighbour_country", "event", "horizon", "horizon_date", "probability"],
   "spread header mismatch")
ck(len(sp) == 88, f"spread has {len(sp)} rows, expected 88")
for n in NEIGHBOURS:
    ck(len([r for r in sp if r["neighbour_country"] == n]) == 8, f"spread: {n} != 8 rows")
ck(len([r for r in sp if r["neighbour_country"] == "ANY_NEIGHBOUR"]) == 8,
   "spread: ANY_NEIGHBOUR != 8 rows")
ck(all(r["source_countries"] == "DRC" for r in sp), "spread: source_countries not DRC")


def S(n, ev, h):
    return float(next(r["probability"] for r in sp if r["neighbour_country"] == n
                      and r["event"] == ev and r["horizon"] == h))


for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        vals = [S(n, ev, h) for h, _, _ in HOR]
        ck(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(3)),
           f"spread {n}/{ev} not non-decreasing {vals}")
        ck(all(0.0 < v < 1.0 for v in vals), f"spread {n}/{ev} not interior {vals}")
    for h, _, _ in HOR:
        ck(S(n, "local_transmission", h) <= S(n, "imported_case", h) + 1e-12,
           f"spread {n} {h}: local > imported")
for ev in ("imported_case", "local_transmission"):
    for h, _, _ in HOR:
        ps = [S(n, ev, h) for n in NEIGHBOURS]
        anyp = S("ANY_NEIGHBOUR", ev, h)
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        ck(max(ps) - 1e-12 <= anyp <= sum(ps) + 1e-12,
           f"spread ANY {ev} {h}: bounds violated {max(ps)} <= {anyp} <= {sum(ps)}")
        ck(abs(anyp - (1 - prod)) <= 0.0015,
           f"spread ANY {ev} {h}: {anyp} != 1-prod {1-prod:.4f}")
for r in sp:
    ck(r["forecast_date"] == FC and r["anchor_date"] == ANCHOR, "spread frame")
    ck(len(r["probability"].split(".")[1]) == 3, "spread probability not 3 dp")
    ck(int(r["days_from_anchor"]) == dict((h, d) for h, _, d in HOR)[r["horizon"]],
       "spread days_from_anchor")
    ck(r["horizon_date"] == dict((h, d) for h, d, _ in HOR)[r["horizon"]], "spread horizon_date")
print(f"[ok] spread: 88 rows, 8/neighbour + 8 ANY, non-decreasing, local<=imported, ANY bounds")

# ========================================================== 4. UNDERREPORTING
hdr, ur = load("underreporting")
ck(hdr == ["forecast_date", "anchor_date", "country", "metric", "quantity",
           "median", "lo50", "hi50", "lo90", "hi90"], "underreporting header mismatch")
ck(len(ur) == 12, f"underreporting has {len(ur)} rows, expected 12")
for c in COUNTRIES:
    ck(len([r for r in ur if r["country"] == c]) == 6, f"underreporting: {c} != 6 rows")


def U(ctry, metric, qty):
    r = next(r for r in ur if r["country"] == ctry and r["metric"] == metric
             and r["quantity"] == qty)
    return [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]


for ctry in COUNTRIES:
    for metric in ("cases", "deaths"):
        rr = U(ctry, metric, "reporting_rate")
        un = U(ctry, metric, "underreporting_rate")
        fa = U(ctry, metric, "underreporting_factor")
        tag = f"ur {ctry}/{metric}"
        for nm, v in (("rate", rr), ("under", un), ("factor", fa)):
            ck(all(v[i] <= v[i + 1] for i in range(4)), tag + f" {nm} order {v}")
        ck(all(0.0 < x < 1.0 for x in rr), tag + " reporting_rate not in (0,1)")
        ck(rr[4] < 1.0, tag + " reporting_rate hi90 reaches 1.0")
        # coherent transforms, carried through the same quantiles (rate ascending
        # -> underreporting and factor descending, so reversed)
        for i in range(5):
            ck(abs(un[i] - round(1 - rr[4 - i], 3)) < 1e-9,
               tag + f" underreporting_rate[{i}] != 1-reporting_rate")
            ck(abs(fa[i] - round(1 / rr[4 - i], 2)) < 1e-9,
               tag + f" underreporting_factor[{i}] != 1/reporting_rate")
        ck(rr[4] - rr[0] > 0.25, tag + " 90% interval implausibly narrow")
        r0 = next(r for r in ur if r["country"] == ctry and r["metric"] == metric
                  and r["quantity"] == "reporting_rate")
        ck(r0["forecast_date"] == FC and r0["anchor_date"] == ANCHOR, tag + " frame")
        ck("horizon" not in hdr and "days_from_anchor" not in hdr, "ur carries a horizon column")
for metric in ("cases", "deaths"):
    d, u = U("DRC", metric, "reporting_rate"), U("Uganda", metric, "reporting_rate")
    for i in range(5):
        ck(u[i] <= d[i] + 1e-12, f"ur {metric}: Uganda quantile {i} exceeds DRC ({u[i]} > {d[i]})")
_c = U("DRC", "cases", "reporting_rate")[2]
_d = U("DRC", "deaths", "reporting_rate")[2]
_cfr_true = (D0 / C0) * _c / _d
ck(CFR_LO <= _cfr_true <= CFR_HI, f"ur implied true CFR {_cfr_true:.4f} outside BDBV band")
print(f"[ok] underreporting: 12 rows, 6/country, transforms coherent, Uganda<=DRC, "
      f"implied true CFR {_cfr_true:.4f}")

# ========================================================== 5. LATE REPORTING
hdr, fu = load("future_underreporting")
ck(hdr == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
           "lo90", "hi90"], "future_underreporting header mismatch")
ck(len(fu) == 36, f"future_underreporting has {len(fu)} rows, expected 36")
for c in COUNTRIES:
    ck(len([r for r in fu if r["country"] == c]) == 18, f"future_underreporting: {c} != 18 rows")


def F(ctry, metric, qty, h):
    r = next(r for r in fu if r["country"] == ctry and r["metric"] == metric
             and r["quantity"] == qty and r["horizon"] == h)
    return [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]


for r in fu:
    ck(r["forecast_date"] == FC and r["anchor_date"] == ANCHOR
       and r["current_week_ending"] == CWE, "fu frame")
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    ck(all(v[i] <= v[i + 1] for i in range(4)), f"fu {r['country']}/{r['metric']}/"
                                                f"{r['quantity']}/{r['horizon']} order {v}")
    ck(all(0.0 <= x <= 1.0 for x in v), "fu fraction outside [0,1]")
    ck(all(len(r[k].split(".")[1]) == 3 for k in ("median", "lo50", "hi50", "lo90", "hi90")),
       "fu not 3 dp")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "fu horizon 0 wrong")
    else:
        ck(r["horizon_week_ending"] == dict((h, d) for h, d, _ in HOR)[r["horizon"]],
           "fu horizon_week_ending")

for ctry in COUNTRIES:
    for metric in ("cases", "deaths"):
        tag = f"fu {ctry}/{metric}"
        u0 = F(ctry, metric, "unreported_this_week", "0")
        late = [F(ctry, metric, "late_report_fraction", h) for h, _, _ in HOR]
        still = [F(ctry, metric, "still_unreported_fraction", h) for h, _, _ in HOR]
        for i in range(5):
            ck(abs(u0[i] - (sum(l[i] for l in late) + still[3][i])) < 0.0025,
               tag + f" q{i}: u0 {u0[i]:.3f} != sum(late)+still+4 "
                     f"{sum(l[i] for l in late) + still[3][i]:.3f}")
            for k in range(4):
                lhs = still[k][i]
                rhs = u0[i] - sum(late[j][i] for j in range(k + 1))
                ck(abs(lhs - rhs) < 0.0025,
                   tag + f" q{i} +{k+1}: still {lhs:.3f} != u0-sum(late) {rhs:.3f}")
            ck(all(still[k][i] >= still[k + 1][i] - 1e-9 for k in range(3)),
               tag + f" q{i}: still_unreported not non-increasing")
        ck(u0[4] - u0[0] > 0.25, tag + " unreported_this_week 90% band implausibly narrow")
        # link to 3.4: still_unreported_+4 == the permanent undercount, same order
        perm = U(ctry, metric, "underreporting_rate")
        ck(abs(still[3][2] - perm[2]) < 0.002,
           tag + f" still+4 median {still[3][2]:.3f} != underreporting_rate {perm[2]:.3f}")
print(f"[ok] future_underreporting: 36 rows, 18/country, identities, non-increasing residual")

# ============================================= 6. CROSS-DELIVERABLE COHERENCE
frames = []
for t in ("numbers", "turning_points", "spread"):
    _, rows = load(t)
    frames.append({(r["horizon"], r["days_from_anchor"], r["horizon_date"]) for r in rows})
ck(frames[0] == frames[1] == frames[2],
   "shared-frame columns differ between numbers / turning_points / spread")
_, urr = load("underreporting")
_, fur = load("future_underreporting")
ck({r["anchor_date"] for r in urr} == {ANCHOR} and {r["anchor_date"] for r in fur} == {ANCHOR},
   "anchor_date differs in the nowcast CSVs")
ck({r["forecast_date"] for r in urr + fur} == {FC}, "forecast_date differs in the nowcast CSVs")

# numbers <-> turning points: a rising median needs the majority of the mass on
# "growth continues or accelerates"
for h, _, _ in HOR:
    ck(P("DRC", "cases", "continued_trend", h) + P("DRC", "cases", "reacceleration", h) > 0.50,
       f"coherence: rising median but continued+reaccel <= 0.50 at {h}")
newc = [float(next(r["median"] for r in num if r["country"] == "DRC"
                   and r["metric"] == "cases" and r["type"] == "new" and r["horizon"] == h))
        for h, _, _ in HOR]
perday = [newc[0] / 8] + [newc[i] / 7 for i in range(1, 4)]
ck(all(perday[i] < perday[i + 1] for i in range(3)),
   f"coherence: median per-day path is not monotone rising {perday}")
ck(perday[3] > 85.142857, "coherence: +4 median per-day below the anchor rate")

# numbers <-> spillover: Uganda's numbers hazard IS its imported_case row
UG_HAZ = (0.5 / (83 / 7.0 + 1.0)) * (85.142857 / 74.120482)
for i, (h, _, nd) in enumerate(HOR):
    p_from_numbers = 1 - (1 - UG_HAZ) ** (nd / 7.0)
    ck(abs(S("Uganda", "imported_case", h) - p_from_numbers) < 0.0006,
       f"coherence: Uganda spillover {S('Uganda','imported_case',h)} != numbers hazard "
       f"{p_from_numbers:.4f} at {h}")
# the Uganda numbers 95th percentile carries a case exactly where p >= 0.05
for i, (h, _, nd) in enumerate(HOR):
    hi90 = float(next(r["hi90"] for r in num if r["country"] == "Uganda"
                      and r["metric"] == "cases" and r["type"] == "new" and r["horizon"] == h))
    ck((hi90 >= 1) == (1 - (1 - UG_HAZ) ** (nd / 7.0) >= 0.05),
       f"coherence: Uganda hi90 new cases inconsistent with the hazard at {h}")

# late reporting <-> numbers: a large unreported_this_week means the +1 band must
# be wide relative to its median
u0c = F("DRC", "cases", "unreported_this_week", "0")[2]
r1 = next(r for r in num if r["country"] == "DRC" and r["metric"] == "cases"
          and r["type"] == "new" and r["horizon"] == "+1")
rel = (float(r1["hi90"]) - float(r1["lo90"])) / float(r1["median"])
ck(u0c > 0.40 and rel > 0.50,
   f"coherence: unreported_this_week {u0c:.3f} with only a {rel:.2f} relative +1 band")

# late reporting <-> underreporting: still_unreported_+4 >= underreporting_rate
for ctry in COUNTRIES:
    for metric in ("cases", "deaths"):
        ck(F(ctry, metric, "still_unreported_fraction", "+4")[2]
           >= U(ctry, metric, "underreporting_rate")[2] - 0.002,
           f"coherence: {ctry}/{metric} still+4 < underreporting_rate")
        ck(F(ctry, metric, "unreported_this_week", "0")[2]
           > U(ctry, metric, "underreporting_rate")[2],
           f"coherence: {ctry}/{metric} unreported_this_week <= permanent undercount")
print(f"[ok] cross-deliverable coherence")

print()
print("=" * 78)
if FAIL:
    print(f"FAILED {len(FAIL)} of {N} assertions:")
    for m in FAIL[:40]:
        print("   -", m)
else:
    print(f"ALL {N} ASSERTIONS PASS")
print("=" * 78)
raise SystemExit(1 if FAIL else 0)
