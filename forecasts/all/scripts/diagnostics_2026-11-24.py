#!/usr/bin/env python3.13
"""
Evidence extraction for the combined 2026-11-24 forecast set
(2026 Bundibugyo virus disease outbreak, DR Congo).

WRITES NOTHING.  Every number quoted in
`forecasts/all/reasoning/2026-11-24_all-forecast-full.md` that is derived from the in-repo
files is printed here, so the reasoning file can be traced line by line to this script.

Sources read (all in-repo):
  data/processed/DRC_numerical_data_daily.csv           national confirmed cases/deaths
  data/processed/uganda/*.csv, *_metadata.json          Uganda's May-July 2026 series
  data/spread-summaries/spread_summary.json             INSP sitrep narrative (province splits,
                                                        community-vs-CTE death split)
  data/context-summaries/context_summary.json           laboratory volume/positivity, cascade
  forecasts/all/*/2026-11-17_full.csv, 2026-11-10_full.csv   previous combined runs, for scoring

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/diagnostics_2026-11-24.py
"""
from __future__ import annotations
import csv, json, math, re, bisect, datetime as dt
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
SPREAD = ROOT / "data/spread-summaries/spread_summary.json"
CONTEXT = ROOT / "data/context-summaries/context_summary.json"
PREV = ROOT / "forecasts/all"

FORECAST_DATE = dt.date(2026, 11, 24)

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = v.strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}
ISO = {dt.date.fromisoformat(r["date"]): _i(r["national_suspected_cases_in_isolation"]) for r in rows}

ANCHOR = max(d for d in C if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)


def interp(series):
    ks = sorted(k for k in series if series[k] is not None)

    def f(d: dt.date) -> float:
        if d in series and series[d] is not None:
            return float(series[d])
        i = bisect.bisect_left(ks, d)
        if i == 0:
            return float(series[ks[0]])
        if i >= len(ks):
            return float(series[ks[-1]])
        a, b = ks[i - 1], ks[i]
        return series[a] + (d - a).days / (b - a).days * (series[b] - series[a])

    return f


Ci, Di, Ri = interp(C), interp(D), interp(R)
ANCHOR_C, ANCHOR_D = int(Ci(ANCHOR)), int(Di(ANCHOR))

print("=" * 78)
print("1. ANCHOR AND FRAME")
print("=" * 78)
print(f"last date in series      {max(k for k in C if C[k] is not None)}")
print(f"anchor_date              {ANCHOR}  ({ANCHOR.strftime('%A')})")
print(f"anchor cases / deaths    {ANCHOR_C} / {ANCHOR_D}   recovered {int(Ri(ANCHOR))}")
print(f"forecast_date            {FORECAST_DATE}  ({FORECAST_DATE.strftime('%A')})")
HOR = [dt.date(2026, 11, 29), dt.date(2026, 12, 6), dt.date(2026, 12, 13), dt.date(2026, 12, 20)]
print(f"horizons +1..+4          {[h.isoformat() for h in HOR]}")
print(f"days_from_anchor         {[(h - ANCHOR).days for h in HOR]}")
print(f"block lengths            {[(HOR[0]-ANCHOR).days] + [(HOR[i]-HOR[i-1]).days for i in (1,2,3)]}")
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"current_week_ending      {cwe}  (latest Sunday on or before forecast_date)")
print(f"late-reporting cohort    {cwe - dt.timedelta(6)} .. {cwe}  "
      f"(series ends {ANCHOR}: the last {(cwe-ANCHOR).days} cohort days have NO reporting time)")
miss = [d for d in (min(C) + dt.timedelta(x) for x in range(((max(C) - min(C)).days) + 1)) if d not in C]
print(f"dates with no row        {[str(d) for d in miss]}")
print(f"rows with blank C or D   {[str(d) for d in sorted(C) if C[d] is None or D[d] is None]}")
print(f"holes in the 32 days to the anchor: "
      f"{[str(d) for d in miss if d > ANCHOR - dt.timedelta(32)]} "
      f"+ blanks {[str(d) for d in sorted(C) if (C[d] is None or D[d] is None) and d > ANCHOR - dt.timedelta(32)]}")


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


print()
print("=" * 78)
print("2. WEEKLY TOTALS, GROWTH, FITS  (anchor-aligned weeks, ending Friday)")
print("=" * 78)
WC = [wk(Ci, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
WD = [wk(Di, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
print(" week ending   cases   /day   deaths   /day   D/C")
for k in range(12):
    e = ANCHOR - dt.timedelta(7 * (11 - k))
    print(f"  {e}  {WC[k]:7.1f} {WC[k]/7:6.1f}  {WD[k]:7.1f} {WD[k]/7:6.1f}  {WD[k]/WC[k]:.3f}")

SUN = dt.date(2026, 11, 15)      # latest Sunday fully inside the series
SC = [wk(Ci, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
SD = [wk(Di, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
print(" Sunday-calendar weeks (the UKHSA/ECDC/WHO calendar), last complete = week to 2026-11-15:")
for k in range(5):
    e = SUN - dt.timedelta(7 * (4 - k))
    print(f"  {e}  cases {SC[k]:7.1f}  deaths {SD[k]:7.1f}")
print(f"  partial Sunday week 2026-11-16..2026-11-20 (5 of 7 days): "
      f"cases {Ci(ANCHOR)-Ci(SUN):.0f}, deaths {Di(ANCHOR)-Di(SUN):.0f}")

print()
print(" daily increments, 2026-11-01 .. anchor (series):")
ds = sorted(d for d in C if C[d] is not None and d >= dt.date(2026, 10, 31))
for a, b in zip(ds[:-1], ds[1:]):
    print(f"   {b} ({b.strftime('%a')}) +{C[b]-C[a]:4d} cases  +{D[b]-D[a]:3d} deaths"
          f"   [{(b-a).days} day block]")
last6 = ds[-7:]
print(" trailing windows of DAILY case flow:")
for n in (3, 4, 5, 6, 7, 10, 14):
    tot = Ci(ANCHOR) - Ci(ANCHOR - dt.timedelta(n))
    totd = Di(ANCHOR) - Di(ANCHOR - dt.timedelta(n))
    print(f"   last {n:2d} days: {tot:6.0f} cases ({tot/n:5.2f}/day = {tot*7/n:6.1f}/wk) | "
          f"{totd:5.0f} deaths ({totd/n:5.2f}/day = {totd*7/n:6.1f}/wk)")


def r_(a, b, w):
    return math.log(b / a) / w


print()
print(" growth reads (ln per week):")
reads_C, reads_D = {}, {}
reads_C["7on7"] = r_(WC[-2], WC[-1], 1)
reads_D["7on7"] = r_(WD[-2], WD[-1], 1)
reads_C["14on14"] = r_(sum(WC[-4:-2]), sum(WC[-2:]), 2)
reads_D["14on14"] = r_(sum(WD[-4:-2]), sum(WD[-2:]), 2)
reads_C["28on28"] = r_(sum(WC[-8:-4]), sum(WC[-4:]), 4)
reads_D["28on28"] = r_(sum(WD[-8:-4]), sum(WD[-4:]), 4)
reads_C["sun7on7"] = r_(SC[-2], SC[-1], 1)
reads_D["sun7on7"] = r_(SD[-2], SD[-1], 1)
reads_C["sun14on14"] = r_(sum(SC[-4:-2]), sum(SC[-2:]), 2)
reads_D["sun14on14"] = r_(sum(SD[-4:-2]), sum(SD[-2:]), 2)
# short-window reads: last 5 days against the 5 days before them, last 7 against the 7 before
for n in (4, 5, 7):
    a = Ci(ANCHOR - dt.timedelta(n)) - Ci(ANCHOR - dt.timedelta(2 * n))
    b = Ci(ANCHOR) - Ci(ANCHOR - dt.timedelta(n))
    reads_C[f"{n}on{n}"] = math.log(b / a) / (n / 7.0)
    a = Di(ANCHOR - dt.timedelta(n)) - Di(ANCHOR - dt.timedelta(2 * n))
    b = Di(ANCHOR) - Di(ANCHOR - dt.timedelta(n))
    reads_D[f"{n}on{n}"] = math.log(b / a) / (n / 7.0)


def loglin(v, n):
    v = v[-n:]
    xs = list(range(n))
    ys = [math.log(x) for x in v]
    mx, my = mean(xs), mean(ys)
    sl = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
    return math.exp(my + sl * (n - 1 - mx)), sl


for n in (4, 5, 6, 8):
    ec, sc = loglin(WC, n)
    ed, sd = loglin(WD, n)
    reads_C[f"fit{n}"] = sc
    reads_D[f"fit{n}"] = sd
    print(f"  {n}-wk fit  cases end {ec:7.1f} slope {sc:+.5f} mean {mean(WC[-n:]):7.1f}"
          f" | deaths end {ed:6.1f} slope {sd:+.5f} mean {mean(WD[-n:]):6.1f}")
# daily log-linear fit over the last 10 and 14 days (catches a within-week break)
dsq = sorted(d for d in C if C[d] is not None and d >= ANCHOR - dt.timedelta(31))
inc = [(b, C[b] - C[a], D[b] - D[a], (b - a).days) for a, b in zip(dsq[:-1], dsq[1:])]
daily_slopes = {"cases": {}, "deaths": {}}
for n in (7, 10, 14, 17, 21, 28):
    sel = [x for x in inc][-n:]
    xs = [(x[0] - ANCHOR).days for x in sel]
    for nm, j in (("cases", 1), ("deaths", 2)):
        ys = [math.log(max(x[j] / x[3], 0.5)) for x in sel]
        mx, my = mean(xs), mean(ys)
        sl = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        daily_slopes[nm][n] = 7 * sl
        print(f"  daily log-linear fit, last {n:2d} daily increments, {nm:6s}: "
              f"slope {7*sl:+.5f}/wk, fitted value at the anchor {math.exp(my + sl*(0-mx))*7:7.1f}/wk")
for nm, rd in (("cases", reads_C), ("deaths", reads_D)):
    print(f"  {nm:7s} reads {{" + ", ".join(f"{k}:{v:+.4f}" for k, v in rd.items()) + "}")
    print(f"          simple mean of the {len(rd)} reads = {mean(rd.values()):+.5f}")
# THE drift read set actually used by the model: the five ratio reads, the four WEEKLY
# log-linear fits and the four DAILY log-linear fits.  The 4-on-4 and 5-on-5 reads are excluded
# (both windows are dominated by the 109-case day of 17 November) and the 10-day daily fit is
# excluded (numerically unstable at -0.269/wk).
USE = ["7on7", "14on14", "28on28", "sun7on7", "sun14on14", "fit4", "fit5", "fit6", "fit8"]
for nm, rd, dly in (("cases", reads_C, daily_slopes["cases"]),
                    ("deaths", reads_D, daily_slopes["deaths"])):
    vals = [rd[k] for k in USE] + [dly[n] for n in (14, 17, 21, 28)]
    print(f"  {nm:7s} MODEL read set ({len(vals)} reads): "
          + ", ".join(f"{v:+.5f}" for v in vals))
    print(f"          simple mean = {mean(vals):+.5f}   x 0.90 shrink = {0.90*mean(vals):+.5f}")

lr = [math.log(WC[i] / WC[i - 1]) for i in range(1, 12)]
lrd = [math.log(WD[i] / WD[i - 1]) for i in range(1, 12)]
print(f"  week-on-week log ratios  cases sd {pstdev(lr):.4f} mean {mean(lr):+.4f}"
      f" | deaths sd {pstdev(lrd):.4f} mean {mean(lrd):+.4f}")
for nm, W in (("cases", WC), ("deaths", WD)):
    _, sl = loglin(W, 8)
    ys = [math.log(v) for v in W[-8:]]
    xs = list(range(8))
    mx, my = mean(xs), mean(ys)
    ic = my - sl * mx
    res = [y - (ic + sl * x) for x, y in zip(xs, ys)]
    print(f"  residual sd of log weekly {nm} about the 8-week fit: {pstdev(res):.4f}")
print("  weeks following a down week (cases), last 11 transitions:")
seq = []
for i in range(2, 12):
    if WC[i - 1] < WC[i - 2]:
        seq.append(WC[i] / WC[i - 1] - 1)
print("    " + ", ".join(f"{100*x:+.1f}%" for x in seq) +
      f"   mean {100*mean(seq):+.1f}%  median {100*sorted(seq)[len(seq)//2]:+.1f}%")

dow = {i: [] for i in range(7)}
ds = sorted(d for d in C if C[d] is not None)
for i in range(1, len(ds)):
    a, b = ds[i - 1], ds[i]
    if (b - a).days == 1 and b >= dt.date(2026, 9, 1):
        dow[b.weekday()].append(C[b] - C[a])
tot = mean([v for l in dow.values() for v in l])
print("  day-of-week ratios (cases, since 1 Sep): " +
      ", ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]} {mean(dow[i])/tot:.3f}"
                f"(n={len(dow[i])})" for i in range(7)))

print()
print("=" * 78)
print("3. PROVINCE COMPOSITION (parsed from the INSP sitrep narrative in spread_summary)")
print("=" * 78)
txt = json.load(open(SPREAD))[0]["spread_description"]
parts = re.split(r"(?=INSP's situation report N°)", txt)
MON = {"August": 8, "September": 9, "October": 10, "November": 11}
PMAP = {"ituri": "Ituri", "nord-kivu": "NorthKivu", "north kivu": "NorthKivu",
        "haut-uélé": "HautUele", "haut-uele": "HautUele", "tshopo": "Tshopo",
        "bas-uélé": "BasUele", "bas-uele": "BasUele", "sud-kivu": "SouthKivu",
        "south kivu": "SouthKivu", "sud-ubangi": "Ubangis", "nord-ubangi": "Ubangis",
        "sud ubangi": "Ubangis", "nord ubangi": "Ubangis"}
daily, deaths_split = {}, {}
for p in parts:
    m = re.search(r"N°(\d+) for the reporting day of (\d+) (\w+) 2026", p)
    if not m or m.group(3) not in MON:
        continue
    day = dt.date(2026, MON[m.group(3)], int(m.group(2)))
    seg = p[:1700]
    found = {}
    for pm in re.finditer(r"(Ituri|Nord-Kivu|North Kivu|Haut-Uélé|Haut-Uele|Tshopo|Bas-Uélé|"
                          r"Bas-Uele|Sud-Kivu|South Kivu|Sud-Ubangi|Nord-Ubangi|Sud Ubangi|"
                          r"Nord Ubangi)\s*\((\d+)[,)]", seg):
        k = PMAP[pm.group(1).lower()]
        found[k] = found.get(k, 0) + int(pm.group(2))
    if found:
        daily[day] = found
    md = re.search(r"(\d+) community deaths?[^.;]*?and (\d+) deaths? (?:of confirmed cases )?in "
                   r"(?:Ebola )?treatment centres", p)
    if not md:
        md = re.search(r"\((\d+) community deaths? and (\d+) in treatment centres\)", p)
    if md:
        deaths_split[day] = (int(md.group(1)), int(md.group(2)))

ITU, EXT, PROV, WEEKS = [], [], {}, []
print(" week ending   Ituri     Ext    national   Ituri share  (sitrep days covered)")
for k in range(7, -1, -1):
    e = ANCHOR - dt.timedelta(7 * k)
    s = e - dt.timedelta(7)
    nat = wk(Ci, e)
    days = [s + dt.timedelta(j) for j in range(1, 8)]
    have = [d for d in days if d in daily]
    tot_s = sum(sum(daily[d].values()) for d in have)
    if tot_s == 0:
        continue
    itu = sum(daily[d].get("Ituri", 0) for d in have)
    sc = nat / tot_s
    ITU.append(itu * sc)
    EXT.append(nat - itu * sc)
    WEEKS.append(e)
    for pr in ("NorthKivu", "HautUele", "Tshopo", "BasUele", "Ubangis"):
        PROV.setdefault(pr, []).append(sum(daily[d].get(pr, 0) for d in have) * sc)
    print(f"  {e}  {itu*sc:7.1f} {nat-itu*sc:7.1f} {nat:9.1f}      {itu/tot_s:.3f}      "
          f"({len(have)}; parsed total {tot_s:.0f}, rescale {sc:.4f})")
print(" parsed daily province splits, 2026-11-14 .. anchor:")
for d in sorted(daily):
    if d >= dt.date(2026, 11, 14):
        print(f"   {d} {daily[d]}  (sum {sum(daily[d].values())}, series "
              f"{C[d]-C[d-dt.timedelta(1)] if d in C and d-dt.timedelta(1) in C else '?'})")
for nm, v in (("Ituri", ITU), ("Extension", EXT)):
    print(f"  {nm}:")
    for n in (4, 5, 8):
        e, s = loglin(v, n)
        print(f"     {n}-wk fit end {e:7.1f} slope {s:+.4f} mean {mean(v[-n:]):7.1f}")
    print(f"     7on7 {math.log(v[-1]/v[-2]):+.4f}  2wk {math.log(v[-1]/v[-3])/2:+.4f} "
          f" 4wk {math.log(v[-1]/v[-5])/4:+.4f}")
    rr = [math.log(v[-1] / v[-2]), math.log(v[-1] / v[-3]) / 2, math.log(v[-1] / v[-5]) / 4,
          loglin(v, 4)[1], loglin(v, 5)[1], loglin(v, 8)[1]]
    print(f"     simple mean of the six reads = {mean(rr):+.5f}")
print("  4-week mean weekly confirmed cases by province (spillover exposure):")
print(f"     Ituri {mean(ITU[-4:]):.1f}  " +
      "  ".join(f"{p} {mean(v[-4:]):.1f}" for p, v in PROV.items()))
print("  last-week province totals (parsed, rescaled):")
last = {p: PROV[p][-1] for p in PROV}
last["Ituri"] = ITU[-1]
print("     " + "  ".join(f"{p} {v:.0f}" for p, v in last.items()))
# split of the last 6 reporting days by province, unscaled (the within-week break)
print("  unscaled parsed province totals, last 6 reporting days (2026-11-15..2026-11-20):")
sel = [d for d in sorted(daily) if d >= dt.date(2026, 11, 15)]
agg = {}
for d in sel:
    for p, v in daily[d].items():
        agg[p] = agg.get(p, 0) + v
print("     " + "  ".join(f"{p} {v}" for p, v in agg.items()) + f"   total {sum(agg.values())}")
sel2 = [d for d in sorted(daily) if dt.date(2026, 11, 9) <= d <= dt.date(2026, 11, 14)]
agg2 = {}
for d in sel2:
    for p, v in daily[d].items():
        agg2[p] = agg2.get(p, 0) + v
print("  unscaled parsed province totals, previous 6 reporting days (2026-11-09..2026-11-14):")
print("     " + "  ".join(f"{p} {v}" for p, v in agg2.items()) + f"   total {sum(agg2.values())}")

print()
print("=" * 78)
print("4. LABORATORY VOLUME / POSITIVITY AND THE COMMUNITY-DEATH SHARE")
print("=" * 78)
ctx = json.load(open(CONTEXT))
ctxt = "\n".join(e["context_description"] for e in ctx)
LAB = {}
pats = [
    r"(\d+(?:\.\d+)?)% nationally on (\d+) (\w+) 2026 \((\d+) of (?:the )?([\d\s]+) samples",
]
for m in re.finditer(pats[0], ctxt):
    if m.group(3) in MON:
        LAB[dt.date(2026, MON[m.group(3)], int(m.group(2)))] = (
            int(m.group(4)), int(m.group(5).replace(" ", "")), float(m.group(1)))
for m in re.finditer(r"(\d+) of (?:the )?([\d\s]+) samples analysed[^.;]{0,120}?positive"
                     r"[^.;]{0,40}?on (\d+) (\w+) 2026 \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(4) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(4)], int(m.group(3))),
                       (int(m.group(1)), int(m.group(2).replace(" ", "")), float(m.group(5))))
for m in re.finditer(r"(\d+) of ([\d\s]+) samples were positive on (\d+) (\w+) 2026 \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(4) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(4)], int(m.group(3))),
                       (int(m.group(1)), int(m.group(2).replace(" ", "")), float(m.group(5))))
for m in re.finditer(r"on (\d+) (\w+) 2026: (\d+) of (?:the )?(\d+) samples analysed"
                     r"[^.;]{0,120}?positive \((\d+(?:\.\d+)?)%", ctxt):
    if m.group(2) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(2)], int(m.group(1))),
                       (int(m.group(3)), int(m.group(4)), float(m.group(5))))
# "INSP reports 43 of the 753 samples analysed by the laboratories that transmitted their data
#  positive nationally (5.7%)"  -- the 19 November form
for m in re.finditer(r"on (\d+) (\w+) 2026: INSP reports (\d+) of the ([\d\s]+) samples analysed"
                     r"[^.;]{0,120}?positive nationally \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(2) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(2)], int(m.group(1))),
                       (int(m.group(3)), int(m.group(4).replace(" ", "")), float(m.group(5))))
# "of 625 samples analysed, 39 (6.2%) were positive for Bundibugyo virus" -- the sitrep form,
# which lives in spread_summary.json rather than context_summary.json
for p_ in parts:
    m = re.search(r"N°(\d+) for the reporting day of (\d+) (\w+) 2026", p_)
    if not m or m.group(3) not in MON:
        continue
    day = dt.date(2026, MON[m.group(3)], int(m.group(2)))
    m2 = re.search(r"of ([\d\s]+) samples analysed, (\d+) \((\d+(?:\.\d+)?)%\) were positive", p_)
    if m2:
        LAB.setdefault(day, (int(m2.group(2)), int(m2.group(1).replace(" ", "")),
                             float(m2.group(3))))
print("  parsed national laboratory days (positive / samples / %):")
for d in sorted(LAB):
    if d >= dt.date(2026, 10, 25):
        print(f"    {d} {LAB[d][0]:5d} / {LAB[d][1]:5d} = {LAB[d][2]:5.2f}%")
for lab, (s, e) in (("week to 2026-10-31", (dt.date(2026, 10, 25), dt.date(2026, 10, 31))),
                    ("week to 2026-11-07", (dt.date(2026, 11, 1), dt.date(2026, 11, 7))),
                    ("week to 2026-11-14", (dt.date(2026, 11, 8), dt.date(2026, 11, 14))),
                    ("week to 2026-11-20", (dt.date(2026, 11, 15), dt.date(2026, 11, 20)))):
    sel = {d: v for d, v in LAB.items() if s <= d <= e}
    if sel:
        pos = sum(v[0] for v in sel.values())
        n = sum(v[1] for v in sel.values())
        print(f"  {lab}: {len(sel)} reporting days {sorted(str(d)[5:] for d in sel)}, "
              f"{n} samples ({n/len(sel):.1f}/day), {pos} positive = {100*pos/n:.2f}%")

print("  published community vs treatment-centre death splits, by reporting day:")
for d in sorted(deaths_split):
    if d >= dt.date(2026, 11, 8):
        print(f"    {d}  community {deaths_split[d][0]:3d}  in-centre {deaths_split[d][1]:3d}")
for lab, (s, e) in (("deaths 8-14 Nov", (dt.date(2026, 11, 8), dt.date(2026, 11, 14))),
                    ("deaths 15-20 Nov", (dt.date(2026, 11, 15), dt.date(2026, 11, 20)))):
    cs = {d: v for d, v in deaths_split.items() if s <= d <= e}
    if cs:
        com = sum(v[0] for v in cs.values())
        ctc = sum(v[1] for v in cs.values())
        wk_d = Di(e) - Di(s - dt.timedelta(1))
        wk_c = Ci(e) - Ci(s - dt.timedelta(1))
        print(f"  {lab}: {len(cs)} days with a published split; community {com}, in-centre {ctc}, "
              f"community share {com/(com+ctc):.4f}; series increment over the same days "
              f"{wk_c:.0f} cases / {wk_d:.0f} deaths")
        print(f"      scaled to the period's {wk_d:.0f} confirmed deaths: community "
              f"{wk_d*com/(com+ctc):.1f}; post-mortem-detected share of the period's "
              f"{wk_c:.0f} cases = {wk_d*com/(com+ctc)/wk_c:.4f}")

print()
print("  cumulative CFR reads for the underreporting nowcast:")
print(f"    published cumulative              {ANCHOR_D}/{ANCHOR_C} = {ANCHOR_D/ANCHOR_C:.4f}")
print(f"    + pending Ituri harmonisation     {(ANCHOR_D+314)}/{ANCHOR_C} = {(ANCHOR_D+314)/ANCHOR_C:.4f}")
print(f"    28-day                            {sum(WD[-4:]):.0f}/{sum(WC[-4:]):.0f} = {sum(WD[-4:])/sum(WC[-4:]):.4f}")
lagC = sum(WC[-4:]) - 3 * WC[-1] / 7 + 3 * WC[-5] / 7
print(f"    28-day, cases lagged 3 days       {sum(WD[-4:]):.0f}/{lagC:.0f} = {sum(WD[-4:])/lagC:.4f}")
print(f"    14-day                            {sum(WD[-2:]):.0f}/{sum(WC[-2:]):.0f} = {sum(WD[-2:])/sum(WC[-2:]):.4f}")
print(f"    last 7 days                       {WD[-1]:.0f}/{WC[-1]:.0f} = {WD[-1]/WC[-1]:.4f}")
print(f"    outcome-known (D/(D+R))           {ANCHOR_D}/({ANCHOR_D}+{int(Ri(ANCHOR))}) = "
      f"{ANCHOR_D/(ANCHOR_D+Ri(ANCHOR)):.4f}  (recoveries lag -> upper bound)")
print(f"    suspected cases in isolation at the anchor: {ISO[ANCHOR]}; unresolved confirmed cases "
      f"{ANCHOR_C-ANCHOR_D-int(Ri(ANCHOR))}")

print()
print("=" * 78)
print("5. SCORE OF THE PREVIOUS COMBINED RUNS")
print("=" * 78)
QC = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


def pct(x, qs):
    if x <= qs[0]:
        return 5.0 * x / qs[0] if qs[0] else 0.0
    if x >= qs[-1]:
        return 95.0
    for i in range(len(qs) - 1):
        if qs[i] <= x <= qs[i + 1]:
            f = (x - qs[i]) / (qs[i + 1] - qs[i])
            return QL[i] + f * (QL[i + 1] - QL[i])


print("  (a) run 2026-11-10, anchor 2026-11-07, +1 = 2026-11-15, 8-day block 11-08..11-15:")
print("      NOW FULLY OBSERVED.")
prev10 = list(csv.DictReader(open(PREV / "numbers" / "2026-11-10_full.csv")))
for metric, f in (("cases", Ci), ("deaths", Di)):
    row = [r for r in prev10 if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[c]) for c in QC]
    obs = f(dt.date(2026, 11, 15)) - f(dt.date(2026, 11, 7))
    print(f"    {metric:7s} median {qs[9]:.0f}, 90% [{qs[0]:.0f}, {qs[-1]:.0f}]; observed {obs:.0f}"
          f" -> percentile {pct(obs, qs):.1f}")
print("  (b) run 2026-11-10, +2 = 2026-11-22 (7-day block 11-16..11-22), 5 of 7 days observed:")
for metric, f in (("cases", Ci), ("deaths", Di)):
    row = [r for r in prev10 if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+2"][0]
    qs = [float(row[c]) for c in QC]
    obs5 = f(ANCHOR) - f(dt.date(2026, 11, 15))
    print(f"    {metric:7s} median {qs[9]:.0f}; observed 5 d = {obs5:.0f}; 7-day estimate "
          f"{obs5*7/5:.1f} -> percentile {pct(obs5*7/5, qs):.1f}")
print("  (c) run 2026-11-17, anchor 2026-11-14, +1 = 2026-11-22, 8-day block 11-15..11-22,")
print("      6 of 8 days observed (11-15..11-20):")
prev17 = list(csv.DictReader(open(PREV / "numbers" / "2026-11-17_full.csv")))
for metric, f in (("cases", Ci), ("deaths", Di)):
    row = [r for r in prev17 if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[c]) for c in QC]
    obs6 = f(ANCHOR) - f(dt.date(2026, 11, 14))
    flat = obs6 * 8 / 6
    # trend extrapolation: continue the last-3-day mean for the two missing days
    l3 = (f(ANCHOR) - f(ANCHOR - dt.timedelta(3))) / 3.0
    trend = obs6 + 2 * l3
    print(f"    {metric:7s} median {qs[9]:.0f}, 90% [{qs[0]:.0f}, {qs[-1]:.0f}]; observed 6 d = "
          f"{obs6:.0f}")
    print(f"            flat 8-day extrapolation {flat:.1f} -> percentile {pct(flat, qs):.1f}; "
          f"last-3-day-rate extrapolation {trend:.1f} -> percentile {pct(trend, qs):.1f}")
print("  (d) run 2026-11-17 cumulative +1 medians vs the series at the anchor:")
print("      series 2026-11-20 = {} cases / {} deaths; published +1 (2026-11-22) cumulative "
      "medians {}".format(ANCHOR_C, ANCHOR_D,
                          [r["median"] for r in prev17 if r["type"] == "cumulative"
                           and r["horizon"] == "+1"]))

print("  (e) turning points of the 2026-11-17 run, scored on ITS OWN convention")
print("      (weekly-equivalent reported flow of the +1 block against its fixed level, delta 0.045);")
print("      the block is 6/8 observed, so both extrapolations are shown:")
LEVEL_PREV_C, LEVEL_PREV_D = 457.79, 236.92
C_PREV_C, C_PREV_D = -0.00722, -0.00522
for metric, f, lvl, cc in (("cases", Ci, LEVEL_PREV_C, C_PREV_C),
                           ("deaths", Di, LEVEL_PREV_D, C_PREV_D)):
    obs6 = f(ANCHOR) - f(dt.date(2026, 11, 14))
    l3 = (f(ANCHOR) - f(ANCHOR - dt.timedelta(3))) / 3.0
    for nm, blk in (("flat", obs6 * 8 / 6), ("last-3-day rate", obs6 + 2 * l3)):
        wkeq = blk * 7 / 8
        lg = math.log(wkeq / lvl) / (8 / 7)
        cont = abs(lg - cc) <= 0.045
        plat = (not cont) and abs(lg) <= 0.045
        reg = "continued_trend" if cont else ("plateau" if plat else
                                              ("peak_decline" if lg < cc else "reacceleration"))
        print(f"    {metric:7s} [{nm:15s}] 8-day block {blk:6.1f} (weekly-equivalent {wkeq:6.1f}); "
              f"lg = {lg:+.4f}/wk vs C = {cc:+.4f} -> {reg}")
tp = list(csv.DictReader(open(PREV / "turning_points" / "2026-11-17_full.csv")))
for metric in ("cases", "deaths"):
    pr = {r["event"]: r["probability"] for r in tp if r["metric"] == metric and r["horizon"] == "+1"}
    print(f"    {metric:7s} previous +1 probabilities: {pr}")
print("  (f) spillover: previous ANY_NEIGHBOUR imported by 2026-11-22 (+1) = " +
      [r["probability"] for r in csv.DictReader(open(PREV / "spread" / "2026-11-17_full.csv"))
       if r["neighbour_country"] == "ANY_NEIGHBOUR" and r["event"] == "imported_case"
       and r["horizon"] == "+1"][0])
print("      Observed: no confirmed BDBV case in any of DRC's nine land neighbours through "
      f"{ANCHOR}.")
dd = sorted(k for k in D if D[k] and k >= dt.date(2026, 11, 14))
print("  (g) harmonisation: deaths daily increments " + str(dd[0]) + ".." + str(dd[-1]) + " = " +
      ", ".join(str(D[b] - D[a]) for a, b in zip(dd[:-1], dd[1:])) +
      " -> still NO +314 step, 21 reporting days after N°169.")

print()
print("=" * 78)
print("6. UGANDA SERIES (in-repo) AND CROSS-BORDER WEIGHTS")
print("=" * 78)
ug = list(csv.DictReader(open(ROOT / "data/processed/uganda/numerical_data_uganda_cases.csv")))
ugm = json.load(open(ROOT / "data/processed/uganda/numerical_data_uganda_metadata.json"))
print(f"  Uganda cumulative confirmed {ugm['latest_cumulative_confirmed_cases']}, dashboard as of "
      f"{ugm['dashboard_as_of_date']}, last day with a new case "
      f"{max(r['date'] for r in ug if int(r['new_confirmed_cases'])>0)}")
snap = list(csv.DictReader(open(ROOT / "data/processed/uganda/numerical_data_uganda_numerical_values.csv")))[-1]
print(f"  Uganda snapshot {snap['date']}: imported {snap['imported_cases']}, local {snap['local_cases']}, "
      f"deaths {snap['cumulative_deaths']}, travellers screened {snap['travellers_screened']}")
days_zero = (ANCHOR - dt.date(2026, 6, 21)).days
print(f"  days since the last confirmed case in any DRC land neighbour (Uganda, 2026-06-21): "
      f"{days_zero} = {days_zero/7:.1f} weeks")
print(f"  DRC confirmed cases reported since then: {ANCHOR_C - Ci(dt.date(2026,6,21)):.0f}")
print("  DRC->Uganda point-of-entry passengers (README_bdbv2026_mobility_data.md, Imperial MRC GIDA,")
print("  18 May 2026): Ariwara/Odramacaku 448/day, Aru/Vurra 566, Binza/Busanza 131,")
print("  Boga/Ntoroko 264, Kamango/Busunga 1308, Mahagi/Goli 593, Mutwanga/Mpondwe 1047; total 4357/day.")
# exposure-weighted zero-record weeks
zero_start = dt.date(2026, 6, 22)
expo, d = 0.0, ANCHOR
while d - dt.timedelta(days=7) >= zero_start - dt.timedelta(days=1):
    expo += wk(Ci, d) / wk(Ci, ANCHOR)
    d -= dt.timedelta(days=7)
tail = (d - zero_start).days + 1
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, ANCHOR))
print(f"  exposure-weighted zero-record weeks (each week weighted by its DRC case flow relative "
      f"to the anchor week): {expo:.2f}")
print()
print("done.")
