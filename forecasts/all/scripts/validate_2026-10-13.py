#!/usr/bin/env python3
"""
Self-check for the combined BDBV forecast set, run date 2026-10-13.
Re-derives the shared frame FROM THE REPOSITORY (it does not trust the model script) and then
asserts every structural, internal and cross-deliverable property required by the specification.
Prints a count of assertions; raises on the first failure.
"""
import csv, json, math, datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
D = lambda s: dt.date.fromisoformat(s)
N = 0
def ok(cond, msg):
    global N
    N += 1
    if not cond:
        raise AssertionError(msg)

# ---------------------------------------------------------------- frame re-derived from the repo
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))
FCAST = D("2026-10-13")
ANCHOR = max(max(k for k in cases if k <= FCAST), max(k for k in deaths if k <= FCAST))
C0, DD0 = cases[ANCHOR], deaths[ANCHOR]
ok(ANCHOR == D("2026-10-10"), "anchor date")
ok((C0, DD0) == (8978, 4336), "anchor values")

HZ, d = [], FCAST + dt.timedelta(days=1)
while len(HZ) < 4:
    if d.weekday() == 6:
        HZ.append(d)
    d += dt.timedelta(days=1)
ok(HZ == [D("2026-10-18"), D("2026-10-25"), D("2026-11-01"), D("2026-11-08")], "horizons")
DFA = [(h - ANCHOR).days for h in HZ]
ok(DFA == [8, 15, 22, 29], "days_from_anchor")
CWE = FCAST - dt.timedelta(days=(FCAST.weekday() + 1) % 7)
ok(CWE == D("2026-10-11"), "current_week_ending")
ok([CWE + dt.timedelta(days=7 * k) for k in (1, 2, 3, 4)] == HZ, "horizon_week_ending == horizon_date")

# anchor-week increments (the model's level input), re-derived
ok(cases[D("2026-10-09")] == 8914 and cases[D("2026-10-06")] == 8728, "series spot-check")
SITREP_NEW = [59, 62, 63, 59, 58, 69, 64]          # INSP n 143-149, reporting days 10-04..10-10
SITREP_DTH = [34, 30, 27, 37, 33, 40, 21]
ok(sum(SITREP_NEW) == 434 and sum(SITREP_DTH) == 222, "anchor-week totals")
ok(cases[D("2026-10-06")] + SITREP_NEW[3] + SITREP_NEW[4] == cases[D("2026-10-09")] - SITREP_NEW[5],
   "the 10-07/10-08 sitrep fill closes on the CSV")
ok(deaths[D("2026-10-06")] + SITREP_DTH[3] + SITREP_DTH[4]
   == deaths[D("2026-10-09")] - SITREP_DTH[5], "death chain closes on the CSV")
ok(cases[D("2026-10-04")] - cases[D("2026-09-27")] == 487, "WHO week to 10-04, cases")
ok(deaths[D("2026-10-04")] - deaths[D("2026-09-27")] == 224, "WHO week to 10-04, deaths")

QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HL = ["+1", "+2", "+3", "+4"]
CFR_BAND = (0.330, 0.548)
NEIGH = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
         "South Sudan","Tanzania","Uganda","Zambia"]

def read(p):
    with open(p) as fh:
        return list(csv.DictReader(fh)), open(p).readline().rstrip("\n").split(",")

# ============================================================== 1. NUMBERS
rows, hdr = read(f"{OUT}/numbers/{FCAST}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
           "horizon","horizon_date"] + QN, "numbers header")
ok(len(rows) == 16, f"numbers rows = {len(rows)}")
NUM = {}
for r in rows:
    ok(r["forecast_date"] == str(FCAST), "numbers forecast_date")
    ok(r["anchor_date"] == str(ANCHOR), "numbers anchor_date")
    ok(r["country"] == "DRC", "numbers country")
    k = HL.index(r["horizon"])
    ok(int(r["days_from_anchor"]) == DFA[k], "numbers days_from_anchor")
    ok(r["horizon_date"] == str(HZ[k]), "numbers horizon_date")
    v = [int(r[q]) for q in QN]
    ok(all(a >= 0 for a in v), "numbers non-negative")
    ok(all(v[i] <= v[i + 1] for i in range(18)), f"numbers ascending {r['metric']}{r['type']}{r['horizon']}")
    for q in QN:
        ok(r[q] == str(int(r[q])), "numbers integer formatting")
    NUM[(r["metric"], r["type"], r["horizon"])] = v
ok(len({(r["metric"], r["type"], r["horizon"]) for r in rows}) == 16, "numbers unique keys")

for metric, anchor in (("cases", C0), ("deaths", DD0)):
    # +1 cumulative == anchor + +1 new at EVERY quantile
    for i in range(19):
        ok(NUM[(metric, "cumulative", "+1")][i] == anchor + NUM[(metric, "new", "+1")][i],
           f"{metric} +1 identity at {QN[i]}")
    for k, h in enumerate(HL):
        ok(all(x >= anchor for x in NUM[(metric, "cumulative", h)]), f"{metric} cum >= anchor {h}")
        if k:
            prev = NUM[(metric, "cumulative", HL[k - 1])]
            ok(all(a >= b for a, b in zip(NUM[(metric, "cumulative", h)], prev)),
               f"{metric} cum non-decreasing at {h}")
# widening
wc = [NUM[("cases", "cumulative", h)][18] - NUM[("cases", "cumulative", h)][0] for h in HL]
ok(all(wc[i] < wc[i + 1] for i in range(3)), f"cumulative 90% widths widen {wc}")
rel = [(NUM[("cases","new",h)][18]-NUM[("cases","new",h)][0]) / NUM[("cases","new",h)][9] for h in HL]
ok(all(rel[i] < rel[i + 1] for i in range(3)), f"relative new-case 90% widths widen {rel}")
# CFR sanity, cumulative and marginal
for k, h in enumerate(HL):
    cc, cd = NUM[("cases","cumulative",h)][9], NUM[("deaths","cumulative",h)][9]
    nc, nd = NUM[("cases","new",h)][9], NUM[("deaths","new",h)][9]
    ok(CFR_BAND[0] <= cd / cc <= CFR_BAND[1], f"cumulative CFR in band at {h}: {cd/cc:.4f}")
    ok(CFR_BAND[0] <= nd / nc <= CFR_BAND[1], f"marginal CFR in band at {h}: {nd/nc:.4f}")

# ============================================================== 2. TURNING POINTS
rows, hdr = read(f"{OUT}/turning_points/{FCAST}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
           "horizon","horizon_date","probability"], "tp header")
ok(len(rows) == 40, f"tp rows = {len(rows)}")
TP = {}
for r in rows:
    ok(r["forecast_date"] == str(FCAST) and r["anchor_date"] == str(ANCHOR), "tp frame")
    ok(r["country"] == "DRC", "tp country")
    k = HL.index(r["horizon"])
    ok(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == str(HZ[k]), "tp horizon cols")
    p = float(r["probability"])
    ok(0.0 <= p <= 1.0, "tp in [0,1]")
    ok(len(r["probability"].split(".")[1]) == 2, "tp 2 dp")
    TP[(r["metric"], r["event"], r["horizon"])] = p
ok(len(TP) == 40, "tp unique keys")
for m in ("cases", "deaths"):
    for h in HL:
        c = TP[(m,"continued_trend",h)]; a = TP[(m,"any_substantial_change",h)]
        pl = TP[(m,"plateau",h)]; pk = TP[(m,"peak_decline",h)]; re_ = TP[(m,"reacceleration",h)]
        ok(abs(c + a - 1.0) < 1e-9, f"tp cont+any=1 {m}{h}")
        ok(abs(a - (pl + pk + re_)) < 1e-9, f"tp any=pl+pk+re {m}{h}")
        ok(abs(c + pl + pk + re_ - 1.0) < 1e-9, f"tp four regimes sum to 1 {m}{h}")
        ok(0.0 < c < 1.0 and 0.0 < a < 1.0, f"tp interior {m}{h}")
        ok(re_ < c, f"tp reacceleration < continued_trend {m}{h}")
for h in HL:
    ok(TP[("deaths","any_substantial_change",h)] <= TP[("cases","any_substantial_change",h)],
       f"death any <= case any at {h}")
ok(all(TP[("cases","continued_trend",HL[i])] >= TP[("cases","continued_trend",HL[i+1])]
       for i in range(3)), "continued_trend decays with horizon (cases)")

# ============================================================== 3. SPILLOVER
rows, hdr = read(f"{OUT}/spread/{FCAST}_full.csv")
ok(hdr == ["forecast_date","anchor_date","days_from_anchor","source_countries",
           "neighbour_country","event","horizon","horizon_date","probability"], "spread header")
ok(len(rows) == 80, f"spread rows = {len(rows)}")
SP = {}
for r in rows:
    ok(r["forecast_date"] == str(FCAST) and r["anchor_date"] == str(ANCHOR), "spread frame")
    ok(r["source_countries"] == "DRC", "spread source_countries")
    k = HL.index(r["horizon"])
    ok(int(r["days_from_anchor"]) == DFA[k] and r["horizon_date"] == str(HZ[k]), "spread horizon cols")
    ok(len(r["probability"].split(".")[1]) == 3, "spread 3 dp")
    p = float(r["probability"])
    ok(0.0 <= p <= 1.0, "spread in [0,1]")
    SP[(r["neighbour_country"], r["event"], r["horizon"])] = p
ok(sorted({r["neighbour_country"] for r in rows}) == sorted(NEIGH + ["ANY_NEIGHBOUR"]),
   "spread neighbour set")
ok(len(SP) == 80, "spread unique keys")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = [SP[(n, ev, h)] for h in HL]
        ok(all(v[i] <= v[i + 1] for i in range(3)), f"spread non-decreasing {n} {ev} {v}")
        ok(all(x > 0 for x in v), f"spread strictly positive {n} {ev}")
    for h in HL:
        ok(SP[(n,"local_transmission",h)] <= SP[(n,"imported_case",h)], f"local<=imported {n} {h}")
for ev in ("imported_case", "local_transmission"):
    for h in HL:
        ps = [SP[(n, ev, h)] for n in NEIGH]
        A = SP[("ANY_NEIGHBOUR", ev, h)]
        ok(max(ps) <= A + 1e-12, f"ANY >= max p_i {ev} {h}")
        ok(A <= min(1.0, sum(ps)) + 1e-12, f"ANY <= sum p_i {ev} {h}")
        ind = 1.0
        for p in ps:
            ind *= (1.0 - p)
        ok(abs(A - (1.0 - ind)) < 0.0015, f"ANY reproducible from published 3dp {ev} {h}")

# ============================================================== 4. UNDERREPORTING
rows, hdr = read(f"{OUT}/underreporting/{FCAST}_full.csv")
ok(hdr == ["forecast_date","anchor_date","country","metric","quantity"] + QN, "ur header")
ok("horizon" not in hdr and "days_from_anchor" not in hdr, "ur has no horizon columns")
ok(len(rows) == 6, f"ur rows = {len(rows)}")
UR = {}
for r in rows:
    ok(r["forecast_date"] == str(FCAST) and r["anchor_date"] == str(ANCHOR), "ur frame")
    ok(r["country"] == "DRC", "ur country")
    v = [float(r[q]) for q in QN]
    ok(all(v[i] <= v[i + 1] for i in range(18)), f"ur ascending {r['metric']} {r['quantity']}")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    for q in QN:
        ok(len(r[q].split(".")[1]) == dp, f"ur dp {r['quantity']}")
    UR[(r["metric"], r["quantity"])] = v
ok(len(UR) == 6, "ur unique keys")
for m in ("cases", "deaths"):
    rr = UR[(m, "reporting_rate")]; ur = UR[(m, "underreporting_rate")]; uf = UR[(m, "underreporting_factor")]
    ok(all(0.0 < x < 1.0 for x in rr), "ur rate strictly in (0,1)")
    for i in range(19):
        ok(abs(ur[i] - (1.0 - rr[18 - i])) <= 0.0011, f"ur 1-rate transform {m} {QN[i]}")
        # the factor is 1/r at full precision then rounded to 2 dp; allow exactly that gap
        r_ = rr[18 - i]
        gap = 0.0005 / (r_ * r_) + 0.005 + 1e-9
        ok(abs(uf[i] - 1.0 / r_) <= gap, f"ur 1/rate transform {m} {QN[i]}")
ok(UR[("cases","reporting_rate")][9] < UR[("deaths","reporting_rate")][9],
   "case reporting rate below death reporting rate")
CFR_TRUE = (DD0 / C0) * UR[("cases","reporting_rate")][9] / UR[("deaths","reporting_rate")][9]
ok(CFR_BAND[0] <= CFR_TRUE <= CFR_BAND[1], f"implied true CFR {CFR_TRUE:.4f} in band")

# ============================================================== 5. LATE REPORTING
rows, hdr = read(f"{OUT}/future_underreporting/{FCAST}_full.csv")
ok(hdr == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
           "horizon","horizon_week_ending"] + QN, "lr header")
ok(len(rows) == 18, f"lr rows = {len(rows)}")
LR = {}
for r in rows:
    ok(r["forecast_date"] == str(FCAST) and r["anchor_date"] == str(ANCHOR), "lr frame")
    ok(r["current_week_ending"] == str(CWE), "lr current_week_ending")
    ok(r["country"] == "DRC", "lr country")
    v = [float(r[q]) for q in QN]
    ok(all(0.0 <= x <= 1.0 for x in v), "lr fractions in [0,1]")
    ok(all(v[i] <= v[i + 1] for i in range(18)), f"lr ascending {r['metric']}{r['quantity']}{r['horizon']}")
    for q in QN:
        ok(len(r[q].split(".")[1]) == 3, "lr 3 dp")
    if r["quantity"] == "unreported_this_week":
        ok(r["horizon"] == "0" and r["horizon_week_ending"] == str(CWE), "lr horizon 0 row")
    else:
        k = HL.index(r["horizon"])
        ok(r["horizon_week_ending"] == str(HZ[k]), "lr horizon_week_ending")
    LR[(r["metric"], r["quantity"], r["horizon"])] = v
ok(len(LR) == 18, "lr unique keys")
for m in ("cases", "deaths"):
    u0 = LR[(m, "unreported_this_week", "0")]
    for i in range(19):
        ok(LR[(m,"still_unreported_fraction","+1")][i] <= u0[i] + 1e-12,
           f"lr still_+1 <= u0 at {QN[i]} ({m})")
        for k in range(3):
            ok(LR[(m,"still_unreported_fraction",HL[k+1])][i]
               <= LR[(m,"still_unreported_fraction",HL[k])][i] + 1e-12,
               f"lr still non-increasing at {QN[i]} {m} {HL[k]}->{HL[k+1]}")
    ident = sum(LR[(m,"late_report_fraction",h)][9] for h in HL) \
            + LR[(m,"still_unreported_fraction","+4")][9]
    ok(abs(ident - u0[9]) < 0.02, f"lr median identity {m}: {ident:.3f} vs {u0[9]:.3f}")
    # partition with 3.4: still_+4 strictly below the never-reported share
    never = 1.0 - UR[(m, "reporting_rate")][9]
    ok(LR[(m,"still_unreported_fraction","+4")][9] < never,
       f"lr still_+4 below never-reported share ({m})")
    # implied share of the cohort's TRUE counts reported by +k rises and stays under the ceiling
    rate = UR[(m, "reporting_rate")][9]
    imp = [rate * (1.0 - LR[(m,"still_unreported_fraction",h)][9]) for h in HL]
    ok(all(imp[i] < imp[i + 1] for i in range(3)), f"lr implied share rises ({m}) {imp}")
    ok(all(x < rate for x in imp), f"lr implied share below the ever-reported ceiling ({m})")

# ============================================================== 6. CROSS-DELIVERABLE
for path in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    rs, _ = read(f"{OUT}/{path}/{FCAST}_full.csv")
    ok(all(r["forecast_date"] == str(FCAST) for r in rs), f"{path} forecast_date identical")
    ok(all(r["anchor_date"] == str(ANCHOR) for r in rs), f"{path} anchor_date identical")
triples = set()
for path in ("numbers", "turning_points", "spread"):
    rs, _ = read(f"{OUT}/{path}/{FCAST}_full.csv")
    for r in rs:
        triples.add((r["horizon"], r["days_from_anchor"], r["horizon_date"]))
ok(triples == {("+1","8","2026-10-18"), ("+2","15","2026-10-25"),
               ("+3","22","2026-11-01"), ("+4","29","2026-11-08")},
   f"identical (horizon, days_from_anchor, horizon_date) triples: {sorted(triples)}")

print(f"ALL {N} ASSERTIONS PASS")
print(f"  anchor {ANCHOR} = {C0} cases / {DD0} deaths")
print(f"  horizons {[str(h) for h in HZ]}  days_from_anchor {DFA}  current_week_ending {CWE}")
print(f"  implied true CFR {CFR_TRUE:.4f} (band {CFR_BAND})")
print(f"  cumulative 90% widths (cases) {wc}; relative new-case 90% widths "
      + " ".join(f"{100*x:.1f}%" for x in rel))
