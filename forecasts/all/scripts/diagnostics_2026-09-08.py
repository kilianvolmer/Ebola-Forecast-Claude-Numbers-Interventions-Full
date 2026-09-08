#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-09-08.

Sources (in-repo only for outbreak figures):
  data/processed/DRC_numerical_data_daily.csv          national cumulative confirmed cases/deaths, daily
  data/spread-summaries/spread_summary.json            INSP sitreps n 001-114 verbatim, national + provincial
  data/npi-summaries/npi_summary.json                  national laboratory record: daily provincial throughput/positivity
  data/context-summaries/context_summary.json          contact follow-up, community deaths, occupancy, POE completeness
  data/processed/uganda/*.csv                          Uganda snapshot

External sources are used for METHOD/PARAMETERS ONLY (see reasoning file):
  generation interval 15.3 d (SD 9.3)  WHO Ebola Response Team, NEJM 2014;371:1481
  R = 1/M(-r)                          Wallinga & Lipsitch, Proc R Soc B 2007;274:599
  BDBV CFR band 40 % - 54.8 %          MacNeil EID 2010;16:1969 ; Kratz PLOS ONE 2015;10:e0129333

Prints a full diagnostic report; writes nothing.
"""
import csv, json, math, datetime as dt
from collections import OrderedDict

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)

# ----------------------------------------------------------------------------
# 1. Load the DRC daily cumulative series
# ----------------------------------------------------------------------------
cases, deaths, recov, susp_iso = {}, {}, {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        for col, tgt in (("national_cumulative_confirmed_cases", cases),
                         ("national_cumulative_confirmed_deaths", deaths),
                         ("national_cumulative_recovered_cases", recov),
                         ("national_suspected_cases_in_isolation", susp_iso)):
            if row[col].strip():
                tgt[d] = int(float(row[col]))

# ----------------------------------------------------------------------------
# 2. Sitrep-derived daily national new confirmations / deaths, 2026-08-24..09-05
#    Every value below is quoted from an INSP situation report reproduced
#    verbatim in data/spread-summaries/spread_summary.json (DRC country record).
#    Format: date -> (national new cases, community deaths, intra-CTE deaths,
#                     Ituri new, North Kivu new, Haut-Uele new, Tshopo new,
#                     Bas-Uele new)
# ----------------------------------------------------------------------------
SITREP = OrderedDict([
    # sitreps n 102-108 (anchor week of the previous run) -- carried for the fits
    ("2026-08-24", (72,  None, None, None, None, None, None, 1)),
    ("2026-08-25", (57,  11, 18, None, None, None, None, 0)),
    ("2026-08-26", (81,  None, None, None, None, None, 2, 0)),
    ("2026-08-27", (69,  None, None, None, None, None, 2, 0)),
    ("2026-08-28", (82,  None, None, None, None, None, 0, 0)),
    ("2026-08-29", (96,  41,  8, 61, 28,  7, 0, 0)),
    ("2026-08-30", (59,  19, 20, 44,  8,  6, 0, 1)),
    # sitreps n 109-114 -- the new week
    ("2026-08-31", (86,  43, 14, 49, 32,  5, 0, 0)),
    ("2026-09-01", (64,  25,  7, 39, 20,  4, 1, 0)),
    ("2026-09-02", (92,  24,  9, 60, 25,  5, 2, 0)),
    ("2026-09-03", (94,  17,  6, 60, 25,  9, 0, 0)),
    ("2026-09-04", (86,  30,  9, 53, 31,  2, 0, 0)),
    ("2026-09-05", (82,  32,  9, 49, 31,  2, 0, 0)),
])

# Provincial cumulatives at the two week boundaries (sitreps n 108 and n 114)
PROV_0830 = dict(Ituri=5016, NorthKivu=836, HautUele=222, Tshopo=19, SouthKivu=3, BasUele=4)
PROV_0905 = dict(Ituri=5326, NorthKivu=1000, HautUele=249, Tshopo=22, SouthKivu=3, BasUele=4)
PROVD_0830 = dict(Ituri=2274, NorthKivu=566, HautUele=97, Tshopo=8, SouthKivu=1, BasUele=3)
PROVD_0905 = dict(Ituri=2398, NorthKivu=659, HautUele=105, Tshopo=9, SouthKivu=1, BasUele=3)

# Daily laboratory throughput / positives, 2026-08-25..09-05, from the national
# laboratory record of npi_summary.json (INSP daily tables).
# date -> {province: (positives, samples)}
LAB = OrderedDict([
    ("2026-08-25", dict(Ituri=(34, 231), NorthKivu=(18, 178), HautUele=(5, 18), BasUele=(0, 3))),
    ("2026-08-26", dict(Ituri=(52, 152), NorthKivu=(22, 185), HautUele=(5, 21), Tshopo=(2, 12), BasUele=(0, 2))),
    ("2026-08-27", dict(Ituri=(43, 292), NorthKivu=(13, 185), HautUele=(11, 11), Tshopo=(2, 8), BasUele=(0, 2))),
    ("2026-08-28", dict(Ituri=(66, 358), NorthKivu=(12, 185), HautUele=(4, 23), Tshopo=(0, 1), BasUele=(0, 2))),
    ("2026-08-29", dict(Ituri=(61, 342), NorthKivu=(28, 157), HautUele=(7, 31), Tshopo=(0, 6), BasUele=(0, 1))),
    ("2026-08-30", dict(Ituri=(44, 311), NorthKivu=(8, 199), HautUele=(6, 17), Tshopo=(0, 2), BasUele=(1, 1))),
    ("2026-08-31", dict(Ituri=(49, 255), NorthKivu=(32, 224), HautUele=(5, 18), Tshopo=(0, 4), BasUele=(0, 5))),
    ("2026-09-01", dict(Ituri=(39, 347), NorthKivu=(20, 110), HautUele=(4, 26), BasUele=(0, 1))),
    ("2026-09-02", dict(Ituri=(60, 267), NorthKivu=(25, 110), HautUele=(5, 21), Tshopo=(2, 6), BasUele=(0, 4))),
    ("2026-09-03", dict(Ituri=(60, 287), NorthKivu=(25, 176), HautUele=(9, 37), Tshopo=(0, 6), BasUele=(0, 8))),
    ("2026-09-04", dict(Ituri=(53, 341), NorthKivu=(31, 189), HautUele=(2, 37), Tshopo=(0, 3), BasUele=(0, 5))),
    ("2026-09-05", dict(Ituri=(49, 292), NorthKivu=(31, 96), HautUele=(2, 8), Tshopo=(0, 5), BasUele=(0, 3))),
])

# Documented retrospective / harmonisation components to strip from the fits
# (all quoted in-repo; see reasoning file section 2.1)
RETRO = {  # date -> (cases, deaths)
    "2026-07-22": (272, 174), "2026-07-27": (0, 11), "2026-07-30": (0, 7),
    "2026-08-02": (5, 13), "2026-08-04": (0, -2), "2026-08-15": (1, 0),
    "2026-08-19": (1, 0), "2026-08-22": (1, 0),
}

ANCHOR = D("2026-09-05")
FCAST = D("2026-09-08")

print("=" * 78)
print("SHARED FRAME")
print("=" * 78)
print(f"forecast_date  {FCAST}  ({FCAST.strftime('%A')})")
print(f"anchor_date    {ANCHOR}  ({ANCHOR.strftime('%A')})")
print(f"DRC anchor     cases={cases[ANCHOR]}  deaths={deaths[ANCHOR]} "
      f" crude CFR={deaths[ANCHOR]/cases[ANCHOR]:.4%}")
print(f"provincial sum cases={sum(PROV_0905.values())}  deaths={sum(PROVD_0905.values())}")
assert sum(PROV_0905.values()) == cases[ANCHOR]
assert sum(PROVD_0905.values()) == deaths[ANCHOR]
print("  -> provincial sums reproduce the anchor EXACTLY for both metrics")

# horizons: next four Sunday week-endings on/after forecast_date
h, hor = FCAST, []
while len(hor) < 4:
    if h.weekday() == 6:
        hor.append(h)
    h += dt.timedelta(days=1)
print("horizons:", [(f"+{i+1}", str(x), (x - ANCHOR).days) for i, x in enumerate(hor)])
cwe = ANCHOR
while cwe.weekday() != 6:
    cwe += dt.timedelta(days=1)
print(f"current_week_ending {cwe} ({cwe.strftime('%A')}); "
      f"days of that cohort week in hand = {(ANCHOR - (cwe - dt.timedelta(days=6))).days + 1}/7")

# ----------------------------------------------------------------------------
# 3. Sitrep chain verification
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("SITREP CHAIN VERIFICATION (CSV tail vs INSP daily new confirmations)")
print("=" * 78)
bad = 0
for ds, tup in SITREP.items():
    d = D(ds)
    prev = d - dt.timedelta(days=1)
    if d in cases and prev in cases:
        delta = cases[d] - cases[prev]
        flag = "OK " if delta == tup[0] else "MISMATCH"
        if delta != tup[0]:
            bad += 1
        print(f"  {ds}  CSV delta={delta:4d}  sitrep new={tup[0]:4d}  {flag}")
print(f"  mismatches: {bad}  ->  NO DATA REPAIRS REQUIRED THIS RUN"
      if bad == 0 else f"  mismatches: {bad}")

# death chain for the new week
print("  death chain 08-31..09-05:")
for ds, tup in list(SITREP.items())[-6:]:
    d = D(ds); prev = d - dt.timedelta(days=1)
    delta = deaths[d] - deaths[prev]
    tot = (tup[1] or 0) + (tup[2] or 0)
    print(f"    {ds}  CSV delta={delta:3d}  community={tup[1]:3d} + intraCTE={tup[2]:3d} = {tot:3d}"
          f"  {'OK' if delta == tot else 'MISMATCH'}")

# ----------------------------------------------------------------------------
# 4. Weekly reported / organic series (week ending Sunday)
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("WEEKLY SERIES  (week ending Sunday; organic = reported minus documented retro)")
print("=" * 78)
weeks = [D(x) for x in ("2026-07-05", "2026-07-12", "2026-07-19", "2026-07-26",
                        "2026-08-02", "2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30")]
rows = []
for i in range(1, len(weeks)):
    a, b = weeks[i - 1], weeks[i]
    nc, nd = cases[b] - cases[a], deaths[b] - deaths[a]
    rc = sum(v[0] for k, v in RETRO.items() if a < D(k) <= b)
    rd = sum(v[1] for k, v in RETRO.items() if a < D(k) <= b)
    rows.append((str(b), 7, nc, nd, nc - rc, nd - rd))
# the partial current week 08-31..09-05 (6 of 7 days)
nc = cases[ANCHOR] - cases[D("2026-08-30")]
nd = deaths[ANCHOR] - deaths[D("2026-08-30")]
rows.append(("2026-09-06*", 6, nc, nd, nc, nd))
print(f"{'w/e':>12} {'days':>4} {'rep_c':>6} {'rep_d':>6} {'org_c':>6} {'org_d':>6} "
      f"{'c/day':>7} {'d/day':>7} {'d/c':>6}")
for (we, nday, rc_, rd_, oc, od) in rows:
    print(f"{we:>12} {nday:4d} {rc_:6d} {rd_:6d} {oc:6d} {od:6d} "
          f"{oc/nday:7.1f} {od/nday:7.1f} {od/oc:6.3f}")

# ----------------------------------------------------------------------------
# 5. Log-linear growth fits on organic daily incidence, and Rt
# ----------------------------------------------------------------------------
GT_MEAN, GT_SD = 15.3, 9.3          # NEJM 2014 (verified at source)
SHAPE = (GT_MEAN / GT_SD) ** 2       # gamma shape a
RATE = SHAPE / GT_MEAN               # gamma rate b


def Rt(r):
    """Wallinga-Lipsitch R = 1/M(-r); gamma GT => R = (1 + r/b)^a."""
    return (1.0 + r / RATE) ** SHAPE


def daily_series(cum, upto=ANCHOR):
    """Organic daily increments, spreading gaps evenly; retro removed."""
    ds = sorted(k for k in cum if k <= upto)
    out = {}
    for i in range(1, len(ds)):
        a, b = ds[i - 1], ds[i]
        n = (b - a).days
        inc = cum[b] - cum[a]
        for k in range(1, n + 1):
            day = a + dt.timedelta(days=k)
            r = RETRO.get(str(day), (0, 0))
            sub = r[0] if cum is cases else r[1]
            out[day] = inc / n - (sub if k == n else 0)
    return out


def fit(series, days):
    xs, ys = [], []
    for k in range(days):
        d = ANCHOR - dt.timedelta(days=k)
        v = series.get(d)
        if v is not None and v > 0:
            xs.append(-k); ys.append(math.log(v))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resid) / (n - 2)
    return b, math.sqrt(s2 / sxx), n


dc, dd = daily_series(cases), daily_series(deaths)
print()
print("=" * 78)
print("LOG-LINEAR FITS on organic daily incidence  (Rt via R = 1/M(-r), gamma GT 15.3/9.3)")
print("=" * 78)
print(f"gamma shape a = {SHAPE:.4f}, rate b = {RATE:.5f}")
print(f"{'win':>5} {'r_cases':>9} {'se':>7} {'x/wk':>7} {'Rt':>6} | "
      f"{'r_deaths':>9} {'se':>7} {'x/wk':>7} {'Rt':>6}")
for w in (10, 12, 14, 17, 21, 28, 35, 42):
    rc_, sc, nc_ = fit(dc, w)
    rd_, sd, nd_ = fit(dd, w)
    print(f"{w:5d} {rc_:+9.4f} {sc:7.4f} {math.exp(7*rc_):7.3f} {Rt(rc_):6.2f} | "
          f"{rd_:+9.4f} {sd:7.4f} {math.exp(7*rd_):7.3f} {Rt(rd_):6.2f}")

# ----------------------------------------------------------------------------
# 6. Component read: Ituri vs extension
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("COMPONENT READ  (Ituri vs extension = NK + Haut-Uele + Tshopo + Bas-Uele)")
print("=" * 78)
# from prior-run diagnostics (same sitrep source), Ituri/extension daily rates
hist = [("w/e 2026-08-16", 7, 70.9, 20.7), ("w/e 2026-08-23", 7, 56.9, 23.3),
        ("w/e 2026-08-30", 7, 51.6, 22.1)]
it_now = (PROV_0905["Ituri"] - PROV_0830["Ituri"]) / 6
ex_now = ((PROV_0905["NorthKivu"] - PROV_0830["NorthKivu"]) +
          (PROV_0905["HautUele"] - PROV_0830["HautUele"]) +
          (PROV_0905["Tshopo"] - PROV_0830["Tshopo"]) +
          (PROV_0905["BasUele"] - PROV_0830["BasUele"])) / 6
for lab, nday, i_, e_ in hist:
    print(f"  {lab:>16}  Ituri {i_:6.1f}/d   extension {e_:6.1f}/d   nat {i_+e_:6.1f}/d")
print(f"  {'31 Aug-5 Sep (6d)':>16}  Ituri {it_now:6.1f}/d   extension {ex_now:6.1f}/d "
      f"  nat {it_now+ex_now:6.1f}/d")
nk = (PROV_0905["NorthKivu"] - PROV_0830["NorthKivu"]) / 6
hu = (PROV_0905["HautUele"] - PROV_0830["HautUele"]) / 6
ts = (PROV_0905["Tshopo"] - PROV_0830["Tshopo"]) / 6
print(f"      of which North Kivu {nk:5.2f}/d (prev 15.4)   Haut-Uele {hu:5.2f}/d (prev 5.9)"
      f"   Tshopo {ts:5.2f}/d")
print()
print("  component growth rates (midpoint spacing: anchor week mid 27 Aug, "
      "current window mid 2 Sep = 6 d; w/e 08-23 mid 20 Aug = 13 d)")
for nm, now, w1, w2 in (("Ituri", it_now, 51.6, 56.9), ("extension", ex_now, 22.4, 23.3),
                        ("North Kivu", nk, 15.4, 17.3), ("national", it_now + ex_now, 74.0, 80.1)):
    r6 = math.log(now / w1) / 6
    r13 = math.log(now / w2) / 13
    print(f"    {nm:<11} r(6d)={r6:+.4f} (x{math.exp(7*r6):.3f}/wk, Rt {Rt(r6):.2f})   "
          f"r(13d)={r13:+.4f} (x{math.exp(7*r13):.3f}/wk, Rt {Rt(r13):.2f})")

# ----------------------------------------------------------------------------
# 7. Laboratory read: throughput vs positivity, by province, week over week
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("LABORATORY READ  (does the notification move survive a throughput control?)")
print("=" * 78)
W1 = [k for k in LAB if "2026-08-25" <= k <= "2026-08-30"]
W2 = [k for k in LAB if "2026-08-31" <= k <= "2026-09-05"]
for prov in ("Ituri", "NorthKivu", "HautUele"):
    for lab, W in (("25-30 Aug", W1), ("31 Aug-5 Sep", W2)):
        pos = sum(LAB[k][prov][0] for k in W if prov in LAB[k])
        smp = sum(LAB[k][prov][1] for k in W if prov in LAB[k])
        nd = sum(1 for k in W if prov in LAB[k])
        print(f"  {prov:<10} {lab:<13} {smp/nd:7.1f} samples/d  {pos/nd:6.1f} pos/d  "
              f"positivity {pos/smp:6.2%}   (days reported {nd})")
    print()
for lab, W in (("25-30 Aug", W1), ("31 Aug-5 Sep", W2)):
    pos = sum(v[0] for k in W for v in LAB[k].values())
    smp = sum(v[1] for k in W for v in LAB[k].values())
    print(f"  NATIONAL   {lab:<13} {smp/len(W):7.1f} samples/d  {pos/len(W):6.1f} pos/d  "
          f"positivity {pos/smp:6.2%}")

# ----------------------------------------------------------------------------
# 8. Community-death share, CFR path
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("DEATH COMPOSITION AND CFR")
print("=" * 78)
com = sum(SITREP[k][1] for k in SITREP if k >= "2026-08-31")
cte = sum(SITREP[k][2] for k in SITREP if k >= "2026-08-31")
print(f"  31 Aug-5 Sep: community-swab deaths {com}, intra-CTE {cte}, total {com+cte}; "
      f"community share {com/(com+cte):.3%}   (prior week 171/270 = 63.3%)")
print(f"  organic marginal death/case ratio, current window: "
      f"{(deaths[ANCHOR]-deaths[D('2026-08-30')])/(cases[ANCHOR]-cases[D('2026-08-30')]):.3f}")
for d in ("2026-08-23", "2026-08-30", "2026-09-05"):
    dd_ = D(d)
    print(f"  cumulative CFR at {d}: {deaths[dd_]/cases[dd_]:.4%}")
print("  provincial CFR at anchor:", {k: f"{PROVD_0905[k]/PROV_0905[k]:.1%}" for k in PROV_0905})
# marginal provincial death/case over the window
print("  marginal death/case 31 Aug-5 Sep by province:")
for k in ("Ituri", "NorthKivu", "HautUele"):
    dc_ = PROV_0905[k] - PROV_0830[k]
    dd_ = PROVD_0905[k] - PROVD_0830[k]
    print(f"    {k:<10} {dd_:3d}/{dc_:3d} = {dd_/dc_:.3f}")

# ----------------------------------------------------------------------------
# 9. Baselines the medRxiv rolling-origin evaluation favours
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("MEDRXIV 'RECENT-SEVEN-INCREMENT' BASELINE (best point forecast for cases)")
print("=" * 78)
b7c = (cases[ANCHOR] - cases[ANCHOR - dt.timedelta(days=7)]) / 7
b7d = (deaths[ANCHOR] - deaths[ANCHOR - dt.timedelta(days=7)]) / 7
print(f"  last 7 daily increments: cases {b7c:.2f}/day, deaths {b7d:.2f}/day")
print(f"  last 6 days (organic, no harmonisation): cases "
      f"{(cases[ANCHOR]-cases[D('2026-08-30')])/6:.2f}/day, "
      f"deaths {(deaths[ANCHOR]-deaths[D('2026-08-30')])/6:.2f}/day")
for lab, rate in (("flat 7-increment baseline", b7c), ("flat 6-day organic", 84.0)):
    for k, hd in enumerate(hor):
        nd_ = (hd - ANCHOR).days
        print(f"    {lab:<26} +{k+1} {hd}  cum cases = {cases[ANCHOR] + rate*nd_:8.0f}")

# ----------------------------------------------------------------------------
# 10. Uganda
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("UGANDA")
print("=" * 78)
ug = list(csv.DictReader(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv")))
print(f"  last row {ug[-1]}; cumulative confirmed {ug[-1]['cumulative_confirmed_cases']}")
nv = list(csv.DictReader(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_numerical_values.csv")))
print(f"  snapshot {nv[-1]['date']}: cases {nv[-1]['cumulative_confirmed_cases']}, "
      f"deaths {nv[-1]['cumulative_deaths']}, tested {nv[-1]['total_persons_tested']}, "
      f"contacts under follow-up {nv[-1]['active_contacts_under_follow_up']}, "
      f"imported {nv[-1]['imported_cases']}, local {nv[-1]['local_cases']}")
last_ug = D("2026-06-21")
silent_d = (ANCHOR - last_ug).days
print(f"  last Uganda confirmed case {last_ug}; silent days to anchor = {silent_d} "
      f"= {silent_d/7:.1f} weeks")
lap = 0.5 / (silent_d / 7 + 1)
mean_drc = (cases[ANCHOR] - cases[last_ug]) / silent_d
scale = 84.0 / mean_drc
print(f"  Laplace weekly hazard over the silent period = 0.5/{silent_d/7+1:.1f} = {lap:.5f}")
print(f"  DRC mean confirmed/day over that period = {mean_drc:.2f}; current 84.0/day "
      f"=> intensity scale {scale:.3f}")
print(f"  scaled weekly re-importation hazard = {lap*scale:.5f}")
for k, hd in enumerate(hor):
    nd_ = (hd - ANCHOR).days
    p = 1 - (1 - lap * scale) ** (nd_ / 7)
    print(f"    P(>=1 new confirmed case by +{k+1} {hd}, {nd_} d) = {p:.4f}")

# ----------------------------------------------------------------------------
# 11. Neighbour benchmark (Laplace on realised importations)
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("NEIGHBOUR IMPORTATION BENCHMARK (nine neighbours excluding Uganda)")
print("=" * 78)
start = D("2026-05-15")
days = (FCAST - start).days
cw = 9 * days / 7
lam = 0.5 / (cw + 1)
print(f"  0 importations in {days} d = {cw:.1f} country-weeks -> Laplace {lam:.6f}/country-week")
mean_all = cases[ANCHOR] / (ANCHOR - D("2026-05-14")).days
print(f"  outbreak-to-date mean {mean_all:.2f} confirmed/day; current 84.0/day "
      f"-> intensity x{84.0/mean_all:.3f}")
nf_now = (PROV_0905["HautUele"] - PROV_0830["HautUele"] + PROV_0905["BasUele"] - PROV_0830["BasUele"]) / 6
nf_mean = (PROV_0905["HautUele"] + PROV_0905["BasUele"]) / (ANCHOR - D("2026-05-14")).days
print(f"  northern frontier (Haut-Uele + Bas-Uele) now {nf_now:.2f}/d vs to-date mean "
      f"{nf_mean:.2f}/d -> x{nf_now/nf_mean:.2f}")
print(f"  suggested scaled rate {lam*(84.0/mean_all)*2.0:.5f}/country-week; over 36 "
      f"country-weeks expected {lam*(84.0/mean_all)*2.0*36:.4f} -> "
      f"P(any of nine) ~ {1-math.exp(-lam*(84.0/mean_all)*2.0*36):.3f}")

# ----------------------------------------------------------------------------
# 12. Prior-run tracking
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("PRIOR-RUN TRACKING against the observable 2026-09-05 cumulative")
print("=" * 78)
prior = {  # forecast_date -> {horizon_date: (metric, median, lo50, hi50, lo90, hi90)}
}
for fd in ("2026-08-11", "2026-08-18", "2026-08-25", "2026-09-01"):
    with open(f"{REPO}/forecasts/all/numbers/{fd}_full.csv") as fh:
        for row in csv.DictReader(fh):
            if row["country"] == "DRC" and row["type"] == "cumulative":
                prior.setdefault(fd, []).append(row)
for fd, rws in prior.items():
    for row in rws:
        hd = D(row["horizon_date"])
        if hd in (D("2026-09-06"), D("2026-09-13")):
            met = row["metric"]
            obs = cases[ANCHOR] if met == "cases" else deaths[ANCHOR]
            print(f"  {fd} {row['horizon']} {met:<6} target {row['horizon_date']}  "
                  f"median {row['median']:>6}  [50% {row['lo50']}-{row['hi50']}] "
                  f"[90% {row['lo90']}-{row['hi90']}]   observed at 09-05 (1 d short): {obs}")

print()
print("diagnostics complete")
