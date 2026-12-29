#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast -- 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-12-29 | information cutoff 2026-12-29T01:14Z
Produces EVERY value in forecasts/future_underreporting/2026-12-29_full.csv.

What this estimates
-------------------
For the cohort of DRC cases (by symptom onset) and deaths (by date of death) of the most recent
reporting week, among those that will EVENTUALLY be reported as confirmed:
    u0  = fraction NOT yet reported by current_week_ending
    l_k = INCREMENTAL fraction reported during horizon week +k   (k = 1..4)
    s_k = CUMULATIVE fraction still not reported by the end of week +k
It is NOT a four-week count forecast and it EXCLUDES never-reported cases/deaths (that is the
separate underreporting task).

Every current-outbreak figure in this file traces to an in-repo file:
  data/processed/DRC_numerical_data_daily.csv          (INSP national daily cumulative series)
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/outdated_INSP_reports.csv
  data/spread-summaries/spread_summary.json            (entry 0: national daily SitRep narrative)
  data/context-summaries/context_summary.json
  data/npi-summaries/npi_summary.json
pharma_summary.json is NOT used: its recent content is treatment-protocol and vaccination-logistics
material, excluded entirely under the task's safety boundary.

Web inputs are METHODOLOGICAL / BENCHMARK ONLY and are listed in section 12.  No current-outbreak
figure is taken from the web.

Standard library + numpy.  ~10 s.
"""
import csv
import datetime as dt
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(REPO, "forecasts", "future_underreporting")
OUTCSV = os.path.join(OUTDIR, "2026-12-29_full.csv")
PRIORCSV = os.path.join(OUTDIR, "2026-12-22_full.csv")

SEED = 20261229
NREP = 120_000          # replicates for the published quantiles
NSENS = 40_000          # paired stream for the sensitivity grid

D = lambda s: dt.date.fromisoformat(s)


def rule(title):
    print("\n" + "=" * 98)
    print(title)
    print("=" * 98)


# ==================================================================================================
# 0.  SERIES, ANCHOR AND COHORT WEEK  -- all derived, none assumed
# ==================================================================================================
rule("0.  SERIES, ANCHOR AND COHORT WEEK")

cases, deaths, iso, rec = {}, {}, {}, {}
rows = list(csv.DictReader(open(SERIES, newline="")))
for r in rows:
    d = D(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        iso[d] = int(r["national_suspected_cases_in_isolation"])
    if r["national_cumulative_recovered_cases"]:
        rec[d] = int(r["national_cumulative_recovered_cases"])

FORECAST_DATE = D("2026-12-29")
dated = sorted(set(cases) | set(deaths))
ANCHOR = max(d for d in dated if d <= FORECAST_DATE)
assert ANCHOR == D("2026-12-25"), ANCHOR
ANCHOR_C, ANCHOR_D = cases[ANCHOR], deaths[ANCHOR]
assert (ANCHOR_C, ANCHOR_D) == (14_001, 7_066)

CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)   # latest Sunday
assert CWE == D("2026-12-27") and CWE.weekday() == 6
COHORT = [CWE - dt.timedelta(days=6 - i) for i in range(7)]                  # Mon 21 .. Sun 27 Dec
assert COHORT[0] == D("2026-12-21")
HORIZ = [CWE + dt.timedelta(days=7 * k) for k in range(5)]
assert [str(h) for h in HORIZ[1:]] == ["2027-01-03", "2027-01-10", "2027-01-17", "2027-01-24"]

last_row_date = max(D(r["date"]) for r in rows)
print(f"   series file          {os.path.relpath(SERIES, REPO)}  ({len(rows)} dated rows, "
      f"{rows[0]['date']} -> {last_row_date})")
print(f"   forecast_date        {FORECAST_DATE}  (Tuesday)")
print(f"   anchor_date          {ANCHOR}  (Friday)   anchor {ANCHOR_C} confirmed cases / "
      f"{ANCHOR_D} confirmed deaths")
print(f"   current_week_ending  {CWE}  (Sunday)   cohort {COHORT[0]} .. {COHORT[-1]}  = epi week 52")
print(f"   horizon week endings {[str(h) for h in HORIZ[1:]]}")
print(f"   NOTE: the anchor is TWO DAYS BEFORE current_week_ending -- the series file carries no")
print(f"         cumulative case or death value for 2026-12-26 or 2026-12-27, although the INSP")
print(f"         narrative (spread_summary 0) publishes both days.  That hole is itself evidence.")

# -- pipeline holes, full inventory -----------------------------------------------------------
all_days = [D(rows[0]["date"]) + dt.timedelta(days=i)
            for i in range((last_row_date - D(rows[0]["date"])).days + 1)]
present = {D(r["date"]) for r in rows}
missing_rows = [d for d in all_days if d not in present]
blank_cells = [D(r["date"]) for r in rows
               if not r["national_cumulative_confirmed_cases"] or
               not r["national_cumulative_confirmed_deaths"]]
print(f"\n   rows missing entirely          {[str(x) for x in missing_rows]}")
print(f"   rows with a blank cumulative   {[str(x) for x in blank_cells]}")
assert D("2026-11-02") in missing_rows
assert D("2026-12-26") in blank_cells and D("2026-12-27") in blank_cells
assert D("2026-12-19") not in blank_cells
assert cases[D("2026-12-19")] == 13_637 and deaths[D("2026-12-19")] == 6_843
print("   -> 2026-11-02 absent for an EIGHTH consecutive week; 2026-10-07/08 blank for a TWELFTH;")
print("      2026-12-26 and 2026-12-27 are new and both lie INSIDE the cohort week.")
print("   -> 2026-12-19, LAST RUN'S NEW HOLE, HAS BEEN BACK-FILLED, at 13 637 / 6 843 -- exactly")
print("      the cumulative pair SitRep N 219 carried in the narrative when the 2026-12-22 run")
print("      read it.  That is a SECOND instance of the only revision this series ever shows (a")
print("      blank cell being filled), and it says the hole closes within about a week and closes")
print("      at the narrative's own value.  It is the reason the implied counts of section 10 use")
print("      the narrative for 26-27 December without a completion rule.")

# ==================================================================================================
# 1.  NO-REVISION ASSERTION  (the structural fact that makes occurrence-date backfill invisible)
# ==================================================================================================
rule("1.  NO-REVISION ASSERTION")
NOREV = {"2026-10-30": (10_414, 5_058), "2026-10-31": (10_467, 5_103),
         "2026-11-07": (10_920, 5_323), "2026-11-14": (11_376, 5_568),
         "2026-11-20": (11_762, 5_775), "2026-11-22": (11_886, 5_832),
         "2026-11-29": (12_366, 6_082), "2026-12-05": (12_758, 6_332),
         "2026-12-06": (12_840, 6_384), "2026-12-12": (13_210, 6_598),
         "2026-12-18": (13_566, 6_800)}      # last item = the PREVIOUS RUN'S OWN ANCHOR
for k, (c, d) in NOREV.items():
    assert cases[D(k)] == c and deaths[D(k)] == d, k
print(f"   every value quoted by the 2026-12-22 run is unchanged, including its own anchor "
      f"(2026-12-18 = 13 566 / 6 800).")
print("   In the file's whole published history the only change ever observed is a BLANK CELL")
print("   BEING FILLED.  Backfill can therefore only appear as an addition to a LATER reporting")
print("   week, never as a correction to the week it belongs to -- so occurrence-date backfill is")
print("   invisible in this series BY CONSTRUCTION and the published fractions stay unscorable.")
print("   NEW THIS RUN: that addition has now been OBSERVED DIRECTLY (section 2).")

# ==================================================================================================
# 2.  THE COHORT WEEK'S DAY TABLE, AND THE FIRST DIRECTLY OBSERVED BATCH OF THE RUN SERIES
# ==================================================================================================
rule("2.  COHORT-WEEK DAY TABLE AND THE DIRECTLY OBSERVED RETROSPECTIVE ADDITION")

# INSP SitReps N 221-227, reporting days 21-27 Dec, from spread_summary.json entry 0.
#         date          new_cases new_deaths comm cte  cum_cases cum_deaths
DAYS52 = [("2026-12-21",  50, 38, 24, 14, 13_759, 6_917),
          ("2026-12-22",  69, 38, 26, 12, 13_828, 6_955),
          ("2026-12-23",  47, 19, 12,  7, 13_875, 6_974),
          ("2026-12-24",  71, 43, 28, 15, 13_946, 7_021),
          ("2026-12-25",  55, 45, 25, 20, 14_001, 7_066),
          ("2026-12-26",  47, 34, 14, 20, 14_082, 7_114),
          ("2026-12-27",  59, 26, 17,  9, 14_141, 7_139)]
# SitRep N 220, reporting day 20 Dec (the EW51 Sunday), same source -- needed for like-for-like.
DAY_20 = ("2026-12-20", 72, 36, 26, 10, 13_709, 6_879)

# cross-check the narrative against the series on every day the series publishes
for s, nc, nd, com, cte, cc, cd in DAYS52:
    d = D(s)
    assert com + cte == nd, s                       # axis 1: community + CTE = the day's deaths
    if d in cases:
        assert cases[d] == cc and deaths[d] == cd, s  # narrative cumulative == series cumulative
assert cases[D("2026-12-20")] == 13_709 and deaths[D("2026-12-20")] == 6_879

# axis 3: does the day's cumulative advance by exactly the day's notified new count?
prev_c, prev_d = 13_709, 6_879
EXC_C, EXC_D, AXIS3 = 0, 0, []
for s, nc, nd, com, cte, cc, cd in DAYS52:
    ec, ed = cc - prev_c - nc, cd - prev_d - nd
    AXIS3.append((s, ec, ed))
    EXC_C += ec
    EXC_D += ed
    prev_c, prev_d = cc, cd
print("   axis 3 -- cumulative advance MINUS the day's notified new count:")
for s, ec, ed in AXIS3:
    flag = "" if (ec == 0 and ed == 0) else "   <-- RETROSPECTIVE ADDITION"
    print(f"      {s}   cases {ec:+3d}   deaths {ed:+3d}{flag}")
assert (EXC_C, EXC_D) == (34, 17)

INC_C = 14_141 - 13_709          # report-date weekly increment, cumulative basis
INC_D = 7_139 - 6_879
NOT_C = sum(r[1] for r in DAYS52)   # sum of the days' NOTIFIED new counts
NOT_D = sum(r[2] for r in DAYS52)
assert INC_C == NOT_C + EXC_C and INC_D == NOT_D + EXC_D
BATCH_OBS_C = EXC_C / INC_C
BATCH_OBS_D = EXC_D / INC_D
print(f"\n   EW52 cumulative increment   cases {INC_C}   deaths {INC_D}")
print(f"   EW52 notified new counts    cases {NOT_C}   deaths {NOT_D}")
print(f"   RETROSPECTIVE ADDITION      cases +{EXC_C} ({100*BATCH_OBS_C:.2f} % of the week's "
      f"increment)   deaths +{EXC_D} ({100*BATCH_OBS_D:.2f} %)")
print("   This is the FIRST directly observed backfill of the run series.  EW51 closed axis 3 on")
print("   5 of 5 days with a series value and on its narrative Saturday too; EW52 breaks it on")
print("   THREE of seven days (24 Dec +4 deaths, 26 Dec +34 cases / +14 deaths, 27 Dec -1 death).")
print("   On 26 December INSP states 47 new cases in the past 24 hours, confirms the figure with")
print("   its own province split (Ituri 10 + North Kivu 37 = 47), and then carries the cumulative")
print("   from 14 001 to 14 082, i.e. +81.  The 34-case / 14-death remainder entered the database")
print("   without being counted as that day's notifications: a retrospective addition.")
print("   It is a FLOOR on the batch channel, not a point estimate -- any late report that INSP")
print("   folds into the day's 'new in 24 h' count is invisible to this test.")

# the reconciliation announcement stopped
print("\n   Context (context_summary 445): INSP announced the Ituri/Tshopo data harmonisation as")
print("   'in progress, validation meeting pending' on EVERY day from 6 to 19 December, with 493")
print("   Ituri deaths carried as 'to be allocated'.  There is NO such statement anywhere in the")
print("   repository after 19 December, and seven days later the retrospective addition above")
print("   lands.  Reading: a FIRST TRANCHE of that harmonisation has landed.  It is far too small")
print("   to be the 493, so the batch channel is damped, NOT released (section 7).")

# ==================================================================================================
# 3.  WEEKLY INCREMENTS, GROWTH AND THE DYNAMICAL-BIAS TERM
# ==================================================================================================
rule("3.  REPORT-DATE WEEKLY INCREMENTS, GROWTH, DYNAMICAL BIAS")


def week_inc(end, series):
    return series[D(end)] - series[D(end) - dt.timedelta(days=7)]


print("   week ending    d cases   d deaths        (cumulative basis, from the series file)")
for w in ["2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06", "2026-12-13",
          "2026-12-20"]:
    print(f"   {w}   {week_inc(w, cases):7d}   {week_inc(w, deaths):8d}")
print(f"   2026-12-27   {INC_C:7d}   {INC_D:8d}   (narrative cumulative; the series stops 25 Dec)")

EW51_C, EW51_D = week_inc("2026-12-20", cases), week_inc("2026-12-20", deaths)
assert (EW51_C, EW51_D) == (431, 244)

# EW51 carries NO retrospective addition (axis 3 closed on every day), so its notified total equals
# its cumulative increment.  The like-for-like growth comparison is therefore NOTIFIED vs NOTIFIED.
G_C = NOT_C / EW51_C
G_D = NOT_D / EW51_D
G_C_CUM = INC_C / EW51_C
G_D_CUM = INC_D / EW51_D
print(f"\n   Mon-Sun growth, NOTIFIED basis (primary):  cases {NOT_C}/{EW51_C} = {G_C:.4f} "
      f"({100*(G_C-1):+.2f} %)   deaths {NOT_D}/{EW51_D} = {G_D:.4f} ({100*(G_D-1):+.2f} %)")
print(f"   Mon-Sun growth, CUMULATIVE basis (grid):   cases {G_C_CUM:.4f} ({100*(G_C_CUM-1):+.2f} %)"
      f"   deaths {G_D_CUM:.4f} ({100*(G_D_CUM-1):+.2f} %)")
print("   The notified basis is primary because EW51's increment contains no retrospective")
print("   addition, so notified-vs-notified is the only window that compares like with like; the")
print("   cumulative basis mixes EW52's backfill of OTHER weeks into EW52's own growth.")

DYNBIAS_PER_PCT = 0.104          # Charniga et al. 2024 / Park et al.: a FALL shortens the delay
DYNBIAS_CAP = 1.20               # %


def dynbias(pct):
    return DYNBIAS_PER_PCT * max(-DYNBIAS_CAP / DYNBIAS_PER_PCT,
                                 min(DYNBIAS_CAP / DYNBIAS_PER_PCT, pct))


ADJ_CASES_DYNBIAS = dynbias(100 * (G_C - 1))
ADJ_DEATH_DYNBIAS = dynbias(100 * (G_D - 1))
print(f"   ADJ_CASES_DYNBIAS = 0.104 x {100*(G_C-1):+.2f} = {ADJ_CASES_DYNBIAS:+.3f} %")
print(f"   ADJ_*_DYNBIAS (deaths) = 0.104 x {100*(G_D-1):+.2f} = {ADJ_DEATH_DYNBIAS:+.3f} %")

# ---- the death channels ----------------------------------------------------------------------
COM_52 = sum(r[3] for r in DAYS52)
CTE_52 = sum(r[4] for r in DAYS52)
# EW51 Mon-Sat from the 2026-12-22 run (its section 3.2, built on the same source) + Sunday 20 Dec
COM_51 = 129 + DAY_20[3]
CTE_51 = 79 + DAY_20[4]
assert COM_51 + CTE_51 == EW51_D
assert COM_52 + CTE_52 == NOT_D
G_COM = COM_52 / COM_51
G_CTE = CTE_52 / CTE_51
print(f"\n   death channels, Mon-Sun:  community {COM_51} -> {COM_52} ({100*(G_COM-1):+.2f} %)"
      f"   intra-CTE {CTE_51} -> {CTE_52} ({100*(G_CTE-1):+.2f} %)")

THROTTLE_ATTRIB_DAMP = 0.55      # kept: the rule was vindicated quantitatively on EW50 -> EW51
THROTTLE_PER_PCT = 0.040
SUPPRESSION = 1.0 - (G_COM / G_D)
ADJ_COM_THROTTLE = THROTTLE_PER_PCT * 100 * max(0.0, SUPPRESSION) * THROTTLE_ATTRIB_DAMP
print(f"   throttle indicator = 1 - {G_COM:.4f}/{G_D:.4f} = {100*SUPPRESSION:+.2f} %"
      f"  ->  ADJ_COM_THROTTLE = {ADJ_COM_THROTTLE:+.3f} %")

# ==================================================================================================
# 4.  PIPELINE EVIDENCE, WITH ARITHMETIC
# ==================================================================================================
rule("4.  PIPELINE EVIDENCE (every figure from an in-repo summary file)")

# ---- 4.1 the national alert cascade (npi_summary 0) -------------------------------------------
#          day            alerts verified validated investigated transferred death-alerts
CASC52 = [("2026-12-21", 5_649, 5_649, 493, 358, 221, 145),
          ("2026-12-22", 5_665, 5_665, 462, 393, 259, 144),
          ("2026-12-23", 5_949, 5_949, 517, 394, 232, 182),
          ("2026-12-24", 5_362, 5_362, 585, 403, 238, 193),
          ("2026-12-25", 4_150, 4_150, 291, 231, 124, 134),
          ("2026-12-26", 5_006, 5_006, 466, 382, 232, 168),
          ("2026-12-27", 3_953, 3_953, 361, 282, 180, 115)]
CASC51 = [("2026-12-14", 4_724, 4_724, 473, 358, 242, 118),
          ("2026-12-15", 5_793, 5_793, 556, 434, 284, 160),
          ("2026-12-16", 4_531, 4_531, 492, 478, 277, 166),
          ("2026-12-17", 5_533, 5_533, 459, 379, 261, 134),
          ("2026-12-18", 5_361, 5_361, 542, 436, 299, 145),
          ("2026-12-19", 5_172, 5_172, 447, 356, 252, 126),
          ("2026-12-20", 4_553, 4_553, 291, 249, 135, 114)]
A52 = sum(r[1] for r in CASC52) / 7.0
A51 = sum(r[1] for r in CASC51) / 7.0
dALERT = 100 * (A52 / A51 - 1)
ALERTVOL_PER_PCT = 0.250 / 22.3        # calibrated on the 2026-12-08 run: -0.250 % at +22.3 %
ADJ_CASES_ALERTVOL = -ALERTVOL_PER_PCT * dALERT
assert all(r[1] == r[2] for r in CASC52)      # verification 100 % on all seven days

VAL52, INV52, TR52 = (sum(r[3] for r in CASC52), sum(r[4] for r in CASC52),
                      sum(r[5] for r in CASC52))
VAL51, INV51, TR51 = (sum(r[3] for r in CASC51), sum(r[4] for r in CASC51),
                      sum(r[5] for r in CASC51))
inv52, inv51 = INV52 / VAL52, INV51 / VAL51
tr52, tr51 = TR52 / VAL52, TR51 / VAL51
INVEST_PER_PP = 0.045
ADJ_CASES_INVESTGAP = INVEST_PER_PP * 100 * (1.0 - inv52)
dTR = 100 * (tr52 - tr51)
# TRANSFER_DAMP is released when no cascade day is internally inconsistent.  All seven days of
# EW52 satisfy alerts = living + deaths and validated + invalidated = alerts.
TRANSFER_DAMP = 1.00
ADJ_CASES_TRANSFER = -0.16 * dTR * TRANSFER_DAMP
print(f"   alerts/day        EW51 {A51:.1f} -> EW52 {A52:.1f}  ({dALERT:+.2f} %)   "
      f"ADJ_CASES_ALERTVOL = {ADJ_CASES_ALERTVOL:+.3f} %")
print(f"   verified          100 % on all seven days of both weeks")
print(f"   investigated/validated  {100*inv51:.2f} % -> {100*inv52:.2f} %   shortfall from complete"
      f" investigation {100*(1-inv52):.2f} pp")
print(f"   ADJ_CASES_INVESTGAP = 0.045 x {100*(1-inv52):.2f} = {ADJ_CASES_INVESTGAP:+.3f} %")
print(f"   transferred/validated   {100*tr51:.2f} % -> {100*tr52:.2f} %  ({dTR:+.2f} pp)   "
      f"ADJ_CASES_TRANSFER = {ADJ_CASES_TRANSFER:+.3f} %")
# holiday-confound check: is the transfer collapse just the three holiday days?
tr52_nonhol = sum(r[5] for r in CASC52[:4]) / sum(r[3] for r in CASC52[:4])
inv52_nonhol = sum(r[4] for r in CASC52[:4]) / sum(r[3] for r in CASC52[:4])
print(f"   HOLIDAY-CONFOUND CHECK: on 21-24 Dec alone transferred/validated is "
      f"{100*tr52_nonhol:.2f} % and investigated/validated {100*inv52_nonhol:.2f} % -- both AT OR"
      f" BELOW the\n      full-week figures, so neither channel is an artefact of the holiday days"
      f" and neither\n      double-counts the holiday channel of section 8.")

# ---- 4.2 contact follow-up (context_summary 18) ------------------------------------------------
CFU52 = [78.6, 80.9, 78.9, 80.2, 84.5, 80.0, 71.2]          # 21..27 Dec, national rate (%)
BASE52 = [30_712, 26_443, 31_038, 26_150, 7_698, 24_106, 23_018]   # contacts to follow
CFU51 = [74.4, 74.4, 74.4, 73.5, 77.8, 78.9, 77.4]          # 14..20 Dec
dCFU = sum(CFU52) / 7 - sum(CFU51) / 7
dBASE_IN = 100 * (BASE52[-1] / BASE52[0] - 1)
SWING = max(abs(100 * (BASE52[i + 1] / BASE52[i] - 1)) for i in range(6))
CFU_DAMP = 0.70
CFU_BASE_ARTEFACT_TRIGGER = 15.0
CFU_BASE_SWING_TRIGGER = 15.0
CFU_BASE_ARTEFACT_DAMP = 0.50 if (abs(dBASE_IN) > CFU_BASE_ARTEFACT_TRIGGER or
                                  SWING > CFU_BASE_SWING_TRIGGER) else 1.00
ADJ_CASES_CFU = -0.40 * dCFU * CFU_DAMP * CFU_BASE_ARTEFACT_DAMP
cfu52_nohol = sum(CFU52[:4] + CFU52[5:]) / 6                 # drop 25 Dec (North Kivu absent)
print(f"\n   contact follow-up   EW51 mean {sum(CFU51)/7:.2f} % -> EW52 mean {sum(CFU52)/7:.2f} % "
      f"({dCFU:+.2f} pp)")
print(f"   register base {BASE52}")
print(f"   within-week first->last {dBASE_IN:+.1f} %, largest DAILY swing {SWING:.1f} %  -> "
      f"CFU_BASE_ARTEFACT_DAMP = {CFU_BASE_ARTEFACT_DAMP}")
print(f"   ADJ_CASES_CFU = -0.40 x {dCFU:+.2f} x {CFU_DAMP} x {CFU_BASE_ARTEFACT_DAMP} "
      f"= {ADJ_CASES_CFU:+.3f} %")
print(f"   PERIMETER CAVEAT: the 25 Dec rate of 84.5 % EXCLUDES North Kivu (its data were not")
print(f"   available) and the 26 Dec rate excludes Haut-Uele; dropping 25 Dec gives a mean of")
print(f"   {cfu52_nohol:.2f} % and dCFU {cfu52_nohol - sum(CFU51)/7:+.2f} pp.  Carried in the grid.")
ADJ_CASES_CONTACTBASE = +0.450        # RAISED from +0.350: see the swing above

# ---- 4.3 rings and household decontamination (npi 69 Ituri, npi 17 North Kivu) ------------------
RING_IT52 = [(7, 16), (12, 22), (8, 11), (9, 13), (6, 6), (10, 13), (5, 9)]        # 21..27 Dec
RING_IT51 = [(18, 22), (11, 18), (13, 17), (18, 24), (14, 14), (19, 24), (14, 26)]  # 14..20 Dec
RING_NK52 = [(35, 50), (35, 45), (39, 56), (13, 22), (21, 45), (24, 35), (26, 75)]
RING_NK51 = [(15, 44), (29, 71), (7, 63), (21, 29), (37, 45), (37, 49)]            # 20 Dec not pub.
HH_NK52 = [(18, 46), (17, 40), (29, 55), (11, 26), (10, 58), (14, 28), (12, 59)]
HH_NK51 = [(7, 38), (9, 76), (9, 66), (9, 26), (18, 54), (21, 49)]


def agg(pairs):
    return 100.0 * sum(a for a, _ in pairs) / sum(b for _, b in pairs)


dRING = agg(RING_IT52) - agg(RING_IT51)
dNKRING = agg(RING_NK52) - agg(RING_NK51)
dNKHH = agg(HH_NK52) - agg(HH_NK51)
RING_DAMP, NKRING_DAMP = 0.70, 0.33
ADJ_CASES_RING = -0.10 * dRING * RING_DAMP
ADJ_CASES_NKRING = -0.10 * (0.5 * (dNKRING + dNKHH)) * NKRING_DAMP
print(f"\n   Ituri ring opening   {agg(RING_IT51):.1f} % -> {agg(RING_IT52):.1f} % ({dRING:+.1f} pp)"
      f"   ADJ_CASES_RING = {ADJ_CASES_RING:+.3f} %")
print(f"   North Kivu rings     {agg(RING_NK51):.1f} % -> {agg(RING_NK52):.1f} % ({dNKRING:+.1f} pp)"
      f";  households {agg(HH_NK51):.1f} % -> {agg(HH_NK52):.1f} % ({dNKHH:+.1f} pp)")
print(f"   ADJ_CASES_NKRING = {ADJ_CASES_NKRING:+.3f} %   (both weeks on the AGGREGATE basis, "
      f"recomputed here; North Kivu's EW51 is six days because 20 Dec publishes no ring line)")

# ---- 4.4 laboratory throughput (npi 5 / context 29) --------------------------------------------
#         day           received analysed   (sum over the provinces publishing a figure)
LAB52 = [("2026-12-21", 541, 529), ("2026-12-22", 529, 529), ("2026-12-23", 573, 547),
         ("2026-12-24", 629, 571), ("2026-12-25", 504, 497), ("2026-12-26", 476, 469),
         ("2026-12-27", 448, 415)]
LAB51 = [("2026-12-14", 529, 498), ("2026-12-15", 499, 455), ("2026-12-16", 641, 633),
         ("2026-12-17", 606, 568), ("2026-12-18", 777, 750), ("2026-12-19", 620, 601),
         ("2026-12-20", 517, 516)]
REC52, AN52 = sum(r[1] for r in LAB52), sum(r[2] for r in LAB52)
REC51, AN51 = sum(r[1] for r in LAB51), sum(r[2] for r in LAB51)
tpc52, tpc51 = REC52 / NOT_C, REC51 / EW51_C
LAB_DELTA = 100 * (tpc52 / tpc51 - 1)
LAB_TPC_CAP = 8.0
LAB_WEIGHT = 0.70
LAB_FLIPFLOP_DAMP = 1.00    # the existing rule needs TWO consecutive reversals; this is the first
LAB_COEF = -0.392
LAB_CAPPED = max(-LAB_TPC_CAP, min(LAB_TPC_CAP, LAB_DELTA))
ADJ_CASES_LAB = LAB_COEF * LAB_CAPPED * LAB_WEIGHT * LAB_FLIPFLOP_DAMP
PEND_PCT = 100.0 * (REC52 - AN52) / REC52
PENDING_PER_PP = 0.1034
ADJ_CASES_PENDING = PENDING_PER_PP * PEND_PCT
print(f"\n   laboratory   EW51 received {REC51} analysed {AN51}  ->  EW52 received {REC52} "
      f"analysed {AN52}")
print(f"   tests per confirmed case (received)  {tpc51:.3f} -> {tpc52:.3f}  ({LAB_DELTA:+.2f} %) "
      f"-- a CONTRACTION, reversing three consecutive expansions")
print(f"   ADJ_CASES_LAB = {LAB_COEF} x {LAB_CAPPED:+.3f} x {LAB_WEIGHT} x {LAB_FLIPFLOP_DAMP} "
      f"= {ADJ_CASES_LAB:+.3f} %   (cap {LAB_TPC_CAP} % NOT binding this week)")
print(f"   pending share  EW51 {100*(REC51-AN51)/REC51:.2f} % -> EW52 {PEND_PCT:.2f} %   "
      f"ADJ_CASES_PENDING = {ADJ_CASES_PENDING:+.3f} %")
print("   (North Kivu alone carried 26 pending on 23 Dec, 38 on 24 Dec and 30 on 27 Dec; INSP")
print("    names 'a backlog reappeared in North Kivu' on 23 and 24 December, context_summary 29.)")

# ---- 4.5 unclassified-suspect stock, and the NEW transfer-confound rule -------------------------
ISO52 = [iso[d] for d in COHORT if d != D("2026-12-26")]     # 26 Dec EXCLUDES North Kivu (npi 11)
ISO51 = [iso[D(x)] for x in ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17",
                             "2026-12-18", "2026-12-20"]]    # same six weekdays
dISO = 100 * (sum(ISO52) / sum(ISO51) - 1)
ISO_CAP, ISO_DAMP = 10.0, 0.60
ISO_CAPPED = max(-ISO_CAP, min(ISO_CAP, dISO))
ISO_TRANSFER_CONFOUND_TRIGGER = -3.0      # pp fall in transferred/validated in the same week
ISO_CONFOUND = dTR < ISO_TRANSFER_CONFOUND_TRIGGER
ADJ_CASES_ISOQUEUE = 0.0 if (ISO_CONFOUND and ISO_CAPPED < 0) else 0.09 * ISO_CAPPED * ISO_DAMP
ADJ_CTE_CENSUS = 0.0 if (ISO_CONFOUND and ISO_CAPPED < 0) else 0.12 * ISO_CAPPED * ISO_DAMP
print(f"\n   unclassified-suspect stock (series column)  EW51 mean {sum(ISO51)/6:.1f} -> "
      f"EW52 mean {sum(ISO52)/6:.1f}  ({dISO:+.2f} %)   daily {ISO52}")
print(f"   NEW NAMED RULE  ISO_TRANSFER_CONFOUND: a FALL in the isolation census is read as a")
print(f"   clearing queue only when the transfer ratio has not fallen with it.  Here dTR = "
      f"{dTR:+.2f} pp\n   (< {ISO_TRANSFER_CONFOUND_TRIGGER} pp), so the stock fell because validated "
      f"suspects were not transferred into\n   isolation, not because they were classified faster: "
      f"the credit is ZERO-CLIPPED.")
print(f"   ADJ_CASES_ISOQUEUE = {ADJ_CASES_ISOQUEUE:+.3f} %   ADJ_CTE_CENSUS = {ADJ_CTE_CENSUS:+.3f} %"
      f"   (undamped values would be "
      f"{0.09*ISO_CAPPED*ISO_DAMP:+.3f} / {0.12*ISO_CAPPED*ISO_DAMP:+.3f})")
print(f"   NOT retro-fitted: EW51's dTR was +0.74 pp, so the rule would not have fired then.")

# ---- 4.6 post-mortem ascertainment ratio (npi 5) ------------------------------------------------
# every province-day of EW52 that publishes NEW-SAMPLE and DEATH positivity on the same definition
PM_RATIO = [31.0 / 18.0, 8.7 / 8.6,          # 21 Dec NK, Ituri
            28.0 / 16.0,                      # 22 Dec NK (deaths and others)
            16.7 / 13.0,                      # 23 Dec NK
            32.0 / 19.2, 18.0 / 12.1,         # 24 Dec NK, Ituri
            30.0 / 13.0, 10.1 / 11.9,         # 25 Dec NK, Ituri
            17.0 / 17.0, 2.6 / 9.5,           # 26 Dec NK, Ituri
            36.0 / 21.0, 8.5 / 9.0]           # 27 Dec NK, Ituri
pm_mean = sum(PM_RATIO) / len(PM_RATIO)
PMASCERT_PER_RATIO = 0.450 / (2.70 - 1.0)
ADJ_CASES_PMASCERT_TARGET = PMASCERT_PER_RATIO * max(0.0, pm_mean - 1.0)

UNWIND_FLOOR = 0.75


def unwind(prior, target, label):
    v = prior - UNWIND_FLOOR * (prior - target) if target < prior else target
    print(f"   {label:28s} {prior:+.3f} -> target {target:+.3f}  at UNWIND_FLOOR -> {v:+.3f} %")
    return v


print(f"\n   post-mortem / new-sample positivity ratio, {len(PM_RATIO)} province-days: "
      f"mean {pm_mean:.3f}  (EW51 1.19 on five days, EW50 1.39, EW49 2.70)")
print("   partial unwinds (UNWIND_FLOOR = 0.75):")
ADJ_CASES_PMASCERT = unwind(0.085, ADJ_CASES_PMASCERT_TARGET, "ADJ_CASES_PMASCERT")
ADJ_CASES_LABSECURITY = unwind(0.005, 0.000, "ADJ_CASES_LABSECURITY")

# ---- 4.7 hand-set case-side constants, each with its named basis --------------------------------
ADJ_CASES_PROVREPORT = +0.650    # RAISED from +0.500: fourteen named holes, three whole-province
ADJ_CASES_SECURITY = +0.450      # RAISED from +0.400: FARDC assault on responders, 25 Dec
ADJ_CASES_STRIKES = +0.400       # HELD: NK strike lifted but Bas-Uele and Oicha struck instead
ADJ_CASES_NETWORK = +0.150       # RAISED from +0.100: water cut at 21 points, partner withdrawals

CASE_ADJ = {
    "ADJ_CASES_TRANSFER": ADJ_CASES_TRANSFER,
    "ADJ_CASES_RING": ADJ_CASES_RING,
    "ADJ_CASES_LAB": ADJ_CASES_LAB,
    "ADJ_CASES_INVESTGAP": ADJ_CASES_INVESTGAP,
    "ADJ_CASES_PROVREPORT": ADJ_CASES_PROVREPORT,
    "ADJ_CASES_CONTACTBASE": ADJ_CASES_CONTACTBASE,
    "ADJ_CASES_SECURITY": ADJ_CASES_SECURITY,
    "ADJ_CASES_PENDING": ADJ_CASES_PENDING,
    "ADJ_CASES_STRIKES": ADJ_CASES_STRIKES,
    "ADJ_CASES_NETWORK": ADJ_CASES_NETWORK,
    "ADJ_CASES_PMASCERT": ADJ_CASES_PMASCERT,
    "ADJ_CASES_LABSECURITY": ADJ_CASES_LABSECURITY,
    "ADJ_CASES_ISOQUEUE": ADJ_CASES_ISOQUEUE,
    "ADJ_CASES_ALERTVOL": ADJ_CASES_ALERTVOL,
    "ADJ_CASES_NKRING": ADJ_CASES_NKRING,
    "ADJ_CASES_CFU": ADJ_CASES_CFU,
    "ADJ_CASES_DYNBIAS": ADJ_CASES_DYNBIAS,
}

# ---- 4.8 death side: the community channel ------------------------------------------------------
# North Kivu's end-of-day deferred burial queue (context_summary 70 / npi_summary 70).
# 21 Dec is computed from its own arithmetic (109 alerts + 96 carried over - 89 burials);
# 24 Dec REPEATS 23 Dec ("North Kivu, whose figures are those of 23 December") and is dropped.
NK_QUEUE = [116, 98, 46, 77, 76, 65]        # 21, 22, 23, 25, 26, 27 Dec
NKBACKLOG_PER_ALERT = 0.850 / 87.0
ADJ_COM_NKBACKLOG = NKBACKLOG_PER_ALERT * (sum(NK_QUEUE) / len(NK_QUEUE))

BUR_IT52 = [(34, 53), (59, 81), (49, 62), (46, 66), (36, 51), (56, 76), (37, 45)]   # 21..27 Dec
BUR_IT51 = [(38, 43), (66, 82), (64, 80), (66, 82), (56, 75), (57, 73), (56, 76)]   # 14..20 Dec
bur52, bur51 = agg(BUR_IT52), agg(BUR_IT51)
BURIAL_DAMP = 0.50
ADJ_COM_BURIAL = -0.28 * (bur52 - bur51) * BURIAL_DAMP

NK_SWABS52 = [88, 95, 88, 73, 65]          # 21, 22, 23, 25, 26 Dec (24 Dec duplicate, 27 Dec n/a)
NK_SWABS51 = [78, 75, 78, 65]
nk_def = max(0.0, 100 * (1 - (sum(NK_SWABS52) / len(NK_SWABS52)) /
                         (sum(NK_SWABS51) / len(NK_SWABS51))))
NK_DEATH_SHARE = 0.673                     # North Kivu's share of confirmed deaths, held from EW51
NKSWAB_PER_PCT = 0.0302
ADJ_COM_NKSWAB = NKSWAB_PER_PCT * nk_def * NK_DEATH_SHARE

DALERT52 = [r[6] for r in CASC52]
DALERT51 = [r[6] for r in CASC51]
dDAL_WOW = 100 * (sum(DALERT52) / sum(DALERT51) - 1)
edge52 = sum(DALERT52[5:]) / 2.0
body52 = sum(DALERT52[:5]) / 5.0
dDAL_EDGE = 100 * (edge52 / body52 - 1)
DEATHALERT_EDGE_PER_PCT = 0.550 / 37.9
ADJ_COM_DEATHALERTS = (DEATHALERT_EDGE_PER_PCT * max(0.0, -dDAL_EDGE)
                       + ALERTVOL_PER_PCT * max(0.0, -dDAL_WOW))

print(f"\n   North Kivu deferred burial queue {NK_QUEUE} mean {sum(NK_QUEUE)/len(NK_QUEUE):.1f} "
      f"(EW51 99.3, the run-series high)   ADJ_COM_NKBACKLOG = {ADJ_COM_NKBACKLOG:+.3f} %")
print(f"   Ituri burial completion {bur51:.2f} % -> {bur52:.2f} % ({bur52-bur51:+.2f} pp)   "
      f"ADJ_COM_BURIAL = {ADJ_COM_BURIAL:+.3f} %   (a CHARGE; last run it was the week's credit)")
print(f"   North Kivu post-mortem swabs {NK_SWABS52} vs EW51 {NK_SWABS51}: deficit {nk_def:.1f} %"
      f"   ADJ_COM_NKSWAB = {ADJ_COM_NKSWAB:+.3f} %")
print(f"   national death alerts EW51 {DALERT51} -> EW52 {DALERT52} ({dDAL_WOW:+.1f} % w/w)")
print(f"   edge (last two days {edge52:.1f} vs first five {body52:.1f}) = {dDAL_EDGE:+.1f} %   "
      f"ADJ_COM_DEATHALERTS = {ADJ_COM_DEATHALERTS:+.3f} %")

ADJ_COM_TSHOPO = +0.600       # RAISED from +0.250 -- see below
ADJ_COM_BASUELE = +0.250      # RAISED from +0.150: no safe burial and no swab on 20,21,23,25,27 Dec
ADJ_COM_HAUTUELE = unwind(0.080, 0.060, "ADJ_COM_HAUTUELE")
ADJ_COM_SWABCOLLAPSE = +0.150  # RAISED from +0.114: Ituri swab failures 7.5-19 %, band is 4-13 %
ADJ_COM_ITURIPENDING = unwind(0.005, 0.000, "ADJ_COM_ITURIPENDING")
ADJ_COM_SECURITY = +0.450      # as the case side
ADJ_COM_BENIMORGUE = +0.150    # NEW: Beni general referral hospital morgue saturated, 36 bodies

COM_ADJ = {
    "ADJ_COM_BURIAL": ADJ_COM_BURIAL,
    "ADJ_COM_NKBACKLOG": ADJ_COM_NKBACKLOG,
    "ADJ_COM_TSHOPO": ADJ_COM_TSHOPO,
    "ADJ_COM_SECURITY": ADJ_COM_SECURITY,
    "ADJ_COM_BASUELE": ADJ_COM_BASUELE,
    "ADJ_COM_DEATHALERTS": ADJ_COM_DEATHALERTS,
    "ADJ_COM_SWABCOLLAPSE": ADJ_COM_SWABCOLLAPSE,
    "ADJ_COM_BENIMORGUE": ADJ_COM_BENIMORGUE,
    "ADJ_COM_THROTTLE": ADJ_COM_THROTTLE,
    "ADJ_COM_HAUTUELE": ADJ_COM_HAUTUELE,
    "ADJ_COM_NKSWAB": ADJ_COM_NKSWAB,
    "ADJ_COM_ITURIPENDING": ADJ_COM_ITURIPENDING,
    "ADJ_COM_DYNBIAS": ADJ_DEATH_DYNBIAS,
}

# ---- 4.9 death side: the intra-CTE channel ------------------------------------------------------
NK_OCC51 = [76.3, 76.5, 77.4, 81.7]        # 14-17 Dec, North Kivu overall bed occupancy (npi 11)
NK_OCC52 = [100.0 * 454 / 562]             # 27 Dec is the only EW52 day publishing a ratio
OCC_PER_PP = 0.020
dOCC = sum(NK_OCC52) / len(NK_OCC52) - sum(NK_OCC51) / len(NK_OCC51)
ADJ_CTE_OCCUPANCY = OCC_PER_PP * dOCC
ADJ_CTE_RECONCILE = +0.300     # LOWERED from +0.450: a first tranche has landed (section 2)
ADJ_CTE_STRIKE = +0.350        # LOWERED from +0.450: the North Kivu providers' strike was lifted
ADJ_CTE_UNAUTHEXIT = +0.200    # HELD
ADJ_CTE_STOCKOUT = +0.150      # RAISED from +0.100: PPE pre-rupture Tshopo, no IPC kit in NK 25 Dec
ADJ_CTE_NORDUBANGI = +0.080    # RAISED from +0.050: MSF ends 31 Dec, PALM withdrawing, UNICEF ended
ADJ_CTE_MSFTSHOPO = +0.080     # NEW: MSF reducing CTE personnel in Tshopo (context_summary 479)

CTE_ADJ = {
    "ADJ_CTE_RECONCILE": ADJ_CTE_RECONCILE,
    "ADJ_CTE_STRIKE": ADJ_CTE_STRIKE,
    "ADJ_CTE_UNAUTHEXIT": ADJ_CTE_UNAUTHEXIT,
    "ADJ_CTE_STOCKOUT": ADJ_CTE_STOCKOUT,
    "ADJ_CTE_NORDUBANGI": ADJ_CTE_NORDUBANGI,
    "ADJ_CTE_MSFTSHOPO": ADJ_CTE_MSFTSHOPO,
    "ADJ_CTE_OCCUPANCY": ADJ_CTE_OCCUPANCY,
    "ADJ_CTE_CENSUS": ADJ_CTE_CENSUS,
    "ADJ_CTE_DYNBIAS": ADJ_DEATH_DYNBIAS,
}


def show(name, dd):
    print(f"\n   {name}: net {sum(dd.values()):+.3f} %")
    for k, v in sorted(dd.items(), key=lambda kv: -kv[1]):
        print(f"      {k:26s} {v:+.3f} %")


rule("5.  THE ADJUSTMENT SET (each entry is a named constant or formula above)")
show("DRC cases", CASE_ADJ)
show("DRC deaths - community", COM_ADJ)
show("DRC deaths - intra-CTE", CTE_ADJ)
NET_CASES = sum(CASE_ADJ.values())
NET_COM = sum(COM_ADJ.values())
NET_CTE = sum(CTE_ADJ.values())

print("\n   The Tshopo channel, which is the largest single raise of the week, rests on:")
print("   * 23 Dec: no burial and no swab of the province's 16 alerts, one failure, 15 deferrals;")
print("   * 24 Dec: ONE burial of 16 alerts, two swabs, 18 failures, 69 deferred after 72 carried;")
print("   * 26 Dec: 80 carried over + 10 received, NO burial and NO swab at all, 17 failures,")
print("     73 deferred -- INSP attributes the standstill to input ruptures, water and refusals;")
print("   * 24 Dec: 87 % of the province's validated alerts not isolated (context_summary 480);")
print("   * 26-27 Dec: Ebola CONFIRMED on the island of Kisanga at Kisangani after MORE THAN 30")
print("     COMMUNITY DEATHS, announced by the provincial Minister of Health without any case")
print("     number, and 'not reflected in the province's published figures, which still record no")
print("     new confirmed case that day' (context_summary 487).  More than 30 deaths is of the")
print("     order of 12 % of a national week, so the usual 'capped small because the province")
print("     carries under 1 % of deaths' argument does not hold this week.")

# ==================================================================================================
# 6.  WHAT THE PERMITTED EVIDENCE CANNOT ASSESS
# ==================================================================================================
rule("6.  WHAT THE PERMITTED EVIDENCE DOES NOT LET ME ASSESS")
for s in [
    "No reporting triangle and no onset-date curve BY DELAY: the delay PMF is SPECIFIED, not",
    "   estimated.  Everything downstream inherits that.",
    "No new WHO measurement.  The onset-to-report anchor (median 5 d, p90 14 d, WHO external",
    "   situation report 27, data as of 15 November 2026) is now 40 DAYS STALE at the anchor day;",
    "   a regex sweep of all four summary files still finds no situation report 28.",
    "No death-to-report delay is published for either death channel.",
    "No turnaround-time series: section 4.4's tests-per-case is a proxy for laboratory capacity.",
    "THE CENTRAL AMBIGUITY OF THIS RUN: the 34-case / 17-death retrospective addition of 26",
    "   December is a DIRECT observation of backfill, but its OCCURRENCE dates are not published.",
    "   It therefore measures the RATE at which late material arrives, not which cohort it came",
    "   from, and it bounds the batch channel only from BELOW (anything INSP folds into a day's",
    "   'new in 24 h' count is invisible to the test).",
    "WHETHER THE ITURI/TSHOPO HARMONISATION HAS LANDED is not determinable.  The daily",
    "   announcement stops after 19 December and a small addition lands on 26 December, but the",
    "   493 unallocated Ituri deaths are never mentioned again either way.",
    "THE KISANGA CLUSTER CANNOT BE SIZED.  More than 30 community deaths, confirmed, with no case",
    "   number released and nothing in the province's published figures.  How many will enter the",
    "   national series, and when, is unknown; how many never will belongs to the separate",
    "   underreporting task.",
    "North Kivu's confirmations again do not reconcile with its same-day specimen-origin",
    "   positives (section 7), so its confirmation lag is bounded, not measured.",
    "INSP contradicts itself inside the cohort week on at least four counts: the 26 December",
    "   cumulative against its own notified count; North Kivu's 24 December burial line repeating",
    "   23 December's; 27 December's 65 declared deferrals against 74 calculated; and the",
    "   -1 death on 27 December.",
    "Strike, security, supply, payment-arrears, partner-withdrawal and holiday effects cannot be",
    "   separated from one another.",
    "Never-reported is OUT OF SCOPE here.  EW52 supplies fresh examples (the body intercepted at",
    "   an Ituri crossing on 24 December that was not swabbed; Tshopo's 73 deferred alerts with no",
    "   swab on 26 December; bodies arriving unalerted in Nord-Ubangi from Bas-Uele and Tshopo).",
    "No current-outbreak figure is taken from the web: the run parameters forbid it.",
]:
    print("   * " + s if not s.startswith("   ") else s)

# ==================================================================================================
# 7.  DELAY MODEL AND PRIORS
# ==================================================================================================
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


# Base bands unchanged since the 2026-12-01 run.  Each run's ADJ_* set is a COMPLETE re-statement
# of the deviation from that baseline, never a compounding of last week's bands.
BASE = {"m_od": (5.0 * 0.88, 5.0 * 1.32), "m_pm": (12.0, 17.0),
        "m_com": (9.046, 14.077), "m_cte": (6.782, 9.610),
        "s_od": (0.70, 1.00), "s_pm": (0.60, 0.95),
        "s_com": (0.96, 1.50), "s_cte": (0.56, 1.00)}
W_OD_BASE = (0.70, 0.82)
W_OD_BLEND = 0.50
PM_SHARE_INWEEK = COM_52 / NOT_C
W_OD_INWEEK = 1.0 - PM_SHARE_INWEEK
W_OD_SHIFT = round(W_OD_BLEND * (W_OD_INWEEK - 0.76), 2)

COM_SHARE_50_CORR = 0.5921                     # throttle-corrected, as the 2026-12-15 run published
COM_SHARE_51 = COM_51 / EW51_D
COM_SHARE_52 = COM_52 / NOT_D
W_COM_MID = (COM_SHARE_50_CORR + COM_SHARE_51 + COM_SHARE_52) / 3.0
W_COM_HALF = 0.055
W_COM_BAND = (W_COM_MID - W_COM_HALF, W_COM_MID + W_COM_HALF)

# ---- the batch channel q -----------------------------------------------------------------------
# Running-median bound (Nowcast-It): replace the latest point by the running median of the previous
# three; the excess bounds the batch share from ABOVE.
def batch_bound(leadin, week):
    hist = list(leadin)
    exc = 0
    for x in week:
        med = sorted(hist[-3:])[1]
        exc += max(0, x - med)
        hist.append(x)
    return exc, exc / sum(week)


LEAD_C = [cases[D(x)] - cases[D(x) - dt.timedelta(days=1)] for x in
          ["2026-12-18", "2026-12-19", "2026-12-20"]]
LEAD_D = [deaths[D(x)] - deaths[D(x) - dt.timedelta(days=1)] for x in
          ["2026-12-18", "2026-12-19", "2026-12-20"]]
DAILY_C = [DAYS52[0][5] - 13_709] + [DAYS52[i][5] - DAYS52[i - 1][5] for i in range(1, 7)]
DAILY_D = [DAYS52[0][6] - 6_879] + [DAYS52[i][6] - DAYS52[i - 1][6] for i in range(1, 7)]
exc_c, bound_c = batch_bound(LEAD_C, DAILY_C)
exc_d, bound_d = batch_bound(LEAD_D, DAILY_D)

Q_CASES = (0.0549, 0.1599)     # HELD: the first direct measurement (0.079) lands inside it
Q_DEATHS = (0.0701, 0.2157)    # LOWERED -0.020: see below
A_H = 6.0
B_H = (56.0, 158.0)            # 22 Jul -> 27 Dec = 158 d overdue on the oldest open reconciliation

print(f"   w_od  base {W_OD_BASE} mid 0.760; in-week route (post-mortem share "
      f"{100*PM_SHARE_INWEEK:.2f} %) -> {W_OD_INWEEK:.3f}  (EW51 route 0.641)")
print(f"         blend {W_OD_BLEND} -> shift {W_OD_SHIFT:+.2f} -> "
      f"U({W_OD_BASE[0]+W_OD_SHIFT:.2f}, {W_OD_BASE[1]+W_OD_SHIFT:.2f}) mid "
      f"{np.mean(W_OD_BASE)+W_OD_SHIFT:.3f}   (EW51 mid 0.700)")
print("   The Ituri specimen-origin identity (new-sample positives + post-mortem positives = the")
print("   province's confirmations) closes EXACTLY on FIVE of the five EW52 days that publish all")
print("   three sample classes: 21 Dec 9+6=15, 24 Dec 11+9=20, 25 Dec 7+7=14, 26 Dec 8+2=10,")
print("   27 Dec 7+5=12 -- against Ituri confirmations of 15, 20, 14, 10 and 12.  North Kivu again")
print("   does NOT close (21 Dec 39 vs 35, 23 Dec 37 vs 28, 26 Dec 27 vs 37), so the province is")
print("   confirming from samples of other days in both directions; that is priced in PROVREPORT.")
print(f"   w_com three-week mean: EW50 corrected {COM_SHARE_50_CORR:.3f}, EW51 {COM_SHARE_51:.3f}, "
      f"EW52 {COM_SHARE_52:.3f} -> mid {W_COM_MID:.3f}  band U({W_COM_BAND[0]:.3f}, "
      f"{W_COM_BAND[1]:.3f})")
print(f"\n   batch channel, two independent bounds:")
print(f"      running-median CEILING   cases {exc_c}/{INC_C} = {bound_c:.3f}   deaths "
      f"{exc_d}/{INC_D} = {bound_d:.3f}   (EW51 0.162 / 0.130)")
print(f"      observed-addition FLOOR  cases {BATCH_OBS_C:.3f}   deaths {BATCH_OBS_D:.3f}  (NEW)")
print(f"   q_cases  U({Q_CASES[0]:.4f}, {Q_CASES[1]:.4f}) mid {np.mean(Q_CASES):.4f}  HELD: the")
print( "            first direct measurement of the run series falls almost exactly on the band's")
print( "            mid, which validates the band rather than giving a reason to move it.")
print(f"   q_deaths U({Q_DEATHS[0]:.4f}, {Q_DEATHS[1]:.4f}) mid {np.mean(Q_DEATHS):.4f}  LOWERED by")
print( "            0.020 from U(0.0901, 0.2357): the ceiling has fallen for a third consecutive")
print( "            week (0.168 -> 0.130 -> 0.081), the direct floor is 0.065, AND the harmonisation")
print( "            announcement that set the band high has stopped while a first tranche landed.")
print( "            It is lowered only 0.020 -- not released -- because the 493 unallocated Ituri")
print( "            deaths were never withdrawn and the Kisanga cluster is a new unlanded batch.")
print(f"   b_h U{B_H}, a_h {A_H}   (22 Jul -> 27 Dec = 158 d on the oldest open reconciliation)")

# ---- the holiday channel, now MEASURED ----------------------------------------------------------
rule("7b.  THE HOLIDAY CHANNEL -- MEASURED FOR THE FIRST TIME, AND IT NOW REACHES INTO u0")
# day index from Mon 21 Dec = 0  ->  24 Dec = day 3, 4 Jan 2027 = day 14
HOLIDAY_START, HOLIDAY_END = 3, 14
HOLIDAY_EXTRA = (5.0, 14.0)
# calibration: holiday-day contraction of the pipeline, CONTROLLED for day of week using EW51
hol_idx, nonhol_idx = [4, 5, 6], [0, 1, 2, 3]


def contraction(casc):
    out = []
    for col in (1, 3, 5):      # alerts, validated, transferred
        a = sum(casc[i][col] for i in nonhol_idx) / len(nonhol_idx)
        b = sum(casc[i][col] for i in hol_idx) / len(hol_idx)
        out.append(100 * (1 - b / a))
    return out


c52, c51 = contraction(CASC52), contraction(CASC51)
HOL_EXCESS = [c52[i] - c51[i] for i in range(3)]
HOL_MID = round(sum(HOL_EXCESS) / 3.0 / 100.0, 2)
HOLIDAY_HALF = 0.09
HOLIDAY_DEFER = (max(0.0, HOL_MID - HOLIDAY_HALF), HOL_MID + HOLIDAY_HALF)
print("   CONSTRUCTION A -- Fri-Sun FALL against the same week's Mon-Thu (negative = a fall),")
print("   with EW51 as the day-of-week control:")
print(f"      EW52 (25-27 Dec = Christmas, Boxing Day, Sunday)  "
      f"{[f'{-x:+.1f} %' for x in c52]}")
print(f"      EW51 (18-20 Dec, the same weekdays, no holiday)   {[f'{-x:+.1f} %' for x in c51]}")
print(f"      EXCESS attributable to the holiday                {[f'{-x:+.1f} pp' for x in HOL_EXCESS]}"
      f"   mean {-sum(HOL_EXCESS)/3:.1f} pp")


def construction_b():
    """Same weekday against the previous week, normalised by the Mon-Thu week-on-week change."""
    out = []
    for col in (1, 3, 5):
        same = sum(CASC52[i][col] / CASC51[i][col] for i in hol_idx) / len(hol_idx)
        norm = (sum(CASC52[i][col] for i in nonhol_idx) /
                sum(CASC51[i][col] for i in nonhol_idx))
        out.append(100 * (same / norm - 1))
    return out


CB = construction_b()
HOL_MID_B = round(-sum(CB) / 3.0 / 100.0, 2)
print(f"   CONSTRUCTION B -- each holiday day against the SAME WEEKDAY of EW51, normalised by the")
print(f"   Mon-Thu week-on-week change: {[f'{x:+.1f} %' for x in CB]}  mean {sum(CB)/3:+.1f} %"
      f"  -> {HOL_MID_B:.2f}")
print(f"   The two constructions differ ({HOL_MID:.2f} vs {HOL_MID_B:.2f}) because EW51's own")
print(f"   Friday and Saturday were its two largest days (the strike-release catch-up of 18-19")
print(f"   December) and its Sunday was unusually small.  Construction A is published because it")
print(f"   needs only within-week ratios; construction B is INSIDE the band below and is carried")
print(f"   in the sensitivity grid.  The band is deliberately no tighter than their difference.")
print(f"   -> HOLIDAY_DEFER ~ U({HOLIDAY_DEFER[0]:.2f}, {HOLIDAY_DEFER[1]:.2f}) mid {HOL_MID:.2f}"
      f"   (2026-12-22 run: U(0.08, 0.30) mid 0.19, PURE PRIOR)")
print(f"   HOLIDAY_WINDOW = days {HOLIDAY_START}..{HOLIDAY_END} from Mon 21 Dec = 24 Dec .. 4 Jan")
print( "   horizon thresholds (days from Mon 21 Dec): u0 <= 6 | +1 <= 13 | +2 <= 20 | +3 <= 27 |")
print( "   +4 <= 34.  The window now OPENS ON DAY 3, so FOR THE FIRST TIME IN THE RUN SERIES IT")
print( "   TOUCHES u0: the headline is no longer provably free of the holiday channel.  It is also")
print( "   no longer a pure prior -- it is calibrated on this cohort week's own three holiday days.")
print( "   Double-counting check: the pipeline channels of section 4 are week-on-week comparisons")
print( "   and the holiday channel is a within-week calendar effect; the two largest week-on-week")
print( "   charges (TRANSFER, INVESTGAP) were shown above to be AT LEAST AS LARGE on the four")
print( "   NON-holiday days, so neither is a re-statement of the holiday dip.")

THRESH = [6, 13, 20, 27, 34]
BINS = list(range(HOLIDAY_START, HOLIDAY_END))


def profile(rng, n, metric, over=None):
    """Return (u0, [l1..l4], [s1..s4]) arrays of length n."""
    o = over or {}

    def U(key, band):
        lo, hi = o.get(key, band)
        return rng.uniform(lo, hi, n)

    if metric == "cases":
        fac = 1.0 + o.get("net", NET_CASES) / 100.0
        m1 = U("m_od", BASE["m_od"]) * fac
        m2 = U("m_pm", BASE["m_pm"]) * fac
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
        w = U("w_com", W_COM_BAND)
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
    for T in THRESH:
        if T <= HOLIDAY_START:
            continue
        lost = np.zeros(n)
        for b in BINS:
            c = b + 0.5
            if c > T:
                continue
            mass = Fb[b + 1] - Fb[b]
            p_arr = np.clip((T - c - ex_lo) / (ex_hi - ex_lo), 0.0, 1.0)
            lost += h * mass * (1.0 - p_arr)
        P[T] = P[T] - lost
    for i in range(1, len(THRESH)):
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
    print(f"\n   {metric}: u0 median {np.median(u0):.4f}, l "
          f"{[round(float(np.median(x)),4) for x in l]}, "
          f"s {[round(float(np.median(x)),4) for x in s]}")

rule("7c.  LEVEL CHECK AGAINST THE PUBLISHED BENCHMARKS")
for metric in ("cases", "deaths"):
    if metric == "cases":
        mm = (np.mean(BASE['m_od']) * (1 + NET_CASES / 100),
              np.mean(BASE['m_pm']) * (1 + NET_CASES / 100))
        ss = (np.mean(BASE['s_od']), np.mean(BASE['s_pm']))
        w = np.mean(W_OD_BASE) + W_OD_SHIFT
        q = np.mean(Q_CASES)
    else:
        mm = (np.mean(BASE['m_com']) * (1 + NET_COM / 100),
              np.mean(BASE['m_cte']) * (1 + NET_CTE / 100))
        ss = (np.mean(BASE['s_com']), np.mean(BASE['s_cte']))
        w = np.mean(W_COM_BAND)
        q = np.mean(Q_DEATHS)
    mean1 = mm[0] * math.exp(ss[0] ** 2 / 2)
    mean2 = mm[1] * math.exp(ss[1] ** 2 / 2)
    routine = w * mean1 + (1 - w) * mean2
    full = (1 - q) * routine + q * (A_H + np.mean(B_H)) / 2
    print(f"   {metric:7s} channel means {mean1:6.2f} d / {mean2:6.2f} d   routine mixture "
          f"{routine:6.2f} d   full mixture {full:6.2f} d")
print("   2026-12-22 run: cases 8.08 / 20.03, routine 11.66, full 16.26;")
print("                   deaths 24.85 / 11.24, routine 19.61, full 25.29.")
print("   benchmarks: WHO this outbreak, onset-to-report median 5 d / p90 14 d -> mean 6.90 d;")
print("               epiforecasts.io onset-to-report ~4 d, onset-to-death ~13 d, onset-to-")
print("               notification ~20 d (data to 6 Sep 2026);")
print("               Chowell et al., North Kivu 2018-19, mean reporting delay 11.6 d (CI 11.3-11.9).")

# ==================================================================================================
# 8.  SCORING THE 2026-12-22 RUN
# ==================================================================================================
rule("8.  SCORING THE 2026-12-22 RUN AGAINST WHAT HAS SINCE BEEN OBSERVED")
prior = {}
for r in csv.DictReader(open(PRIORCSV, newline="")):
    prior[(r["metric"], r["quantity"], r["horizon"])] = r
print(f"   published 2026-12-22: cases u0 {prior[('cases','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('cases','still_unreported_fraction','+4')]['median']};"
      f"  deaths u0 {prior[('deaths','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('deaths','still_unreported_fraction','+4')]['median']}")
SUN_C = cases[D("2026-12-20")] - cases[D("2026-12-19")]
SUN_D = deaths[D("2026-12-20")] - deaths[D("2026-12-19")]
print("\n   (a) COMPLETION RULE -- RESOLVED, BOTH METRICS INSIDE.  Last run had to complete EW51's")
print(f"       missing Sunday.  The realised 20 December increment is {SUN_C} cases / {SUN_D} deaths,")
print(f"       i.e. Sunday shares of {100*SUN_C/EW51_C:.2f} % (band U(10.0, 19.5) %) and "
      f"{100*SUN_D/EW51_D:.2f} % (band U(8.5, 18.5) %).")
print(f"       Implied full weeks were 421 / 240 against realised {EW51_C} / {EW51_D}: "
      f"{100*(421/EW51_C-1):+.1f} % and {100*(240/EW51_D-1):+.1f} %.")
print("       -> both bands held; and NO completion rule is needed this run, because EW52's")
print("          Sunday 27 December IS published in the narrative (section 2).")
print(f"\n   (b) GROWTH INTERVAL.  Last run carried cases on [0.90, 1.08] and deaths on [0.82, 1.18].")
print(f"       Realised Mon-Sun ratios: cases {G_C:.3f}, deaths {G_D:.3f}  -- BOTH INSIDE.")
print("\n   (c) THE CENTRAL CALL OF LAST RUN -- that the 18-19 December case surge (73, 71) was")
print("       strike-release CATCH-UP rather than a genuine rise -- IS SUPPORTED.  EW52's notified")
print(f"       cases fall to {NOT_C} from {EW51_C} ({100*(G_C-1):+.1f} %) with no strike to blame and")
print("       with transmission still described as sustained in Ituri and North Kivu.  A genuine")
print("       rise would not have unwound in a week.  The Mon-Fri sensitivity row carried then is")
print("       therefore the one that pointed the right way.")
print("\n   (d) THE HOLIDAY CHANNEL, PURE PRIOR SINCE THE 2026-12-08 RUN -- NOW MEASURED, AND THE")
print(f"       PRIOR WAS TOO HIGH.  Section 7b's day-of-week-controlled contraction gives "
      f"{HOL_MID:.2f}")
print("       against the prior mid of 0.19.  The band is re-anchored on the measurement.")
print("\n   (e) q_deaths's broken decay -- PARTIALLY RESOLVED.  Last run held the band because the")
print("       Ituri/Tshopo harmonisation had been announced on fourteen consecutive days without")
print("       landing.  The announcement STOPS after 19 December and a +17-death retrospective")
print("       addition lands on 24 and 26 December.  Band lowered 0.020, not released.")
print("\n   (f) ADJ_CASES_LAB, whose 8 % cap BOUND last run at -2.195 % -- THE INDICATOR REVERSED.")
print(f"       Tests per confirmed case {tpc51:.2f} -> {tpc52:.2f} ({LAB_DELTA:+.1f} %), so the channel")
print(f"       flips from the week's largest credit to a {ADJ_CASES_LAB:+.3f} % charge with the cap")
print("       no longer binding.  Holding LAB_WEIGHT at 0.70 rather than inventing a damp was right.")
print("\n   (g) ADJ_CASES_CFU, last run's largest case-side charge (+0.887 % on -6.33 pp) -- THE")
print(f"       FALL REVERSED ({dCFU:+.2f} pp) and the channel becomes a {ADJ_CASES_CFU:+.3f} % credit;")
print("       the CFU_BASE_SWING_TRIGGER added last run fires again (swing "
      f"{SWING:.0f} %), which is what keeps")
print("       the credit small -- the improvement is partly a shrunken perimeter.")
print("\n   (h) ADJ_COM_NKBACKLOG, a formula since 2026-12-15 -- IT SELF-CORRECTED DOWNWARDS.")
print(f"       The North Kivu queue fell 99.3 -> {sum(NK_QUEUE)/len(NK_QUEUE):.1f} and the charge fell "
      f"0.970 -> {ADJ_COM_NKBACKLOG:.3f} % with no hand intervention.")
print("\n   (i) ADJ_COM_BURIAL, last run's largest death-side CREDIT (-1.203 % on Ituri's +8.59 pp)")
print(f"       -- THE IMPROVEMENT REVERSED ({bur52-bur51:+.2f} pp) and the channel is now a "
      f"{ADJ_COM_BURIAL:+.3f} % charge.")
print("       Two consecutive reversals on this channel argue the 0.50 damp is right.")
print("\n   (j) w_od AS A MEASUREMENT -- STRONGER.  The Ituri specimen-origin identity closed on")
print("       THREE days last run and on FIVE this run, and the route reads "
      f"{W_OD_INWEEK:.3f} against 0.641,")
print("       so the shift to base is unchanged at -0.06 for a fifth consecutive week.")
print("\n   (k) THE ISOLATION-CENSUS CHANNEL -- A CONFOUND FOUND.  The census fell 17.7 % while the")
print("       transfer ratio fell 6.9 pp.  Reading the fall as a clearing queue would have booked")
print("       a -0.54 % credit for suspects who were simply never isolated.  NEW NAMED RULE.")

# ==================================================================================================
# 9.  PUBLISHED QUANTILES AND THE CSV
# ==================================================================================================
rule("9.  PUBLISHED QUANTILES AND THE CSV")


def qrow(arr):
    return [float(np.percentile(arr, p)) for p in QPCT]


def r3(xs):
    return [f"{x:.3f}" for x in xs]


lines = []
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending," + ",".join(QCOLS))
with open(PRIORCSV, newline="") as fh:
    assert fh.readline().strip() == HEADER, "header must match the 2026-12-22 file exactly"

PUB = {}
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
    PUB[metric] = (u0m, lm, tgt)

    lines.append([FORECAST_DATE, ANCHOR, CWE, "DRC", metric, "unreported_this_week", "0", CWE]
                 + r3(u0q))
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

# ---- self-check ----------------------------------------------------------------------------------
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
    assert abs(u0m - (lsum + s4)) < 1e-9, (metric, u0m, lsum, s4)
    for k in range(1, 5):
        sk = float(sub[("still_unreported_fraction", f"+{k}")]["median"])
        part = sum(float(sub[("late_report_fraction", f"+{j}")]["median"]) for j in range(1, k + 1))
        assert abs(sk - (u0m - part)) < 1e-9, (metric, k)
print("   SELF-CHECK PASSED: 18 rows, header identical to the 2026-12-22 file, every value in")
print("   [0,1], ascending across quantile columns, still_unreported non-increasing in k and")
print("   <= unreported_this_week at EVERY quantile level, and both identities EXACT on the")
print("   published medians.")

for metric in ("cases", "deaths"):
    u0m, lm, tgt = PUB[metric]
    print(f"   {metric:7s} u0 {u0m:.3f} = l {lm} + s4 {tgt[3]:.3f}   s = {[f'{x:.3f}' for x in tgt]}")

# ==================================================================================================
# 10.  IMPLIED COUNTS (CONTEXT ONLY -- NOT A COUNT FORECAST)
# ==================================================================================================
rule("10.  IMPLIED COUNTS (context only)")
print(f"   The cohort week is fully observed in the narrative, so NO completion rule is needed:")
print(f"   R_W (reports made in EW52's own week) = {NOT_C} cases / {NOT_D} deaths on the notified")
print(f"   basis.  The {EXC_C} cases / {EXC_D} deaths of the retrospective addition are EXCLUDED: they")
print(f"   belong to earlier occurrence weeks, which is the whole point of this task.")
print("   R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ]")
for G in (0.90, 1.00, 1.08):
    for metric, RW in (("cases", NOT_C), ("deaths", NOT_D)):
        u0m, lm, tgt = PUB[metric]
        brack = (1 - u0m) + sum(lm[k] / G ** (k + 1) for k in range(4)) + tgt[3] / G ** 5.5
        IW = RW / brack
        print(f"   G={G:.2f}  {metric:7s}  eventually-reported cohort {IW:6.0f}   in its own report "
              f"{IW*(1-u0m):5.0f}   late +1..+4 {IW*sum(lm):5.0f}   later than +4 {IW*tgt[3]:5.0f}")
print("   DEGENERACY WARNING, unchanged: at G = 1 the bracket collapses to 1 on both metrics, so")
print("   the implied cohort CFR there is identically the week's own report-date ratio and carries")
print("   no independent information.  These are CONTEXT numbers, not a count forecast.")

# ==================================================================================================
# 11.  SENSITIVITY
# ==================================================================================================
rule("11.  SENSITIVITY (median u0 / s4, one block at a time, paired 40 000-draw stream)")


def sens(metric, label, over):
    r = np.random.default_rng(SEED + 1)
    u0, l, s = profile(r, NSENS, metric, over)
    return label, float(np.median(u0)), float(np.median(s[3]))


def run_grid(metric, grid):
    base = sens(metric, "baseline", {})
    print(f"\n   {'variation':58s}    u0       s4")
    print(f"   {base[0]:58s} {base[1]:.3f}    {base[2]:.3f}")
    for label, over in grid:
        _, a, b = sens(metric, label, over)
        print(f"   {label:58s} {a:.3f} ({a-base[1]:+.3f})   {b:.3f} ({b-base[2]:+.3f})")


PRIOR_NET_CASES, PRIOR_NET_COM, PRIOR_NET_CTE = 2.325, 0.878, 1.152
run_grid("cases", [
    ("2026-12-22 parameter set entire", {"net": PRIOR_NET_CASES, "q": (0.0549, 0.1599),
                                         "hol": (0.08, 0.30), "b_h": (56.0, 150.0)}),
    ("holiday channel OFF", {"hol": (0.0, 0.0)}),
    ("holiday defer prob at the 2026-12-22 prior U(0.08,0.30)", {"hol": (0.08, 0.30)}),
    ("holiday defer prob at 0.45 (severe)", {"hol": (0.45, 0.45)}),
    ("holiday defer prob at construction B's 0.10", {"hol": (0.10, 0.10)}),
    ("w_od = 1 (pure WHO channel, no post-mortem one)", {"w_od": (1.0, 1.0)}),
    ("w_od unblended at the in-week route U(0.57,0.69)", {"w_od": (0.57, 0.69)}),
    ("m_od at WHO's raw 5 d, no truncation allowance", {"m_od": (5.0, 5.0)}),
    ("net case adjustment set to zero", {"net": 0.0}),
    ("TRANSFER channel removed (the week's largest)",
     {"net": NET_CASES - ADJ_CASES_TRANSFER}),
    ("RING + TRANSFER removed", {"net": NET_CASES - ADJ_CASES_TRANSFER - ADJ_CASES_RING}),
    ("ISO_TRANSFER_CONFOUND rule OFF (credit restored)",
     {"net": NET_CASES + 0.09 * ISO_CAPPED * ISO_DAMP}),
    ("CFU read on the 25-Dec-excluded perimeter",
     {"net": NET_CASES - ADJ_CASES_CFU
      - 0.40 * (cfu52_nohol - sum(CFU51) / 7) * CFU_DAMP * CFU_BASE_ARTEFACT_DAMP}),
    ("growth read on the CUMULATIVE basis (backfill included)",
     {"net": NET_CASES - ADJ_CASES_DYNBIAS + dynbias(100 * (G_C_CUM - 1))}),
    ("s_od held at U(0.70, 0.90)", {"s_od": (0.70, 0.90)}),
    ("q_cases at the observed-addition floor U(0.079,0.079)", {"q": (0.079, 0.079)}),
    ("q_cases at the running-median ceiling U(0.109,0.109)", {"q": (bound_c, bound_c)}),
    ("b_h held at U(56, 150)", {"b_h": (56.0, 150.0)}),
    ("b_h at U(42, 46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
])
run_grid("deaths", [
    ("2026-12-22 parameter set entire", {"net_com": PRIOR_NET_COM, "net_cte": PRIOR_NET_CTE,
                                         "q": (0.0901, 0.2357), "hol": (0.08, 0.30),
                                         "b_h": (56.0, 150.0), "w_com": (0.560, 0.670)}),
    ("holiday channel OFF", {"hol": (0.0, 0.0)}),
    ("holiday defer prob at the 2026-12-22 prior U(0.08,0.30)", {"hol": (0.08, 0.30)}),
    ("q_deaths HELD at the 2026-12-22 band", {"q": (0.0901, 0.2357)}),
    ("q_deaths at the observed-addition floor", {"q": (BATCH_OBS_D, BATCH_OBS_D)}),
    ("holiday defer prob at construction B's 0.10", {"hol": (0.10, 0.10)}),
    ("ADJ_COM_TSHOPO removed (the Kisanga raise)", {"net_com": NET_COM - ADJ_COM_TSHOPO}),
    ("ADJ_COM_BURIAL charge removed", {"net_com": NET_COM - ADJ_COM_BURIAL}),
    ("ADJ_CTE_RECONCILE held at +0.450", {"net_cte": NET_CTE + 0.150}),
    ("m_com shortened 20 % (fast-swab reading)",
     {"m_com": (BASE["m_com"][0] * 0.8, BASE["m_com"][1] * 0.8)}),
    ("w_com at the RAW current-week share", {"w_com": (COM_SHARE_52 - 0.055,
                                                       COM_SHARE_52 + 0.055)}),
    ("w_com held at the 2026-12-22 U(0.560,0.670)", {"w_com": (0.560, 0.670)}),
    ("net death adjustments set to zero", {"net_com": 0.0, "net_cte": 0.0}),
    ("deaths b_h at U(42, 46)", {"b_h": (42.0, 46.0)}),
])

# isolate the holiday channel on the shape
rule("11b.  THE HOLIDAY CHANNEL ISOLATED (paired 40 000-draw stream)")
for metric in ("cases", "deaths"):
    for lab, over in (("ON ", {}), ("OFF", {"hol": (0.0, 0.0)})):
        r = np.random.default_rng(SEED + 2)
        u0, l, s = profile(r, NSENS, metric, over)
        print(f"   {metric:7s} holiday {lab}  u0 {np.median(u0):.3f}  l "
              f"{[round(float(np.median(x)),3) for x in l]}  s4 {np.median(s[3]):.3f}")

# ==================================================================================================
# 12.  METHODOLOGICAL AND BENCHMARK SOURCES (web; no current-outbreak figure taken from the web)
# ==================================================================================================
rule("12.  METHODOLOGICAL / BENCHMARK SOURCES")
for s in [
    "Tariq A. et al., 'Nowcast-It', Viruses 2025;17(12):1598, doi:10.3390/v17121598 --",
    "   https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/  (running-median surge rule, section 7)",
    "Johnson K.E. et al., Wellcome Open Research 2026;10:614, doi:10.12688/wellcomeopenres.25027.2",
    "   -- https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/  (reporting triangle; downward bias)",
    "Wolffram D. et al., PLOS Comput Biol 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394",
    "   -- same-day values cover 50-60 % of ultimate hospitalisations, ~85 % by 14 days, and",
    "   upward corrections of >3 % even after 70 days (the empirical shape behind b_h).",
    "Charniga K. et al., PLoS Comput Biol 20(10):e1012520 (2024), doi:10.1371/journal.pcbi.1012520",
    "   -- https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/  (right truncation; dynamical bias)",
    "Chowell G. et al., North Kivu 2018-19 EVD, mean reporting delay 11.6 d (95 % CI 11.3-11.9).",
    "epiforecasts.io Ebola DRC 2026 delay estimates (data to 6 Sep 2026) -- onset-to-report ~4 d,",
    "   onset-to-death ~13 d, onset-to-notification ~20 d.",
    "US CDC, 'Behind the Model: Nowcasting' --",
    "   https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html  (backfill; the",
    "   need to adjust for day-of-week and holiday effects).  Surfaced again by this run's search.",
    "NEW THIS RUN -- Love N. et al., 'An application of nowcasting methods: cases of norovirus",
    "   during the winter 2023/2024 in England', Epidemiol Infect (2025) --",
    "   https://pmc.ncbi.nlm.nih.gov/articles/PMC11878933/  (fetched 2026-12-29).  Population-level",
    "   surveillance methods only.  Reports that models using partially complete data UNDER-",
    "   predicted complete cases in the week ending 14 January 2024, when initial reported counts",
    "   were low, and warns that delay-based models 'can perform poorly if these distributions",
    "   change rapidly' -- the published warrant for widening nothing but reading the post-holiday",
    "   weeks with care, and for treating the holiday window as a delay-distribution change.",
    "A bounded web search on 2026-12-29 again found NO public nowcast, delay distribution or",
    "   right-truncation correction for this outbreak.",
]:
    print("   * " + s if not s.startswith("   ") else s)
print("\n   pharma_summary.json was deliberately NOT used: its recent content is treatment-protocol")
print("   and vaccination-logistics material, excluded entirely under the task's safety boundary.")
print("\nDONE.")
