#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date        2026-12-15   (Tuesday)
information cutoff   2026-12-15   (shared issue time, pipeline runtime contract)
anchor_date          2026-12-12   (Saturday; last dated row of the DRC daily series)
current_week_ending  2026-12-13   (Sunday; epi week 50, Mon 7 Dec - Sun 13 Dec 2026)
country              DRC

SCOPE.  Reporting DELAY only.  The denominator is the cohort of epi-week-50 cases (by symptom
onset) and deaths (by date of death) that will EVENTUALLY be reported as confirmed.  Cases and
deaths that are never reported at all are EXCLUDED (separate underreporting task).

The script produces EVERY value written to
    forecasts/future_underreporting/2026-12-15_full.csv
and prints the whole derivation.  Numpy is used only for vectorised arithmetic; the normal CDF is
evaluated with an Abramowitz & Stegun 7.1.26 rational approximation (abs. error < 1.5e-7), far
below the third decimal place that is written out.

SAFETY BOUNDARY.  Only population-level surveillance quantities enter: counts, coverage shares,
completeness percentages, queue lengths, bed-occupancy shares, facility-network availability
statements and throughput proxies.  No laboratory, clinical, sample-handling, treatment or other
operational protocol detail is used, reproduced or relied on anywhere in this file.
"""

import csv
import datetime as dt
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(REPO, "forecasts", "future_underreporting")
OUTCSV = os.path.join(OUTDIR, "2026-12-15_full.csv")
PRIORCSV = os.path.join(OUTDIR, "2026-12-08_full.csv")

SEED = 20261215
NREP = 120_000          # replicates for the published quantiles
NSENS = 40_000          # paired stream for the sensitivity grid

D = lambda s: dt.date.fromisoformat(s)


def rule(title):
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


# ----------------------------------------------------------------------------------------------
# 0.  SERIES, ANCHOR AND COHORT WEEK  -- all derived, none assumed
# ----------------------------------------------------------------------------------------------
rule("0.  SERIES PROVENANCE, DERIVED ANCHOR AND DERIVED COHORT WEEK")

rows = list(csv.DictReader(open(SERIES, newline="")))
cases, deaths, iso = {}, {}, {}
for r in rows:
    d = D(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        iso[d] = int(r["national_suspected_cases_in_isolation"])

FORECAST_DATE = D("2026-12-15")
dated = sorted(set(cases) | set(deaths))
ANCHOR = max(d for d in dated if d <= FORECAST_DATE)
assert ANCHOR == D("2026-12-12"), ANCHOR
assert cases[ANCHOR] == 13_210 and deaths[ANCHOR] == 6_598, (cases[ANCHOR], deaths[ANCHOR])

CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)   # latest Sunday
assert CWE == D("2026-12-13") and CWE.weekday() == 6, CWE
COHORT = [CWE - dt.timedelta(days=6 - i) for i in range(7)]                  # Mon 7 .. Sun 13 Dec
assert COHORT[0] == D("2026-12-07") and COHORT[-1] == CWE
HORIZ = [CWE + dt.timedelta(days=7 * k) for k in range(5)]
assert [h.isoformat() for h in HORIZ[1:]] == \
       ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10"], HORIZ

print(f"  series file                 {os.path.relpath(SERIES, REPO)}")
print(f"  dated rows                  {len(rows)}  ({rows[0]['date']} -> {rows[-1]['date']})")
print(f"  forecast_date               {FORECAST_DATE}")
print(f"  anchor_date (derived)       {ANCHOR}  ({ANCHOR.strftime('%A')})")
print(f"  anchor                      {cases[ANCHOR]:,} confirmed cases / {deaths[ANCHOR]:,} confirmed deaths")
print(f"  current_week_ending (calc)  {CWE}  ({CWE.strftime('%A')}) = epi week 50")
print(f"  cohort days                 {COHORT[0]} .. {COHORT[-1]}")
print(f"  horizon week endings        {', '.join(h.isoformat() for h in HORIZ[1:])}")
print(f"  OBSERVED cohort days        {sum(1 for d in COHORT if d in cases)} of 7 "
      f"-- Sun {CWE} is NOT yet published, so the cohort week is right-truncated in the DATA")
print( "                              as well as by reporting delay.  The published fractions use NO")
print( "                              completion rule; only the implied counts of section 10 do.")

hole_days = [D("2026-11-02")]
blank_days = [D("2026-10-07"), D("2026-10-08")]
print("\n  pipeline holes, full inventory:")
for d in hole_days:
    print(f"    {d}  no row at all                  -> consecutive weeks absent: 6")
for d in blank_days:
    print(f"    {d}  row present, both metrics blank -> consecutive weeks blank : 10")
assert all(d not in cases and d not in deaths for d in hole_days + blank_days)
for d in COHORT[:-1]:
    assert d in cases and d in deaths, d
print("    all six published cohort days carry BOTH metrics with no blank cell")

# ----------------------------------------------------------------------------------------------
# 1.  NO-REVISION ASSERTION
# ----------------------------------------------------------------------------------------------
rule("1.  THE SERIES NEVER REVISES -- asserted against every value the 2026-12-08 run quoted")
NOREV = {"2026-10-30": (10_414, 5_058), "2026-10-31": (10_467, 5_103),
         "2026-11-07": (10_920, 5_323), "2026-11-14": (11_376, 5_568),
         "2026-11-20": (11_762, 5_775), "2026-11-22": (11_886, 5_832),
         "2026-11-29": (12_366, 6_082), "2026-12-05": (12_758, 6_332)}
for k, (c, dd) in NOREV.items():
    assert cases[D(k)] == c and deaths[D(k)] == dd, k
    print(f"    {k}  {c:,} / {dd:,}   unchanged")
print("  A vintage diff of the TEN data-sync commits of this file (git show <commit>:...) returns")
print("  exactly ONE change in its whole history: the blank 2026-10-30 death cell being filled")
print("  (10 414/'' -> 10 414/5 058) between the 2026-11-03 and 2026-11-10 vintages.  No case or")
print("  death value has ever been revised downward or upward in place.")
print("  => backfill can only ever appear as an ADDITION to a LATER reporting week, never as a")
print("     correction to the week it belongs to, so occurrence-date backfill is invisible in this")
print("     series by construction and the published fractions remain unscorable (section 8).")

# ----------------------------------------------------------------------------------------------
# 2.  WEEKLY INCREMENTS, DYNAMICAL BIAS AND THE CHANNEL DECOMPOSITION OF THE DEATH FALL
# ----------------------------------------------------------------------------------------------
rule("2.  REPORT-DATE WEEKLY INCREMENTS AND THE METRIC-SPECIFIC DYNAMICAL-BIAS TERM")


def week_inc(end, series):
    return series[end] - series[end - dt.timedelta(days=7)]


for wk in ["2026-11-01", "2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06"]:
    e = D(wk)
    print(f"    full week ending {wk}   dcases {week_inc(e, cases):4d}   ddeaths {week_inc(e, deaths):4d}")

EW49_MS_C = cases[D("2026-12-05")] - cases[D("2026-11-29")]
EW49_MS_D = deaths[D("2026-12-05")] - deaths[D("2026-11-29")]
EW50_MS_C = cases[ANCHOR] - cases[D("2026-12-06")]
EW50_MS_D = deaths[ANCHOR] - deaths[D("2026-12-06")]
assert (EW49_MS_C, EW49_MS_D) == (392, 250) and (EW50_MS_C, EW50_MS_D) == (370, 214)
EW49_FULL_C = cases[D("2026-12-06")] - cases[D("2026-11-29")]
EW49_FULL_D = deaths[D("2026-12-06")] - deaths[D("2026-11-29")]
assert (EW49_FULL_C, EW49_FULL_D) == (474, 302)
print(f"\n    EW49 Mon-Sat  {EW49_MS_C} cases / {EW49_MS_D} deaths   (full EW49 now observed: "
      f"{EW49_FULL_C} / {EW49_FULL_D})")
print(f"    EW50 Mon-Sat  {EW50_MS_C} cases / {EW50_MS_D} deaths   (Sun 13 Dec not yet published)")
G_C = EW50_MS_C / EW49_MS_C
G_D = EW50_MS_D / EW49_MS_D
print(f"    LIKE-FOR-LIKE Mon-Sat ratio   cases {G_C:.4f} ({100*(G_C-1):+.2f} %)"
      f"   deaths {G_D:.4f} ({100*(G_D-1):+.2f} %)")
print("    BOTH metrics now fall; last week they diverged (cases -9.26 %, deaths +11.61 %).")

DYNBIAS_PER_PCT = 0.104          # % of delay lengthening per 1 % weekly RISE (Charniga et al. 2024)
DYNBIAS_CAP = 1.20               # %


def dynbias(pct):
    return max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * pct))


ADJ_CASES_DYNBIAS = dynbias(100 * (G_C - 1))
print(f"    ADJ_CASES_DYNBIAS = {DYNBIAS_PER_PCT} x {100*(G_C-1):.2f} = {ADJ_CASES_DYNBIAS:+.3f} %")

# ----------------------------------------------------------------------------------------------
# 3.  NARRATIVE DAY TABLE AND THE FOUR RECONCILIATION AXES   (spread_summary 0/1/8, SitReps 207-212)
# ----------------------------------------------------------------------------------------------
rule("3.  NARRATIVE DAY TABLE AND THE FOUR RECONCILIATION AXES (SitReps N 207-212)")
#      date          N    cases deaths comm  cte  Ituri  NK   HU  Tshopo
DAYS = [
    ("2026-12-07", 207, 48, 32, 15, 17, 11, 36, 1, 0),
    ("2026-12-08", 208, 68, 29, 15, 14, 28, 38, 2, 0),
    ("2026-12-09", 209, 81, 50, 35, 15, 39, 41, 0, 1),
    ("2026-12-10", 210, 68, 50, 27, 23, 24, 42, 2, 0),
    ("2026-12-11", 211, 53, 30, 15, 15, 22, 29, 2, 0),
    ("2026-12-12", 212, 52, 23, 14,  9, 14, 35, 3, 0),
]
print("   day         N    cases deaths  comm  cte   Ituri   NK   HU  Tsh")
ax1 = ax3c = ax3d = ax4 = 0
for (ds, n, c, dd, com, cte, it, nk, hu, ts) in DAYS:
    print(f"   {ds}  {n}   {c:4d}  {dd:4d}   {com:4d} {cte:4d}   {it:5d} {nk:4d} {hu:3d} {ts:3d}")
    ax1 += (com + cte == dd)
    ax4 += (it + nk + hu + ts == c)
    ax3c += (cases[D(ds)] - cases[D(ds) - dt.timedelta(days=1)] == c)
    ax3d += (deaths[D(ds)] - deaths[D(ds) - dt.timedelta(days=1)] == dd)
print(f"\n   axis 1  community + intra-CTE = the day's confirmed deaths      {ax1} of 6")
print(f"   axis 3  series increment       = narrative new count   cases {ax3c} of 6, deaths {ax3d} of 6")
print(f"   axis 4  provincial counts sum  = the day's national cases       {ax4} of 6")
assert ax1 == 6 and ax3c == 6 and ax3d == 6 and ax4 == 6
assert sum(d[2] for d in DAYS) == EW50_MS_C and sum(d[3] for d in DAYS) == EW50_MS_D
print("   ALL FOUR AXES CLOSE EXACTLY -- the cleanest reconciliation of the run series.")

# axis 2: the Ituri specimen-origin route (ctx 265 / npi 5) -- counts, not percentages
#          date,  Ituri new-sample positives, Ituri post-mortem positives, Ituri new confirmed cases,
#          Ituri community deaths confirmed by post-mortem swab (spread 1)
ITURI_ORIGIN = [("2026-12-10", 14, 10, 24, 10),
                ("2026-12-11", 15,  7, 22,  7),
                ("2026-12-12", 13,  1, 14,  1)]
print("\n   axis 2  ITURI SPECIMEN-ORIGIN ROUTE (the w_od measurement) -- counts, three days:")
for ds, newp, pmp, conf, comd in ITURI_ORIGIN:
    ok1 = (newp + pmp == conf)
    ok2 = (pmp == comd)
    print(f"      {ds}  new-sample positives {newp:3d} + post-mortem positives {pmp:3d} = {newp+pmp:3d}"
          f"  vs {conf:3d} confirmed  [{'OK' if ok1 else 'FAIL'}];"
          f"  post-mortem positives = community deaths {comd:3d}  [{'OK' if ok2 else 'FAIL'}]")
    assert ok1 and ok2, ds
print("      -> EXACT on all three days that carry counts.  The identity")
print("         'community death confirmed by post-mortem swab' == 'a confirmed case that never")
print("         travelled the onset-dated living-case channel' is therefore MEASURED, not assumed,")
print("         and the national post-mortem share can be read straight off the day table.")
print("      -> North Kivu does NOT reconcile the same way (10 Dec 15+14=29 vs 42 confirmed;")
print("         11 Dec 16+10=26 vs 29; 12 Dec 13+12=25 vs 35): the province confirms cases from")
print("         samples taken on EARLIER days, which is itself a lag signal, priced in PROVREPORT.")

NKsh = sum(d[7] for d in DAYS) / EW50_MS_C
ITsh = sum(d[6] for d in DAYS) / EW50_MS_C
HUsh = sum(d[8] for d in DAYS) / EW50_MS_C
print(f"\n   provincial shares of the week's cases: North Kivu {NKsh:.3f}, Ituri {ITsh:.3f}, "
      f"Haut-Uele {HUsh:.3f}  (EW49: 0.566 / 0.395 / 0.036)")

COM_50 = sum(d[4] for d in DAYS)
CTE_50 = sum(d[5] for d in DAYS)
COM_49_MS = 26 + 25 + 27 + 30 + 20 + 30          # SitReps N 200-205, Mon-Sat of EW49
CTE_49_MS = 14 + 15 + 20 + 19 + 11 + 13
assert COM_49_MS + CTE_49_MS == EW49_MS_D and COM_50 + CTE_50 == EW50_MS_D
COM_SHARE_50 = COM_50 / EW50_MS_D
COM_SHARE_49_MS = COM_49_MS / EW49_MS_D
print(f"   community share of confirmed deaths, Mon-Sat: EW49 {COM_SHARE_49_MS:.3f} -> "
      f"EW50 {COM_SHARE_50:.3f}  ({100*(COM_SHARE_50-COM_SHARE_49_MS):+.2f} pp)")

# ---- THE CHANNEL DECOMPOSITION OF THE DEATH FALL  (new rule this run) -------------------------
rule("3b.  THE DEATH FALL IS ENTIRELY IN THE COMMUNITY CHANNEL -- throttle vs true decline")
G_COM = COM_50 / COM_49_MS
G_CTE = CTE_50 / CTE_49_MS
print(f"   Mon-Sat community deaths {COM_49_MS} -> {COM_50}   ({100*(G_COM-1):+.2f} %)")
print(f"   Mon-Sat intra-CTE deaths {CTE_49_MS} -> {CTE_50}   ({100*(G_CTE-1):+.2f} %)")
print(f"   Mon-Sat confirmed cases  {EW49_MS_C} -> {EW50_MS_C}   ({100*(G_C-1):+.2f} %)")
print( "   The whole -14.4 % fall in reported deaths sits in the channel whose throughput INSP")
print( "   itself documents as throttled this week (North Kivu swabbed 2 bodies on 8 Dec against")
print( "   69 burials; a 76-99 alert queue carried every day; Tshopo 1-3 swabs against 8-17 burial")
print( "   alerts a day; bodies unsecured at Musienene/Kalunguta and uncollected at Mandima,")
print( "   Haut-Uele and the Tshopo PK15 crossing).  The unthrottled channel is FLAT.")
THROTTLE_ATTRIB_DAMP = 0.55      # share of the EXCESS community fall charged to throttling
SUPPRESSION = 1.0 - (G_COM / G_C)
print(f"\n   raw suppression  = 1 - (community ratio / case ratio) = 1 - {G_COM:.4f}/{G_C:.4f} "
      f"= {100*SUPPRESSION:.2f} %")
F_EFF = SUPPRESSION * THROTTLE_ATTRIB_DAMP
print(f"   THROTTLE_ATTRIB_DAMP {THROTTLE_ATTRIB_DAMP} -> effective suppression {100*F_EFF:.2f} %")
COM_50_CORR = COM_50 / (1.0 - F_EFF)
COM_SHARE_50_CORR = COM_50_CORR / (COM_50_CORR + CTE_50)
print(f"   throttle-corrected community count {COM_50} -> {COM_50_CORR:.1f}; corrected share "
      f"{COM_SHARE_50_CORR:.4f} (raw {COM_SHARE_50:.4f})")
# the dynamical-bias term for the two death channels
ADJ_COM_DYNBIAS = dynbias(100 * (G_C - 1))       # TRUE-decline component only
ADJ_CTE_DYNBIAS = dynbias(100 * (G_CTE - 1))     # the unthrottled channel's own ratio
THROTTLE_PER_PCT = 0.040
ADJ_COM_THROTTLE = THROTTLE_PER_PCT * 100 * SUPPRESSION * THROTTLE_ATTRIB_DAMP
print(f"\n   ADJ_COM_DYNBIAS  = {DYNBIAS_PER_PCT} x {100*(G_C-1):.2f} (case ratio, not the community")
print(f"                      ratio -- the fall it would otherwise credit is the throttle)"
      f" = {ADJ_COM_DYNBIAS:+.3f} %")
print(f"   ADJ_CTE_DYNBIAS  = {DYNBIAS_PER_PCT} x {100*(G_CTE-1):.2f} = {ADJ_CTE_DYNBIAS:+.3f} %")
print(f"   ADJ_COM_THROTTLE = {THROTTLE_PER_PCT} x {100*SUPPRESSION:.2f} x {THROTTLE_ATTRIB_DAMP} "
      f"= {ADJ_COM_THROTTLE:+.3f} %   (NEW channel)")
print( "   A purely mechanistic reading (f x clearance lag / channel mean) would put the community")
print( "   lengthening near +5 %; the attribution between throttle and true decline is genuinely")
print( "   uncertain, so the charge is kept at the scale of the other named channels and the full")
print( "   mechanistic reading is carried in the sensitivity grid instead.")

# ----------------------------------------------------------------------------------------------
# 4.  RUNNING-MEDIAN BATCH BOUND  (Tariq et al. 2025, Nowcast-It)
# ----------------------------------------------------------------------------------------------
rule("4.  RUNNING-MEDIAN BATCH BOUND (Nowcast-It rule: excess over the median of the previous 3)")


def batch_bound(leadin, week):
    hist, exc = list(leadin), []
    for v in week:
        exc.append(max(0, v - sorted(hist[-3:])[1]))
        hist.append(v)
    return exc, sum(exc) / sum(week)


exc_c, bound_c = batch_bound([51, 90, 82], [d[2] for d in DAYS])     # 4, 5, 6 Dec lead-in
exc_d, bound_d = batch_bound([31, 43, 52], [d[3] for d in DAYS])
print(f"   cases  daily {[d[2] for d in DAYS]}   excesses {exc_c}   bound {sum(exc_c)}/{EW50_MS_C}"
      f" = {bound_c:.3f}   (EW49 0.099, EW48 0.088)")
print(f"   deaths daily {[d[3] for d in DAYS]}   excesses {exc_d}   bound {sum(exc_d)}/{EW50_MS_D}"
      f" = {bound_d:.3f}   (EW49 0.136, EW48 0.112)")
print( "   The case bound is the LOWEST of the run series; the death bound the HIGHEST (the 9-10 Dec")
print( "   pair of 50s against a running median of 32).  q moves in opposite directions accordingly.")

# ----------------------------------------------------------------------------------------------
# 5.  PIPELINE EVIDENCE, WITH ARITHMETIC
# ----------------------------------------------------------------------------------------------
rule("5.  PIPELINE EVIDENCE, WITH ARITHMETIC")

# ---- 5.1 laboratory throughput: provincial received / analysed, both weeks on the SAME basis ---
#        day            NK          Ituri        HautUele   Tshopo     BasUele    NordUbangi
LAB50 = [("2026-12-07", (181, 181), (189, 189), (22, 22), (9, 9),   (32, 20), (0, 0)),
         ("2026-12-08", (290, 290), (270, 270), (21, 21), (23, 23), (3, 3),   (8, 3)),
         ("2026-12-09", (301, 299), (244, 244), (17, 17), (6, 6),   (16, 12), (0, 0)),
         ("2026-12-10", (217, 210), (206, 206), (18, 18), (15, 15), (17, 12), (0, 0)),
         ("2026-12-11", (293, 259), (259, 259), (12, 12), (0, 0),   (6, 0),   (0, 0)),
         ("2026-12-12", (306, 300), (241, 241), (16, 16), (11, 0),  (7, 7),   (0, 0))]
REC50 = sum(sum(p[0] for p in row[1:]) for row in LAB50)
AN50 = sum(sum(p[1] for p in row[1:]) for row in LAB50)
print("   provincial laboratory lines (npi 5, ctx 29), received / analysed:")
for row in LAB50:
    r = sum(p[0] for p in row[1:]); a = sum(p[1] for p in row[1:])
    print(f"      {row[0]}   received {r:5d}   analysed {a:5d}   pending {r-a:4d}")
print(f"      WEEK        received {REC50:5d}   analysed {AN50:5d}   pending {REC50-AN50:4d}")
REC49 = 520 + 545 + 653 + 595 + 547 + 585          # same construction, SitReps N 200-205
AN49_PROV = 514 + 543 + 567 + 488 + 541 + 582
print(f"      EW49 Mon-Sat (same construction)  received {REC49}   analysed {AN49_PROV}")
tpc49r, tpc50r = REC49 / EW49_MS_C, REC50 / EW50_MS_C
tpc49a, tpc50a = AN49_PROV / EW49_MS_C, AN50 / EW50_MS_C
print(f"\n   tests per confirmed case, RECEIVED : EW49 {tpc49r:.3f} -> EW50 {tpc50r:.3f}  "
      f"({100*(tpc50r/tpc49r-1):+.2f} %)   <- the signal carried (conservative)")
print(f"   tests per confirmed case, ANALYSED : EW49 {tpc49a:.3f} -> EW50 {tpc50a:.3f}  "
      f"({100*(tpc50a/tpc49a-1):+.2f} %)")
LAB_DELTA = 100 * (tpc50r / tpc49r - 1)
LAB_TPC_CAP = 8.0
LAB_WEIGHT = 0.70         # direction run of 2 in the SAME sign (expansion, expansion)
LAB_FLIPFLOP_DAMP = 1.00  # RELEASED: no direction reversal this week
LAB_COEF = -0.392
ADJ_CASES_LAB = LAB_COEF * max(-LAB_TPC_CAP, min(LAB_TPC_CAP, LAB_DELTA)) * LAB_WEIGHT * LAB_FLIPFLOP_DAMP
print(f"   ADJ_CASES_LAB = {LAB_COEF} x {LAB_DELTA:+.3f} x {LAB_WEIGHT} x {LAB_FLIPFLOP_DAMP}"
      f" = {ADJ_CASES_LAB:+.3f} %   (the indicator is FLAT: it carries almost no information)")

PEND_PCT = 100.0 * (REC50 - AN50) / REC50
PENDING_PER_PP = 0.1034            # calibrated on the 2026-12-01 run: +0.90 % at 8.70 %
ADJ_CASES_PENDING = PENDING_PER_PP * PEND_PCT
print(f"\n   pending share  EW48 8.70 % -> EW49 6.09 % -> EW50 {PEND_PCT:.2f} %")
print(f"   ADJ_CASES_PENDING = {PENDING_PER_PP} x {PEND_PCT:.2f} = {ADJ_CASES_PENDING:+.3f} %")
print( "   CAVEAT, named and NOT absorbed into the point estimate: INSP's own Tshopo aggregate for")
print( "   7-11 Dec (46 samples received, ONE analysed with a valid result) contradicts its four")
print( "   daily Tshopo lines (9+23+6+15 = 53 received, all resolved).  The daily lines are used,")
print( "   as in EW49; the aggregate is carried as a sensitivity row and charged to PROVREPORT.")

# ---- 5.2 contact follow-up and its base ------------------------------------------------------
CFU49 = [81.3, 81.2, 80.3, 82.6, 82.4, 81.0]
CFU50 = [81.2, 81.6, 83.8, 80.0, 82.8, 82.0]
dCFU = sum(CFU50) / 6 - sum(CFU49) / 6
BASE50 = [31_581, 30_215, 30_309, 30_877, 31_420, 31_353]
BASE49 = [38_367, 39_496, 38_677, 37_217, 31_721, 28_319]
dBASE_IN = 100 * (BASE50[-1] / BASE50[0] - 1)
dBASE_WW = 100 * (sum(BASE50) / sum(BASE49) - 1)
CFU_DAMP = 0.70
CFU_BASE_ARTEFACT_TRIGGER = 15.0
CFU_BASE_ARTEFACT_DAMP = 0.50 if abs(dBASE_IN) > CFU_BASE_ARTEFACT_TRIGGER else 1.00
ADJ_CASES_CFU = -0.40 * dCFU * CFU_DAMP * CFU_BASE_ARTEFACT_DAMP
print(f"\n   contact follow-up, Mon-Sat means   EW49 {sum(CFU49)/6:.2f} % -> EW50 {sum(CFU50)/6:.2f} %"
      f"  ({dCFU:+.2f} pp)")
print(f"   register within the week {BASE50[0]:,} -> {BASE50[-1]:,}  ({dBASE_IN:+.2f} %)  -- STABLE,")
print(f"   so CFU_BASE_ARTEFACT_DAMP is RELEASED to {CFU_BASE_ARTEFACT_DAMP:.2f} (trigger "
      f"{CFU_BASE_ARTEFACT_TRIGGER} %).  Week on week the register is still {dBASE_WW:+.1f} %.")
print(f"   ADJ_CASES_CFU = -0.40 x {dCFU:.2f} x {CFU_DAMP} x {CFU_BASE_ARTEFACT_DAMP} "
      f"= {ADJ_CASES_CFU:+.3f} %")

UNWIND_FLOOR = 0.75


def unwind(prior, target, label):
    """A reversal of a previously cited condition is taken at UNWIND_FLOOR in its first week."""
    v = prior - UNWIND_FLOOR * (prior - target) if target < prior else target
    print(f"   {label:28s} {prior:+.3f} -> target {target:+.3f}  at UNWIND_FLOOR -> {v:+.3f} %")
    return v


print("\n   partial unwinds (UNWIND_FLOOR = 0.75):")
ADJ_CASES_CONTACTBASE = unwind(0.350, 0.100, "ADJ_CASES_CONTACTBASE")   # register rebuilt +10.7 %
ADJ_CASES_LABSECURITY = unwind(0.0875, 0.000, "ADJ_CASES_LABSECURITY")

# ---- 5.3 the front-end cascade ---------------------------------------------------------------
#         day            alerts verified validated investigated transferred  death-alerts
CASC50 = [("2026-12-07", 4400, 4400, 499, 499, 262, 138),
          ("2026-12-08", 5944, 5856, 566, 566, 385, 179),
          ("2026-12-09", 4955, 4955, 566, 444, 267, 180),
          ("2026-12-10", 4593, 4593, 439, 370, 216, 143),
          ("2026-12-11", 4849, 4849, 510, 439, 275, 198),
          ("2026-12-12", 4787, 4787, 447, 374, 219, 205)]
ALERT49 = [5323, 5347, 5728, 4487, 5651, 4625]
A50 = sum(r[1] for r in CASC50)
dALERT = 100 * (A50 / sum(ALERT49) - 1)
ALERTVOL_PER_PCT = 0.250 / 22.3        # calibrated on the 2026-12-08 run: -0.250 % at +22.3 %
ADJ_CASES_ALERTVOL = -ALERTVOL_PER_PCT * dALERT
print(f"\n   national alert volume   EW49 mean {sum(ALERT49)/6:.0f} -> EW50 mean {A50/6:.0f}"
      f"  ({dALERT:+.2f} %)")
print(f"   ADJ_CASES_ALERTVOL = -{ALERTVOL_PER_PCT:.5f} x {dALERT:+.2f} = {ADJ_CASES_ALERTVOL:+.3f} %"
      f"   (hand-set constant replaced by a formula)")

INV50 = sum(r[4] for r in CASC50) / sum(r[3] for r in CASC50)
INV49 = 1.00            # EW49: verification and investigation 100 % on all six days
dINV = 100 * (INV49 - INV50)
INVEST_PER_PP = 0.045
ADJ_CASES_INVESTGAP = INVEST_PER_PP * dINV
print(f"\n   validated alerts INVESTIGATED  EW49 {100*INV49:.1f} % -> EW50 {100*INV50:.1f} %"
      f"  ({-dINV:+.1f} pp)   -- 78.4 / 84.3 / 86.1 / 83.7 % on four of six days")
print(f"   ADJ_CASES_INVESTGAP = {INVEST_PER_PP} x {dINV:.2f} = {ADJ_CASES_INVESTGAP:+.3f} %  (NEW)")
print( "   An unvalidated-then-uninvestigated suspect cannot yet be sampled, so this is the step")
print( "   immediately upstream of ADJ_CASES_TRANSFER and points the other way.")

TR50 = sum(r[5] for r in CASC50) / sum(r[3] for r in CASC50)
TR49 = (287 + 280 + 266 + 228 + 264 + 196) / (557 + 531 + 540 + 449 + 567 + 433)
dTR = 100 * (TR50 - TR49)
TRANSFER_DAMP = 0.60     # 8 Dec is INSP's own inconsistent day (components do not sum to the total)
ADJ_CASES_TRANSFER = -0.16 * dTR * TRANSFER_DAMP
print(f"\n   transferred / validated   EW49 {100*TR49:.2f} % -> EW50 {100*TR50:.2f} %  ({dTR:+.2f} pp)")
print(f"   ADJ_CASES_TRANSFER = -0.16 x {dTR:.2f} x {TRANSFER_DAMP} = {ADJ_CASES_TRANSFER:+.3f} %")

# ---- 5.4 rings and household decontamination -------------------------------------------------
RING_IT50 = [(24, 30), (10, 10), (19, 23), (20, 23), (17, 23), (15, 18)]
RING_IT49 = (17 + 5 + 23 + 10 + 26 + 9, 20 + 5 + 30 + 16 + 35 + 9)
r_it50 = sum(a for a, b in RING_IT50) / sum(b for a, b in RING_IT50)
dRING = 100 * (r_it50 - RING_IT49[0] / RING_IT49[1])
RING_DAMP = 0.70
ADJ_CASES_RING = -0.10 * dRING * RING_DAMP
RING_NK50 = [(35, 49), (22, 36), (37, 49), (31, 43), (31, 36), (30, 52)]
HH_NK50 = [(16, 48), (19, 34), (24, 49), (24, 44), (26, 40), (5, 31)]
RING_NK49 = (27 + 14 + 15 + 44 + 30 + 32, 39 + 25 + 23 + 54 + 38 + 44)
HH_NK49 = (22 + 6 + 38 + 21 + 26, 42 + 26 + 52 + 43 + 46)
dNKRING = 100 * (sum(a for a, b in RING_NK50) / sum(b for a, b in RING_NK50) - RING_NK49[0] / RING_NK49[1])
dNKHH = 100 * (sum(a for a, b in HH_NK50) / sum(b for a, b in HH_NK50) - HH_NK49[0] / HH_NK49[1])
NKRING_DAMP = 0.33
ADJ_CASES_NKRING = -0.10 * (0.5 * (dNKRING + dNKHH)) * NKRING_DAMP
print(f"\n   Ituri ring opening   {100*RING_IT49[0]/RING_IT49[1]:.1f} % -> {100*r_it50:.1f} % "
      f"({dRING:+.1f} pp)   ADJ_CASES_RING = {ADJ_CASES_RING:+.3f} %")
print(f"   North Kivu rings     {100*RING_NK49[0]/RING_NK49[1]:.1f} % -> "
      f"{100*sum(a for a,b in RING_NK50)/sum(b for a,b in RING_NK50):.1f} % ({dNKRING:+.1f} pp); "
      f"households {100*HH_NK49[0]/HH_NK49[1]:.1f} % -> "
      f"{100*sum(a for a,b in HH_NK50)/sum(b for a,b in HH_NK50):.1f} % ({dNKHH:+.1f} pp)")
print(f"   ADJ_CASES_NKRING = -0.10 x {0.5*(dNKRING+dNKHH):.2f} x {NKRING_DAMP} "
      f"= {ADJ_CASES_NKRING:+.3f} %   (SIGN FLIP from EW49's -0.445 %)")

# ---- 5.5 unclassified-suspect stock ----------------------------------------------------------
ISO49 = [iso[D(x)] for x in ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03",
                             "2026-12-04", "2026-12-05"]]
ISO50 = [iso[d] for d in COHORT[:-1]]
dISO = 100 * (sum(ISO50) / sum(ISO49) - 1)
ISO_CAP, ISO_DAMP = 10.0, 0.60
ADJ_CASES_ISOQUEUE = 0.09 * max(-ISO_CAP, min(ISO_CAP, dISO)) * ISO_DAMP
ADJ_CTE_CENSUS = 0.12 * max(-ISO_CAP, min(ISO_CAP, dISO)) * ISO_DAMP
print(f"\n   unclassified-suspect stock (series column)  EW49 mean {sum(ISO49)/6:.1f} -> "
      f"EW50 mean {sum(ISO50)/6:.1f}  ({dISO:+.2f} %)")
print(f"   ADJ_CASES_ISOQUEUE = 0.09 x {dISO:.2f} x {ISO_DAMP} = {ADJ_CASES_ISOQUEUE:+.3f} %")

# ---- 5.6 post-mortem ascertainment ratio -----------------------------------------------------
PM_RATIO = [1.03, 0.76, 0.93, 1.78, 3.35, 0.69, 1.33, 0.56, 1.64, 1.05, 3.45, 0.11]
pm_mean = sum(PM_RATIO) / len(PM_RATIO)
PMASCERT_PER_RATIO = 0.450 / (2.70 - 1.0)        # calibrated on EW49 (2.1-3.3x, mid 2.70 -> +0.450)
ADJ_CASES_PMASCERT_TARGET = PMASCERT_PER_RATIO * max(0.0, pm_mean - 1.0)
print(f"\n   post-mortem / new-sample positivity ratio, 12 province-days: mean {pm_mean:.2f} "
      f"(EW49 2.1-3.3 on all six days); below 1 on six of twelve")
ADJ_CASES_PMASCERT = unwind(0.450, ADJ_CASES_PMASCERT_TARGET, "ADJ_CASES_PMASCERT")

ADJ_CASES_SECURITY = +0.400
ADJ_CASES_PROVREPORT = +0.500      # RAISED: see the list printed below
ADJ_CASES_STRIKES = +0.200
ADJ_CASES_NETWORK = +0.100
print("\n   ADJ_CASES_PROVREPORT raised 0.237 -> +0.500.  Eleven named holes inside the cohort week:")
for s in ["Haut-Uele point-of-entry completeness 29.4 / 23.5 / 29.4 % on 7, 9 and 12 Dec",
          "Haut-Uele laboratory network covering 3 of 13 health zones on EVERY day (23 %)",
          "only 23 of Ituri's 36 health zones reported to the surveillance pillar on 12 Dec",
          "Ituri community-engagement reporting covering 10 of 28 health zones (36 %) on 9 Dec",
          "the Mangala treatment centre unreachable on 10 Dec (case-management 27 of 28)",
          "South Kivu absent from the national alert tables on 7, 8 and 9 Dec",
          "Nord-Ubangi transmitting no point-of-entry indicator at all on 11 Dec",
          "8 Dec: alerts verified+validated+invalidated do NOT sum to the stated total",
          "9 Dec: 566 validated suspects carried forward unchanged while alerts fell 17 %",
          "12 Dec: national verification stated at 100 % while Ituri reports 96.4 %",
          "Tshopo's own 7-11 Dec aggregate contradicts its four daily lines (see 5.1)"]:
    print("      * " + s)

CASE_ADJ = {
    "ADJ_CASES_LAB": ADJ_CASES_LAB,
    "ADJ_CASES_PENDING": ADJ_CASES_PENDING,
    "ADJ_CASES_DYNBIAS": ADJ_CASES_DYNBIAS,
    "ADJ_CASES_CFU": ADJ_CASES_CFU,
    "ADJ_CASES_CONTACTBASE": ADJ_CASES_CONTACTBASE,
    "ADJ_CASES_PMASCERT": ADJ_CASES_PMASCERT,
    "ADJ_CASES_SECURITY": ADJ_CASES_SECURITY,
    "ADJ_CASES_LABSECURITY": ADJ_CASES_LABSECURITY,
    "ADJ_CASES_PROVREPORT": ADJ_CASES_PROVREPORT,
    "ADJ_CASES_TRANSFER": ADJ_CASES_TRANSFER,
    "ADJ_CASES_INVESTGAP": ADJ_CASES_INVESTGAP,
    "ADJ_CASES_STRIKES": ADJ_CASES_STRIKES,
    "ADJ_CASES_NETWORK": ADJ_CASES_NETWORK,
    "ADJ_CASES_RING": ADJ_CASES_RING,
    "ADJ_CASES_NKRING": ADJ_CASES_NKRING,
    "ADJ_CASES_ISOQUEUE": ADJ_CASES_ISOQUEUE,
    "ADJ_CASES_ALERTVOL": ADJ_CASES_ALERTVOL,
}

# ---- 5.7 death side: the community channel ----------------------------------------------------
print("\n   DEATHS -- community channel")
BUR_IT50 = [(39, 54), (62, 84), (62, 108), (67, 83), (50, 67)]      # 10 Dec not published
BUR_IT49 = [(60, 85), (43, 60), (74, 92), (47, 76), (54, 63), (45, 70)]
bur50 = sum(100.0 * a / b for a, b in BUR_IT50) / len(BUR_IT50)
bur49 = sum(100.0 * a / b for a, b in BUR_IT49) / len(BUR_IT49)
BURIAL_DAMP = 0.50
ADJ_COM_BURIAL = -0.28 * (bur50 - bur49) * BURIAL_DAMP
print(f"   Ituri safe-burial completion  EW49 {bur49:.2f} % -> EW50 {bur50:.2f} %  "
      f"({bur50-bur49:+.2f} pp, five published days)")
print(f"   ADJ_COM_BURIAL = -0.28 x {bur50-bur49:.2f} x {BURIAL_DAMP} = {ADJ_COM_BURIAL:+.3f} %")

NK_QUEUE = [99, 89, 76, 78]              # alerts carried over at end of day, 7/8/9/12 Dec
NKBACKLOG_PER_ALERT = 0.850 / 87.0       # calibrated on EW49's anchor-day queue of 87 -> +0.850
ADJ_COM_NKBACKLOG = NKBACKLOG_PER_ALERT * (sum(NK_QUEUE) / len(NK_QUEUE))
print(f"\n   North Kivu burial-alert queue carried over: {NK_QUEUE} (mean {sum(NK_QUEUE)/4:.1f})")
print( "   EW49 had TWO observations (65 on 2 Dec, 87 on 5 Dec); EW50 has a queue on every")
print( "   published day and it never clears.  A death alert not yet processed cannot yet be a")
print( "   confirmed death.")
print(f"   ADJ_COM_NKBACKLOG = {NKBACKLOG_PER_ALERT:.5f} x {sum(NK_QUEUE)/4:.1f} "
      f"= {ADJ_COM_NKBACKLOG:+.3f} %   (hand-set constant replaced by a formula)")

NK_SWABS = [77, 2, 83, 68, 58]           # 7, 8, 9, 11, 12 Dec (10 Dec not published)
nk_med = sorted(NK_SWABS)[len(NK_SWABS) // 2]
nk_deficit = 100 * (1 - sum(NK_SWABS) / (nk_med * len(NK_SWABS)))
NK_DEATH_SHARE = (23 + 20 + 30 + 32 + 15 + 19) / EW50_MS_D
NKSWAB_PER_PCT = 0.0302                  # one third of EW49's multi-week Ituri channel (+0.700)
ADJ_COM_NKSWAB = NKSWAB_PER_PCT * nk_deficit * NK_DEATH_SHARE
print(f"\n   North Kivu post-mortem swabs {NK_SWABS}: TWO on 8 Dec against 69 burials carried out")
print(f"   running median {nk_med}, weekly deficit {nk_deficit:.1f} %, NK share of the week's")
print(f"   confirmed deaths {100*NK_DEATH_SHARE:.1f} %")
print(f"   ADJ_COM_NKSWAB = {NKSWAB_PER_PCT} x {nk_deficit:.1f} x {NK_DEATH_SHARE:.3f} "
      f"= {ADJ_COM_NKSWAB:+.3f} %   (NEW)")

DALERT49 = [160, 159, 170, 179, 170, 154]
DALERT50 = [r[6] for r in CASC50]
print(f"\n   national death alerts  EW49 Mon-Sat {DALERT49} (mean {sum(DALERT49)/6:.1f})")
print(f"                          EW50 Mon-Sat {DALERT50} (mean {sum(DALERT50)/6:.1f}, "
      f"{DALERT50[-1]} ON THE ANCHOR DAY -- the highest of the week)")
print( "   -> no collapse at the observation edge for a second week; the front end of the death")
print( "      channel is sound and the truncation is DOWNSTREAM of it, in burial and swabbing.")
ADJ_COM_DEATHALERTS = unwind(0.1375, 0.000, "ADJ_COM_DEATHALERTS")
ADJ_COM_SWABCOLLAPSE = unwind(0.325, 0.100, "ADJ_COM_SWABCOLLAPSE")   # Ituri failure rates normal
ADJ_COM_ITURIPENDING = unwind(0.075, 0.000, "ADJ_COM_ITURIPENDING")
ADJ_COM_BASUELE = +0.150
ADJ_COM_SECURITY = +0.400      # RAISED from +0.300
ADJ_COM_TSHOPO = +0.150        # SIGN FLIP from -0.100
print("\n   ADJ_COM_SECURITY raised 0.300 -> +0.400; ADJ_COM_TSHOPO flipped -0.100 -> +0.150.")
for s in ["7 Dec  two bodies from an ADF-attributed attack at Belabela (Mandima) not sampled;",
          "       three bodies intercepted at Ituri's crossings, only one secured",
          "8 Dec  five bodies intercepted at Ituri's crossings with no swab taken;",
          "       two bodies at Musienene neither swabbed nor secured",
          "9 Dec  Tshopo: two of 13 swabs carried out, 10 of 28 suspects sampled (family refusals)",
          "11 Dec Haut-Uele lost one body taken away before the burial team arrived;",
          "       Tshopo 17 community burial alerts -> ONE swab, no complete burial",
          "12 Dec three bodies at Musienene and Kalunguta not secured (body bag refused);",
          "       Tshopo PK15 body not intercepted (transporters refused); 12 alerts -> three swabs",
          "11-12  the Ganga pay commission sequestered; aggressions against responders named daily"]:
    print("      " + s)

COM_ADJ = {
    "ADJ_COM_DYNBIAS": ADJ_COM_DYNBIAS,
    "ADJ_COM_THROTTLE": ADJ_COM_THROTTLE,
    "ADJ_COM_NKBACKLOG": ADJ_COM_NKBACKLOG,
    "ADJ_COM_NKSWAB": ADJ_COM_NKSWAB,
    "ADJ_COM_BURIAL": ADJ_COM_BURIAL,
    "ADJ_COM_SWABCOLLAPSE": ADJ_COM_SWABCOLLAPSE,
    "ADJ_COM_DEATHALERTS": ADJ_COM_DEATHALERTS,
    "ADJ_COM_ITURIPENDING": ADJ_COM_ITURIPENDING,
    "ADJ_COM_BASUELE": ADJ_COM_BASUELE,
    "ADJ_COM_SECURITY": ADJ_COM_SECURITY,
    "ADJ_COM_TSHOPO": ADJ_COM_TSHOPO,
}

# ---- 5.8 death side: the intra-CTE channel ----------------------------------------------------
print("\n   DEATHS -- intra-CTE channel")
NK_OCC = [63.9, 76.0, 80.0, 80.2, 79.7, 77.0]           # North Kivu overall bed occupancy, %
OCC_PER_PP = 0.020
dOCC = NK_OCC[-1] - NK_OCC[0]
ADJ_CTE_OCCUPANCY = OCC_PER_PP * dOCC
print(f"   North Kivu bed occupancy across the cohort week {NK_OCC}  ({dOCC:+.1f} pp)")
print( "   ctx 62 (10 Dec) calls the North Kivu network SATURATED; the EW49 credit of -0.350 % for")
print( "   falling occupancy is therefore withdrawn and the channel flips sign.")
print(f"   ADJ_CTE_OCCUPANCY = {OCC_PER_PP} x {dOCC:.1f} = {ADJ_CTE_OCCUPANCY:+.3f} %")
ADJ_CTE_RECONCILE = +0.450        # RE-ESCALATED, not unwound
ADJ_CTE_NORDUBANGI = unwind(0.050, 0.000, "ADJ_CTE_NORDUBANGI")
ADJ_CTE_STRIKE = +0.300           # RAISED from +0.200
ADJ_CTE_STOCKOUT = +0.100
ADJ_CTE_UNAUTHEXIT = +0.150
print("\n   ADJ_CTE_RECONCILE RE-ESCALATED 0.188 -> +0.450: INSP reports on EVERY day 6-12 Dec that")
print( "   the harmonisation and reconciliation of the data between the Data Management pillar and")
print( "   the provinces of Ituri and Tshopo is under way, that a validation meeting is to be held,")
print( "   and that 493 confirmed deaths remain on a separate 'to be allocated' line in Ituri, so")
print( "   'the figures currently published for Ituri and Tshopo may still be revised'.  This is the")
print( "   first week in which a batch revision of the DEATH series is announced as IN PROGRESS")
print( "   rather than inferred from history.")

CTE_ADJ = {
    "ADJ_CTE_DYNBIAS": ADJ_CTE_DYNBIAS,
    "ADJ_CTE_OCCUPANCY": ADJ_CTE_OCCUPANCY,
    "ADJ_CTE_CENSUS": ADJ_CTE_CENSUS,
    "ADJ_CTE_RECONCILE": ADJ_CTE_RECONCILE,
    "ADJ_CTE_NORDUBANGI": ADJ_CTE_NORDUBANGI,
    "ADJ_CTE_STRIKE": ADJ_CTE_STRIKE,
    "ADJ_CTE_STOCKOUT": ADJ_CTE_STOCKOUT,
    "ADJ_CTE_UNAUTHEXIT": ADJ_CTE_UNAUTHEXIT,
}

rule("5b.  NET ADJUSTMENTS (each a named constant; every contribution printed)")
for name, dd in [("DRC cases", CASE_ADJ), ("DRC deaths, community", COM_ADJ),
                 ("DRC deaths, intra-CTE", CTE_ADJ)]:
    print(f"\n   {name}:  net {sum(dd.values()):+.3f} %")
    for k, v in sorted(dd.items(), key=lambda kv: -kv[1]):
        print(f"      {k:26s} {v:+.3f} %")
NET_CASES = sum(CASE_ADJ.values())
NET_COM = sum(COM_ADJ.values())
NET_CTE = sum(CTE_ADJ.values())

# ----------------------------------------------------------------------------------------------
# 6.  WHAT THE PERMITTED EVIDENCE CANNOT ASSESS
# ----------------------------------------------------------------------------------------------
rule("6.  WHAT THE PERMITTED EVIDENCE DOES NOT LET ME ASSESS")
for s in [
    "No reporting triangle and no onset-date curve BY DELAY: the delay PMF is SPECIFIED, not estimated.",
    "No new WHO measurement.  The onset-to-report anchor (median 5 d, p90 14 d) is WHO external",
    "   situation report 27, data as of 15 November 2026 -- now 27 DAYS STALE at the anchor day, and",
    "   a search of all four summary files finds no situation report 28 anywhere in the repository.",
    "No death-to-report delay is published for either death channel.",
    "No turnaround-time series: section 5.1's tests-per-case is a proxy and the cap is a cap.",
    "THE CENTRAL AMBIGUITY OF THIS RUN: whether the -23 % fall in reported community deaths is a",
    "   true decline or a throttled pipeline is NOT determinable from INSP's published counts.",
    "   THROTTLE_ATTRIB_DAMP = 0.55 is a judgement, and the grid carries 0.00 and 1.00.",
    "INSP contradicts itself inside the cohort week on at least four counts (alert components that",
    "   do not sum, 566 validations carried forward, 100 % verification against Ituri's 96.4 %,",
    "   Tshopo's weekly sample aggregate against its own daily lines).  Which side is right is",
    "   not determinable; both readings are carried in the grid.",
    "North Kivu's confirmations exceed its same-day specimen-origin positives on all three days",
    "   that carry counts, so its confirmation lag cannot be measured, only bounded.",
    "Whether the 29 Oct Ituri +314 ever re-enters is unknown 44 days on; whether the IN-PROGRESS",
    "   Ituri/Tshopo reconciliation and the 493 unallocated deaths land inside the forecast window",
    "   is unknown, and q_deaths prices it as a probability, not a date.",
    "Strike, security, supply and payment-arrears effects cannot be separated from one another.",
    "THE HOLIDAY CHANNEL STILL HAS NO IN-OUTBREAK EVIDENCE: this outbreak began in May 2026 and has",
    "   never passed an end-of-year period, so HOLIDAY_DEFER_PROB remains pure prior -- and it now",
    "   reaches one horizon EARLIER than last week (see section 7b).",
    "Never-reported is out of scope here; EW50 supplies fresh examples (Mandima ADF bodies, the",
    "   Tshopo PK15 body, five unswabbed bodies at Ituri's crossings, three unsecured at Musienene",
    "   and Kalunguta) -- those belong to the separate underreporting task.",
    "No current-outbreak figure is taken from the web: the run parameters forbid it, so the ECDC",
    "   and WHO figure pages were deliberately not used as a coherence check on the counts.",
]:
    print("   * " + s if not s.startswith("   ") else s)

# ----------------------------------------------------------------------------------------------
# 7.  THE MODEL
# ----------------------------------------------------------------------------------------------
rule("7.  DELAY MODEL AND PRIORS")

A_S = [0.254829592, -0.284496736, 1.421413741, -1.453152027, 1.061405429]
A_P = 0.3275911


def erf_vec(x):
    """Abramowitz & Stegun 7.1.26; |error| < 1.5e-7."""
    sign = np.sign(x)
    x = np.abs(x)
    t = 1.0 / (1.0 + A_P * x)
    y = 1.0 - (((((A_S[4] * t + A_S[3]) * t) + A_S[2]) * t + A_S[1]) * t + A_S[0]) * t * np.exp(-x * x)
    return sign * y


def Phi(z):
    return 0.5 * (1.0 + erf_vec(z / math.sqrt(2.0)))


def lognorm_cdf(x, med, s):
    if x <= 0:
        return np.zeros_like(med)
    return Phi((math.log(x) - np.log(med)) / s)


def unif_cdf(x, a, b):
    return np.clip((x - a) / (b - a), 0.0, 1.0)


# base bands: unchanged from the 2026-12-01/2026-12-08 BASE.  Each run's ADJ_* set is a COMPLETE
# re-statement of the deviation from that baseline, never a compounding of last week's bands.
BASE = {
    "m_od": (5.0 * 0.88, 5.0 * 1.32),
    "m_pm": (12.0, 17.0),
    "m_com": (9.046, 14.077),
    "m_cte": (6.782, 9.610),
    "s_od": (0.70, 1.00),
    "s_pm": (0.60, 0.95),
    "s_com": (0.96, 1.50),
    "s_cte": (0.56, 1.00),
}
W_OD_BASE = (0.70, 0.82)
W_OD_BLEND = 0.50
# in-week route: 1 - (throttle-corrected post-mortem confirmations / throttle-corrected cohort)
PM_CONF_CORR = COM_50_CORR
W_OD_INWEEK = 1.0 - PM_CONF_CORR / (EW50_MS_C + (COM_50_CORR - COM_50))
W_OD_SHIFT = round(W_OD_BLEND * (W_OD_INWEEK - 0.76), 2)
W_COM_BAND = (0.535, 0.645)
W_COM_SHIFT = round(COM_SHARE_50_CORR - COM_SHARE_49_MS, 3)
Q_CASES = (0.0449 + 0.00075, 0.1499 + 0.00075)      # EW49's +0.003 raise unwound at UNWIND_FLOOR
Q_DEATHS = (0.0821 + 0.008, 0.2277 + 0.008)         # RAISED: announced in-progress reconciliation
A_H = 6.0
B_H = (56.0, 143.0)        # 22 Jul -> 12 Dec = 143 d overdue; 29 Oct batch 44 d unsettled

# holiday deferral, day index from Mon 7 Dec = 0  ->  24 Dec = day 17, 4 Jan = day 28
HOLIDAY_START, HOLIDAY_END = 17, 28
HOLIDAY_DEFER = (0.08, 0.30)
HOLIDAY_EXTRA = (5.0, 14.0)

print(f"   w_od  base {W_OD_BASE} mid 0.760; in-week route (post-mortem share "
      f"{100*PM_CONF_CORR/(EW50_MS_C+COM_50_CORR-COM_50):.1f} %, raw {100*COM_50/EW50_MS_C:.1f} %)"
      f" -> {W_OD_INWEEK:.3f}")
print(f"         blend {W_OD_BLEND} -> shift {W_OD_SHIFT:+.2f} -> "
      f"U({W_OD_BASE[0]+W_OD_SHIFT:.2f}, {W_OD_BASE[1]+W_OD_SHIFT:.2f}) mid "
      f"{np.mean(W_OD_BASE)+W_OD_SHIFT:.3f}   (EW49 mid 0.685)")
print(f"   w_com U{W_COM_BAND} shifted {W_COM_SHIFT:+.3f} -> "
      f"U({W_COM_BAND[0]+W_COM_SHIFT:.3f}, {W_COM_BAND[1]+W_COM_SHIFT:.3f}) mid "
      f"{np.mean(W_COM_BAND)+W_COM_SHIFT:.3f}   (EW49 mid 0.584)")
print(f"   q_cases  U({Q_CASES[0]:.5f}, {Q_CASES[1]:.5f}) mid {np.mean(Q_CASES):.4f}"
      f"   (batch bound fell 0.099 -> {bound_c:.3f})")
print(f"   q_deaths U({Q_DEATHS[0]:.4f}, {Q_DEATHS[1]:.4f}) mid {np.mean(Q_DEATHS):.4f}"
      f"   (batch bound rose 0.136 -> {bound_d:.3f}; the mid sits just BELOW the bound)")
print(f"   b_h U{B_H}, a_h {A_H}")
print(f"   HOLIDAY channel: days {HOLIDAY_START}-{HOLIDAY_END} (24 Dec - 4 Jan), defer prob "
      f"U{HOLIDAY_DEFER}, extra delay U{HOLIDAY_EXTRA} d")

rule("7b.  FRAME CHANGE: THE HOLIDAY WINDOW NOW REACHES ONE HORIZON EARLIER")
print("   Cohort day 0 is Mon 7 Dec, so 24 Dec is day 17 and 4 Jan is day 28.")
print("   horizon thresholds (days from Mon 7 Dec):  u0 <= 6 | +1 <= 13 | +2 <= 20 | +3 <= 27 | +4 <= 34")
print("   Last week the window opened on day 24 and could not touch l_2 (which closed on day 20).")
print("   THIS week it opens on day 17, INSIDE the +2 week (days 14-20), so it now moves mass out")
print("   of l_2 as well as l_3 and l_4.  It still cannot touch u0 (day <= 6) or l_1 (days 7-13),")
print("   because 17 > 13: THE HEADLINE REMAINS PROVABLY FREE OF THE HOLIDAY PRIOR.")
print("   The closed form the 2026-12-08 run used (no deferred mass can arrive by the next")
print("   threshold) no longer holds, so the deferral is computed bin by bin against all three")
print("   affected thresholds and the resulting CDF is forced monotone.")

THRESH = [6, 13, 20, 27, 34]
BINS = list(range(HOLIDAY_START, HOLIDAY_END))      # 17..27, midpoints 17.5..27.5


def profile(rng, n, metric, over=None):
    """Return (u0, [l1..l4], [s1..s4]) arrays of length n."""
    o = over or {}

    def U(key, band):
        lo, hi = o.get(key, band)
        return rng.uniform(lo, hi, n)

    if metric == "cases":
        f = 1.0 + o.get("net", NET_CASES) / 100.0
        m1 = U("m_od", BASE["m_od"]) * f
        m2 = U("m_pm", BASE["m_pm"]) * f
        s1 = U("s_od", BASE["s_od"])
        s2 = U("s_pm", BASE["s_pm"])
        w = U("w_od", (W_OD_BASE[0] + W_OD_SHIFT, W_OD_BASE[1] + W_OD_SHIFT))
        q = U("q", Q_CASES)
    else:
        fc = 1.0 + o.get("net_com", NET_COM) / 100.0
        ft = 1.0 + o.get("net_cte", NET_CTE) / 100.0
        m1 = U("m_com", BASE["m_com"]) * fc
        m2 = U("m_cte", BASE["m_cte"]) * ft
        s1 = U("s_com", BASE["s_com"])
        s2 = U("s_cte", BASE["s_cte"])
        w = U("w_com", (W_COM_BAND[0] + W_COM_SHIFT, W_COM_BAND[1] + W_COM_SHIFT))
        q = U("q", Q_DEATHS)
    bh = U("b_h", B_H)
    h = U("hol", HOLIDAY_DEFER)
    ex_lo, ex_hi = o.get("hol_extra", HOLIDAY_EXTRA)

    def F(x):
        """P(j + D <= x), occurrence day j uniform on {0..6}."""
        tot = np.zeros(n)
        for j in range(7):
            t = x - j
            if t <= 0:
                continue
            tot += q * unif_cdf(t, A_H, bh) + (1.0 - q) * (
                w * lognorm_cdf(t, m1, s1) + (1.0 - w) * lognorm_cdf(t, m2, s2))
        return tot / 7.0

    Fb = {b: F(b) for b in BINS + [HOLIDAY_END]}
    P = {t: F(t) for t in THRESH}

    # bin-by-bin deferral against every affected threshold
    for T in THRESH:
        if T <= HOLIDAY_START:
            continue
        lost = np.zeros(n)
        for b in BINS:
            c = b + 0.5
            if c > T:
                continue                      # this mass was not going to arrive by T anyway
            mass = Fb[b + 1] - Fb[b]
            p_arr = np.clip((T - c - ex_lo) / (ex_hi - ex_lo), 0.0, 1.0)
            lost += h * mass * (1.0 - p_arr)
        P[T] = P[T] - lost
    for i in range(1, len(THRESH)):           # deferral can never reverse the CDF
        P[THRESH[i]] = np.maximum(P[THRESH[i]], P[THRESH[i - 1]])

    u0 = 1.0 - P[6]
    l = [P[13] - P[6], P[20] - P[13], P[27] - P[20], P[34] - P[27]]
    s = [1.0 - P[13], 1.0 - P[20], 1.0 - P[27], 1.0 - P[34]]
    return u0, l, s


QL = [90, 80, 70, 60, 50, 40, 30, 20, 10]
QCOLS = [f"lo{x}" for x in QL] + ["median"] + [f"hi{x}" for x in reversed(QL)]
QPCT = [(50 - x / 2) for x in QL] + [50.0] + [(50 + x / 2) for x in reversed(QL)]

rng = np.random.default_rng(SEED)
RES = {}
for metric in ("cases", "deaths"):
    u0, l, s = profile(rng, NREP, metric)
    assert np.allclose(u0, l[0] + l[1] + l[2] + l[3] + s[3], atol=1e-9)
    for k in range(4):
        assert np.allclose(s[k], u0 - sum(l[:k + 1]), atol=1e-9)
    assert np.all(s[3] <= s[2] + 1e-12) and np.all(s[2] <= s[1] + 1e-12) \
        and np.all(s[1] <= s[0] + 1e-12) and np.all(s[0] <= u0 + 1e-12)
    assert np.all((u0 >= 0) & (u0 <= 1)) and all(np.all((x >= 0) & (x <= 1)) for x in l + s)
    RES[metric] = (u0, l, s)
    print(f"\n   {metric}: u0 median {np.median(u0):.4f}, l {[round(float(np.median(x)),4) for x in l]}, "
          f"s {[round(float(np.median(x)),4) for x in s]}")

rule("7c.  LEVEL CHECK AGAINST THE PUBLISHED BENCHMARKS")
for metric in ("cases", "deaths"):
    if metric == "cases":
        mm = (np.mean(BASE['m_od']) * (1 + NET_CASES / 100), np.mean(BASE['m_pm']) * (1 + NET_CASES / 100))
        ss = (np.mean(BASE['s_od']), np.mean(BASE['s_pm']))
        w = np.mean(W_OD_BASE) + W_OD_SHIFT
        q = np.mean(Q_CASES)
    else:
        mm = (np.mean(BASE['m_com']) * (1 + NET_COM / 100), np.mean(BASE['m_cte']) * (1 + NET_CTE / 100))
        ss = (np.mean(BASE['s_com']), np.mean(BASE['s_cte']))
        w = np.mean(W_COM_BAND) + W_COM_SHIFT
        q = np.mean(Q_DEATHS)
    mean1 = mm[0] * math.exp(ss[0] ** 2 / 2)
    mean2 = mm[1] * math.exp(ss[1] ** 2 / 2)
    routine = w * mean1 + (1 - w) * mean2
    full = (1 - q) * routine + q * (A_H + np.mean(B_H)) / 2
    print(f"   {metric:7s} channel means {mean1:6.2f} d / {mean2:6.2f} d   routine mixture {routine:6.2f} d"
          f"   full mixture {full:6.2f} d")
print("   EW49 run for comparison: cases 7.82 / 19.41, routine 11.53, full 15.49;")
print("                            deaths 25.12 / 11.26, routine 19.35, full 24.26.")
print("   benchmarks: WHO this outbreak, onset-to-report median 5 d / p90 14 d -> mean 6.90 d;")
print("               epiforecasts.io onset-to-report ~4 d, onset-to-death ~13 d, onset-to-")
print("               notification ~20 d (data to 6 Sep 2026, re-fetched 2026-12-15, UNCHANGED);")
print("               Chowell et al., North Kivu 2018-19, mean reporting delay 11.6 d (CI 11.3-11.9).")

# ----------------------------------------------------------------------------------------------
# 8.  SCORING THE 2026-12-08 RUN
# ----------------------------------------------------------------------------------------------
rule("8.  SCORING THE 2026-12-08 RUN AGAINST WHAT HAS SINCE BEEN OBSERVED")
prior = {}
for r in csv.DictReader(open(PRIORCSV, newline="")):
    prior[(r["metric"], r["quantity"], r["horizon"])] = r
print(f"   published 2026-12-08: cases u0 {prior[('cases','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('cases','still_unreported_fraction','+4')]['median']};"
      f"  deaths u0 {prior[('deaths','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('deaths','still_unreported_fraction','+4')]['median']}")
print("   The fractions themselves remain UNSCORABLE (section 1).  What IS scorable:")
SUN_REAL_C = (cases[D("2026-12-06")] - cases[D("2026-12-05")]) / EW49_FULL_C
SUN_REAL_D = (deaths[D("2026-12-06")] - deaths[D("2026-12-05")]) / EW49_FULL_D
SUN_INC_C = cases[D("2026-12-06")] - cases[D("2026-12-05")]
SUN_INC_D = deaths[D("2026-12-06")] - deaths[D("2026-12-05")]
print(f"\n   (a) COMPLETION RULE, now resolvable.  EW49's Sunday 6 Dec increment is "
      f"{SUN_INC_C} cases / {SUN_INC_D} deaths.")
print(f"       realised Sunday share  cases {100*SUN_REAL_C:.2f} %   (band U(10.0, 19.0) %)  INSIDE")
print(f"                              deaths {100*SUN_REAL_D:.2f} %  (band U( 9.0, 16.5) %)  ABOVE the top")
print(f"       implied full week      cases 458 vs realised {EW49_FULL_C}  ({100*(458/EW49_FULL_C-1):+.1f} %)")
print(f"                              deaths 287 vs realised {EW49_FULL_D}  ({100*(287/EW49_FULL_D-1):+.1f} %)")
print( "       -> the DEATH Sunday band is widened on the high side this run.")
print(f"\n   (b) GROWTH INTERVAL, re-centred last week to 1.00 on [0.90, 1.08] and read per metric.")
print(f"       realised Mon-Sat ratios  cases {G_C:.3f} INSIDE,  deaths {G_D:.3f} BELOW the lower edge.")
print( "       Deaths broke the SAME interval in opposite directions in consecutive weeks (+11.6 %")
print( "       then -14.4 %).  -> the death growth band is widened to [0.82, 1.18] and the death")
print( "       dynamical-bias term is no longer read off the death series at all (section 3b).")
print( "\n   (c) ADJ_COM_NKBACKLOG +0.850 %, the EW49 run's dominant death call -- RIGHT, AND IT DID")
print( "       NOT CLEAR.  The queue ran 99 / 89 / 76 / 78 on every published day.  -> held, and")
print( "       converted from a hand-set constant to a formula on the measured queue.")
print( "\n   (d) ADJ_CASES_PENDING, made a formula last week -- VINDICATED.  The pool genuinely")
print(f"       cleared: 8.70 -> 6.09 -> {PEND_PCT:.2f} %.  (A new 34-sample North Kivu spike on")
print( "       11 Dec is inside the measured share, not an override.)")
print( "\n   (e) LAB_FLIPFLOP_DAMP = 0.75 -- VINDICATED.  The indicator is now FLAT "
      f"({LAB_DELTA:+.2f} %),")
print( "       i.e. it carried almost no information, exactly what damping it assumed.  The damp is")
print( "       released because there was no reversal, but the weight stays below 1.")
print( "\n   (f) ADJ_CASES_ALERTVOL -0.250 % for a +22.3 % alert rise -- THE RISE WAS TRANSIENT.")
print(f"       Alerts fell back {dALERT:+.1f} % this week.  -> the hand-set constant is replaced by a")
print( "       formula so that a transient move unwinds itself automatically.")
print( "\n   (g) ADJ_CASES_CONTACTBASE +0.350 % for the -28 % register collapse -- PARTLY WRONG.")
print(f"       The register rebuilt {100*(BASE50[-1]/28319-1):+.1f} % off its 5 Dec trough and was stable")
print(f"       within the week ({dBASE_IN:+.2f} %).  -> unwound at UNWIND_FLOOR; "
      "CFU_BASE_ARTEFACT_DAMP released.")
print( "\n   (h) ADJ_COM_DEATHALERTS and ADJ_COM_SWABCOLLAPSE, unwound last week -- RIGHT TO UNWIND.")
print( "       Death alerts held 138-205 with the anchor day the highest; Ituri's swab failure rates")
print( "       stayed 10-15 %.  Both unwind a second step.")
print( "\n   (i) q_deaths, six consecutive DECAYING raises -- THE DECAY IS BROKEN THIS RUN, for the")
print( "       first time on evidence inside the cohort week rather than on history: the Ituri/Tshopo")
print( "       reconciliation is reported IN PROGRESS on all seven days with 493 deaths unallocated.")
print( "\n   (j) ADJ_CTE_OCCUPANCY -0.350 % -- WRONG IN DIRECTION.  North Kivu occupancy rose")
print(f"       {NK_OCC[0]:.1f} -> {NK_OCC[-1]:.1f} % across the cohort week and ctx 62 calls the network")
print( "       saturated.  -> sign flipped and made a formula on the measured occupancy move.")

# ----------------------------------------------------------------------------------------------
# 9.  WRITE THE CSV
# ----------------------------------------------------------------------------------------------
rule("9.  PUBLISHED QUANTILES AND THE CSV")


def qrow(arr):
    return [float(np.percentile(arr, p)) for p in QPCT]


def r3(xs):
    return [f"{x:.3f}" for x in xs]


lines = []
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending," + ",".join(QCOLS))
with open(PRIORCSV, newline="") as fh:
    assert fh.readline().strip() == HEADER, "header must match the 2026-12-08 file exactly"

for metric in ("cases", "deaths"):
    u0, l, s = RES[metric]
    u0q = qrow(u0)
    lq = [qrow(x) for x in l]
    sq = [qrow(x) for x in s]
    u0m = round(u0q[9], 3)
    lm = [round(x[9], 3) for x in lq]
    tgt = [round(u0m - sum(lm[:k + 1]), 3) for k in range(4)]
    shifts = [tgt[k] - sq[k][9] for k in range(4)]
    for k in range(4):
        sq[k] = [v + shifts[k] for v in sq[k]]
    print(f"   {metric}: median-coherence shifts {[round(x,4) for x in shifts]}; "
          f"raw MC median of s4 {np.median(s[3]):.4f} -> published {tgt[3]:.3f}")
    for c in range(19):
        prev = u0q[c]
        for k in range(4):
            sq[k][c] = min(sq[k][c], prev)
            prev = sq[k][c]
    for arr in [u0q] + lq + sq:
        for c in range(1, 19):
            arr[c] = max(arr[c], arr[c - 1])
        for c in range(19):
            arr[c] = min(1.0, max(0.0, arr[c]))

    lines.append([FORECAST_DATE, ANCHOR, CWE, "DRC", metric, "unreported_this_week", "0", CWE] + r3(u0q))
    for k in range(4):
        lines.append([FORECAST_DATE, ANCHOR, CWE, "DRC", metric, "late_report_fraction",
                      f"+{k+1}", HORIZ[k + 1]] + r3(lq[k]))
    for k in range(4):
        lines.append([FORECAST_DATE, ANCHOR, CWE, "DRC", metric, "still_unreported_fraction",
                      f"+{k+1}", HORIZ[k + 1]] + r3(sq[k]))

os.makedirs(OUTDIR, exist_ok=True)
with open(OUTCSV, "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\r\n")
    fh.write(HEADER + "\r\n")
    for row in lines:
        w.writerow([str(x) for x in row])
print(f"\n   wrote {os.path.relpath(OUTCSV, REPO)}  ({len(lines)} data rows)")

txt = open(OUTCSV, newline="").read()
assert txt.count("\r\n") == 19 and txt.count("\n") == 19
rd = list(csv.DictReader(txt.splitlines()))
assert len(rd) == 18
for r in rd:
    vals = [float(r[c]) for c in QCOLS]
    assert all(0.0 <= v <= 1.0 for v in vals)
    assert all(vals[i] <= vals[i + 1] + 1e-12 for i in range(18))
    assert (r["horizon"] == "0") == (r["quantity"] == "unreported_this_week")
    k = 0 if r["horizon"] == "0" else int(r["horizon"][1:])
    assert D(r["horizon_week_ending"]) == CWE + dt.timedelta(days=7 * k)
    assert r["country"] == "DRC" and r["forecast_date"] == str(FORECAST_DATE)
    assert r["anchor_date"] == str(ANCHOR) and r["current_week_ending"] == str(CWE)
for metric in ("cases", "deaths"):
    sub = {(r["quantity"], r["horizon"]): r for r in rd if r["metric"] == metric}
    for c in QCOLS:
        prev = float(sub[("unreported_this_week", "0")][c])
        for k in range(1, 5):
            v = float(sub[("still_unreported_fraction", f"+{k}")][c])
            assert v <= prev + 1e-12, (metric, c, k)
            prev = v
    u0m = float(sub[("unreported_this_week", "0")]["median"])
    lsum = sum(float(sub[("late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5))
    s4 = float(sub[("still_unreported_fraction", "+4")]["median"])
    assert abs(u0m - lsum - s4) < 5e-4, (metric, u0m, lsum, s4)
    print(f"   {metric}: identity on published medians  {lsum:.3f} + {s4:.3f} = {u0m:.3f}  OK")
    for k in range(1, 5):
        sk = float(sub[("still_unreported_fraction", f"+{k}")]["median"])
        exp = u0m - sum(float(sub[("late_report_fraction", f"+{j}")]["median"]) for j in range(1, k + 1))
        assert abs(sk - exp) < 5e-4
print("   all self-checks pass, re-read independently from disk")

rule("9b.  RESULTS")
for metric in ("cases", "deaths"):
    sub = {(r["quantity"], r["horizon"]): r for r in rd if r["metric"] == metric}
    u = sub[("unreported_this_week", "0")]
    print(f"   {metric:7s} u0 {u['median']}  (90 % PI {u['lo90']} - {u['hi90']})"
          f"   late " + " ".join(sub[("late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)) +
          "   still " + " ".join(sub[("still_unreported_fraction", f"+{k}")]["median"] for k in range(1, 5)))

# ----------------------------------------------------------------------------------------------
# 10.  IMPLIED COUNTS (context only)
# ----------------------------------------------------------------------------------------------
rule("10.  IMPLIED COUNTS -- CONTEXT ONLY, NOT A COUNT FORECAST")
SUN_C = (0.100, 0.195)      # observed Sunday shares of full weeks: 12.7 14.3 10.0 17.3 %
SUN_D = (0.085, 0.185)      # observed: 10.5 9.2 10.4 17.2 %   (widened after the EW49 miss)
RW_C = EW50_MS_C / (1 - np.mean(SUN_C))
RW_D = EW50_MS_D / (1 - np.mean(SUN_D))
print(f"   COMPLETION RULE (one day only, Sun 13 Dec), used ONLY here:")
print(f"      cases  Sunday share U{SUN_C} mid {np.mean(SUN_C):.4f} -> R_W = {EW50_MS_C}/(1-s) = {RW_C:.0f}")
print(f"      deaths Sunday share U{SUN_D} mid {np.mean(SUN_D):.4f} -> R_W = {EW50_MS_D}/(1-s) = {RW_D:.0f}")
print("\n   R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ]")
for Gv in (0.90, 1.00, 1.08):
    print(f"\n   G = {Gv}")
    for metric, RW in (("cases", RW_C), ("deaths", RW_D)):
        sub = {(r["quantity"], r["horizon"]): r for r in rd if r["metric"] == metric}
        u0m = float(sub[("unreported_this_week", "0")]["median"])
        lm = [float(sub[("late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
        s4 = float(sub[("still_unreported_fraction", "+4")]["median"])
        br = (1 - u0m) + sum(lm[k] / Gv ** (k + 1) for k in range(4)) + s4 / Gv ** 5.5
        I = RW / br
        print(f"      {metric:7s} eventually-reported cohort {I:6.0f}   in its own report {I*(1-u0m):5.0f}"
              f"   late +1..+4 {I*sum(lm):5.0f}   later than +4 {I*s4:5.0f}")
print("\n   DEGENERACY WARNING unchanged: at G = 1 the bracket collapses to 1 on both metrics, so the")
print("   implied cohort CFR there is identically the week's own report-date ratio and carries no")
print("   independent information.  These are CONTEXT numbers, not a count forecast.")

# ----------------------------------------------------------------------------------------------
# 11.  SENSITIVITY
# ----------------------------------------------------------------------------------------------
rule("11.  SENSITIVITY (median u0 / s4, one block at a time, paired 40 000-draw stream)")
PRIOR_NET = {"cases": -0.874, "com": 1.982, "cte": 1.312}
GRID = {
    "cases": [
        ("baseline (DRC cases)", {}),
        ("2026-12-08 parameter set entire", {"net": PRIOR_NET["cases"], "w_od": (0.62, 0.74),
                                             "q": (0.0479, 0.1529), "b_h": (56.0, 136.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.45, 0.45)}),
        ("w_od = 1 (pure WHO channel)", {"w_od": (1.0, 1.0)}),
        ("w_od held at the 2026-12-08 U(0.62,0.74)", {"w_od": (0.62, 0.74)}),
        ("w_od at the RAW in-week share U(0.61,0.73)", {"w_od": (0.61, 0.73)}),
        ("m_od at WHO's raw 5 d, no truncation allowance", {"m_od": (5.0, 5.0)}),
        ("net case adjustment set to zero", {"net": 0.0}),
        ("INVESTGAP and PROVREPORT both removed", {"net": NET_CASES - ADJ_CASES_INVESTGAP
                                                   - ADJ_CASES_PROVREPORT}),
        ("Tshopo weekly aggregate instead of its daily lines",
         {"net": NET_CASES + PENDING_PER_PP * (100.0 * (REC50 - AN50 + 45) / REC50 - PEND_PCT)}),
        ("s_od held at U(0.70,0.90)", {"s_od": (0.70, 0.90)}),
        ("cases q held at the 2026-12-08 band", {"q": (0.0479, 0.1529)}),
        ("b_h held at U(56,136)", {"b_h": (56.0, 136.0)}),
        ("b_h at U(42,46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
    ],
    "deaths": [
        ("baseline (DRC deaths)", {}),
        ("2026-12-08 parameter set entire", {"net_com": PRIOR_NET["com"], "net_cte": PRIOR_NET["cte"],
                                             "w_com": (0.529, 0.639), "q": (0.0821, 0.2277),
                                             "b_h": (56.0, 136.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.45, 0.45)}),
        ("THROTTLE_ATTRIB_DAMP = 0 (the fall is a TRUE decline)",
         {"net_com": NET_COM - ADJ_COM_THROTTLE - ADJ_COM_DYNBIAS + dynbias(100 * (G_COM - 1)),
          "w_com": (W_COM_BAND[0] + round(COM_SHARE_50 - COM_SHARE_49_MS, 3),
                    W_COM_BAND[1] + round(COM_SHARE_50 - COM_SHARE_49_MS, 3))}),
        ("THROTTLE at full mechanistic strength (+5 %, damp 1.0)",
         {"net_com": NET_COM - ADJ_COM_THROTTLE + 5.0,
          "w_com": (W_COM_BAND[0] + 0.0, W_COM_BAND[1] + 0.0)}),
        ("ADJ_COM_NKBACKLOG removed", {"net_com": NET_COM - ADJ_COM_NKBACKLOG}),
        ("ADJ_CTE_RECONCILE removed", {"net_cte": NET_CTE - ADJ_CTE_RECONCILE}),
        ("deaths m_com shortened 20 % (fast-swab reading)",
         {"m_com": (BASE["m_com"][0] * 0.8, BASE["m_com"][1] * 0.8)}),
        ("deaths w_com held at the 2026-12-08 U(0.529,0.639)", {"w_com": (0.529, 0.639)}),
        ("deaths w_com at the RAW reported share", {"w_com": (0.468, 0.578)}),
        ("net death adjustments set to zero", {"net_com": 0.0, "net_cte": 0.0}),
        ("deaths q held at the 2026-12-08 band", {"q": (0.0821, 0.2277)}),
        ("deaths b_h held at U(56,136)", {"b_h": (56.0, 136.0)}),
        ("deaths b_h at U(42,46)", {"b_h": (42.0, 46.0)}),
    ],
}
for metric, grid in GRID.items():
    print(f"\n   {metric}")
    base_u = base_s = None
    for label, over in grid:
        r2 = np.random.default_rng(SEED + 7)
        u0, l, s = profile(r2, NSENS, metric, over)
        mu, ms = float(np.median(u0)), float(np.median(s[3]))
        if base_u is None:
            base_u, base_s = mu, ms
            print(f"      {label:58s} u0 {mu:.3f}          s4 {ms:.3f}")
        else:
            print(f"      {label:58s} u0 {mu:.3f} ({mu-base_u:+.3f})  s4 {ms:.3f} ({ms-base_s:+.3f})")

rule("12.  WHAT CHANGED THIS RUN")
print("""
   EVIDENCE
    1. The cohort week reconciles on FOUR independent axes, all exactly (section 3) -- the
       cleanest week of the run series -- and the Ituri specimen-origin route now closes on all
       three days that carry counts, which turns w_od from an estimate into a measurement.
    2. BOTH metrics now fall week on week (cases -5.61 %, deaths -14.40 %), but the ENTIRE death
       fall sits in the community channel while the intra-CTE channel is flat (+1.09 %), and that
       is precisely the channel INSP documents as throttled.
    3. The case pipeline improved at the back end (pending share 6.09 -> 2.83 %, tests per case
       flat, Ituri rings 78.3 -> 82.7 %, contact register stable) and worsened at the front end
       (alerts -5.2 %, investigation of validated alerts 100 -> 88.9 %, North Kivu rings and
       households -2.4 and -7.8 pp, Haut-Uele reporting collapsing on three of six days).
    4. The death pipeline's truncation is now unambiguously DOWNSTREAM of alerting: death alerts
       ran 138-205 with the anchor day the highest of the week, while North Kivu carried a 76-99
       burial-alert queue every day, swabbed TWO bodies on 8 December, and Tshopo turned 8-17
       burial alerts a day into one to three swabs.
    5. A batch revision of the DEATH series is announced as IN PROGRESS on every day 6-12 December
       (Ituri/Tshopo harmonisation, 493 unallocated Ituri deaths, "figures may still be revised").

   METHOD
    (a) THE DEATH DYNAMICAL-BIAS TERM IS NO LONGER READ OFF THE DEATH SERIES.  It is decomposed
        into a true-decline component (taken from the case ratio) and a throttle component
        (ADJ_COM_THROTTLE, new), with THROTTLE_ATTRIB_DAMP = 0.55 and both extremes in the grid.
    (b) w_com IS THROTTLE-CORRECTED before the shift is taken, because a throttled channel
        under-reports its own share of the cohort it will eventually report.
    (c) w_od IS NOW MEASURED, not inferred from positivity ratios: 'community death confirmed by
        post-mortem swab' is shown to equal 'confirmed case with no onset-dated living-case
        pathway' on every day that carries counts.
    (d) THE HOLIDAY WINDOW NOW REACHES l_2, so the closed form of the 2026-12-08 run is replaced
        by a bin-by-bin deferral against every affected threshold with monotonicity enforced.
        u0 and l_1 remain provably free of the holiday prior.
    (e) THREE HAND-SET CONSTANTS BECOME FORMULAS: ALERTVOL (on measured alert volume), NKBACKLOG
        (on the measured queue) and CTE_OCCUPANCY (on measured bed occupancy), each calibrated to
        reproduce the 2026-12-08 value at the 2026-12-08 input, so transient moves now unwind
        themselves.
    (f) ONE NEW CASE CHANNEL, ADJ_CASES_INVESTGAP, for validated alerts left uninvestigated --
        the step immediately upstream of transfer, and the week's largest single case-side charge.
    (g) LAB_FLIPFLOP_DAMP released to 1.00 (no reversal) and CFU_BASE_ARTEFACT_DAMP released to
        1.00 (the register moved only -0.72 % within the week, far below the 15 % trigger).
    (h) q_cases unwound toward base on the lowest batch bound of the run series; q_deaths raised
        +0.8 % -- breaking six consecutive DECAYING raises -- on an announced, in-progress
        reconciliation rather than on history.  b_h re-anchored to U(56, 143).
    (i) The death Sunday-share band and the death growth band are both widened after the EW49
        misses recorded in section 8.
""")
print("done.")
