#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-10-06.
Prints a diagnostic report; writes nothing.

IN-REPO SOURCES (the only source of current-outbreak figures)
  data/processed/DRC_numerical_data_daily.csv      national cumulative confirmed cases/deaths, daily
                                                   (runs to 2026-10-02 -> the anchor of this run)
  data/spread-summaries/spread_summary.json        INSP sitreps n 001-141 + WHO ext sitreps 11-19 +
                                                   Africa CDC briefs; daily national AND provincial
                                                   confirmations, community-vs-intra-CTE death split,
                                                   affected health zones, Alimbongo, Dungu, Sud Ubangi
  data/npi-summaries/npi_summary.json              daily provincial laboratory throughput / positivity
  data/context-summaries/context_summary.json      contact follow-up, alert cascade, POE completeness,
                                                   ring opening, body swabbing, pillar reporting gaps
  data/pharma-summaries/pharma_summary.json        ERVEBO status, CTE construction, stock-outs
  data/processed/uganda/*.csv|json                 Uganda 20 cases / 2 deaths, last case 2026-06-21

EXTERNAL SOURCES -- METHOD / PARAMETERS / EXTERNAL CHECKS ONLY (never current-outbreak figures)
  generation interval gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
  R = 1/M(-r) = (1 + r/b)^a                        Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548         MacNeil EID 2010;16:1969-72; Kratz PLOS ONE 2015
  BDBV 2007 Rt 1.55 pre / 0.50 post, ~15% missed   de Padua & Akhmetzhanov, EID 2026;32(10)
  positivity ascertainment correction  x sqrt(p/p0) Russell et al., BMC Medicine 2020;18:332
  right-truncation nowcasting, non-stationary delay Hoehle & an der Heiden, Biometrics 2014;70:993
  recent-increment baseline, rolling-origin eval    medRxiv 2026 doi 10.64898/2026.07.28.26359159
  importation = P(export) x detection capacity      Gomes et al., PLOS Currents Outbreaks 2014
  EXTERNAL CHECK (fetched 2026-10-06, release dated 2026-10-01, data cutoff 2026-09-27):
    epiforecasts BVDOutbreakSize  https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national
      cumulative infections 30% 16297-19667, 60% 14801-21712, 90% 12196-25514 against
      8116 laboratory-confirmed at the cutoff -> underreporting factor stated 1.5-3.1x
      latest R_t 30% 0.74-0.86, 60% 0.67-0.93, 90% 0.56-1.05;  R0 30% 1.81-2.04
    https://epiforecasts.io/BVDOutbreakSize/stable/forecasts/national
      one-week-ahead to 2026-10-04: 446 confirmed cases (90% 312-615), 238 deaths (90% 177-309),
      667 infections (90% 328-1235), Rt 0.82 (90% 0.55-1.15) on 2026-10-04
  EXTERNAL CHECK (scenario projections, older): CDC MMWR 2026;75(22) mm7522e1, published 2026-06-11,
    data cutoff 2026-05-24, branching-process scenarios by isolation level (20/50/70/95%)
  EXTERNAL SPILLOVER MODEL: Chamla et al., Lancet Infect Dis 2026, doi 10.1016/S1473-3099(26)00320-8,
    cutoff 2026-06-22, 12-week horizon: South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%
"""
import csv, json, math, datetime as dt
from collections import OrderedDict

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------- 1. series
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

# The 2026-09-16 deaths cell, which the 2026-09-29 run had to gap-fill from INSP n 125 (3 605),
# has since been filled upstream in the processed CSV with exactly that value -- verified below.
# The only remaining blank row is 2026-08-05 (both metrics), 58 days before the anchor and outside
# every fit window used here; no gap-fill is applied in this run.
assert deaths[D("2026-09-16")] == 3605 and cases[D("2026-09-16")] == 7475
assert D("2026-08-05") not in cases and D("2026-08-05") not in deaths

CSV_LAST_C, CSV_LAST_D = max(cases), max(deaths)
ANCHOR = max(CSV_LAST_C, CSV_LAST_D)
FCAST = D("2026-10-06")

# ---------------------------------------- 2. sitrep dailies (verbatim, spread_summary.json rec 0)
# (new national cases, community post-mortem-swab deaths, intra-CTE deaths,
#  Ituri, NorthKivu, HautUele, Tshopo, BasUele, SudUbangi)
SITREP = OrderedDict([
    ("2026-08-29", (96, 41,  8, 61, 28, 7, 0, 0, 0)),
    ("2026-08-30", (59, 19, 20, 44,  8, 6, 0, 1, 0)),
    ("2026-08-31", (86, 43, 14, 49, 32, 5, 0, 0, 0)),
    ("2026-09-01", (64, 25,  7, 39, 20, 4, 1, 0, 0)),
    ("2026-09-02", (92, 24,  9, 60, 25, 5, 2, 0, 0)),
    ("2026-09-03", (94, 17,  6, 60, 25, 9, 0, 0, 0)),
    ("2026-09-04", (86, 30,  9, 53, 31, 2, 0, 0, 0)),
    ("2026-09-05", (82, 32,  9, 49, 31, 2, 0, 0, 0)),
    ("2026-09-06", (82, None, None, 39, 39, 4, 0, 0, 0)),
    ("2026-09-07", (71, 31, 10, 41, 27, 3, 0, 0, 0)),
    ("2026-09-08", (86, 19, 24, 55, 27, 2, 2, 0, 0)),
    ("2026-09-09", (99, 29, 10, 47, 46, 6, 0, 0, 0)),
    ("2026-09-10", (80, 31, 18, 30, 43, 6, 0, 0, 1)),
    ("2026-09-11", (91, 32,  7, 33, 50, 6, 1, 1, 0)),
    ("2026-09-12", (87, 28, 10, 44, 37, 3, 3, 0, 0)),
    ("2026-09-13", (58, 23, 12, 44, 12, 2, 0, 0, 0)),
    ("2026-09-14", (87, 26,  9, 57, 21, 9, 0, 0, 0)),
    ("2026-09-15", (59, 16, 16, 35, 21, 0, 1, 2, 0)),
    ("2026-09-16", (71, 18, 10, 41, 27, 2, 1, 0, 0)),
    ("2026-09-17", (66, 16, 18, 37, 20, 4, 5, 0, 0)),
    ("2026-09-18", (73, 25, 12, 46, 18, 6, 3, 0, 0)),
    ("2026-09-19", (58, 13, 10, 38, 14, 5, 1, 0, 0)),
    ("2026-09-20", (61, 22, 11, 34, 23, 4, 0, 0, 0)),
    ("2026-09-21", (40, 14, 13, 19, 13, 5, 3, 0, 0)),
    ("2026-09-22", (47, 13,  7, 35, 11, 0, 0, 0, 1)),
    ("2026-09-23", (70, 11,  9, 31, 31, 6, 1, 1, 0)),
    ("2026-09-24", (56, 23, 11, 35, 17, 3, 0, 1, 0)),
    ("2026-09-25", (43, 10,  9, 31,  9, 3, 0, 0, 0)),
    ("2026-09-26", (78, 34, 15, 57, 17, 3, 0, 1, 0)),
    # ---- THE NEW WEEK: INSP situation reports n 136-141, reporting days 27 Sep - 2 Oct
    ("2026-09-27", (49, 18,  5, 27, 18, 4, 0, 0, 0)),   # n 136
    ("2026-09-28", (55, 17, 13, 36, 12, 5, 2, 0, 0)),   # n 137
    ("2026-09-29", (53, 22,  6, 32, 17, 4, 0, 0, 0)),   # n 138
    ("2026-09-30", (76, 28,  8, 43, 31, 2, 0, 0, 0)),   # n 139
    ("2026-10-01", (76, 19,  5, 49, 23, 3, 1, 0, 0)),   # n 140
    ("2026-10-02", (66, 22, 16, 28, 33, 3, 2, 0, 0)),   # n 141  (Alimbongo, new NK health zone)
])
PROVN = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]

# daily provincial laboratory (positives, samples) -- npi_summary.json record 5, verbatim
LAB = OrderedDict([
    ("2026-09-13", dict(Ituri=(44, 211), NorthKivu=(12, 164), HautUele=(2, 9), Tshopo=(0, 3))),
    ("2026-09-14", dict(Ituri=(57, 203), NorthKivu=(21, 151), HautUele=(9, 45), Tshopo=(0, 5), BasUele=(0, 5))),
    ("2026-09-15", dict(Ituri=(35, 177), NorthKivu=(21, 160), HautUele=(0, 13), Tshopo=(1, 6), BasUele=(2, 6))),
    ("2026-09-16", dict(Ituri=(41, 204), NorthKivu=(27, 217), HautUele=(2, 16), Tshopo=(1, 7), BasUele=(0, 3))),
    ("2026-09-17", dict(Ituri=(37, 165), NorthKivu=(20, 171), HautUele=(4, 21), Tshopo=(5, 17), BasUele=(0, 3))),
    ("2026-09-18", dict(Ituri=(46, 200), NorthKivu=(18, 116), HautUele=(6, 34), Tshopo=(3, 6), BasUele=(0, 4))),
    ("2026-09-19", dict(Ituri=(38, 151), NorthKivu=(14, 116), HautUele=(5, 19), Tshopo=(1, 4), BasUele=(0, 2))),
    ("2026-09-20", dict(Ituri=(34, 116), NorthKivu=(23, 229), HautUele=(4, 13), Tshopo=(0, 7), BasUele=(0, 30))),
    ("2026-09-21", dict(Ituri=(19, 172), NorthKivu=(13, 180), HautUele=(5, 27), Tshopo=(3, 4), BasUele=(0, 1))),
    ("2026-09-22", dict(Ituri=(35, 190), NorthKivu=(11, 130), HautUele=(0, 2), Tshopo=(0, 4), BasUele=(0, 2))),
    ("2026-09-23", dict(Ituri=(31, 257), NorthKivu=(31, 162), HautUele=(6, 26), Tshopo=(1, 4), BasUele=(1, 4))),
    ("2026-09-24", dict(Ituri=(35, 202), NorthKivu=(17, 218), HautUele=(3, 12), Tshopo=(0, 8), BasUele=(1, 5))),
    ("2026-09-25", dict(Ituri=(31, 315), NorthKivu=(9, 135), HautUele=(3, 10), Tshopo=(0, 13), BasUele=(0, 1))),
    ("2026-09-26", dict(Ituri=(57, 212), NorthKivu=(17, 179), HautUele=(3, 9), Tshopo=(0, 7), BasUele=(1, 15))),
    # ---- the new week
    ("2026-09-27", dict(Ituri=(27, 137), NorthKivu=(18, 109), HautUele=(4, 21), Tshopo=(0, 1), BasUele=(0, 2))),
    ("2026-09-28", dict(Ituri=(36, 200), NorthKivu=(12, 140), HautUele=(5, 20), Tshopo=(2, 10), BasUele=(0, 10))),
    ("2026-09-29", dict(Ituri=(32, 175), NorthKivu=(17, 124), HautUele=(4, 21), Tshopo=(0, 6), BasUele=(0, 2))),
    ("2026-09-30", dict(Ituri=(43, 209), NorthKivu=(31, 230), HautUele=(2, 18), Tshopo=(0, 10), BasUele=(0, 7))),
    ("2026-10-01", dict(Ituri=(49, 291), NorthKivu=(23, 142), HautUele=(3, 8), Tshopo=(1, 11))),  # BU 18 pending at Isiro
    ("2026-10-02", dict(Ituri=(28, 171), NorthKivu=(33, 116), HautUele=(3, 20), Tshopo=(2, 9), BasUele=(0, 7))),
])
# national laboratory totals published directly in the sitrep text (samples, positives)
NAT_LAB = {"2026-09-22": (328, 47), "2026-09-23": (453, 70), "2026-09-24": (446, 56),
           "2026-09-25": (474, 43), "2026-09-26": (422, 78), "2026-09-27": (270, 49),
           "2026-09-28": (380, 55), "2026-09-29": (328, 53), "2026-09-30": (474, 76),
           "2026-10-01": (452, 76), "2026-10-02": (323, 66)}

# documented retrospective / harmonisation components stripped from the fits
RETRO = {"2026-07-22": (272, 174), "2026-07-27": (0, 11), "2026-07-30": (0, 7),
         "2026-08-02": (5, 13), "2026-08-04": (0, -2), "2026-08-15": (1, 0),
         "2026-08-19": (1, 0), "2026-08-22": (1, 0)}
# none documented in the 27 September - 2 October week

line = "=" * 82
print(line); print("SHARED FRAME"); print(line)
print(f"forecast_date        {FCAST} ({FCAST.strftime('%A')})")
print(f"CSV last cases date  {CSV_LAST_C} -> {cases[CSV_LAST_C]}")
print(f"CSV last deaths date {CSV_LAST_D} -> {deaths[CSV_LAST_D]}")
print(f"anchor_date          {ANCHOR} ({ANCHOR.strftime('%A')})")
print(f"DRC anchor           cases={cases[ANCHOR]}  deaths={deaths[ANCHOR]}  "
      f"crude CFR={deaths[ANCHOR]/cases[ANCHOR]:.4%}")
print(f"recoveries (last)    {recov[max(recov)]} @ {max(recov)};  in isolation {susp_iso[max(susp_iso)]}")

hh, hor = FCAST, []
while len(hor) < 4:
    hh += dt.timedelta(days=1)
    if hh.weekday() == 6:
        hor.append(hh)
print("horizons:", [(f"+{i+1}", str(x), (x - ANCHOR).days) for i, x in enumerate(hor)])
cwe = FCAST
while cwe.weekday() != 6:
    cwe -= dt.timedelta(days=1)
print(f"current_week_ending  {cwe} ({cwe.strftime('%A')}); cohort week "
      f"{cwe - dt.timedelta(days=6)} .. {cwe}; days of that week in hand {7 - (cwe - ANCHOR).days}/7")
for k, h in enumerate(hor, 1):
    assert h == cwe + dt.timedelta(days=7 * k), (k, h)
print("  horizon_week_ending == horizon_date at every +k   OK")

# -------------------------------------------- 3. reconciliations
print(); print(line); print("RECONCILIATION 1  sitrep daily new cases vs CSV deltas"); print(line)
bad = n1 = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if d in cases and prev in cases:
        n1 += 1
        delta = cases[d] - cases[prev]
        if delta != tup[0]:
            bad += 1; print(f"  {ds}  chain delta {delta:4d}   sitrep {tup[0]:4d}  <<< MISMATCH")
print(f"  days checked {n1}   mismatches: {bad}")
assert bad == 0

print(); print(line); print("RECONCILIATION 2  death route split vs CSV death deltas"); print(line)
bad2 = n2 = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if tup[1] is None or d not in deaths or prev not in deaths: continue
    n2 += 1
    if deaths[d] - deaths[prev] != tup[1] + tup[2]:
        bad2 += 1; print(f"  {ds}  delta {deaths[d]-deaths[prev]:3d} vs {tup[1]}+{tup[2]}  <<<")
print(f"  days checked {n2}   mismatches: {bad2}")
assert bad2 == 0

print(); print(line); print("RECONCILIATION 3  provincial dailies sum to the national daily"); print(line)
bad3 = 0
for ds, tup in SITREP.items():
    if sum(x or 0 for x in tup[3:]) != tup[0]:
        bad3 += 1; print(f"  {ds}  provinces {sum(x or 0 for x in tup[3:])} national {tup[0]}  <<<")
print(f"  days checked {len(SITREP)}   mismatches: {bad3}")
assert bad3 == 0

print(); print(line); print("RECONCILIATION 4  provincial confirmations vs same-day lab positives"); print(line)
bad4 = n4 = 0
for ds in SITREP:
    if ds not in LAB: continue
    tup, lab = SITREP[ds], LAB[ds]
    for j, p in enumerate(PROVN):
        if p == "SudUbangi" and p not in lab: continue
        if p == "BasUele" and p not in lab:
            if (tup[3 + j] or 0) == 0: continue
        rep = tup[3 + j] or 0; pos = lab.get(p, (0, 0))[0]
        n4 += 1
        if rep != pos:
            bad4 += 1; print(f"  {ds} {p:10s} reported {rep:3d} vs lab positives {pos:3d}  <<<")
print(f"  province-days checked {n4}   mismatches: {bad4}")

print(); print(line); print("RECONCILIATION 5  national lab totals in the sitrep text vs provincial table")
print(line)
for ds, (smp, pos) in NAT_LAB.items():
    prov = LAB[ds]; ssum = sum(v[1] for v in prov.values()); psum = sum(v[0] for v in prov.values())
    print(f"  {ds}  text {smp:4d}/{pos:3d} ({pos/smp:6.2%})   table {ssum:4d}/{psum:3d}   "
          f"national new cases {SITREP[ds][0]:3d}")

# --------------------------------------------------- 4. weekly rates
def week_end(d): return d + dt.timedelta(days=(6 - d.weekday()) % 7)
def rng(series, d0, d1): return series[d1] - series[d0 - dt.timedelta(days=1)]

print(); print(line); print("CALENDAR WEEKS (week ending Sunday), organic = retro components removed")
print(line)
weeks = OrderedDict()
for d in sorted(cases):
    prev = d - dt.timedelta(days=1)
    if prev not in cases: continue
    we = week_end(d)
    dc = cases[d] - cases[prev]
    dd = deaths[d] - deaths[prev] if (d in deaths and prev in deaths) else 0
    rc, rd = RETRO.get(str(d), (0, 0))
    a = weeks.setdefault(we, [0, 0, 0, 0, 0])
    a[0] += dc; a[1] += dd; a[2] += dc - rc; a[3] += dd - rd; a[4] += 1
print(f"{'w/e':>12} {'days':>4} {'org c':>6} {'c/day':>7} {'org d':>6} {'d/day':>7} {'d/c':>6}")
for we, a in list(weeks.items())[-11:]:
    print(f"{str(we):>12} {a[4]:4d} {a[2]:6d} {a[2]/a[4]:7.2f} {a[3]:6d} {a[3]/a[4]:7.2f} {a[3]/max(a[2],1):6.3f}")

print(); print(line); print("ROLLING COMPLETE 7-DAY WINDOWS ending at the anchor"); print(line)
ROLL = []
for k in range(5, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * k); s = e - dt.timedelta(days=6)
    ROLL.append((f"{s} .. {e}", s, e))
prev_c = prev_d = None
for lab_, s, e in ROLL:
    nc = rng(cases, s, e); nd = rng(deaths, s, e)
    rc = nc / prev_c if prev_c else float("nan"); rd = nd / prev_d if prev_d else float("nan")
    print(f"  {lab_}  cases {nc:4d} ({nc/7:6.2f}/d)  x{rc:6.3f} r={math.log(rc)/7 if rc==rc else 0:+.5f}   "
          f"deaths {nd:4d} ({nd/7:6.2f}/d)  x{rd:6.3f} r={math.log(rd)/7 if rd==rd else 0:+.5f}   "
          f"mCFR {nd/nc:.4f}")
    prev_c, prev_d = nc, nd
# 14-day on 14-day
for nm, series in (("cases", cases), ("deaths", deaths)):
    a = rng(series, ANCHOR - dt.timedelta(days=13), ANCHOR)
    b = rng(series, ANCHOR - dt.timedelta(days=27), ANCHOR - dt.timedelta(days=14))
    print(f"  14d-on-14d {nm:6s}: {a} vs {b}  x{a/b:.4f}  r={math.log(a/b)/14:+.5f}/day")

# --------------------------------------------------- 5. log-linear fits
def loglin(series, end, n):
    xs, ys = [], []
    for i in range(n):
        d = end - dt.timedelta(days=i); p = d - dt.timedelta(days=1)
        if d not in series or p not in series: return None
        v = series[d] - series[p]
        rc, rd = RETRO.get(str(d), (0, 0))
        v -= rc if series is cases else rd
        if v <= 0: v = 0.5
        xs.append(-i); ys.append(math.log(v))
    m = len(xs); mx = sum(xs)/m; my = sum(ys)/m
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    b = sxy/sxx; a = my - b*mx
    resid = [y - (a + b*x) for x, y in zip(xs, ys)]
    s2 = sum(r*r for r in resid)/(m-2)
    return b, math.sqrt(s2/sxx)

GI_MEAN, GI_SD = 15.3, 9.3
GI_A = (GI_MEAN/GI_SD)**2; GI_B = GI_MEAN/GI_SD**2
def Rt(r):
    v = 1 + r/GI_B
    return v**GI_A if v > 0 else float("nan")

print(); print(line); print("LOG-LINEAR FITS on daily organic incidence, ending at the anchor"); print(line)
print(f"{'win':>5} {'r cases':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6}   {'r deaths':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6}")
for n in (7, 10, 12, 14, 17, 21, 28, 35, 42):
    fc = loglin(cases, ANCHOR, n); fd = loglin(deaths, ANCHOR, n)
    if fc and fd:
        print(f"{n:5d} {fc[0]:+9.5f} {fc[1]:8.5f} {math.exp(7*fc[0]):7.3f} {Rt(fc[0]):6.2f}   "
              f"{fd[0]:+9.5f} {fd[1]:8.5f} {math.exp(7*fd[0]):7.3f} {Rt(fd[0]):6.2f}")

# --------------------------------------------------- 6. components
print(); print(line); print("COMPONENTS: Ituri vs extension, complete 7-day windows"); print(line)
def prov_window(s, e, idx):
    tot = 0
    d = s
    while d <= e:
        tup = SITREP[str(d)]
        tot += (tup[3 + idx] or 0) if idx >= 0 else tup[0]
        d += dt.timedelta(days=1)
    return tot
W = [(ANCHOR - dt.timedelta(days=7*k+6), ANCHOR - dt.timedelta(days=7*k)) for k in (2, 1, 0)]
rows = {}
for j, p in enumerate(PROVN):
    rows[p] = [prov_window(s, e, j) for s, e in W]
rows["national"] = [prov_window(s, e, -1) for s, e in W]
rows["Ituri"] = rows["Ituri"]
rows["extension"] = [rows["national"][i] - rows["Ituri"][i] for i in range(3)]
hdr = "  ".join(f"{s}..{e}" for s, e in W)
print(f"{'component':>12}  {hdr}   r7       r14      x/wk7   Rt7")
for p in ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi", "extension", "national"]:
    a, b, c = rows[p]
    r7 = math.log(max(c, 0.5)/max(b, 0.5))/7
    r14 = math.log(max(c, 0.5)/max(a, 0.5))/14
    print(f"{p:>12}  {a:8d} {b:12d} {c:12d}   {r7:+8.5f} {r14:+8.5f} {math.exp(7*r7):7.3f} {Rt(r7):6.2f}")
lam_I = rows["Ituri"][2]/7; lam_E = rows["extension"][2]/7
for tag, w in (("7d", 0), ("14d", 1)):
    rI = math.log(rows["Ituri"][2]/rows["Ituri"][1])/7 if w == 0 else math.log(rows["Ituri"][2]/rows["Ituri"][0])/14
    rE = math.log(rows["extension"][2]/rows["extension"][1])/7 if w == 0 else math.log(rows["extension"][2]/rows["extension"][0])/14
    print(f"  incidence-weighted blend ({tag}): {(lam_I*rI + lam_E*rE)/(lam_I+lam_E):+.5f}/day")

# --------------------------------------------------- 7. laboratory control
print(); print(line); print("LABORATORY CONTROL (Russell 2020: adjusted = reported x sqrt(positivity ratio))")
print(line)
def lab_window(s, e, prov=None):
    pos = smp = 0
    d = s
    while d <= e:
        if str(d) in LAB:
            for p, (q, n) in LAB[str(d)].items():
                if prov is None or p == prov:
                    pos += q; smp += n
        d += dt.timedelta(days=1)
    return pos, smp
A = (ANCHOR - dt.timedelta(days=13), ANCHOR - dt.timedelta(days=7))
B = (ANCHOR - dt.timedelta(days=6), ANCHOR)
print(f"  window A = {A[0]} .. {A[1]}   window B = {B[0]} .. {B[1]}")
print(f"{'province':>11} {'A smp/d':>8} {'A pos%':>7} {'B smp/d':>8} {'B pos%':>7} "
      f"{'smp x':>7} {'pos x':>7} {'rep x':>7} {'adj x':>7} {'r_adj':>9}")
for p in ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", None]:
    pa, sa = lab_window(*A, prov=p); pb, sb = lab_window(*B, prov=p)
    if sa == 0 or sb == 0 or pa == 0: continue
    ra, rb = pa/sa, pb/sb
    rep = pb/pa; adj = rep*math.sqrt(rb/ra)
    print(f"{(p or 'NATIONAL'):>11} {sa/7:8.1f} {ra:7.2%} {sb/7:8.1f} {rb:7.2%} "
          f"{sb/sa:7.3f} {rb/ra:7.3f} {rep:7.3f} {adj:7.3f} {math.log(adj)/7:+9.5f}")

# --------------------------------------------------- 8. deaths route split & CFR
print(); print(line); print("DEATH ROUTE SPLIT and CFR"); print(line)
for k in (1, 0):
    s = ANCHOR - dt.timedelta(days=7*k+6); e = ANCHOR - dt.timedelta(days=7*k)
    com = intra = 0; d = s
    while d <= e:
        t = SITREP[str(d)]; com += t[1] or 0; intra += t[2] or 0; d += dt.timedelta(days=1)
    nc = rng(cases, s, e)
    print(f"  {s}..{e}  community {com:3d} + intra-CTE {intra:3d} = {com+intra:3d}  "
          f"community share {com/(com+intra):.4f}  new cases {nc}  "
          f"post-mortem share of cases {com/nc:.4f}  marginal CFR {(com+intra)/nc:.4f}")
print(f"  crude cumulative CFR at anchor = {deaths[ANCHOR]}/{cases[ANCHOR]} = {deaths[ANCHOR]/cases[ANCHOR]:.4f}")
nc14 = rng(cases, ANCHOR - dt.timedelta(days=13), ANCHOR)
nd14 = rng(deaths, ANCHOR - dt.timedelta(days=13), ANCHOR)
print(f"  14-day marginal CFR = {nd14}/{nc14} = {nd14/nc14:.4f}")

# --------------------------------------------------- 9. day-of-week
print(); print(line); print("DAY-OF-WEEK ratios, last 42 days"); print(line)
tot = {i: [0, 0] for i in range(7)}
for i in range(42):
    d = ANCHOR - dt.timedelta(days=i); p = d - dt.timedelta(days=1)
    if d in cases and p in cases:
        tot[d.weekday()][0] += cases[d]-cases[p]; tot[d.weekday()][1] += 1
mean = sum(v[0] for v in tot.values())/sum(v[1] for v in tot.values())
print("  " + "  ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]} {tot[i][0]/tot[i][1]/mean:.2f}"
                       for i in range(7)))

# --------------------------------------------------- 10. prior forecast evaluation
print(); print(line); print("EVALUATION of the 2026-09-29 run's +1 (window 2026-09-26 -> 2026-10-04)")
print(line)
obs_c = rng(cases, D("2026-09-27"), D("2026-10-02"))
obs_d = rng(deaths, D("2026-09-27"), D("2026-10-02"))
print(f"  observed 6 of the 8 days (09-27..10-02): cases {obs_c}  deaths {obs_d}")
rate_c = obs_c/6; rate_d = obs_d/6
print(f"  extrapolating the 6-day rate over 8 days: cases ~{rate_c*8:.0f}  deaths ~{rate_d*8:.0f}")
print(f"  prior +1 new cases   lo90 252 median 385 hi90 565  -> realised ~{rate_c*8:.0f}")
print(f"  prior +1 new deaths  lo90 122 median 199 hi90 307  -> realised ~{rate_d*8:.0f}")
print(f"  prior +1 cum cases   median 8452 (hi80 8587)  -> {cases[ANCHOR]} @ {ANCHOR}, ~{cases[ANCHOR]+rate_c*2:.0f} @ 10-04")
print(f"  prior +1 cum deaths  median 4100 (hi60 4151)  -> {deaths[ANCHOR]} @ {ANCHOR}, ~{deaths[ANCHOR]+rate_d*2:.0f} @ 10-04")
PRIOR_NEWC = [252,278,296,312,325,338,350,361,373,385,397,409,422,436,452,470,491,520,565]
PRIOR_NEWD = [122,137,148,156,164,171,178,185,192,199,206,213,221,229,239,250,263,280,307]
LV = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
def pct_in(v, grid):
    if v <= grid[0]: return "<5"
    if v >= grid[-1]: return ">95"
    for i in range(len(grid)-1):
        if grid[i] <= v <= grid[i+1]:
            f = (v-grid[i])/(grid[i+1]-grid[i])
            return f"{LV[i]+f*(LV[i+1]-LV[i]):.0f}"
print(f"  realised 8-day cases  ~{rate_c*8:.0f} sits at the {pct_in(rate_c*8, PRIOR_NEWC)}th percentile of the prior +1")
print(f"  realised 8-day deaths ~{rate_d*8:.0f} sits at the {pct_in(rate_d*8, PRIOR_NEWD)}th percentile of the prior +1")
