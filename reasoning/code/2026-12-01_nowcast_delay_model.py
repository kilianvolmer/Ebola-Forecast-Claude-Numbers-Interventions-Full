#!/usr/bin/env python3
# =================================================================================================
# Reporting-delay / backfill nowcast - 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-12-01 | cohort = epi week 48 (Mon 23 Nov - Sun 29 Nov 2026)
#
# Produces EVERY value in forecasts/future_underreporting/2026-12-01_full.csv.
# Standard library only.  ~2 min at N_DRAWS = 120 000.
#
# SCOPE: reporting DELAY (backfill) only.  Denominator = the cohort of EW48 cases (by symptom
# onset) and deaths (by date of death) that will EVENTUALLY be reported as confirmed.  Cases and
# deaths that are NEVER reported are excluded - they belong to forecasts/underreporting/.
#
# SAFETY BOUNDARY: population-level surveillance quantities only (counts, coverage shares,
# completeness percentages, queue lengths, facility-network availability shares, bed-occupancy
# shares, throughput proxies).  No laboratory, clinical, sample-handling, treatment or other
# operational protocol detail is used, reproduced or relied on anywhere in this file.
# =================================================================================================

import csv
import math
import os
import random
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_PATH = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
META_PATH = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
PRIOR_CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-11-24_full.csv")
OUT_CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-12-01_full.csv")

FORECAST_DATE = date(2026, 12, 1)
COUNTRY = "DRC"
SEED = 20261201
N_DRAWS = 120000
SENS_N = 40000

QLEVELS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
           0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")


def rule(ch="="):
    print(ch * 97)


def head(t):
    print()
    rule()
    print(t)
    rule()


rule()
print("REPORTING-DELAY / BACKFILL NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo")
print("forecast_date 2026-12-01 (Tuesday)   country DRC   seed %d   %d replicates" % (SEED, N_DRAWS))
rule()

# =================================================================================================
# 1.  SERIES, DERIVED FRAME, PIPELINE HOLES, NO-REVISION ASSERTION
# =================================================================================================

head("1.  SERIES AND DERIVED FRAME  (nothing below is assumed; everything is derived or asserted)")

with open(SERIES_PATH, newline="") as fh:
    SERIES = list(csv.DictReader(fh))

CASES_COL = "national_cumulative_confirmed_cases"
DEATHS_COL = "national_cumulative_confirmed_deaths"
ISO_COL = "national_suspected_cases_in_isolation"


def num(ds, col):
    for r in SERIES:
        if r["date"] == ds:
            v = r[col].strip()
            return int(v) if v else None
    return None


DATES = [r["date"] for r in SERIES]
print("  file                 %s" % os.path.relpath(SERIES_PATH, ROOT))
print("  rows                 %d dated rows, %s -> %s" % (len(SERIES), DATES[0], DATES[-1]))

# --- anchor_date is DERIVED: latest date <= forecast_date carrying either cumulative metric ----
anchor = None
for r in SERIES:
    d = date.fromisoformat(r["date"])
    if d <= FORECAST_DATE and (r[CASES_COL].strip() or r[DEATHS_COL].strip()):
        anchor = d
ANCHOR_DATE = anchor
ANCHOR_CASES = num(ANCHOR_DATE.isoformat(), CASES_COL)
ANCHOR_DEATHS = num(ANCHOR_DATE.isoformat(), DEATHS_COL)
assert ANCHOR_DATE == date(2026, 11, 29), ANCHOR_DATE
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (12366, 6082), (ANCHOR_CASES, ANCHOR_DEATHS)
print("  anchor_date          %s  (derived)   anchor  %d confirmed cases / %d confirmed deaths"
      % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))

# --- current_week_ending is DERIVED from the calendar: latest Sunday <= forecast_date -----------
CURRENT_WEEK_ENDING = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.weekday() == 6, "current_week_ending must be a Sunday"
assert CURRENT_WEEK_ENDING == date(2026, 11, 29), CURRENT_WEEK_ENDING
COHORT_DAYS = [CURRENT_WEEK_ENDING - timedelta(days=6 - i) for i in range(7)]
HORIZON_WEEK_ENDING = {k: CURRENT_WEEK_ENDING + timedelta(days=7 * k) for k in range(5)}
assert [HORIZON_WEEK_ENDING[k].isoformat() for k in range(1, 5)] == \
       ["2026-12-06", "2026-12-13", "2026-12-20", "2026-12-27"]
print("  current_week_ending  %s  (derived: latest Sunday <= forecast_date) = EPI WEEK 48"
      % CURRENT_WEEK_ENDING)
print("  cohort               %s .. %s  (7 days)" % (COHORT_DAYS[0], COHORT_DAYS[-1]))
print("  horizon week endings 0=%s  +1=%s  +2=%s  +3=%s  +4=%s"
      % tuple(HORIZON_WEEK_ENDING[k] for k in range(5)))
print("  days_from_anchor     horizon 0 = +0 d (the anchor IS the week end);  +1..+4 = +7/+14/+21/+28 d")
print()
print("  *** FRAME CHANGE OF THE RUN: all SEVEN cohort days are published.  The 2026-11-24 run had")
print("      two unobserved days and the eight runs before it one.  The week's own report (INSP")
print("      SitRep N-199, reporting day 29 Nov) exists, so the completion rule of the previous ten")
print("      runs is RETIRED - the implied counts of section 10 need no Sat+Sun extrapolation.")

# --- pipeline holes -----------------------------------------------------------------------------
print()
print("  PIPELINE HOLES (full inventory):")
have = set(DATES)
d = date(2026, 5, 14)
missing_rows = []
while d <= ANCHOR_DATE:
    if d.isoformat() not in have:
        missing_rows.append(d.isoformat())
    d += timedelta(days=1)
blank = [r["date"] for r in SERIES
         if not r[CASES_COL].strip() and not r[DEATHS_COL].strip()]
print("    rows absent entirely : %s" % ", ".join(missing_rows[-6:]))
assert "2026-11-02" in missing_rows, "2026-11-02 must still be absent"
print("      -> 2026-11-02 absent for a FOURTH consecutive week.  Durable.")
print("    rows present but carrying no cumulative case/death value : %s" % ", ".join(blank))
assert blank == ["2026-10-07", "2026-10-08"], blank
print("      -> 2026-10-07 / 2026-10-08 blank for an EIGHTH consecutive week.")
print("    the seven cohort days 23-29 Nov all carry BOTH metrics with no blank cell.")
for dd in COHORT_DAYS:
    assert num(dd.isoformat(), CASES_COL) is not None and num(dd.isoformat(), DEATHS_COL) is not None

# --- the series never revises ---------------------------------------------------------------
NO_REVISION = {"2026-10-30": (10414, 5058), "2026-10-31": (10467, 5103),
               "2026-11-07": (10920, 5323), "2026-11-14": (11376, 5568),
               "2026-11-20": (11762, 5775), "2026-11-22": (11886, 5832)}
for k, (c, dth) in NO_REVISION.items():
    assert num(k, CASES_COL) == c and num(k, DEATHS_COL) == dth, k
print()
print("  NO-REVISION ASSERTION (load-bearing for section 9): every value the 2026-11-24 run quoted is")
print("  byte-for-byte unchanged, INCLUDING its own anchor 2026-11-20 = 11 762 / 5 775 and the")
print("  pre-harmonisation 2026-10-30 = 5 058.  The published series is report-date cumulative and")
print("  NEVER revises, so occurrence-date backfill can only ever appear as an addition to a LATER")
print("  reporting week - it is invisible in this series BY CONSTRUCTION.")

# =================================================================================================
# 2.  THE COHORT WEEK AGAINST THREE INDEPENDENT AXES
# =================================================================================================

head("2.  THE COHORT WEEK, DAY BY DAY, AGAINST THREE INDEPENDENT AXES")

# day, sitrep, new cases, new deaths, community deaths, intra-CTE deaths,
# samples ANALYSED, samples RECEIVED, printed national positivity (%)
# sources: spread_summary.json entry 0 (SitReps N-193..199); npi_summary.json entry 5;
#          context_summary.json entries 29 / 265 / 276.
COHORT = [
    ("2026-11-23", "N-193", 69, 35, 22, 13, 505, 519, 13.6),
    ("2026-11-24", "N-194", 66, 37, 18, 19, 514, 535, 12.4),
    ("2026-11-25", "N-195", 68, 39, 25, 14, 369, 502, 13.5),
    ("2026-11-26", "N-196", 87, 35, 25, 10, 750, 800, 10.9),
    ("2026-11-27", "N-197", 78, 47, 32, 15, 566, 647, 12.1),
    ("2026-11-28", "N-198", 64, 31, 21, 10, 546, 548, 11.7),
    ("2026-11-29", "N-199", 48, 26, 14, 12, 419, 466, 11.4),
]
# the same table for epi week 47, from the 2026-11-24 run's sources plus SitReps N-191/192
EW47 = [
    ("2026-11-16", "N-186", 72, 39, 20, 19, 488, 488, 14.8),
    ("2026-11-17", "N-187", 109, 48, 34, 14, 668, 668, 16.3),
    ("2026-11-18", "N-188", 67, 37, 24, 13, 643, 643, 10.4),
    ("2026-11-19", "N-189", 43, 37, 22, 15, 753, 753, 5.7),
    ("2026-11-20", "N-190", 39, 23, 17, 6, 625, 625, 6.2),
    ("2026-11-21", "N-191", 59, 35, 23, 12, 752, 752, 7.8),
    ("2026-11-22", "N-192", 65, 22, 18, 4, 310, 310, 17.1),
]

print("  EPI WEEK 48 (the cohort), INSP SitReps N-193 .. N-199:")
print("  %-11s %-6s %6s %7s %10s %10s %9s %9s %8s" %
      ("day", "sitrep", "cases", "deaths", "community", "intra-CTE", "analysed", "received", "pos %"))
ax1 = ax2 = ax3c = ax3d = 0
for (ds, sr, nc, nd, com, cte, an, rec, pos) in COHORT:
    prev = (date.fromisoformat(ds) - timedelta(days=1)).isoformat()
    dC = num(ds, CASES_COL) - num(prev, CASES_COL)
    dD = num(ds, DEATHS_COL) - num(prev, DEATHS_COL)
    ax1 += (com + cte == nd)
    ax2 += (min(abs(100.0 * nc / rec - pos), abs(100.0 * nc / an - pos)) <= 0.35)
    ax3c += (dC == nc)
    ax3d += (dD == nd)
    print("  %-11s %-6s %6d %7d %10d %10d %9d %9d %8.1f   series dC %+4d  dD %+4d"
          % (ds, sr, nc, nd, com, cte, an, rec, pos, dC, dD))
print()
print("  AXIS 1  community + intra-CTE = the day's confirmed deaths : %d of 7 days" % ax1)
print("  AXIS 2  printed national positivity reconciles with the day's confirmations : %d of 7" % ax2)
print("  AXIS 3  series increment = narrative new count : cases %d of 7, deaths %d of 7" % (ax3c, ax3d))
assert ax1 == 7 and ax2 == 7 and ax3c == 7 and ax3d == 7
print("  -> ALL THREE AXES CLEAN ON 7 OF 7 DAYS.  The cleanest reconciliation of the run series;")
print("     the 2026-11-24 run's single -2 death discrepancy (16 Nov) does NOT recur.")
print()
print("  BUT the denominator convention of the printed positivity is NOT stable: on 23-28 Nov it is")
print("  samples RECEIVED, on 29 Nov samples ANALYSED.  That instability is itself a data-quality")
print("  finding and is priced in ADJ_CASES_PROVREPORT, not in q.")

W48_C = sum(r[2] for r in COHORT)
W48_D = sum(r[3] for r in COHORT)
W47_C = sum(r[2] for r in EW47)
W47_D = sum(r[3] for r in EW47)
assert W48_C == num("2026-11-29", CASES_COL) - num("2026-11-22", CASES_COL) == 480
assert W48_D == num("2026-11-29", DEATHS_COL) - num("2026-11-22", DEATHS_COL) == 250

# =================================================================================================
# 3.  TRUNCATION AND DELAY-SHAPE EVIDENCE, WITH ARITHMETIC
# =================================================================================================

head("3.  TRUNCATION AND DELAY-SHAPE EVIDENCE, WITH ARITHMETIC")

print("3.1  REPORT-DATE WEEKLY INCREMENTS  (full Sunday-ending weeks; the cohort week is complete)")
print("  %-14s %10s %10s" % ("week ending", "d cases", "d deaths"))
sun = date(2026, 10, 4)
weekly = []
while sun <= CURRENT_WEEK_ENDING:
    p = sun - timedelta(days=7)
    dc = num(sun.isoformat(), CASES_COL) - num(p.isoformat(), CASES_COL)
    dd = num(sun.isoformat(), DEATHS_COL) - num(p.isoformat(), DEATHS_COL)
    weekly.append((sun, dc, dd))
    print("  %-14s %10d %10d%s" % (sun, dc, dd, "   <- EW48, the cohort" if sun == CURRENT_WEEK_ENDING else ""))
    sun += timedelta(days=7)
W47_C_SER = num("2026-11-22", CASES_COL) - num("2026-11-15", CASES_COL)
W47_D_SER = num("2026-11-22", DEATHS_COL) - num("2026-11-15", DEATHS_COL)
assert (W47_C_SER, W47_D_SER) == (454, 239)
# the EW47 narrative sums 454 / 241; the series carries 454 / 239, the 2-death gap being the
# 16 Nov reconciliation discrepancy the 2026-11-24 run recorded.  GROWTH uses the SERIES.
G_CASES = W48_C / W47_C_SER
G_DEATHS = W48_D / W47_D_SER
print()
print("  EW48 / EW47 (series): cases %d/%d = %.4f (%+.2f %%)   deaths %d/%d = %.4f (%+.2f %%)"
      % (W48_C, W47_C_SER, G_CASES, 100 * (G_CASES - 1),
         W48_D, W47_D_SER, G_DEATHS, 100 * (G_DEATHS - 1)))
print("  The report-date series has TURNED UP: 458, 442, 454, 480 on cases over four weeks, the")
print("  highest weekly increment since 2026-10-25.  North Kivu is now the largest contributor")
print("  (255 of the week's 480 cases = 53.1 %), Ituri 185 (38.5 %) - a change of epicentre")
print("  composition that the delay blocks below have to carry (spread_summary entry 0).")
print()
print("  DYNAMICAL BIAS (Charniga et al. 2024, verbatim): 'During the increasing phase of an")
print("  epidemic, patients who were infected recently are overrepresented in the recent data,")
print("  leading to underestimation of delay intervals.  Conversely, when the epidemic is")
print("  decreasing ... overestimation.'  DYNBIAS_PER_PCT = 0.104 % of LENGTHENING per 1 % weekly")
print("  rise, capped at 1.2 %.")

DYNBIAS_PER_PCT = 0.104
DYNBIAS_CAP = 1.2


def dynbias(ratio):
    return max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * 100.0 * (ratio - 1.0)))


ADJ_CASES_DYNBIAS = dynbias(G_CASES)
ADJ_DEATHS_DYNBIAS = dynbias(G_DEATHS)
print("    cases  0.104 x (%+.2f) = %+.3f %%      deaths 0.104 x (%+.2f) = %+.3f %%"
      % (100 * (G_CASES - 1), ADJ_CASES_DYNBIAS, 100 * (G_DEATHS - 1), ADJ_DEATHS_DYNBIAS))

# --- 3.2 laboratory throughput ------------------------------------------------------------------
print()
print("3.2  LABORATORY THROUGHPUT - THE DIRECTION REVERSED  (npi_summary 5; context_summary 29/265/276)")
AN47 = sum(r[6] for r in EW47)
AN48 = sum(r[6] for r in COHORT)
RC48 = sum(r[7] for r in COHORT)
tpc47 = AN47 / W47_C
tpc48_an = AN48 / W48_C
tpc48_rc = RC48 / W48_C
print("  %-34s %9s %9s %12s %14s" % ("", "samples", "cases", "positivity", "tests/conf.case"))
print("  %-34s %9d %9d %11.2f %% %14.3f" % ("EW47 (16-22 Nov), analysed", AN47, W47_C,
                                            100.0 * W47_C / AN47, tpc47))
print("  %-34s %9d %9d %11.2f %% %14.3f" % ("EW48 (23-29 Nov), analysed", AN48, W48_C,
                                            100.0 * W48_C / AN48, tpc48_an))
print("  %-34s %9d %9d %11.2f %% %14.3f" % ("EW48 (23-29 Nov), RECEIVED", RC48, W48_C,
                                            100.0 * W48_C / RC48, tpc48_rc))
LAB_RAW_AN = 100.0 * (tpc48_an / tpc47 - 1.0)
LAB_RAW_RC = 100.0 * (tpc48_rc / tpc47 - 1.0)
print()
print("  tests per confirmed case %+.2f %% on analysed samples, %+.2f %% on RECEIVED samples;"
      % (LAB_RAW_AN, LAB_RAW_RC))
print("  positivity %+.2f pp (analysed) / %+.2f pp (received)."
      % (100.0 * W48_C / AN48 - 100.0 * W47_C / AN47, 100.0 * W48_C / RC48 - 100.0 * W47_C / AN47))
print("  FEWER tests per confirmed case + HIGHER positivity = the CONTRACTION signature, pointing to")
print("  a LONGER confirmation delay.  This REVERSES the expansion signature of EW45/46/47.")
print("  The conservative (received-based) signal %+.2f %% is the one carried, because the analysed"
      % LAB_RAW_RC)
print("  total is itself depressed by the backlog measured in 3.3 and would double-count it.")
LAB_SIGNAL = LAB_RAW_RC
LAB_TPC_CAP = 8.0
LAB_DIR_RUN = 1                      # direction changed this week -> the run length resets to 1
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (LAB_DIR_RUN - 1))
ADJ_CASES_LAB = -0.392 * max(-LAB_TPC_CAP, min(LAB_TPC_CAP, LAB_SIGNAL)) * LAB_WEIGHT
print("  direction history EW45 short, EW46 short, EW47 short, EW48 LONG -> run length %d ->"
      % LAB_DIR_RUN)
print("  LAB_WEIGHT = min(0.8, 0.5 + 0.1 x (run-1)) = %.2f.  LAB_TPC_CAP = %.1f %% kept (the sample"
      % (LAB_WEIGHT, LAB_TPC_CAP))
print("  totals still openly mix new, control re-sample and post-mortem specimens: 26 Nov Ituri 313")
print("  = 127 new + 113 control + 73 from deaths; 27 Nov North Kivu 336 = 217 + 38 + 78).")
print("  ADJ_CASES_LAB = -0.392 x min(|%.2f|, %.1f) x %.2f = %+.3f %%"
      % (LAB_SIGNAL, LAB_TPC_CAP, LAB_WEIGHT, ADJ_CASES_LAB))

# --- 3.3 pending samples --------------------------------------------------------------------
print()
print("3.3  PENDING SAMPLES - THE DIRECT RIGHT-TRUNCATION EVIDENCE, AND IT HAS REOPENED IN THE EPICENTRE")
ITURI_REC = [244, 211, 232, 313, 231, 225, 193]
ITURI_AN = [244, 211, 107, 313, 166, 225, 149]
pend_it = sum(ITURI_REC) - sum(ITURI_AN)
pend_nat = RC48 - AN48
print("  %-11s %12s %12s %10s" % ("day", "Ituri recvd", "Ituri analysd", "pending"))
for i, (ds, *_rest) in enumerate(COHORT):
    print("  %-11s %12d %12d %10d%s" % (ds, ITURI_REC[i], ITURI_AN[i], ITURI_REC[i] - ITURI_AN[i],
                                        "   <- THE ANCHOR DAY" if i == 6 else ""))
print("  Ituri week    %12d %12d %10d  = %.1f %% of received"
      % (sum(ITURI_REC), sum(ITURI_AN), pend_it, 100.0 * pend_it / sum(ITURI_REC)))
print("  national week %12d %12d %10d  = %.1f %% of received"
      % (RC48, AN48, pend_nat, 100.0 * pend_nat / RC48))
print()
print("  Against the 2026-11-24 anchor day (20 Nov): 'all 15 Ituri laboratories operational, 320")
print("  samples tested, NONE left in process' (context_summary 29).  Within five days Ituri had 125")
print("  of 232 samples untested (25 Nov), 65 of 231 under analysis (27 Nov) and 44 of 193 untested")
print("  ON THE ANCHOR DAY ITSELF (29 Nov).  Residual pools elsewhere: Bas-Uele 37 under analysis")
print("  (25 Nov) and 26 of 50 samples non-compliant (26 Nov, 52 %); Nord-Ubangi 21 under analysis")
print("  (26 Nov) and 9 still in transport (27 Nov); Haut-Uele only 3 of 13 laboratories operational")
print("  (23 %) on 21, 22, 25, 28 and 29 Nov; Tshopo's sample-transport circuit disrupted on 22-23")
print("  Nov by the unplanned withdrawal of the dedicated vehicle.")
ADJ_CASES_PENDING = +0.90
print("  ADJ_CASES_PENDING = %+.2f %% - the 2026-11-24 full unwind is RESTORED, and this time the"
      % ADJ_CASES_PENDING)
print("  pool sits in the epicentre and is open ON the anchor day rather than two days before it.")

ADJ_CASES_LABSECURITY = +0.35
print()
print("  NEW CHANNEL.  Insecurity now removes laboratory capacity directly: the Nizi laboratory was")
print("  disrupted on 24 Nov (14 of Ituri's 15 functional, 93 %) and the Nizi AND Lita laboratories")
print("  were suspended on 25 Nov (13 of 15, 86.7 %) for the precarious security situation, before")
print("  recovering to 15 of 15 on 28 Nov (context_summary 276).")
print("  ADJ_CASES_LABSECURITY = %+.2f %%" % ADJ_CASES_LABSECURITY)

# --- 3.4 front-end cascade -------------------------------------------------------------------
print()
print("3.4  THE FRONT-END CASCADE")
CFU47 = [81.6, 82.6, 79.2, 85.3, 81.2, 80.4, 75.7]
CFU48 = [77.6, 85.1, 82.1, 79.2, 77.6, 74.4, 77.8]
m47, m48 = sum(CFU47) / 7, sum(CFU48) / 7
CFU_DAMP = 0.70
ADJ_CASES_CFU = 0.40 * (m47 - m48) * CFU_DAMP
print("  contact follow-up, national % seen (context_summary 18), full week vs full week:")
print("    EW47 %s  mean %.3f %%" % (CFU47, m47))
print("    EW48 %s  mean %.3f %%" % (CFU48, m48))
print("    %+.3f pp, and FOUR consecutive daily declines 25-28 Nov to 74.4 %%, the lowest national"
      % (m48 - m47))
print("    figure of the second half of November, North Kivu stuck at 71.5-73.9 % throughout.")
BASE47, BASE48 = 33341.0, 38767.9
print("    The denominator ROSE: contacts under follow-up %.0f -> %.0f (%+.1f %%), so the fall in"
      % (BASE47, BASE48, 100 * (BASE48 / BASE47 - 1)))
print("    coverage is real and not a register collapse - CFU_DAMP stays %.2f." % CFU_DAMP)
print("    ADJ_CASES_CFU = 0.40 %%/pp x %.3f pp x %.2f = %+.3f %%" % (m47 - m48, CFU_DAMP, ADJ_CASES_CFU))
ADJ_CASES_CONTACTBASE = -0.20
print("    ADJ_CASES_CONTACTBASE = %+.2f %% - a wider register is a wider net.  Held small because"
      % ADJ_CASES_CONTACTBASE)
print("    the base swings +-25 % day to day (46 424 -> 35 472 -> 37 674 -> 45 944 -> 38 832;")
print("    context_summary 242), Ituri alone moving 27 955 -> 16 746 -> 17 027 -> 25 268 -> 16 447.")

T47 = (1713, 3384)
T48 = (1548, 3149)
sh47, sh48 = 100.0 * T47[0] / T47[1], 100.0 * T48[0] / T48[1]
ADJ_CASES_TRANSFER = -0.16 * (sh48 - sh47)
print()
print("  alert cascade (npi_summary 0): verification AND investigation 100 % on all SEVEN cohort")
print("  days - the front end is formally clean.  24-h isolation/transfer of investigated suspects:")
print("    EW47 %d/%d = %.2f %%   ->   EW48 %d/%d = %.2f %%   (%+.2f pp)"
      % (T47[0], T47[1], sh47, T48[0], T48[1], sh48, sh48 - sh47))
print("    ADJ_CASES_TRANSFER = -0.16 %%/pp x (%+.2f) = %+.3f %%" % (sh48 - sh47, ADJ_CASES_TRANSFER))

RING47 = (68, 103)
RING48 = (37, 48)
r47, r48 = 100.0 * RING47[0] / RING47[1], 100.0 * RING48[0] / RING48[1]
RING_DAMP = 0.50
ADJ_CASES_RING = -0.10 * (r48 - r47) * RING_DAMP
print()
print("  Ituri ring opening (context_summary 237), pooled over the days carrying ring counts:")
print("    EW47 %d/%d = %.1f %%  ->  EW48 %d/%d = %.1f %%  (%+.1f pp)"
      % (RING47 + (r47,) + RING48 + (r48, r48 - r47)))
print("    ADJ_CASES_RING = -0.10 %%/pp x (%+.1f) x %.2f = %+.3f %%  (only 2 of 7 cohort days carry"
      % (r48 - r47, RING_DAMP, ADJ_CASES_RING))
print("    an Ituri ring count, which is why the damping stays at 0.50)")
ADJ_CASES_NKRING = -0.10
print("  North Kivu rings (context_summary 388): rings opened 63.6 % -> 60.1 % but household")
print("  decontamination 29.3 % -> 39.7 % on a province now carrying 53 % of the week's cases.")
print("    ADJ_CASES_NKRING = %+.2f %% (net, the two components nearly cancel)" % ADJ_CASES_NKRING)

ISO47 = [1743, 1743, 1722, 2079, 2036, 2208, 2124]
ISO48 = [num(r[0], ISO_COL) for r in COHORT]
assert ISO48 == [1161, 1092, 1248, 1183, 1160, 1222, 1194], ISO48
i47, i48 = sum(ISO47) / 7.0, sum(ISO48) / 7.0
ISO_MOVE = 100.0 * (i48 / i47 - 1.0)
ISO_CAP, ISO_DAMP = 10.0, 0.60
UNWIND_FLOOR = 0.75
ADJ_CASES_ISOQUEUE = 0.09 * max(-ISO_CAP, min(ISO_CAP, ISO_MOVE)) * ISO_DAMP * UNWIND_FLOOR
print()
print("  unclassified-suspect queue (series column %s, a STOCK):" % ISO_COL)
print("    the +58.0 % rise the 2026-11-24 run priced has COLLAPSED back to the EW46 level.")
print("    EW47 %s" % ISO47)
print("    EW48 %s   mean %.1f -> %.1f  (%+.1f %%)" % (ISO48, i47, i48, ISO_MOVE))
print("    ADJ_CASES_ISOQUEUE = 0.09 x max(-%.0f, %.1f) x %.2f x UNWIND_FLOOR %.2f = %+.3f %%"
      % (ISO_CAP, ISO_MOVE, ISO_DAMP, UNWIND_FLOOR, ADJ_CASES_ISOQUEUE))
print("    UNWIND_FLOOR (NEW THIS RUN, see section 9): a pure reversal of a previous adjustment is")
print("    taken at 75 % in its first week.  The 2026-11-24 run unwound ADJ_CASES_PENDING IN FULL on")
print("    one clean day and was wrong within five days; one clean week is not a cleared pipeline.")

# --- 3.5 post-mortem ascertainment ---------------------------------------------------------------
print()
print("3.5  POST-MORTEM ASCERTAINMENT - THE GAP REOPENED WIDE  (context_summary 265, npi_summary 5)")
print("  North Kivu, positivity by specimen origin, inside the cohort week:")
print("    24 Nov  new 13 %   control re-samples 25 %   from deaths 28 %")
print("    25 Nov  new 14 %   control re-samples 32 %   from deaths 34 %   (111 / 25 / 56 samples)")
print("    26 Nov  new 14 %   control            45 %   from deaths 32 %")
print("    27 Nov  new 14.3 % control            44.7 % from deaths 32.1 % (217 / 38 / 78 samples)")
print("    29 Nov  new 13 %   re-samples         15 %   from deaths 24 %  (126 / 34 / 55 samples)")
print("  Against the 2026-11-24 anchor week's single reading (19 Nov: 2.7 % new vs 6.7 % from the")
print("  dead), the gap has reopened at a far higher level.  INSP's own words, repeated on four of")
print("  the seven cohort days: 'a large share of infections continues to be ascertained only at or")
print("  after death'.")
ADJ_CASES_PMASCERT = +0.45
print("  ADJ_CASES_PMASCERT = %+.2f %% - most of the +0.60 the 2026-11-17 run carried is restored."
      % ADJ_CASES_PMASCERT)
print()
print("  THIRD ROUTE TO w_od, NEW THIS RUN AND MEASURED INSIDE THE COHORT WEEK.  Reconciling the")
print("  specimen-origin positivities with the day's provincial confirmations:")
print("    25 Nov NK  111 x 14 % = 15.5 new-sample positives + 56 x 34 % = 19.0 post-mortem")
print("               = 34.5 against 36 confirmed cases in the province -> post-mortem share ~55 %")
print("    29 Nov NK  126 x 13 % = 16.4 + 55 x 24 % = 13.2 = 29.6 against 31 -> ~45 %")
print("    Ituri runs far lower (27 Nov: 2 of its 25 positives from deaths, ~8 %).")
print("  Weighting by the week's provincial case shares (NK 53.1 %, Ituri 38.5 %, others 8.3 %):")
print("    post-mortem-ascertained share ~ 0.531 x 0.50 + 0.385 x 0.08 + 0.083 x 0.20 = 0.31")
print("  -> an onset-dated / fast-channel weight w_od ~ 0.69, BELOW the 2026-11-24 band's lower edge.")
print("  The other two routes are unchanged and both stale: INSP's 27 July onset-curve coverage")
print("  2 567 / 3 360 = 76.4 % (context_summary 67) and the WHO week-43/44 cross-check 0.695-0.748.")
print("  w_od is therefore shifted DOWN 0.04 to U(0.66, 0.78), mid 0.72 - a compromise between the")
print("  only in-week route and the two stale ones.")

# --- 3.6 provincial reporting completeness --------------------------------------------------------
print()
print("3.6  PROVINCIAL REPORTING COMPLETENESS - A NAMED NATIONAL HOLE INSIDE THE COHORT WEEK")
print("  (context_summary 134, 194, 209, 435)")
print("  * 28 Nov: NORTH KIVU TRANSMITTED NO ALERT DATA AT ALL.  INSP's national alert table covers")
print("    six provinces only; the province that notified 26 of the day's 64 confirmed cases")
print("    contributed nothing to the day's alert, investigation and referral picture.  National")
print("    alerts fell to 2 380 and death alerts to 108.  It resumed on 29 Nov with 1 666 alerts.")
print("  * 27 and 28 Nov: the day's national sample total is explicitly 'only the laboratories that")
print("    transmitted their data'.")
print("  * Tshopo's point-of-entry completeness fell 100 % (25-27 Nov) to 56 % (29 Nov); South Kivu")
print("    sat at 56 % every day; Sud-Ubangi's contact indicators were 'not available' all week.")
print("  * 29 Nov, INSP, verbatim bottleneck: 'the poor network coverage in several remote areas")
print("    delays the transmission of surveillance data'.")
ADJ_CASES_PROVREPORT = +0.35
ADJ_CASES_NETWORK = +0.10
print("  ADJ_CASES_PROVREPORT = %+.2f %%   ADJ_CASES_NETWORK = %+.2f %%"
      % (ADJ_CASES_PROVREPORT, ADJ_CASES_NETWORK))

ADJ_CASES_SECURITY = +0.40
ADJ_CASES_STRIKES = +0.15
print()
print("3.7  SECURITY AND INDUSTRIAL ACTION  (context_summary 165, 349, 376, 420, 429, 433, 434, 371)")
print("  Avakubi (Nia-Nia) and Iga-Barriere (Nizi) non-functional through the anchor day; Butuhe")
print("  closed for more than two months; the PK12 Isiro point of control DESTROYED by striking")
print("  motorcyclists on 25-26 Nov; the Ngongolyo health centre (Beni) vandalised with an attempted")
print("  arson on 29 Nov; a response vehicle stoned in Haut-Uele on 29 Nov alongside refusals of")
print("  swabbing by families; ~4 000 people displaced by war arriving in Bunia from the Nizi health")
print("  zone on 28 Nov.  Strikes: Tchomia renewed 24 Nov, Tshopo health agents 21-22 Nov, a")
print("  Sud-Ubangi providers' strike 24 Nov, unpaid field bonuses named across several provinces on")
print("  29 Nov.  ADJ_CASES_SECURITY = %+.2f %%   ADJ_CASES_STRIKES = %+.2f %%"
      % (ADJ_CASES_SECURITY, ADJ_CASES_STRIKES))

# --- 3.8 deaths: community channel ---------------------------------------------------------------
print()
print("3.8  DEATHS, COMMUNITY CHANNEL  (context_summary 63, 70, 431; npi_summary 0)")
BUR47 = [75.4, 64.1, 80.7, 66.2, 67.8, 71.8, 76.3]
BUR48 = [61.4, 64.9, 69.0, 72.8]
b47, b48 = sum(BUR47) / len(BUR47), sum(BUR48) / len(BUR48)
BURIAL_DAMP = 0.50
ADJ_COM_BURIAL = -0.28 * (b48 - b47) * BURIAL_DAMP
print("  Ituri safe-burial completion: EW47 %s mean %.2f %%" % (BUR47, b47))
print("                               EW48 %s mean %.2f %%  (%+.2f pp)" % (BUR48, b48, b48 - b47))
print("  ADJ_COM_BURIAL = -0.28 %%/pp x (%+.2f) x %.2f = %+.3f %%" % (b48 - b47, BURIAL_DAMP, ADJ_COM_BURIAL))
ADJ_COM_SWABCOLLAPSE = +0.70
print()
print("  Ituri bodies swabbed per day: EW47 85, 69, 11, 10, 8, 51 (mean 39.0) -> EW48 42, 9, 17, 5")
print("  (mean 18.2), against death-alert volumes of 83, 74, 100, 81.  The collapse the 2026-11-24")
print("  run priced at +1.20 % has NOT reversed in the epicentre - it has deepened and persisted for")
print("  a second week.  But NORTH KIVU, now the larger contributor, RECOVERED: 92 burials with")
print("  swabbing (26 Nov), 79 of 89 bodies swabbed (27 Nov), and 56 / 78 / 55 post-mortem samples")
print("  analysed on 25 / 27 / 29 Nov at 24-34 % positivity.")
print("  ADJ_COM_SWABCOLLAPSE = %+.2f %% (cut from +1.20: Ituri-specific now, not national)"
      % ADJ_COM_SWABCOLLAPSE)
ADJ_COM_NK_RECOVERY = -0.45
ADJ_COM_ITURIPENDING = +0.30
ADJ_COM_BASUELE = +0.15
ADJ_COM_TSHOPO = -0.30
ADJ_COM_SECURITY = +0.10
print("  ADJ_COM_NK_RECOVERY   = %+.2f %%  the named EW47 leaks (Kalunguta, Musienene, Mutwanga," % ADJ_COM_NK_RECOVERY)
print("                                  Vuhovi) do not recur at that scale")
print("  ADJ_COM_ITURIPENDING  = %+.2f %%  on 26 Nov Ituri took 73 samples from deaths whose results" % ADJ_COM_ITURIPENDING)
print("                                  'remained to be specified' (context_summary 29), and 65 of")
print("                                  231 (27 Nov) and 44 of 193 (29 Nov) samples were pending")
print("  ADJ_COM_BASUELE       = %+.2f %%  INSP names 'weak upward reporting of community death" % ADJ_COM_BASUELE)
print("                                  alerts' in Bas-Uele and records NO safe burial at all on")
print("                                  26 and 27 Nov (context_summary 431)")
print("  ADJ_COM_TSHOPO        = %+.2f %%  Tshopo completed ALL 11 of its alerts on 27 Nov with four" % ADJ_COM_TSHOPO)
print("                                  swabs, and 66 % completion on 25 Nov - a further unwind")
print("  ADJ_COM_SECURITY      = %+.2f %%  Haut-Uele: response vehicle stoned, refusals of swabbing" % ADJ_COM_SECURITY)
DALERT48 = [160, 165, 160, 177, 207, 108, 56]
ADJ_COM_DEATHALERTS = +0.55
print()
print("  DEATH ALERTS IN THE NATIONAL CASCADE, the week's dominant truncation signal (npi_summary 0):")
print("    EW47  125, 163, 128, 194, 142, 207      mean %.1f" % (sum([125, 163, 128, 194, 142, 207]) / 6.0))
print("    EW48  %s   mean %.1f" % (DALERT48, sum(DALERT48) / 7.0))
print("    The first five cohort days average %.1f; the last two are %d and %d - 62 %% and 32 %% of"
      % (sum(DALERT48[:5]) / 5.0, DALERT48[5], DALERT48[6]))
print("    that level, with North Kivu absent altogether on 28 Nov.  A death that is not yet an")
print("    alert cannot be a confirmed death, so the two days at the observation edge are the")
print("    cohort's most incomplete by construction.")
print("    ADJ_COM_DEATHALERTS = %+.2f %%" % ADJ_COM_DEATHALERTS)

COM47 = sum(r[4] for r in EW47)
COM48 = sum(r[4] for r in COHORT)
w47c, w48c = COM47 / W47_D, COM48 / W48_D
W_COM_SHIFT = w48c - w47c
print()
print("  community share of confirmed deaths, full week vs full week: %d/%d = %.1f %% -> %d/%d = %.1f %%"
      % (COM47, W47_D, 100 * w47c, COM48, W48_D, 100 * w48c))
print("  (%+.1f pp) -> w_com shifted bodily %+.3f" % (100 * W_COM_SHIFT, W_COM_SHIFT))

# --- 3.9 deaths: intra-CTE channel -----------------------------------------------------------------
print()
print("3.9  DEATHS, INTRA-CTE CHANNEL  (context_summary 62, 134, 277, 371, 406)")
ADJ_CTE_OCCUPANCY = -0.25
ADJ_CTE_CENSUS = 0.12 * max(-ISO_CAP, min(ISO_CAP, ISO_MOVE)) * ISO_DAMP * UNWIND_FLOOR
ADJ_CTE_RECONCILE = +0.30
ADJ_CTE_NORDUBANGI = +0.20
ADJ_CTE_STRIKE = +0.15
ADJ_CTE_STOCKOUT = +0.10
print("  ADJ_CTE_OCCUPANCY  = %+.2f %%  pressure EASED: Ituri 34-36 %% (25-29 Nov) against 37-39 %%" % ADJ_CTE_OCCUPANCY)
print("                               (16-20 Nov); North Kivu 73 % on 21 Nov against 82.7-83.2 %")
print("                               on 19-20 Nov.  INSP's 'saturation of the suspect beds has")
print("                               returned' is not repeated.")
print("  ADJ_CTE_CENSUS     = %+.3f %%  the isolation stock fell %.1f %%, capped at %.0f %% and damped"
      % (ADJ_CTE_CENSUS, ISO_MOVE, ISO_CAP))
print("                               %.2f, then taken at UNWIND_FLOOR %.2f" % (ISO_DAMP, UNWIND_FLOOR))
print("  ADJ_CTE_RECONCILE  = %+.2f %%  North Kivu's case-management figures do not reconcile on" % ADJ_CTE_RECONCILE)
print("                               25 Nov (161 admissions against 839 'exits', a cumulative")
print("                               recovery total mixed into a daily flow) and its case-management")
print("                               completeness was 79 % on 24 Nov (context_summary 134)")
print("  ADJ_CTE_NORDUBANGI = %+.2f %%  all 32 suspect beds occupied on 28 Nov (100 %%) and Wapinda at" % ADJ_CTE_NORDUBANGI)
print("                               107.7 % on 29 Nov - over capacity again at the observation edge")
print("  ADJ_CTE_STRIKE     = %+.2f %%  Tchomia renewed 24 Nov, Tshopo health agents 21-22 Nov," % ADJ_CTE_STRIKE)
print("                               Sud-Ubangi providers 24 Nov")
print("  ADJ_CTE_STOCKOUT   = %+.2f %%  nutrient gaps named at Haut-Uele (Rungu, Wamba, Pawa) and no" % ADJ_CTE_STOCKOUT)
print("                               specific nutritional care for any of Bas-Uele's 44-51 isolated")
print("                               suspects (27-28 Nov)")

# --- 3.10 batch channel ------------------------------------------------------------------------
print()
print("3.10  THE BATCH CHANNEL: THE RUNNING-MEDIAN BOUND  (Tariq et al. 2025, Nowcast-It)")


def rm_bound(lead_in, vals):
    hist = list(lead_in)
    exc = []
    for v in vals:
        med = sorted(hist[-3:])[1]
        exc.append(max(0, v - med))
        hist.append(v)
    return exc


exc_c = rm_bound([39, 59, 65], [r[2] for r in COHORT])
exc_d = rm_bound([23, 35, 22], [r[3] for r in COHORT])
print("  cases  EW48 %s  excesses %s  bound %d/%d = %.3f"
      % ([r[2] for r in COHORT], exc_c, sum(exc_c), W48_C, sum(exc_c) / W48_C))
print("  deaths EW48 %s  excesses %s  bound %d/%d = %.3f"
      % ([r[3] for r in COHORT], exc_d, sum(exc_d), W48_D, sum(exc_d) / W48_D))
print("  The case bound has MORE THAN HALVED (0.185 -> %.3f): the within-week shape is the smoothest"
      % (sum(exc_c) / W48_C))
print("  of the run series (69, 66, 68, 87, 78, 64, 48, no spike above +28 % on the running median).")
print("  The death bound is near-flat (0.121 -> %.3f).  Both are UPPER bounds.  Taken with the clean"
      % (sum(exc_d) / W48_D))
print("  three-axis reconciliation, this is why q is barely moved this week; the lengthening comes")
print("  from the ROUTINE channel, not from new lumpy mass.  As every week since July, the rule")
print("  remains blind to the real death batch, because the +314 was withdrawn before it settled.")

# --- 3.11 harmonisation ----------------------------------------------------------------------
print()
print("3.11  THE 29 OCTOBER ITURI HARMONISATION - 31 DAYS PARKED, CONFIRMED A FIFTH TIME")
assert 5026 + 32 + 314 == 5372 and 5026 + 32 + 45 == 5103
print("    5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372   <- printed, then withdrawn")
print("    5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103   <- the chain the series carries")
chain = []
dd = date(2026, 11, 22)
while dd < ANCHOR_DATE:
    nxt = dd + timedelta(days=1)
    chain.append("%s:%+d" % (nxt.strftime("%d%b"), num(nxt.isoformat(), DEATHS_COL) - num(dd.isoformat(), DEATHS_COL)))
    dd = nxt
print("  cohort-week death chain: %s" % "  ".join(chain))
print("  Smooth, 26-47 a day, NO STEP anywhere, with the national CFR printed 49.1-49.2 % on every")
print("  cohort day.  The +314 has not re-entered in 31 days; it is 5.2 % of the national cumulative")
DAYS_SINCE_HARM = (ANCHOR_DATE - date(2026, 10, 29)).days
OVERDUE = (ANCHOR_DATE - date(2026, 7, 22)).days
print("  confirmed deaths.  Overdue counter 22 Jul -> %s = %d days; the one harmonisation actually"
      % (ANCHOR_DATE, OVERDUE))
print("  observed to arrive took 99 days.  days since 29 Oct = %d." % DAYS_SINCE_HARM)
print("  The sibling stall (493 Ituri deaths 'to be allocated') was NOT re-confirmed inside the")
print("  cohort week - context_summary 67 still ends on 20 Nov.  No new information, so q_deaths")
print("  takes only a FIFTH decaying raise (+8.0, +5.5, +2.5, +1.0 -> +0.5 %) rather than more.")

# --- 3.12 what cannot be assessed ---------------------------------------------------------------
print()
print("3.12  WHAT THE PERMITTED EVIDENCE DOES NOT LET ME ASSESS")
for s in [
    "No reporting triangle and no onset-date curve BY DELAY is published for this outbreak, so the",
    "  delay PMF is still SPECIFIED parametrically, not estimated from data.",
    "No NEW WHO onset-to-report measurement: there is no week-47 WHO external situation report in the",
    "  repository, so the anchor (median 5 d, p90 14 d) is now 14 days old and was computed on data",
    "  to 15 Nov - i.e. BEFORE every pipeline change measured above.  Its staleness is the single",
    "  largest unpriced risk of this run.",
    "No death-to-report delay is published for either death channel, so the death block keeps the",
    "  structure and level of previous runs and moves only week on week.",
    "No turnaround-time series: WHO still names turnaround-time monitoring as a network gap, so 3.2",
    "  is a proxy and the cap is a cap, not a correction.",
    "The sample totals cannot be decomposed into new / control / post-mortem on most days, and the",
    "  printed positivity switches denominator between received and analysed within the same week.",
    "Whether the Ituri pending pool of 25-29 Nov is a backlog or a transport artefact is not",
    "  determinable: INSP reports counts, not reasons.",
    "The w_od composition rests on one stale coverage figure (27 July), one cross-check that assumes",
    "  the report-week increment approximates onset-week incidence, and one new in-week route built",
    "  by reconciling positivities with provincial confirmations - which does not reconcile exactly",
    "  on 27 Nov (56 implied against 43 confirmed in North Kivu).",
    "Whether the +314 ever re-enters is unknown 31 days on.  If it never does, that mass is",
    "  never-reported (the other task) and q_deaths is too high.",
    "Strike, security, supply and payment-arrears effects cannot be separated from one another.",
    "Never-reported is OUT OF SCOPE here, and EW48 supplies fresh examples: 26 of Bas-Uele's 50",
    "  samples non-compliant, bodies buried without a swab in Ituri, a province with no community",
    "  death alerts reaching the system at all.",
    "No public coherence check was fetched: the run parameters forbid taking any current-outbreak",
    "  figure from the web, so ECDC and WHO figure pages were deliberately not consulted.",
]:
    print("  * " + s if not s.startswith("  ") else "   " + s)

# =================================================================================================
# 4.  PRIORS
# =================================================================================================

head("4.  PRIORS  (uniform over the stated range, drawn once per replicate)")

NET_CASES = (ADJ_CASES_LAB + ADJ_CASES_PENDING + ADJ_CASES_LABSECURITY + ADJ_CASES_CFU +
             ADJ_CASES_CONTACTBASE + ADJ_CASES_TRANSFER + ADJ_CASES_RING + ADJ_CASES_NKRING +
             ADJ_CASES_ISOQUEUE + ADJ_CASES_PMASCERT + ADJ_CASES_PROVREPORT + ADJ_CASES_NETWORK +
             ADJ_CASES_SECURITY + ADJ_CASES_STRIKES + ADJ_CASES_DYNBIAS)
NET_COM = (ADJ_COM_SWABCOLLAPSE + ADJ_COM_DEATHALERTS + ADJ_COM_BURIAL + ADJ_COM_ITURIPENDING +
           ADJ_COM_BASUELE + ADJ_COM_SECURITY + ADJ_COM_NK_RECOVERY + ADJ_COM_TSHOPO +
           ADJ_DEATHS_DYNBIAS)
NET_CTE = (ADJ_CTE_OCCUPANCY + ADJ_CTE_CENSUS + ADJ_CTE_RECONCILE + ADJ_CTE_NORDUBANGI +
           ADJ_CTE_STRIKE + ADJ_CTE_STOCKOUT + ADJ_DEATHS_DYNBIAS)

CASE_ADJ = [("ADJ_CASES_LAB", ADJ_CASES_LAB), ("ADJ_CASES_PENDING", ADJ_CASES_PENDING),
            ("ADJ_CASES_DYNBIAS", ADJ_CASES_DYNBIAS), ("ADJ_CASES_CFU", ADJ_CASES_CFU),
            ("ADJ_CASES_PMASCERT", ADJ_CASES_PMASCERT), ("ADJ_CASES_SECURITY", ADJ_CASES_SECURITY),
            ("ADJ_CASES_LABSECURITY", ADJ_CASES_LABSECURITY),
            ("ADJ_CASES_PROVREPORT", ADJ_CASES_PROVREPORT),
            ("ADJ_CASES_TRANSFER", ADJ_CASES_TRANSFER), ("ADJ_CASES_STRIKES", ADJ_CASES_STRIKES),
            ("ADJ_CASES_NETWORK", ADJ_CASES_NETWORK), ("ADJ_CASES_RING", ADJ_CASES_RING),
            ("ADJ_CASES_ISOQUEUE", ADJ_CASES_ISOQUEUE),
            ("ADJ_CASES_CONTACTBASE", ADJ_CASES_CONTACTBASE), ("ADJ_CASES_NKRING", ADJ_CASES_NKRING)]
print("  DRC CASES, net %+.3f %%  (fifteen channels, eleven lengthening, four shortening)" % NET_CASES)
for n, v in CASE_ADJ:
    print("    %-26s %+8.3f %%" % (n, v))
print()
COM_ADJ = [("ADJ_COM_SWABCOLLAPSE", ADJ_COM_SWABCOLLAPSE), ("ADJ_COM_DEATHALERTS", ADJ_COM_DEATHALERTS),
           ("ADJ_COM_BURIAL", ADJ_COM_BURIAL), ("ADJ_COM_DYNBIAS", ADJ_DEATHS_DYNBIAS),
           ("ADJ_COM_ITURIPENDING", ADJ_COM_ITURIPENDING), ("ADJ_COM_BASUELE", ADJ_COM_BASUELE),
           ("ADJ_COM_SECURITY", ADJ_COM_SECURITY), ("ADJ_COM_NK_RECOVERY", ADJ_COM_NK_RECOVERY),
           ("ADJ_COM_TSHOPO", ADJ_COM_TSHOPO)]
print("  DRC DEATHS, COMMUNITY, net %+.3f %%" % NET_COM)
for n, v in COM_ADJ:
    print("    %-26s %+8.3f %%" % (n, v))
print()
CTE_ADJ = [("ADJ_CTE_DYNBIAS", ADJ_DEATHS_DYNBIAS), ("ADJ_CTE_RECONCILE", ADJ_CTE_RECONCILE),
           ("ADJ_CTE_NORDUBANGI", ADJ_CTE_NORDUBANGI), ("ADJ_CTE_STRIKE", ADJ_CTE_STRIKE),
           ("ADJ_CTE_STOCKOUT", ADJ_CTE_STOCKOUT), ("ADJ_CTE_OCCUPANCY", ADJ_CTE_OCCUPANCY),
           ("ADJ_CTE_CENSUS", ADJ_CTE_CENSUS)]
print("  DRC DEATHS, INTRA-CTE, net %+.3f %%" % NET_CTE)
for n, v in CTE_ADJ:
    print("    %-26s %+8.3f %%" % (n, v))

WHO_MED, WHO_P90 = 5.0, 14.0
WHO_SIGMA = math.log(WHO_P90 / WHO_MED) / 1.2815515655446004
print()
print("  THE WHO ANCHOR (context_summary 405, WHO external situation report 27, data as of 15 Nov):")
print("  onset-to-report median %.1f d, 90th percentile %.1f d -> lognormal sigma = ln(%.0f/%.0f)/1.2816"
      % (WHO_MED, WHO_P90, WHO_P90, WHO_MED))
print("  = %.4f, implied mean %.2f d.  UNCHANGED this run: no WHO week-47 report is in the repository."
      % (WHO_SIGMA, WHO_MED * math.exp(WHO_SIGMA ** 2 / 2)))

SC = 1.0 + NET_CASES / 100.0
SD_COM = 1.0 + NET_COM / 100.0
SD_CTE = 1.0 + NET_CTE / 100.0

OD_M_BASE = (WHO_MED * 0.88, WHO_MED * 1.32)
PM_M_BASE = (12.0, 17.0)
COM_M_BASE = (9.046, 14.077)
CTE_M_BASE = (6.782, 9.610)

OD_M = (OD_M_BASE[0] * SC, OD_M_BASE[1] * SC)
PM_M = (PM_M_BASE[0] * SC, PM_M_BASE[1] * SC)
COM_M = (COM_M_BASE[0] * SD_COM, COM_M_BASE[1] * SD_COM)
CTE_M = (CTE_M_BASE[0] * SD_CTE, CTE_M_BASE[1] * SD_CTE)

OD_S = (0.70, 1.00)
PM_S = (0.60, 0.95)
COM_S = (0.96, 1.50)
CTE_S = (0.56, 1.00)

W_OD = (0.66, 0.78)
W_COM_PREV = (0.563, 0.673)
W_COM = (W_COM_PREV[0] + W_COM_SHIFT, W_COM_PREV[1] + W_COM_SHIFT)

CASES_Q_PREV = (0.0447, 0.1492)
DEATHS_Q_PREV = (0.0777, 0.2226)
Q_CASES_RAISE, Q_DEATHS_RAISE = 0.005, 0.005
CASES_Q = (CASES_Q_PREV[0] * (1 + Q_CASES_RAISE), CASES_Q_PREV[1] * (1 + Q_CASES_RAISE))
DEATHS_Q = (DEATHS_Q_PREV[0] * (1 + Q_DEATHS_RAISE), DEATHS_Q_PREV[1] * (1 + Q_DEATHS_RAISE))

A_H = 6
B_H = (56, OVERDUE)

print()
print("  %-28s %-26s %-16s %-24s %s" % ("block", "m (days)", "s", "q", "mixture weight"))
print("  %-28s U(%.3f, %.3f) mid %.2f  U(%.2f, %.2f)   U(%.4f, %.4f)   w_od  U(%.2f, %.2f)"
      % ("DRC cases - onset-dated", OD_M[0], OD_M[1], sum(OD_M) / 2, OD_S[0], OD_S[1],
         CASES_Q[0], CASES_Q[1], W_OD[0], W_OD[1]))
print("  %-28s U(%.3f, %.3f) mid %.2f U(%.2f, %.2f)   (same)              1 - w_od"
      % ("DRC cases - post-mortem", PM_M[0], PM_M[1], sum(PM_M) / 2, PM_S[0], PM_S[1]))
print("  %-28s U(%.3f, %.3f) mid %.2f U(%.2f, %.2f)   U(%.4f, %.4f)   w_com U(%.3f, %.3f)"
      % ("DRC deaths - community", COM_M[0], COM_M[1], sum(COM_M) / 2, COM_S[0], COM_S[1],
         DEATHS_Q[0], DEATHS_Q[1], W_COM[0], W_COM[1]))
print("  %-28s U(%.3f, %.3f) mid %.2f  U(%.2f, %.2f)   (same)              1 - w_com"
      % ("DRC deaths - intra-CTE", CTE_M[0], CTE_M[1], sum(CTE_M) / 2, CTE_S[0], CTE_S[1]))
print("  a_h = %d days throughout;  b_h = U(%d, %d), re-anchored on the overdue interval 22 Jul -> %s."
      % (A_H, B_H[0], B_H[1], ANCHOR_DATE))
print()
print("  s_com widened to U(%.2f, %.2f) (+0.02): the community channel is now sharply BIMODAL across"
      % COM_S)
print("  provinces - North Kivu swabbing 79 of 89 bodies while Ituri swabs 5 of 81 and Bas-Uele")
print("  records no community death alert at all.  CDC, Behind the Model (web ref 14, verbatim):")
print("  'delay distributions and their associated uncertainty vary between health facilities,")
print("  counties, or states' - dispersion the median cannot carry.")
print("  s_od, s_pm, s_cte unchanged: the smoothest within-week case shape of the series (3.10)")
print("  argues for narrowing, the reopened and province-specific pending pool (3.3) for widening.")

# =================================================================================================
# 5.  MONTE CARLO
# =================================================================================================

head("5.  MONTE CARLO  (%d replicates, seed %d; identities asserted on EVERY draw)" % (N_DRAWS, SEED))

print("""  Delay model for one cohort member with occurrence day j (0 = Mon 23 Nov .. 6 = Sun 29 Nov,
  uniform within the week):

      with prob q        -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h)
      with prob (1-q)    -> routine pipeline,
         cases  : w_od  * Lognormal(m_od,  s_od)   + (1-w_od)  * Lognormal(m_pm,  s_pm)
         deaths : w_com * Lognormal(m_com, s_com)  + (1-w_com) * Lognormal(m_cte, s_cte)

  Present in EW48's own report iff j + D <= 6; present by the end of horizon week +k iff
  j + D <= 6 + 7k.  Hence INSIDE EVERY DRAW

      u0  = 1 - P(j+D <= 6)
      l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
      s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)

  so u0 = sum_k l_k + s_4 and s_k = u0 - sum_{j<=k} l_j hold EXACTLY, and because
  s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise they also hold AT EVERY QUANTILE LEVEL.
  Each probability is evaluated analytically, P(j+D <= T) = (1/7) sum_j F_D(T-j), so the only
  Monte Carlo noise is over PARAMETERS.""")

SQRT2 = math.sqrt(2.0)


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / SQRT2))


def lnorm_cdf(x, med, sig):
    if x <= 0.0:
        return 0.0
    return norm_cdf((math.log(x) - math.log(med)) / sig)


def unif_cdf(x, a, b):
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return (x - a) / (b - a)


def p_reported_by(T, comps, q, a_h, b_h):
    tot = 0.0
    for j in range(7):
        x = T - j
        routine = 0.0
        for wgt, med, sig in comps:
            routine += wgt * lnorm_cdf(x, med, sig)
        tot += q * unif_cdf(x, a_h, b_h) + (1.0 - q) * routine
    return tot / 7.0


def draw_profile(rng, metric, over=None):
    o = over or {}
    bh = rng.uniform(*o.get("B_H", B_H))
    if metric == "cases":
        q = rng.uniform(*o.get("CASES_Q", CASES_Q))
        single = o.get("SINGLE_LOGNORMAL")
        if single:
            comps = [(1.0, rng.uniform(*single[0]), rng.uniform(*single[1]))]
        else:
            w = rng.uniform(*o.get("W_OD", W_OD))
            comps = [(w, rng.uniform(*o.get("OD_M", OD_M)), rng.uniform(*o.get("OD_S", OD_S))),
                     (1.0 - w, rng.uniform(*o.get("PM_M", PM_M)), rng.uniform(*o.get("PM_S", PM_S)))]
    else:
        q = rng.uniform(*o.get("DEATHS_Q", DEATHS_Q))
        w = rng.uniform(*o.get("W_COM", W_COM))
        comps = [(w, rng.uniform(*o.get("COM_M", COM_M)), rng.uniform(*o.get("COM_S", COM_S))),
                 (1.0 - w, rng.uniform(*o.get("CTE_M", CTE_M)), rng.uniform(*o.get("CTE_S", CTE_S)))]
    P = [p_reported_by(6 + 7 * k, comps, q, A_H, bh) for k in range(5)]
    u0 = 1.0 - P[0]
    lk = [P[k] - P[k - 1] for k in range(1, 5)]
    sk = [1.0 - P[k] for k in range(1, 5)]
    return u0, lk, sk, comps, q, bh


def run_mc(n, seed, metric, over=None):
    rng = random.Random(seed)
    U0, L, S = [], [[] for _ in range(4)], [[] for _ in range(4)]
    mean_routine = mean_mix = 0.0
    for _ in range(n):
        u0, lk, sk, comps, q, bh = draw_profile(rng, metric, over)
        assert abs(u0 - (sum(lk) + sk[3])) < 1e-12
        for k in range(4):
            assert abs(sk[k] - (u0 - sum(lk[:k + 1]))) < 1e-12
        assert sk[3] <= sk[2] <= sk[1] <= sk[0] <= u0 + 1e-15
        assert 0.0 <= u0 <= 1.0 and all(0.0 <= v <= 1.0 for v in lk + sk)
        U0.append(u0)
        for k in range(4):
            L[k].append(lk[k])
            S[k].append(sk[k])
        rt = sum(w * m * math.exp(s * s / 2.0) for w, m, s in comps)
        mean_routine += rt
        mean_mix += q * (A_H + bh) / 2.0 + (1.0 - q) * rt
    return U0, L, S, mean_routine / n, mean_mix / n


def quantiles(xs, levels=QLEVELS):
    ys = sorted(xs)
    n = len(ys)
    out = []
    for p in levels:
        idx = p * (n - 1)
        lo = int(math.floor(idx))
        hi = min(lo + 1, n - 1)
        out.append(ys[lo] + (idx - lo) * (ys[hi] - ys[lo]))
    return out


RESULTS = {}
for mi, metric in enumerate(["cases", "deaths"]):
    U0, L, S, mr, mm = run_mc(N_DRAWS, SEED + mi, metric)
    RESULTS[metric] = dict(U0=U0, L=L, S=S, mean_routine=mr, mean_mix=mm)
    print("  %-7s routine mean delay %6.2f d   full mixture mean %6.2f d   raw MC median u0 %.4f  s4 %.4f"
          % (metric, mr, mm, quantiles(U0)[9], quantiles(S[3])[9]))

od_mean = sum(OD_M) / 2 * math.exp((sum(OD_S) / 2) ** 2 / 2)
pm_mean = sum(PM_M) / 2 * math.exp((sum(PM_S) / 2) ** 2 / 2)
print()
print("  LEVEL CHECK AGAINST THE BENCHMARKS")
print("  (a) WHO, THIS outbreak, data to 15 Nov: onset-to-report median 5 d, p90 14 d, implied mean")
print("      %.2f d.  That measures the ONSET-DATED channel, whose modelled mean here is %.2f d,"
      % (WHO_MED * math.exp(WHO_SIGMA ** 2 / 2), od_mean))
print("      %+.0f %% - the right-truncation and definitional allowance, now carrying 14 days of"
      % (100 * (od_mean / (WHO_MED * math.exp(WHO_SIGMA ** 2 / 2)) - 1)))
print("      measured pipeline deterioration on top.  Park et al. put the truncation understatement")
print("      at 'up to 50 %%' for a FAST-GROWING epidemic; this one grew %+.1f %% week on week, so the"
      % (100 * (G_CASES - 1)))
print("      allowance belongs in the lower-middle of that range, which is where it sits.")
print("  (b) epiforecasts.io BVD outbreak-size analysis (data to 6 Sep 2026, last updated 9 Sep;")
print("      RE-FETCHED 2026-12-01 and UNCHANGED): onset-to-report Gamma implied mean ~4 d,")
print("      onset-to-death (two convolved Gammas) implied mean ~13 d, onset-to-NOTIFICATION implied")
print("      mean ~20 d which that analysis deliberately does not use.  The modelled post-mortem")
print("      channel's mean is %.2f d - the onset-to-death anchor plus a swab-and-result lag - and"
      % pm_mean)
print("      still sits below the notification anchor, as it should.")
print("  (c) Chowell et al., North Kivu 2018-19: mean reporting delay 11.6 d (95 % CI 11.3-11.9).")
print("      The comparable quantity is the case ROUTINE mean, here %.2f d (%+.1f %%), against 10.55 d"
      % (RESULTS["cases"]["mean_routine"], 100 * (RESULTS["cases"]["mean_routine"] / 11.6 - 1)))
print("      last week.  The rise back towards the external analogue is driven by measured evidence,")
print("      not by a change of anchor: the WHO measurement still governs the onset-dated channel.")
print("  (d) The excess of the full mixture mean (%.2f d) over all of these is the lumpy channel,"
      % RESULTS["cases"]["mean_mix"])
print("      pinned to a route observed to run 99 days and now %d days unsettled on its second"
      % DAYS_SINCE_HARM)
print("      instance.")

# =================================================================================================
# 6.  PUBLISHED QUANTILES
# =================================================================================================

head("6.  PUBLISHED QUANTILES")


def r3(x):
    return round(x + 1e-12, 3)


PUB = {}
for metric in ["cases", "deaths"]:
    R = RESULTS[metric]
    qu0 = quantiles(R["U0"])
    qlk = [quantiles(R["L"][k]) for k in range(4)]
    qsk = [quantiles(R["S"][k]) for k in range(4)]
    u0_med = r3(qu0[9])
    lk_med = [r3(q[9]) for q in qlk]
    tgt, run = [], u0_med
    for k in range(4):
        run = r3(run - lk_med[k])
        tgt.append(run)
    shifts = [tgt[k] - qsk[k][9] for k in range(4)]
    print("  %s: median-coherence shifts on still_unreported +1..+4 = %s"
          % (metric, ", ".join("%+.4f" % s for s in shifts)))
    print("           raw MC medians %s -> published %s"
          % (", ".join("%.4f" % qsk[k][9] for k in range(4)), ", ".join("%.3f" % t for t in tgt)))
    qsk = [[min(1.0, max(0.0, v + shifts[k])) for v in qsk[k]] for k in range(4)]
    rows = {("unreported_this_week", 0): [r3(v) for v in qu0]}
    for k in range(4):
        rows[("late_report_fraction", k + 1)] = [r3(v) for v in qlk[k]]
        rows[("still_unreported_fraction", k + 1)] = [r3(v) for v in qsk[k]]
    for i in range(len(QLEVELS)):
        cap = rows[("unreported_this_week", 0)][i]
        for k in range(1, 5):
            key = ("still_unreported_fraction", k)
            rows[key][i] = min(rows[key][i], cap)
            cap = rows[key][i]
    for key in rows:
        for i in range(1, len(QLEVELS)):
            if rows[key][i] < rows[key][i - 1]:
                rows[key][i] = rows[key][i - 1]
    PUB[metric] = rows

for metric in ["cases", "deaths"]:
    rows = PUB[metric]
    u0 = rows[("unreported_this_week", 0)]
    print()
    print("  %-6s unreported_this_week  median %.3f   (90%% PI %.3f - %.3f)"
          % (metric, u0[9], u0[0], u0[18]))
    print("         late  +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f"
          % tuple(rows[("late_report_fraction", k)][9] for k in range(1, 5)))
    print("         still +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f   (+4 90%% PI %.3f - %.3f)"
          % (tuple(rows[("still_unreported_fraction", k)][9] for k in range(1, 5)) +
             (rows[("still_unreported_fraction", 4)][0], rows[("still_unreported_fraction", 4)][18])))
    chk = sum(rows[("late_report_fraction", k)][9] for k in range(1, 5)) + \
        rows[("still_unreported_fraction", 4)][9]
    assert abs(chk - u0[9]) < 1e-9
    print("         identity on published medians: sum(l_k) + s4 = %.3f  vs u0 %.3f" % (chk, u0[9]))
    print("         of the MISSING mass, %.0f %% arrives in week +1 and %.0f %% within four weeks."
          % (100 * rows[("late_report_fraction", 1)][9] / u0[9],
             100 * sum(rows[("late_report_fraction", k)][9] for k in range(1, 5)) / u0[9]))

# =================================================================================================
# 7.  SENSITIVITY
# =================================================================================================

head("7.  SENSITIVITY  (median u0 / s4, one block at a time, paired %d-draw stream)" % SENS_N)

PREV = dict(OD_M=(4.308, 6.462), OD_S=(0.70, 1.00), PM_M=(11.748, 16.644), PM_S=(0.60, 0.95),
            W_OD=(0.70, 0.82), CASES_Q=CASES_Q_PREV, B_H=(56, 123),
            COM_M=(9.091, 14.147), COM_S=(0.96, 1.48), CTE_M=(6.904, 9.783), CTE_S=(0.56, 1.00),
            W_COM=W_COM_PREV, DEATHS_Q=DEATHS_Q_PREV)


def sens(metric, **over):
    U0, L, S, _, _ = run_mc(SENS_N, SEED + (0 if metric == "cases" else 1), metric, over)
    return quantiles(U0)[9], quantiles(S[3])[9]


def grid(metric, rows):
    b_u0, b_s4 = sens(metric)
    print("  %-56s %9.3f %9.3f" % ("baseline (DRC %s)" % metric, b_u0, b_s4))
    for label, kw in rows:
        u, s = sens(metric, **kw)
        print("  %-56s %9.3f %9.3f   (%+.3f / %+.3f)" % (label, u, s, u - b_u0, s - b_s4))
    return b_u0, b_s4


print("  %-56s %9s %9s" % ("variation", "u0", "s4"))
CB_U0, CB_S4 = grid("cases", [
    ("2026-11-24 parameter set entire (isolates this week's evidence)",
     dict(OD_M=PREV["OD_M"], PM_M=PREV["PM_M"], W_OD=PREV["W_OD"], CASES_Q=PREV["CASES_Q"], B_H=PREV["B_H"])),
    ("w_od = 1 (pure WHO channel, no post-mortem one)", dict(W_OD=(1.0, 1.0))),
    ("w_od held at the 2026-11-24 U(0.70, 0.82)", dict(W_OD=PREV["W_OD"])),
    ("w_od at U(0.60, 0.72) (the in-week route taken literally)", dict(W_OD=(0.60, 0.72))),
    ("m_od at WHO's raw 5 d, no truncation allowance", dict(OD_M=(5.0, 5.0))),
    ("m_od held at the 2026-11-24 band (no pipeline move)", dict(OD_M=PREV["OD_M"])),
    ("LAB_TPC_CAP removed (raw received-based signal %+.2f %%)" % LAB_RAW_RC,
     dict(OD_M=tuple(v * (1 + (NET_CASES - ADJ_CASES_LAB + (-0.392 * LAB_RAW_RC * LAB_WEIGHT)) / 100.0)
                     for v in OD_M_BASE),
          PM_M=tuple(v * (1 + (NET_CASES - ADJ_CASES_LAB + (-0.392 * LAB_RAW_RC * LAB_WEIGHT)) / 100.0)
                     for v in PM_M_BASE))),
    ("UNWIND_FLOOR = 1.00 (full unwinds, the 2026-11-24 convention)",
     dict(OD_M=tuple(v * (1 + (NET_CASES - ADJ_CASES_ISOQUEUE + ADJ_CASES_ISOQUEUE / UNWIND_FLOOR) / 100.0)
                     for v in OD_M_BASE),
          PM_M=tuple(v * (1 + (NET_CASES - ADJ_CASES_ISOQUEUE + ADJ_CASES_ISOQUEUE / UNWIND_FLOOR) / 100.0)
                     for v in PM_M_BASE))),
    ("s_od held at U(0.70, 0.90)", dict(OD_S=(0.70, 0.90))),
    ("cases q held at the 2026-11-24 band", dict(CASES_Q=PREV["CASES_Q"])),
    ("b_h held at U(56, 123)", dict(B_H=PREV["B_H"])),
    ("b_h at U(42, 46) (van de Kassteele-like)", dict(B_H=(42, 46))),
])
print()
DB_U0, DB_S4 = grid("deaths", [
    ("2026-11-24 parameter set entire", dict(COM_M=PREV["COM_M"], COM_S=PREV["COM_S"],
                                             CTE_M=PREV["CTE_M"], W_COM=PREV["W_COM"],
                                             DEATHS_Q=PREV["DEATHS_Q"], B_H=PREV["B_H"])),
    ("m_com held at the 2026-11-24 band", dict(COM_M=PREV["COM_M"])),
    ("m_com shortened 20 % (fast-swab reading)", dict(COM_M=(COM_M[0] * 0.8, COM_M[1] * 0.8))),
    ("w_com held at the 2026-11-24 U(0.563, 0.673)", dict(W_COM=W_COM_PREV)),
    ("s_com held at U(0.96, 1.48)", dict(COM_S=PREV["COM_S"])),
    ("m_cte held at the 2026-11-24 band", dict(CTE_M=PREV["CTE_M"])),
    ("deaths q held at the 2026-11-24 band", dict(DEATHS_Q=PREV["DEATHS_Q"])),
    ("b_h held at U(56, 123)", dict(B_H=PREV["B_H"])),
    ("b_h at U(42, 46)", dict(B_H=(42, 46))),
])
print()
print("  (Sensitivity baselines are recomputed on a %d-draw paired stream and so differ from the" % SENS_N)
print("  published medians by <= 0.003 - Monte Carlo noise plus the median-coherence shift of 6.)")

# =================================================================================================
# 8.  IMPLIED COUNTS (CONTEXT ONLY)
# =================================================================================================

head("8.  IMPLIED COUNTS  (context only - NOT a count forecast, and they feed nothing published)")

print("  The published series is by REPORT date, so a week's reported total mixes occurrence weeks.")
print("  Under week-on-week growth G of the eventually-reported occurrence cohort,")
print("      R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ]")
print("  EW48 is COMPLETE - all seven days published - so R_W needs no completion: %d cases, %d"
      % (W48_C, W48_D))
print("  deaths.  The completion rule of the previous ten runs is retired; its last application")
print("  (2026-11-24) is scored in section 9 item 1.")
G_MID, G_LO, G_HI = 1.03, 0.90, 1.16
print("  G ~ U(%.2f, %.2f), centre %.2f - re-centred ABOVE 1 for the first time, on four realised"
      % (G_LO, G_HI, G_MID))
print("  full-week ratios 0.965, 1.027, 1.057 (cases) and 1.048, 1.000, 1.046 (deaths).")

for metric, RW in (("cases", W48_C), ("deaths", W48_D)):
    rows = PUB[metric]
    u0 = rows[("unreported_this_week", 0)][9]
    lk = [rows[("late_report_fraction", k)][9] for k in range(1, 5)]
    s4 = rows[("still_unreported_fraction", 4)][9]
    print()
    print("  %-10s %12s %12s %12s" % (metric, "G = %.2f" % G_LO, "G = %.2f" % G_MID, "G = %.2f" % G_HI))
    cohort = {}
    for G in (G_LO, G_MID, G_HI):
        brk = (1 - u0) + sum(lk[k] / G ** (k + 1) for k in range(4)) + s4 / G ** 5.5
        cohort[G] = RW / brk
    print("    eventually-reported cohort   %12.0f %12.0f %12.0f" % tuple(cohort[G] for G in (G_LO, G_MID, G_HI)))
    print("    - in EW48's own report       %12.0f %12.0f %12.0f"
          % tuple(cohort[G] * (1 - u0) for G in (G_LO, G_MID, G_HI)))
    print("    - arriving late, +1..+4      %12.0f %12.0f %12.0f"
          % tuple(cohort[G] * sum(lk) for G in (G_LO, G_MID, G_HI)))
    print("    - arriving later than +4     %12.0f %12.0f %12.0f"
          % tuple(cohort[G] * s4 for G in (G_LO, G_MID, G_HI)))
    IMPLIED = cohort
    if metric == "cases":
        IMP_C = dict(cohort)
    else:
        IMP_D = dict(cohort)
print()
print("  implied cohort CFR            %11.1f %% %11.1f %% %11.1f %%"
      % tuple(100 * IMP_D[G] / IMP_C[G] for G in (G_LO, G_MID, G_HI)))
print("  The same degeneracy as in every run applies: at G = 1 the bracket collapses to 1 for both")
print("  metrics, so the implied cohort CFR there is identically the week's own report-date ratio")
print("  (%d/%d = %.1f %%) and carries no information.  The series' crude cumulative CFR is %.1f %%."
      % (W48_D, W48_C, 100.0 * W48_D / W48_C, 100.0 * ANCHOR_DEATHS / ANCHOR_CASES))
print("  NONE of this feeds the published fractions.")

# =================================================================================================
# 9.  SCORING THE 2026-11-24 FORECAST
# =================================================================================================

head("9.  SCORING THE 2026-11-24 FORECAST")

with open(PRIOR_CSV, newline="") as fh:
    PR = list(csv.DictReader(fh))
prior = {(r["metric"], r["quantity"], r["horizon"]): r for r in PR}
print("  No prior_forecasts/ mount exists in this working tree; the previous profile is read from")
print("  %s and scored here." % os.path.relpath(PRIOR_CSV, ROOT))
print("  Published then: cases u0 %s / s4 %s ; deaths u0 %s / s4 %s"
      % (prior[("cases", "unreported_this_week", "0")]["median"],
         prior[("cases", "still_unreported_fraction", "+4")]["median"],
         prior[("deaths", "unreported_this_week", "0")]["median"],
         prior[("deaths", "still_unreported_fraction", "+4")]["median"]))
print()
print("  WHAT CAN AND CANNOT BE SCORED.  The published series never revises (asserted in section 1),")
print("  so occurrence-date backfill for EW47 is invisible in it BY CONSTRUCTION and the published")
print("  fractions themselves remain unscorable.  What IS scorable: the completion rule, the growth")
print("  interval, each judgement call against the next week's evidence, and the pipeline diagnoses.")
print()
SUN_C = W47_C_SER - 330      # the 2026-11-24 run observed Mon-Fri 330 cases / 182 deaths
SUN_D = W47_D_SER - 182
print("  1. COMPLETION RULE - PASSED, and now RETIRED.  It drew the Sat+Sun share over U(0.21, 0.31)")
print("     centre 0.26 and completed EW47 at 446 cases / 246 deaths.  Realised %d / %d, with Sat+Sun"
      % (W47_C_SER, W47_D_SER))
print("     shares %d/%d = %.1f %% (cases) and %d/%d = %.1f %% (deaths) - BOTH inside the drawn band."
      % (SUN_C, W47_C_SER, 100.0 * SUN_C / W47_C_SER, SUN_D, W47_D_SER, 100.0 * SUN_D / W47_D_SER))
print("     Completion errors %+.1f %% and %+.1f %%, against +3.4 %% / +5.9 %% for the rule it replaced."
      % (100 * (446.0 / W47_C_SER - 1), 100 * (246.0 / W47_D_SER - 1)))
print("     -> the rebuild was right; and with all seven cohort days published this week the rule is")
print("        not needed at all.")
print()
print("  2. GROWTH INTERVAL - PASSED.  1.00 on [0.86, 1.14]; realised EW48/EW47 %.3f (cases) and"
      % G_CASES)
print("     %.3f (deaths), both inside.  -> re-centred to %.2f on [%.2f, %.2f], above 1 for the"
      % (G_DEATHS, G_MID, G_LO, G_HI))
print("     first time, because the report-date series has turned up.")
print()
print("  3. ADJ_CASES_PENDING -0.90 % (a FULL unwind) - WRONG WITHIN FIVE DAYS.  Zero samples left in")
print("     process in Ituri on 20 Nov; 125 of 232 untested on 25 Nov and 44 of 193 on 29 Nov.  The")
print("     convention adopted in the 2026-11-24 run - 'a named, dated cause that ends is reversed in")
print("     full' - is too sharp for an indicator that is a DAILY SNAPSHOT of a queue.")
print("     -> THE METHODOLOGICAL CHANGE OF THIS RUN: UNWIND_FLOOR = %.2f.  A pure reversal is taken" % UNWIND_FLOOR)
print("        at 75 % in its first week; the remainder is released only after a second clean week.")
print("        It binds on ADJ_CASES_ISOQUEUE and ADJ_CTE_CENSUS here.")
print()
print("  4. ADJ_CASES_LAB -2.195 % ('the expansion signature') - WRONG IN DIRECTION FOR EW48.  Tests")
print("     per confirmed case fell %+.1f %% and positivity rose; the expansion did not survive one" % LAB_RAW_RC)
print("     week.  -> LAB_WEIGHT reset 0.70 -> %.2f on the direction-run rule, and the cap kept." % LAB_WEIGHT)
print()
print("  5. q_deaths / THE HARMONISATION - VINDICATED A FIFTH TIME.  The +314 has not re-entered in")
print("     %d days; the death chain is smooth on all seven cohort days and the CFR printed" % DAYS_SINCE_HARM)
print("     49.1-49.2 % throughout.  But the 493 unallocated Ituri deaths were NOT re-confirmed")
print("     inside the cohort week, so the decaying raise is cut to +%.1f %%." % (100 * Q_DEATHS_RAISE))
print()
print("  6. ITS BLANK-CELL AND RECONCILIATION DIAGNOSIS - HOLDS, AND IMPROVED.  2026-11-02 absent for")
print("     a fourth week and 2026-10-07/08 blank for an eighth, but the 16 Nov -2 death discrepancy")
print("     did NOT recur: all three axes are clean on 7 of 7 days.  q_cases therefore takes only")
print("     +%.1f %%, and for a different reason - North Kivu's missing alert day of 28 Nov." % (100 * Q_CASES_RAISE))
print()
print("  7. ITS w_com RE-CENTRING UP (+0.018) - HALF HELD.  The Mon-Fri community share held (63.6 ->")
print("     63.2 %%) but the full week fell %.1f -> %.1f %%.  -> w_com shifted %+.3f."
      % (100 * w47c, 100 * w48c, W_COM_SHIFT))
print()
print("  8. ITS SWAB-COLLAPSE CALL (+1.20 %) - HALF VINDICATED.  Ituri's swabbing is still collapsed a")
print("     week later (42, 9, 17, 5 bodies against alert volumes of 83, 74, 100, 81), but North Kivu")
print("     recovered completely.  -> cut to %+.2f %% and made Ituri-specific." % ADJ_COM_SWABCOLLAPSE)
print()
print("  9. ITS RING_DAMP / BURIAL_DAMP CUT TO 0.50 - VINDICATED.  Ituri ring opening bounced straight")
print("     back, 66.0 -> %.1f %%, exactly the mean reversion the cut was made for - a FOURTH recorded"
      % r48)
print("     instance.  Ituri burial completion moved %+.2f pp, which the 0.50 damping halves to"
      % (b48 - b47))
print("     %+.3f %%.  -> both damps kept at 0.50." % ADJ_COM_BURIAL)
print()
print(" 10. TAIL DRIFT.  s4_cases fell 0.133 -> 0.117 last run on the structural change; this run it")
print("     rises again, to 0.131, because the routine median lengthened.  The DEATH headline is")
print("     unchanged at 0.886 to three decimals, and that is not inertia: the '2026-11-24 parameter")
print("     set entire' row of section 7 shows this week's death-side evidence netting to +0.000 on")
print("     u0, the community lengthening being offset almost exactly by w_com falling towards the")
print("     faster intra-CTE channel.  s4_deaths continues up, driven by")
print("     b_h re-anchoring on an overdue counter that grows 7 days a week - the 'b_h held at")
print("     U(56, 123)' row in section 7 prices exactly that mechanism.")
print()
print("  METHODOLOGICAL CHANGES OF THIS RUN.  (a) UNWIND_FLOOR = %.2f (item 3).  (b) The completion" % UNWIND_FLOOR)
print("  rule retired - the cohort week is fully observed for the first time since 2026-09-22.")
print("  (c) A THIRD, in-week route to w_od built from specimen-origin positivities (3.5), which")
print("  pulls the composition weight down 0.04.  (d) The laboratory signal is taken on RECEIVED")
print("  rather than analysed samples, so that the backlog is not double-counted between")
print("  ADJ_CASES_LAB and ADJ_CASES_PENDING.  (e) Two new named channels - ADJ_CASES_LABSECURITY")
print("  and ADJ_CASES_PROVREPORT - for mechanisms the evidence named for the first time this week.")

# =================================================================================================
# 10. WRITE THE CSV AND SELF-CHECK
# =================================================================================================

head("10.  WRITE AND SELF-CHECK")

ORDER = [("unreported_this_week", 0)] + \
        [("late_report_fraction", k) for k in range(1, 5)] + \
        [("still_unreported_fraction", k) for k in range(1, 5)]

lines = [HEADER]
for metric in ("cases", "deaths"):
    for quantity, k in ORDER:
        vals = PUB[metric][(quantity, k)]
        hz = "0" if quantity == "unreported_this_week" else "+%d" % k
        lines.append(",".join([
            FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), CURRENT_WEEK_ENDING.isoformat(),
            COUNTRY, metric, quantity, hz, HORIZON_WEEK_ENDING[k].isoformat()] +
            ["%.3f" % v for v in vals]))

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    fh.write("\r\n".join(lines) + "\r\n")
print("  written: %s" % os.path.relpath(OUT_CSV, ROOT))

raw = open(OUT_CSV, "rb").read()
text = raw.decode("ascii")
assert raw.count(b"\r\n") == 19 and raw.count(b"\n") == 19, "CRLF line endings"
rows = list(csv.DictReader(text.splitlines()))
assert text.splitlines()[0] == HEADER, "header must match exactly"
with open(PRIOR_CSV, "rb") as fh:
    assert fh.read().decode("ascii").splitlines()[0] == HEADER, "header byte-identical to prior run"
assert len(rows) == 18, len(rows)
COLS = HEADER.split(",")[8:]
for r in rows:
    assert r["country"] == "DRC"
    assert r["metric"] in ("cases", "deaths")
    assert r["quantity"] in ("unreported_this_week", "late_report_fraction",
                             "still_unreported_fraction")
    assert r["forecast_date"] == FORECAST_DATE.isoformat()
    assert r["anchor_date"] == ANCHOR_DATE.isoformat()
    assert r["current_week_ending"] == CURRENT_WEEK_ENDING.isoformat()
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    assert (r["horizon"] == "0") == (r["quantity"] == "unreported_this_week")
    assert r["horizon_week_ending"] == (CURRENT_WEEK_ENDING + timedelta(days=7 * k)).isoformat()
    vs = [float(r[c]) for c in COLS]
    assert all(0.0 <= v <= 1.0 for v in vs), r
    assert all(len(r[c].split(".")[1]) == 3 for c in COLS), r
    assert all(vs[i] <= vs[i + 1] + 1e-12 for i in range(len(vs) - 1)), ("ascending", r)
for metric in ("cases", "deaths"):
    mrows = {(r["quantity"], r["horizon"]): r for r in rows if r["metric"] == metric}
    assert len(mrows) == 9
    for i, c in enumerate(COLS):
        cap = float(mrows[("unreported_this_week", "0")][c])
        for k in range(1, 5):
            v = float(mrows[("still_unreported_fraction", "+%d" % k)][c])
            assert v <= cap + 1e-12, ("still_unreported <= u0, non-increasing", metric, c, k)
            cap = v
    u0m = float(mrows[("unreported_this_week", "0")]["median"])
    lsum = sum(float(mrows[("late_report_fraction", "+%d" % k)]["median"]) for k in range(1, 5))
    s4 = float(mrows[("still_unreported_fraction", "+4")]["median"])
    assert abs(u0m - (lsum + s4)) < 1e-9, (metric, u0m, lsum, s4)
    for k in range(1, 5):
        sk = float(mrows[("still_unreported_fraction", "+%d" % k)]["median"])
        pref = sum(float(mrows[("late_report_fraction", "+%d" % j)]["median"]) for j in range(1, k + 1))
        assert abs(sk - (u0m - pref)) < 1e-9, (metric, k)
print("  self-check: 18 rows; header byte-identical to the 2026-11-24 file; CRLF; every fraction in")
print("  [0,1] at exactly 3 dp; every row ascending lo90..hi90; still_unreported non-increasing in k")
print("  and <= unreported_this_week AT EVERY QUANTILE LEVEL; both identities exact on the published")
print("  medians and on every one of the %d draws." % N_DRAWS)
print("  bytes written: %d" % len(raw))
rule()
