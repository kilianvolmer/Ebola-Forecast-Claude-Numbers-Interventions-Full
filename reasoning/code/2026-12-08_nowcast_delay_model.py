#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date        2026-12-08   (Tuesday)
information cutoff   2026-12-08   (shared issue time, pipeline runtime contract)
anchor_date          2026-12-05   (Saturday; last dated row of the DRC daily series)
current_week_ending  2026-12-06   (Sunday; epi week 49, Mon 30 Nov - Sun 6 Dec 2026)
country              DRC

SCOPE.  Reporting DELAY only.  The denominator is the cohort of epi-week-49 cases (by symptom
onset) and deaths (by date of death) that will EVENTUALLY be reported as confirmed.  Cases and
deaths that are never reported at all are EXCLUDED (separate underreporting task).

The script produces EVERY value written to
    forecasts/future_underreporting/2026-12-08_full.csv
and prints the whole derivation.  Numpy is used only for vectorised arithmetic; the normal CDF is
evaluated with an Abramowitz & Stegun 7.1.26 rational approximation (abs. error < 1.5e-7), which is
far below the third decimal place that is written out.

SAFETY BOUNDARY.  Only population-level surveillance quantities enter: counts, coverage shares,
completeness percentages, queue lengths, bed-occupancy shares, facility-network availability
statements and throughput proxies.  No laboratory, clinical, sample-handling, treatment or other
operational protocol detail is used, reproduced or relied on anywhere in this file.
"""

import csv
import datetime as dt
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(REPO, "forecasts", "future_underreporting")
OUTCSV = os.path.join(OUTDIR, "2026-12-08_full.csv")
PRIORCSV = os.path.join(OUTDIR, "2026-12-01_full.csv")

SEED = 20261208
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

rows = []
with open(SERIES, newline="") as fh:
    for r in csv.DictReader(fh):
        rows.append(r)

cases, deaths, iso = {}, {}, {}
for r in rows:
    d = D(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        iso[d] = int(r["national_suspected_cases_in_isolation"])

FORECAST_DATE = D("2026-12-08")
dated = sorted(set(cases) | set(deaths))
ANCHOR = max(d for d in dated if d <= FORECAST_DATE)
assert ANCHOR == D("2026-12-05"), ANCHOR
assert cases[ANCHOR] == 12_758 and deaths[ANCHOR] == 6_332, (cases[ANCHOR], deaths[ANCHOR])

# latest Sunday on or before forecast_date
CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CWE == D("2026-12-06") and CWE.weekday() == 6, CWE
COHORT = [CWE - dt.timedelta(days=6 - i) for i in range(7)]          # Mon 30 Nov .. Sun 6 Dec
assert COHORT[0] == D("2026-11-30") and COHORT[-1] == CWE
HORIZ = [CWE + dt.timedelta(days=7 * k) for k in range(5)]
assert [h.isoformat() for h in HORIZ[1:]] == \
       ["2026-12-13", "2026-12-20", "2026-12-27", "2027-01-03"], HORIZ

print(f"  series file                 {os.path.relpath(SERIES, REPO)}")
print(f"  dated rows                  {len(rows)}  ({rows[0]['date']} -> {rows[-1]['date']})")
print(f"  forecast_date               {FORECAST_DATE}")
print(f"  anchor_date (derived)       {ANCHOR}  ({ANCHOR.strftime('%A')})")
print(f"  anchor                      {cases[ANCHOR]:,} confirmed cases / {deaths[ANCHOR]:,} confirmed deaths")
print(f"  current_week_ending (calc)  {CWE}  ({CWE.strftime('%A')}) = epi week 49")
print(f"  cohort days                 {COHORT[0]} .. {COHORT[-1]}")
print(f"  horizon week endings        {', '.join(h.isoformat() for h in HORIZ[1:])}")
print(f"  OBSERVED cohort days        {sum(1 for d in COHORT if d in cases)} of 7 "
      f"-- {CWE} is NOT yet published, so the cohort week is right-truncated in the DATA as well")
print( "                              as by reporting delay.  The published fractions do NOT use any")
print( "                              completion rule; only the implied counts of section 9 do.")

# pipeline holes
hole_days = [D("2026-11-02")]
blank_days = [D("2026-10-07"), D("2026-10-08")]
print("\n  pipeline holes, full inventory:")
for d in hole_days:
    print(f"    {d}  no row at all                 -> consecutive weeks absent: 5")
for d in blank_days:
    print(f"    {d}  row present, both metrics blank-> consecutive weeks blank : 9")
assert all(d not in cases and d not in deaths for d in hole_days + blank_days)
for d in COHORT[:-1]:
    assert d in cases and d in deaths, d
print("    all six published cohort days carry BOTH metrics with no blank cell")

# ----------------------------------------------------------------------------------------------
# 1.  NO-REVISION ASSERTION  (occurrence-date backfill is invisible in this series by construction)
# ----------------------------------------------------------------------------------------------
rule("1.  THE SERIES NEVER REVISES  -- asserted against every value the 2026-12-01 run quoted")
NOREV = {"2026-10-30": (10_414, 5_058), "2026-10-31": (10_467, 5_103),
         "2026-11-07": (10_920, 5_323), "2026-11-14": (11_376, 5_568),
         "2026-11-20": (11_762, 5_775), "2026-11-22": (11_886, 5_832),
         "2026-11-29": (12_366, 6_082)}
for k, (c, dd) in NOREV.items():
    assert cases[D(k)] == c and deaths[D(k)] == dd, k
    print(f"    {k}  {c:,} / {dd:,}   unchanged")
print("  => backfill can only ever appear as an ADDITION to a LATER reporting week, never as a")
print("     correction to the week it belongs to, so occurrence-date backfill is invisible here")
print("     by construction and the published fractions themselves remain unscorable (section 7).")

# ----------------------------------------------------------------------------------------------
# 2.  WEEKLY INCREMENTS AND THE DYNAMICAL-BIAS TERM
# ----------------------------------------------------------------------------------------------
rule("2.  REPORT-DATE WEEKLY INCREMENTS")


def week_inc(end, series):
    start = end - dt.timedelta(days=7)
    return series[end] - series[start]


for wk in ["2026-10-25", "2026-11-01", "2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29"]:
    e = D(wk)
    print(f"    week ending {wk}   dcases {week_inc(e, cases):4d}   ddeaths {week_inc(e, deaths):4d}")

EW48_MS_C = cases[D("2026-11-28")] - cases[D("2026-11-22")]
EW48_MS_D = deaths[D("2026-11-28")] - deaths[D("2026-11-22")]
EW49_MS_C = cases[ANCHOR] - cases[D("2026-11-29")]
EW49_MS_D = deaths[ANCHOR] - deaths[D("2026-11-29")]
assert (EW48_MS_C, EW48_MS_D) == (432, 224) and (EW49_MS_C, EW49_MS_D) == (392, 250)
print(f"\n    EW48 Mon-Sat  {EW48_MS_C} cases / {EW48_MS_D} deaths        (full EW48: 480 / 250)")
print(f"    EW49 Mon-Sat  {EW49_MS_C} cases / {EW49_MS_D} deaths        (Sun 6 Dec not yet published)")
G_C = EW49_MS_C / EW48_MS_C
G_D = EW49_MS_D / EW48_MS_D
print(f"    LIKE-FOR-LIKE Mon-Sat ratio   cases {G_C:.4f} ({100*(G_C-1):+.2f} %)"
      f"   deaths {G_D:.4f} ({100*(G_D-1):+.2f} %)")
print("    The two metrics have DIVERGED: case notification is falling while confirmed deaths rise.")

DYNBIAS_PER_PCT = 0.104          # % of delay lengthening per 1 % weekly RISE (Charniga et al. 2024)
DYNBIAS_CAP = 1.20               # %
ADJ_CASES_DYNBIAS = max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * 100 * (G_C - 1)))
ADJ_DEATHS_DYNBIAS = max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * 100 * (G_D - 1)))
print(f"    ADJ_*_DYNBIAS  cases {ADJ_CASES_DYNBIAS:+.3f} %   deaths {ADJ_DEATHS_DYNBIAS:+.3f} % (capped at {DYNBIAS_CAP} %)")

# ----------------------------------------------------------------------------------------------
# 3.  THE THREE RECONCILIATION AXES AND THE NARRATIVE DAY TABLE  (spread_summary entry 0, N 200-205)
# ----------------------------------------------------------------------------------------------
rule("3.  NARRATIVE DAY TABLE AND THE THREE RECONCILIATION AXES (SitReps N 200-205)")
#     date          sitrep  new  deaths  comm  cte   analysed  received  pos%    Ituri  NK   HU  Tshopo
DAYS = [
    ("2026-11-30", 200, 60, 40, 26, 14, 514, 520, 12.4, 28, 30, 2, 0),
    ("2026-12-01", 201, 58, 40, 25, 15, 543, 545, 10.7, 27, 30, 1, 0),
    ("2026-12-02", 202, 66, 47, 27, 20, 567, 653, 11.6, 21, 42, 3, 0),
    ("2026-12-03", 203, 67, 49, 30, 19, 491, 595, 13.6, 21, 45, 1, 0),
    ("2026-12-04", 204, 51, 31, 20, 11, 631, 547,  8.1, 15, 33, 3, 0),
    ("2026-12-05", 205, 90, 43, 30, 13, 443, 585, 20.3, 43, 42, 4, 1),
]
print("   day         N    cases deaths  comm  cte   analysed received  pos%   Ituri  NK  HU  Tsh")
ax1 = ax2 = ax3c = ax3d = 0
for (ds, n, c, dd, com, cte, an, rec, pos, it, nk, hu, ts) in DAYS:
    print(f"   {ds}  {n}   {c:4d}  {dd:4d}   {com:4d} {cte:4d}   {an:6d} {rec:7d}   {pos:5.1f}  "
          f"{it:4d} {nk:4d} {hu:3d} {ts:3d}")
    ax1 += (com + cte == dd)
    ax3c += (cases[D(ds)] - cases[D(ds) - dt.timedelta(days=1)] == c)
    ax3d += (deaths[D(ds)] - deaths[D(ds) - dt.timedelta(days=1)] == dd)
    ax2 += (abs(100.0 * c / an - pos) <= 0.06)
    assert it + nk + hu + ts == c, ds
print(f"\n   axis 1  community + intra-CTE = the day's confirmed deaths      {ax1} of 6")
print(f"   axis 2  printed national positivity = cases / analysed          {ax2} of 6")
print( "           the one failure is 30 Nov: 60/514 = 11.67 %, INSP printed 12.4 % (implying a")
print( "           denominator of 484) -- a denominator-convention inconsistency, priced in")
print( "           ADJ_CASES_PROVREPORT, not in q.")
print(f"   axis 3  series increment = narrative new count   cases {ax3c} of 6, deaths {ax3d} of 6")
assert ax1 == 6 and ax3c == 6 and ax3d == 6 and ax2 == 5
assert sum(d[2] for d in DAYS) == EW49_MS_C and sum(d[3] for d in DAYS) == EW49_MS_D

NKsh = sum(d[10] for d in DAYS) / EW49_MS_C
ITsh = sum(d[9] for d in DAYS) / EW49_MS_C
HUsh = sum(d[11] for d in DAYS) / EW49_MS_C
print(f"\n   provincial shares of the week's cases: North Kivu {NKsh:.3f}, Ituri {ITsh:.3f}, "
      f"Haut-Uele {HUsh:.3f}")
COM_SHARE_49 = sum(d[4] for d in DAYS) / EW49_MS_D
COM_SHARE_48_MS = (22 + 18 + 25 + 25 + 32 + 21) / 224
print(f"   community share of confirmed deaths, Mon-Sat: EW48 {COM_SHARE_48_MS:.3f} -> "
      f"EW49 {COM_SHARE_49:.3f}  ({100*(COM_SHARE_49-COM_SHARE_48_MS):+.2f} pp)")

# ----------------------------------------------------------------------------------------------
# 4.  THE RUNNING-MEDIAN BATCH BOUND  (Tariq et al. 2025, Nowcast-It)
# ----------------------------------------------------------------------------------------------
rule("4.  RUNNING-MEDIAN BATCH BOUND (Nowcast-It rule: excess over the median of the previous 3)")


def batch_bound(leadin, week):
    hist = list(leadin)
    exc = []
    for v in week:
        m = sorted(hist[-3:])[1]
        exc.append(max(0, v - m))
        hist.append(v)
    return exc, sum(exc) / sum(week)


exc_c, bound_c = batch_bound([78, 64, 48], [d[2] for d in DAYS])
exc_d, bound_d = batch_bound([47, 31, 26], [d[3] for d in DAYS])
print(f"   cases  daily {[d[2] for d in DAYS]}   excesses {exc_c}   bound {sum(exc_c)}/{EW49_MS_C} = {bound_c:.3f}   (EW48 0.088)")
print(f"   deaths daily {[d[3] for d in DAYS]}   excesses {exc_d}   bound {sum(exc_d)}/{EW49_MS_D} = {bound_d:.3f}   (EW48 0.112)")
print( "   The 5 Dec case value (90, +76.5 % on the previous day, 20.3 % positivity, Ituri 43")
print( "   against 15) is the single largest excess of the week and the reason q_cases is raised.")
print( "   As in every week since July the rule stays BLIND to the real death batch, because the")
print( "   29 Oct Ituri +314 was withdrawn before it settled.")

# ----------------------------------------------------------------------------------------------
# 5.  LABORATORY THROUGHPUT, PENDING SAMPLES, FRONT END, DEATH CHANNELS
# ----------------------------------------------------------------------------------------------
rule("5.  PIPELINE EVIDENCE, WITH ARITHMETIC")

AN49 = sum(d[6] for d in DAYS); REC49 = sum(d[7] for d in DAYS)
AN48_MS = 505 + 514 + 369 + 750 + 566 + 546
REC48_MS = 519 + 535 + 502 + 800 + 647 + 548
tpc48a, tpc49a = AN48_MS / EW48_MS_C, AN49 / EW49_MS_C
tpc48r, tpc49r = REC48_MS / EW48_MS_C, REC49 / EW49_MS_C
print(f"   tests per confirmed case, ANALYSED : EW48 {tpc48a:.3f} -> EW49 {tpc49a:.3f}  "
      f"({100*(tpc49a/tpc48a-1):+.2f} %)")
print(f"   tests per confirmed case, RECEIVED : EW48 {tpc48r:.3f} -> EW49 {tpc49r:.3f}  "
      f"({100*(tpc49r/tpc48r-1):+.2f} %)   <- the signal carried (conservative, and not")
print( "                                           double-counting the backlog of the next block)")
LAB_DELTA = 100 * (tpc49r / tpc48r - 1)
LAB_TPC_CAP = 8.0
LAB_WEIGHT = 0.50        # direction run resets to 1 (short, short, short, LONG, short)
LAB_FLIPFLOP_DAMP = 0.75  # NEW this run: the direction has reversed in two consecutive weeks
LAB_COEF = -0.392
ADJ_CASES_LAB = LAB_COEF * max(-LAB_TPC_CAP, min(LAB_TPC_CAP, LAB_DELTA)) * LAB_WEIGHT * LAB_FLIPFLOP_DAMP
print(f"   ADJ_CASES_LAB = {LAB_COEF} x {min(LAB_TPC_CAP, abs(LAB_DELTA)):.2f} x {LAB_WEIGHT} "
      f"x {LAB_FLIPFLOP_DAMP} = {ADJ_CASES_LAB:+.3f} %   (EXPANSION signature -> shorter)")

# pending samples, from the provincial received/analysed lines
PENDING = {"2026-11-30": (1 + 5, 520), "2026-12-01": (2, 545), "2026-12-02": (86, 653),
           "2026-12-03": (102 + 2 + 3, 595), "2026-12-04": (6, 547), "2026-12-05": (3, 585)}
pend_tot = sum(v[0] for v in PENDING.values())
PEND_PCT = 100.0 * pend_tot / REC49
print(f"\n   pending samples (received minus analysed, provincial lines):")
for k, (p, r) in PENDING.items():
    print(f"      {k}   {p:4d} of {r:4d} received ({100.0*p/r:5.1f} %)")
print(f"      week   {pend_tot} of {REC49} = {PEND_PCT:.2f} %   (EW48 full week 8.70 %)")
print( "      the pool MOVED from Ituri to North Kivu (86 on 2 Dec, 102 on 3 Dec, 31-35 % of the")
print( "      province's day) but is CLEAN on the anchor day: NK 3 of 294, Ituri 0 of 253.")
PENDING_PER_PP = 0.1034          # calibrated on the 2026-12-01 run: +0.90 % at 8.70 %
ADJ_CASES_PENDING = PENDING_PER_PP * PEND_PCT
print(f"   ADJ_CASES_PENDING = {PENDING_PER_PP} x {PEND_PCT:.2f} = {ADJ_CASES_PENDING:+.3f} %")

# contact follow-up and its base
CFU48 = [77.6, 85.1, 82.1, 79.2, 77.6, 74.4]
CFU49 = [81.3, 81.2, 80.3, 82.6, 82.4, 81.0]
dCFU = sum(CFU49) / 6 - sum(CFU48) / 6
BASE49 = [38_367, 39_496, 38_677, 37_217, 31_721, 28_319]
dBASE = 100 * (BASE49[-1] / BASE49[1] - 1)
CFU_DAMP = 0.70
CFU_BASE_ARTEFACT_DAMP = 0.50    # NEW this run (ctx 242: "the rate again rests on a shrinking base")
ADJ_CASES_CFU = -0.40 * dCFU * CFU_DAMP * CFU_BASE_ARTEFACT_DAMP
print(f"\n   contact follow-up, Mon-Sat means   EW48 {sum(CFU48)/6:.2f} % -> EW49 {sum(CFU49)/6:.2f} %"
      f"   ({dCFU:+.2f} pp)")
print(f"   BUT the denominator collapsed {dBASE:+.1f} % in four days ({BASE49[1]:,} -> {BASE49[-1]:,}),")
print( "   Ituri's listed contacts 17 568 -> 6 756 (-62 %), so the gain is largely an artefact.")
print(f"   ADJ_CASES_CFU = -0.40 x {dCFU:.2f} x {CFU_DAMP} x {CFU_BASE_ARTEFACT_DAMP} = {ADJ_CASES_CFU:+.3f} %")
ADJ_CASES_CONTACTBASE = +0.350   # sign flip vs the 2026-12-01 run: a NARROWER register is a narrower net
print(f"   ADJ_CASES_CONTACTBASE = {ADJ_CASES_CONTACTBASE:+.3f} %   (register -28 % in four days)")

# 24-hour transfer of investigated suspects
TR48 = (242 + 224 + 278 + 261 + 249 + 115, 562 + 446 + 489 + 518 + 529 + 263)
TR49 = (287 + 280 + 266 + 228 + 264 + 196, 557 + 531 + 540 + 449 + 567 + 433)
dTR = 100 * (TR49[0] / TR49[1] - TR48[0] / TR48[1])
ADJ_CASES_TRANSFER = -0.16 * dTR
print(f"\n   24-h isolation/transfer   EW48 {TR48[0]}/{TR48[1]} = {100*TR48[0]/TR48[1]:.2f} % -> "
      f"EW49 {TR49[0]}/{TR49[1]} = {100*TR49[0]/TR49[1]:.2f} %  ({dTR:+.2f} pp)")
print(f"   ADJ_CASES_TRANSFER = -0.16 x {dTR:.2f} = {ADJ_CASES_TRANSFER:+.3f} %")

# alert volume and provincial coverage
ALERT48 = [4739, 3629, 4844, 5004, 4879, 2380]
ALERT49 = [5323, 5347, 5728, 4487, 5651, 4625]
dALERT = 100 * (sum(ALERT49) / sum(ALERT48) - 1)
ADJ_CASES_ALERTVOL = -0.250      # NEW channel this run
print(f"\n   national alert volume      EW48 mean {sum(ALERT48)/6:.0f} -> EW49 mean {sum(ALERT49)/6:.0f}"
      f"   ({dALERT:+.1f} %), verification and investigation 100 % on all six days,")
print( "   and all SEVEN provinces transmitted on five of six days (no case-province blackout,")
print( "   against North Kivu absent altogether on 28 Nov).")
print(f"   ADJ_CASES_ALERTVOL = {ADJ_CASES_ALERTVOL:+.3f} %")

# rings
RING_IT49 = (17 + 5 + 23 + 10 + 26 + 9, 20 + 5 + 30 + 16 + 35 + 9)
RING_IT48 = (16 + 21, 22 + 26)
dRING = 100 * (RING_IT49[0] / RING_IT49[1] - RING_IT48[0] / RING_IT48[1])
RING_DAMP = 0.70                 # raised 0.50 -> 0.70: six of seven cohort days carry a ring count
ADJ_CASES_RING = -0.10 * dRING * RING_DAMP
RING_NK49 = (27 + 14 + 15 + 44 + 30 + 32, 39 + 25 + 23 + 54 + 38 + 44)
RING_NK48 = (23 + 28 + 28 + 27 + 16, 36 + 42 + 54 + 37 + 34)
HH_NK49 = (22 + 6 + 38 + 21 + 26, 42 + 26 + 52 + 43 + 46)
HH_NK48 = (16 + 13 + 12 + 18 + 12, 38 + 29 + 48 + 34 + 30)
dNKRING = 100 * (RING_NK49[0] / RING_NK49[1] - RING_NK48[0] / RING_NK48[1])
dNKHH = 100 * (HH_NK49[0] / HH_NK49[1] - HH_NK48[0] / HH_NK48[1])
NKRING_DAMP = 0.33               # NK ring data swing 52-82 % within days and the IPC scorecard falls
ADJ_CASES_NKRING = -0.10 * (0.5 * (dNKRING + dNKHH)) * NKRING_DAMP
print(f"\n   Ituri ring opening   {100*RING_IT48[0]/RING_IT48[1]:.1f} % -> "
      f"{100*RING_IT49[0]/RING_IT49[1]:.1f} %  ({dRING:+.1f} pp)   ADJ_CASES_RING = {ADJ_CASES_RING:+.3f} %")
print(f"   North Kivu rings     {100*RING_NK48[0]/RING_NK48[1]:.1f} % -> "
      f"{100*RING_NK49[0]/RING_NK49[1]:.1f} %  ({dNKRING:+.1f} pp); households "
      f"{100*HH_NK48[0]/HH_NK48[1]:.1f} % -> {100*HH_NK49[0]/HH_NK49[1]:.1f} %  ({dNKHH:+.1f} pp)")
print(f"   ADJ_CASES_NKRING = -0.10 x {0.5*(dNKRING+dNKHH):.2f} x {NKRING_DAMP} = {ADJ_CASES_NKRING:+.3f} %")

# unclassified-suspect stock
ISO48 = [iso[D(x)] for x in ["2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28"]]
ISO49 = [iso[d] for d in COHORT[:-1]]
dISO = 100 * (sum(ISO49) / sum(ISO48) - 1)
ISO_CAP, ISO_DAMP = 10.0, 0.60
ADJ_CASES_ISOQUEUE = 0.09 * max(-ISO_CAP, min(ISO_CAP, dISO)) * ISO_DAMP
print(f"\n   unclassified-suspect stock (series column)  EW48 mean {sum(ISO48)/6:.1f} -> "
      f"EW49 mean {sum(ISO49)/6:.1f}  ({dISO:+.2f} %)")
print(f"   ADJ_CASES_ISOQUEUE = 0.09 x {max(-ISO_CAP, min(ISO_CAP, dISO)):.2f} x {ISO_DAMP} = {ADJ_CASES_ISOQUEUE:+.3f} %")

UNWIND_FLOOR = 0.75              # carried from the 2026-12-01 run


def unwind(prior, target, label):
    """A reversal of a previously cited condition is taken at UNWIND_FLOOR in its first week."""
    v = prior - UNWIND_FLOOR * (prior - target) if target < prior else target
    print(f"   {label:28s} {prior:+.3f} -> target {target:+.3f}  taken at UNWIND_FLOOR -> {v:+.3f} %")
    return v


print("\n   partial unwinds (UNWIND_FLOOR = 0.75):")
ADJ_CASES_LABSECURITY = unwind(0.350, 0.000, "ADJ_CASES_LABSECURITY")
ADJ_CASES_PROVREPORT = unwind(0.350, 0.200, "ADJ_CASES_PROVREPORT")

ADJ_CASES_PMASCERT = +0.450
ADJ_CASES_SECURITY = +0.400
ADJ_CASES_STRIKES = +0.200
ADJ_CASES_NETWORK = +0.100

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
    "ADJ_CASES_STRIKES": ADJ_CASES_STRIKES,
    "ADJ_CASES_NETWORK": ADJ_CASES_NETWORK,
    "ADJ_CASES_RING": ADJ_CASES_RING,
    "ADJ_CASES_NKRING": ADJ_CASES_NKRING,
    "ADJ_CASES_ISOQUEUE": ADJ_CASES_ISOQUEUE,
    "ADJ_CASES_ALERTVOL": ADJ_CASES_ALERTVOL,
}

# ---- death side ------------------------------------------------------------------------------
print("\n   DEATHS -- community channel")
BUR_IT49 = [(60, 85), (43, 60), (74, 92), (47, 76), (54, 63), (45, 70)]
BUR_IT48 = [61.4, 64.9, 69.0, 72.8]
bur49 = sum(100.0 * a / b for a, b in BUR_IT49) / len(BUR_IT49)
bur48 = sum(BUR_IT48) / len(BUR_IT48)
BURIAL_DAMP = 0.50
ADJ_COM_BURIAL = -0.28 * (bur49 - bur48) * BURIAL_DAMP
print(f"   Ituri safe-burial completion  EW48 {bur48:.2f} % -> EW49 {bur49:.2f} %  ({bur49-bur48:+.2f} pp)")
print(f"   ADJ_COM_BURIAL = -0.28 x {bur49-bur48:.2f} x {BURIAL_DAMP} = {ADJ_COM_BURIAL:+.3f} %")

DALERT48 = [160, 165, 160, 177, 207, 108]
DALERT49 = [160, 159, 170, 179, 170, 154]
print(f"\n   national death alerts  EW48 Mon-Sat {DALERT48} (mean {sum(DALERT48)/6:.1f}, edge 108 then 56 on Sun)")
print(f"                          EW49 Mon-Sat {DALERT49} (mean {sum(DALERT49)/6:.1f}, 154 ON THE ANCHOR DAY)")
print( "   -> the EW48 collapse at the observation edge did NOT recur.")
ADJ_COM_DEATHALERTS = unwind(0.550, 0.000, "ADJ_COM_DEATHALERTS")
ADJ_COM_SWABCOLLAPSE = unwind(0.700, 0.200, "ADJ_COM_SWABCOLLAPSE")
ADJ_COM_ITURIPENDING = unwind(0.300, 0.000, "ADJ_COM_ITURIPENDING")
ADJ_COM_NK_RECOVERY = -0.200
ADJ_COM_TSHOPO = -0.100
ADJ_COM_BASUELE = +0.150
ADJ_COM_SECURITY = +0.300
ADJ_COM_NKBACKLOG = +0.850        # NEW: the week's dominant death-side truncation signal
print(f"\n   ADJ_COM_NKBACKLOG = {ADJ_COM_NKBACKLOG:+.3f} %  -- North Kivu (56.6 % of the week's cases)")
print( "      carried 65 burial alerts over on 2 Dec and 87 over on 5 DEC, THE ANCHOR DAY, against")
print( "      88 alerts notified that day; two bodies 'neither secured nor swabbed' on 4 Dec.")
print( "      A death alert that has not been processed cannot yet be a confirmed death.")

COM_ADJ = {
    "ADJ_COM_DYNBIAS": ADJ_DEATHS_DYNBIAS,
    "ADJ_COM_NKBACKLOG": ADJ_COM_NKBACKLOG,
    "ADJ_COM_BURIAL": ADJ_COM_BURIAL,
    "ADJ_COM_SWABCOLLAPSE": ADJ_COM_SWABCOLLAPSE,
    "ADJ_COM_DEATHALERTS": ADJ_COM_DEATHALERTS,
    "ADJ_COM_ITURIPENDING": ADJ_COM_ITURIPENDING,
    "ADJ_COM_BASUELE": ADJ_COM_BASUELE,
    "ADJ_COM_SECURITY": ADJ_COM_SECURITY,
    "ADJ_COM_TSHOPO": ADJ_COM_TSHOPO,
    "ADJ_COM_NK_RECOVERY": ADJ_COM_NK_RECOVERY,
}

print("\n   DEATHS -- intra-CTE channel")
ADJ_CTE_CENSUS = 0.12 * max(-ISO_CAP, min(ISO_CAP, dISO)) * ISO_DAMP
ADJ_CTE_RECONCILE = unwind(0.300, 0.150, "ADJ_CTE_RECONCILE")
ADJ_CTE_NORDUBANGI = unwind(0.200, 0.000, "ADJ_CTE_NORDUBANGI")
CTE_ADJ = {
    "ADJ_CTE_DYNBIAS": ADJ_DEATHS_DYNBIAS,
    "ADJ_CTE_OCCUPANCY": -0.350,
    "ADJ_CTE_CENSUS": ADJ_CTE_CENSUS,
    "ADJ_CTE_RECONCILE": ADJ_CTE_RECONCILE,
    "ADJ_CTE_NORDUBANGI": ADJ_CTE_NORDUBANGI,
    "ADJ_CTE_STRIKE": +0.200,
    "ADJ_CTE_STOCKOUT": +0.100,
    "ADJ_CTE_UNAUTHEXIT": +0.150,     # NEW: Bas-Uele, 18 of 23 exits unauthorised on 3 Dec
}

rule("5b.  NET ADJUSTMENTS (each a named constant; every contribution printed)")
for name, dd in [("DRC cases", CASE_ADJ), ("DRC deaths, community", COM_ADJ),
                 ("DRC deaths, intra-CTE", CTE_ADJ)]:
    tot = sum(dd.values())
    print(f"\n   {name}:  net {tot:+.3f} %")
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
    "No new WHO measurement. The onset-to-report anchor (median 5 d, p90 14 d) is WHO external",
    "   situation report 27, data as of 15 November 2026 -- now 20 DAYS STALE, and there is no",
    "   situation report 28 anywhere in the repository.",
    "No death-to-report delay is published for either death channel.",
    "No turnaround-time series: section 5's tests-per-case is a proxy and the cap is a cap.",
    "Sample totals cannot be decomposed into new / control / post-mortem on most days, and the",
    "   printed national positivity failed to reconcile on 30 Nov on either denominator.",
    "Whether the North Kivu pending pool of 2-3 Dec is a laboratory backlog or a transport",
    "   artefact is not determinable: INSP reports counts, not reasons.",
    "w_od rests on one four-month-old coverage figure, two stale cross-checks and one in-week",
    "   route measured on only the two days that carry specimen-origin COUNTS (30 Nov, 2 Dec).",
    "Whether the 29 Oct Ituri +314 ever re-enters is unknown 37 days on.",
    "Strike, security, supply and payment-arrears effects cannot be separated from one another.",
    "THE HOLIDAY CHANNEL HAS NO IN-OUTBREAK EVIDENCE AT ALL: this outbreak began in May 2026 and",
    "   has never yet passed an end-of-year period, so HOLIDAY_DEFER_PROB is pure prior.",
    "Never-reported is out of scope here; EW49 supplies fresh examples (Aero Matari body not",
    "   sampled, bodies moved without swabbing, Bas-Uele community deaths never alerted).",
    "No public coherence check was fetched: the run parameters forbid taking any current-outbreak",
    "   figure from the web, so ECDC and WHO figure pages were deliberately not consulted.",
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


# --- priors -----------------------------------------------------------------------------------
# base bands, identical to the 2026-12-01 run's BASE (this run's ADJ_* set is a complete
# re-statement of the deviation from that baseline, not a compounding of last week's bands)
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
W_OD_INWEEK = 0.61          # see section 8 below
W_OD_SHIFT = round(W_OD_BLEND * (W_OD_INWEEK - 0.76), 2)          # 0.5*(0.61-0.76) = -0.075 -> -0.08
W_COM_BAND = (0.535, 0.645)
W_COM_SHIFT = round(COM_SHARE_49 - COM_SHARE_48_MS, 3)            # -0.006
Q_CASES = (0.0449 + 0.003, 0.1499 + 0.003)
Q_DEATHS = (0.0781 + 0.004, 0.2237 + 0.004)
A_H = 6.0
B_H = (56.0, 136.0)         # re-anchored: 22 Jul -> 5 Dec = 136 d overdue; 29 Oct batch 37 d unsettled

HOLIDAY_START, HOLIDAY_END = 24, 35      # day index from Mon 30 Nov = 0  -> 24 Dec .. 4 Jan
HOLIDAY_DEFER = (0.08, 0.30)
HOLIDAY_EXTRA = (5.0, 14.0)

print(f"   w_od  base {W_OD_BASE} mid 0.760, in-week route {W_OD_INWEEK:.2f}, blend {W_OD_BLEND}")
print(f"         -> shift {W_OD_SHIFT:+.2f} -> U({W_OD_BASE[0]+W_OD_SHIFT:.2f}, {W_OD_BASE[1]+W_OD_SHIFT:.2f})"
      f" mid {np.mean(W_OD_BASE)+W_OD_SHIFT:.3f}")
print(f"   w_com U{W_COM_BAND} shifted {W_COM_SHIFT:+.3f} -> "
      f"U({W_COM_BAND[0]+W_COM_SHIFT:.3f}, {W_COM_BAND[1]+W_COM_SHIFT:.3f})")
print(f"   q_cases  U({Q_CASES[0]:.4f}, {Q_CASES[1]:.4f})   (+0.3 %: the 5 Dec spike, bound {bound_c:.3f})")
print(f"   q_deaths U({Q_DEATHS[0]:.4f}, {Q_DEATHS[1]:.4f})   (+0.4 %: sixth decaying raise; bound {bound_d:.3f})")
print(f"   b_h U{B_H}, a_h {A_H}")
print(f"   HOLIDAY channel: days {HOLIDAY_START}-{HOLIDAY_END} (24 Dec - 4 Jan), defer prob "
      f"U{HOLIDAY_DEFER}, extra delay U{HOLIDAY_EXTRA} d")
print( "   -> it can only move mass OUT of late_report +3/+4 INTO still_unreported_+4; it cannot")
print( "      touch u0, l_1 or l_2, because the window opens on day 24 and l_2 closes on day 20.")

THRESH = [6, 13, 20, 27, 34]
BINS = list(range(HOLIDAY_START, 35))          # 24..34, midpoints 24.5..34.5


def profile(rng, n, metric, over=None):
    """Return (u0, l1..l4, s1..s4) arrays of length n."""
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
        """P(j + D <= x), j uniform on {0..6}."""
        tot = np.zeros(n)
        for j in range(7):
            t = x - j
            if t <= 0:
                continue
            tot += q * unif_cdf(t, A_H, bh) + (1.0 - q) * (
                w * lognorm_cdf(t, m1, s1) + (1.0 - w) * lognorm_cdf(t, m2, s2))
        return tot / 7.0

    Fb = {b: F(b) for b in BINS + [35]}
    Ft = {t: F(t) for t in THRESH}

    # holiday deferral: mass whose nominal arrival falls in [24, 35) is deferred with prob h by
    # Delta ~ U(ex_lo, ex_hi); Delta >= ex_lo >= 5 > 3 so NONE of the deferred mass from [24, 27]
    # can still arrive by day 27.
    lost27 = h * (Fb[27] - Fb[24])
    lost34 = np.zeros(n)
    for b in BINS:
        mass = Fb[b + 1] - Fb[b] if (b + 1) in Fb else F(b + 1) - Fb[b]
        c = b + 0.5
        p_arrives = np.clip((34.0 - c - ex_lo) / (ex_hi - ex_lo), 0.0, 1.0)
        lost34 += h * mass * (1.0 - p_arrives)

    P = {6: Ft[6], 13: Ft[13], 20: Ft[20], 27: Ft[27] - lost27, 34: Ft[34] - lost34}
    # monotonicity of the deferred CDF (deferral can never push P(.<=34) below P(.<=27))
    P[34] = np.maximum(P[34], P[27])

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
    # identities, pointwise, on EVERY draw
    assert np.allclose(u0, l[0] + l[1] + l[2] + l[3] + s[3], atol=1e-9)
    for k in range(4):
        assert np.allclose(s[k], u0 - sum(l[:k + 1]), atol=1e-9)
    assert np.all(s[3] <= s[2] + 1e-12) and np.all(s[2] <= s[1] + 1e-12) \
        and np.all(s[1] <= s[0] + 1e-12) and np.all(s[0] <= u0 + 1e-12)
    assert np.all((u0 >= 0) & (u0 <= 1))
    RES[metric] = (u0, l, s)
    print(f"\n   {metric}: u0 median {np.median(u0):.4f}, l {[round(float(np.median(x)),4) for x in l]}, "
          f"s {[round(float(np.median(x)),4) for x in s]}")

# level check
rule("7b.  LEVEL CHECK AGAINST THE PUBLISHED BENCHMARKS")
for metric in ("cases", "deaths"):
    if metric == "cases":
        m1 = (np.mean(BASE['m_od']) * (1 + NET_CASES / 100), np.mean(BASE['m_pm']) * (1 + NET_CASES / 100))
        s1 = (np.mean(BASE['s_od']), np.mean(BASE['s_pm']))
        w = np.mean(W_OD_BASE) + W_OD_SHIFT
        q = np.mean(Q_CASES)
    else:
        m1 = (np.mean(BASE['m_com']) * (1 + NET_COM / 100), np.mean(BASE['m_cte']) * (1 + NET_CTE / 100))
        s1 = (np.mean(BASE['s_com']), np.mean(BASE['s_cte']))
        w = np.mean(W_COM_BAND) + W_COM_SHIFT
        q = np.mean(Q_DEATHS)
    mean1 = m1[0] * math.exp(s1[0] ** 2 / 2)
    mean2 = m1[1] * math.exp(s1[1] ** 2 / 2)
    routine = w * mean1 + (1 - w) * mean2
    full = (1 - q) * routine + q * (A_H + np.mean(B_H)) / 2
    print(f"   {metric:7s} channel means {mean1:6.2f} d / {mean2:6.2f} d   routine mixture {routine:6.2f} d"
          f"   full mixture {full:6.2f} d")
print("   benchmarks: WHO this outbreak, onset-to-report median 5 d / p90 14 d -> mean 6.90 d;")
print("               epiforecasts.io onset-to-report ~4 d, onset-to-death ~13 d, onset-to-")
print("               notification ~20 d (page data to 6 Sep 2026, re-fetched 2026-12-08, unchanged);")
print("               Chowell et al., North Kivu 2018-19, mean reporting delay 11.6 d (95 % CI 11.3-11.9).")

# ----------------------------------------------------------------------------------------------
# 8.  WRITE THE CSV
# ----------------------------------------------------------------------------------------------
rule("8.  PUBLISHED QUANTILES AND THE CSV")


def qrow(arr):
    return [float(np.percentile(arr, p)) for p in QPCT]


def r3(xs):
    return [f"{x:.3f}" for x in xs]


lines = []
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending," + ",".join(QCOLS))
with open(PRIORCSV, newline="") as fh:
    assert fh.readline().strip() == HEADER, "header must match the 2026-12-01 file exactly"

for metric in ("cases", "deaths"):
    u0, l, s = RES[metric]
    u0q = qrow(u0)
    lq = [qrow(x) for x in l]
    sq = [qrow(x) for x in s]

    # publish medians first, then shift the still_unreported rows so the identities are EXACT on
    # the rounded published medians, preserving the Monte Carlo interval widths.
    u0m = round(u0q[9], 3)
    lm = [round(x[9], 3) for x in lq]
    tgt = [round(u0m - sum(lm[:k + 1]), 3) for k in range(4)]
    shifts = [tgt[k] - sq[k][9] for k in range(4)]
    for k in range(4):
        sq[k] = [v + shifts[k] for v in sq[k]]
    print(f"   {metric}: median-coherence shifts {[round(x,4) for x in shifts]}; "
          f"raw MC medians of s4 {np.median(s[3]):.4f} -> published {tgt[3]:.3f}")

    # re-impose cross-row ordering column by column, then ascending order within each row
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

# independent re-validation from disk
with open(OUTCSV, newline="") as fh:
    txt = fh.read()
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

rule("8b.  RESULTS")
for metric in ("cases", "deaths"):
    sub = {(r["quantity"], r["horizon"]): r for r in rd if r["metric"] == metric}
    u = sub[("unreported_this_week", "0")]
    print(f"   {metric:7s} u0 {u['median']}  (90 % PI {u['lo90']} - {u['hi90']})"
          f"   late " + " ".join(sub[("late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)) +
          "   still " + " ".join(sub[("still_unreported_fraction", f"+{k}")]["median"] for k in range(1, 5)))

# ----------------------------------------------------------------------------------------------
# 9.  IMPLIED COUNTS (context only)
# ----------------------------------------------------------------------------------------------
rule("9.  IMPLIED COUNTS -- CONTEXT ONLY, NOT A COUNT FORECAST")
SUN_C = (0.100, 0.190)      # observed Sunday shares of full weeks: 18.9 13.8 15.3 12.7 14.3 10.0 %
SUN_D = (0.090, 0.165)      # observed: 16.1 9.6 13.6 10.5 9.2 10.4 %
print(f"   COMPLETION RULE (one day only, Sun 6 Dec).  Sunday share of the week's reported total:")
print(f"      cases  U{SUN_C} mid {np.mean(SUN_C):.3f}  -> R_W = {EW49_MS_C}/(1-s) = "
      f"{EW49_MS_C/(1-np.mean(SUN_C)):.0f}   (EW48 realised Sunday share 48/480 = 10.0 %)")
print(f"      deaths U{SUN_D} mid {np.mean(SUN_D):.3f}  -> R_W = {EW49_MS_D}/(1-s) = "
      f"{EW49_MS_D/(1-np.mean(SUN_D)):.0f}   (EW48 realised Sunday share 26/250 = 10.4 %)")
print( "   This rule is used ONLY here; the published fractions do not touch it.")
RW_C = EW49_MS_C / (1 - np.mean(SUN_C))
RW_D = EW49_MS_D / (1 - np.mean(SUN_D))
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
print("\n   DEGENERACY WARNING: at G = 1 the bracket collapses to 1 for both metrics, so the implied")
print(f"   cohort CFR there is identically the week's own report-date ratio "
      f"({RW_D:.0f}/{RW_C:.0f} = {100*RW_D/RW_C:.1f} %) and carries no information.")
print(f"   The series' crude cumulative CFR is {100*deaths[ANCHOR]/cases[ANCHOR]:.1f} % "
      f"({deaths[ANCHOR]:,}/{cases[ANCHOR]:,}).")
print("   NONE of this feeds the published fractions.")

# ----------------------------------------------------------------------------------------------
# 10.  SENSITIVITY
# ----------------------------------------------------------------------------------------------
rule("10.  SENSITIVITY (median u0 / s4, one block at a time, paired 40 000-draw stream)")
PRIOR_NET = {"cases": 4.327, "com": 2.191, "cte": 0.439}
VARIANTS = {
    "cases": [
        ("baseline (DRC cases)", {}),
        ("2026-12-01 parameter set entire", {"net": PRIOR_NET["cases"], "w_od": (0.66, 0.78),
                                             "q": (0.0449, 0.1499), "b_h": (56.0, 130.0),
                                             "hol": (0.0, 0.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.35, 0.55)}),
        ("w_od = 1 (pure WHO channel)", {"w_od": (1.0, 1.0)}),
        ("w_od held at the 2026-12-01 U(0.66,0.78)", {"w_od": (0.66, 0.78)}),
        ("w_od at U(0.55,0.67) (in-week route taken literally)", {"w_od": (0.55, 0.67)}),
        ("m_od at WHO's raw 5 d, no truncation allowance", {"m_od": (5.0, 5.0), "net": 0.0}),
        ("net case adjustment set to zero", {"net": 0.0}),
        ("LAB_TPC_CAP removed (raw received signal)", {"net": NET_CASES - ADJ_CASES_LAB +
                                                       LAB_COEF * LAB_DELTA * LAB_WEIGHT * LAB_FLIPFLOP_DAMP}),
        ("LAB_FLIPFLOP_DAMP = 1.00 (2026-12-01 convention)", {"net": NET_CASES - ADJ_CASES_LAB +
                                                              LAB_COEF * min(LAB_TPC_CAP, abs(LAB_DELTA)) * LAB_WEIGHT}),
        ("s_od held at U(0.70,0.90)", {"s_od": (0.70, 0.90)}),
        ("q held at the 2026-12-01 band", {"q": (0.0449, 0.1499)}),
        ("b_h held at U(56,130)", {"b_h": (56.0, 130.0)}),
        ("b_h at U(42,46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
    ],
    "deaths": [
        ("baseline (DRC deaths)", {}),
        ("2026-12-01 parameter set entire", {"net_com": PRIOR_NET["com"], "net_cte": PRIOR_NET["cte"],
                                             "w_com": (0.535, 0.645), "q": (0.0781, 0.2237),
                                             "b_h": (56.0, 130.0), "hol": (0.0, 0.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.35, 0.55)}),
        ("ADJ_COM_NKBACKLOG removed", {"net_com": NET_COM - ADJ_COM_NKBACKLOG}),
        ("m_com shortened 20 % (fast-swab reading)", {"net_com": NET_COM - 20.0}),
        ("w_com held at the 2026-12-01 U(0.535,0.645)", {"w_com": (0.535, 0.645)}),
        ("s_com held at U(0.96,1.48)", {"s_com": (0.96, 1.48)}),
        ("net death adjustments set to zero", {"net_com": 0.0, "net_cte": 0.0}),
        ("q held at the 2026-12-01 band", {"q": (0.0781, 0.2237)}),
        ("b_h held at U(56,130)", {"b_h": (56.0, 130.0)}),
        ("b_h at U(42,46)", {"b_h": (42.0, 46.0)}),
    ],
}
for metric in ("cases", "deaths"):
    base_u = base_s = None
    for label, over in VARIANTS[metric]:
        r2 = np.random.default_rng(SEED + 7)
        u0, l, s = profile(r2, NSENS, metric, over)
        mu, ms = float(np.median(u0)), float(np.median(s[3]))
        if base_u is None:
            base_u, base_s = mu, ms
            print(f"   {label:58s} u0 {mu:.3f}          s4 {ms:.3f}")
        else:
            print(f"   {label:58s} u0 {mu:.3f} ({mu-base_u:+.3f})  s4 {ms:.3f} ({ms-base_s:+.3f})")
    print()

# ----------------------------------------------------------------------------------------------
# 11.  SCORING THE 2026-12-01 RUN
# ----------------------------------------------------------------------------------------------
rule("11.  SCORING THE 2026-12-01 RUN")
with open(PRIORCSV, newline="") as fh:
    prior = list(csv.DictReader(fh))
for metric in ("cases", "deaths"):
    sub = {(r["quantity"], r["horizon"]): r for r in prior if r["metric"] == metric}
    print(f"   published 2026-12-01 {metric}: u0 {sub[('unreported_this_week','0')]['median']}"
          f"   s4 {sub[('still_unreported_fraction','+4')]['median']}")
print("""
   SCORABLE / NOT SCORABLE.  The series never revises (section 1), so EW48's occurrence-date
   backfill is invisible and the published fractions remain unscorable.  What IS scorable:

   1. COMPLETION RULE -- not exercised (EW48 was fully observed).  It returns this week for ONE
      day and is used only for the implied counts.
   2. GROWTH INTERVAL 1.03 on [0.90, 1.16] -- MIXED.  Realised Mon-Sat ratios 0.907 (cases) and
      1.116 (deaths): the DEATH ratio is inside, the CASE ratio is BELOW the lower edge.  The
      interval is therefore re-centred to 1.00 on [0.85, 1.12] and, more importantly, the two
      metrics are no longer assumed to move together.
   3. ADJ_CASES_PENDING +0.90 % (reopened pool) -- HELD IN KIND, HALVED IN SIZE.  The pool is
      still open (86 and 102 samples in North Kivu on 2-3 Dec) but the week share fell 8.70 ->
      6.09 % and the anchor day is clean.  The formula PENDING_PER_PP x share now carries it.
   4. ADJ_CASES_LAB +1.568 % (contraction signature) -- WRONG IN DIRECTION FOR EW49, for the
      second week running: tests per confirmed case rose +6.91 % on received samples.  The
      indicator has now flipped in two consecutive weeks.  -> NEW RULE LAB_FLIPFLOP_DAMP = 0.75.
   5. ADJ_COM_DEATHALERTS +0.55 % (the edge collapse) -- RIGHT, AND IT CLEARED.  Death alerts ran
      154-179 all week including 154 on the anchor day.  Unwound at UNWIND_FLOOR.
   6. ADJ_COM_SWABCOLLAPSE +0.70 % (Ituri-specific) -- RIGHT, AND IT CLEARED.  Ituri performed 65
      of 75 swabs on 30 Nov and ran 11-23 % failure rates, its long-run norm.  Unwound at
      UNWIND_FLOOR.  The death-side truncation did not disappear: it MOVED to North Kivu, where
      87 burial alerts were carried over on the anchor day.  -> ADJ_COM_NKBACKLOG +0.85 %.
   7. UNWIND_FLOOR = 0.75 -- VINDICATED AND LOAD-BEARING.  Four channels unwind this week
      (LABSECURITY, PROVREPORT, DEATHALERTS, SWABCOLLAPSE, ITURIPENDING, RECONCILE, NORDUBANGI);
      taking them at 0.75 rather than in full -- retaining 0.25 x (prior - target) on each --
      keeps +0.125 % of lengthening in the case set, +0.338 % in the community death set and
      +0.088 % in the intra-CTE set that a full unwind would have discarded.
   8. q_deaths / the harmonisation -- VINDICATED A SIXTH TIME.  The 29 Oct +314 has not re-entered
      in 37 days; the EW49 death chain is smooth (40 40 47 49 31 43) and the printed CFR rises
      steadily 49.3 -> 49.6 % with no step.  The 493 unallocated Ituri deaths were NOT re-confirmed
      inside the cohort week (ctx 67 still ends 20 Nov), so only a sixth decaying raise of +0.4 %.
   9. ITS w_od SHIFT DOWN (-0.04) -- HELD AND EXTENDED.  The in-week route now reads 0.61 against
      0.69 a week ago, because North Kivu's share of cases rose to 56.6 % and its post-mortem share
      of new confirmations reads 54 % on BOTH days that carry specimen-origin counts (30 Nov:
      16.2/(13.9+16.2); 2 Dec: 15/(13+15)).  -> shift -0.08 from base (0.5 x (0.61-0.76)).
  10. ITS DIAGNOSIS OF THE CONTACT REGISTER -- REVERSED IN SIGN.  Last week the register widened
      16.3 % and was credited -0.20 %.  This week it collapsed 28 % in four days while the
      published rate rose, so the rate gain is an artefact (-> CFU_BASE_ARTEFACT_DAMP = 0.50) and
      the narrower net is charged +0.35 %.

   METHODOLOGICAL CHANGES OF THIS RUN
   (a) LAB_FLIPFLOP_DAMP = 0.75 after two consecutive direction reversals (item 4).
   (b) CFU_BASE_ARTEFACT_DAMP = 0.50 when the follow-up denominator moves >15 % against the rate.
   (c) A HOLIDAY DEFERRAL CHANNEL covering 24 Dec - 4 Jan, which falls inside the +3 and +4
       windows for the first time in the run series.
   (d) RING_DAMP raised 0.50 -> 0.70 (six of seven cohort days carry an Ituri ring count).
   (e) Two new named channels: ADJ_CASES_ALERTVOL and ADJ_CTE_UNAUTHEXIT; one new death channel,
       ADJ_COM_NKBACKLOG, replacing the Ituri-specific swab channel as the dominant signal.
   (f) PENDING_PER_PP: the pending-sample adjustment is now a formula on the measured week share
       rather than a hand-set level.
""")
print("done.")
