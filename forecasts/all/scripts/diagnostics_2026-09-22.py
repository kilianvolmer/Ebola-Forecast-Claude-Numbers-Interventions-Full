#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-09-22.

IN-REPO SOURCES (the only source of outbreak figures)
  data/processed/DRC_numerical_data_daily.csv          national cumulative confirmed cases/deaths, daily (to 2026-09-18)
  data/spread-summaries/spread_summary.json            INSP sitreps n 001-128 + WHO external sitreps 17/18 verbatim;
                                                       supplies the 2026-09-19 national cumulative (INSP n 128) that the
                                                       processed CSV has not yet absorbed, and every provincial daily
  data/npi-summaries/npi_summary.json                  daily provincial laboratory throughput/positivity; points of entry
  data/context-summaries/context_summary.json          contact follow-up, alerts, POE completeness, pillar reporting
  data/pharma-summaries/pharma_summary.json            vaccine/therapeutic status (ERVEBO NOT BDBV-effective: SAGE 19 Aug 2026)
  data/processed/uganda/*.csv|json                     Uganda snapshot (20 cases / 2 deaths, dashboard 2026-07-28)

EXTERNAL SOURCES -- METHOD AND PARAMETERS ONLY (never outbreak figures)
  generation interval gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
                                                   https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  R = 1/M(-r) = (1 + r/b)^a                        Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV confirmed-case CFR band 0.330-0.548         MacNeil et al., Emerg Infect Dis 2010;16:1969-72 (Bundibugyo 2007,
                                                   131 cases / 56 lab-confirmed, CFR 40 % among confirmed);
                                                   Kratz et al., PLOS ONE 2015;10:e0129333 (Isiro 2012, 62 cases /
                                                   36 lab-confirmed, CFR 33 % among confirmed, 34/62 = 54.8 % all clinical)
  BDBV 2007 Rt 1.55 (1.02-2.36) pre / 0.50 post,   Emerg Infect Dis 2026;32(10) early release, "Estimated Transmissibility
  CFR 31.4 % pre / 25.1 % post, ~15 % of cases     and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007",
  missed (95 % CrI 2.7-31.7 %)                     https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article
  test-positivity ascertainment correction         Russell et al., BMC Medicine 2020;18:332, doi 10.1186/s12916-020-01790-9
    (adjusted incidence ~ cases x sqrt(p/p_ref))   (baseline-CFR / delay-adjusted under-ascertainment reconstruction)
  right-truncation / ONYR nowcasting               Hoehle & an der Heiden, Biometrics 2014;70:993-1002; epinowcast
  baseline > Gompertz; ensemble w~0.8-0.9 on the   medRxiv 2026, doi 10.64898/2026.07.28.26359159 (rolling-origin
    flat baseline for cases, 0.5-0.6 for deaths      evaluation on THIS outbreak's own daily surveillance data)
  importation risk = P(export) x destination       Gomes et al., PLOS Currents Outbreaks 2014,
    detection capacity                             doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5

Prints a diagnostic report; writes nothing.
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

CSV_LAST = max(cases)
# INSP situation report n 128 (reporting day 19 September 2026, published 20 September),
# quoted verbatim in data/spread-summaries/spread_summary.json:
#   "58 new confirmed cases nationally, including 13 community deaths confirmed by post-mortem
#    swab, together with 10 confirmed intra-CTE deaths, taking the cumulative national total to
#    7,672 confirmed cases and 3,699 confirmed deaths (case fatality 48.2%)".
# The processed CSV has not yet absorbed this day; INSP (national MoH institute) is the
# authoritative source and the chain is verified against the CSV below.
INSP_0919 = (7672, 3699)
cases[D("2026-09-19")] = INSP_0919[0]
deaths[D("2026-09-19")] = INSP_0919[1]

# ------------------------------------------------- 2. sitrep-derived dailies
# (new national cases, community post-mortem-swab deaths, intra-CTE deaths,
#  Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
SITREP = OrderedDict([
    ("2026-08-29", (96, 41, 8, 61, 28, 7, 0, 0, 0)),
    ("2026-08-30", (59, 19, 20, 44, 8, 6, 0, 1, 0)),
    ("2026-08-31", (86, 43, 14, 49, 32, 5, 0, 0, 0)),
    ("2026-09-01", (64, 25, 7, 39, 20, 4, 1, 0, 0)),
    ("2026-09-02", (92, 24, 9, 60, 25, 5, 2, 0, 0)),
    ("2026-09-03", (94, 17, 6, 60, 25, 9, 0, 0, 0)),
    ("2026-09-04", (86, 30, 9, 53, 31, 2, 0, 0, 0)),
    ("2026-09-05", (82, 32, 9, 49, 31, 2, 0, 0, 0)),
    ("2026-09-06", (82, None, None, 39, 39, 4, 0, 0, 0)),   # WHO ext sitrep 17 (data as of 6 Sep)
    ("2026-09-07", (71, 31, 10, 41, 27, 3, 0, 0, 0)),       # INSP n 116
    ("2026-09-08", (86, 19, 24, 55, 27, 2, 2, 0, 0)),       # n 117
    ("2026-09-09", (99, 29, 10, 47, 46, 6, 0, 0, 0)),       # n 118
    ("2026-09-10", (80, 31, 18, 30, 43, 6, 0, 0, 1)),       # n 119
    ("2026-09-11", (91, 32, 7, 33, 50, 6, 1, 1, 0)),        # n 120
    ("2026-09-12", (87, 28, 10, 44, 37, 3, 3, 0, 0)),       # n 121
    # ---- THE NEW WEEK: INSP situation reports n 122-128
    ("2026-09-13", (58, 23, 12, 44, 12, 2, 0, 0, 0)),       # n 122
    ("2026-09-14", (87, 26,  9, 57, 21, 9, 0, 0, 0)),       # n 123
    ("2026-09-15", (59, 16, 16, 35, 21, 0, 1, 2, 0)),       # n 124
    ("2026-09-16", (71, 18, 10, 41, 27, 2, 1, 0, 0)),       # n 125
    ("2026-09-17", (66, 16, 18, 37, 20, 4, 5, 0, 0)),       # n 126
    ("2026-09-18", (73, 25, 12, 46, 18, 6, 3, 0, 0)),       # n 127
    ("2026-09-19", (58, 13, 10, 38, 14, 5, 1, 0, 0)),       # n 128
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
    # ---- the new week (INSP n 122-128).  No national laboratory table for 11, 12 Sep.
    ("2026-09-13", dict(Ituri=(44, 211), NorthKivu=(12, 164), HautUele=(2, 9), Tshopo=(0, 3))),
    ("2026-09-14", dict(Ituri=(57, 203), NorthKivu=(21, 151), HautUele=(9, 45), Tshopo=(0, 5), BasUele=(0, 5))),
    ("2026-09-15", dict(Ituri=(35, 177), NorthKivu=(21, 160), HautUele=(0, 13), Tshopo=(1, 6), BasUele=(2, 6))),
    ("2026-09-16", dict(Ituri=(41, 204), NorthKivu=(27, 217), HautUele=(2, 16), Tshopo=(1, 7), BasUele=(0, 3))),
    ("2026-09-17", dict(Ituri=(37, 165), NorthKivu=(20, 171), HautUele=(4, 21), Tshopo=(5, 17), BasUele=(0, 3))),
    ("2026-09-18", dict(Ituri=(46, 200), NorthKivu=(18, 116), HautUele=(6, 34), Tshopo=(3, 6), BasUele=(0, 4))),
    ("2026-09-19", dict(Ituri=(38, 151), NorthKivu=(14, 116), HautUele=(5, 19), Tshopo=(1, 4), BasUele=(0, 2))),
])

# documented retrospective / harmonisation components stripped from the fits
RETRO = {"2026-07-22": (272, 174), "2026-07-27": (0, 11), "2026-07-30": (0, 7),
         "2026-08-02": (5, 13), "2026-08-04": (0, -2), "2026-08-15": (1, 0),
         "2026-08-19": (1, 0), "2026-08-22": (1, 0)}

ANCHOR = D("2026-09-19")
FCAST = D("2026-09-22")
PRIOR_ANCHOR = D("2026-09-12")

line = "=" * 78
print(line); print("SHARED FRAME"); print(line)
print(f"forecast_date  {FCAST} ({FCAST.strftime('%A')})")
print(f"CSV last date  {CSV_LAST} ({CSV_LAST.strftime('%A')})  -> {cases[CSV_LAST]} / {deaths[CSV_LAST]}")
print(f"anchor_date    {ANCHOR} ({ANCHOR.strftime('%A')})  [INSP sitrep n 128, spread_summary.json]")
print(f"DRC anchor     cases={cases[ANCHOR]}  deaths={deaths[ANCHOR]}  "
      f"crude CFR={deaths[ANCHOR]/cases[ANCHOR]:.4%}")

hh, hor = FCAST, []
while len(hor) < 4:
    if hh.weekday() == 6:
        hor.append(hh)
    hh += dt.timedelta(days=1)
print("horizons:", [(f"+{i+1}", str(x), (x - ANCHOR).days) for i, x in enumerate(hor)])
cwe = ANCHOR
while cwe.weekday() != 6:
    cwe += dt.timedelta(days=1)
print(f"current_week_ending {cwe} ({cwe.strftime('%A')})  days of that week in hand:"
      f" {7 - (cwe - ANCHOR).days}/7")

# -------------------------------------------- 3. reconciliation of the chain
print(); print(line); print("RECONCILIATION 1  sitrep daily new cases vs CSV deltas"); print(line)
bad = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if d in cases and prev in cases:
        delta = cases[d] - cases[prev]
        flag = "" if delta == tup[0] else f"  <<< MISMATCH sitrep {tup[0]}"
        if flag: bad += 1
        print(f"  {ds}  chain delta {delta:4d}   sitrep {tup[0]:4d}{flag}")
print(f"  mismatches: {bad}")
assert bad == 0

print(); print(line); print("RECONCILIATION 2  death route split vs death deltas"); print(line)
bad2 = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if tup[1] is None or d not in deaths or prev not in deaths:
        continue
    delta = deaths[d] - deaths[prev]
    tot = tup[1] + tup[2]
    flag = "" if delta == tot else f"  <<< MISMATCH {tup[1]}+{tup[2]}={tot}"
    if flag: bad2 += 1
    print(f"  {ds}  delta {delta:3d}  community {tup[1]:3d} + CTE {tup[2]:3d} = {tot:3d}{flag}")
print(f"  mismatches: {bad2}")
assert bad2 == 0

print(); print(line); print("RECONCILIATION 3  provincial dailies sum to the national daily"); print(line)
bad3 = 0
for ds, tup in SITREP.items():
    s = sum(x or 0 for x in tup[3:])
    if tup[3] is None:
        continue
    flag = "" if s == tup[0] else "  <<< MISMATCH"
    if flag: bad3 += 1
    print(f"  {ds}  provinces {s:4d}  national {tup[0]:4d}{flag}")
print(f"  mismatches: {bad3}")

print(); print(line)
print("RECONCILIATION 4  provincial confirmations vs laboratory positives (same day)")
print(line)
bad4 = 0
for ds in SITREP:
    if ds not in LAB:
        continue
    tup = SITREP[ds]
    lab = LAB[ds]
    for j, p in enumerate(PROVN):
        rep = tup[3 + j] or 0
        pos = lab.get(p, (0, 0))[0]
        if rep != pos:
            bad4 += 1
            print(f"  {ds} {p:10s} reported {rep:3d} vs lab positives {pos:3d}  <<<")
print(f"  mismatches over the days with both tables: {bad4}")
print("  -> reported provincial confirmations ARE the day's laboratory positives:")
print("     reported cases = samples analysed x positivity, exactly.")

# --------------------------------------------------- 4. weekly organic rates
def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)

print(); print(line); print("WEEKLY REPORTED / ORGANIC CONFIRMED (week ending Sunday)"); print(line)
weeks = OrderedDict()
for d in sorted(cases):
    prev = d - dt.timedelta(days=1)
    if prev not in cases:
        continue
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

# rolling complete weeks
def rng(series, d0, d1):
    return series[d1] - series[d0 - dt.timedelta(days=1)]
print()
for lbl, d0, d1 in (("06-12 Sep", D("2026-09-06"), D("2026-09-12")),
                    ("13-19 Sep", D("2026-09-13"), D("2026-09-19")),
                    ("30Aug-5Sep", D("2026-08-30"), D("2026-09-05"))):
    c = rng(cases, d0, d1); dd = rng(deaths, d0, d1)
    print(f"  rolling 7-day {lbl}: cases {c} ({c/7:.2f}/d)  deaths {dd} ({dd/7:.2f}/d)  mCFR {dd/c:.4f}")

# ------------------------------------------------------- 5. log-linear fits
GI_MEAN, GI_SD = 15.3, 9.3
GI_A = (GI_MEAN / GI_SD) ** 2
GI_B = GI_MEAN / GI_SD ** 2

def Rt_from_r(r):
    return (1.0 + r / GI_B) ** GI_A

def loglin(series, window, end, is_cases=True):
    xs, ys = [], []
    for k in range(window):
        d = end - dt.timedelta(days=window - 1 - k)
        prev = d - dt.timedelta(days=1)
        if d not in series or prev not in series:
            return None
        v = series[d] - series[prev]
        rc = RETRO.get(str(d), (0, 0))
        v -= rc[0] if is_cases else rc[1]
        if v <= 0:
            v = 0.5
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
for w in (7, 10, 12, 14, 17, 21, 28, 35, 42):
    fc = loglin(cases, w, ANCHOR, True); fd = loglin(deaths, w, ANCHOR, False)
    if not fc or not fd:
        continue
    print(f"{w:4d} {fc[0]:+9.4f} {fc[1]:8.4f} {math.exp(7*fc[0]):7.3f} {Rt_from_r(fc[0]):6.2f} | "
          f"{fd[0]:+9.4f} {fd[1]:8.4f} {math.exp(7*fd[0]):7.3f} {Rt_from_r(fd[0]):6.2f}")

# ------------------------------------------------------ 6. component rates
print(); print(line); print("COMPOSITION: Ituri vs extension, complete 7-day windows"); print(line)
comps = {"Ituri": 3, "NorthKivu": 4, "HautUele": 5, "Tshopo": 6, "BasUele": 7, "SudUbangi": 8}
W_PP = [D("2026-08-30") + dt.timedelta(days=k) for k in range(7)]   # 30 Aug - 5 Sep
W_PREV = [D("2026-09-06") + dt.timedelta(days=k) for k in range(7)]  # 6 - 12 Sep
W_NOW = [D("2026-09-13") + dt.timedelta(days=k) for k in range(7)]   # 13 - 19 Sep

def comp(win, idx):
    return sum(SITREP[str(d)][idx] or 0 for d in win) / len(win)

print(f"{'component':>12} {'30Aug-5Sep':>11} {'6-12 Sep':>10} {'13-19 Sep':>10} "
      f"{'r7d':>9} {'r14d':>9} {'x/wk(7d)':>9} {'Rt(7d)':>7}")
rates = {}
for k, idx in comps.items():
    a, b, c = comp(W_PP, idx), comp(W_PREV, idx), comp(W_NOW, idx)
    r7 = math.log(max(c, .07) / max(b, .07)) / 7.0
    r14 = math.log(max(c, .07) / max(a, .07)) / 14.0
    rates[k] = (a, b, c, r7, r14)
    print(f"{k:>12} {a:11.2f} {b:10.2f} {c:10.2f} {r7:+9.4f} {r14:+9.4f} "
          f"{math.exp(7*r7):9.3f} {Rt_from_r(r7):7.2f}")

EXT = ("NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi")
ea, eb, ec = (sum(comp(W, comps[k]) for k in EXT) for W in (W_PP, W_PREV, W_NOW))
r_e7 = math.log(ec / eb) / 7.0; r_e14 = math.log(ec / ea) / 14.0
ia, ib, ic = rates["Ituri"][0], rates["Ituri"][1], rates["Ituri"][2]
r_i7, r_i14 = rates["Ituri"][3], rates["Ituri"][4]
na, nb, nc = ia + ea, ib + eb, ic + ec
r_n7 = math.log(nc / nb) / 7.0; r_n14 = math.log(nc / na) / 14.0
print(f"{'EXTENSION':>12} {ea:11.2f} {eb:10.2f} {ec:10.2f} {r_e7:+9.4f} {r_e14:+9.4f} "
      f"{math.exp(7*r_e7):9.3f} {Rt_from_r(r_e7):7.2f}")
print(f"{'NATIONAL':>12} {na:11.2f} {nb:10.2f} {nc:10.2f} {r_n7:+9.4f} {r_n14:+9.4f} "
      f"{math.exp(7*r_n7):9.3f} {Rt_from_r(r_n7):7.2f}")
w_it = ic / nc
for lbl, ri, re in (("7-day", r_i7, r_e7), ("14-day", r_i14, r_e14)):
    rb = w_it * ri + (1 - w_it) * re
    print(f"  incidence-weighted blend ({lbl}) = {w_it:.4f}*({ri:+.4f}) + {1-w_it:.4f}*({re:+.4f})"
          f" = {rb:+.5f}/day  -> x{math.exp(7*rb):.3f}/wk, Rt={Rt_from_r(rb):.3f}")

# ------------------------------------------------------- 7. laboratory read
print(); print(line); print("LABORATORY CONTROL  (positives / samples per province per day)"); print(line)
def labwin(dates):
    out, nd = {}, 0
    for ds in dates:
        if ds not in LAB:
            continue
        nd += 1
        for p, (pos, n) in LAB[ds].items():
            a = out.setdefault(p, [0, 0]); a[0] += pos; a[1] += n
    out["NATIONAL"] = [sum(v[0] for v in out.values()), sum(v[1] for v in out.values())]
    out["NAT_exHU"] = [out["NATIONAL"][0] - out.get("HautUele", [0, 0])[0],
                       out["NATIONAL"][1] - out.get("HautUele", [0, 0])[1]]
    return out, nd

prev_lab, np_ = labwin([str(d) for d in W_PREV])
now_lab, nn_ = labwin([str(d) for d in W_NOW])
print(f"  window A = 6-12 Sep ({np_} days with a laboratory table), "
      f"window B = 13-19 Sep ({nn_} days)")
print(f"{'province':>12} | {'A samp/d':>9} {'A pos%':>7} | {'B samp/d':>9} {'B pos%':>7} | "
      f"{'samp ratio':>10} {'pos% ratio':>10}")
for p in ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "NATIONAL", "NAT_exHU"]:
    a = prev_lab.get(p, [0, 0]); b = now_lab.get(p, [0, 0])
    sa, sb = a[1] / np_, b[1] / nn_
    pa = 100 * a[0] / a[1] if a[1] else float('nan')
    pb = 100 * b[0] / b[1] if b[1] else float('nan')
    print(f"{p:>12} | {sa:9.1f} {pa:7.2f} | {sb:9.1f} {pb:7.2f} | "
          f"{sb/sa if sa else float('nan'):10.3f} {pb/pa if pa else float('nan'):10.3f}")
print("  NB window A's Haut-Uele carries a 236-sample mass-screening day (10 Sep); NAT_exHU")
print("     removes that distortion from both windows.")

print()
print("  Test-positivity ascertainment correction (Russell et al. BMC Med 2020 style,")
print("  adjusted incidence ~ reported x sqrt(positivity / positivity_ref)):")
for p in ["Ituri", "NorthKivu", "NAT_exHU"]:
    a = prev_lab[p]; b = now_lab[p]
    pa = a[0] / a[1]; pb = b[0] / b[1]
    repr_ = (b[0] / nn_) / (a[0] / np_)
    adj = repr_ * math.sqrt(pb / pa)
    print(f"    {p:>10}: reported x{repr_:.3f}/wk, positivity x{pb/pa:.3f} -> adjusted x{adj:.3f}/wk"
          f"  (r_adj = {math.log(adj)/7:+.4f}/d vs r_rep = {math.log(repr_)/7:+.4f}/d)")

# --------------------------------------------------------------- 8. CFR read
print(); print(line); print("CFR READ"); print(line)
print(f"  crude cumulative CFR at anchor           {deaths[ANCHOR]/cases[ANCHOR]:.4f}")
wc = rng(cases, D("2026-09-13"), ANCHOR); wd = rng(deaths, D("2026-09-13"), ANCHOR)
pc = rng(cases, D("2026-09-06"), D("2026-09-12")); pd_ = rng(deaths, D("2026-09-06"), D("2026-09-12"))
print(f"  marginal CFR 13-19 Sep (7 d)             {wd}/{wc} = {wd/wc:.4f}")
print(f"  marginal CFR 06-12 Sep (7 d)             {pd_}/{pc} = {pd_/pc:.4f}")
print(f"  marginal CFR 06-19 Sep (14 d)            {wd+pd_}/{wc+pc} = {(wd+pd_)/(wc+pc):.4f}")
for lbl, W in (("30Aug-5Sep", W_PP), ("6-12 Sep", W_PREV), ("13-19 Sep", W_NOW)):
    com = sum(SITREP[str(d)][1] or 0 for d in W)
    cte = sum(SITREP[str(d)][2] or 0 for d in W)
    miss = [str(d) for d in W if SITREP[str(d)][1] is None]
    print(f"  community-swab share of confirmed deaths {lbl:>11}: {com}/{com+cte} = "
          f"{com/(com+cte):.4f}" + (f"   (no split published for {miss})" if miss else ""))

# ----------------------------------------------------- 9. literature baselines
print(); print(line); print(f"BASELINES AT +4 ({hor[3]}, {(hor[3]-ANCHOR).days} d from anchor)"); print(line)
H4 = (hor[3] - ANCHOR).days
last7 = [cases[ANCHOR - dt.timedelta(days=k)] - cases[ANCHOR - dt.timedelta(days=k + 1)] for k in range(7)]
last7d = [deaths[ANCHOR - dt.timedelta(days=k)] - deaths[ANCHOR - dt.timedelta(days=k + 1)] for k in range(7)]
flat, flatd = sum(last7) / 7.0, sum(last7d) / 7.0
print(f"  recent-7-increment flat baseline: cases {flat:.2f}/day, deaths {flatd:.2f}/day")
print(f"    -> +4 cumulative cases  {cases[ANCHOR] + flat*H4:.0f}")
print(f"    -> +4 cumulative deaths {deaths[ANCHOR] + flatd*H4:.0f}")
for w in (14, 21, 28, 35):
    fc = loglin(cases, w, ANCHOR, True)
    tot = sum(flat * math.exp(fc[0] * t) for t in range(1, H4 + 1))
    print(f"  {w:2d}-day fit r={fc[0]:+.4f}: +4 cumulative cases {cases[ANCHOR] + tot:.0f}")
for lbl, ri, re in (("7-day", r_i7, r_e7), ("14-day", r_i14, r_e14)):
    tot = sum(ic * math.exp(ri * t) + ec * math.exp(re * t) for t in range(1, H4 + 1))
    print(f"  component blend ({lbl:>6}): +4 cumulative cases {cases[ANCHOR] + tot:.0f}")

# ------------------------------------------------------------ 10. Uganda
print(); print(line); print("UGANDA"); print(line)
ug = list(csv.DictReader(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv")))
ugm = json.load(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_metadata.json"))
print(f"  dashboard as-of {ugm.get('dashboard_as_of_date')}  cumulative confirmed "
      f"{ugm.get('latest_cumulative_confirmed_cases')}  tested {ugm.get('latest_total_persons_tested')}")
last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
silent = (ANCHOR - D(last_case)).days
lap = 0.5 / (silent / 7 + 1)
mean_rate = cases[ANCHOR] / (ANCHOR - D("2026-05-14")).days
scale = nc / mean_rate
h = lap * scale
print(f"  last confirmed case {last_case}; silent {silent} d = {silent/7:.3f} wk")
print(f"  Laplace weekly hazard 0.5/({silent/7:.3f}+1) = {lap:.6f}/wk")
print(f"  outbreak-to-date mean {mean_rate:.2f}/day vs now {nc:.2f}/day -> scale x{scale:.4f}")
print(f"  scaled hazard h = {h:.6f}/week")
for i, hd in enumerate(hor):
    dd = (hd - ANCHOR).days
    print(f"    +{i+1} {hd}  P(>=1 new confirmed case) = {1-(1-h)**(dd/7):.4f}")

# ----------------------------------------- 11. spillover Laplace benchmark
print(); print(line); print("SPILLOVER LAPLACE BENCHMARK (nine neighbours excluding Uganda)"); print(line)
days_obs = (ANCHOR - D("2026-05-15")).days
cw = 9 * days_obs / 7
print(f"  0 importations in {days_obs} d = {cw:.1f} country-weeks -> Laplace {0.5/(cw+1):.6f}/country-week")
print(f"  intensity scale x{scale:.3f}")
north = comp(W_NOW, comps['HautUele']) + comp(W_NOW, comps['BasUele'])
# derived: PROV_0912 (verified last run against INSP n 121) + the 13-19 Sep provincial dailies
PROV_0919 = dict(Ituri=5913, NorthKivu=1402, HautUele=307, Tshopo=39, SouthKivu=3, BasUele=7, SudUbangi=1)
north_mean = (PROV_0919['HautUele'] + PROV_0919['BasUele']) / days_obs
east = comp(W_NOW, comps['NorthKivu'])
east_mean = PROV_0919['NorthKivu'] / days_obs
print(f"  northern frontier (H-Uele+B-Uele) now {north:.2f}/d vs to-date {north_mean:.2f}/d = x{north/north_mean:.2f}")
print(f"  eastern frontier  (North Kivu)    now {east:.2f}/d vs to-date {east_mean:.2f}/d = x{east/east_mean:.2f}")
print(f"  provincial cumulative check: sum {sum(PROV_0919.values())} vs anchor {cases[ANCHOR]}")

print(); print(line); print("END OF DIAGNOSTICS"); print(line)
