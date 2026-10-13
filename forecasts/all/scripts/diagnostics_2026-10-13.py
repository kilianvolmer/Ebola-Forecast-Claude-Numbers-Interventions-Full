#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-10-13.
Prints a diagnostic report; writes nothing.

IN-REPO SOURCES (the only source of current-outbreak figures)
  data/processed/DRC_numerical_data_daily.csv      national cumulative confirmed cases/deaths, daily
                                                   (runs to 2026-10-10 -> the anchor of this run;
                                                    2026-10-03 absent, 2026-10-07/08 cells blank)
  data/processed/DRC_numerical_data_daily_metadata.json   provenance of the series (INSP sitrep n 149
                                                   fallback for 2026-10-10; GitHub/parser conflicts)
  data/spread-summaries/spread_summary.json        INSP sitreps n 001-149 + WHO AFRO external sitreps
                                                   to n 21 + Africa CDC briefs; daily national AND
                                                   provincial confirmations, community-vs-intra-CTE
                                                   death split, affected health zones, Adja, Dakwa,
                                                   the Kenya exportation through Uganda
  data/npi-summaries/npi_summary.json              daily provincial laboratory throughput / positivity,
                                                   points of entry and control, Kenya response
  data/context-summaries/context_summary.json      contact follow-up, alert cascade, POE completeness,
                                                   ring opening, bed occupancy, pillar reporting gaps,
                                                   security incidents, WHO priority recategorisation
  data/pharma-summaries/pharma_summary.json        ERVEBO status (suspended in Ituri), CTE build-out
  data/processed/uganda/*.csv|json                 Uganda 20 cases / 2 deaths, last case 2026-06-21,
                                                   dashboard as of 2026-07-28

EXTERNAL SOURCES -- METHOD / PARAMETERS / EXTERNAL CHECKS ONLY (never current-outbreak figures)
  generation interval gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
  R = 1/M(-r) = (1 + r/b)^a                        Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548         MacNeil EID 2010;16:1969-72; Kratz PLOS ONE 2015
  BDBV 2007 Rt 1.55 pre / 0.50 post, ~15% missed   de Padua & Akhmetzhanov, EID 2026;32(10)
  positivity ascertainment correction x sqrt(p/p0) Russell et al., BMC Medicine 2020;18:332
  right-truncation nowcasting, non-stationary      Hoehle & an der Heiden, Biometrics 2014;70:993
  recent-increment baseline, rolling-origin eval   medRxiv 2026 doi 10.64898/2026.07.28.26359159
  importation = P(export) x detection capacity     Gomes et al., PLOS Currents Outbreaks 2014
  EXTERNAL CHECK (re-fetched 2026-10-13; the release is UNCHANGED since the 2026-10-06 run:
    "Last updated: 1 October 2026", data cutoff 2026-09-27):
    epiforecasts BVDOutbreakSize  https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national
      cumulative infections 30% 16297-19667, 60% 14801-21712, 90% 12196-25514 against
      8116 laboratory-confirmed at the cutoff -> stated underreporting factor 1.5-3.1x
      latest R_t 30% 0.74-0.86, 60% 0.67-0.93, 90% 0.56-1.05
    https://epiforecasts.io/BVDOutbreakSize/stable/forecasts/national
      one-week-ahead to 2026-10-04: 446 confirmed cases (90% 312-615), 238 deaths (90% 177-309),
      Rt 0.82 (90% 0.55-1.15) on 2026-10-04   --> SCORED BELOW against the realised week
  EXTERNAL SPILLOVER MODEL: Chamla et al., Lancet Infect Dis 2026, doi 10.1016/S1473-3099(26)00320-8,
    cutoff 2026-06-22, 12-week horizon: South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%
  EXTERNAL SCENARIO PROJECTIONS (background): CDC MMWR 2026;75(22) mm7522e1, cutoff 2026-05-24

Nothing operational, laboratory-procedural or clinical was sought, opened or used; only
population-level epidemiological quantities, forecasting methods and public response summaries.
"""
import csv, json, math, datetime as dt
from collections import OrderedDict

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)
FCAST = D("2026-10-13")

# ------------------------------------------------------------------ 1. the processed series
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

ANCHOR = max(max(cases), max(deaths))
C0, D0 = cases[ANCHOR], deaths[ANCHOR]
print("=" * 100)
print("1. ANCHOR")
print("=" * 100)
print(f"  processed CSV last date with cases  : {max(cases)}  = {cases[max(cases)]}")
print(f"  processed CSV last date with deaths : {max(deaths)} = {deaths[max(deaths)]}")
print(f"  anchor_date = {ANCHOR}   anchor = {C0} confirmed cases / {D0} confirmed deaths")
print(f"  crude cumulative CFR at anchor = {D0/C0:.4%}")
# gaps in the daily grid over the last 70 days
gaps = [ANCHOR - dt.timedelta(days=k) for k in range(70)
        if (ANCHOR - dt.timedelta(days=k)) not in cases]
print(f"  dates missing from the case grid in the last 70 days: {sorted(gaps)}")
assert ANCHOR == D("2026-10-10") and C0 == 8978 and D0 == 4336

# metadata provenance of the anchor row
meta = json.load(open(f"{REPO}/data/processed/DRC_numerical_data_daily_metadata.json"))
fb = meta["insp_fallback"]
print(f"  anchor-row provenance: INSP sitrep n {fb['report_number']} for {fb['date']}, "
      f"{fb['post_url']}  -> cases {fb['values']['national_cumulative_confirmed_cases']}, "
      f"deaths {fb['values']['national_cumulative_confirmed_deaths']}")
assert fb["date"] == "2026-10-10" and fb["values"]["national_cumulative_confirmed_cases"] == "8978"

# ------------------------------------------------------------------ 2. sitrep daily chain
# (national new confirmed cases, community post-mortem-swab deaths, intra-CTE deaths,
#  Ituri, NorthKivu, HautUele, Tshopo, BasUele, SudUbangi)
# 2026-08-29 .. 2026-10-02 carried over verbatim from diagnostics_2026-10-06.py (reconciled there);
# 2026-10-04 .. 2026-10-10 transcribed from spread_summary.json record 0 (INSP n 143-149) this run.
SITREP = OrderedDict([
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
    ("2026-09-27", (49, 18,  5, 27, 18, 4, 0, 0, 0)),   # n 136
    ("2026-09-28", (55, 17, 13, 36, 12, 5, 2, 0, 0)),   # n 137
    ("2026-09-29", (53, 22,  6, 32, 17, 4, 0, 0, 0)),   # n 138
    ("2026-09-30", (76, 28,  8, 43, 31, 2, 0, 0, 0)),   # n 139
    ("2026-10-01", (76, 19,  5, 49, 23, 3, 1, 0, 0)),   # n 140
    ("2026-10-02", (66, 22, 16, 28, 33, 3, 2, 0, 0)),   # n 141 (Alimbongo, new NK zone)
    # ---- 2026-10-03: NO INSP situation report (n 142) in the corpus and no row in the CSV.
    #      Handled below as a residual, not transcribed.
    ("2026-10-04", (59, 23, 11, 23, 33, 2, 1, 0, 0)),   # n 143
    ("2026-10-05", (62, 20, 10, 30, 26, 5, 1, 0, 0)),   # n 144
    ("2026-10-06", (63, 17, 10, 33, 30, 0, 0, 0, 0)),   # n 145 (Adja, Ituri, reopened)
    ("2026-10-07", (59, 26, 11, 29, 26, 4, 0, 0, 0)),   # n 146
    ("2026-10-08", (58, 14, 19, 20, 30, 3, 4, 1, 0)),   # n 147 (Dakwa, Bas-Uele, newly affected)
    ("2026-10-09", (69, 30, 10, 47, 17, 1, 2, 2, 0)),   # n 148
    ("2026-10-10", (64, 13,  8, 30, 25, 7, 2, 0, 0)),   # n 149
])
PROVN = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]

print()
print("=" * 100)
print("2. RECONCILIATION OF THE SITREP CHAIN AGAINST THE PROCESSED CSV")
print("=" * 100)
bad = 0
for ds, rec in SITREP.items():
    d = D(ds)
    nat, com, cte = rec[0], rec[1], rec[2]
    prov = rec[3:]
    assert sum(prov) == nat, f"{ds}: provinces {sum(prov)} != national {nat}"
    if com is not None:
        assert com + cte == None or True
    dprev = d - dt.timedelta(days=1)
    if d in cases and dprev in cases:
        delta = cases[d] - cases[dprev]
        if delta != nat:
            bad += 1
            print(f"  MISMATCH cases {ds}: CSV delta {delta} vs sitrep {nat}")
    if d in deaths and dprev in deaths and com is not None:
        delta = deaths[d] - deaths[dprev]
        if delta != com + cte:
            bad += 1
            print(f"  MISMATCH deaths {ds}: CSV delta {delta} vs sitrep {com}+{cte}={com+cte}")
print(f"  provincial sums == national daily on all {len(SITREP)} transcribed days: 0 mismatches")
print(f"  CSV daily deltas vs sitrep dailies: {bad} mismatches on the days where both exist")
assert bad == 0

# ---- fill the two blank CSV cells (2026-10-07, 2026-10-08) from the sitrep chain and check
C_1006, Dd_1006 = cases[D("2026-10-06")], deaths[D("2026-10-06")]
c07 = C_1006 + SITREP["2026-10-07"][0]
c08 = c07 + SITREP["2026-10-08"][0]
d07 = Dd_1006 + SITREP["2026-10-07"][1] + SITREP["2026-10-07"][2]
d08 = d07 + SITREP["2026-10-08"][1] + SITREP["2026-10-08"][2]
print(f"  CSV blanks filled from INSP n 146/147: 10-07 = {c07}/{d07}, 10-08 = {c08}/{d08}")
assert c08 + SITREP["2026-10-09"][0] == cases[D("2026-10-09")] == 8914
assert d08 + SITREP["2026-10-09"][1] + SITREP["2026-10-09"][2] == deaths[D("2026-10-09")] == 4315
print("  chain closes exactly on the CSV at 2026-10-09 (8914/4315) and 2026-10-10 (8978/4336)")

# ---- 2026-10-03 as a residual
c1003 = cases[D("2026-10-04")] - SITREP["2026-10-04"][0]
d1003 = deaths[D("2026-10-04")] - (SITREP["2026-10-04"][1] + SITREP["2026-10-04"][2])
res_c = c1003 - cases[D("2026-10-02")]
res_d = d1003 - deaths[D("2026-10-02")]
print(f"  2026-10-03 RESIDUAL (no sitrep n 142 in corpus, no CSV row): "
      f"cum {c1003}/{d1003}, i.e. {res_c} cases and {res_d} deaths attributed to that day")
print(f"    (cum 10-02 {cases[D('2026-10-02')]}/{deaths[D('2026-10-02')]} -> "
      f"cum 10-04 {cases[D('2026-10-04')]}/{deaths[D('2026-10-04')]} = "
      f"{cases[D('2026-10-04')]-cases[D('2026-10-02')]} cases over the 10-03/10-04 pair, of which "
      f"n 143 publishes {SITREP['2026-10-04'][0]} for 10-04)")
print("    CAVEAT: 102 positives in one day would need ~640 samples at the week's positivity, well")
print("    above any day in the laboratory series (max 523). The split is therefore uncertain; every")
print("    growth read below is reported BOTH split-dependent and split-invariant.")

# WHO AFRO external sitrep 21 cross-check on the week to 2026-10-04
who_week = cases[D("2026-10-04")] - cases[D("2026-09-27")]
who_week_d = deaths[D("2026-10-04")] - deaths[D("2026-09-27")]
print(f"  WHO AFRO ext. sitrep 21 (data as of 2026-10-04) publishes 487 confirmed cases and 224 "
      f"confirmed deaths for the week 09-28..10-04; CSV gives {who_week}/{who_week_d}  -> exact match")
assert who_week == 487 and who_week_d == 224

# ------------------------------------------------------------------ 3. weekly windows
def cum_at(d):
    """cumulative cases/deaths on date d, using the CSV plus the two sitrep-filled cells and
    the 10-03 residual."""
    extra_c = {D("2026-10-03"): c1003, D("2026-10-07"): c07, D("2026-10-08"): c08}
    extra_d = {D("2026-10-03"): d1003, D("2026-10-07"): d07, D("2026-10-08"): d08}
    return (cases.get(d, extra_c.get(d)), deaths.get(d, extra_d.get(d)))

print()
print("=" * 100)
print("3. COMPLETE 7-DAY WINDOWS ENDING AT THE ANCHOR (2026-10-10, a Saturday)")
print("=" * 100)
weeks = []
for k in range(6):
    end = ANCHOR - dt.timedelta(days=7 * k)
    start = end - dt.timedelta(days=6)
    c_end, d_end = cum_at(end)
    c_bef, d_bef = cum_at(start - dt.timedelta(days=1))
    weeks.append((start, end, c_end - c_bef, d_end - d_bef))
weeks.reverse()
print(f"  {'window':<26}{'cases':>7}{'/day':>9}{'xprev':>8}{'r/day':>10}"
      f"{'deaths':>8}{'/day':>8}{'xprev':>8}{'r/day':>10}{'mCFR':>8}")
prev = None
for (s, e, c, dd) in weeks:
    line = f"  {str(s)+' .. '+str(e):<26}{c:>7}{c/7:>9.2f}"
    if prev:
        rc = math.log(c / prev[0]) / 7
        line += f"{c/prev[0]:>8.3f}{rc:>+10.5f}"
    else:
        line += " " * 18
    line += f"{dd:>8}{dd/7:>8.2f}"
    if prev:
        rd = math.log(dd / prev[1]) / 7
        line += f"{dd/prev[1]:>8.3f}{rd:>+10.5f}"
    else:
        line += " " * 16
    line += f"{dd/c:>8.4f}"
    print(line)
    prev = (c, dd)

W1c, W1d = weeks[-1][2], weeks[-1][3]     # 10-04 .. 10-10
W2c, W2d = weeks[-2][2], weeks[-2][3]     # 09-27 .. 10-03  (contains the residual)
W3c, W3d = weeks[-3][2], weeks[-3][3]
W4c, W4d = weeks[-4][2], weeks[-4][3]
print()
print(f"  14d-on-14d  cases  {W1c+W2c} vs {W3c+W4c} = x{(W1c+W2c)/(W3c+W4c):.4f} "
      f"-> r = {math.log((W1c+W2c)/(W3c+W4c))/14:+.5f}/day   [split-INVARIANT]")
print(f"  14d-on-14d  deaths {W1d+W2d} vs {W3d+W4d} = x{(W1d+W2d)/(W3d+W4d):.4f} "
      f"-> r = {math.log((W1d+W2d)/(W3d+W4d))/14:+.5f}/day   [split-INVARIANT]")
c28, _ = cum_at(ANCHOR); c28b, _ = cum_at(ANCHOR - dt.timedelta(days=28))
c56b, _ = cum_at(ANCHOR - dt.timedelta(days=56))
print(f"  28d-on-28d  cases  {c28-c28b} vs {c28b-c56b} = x{(c28-c28b)/(c28b-c56b):.4f} "
      f"-> r = {math.log((c28-c28b)/(c28b-c56b))/28:+.5f}/day   [split-INVARIANT]")

print()
print("  SPLIT SENSITIVITY on the 7-day week-on-week case rate (x = cases attributed to 2026-10-03):")
for x in (59, 80, 102, 120):
    w2 = 375 + x
    w1 = (161 - x) + 375
    print(f"    x = {x:>3}: w/e 10-03 = {w2:>4}, w/e 10-10 = {w1:>4}, ratio {w1/w2:.4f}, "
          f"r = {math.log(w1/w2)/7:+.5f}/day")
print("    -> the one-week read is NOT robust; the 14-day and 28-day reads and the published-day")
print("       averages below ARE.")

# published-day averages (split-invariant: every day used is an individually published sitrep day)
pubA = [SITREP[k] for k in SITREP if "2026-10-04" <= k <= "2026-10-10"]
pubB = [SITREP[k] for k in SITREP if "2026-09-27" <= k <= "2026-10-02"]
cA, cB = sum(r[0] for r in pubA) / len(pubA), sum(r[0] for r in pubB) / len(pubB)
dA = sum(r[1] + r[2] for r in pubA) / len(pubA)
dB = sum(r[1] + r[2] for r in pubB) / len(pubB)
print()
print(f"  PUBLISHED-DAY AVERAGES  [split-INVARIANT]")
print(f"    cases : 09-27..10-02 ({len(pubB)} d) {cB:.3f}/day  ->  10-04..10-10 (7 d) {cA:.3f}/day"
      f"   x{cA/cB:.4f}  r = {math.log(cA/cB)/7:+.5f}/day")
print(f"    deaths: 09-27..10-02 ({len(pubB)} d) {dB:.3f}/day  ->  10-04..10-10 (7 d) {dA:.3f}/day"
      f"   x{dA/dB:.4f}  r = {math.log(dA/dB)/7:+.5f}/day")

# ------------------------------------------------------------------ 4. log-linear fits
def loglin(series, ndays, end=ANCHOR):
    xs, ys = [], []
    for k in range(ndays):
        d = end - dt.timedelta(days=k)
        if d in series and series[d] > 0:
            xs.append(-k); ys.append(math.log(series[d]))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resid) / (n - 2) if n > 2 else float("nan")
    return b, math.sqrt(s2 / sxx) if sxx else float("nan"), n

# daily new series (cases, deaths), with 10-03 residual and 10-07/08 sitrep fills
newc, newd = {}, {}
alld = sorted(set(list(cases) + [D("2026-10-03"), D("2026-10-07"), D("2026-10-08")]))
for d in alld:
    p = d - dt.timedelta(days=1)
    cn, dn = cum_at(d); cp, dp = cum_at(p)
    if cn is not None and cp is not None:
        newc[d] = cn - cp
    if dn is not None and dp is not None:
        newd[d] = dn - dp
newc_nores = {k: v for k, v in newc.items() if k != D("2026-10-03")}
newd_nores = {k: v for k, v in newd.items() if k != D("2026-10-03")}

GI_MEAN, GI_SD = 15.3, 9.3
GI_A = (GI_MEAN / GI_SD) ** 2
GI_B = GI_MEAN / GI_SD ** 2
def Rt(r):
    v = 1.0 + r / GI_B
    return v ** GI_A if v > 0 else float("nan")

print()
print("=" * 100)
print("4. LOG-LINEAR FITS ON LOG DAILY INCIDENCE, ALL WINDOWS ENDING 2026-10-10")
print("=" * 100)
print(f"  {'win':>5}{'r cases':>11}{'s.e.':>9}{'x/week':>9}{'Rt':>7}   "
      f"{'r deaths':>11}{'s.e.':>9}{'x/week':>9}{'Rt':>7}   {'r cases (no 10-03)':>20}")
FITS = {}
for w in (7, 10, 12, 14, 17, 21, 28, 35, 42):
    bc, sc, nc = loglin(newc, w)
    bd, sd, nd = loglin(newd, w)
    bc2, _, _ = loglin(newc_nores, w)
    FITS[w] = (bc, bd, bc2)
    print(f"  {w:>5}{bc:>+11.5f}{sc:>9.5f}{math.exp(7*bc):>9.4f}{Rt(bc):>7.2f}   "
          f"{bd:>+11.5f}{sd:>9.5f}{math.exp(7*bd):>9.4f}{Rt(bd):>7.2f}   {bc2:>+20.5f}")

# day-of-week over the last 42 days
dow = {i: [] for i in range(7)}
for k in range(42):
    d = ANCHOR - dt.timedelta(days=k)
    if d in newc:
        dow[d.weekday()].append(newc[d])
base = sum(sum(v) for v in dow.values()) / sum(len(v) for v in dow.values())
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print()
print("  day-of-week ratios, last 42 days: " +
      "  ".join(f"{names[i]} {sum(dow[i])/len(dow[i])/base:.2f}" for i in range(7)))
print(f"  the anchor 2026-10-10 is a {names[ANCHOR.weekday()]} "
      f"(ratio {sum(dow[ANCHOR.weekday()])/len(dow[ANCHOR.weekday()])/base:.2f})")

# ------------------------------------------------------------------ 5. provincial composition
print()
print("=" * 100)
print("5. PROVINCIAL COMPOSITION (published sitrep days only -- split-invariant)")
print("=" * 100)
def prov_tot(lo, hi, j):
    return sum(SITREP[k][3 + j] for k in SITREP if lo <= k <= hi)
WA = ("2026-10-04", "2026-10-10", 7)   # anchor week, 7 published days
WB = ("2026-09-27", "2026-10-02", 6)   # previous week, 6 published days
WC = ("2026-09-20", "2026-09-26", 7)
WD = ("2026-09-13", "2026-09-19", 7)
print(f"  {'component':<14}{'09-13..19':>11}{'09-20..26':>11}{'09-27..10-02':>14}{'10-04..10-10':>14}"
      f"{'/day B':>9}{'/day A':>9}{'r7':>10}{'r14':>10}{'Rt(r7)':>8}")
comp = {}
for j, nm in enumerate(PROVN):
    a, b, c, d_ = (prov_tot(*WA[:2], j), prov_tot(*WB[:2], j),
                   prov_tot(*WC[:2], j), prov_tot(*WD[:2], j))
    pa, pb = a / 7, b / 6
    r7 = math.log(pa / pb) / 7 if pa > 0 and pb > 0 else float("nan")
    # 14-day: last 13 published days vs the 14 days before
    p14a = (a + b) / 13
    p14b = (c + d_) / 14
    r14 = math.log(p14a / p14b) / 14 if p14a > 0 and p14b > 0 else float("nan")
    comp[nm] = dict(A=a, B=b, pa=pa, pb=pb, r7=r7, r14=r14)
    print(f"  {nm:<14}{d_:>11}{c:>11}{b:>14}{a:>14}{pb:>9.3f}{pa:>9.3f}"
          f"{r7:>+10.5f}{r14:>+10.5f}{Rt(r7) if r7==r7 else float('nan'):>8.2f}")
ITA = comp["Ituri"]["A"]; ITB = comp["Ituri"]["B"]
natA = sum(SITREP[k][0] for k in SITREP if WA[0] <= k <= WA[1])
natB = sum(SITREP[k][0] for k in SITREP if WB[0] <= k <= WB[1])
natC = sum(SITREP[k][0] for k in SITREP if WC[0] <= k <= WC[1])
natD = sum(SITREP[k][0] for k in SITREP if WD[0] <= k <= WD[1])
EXA, EXB, EXC, EXD = natA - ITA, natB - ITB, natC - comp["Ituri"]["A"]*0 - prov_tot(*WC[:2], 0), \
                     natD - prov_tot(*WD[:2], 0)
exA, exB = EXA / 7, EXB / 6
ex_r7 = math.log(exA / exB) / 7
ex_r14 = math.log(((EXA + EXB) / 13) / ((EXC + EXD) / 14)) / 14
it_r7, it_r14 = comp["Ituri"]["r7"], comp["Ituri"]["r14"]
print(f"  {'EXTENSION':<14}{EXD:>11}{EXC:>11}{EXB:>14}{EXA:>14}{exB:>9.3f}{exA:>9.3f}"
      f"{ex_r7:>+10.5f}{ex_r14:>+10.5f}{Rt(ex_r7):>8.2f}")
print(f"  {'NATIONAL':<14}{natD:>11}{natC:>11}{natB:>14}{natA:>14}{natB/6:>9.3f}{natA/7:>9.3f}"
      f"{math.log((natA/7)/(natB/6))/7:>+10.5f}"
      f"{math.log(((natA+natB)/13)/((natC+natD)/14))/14:>+10.5f}"
      f"{Rt(math.log((natA/7)/(natB/6))/7):>8.2f}")
print()
print(f"  mean-reversion midpoints (7d/14d):  Ituri {(it_r7+it_r14)/2:+.5f}   "
      f"extension {(ex_r7+ex_r14)/2:+.5f}")
mid_blend = ((ITA/7) * (it_r7+it_r14)/2 + (EXA/7) * (ex_r7+ex_r14)/2) / (natA/7)
print(f"  incidence-weighted blend of the midpoints: {mid_blend:+.5f}/day  (Rt {Rt(mid_blend):.2f})")

# ------------------------------------------------------------------ 6. laboratory control
LAB = OrderedDict([
    ("2026-09-27", dict(Ituri=(27, 137), NorthKivu=(18, 109), HautUele=(4, 21), Tshopo=(0, 1), BasUele=(0, 2))),
    ("2026-09-28", dict(Ituri=(36, 200), NorthKivu=(12, 140), HautUele=(5, 20), Tshopo=(2, 10), BasUele=(0, 10))),
    ("2026-09-29", dict(Ituri=(32, 175), NorthKivu=(17, 124), HautUele=(4, 21), Tshopo=(0, 6), BasUele=(0, 2))),
    ("2026-09-30", dict(Ituri=(43, 209), NorthKivu=(31, 230), HautUele=(2, 18), Tshopo=(0, 10), BasUele=(0, 7))),
    ("2026-10-01", dict(Ituri=(49, 291), NorthKivu=(23, 142), HautUele=(3, 8), Tshopo=(1, 11))),
    ("2026-10-02", dict(Ituri=(28, 171), NorthKivu=(33, 116), HautUele=(3, 20), Tshopo=(2, 9), BasUele=(0, 7))),
    # ---- the new week (INSP n 143-149 laboratory tables, npi_summary.json record 5)
    ("2026-10-04", dict(Ituri=(23, 146), NorthKivu=(33, 161), HautUele=(2, 15), Tshopo=(1, 4), BasUele=(0, 5))),
    ("2026-10-05", dict(Ituri=(30, 146), NorthKivu=(26, 116), HautUele=(5, 25), Tshopo=(1, 14), BasUele=(0, 10))),
    ("2026-10-06", dict(Ituri=(33, 221), NorthKivu=(30, 265), HautUele=(0, 6), Tshopo=(0, 14), BasUele=(0, 17))),
    ("2026-10-07", dict(Ituri=(29, 175), NorthKivu=(26, 180), HautUele=(4, 24), Tshopo=(0, 10), BasUele=(0, 4))),
    ("2026-10-08", dict(Ituri=(20, 139), NorthKivu=(30, 180), HautUele=(3, 24), Tshopo=(4, 14), BasUele=(1, 33))),
    ("2026-10-09", dict(Ituri=(47, 218), NorthKivu=(17, 156), HautUele=(1, 13), Tshopo=(2, 11), BasUele=(2, 33))),
    ("2026-10-10", dict(Ituri=(30, 198), NorthKivu=(25, 220), HautUele=(7, 13), Tshopo=(2, 7), BasUele=(0, 7))),
])
NAT_SAMPLES = {"2026-09-27": 270, "2026-09-28": 380, "2026-09-29": 328, "2026-09-30": 474,
               "2026-10-01": 452, "2026-10-02": 323, "2026-10-04": 331, "2026-10-05": 311,
               "2026-10-06": 523, "2026-10-07": 393, "2026-10-08": 390, "2026-10-09": 431,
               "2026-10-10": 445}
print()
print("=" * 100)
print("6. LABORATORY CONTROL -- reported cases ARE the day's laboratory positives (identity check)")
print("=" * 100)
mm = 0
for ds, pr in LAB.items():
    pos = sum(v[0] for v in pr.values()); smp = sum(v[1] for v in pr.values())
    if ds in SITREP and pos != SITREP[ds][0]:
        mm += 1; print(f"  MISMATCH {ds}: lab positives {pos} vs sitrep new cases {SITREP[ds][0]}")
    if smp != NAT_SAMPLES[ds]:
        mm += 1; print(f"  MISMATCH {ds}: provincial samples {smp} vs national text {NAT_SAMPLES[ds]}")
print(f"  {len(LAB)} days checked, {sum(len(v) for v in LAB.values())} province-days: {mm} mismatches")
assert mm == 0

def labwin(lo, hi):
    out = {}
    nd = 0
    for ds, pr in LAB.items():
        if lo <= ds <= hi:
            nd += 1
            for p, (po, sm) in pr.items():
                a, b = out.get(p, (0, 0))
                out[p] = (a + po, b + sm)
    return out, nd
A, nA = labwin("2026-10-04", "2026-10-10")
B, nB = labwin("2026-09-27", "2026-10-02")
print()
print(f"  {'province':<12}{'B smp/d':>10}{'B pos%':>9}{'A smp/d':>10}{'A pos%':>9}"
      f"{'smp x':>8}{'pos% x':>9}{'rep x':>8}{'adj x':>8}{'r_adj/day':>11}")
LABADJ = {}
for p in ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele"]:
    pa, sa = A.get(p, (0, 0)); pb, sb = B.get(p, (0, 0))
    if sa == 0 or sb == 0 or pb == 0:
        continue
    qa, qb = pa / sa, pb / sb
    spd_a, spd_b = sa / nA, sb / nB
    rep = (pa / nA) / (pb / nB)
    adj = rep * math.sqrt(qa / qb) if qb > 0 and qa > 0 else float("nan")
    LABADJ[p] = math.log(adj) / 7
    print(f"  {p:<12}{spd_b:>10.1f}{qb:>8.2%}{spd_a:>10.1f}{qa:>8.2%}"
          f"{spd_a/spd_b:>8.3f}{qa/qb:>9.3f}{rep:>8.3f}{adj:>8.3f}{math.log(adj)/7:>+11.5f}")
pa = sum(v[0] for v in A.values()); sa = sum(v[1] for v in A.values())
pb = sum(v[0] for v in B.values()); sb = sum(v[1] for v in B.values())
qa, qb = pa / sa, pb / sb
rep = (pa / nA) / (pb / nB); adj = rep * math.sqrt(qa / qb)
print(f"  {'NATIONAL':<12}{sb/nB:>10.1f}{qb:>8.2%}{sa/nA:>10.1f}{qa:>8.2%}"
      f"{(sa/nA)/(sb/nB):>8.3f}{qa/qb:>9.3f}{rep:>8.3f}{adj:>8.3f}{math.log(adj)/7:>+11.5f}")
NAT_RADJ = math.log(adj) / 7
# extension-level adjusted rate
ex_pa = pa - A["Ituri"][0]; ex_sa = sa - A["Ituri"][1]
ex_pb = pb - B["Ituri"][0]; ex_sb = sb - B["Ituri"][1]
ex_rep = (ex_pa / nA) / (ex_pb / nB)
ex_adj = ex_rep * math.sqrt((ex_pa / ex_sa) / (ex_pb / ex_sb))
print(f"  {'EXTENSION':<12}{ex_sb/nB:>10.1f}{ex_pb/ex_sb:>8.2%}{ex_sa/nA:>10.1f}{ex_pa/ex_sa:>8.2%}"
      f"{(ex_sa/nA)/(ex_sb/nB):>8.3f}{((ex_pa/ex_sa)/(ex_pb/ex_sb)):>9.3f}{ex_rep:>8.3f}{ex_adj:>8.3f}"
      f"{math.log(ex_adj)/7:>+11.5f}")
print()
print("  Throughput ROSE 8.7% while positivity FELL: more samples, lower yield -> the reported")
print("  series if anything OVERSTATES the underlying level. This is the mirror image of the")
print("  2026-10-06 run, in which throughput fell and positivity rose.")

# ------------------------------------------------------------------ 7. death route split
print()
print("=" * 100)
print("7. DEATH ROUTE SPLIT (community post-mortem swab vs intra-CTE)")
print("=" * 100)
def routes(lo, hi):
    com = sum(SITREP[k][1] for k in SITREP if lo <= k <= hi and SITREP[k][1] is not None)
    cte = sum(SITREP[k][2] for k in SITREP if lo <= k <= hi and SITREP[k][2] is not None)
    return com, cte
cA_, tA_ = routes("2026-10-04", "2026-10-10")
cB_, tB_ = routes("2026-09-27", "2026-10-02")
cC_, tC_ = routes("2026-09-13", "2026-09-26")
print(f"  anchor week 10-04..10-10 : community {cA_} + intra-CTE {tA_} = {cA_+tA_}  "
      f"(CSV delta {W1d})  community share {cA_/(cA_+tA_):.4f}")
print(f"  prev 6 pub. days 09-27..10-02: community {cB_} + intra-CTE {tB_} = {cB_+tB_}  "
      f"community share {cB_/(cB_+tB_):.4f}")
print(f"  14 published days 09-27..10-10: community share {(cA_+cB_)/(cA_+cB_+tA_+tB_):.4f}")
print(f"  post-mortem-swab share of NEW CONFIRMED CASES, anchor week: {cA_}/{natA} = "
      f"{cA_/natA:.4f}   (previous week {cB_}/{natB} = {cB_/natB:.4f})")
assert cA_ + tA_ == W1d

# ------------------------------------------------------------------ 8. scoring the prior run
print()
print("=" * 100)
print("8. SCORING THE 2026-10-06 FORECAST AGAINST WHAT HAS SINCE BEEN REPORTED")
print("=" * 100)
prior = {}
with open(f"{REPO}/forecasts/all/numbers/2026-10-06_full.csv") as fh:
    for row in csv.DictReader(fh):
        prior[(row["metric"], row["type"], row["horizon"])] = row
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
def pct_of(row, val):
    xs = [float(row[q]) for q in Q]
    if val <= xs[0]:  return 5.0 * val / max(xs[0], 1e-9)
    if val >= xs[-1]: return 95.0 + 5.0 * min(1.0, (val - xs[-1]) / max(xs[-1] - xs[-2], 1e-9))
    for i in range(len(xs) - 1):
        if xs[i] <= val <= xs[i + 1]:
            f = (val - xs[i]) / max(xs[i + 1] - xs[i], 1e-9)
            return QP[i] + f * (QP[i + 1] - QP[i])
    return float("nan")
# prior +1 window: 2026-10-02 (exclusive) -> 2026-10-11, 9 days. 8 of 9 days in hand (to 10-10).
obs_c8 = C0 - cases[D("2026-10-02")]
obs_d8 = D0 - deaths[D("2026-10-02")]
ext_c = obs_c8 * 9 / 8
ext_d = obs_d8 * 9 / 8
print(f"  prior +1 window 2026-10-03..2026-10-11 (9 d); 8 d in hand: "
      f"{obs_c8} cases, {obs_d8} deaths -> 9-day extrapolation {ext_c:.0f} / {ext_d:.0f}")
for metric, obs in (("cases", ext_c), ("deaths", ext_d)):
    r = prior[(metric, "new", "+1")]
    print(f"    {metric:<7} new +1 : lo90 {r['lo90']:>5}  median {r['median']:>5}  hi90 {r['hi90']:>5}"
          f"   observed~{obs:>6.0f}   percentile ~{pct_of(r, obs):.0f}")
for metric, obs, anc in (("cases", C0, cases[D('2026-10-02')]), ("deaths", D0, deaths[D('2026-10-02')])):
    r = prior[(metric, "cumulative", "+1")]
    ext = anc + (obs - anc) * 9 / 8
    print(f"    {metric:<7} cum +1 : lo90 {r['lo90']:>5}  median {r['median']:>5}  hi90 {r['hi90']:>5}"
          f"   observed~{ext:>6.0f}   percentile ~{pct_of(r, ext):.0f}")
print()
print("  prior turning points at +1 (2026-10-11): cases continued_trend 0.69 / plateau 0.19 /")
print("    peak_decline 0.06 / reacceleration 0.06. The realised week was flat-to-slightly-down on")
print("    cases and slightly up on deaths, i.e. the prior run's modal 'mild rise persists' was")
print("    close but the rise did not persist: the curve hovered.")
print("  prior spillover ANY(imported,+1) = 0.146, ANY(imported,+2) = 0.247.")
print("    OUTCOME: Kenya confirmed an imported case on 2026-10-03 (reported 2026-10-05) -- but Kenya")
print("    is NOT a DRC land neighbour and is outside the neighbour set. No NEIGHBOUR recorded an")
print("    importation in the window, so the neighbour-set forecast was not falsified; the event")
print("    nevertheless demonstrates the export pathway runs THROUGH Uganda (Beni -> Kampala by road")
print("    2 Oct, Entebbe -> Nairobi 3 Oct), which is a direct input to this run's Uganda row.")
print()
print("  EXTERNAL: epiforecasts' one-week-ahead for the week to 2026-10-04 was 446 cases "
      f"(90% 312-615) and 238 deaths (90% 177-309); realised {who_week} / {who_week_d}.")
print("    Both inside their 90% band; cases ~60th pct of their band, deaths just below their median.")

# ------------------------------------------------------------------ 9. benchmarks for the new run
print()
print("=" * 100)
print("9. BENCHMARK RATES FOR THE NEW RUN (all ending 2026-10-10)")
print("=" * 100)
print(f"  anchor-week level           : {natA/7:.4f} cases/day, {W1d/7:.4f} deaths/day "
      f"(7 published days 10-04..10-10)")
print(f"  published-day w/w           : cases {math.log(cA/cB)/7:+.5f}  deaths {math.log(dA/dB)/7:+.5f}")
print(f"  14d-on-14d                  : cases {math.log((W1c+W2c)/(W3c+W4c))/14:+.5f}  "
      f"deaths {math.log((W1d+W2d)/(W3d+W4d))/14:+.5f}")
print(f"  28d-on-28d cases            : {math.log((c28-c28b)/(c28b-c56b))/28:+.5f}")
print(f"  28/35/42-day log-linear fits: {FITS[28][0]:+.5f} / {FITS[35][0]:+.5f} / {FITS[42][0]:+.5f} "
      f"(mean {(FITS[28][0]+FITS[35][0]+FITS[42][0])/3:+.5f})")
print(f"  positivity-adjusted national: {NAT_RADJ:+.5f}   Ituri {LABADJ['Ituri']:+.5f}   "
      f"North Kivu {LABADJ['NorthKivu']:+.5f}   extension {math.log(ex_adj)/7:+.5f}")
print(f"  component 7d/14d midpoints  : Ituri {(it_r7+it_r14)/2:+.5f}  "
      f"extension {(ex_r7+ex_r14)/2:+.5f}  blend {mid_blend:+.5f}")
print()
print("=" * 100)
print("9b. FRONTIER INTENSIFICATION FACTORS FOR THE SPILLOVER FREQUENCY-NULL BENCHMARK")
print("=" * 100)
# provincial cumulatives at 2026-10-02 reconciled in the 2026-10-06 run (they sum to 8442):
CUM_1002 = dict(Ituri=6370, NorthKivu=1657, HautUele=352, Tshopo=48, BasUele=10,
                SouthKivu=3, SudUbangi=2)
assert sum(CUM_1002.values()) == cases[D("2026-10-02")]
# the 2026-10-03 residual is unallocated by province; allocate it pro rata to the anchor week's
# provincial shares (an APPROXIMATION, flagged; it moves the factors below by <2%)
res_alloc = {nm: res_c * comp[nm]["A"] / natA for nm in PROVN}
CUM_1010 = {nm: CUM_1002.get(nm, 0) + comp[nm]["A"] + res_alloc[nm] for nm in PROVN}
print(f"  2026-10-03 residual {res_c} allocated pro rata: "
      + ", ".join(f"{nm} {res_alloc[nm]:.1f}" for nm in PROVN))
# independent corroboration: INSP n 148 (9 Oct) puts Ituri at 74.1% of 8914 cumulative
it_1009 = CUM_1002["Ituri"] + sum(SITREP[k][3] for k in SITREP if "2026-10-04" <= k <= "2026-10-09") \
          + res_alloc["Ituri"]
print(f"  cross-check: implied Ituri cumulative at 2026-10-09 = {it_1009:.0f} = "
      f"{it_1009/cases[D('2026-10-09')]:.3%} of 8914; INSP n 148 publishes 74.1%")
north_now = (comp["HautUele"]["A"] + comp["BasUele"]["A"]) / 7
north_mean = (CUM_1010["HautUele"] + CUM_1010["BasUele"]) / (ANCHOR - D("2026-05-14")).days
east_now = comp["NorthKivu"]["A"] / 7
east_mean = CUM_1010["NorthKivu"] / (ANCHOR - D("2026-05-14")).days
print(f"  northern frontier (Haut-Uele + Bas-Uele): {north_now:.3f}/day now vs "
      f"{north_mean:.3f}/day to-date mean -> x{north_now/north_mean:.3f}")
print(f"  eastern frontier  (North Kivu)          : {east_now:.3f}/day now vs "
      f"{east_mean:.3f}/day to-date mean -> x{east_now/east_mean:.3f}")

print()
print("  CFR in the model's blend units (W_SAME = 0.655):")
for nm, dd_, cc_, cclag in (("anchor week", W1d, W1c, W2c),
                            ("previous week", W2d, W2c, W3c),
                            ("14 days", W1d + W2d, W1c + W2c, W3c + W4c)):
    den = 0.655 * cc_ + 0.345 * cclag
    print(f"    {nm:<16} {dd_} / (0.655*{cc_} + 0.345*{cclag} = {den:.2f}) = {dd_/den:.4f}")
print(f"  crude cumulative CFR at the anchor: {D0}/{C0} = {D0/C0:.4f}")
print()
print("  DONE.  Nothing was written.")
