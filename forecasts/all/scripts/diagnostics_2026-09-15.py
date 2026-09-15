#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) BDBV forecast set, run date 2026-09-15.

IN-REPO SOURCES (the only source of outbreak figures)
  data/processed/DRC_numerical_data_daily.csv          national cumulative confirmed cases/deaths, daily (to 2026-09-12)
  data/processed/DRC_numerical_data_daily_metadata.json provenance of the 09-11/09-12 rows (INSP sitrep n 120/121 fallback)
  data/spread-summaries/spread_summary.json            INSP sitreps n 001-121 + WHO external sitrep 17 verbatim; national and provincial
  data/npi-summaries/npi_summary.json                  daily provincial laboratory throughput/positivity; points of entry
  data/context-summaries/context_summary.json          contact follow-up, community deaths, bed occupancy, POE completeness, alerts
  data/pharma-summaries/pharma_summary.json            vaccine/therapeutic status (ERVEBO not cross-protective: WHO guidance, in-repo)
  data/processed/uganda/*.csv                          Uganda snapshot (20 cases / 2 deaths, dashboard 2026-07-28)

EXTERNAL SOURCES -- METHOD AND PARAMETERS ONLY (never outbreak figures)
  generation interval gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
  R = 1/M(-r) = (1 + r/b)^a                        Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  BDBV CFR band                                    MacNeil EID 2010;16:1969 (Bundibugyo 2007, 17/43 confirmed acute = 39.5 %)
                                                   Kratz PLOS ONE 2015;10:e0129333 (Isiro 2012, 13/38 lab-confirmed = 34.2 %,
                                                   34/62 all clinical = 54.8 %)
  baseline > Gompertz; ensemble w~0.8-0.9 baseline  medRxiv 2026, doi 10.64898/2026.07.28.26359159 (rolling-origin evaluation
    for cases, w~0.5-0.6 for deaths; 21 d the       on THIS outbreak's own daily surveillance data)
    longest routine operational horizon
  right-truncation / ONYR nowcasting                Hoehle & an der Heiden, Biometrics 2014;70:993-1002; epinowcast baselinenowcast
                                                    (CRAN); Nowcast-It, Viruses 2025;17:1598 doi 10.3390/v17121598
  linked daily-hazard spillover model, 12-wk horizon Chamla et al., Lancet Infect Dis 2026, doi 10.1016/S1473-3099(26)00320-8
  importation risk = P(export) x destination        Gomes et al., PLOS Currents Outbreaks 2014,
    detection capacity                              doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5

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

# ------------------------------------------------- 2. sitrep-derived dailies
# national new cases, community post-mortem-swab deaths, intra-CTE deaths,
# then provincial new confirmations: Ituri, North Kivu, Haut-Uele, Tshopo,
# Bas-Uele, Sud Ubangi.  Every number quoted from spread_summary.json.
SITREP = OrderedDict([
    # ---- carried from the previous run (sitreps n 102-114), used by the fits
    ("2026-08-24", (72, None, None, None, None, None, None, 1, 0)),
    ("2026-08-25", (57, 11, 18, None, None, None, None, 0, 0)),
    ("2026-08-26", (81, None, None, None, None, None, 2, 0, 0)),
    ("2026-08-27", (69, None, None, None, None, None, 2, 0, 0)),
    ("2026-08-28", (82, None, None, None, None, None, 0, 0, 0)),
    ("2026-08-29", (96, 41, 8, 61, 28, 7, 0, 0, 0)),
    ("2026-08-30", (59, 19, 20, 44, 8, 6, 0, 1, 0)),
    ("2026-08-31", (86, 43, 14, 49, 32, 5, 0, 0, 0)),
    ("2026-09-01", (64, 25, 7, 39, 20, 4, 1, 0, 0)),
    ("2026-09-02", (92, 24, 9, 60, 25, 5, 2, 0, 0)),
    ("2026-09-03", (94, 17, 6, 60, 25, 9, 0, 0, 0)),
    ("2026-09-04", (86, 30, 9, 53, 31, 2, 0, 0, 0)),
    ("2026-09-05", (82, 32, 9, 49, 31, 2, 0, 0, 0)),
    # ---- THE NEW WEEK.  09-06 from WHO external sitrep 17 (data as of 6 Sep,
    #      6 686 / 3 226); its provincial split is the cumulative difference
    #      (verified below).  09-07..09-12 from INSP sitreps n 116-121.
    ("2026-09-06", (82, None, None, 39, 39, 4, 0, 0, 0)),
    ("2026-09-07", (71, 31, 10, 41, 27, 3, 0, 0, 0)),
    ("2026-09-08", (86, 19, 24, 55, 27, 2, 2, 0, 0)),
    ("2026-09-09", (99, 29, 10, 47, 46, 6, 0, 0, 0)),
    ("2026-09-10", (80, 31, 18, 30, 43, 6, 0, 0, 1)),
    ("2026-09-11", (91, 32, 7, 33, 50, 6, 1, 1, 0)),
    ("2026-09-12", (87, 28, 10, 44, 37, 3, 3, 0, 0)),
])
PROVN = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]

# provincial cumulatives at the week boundaries (INSP n 114 and n 121)
PROV_0905 = dict(Ituri=5326, NorthKivu=1000, HautUele=249, Tshopo=22,
                 SouthKivu=3, BasUele=4, SudUbangi=0)
PROV_0912 = dict(Ituri=5615, NorthKivu=1269, HautUele=279, Tshopo=28,
                 SouthKivu=3, BasUele=5, SudUbangi=1)
PROVD_0905 = dict(Ituri=2398, NorthKivu=659, HautUele=105, Tshopo=9,
                  SouthKivu=1, BasUele=3, SudUbangi=0)
PROVD_0912 = dict(Ituri=2559, NorthKivu=786, HautUele=115, Tshopo=10,
                  SouthKivu=1, BasUele=3, SudUbangi=1)

# daily laboratory throughput / positives  (npi_summary.json national record)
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
    # ---- the new week (INSP n 116-119).  No national laboratory table was
    #      published for 11 or 12 September, so the window is 4 days.
    ("2026-09-07", dict(Ituri=(41, 279), NorthKivu=(27, 174), HautUele=(3, 19), Tshopo=(0, 6), BasUele=(0, 3))),
    ("2026-09-08", dict(Ituri=(55, 338), NorthKivu=(27, 137), HautUele=(2, 3), Tshopo=(2, 27), BasUele=(0, 2))),
    ("2026-09-09", dict(Ituri=(47, 312), NorthKivu=(46, 139), HautUele=(6, 21), Tshopo=(0, 5), BasUele=(0, 11), SouthKivu=(0, 8))),
    ("2026-09-10", dict(Ituri=(30, 294), NorthKivu=(43, 136), HautUele=(6, 236), Tshopo=(0, 3), BasUele=(0, 3), SudUbangi=(1, 1))),
])

# documented retrospective / harmonisation components stripped from the fits
RETRO = {"2026-07-22": (272, 174), "2026-07-27": (0, 11), "2026-07-30": (0, 7),
         "2026-08-02": (5, 13), "2026-08-04": (0, -2), "2026-08-15": (1, 0),
         "2026-08-19": (1, 0), "2026-08-22": (1, 0)}

ANCHOR = D("2026-09-12")
FCAST = D("2026-09-15")
PRIOR_ANCHOR = D("2026-09-05")

line = "=" * 78
print(line); print("SHARED FRAME"); print(line)
print(f"forecast_date  {FCAST} ({FCAST.strftime('%A')})")
print(f"anchor_date    {ANCHOR} ({ANCHOR.strftime('%A')})")
print(f"DRC anchor     cases={cases[ANCHOR]}  deaths={deaths[ANCHOR]}  "
      f"crude CFR={deaths[ANCHOR]/cases[ANCHOR]:.4%}")
print(f"provincial sum cases={sum(PROV_0912.values())}  deaths={sum(PROVD_0912.values())}")
assert sum(PROV_0912.values()) == cases[ANCHOR], "provincial case sum != anchor"
assert sum(PROVD_0912.values()) == deaths[ANCHOR], "provincial death sum != anchor"
print("  -> provincial sums reproduce the anchor EXACTLY for both metrics (7 provinces)")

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
        print(f"  {ds}  CSV delta {delta:4d}   sitrep {tup[0]:4d}{flag}")
print(f"  mismatches: {bad}")

print(); print(line); print("RECONCILIATION 2  death route split vs CSV death deltas"); print(line)
bad2 = 0
for ds, tup in SITREP.items():
    d = D(ds); prev = d - dt.timedelta(days=1)
    if tup[1] is None or d not in deaths or prev not in deaths:
        continue
    delta = deaths[d] - deaths[prev]
    tot = tup[1] + tup[2]
    flag = "" if delta == tot else f"  <<< MISMATCH {tup[1]}+{tup[2]}={tot}"
    if flag: bad2 += 1
    print(f"  {ds}  CSV delta {delta:3d}  community {tup[1]:3d} + CTE {tup[2]:3d} = {tot:3d}{flag}")
print(f"  mismatches: {bad2}")

print(); print(line); print("RECONCILIATION 3  provincial dailies vs provincial cumulative movement"); print(line)
for j, p in enumerate(PROVN):
    s = sum(SITREP[ds][3 + j] or 0 for ds in SITREP if D(ds) > PRIOR_ANCHOR)
    mv = PROV_0912[p] - PROV_0905[p]
    print(f"  {p:10s} sum of dailies 09-06..09-12 = {s:4d}   cumulative movement = {mv:4d}"
          f"   {'OK' if s == mv else '<<< MISMATCH'}")

# --------------------------------------------------- 4. weekly organic rates
def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)

print(); print(line); print("WEEKLY REPORTED / ORGANIC CONFIRMED (week ending Sunday)"); print(line)
weeks = OrderedDict()
ds_all = sorted(cases)
for d in ds_all:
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

# ------------------------------------------------------- 5. log-linear fits
GI_MEAN, GI_SD = 15.3, 9.3
GI_A = (GI_MEAN / GI_SD) ** 2
GI_B = GI_MEAN / GI_SD ** 2

def Rt_from_r(r):
    """Wallinga & Lipsitch 2007, gamma generation interval: R = (1 + r/b)^a."""
    return (1.0 + r / GI_B) ** GI_A

def loglin(series, window, end):
    """OLS of log(daily organic incidence) on day, last `window` days ending `end`."""
    xs, ys = [], []
    for k in range(window):
        d = end - dt.timedelta(days=window - 1 - k)
        prev = d - dt.timedelta(days=1)
        if d not in series or prev not in series:
            return None
        v = series[d] - series[prev]
        rc = RETRO.get(str(d), (0, 0))
        v -= rc[0] if series is cases else rc[1]
        if v <= 0:
            v = 0.5
        xs.append(float(k)); ys.append(math.log(v))
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - r * mx
    resid = [y - (a + r * x) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    return r, se

print(); print(line); print("LOG-LINEAR FITS on log organic daily incidence, ending 2026-09-12"); print(line)
print(f"{'win':>4} {'r cases':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6} | "
      f"{'r deaths':>9} {'s.e.':>8} {'x/wk':>7} {'Rt':>6}")
for w in (7, 10, 12, 14, 17, 21, 28, 35, 42):
    fc = loglin(cases, w, ANCHOR); fd = loglin(deaths, w, ANCHOR)
    if not fc or not fd:
        continue
    print(f"{w:4d} {fc[0]:+9.4f} {fc[1]:8.4f} {math.exp(7*fc[0]):7.3f} {Rt_from_r(fc[0]):6.2f} | "
          f"{fd[0]:+9.4f} {fd[1]:8.4f} {math.exp(7*fd[0]):7.3f} {Rt_from_r(fd[0]):6.2f}")

# ------------------------------------------------------ 6. component rates
print(); print(line); print("COMPOSITION: Ituri vs extension, 6-day windows a week apart"); print(line)
W_PREV = [D("2026-08-31") + dt.timedelta(days=k) for k in range(6)]   # 31 Aug - 5 Sep
W_NOW = [D("2026-09-07") + dt.timedelta(days=k) for k in range(6)]    # 7 Sep - 12 Sep

def comp(win, idx):
    return sum(SITREP[str(d)][idx] or 0 for d in win) / len(win)

comps = {"Ituri": 3, "NorthKivu": 4, "HautUele": 5, "Tshopo": 6, "BasUele": 7, "SudUbangi": 8}
print(f"{'component':>12} {'31Aug-5Sep':>11} {'7-12 Sep':>10} {'r/day(7d)':>10} {'x/week':>8} {'Rt':>6}")
rates = {}
for k, idx in comps.items():
    a, b = comp(W_PREV, idx), comp(W_NOW, idx)
    r = math.log(max(b, 0.1) / max(a, 0.1)) / 7.0
    rates[k] = (a, b, r)
    print(f"{k:>12} {a:11.2f} {b:10.2f} {r:+10.4f} {math.exp(7*r):8.3f} {Rt_from_r(r):6.2f}")
ext_a = sum(comp(W_PREV, comps[k]) for k in ("NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"))
ext_b = sum(comp(W_NOW, comps[k]) for k in ("NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"))
r_ext = math.log(ext_b / ext_a) / 7.0
r_it = rates["Ituri"][2]
nat_a = rates["Ituri"][0] + ext_a; nat_b = rates["Ituri"][1] + ext_b
r_nat = math.log(nat_b / nat_a) / 7.0
print(f"{'EXTENSION':>12} {ext_a:11.2f} {ext_b:10.2f} {r_ext:+10.4f} {math.exp(7*r_ext):8.3f} {Rt_from_r(r_ext):6.2f}")
print(f"{'NATIONAL':>12} {nat_a:11.2f} {nat_b:10.2f} {r_nat:+10.4f} {math.exp(7*r_nat):8.3f} {Rt_from_r(r_nat):6.2f}")
w_it = rates["Ituri"][1] / nat_b
print(f"\n  incidence-weighted anchor rate = {w_it:.4f}*({r_it:+.4f}) + {1-w_it:.4f}*({r_ext:+.4f})"
      f" = {w_it*r_it + (1-w_it)*r_ext:+.5f}/day"
      f"  -> x{math.exp(7*(w_it*r_it+(1-w_it)*r_ext)):.3f}/week, Rt={Rt_from_r(w_it*r_it+(1-w_it)*r_ext):.3f}")

# ------------------------------------------------------- 7. laboratory read
print(); print(line); print("LABORATORY CONTROL  (positives / samples, per province per day)"); print(line)
def labwin(dates):
    out = {}
    for ds in dates:
        for p, (pos, n) in LAB.get(ds, {}).items():
            a = out.setdefault(p, [0, 0]); a[0] += pos; a[1] += n
    tot = [sum(v[0] for v in out.values()), sum(v[1] for v in out.values())]
    out["NATIONAL"] = tot
    return out, len(dates)

prev_lab, np_ = labwin([str(D("2026-08-31") + dt.timedelta(days=k)) for k in range(6)])
now_lab, nn_ = labwin([str(D("2026-09-07") + dt.timedelta(days=k)) for k in range(4)])
print(f"{'province':>12} | {'31Aug-5Sep samples/d':>21} {'pos%':>7} | {'7-10 Sep samples/d':>19} {'pos%':>7}")
for p in ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "NATIONAL"]:
    a = prev_lab.get(p, [0, 0]); b = now_lab.get(p, [0, 0])
    pa = 100 * a[0] / a[1] if a[1] else float('nan')
    pb = 100 * b[0] / b[1] if b[1] else float('nan')
    print(f"{p:>12} | {a[1]/np_:21.1f} {pa:7.2f} | {b[1]/nn_:19.1f} {pb:7.2f}")
print("  NB Haut-Uele 10 Sep carries 236 samples for 6 positives (a mass-screening day),")
print("     which dominates its 4-day window; its 7-9 Sep positivity is 11/43 = 25.6 %.")

# --------------------------------------------------------------- 8. CFR read
print(); print(line); print("CFR READ"); print(line)
print(f"  crude cumulative CFR at anchor           {deaths[ANCHOR]/cases[ANCHOR]:.4f}")
wk_c = cases[ANCHOR] - cases[PRIOR_ANCHOR]; wk_d = deaths[ANCHOR] - deaths[PRIOR_ANCHOR]
print(f"  marginal CFR 09-06..09-12 (7 d)          {wk_d}/{wk_c} = {wk_d/wk_c:.4f}")
for p in PROVN:
    dc = PROV_0912[p] - PROV_0905[p]; dd = PROVD_0912[p] - PROVD_0905[p]
    cum = PROVD_0912[p] / PROV_0912[p] if PROV_0912[p] else float('nan')
    mg = dd / dc if dc else float('nan')
    print(f"  {p:10s} cumulative CFR {cum:6.3f}   marginal (7 d) {dd:3d}/{dc:3d} = {mg:6.3f}")
com = sum(SITREP[str(d)][1] for d in W_NOW); cte = sum(SITREP[str(d)][2] for d in W_NOW)
com_p = sum(SITREP[str(d)][1] for d in W_PREV); cte_p = sum(SITREP[str(d)][2] for d in W_PREV)
print(f"  community-swab share of confirmed deaths: 31Aug-5Sep {com_p}/{com_p+cte_p} = "
      f"{com_p/(com_p+cte_p):.3f}   7-12 Sep {com}/{com+cte} = {com/(com+cte):.3f}")

# ----------------------------------------------------- 9. literature baselines
print(); print(line); print("BASELINES AT +4 (2026-10-11, 29 d from anchor)"); print(line)
last7 = [cases[ANCHOR - dt.timedelta(days=k)] - cases[ANCHOR - dt.timedelta(days=k + 1)]
         for k in range(7)]
flat = sum(last7) / 7.0
last7d = [deaths[ANCHOR - dt.timedelta(days=k)] - deaths[ANCHOR - dt.timedelta(days=k + 1)]
          for k in range(7)]
flatd = sum(last7d) / 7.0
print(f"  recent-7-increment flat baseline: cases {flat:.2f}/day, deaths {flatd:.2f}/day")
print(f"    -> +4 cumulative cases  {cases[ANCHOR] + flat*29:.0f}")
print(f"    -> +4 cumulative deaths {deaths[ANCHOR] + flatd*29:.0f}")
for w in (14, 21, 28):
    fc = loglin(cases, w, ANCHOR)
    tot = sum(flat * math.exp(fc[0] * t) for t in range(1, 30))
    print(f"  {w:2d}-day fit r={fc[0]:+.4f}: +4 cumulative cases {cases[ANCHOR] + tot:.0f}")
rb = w_it * r_it + (1 - w_it) * r_ext
tot = sum(nat_b * math.exp(rb * t) for t in range(1, 30))
print(f"  component blend  r={rb:+.5f}: +4 cumulative cases {cases[ANCHOR] + tot:.0f}")

# ------------------------------------------------------------ 10. Uganda
print(); print(line); print("UGANDA"); print(line)
ug = list(csv.DictReader(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv")))
ugm = json.load(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_metadata.json"))
print(f"  dashboard as-of {ugm['dashboard_as_of_date']} ({ugm['dashboard_updated_relative']})")
print(f"  cumulative confirmed cases {ugm['latest_cumulative_confirmed_cases']}, "
      f"persons tested {ugm['latest_total_persons_tested']}")
last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
silent = (ANCHOR - D(last_case)).days
print(f"  last confirmed case {last_case}; silent period to anchor = {silent} d = {silent/7:.3f} wk")
lap = 0.5 / (silent / 7 + 1)
mean_rate = cases[ANCHOR] / (ANCHOR - D("2026-05-14")).days
scale = nat_b / mean_rate
print(f"  Laplace weekly re-importation hazard  0.5/({silent/7:.3f}+1) = {lap:.5f}/week")
print(f"  outbreak-to-date mean {mean_rate:.2f} confirmed/day vs now {nat_b:.2f} -> scale {scale:.4f}")
h = lap * scale
print(f"  scaled hazard h = {h:.5f}/week")
for i, hd in enumerate(hor):
    d = (hd - ANCHOR).days
    print(f"    +{i+1} {hd}  P(>=1 new confirmed case) = {1-(1-h)**(d/7):.4f}")

# ----------------------------------------- 11. spillover Laplace benchmark
print(); print(line); print("SPILLOVER LAPLACE BENCHMARK (nine neighbours excluding Uganda)"); print(line)
days_obs = (ANCHOR - D("2026-05-15")).days
cw = 9 * days_obs / 7
print(f"  0 importations in {days_obs} d = {cw:.1f} country-weeks -> Laplace {0.5/(cw+1):.6f}/country-week")
print(f"  intensity scale (now {nat_b:.2f}/day vs to-date mean {mean_rate:.2f}/day) = x{scale:.3f}")
north = (comp(W_NOW, comps['HautUele']) + comp(W_NOW, comps['BasUele']))
north_mean = (PROV_0912['HautUele'] + PROV_0912['BasUele']) / days_obs
east = comp(W_NOW, comps['NorthKivu'])
east_mean = PROV_0912['NorthKivu'] / days_obs
print(f"  northern frontier (H-Uele+B-Uele) now {north:.2f}/d vs to-date {north_mean:.2f}/d = x{north/north_mean:.2f}")
print(f"  eastern frontier  (North Kivu)    now {east:.2f}/d vs to-date {east_mean:.2f}/d = x{east/east_mean:.2f}")
print(f"  NW frontier (Sud Ubangi): first confirmed case 2026-09-10 (Bulu HZ), province borders")
print(f"    Republic of the Congo and CAR across the Ubangi; travel chain South Kivu -> Kisangani -> Bulu")

print(); print(line); print("END OF DIAGNOSTICS"); print(line)
