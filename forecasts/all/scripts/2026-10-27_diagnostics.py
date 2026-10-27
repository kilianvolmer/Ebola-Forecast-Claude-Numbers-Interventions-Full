#!/usr/bin/env python3
"""
Evidence extraction and data reconciliation for the combined BDBV forecast set,
run date 2026-10-27.  WRITES NOTHING.  Every measured input used by
2026-10-27_all_forecast.py is printed here with its in-repo provenance.

Run with /usr/bin/python3.13 (the interpreter in this image that carries numpy).
"""
import csv, math, json, datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------------------------------------
# 1.  The national series  (data/processed/DRC_numerical_data_daily.csv) -- the ONLY source of
#     current-outbreak case and death figures.
# ---------------------------------------------------------------------------------------------
cases, deaths, recov = {}, {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = D(row["date"])
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))
        if row["national_cumulative_recovered_cases"].strip():
            recov[d] = int(float(row["national_cumulative_recovered_cases"]))

FORECAST_DATE = D("2026-10-27")
ANCHOR_DATE = max(d for d in set(cases) | set(deaths) if d <= FORECAST_DATE)
C0, DD0 = cases[ANCHOR_DATE], deaths[ANCHOR_DATE]
print("=" * 100)
print(f"forecast_date {FORECAST_DATE}   anchor_date {ANCHOR_DATE}   "
      f"anchor {C0} confirmed cases / {DD0} confirmed deaths / {recov[ANCHOR_DATE]} recovered")
missing = [d for d in sorted(set(cases) | set(deaths)) if d not in cases or d not in deaths]
print(f"series {min(cases)} .. {max(cases)}   rows {len(cases)}   "
      f"reporting-day gaps with no case/death value: {missing}")

HZ = []
d = FORECAST_DATE + dt.timedelta(days=1)
while len(HZ) < 4:
    if d.weekday() == 6:
        HZ.append(d)
    d += dt.timedelta(days=1)
DFA = [(h - ANCHOR_DATE).days for h in HZ]
CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"horizons {[str(h) for h in HZ]}   days_from_anchor {DFA}   "
      f"current_week_ending {CWE}  (= anchor_date + {(CWE-ANCHOR_DATE).days} d)")

def cum(s, d):
    k = max(x for x in s if x <= d)
    return s[k]

# ---------------------------------------------------------------------------------------------
# 2.  Weekly totals, two calendars, and the growth reads
# ---------------------------------------------------------------------------------------------
def weeks(end, n):
    out = []
    for k in range(n - 1, -1, -1):
        e = end - dt.timedelta(days=7 * k); b = e - dt.timedelta(days=7)
        out.append((e, cum(cases, e) - cum(cases, b), cum(deaths, e) - cum(deaths, b)))
    return out

print("\n--- weekly totals, ANCHOR-ALIGNED (weeks ending Saturday, the anchor day) ---")
WA = weeks(ANCHOR_DATE, 10)
for e, c, dd in WA:
    print(f"  wk ending {e}: cases {c:4d} ({c/7:5.1f}/d)   deaths {dd:4d} ({dd/7:5.1f}/d)   "
          f"deaths/cases {dd/c:.3f}")
print("--- weekly totals, SUNDAY calendar (last COMPLETE Sunday week is 2026-10-18) ---")
for e, c, dd in weeks(D("2026-10-18"), 6):
    print(f"  wk ending {e}: cases {c:4d}   deaths {dd:4d}   deaths/cases {dd/c:.3f}")
part_c = C0 - cum(cases, D("2026-10-18")); part_d = DD0 - cum(deaths, D("2026-10-18"))
print(f"  PARTIAL 2026-10-19..2026-10-24 (6 d): cases {part_c} ({part_c/6:.1f}/d)  "
      f"deaths {part_d} ({part_d/6:.1f}/d)  ratio {part_d/part_c:.3f}  "
      f"7-day equivalent cases {part_c*7/6:.1f} deaths {part_d*7/6:.1f}")

def rwk(a, b, days):
    return math.log(b / a) / days * 7.0

print("\n--- split-invariant growth reads on the anchor-aligned calendar (per week, log) ---")
for lab, n in (("7-on-7", 7), ("14-on-14", 14), ("28-on-28", 28)):
    ca = cum(cases, ANCHOR_DATE) - cum(cases, ANCHOR_DATE - dt.timedelta(days=n))
    cb = (cum(cases, ANCHOR_DATE - dt.timedelta(days=n))
          - cum(cases, ANCHOR_DATE - dt.timedelta(days=2 * n)))
    da = cum(deaths, ANCHOR_DATE) - cum(deaths, ANCHOR_DATE - dt.timedelta(days=n))
    db = (cum(deaths, ANCHOR_DATE - dt.timedelta(days=n))
          - cum(deaths, ANCHOR_DATE - dt.timedelta(days=2 * n)))
    print(f"  {lab:9s} cases {cb:5d} -> {ca:5d}  r = {rwk(cb,ca,n):+.5f}/wk      "
          f"deaths {db:5d} -> {da:5d}  r = {rwk(db,da,n):+.5f}/wk")

def loglin(ys):
    n = len(ys); xb = (n - 1) / 2.0
    ly = [math.log(y) for y in ys]; yb = sum(ly) / n
    s = sum((i - xb) * (v - yb) for i, v in enumerate(ly)) / sum((i - xb) ** 2 for i in range(n))
    fit = math.exp(yb + (n - 1 - xb) * s)
    resid = [ly[i] - (yb + (i - xb) * s) for i in range(n)]
    sd = math.sqrt(sum(x * x for x in resid) / max(n - 2, 1))
    # standard error of the fitted value at the LAST point
    se = sd * math.sqrt(1.0 / n + (n - 1 - xb) ** 2 / sum((i - xb) ** 2 for i in range(n)))
    return fit, s, sd, se

print("\n--- log-linear fits on the anchor-aligned weekly series ---")
FITS = {}
for nw in (4, 5, 8):
    cw = [c for _, c, _ in WA[-nw:]]; dw = [dd for _, _, dd in WA[-nw:]]
    fc = loglin(cw); fd = loglin(dw)
    FITS[nw] = (fc, fd)
    print(f"  {nw}-week cases : level {fc[0]:7.1f}  slope {fc[1]:+.5f}/wk  resid sd {fc[2]:.4f}  "
          f"se(level) {fc[3]:.4f}   weeks {cw}")
    print(f"  {nw}-week deaths: level {fd[0]:7.1f}  slope {fd[1]:+.5f}/wk  resid sd {fd[2]:.4f}  "
          f"se(level) {fd[3]:.4f}   weeks {dw}")
LEVEL_C = 0.5 * (FITS[4][0][0] + FITS[5][0][0])
LEVEL_D = 0.5 * (FITS[4][1][0] + FITS[5][1][0])
print(f"  -> LEVEL_FIT_C = mean(4wk,5wk) = {LEVEL_C:.1f} cases/week ; "
      f"LEVEL_FIT_D = {LEVEL_D:.1f} deaths/week ; ratio {LEVEL_D/LEVEL_C:.4f}")

# generation interval (WHO Ebola Response Team, NEJM 2014;371:1481-95) -> Rt proxy from r
GI_MEAN, GI_SD = 15.3, 9.3
GI_A, GI_B = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2
Rt = lambda r: (1.0 + r / GI_B) ** GI_A
print(f"  Rt proxy  (Gamma GI mean {GI_MEAN} d sd {GI_SD} d): "
      f"r=+0.030/wk -> {Rt(0.030/7):.3f} ; r=-0.035/wk -> {Rt(-0.035/7):.3f} ; "
      f"28-on-28 r -> {Rt(-0.01645/7):.3f}")

# ---------------------------------------------------------------------------------------------
# 3.  Province split of the six reporting days 2026-10-19 .. 2026-10-24
#     (INSP situation reports N 158-163, via data/spread-summaries/spread_summary.json)
# ---------------------------------------------------------------------------------------------
# narrative per-day province counts, as given in the in-repo spread summary
SITREP = {   # reporting day : (Ituri, NorthKivu, HautUele, Tshopo, BasUele, Ubangi)
    D("2026-10-19"): (43, 33, 6, 2, 0, 1),
    D("2026-10-20"): (37, 29, 0, 1, 0, 0),
    D("2026-10-21"): (40, 27, 4, 0, 0, 0),
    D("2026-10-22"): (27, 20, 4, 0, 0, 0),
    D("2026-10-23"): (28, 29, 2, 1, 0, 0),
    D("2026-10-24"): (44, 39, 5, 0, 0, 0),
}
PNAMES = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "Ubangi"]
nar = [sum(v[i] for v in SITREP.values()) for i in range(6)]
nar_tot = sum(nar)
print(f"\n--- province split, reporting days 2026-10-19..2026-10-24 (INSP N158-N163) ---")
print(f"  narrative sum {dict(zip(PNAMES, nar))} total {nar_tot}")
print(f"  cumulative-series increment over the same 6 days: {part_c}  "
      f"(difference {nar_tot-part_c}: INSP N160 states 71 new on 21 Oct while its own cumulative "
      f"advances 9704 -> 9765 = 61; the CUMULATIVE SERIES is authoritative, narrative shares are "
      f"rescaled by {part_c/nar_tot:.4f})")
sc = part_c / nar_tot * 7.0 / 6.0                       # rescale AND annualise to 7 days
PART7 = {p: nar[i] * sc for i, p in enumerate(PNAMES)}
print("  7-day-equivalent current province flow: "
      + "  ".join(f"{p} {PART7[p]:.1f}" for p in PNAMES)
      + f"   total {sum(PART7.values()):.1f}")

# Sunday-week province totals for the three preceding weeks, from the 2026-10-20 run's
# reconciliation of INSP N127-N157 (same in-repo spread summary, checked there against the
# cumulative series with 0 mismatches).
PROV_SUN = {               #            Ituri  NK   HU  Tsh  BU  Ub   total
    D("2026-09-27"): dict(zip(PNAMES, (235, 116, 24, 4, 3, 1))),
    D("2026-10-04"): dict(zip(PNAMES, (261, 149, 19, 6, 0, 0))),
    D("2026-10-11"): dict(zip(PNAMES, (245, 182, 24, 9, 3, 0))),
    D("2026-10-18"): dict(zip(PNAMES, (266, 173, 32, 14, 0, 2))),
}
print("\n--- province weekly series used for the two-component model and the exposure index ---")
SER = {p: [PROV_SUN[k][p] for k in sorted(PROV_SUN)] + [PART7[p]] for p in PNAMES}
for p in PNAMES:
    print(f"  {p:10s} " + "  ".join(f"{v:7.1f}" for v in SER[p]))
ITURI = SER["Ituri"]
TOT = [sum(SER[p][i] for p in PNAMES) for i in range(5)]
EXT = [TOT[i] - ITURI[i] for i in range(5)]
print(f"  {'TOTAL':10s} " + "  ".join(f"{v:7.1f}" for v in TOT))
print(f"  {'Ituri':10s} " + "  ".join(f"{v:7.1f}" for v in ITURI))
print(f"  {'extension':10s} " + "  ".join(f"{v:7.1f}" for v in EXT))
print(f"  Ituri share of the latest window {ITURI[-1]/TOT[-1]:.3f} "
      f"(previous Sunday week {PROV_SUN[D('2026-10-18')]['Ituri']/486:.3f})")
for nm, s in (("Ituri", ITURI), ("extension", EXT)):
    f4 = loglin(s[-4:]); f5 = loglin(s)
    print(f"  {nm:10s} 4-week slope {f4[1]:+.5f}/wk (level {f4[0]:6.1f})   "
          f"5-week slope {f5[1]:+.5f}/wk (level {f5[0]:6.1f})   "
          f"7-on-7 {math.log(s[-1]/s[-2]):+.5f}/wk")

P4 = {p: sum(SER[p][-4:]) / 4.0 for p in PNAMES}
print("  4-week average weekly cases by province (spillover exposure index input): "
      + "  ".join(f"{p} {P4[p]:.2f}" for p in PNAMES))

# ---------------------------------------------------------------------------------------------
# 4.  Death composition and laboratory throughput, same six reporting days
# ---------------------------------------------------------------------------------------------
COMM = {D("2026-10-19"): 29, D("2026-10-20"): 23, D("2026-10-21"): 23,
        D("2026-10-22"): 12, D("2026-10-23"): 31, D("2026-10-24"): 26}
CTE = {D("2026-10-19"): 15, D("2026-10-20"): 18, D("2026-10-21"): 18,
       D("2026-10-22"): 18, D("2026-10-23"): 15, D("2026-10-24"): 12}
LAB = {D("2026-10-19"): (514, 85), D("2026-10-20"): (462, 67), D("2026-10-21"): (580, 71),
       D("2026-10-22"): (545, 51), D("2026-10-23"): (450, 60), D("2026-10-24"): (512, 88)}
cs, ct = sum(COMM.values()), sum(CTE.values())
print(f"\n--- death composition, 2026-10-19..24 (INSP N158-163) ---")
print(f"  community post-mortem-swab-confirmed deaths {cs}   in-treatment-centre deaths {ct}   "
      f"total {cs+ct} (series increment {part_d})")
print(f"  community share of confirmed deaths {cs/(cs+ct):.4f}  "
      f"(previous week, 2026-10-20 run: 135/221 = 0.6109)")
print(f"  post-mortem-confirmed deaths as a share of the window's new confirmed cases "
      f"{cs/part_c:.4f}  (previous week 135/486 = 0.2778)")
ns = sum(v[0] for v in LAB.values()); npos = sum(v[1] for v in LAB.values())
print(f"\n--- national laboratory table, 2026-10-19..24 ---")
print(f"  {ns} samples over 6 days = {ns/6:.1f}/day, {npos} positive, positivity {npos/ns:.4f}")
print(f"  previous week (2026-10-12..18, 2026-10-20 run): 3147 samples = 449.6/day, 485 positive,"
      f" positivity 0.1541")
print(f"  throughput {ns/6/449.6-1:+.1%} per week ; positivity {npos/ns/0.1541-1:+.1%} relative")
print(f"  -> reported cases = samples x positivity; the flat-to-rising count is a WIDENING frame "
      f"over a FALLING yield, which is the evidence behind a negative relaxation target R_INF_MU")

# ---------------------------------------------------------------------------------------------
# 5.  Surveillance-quality signals that feed 3.4 (underreporting) and 3.5 (late reporting)
# ---------------------------------------------------------------------------------------------
print("\n--- surveillance quality, in-repo context/npi summaries, reporting days 19-24 Oct ---")
for line in [
 "contact follow-up, national: 79.7% (20 Oct) -> 84.8% (21) -> 89.1% (22) -> 88.4% (23) -> "
 "87.1% (24 Oct: 32 697 of 37 552), threshold 95%.  MARKED IMPROVEMENT on 76.9% a week earlier.",
 "  worst zones 24 Oct: Kayna 0 of 330, Manguredjipa 0 of 71, Komanda 67.1%, Nia-Nia 70.0%, "
 "Beni 71.4%, Wamba 74.6%; worst province North Kivu 82.4%.",
 "alert cascade: 21 Oct 481 validated suspects / 469 investigated (97.5%) / 255 transferred "
 "(54.4%); 22 Oct 451/410 (90.9%)/261 (63.7%); 23 Oct 549/449 (81.8%)/236 (52.6%) with 100 "
 "uninvestigated (85 in North Kivu); 24 Oct 424/375 (88.4%)/237 (63.2%), 49 uninvestigated.",
 "  transfer rate up from 49.6% a week earlier; investigation rate DOWN from 98.7%.",
 "North Kivu 23 Oct: 626 of 2 074 alerts unverified, 972 carried over from the previous day.",
 "safe burials, Ituri 24 Oct: 56 of 78 alerts performed (71.8%), 56 bodies swabbed, 22 (28.2%) "
 "not performed, resistance at Bambu, Mangala, Fataki, Mandima.",
 "safe burials, North Kivu 24 Oct: 53 of 61 performed, 61 bodies swabbed, but 50 carried over "
 "to the next day for want of the families' agreement.",
 "Bas-Uele and Tshopo transmitted NO alert data at all for 24 Oct (all indicators 'not "
 "available'); Haut-Uele's case-management data did not reach the national report; North Kivu "
 "transmitted no vaccination data on 21-24 Oct.",
 "points of entry 24 Oct: 313 576 travellers, completeness 94% (131 of 140), 5 live alerts "
 "validated, 4 (80%) transferred; screening refusals 30% at Pluto (Mongbwalu, 23 Oct) and 39% "
 "at Nzebi (24 Oct); Butuhe point of control closed 4 weeks; Avakubi still non-functional.",
 "Nord-Ubangi 24 Oct: the province's 2nd confirmed case ABSCONDED from isolation at Wapinda HGR; "
 "the family of a suspected case at Yakoma refuses isolation; the province has neither a "
 "treatment centre nor an isolation structure and ships samples to Gbadolite for analysis.",
 "North Kivu 24 Oct: 147 of 495 patients (29.7%) cared for OUTSIDE treatment/transit centres; "
 "beds for suspected cases 97.9% saturated; ambulance capacity 50%.",
 "COULD NOT ASSESS: no seroprevalence survey, no capture-recapture study, no excess-mortality "
 "estimate, no published reconstruction of the true BDBV curve, and no published reporting "
 "triangle (onset-to-report) for this outbreak.",
]:
    print("  " + line)

# ---------------------------------------------------------------------------------------------
# 6.  Spillover evidence
# ---------------------------------------------------------------------------------------------
print("\n--- spillover evidence (data/spread-summaries/spread_summary.json) ---")
for line in [
 "LAND NEIGHBOURS: still ZERO confirmed BDBV cases in any of DRC's nine land neighbours since "
 "Uganda's last case with onset 2026-06-21 (Uganda's outbreak declared over 27 Aug 2026; 20 "
 "confirmed, 2 deaths, 15 imported + 5 local).  2026-06-22..2026-10-24 = 18.0 complete weeks.",
 "NON-NEIGHBOUR EXPORTS, BOTH VIA UGANDA, BOTH NEW OR EXPANDED SINCE THE 2026-10-20 RUN:",
 "  Kenya: index case travelled Buta -> Kisangani (onset ~20 Sep) -> Beni 1 Oct -> overland to "
 "KAMPALA 2 Oct -> Entebbe->Nairobi 3 Oct, confirmed 5 Oct, died 5 Oct.  By WHO external sitrep "
 "23 (data to 19 Oct) Kenya has NINE confirmed cases, 1 death: eight secondary cases, all "
 "epidemiologically linked and already in quarantine (4 family, 4 hospital staff).  135 contacts "
 "listed; EIGHT passengers travelled outside Kenya.",
 "  Nigeria: first case announced 20 Oct 2026 (Federal Capital Territory, Abuja): a woman who "
 "travelled FROM UGANDA to Nigeria on 3 Oct, onset 7 Oct, sought care 11 Oct, confirmed 20 Oct; "
 "44 close contacts; WHO notes the long onset-to-confirmation interval raises concern about "
 "undetected exposures.",
 "  => two BDBV-infectious travellers are documented to have been physically present in a LAND "
 "NEIGHBOUR (Uganda) inside four weeks, each detected only after leaving.  Neither produced a "
 "case confirmed IN Uganda, which is the event this deliverable prices.",
 "DIRECT BORDER-DIRECTED EVENTS IN THE WINDOW: the body of a one-year-old, confirmed positive, "
 "intercepted on 22 Oct at the Foner KASINDI point of control in a public vehicle coming from "
 "Mutwanga (North Kivu) and heading for the Ugandan crossing; Mahagi (Ituri, Lake Albert / "
 "Uganda border) reported its first confirmed case since July 2026 on 21 Oct; Aru and Tchomia "
 "active through 24 Oct.",
 "WHO external sitrep 23 (data to 19 Oct): 1 466 confirmed cases in 29 Sep-19 Oct vs 1 328 in "
 "8-28 Sep (+10.4%); deaths 692 vs 644 (+7.5%); incidence up in 31 health zones and down in 21; "
 "'renewed intensification of transmission'; 'widening international dimension'.",
 "COULD NOT ASSESS: informal crossing volumes; each neighbour's current time-to-confirmation for "
 "a suspected viral haemorrhagic fever case; whether any neighbour has a suspect under "
 "investigation now; whether the Nigeria case was infected in DRC or in Uganda (WHO says the "
 "itinerary is still being established) - this is the single largest unresolved driver; whether "
 "the eight extra-Kenyan passenger contacts have all been traced.",
]:
    print("  " + line)

# ---------------------------------------------------------------------------------------------
# 7.  Score of the mounted previous run (2026-10-20, anchor 2026-10-18, +1 = 2026-10-25)
# ---------------------------------------------------------------------------------------------
print("\n--- score of the mounted previous run: forecasts/all/*/2026-10-20_full.csv ---")
prev = {}
with open(f"{REPO}/forecasts/all/numbers/2026-10-20_full.csv") as fh:
    for row in csv.DictReader(fh):
        prev[(row["metric"], row["type"], row["horizon"])] = row
obs_c, obs_d = part_c, part_d        # 6 of the 7 days of that run's +1 window are observed
print(f"  its +1 window was 2026-10-19..2026-10-25 (7 d); the series now covers 6 of those days.")
for metric, obs in (("cases", obs_c), ("deaths", obs_d)):
    r = prev[(metric, "new", "+1")]
    med = float(r["median"]); lo = float(r["lo90"]); hi = float(r["hi90"])
    pro = obs * 7.0 / 6.0
    qs = [float(r[q]) for q in ("lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
                                "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90")]
    lv = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
    pct = None
    for i, v in enumerate(qs):
        if pro <= v:
            pct = lv[i]; break
    pct = pct if pct is not None else ">95"
    print(f"  new {metric:6s}: forecast median {med:5.0f} [90%: {lo:.0f}, {hi:.0f}]  "
          f"observed 6 d {obs} -> 7-day equivalent {pro:.1f}  -> about the {pct} percentile")
print("  reading: the CASE forecast was well centred (7-day equivalent 480.7 vs median 485);")
print("  the DEATH forecast was badly low - 278.8 against a median of 226 and an hi90 of 270,")
print("  i.e. the realised value sits ABOVE the 95th percentile of the issued distribution.")
print("  spillover: no land-neighbour importation by 2026-10-24, consistent with the issued")
print("  ANY_NEIGHBOUR imported +1 = 0.056 -- but Nigeria confirmed a case on 20 Oct and Kenya's")
print("  cluster grew 1 -> 9, so the PREMISE of last week's cut (no live export channel) is")
print("  falsified at the regional level even though the land-neighbour count is still zero.")
print("=" * 100)
