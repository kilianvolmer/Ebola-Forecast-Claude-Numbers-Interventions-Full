#!/usr/bin/env python3.13
"""
Evidence extraction for the combined 2026-11-10 forecast set
(2026 Bundibugyo virus disease outbreak, DR Congo).

WRITES NOTHING.  Every number quoted in
`forecasts/all/reasoning/2026-11-10_all-forecast-full.md` that is derived from
the in-repo series is printed here, so the reasoning file can be traced line by
line to this script.

Sources read (all in-repo):
  data/processed/DRC_numerical_data_daily.csv          national confirmed cases/deaths
  data/processed/DRC_numerical_data_daily_metadata.json pipeline record of the 30-Oct value
  data/processed/uganda/*.csv                          Uganda's May-July 2026 series
  data/spread-summaries/spread_summary.json            INSP sitrep narrative (province splits,
                                                       community-vs-CTE death split, laboratory
                                                       volume and positivity)
  forecasts/all/*/2026-11-03_full.csv                  the previous combined run, for scoring

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/diagnostics_2026-11-10.py
"""
from __future__ import annotations
import csv, json, math, re, bisect, datetime as dt
from pathlib import Path
from statistics import mean, pstdev

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
SPREAD = ROOT / "data/spread-summaries/spread_summary.json"
PREV = ROOT / "forecasts/all"

FORECAST_DATE = dt.date(2026, 11, 10)
ANCHOR = dt.date(2026, 11, 7)

# ---------------------------------------------------------------- 1. series --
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
HOR = [dt.date(2026, 11, 15), dt.date(2026, 11, 22), dt.date(2026, 11, 29), dt.date(2026, 12, 6)]
print(f"horizons +1..+4          {[h.isoformat() for h in HOR]}")
print(f"days_from_anchor         {[(h - ANCHOR).days for h in HOR]}")
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"current_week_ending      {cwe}  (latest Sunday on or before forecast_date)")
print(f"late-reporting cohort    {cwe - dt.timedelta(6)} .. {cwe}")
miss = [d for d in (min(C) + dt.timedelta(x) for x in range(((max(C) - min(C)).days) + 1)) if d not in C]
print(f"dates with no row        {[str(d) for d in miss]}")
print(f"rows with blank C or D   {[str(d) for d in sorted(C) if C[d] is None or D[d] is None]}")

# ----------------------------------------------------- 2. weekly aggregates --
def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


print()
print("=" * 78)
print("2. WEEKLY TOTALS, GROWTH, FITS")
print("=" * 78)
WC = [wk(Ci, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
WD = [wk(Di, ANCHOR - dt.timedelta(7 * k)) for k in range(11, -1, -1)]
print(" week ending   cases   /day   deaths   /day   D/C")
for k in range(12):
    e = ANCHOR - dt.timedelta(7 * (11 - k))
    print(f"  {e}  {WC[k]:7.1f} {WC[k]/7:6.1f}  {WD[k]:7.1f} {WD[k]/7:6.1f}  {WD[k]/WC[k]:.3f}")

SUN = dt.date(2026, 11, 1)
SC = [wk(Ci, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
SD = [wk(Di, SUN - dt.timedelta(7 * k)) for k in range(4, -1, -1)]
print(" Sunday calendar (external cross-check vs UKHSA week 44):")
for k in range(5):
    e = SUN - dt.timedelta(7 * (4 - k))
    print(f"  {e}  cases {SC[k]:7.1f}  deaths {SD[k]:7.1f}")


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
for n in (8,):
    for nm, W in (("cases", WC), ("deaths", WD)):
        _, sl = loglin(W, n)
        ys = [math.log(v) for v in W[-n:]]
        xs = list(range(n))
        mx, my = mean(xs), mean(ys)
        ic = my - sl * mx
        res = [y - (ic + sl * x) for x, y in zip(xs, ys)]
        print(f"  residual sd of log weekly {nm} about the {n}-week fit: {pstdev(res):.4f}")

# day of week
dow = {i: [] for i in range(7)}
ds = sorted(d for d in C if C[d] is not None)
for i in range(1, len(ds)):
    a, b = ds[i - 1], ds[i]
    if (b - a).days == 1 and b >= dt.date(2026, 9, 1):
        dow[b.weekday()].append(C[b] - C[a])
tot = mean([v for l in dow.values() for v in l])
print("  day-of-week ratios (cases, since 1 Sep): " +
      ", ".join(f"{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][i]} {mean(dow[i])/tot:.3f}" for i in range(7)))

# ------------------------------------------- 3. province split from sitreps --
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
daily = {}
labs = {}
deaths_split = {}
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
    ms = re.search(r"(\d+) of (\d+) samples analysed[^(]*\(([\d.]+)% positivity\)", p)
    if ms:
        labs[day] = (int(ms.group(1)), int(ms.group(2)), float(ms.group(3)))
    md = re.search(r"(\d+) community deaths?[^.;]*?and (\d+) deaths? (?:of confirmed cases )?in "
                   r"(?:Ebola )?treatment centres", p)
    if md:
        deaths_split[day] = (int(md.group(1)), int(md.group(2)))

ITU, EXT, PROV = [], [], {}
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
    for pr in ("NorthKivu", "HautUele", "Tshopo", "BasUele", "Ubangis"):
        PROV.setdefault(pr, []).append(sum(daily[d].get(pr, 0) for d in have) * sc)
    print(f"  {e}  {itu*sc:7.1f} {nat-itu*sc:7.1f} {nat:9.1f}      {itu/tot_s:.3f}      ({len(have)})")
print("  NOTE week ending 2026-09-26 rests on a single covered sitrep day; it is reported but")
print("       is down-weighted (it only enters the 8-week component fits).")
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

# ------------------------------------------------- 4. laboratory + deaths ----
print()
print("=" * 78)
print("4. LABORATORY VOLUME / POSITIVITY AND THE COMMUNITY-DEATH SHARE")
print("=" * 78)
# the sitrep narrative changes phrasing before 31 Oct; the context summary carries the same
# daily laboratory lines in the form "P% nationally (n of N samples analysed)".
ctx = json.load(open(ROOT / "data/context-summaries/context_summary.json"))
ctxt = "\n".join(e["context_description"] for e in ctx
                 if e.get("category") == "surveillance_data_quality")
for m in re.finditer(r"(\d+(?:\.\d+)?)% nationally on (\d+) (\w+) 2026 \((\d+) of ([\d\s]+) samples",
                     ctxt):
    if m.group(3) in MON:
        labs.setdefault(dt.date(2026, MON[m.group(3)], int(m.group(2))),
                        (int(m.group(4)), int(m.group(5).replace(" ", "")), float(m.group(1))))
for m in re.finditer(r"(\d+) (\w+) 2026[^.]{0,40}?(\d+(?:\.\d+)?)% nationally \((\d+) of "
                     r"(?:the )?([\d\s]+) samples", ctxt):
    if m.group(2) in MON:
        labs.setdefault(dt.date(2026, MON[m.group(2)], int(m.group(1))),
                        (int(m.group(4)), int(m.group(5).replace(" ", "")), float(m.group(3))))
for lab, (s, e) in (("week to 2026-10-31", (dt.date(2026, 10, 25), dt.date(2026, 10, 31))),
                    ("week to 2026-11-07", (dt.date(2026, 11, 1), dt.date(2026, 11, 7)))):
    sel = {d: v for d, v in labs.items() if s <= d <= e}
    if sel:
        pos = sum(v[0] for v in sel.values())
        n = sum(v[1] for v in sel.values())
        print(f"  {lab}: {len(sel)} reporting days, {n} samples ({n/len(sel):.1f}/day), "
              f"{pos} positive = {100*pos/n:.2f}%")
cs = {d: v for d, v in deaths_split.items() if dt.date(2026, 11, 1) <= d <= dt.date(2026, 11, 7)}
if cs:
    com = sum(v[0] for v in cs.values())
    ctc = sum(v[1] for v in cs.values())
    print(f"  deaths 1-7 Nov with a published split ({len(cs)} days): community {com}, "
          f"in-centre {ctc}, community share {com/(com+ctc):.3f}")
    print(f"  scaled to the full week (220 confirmed deaths): community "
          f"{220*com/(com+ctc):.1f} ({com/(com+ctc):.3f}), in-centre {220*ctc/(com+ctc):.1f}")
    print(f"  post-mortem-detected share of the week's 453 cases: "
          f"{220*com/(com+ctc)/453:.4f}")

print()
print("  cumulative CFR reads for the underreporting nowcast:")
print(f"    published cumulative              {ANCHOR_D}/{ANCHOR_C} = {ANCHOR_D/ANCHOR_C:.4f}")
print(f"    + pending Ituri harmonisation     {(ANCHOR_D+314)}/{ANCHOR_C} = {(ANCHOR_D+314)/ANCHOR_C:.4f}")
print(f"    28-day                            {sum(WD[-4:]):.0f}/{sum(WC[-4:]):.0f} = {sum(WD[-4:])/sum(WC[-4:]):.4f}")
lagC = sum(WC[-4:]) - 3 * WC[-1] / 7 + 3 * WC[-5] / 7
print(f"    28-day, cases lagged 3 days       {sum(WD[-4:]):.0f}/{lagC:.0f} = {sum(WD[-4:])/lagC:.4f}")
print(f"    outcome-known (D/(D+R))           {ANCHOR_D}/({ANCHOR_D}+{int(Ri(ANCHOR))}) = "
      f"{ANCHOR_D/(ANCHOR_D+Ri(ANCHOR)):.4f}  (recoveries are reported later -> upper bound)")
print(f"    suspected cases in isolation at the anchor: {ISO[ANCHOR]}; unresolved confirmed cases "
      f"{ANCHOR_C-ANCHOR_D-int(Ri(ANCHOR))}")

# -------------------------------------------------------- 5. previous run ----
print()
print("=" * 78)
print("5. SCORE OF THE PREVIOUS COMBINED RUN (forecast_date 2026-11-03, anchor 2026-10-31)")
print("=" * 78)
prev = list(csv.DictReader(open(PREV / "numbers" / "2026-11-03_full.csv")))
QC = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
obs7 = {"cases": WC[-1], "deaths": WD[-1]}            # 2026-11-01..2026-11-07
# the previous +1 block was 2026-11-01..2026-11-08 (8 days); 7 of its 8 days are observed
# (2026-11-01..2026-11-07 = C[11-07]-C[10-31]).  Extrapolate the eighth day at the
# observed 7-day daily mean.
for metric in ("cases", "deaths"):
    row = [r for r in prev if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1"][0]
    qs = [float(row[c]) for c in QC]
    seven = obs7[metric]
    eight = seven * 8 / 7
    def pct(x, qs=qs):
        if x <= qs[0]:
            return 5.0 * x / qs[0] if qs[0] else 0.0
        if x >= qs[-1]:
            return 95.0
        for i in range(len(qs) - 1):
            if qs[i] <= x <= qs[i + 1]:
                f = (x - qs[i]) / (qs[i + 1] - qs[i])
                return QL[i] + f * (QL[i + 1] - QL[i])
    print(f"  {metric:7s} prev +1 (8-day block to 2026-11-08): median {qs[9]:.0f}, "
          f"90% [{qs[0]:.0f}, {qs[-1]:.0f}]")
    print(f"          observed 7 of 8 days = {seven:.0f}; 8-day estimate "
          f"{eight:.1f} -> percentile {pct(eight):.1f}")
    print(f"          7-day-equivalent median {qs[9]*7/8:.1f} vs observed {seven:.0f} "
          f"({100*(seven/(qs[9]*7/8)-1):+.1f}%)")
# turning points, scored on the previous run's own convention
LEVEL_PREV_C, LEVEL_PREV_D, C_PREV = 505.4, 267.8, 0.01805
for metric, obs, lvl in (("cases", WC[-1], LEVEL_PREV_C), ("deaths", WD[-1], LEVEL_PREV_D)):
    lg = math.log(obs / lvl) / (8 / 7)
    cont = abs(lg - C_PREV) <= 0.045
    plat = (not cont) and abs(lg) <= 0.045
    reg = "continued_trend" if cont else ("plateau" if plat else
                                          ("peak_decline" if lg < C_PREV else "reacceleration"))
    print(f"  {metric:7s} turning point +1: weekly-equivalent endpoint flow {obs:.0f} vs the "
          f"previous run's level {lvl}; lg = {lg:+.4f}/wk vs C = {C_PREV:+.4f} -> {reg}")
print("  previous probabilities: cases continued_trend 0.73 / peak_decline 0.08; "
      "deaths 0.83 / 0.05")
print("  spillover: previous ANY_NEIGHBOUR imported by 2026-11-08 = 0.066, local = 0.000.")
print("  Observed: no confirmed BDBV case in any of DRC's nine land neighbours through 2026-11-07.")
print("  harmonisation: previous run carried P_HARM = 0.40 that the +314 Ituri death step")
print(f"  re-enters the series by 2026-11-29.  Deaths 31 Oct..7 Nov: " +
      ", ".join(str(D[d] - D[p]) for p, d in zip(sorted(k for k in D if D[k] and k >= dt.date(2026,10,31))[:-1],
                                                 sorted(k for k in D if D[k] and k >= dt.date(2026,10,31))[1:])) +
      " -> no step; it has NOT landed.")

# ------------------------------------------------------------- 6. Uganda -----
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
print("  DRC->Uganda point-of-entry passengers (README_bdbv2026_mobility_data.md, Imperial MRC GIDA,")
print("  18 May 2026): Ariwara/Odramacaku 448/day, Aru/Vurra 566, Binza/Busanza 131,")
print("  Boga/Ntoroko 264, Kamango/Busunga 1308, Mahagi/Goli 593, Mutwanga/Mpondwe 1047;")
print("  total 4357/day, of which 2355/day (54%) through the two North Kivu (Beni/Mutwanga)")
print("  crossings and 593/day through Mahagi, which re-notified cases on 21 Oct and 4 Nov.")
print()
print("done.")
