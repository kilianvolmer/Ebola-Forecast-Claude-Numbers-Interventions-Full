#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date        2026-10-20 (Tuesday)
information cutoff   2026-10-20T00:00Z
anchor_date          2026-10-18 (derived below from data/processed/DRC_numerical_data_daily.csv)
current_week_ending  2026-10-18 (Sunday)  -> cohort = epi week 42, Mon 12 Oct .. Sun 18 Oct 2026
country              DRC only

WHAT THIS ESTIMATES
    Among the DRC cases (symptom onset) and deaths (date of death) of epi week 42 that will
    EVENTUALLY be reported as confirmed, the fraction not yet reported by the end of that
    week (`unreported_this_week`), the INCREMENTAL fraction arriving in each of the next four
    reporting weeks (`late_report_fraction`), and the CUMULATIVE fraction still missing at the
    end of each of those weeks (`still_unreported_fraction`).

    It is NOT a four-week count forecast and it EXCLUDES cases/deaths that are never reported
    at all (that is the separate underreporting task).

SAFETY BOUNDARY
    Only population-level surveillance quantities are used: counts, coverage shares,
    completeness percentages, turnaround proxies. No laboratory, clinical, sample-handling,
    treatment or other operational protocol detail appears anywhere in this file.

DEPENDENCIES: standard library only (no numpy/scipy in this environment).

RUN:   python3 reasoning/code/2026-10-20_nowcast_delay_model.py
"""

import csv
import datetime as dt
import math
import os
import random
import sys

# --------------------------------------------------------------------------------------
# SECTION 0 -- frame
# --------------------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
PRIOR_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-10-13_full.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-10-20_full.csv")

FORECAST_DATE = dt.date(2026, 10, 20)          # pipeline runtime contract
CUTOFF = "2026-10-20T00:00Z"
COUNTRY = "DRC"

N_DRAWS = 120000
SEED = 20261020

HORIZON_WEEK_ENDINGS = [dt.date(2026, 10, 25), dt.date(2026, 11, 1),
                        dt.date(2026, 11, 8), dt.date(2026, 11, 15)]

QLEVELS = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
           ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
           ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
           ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")


def rule(title=""):
    print("\n" + "=" * 100)
    if title:
        print(title)
        print("=" * 100)


# --------------------------------------------------------------------------------------
# SECTION 1 -- the reference series: anchor, cohort week, weekly report-date increments
# --------------------------------------------------------------------------------------

rule("SECTION 1  reference series  data/processed/DRC_numerical_data_daily.csv")

SER = {}
with open(SERIES, newline="") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])

        def num(col):
            v = r[col].strip()
            return int(v) if v else None
        SER[d] = dict(cases=num("national_cumulative_confirmed_cases"),
                      deaths=num("national_cumulative_confirmed_deaths"),
                      isolation=num("national_suspected_cases_in_isolation"))

DATES = sorted(SER)
print("series span            %s .. %s  (%d dated rows)" % (DATES[0], DATES[-1], len(DATES)))

# anchor_date = latest date on or before the cutoff reporting either cumulative metric
ANCHOR_DATE = max(d for d in DATES
                  if d < FORECAST_DATE and (SER[d]["cases"] is not None or SER[d]["deaths"] is not None))
ANCHOR_CASES = SER[ANCHOR_DATE]["cases"]
ANCHOR_DEATHS = SER[ANCHOR_DATE]["deaths"]
print("anchor_date            %s   anchor = %d confirmed cases / %d confirmed deaths"
      % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))
assert (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS) == (dt.date(2026, 10, 18), 9552, 4602), \
    "series does not match the runtime contract (expected 2026-10-18: 9552 / 4602)"

# current_week_ending = latest Sunday on or before forecast_date
CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CWE == dt.date(2026, 10, 18) and CWE.weekday() == 6
COHORT_START = CWE - dt.timedelta(days=6)
print("current_week_ending    %s  (epi week 42: %s .. %s)" % (CWE, COHORT_START, CWE))
print("anchor_date == current_week_ending -> the cohort week is observed 7 of 7 days "
      "(first time in this run series; last week the anchor was a Saturday).")
print("horizon weeks          +1 %s  +2 %s  +3 %s  +4 %s" % tuple(HORIZON_WEEK_ENDINGS))

# blank cells still present in the series (reporting-pipeline evidence)
blanks = [d for d in DATES if d >= dt.date(2026, 9, 1) and SER[d]["cases"] is None]
print("blank case cells since 1 Sep:", [str(d) for d in blanks],
      "  (2026-10-07 / 2026-10-08 were blank last run and are STILL blank after the re-sync)")

DAYS_MISSING = [d for d in [COHORT_START + dt.timedelta(days=i) for i in range(7)]
                if d not in SER or SER[d]["cases"] is None]
print("cohort-week days missing from the series:", DAYS_MISSING or "none")


def weekly(end, field):
    """report-date increment over the 7 days ending `end`"""
    prev = end - dt.timedelta(days=7)
    a, b = SER.get(prev), SER.get(end)
    if not a or not b or a[field] is None or b[field] is None:
        return None
    return b[field] - a[field]


print("\nreport-date weekly increments (weeks ending Sunday, from the series alone)")
print("  %-14s %8s %8s" % ("week ending", "cases", "deaths"))
WEEKLY = {}
for i in range(6, -1, -1):
    end = CWE - dt.timedelta(days=7 * i)
    c, k = weekly(end, "cases"), weekly(end, "deaths")
    WEEKLY[end] = (c, k)
    print("  %-14s %8s %8s" % (end, c, k))

EW42_C, EW42_D = WEEKLY[CWE]
EW41_C, EW41_D = WEEKLY[CWE - dt.timedelta(days=7)]
EW40_C, EW40_D = WEEKLY[CWE - dt.timedelta(days=14)]
assert (EW42_C, EW42_D) == (486, 221) and (EW41_C, EW41_D) == (463, 233)

print("\n  EW41 -> EW42 report-date ratio   cases %.3f   deaths %.3f"
      % (EW42_C / EW41_C, EW42_D / EW41_D))
print("  EW40 -> EW42 two-week ratio      cases %.3f   deaths %.3f"
      % (EW42_C / EW40_C, EW42_D / EW40_D))
print("  -> cases on a plateau (487, 463, 486 over EW40-42); deaths flat (224, 233, 221).")

ISO42 = [SER[COHORT_START + dt.timedelta(days=i)]["isolation"] for i in range(7)]
ISO41 = [SER[COHORT_START - dt.timedelta(days=7 - i)]["isolation"] for i in range(7)]
print("\n  national suspected cases in isolation, EW41 mean %.1f -> EW42 mean %.1f  (%+.1f%%)"
      % (sum(ISO41) / 7.0, sum(ISO42) / 7.0, 100 * ((sum(ISO42) / 7.0) / (sum(ISO41) / 7.0) - 1)))
print("     EW42 daily:", ISO42, " (EW41 held the record 1066 on 6 Oct)")


# --------------------------------------------------------------------------------------
# SECTION 2 -- day-by-day narrative for the cohort week, and the three-axis reconciliation
# --------------------------------------------------------------------------------------
#
# Every figure below is transcribed from the in-repo qualitative summaries, which now run
# through reporting day 2026-10-18 (INSP SitRep N deg 157, published 19 Oct, i.e. before the
# 2026-10-20T00:00Z cutoff):
#
#   data/spread-summaries/spread_summary.json  entry 0   national daily SitRep narrative
#                                              entry 1   Ituri daily SitRep narrative
#   data/npi-summaries/npi_summary.json        entry 5   daily samples analysed / positives,
#                                                        with the living-vs-deceased split
#   data/context-summaries/context_summary.json
#        18  national contact follow-up           19  points of entry / referral failures
#        63  Ituri post-mortem sampling refusals  67  Ituri "deaths to be allocated" block
#        70  national safe-burial performance    157  care outside standards-compliant sites
#       182  North Kivu family refusals          194  pillar reporting completeness
#       209  national alert cascade              215  investigation-to-referral gap
#       237  Ituri rings / decontamination       286,290,295-301  mid-October site constraints
# --------------------------------------------------------------------------------------

rule("SECTION 2  cohort week EW42 (12-18 Oct) day by day, from the in-repo summaries")

# date -> (sitrep, new confirmed cases, community post-mortem deaths, intra-CTE deaths,
#          samples analysed nationally, laboratory positives recorded in the lab table)
EW42 = [
    (dt.date(2026, 10, 12), 151, 79, 18, 11, 419, 79),
    (dt.date(2026, 10, 13), 152, 68, 20, 11, 394, 68),
    (dt.date(2026, 10, 14), 153, 65, 22, 15, 506, 65),
    (dt.date(2026, 10, 15), 154, 71, 18, 14, 462, 71),
    (dt.date(2026, 10, 16), 155, 67, 18,  8, 455, 65),   # 455 = 155 Ituri + 239 NK + 28 HU
    (dt.date(2026, 10, 17), 156, 40,  9, 16, 411, 40),   #   + 7 Tshopo + 26 Bas-Uele; the two
    (dt.date(2026, 10, 18), 157, 97, 30, 11, 500, 97),   #   Nord-Ubangi positives of 16 Oct
]                                                        #   are absent from the lab table
# EW41, the comparison week, now complete (7 of 7 days)
EW41 = [
    (dt.date(2026, 10,  5), 144, 62, 20, 10, 311, 62),
    (dt.date(2026, 10,  6), 145, 63, 17, 10, 523, 63),
    (dt.date(2026, 10,  7), 146, 59, 26, 11, 393, 59),
    (dt.date(2026, 10,  8), 147, 58, 14, 19, 390, 58),
    (dt.date(2026, 10,  9), 148, 69, 30, 10, 431, 69),
    (dt.date(2026, 10, 10), 149, 64, 13,  8, 445, 64),
    (dt.date(2026, 10, 11), 150, 88, 37,  8, 423, 88),
]

print("  %-11s %5s %7s %7s %7s %7s %8s %8s" %
      ("date", "SitRep", "cases", "comm", "CTE", "deaths", "samples", "lab+"))
for d, sr, c, com, cte, smp, pos in EW42:
    print("  %-11s %5d %7d %7d %7d %7d %8d %8d" % (d, sr, c, com, cte, com + cte, smp, pos))

C42 = sum(x[2] for x in EW42); COM42 = sum(x[3] for x in EW42); CTE42 = sum(x[4] for x in EW42)
S42 = sum(x[5] for x in EW42); P42 = sum(x[6] for x in EW42)
C41 = sum(x[2] for x in EW41); COM41 = sum(x[3] for x in EW41); CTE41 = sum(x[4] for x in EW41)
S41 = sum(x[5] for x in EW41); P41 = sum(x[6] for x in EW41)
print("  %-11s %5s %7d %7d %7d %7d %8d %8d" % ("TOTAL EW42", "", C42, COM42, CTE42,
                                               COM42 + CTE42, S42, P42))

# --- Axis 1: community + intra-CTE deaths == the day's confirmed deaths == series increment
assert COM42 + CTE42 == 221 == EW42_D, "death-channel split does not close to the series"
print("\n  AXIS 1  community (%d) + intra-CTE (%d) = %d = the series' EW42 death increment  YES"
      % (COM42, CTE42, EW42_D))
assert COM41 + CTE41 == 233 == EW41_D, "EW41 death-channel split does not close to the series"
print("          EW41 closes the same way: %d + %d = %d." % (COM41, CTE41, EW41_D))

# AXIS 4: the laboratory table's positives taken from deceased persons should equal the
# community post-mortem death channel (npi_summary 5 vs spread_summary 0).
DECEASED_POS_41 = 157   # 20, 17, 26, 14, 30, 13, 37 across 5-11 Oct
DECEASED_POS_42 = 138   # 18, 22, 24, 18, 17,  9, 30 across 12-18 Oct
print("  AXIS 4  laboratory positives taken from deceased persons vs the community death channel:")
print("          EW41 %d vs %d (exact);  EW42 %d vs %d (%+d, day-level differences on 13, 14 and"
      % (DECEASED_POS_41, COM41, DECEASED_POS_42, COM42, DECEASED_POS_42 - COM42))
print("          16 Oct between the laboratory table and the national death split).")

# --- Axis 2: the narrative cumulative chain closes on the series on every day
cum = SER[dt.date(2026, 10, 11)]["cases"]
chain_ok = True
for d, sr, c, com, cte, smp, pos in EW42:
    cum += c
    if SER[d]["cases"] is not None and SER[d]["cases"] != cum:
        chain_ok = False
print("  AXIS 2  narrative daily increments chain from 9066 to %d; series carries %d "
      "(1-unit SitRep N deg 150 counter-vs-table discrepancy, github value retained)  %s"
      % (cum, SER[CWE]["cases"], "noted" if not chain_ok else "exact"))

# --- Axis 3: each day's case increment equals that day's laboratory positive count
mism = [(str(d), c, pos) for d, sr, c, com, cte, smp, pos in EW42 if c != pos]
print("  AXIS 3  day's confirmations == day's laboratory positives on %d of 7 days; "
      "exception %s (the 2 Nord-Ubangi positives of 16 Oct are outside the lab table)"
      % (7 - len(mism), mism or "none"))

rule("SECTION 2b  laboratory throughput, like-for-like 7 days vs 7 days")
print("  %-10s %9s %9s %9s %11s %12s" % ("", "samples", "per day", "positives", "positivity",
                                         "tests/case"))
for nm, S, P in (("EW41", S41, P41), ("EW42", S42, P42)):
    print("  %-10s %9d %9.1f %9d %10.2f%% %12.3f" % (nm, S, S / 7.0, P, 100.0 * P / S, S / float(P)))
print("  change      %+8.1f%% %18s %+9.2f pp %+11.1f%%"
      % (100 * (S42 / float(S41) - 1), "", 100.0 * (P42 / float(S42) - P41 / float(S41)),
         100 * ((S42 / float(P42)) / (S41 / float(P41)) - 1)))
print("  -> same 'expansion' direction as EW41 (throughput up, positivity down, more tests per")
print("     confirmed case) but ~3x weaker. FIRST time in five weeks the indicator has NOT")
print("     flipped sign; it is therefore acted on, but only at the damped weight kept since")
print("     the 2026-10-13 run.")
print("  utilisation %.1f / 4700 per day = %.1f%% of the reported national capacity "
      "(WHO via npi_summary 5, data of 4 Oct) -- throughput is not capacity-bound."
      % (S42 / 7.0, 100 * (S42 / 7.0) / 4700))

rule("SECTION 2c  alert cascade (context_summary 209, 215) -- the front end gave back its gain")
# date -> alerts, verified, validated, investigated, transferred
CASCADE42 = [("12 Oct", 3098, 3047, 522, 496, 262), ("13 Oct", 3140, 3080, 513, 506, 317),
             ("14 Oct", 4048, 3988, 612, 612, 242), ("15 Oct", 3779, 3421, 545, 528, 240),
             ("16 Oct", 3320, 3289, 530, 513, 271), ("17 Oct", 2659, 2651, 458, 450, 151),
             ("18 Oct", 3244, 3241, 474, 468, 232)]
CASCADE41 = [("06 Oct", 3035, 3035, 494, 494, 256), ("07 Oct", 3197, 3197, 506, 506, 267),
             ("08 Oct", 1722, 1722, 270, 270, 114), ("09 Oct", 3149, 3059, 473, 473, 219),
             ("10 Oct", 1713, 1672, 310, 310, 143), ("11 Oct", 2503, 2503, 334, 334, 143)]
print("  %-8s %8s %8s %7s %9s %12s %10s %8s" %
      ("date", "alerts", "verified", "ver%", "validated", "investigated", "inv%", "ref%"))
for nm, a, v, va, inv, tr in CASCADE42:
    print("  %-8s %8d %8d %6.1f%% %9d %12d %9.1f%% %7.1f%%"
          % (nm, a, v, 100.0 * v / a, va, inv, 100.0 * inv / va, 100.0 * tr / inv))


def cascade_tot(rows):
    a = sum(r[1] for r in rows); v = sum(r[2] for r in rows)
    va = sum(r[3] for r in rows); inv = sum(r[4] for r in rows); tr = sum(r[5] for r in rows)
    return a, 100.0 * v / a, 100.0 * inv / va, 100.0 * tr / inv, a / float(len(rows))


A41, V41, I41, R41, AD41 = cascade_tot(CASCADE41)
A42, V42, I42, R42, AD42 = cascade_tot(CASCADE42)
print("  EW41 (6 reported days): verification %.1f%%  investigation %.1f%%  referral %.1f%%  "
      "alerts/day %.0f" % (V41, I41, R41, AD41))
print("  EW42 (7 reported days): verification %.1f%%  investigation %.1f%%  referral %.1f%%  "
      "alerts/day %.0f" % (V42, I42, R42, AD42))
print("  change                  %+.1f pp            %+.1f pp            %+.1f pp"
      % (V42 - V41, I42 - I41, R42 - R41))
print("  -> investigation is NO LONGER 100%: 26 Ituri suspects left uninvestigated on 12 Oct,")
print("     7 on 13 Oct. Referral troughs are deeper than EW41's: 39.5% (14 Oct), 33.6% (17 Oct).")
print("     Bas-Uele transferred none of its suspects on 12, 13, 15 and 16 Oct and carried 15,")
print("     18 then 33 verified patients left in the community; Tshopo's confirmed cases lost")
print("     to view rose 2 -> 3 -> 7 across the week (context_summary 215).")

rule("SECTION 2d  contact follow-up (context_summary 18) -- the clearest front-end regression")
CF42 = [("12 Oct", 77.6), ("13 Oct", 81.8), ("14 Oct", 78.0), ("15 Oct", 79.2),
        ("16 Oct", 79.1), ("17 Oct", 80.0), ("18 Oct", 76.9)]
CF41 = [("05 Oct", 80.4), ("06 Oct", 82.0), ("07 Oct", 80.0), ("08 Oct", 83.5),
        ("09 Oct", 83.1), ("10 Oct", 81.0), ("11 Oct", 79.5)]
m42 = sum(x[1] for x in CF42) / 7.0
m41 = sum(x[1] for x in CF41) / 7.0
print("  EW41 daily:", [x[1] for x in CF41], " mean %.2f%%" % m41)
print("  EW42 daily:", [x[1] for x in CF42], " mean %.2f%%" % m42)
print("  change %+0.2f pp, never within 15 pp of the 95%% threshold." % (m42 - m41))
print("  Ituri, the epicentre, is the weakest province on every day it reports (74.4%, 69.9%,")
print("  76.3%, 69.9%) and Bunia collapses to 24.9% (16 Oct), 27.7% (17 Oct), 26.0% (18 Oct)")
print("  of ~3 600 contacts; North Kivu carries ~1 750 contacts never seen at all, 1 418 of")
print("  them at Beni. Contacts seen on time are the fastest route from onset to confirmation,")
print("  so this lengthens the onset-to-report delay at the epicentre.")

rule("SECTION 2e  death-ascertainment channels (context_summary 70, 63, 182, 157)")
# Ituri: (label, safe burials performed, burial alerts, bodies swabbed, bodies awaiting a swab)
# The burial-ALERT denominator is the only one published in both weeks, so the like-for-like
# swab-coverage comparison is swabs per burial alert. EW42 additionally publishes a narrower
# "bodies awaiting a swab" denominator; that figure is reported separately and is NOT compared
# with EW41, which has no equivalent.
ITURI42 = [("12 Oct", 80, 113, 76, 102), ("13 Oct", 79, 113, 88, 96), ("14 Oct", 61, 94, 64, 81),
           ("15 Oct", 64, 102, 69, 90), ("16 Oct", 59, 99, 75, 92), ("17 Oct", 74, 89, 65, 79),
           ("18 Oct", 44, 76, 51, 67)]
ITURI41 = [("05 Oct", 59, 96, 65, None), ("06 Oct", 78, 100, 69, None),
           ("07 Oct", 78, 106, 84, None), ("08 Oct", 57, 99, 67, None),
           ("09 Oct", 57, 91, 65, None), ("10 Oct", 70, 108, 85, None),
           ("11 Oct", 55, 68, 56, None)]
bp, ba, sw = (sum(x[1] for x in ITURI42), sum(x[2] for x in ITURI42),
              sum(x[3] for x in ITURI42))
sb = sum(x[4] for x in ITURI42)
bp1, ba1, sw1 = (sum(x[1] for x in ITURI41), sum(x[2] for x in ITURI41),
                 sum(x[3] for x in ITURI41))
print("  Ituri burial alerts/day        EW41 %.1f -> EW42 %.1f  (%+.1f%%)"
      % (ba1 / 7.0, ba / 7.0, 100 * ((ba / 7.0) / (ba1 / 7.0) - 1)))
print("  Ituri burials performed        EW41 %.1f%% -> EW42 %.1f%%  (%+.1f pp)"
      % (100.0 * bp1 / ba1, 100.0 * bp / ba, 100.0 * bp / ba - 100.0 * bp1 / ba1))
print("  Ituri swabs per burial alert   EW41 %.1f%% -> EW42 %.1f%%  (%+.1f pp)  <-- the only"
      " like-for-like post-mortem-sampling comparison the summaries support"
      % (100.0 * sw1 / ba1, 100.0 * sw / ba, 100.0 * sw / ba - 100.0 * sw1 / ba1))
print("  (EW42 alone also publishes a narrower 'bodies awaiting a swab' denominator: %d of %d"
      % (sw, sb))
print("   = %.1f%%, with 17.7%% unswabbed on 17 Oct and 23.9%% on 18 Oct. EW41 publishes no"
      % (100.0 * sw / sb))
print("   equivalent, so that figure is NOT used as a week-on-week move.)")
print("  North Kivu: bodies carried over to the following day 45, 41, 0, 50, 45, 44, 47/40 across")
print("     11-18 Oct, now explicitly 'for want of the families' agreement' (context_summary 182);")
print("     burial completion 57.9% (15 Oct) and 57.7% (16 Oct); swabbing records NO failure.")
print("  Deaths outside the dedicated network in North Kivu: 27 of 49 (55.1%) on 14 Oct and")
print("     36 of 57 alerted deaths (63.2%) on 15 Oct -- such deaths reach the count through the")
print("     post-mortem swab route, not from inside a treatment centre.")
print("  Care outside standards-compliant structures, North Kivu: 33.1% (7 Oct, worst ever) ->")
print("     25.2, 29.9, 29.9, 28.2, 26.0, 20.2% across EW42 -- the capacity squeeze has EASED.")
print("  Community share of confirmed deaths: EW41 %.1f%% -> EW42 %.1f%%"
      % (100.0 * COM41 / (COM41 + CTE41), 100.0 * COM42 / (COM42 + CTE42)))

rule("SECTION 2f  the lumpy harmonisation channel -- what has and has not moved")
print("  * Ituri's 'confirmed deaths to be allocated by health zone' block was REPUBLISHED on")
print("    16 Oct at 493 -- identical to its 2 Oct value and up from 223/233 in late August")
print("    (context_summary 67). The attribution backlog is confirmed stale, not cleared.")
LAST_HARM = dt.date(2026, 7, 22)
print("  * Last full provincial harmonisation 22 Jul 2026 -> %d days before the anchor, against"
      % (ANCHOR_DATE - LAST_HARM).days)
print("    an observed 17-19 day cadence (80 days at last run's anchor).")
print("  * The GitHub mirror was downloaded this run (latest 2026-10-16) yet 2026-10-07 and")
print("    2026-10-08 are STILL blank for cases and deaths: a durable mirror gap, not transient")
print("    staleness. 2026-10-15, -17 and -18 came through INSP gap fallbacks.")
print("  * ECDC's public page (19 Oct 2026 14:35) carries DRC at 9 455 / 4 561 'from data up")
print("    until 17 October' -- one day BEHIND the in-repo anchor, and repeats that the DRC")
print("    confirmed case and death data are 'under continuous review and harmonisation'.")


def running_median_bound(series, lead_in):
    """Nowcast-It rule: a day's excess over the running median of the previous three days is an
    UPPER bound on that day's batch/backfill content (Tariq et al. 2025)."""
    hist = list(lead_in)
    exc = []
    for v in series:
        med = sorted(hist[-3:])[1]
        exc.append(max(0, v - med))
        hist.append(v)
    return exc, sum(exc)


rule("SECTION 3  running-median lumpiness bounds (Tariq et al. 2025)")
case_series = [x[2] for x in EW42]
case_lead = [x[2] for x in EW41][-3:]          # 9, 10, 11 Oct = 69, 64, 88
death_series = [x[3] + x[4] for x in EW42]
death_lead = [x[3] + x[4] for x in EW41][-3:]  # 40, 21, 45
ce, cs = running_median_bound(case_series, case_lead)
de, ds_ = running_median_bound(death_series, death_lead)
print("  cases  EW42 daily %s" % case_series)
print("         excesses   %s  ->  bound %d / %d = %.3f   (EW41 6-day bound was 0.043)"
      % (ce, cs, C42, cs / float(C42)))
print("  deaths EW42 daily %s" % death_series)
print("         excesses   %s  ->  bound %d / %d = %.3f   (EW41 6-day bound was 0.090)"
      % (de, ds_, COM42 + CTE42, ds_ / float(COM42 + CTE42)))
print("  -> the case bound DOUBLES (0.043 -> %.3f). EW42 is a lumpy week: Sat 17 Oct 40"
      % (cs / float(C42)))
print("     confirmations, Sun 18 Oct 97, a 2.4x swing across one weekend. q_cases, cut hard")
print("     last run on the collapsed bound, goes back up.")

rule("SECTION 3b  the Sunday report is now a catch-up, not a dip")
for wk_end in [dt.date(2026, 10, 4), dt.date(2026, 10, 11), dt.date(2026, 10, 18)]:
    tot = WEEKLY[wk_end][0]
    sun = SER[wk_end]["cases"] - SER[wk_end - dt.timedelta(days=1)]["cases"] \
        if SER.get(wk_end - dt.timedelta(days=1)) and SER[wk_end - dt.timedelta(days=1)]["cases"] else None
    if sun is not None and tot:
        print("  week ending %s: Sunday increment %3d of %3d = %.1f%% of the week"
              % (wk_end, sun, tot, 100.0 * sun / tot))
print("  The flat expectation is 14.3%. Sundays 11 and 18 Oct ran at ~19-20%, against a")
print("  2026-10-13 rule built on a 12.3% mean Sunday share from EW31-EW40. The weekend rhythm")
print("  has INVERTED: Saturday now dips and Sunday clears the dip. This matters only for the")
print("  implied-count arithmetic (Section 8) -- horizon 0 is defined by the report covering")
print("  through Sunday 18 Oct either way -- but it is direct evidence of a live, short,")
print("  sub-weekly backfill cycle, and it is why s_cases is widened rather than narrowed.")


# --------------------------------------------------------------------------------------
# SECTION 4 -- the delay model and its priors
# --------------------------------------------------------------------------------------
#
# Occurrence-date nowcasting. A reporting triangle is indexed by reference (onset / death)
# week and reporting delay; the delay distribution is applied to the right-truncated most
# recent row. DRC publishes a report-date cumulative and NO public reporting triangle, so the
# delay distribution is SPECIFIED parametrically from the in-repo pipeline evidence above plus
# published EVD / nowcasting benchmarks, then propagated by Monte Carlo over its parameters.
#
# For one cohort member with occurrence day j (0 = Mon 12 Oct ... 6 = Sun 18 Oct, uniform):
#
#    with prob q      lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h)
#    with prob 1-q    routine pipeline:
#                        cases  : D ~ Lognormal(median m, sigma s)
#                        deaths : w_com * Lognormal(m_com, s_com)
#                               + (1-w_com) * Lognormal(m_cte, s_cte)
#
# Present in EW42's own report iff j + D <= 6; present by the end of horizon week +k iff
# j + D <= 6 + 7k. Hence, INSIDE EVERY DRAW,
#
#    u0  = 1 - P(j+D <= 6)
#    l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
#    s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
#
# so u0 = sum_k l_k + s_4 and s_k = u0 - sum_{j<=k} l_j hold EXACTLY, and because
# s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise they also hold at every quantile level.
# --------------------------------------------------------------------------------------

rule("SECTION 4  priors -- every judgement call, its move and its basis")

PRIORS = {
    # name: (low, high, 2026-10-13 range, basis)
    "cases_m": (4.85, 8.05, "U(4.70, 7.90)",
                "midpoint 6.30 -> 6.45 d, +2.4%. FOR SHORTENING: the laboratory indicator points "
                "the same way for the first time in five weeks (throughput +7.9%/day, positivity "
                "-0.47 pp, tests per confirmed case +3.0%), and the qualitative summaries now "
                "cover reporting day 18 Oct at a 20 Oct cutoff, the narrowest narrative lag of "
                "the series. AGAINST, and larger: alert verification 99.1 -> 97.6%, investigation "
                "100 -> 97.8% with Ituri suspects left uninvestigated; contact follow-up 81.4 -> "
                "78.9% with Bunia at 24.9-27.7% of ~3 600 contacts; Ituri ring opening 57.7 -> "
                "52.6%; referral troughs of 39.5% and 33.6%; points of entry detecting 4-14 "
                "alerts for 265 000-275 000 travellers a day. Dynamical bias now points the same "
                "way as the cascade (Section 4b). Lands between the 2026-10-13 midpoint (6.30) "
                "and the 2026-10-06 one (6.55)."),
    "cases_s": (0.76, 1.20, "U(0.74, 1.17)",
                "widened back to the 2026-10-06 range. EW41's daily counts were the smoothest run "
                "of the series; EW42's (79, 68, 65, 71, 67, 40, 97) swing 2.4x across one weekend "
                "and the running-median bound doubles. The Sunday catch-up rhythm (Section 3b) is "
                "a live short-delay dispersion that the lognormal has to carry."),
    "cases_q": (0.042, 0.152, "U(0.035, 0.135)",
                "midpoint 0.085 -> 0.097, most of the way back to the 2026-10-06 range but not "
                "all of it. The running-median bound doubled, 0.043 -> %.3f; the Ituri 'to be "
                "allocated' block was republished UNCHANGED at 493 on 16 Oct; the harmonisation "
                "is now %d days overdue; and 2026-10-07/08 are still blank after a SUCCESSFUL "
                "mirror re-sync, i.e. a durable rather than a transient pipeline hole. Held back "
                "from a full reversion because part of EW42's lumpiness is the weekend rhythm "
                "(Sat 40 -> Sun 97), which is a SHORT-delay dispersion already carried by the "
                "widened cases_s and must not be counted twice in a 6-to-88-day batch channel."
                % (cs / float(C42), (ANCHOR_DATE - LAST_HARM).days)),
    "deaths_m_com": (8.38, 13.03, "U(8.30, 12.90)",
                     "midpoint 10.60 -> 10.71 d, +1.0%. The apparent Ituri improvement does not "
                     "survive a like-for-like denominator: swabs per published burial alert went "
                     "73.5% -> 71.1% (-2.4 pp) and burial completion 68.0% -> 67.2%, both flat to "
                     "slightly worse. (EW42's headline '80.4% of bodies awaiting a swab' uses a "
                     "narrower denominator with no EW41 equivalent and is not a week-on-week "
                     "move.) Against that, North Kivu's carry-over of 40-50 bodies a day persists "
                     "and is now explicitly 'for want of the families' agreement', with burial "
                     "completion at 57.7-57.9%; the Bundji cemetery road at Beni is impassable; "
                     "Bas-Uele notified no burial alert at all on 17 Oct. Holding the channel "
                     "back: North Kivu still records no sampling failure on the bodies it does "
                     "reach, so the queue remains in collection, not in the laboratory step. "
                     "Hence a small lengthening, not the shortening the headline figure "
                     "would have suggested."),
    "deaths_s_com": (0.95, 1.35, "U(0.94, 1.32)",
                     "widened a touch: the North Kivu carry-over is now a queue of 40-50 bodies "
                     "held for family agreement, which lengthens the right tail of the community "
                     "channel without moving its median."),
    "deaths_m_cte": (6.38, 9.00, "U(6.60, 9.30)",
                     "midpoint 7.95 -> 7.69 d, -3.3%: a partial unwind of last run's +6.0%, which "
                     "was taken on an explicit capacity constraint that has since eased. National "
                     "isolation census 953 -> 917 (-3.8%) off the record 1 066; North Kivu's share "
                     "of patients outside standards-compliant structures 33.1% (7 Oct) -> 26.6% "
                     "mean and 20.2% on 18 Oct; no repeat of the Mambasa bed refusals in the EW42 "
                     "narrative. NOT unwound fully: Bas-Uele transferred none of its suspects on "
                     "four of seven days with 33 verified patients left in the community, Tshopo "
                     "reports absent specialists, and the Pawa treatment centre is reported "
                     "physically unfit."),
    "deaths_s_cte": (0.56, 0.90, "U(0.56, 0.90)",
                     "unchanged: the intra-treatment-centre return path remains the tightest, "
                     "least dispersed component of the model."),
    "deaths_w_com": (0.55, 0.70, "U(0.57, 0.72)",
                     "midpoint 0.645 -> 0.625. Observed community share of confirmed deaths, now "
                     "on a clean 7-day basis: EW41 67.4% -> EW42 61.1% (community 157 -> 135, "
                     "intra-CTE 76 -> 86). The weekly series oscillates in a 60-70% band, so the "
                     "prior tracks the band, not the last point."),
    "deaths_q": (0.065, 0.200, "U(0.060, 0.185)",
                 "back up with the death lumpiness bound (0.090 -> %.3f). Stays above q_cases "
                 "because the Ituri 493-deep unallocated-death block was republished unchanged "
                 "after a fortnight's silence, and because the one observed full harmonisation "
                 "(22 Jul) moved deaths +22.8%% against cases +14.5%%."
                 % (ds_ / float(COM42 + CTE42))),
    "b_h": (56.0, 88.0, "U(52, 80)",
            "upper end = the elapsed interval since the last full provincial harmonisation "
            "(22 Jul -> %s = %d days); lower end stays above van de Kassteele et al.'s D ~ 42 d "
            "(~99%% complete in six weeks in a strong European system). Under the "
            "eventually-reported denominator the >+4-week residual is driven entirely by this "
            "tail, so b_h is drawn rather than fixed."
            % (ANCHOR_DATE, (ANCHOR_DATE - LAST_HARM).days)),
}
A_H = 6.0   # shortest observed lag from a provincial reconciliation to its national appearance

for k in ["cases_m", "cases_s", "cases_q", "deaths_m_com", "deaths_s_com", "deaths_m_cte",
          "deaths_s_cte", "deaths_w_com", "deaths_q", "b_h"]:
    lo, hi, old, basis = PRIORS[k]
    print("\n  %-14s U(%.3f, %.3f)   [2026-10-13: %s]" % (k, lo, hi, old))
    for i in range(0, len(basis), 92):
        print("      " + basis[i:i + 92])
print("\n  a_h = %.0f days (fixed)" % A_H)

rule("SECTION 4b  the dynamical-bias correction flips back to 'lengthen'")
print("  Charniga et al. 2024 (re-verified 2026-10-20): right truncation 'biases ... toward")
print("  shorter intervals'; 'during the increasing phase of an epidemic, patients with short")
print("  delays are overrepresented in the recent data, leading to underestimation of delay")
print("  intervals'; 'when the epidemic is decreasing, patients with long delays are")
print("  overrepresented in the recent data'.")
print("  EW41 -> EW42 report-date flow: cases %+.1f%%, deaths %+.1f%%; EW40 -> EW42 cases %+.1f%%."
      % (100 * (EW42_C / float(EW41_C) - 1), 100 * (EW42_D / float(EW41_D) - 1),
         100 * (EW42_C / float(EW40_C) - 1)))
print("  Last week the Mon-Sat flow fell and the argument said 'biased long'. This week the flow")
print("  is flat-to-rising, so the argument says the naive read is biased SHORT and supports a")
print("  LENGTHENING -- the same direction as the cascade and contact-follow-up evidence, and the")
print("  opposite of the laboratory indicator. It is used at low weight (it would justify about")
print("  +1% on m_cases on its own; roughly +0.7% is taken) because a plateau is a weak signal.")


# --------------------------------------------------------------------------------------
# SECTION 5 -- Monte Carlo
# --------------------------------------------------------------------------------------

SQRT2 = math.sqrt(2.0)


def lognorm_cdf(t, median, sigma):
    if t <= 0.0:
        return 0.0
    return 0.5 * (1.0 + math.erf((math.log(t) - math.log(median)) / (sigma * SQRT2)))


def unif_cdf(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    return (t - a) / (b - a)


TMAX = 34  # 6 + 7*4


def draw_profile(rng, metric):
    """One parameter replicate -> (u0, [l_1..l_4], [s_1..s_4]) evaluated analytically."""
    q = rng.uniform(*PRIORS["%s_q" % metric][:2])
    bh = rng.uniform(*PRIORS["b_h"][:2])
    if metric == "cases":
        m = rng.uniform(*PRIORS["cases_m"][:2])
        s = rng.uniform(*PRIORS["cases_s"][:2])
        F = [lognorm_cdf(t, m, s) for t in range(TMAX + 1)]
        routine_mean = m * math.exp(0.5 * s * s)
    else:
        mc = rng.uniform(*PRIORS["deaths_m_com"][:2])
        sc = rng.uniform(*PRIORS["deaths_s_com"][:2])
        mt = rng.uniform(*PRIORS["deaths_m_cte"][:2])
        st = rng.uniform(*PRIORS["deaths_s_cte"][:2])
        w = rng.uniform(*PRIORS["deaths_w_com"][:2])
        F = [w * lognorm_cdf(t, mc, sc) + (1.0 - w) * lognorm_cdf(t, mt, st)
             for t in range(TMAX + 1)]
        routine_mean = w * mc * math.exp(0.5 * sc * sc) + (1.0 - w) * mt * math.exp(0.5 * st * st)
    H = [unif_cdf(float(t), A_H, bh) for t in range(TMAX + 1)]
    FD = [(1.0 - q) * F[t] + q * H[t] for t in range(TMAX + 1)]
    mix_mean = (1.0 - q) * routine_mean + q * 0.5 * (A_H + bh)

    # P(j + D <= T) with j uniform on {0..6}
    def P(T):
        return sum(FD[T - j] for j in range(7)) / 7.0

    cum = [P(6 + 7 * k) for k in range(5)]        # k = 0..4
    u0 = 1.0 - cum[0]
    l = [cum[k] - cum[k - 1] for k in range(1, 5)]
    s_ = [1.0 - cum[k] for k in range(1, 5)]
    return u0, l, s_, routine_mean, mix_mean


def run_mc(metric, n, seed):
    rng = random.Random(seed)
    U, L, S, RM, MM = [], [[] for _ in range(4)], [[] for _ in range(4)], [], []
    for _ in range(n):
        u0, l, s_, rmean, mmean = draw_profile(rng, metric)
        # identities, pointwise, on every draw
        assert abs(u0 - (sum(l) + s_[3])) < 1e-12
        for k in range(4):
            assert abs(s_[k] - (u0 - sum(l[:k + 1]))) < 1e-12
        assert u0 >= s_[0] >= s_[1] >= s_[2] >= s_[3] >= -1e-15
        U.append(u0)
        for k in range(4):
            L[k].append(l[k]); S[k].append(s_[k])
        RM.append(rmean); MM.append(mmean)
    return U, L, S, RM, MM


def pct(sorted_vals, p):
    n = len(sorted_vals)
    idx = (p / 100.0) * (n - 1)
    lo = int(math.floor(idx)); hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (idx - lo) * (sorted_vals[hi] - sorted_vals[lo])


def qvec(vals):
    sv = sorted(vals)
    return [pct(sv, p) for _, p in QLEVELS]


rule("SECTION 5  Monte Carlo over parameter uncertainty")
print("  %d replicates, seed %d; the delay probabilities are evaluated ANALYTICALLY inside each"
      % (N_DRAWS, SEED))
print("  replicate, so the only Monte Carlo noise is over the priors, not over individual cases.")

RESULT = {}
for metric in ("cases", "deaths"):
    U, L, S, RM, MM = run_mc(metric, N_DRAWS, SEED + (0 if metric == "cases" else 1))
    RESULT[metric] = dict(U=U, L=L, S=S,
                          routine_mean=sum(RM) / len(RM), mix_mean=sum(MM) / len(MM))
    print("\n  %-7s routine mean delay %.2f d   full-mixture mean delay %.2f d"
          % (metric, RESULT[metric]["routine_mean"], RESULT[metric]["mix_mean"]))

rule("SECTION 5b  level check against the external benchmarks")
print("  Chowell et al. (North Kivu 2018-19): mean reporting delay 11.6 d (95% CI 11.3-11.9).")
print("    this run, DRC cases: routine %.2f d, mixture %.2f d"
      % (RESULT["cases"]["routine_mean"], RESULT["cases"]["mix_mean"]))
print("    (2026-10-13 run: routine 10.08 d, mixture 12.29 d)")
print("  epiforecasts.io BVD nowcast (data to 6 Sep 2026, re-fetched 2026-10-20 and unchanged):")
print("    onset-to-report mean ~4 d, onset-to-death mean ~13 d. Report-AS-CONFIRMED sits")
print("    downstream of those, so a routine case mean of ~10 d and a death mean of ~17 d are")
print("    consistent. No current-outbreak count is taken from that page.")
print("  DRC deaths: routine %.2f d, mixture %.2f d -- longer, as death ascertainment runs"
      % (RESULT["deaths"]["routine_mean"], RESULT["deaths"]["mix_mean"]))
print("    through post-mortem swab -> burial team -> laboratory -> consolidation.")


# --------------------------------------------------------------------------------------
# SECTION 6 -- published quantiles, median coherence, CSV
# --------------------------------------------------------------------------------------

rule("SECTION 6  published quantiles and median coherence")

ROWS = []
SUMMARY = {}
for metric in ("cases", "deaths"):
    U, L, S = RESULT[metric]["U"], RESULT[metric]["L"], RESULT[metric]["S"]
    qU = qvec(U)
    qL = [qvec(L[k]) for k in range(4)]
    qS_raw = [qvec(S[k]) for k in range(4)]

    MED = QLEVELS.index(("median", 50))
    u0_med = round(qU[MED], 3)
    l_med = [round(qL[k][MED], 3) for k in range(4)]

    # The median of a difference is not the difference of medians. Shift each still_unreported
    # row bodily so that the WRITTEN medians satisfy the identity exactly at 3 dp, keeping the
    # Monte Carlo interval widths.
    qS = []
    shifts = []
    for k in range(4):
        target = round(u0_med - sum(l_med[:k + 1]), 3)
        shift = target - qS_raw[k][MED]
        shifts.append(shift)
        qS.append([min(1.0, max(0.0, v + shift)) for v in qS_raw[k]])

    # re-impose, at every quantile level: s_1 <= u0 and s_k non-increasing in k
    for col in range(len(QLEVELS)):
        prev = qU[col]
        for k in range(4):
            if qS[k][col] > prev:
                qS[k][col] = prev
            prev = qS[k][col]

    print("\n  %s: raw MC medians  u0 %.4f | l %s | s %s"
          % (metric, qU[MED], ["%.4f" % qL[k][MED] for k in range(4)],
             ["%.4f" % qS_raw[k][MED] for k in range(4)]))
    print("      median-coherence shifts applied to still_unreported: %s"
          % ["%+.4f" % s for s in shifts])

    SUMMARY[metric] = dict(u0=u0_med, u0_lo=qU[0], u0_hi=qU[-1], l=l_med,
                           s=[round(qS[k][MED], 3) for k in range(4)],
                           s4_lo=qS[3][0], s4_hi=qS[3][-1])

    def row(quantity, horizon, hwe, qs):
        return ([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), CWE.isoformat(),
                 COUNTRY, metric, quantity, horizon, hwe.isoformat()]
                + ["%.3f" % max(0.0, min(1.0, v)) for v in qs])

    ROWS.append(row("unreported_this_week", "0", CWE, qU))
    for k in range(4):
        ROWS.append(row("late_report_fraction", "+%d" % (k + 1), HORIZON_WEEK_ENDINGS[k], qL[k]))
    for k in range(4):
        ROWS.append(row("still_unreported_fraction", "+%d" % (k + 1), HORIZON_WEEK_ENDINGS[k], qS[k]))

assert len(ROWS) == 18

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
# CRLF line endings, matching every previous file in forecasts/future_underreporting/
with open(OUT_CSV, "w", newline="") as fh:
    fh.write(HEADER + "\r\n")
    w = csv.writer(fh, lineterminator="\r\n")
    for r in ROWS:
        w.writerow(r)
print("\n  wrote %s" % OUT_CSV)

rule("SECTION 6b  results")
print("  %-7s %-26s %s" % ("metric", "quantity", "median (90% PI)"))
for metric in ("cases", "deaths"):
    S_ = SUMMARY[metric]
    print("  %-7s %-26s %.3f  (%.3f - %.3f)" % (metric, "unreported_this_week",
                                                S_["u0"], S_["u0_lo"], S_["u0_hi"]))
    print("  %-7s %-26s %s" % ("", "late_report +1..+4", ["%.3f" % v for v in S_["l"]]))
    print("  %-7s %-26s %s" % ("", "still_unreported +1..+4", ["%.3f" % v for v in S_["s"]]))
    u0 = S_["u0"]
    print("  %-7s %-26s +1 %.1f%%  within +2 %.1f%%  within +4 %.1f%%  residual %.3f"
          % ("", "share of the gap closed", 100 * S_["l"][0] / u0,
             100 * (u0 - S_["s"][1]) / u0, 100 * (u0 - S_["s"][3]) / u0, S_["s"][3]))


# --------------------------------------------------------------------------------------
# SECTION 7 -- sensitivity
# --------------------------------------------------------------------------------------

rule("SECTION 7  one-block-at-a-time sensitivity (paired stream, 40 000 draws)")
N_SENS = 40000


def sens(metric, overrides, seed):
    saved = {k: PRIORS[k] for k in overrides}
    for k, v in overrides.items():
        PRIORS[k] = (v[0], v[1], PRIORS[k][2], PRIORS[k][3])
    U, L, S, _, _ = run_mc(metric, N_SENS, seed)
    for k, v in saved.items():
        PRIORS[k] = v
    return pct(sorted(U), 50), pct(sorted(S[3]), 50)


for metric, variations in (
    ("cases", [("baseline", {}),
               ("cases_m at 2026-10-13 U(4.70,7.90)", {"cases_m": (4.70, 7.90)}),
               ("cases_m at 2026-10-06 U(4.90,8.20)", {"cases_m": (4.90, 8.20)}),
               ("cases_s at 2026-10-13 U(0.74,1.17)", {"cases_s": (0.74, 1.17)}),
               ("cases_q at 2026-10-13 U(0.035,0.135)", {"cases_q": (0.035, 0.135)}),
               ("b_h at 2026-10-13 U(52,80)", {"b_h": (52.0, 80.0)}),
               ("b_h at van de Kassteele U(42,46)", {"b_h": (42.0, 46.0)})]),
    ("deaths", [("baseline", {}),
                ("m_com at 2026-10-13 U(8.30,12.90)", {"deaths_m_com": (8.30, 12.90)}),
                ("m_cte at 2026-10-13 U(6.60,9.30)", {"deaths_m_cte": (6.60, 9.30)}),
                ("w_com at 2026-10-13 U(0.57,0.72)", {"deaths_w_com": (0.57, 0.72)}),
                ("deaths_q at 2026-10-13 U(0.060,0.185)", {"deaths_q": (0.060, 0.185)}),
                ("b_h at 2026-10-13 U(52,80)", {"b_h": (52.0, 80.0)})])):
    print("\n  %s" % metric)
    sd = SEED + (0 if metric == "cases" else 1)
    base = None
    for label, ov in variations:
        u0, s4 = sens(metric, ov, sd)
        if base is None:
            base = (u0, s4)
            print("    %-40s u0 %.3f            s4 %.3f" % (label, u0, s4))
        else:
            print("    %-40s u0 %.3f (%+.3f)   s4 %.3f (%+.3f)"
                  % (label, u0, u0 - base[0], s4, s4 - base[1]))


# --------------------------------------------------------------------------------------
# SECTION 8 -- implied counts (context only; NOT a count forecast)
# --------------------------------------------------------------------------------------

rule("SECTION 8  implied late counts for context -- NOT a count forecast")
print("  The published series is by REPORT date, so one reported week mixes occurrence weeks.")
print("  Under week-on-week growth G of the eventually-reported occurrence cohort,")
print("      R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ]")
print("  with R_W the EW42 report-date total. EW42 is observed 7 of 7 days, so R_W needs no")
print("  completion for the first time in this run series: R_W = %d cases, %d deaths."
      % (EW42_C, EW42_D))
print("  G is centred 1.00 on [0.85, 1.18]: the realised EW41->EW42 report-date ratios are")
print("  %.3f (cases) and %.3f (deaths) and the EW40->EW42 two-week ratios %.3f and %.3f."
      % (EW42_C / float(EW41_C), EW42_D / float(EW41_D),
         EW42_C / float(EW40_C), EW42_D / float(EW40_D)))

for metric, RW in (("cases", EW42_C), ("deaths", EW42_D)):
    S_ = SUMMARY[metric]
    print("\n  %s (R_W = %d)" % (metric, RW))
    print("    %-10s %10s %12s %14s %14s" % ("G", "cohort", "in EW42", "late +1..+4", "later than +4"))
    for G in (0.85, 1.00, 1.18):
        denom = (1 - S_["u0"]) + sum(S_["l"][k] / G ** (k + 1) for k in range(4)) \
            + S_["s"][3] / G ** 5.5
        I = RW / denom
        print("    %-10.2f %10.0f %12.0f %14.0f %14.0f"
              % (G, I, I * (1 - S_["u0"]), I * sum(S_["l"]), I * S_["s"][3]))

G0 = 1.00
Ic = EW42_C / ((1 - SUMMARY["cases"]["u0"]) + sum(SUMMARY["cases"]["l"][k] / G0 ** (k + 1)
               for k in range(4)) + SUMMARY["cases"]["s"][3] / G0 ** 5.5)
Id = EW42_D / ((1 - SUMMARY["deaths"]["u0"]) + sum(SUMMARY["deaths"]["l"][k] / G0 ** (k + 1)
               for k in range(4)) + SUMMARY["deaths"]["s"][3] / G0 ** 5.5)
print("\n  implied EW42 cohort CFR at G = 1.00: %.1f%% (%.0f deaths / %.0f cases)"
      % (100 * Id / Ic, Id, Ic))
print("  the series' crude cumulative CFR at the anchor is %.1f%% (%d / %d)."
      % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_CASES))


# --------------------------------------------------------------------------------------
# SECTION 9 -- scoring the 2026-10-13 forecast
# --------------------------------------------------------------------------------------

rule("SECTION 9  the 2026-10-13 forecast scored against what has since been observed")

prior = {}
with open(PRIOR_CSV, newline="") as fh:
    for r in csv.DictReader(fh):
        prior[(r["metric"], r["quantity"], r["horizon"])] = r
print("  prior cohort was EW41 (week ending 2026-10-11), anchor 2026-10-10 (Saturday).")
print("  published: cases u0 %s s4 %s | deaths u0 %s s4 %s"
      % (prior[("cases", "unreported_this_week", "0")]["median"],
         prior[("cases", "still_unreported_fraction", "+4")]["median"],
         prior[("deaths", "unreported_this_week", "0")]["median"],
         prior[("deaths", "still_unreported_fraction", "+4")]["median"]))

print("\n  (1) WHAT CAN BE SCORED DIRECTLY: its completion of EW41 from a Saturday anchor.")
print("      It predicted 427.4 cases / 221.1 deaths for the completed EW41, on a mean Sunday")
print("      share of 12.3%% / 15.0%% from EW31-EW40. Realised: %d / %d (errors %+.1f%% / %+.1f%%)."
      % (EW41_C, EW41_D, 100 * (427.4 / EW41_C - 1), 100 * (221.1 / EW41_D - 1)))
sun41_c = SER[dt.date(2026, 10, 11)]["cases"] - SER[dt.date(2026, 10, 10)]["cases"]
sun41_d = SER[dt.date(2026, 10, 11)]["deaths"] - SER[dt.date(2026, 10, 10)]["deaths"]
print("      Sunday 11 Oct actually carried %d cases (%.1f%% of the week) and %d deaths (%.1f%%)"
      % (sun41_c, 100.0 * sun41_c / EW41_C, sun41_d, 100.0 * sun41_d / EW41_D))
print("      -- about 1.6x the historical Sunday share on both metrics. The Sunday-share rule")
print("      UNDERSHOT, where a fortnight ago the comparable rule overshot. Sunday 18 Oct then")
print("      carried 97 of 486 (20.0%). The weekend rhythm has inverted, and this run therefore")
print("      does not rely on a weekend-share completion at all (Section 3b).")

print("\n  (2) Its growth interval was the best-centred of the series. It set G in [0.80, 1.18]")
print("      central 0.95; the realised EW41 -> EW42 report-date ratios are %.3f (cases) and"
      % (EW42_C / float(EW41_C)))
print("      %.3f (deaths), both inside it and straddling the centre." % (EW42_D / float(EW41_D)))

print("\n  (3) Its central case judgement -- that the laboratory had expanded and the delay had")
print("      shortened -- is NOT reversed this week, for the first time in five weeks: the")
print("      indicator points the same way again (throughput +7.9%, positivity -0.47 pp,")
print("      tests/case +3.0%), though ~3x weaker. The damping-to-half rule it introduced is")
print("      kept, and the shortening is not extended.")

print("\n  (4) Its reading of the alert cascade has NOT held. It called EW41 'the strongest")
print("      front-end week of the outbreak' (verification 99.0%, investigation 100% every day)")
print("      and made that the principal reason to shorten m_cases. EW42 gave much of it back:")
print("      verification %.1f%%, investigation %.1f%%, with Ituri suspects left uninvestigated"
      % (V42, I42))
print("      on two days. m_cases moves back up, roughly half-way to the 2026-10-06 midpoint.")

print("\n  (5) Its m_cte lengthening (+6.0%, the largest move of that run) was taken on an")
print("      explicit capacity constraint -- record isolation census 1 066, beds refused at")
print("      Mambasa, 33.1% of North Kivu patients outside standards-compliant structures. All")
print("      three eased within the week (census -3.8%, no repeat bed refusal, 26.6% mean and")
print("      20.2% by 18 Oct). It is partly unwound (-3.3%). The lengthening was defensible on")
print("      the evidence of the day but proved to be a one-week spike.")

print("\n  (6) Its m_com lengthening rested on North Kivu's body carry-over, offset by Ituri. The")
print("      carry-over is still there (40-50/day) and is now explicitly families' refusal; the")
print("      Ituri offset does NOT survive a like-for-like denominator (swabs per published")
print("      burial alert 73.5 -> 71.1%, burials 68.0 -> 67.2%). The attractive EW42 headline of")
print("      '80.4% of bodies awaiting a swab' has no EW41 equivalent and was discarded here as a")
print("      denominator artefact. m_com therefore lengthens a further 1.0% rather than easing.")

print("\n  (7) Its w_com cut to a 0.645 midpoint was well-aimed for EW41 (realised 67.4% on the")
print("      now-complete week) and EW42 came in lower again at %.1f%%, so w_com falls further."
      % (100.0 * COM42 / (COM42 + CTE42)))

print("\n  (8) Its q_cases cut (range U(0.035,0.135), midpoint 0.085) rested on the")
print("      running-median bound collapsing to 0.043. The bound has doubled to %.3f in a week"
      % (cs / float(C42)))
print("      whose Saturday-to-Sunday swing was 40 -> 97. The cut is reversed. This is the")
print("      clearest miss of the previous run and the main reason the case tail thickens.")

print("\n  (9) Its claim that the two blank cells came from a stale mirror is only half right.")
print("      The mirror WAS downloaded this run (latest 2026-10-16) and 2026-10-07/08 are still")
print("      blank: the gap is in the mirror itself, not in the sync. A durable pipeline hole.")

print("\n (10) Its b_h upper bound of 80 days is again overtaken (%d days now), and the Ituri"
      % (ANCHOR_DATE - LAST_HARM).days)
print("      'to be allocated' block reappeared on 16 Oct at exactly 493 -- unchanged after a")
print("      fortnight. The harmonisation tail is confirmed, so b_h extends to 88.")

print("\n  NET CHANGE vs 2026-10-13 (published basis):")
for metric in ("cases", "deaths"):
    pu = float(prior[(metric, "unreported_this_week", "0")]["median"])
    ps = float(prior[(metric, "still_unreported_fraction", "+4")]["median"])
    print("    %-7s u0 %.3f -> %.3f (%+.3f)   s4 %.3f -> %.3f (%+.3f)"
          % (metric, pu, SUMMARY[metric]["u0"], SUMMARY[metric]["u0"] - pu,
             ps, SUMMARY[metric]["s"][3], SUMMARY[metric]["s"][3] - ps))


# --------------------------------------------------------------------------------------
# SECTION 10 -- self-check on the written file
# --------------------------------------------------------------------------------------

rule("SECTION 10  self-check on the written CSV")
with open(OUT_CSV, newline="") as fh:
    text = fh.read()
lines = [ln.rstrip("\r") for ln in text.strip("\r\n").split("\n")]
assert text.count("\r\n") == text.count("\n") == 19, "expected 19 CRLF-terminated lines"
assert lines[0] == HEADER, "header mismatch"
body = list(csv.DictReader(lines))
assert len(body) == 18, "expected 18 data rows, got %d" % len(body)
qnames = [n for n, _ in QLEVELS]
ok = True
per = {}
for r in body:
    vals = [float(r[n]) for n in qnames]
    assert all(0.0 <= v <= 1.0 for v in vals), "fraction outside [0,1] in %s" % r
    assert all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)), \
        "quantiles not ascending in %s/%s/%s" % (r["metric"], r["quantity"], r["horizon"])
    per[(r["metric"], r["quantity"], r["horizon"])] = vals
    assert r["country"] == "DRC"
    assert r["forecast_date"] == "2026-10-20" and r["anchor_date"] == "2026-10-18" \
        and r["current_week_ending"] == "2026-10-18"
print("  18 rows, header exact, every fraction in [0,1], every row ascending  OK")

for metric in ("cases", "deaths"):
    u = per[(metric, "unreported_this_week", "0")]
    prev = u
    for k in range(1, 5):
        s_ = per[(metric, "still_unreported_fraction", "+%d" % k)]
        assert all(s_[i] <= prev[i] + 1e-12 for i in range(len(s_))), \
            "still_unreported not non-increasing at some quantile level (%s, +%d)" % (metric, k)
        prev = s_
    print("  %-7s still_unreported non-increasing in k and <= u0 at EVERY quantile level  OK"
          % metric)
    MED = qnames.index("median")
    u0 = u[MED]
    lk = [per[(metric, "late_report_fraction", "+%d" % k)][MED] for k in range(1, 5)]
    s4 = per[(metric, "still_unreported_fraction", "+4")][MED]
    assert abs(u0 - (sum(lk) + s4)) < 5e-4, "median identity fails for %s" % metric
    for k in range(1, 5):
        sk = per[(metric, "still_unreported_fraction", "+%d" % k)][MED]
        assert abs(sk - (u0 - sum(lk[:k]))) < 5e-4, "median identity fails for %s +%d" % (metric, k)
    print("  %-7s median identities  u0 = sum(l) + s4 = %.3f  and  s_k = u0 - sum_{j<=k} l_j  OK"
          % (metric, sum(lk) + s4))

print("\n  CSV: %s" % OUT_CSV)
print("  all checks passed.")
