#!/usr/bin/env python3
"""
Self-check for the combined (all-target) BDBV forecast set, run date 2026-09-22.

Re-derives the shared frame from the repository, then asserts every structural,
interval-ordering and cross-deliverable coherence property required of the five
CSVs.  Prints the number of assertions executed.  Writes nothing.
"""
import csv, json, math, datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FD, AD = "2026-09-22", "2026-09-19"
CWE = "2026-09-20"
D = lambda s: dt.date.fromisoformat(s)
N = 0


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        raise AssertionError(msg)


# ------------------------------------------------- 1. frame from the repository
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))
ck(max(cases) == D("2026-09-18"), "CSV last date moved")
ck(cases[D("2026-09-18")] == 7614 and deaths[D("2026-09-18")] == 3676, "CSV 09-18 anchor")

# INSP situation reports n 122-128 (spread_summary.json), reporting days 13-19 Sep:
# (new national cases, community post-mortem-swab deaths, intra-CTE deaths, Ituri,
#  North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
WK = {"2026-09-13": (58, 23, 12, 44, 12, 2, 0, 0, 0),
      "2026-09-14": (87, 26,  9, 57, 21, 9, 0, 0, 0),
      "2026-09-15": (59, 16, 16, 35, 21, 0, 1, 2, 0),
      "2026-09-16": (71, 18, 10, 41, 27, 2, 1, 0, 0),
      "2026-09-17": (66, 16, 18, 37, 20, 4, 5, 0, 0),
      "2026-09-18": (73, 25, 12, 46, 18, 6, 3, 0, 0),
      "2026-09-19": (58, 13, 10, 38, 14, 5, 1, 0, 0)}
for ds, t in WK.items():
    d = D(ds)
    ck(sum(x for x in t[3:]) == t[0], f"provincial sum != national on {ds}")
    if d in cases:
        ck(cases[d] - cases[d - dt.timedelta(days=1)] == t[0], f"case delta {ds}")
        ck(deaths[d] - deaths[d - dt.timedelta(days=1)] == t[1] + t[2], f"death delta {ds}")
WC = sum(t[0] for t in WK.values())
WD = sum(t[1] + t[2] for t in WK.values())
ck(WC == 472 and WD == 224, "13-19 Sep weekly totals")
ck(cases[D("2026-09-12")] + WC == 7672, "anchor cases chain")
ck(deaths[D("2026-09-12")] + WD == 3699, "anchor deaths chain")
ANC_C, ANC_D = 7672, 3699
ck(D(AD).weekday() == 5, "anchor is a Saturday")
ck(D(FD).weekday() == 1, "forecast_date is a Tuesday")

# horizons = the four Sunday week-endings on/after forecast_date
hh, HOR = D(FD), []
while len(HOR) < 4:
    if hh.weekday() == 6:
        HOR.append(hh)
    hh += dt.timedelta(days=1)
ck([str(x) for x in HOR] == ["2026-09-27", "2026-10-04", "2026-10-11", "2026-10-18"], "horizons")
DFA = [(x - D(AD)).days for x in HOR]
ck(DFA == [8, 15, 22, 29], "days_from_anchor")
cwe = D(AD)
while cwe.weekday() != 6:
    cwe += dt.timedelta(days=1)
ck(str(cwe) == CWE, "current_week_ending")
ck(7 - (cwe - D(AD)).days == 6, "6 of 7 days of the cohort week in hand")

# provincial cumulative at the anchor, carried from the 2026-09-12 split (verified in
# the 2026-09-15 run against INSP n 121) plus this week's provincial dailies
PROV_0912 = dict(Ituri=5615, NorthKivu=1269, HautUele=279, Tshopo=28, SouthKivu=3,
                 BasUele=5, SudUbangi=1)
ck(sum(PROV_0912.values()) == 7200, "09-12 provincial sum")
add = [sum(t[3 + j] for t in WK.values()) for j in range(6)]
ck(add == [298, 133, 28, 11, 2, 0], "provincial weekly adds")
prov = dict(PROV_0912)
for j, k in enumerate(["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]):
    prov[k] += add[j]
ck(sum(prov.values()) == ANC_C, "provincial sum reproduces the anchor")


def read(target):
    with open(f"{REPO}/forecasts/all/{target}/{FD}_full.csv") as fh:
        rr = list(csv.reader(fh))
    return rr[0], rr[1:]


# ------------------------------------------------------------------ 2. NUMBERS
hdr, rows = read("numbers")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
           "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"], "numbers header")
ck(len(rows) == 32, "numbers row count")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 16, f"numbers 16 rows for {c}")
NUM = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "numbers frame columns")
    h = int(r[6][1:]) - 1
    ck(int(r[2]) == DFA[h] and r[7] == str(HOR[h]), "numbers horizon triple")
    v = [int(x) for x in r[8:]]
    med, lo50, hi50, lo90, hi90 = v
    ck(lo90 <= lo50 <= med <= hi50 <= hi90, f"numbers interval order {r[3]} {r[4]} {r[5]} {r[6]}")
    ck(all(x >= 0 for x in v), "numbers non-negative")
    NUM[(r[3], r[4], r[5], r[6])] = v
    if r[5] == "cumulative":
        floor = {("DRC", "cases"): ANC_C, ("DRC", "deaths"): ANC_D,
                 ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}[(r[3], r[4])]
        ck(min(v) >= floor, f"cumulative below anchor {r[3]} {r[4]} {r[6]}")
    if med == 0:
        ck(hi90 >= 1, "a ~0 median must not have a zero upper bound")

for ctry, c0, d0 in (("DRC", ANC_C, ANC_D), ("Uganda", 20, 2)):
    cc, cd = c0, d0
    for k in range(4):
        h = f"+{k+1}"
        cc += NUM[(ctry, "cases", "new", h)][0]
        cd += NUM[(ctry, "deaths", "new", h)][0]
        ck(NUM[(ctry, "cases", "cumulative", h)][0] == cc, f"{ctry} cumulative = anchor + sum new (cases)")
        ck(NUM[(ctry, "deaths", "cumulative", h)][0] == cd, f"{ctry} cumulative = anchor + sum new (deaths)")

wprev = 0
for k in range(4):
    h = f"+{k+1}"
    v = NUM[("DRC", "cases", "cumulative", h)]
    w = v[4] - v[3]
    ck(w > wprev, "DRC cumulative-case 90% width must widen with horizon")
    wprev = w
    cum = NUM[("DRC", "deaths", "cumulative", h)][0] / NUM[("DRC", "cases", "cumulative", h)][0]
    mar = NUM[("DRC", "deaths", "new", h)][0] / NUM[("DRC", "cases", "new", h)][0]
    ck(0.330 <= cum <= 0.548, f"cumulative CFR out of the BDBV band at {h}: {cum:.4f}")
    ck(0.330 <= mar <= 0.548, f"marginal CFR out of the BDBV band at {h}: {mar:.4f}")

# the median per-day path must fall (this run's median DECLINES) and stay below the anchor rate
perday = [NUM[("DRC", "cases", "new", f"+{k+1}")][0] / (DFA[k] - (DFA[k - 1] if k else 0))
          for k in range(4)]
ck(all(perday[i] > perday[i + 1] for i in range(3)), "median per-day case path must be falling")
ck(perday[0] < ANC_C and perday[0] < 472 / 7.0, "median +1 per-day below the anchor rate")

# ---------------------------------------------------------- 3. TURNING POINTS
hdr, rows = read("turning_points")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
           "horizon", "horizon_date", "probability"], "turning_points header")
ck(len(rows) == 80, "turning_points row count")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 40, f"turning_points 40 rows for {c}")
TP = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "tp frame columns")
    h = int(r[6][1:]) - 1
    ck(int(r[2]) == DFA[h] and r[7] == str(HOR[h]), "tp horizon triple")
    p = float(r[8])
    ck(len(r[8].split(".")[1]) == 2, "tp probability must be 2 dp")
    ck(0.0 < p < 1.0, f"tp probability must be interior: {r}")
    TP[(r[3], r[4], r[5], r[6])] = p
for ctry in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k in range(4):
            h = f"+{k+1}"
            ct = TP[(ctry, metric, "continued_trend", h)]
            an = TP[(ctry, metric, "any_substantial_change", h)]
            pl = TP[(ctry, metric, "plateau", h)]
            pd_ = TP[(ctry, metric, "peak_decline", h)]
            ra = TP[(ctry, metric, "reacceleration", h)]
            ck(abs(ct + an - 1.0) < 1e-9, f"continued+any != 1 {ctry} {metric} {h}")
            ck(abs(ra + pl + pd_ - an) < 1e-9, f"regimes != any {ctry} {metric} {h}")
            ck(abs(ct + ra + pl + pd_ - 1.0) < 1e-9, f"four regimes != 1 {ctry} {metric} {h}")
        for k in range(4):
            h = f"+{k+1}"
            ck(TP[(ctry, "deaths", "any_substantial_change", h)]
               <= TP[(ctry, "cases", "any_substantial_change", h)] + 1e-9,
               f"death regime change > case regime change {ctry} {h}")

# coherence with a DECLINING median: continued_trend + peak_decline must stay a majority
for k in range(4):
    h = f"+{k+1}"
    ck(TP[("DRC", "cases", "continued_trend", h)] + TP[("DRC", "cases", "peak_decline", h)] > 0.50,
       f"declining median needs continued+peak_decline > 0.5 at {h}")
    ck(TP[("DRC", "cases", "reacceleration", h)] < TP[("DRC", "cases", "continued_trend", h)],
       f"declining median needs reacceleration < continued_trend at {h}")

# --------------------------------------------------------------- 4. SPILLOVER
hdr, rows = read("spread")
ck(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
           "neighbour_country", "event", "horizon", "horizon_date", "probability"], "spread header")
ck(len(rows) == 88, "spread row count")
SP = {}
neigh = set()
for r in rows:
    ck(r[0] == FD and r[1] == AD, "spread frame columns")
    ck(r[3] == "DRC", "source_countries")
    h = int(r[6][1:]) - 1
    ck(int(r[2]) == DFA[h] and r[7] == str(HOR[h]), "spread horizon triple")
    p = float(r[8])
    ck(len(r[8].split(".")[1]) == 3, "spread probability must be 3 dp")
    ck(0.0 < p < 1.0, f"spread probability must be interior: {r}")
    SP[(r[4], r[5], r[6])] = p
    if r[4] != "ANY_NEIGHBOUR":
        neigh.add(r[4])
ck(len(neigh) == 10, "ten neighbours")
ck(neigh == {"Uganda", "South Sudan", "Rwanda", "Central African Republic",
             "Republic of the Congo", "Burundi", "Kenya", "Tanzania", "Zambia", "Angola"},
   "neighbour set")
for n in list(neigh) + ["ANY_NEIGHBOUR"]:
    ck(sum(1 for r in rows if r[4] == n) == 8, f"8 rows for {n}")
    for ev in ("imported_case", "local_transmission"):
        seq = [SP[(n, ev, f"+{k+1}")] for k in range(4)]
        ck(all(seq[i] <= seq[i + 1] + 1e-12 for i in range(3)), f"{n} {ev} not non-decreasing")
    for k in range(4):
        h = f"+{k+1}"
        ck(SP[(n, "local_transmission", h)] <= SP[(n, "imported_case", h)] + 1e-12,
           f"{n} local > imported at {h}")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        h = f"+{k+1}"
        ps = [SP[(n, ev, h)] for n in neigh]
        anyp = SP[("ANY_NEIGHBOUR", ev, h)]
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        ck(max(ps) <= anyp <= min(sum(ps), 0.999) + 1e-12, f"ANY bounds {ev} {h}")
        ck(abs(anyp - (1 - prod)) <= 0.0015 + 1e-12,
           f"ANY != 1-prod(1-p) {ev} {h}: {anyp} vs {1-prod}")

# Uganda's spillover row IS the numbers-deliverable re-importation hazard
UG_H = 0.5 / (90 / 7.0 + 1.0) * (472 / 7.0) / (7672 / 128.0)
for k in range(4):
    h = f"+{k+1}"
    p = 1 - (1 - UG_H) ** (DFA[k] / 7.0)
    ck(abs(SP[("Uganda", "imported_case", h)] - round(p, 3)) < 1e-9,
       f"Uganda spillover != numbers hazard at {h}")
    hi90 = NUM[("Uganda", "cases", "cumulative", h)][4]
    ck(hi90 >= 21, "Uganda 95th percentile must carry at least one re-importation")
    if p >= 0.05 and p * 0.45 >= 0.05:
        ck(hi90 == 22, f"Uganda 95th percentile should carry a 2-case cluster at {h}")

# ---------------------------------------------------------- 5. UNDERREPORTING
hdr, rows = read("underreporting")
ck(hdr == ["forecast_date", "anchor_date", "country", "metric", "quantity",
           "median", "lo50", "hi50", "lo90", "hi90"], "underreporting header")
ck(len(rows) == 12, "underreporting row count")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[2] == c) == 6, f"underreporting 6 rows for {c}")
UR = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "ur frame columns")
    v = [float(x) for x in r[5:]]
    med, lo50, hi50, lo90, hi90 = v
    ck(lo90 <= lo50 <= med <= hi50 <= hi90, f"ur interval order {r}")
    dp = 2 if r[4] == "underreporting_factor" else 3
    for x in r[5:]:
        ck(len(x.split(".")[1]) == dp, f"ur decimal places {r}")
    UR[(r[2], r[3], r[4])] = v
for ctry in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rr = UR[(ctry, metric, "reporting_rate")]
        ur = UR[(ctry, metric, "underreporting_rate")]
        uf = UR[(ctry, metric, "underreporting_factor")]
        ck(all(0.0 < x < 1.0 for x in rr), "reporting_rate in (0,1)")
        ck(max(rr) < 1.0, "no reporting_rate quantile may reach 1.0")
        # transforms carried through the SAME quantiles (reversed for 1-r and 1/r)
        ck(abs(ur[0] - (1 - rr[0])) < 5e-4, "ur median transform")
        ck(abs(ur[1] - (1 - rr[2])) < 5e-4, "ur lo50 transform")
        ck(abs(ur[2] - (1 - rr[1])) < 5e-4, "ur hi50 transform")
        ck(abs(ur[3] - (1 - rr[4])) < 5e-4, "ur lo90 transform")
        ck(abs(ur[4] - (1 - rr[3])) < 5e-4, "ur hi90 transform")
        ck(abs(uf[0] - 1 / rr[0]) < 5e-3, "uf median transform")
        ck(abs(uf[1] - 1 / rr[2]) < 5e-3, "uf lo50 transform")
        ck(abs(uf[2] - 1 / rr[1]) < 5e-3, "uf hi50 transform")
        ck(abs(uf[3] - 1 / rr[4]) < 5e-3, "uf lo90 transform")
        ck(abs(uf[4] - 1 / rr[3]) < 5e-3, "uf hi90 transform")
for metric in ("cases", "deaths"):
    d = UR[("DRC", metric, "reporting_rate")]
    u = UR[("Uganda", metric, "reporting_rate")]
    for i in range(5):
        ck(u[i] <= d[i] + 1e-12, f"Uganda reporting_rate > DRC at quantile {i} ({metric})")
cfr_true = ANC_D / ANC_C * UR[("DRC", "cases", "reporting_rate")][0] / \
    UR[("DRC", "deaths", "reporting_rate")][0]
ck(0.330 <= cfr_true <= 0.548, f"implied true CFR outside the BDBV band: {cfr_true:.4f}")
ck(UR[("DRC", "cases", "reporting_rate")][0] < UR[("DRC", "deaths", "reporting_rate")][0],
   "case ascertainment must be below death ascertainment")

# --------------------------------------------------------- 6. LATE REPORTING
hdr, rows = read("future_underreporting")
ck(hdr == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
           "lo90", "hi90"], "future_underreporting header")
ck(len(rows) == 36, "future_underreporting row count")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 18, f"late-reporting 18 rows for {c}")
FU = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD and r[2] == CWE, "fu frame columns")
    if r[6] == "0":
        ck(r[5] == "unreported_this_week" and r[7] == CWE, "horizon 0 row")
    else:
        k = int(r[6][1:]) - 1
        ck(r[7] == str(HOR[k]), "fu horizon week-ending")
    v = [float(x) for x in r[8:]]
    med, lo50, hi50, lo90, hi90 = v
    ck(lo90 <= lo50 <= med <= hi50 <= hi90, f"fu interval order {r}")
    ck(all(0.0 <= x <= 1.0 for x in v), f"fu fraction out of [0,1] {r}")
    for x in r[8:]:
        ck(len(x.split(".")[1]) == 3, "fu 3 dp")
    FU[(r[3], r[4], r[5], r[6])] = v
QIDX = [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)]   # median, lo50, hi50, lo90, hi90
for ctry in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        u0 = FU[(ctry, metric, "unreported_this_week", "0")]
        late = [FU[(ctry, metric, "late_report_fraction", f"+{k+1}")] for k in range(4)]
        still = [FU[(ctry, metric, "still_unreported_fraction", f"+{k+1}")] for k in range(4)]
        for qi in range(5):
            ck(abs(u0[qi] - (sum(l[qi] for l in late) + still[3][qi])) < 0.0025,
               f"u0 != sum(late)+still+4 {ctry} {metric} q{qi}")
            for k in range(4):
                ck(abs(still[k][qi] - (u0[qi] - sum(late[j][qi] for j in range(k + 1)))) < 0.0025,
                   f"still identity {ctry} {metric} +{k+1} q{qi}")
            ck(all(still[i][qi] >= still[i + 1][qi] - 1e-12 for i in range(3)),
               f"still_unreported not non-increasing {ctry} {metric} q{qi}")
        # late reporting <-> underreporting: still_+4 == the permanent undercount
        ck(abs(still[3][0] - UR[(ctry, metric, "underreporting_rate")][0]) < 0.002,
           f"still_+4 != underreporting_rate {ctry} {metric}")
        ck(u0[0] > still[3][0], f"u0 must exceed the permanent undercount {ctry} {metric}")

# large unreported_this_week -> wide near-term numbers band
u0c = FU[("DRC", "cases", "unreported_this_week", "0")][0]
v1 = NUM[("DRC", "cases", "new", "+1")]
ck(u0c > 0.40 and (v1[4] - v1[3]) / v1[0] > 0.50,
   "a large unreported_this_week requires a wide +1 band")

# numbers <-> underreporting: the band is carried on the cumulative INCREMENT, and the
# wider reporting-rate distribution of this run must show up as a wider relative band.
# 2026-09-15: +1 603/699 = 86.3 %, +4 2064/2728 = 75.7 % of the median increment.
for k, floor in ((0, 1.00), (3, 0.70)):
    h = f"+{k+1}"
    v = NUM[("DRC", "cases", "cumulative", h)]
    inc = v[0] - ANC_C
    ck((v[4] - v[3]) / inc > floor,
       f"+{k+1} 90% width must exceed {floor:.2f} x the median cumulative increment")

# ------------------------------------------------- 7. shared-frame identity
frames = {}
for tgt, icols in (("numbers", (0, 1, 2, 6, 7)), ("turning_points", (0, 1, 2, 6, 7)),
                   ("spread", (0, 1, 2, 6, 7))):
    _h, rr = read(tgt)
    frames[tgt] = sorted({tuple(r[i] for i in icols) for r in rr})
ck(frames["numbers"] == frames["turning_points"] == frames["spread"],
   "shared (forecast_date, anchor_date, days_from_anchor, horizon, horizon_date) differ")
for tgt in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    _h, rr = read(tgt)
    ck(all(r[0] == FD for r in rr), f"{tgt} forecast_date")
    ck(all(r[1] == AD for r in rr), f"{tgt} anchor_date")

print(f"ALL {N} ASSERTIONS PASS")
print(f"  anchor {ANC_C}/{ANC_D} at {AD} (crude CFR {ANC_D/ANC_C:.4f})")
print(f"  horizons {[str(x) for x in HOR]}  days_from_anchor {DFA}")
print(f"  implied true CFR {cfr_true:.4f}  (BDBV band 0.330-0.548)")
