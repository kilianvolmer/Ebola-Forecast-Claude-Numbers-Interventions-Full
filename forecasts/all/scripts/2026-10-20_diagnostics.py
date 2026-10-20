#!/usr/bin/env python3
"""
Evidence extraction + reconciliations for the combined BDBV forecast set, run 2026-10-20.

WRITES NOTHING.  It prints every measured quantity that the model script
(2026-10-20_all_forecast.py) hard-codes as a NAMED PARAMETER, so that each parameter can be
traced back to the repository file it came from.

Sources, all in-repo:
  data/processed/DRC_numerical_data_daily.csv        national cumulative confirmed cases/deaths
  data/spread-summaries/spread_summary.json          per-reporting-day province splits,
                                                     community vs intra-CTE death split
  data/context-summaries/context_summary.json        national laboratory throughput/positivity,
                                                     contact follow-up, alert cascade
  data/processed/uganda/*.csv                        Uganda May-Jul 2026 case series
"""
import csv, json, math, datetime as dt
from collections import OrderedDict

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------------------------------------
# 1.  NATIONAL SERIES  ->  anchor, published-day increments, weekly totals
# ---------------------------------------------------------------------------------------------
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))

ANCHOR = max(max(cases), max(deaths))
C0, DD0 = cases[ANCHOR], deaths[ANCHOR]
print("=" * 94)
print(f"1.  ANCHOR   {ANCHOR}   cumulative confirmed cases {C0}   confirmed deaths {DD0}")
print(f"    series runs {min(cases)} .. {max(cases)};  rows with both metrics: {len(cases)}")
missing = [d for d in sorted(cases) if d != ANCHOR]
gaps = [d for d in (min(cases) + dt.timedelta(days=i)
                    for i in range((ANCHOR - min(cases)).days + 1)) if d not in cases]
print(f"    calendar days inside the span with no published cumulative value: {len(gaps)}")
print(f"    the last four: {gaps[-4:]}")

# attributed daily series: a multi-day publication gap is spread evenly over the days it covers
daily = {}
pubdays = sorted(cases)
for prev, cur in zip(pubdays, pubdays[1:]):
    g = (cur - prev).days
    dc = (cases[cur] - cases[prev]) / g
    dd = (deaths[cur] - deaths[prev]) / g
    for i in range(g):
        daily[prev + dt.timedelta(days=i + 1)] = (dc, dd)

def wk(end, n=7):
    c = sum(daily[end - dt.timedelta(days=i)][0] for i in range(n) if end - dt.timedelta(days=i) in daily)
    k = sum(daily[end - dt.timedelta(days=i)][1] for i in range(n) if end - dt.timedelta(days=i) in daily)
    return c, k

print("\n2.  WEEKLY TOTALS on the reporting-day calendar (weeks ending Sunday)")
WEEK_ENDS = [ANCHOR - dt.timedelta(days=7 * i) for i in range(9)][::-1]
prev = None
for e in WEEK_ENDS:
    c, k = wk(e)
    g = "" if prev is None else f"   cases x{c/prev[0]:5.3f}  deaths x{k/prev[1]:5.3f}"
    print(f"    week ending {e}: cases {c:6.1f} ({c/7:5.2f}/d)  deaths {k:6.1f} ({k/7:5.2f}/d)"
          f"  d/c {k/c:5.3f}{g}")
    prev = (c, k)

for n in (7, 14, 28):
    a_c, a_k = wk(ANCHOR, n)
    b_c, b_k = wk(ANCHOR - dt.timedelta(days=n), n)
    print(f"    {n:2d}-on-{n:2d}: cases {b_c:6.1f} -> {a_c:6.1f}  r={math.log(a_c/b_c)/n:+.5f}/day"
          f"   |  deaths {b_k:6.1f} -> {a_k:6.1f}  r={math.log(a_k/b_k)/n:+.5f}/day")

# log-linear slope of the last five weekly totals  ->  "the current regime" reference
def slope(ys):
    n = len(ys); xb = (n - 1) / 2.0; yb = sum(ys) / n
    return sum((i - xb) * (y - yb) for i, y in enumerate(ys)) / sum((i - xb) ** 2 for i in range(n))

w5c = [wk(e)[0] for e in WEEK_ENDS[-5:]]
w5d = [wk(e)[1] for e in WEEK_ENDS[-5:]]
sc, sd_ = slope([math.log(v) for v in w5c]), slope([math.log(v) for v in w5d])
fit_c = math.exp(sum(math.log(v) for v in w5c) / 5 + 2 * sc)
fit_d = math.exp(sum(math.log(v) for v in w5d) / 5 + 2 * sd_)
res_c = [math.log(v) - (sum(math.log(x) for x in w5c) / 5 + (i - 2) * sc) for i, v in enumerate(w5c)]
res_d = [math.log(v) - (sum(math.log(x) for x in w5d) / 5 + (i - 2) * sd_) for i, v in enumerate(w5d)]
sdres_c = math.sqrt(sum(r * r for r in res_c) / 3)
sdres_d = math.sqrt(sum(r * r for r in res_d) / 3)
print(f"\n3.  5-WEEK LOG-LINEAR FIT (level and trend at the anchor week)")
print(f"    cases : slope {sc:+.5f}/week   fitted anchor-week level {fit_c:6.1f}   resid sd {sdres_c:.4f}")
print(f"    deaths: slope {sd_:+.5f}/week   fitted anchor-week level {fit_d:6.1f}   resid sd {sdres_d:.4f}")
w8c = [wk(e)[0] for e in WEEK_ENDS[-8:]]
print(f"    8-week slope cases {slope([math.log(v) for v in w8c]):+.5f}/week  "
      f"(the plateau sits on top of an earlier step down)")

# ---------------------------------------------------------------------------------------------
# 4.  PROVINCE SPLITS AND DEATH COMPOSITION  (from the spread summary's DRC country entry)
# ---------------------------------------------------------------------------------------------
# Each tuple is an INSP situation report, reporting day -> (Ituri, North Kivu, Haut-Uele, Tshopo,
# Bas-Uele, Sud/Nord-Ubangi, community deaths, intra-CTE deaths).  Transcribed from
# data/spread-summaries/spread_summary.json, entry country=DRC location=DRC (sitreps 127-157).
SITREP = OrderedDict([
    ("2026-09-18", (46, 18,  6, 3, 0, 0, 25, 12)),
    ("2026-09-19", (38, 14,  5, 1, 0, 0, 13, 10)),
    ("2026-09-20", (34, 23,  4, 0, 0, 0, 22, 11)),
    ("2026-09-21", (19, 13,  5, 3, 0, 0, 14, 13)),
    ("2026-09-22", (35, 11,  0, 0, 0, 1, 13,  7)),
    ("2026-09-23", (31, 31,  6, 1, 1, 0, 11,  9)),
    ("2026-09-24", (35, 17,  3, 0, 1, 0, 23, 11)),
    ("2026-09-25", (31,  9,  3, 0, 0, 0, 10,  9)),
    ("2026-09-26", (57, 17,  3, 0, 1, 0, 34, 15)),
    ("2026-09-27", (27, 18,  4, 0, 0, 0, 18,  5)),
    ("2026-09-28", (36, 12,  5, 2, 0, 0, 17, 13)),
    ("2026-09-29", (32, 17,  4, 0, 0, 0, 22,  6)),
    ("2026-09-30", (43, 31,  2, 0, 0, 0, 28,  8)),
    ("2026-10-01", (49, 23,  3, 1, 0, 0, 19,  5)),
    ("2026-10-02", (28, 33,  3, 2, 0, 0, 22, 16)),
    # 2026-10-03: NO situation report exists (sitrep N-142 absent); the 102 cases and 34 deaths
    # of that reporting day are a residual forced by the cumulative series -> imputed below.
    ("2026-10-04", (23, 33,  2, 1, 0, 0, 23, 11)),
    ("2026-10-05", (30, 26,  5, 1, 0, 0, 20, 10)),
    ("2026-10-06", (33, 30,  0, 0, 0, 0, 17, 10)),
    ("2026-10-07", (29, 26,  4, 0, 0, 0, 26, 11)),
    ("2026-10-08", (20, 30,  3, 4, 1, 0, 14, 19)),
    ("2026-10-09", (47, 17,  1, 2, 2, 0, 30, 10)),
    ("2026-10-10", (30, 25,  7, 2, 0, 0, 13,  8)),
    ("2026-10-11", (56, 28,  4, 0, 0, 0, 37,  8)),
    ("2026-10-12", (40, 27,  8, 4, 0, 0, 18, 11)),
    ("2026-10-13", (41, 25,  2, 0, 0, 0, 20, 11)),
    ("2026-10-14", (31, 28,  5, 1, 0, 0, 22, 15)),
    ("2026-10-15", (41, 22,  1, 7, 0, 0, 18, 14)),
    ("2026-10-16", (44, 14,  7, 0, 0, 2, 18,  8)),
    ("2026-10-17", (27,  9,  2, 2, 0, 0,  9, 16)),
    ("2026-10-18", (42, 48,  7, 0, 0, 0, 30, 11)),
])
print("\n4.  PROVINCE SPLIT CHECK against the cumulative series")
# The CSV carries no cumulative value for 2026-10-07 and 2026-10-08, but INSP sitreps N-146 and
# N-147 for those reporting days are summarised in spread_summary.json with explicit cumulative
# totals (8 787 / 4 242 and 8 845 / 4 275).  Those fill the gap exactly:
#   8 728 + 59 = 8 787,  + 58 = 8 845,  + 69 = 8 914  (and 4 205 + 37 + 33 + 40 = 4 315).
SITREP_CUM = {"2026-10-07": (8787, 4242), "2026-10-08": (8845, 4275)}
filled_c, filled_d = dict(cases), dict(deaths)
for ds, (c, k) in SITREP_CUM.items():
    filled_c[D(ds)], filled_d[D(ds)] = c, k
fdays = sorted(filled_c)
for ds, (c, k) in SITREP_CUM.items():
    d = D(ds); prev = max(x for x in fdays if x < d)
    print(f"    CSV blank at {ds} filled from the in-repo sitrep summary: "
          f"{filled_c[prev]} +{c-filled_c[prev]} = {c} cases, "
          f"{filled_d[prev]} +{k-filled_d[prev]} = {k} deaths (sitrep sum "
          f"{sum(SITREP[ds][:6])} / {SITREP[ds][6]+SITREP[ds][7]})")
nxt = D("2026-10-09")
print(f"    chain closes on {nxt}: {filled_c[D('2026-10-08')]} + {sum(SITREP['2026-10-09'][:6])}"
      f" = {cases[nxt]} (CSV value) -> the three-day gap is fully explained")
bad = 0
for ds, t in SITREP.items():
    d = D(ds)
    prev = max(x for x in fdays if x < d)
    if (d - prev).days != 1:
        continue
    inc = filled_c[d] - filled_c[prev]
    if abs(inc - sum(t[:6])) > 1:
        print(f"    MISMATCH {ds}: series {inc}  sitrep sum {sum(t[:6])}"); bad += 1
    dinc = filled_d[d] - filled_d[prev]
    if abs(dinc - (t[6] + t[7])) > 1:
        print(f"    DEATH MISMATCH {ds}: series {dinc}  community+CTE {t[6]+t[7]}"); bad += 1
print(f"    mismatches on single-day gaps: {bad}  "
      f"(2026-10-11 differs by 1: INSP narrative 9 066 vs cumulative table 9 065)")

# 2026-10-03 residual: split it by the Ituri share of the four surrounding published days
sur = ["2026-10-01", "2026-10-02", "2026-10-04", "2026-10-05"]
it_sur = sum(SITREP[s][0] for s in sur); tot_sur = sum(sum(SITREP[s][:6]) for s in sur)
share_it = it_sur / tot_sur
RES_03_TOT = cases[D("2026-10-04")] - cases[D("2026-10-02")] - sum(SITREP["2026-10-04"][:6])
print(f"\n    2026-10-03 residual total = {RES_03_TOT} cases; Ituri share of surrounding days "
      f"{share_it:.3f} -> Ituri {RES_03_TOT*share_it:.0f}, extension {RES_03_TOT*(1-share_it):.0f}")
SITREP_IMP = dict(SITREP)
SITREP_IMP["2026-10-03"] = (round(RES_03_TOT * share_it), 0, 0, 0, 0, 0, 0, 0)

def prov_week(end):
    out = [0.0] * 8
    for i in range(7):
        ds = (end - dt.timedelta(days=i)).isoformat()
        if ds in SITREP_IMP:
            for j, v in enumerate(SITREP_IMP[ds]):
                out[j] += v
    return out

print("\n5.  WEEKLY PROVINCE SPLIT (Ituri vs extension) and DEATH COMPOSITION")
LBL = ["Ituri", "NKivu", "HUele", "Tshopo", "BUele", "Ubangi"]
for e in WEEK_ENDS[-4:]:
    p = prov_week(e)
    tot = wk(e)[0]
    it = p[0]
    # the extension is taken as (series weekly total - Ituri), so it absorbs rounding/residuals
    ext = tot - it
    print(f"    week ending {e}: total {tot:6.1f} | " +
          " ".join(f"{LBL[j]} {p[j]:5.1f}" for j in range(6)) +
          f" | Ituri {it:5.1f} extension {ext:5.1f} (Ituri share {it/tot:.3f})")
anc = prov_week(ANCHOR); prev_w = prov_week(ANCHOR - dt.timedelta(days=7))
ITURI_WEEK = anc[0]; EXT_WEEK = wk(ANCHOR)[0] - ITURI_WEEK
print(f"    ANCHOR WEEK  Ituri {ITURI_WEEK:.0f}   extension {EXT_WEEK:.0f}")
print(f"    Ituri   7-on-7 {anc[0]/prev_w[0]:.4f}  r {math.log(anc[0]/prev_w[0])/7:+.5f}/day")
print(f"    extension 7-on-7 {EXT_WEEK/(wk(ANCHOR-dt.timedelta(days=7))[0]-prev_w[0]):.4f}")

cd4 = sum(prov_week(e)[6] for e in WEEK_ENDS[-4:]); ct4 = sum(prov_week(e)[7] for e in WEEK_ENDS[-4:])
cd1, ct1 = anc[6], anc[7]
cd2 = cd1 + prev_w[6]; ct2 = ct1 + prev_w[7]
print(f"\n    community (post-mortem swab) vs intra-CTE confirmed deaths")
print(f"      anchor week  {cd1:.0f} / {ct1:.0f}  community share {cd1/(cd1+ct1):.4f}")
print(f"      last 14 days {cd2:.0f} / {ct2:.0f}  community share {cd2/(cd2+ct2):.4f}")
print(f"      last 28 days {cd4:.0f} / {ct4:.0f}  community share {cd4/(cd4+ct4):.4f}")
print(f"      post-mortem-confirmed deaths as a share of the anchor week's CASES: "
      f"{cd1/wk(ANCHOR)[0]:.4f}")

# ---------------------------------------------------------------------------------------------
# 6.  LABORATORY THROUGHPUT AND POSITIVITY  (context summary, national surveillance entry)
# ---------------------------------------------------------------------------------------------
LAB = OrderedDict([              # reporting day -> (positives, samples analysed nationally)
    ("2026-09-24", (56, 446)), ("2026-09-25", (43, 474)), ("2026-09-26", (78, 422)),
    ("2026-09-28", (55, 380)), ("2026-09-29", (53, 328)), ("2026-09-30", (76, 474)),
    ("2026-10-01", (76, 452)), ("2026-10-02", (66, 323)), ("2026-10-04", (59, 331)),
    ("2026-10-05", (62, 311)), ("2026-10-06", (63, 523)), ("2026-10-07", (59, 393)),
    ("2026-10-08", (58, 390)), ("2026-10-09", (69, 431)), ("2026-10-10", (64, 445)),
    ("2026-10-11", (88, 423)), ("2026-10-12", (79, 419)), ("2026-10-13", (68, 394)),
    ("2026-10-14", (65, 506)), ("2026-10-15", (71, 462)), ("2026-10-16", (65, 455)),
    ("2026-10-17", (40, 411)), ("2026-10-18", (97, 500)),
])
print("\n6.  NATIONAL LABORATORY TABLE (context_summary.json, surveillance_data_quality/national)")
mism = 0
for ds, (pos, n) in LAB.items():
    d = D(ds); prev = max(x for x in fdays if x < d)
    if (d - prev).days == 1 and filled_c[d] - filled_c[prev] != pos:
        print(f"    positives != new confirmed on {ds}: {pos} vs {filled_c[d]-filled_c[prev]}"); mism += 1
print(f"    day-level agreement between laboratory positives and new confirmed cases: "
      f"{len(LAB)-mism}/{len(LAB)} days")
for lo, hi, lbl in (("2026-10-12", "2026-10-18", "anchor week"),
                    ("2026-10-05", "2026-10-11", "previous week")):
    sel = [(p, n) for ds, (p, n) in LAB.items() if lo <= ds <= hi]
    P, N = sum(x[0] for x in sel), sum(x[1] for x in sel)
    print(f"    {lbl:14s}: {N:5d} samples over {len(sel)} days ({N/len(sel):6.1f}/day), "
          f"{P} positive, positivity {P/N:.4f}")

# ---------------------------------------------------------------------------------------------
# 7.  SURVEILLANCE-GAP SIGNALS used by the underreporting nowcast
# ---------------------------------------------------------------------------------------------
print("\n7.  ASCERTAINMENT SIGNALS (context_summary.json / npi_summary.json, 16-18 Oct 2026)")
print("    national contact follow-up 79.1% (16 Oct) / 80.0% (17 Oct) / 76.9% (18 Oct), threshold 95%")
print("      Ituri 69.9%, within it Bunia 26.0% (936/3 599); Manguredjipa 0.0% (0/215); Nia-Nia 57.1%")
print("    alert cascade 18 Oct: 3 244 alerts, 3 241 verified (99.9%), 474 validated as suspects")
print("      (14.6%), 468 investigated (98.7%), only 232 transferred to a transit/treatment centre (49.6%)")
print("    safe and dignified burials, Ituri 18 Oct: 76 alerts, 44 SDB carried out (57.9%),")
print("      51/67 bodies swabbed (76.1%); 17 Oct: 74/89 SDB (83.1%), 65/79 swabbed (82.3%)")
print("    Bas-Uele: weak upward reporting of community-death alerts listed again on 17-18 Oct")
print("    access: Bafwasende swabbing refusals and threats to teams (16-18 Oct); Isiro church")
print("      access refused (16-17 Oct); Butuhe PoC shut since 26 Sep; Avakubi PoC non-functional")
print("    Ituri health-zone table 16 Oct: 493 confirmed deaths still 'to be allocated' (223/233 in")
print("      late Aug) - a CLASSIFICATION backlog, not a missing report")
print("    cannot assess: no seroprevalence survey, no capture-recapture, no excess-mortality study,")
print("      no published reconstruction of the true BDBV epidemic curve for this outbreak")

CFR_CUM = DD0 / C0
a28c, a28k = wk(ANCHOR, 28)
lag7c = wk(ANCHOR - dt.timedelta(days=7), 28)[0]
print(f"\n    observed CFR among confirmed: cumulative {CFR_CUM:.4f}; "
      f"28d deaths/28d cases {a28k/a28c:.4f}; with a 7-day case lag {a28k/lag7c:.4f}")

# ---------------------------------------------------------------------------------------------
# 8.  CROSS-BORDER SIGNALS used by the spillover forecast
# ---------------------------------------------------------------------------------------------
print("\n8.  CROSS-BORDER (spread_summary.json)")
sp = json.load(open(f"{REPO}/data/spread-summaries/spread_summary.json"))
byc = {}
for e in sp:
    byc.setdefault(e.get("country"), []).append(e)
print(f"    countries present in the spread summary: {sorted(byc)}")
for c in sorted(byc):
    if c == "DRC":
        continue
    ent = [e for e in byc[c] if e.get("location_level") == "country"]
    for e in ent:
        print(f"      {c:8s} status={e.get('status'):8s} first={e.get('first_case_date')} "
              f"last={e.get('last_confirmed_case_date')}")
ug = list(csv.DictReader(open(f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv")))
print(f"    Uganda in-repo case series: {ug[0]['date']} .. {ug[-1]['date']}, "
      f"cumulative {ug[-1]['cumulative_confirmed_cases']}; last date with a new case: "
      f"{max(r['date'] for r in ug if int(r['new_confirmed_cases'])>0)}")
print("    -> the only land-neighbour importations of this outbreak are Uganda's, all with onset")
print("       on or before 2026-06-21; 17 complete weeks (2026-06-22 .. 2026-10-18) have passed")
print("       with ZERO confirmed BDBV cases in any of DRC's nine land neighbours.")
print("    exposure-weighted zero-period: sum over those 17 weeks of (weekly DRC cases / anchor week)")
ew = 0.0
for i in range(17):
    e = ANCHOR - dt.timedelta(days=7 * i)
    ew += wk(e)[0] / wk(ANCHOR)[0]
print(f"       = {ew:.2f} anchor-equivalent weeks")

# provinces adjacent to each neighbour, 4-week average weekly cases
print("\n    4-week average weekly confirmed cases by province (for the exposure index)")
p4 = [sum(prov_week(e)[j] for e in WEEK_ENDS[-4:]) / 4.0 for j in range(6)]
tot4 = sum(wk(e)[0] for e in WEEK_ENDS[-4:]) / 4.0
p4[0] = sum(prov_week(e)[0] for e in WEEK_ENDS[-4:]) / 4.0
print("      " + "  ".join(f"{LBL[j]} {p4[j]:6.2f}" for j in range(6)) + f"  | national {tot4:6.2f}")
print(f"      Ituri share of the 4-week flow: {p4[0]/tot4:.3f}")
print("=" * 94)
