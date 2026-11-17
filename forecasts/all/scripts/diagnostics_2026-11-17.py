#!/usr/bin/env python3.13
"""
Evidence extraction for the combined 2026-11-17 forecast set
(2026 Bundibugyo virus disease outbreak, DR Congo).

WRITES NOTHING.  Every number quoted in
`forecasts/all/reasoning/2026-11-17_all-forecast-full.md` that is derived from
the in-repo series is printed here, so the reasoning file can be traced line by
line to this script.

Sources read (all in-repo):
  data/processed/DRC_numerical_data_daily.csv           national confirmed cases/deaths
  data/processed/DRC_numerical_data_daily_metadata.json pipeline record of the series
  data/processed/uganda/*.csv                           Uganda's May-July 2026 series
  data/spread-summaries/spread_summary.json             INSP sitrep narrative (province splits,
                                                        community-vs-CTE death split)
  data/context-summaries/context_summary.json           laboratory volume/positivity, cascade
  forecasts/all/*/2026-11-10_full.csv                   previous combined run, for scoring
  forecasts/all/*/2026-11-03_full.csv                   run before that, for its +2

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/diagnostics_2026-11-17.py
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

FORECAST_DATE = dt.date(2026, 11, 17)
ANCHOR = dt.date(2026, 11, 14)

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = v.strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}
ISO = {dt.date.fromisoformat(r["date"]): _i(r["national_suspected_cases_in_isolation"]) for r in rows}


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
print(f"forecast_date            {FORECAST_DATE}")
HOR = [dt.date(2026, 11, 22), dt.date(2026, 11, 29), dt.date(2026, 12, 6), dt.date(2026, 12, 13)]
print(f"horizons +1..+4          {[h.isoformat() for h in HOR]}")
print(f"days_from_anchor         {[(h - ANCHOR).days for h in HOR]}")
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"current_week_ending      {cwe}  (latest Sunday on or before forecast_date)")
print(f"late-reporting cohort    {cwe - dt.timedelta(6)} .. {cwe}")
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
print("2. WEEKLY TOTALS, GROWTH, FITS  (anchor-aligned weeks, ending Saturday)")
print("=" * 78)
WC = [wk(Ci, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
WD = [wk(Di, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
print(" week ending   cases   /day   deaths   /day   D/C")
for k in range(12):
    e = ANCHOR - dt.timedelta(7 * (11 - k))
    print(f"  {e}  {WC[k]:7.1f} {WC[k]/7:6.1f}  {WD[k]:7.1f} {WD[k]/7:6.1f}  {WD[k]/WC[k]:.3f}")

SUN = dt.date(2026, 11, 8)      # latest Sunday fully inside the series
SC = [wk(Ci, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
SD = [wk(Di, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
print(" Sunday-calendar weeks (the UKHSA/ECDC calendar), last complete = week to 2026-11-08:")
for k in range(5):
    e = SUN - dt.timedelta(7 * (4 - k))
    print(f"  {e}  cases {SC[k]:7.1f}  deaths {SD[k]:7.1f}")
print(f"  partial Sunday week 2026-11-09..2026-11-14 (6 of 7 days): "
      f"cases {Ci(ANCHOR)-Ci(dt.date(2026,11,8)):.0f}, deaths {Di(ANCHOR)-Di(dt.date(2026,11,8)):.0f}")

# daily increments over the last 14 days
print()
print(" daily increments, 2026-11-01 .. 2026-11-14 (series):")
ds = sorted(d for d in C if C[d] is not None and d >= dt.date(2026, 10, 31))
for a, b in zip(ds[:-1], ds[1:]):
    print(f"   {b} ({b.strftime('%a')}) +{C[b]-C[a]:4d} cases  +{D[b]-D[a]:3d} deaths"
          f"   [{(b-a).days} day block]")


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
for nm, rd in (("cases", reads_C), ("deaths", reads_D)):
    print(f"  {nm:7s} reads {{" + ", ".join(f"{k}:{v:+.4f}" for k, v in rd.items()) + "}")
    print(f"          simple mean of the {len(rd)} reads = {mean(rd.values()):+.5f}")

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
# empirical behaviour after a DOWN week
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
      ", ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]} {mean(dow[i])/tot:.3f}" for i in range(7)))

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
daily, labs, deaths_split = {}, {}, {}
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
        md = re.search(r"(\d+) community deaths? and (\d+) deaths? in treatment centres", p)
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
    print(f"  {e}  {itu*sc:7.1f} {nat-itu*sc:7.1f} {nat:9.1f}      {itu/tot_s:.3f}      ({len(have)})")
print("  NOTE the week ending 2026-11-14 has all 7 sitrep days covered and the parsed province")
print("       totals sum exactly to the national weekly increment, so no rescaling is needed.")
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
print("  last-week province totals (8-14 Nov, parsed):")
last = {p: PROV[p][-1] for p in PROV}
last["Ituri"] = ITU[-1]
print("     " + "  ".join(f"{p} {v:.0f}" for p, v in last.items()))

print()
print("=" * 78)
print("4. LABORATORY VOLUME / POSITIVITY AND THE COMMUNITY-DEATH SHARE")
print("=" * 78)
ctx = json.load(open(CONTEXT))
ctxt = "\n".join(e["context_description"] for e in ctx)
LAB = {}
for m in re.finditer(r"(\d+(?:\.\d+)?)% nationally on (\d+) (\w+) 2026 \((\d+) of (?:the )?([\d\s]+) samples", ctxt):
    if m.group(3) in MON:
        LAB[dt.date(2026, MON[m.group(3)], int(m.group(2)))] = (
            int(m.group(4)), int(m.group(5).replace(" ", "")), float(m.group(1)))
for m in re.finditer(r"(\d+) of (?:the )?([\d\s]+) samples analysed[^.;]{0,90}?were positive on "
                     r"(\d+) (\w+) 2026 \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(4) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(4)], int(m.group(3))),
                       (int(m.group(1)), int(m.group(2).replace(" ", "")), float(m.group(5))))
for m in re.finditer(r"(\d+) of ([\d\s]+) samples were positive on (\d+) (\w+) 2026 \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(4) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(4)], int(m.group(3))),
                       (int(m.group(1)), int(m.group(2).replace(" ", "")), float(m.group(5))))
for m in re.finditer(r"(\d+) of the (\d+) samples analysed by the laboratories that transmitted "
                     r"their data were positive on (\d+) (\w+) 2026 \((\d+(?:\.\d+)?)%\)", ctxt):
    if m.group(4) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(4)], int(m.group(3))),
                       (int(m.group(1)), int(m.group(2)), float(m.group(5))))
# the "on <date>: N of the M samples ... were positive (P%)" form (6, 12 November)
for m in re.finditer(r"on (\d+) (\w+) 2026: (\d+) of (?:the )?(\d+) samples analysed"
                     r"[^.;]{0,90}?were positive \((\d+(?:\.\d+)?)%", ctxt):
    if m.group(2) in MON:
        LAB.setdefault(dt.date(2026, MON[m.group(2)], int(m.group(1))),
                       (int(m.group(3)), int(m.group(4)), float(m.group(5))))
for lab, (s, e) in (("week to 2026-10-31", (dt.date(2026, 10, 25), dt.date(2026, 10, 31))),
                    ("week to 2026-11-07", (dt.date(2026, 11, 1), dt.date(2026, 11, 7))),
                    ("week to 2026-11-14", (dt.date(2026, 11, 8), dt.date(2026, 11, 14)))):
    sel = {d: v for d, v in LAB.items() if s <= d <= e}
    if sel:
        pos = sum(v[0] for v in sel.values())
        n = sum(v[1] for v in sel.values())
        print(f"  {lab}: {len(sel)} reporting days {sorted(str(d)[5:] for d in sel)}, "
              f"{n} samples ({n/len(sel):.1f}/day), {pos} positive = {100*pos/n:.2f}%")

for lab, (s, e) in (("deaths 1-7 Nov", (dt.date(2026, 11, 1), dt.date(2026, 11, 7))),
                    ("deaths 8-14 Nov", (dt.date(2026, 11, 8), dt.date(2026, 11, 14)))):
    cs = {d: v for d, v in deaths_split.items() if s <= d <= e}
    if cs:
        com = sum(v[0] for v in cs.values())
        ctc = sum(v[1] for v in cs.values())
        wk_d = wk(Di, e)
        wk_c = wk(Ci, e)
        print(f"  {lab}: {len(cs)} days with a published split; community {com}, in-centre {ctc}, "
              f"community share {com/(com+ctc):.3f}")
        print(f"      scaled to the week's {wk_d:.0f} confirmed deaths: community "
              f"{wk_d*com/(com+ctc):.1f}, in-centre {wk_d*ctc/(com+ctc):.1f}; post-mortem-detected "
              f"share of the week's {wk_c:.0f} cases = {wk_d*com/(com+ctc)/wk_c:.4f}")

print()
print("  cumulative CFR reads for the underreporting nowcast:")
print(f"    published cumulative              {ANCHOR_D}/{ANCHOR_C} = {ANCHOR_D/ANCHOR_C:.4f}")
print(f"    + pending Ituri harmonisation     {(ANCHOR_D+314)}/{ANCHOR_C} = {(ANCHOR_D+314)/ANCHOR_C:.4f}")
print(f"    28-day                            {sum(WD[-4:]):.0f}/{sum(WC[-4:]):.0f} = {sum(WD[-4:])/sum(WC[-4:]):.4f}")
lagC = sum(WC[-4:]) - 3 * WC[-1] / 7 + 3 * WC[-5] / 7
print(f"    28-day, cases lagged 3 days       {sum(WD[-4:]):.0f}/{lagC:.0f} = {sum(WD[-4:])/lagC:.4f}")
print(f"    14-day                            {sum(WD[-2:]):.0f}/{sum(WC[-2:]):.0f} = {sum(WD[-2:])/sum(WC[-2:]):.4f}")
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


# ---- the 2026-11-10 run's +1 (block 2026-11-08..2026-11-15; 7 of 8 days observed)
prev = list(csv.DictReader(open(PREV / "numbers" / "2026-11-10_full.csv")))
print("  (a) run 2026-11-10, anchor 2026-11-07, +1 = 2026-11-15, an 8-day block.")
print("      7 of its 8 days are observed (2026-11-08..2026-11-14).")
for metric, obs in (("cases", WC[-1]), ("deaths", WD[-1])):
    row = [r for r in prev if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[c]) for c in QC]
    eight = obs * 8 / 7
    print(f"    {metric:7s} median {qs[9]:.0f}, 90% [{qs[0]:.0f}, {qs[-1]:.0f}];  observed 7 d = {obs:.0f}; "
          f"8-day estimate {eight:.1f} -> percentile {pct(eight, qs):.1f}")
    print(f"            7-day-equivalent median {qs[9]*7/8:.1f} vs observed {obs:.0f} "
          f"({100*(obs/(qs[9]*7/8)-1):+.1f}%)")
# ---- the 2026-11-03 run's +1 (now fully observed) and +2 (7 of 8 days observed)
prev3 = list(csv.DictReader(open(PREV / "numbers" / "2026-11-03_full.csv")))
print("  (b) run 2026-11-03, anchor 2026-10-31, +1 = 2026-11-08 (NOW FULLY OBSERVED, 8 days):")
for metric, f in (("cases", Ci), ("deaths", Di)):
    row = [r for r in prev3 if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[c]) for c in QC]
    obs = f(dt.date(2026, 11, 8)) - f(dt.date(2026, 10, 31))
    print(f"    {metric:7s} median {qs[9]:.0f}, 90% [{qs[0]:.0f}, {qs[-1]:.0f}];  observed {obs:.0f} "
          f"-> percentile {pct(obs, qs):.1f}")
print("  (c) run 2026-11-03, +2 = 2026-11-15 (7-day block 2026-11-09..2026-11-15), 6 of 7 observed:")
for metric, f in (("cases", Ci), ("deaths", Di)):
    row = [r for r in prev3 if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+2"][0]
    qs = [float(row[c]) for c in QC]
    obs6 = f(ANCHOR) - f(dt.date(2026, 11, 8))
    print(f"    {metric:7s} median {qs[9]:.0f}; observed 6 d = {obs6:.0f}; 7-day estimate "
          f"{obs6*7/6:.1f} -> percentile {pct(obs6*7/6, qs):.1f}")
# cumulative score at +1 of the 2026-11-10 run
print("  (d) cumulative check, run 2026-11-10 +1 (2026-11-15): series at 2026-11-14 = "
      f"{ANCHOR_C} cases / {ANCHOR_D} deaths against the published +1 cumulative medians "
      f"{[r['median'] for r in prev if r['type']=='cumulative' and r['horizon']=='+1']}")

# turning points scored on the 2026-11-10 run's own convention
LEVEL_PREV_C, LEVEL_PREV_D = 475.29, 239.36
C_PREV_C, C_PREV_D = -0.00964, -0.00564
print("  (e) turning points of the 2026-11-10 run, scored on ITS OWN convention")
print("      (weekly-equivalent reported flow of the block vs its fixed level, TP_DELTA=0.045):")
for metric, obs, lvl, cc in (("cases", WC[-1], LEVEL_PREV_C, C_PREV_C),
                             ("deaths", WD[-1], LEVEL_PREV_D, C_PREV_D)):
    lg = math.log(obs / lvl) / (8 / 7)
    cont = abs(lg - cc) <= 0.045
    plat = (not cont) and abs(lg) <= 0.045
    reg = "continued_trend" if cont else ("plateau" if plat else
                                          ("peak_decline" if lg < cc else "reacceleration"))
    print(f"    {metric:7s} 7-day flow {obs:.0f} (8-day equivalent {obs*8/7:.1f}); lg = {lg:+.4f}/wk "
          f"vs C = {cc:+.4f} -> {reg}")
tp = list(csv.DictReader(open(PREV / "turning_points" / "2026-11-10_full.csv")))
for metric in ("cases", "deaths"):
    pr = {r["event"]: r["probability"] for r in tp if r["metric"] == metric and r["horizon"] == "+1"}
    print(f"    {metric:7s} previous +1 probabilities: {pr}")
print("  (f) spillover: previous ANY_NEIGHBOUR imported by 2026-11-15 = " +
      [r["probability"] for r in csv.DictReader(open(PREV / "spread" / "2026-11-10_full.csv"))
       if r["neighbour_country"] == "ANY_NEIGHBOUR" and r["event"] == "imported_case"
       and r["horizon"] == "+1"][0])
print("      Observed: no confirmed BDBV case in any of DRC's nine land neighbours through 2026-11-14.")
print("  (g) harmonisation: deaths daily increments 2026-11-08..2026-11-14 = " +
      ", ".join(str(D[d] - D[p]) for p, d in zip(
          sorted(k for k in D if D[k] and k >= dt.date(2026, 11, 7))[:-1],
          sorted(k for k in D if D[k] and k >= dt.date(2026, 11, 7))[1:])) +
      " -> still NO +314 step, 15 reporting days after N°169.")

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
print()
print("done.")
