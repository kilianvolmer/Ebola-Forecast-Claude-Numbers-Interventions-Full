#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-08-11.

Source (affected) country: DRC only.
  Uganda's Ministry of Health declared its outbreak over on 2026-07-28
  (Africa CDC ESB No. 71, reporting date 2026-07-27; repeated in ESB No. 74-82;
  WHO external situation report 12, data as of 2026-08-02, records 42 days
  elapsed since the last confirmed case of 2026-06-21).  Uganda is therefore a
  *forecast target* (re-introduction), not a source.

Structure (unchanged from the 2026-08-04 run so that the two are comparable):

    province-resolved Poisson importation hazard
        Lambda_i(w) = sum_p c_ip * cases_p(w) + c_i,SK * C(w)
        P(imported by +k)  = 1 - exp(-sum_{w<=k} Lambda_i(w))
    branching-process establishment term
        P(local by +k)     = P(imported by +k) * q_i * g_k

Every epidemiological input is traced to an in-repo file; every method
parameter brought from outside the repo carries its citation in the comment
above it.  Run:  python3 forecasts/spread/2026-08-11_spillover_model.py
"""

import csv
import datetime as dt
import math
import os

# --------------------------------------------------------------------------
# 0.  Frame
# --------------------------------------------------------------------------

FORECAST_DATE = "2026-08-11"          # run context (Tuesday)
ANCHOR_DATE = "2026-08-07"            # see note below
SOURCE_COUNTRIES = "DRC"

# Anchor reconciliation.  data/processed/DRC_numerical_data_daily.csv carries
# 4 209 cumulative confirmed cases / 1 916 confirmed deaths on a row labelled
# 2026-08-08, but that is the *publication* date: INSP situation report N deg 085
# gives those figures for the *reporting day of 7 August 2026*, and Africa CDC
# executive situation brief No. 82 independently gives 4 209 / 1 916 / 828 for
# the reporting date of 7 August 2026 (both recorded in
# data/spread-summaries/spread_summary.json).  Two sources agree on the
# epidemiological as-of date, so the anchor is 2026-08-07.
ANCHOR_CONFIRMED = 4209
ANCHOR_DEATHS = 1916

# Weekly reporting week-endings are Sundays: all twelve AfroWHO report dates in
# data/context-summaries/context_summary.json (2026-05-18 ... 2026-08-02) are
# Sundays.  2026-08-11 is a Tuesday, so the next four week-endings are:
HORIZON_DATES = ["2026-08-16", "2026-08-23", "2026-08-30", "2026-09-06"]

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_CSV = os.path.join(REPO, "forecasts", "spread", f"{FORECAST_DATE}_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "South Kivu"]

# --------------------------------------------------------------------------
# 1.  Source pressure -- weekly new confirmed cases in DRC
# --------------------------------------------------------------------------

def read_drc_series():
    """Sunday-ending weekly new confirmed cases from the in-repo INSP series."""
    rows = []
    with open(DRC_CSV) as fh:
        for r in csv.DictReader(fh):
            v = r["national_cumulative_confirmed_cases"]
            if v:
                rows.append((dt.date.fromisoformat(r["date"]), int(v)))
    rows.sort()
    # The row labelled 2026-08-06 carries 5/53/3 -- daily-new values misparsed
    # into the cumulative columns; drop any row that is not monotone.
    clean, hi = [], 0
    for d, v in rows:
        if v >= hi:
            clean.append((d, v))
            hi = v
    return dict(clean)


CUM = read_drc_series()

# Cumulative at each Sunday (interpolating 2026-06-28, which has no row:
# 2026-06-27 = 1 274 and 2026-06-29 = 1 333 -> 1 304).
SUNDAYS = {
    "2026-05-24": 105, "2026-05-31": 321, "2026-06-07": 550, "2026-06-14": 808,
    "2026-06-21": 1048, "2026-06-28": 1304, "2026-07-05": 1624,
    "2026-07-12": 1963, "2026-07-19": 2423, "2026-07-26": 3262,
    "2026-08-02": 3802,
}

# Week ending 2026-08-09 is incomplete at the anchor: 2026-08-03..07 realized
# daily new confirmations are 72, 99, 80, 67, 89 (INSP N deg 081-085 / Africa CDC
# ESB No. 78-82) = 407 over five days.  Complete the week at the five-day mean.
AUG_DAILY = [72, 99, 80, 67, 89]
WEEK_0809 = sum(AUG_DAILY) + 2 * (sum(AUG_DAILY) / len(AUG_DAILY))

# The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the
# Ituri and North Kivu provincial databases (+369 confirmed in one day, which
# INSP footnotes as not reflecting 24-hour notifications only).  Replace that
# day by the week's median daily count (68) for the trend fit only.
WEEK_0726_ADJ = 839 - 369 + 68        # = 538

FIT_WEEKS = [339.0, 460.0, WEEK_0726_ADJ, 540.0, WEEK_0809]   # w/e 07-12 .. 08-09

def loglinear_ratio(y):
    n = len(y)
    xs = list(range(n))
    ly = [math.log(v) for v in y]
    mx, my = sum(xs) / n, sum(ly) / n
    num = sum((x - mx) * (v - my) for x, v in zip(xs, ly))
    den = sum((x - mx) ** 2 for x in xs)
    return math.exp(num / den)

RAW_RATIO = loglinear_ratio(FIT_WEEKS)

# Damping exponent, carried over unchanged from the 2026-08-04 run, where it
# projected 573 for the week ending 2026-08-09 against a realized ~570 (0.5%
# error).  Justification: the last three weekly ratios are 1.170, 1.004, 1.056
# (decelerating from the mid-July surge), while WHO's external situation report
# 12 (data as of 2026-08-02) still describes the outbreak as "in an expansion
# phase"; response capacity keeps scaling (860 CT/CTE beds installed in Ituri,
# 69.2% occupied on 2026-08-07).
DAMP = 0.45
RATIO = RAW_RATIO ** DAMP

WEEKLY_CASES = []
lvl = WEEK_0809
for _ in range(4):
    lvl *= RATIO
    WEEKLY_CASES.append(lvl)

# Days 2026-08-08 and 2026-08-09 sit between the anchor and the +1 week and are
# already "spent": add them as a partial bucket feeding the +1 hazard.
TAIL = WEEK_0809 * 2.0 / 7.0

# --------------------------------------------------------------------------
# 2.  Province split of the source pressure
# --------------------------------------------------------------------------
# Realized daily provincial splits, 2026-08-04..07 (in-repo):
#   08-04 INSP N deg 082 : Ituri 85, North Kivu 10, Haut-Uele 4, Tshopo 0, SK 0
#   08-05 INSP N deg 083 : laboratory positives Ituri 70, NK 11, HU 7, Tshopo 1, SK 0
#   08-06 INSP N deg 084 : Ituri 42, NK 11, HU 13, Tshopo 1
#   08-07 INSP N deg 085 : Ituri 73, NK 12, HU 4, Tshopo 0, SK 0
# Four-day totals: Ituri 270, NK 44, HU 28, Tshopo 2  ->  0.785 / 0.128 / 0.081 / 0.006
# Against the 2026-08-04 run's +1 shares (0.700 / 0.252 / 0.046 / 0.002) this is
# a reversal: Ituri back up, North Kivu's surge moderating, Haut-Uele's share
# up 76%.  Haut-Uele's cumulative went 61 (08-02) -> 74 (08-05) -> 87 (08-06)
# -> 91 (08-07), +49% in five days, with Gombari newly affected on 08-05.
# Shares below continue Haut-Uele's rise mildly (STRUCTURAL PRIOR).
SHARES = {
    "Ituri":      [0.770, 0.760, 0.750, 0.742],
    "North Kivu": [0.132, 0.136, 0.140, 0.143],
    "Haut-Uele":  [0.088, 0.094, 0.100, 0.105],
    "Tshopo":     [0.010, 0.010, 0.010, 0.010],
    "South Kivu": [0.000, 0.000, 0.000, 0.000],
}

# --------------------------------------------------------------------------
# 3.  The South Kivu exposure cluster (confirmed-case-equivalents)
# --------------------------------------------------------------------------
# South Kivu has recorded no confirmed case since 2026-05-29, so a
# confirmed-case-only formulation would score the Bukavu-axis exposure of
# Rwanda and Burundi at zero.  In-repo facts (INSP N deg 078-083, 2026-07-31 ..
# 2026-08-05): 78 contacts listed, 23 discharged, 55 under follow-up all seen
# (100%), of whom 44 held in cantonment -- "contacts of a confirmed death
# imported from Tshopo Province"; 17 suspected cases managed at transit centres
# (Katana 8, Kadutu 5, Miti-Murhesa 4) on 2026-08-05.  Countervailing: the
# province has now analysed 300 samples cumulatively for 3 positives (all from
# May) and the five samples of 2026-08-05 were all negative; 21-day follow-up
# from ~2026-07-31 expires ~2026-08-21, inside horizon +2.
# The 2026-08-04 run used C = [25, 12, 4, 2]; a further week of all-negative
# results and the imminent close-out justify a faster taper.  MAGNITUDE IS A
# STRUCTURAL PRIOR; existence, size, location and negativity are in-repo facts.
SK_CLUSTER = [10.0, 4.0, 1.0, 0.5]

# --------------------------------------------------------------------------
# 4.  Corridor coefficients c_ip  (units: 1e-3 detected importations per
#     confirmed case in DRC province p)
# --------------------------------------------------------------------------
# c_ip bundles corridor movement intensity x P(travelling while infectious)
# x (1 - point-of-entry interception) x P(the importation is laboratory
# confirmed and reported).  Calibration is anchored on Uganda's realized record
# (below) and constrained by the zero-importation history of every other
# neighbour.  Base is the 2026-08-04 matrix; the comment on each changed row
# gives the in-repo evidence for the change.
C = {
    # Aru reactivated 2026-08-05 (community death confirmed by swab, 6 cases /
    # 6 deaths, CFR 100%); Ituri strategic points of entry degraded -- only
    # 1 of 18 (5.6%) operated without interruption on 2026-08-07; the body of a
    # Sudanese national in transit from Ombayi (Ariwara) to Uganda for burial
    # was notified and validated but NOT swabbed on 2026-08-04.  Offset by a
    # seventh consecutive week of zero importations.  Net +3% on Ituri.
    "Uganda":                   {"Ituri": 0.1800, "North Kivu": 0.1480, "Haut-Uele": 0.0170, "Tshopo": 0.0064, "South Kivu": 0.0159},
    # Haut-Uele coefficient +41%: province +49% in five days; Gombari (Watsa
    # territory, north-east Haut-Uele) newly affected 2026-08-05, its Apodo
    # point of control the province's busiest (3 177 crossings, 19% of the
    # provincial total, 2026-07-30); nine alerts notified at Haut-Uele points of
    # entry on 2026-08-07 -- the first ever in the province -- of which NONE was
    # validated, isolated or referred; activation 9-10 of 38 (23.7-26.3%) amid
    # stock-outs of inputs, PPE and water and non-payment of providers; no
    # standard treatment centre in the six affected health zones.  Ituri +15%:
    # Aru reactivated on the Ariwara-Aru-Mahagi corridor that WHO describes as
    # running onward to Eastern Equatoria State.
    "South Sudan":              {"Ituri": 0.0600, "North Kivu": 0.0033, "Haut-Uele": 0.1850, "Tshopo": 0.0065, "South Kivu": 0.0000},
    # North Kivu -9%: the province's share of new confirmations fell from 31.0%
    # (2026-08-02) to ~12.8% (2026-08-04..07).
    "Rwanda":                   {"Ituri": 0.0079, "North Kivu": 0.0720, "Haut-Uele": 0.0000, "Tshopo": 0.0026, "South Kivu": 0.0922},
    "Burundi":                  {"Ituri": 0.0045, "North Kivu": 0.0300, "Haut-Uele": 0.0000, "Tshopo": 0.0045, "South Kivu": 0.1356},
    # Bas-Uele -- the DRC province that actually borders CAR -- is now feeding
    # suspected-case samples into the response: Tshopo's laboratory received and
    # unpacked 12 samples from Bas-Uele suspected cases on 2026-08-03 and
    # continued to receive them on 2026-08-06.  Bafwasende (Tshopo) newly
    # affected 2026-08-05.  Haut-Uele coefficient raised but held well below
    # South Sudan's, because Haut-Uele borders South Sudan directly while CAR is
    # one province (Bas-Uele) removed.
    "Central African Republic": {"Ituri": 0.0084, "North Kivu": 0.0000, "Haut-Uele": 0.0800, "Tshopo": 0.0900, "South Kivu": 0.0000},
    "Kenya":                    {"Ituri": 0.0140, "North Kivu": 0.0100, "Haut-Uele": 0.0040, "Tshopo": 0.0033, "South Kivu": 0.0067},
    # Riverine channel firmer: a confirmed Ebola death occurred on a boat that
    # had left Kisangani between 19 and 21 July; the Avakubi point of control
    # was activated and Bafwasende installed; 85 river shipowners and river
    # commissariat actors trained under the "River without Ebola" project.
    "Republic of the Congo":    {"Ituri": 0.0065, "North Kivu": 0.0065, "Haut-Uele": 0.0140, "Tshopo": 0.1700, "South Kivu": 0.0065},
    "Tanzania":                 {"Ituri": 0.0042, "North Kivu": 0.0120, "Haut-Uele": 0.0000, "Tshopo": 0.0042, "South Kivu": 0.0504},
    "Zambia":                   {"Ituri": 0.0037, "North Kivu": 0.0072, "Haut-Uele": 0.0000, "Tshopo": 0.0037, "South Kivu": 0.0112},
    "Angola":                   {"Ituri": 0.0041, "North Kivu": 0.0041, "Haut-Uele": 0.0000, "Tshopo": 0.0082, "South Kivu": 0.0041},
}
NEIGHBOURS = list(C.keys())
SCALE = 1e-3

# --------------------------------------------------------------------------
# 5.  Establishment term
# --------------------------------------------------------------------------
# q_i = P(>=1 DETECTED onward generation | importation).  Branching process with
# negative-binomial offspring, P = 1 - (k/(k+R))^k.
#   k = 0.18  -- Althaus CL, Lancet Infect Dis 2015;15:507-8 (EVD superspreading;
#                R = 0.95, k = 0.18, 72% of cases generate no secondary case)
#                https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext
#   R by introduction type -- Toth DJA et al., Emerg Infect Dis 2015;21(8):
#                travellers R = 2.9, evacuated patients R = 0.05, locally
#                acquired under control R = 0.3
#                https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article
# giving P = 0.16 (R = 0.3), 0.28 (R = 0.95), 0.40 (R = 2.9).
# Empirical anchors: Uganda 2026 -- 15 importations produced one seeding event
# and 5 local cases (data/processed/uganda/numerical_data_uganda_numerical_values.csv);
# Uganda 2019 -- 4 importations, no onward generation; West Africa 2014 --
# Nigeria and Mali seeded, Senegal did not.
# Values are STRUCTURAL PRIORS, ordered by expected first-case detection delay.
# Rwanda, Kenya and Zambia trimmed this run: WHO (2026-08-02) reports repeat
# readiness assessments expanded from three to six high-priority countries, the
# three joiners being Kenya, Rwanda and Zambia.
Q = {
    "Central African Republic": 0.38,
    "South Sudan":              0.32,
    "Republic of the Congo":    0.30,
    "Tanzania":                 0.26,
    "Angola":                   0.26,
    "Zambia":                   0.25,
    "Burundi":                  0.25,
    "Rwanda":                   0.17,
    "Kenya":                    0.17,
    "Uganda":                   0.14,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by +k.  EVD serial interval
# ~15 days plus a detection lag, so an importation arriving in week +4 cannot
# show a detected second generation inside the window; the non-zero value at +1
# allows for an importation that already occurred undetected before the anchor.
# Guarantees local <= imported and monotonicity by construction.
G = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01   # reporting floor -- no cell reports 0.00 for a real rare event

# --------------------------------------------------------------------------
# 6.  Compute
# --------------------------------------------------------------------------

def province_cases(k):
    """Cases by province in horizon-week k (0-indexed), incl. the anchor tail."""
    out = {}
    for p in PROVINCES:
        v = WEEKLY_CASES[k] * SHARES[p][k]
        if k == 0:
            v += TAIL * SHARES[p][0]
        out[p] = v
    return out


lam_cum = {n: [0.0] * 4 for n in NEIGHBOURS}
for n in NEIGHBOURS:
    run = 0.0
    for k in range(4):
        pc = province_cases(k)
        lam = sum(C[n][p] * SCALE * pc[p] for p in PROVINCES)
        lam += C[n]["South Kivu"] * SCALE * SK_CLUSTER[k]
        run += lam
        lam_cum[n][k] = run

P_IMP = {n: [1.0 - math.exp(-lam_cum[n][k]) for k in range(4)] for n in NEIGHBOURS}
P_LOC = {n: [P_IMP[n][k] * Q[n] * G[k] for k in range(4)] for n in NEIGHBOURS}

# ANY_NEIGHBOUR: 1 - prod(1 - p_i) over the UNROUNDED model probabilities, under
# an explicit approximate-independence assumption.  Unrounded rather than
# rounded, because aggregating ten floored 0.01 values would overstate the
# aggregate (1 - 0.99^10 = 0.10 against a true ~0.005).
ANY_IMP = [1.0 - math.prod(1.0 - P_IMP[n][k] for n in NEIGHBOURS) for k in range(4)]
ANY_LOC = [1.0 - math.prod(1.0 - P_LOC[n][k] for n in NEIGHBOURS) for k in range(4)]


def rep(x):
    return round(max(x, FLOOR), 2)


# --------------------------------------------------------------------------
# 7.  Write the CSV
# --------------------------------------------------------------------------

anchor = dt.date.fromisoformat(ANCHOR_DATE)
rows = []
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for event in ("imported_case", "local_transmission"):
        for k, hd in enumerate(HORIZON_DATES):
            if n == "ANY_NEIGHBOUR":
                p = (ANY_IMP if event == "imported_case" else ANY_LOC)[k]
            else:
                p = (P_IMP if event == "imported_case" else P_LOC)[n][k]
            rows.append([
                FORECAST_DATE, ANCHOR_DATE,
                (dt.date.fromisoformat(hd) - anchor).days,
                SOURCE_COUNTRIES, n, event, f"+{k+1}", hd, f"{rep(p):.2f}",
            ])

with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                "source_countries", "neighbour_country", "event", "horizon",
                "horizon_date", "probability"])
    w.writerows(rows)

# --------------------------------------------------------------------------
# 8.  Diagnostics and self-check
# --------------------------------------------------------------------------

print(f"anchor {ANCHOR_DATE}: {ANCHOR_CONFIRMED} confirmed / {ANCHOR_DEATHS} deaths")
print(f"weekly fit ratio {RAW_RATIO:.4f} -> damped^{DAMP} = {RATIO:.4f}")
print(f"week ending 2026-08-09 (5 realized days + 2 imputed) = {WEEK_0809:.0f}")
print("projected weekly confirmed +1..+4 :",
      " ".join(f"{v:.0f}" for v in WEEKLY_CASES),
      f"(total {sum(WEEKLY_CASES) + TAIL:.0f} incl. {TAIL:.0f} anchor tail)")

print("\n--- reported (unrounded) ---")
hdr = f"{'neighbour':<26}" + "".join(f"imp+{k+1:<7}" for k in range(4)) + "".join(f"loc+{k+1:<7}" for k in range(4))
print(hdr)
for n in NEIGHBOURS:
    line = f"{n:<26}"
    for k in range(4):
        line += f"{rep(P_IMP[n][k]):.2f}({P_IMP[n][k]:.4f}) "
    for k in range(4):
        line += f"{rep(P_LOC[n][k]):.2f}({P_LOC[n][k]:.4f}) "
    print(line)
line = f"{'ANY_NEIGHBOUR':<26}"
for k in range(4):
    line += f"{rep(ANY_IMP[k]):.2f}({ANY_IMP[k]:.4f}) "
for k in range(4):
    line += f"{rep(ANY_LOC[k]):.2f}({ANY_LOC[k]:.4f}) "
print(line)

# -- falsification check against the observed zero-importation record ---------
# Cumulative confirmed cases by province at the anchor (in-repo): Ituri 3 656
# (INSP: Ituri concentrates 87.1% of cumulative cases), North Kivu ~450,
# Haut-Uele 91, Tshopo 9, South Kivu 3; national 4 209.
CUM_P = {"Ituri": 3656.0, "North Kivu": 450.0, "Haut-Uele": 91.0,
         "Tshopo": 9.0, "South Kivu": 3.0}
print("\n--- model vs the observed record ---")
tot = 0.0
for n in NEIGHBOURS:
    if n == "Uganda":
        continue
    e = sum(C[n][p] * SCALE * CUM_P[p] for p in PROVINCES)
    tot += e
    print(f"  E[importations to anchor] {n:<26} {e:.4f}")
print(f"  nine non-Uganda neighbours: E = {tot:.3f}, "
      f"P(observe zero) = {math.exp(-tot):.3f}; observed zero -> not falsified")

# Uganda post-closure window: DRC added 4 209 - 1 048 = 3 161 confirmed cases
# between 2026-06-22 (day after Uganda's last confirmed case) and the anchor,
# with zero importations into Uganda.
POST = 3161.0
post_split = {"Ituri": 0.85, "North Kivu": 0.115, "Haut-Uele": 0.028,
              "Tshopo": 0.003, "South Kivu": 0.004}
eu = sum(C["Uganda"][p] * SCALE * POST * post_split[p] for p in PROVINCES)
print(f"  Uganda post-2026-06-21 window: E = {eu:.3f}, "
      f"P(observe zero) = {math.exp(-eu):.3f}; observed zero -> not falsified")
# Rule of three on the same window: <= 3/3161 = 9.5e-4 detected importations
# per confirmed case for the most connected neighbour, at 95% confidence.
print(f"  rule-of-three ceiling on any single neighbour: "
      f"{3.0/POST:.2e} importations per confirmed case")

# -- structural self-check ---------------------------------------------------
print("\n--- self-check ---")
ok = True
with open(OUT_CSV) as fh:
    rd = list(csv.DictReader(fh))
assert len(rd) == 88, len(rd)
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        seq = [float(r["probability"]) for r in rd
               if r["neighbour_country"] == n and r["event"] == ev]
        assert len(seq) == 4
        if any(b < a for a, b in zip(seq, seq[1:])):
            ok = False
            print("  NON-MONOTONE", n, ev, seq)
        if any(p < 0 or p > 1 for p in seq):
            ok = False
            print("  OUT OF RANGE", n, ev, seq)
for n in NEIGHBOURS:
    for k in range(4):
        i = [float(r["probability"]) for r in rd if r["neighbour_country"] == n
             and r["event"] == "imported_case"][k]
        l = [float(r["probability"]) for r in rd if r["neighbour_country"] == n
             and r["event"] == "local_transmission"][k]
        if l > i:
            ok = False
            print("  LOCAL > IMPORTED", n, k, l, i)
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        ps = [float(r["probability"]) for r in rd if r["event"] == ev
              and r["horizon"] == f"+{k+1}" and r["neighbour_country"] != "ANY_NEIGHBOUR"]
        a = [float(r["probability"]) for r in rd if r["event"] == ev
             and r["horizon"] == f"+{k+1}" and r["neighbour_country"] == "ANY_NEIGHBOUR"][0]
        good = max(ps) <= a <= sum(ps) + 1e-9
        ok &= good
        print(f"  ANY bound {ev:<19} +{k+1}: {max(ps):.2f} <= {a:.2f} <= "
              f"{sum(ps):.2f}  {'OK' if good else 'FAIL'}")
assert all(dt.date.fromisoformat(h).weekday() == 6 for h in HORIZON_DATES)
assert all(r["source_countries"] == "DRC" for r in rd)
assert not any(r["neighbour_country"] == "DRC" for r in rd)
print(f"  88 rows, monotone, local<=imported, Sundays, DRC never a target: "
      f"{'ALL OK' if ok else 'FAILURES ABOVE'}")
print(f"\nwrote {OUT_CSV}")
