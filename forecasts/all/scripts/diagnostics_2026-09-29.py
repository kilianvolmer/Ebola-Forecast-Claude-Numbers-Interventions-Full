#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-09-29.
Prints a diagnostic report; writes nothing.  Every outbreak figure below is read from,
or reconciled against, an in-repository file.

IN-REPO SOURCES (the only source of current-outbreak figures)
  data/processed/DRC_numerical_data_daily.csv      national cumulative confirmed cases/deaths, daily
                                                   (runs to 2026-09-26 -> the anchor of this run)
  data/spread-summaries/spread_summary.json        INSP sitreps n 001-135 + WHO external sitreps 17-19,
                                                   verbatim; daily national AND provincial confirmations,
                                                   community-vs-intra-CTE death split, affected zones
  data/npi-summaries/npi_summary.json              daily provincial laboratory throughput / positivity,
                                                   points of entry and control, laboratory network
  data/context-summaries/context_summary.json      contact follow-up + its unstable denominator, alert
                                                   cascade, POE completeness, pillar-reporting gaps,
                                                   regional readiness categorisation
  data/pharma-summaries/pharma_summary.json        ERVEBO status (research protocol only; SAGE 19 Aug 2026)
  data/processed/uganda/*.csv|json                 Uganda 20 cases / 2 deaths, dashboard 2026-07-28

EXTERNAL SOURCES -- METHOD AND PARAMETERS ONLY (never current-outbreak figures)
  generation interval gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
                                                   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  R = 1/M(-r) = (1 + r/b)^a                        Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548         MacNeil et al., Emerg Infect Dis 2010;16:1969-72;
                                                   Kratz et al., PLOS ONE 2015;10:e0129333
  BDBV 2007 Rt 1.55 (1.02-2.36) pre / 0.50 post;   de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10),
  CFR 31.4 % pre / 25.1 % post; ~15 % of cases     doi 10.3201/eid3210.261175  (verified 2026-09-29)
  missed (95 % CrI 2.7-31.7 %)                     https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article
  test-positivity ascertainment correction         Russell et al., BMC Medicine 2020;18:332
    adjusted incidence ~ reported x sqrt(p/p_ref)  doi 10.1186/s12916-020-01790-9
  right-truncation / ONYR nowcasting; delay         Hoehle & an der Heiden, Biometrics 2014;70:993-1002
    distributions are non-stationary
  recent-increment baseline best point forecast;   medRxiv 2026, doi 10.64898/2026.07.28.26359159
    ensemble w ~ 0.8-0.9 cases, 0.5-0.6 deaths
  importation risk = P(export) x destination        Gomes et al., PLOS Currents Outbreaks 2014,
    detection capacity                              doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5
  INDEPENDENT NOWCAST OF OUTBREAK SIZE (new this run, used only as an external check on 3.4):
    epiforecasts BVDOutbreakSize, data cutoff 2026-09-16, page updated 2026-09-21,
    https://epiforecasts.io/BVDOutbreakSize/stable/ -- cumulative infections 12 473 (90 % 10 106-20 113)
    against 7 475 laboratory-confirmed, i.e. an underreporting factor stated as 1.4-2.7x;
    latest R 1.03 (90 % 0.92-1.34).
  INDEPENDENT SPILLOVER MODEL (new this run, used only as an external check on 3.3):
    Chamla et al., Lancet Infect Dis 2026, doi 10.1016/S1473-3099(26)00320-8 (PMID 42349475);
    press summary https://www.eurekalert.org/news-releases/1133585 -- stochastic SEIRD ensemble,
    data cutoff 2026-06-22, 12-week horizon: South Sudan 69.3 %, Rwanda 8.6 %, Burundi 2.0 %;
    central trajectory "around 8 210 confirmed cases by September 2026".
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

# ---- documented single-day gap in the processed CSV: the deaths cell for 2026-09-16 is blank.
# INSP situation report n 125 (reporting day 16 September 2026), quoted verbatim in
# data/spread-summaries/spread_summary.json, gives "7,475 confirmed cases and 3,605 confirmed
# deaths".  The value is filled ONLY so that the log-linear fit windows are contiguous; it
# reconciles exactly with the published route split for that day (18 community + 10 intra-CTE
# = 28 = 3605 - 3577) and with the following day (3639 - 3605 = 34 = 16 + 18).
GAPFILL_DEATHS = {D("2026-09-16"): 3605}
for _d, _v in GAPFILL_DEATHS.items():
    assert _d not in deaths, _d
    deaths[_d] = _v

CSV_LAST_C, CSV_LAST_D = max(cases), max(deaths)
ANCHOR = max(CSV_LAST_C, CSV_LAST_D)          # latest date the series reports either metric
FCAST = D("2026-09-29")

# ------------------------------------------------- 2. sitrep-derived dailies
# (new national cases, community post-mortem-swab deaths, intra-CTE deaths,
#  Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
# transcribed verbatim from data/spread-summaries/spread_summary.json (record 0, national)
SITREP = OrderedDict([
    ("2026-08-29", (96, 41,  8, 61, 28, 7, 0, 0, 0)),
    ("2026-08-30", (59, 19, 20, 44,  8, 6, 0, 1, 0)),
    ("2026-08-31", (86, 43, 14, 49, 32, 5, 0, 0, 0)),
    ("2026-09-01", (64, 25,  7, 39, 20, 4, 1, 0, 0)),
    ("2026-09-02", (92, 24,  9, 60, 25, 5, 2, 0, 0)),
    ("2026-09-03", (94, 17,  6, 60, 25, 9, 0, 0, 0)),
    ("2026-09-04", (86, 30,  9, 53, 31, 2, 0, 0, 0)),
    ("2026-09-05", (82, 32,  9, 49, 31, 2, 0, 0, 0)),
    ("2026-09-06", (82, None, None, 39, 39, 4, 0, 0, 0)),   # WHO ext sitrep 17
    ("2026-09-07", (71, 31, 10, 41, 27, 3, 0, 0, 0)),       # INSP n 116
    ("2026-09-08", (86, 19, 24, 55, 27, 2, 2, 0, 0)),       # n 117
    ("2026-09-09", (99, 29, 10, 47, 46, 6, 0, 0, 0)),       # n 118
    ("2026-09-10", (80, 31, 18, 30, 43, 6, 0, 0, 1)),       # n 119  (Sud Ubangi enters)
    ("2026-09-11", (91, 32,  7, 33, 50, 6, 1, 1, 0)),       # n 120
    ("2026-09-12", (87, 28, 10, 44, 37, 3, 3, 0, 0)),       # n 121
    ("2026-09-13", (58, 23, 12, 44, 12, 2, 0, 0, 0)),       # n 122
    ("2026-09-14", (87, 26,  9, 57, 21, 9, 0, 0, 0)),       # n 123
    ("2026-09-15", (59, 16, 16, 35, 21, 0, 1, 2, 0)),       # n 124
    ("2026-09-16", (71, 18, 10, 41, 27, 2, 1, 0, 0)),       # n 125
    ("2026-09-17", (66, 16, 18, 37, 20, 4, 5, 0, 0)),       # n 126
    ("2026-09-18", (73, 25, 12, 46, 18, 6, 3, 0, 0)),       # n 127  (Dungu, borders South Sudan)
    ("2026-09-19", (58, 13, 10, 38, 14, 5, 1, 0, 0)),       # n 128
    # ---- THE NEW WEEK: INSP situation reports n 129-135, reporting days 20-26 September
    ("2026-09-20", (61, 22, 11, 34, 23, 4, 0, 0, 0)),       # n 129
    ("2026-09-21", (40, 14, 13, 19, 13, 5, 3, 0, 0)),       # n 130
    ("2026-09-22", (47, 13,  7, 35, 11, 0, 0, 0, 1)),       # n 131  (Sud Ubangi 2nd case, LIVING)
    ("2026-09-23", (70, 11,  9, 31, 31, 6, 1, 1, 0)),       # n 132
    ("2026-09-24", (56, 23, 11, 35, 17, 3, 0, 1, 0)),       # n 133
    ("2026-09-25", (43, 10,  9, 31,  9, 3, 0, 0, 0)),       # n 134
    ("2026-09-26", (78, 34, 15, 57, 17, 3, 0, 1, 0)),       # n 135  (Mandima-led rebound)
])
PROVN = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]

# daily laboratory throughput / positives  (positives, samples) -- npi_summary.json record 5
LAB = OrderedDict([
    ("2026-09-01", dict(Ituri=(39, 347), NorthKivu=(20, 110), HautUele=(4, 26), BasUele=(0, 1))),
    ("2026-09-02", dict(Ituri=(60, 267), NorthKivu=(25, 110), HautUele=(5, 21), Tshopo=(2, 6), BasUele=(0, 4))),
    ("2026-09-03", dict(Ituri=(60, 287), NorthKivu=(25, 176), HautUele=(9, 37), Tshopo=(0, 6), BasUele=(0, 8))),
    ("2026-09-04", dict(Ituri=(53, 341), NorthKivu=(31, 189), HautUele=(2, 37), Tshopo=(0, 3), BasUele=(0, 5))),
    ("2026-09-05", dict(Ituri=(49, 292), NorthKivu=(31, 96), HautUele=(2, 8), Tshopo=(0, 5), BasUele=(0, 3))),
    ("2026-09-07", dict(Ituri=(41, 279), NorthKivu=(27, 174), HautUele=(3, 19), Tshopo=(0, 6), BasUele=(0, 3))),
    ("2026-09-08", dict(Ituri=(55, 338), NorthKivu=(27, 137), HautUele=(2, 3), Tshopo=(2, 27), BasUele=(0, 2))),
    ("2026-09-09", dict(Ituri=(47, 312), NorthKivu=(46, 139), HautUele=(6, 21), Tshopo=(0, 5), BasUele=(0, 11), SouthKivu=(0, 8))),
    ("2026-09-10", dict(Ituri=(30, 294), NorthKivu=(43, 136), HautUele=(6, 236), Tshopo=(0, 3), BasUele=(0, 3), SudUbangi=(1, 1))),
    ("2026-09-13", dict(Ituri=(44, 211), NorthKivu=(12, 164), HautUele=(2, 9), Tshopo=(0, 3))),
    ("2026-09-14", dict(Ituri=(57, 203), NorthKivu=(21, 151), HautUele=(9, 45), Tshopo=(0, 5), BasUele=(0, 5))),
    ("2026-09-15", dict(Ituri=(35, 177), NorthKivu=(21, 160), HautUele=(0, 13), Tshopo=(1, 6), BasUele=(2, 6))),
    ("2026-09-16", dict(Ituri=(41, 204), NorthKivu=(27, 217), HautUele=(2, 16), Tshopo=(1, 7), BasUele=(0, 3))),
    ("2026-09-17", dict(Ituri=(37, 165), NorthKivu=(20, 171), HautUele=(4, 21), Tshopo=(5, 17), BasUele=(0, 3))),
    ("2026-09-18", dict(Ituri=(46, 200), NorthKivu=(18, 116), HautUele=(6, 34), Tshopo=(3, 6), BasUele=(0, 4))),
    ("2026-09-19", dict(Ituri=(38, 151), NorthKivu=(14, 116), HautUele=(5, 19), Tshopo=(1, 4), BasUele=(0, 2))),
    # ---- the new week (INSP n 129-135)
    ("2026-09-20", dict(Ituri=(34, 116), NorthKivu=(23, 229), HautUele=(4, 13), Tshopo=(0, 7), BasUele=(0, 30))),
    ("2026-09-21", dict(Ituri=(19, 172), NorthKivu=(13, 180), HautUele=(5, 27), Tshopo=(3, 4), BasUele=(0, 1))),
    ("2026-09-22", dict(Ituri=(35, 190), NorthKivu=(11, 130), HautUele=(0, 2), Tshopo=(0, 4), BasUele=(0, 2))),
    ("2026-09-23", dict(Ituri=(31, 257), NorthKivu=(31, 162), HautUele=(6, 26), Tshopo=(1, 4), BasUele=(1, 4))),
    ("2026-09-24", dict(Ituri=(35, 202), NorthKivu=(17, 218), HautUele=(3, 12), Tshopo=(0, 8), BasUele=(1, 5))),
    ("2026-09-25", dict(Ituri=(31, 315), NorthKivu=(9, 135), HautUele=(3, 10), Tshopo=(0, 13), BasUele=(0, 1))),
    ("2026-09-26", dict(Ituri=(57, 212), NorthKivu=(17, 179), HautUele=(3, 9), Tshopo=(0, 7), BasUele=(1, 15))),
])
# national laboratory totals published directly in the sitrep text (samples, positives, positivity)
NAT_LAB = {"2026-09-22": (328, 47), "2026-09-23": (453, 70), "2026-09-24": (446, 56),
           "2026-09-25": (474, 43), "2026-09-26": (422, 78)}

# documented retrospective / harmonisation components stripped from the fits
RETRO = {"2026-07-22": (272, 174), "2026-07-27": (0, 11), "2026-07-30": (0, 7),
         "2026-08-02": (5, 13), "2026-08-04": (0, -2), "2026-08-15": (1, 0),
         "2026-08-19": (1, 0), "2026-08-22": (1, 0)}
# none documented in the 20-26 September week

line = "=" * 80
print(line); print("SHARED FRAME"); print(line)
print(f"forecast_date       {FCAST} ({FCAST.strftime('%A')})")
print(f"CSV last cases date {CSV_LAST_C} -> {cases[CSV_LAST_C]}")
print(f"CSV last deaths date{CSV_LAST_D} -> {deaths[CSV_LAST_D]}")
print(f"anchor_date         {ANCHOR} ({ANCHOR.strftime('%A')})")
print(f"DRC anchor          cases={cases[ANCHOR]}  deaths={deaths[ANCHOR]}  "
      f"crude CFR={deaths[ANCHOR]/cases[ANCHOR]:.4%}")
print(f"recoveries (last)   {recov[max(recov)]} @ {max(recov)}")

hh, hor = FCAST, []
while len(hor) < 4:
    hh += dt.timedelta(days=1)
    if hh.weekday() == 6:
        hor.append(hh)
print("horizons:", [(f"+{i+1}", str(x), (x - ANCHOR).days) for i, x in enumerate(hor)])
cwe = FCAST
while cwe.weekday() != 6:
    cwe -= dt.timedelta(days=1)
print(f"current_week_ending {cwe} ({cwe.strftime('%A')}); cohort week "
      f"{cwe - dt.timedelta(days=6)} .. {cwe}; days in hand {7 - (cwe - ANCHOR).days}/7")
for k, h in enumerate(hor, 1):
    assert h == cwe + dt.timedelta(days=7 * k), (k, h)
print("  horizon_week_ending == horizon_date at every +k  OK")

# -------------------------------------------- 3. reconciliation of the chain
print(); print(line); print("RECONCILIATION 1  sitrep daily new cases vs CSV deltas"); print(line)
bad = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if d in cases and prev in cases:
        delta = cases[d] - cases[prev]
        flag = "" if delta == tup[0] else f"  <<< MISMATCH sitrep {tup[0]}"
        if flag: bad += 1; print(f"  {ds}  chain delta {delta:4d}   sitrep {tup[0]:4d}{flag}")
print(f"  days checked {sum(1 for ds in SITREP if D(ds) in cases and D(ds)-dt.timedelta(days=1) in cases)}"
      f"   mismatches: {bad}")
assert bad == 0

print(); print(line); print("RECONCILIATION 2  death route split vs death deltas"); print(line)
bad2 = n2 = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if tup[1] is None or d not in deaths or prev not in deaths: continue
    n2 += 1
    delta = deaths[d] - deaths[prev]; tot = tup[1] + tup[2]
    if delta != tot: bad2 += 1; print(f"  {ds}  delta {delta:3d} vs {tup[1]}+{tup[2]}={tot}  <<<")
print(f"  days checked {n2}   mismatches: {bad2}")
assert bad2 == 0

print(); print(line); print("RECONCILIATION 3  provincial dailies sum to the national daily"); print(line)
bad3 = 0
for ds, tup in SITREP.items():
    s = sum(x or 0 for x in tup[3:])
    if s != tup[0]: bad3 += 1; print(f"  {ds}  provinces {s:4d}  national {tup[0]:4d}  <<<")
print(f"  mismatches: {bad3}")
assert bad3 == 0

print(); print(line)
print("RECONCILIATION 4  provincial confirmations vs same-day laboratory positives")
print(line)
bad4 = n4 = 0
for ds in SITREP:
    if ds not in LAB: continue
    tup, lab = SITREP[ds], LAB[ds]
    for j, p in enumerate(PROVN):
        rep = tup[3 + j] or 0; pos = lab.get(p, (0, 0))[0]
        n4 += 1
        if rep != pos:
            bad4 += 1; print(f"  {ds} {p:10s} reported {rep:3d} vs lab positives {pos:3d}  <<<")
print(f"  province-days checked {n4}   mismatches: {bad4}")
print("  -> reported cases ARE the day's laboratory positives: cases = samples x positivity.")

print(); print(line); print("RECONCILIATION 5  national laboratory totals published in the sitrep text")
print(line)
for ds, (smp, pos) in NAT_LAB.items():
    prov = LAB[ds]; ssum = sum(v[1] for v in prov.values()); psum = sum(v[0] for v in prov.values())
    nat = SITREP[ds][0]
    print(f"  {ds}  text {smp:4d} samples / {pos:3d} pos ({pos/smp:6.2%})   "
          f"provincial table {ssum:4d} / {psum:3d}   national new cases {nat:3d}")

# --------------------------------------------------- 4. weekly rates
def week_end(d): return d + dt.timedelta(days=(6 - d.weekday()) % 7)

print(); print(line); print("WEEKLY REPORTED / ORGANIC CONFIRMED (week ending Sunday)"); print(line)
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
print(f"{'w/e':>12} {'days':>4} {'rep c':>6} {'org c':>6} {'c/day':>7} "
      f"{'rep d':>6} {'org d':>6} {'d/day':>7} {'d/c':>6}")
for we, a in list(weeks.items())[-11:]:
    print(f"{str(we):>12} {a[4]:4d} {a[0]:6d} {a[2]:6d} {a[2]/a[4]:7.2f} "
          f"{a[1]:6d} {a[3]:6d} {a[3]/a[4]:7.2f} {a[3]/max(a[2],1):6.3f}")

def rng(series, d0, d1): return series[d1] - series[d0 - dt.timedelta(days=1)]
print()
ROLL = [("06-12 Sep", D("2026-09-06"), D("2026-09-12")),
        ("13-19 Sep", D("2026-09-13"), D("2026-09-19")),
        ("20-26 Sep", D("2026-09-20"), D("2026-09-26"))]
prev_c = prev_d = None
for lbl, d0, d1 in ROLL:
    c = rng(cases, d0, d1); dd = rng(deaths, d0, d1)
    s = f"  rolling 7-day {lbl}: cases {c} ({c/7:6.2f}/d)  deaths {dd} ({dd/7:6.2f}/d)  mCFR {dd/c:.4f}"
    if prev_c: s += f"   c x{c/prev_c:.4f} (r={math.log(c/prev_c)/7:+.5f}/d)  d x{dd/prev_d:.4f} (r={math.log(dd/prev_d)/7:+.5f}/d)"
    print(s); prev_c, prev_d = c, dd

# day-of-week effect on the last 6 complete weeks
print(); print("  day-of-week mean of daily new cases, last 42 days ending the anchor:")
dow = {i: [] for i in range(7)}
for k in range(42):
    d = ANCHOR - dt.timedelta(days=k); prev = d - dt.timedelta(days=1)
    if d in cases and prev in cases:
        v = cases[d] - cases[prev] - RETRO.get(str(d), (0, 0))[0]
        dow[d.weekday()].append(v)
names = "Mon Tue Wed Thu Fri Sat Sun".split()
gm = sum(sum(v) for v in dow.values()) / sum(len(v) for v in dow.values())
for i in range(7):
    v = dow[i]
    print(f"    {names[i]}  n={len(v)}  mean {sum(v)/len(v):6.2f}  ratio to overall {sum(v)/len(v)/gm:.3f}")

# ------------------------------------------------------- 5. log-linear fits
GI_MEAN, GI_SD = 15.3, 9.3
GI_A = (GI_MEAN / GI_SD) ** 2
GI_B = GI_MEAN / GI_SD ** 2
def Rt_from_r(r): return (1.0 + r / GI_B) ** GI_A

def loglin(series, window, end, is_cases=True):
    xs, ys = [], []
    for k in range(window):
        d = end - dt.timedelta(days=window - 1 - k); prev = d - dt.timedelta(days=1)
        if d not in series or prev not in series: return None
        v = series[d] - series[prev]
        rc = RETRO.get(str(d), (0, 0))
        v -= rc[0] if is_cases else rc[1]
        if v <= 0: v = 0.5
        xs.append(float(k)); ys.append(math.log(v))
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - r * mx
    resid = [y - (a + r * x) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (n - 2)
    return r, math.sqrt(s2 / sxx)

print(); print(line); print(f"LOG-LINEAR FITS on log organic daily incidence, ending {ANCHOR}"); print(line)
print(f"{'win':>4} {'r cases':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6} | "
      f"{'r deaths':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6}")
FITS = {}
for w in (7, 10, 12, 14, 17, 21, 28, 35, 42):
    fc = loglin(cases, w, ANCHOR, True); fd = loglin(deaths, w, ANCHOR, False)
    if not fc or not fd: continue
    FITS[w] = (fc, fd)
    print(f"{w:4d} {fc[0]:+9.4f} {fc[1]:8.4f} {math.exp(7*fc[0]):7.3f} {Rt_from_r(fc[0]):6.2f} | "
          f"{fd[0]:+9.4f} {fd[1]:8.4f} {math.exp(7*fd[0]):7.3f} {Rt_from_r(fd[0]):6.2f}")

# ------------------------------------------------------ 6. component rates
print(); print(line); print("COMPOSITION: Ituri vs extension, complete 7-day windows"); print(line)
comps = {"Ituri": 3, "NorthKivu": 4, "HautUele": 5, "Tshopo": 6, "BasUele": 7, "SudUbangi": 8}
W_PP   = [D("2026-09-06") + dt.timedelta(days=k) for k in range(7)]   # 06-12 Sep
W_PREV = [D("2026-09-13") + dt.timedelta(days=k) for k in range(7)]   # 13-19 Sep
W_NOW  = [D("2026-09-20") + dt.timedelta(days=k) for k in range(7)]   # 20-26 Sep
def comp(win, idx): return sum(SITREP[str(d)][idx] or 0 for d in win) / len(win)

print(f"{'component':>12} {'06-12Sep':>9} {'13-19Sep':>9} {'20-26Sep':>9} "
      f"{'r7d':>9} {'r14d':>9} {'x/wk(7d)':>9} {'Rt(7d)':>7}")
RATES = {}
for k, idx in comps.items():
    a, b, c = comp(W_PP, idx), comp(W_PREV, idx), comp(W_NOW, idx)
    r7 = math.log(max(c, .07) / max(b, .07)) / 7.0
    r14 = math.log(max(c, .07) / max(a, .07)) / 14.0
    RATES[k] = (a, b, c, r7, r14)
    print(f"{k:>12} {a:9.2f} {b:9.2f} {c:9.2f} {r7:+9.4f} {r14:+9.4f} "
          f"{math.exp(7*r7):9.3f} {Rt_from_r(r7):7.2f}")
lamI = comp(W_NOW, 3)
lamE = sum(comp(W_NOW, i) for i in (4, 5, 6, 7, 8))
lamI_p = comp(W_PREV, 3); lamE_p = sum(comp(W_PREV, i) for i in (4, 5, 6, 7, 8))
lamI_pp = comp(W_PP, 3);  lamE_pp = sum(comp(W_PP, i) for i in (4, 5, 6, 7, 8))
rI7 = math.log(lamI / lamI_p) / 7; rE7 = math.log(lamE / lamE_p) / 7
rI14 = math.log(lamI / lamI_pp) / 14; rE14 = math.log(lamE / lamE_pp) / 14
print(f"\n  Ituri      {lamI_pp:7.3f} -> {lamI_p:7.3f} -> {lamI:7.3f} /day   r7={rI7:+.5f}  r14={rI14:+.5f}")
print(f"  extension  {lamE_pp:7.3f} -> {lamE_p:7.3f} -> {lamE:7.3f} /day   r7={rE7:+.5f}  r14={rE14:+.5f}")
print(f"  national   {lamI_pp+lamE_pp:7.3f} -> {lamI_p+lamE_p:7.3f} -> {lamI+lamE:7.3f} /day")
blend7 = (lamI * rI7 + lamE * rE7) / (lamI + lamE)
blend14 = (lamI * rI14 + lamE * rE14) / (lamI + lamE)
print(f"  incidence-weighted blend: r7 = {blend7:+.5f}/day  (x{math.exp(7*blend7):.4f}/wk, Rt {Rt_from_r(blend7):.3f})")
print(f"                            r14= {blend14:+.5f}/day (x{math.exp(7*blend14):.4f}/wk, Rt {Rt_from_r(blend14):.3f})")

# ------------------------------------------- 7. laboratory / ascertainment
print(); print(line); print("LABORATORY CONTROL: throughput and positivity, complete 7-day windows"); print(line)
def labwin(win):
    out = {}
    for p in PROVN:
        s = sum(LAB[str(d)].get(p, (0, 0))[1] for d in win if str(d) in LAB)
        q = sum(LAB[str(d)].get(p, (0, 0))[0] for d in win if str(d) in LAB)
        n = sum(1 for d in win if str(d) in LAB)
        out[p] = (s / max(n, 1), q / max(n, 1), (q / s if s else 0.0))
    S = sum(sum(LAB[str(d)].get(p, (0, 0))[1] for p in PROVN) for d in win if str(d) in LAB)
    Q = sum(sum(LAB[str(d)].get(p, (0, 0))[0] for p in PROVN) for d in win if str(d) in LAB)
    n = sum(1 for d in win if str(d) in LAB)
    out["NATIONAL"] = (S / max(n, 1), Q / max(n, 1), (Q / S if S else 0.0))
    return out
A = labwin(W_PREV); B = labwin(W_NOW)
print(f"{'province':>12} {'A smp/d':>9} {'A pos%':>8} {'B smp/d':>9} {'B pos%':>8} "
      f"{'smp x':>7} {'pos x':>7} {'rep x':>7} {'adj x':>7} {'r_adj':>9}")
for p in PROVN + ["NATIONAL"]:
    a, b = A[p], B[p]
    if a[0] == 0 or b[0] == 0: continue
    smpx = b[0] / a[0]; posx = (b[2] / a[2]) if a[2] > 0 else float("nan")
    repx = (b[1] / a[1]) if a[1] > 0 else float("nan")
    adjx = repx * math.sqrt(posx) if posx == posx else float("nan")
    radj = math.log(adjx) / 7 if adjx == adjx and adjx > 0 else float("nan")
    print(f"{p:>12} {a[0]:9.1f} {a[2]:8.2%} {b[0]:9.1f} {b[2]:8.2%} "
          f"{smpx:7.3f} {posx:7.3f} {repx:7.3f} {adjx:7.3f} {radj:+9.5f}")

# death route split over the cohort/complete weeks
print(); print(line); print("DEATH ROUTE SPLIT (community post-mortem swab vs intra-CTE)"); print(line)
for lbl, win in (("06-12 Sep", W_PP), ("13-19 Sep", W_PREV), ("20-26 Sep", W_NOW)):
    cm = sum(SITREP[str(d)][1] or 0 for d in win); ct = sum(SITREP[str(d)][2] or 0 for d in win)
    print(f"  {lbl}: community {cm:3d} ({cm/7:5.2f}/d)  intra-CTE {ct:3d} ({ct/7:5.2f}/d)  "
          f"total {cm+ct:3d}  community share {cm/(cm+ct):.4f}")

print(); print(line); print("CFR CHECKS"); print(line)
print(f"  crude cumulative CFR at anchor = {deaths[ANCHOR]}/{cases[ANCHOR]} = {deaths[ANCHOR]/cases[ANCHOR]:.4f}")
for lbl, d0, d1 in ROLL:
    print(f"  marginal CFR {lbl}: {rng(deaths,d0,d1)}/{rng(cases,d0,d1)} = {rng(deaths,d0,d1)/rng(cases,d0,d1):.4f}")
c14 = rng(cases, D("2026-09-13"), D("2026-09-26")); d14 = rng(deaths, D("2026-09-13"), D("2026-09-26"))
print(f"  marginal CFR 14 d 13-26 Sep: {d14}/{c14} = {d14/c14:.4f}")

# --------------------------------- 8. how the 2026-09-22 run actually did
print(); print(line); print("BACKTEST OF THE 2026-09-22 RUN (prior anchor 7672/3699 @ 09-19)"); print(line)
PRIOR = {  # median / lo90 / hi90 for DRC, +1 = 2026-09-27, from forecasts/all/numbers/2026-09-22_full.csv
    "note": "read below from the CSV"
}
import os
pf = f"{REPO}/forecasts/all/numbers/2026-09-22_full.csv"
if os.path.exists(pf):
    with open(pf) as fh:
        for row in csv.DictReader(fh):
            if row.get("country") != "DRC" or row["horizon"] != "+1": continue
            print(f"  prior {row['metric']:6s} {row['type']:10s} +1 ({row['horizon_date']}): "
                  f"lo90 {row['lo90']:>6} median {row['median']:>6} hi90 {row['hi90']:>6}")
    obs_c = cases[ANCHOR] - 7672; obs_d = deaths[ANCHOR] - 3699
    print(f"  OBSERVED 20-26 Sep (7 of the 8 days of the prior +1 bridging window): "
          f"{obs_c} new cases, {obs_d} new deaths; cumulative {cases[ANCHOR]}/{deaths[ANCHOR]} @ {ANCHOR}")
    print(f"  prior +1 median was an 8-day window; the observed 7-day rate {obs_c/7:.2f}/day implies "
          f"~{obs_c + obs_c/7:.0f} over 8 days vs a median of 494 -> the prior run was HIGH on cases")
    print(f"  deaths: observed {obs_d/7:.2f}/day implies ~{obs_d + obs_d/7:.0f} over 8 days vs a median of 243")
print(); print("DONE")
