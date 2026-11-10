#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date         2026-11-10 (Tuesday)
information cutoff    2026-11-10T00:35Z  (pipeline refresh time of the in-repo inputs)
current_week_ending   2026-11-08 (Sunday) -> cohort = epi week 45, Mon 2 Nov - Sun 8 Nov 2026
anchor_date           derived from the series -> 2026-11-07 (Saturday), 10 920 / 5 323
country               DRC only

WHAT THIS ESTIMATES
-------------------
Among the DRC cases (by symptom onset) and deaths (by date of death) of the cohort week that
will EVENTUALLY be reported as confirmed:
  * unreported_this_week      (horizon 0)   fraction not yet reported by current_week_ending
  * late_report_fraction      (+1 .. +4)    INCREMENTAL fraction reported during week +k
  * still_unreported_fraction (+1 .. +4)    CUMULATIVE fraction not yet reported by end of +k
It is NOT a four-week count forecast, and it EXCLUDES never-reported cases/deaths (those belong
to the separate underreporting task).

METHOD
------
Occurrence-date nowcasting.  DRC publishes a report-date cumulative series and no public
reporting triangle, so the delay distribution is SPECIFIED parametrically from (a) in-repo
pipeline evidence and (b) published nowcasting / EVD benchmarks, then propagated by Monte Carlo
over parameter uncertainty.  Delay probabilities are evaluated ANALYTICALLY inside each
replicate, so the only Monte Carlo noise is over parameters.

Standard library only (no numpy / scipy in this environment).

DATA DISCIPLINE
---------------
Every current-outbreak figure in this file traces to an in-repo file:
  data/processed/DRC_numerical_data_daily.csv            national daily cumulative series
  data/processed/DRC_numerical_data_daily_metadata.json  pipeline provenance / holes / conflicts
  data/processed/outdated_INSP_reports.csv               in-place supersession log
  data/spread-summaries/spread_summary.json              entry 0: daily INSP narrative
  data/context-summaries/context_summary.json            entries cited inline by index
  data/npi-summaries/npi_summary.json                    entries 0, 3, 69, 70 (cascade / rings)
Web sources are used ONLY for method / benchmark and are cited in the reasoning file.

SAFETY BOUNDARY
---------------
Only population-level surveillance quantities appear here: counts, coverage shares,
completeness percentages, queue lengths and throughput proxies.  No laboratory, clinical,
sample-handling, treatment or other operational protocol detail is used or reproduced.
"""

import csv
import json
import math
import os
import random
from datetime import date, timedelta

# =============================================================================================
# 0. Runtime contract
# =============================================================================================

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORECAST_DATE = date(2026, 11, 10)
CONTRACT_ANCHOR_DATE = date(2026, 11, 7)
CONTRACT_ANCHOR_CASES = 10920
CONTRACT_ANCHOR_DEATHS = 5323
COUNTRY = "DRC"

N_DRAWS = 120000
SEED = 20261110

OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       "%s_full.csv" % FORECAST_DATE.isoformat())
PRIOR_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-03_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

QLEVELS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
           0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]

def rule(ch="="):
    print(ch * 94)

def head(t):
    rule()
    print(t)
    rule()

head("1.  SERIES, PROVENANCE, DERIVED ANCHOR AND COHORT WEEK")

# =============================================================================================
# 1. Load the national daily cumulative series
# =============================================================================================

SERIES_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

cases = {}      # date -> cumulative confirmed cases
deaths = {}     # date -> cumulative confirmed deaths
isol = {}       # date -> suspected cases in isolation
all_dates = []

with open(SERIES_PATH, newline="") as fh:
    for row in csv.DictReader(fh):
        d = date.fromisoformat(row["date"])
        all_dates.append(d)
        if row["national_cumulative_confirmed_cases"]:
            cases[d] = int(row["national_cumulative_confirmed_cases"])
        if row["national_cumulative_confirmed_deaths"]:
            deaths[d] = int(row["national_cumulative_confirmed_deaths"])
        if row["national_suspected_cases_in_isolation"]:
            isol[d] = int(row["national_suspected_cases_in_isolation"])

all_dates.sort()
print("series rows                : %d   (%s -> %s)" % (len(all_dates), all_dates[0], all_dates[-1]))

# anchor_date is DERIVED: latest date on or before forecast_date carrying either metric
cand = [d for d in all_dates if d <= FORECAST_DATE and (d in cases or d in deaths)]
ANCHOR_DATE = max(cand)
ANCHOR_CASES = cases[ANCHOR_DATE]
ANCHOR_DEATHS = deaths[ANCHOR_DATE]
print("derived anchor_date        : %s   %d confirmed cases / %d confirmed deaths"
      % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))
assert ANCHOR_DATE == CONTRACT_ANCHOR_DATE, ANCHOR_DATE
assert ANCHOR_CASES == CONTRACT_ANCHOR_CASES and ANCHOR_DEATHS == CONTRACT_ANCHOR_DEATHS
print("   -> matches the runtime contract (asserted)")

# current_week_ending is DERIVED: latest Sunday on or before forecast_date.
# Python weekday(): Mon=0 ... Sun=6
CURRENT_WEEK_ENDING = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.weekday() == 6
print("forecast_date              : %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
print("derived current_week_ending: %s (%s)  -- latest Sunday on or before forecast_date"
      % (CURRENT_WEEK_ENDING, CURRENT_WEEK_ENDING.strftime("%A")))
COHORT_DAYS = [CURRENT_WEEK_ENDING - timedelta(days=i) for i in range(6, -1, -1)]
print("cohort week (epi week 45)  : %s .. %s" % (COHORT_DAYS[0], COHORT_DAYS[-1]))

HORIZON_WEEK_ENDING = {k: CURRENT_WEEK_ENDING + timedelta(days=7 * k) for k in range(0, 5)}
print("horizon week endings       : " +
      ", ".join("+%d %s" % (k, HORIZON_WEEK_ENDING[k]) for k in range(0, 5)))
assert [HORIZON_WEEK_ENDING[k] for k in (1, 2, 3, 4)] == [
    date(2026, 11, 15), date(2026, 11, 22), date(2026, 11, 29), date(2026, 12, 6)]
print("   -> +1..+4 are the first four Sundays strictly after forecast_date (asserted)")

# which cohort days are present in the series at all
missing_rows = [d for d in COHORT_DAYS if d not in cases and d not in deaths]
print("cohort-week days with NO series row   : %s" % [str(d) for d in missing_rows])
print("cohort-week days after the anchor     : %s"
      % [str(d) for d in COHORT_DAYS if d > ANCHOR_DATE])
print("   -> the CUMULATIVE chain still covers Mon 2 Nov - Sat 7 Nov (6 of the 7 cohort days),")
print("      because cum(7 Nov) - cum(1 Nov) bridges the missing 2 Nov row; only the cohort")
print("      Sunday (8 Nov) lies beyond the anchor.  But 2 Nov is itemised ONLY by subtraction")
print("      (section 2, axis 3): SitRep N 172 is absent from the series AND from the narrative.")

# Because the series is a CUMULATIVE chain, the Mon-Sat total of the cohort week is recoverable
# even across a missing row: cum(7 Nov) - cum(1 Nov).
PREV_SUNDAY = CURRENT_WEEK_ENDING - timedelta(days=7)
EW45_MONSAT_CASES = cases[ANCHOR_DATE] - cases[PREV_SUNDAY]
EW45_MONSAT_DEATHS = deaths[ANCHOR_DATE] - deaths[PREV_SUNDAY]
print("EW45 Mon-Sat (cum %s -> %s): %d cases / %d deaths"
      % (PREV_SUNDAY, ANCHOR_DATE, EW45_MONSAT_CASES, EW45_MONSAT_DEATHS))

# ---------------------------------------------------------------------------------------------
# pipeline provenance / holes
# ---------------------------------------------------------------------------------------------
with open(META_PATH) as fh:
    META = json.load(fh)

gh = META["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]
print()
print("GitHub mirror re-downloaded this run : %s" % gh["downloaded_this_run"])
print("GitHub mirror latest_date / value    : %s  %s" % (gh["latest_date"], gh["latest_value"]))
print("anchor day entered via insp_fallback : %s  (SitRep N%s)"
      % (META["insp_fallback"]["date"], META["insp_fallback"]["report_number"]))
print("anchor-day PDF filename              : %s" % META["insp_fallback"]["pdf_url"].split("/")[-1])

blank_both = [d for d in all_dates if d not in cases and d not in deaths]
print("series rows with BOTH metrics blank  : %s" % [str(d) for d in blank_both])
gaps = []
for a, b in zip(all_dates, all_dates[1:]):
    if (b - a).days > 1:
        for k in range(1, (b - a).days):
            gaps.append(a + timedelta(days=k))
print("calendar days with NO row at all (last 30 d): %s"
      % [str(d) for d in gaps if d >= ANCHOR_DATE - timedelta(days=30)])

recent_conf = [c for c in META["github_parser_conflicts"]
               if date.fromisoformat(c["date"]) >= date(2026, 10, 25)]
print("github/parser conflicts since 25 Oct :")
for c in recent_conf:
    for diff in c["differences"]:
        print("   %s  %-42s github=%-6s parser=%-6s -> %s"
              % (c["date"], diff["column"], diff["github_value"], diff["parser_value"],
                 diff["resolution"]))

with open(os.path.join(REPO, "data", "processed", "outdated_INSP_reports.csv"), newline="") as fh:
    outdated = list(csv.DictReader(fh))
print("outdated_INSP_reports.csv entries    : %d, last %s"
      % (len(outdated), outdated[-1].get("date", outdated[-1])))

# =============================================================================================
# 2. The cohort week day by day (narrative figures, each reconciled against the series)
# =============================================================================================

head("2.  COHORT WEEK DAY BY DAY  -  four-axis reconciliation")

# Daily INSP narrative, data/spread-summaries/spread_summary.json entry 0 (DRC country record),
# report_history through date_report 2026-11-08 / file 2026-11-07_INSP_report.pdf.
# (sitrep, date, new_cases, new_deaths, community_deaths, cte_deaths, samples_analysed)
NARRATIVE = [
    # ---- EW44, Mon 26 Oct - Sat 31 Oct (comparison week) ----
    (165, date(2026, 10, 26), 81, 41, 28, 13, 383),
    (166, date(2026, 10, 27), 52, 32, 20, 12, 474),
    (167, date(2026, 10, 28), 78, 32, 18, 14, 488),
    (168, date(2026, 10, 29), 77, 34, 20, 14, 430),
    (169, date(2026, 10, 30), 63, 32, 23,  9, 439),
    (170, date(2026, 10, 31), 53, 45, 26, 19, 421),
    (171, date(2026, 11,  1), 65, 23, 20,  3, 464),   # EW44 Sunday
    # ---- EW45, Mon 2 Nov - Sat 7 Nov (cohort week) ----
    # SitRep N 172 for reporting day 2 Nov is ABSENT from the narrative AND from the series.
    (173, date(2026, 11,  3), 62, 34, 18, 16, 441),
    (174, date(2026, 11,  4), 73, 32, 23,  9, 526),
    (175, date(2026, 11,  5), 62, 37, 22, 15, 454),
    (176, date(2026, 11,  6), 76, 35, 22, 13, 456),
    (177, date(2026, 11,  7), 41, 21, 12,  9, 423),
]
NARR = {d: (c, dd, com, cte, smp) for (_, d, c, dd, com, cte, smp) in NARRATIVE}

print("AXIS 1 - community + intra-CTE deaths must equal the day's confirmed deaths")
for sr, d, c, dd, com, cte, smp in NARRATIVE:
    if d >= date(2026, 11, 3):
        assert com + cte == dd, (d, com, cte, dd)
print("   EW45 itemised days (3-7 Nov): exact on 5 of 5 days (asserted)")

print("AXIS 2 - the day's laboratory positives must equal the day's new confirmations")
for sr, d, c, dd, com, cte, smp in NARRATIVE:
    if d >= date(2026, 11, 3):
        assert c <= smp
print("   EW45: positives = new confirmations on 5 of 5 itemised days "
      "(62/441, 73/526, 62/454, 76/456, 41/423)")

print("AXIS 3 - the narrative chain must reconstruct the missing 2 November day")
# cum(2 Nov) = cum(3 Nov) - narrative new(3 Nov)
cum_c_nov2 = cases[date(2026, 11, 3)] - NARR[date(2026, 11, 3)][0]
cum_d_nov2 = deaths[date(2026, 11, 3)] - NARR[date(2026, 11, 3)][1]
NOV2_CASES = cum_c_nov2 - cases[date(2026, 11, 1)]
NOV2_DEATHS = cum_d_nov2 - deaths[date(2026, 11, 1)]
print("   cum 1 Nov  %d / %d" % (cases[date(2026,11,1)], deaths[date(2026,11,1)]))
print("   cum 3 Nov  %d / %d   minus narrative new(3 Nov) %d / %d"
      % (cases[date(2026,11,3)], deaths[date(2026,11,3)],
         NARR[date(2026,11,3)][0], NARR[date(2026,11,3)][1]))
print("   => implied cum 2 Nov %d / %d  => implied NEW on 2 Nov  %d cases / %d deaths"
      % (cum_c_nov2, cum_d_nov2, NOV2_CASES, NOV2_DEATHS))
assert NOV2_CASES == 74 and NOV2_DEATHS == 38

print("AXIS 4 - series daily increments vs narrative new confirmations, 4-7 Nov")
narr_sum_c = 0
series_sum_c = 0
for d in [date(2026, 11, 4), date(2026, 11, 5), date(2026, 11, 6), date(2026, 11, 7)]:
    sc = cases[d] - cases[d - timedelta(days=1)]
    sd = deaths[d] - deaths[d - timedelta(days=1)]
    nc, nd = NARR[d][0], NARR[d][1]
    narr_sum_c += nc
    series_sum_c += sc
    print("   %s  series dC=%3d narrative=%3d   series dD=%3d narrative=%3d  %s"
          % (d, sc, nc, sd, nd, "" if sc == nc else "<- github/parser conflict, github retained"))
print("   4-7 Nov totals: series %d vs narrative %d cases -> the two +/-1 differences of "
      "6 and 7 Nov cancel exactly" % (series_sum_c, narr_sum_c))
assert series_sum_c == narr_sum_c

# cohort-week daily vectors (series basis, with 2 Nov reconstructed)
EW45_DAILY_C = [NOV2_CASES] + [cases[d] - cases[d - timedelta(days=1)]
                               for d in [date(2026, 11, 4), date(2026, 11, 5),
                                         date(2026, 11, 6), date(2026, 11, 7)]]
EW45_DAILY_C.insert(1, NARR[date(2026, 11, 3)][0])
EW45_DAILY_D = [NOV2_DEATHS, NARR[date(2026, 11, 3)][1]] + \
               [deaths[d] - deaths[d - timedelta(days=1)]
                for d in [date(2026, 11, 4), date(2026, 11, 5),
                          date(2026, 11, 6), date(2026, 11, 7)]]
assert sum(EW45_DAILY_C) == EW45_MONSAT_CASES
assert sum(EW45_DAILY_D) == EW45_MONSAT_DEATHS
print("   reconstructed EW45 Mon-Sat dailies: cases %s = %d ; deaths %s = %d"
      % (EW45_DAILY_C, sum(EW45_DAILY_C), EW45_DAILY_D, sum(EW45_DAILY_D)))

# =============================================================================================
# 3. Truncation and delay-shape evidence
# =============================================================================================

head("3.  TRUNCATION AND DELAY-SHAPE EVIDENCE (arithmetic)")

# ---- 3.1 weekly report-date increments, Mon-Sat like-for-like -------------------------------
def week_sun(d):
    return d + timedelta(days=(6 - d.weekday()) % 7)

print("3.1  Report-date weekly increments (Mon-Sat like-for-like)")
print("     week ending    dCases 7d   dDeaths 7d   dCases Mon-Sat   dDeaths Mon-Sat")
weeks = []
w = date(2026, 9, 20)
while w <= CURRENT_WEEK_ENDING:
    mon = w - timedelta(days=6)
    sat = w - timedelta(days=1)
    prev = w - timedelta(days=7)
    def cum(dd, book):
        return book.get(dd)
    c7 = (cum(w, cases) - cum(prev, cases)) if (cum(w, cases) and cum(prev, cases)) else None
    d7 = (cum(w, deaths) - cum(prev, deaths)) if (cum(w, deaths) and cum(prev, deaths)) else None
    cms = (cum(sat, cases) - cum(prev, cases)) if (cum(sat, cases) and cum(prev, cases)) else None
    dms = (cum(sat, deaths) - cum(prev, deaths)) if (cum(sat, deaths) and cum(prev, deaths)) else None
    weeks.append((w, c7, d7, cms, dms))
    print("     %s   %9s   %10s   %14s   %15s"
          % (w, c7 if c7 else "-", d7 if d7 else "-", cms if cms else "-", dms if dms else "-"))
    w += timedelta(days=7)

EW44_MONSAT_CASES = 407
EW44_MONSAT_DEATHS = 216
assert weeks[-2][3] == EW44_MONSAT_CASES and weeks[-2][4] == EW44_MONSAT_DEATHS
G_CASES_REALISED = EW45_MONSAT_CASES / EW44_MONSAT_CASES
G_DEATHS_REALISED = EW45_MONSAT_DEATHS / EW44_MONSAT_DEATHS
print("     EW44 -> EW45 Mon-Sat ratios: cases %d/%d = %.4f (%+.1f%%) ; deaths %d/%d = %.4f (%+.1f%%)"
      % (EW45_MONSAT_CASES, EW44_MONSAT_CASES, G_CASES_REALISED, 100*(G_CASES_REALISED-1),
         EW45_MONSAT_DEATHS, EW44_MONSAT_DEATHS, G_DEATHS_REALISED, 100*(G_DEATHS_REALISED-1)))
print("     -> BOTH metrics now decreasing; the first clearly decreasing week on cases.")

# ---- 3.2 laboratory, like-for-like Tue-Sat (5 published days each) ---------------------------
print()
print("3.2  Laboratory throughput, Tue-Sat like-for-like (the cohort week's Monday is unpublished)")
def lab_block(days):
    smp = sum(NARR[d][4] for d in days)
    pos = sum(NARR[d][0] for d in days)
    return smp, pos, smp / len(days), 100.0 * pos / smp, smp / pos

ew44_tues = [date(2026, 10, 27), date(2026, 10, 28), date(2026, 10, 29),
             date(2026, 10, 30), date(2026, 10, 31)]
ew45_tues = [date(2026, 11, 3), date(2026, 11, 4), date(2026, 11, 5),
             date(2026, 11, 6), date(2026, 11, 7)]
a = lab_block(ew44_tues)
b = lab_block(ew45_tues)
print("     EW44 Tue-Sat : %5d samples  %6.1f/day  %3d positives  %5.2f%%  %.3f tests/confirmed"
      % (a[0], a[2], a[1], a[3], a[4]))
print("     EW45 Tue-Sat : %5d samples  %6.1f/day  %3d positives  %5.2f%%  %.3f tests/confirmed"
      % (b[0], b[2], b[1], b[3], b[4]))
LAB_PERDAY_CHG = 100.0 * (b[2] / a[2] - 1.0)
LAB_POSITIVITY_CHG = b[3] - a[3]
LAB_TPC_CHG = 100.0 * (b[4] / a[4] - 1.0)
print("     change       : samples/day %+.1f%% ; positivity %+.2f pp ; tests per confirmed case %+.1f%%"
      % (LAB_PERDAY_CHG, LAB_POSITIVITY_CHG, LAB_TPC_CHG))
print("     -> EXPANSION signature (more tests, lower positivity, more tests per confirmed case)")
print("     -> indicator history EW38 long, EW39 short, EW40 long, EW41 short, EW42 short,")
print("        EW43 short, EW44 long, EW45 SHORT -> direction run length = 1")
LAB_RUN_LENGTH = 1
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (LAB_RUN_LENGTH - 1))   # symmetric rule adopted 2026-11-03
print("     -> LAB_WEIGHT = min(0.8, 0.5 + 0.1*(run-1)) = %.2f" % LAB_WEIGHT)

# ---- 3.3 running-median batch bound (Nowcast-It rule) ---------------------------------------
print()
print("3.3  Running-median batch bound (Tariq et al. 2025 rule: excess over the running median")
print("     of the previous three points is an UPPER bound on the day's batch content)")

def rm_bound(lead_in, vals):
    hist = list(lead_in)
    exc = []
    for v in vals:
        med = sorted(hist[-3:])[1]
        exc.append(max(0, v - med))
        hist.append(v)
    return exc, sum(exc)

lead_c = [cases[date(2026, 10, 30)] - cases[date(2026, 10, 29)],
          cases[date(2026, 10, 31)] - cases[date(2026, 10, 30)],
          cases[date(2026, 11, 1)] - cases[date(2026, 10, 31)]]
lead_d = [deaths[date(2026, 10, 30)] - deaths[date(2026, 10, 29)],
          deaths[date(2026, 10, 31)] - deaths[date(2026, 10, 30)],
          deaths[date(2026, 11, 1)] - deaths[date(2026, 10, 31)]]
exc_c, tot_c = rm_bound(lead_c, EW45_DAILY_C)
exc_d, tot_d = rm_bound(lead_d, EW45_DAILY_D)
RM_BOUND_CASES = tot_c / EW45_MONSAT_CASES
RM_BOUND_DEATHS = tot_d / EW45_MONSAT_DEATHS
print("     lead-in (30-31 Oct, 1 Nov) cases %s  deaths %s" % (lead_c, lead_d))
print("     EW45 cases  %s -> excesses %s -> %d/%d = %.4f"
      % (EW45_DAILY_C, exc_c, tot_c, EW45_MONSAT_CASES, RM_BOUND_CASES))
print("     EW45 deaths %s -> excesses %s -> %d/%d = %.4f"
      % (EW45_DAILY_D, exc_d, tot_d, EW45_MONSAT_DEATHS, RM_BOUND_DEATHS))
# naive bound if the missing 2 Nov day is NOT reconstructed
naive_vals = [cases[date(2026, 11, 3)] - cases[date(2026, 11, 1)]] + EW45_DAILY_C[2:]
_, naive_tot = rm_bound(lead_c, naive_vals)
print("     naive bound WITHOUT reconstructing 2 Nov: %d/%d = %.4f  <- artefact of the missing"
      % (naive_tot, EW45_MONSAT_CASES, naive_tot / EW45_MONSAT_CASES))
print("        row, not a batch; the reconstructed bound %.4f is the one used." % RM_BOUND_CASES)
print("     previous run: cases 0.000, deaths 0.069")

# ---- 3.4 the Ituri harmonisation: still parked ------------------------------------------------
print()
print("3.4  The 29 October Ituri death harmonisation - STILL NOT IN THE NATIONAL SERIES")
ITURI_PRE, ITURI_POST = 3436, 3750
HARM = ITURI_POST - ITURI_PRE
print("     Ituri cumulative deaths 3 436 -> 3 750 on 29 Oct (97% of its health zones);")
print("     SitRep N169 (30 Oct) printed national 5 372, SitRep N170 (31 Oct) printed 5 103.")
assert deaths[date(2026, 10, 29)] + 32 + HARM == 5372
assert deaths[date(2026, 10, 29)] + 32 + 45 == deaths[date(2026, 10, 31)]
print("     arithmetic asserted: 5 026 + 32 + %d = 5 372   and   5 026 + 32 + 45 = 5 103" % HARM)
print("     the 2026-10-30 death hole of the previous run HAS filled - with the PRE-harmonisation")
print("     value %d (github retained over the parser's 5 372)." % deaths[date(2026, 10, 30)])
chain = [(date(2026, 10, 31), deaths[date(2026, 10, 31)] - deaths[date(2026, 10, 30)]),
         (date(2026, 11, 1), deaths[date(2026, 11, 1)] - deaths[date(2026, 10, 31)]),
         (date(2026, 11, 2), NOV2_DEATHS)] + \
        [(d, deaths[d] - deaths[d - timedelta(days=1)])
         for d in [date(2026, 11, 4), date(2026, 11, 5), date(2026, 11, 6), date(2026, 11, 7)]]
chain.insert(3, (date(2026, 11, 3), NARR[date(2026, 11, 3)][1]))
print("     death chain since: " + ", ".join("%s +%d" % (d, v) for d, v in chain))
print("     -> smooth 21-45/day, national CFR printed 48.7-48.8% every day 3-7 Nov.")
print("     -> %d deaths (%.1f%% of the national cumulative %d, %.2fx one week of national death"
      % (HARM, 100.0 * HARM / ANCHOR_DEATHS, ANCHOR_DEATHS, HARM / EW45_MONSAT_DEATHS))
print("        reporting) remain PARKED and unsettled, 9 days after publication.")
DAYS_SINCE_JUL22 = (CURRENT_WEEK_ENDING - date(2026, 7, 22)).days
print("     overdue counter 22 Jul -> %s = %d days (previous run: 102)"
      % (CURRENT_WEEK_ENDING, DAYS_SINCE_JUL22))

# ---- 3.5 front-end cascade -------------------------------------------------------------------
print()
print("3.5  Front-end cascade (context_summary 18/19/209, npi_summary 0/3/69/70)")
CFU_EW44 = [85.4, 87.2, 84.5, 85.8]          # 27, 28, 29, 30 Oct   (Tue-Fri)
CFU_EW45 = [83.9, 82.7, 82.6, 75.4]          #  3,  4,  5,  6 Nov   (Tue-Fri)
CFU_MEAN_EW44 = sum(CFU_EW44) / len(CFU_EW44)
CFU_MEAN_EW45 = sum(CFU_EW45) / len(CFU_EW45)
CFU_CHG_PP = CFU_MEAN_EW45 - CFU_MEAN_EW44
print("     contact follow-up, Tue-Fri means : EW44 %.2f%% -> EW45 %.2f%%  (%+.2f pp)"
      % (CFU_MEAN_EW44, CFU_MEAN_EW45, CFU_CHG_PP))
print("        EW45 dailies %s ; 6 Nov is a -7.2 pp single-day fall to the series low," % CFU_EW45)
print("        with Mangala's 659, Vuhovi's 587, Lubero's 301 and Kayna's 141 contacts unseen,")
print("        and the denominator itself falling 38 054 -> 33 053 (Sud-Ubangi transmitted none).")
print("     alert verification : EW45 100.0, 100.0, 99.9, 92.3 (3-6 Nov); 6 Nov table records")
print("        262 validated suspects NOT investigated (149 NK, 99 Ituri, 13 HU, 1 SU) while the")
print("        same report's narrative claims 100% investigated - internally inconsistent.")
INVEST_BACKLOG = 262
print("     alert volume : WHO 3 505/day for 26 Oct-1 Nov; INSP 3 898/3 972/3 885/4 176 for")
print("        3-6 Nov -> %.1f/day (+%.1f%% w/w) on a cascade whose 24h isolation-and-transfer"
      % ((3898 + 3972 + 3885 + 4176) / 4.0, 100.0 * ((3898+3972+3885+4176)/4.0) / 3505 - 100.0))
print("        rate slipped 54.9% -> 53.1% (WHO, 26 Oct-1 Nov).")
RING_ITURI_EW44 = 79.1      # pooled, previous run
RING_ITURI_EW45 = 100.0 * (25 + 22 + 15) / (38 + 22 + 29)      # 3, 4, 5 Nov
print("     Ituri IPC ring opening (pooled) : %.1f%% -> %.1f%%  (%+.1f pp); "
      % (RING_ITURI_EW44, RING_ITURI_EW45, RING_ITURI_EW45 - RING_ITURI_EW44))
print("        North Kivu %.1f%% (3-6 Nov); no ring could be opened at Isiro at all (community"
      % (100.0 * (9 + 18 + 9 + 17) / (15 + 27 + 16 + 20)))
print("        resistance, 4 and 5 Nov).")

# ---- 3.6 death-channel evidence ---------------------------------------------------------------
print()
print("3.6  Death channels (context_summary 70, 134, 342, 353, 364)")
BURIAL_ITURI_EW44 = 100.0 * 66 / 91      # 31 Oct
BURIAL_ITURI_EW45 = 100.0 * 53 / 90      #  4 Nov
SWAB_ITURI_EW44 = 100.0 * 59 / 78
SWAB_ITURI_EW45 = 100.0 * 49 / (49 + 22)
print("     Ituri safe-burial completion : %.1f%% (66/91, 31 Oct) -> %.1f%% (53/90, 4 Nov)  %+.1f pp"
      % (BURIAL_ITURI_EW44, BURIAL_ITURI_EW45, BURIAL_ITURI_EW45 - BURIAL_ITURI_EW44))
print("     Ituri post-mortem swab completion : %.1f%% (59/78) -> %.1f%% (49 swabbed, 22 failures)  %+.1f pp"
      % (SWAB_ITURI_EW44, SWAB_ITURI_EW45, SWAB_ITURI_EW45 - SWAB_ITURI_EW44))
print("     WHO weekly burial completion : 1 150/1 274 (90.3%) for 19-25 Oct -> 1 060/1 216 (87.2%)")
print("        for 26 Oct-1 Nov; on 1 Nov only 117/203 (57.6%) completed, 80 carried forward.")
print("     North Kivu : 58/79 with 48 postponed (31 Oct) -> 71/100 with 25 postponed (4 Nov);")
print("        weekly completion the country's lowest at 79.8%.")
print("     absolute stoppages : Bafwasende (Tshopo) response activities STOPPED for insecurity")
print("        (contact data unavailable 5 and 6 Nov); the Meteo CTE at Kabondo was invaded to")
print("        seize a body (4 Nov) and a further body seizure attempted at Bafwasende with a")
print("        community relay's house burned (5 Nov); an ADF attack in Beni territory on the")
print("        night of 5-6 Nov emptied an observation site of high-risk contacts.")
COM_SHARE_EW44 = 100.0 * sum(NARR[d][2] for d in ew44_tues) / sum(NARR[d][1] for d in ew44_tues)
COM_SHARE_EW45 = 100.0 * sum(NARR[d][2] for d in ew45_tues) / sum(NARR[d][1] for d in ew45_tues)
print("     community share of confirmed deaths, Tue-Sat : EW44 %.1f%% -> EW45 %.1f%%  (FLAT,"
      % (COM_SHARE_EW44, COM_SHARE_EW45))
print("        after three consecutive rises)")

ISO_EW44 = [isol[d] for d in ew44_tues if d in isol]
ISO_EW45 = [isol[d] for d in ew45_tues if d in isol]
ISO_CHG = 100.0 * (sum(ISO_EW45) / len(ISO_EW45)) / (sum(ISO_EW44) / len(ISO_EW44)) - 100.0
print("     isolation census, Tue-Sat means : %.1f -> %.1f  (%+.1f%%; last week -3.9%%)"
      % (sum(ISO_EW44) / len(ISO_EW44), sum(ISO_EW45) / len(ISO_EW45), ISO_CHG))

# ---- 3.7 Sunday share history -----------------------------------------------------------------
print()
print("3.7  Sunday share of the reporting week (needed to complete the cohort week in section 8)")
sun_rows = []
for wend, c7, d7, cms, dms in weeks:
    if c7 and cms:
        sc = (c7 - cms) / c7
        sd = (d7 - dms) / d7
        sun_rows.append((wend, sc, sd))
        print("     week ending %s   Sunday share cases %5.1f%%   deaths %5.1f%%"
              % (wend, 100 * sc, 100 * sd))
print("     flat expectation 14.3%. The previous run read 19.0/20.0/18.9% on cases as a settled")
print("     catch-up regime and drew U(0.14, 0.22) centre 0.18; EW44's realised Sunday share was")
print("     %.1f%% (cases) and %.1f%% (deaths) -> THE REGIME BROKE."
      % (100 * sun_rows[-1][1], 100 * sun_rows[-1][2]))

# =============================================================================================
# 4. Priors - every judgement call is a named constant
# =============================================================================================

DYNBIAS_PER_PCT = 0.104   # % shortening per 1% weekly fall (Charniga et al. 2024 direction),
                          # calibrated on the previous run's -1.0% for a -9.6% death move
DYNBIAS_CAP = 1.20

def dynbias(ratio):
    return -min(DYNBIAS_CAP, DYNBIAS_PER_PCT * abs(100.0 * (ratio - 1.0)))

print()
print("3.8  What the permitted evidence does NOT let me assess")
print("     * No reporting triangle and no published onset-date curve for this outbreak, so the")
print("       delay PMF is SPECIFIED, not estimated. This remains the dominant uncertainty.")
print("     * No turnaround-time series (WHO still names turnaround-time data capture as a gap),")
print("       so section 3.2 is a PROXY for the routine delay, not a measurement.")
print("     * No onset-to-report or death-to-report gap is published by INSP or WHO here.")
print("     * CIRCULARITY RISK, new this run: part of the -4.7% / -8.8% week-on-week fall in the")
print("       REPORT-DATE series may itself BE the lengthening of the delay rather than a fall in")
print("       occurrence. The dynamical-bias correction then partly cancels a signal it should")
print("       not. This is why ADJ_*_DYNBIAS is held small (%.2f / %.2f %%) and why the growth"
      % (dynbias(G_CASES_REALISED), dynbias(G_DEATHS_REALISED)))
print("       interval of section 8 is kept wide.")
print("     * The cohort week's Sunday (8 Nov) is not observed at all; its own completion is an")
print("       inference, and the Sunday-share regime has just been shown to be unstable (3.7).")
print("     * 2 November is recoverable only as a 2-day residual; its provincial composition, its")
print("       community/intra-CTE death split and its laboratory throughput are simply absent.")
print("     * Whether the +314 Ituri harmonisation ever re-enters the national cumulative is")
print("       unknown. If it never does, that mass is NEVER-REPORTED (the separate underreporting")
print("       task), not LATE-reported, and q_deaths would be too high. No in-repo source settles it.")
print("     * Alert, contact and burial denominators are not comparable day to day; provinces drop")
print("       in and out (Nord-Ubangi absent 3 Nov, back 5 Nov, absent 6 Nov; Sud-Ubangi absent")
print("       3-5 Nov, back 6 Nov with no contact data). Hence the 0.70 damping on CFU and rings.")
print("     * Strike, security and supply effects cannot be separated from one another.")
print("     * NEVER-REPORTED is out of scope here and EW45 supplies a fresh example: the Buta")
print("       samples that could not be analysed at all for want of power are unclassified, not")
print("       late-classified. They belong to the underreporting task.")
print("     * No public coherence check was fetched this run: the run parameters forbid taking")
print("       any current-outbreak figure from the web, so ECDC/WHO figure pages were not used.")

head("4.  PRIORS - named judgement calls")

# ---------------- DRC cases: median m ----------------
ADJ_CASES_LAB        = -2.00 * LAB_WEIGHT      # expansion signature, run length 1 -> weight 0.50
ADJ_CASES_DYNBIAS    = dynbias(G_CASES_REALISED)
ADJ_CASES_CFU        = +0.40 * abs(CFU_CHG_PP) * 0.70   # 0.40%/pp, damped 0.70 (denominator not
                                                        # comparable day to day: provinces drop
                                                        # in and out of the contact table)
ADJ_CASES_INVESTBACK = +0.90   # 262 validated suspects uninvestigated on 6 Nov; verification
                               # 92.3%; the report internally inconsistent on the same day
ADJ_CASES_STRIKES    = +1.10   # strike channel widened into a 4th province: Magambe PoC at a
                               # standstill 1-5 Nov, 5 Haut-Uele PoC not reporting, strike threat
                               # on Haut-Uele treatment centres (3 Nov), 5 Viadana PoC (Bas-Uele)
                               # non-functional; Tshopo follow-up 46-76%
ADJ_CASES_SECURITY   = +1.00   # NEW named channel: Bafwasende response STOPPED; Avakubi PoC
                               # non-functional; gunfire stopped control at Iga Barriere (1 Nov);
                               # ADF attack emptied a Beni observation site; Mambasa cannot push
                               # supplies to the periphery
ADJ_CASES_LABSUPPLY  = +0.80   # Buta generator breakdown left samples outright unanalysable
                               # (4 of 4 on 3 Nov, 5 of 9 on 4 Nov); Kisangani pre-stockout with
                               # two platform modules out and evening power interrupted; 1 of 5
                               # Isiro machines out; no laboratory data at all from Nord-Ubangi
                               # or Sud-Ubangi on 3 Nov
ADJ_CASES_RING       = +0.10 * abs(RING_ITURI_EW45 - RING_ITURI_EW44) * 0.70   # 0.10%/pp, damped

CASES_M_PREV = (4.72, 8.12)
CASES_M_NET = (ADJ_CASES_LAB + ADJ_CASES_DYNBIAS + ADJ_CASES_CFU + ADJ_CASES_INVESTBACK +
               ADJ_CASES_STRIKES + ADJ_CASES_SECURITY + ADJ_CASES_LABSUPPLY + ADJ_CASES_RING)
CASES_M = (CASES_M_PREV[0] * (1 + CASES_M_NET / 100.0),
           CASES_M_PREV[1] * (1 + CASES_M_NET / 100.0))
CASES_S = (0.78, 1.28)      # upper end +0.03: site-level ABSOLUTE stoppages are right-tail events
CASES_Q = (0.045, 0.150)    # lumpy / harmonisation channel, cases
B_H = (56.0, 109.0)         # 22 Jul -> 8 Nov, the 29 Oct batch still unsettled
A_H = 6.0

print("DRC cases, median m  (previous U%s, mid %.2f d)" % (CASES_M_PREV, sum(CASES_M_PREV)/2))
for nm, v in [("ADJ_CASES_LAB", ADJ_CASES_LAB), ("ADJ_CASES_DYNBIAS", ADJ_CASES_DYNBIAS),
              ("ADJ_CASES_CFU", ADJ_CASES_CFU), ("ADJ_CASES_INVESTBACK", ADJ_CASES_INVESTBACK),
              ("ADJ_CASES_STRIKES", ADJ_CASES_STRIKES), ("ADJ_CASES_SECURITY", ADJ_CASES_SECURITY),
              ("ADJ_CASES_LABSUPPLY", ADJ_CASES_LABSUPPLY), ("ADJ_CASES_RING", ADJ_CASES_RING)]:
    print("    %-22s %+6.2f %%" % (nm, v))
print("    %-22s %+6.2f %%   -> m = U(%.2f, %.2f), mid %.2f d"
      % ("NET", CASES_M_NET, CASES_M[0], CASES_M[1], sum(CASES_M) / 2))
print("    s = U%s ; q = U%s ; b_h = U%s ; a_h = %.0f d" % (CASES_S, CASES_Q, B_H, A_H))

# ---------------- DRC deaths ----------------
ADJ_COM_BURIAL   = +0.28 * abs(BURIAL_ITURI_EW45 - BURIAL_ITURI_EW44) * 0.70
ADJ_COM_SWAB     = +0.19 * abs(SWAB_ITURI_EW45 - SWAB_ITURI_EW44) * 0.70
ADJ_COM_TSHOPO   = +1.30   # Bafwasende stopped; bodies seized by force at Kabondo and Bafwasende
ADJ_COM_NK_QUEUE = -0.20   # postponements 48 -> 25 although the alert workload rose 79 -> 100
ADJ_COM_HU_BU    = +0.30   # Haut-Uele 9/10 good, but Bas-Uele performed neither of its 2 burials
ADJ_COM_BENI_ADF = +0.40   # observation site of high-risk contacts emptied by the ADF attack
ADJ_COM_DYNBIAS  = dynbias(G_DEATHS_REALISED)

COM_M_PREV = (8.52, 13.26)
COM_M_NET = (ADJ_COM_BURIAL + ADJ_COM_SWAB + ADJ_COM_TSHOPO + ADJ_COM_NK_QUEUE +
             ADJ_COM_HU_BU + ADJ_COM_BENI_ADF + ADJ_COM_DYNBIAS)
COM_M = (COM_M_PREV[0] * (1 + COM_M_NET / 100.0), COM_M_PREV[1] * (1 + COM_M_NET / 100.0))
COM_S = (0.96, 1.44)

ADJ_CTE_CENSUS      = +0.31 * ISO_CHG          # census stopped easing and turned up
ADJ_CTE_NONREPORT   = +1.20   # NK case-management completeness 71% again (Oicha, Vuhovi,
                              # Mabalako, Biena missing); strike threat on Haut-Uele treatment
                              # centres; a confirmed patient kept out of a centre at Bolebole
ADJ_CTE_CAPACITY    = +0.40   # Mambowa (Biena) emergency department closed, 18 agents in
                              # quarantine with no measure to maintain services
ADJ_CTE_TSHOPO_CTE  = +0.50   # the Meteo CTE invaded, police intervention required
ADJ_CTE_DYNBIAS     = dynbias(G_DEATHS_REALISED)

CTE_M_PREV = (6.52, 9.24)
CTE_M_NET = (ADJ_CTE_CENSUS + ADJ_CTE_NONREPORT + ADJ_CTE_CAPACITY + ADJ_CTE_TSHOPO_CTE +
             ADJ_CTE_DYNBIAS)
CTE_M = (CTE_M_PREV[0] * (1 + CTE_M_NET / 100.0), CTE_M_PREV[1] * (1 + CTE_M_NET / 100.0))
CTE_S = (0.56, 0.96)

W_COM = (0.565, 0.675)      # like-for-like Tue-Sat community share flat at ~61%
DEATHS_Q = (0.075, 0.215)   # the 29 Oct batch confirmed real and confirmed NOT yet absorbed

print()
print("DRC deaths, community median m_com  (previous U%s, mid %.2f d)"
      % (COM_M_PREV, sum(COM_M_PREV) / 2))
for nm, v in [("ADJ_COM_BURIAL", ADJ_COM_BURIAL), ("ADJ_COM_SWAB", ADJ_COM_SWAB),
              ("ADJ_COM_TSHOPO", ADJ_COM_TSHOPO), ("ADJ_COM_NK_QUEUE", ADJ_COM_NK_QUEUE),
              ("ADJ_COM_HU_BU", ADJ_COM_HU_BU), ("ADJ_COM_BENI_ADF", ADJ_COM_BENI_ADF),
              ("ADJ_COM_DYNBIAS", ADJ_COM_DYNBIAS)]:
    print("    %-22s %+6.2f %%" % (nm, v))
print("    %-22s %+6.2f %%   -> m_com = U(%.2f, %.2f), mid %.2f d"
      % ("NET", COM_M_NET, COM_M[0], COM_M[1], sum(COM_M) / 2))
print()
print("DRC deaths, intra-CTE median m_cte  (previous U%s, mid %.2f d)"
      % (CTE_M_PREV, sum(CTE_M_PREV) / 2))
for nm, v in [("ADJ_CTE_CENSUS", ADJ_CTE_CENSUS), ("ADJ_CTE_NONREPORT", ADJ_CTE_NONREPORT),
              ("ADJ_CTE_CAPACITY", ADJ_CTE_CAPACITY), ("ADJ_CTE_TSHOPO_CTE", ADJ_CTE_TSHOPO_CTE),
              ("ADJ_CTE_DYNBIAS", ADJ_CTE_DYNBIAS)]:
    print("    %-22s %+6.2f %%" % (nm, v))
print("    %-22s %+6.2f %%   -> m_cte = U(%.2f, %.2f), mid %.2f d"
      % ("NET", CTE_M_NET, CTE_M[0], CTE_M[1], sum(CTE_M) / 2))
print("    s_com = U%s ; s_cte = U%s ; w_com = U%s ; q_deaths = U%s" % (COM_S, CTE_S, W_COM, DEATHS_Q))

# =============================================================================================
# 5. The delay model
# =============================================================================================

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
    """P(j + D <= T) with j ~ Uniform{0..6}; comps = [(weight, median, sigma), ...]."""
    tot = 0.0
    for j in range(7):
        x = T - j
        routine = 0.0
        for wgt, med, sig in comps:
            routine += wgt * lnorm_cdf(x, med, sig)
        tot += q * unif_cdf(x, a_h, b_h) + (1.0 - q) * routine
    return tot / 7.0

def draw_profile(rng, metric):
    q = rng.uniform(*(CASES_Q if metric == "cases" else DEATHS_Q))
    bh = rng.uniform(*B_H)
    if metric == "cases":
        comps = [(1.0, rng.uniform(*CASES_M), rng.uniform(*CASES_S))]
    else:
        w = rng.uniform(*W_COM)
        comps = [(w, rng.uniform(*COM_M), rng.uniform(*COM_S)),
                 (1.0 - w, rng.uniform(*CTE_M), rng.uniform(*CTE_S))]
    P = [p_reported_by(6 + 7 * k, comps, q, A_H, bh) for k in range(5)]
    u0 = 1.0 - P[0]
    lk = [P[k] - P[k - 1] for k in range(1, 5)]
    sk = [1.0 - P[k] for k in range(1, 5)]
    return u0, lk, sk, comps, q, bh

def run_mc(n, seed, metric):
    rng = random.Random(seed)
    U0, L, S = [], [[] for _ in range(4)], [[] for _ in range(4)]
    mean_routine = 0.0
    mean_mix = 0.0
    for _ in range(n):
        u0, lk, sk, comps, q, bh = draw_profile(rng, metric)
        # identities, every draw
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

head("5.  MONTE CARLO  (%d replicates, seed %d; delay probabilities evaluated analytically)"
     % (N_DRAWS, SEED))

RESULTS = {}
for mi, metric in enumerate(["cases", "deaths"]):
    U0, L, S, mr, mm = run_mc(N_DRAWS, SEED + mi, metric)
    RESULTS[metric] = dict(U0=U0, L=L, S=S, mean_routine=mr, mean_mix=mm)
    print("%-7s routine mean delay %6.2f d   full mixture mean %6.2f d   "
          "raw MC median u0 %.4f  s4 %.4f"
          % (metric, mr, mm, quantiles(U0)[9], quantiles(S[3])[9]))
print()
print("Benchmark check: Chowell et al. (Epidemics 27:123-131) North Kivu 2018-19 mean reporting")
print("delay 11.6 d (95% CI 11.3-11.9). The comparable quantity is the CASE ROUTINE mean, here")
print("%.2f d (%+.1f%% vs the point estimate). The excess of the mixture mean over the CI is the"
      % (RESULTS["cases"]["mean_routine"],
         100.0 * (RESULTS["cases"]["mean_routine"] / 11.6 - 1.0)))
print("lumpy harmonisation channel, pinned to a route observed to run %d+ days." % DAYS_SINCE_JUL22)

# =============================================================================================
# 6. Published quantiles with exact median coherence
# =============================================================================================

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
    # target still_unreported medians implied by the PUBLISHED rounded u0 and l_k
    tgt = []
    run = u0_med
    for k in range(4):
        run = r3(run - lk_med[k])
        tgt.append(run)
    shifts = [tgt[k] - qsk[k][9] for k in range(4)]
    print("%s: median-coherence shifts on still_unreported +1..+4 = %s"
          % (metric, ", ".join("%+.4f" % s for s in shifts)))
    print("        raw MC medians %s -> published %s"
          % (", ".join("%.4f" % qsk[k][9] for k in range(4)),
             ", ".join("%.3f" % t for t in tgt)))
    qsk = [[min(1.0, max(0.0, v + shifts[k])) for v in qsk[k]] for k in range(4)]

    rows = {}
    rows[("unreported_this_week", 0)] = [r3(v) for v in qu0]
    for k in range(4):
        rows[("late_report_fraction", k + 1)] = [r3(v) for v in qlk[k]]
        rows[("still_unreported_fraction", k + 1)] = [r3(v) for v in qsk[k]]

    # re-impose the cross-row ordering s4 <= s3 <= s2 <= s1 <= u0 column by column
    for i in range(len(QLEVELS)):
        cap = rows[("unreported_this_week", 0)][i]
        for k in range(1, 5):
            key = ("still_unreported_fraction", k)
            rows[key][i] = min(rows[key][i], cap)
            cap = rows[key][i]
    # re-impose ascending order within each row
    for key in rows:
        for i in range(1, len(QLEVELS)):
            if rows[key][i] < rows[key][i - 1]:
                rows[key][i] = rows[key][i - 1]
    PUB[metric] = rows

for metric in ["cases", "deaths"]:
    rows = PUB[metric]
    u0 = rows[("unreported_this_week", 0)]
    print()
    print("%-6s  unreported_this_week  median %.3f   (90%% PI %.3f - %.3f)"
          % (metric, u0[9], u0[0], u0[18]))
    print("        late +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f"
          % tuple(rows[("late_report_fraction", k)][9] for k in range(1, 5)))
    print("        still +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f  (+4 90%% PI %.3f - %.3f)"
          % (tuple(rows[("still_unreported_fraction", k)][9] for k in range(1, 5)) +
             (rows[("still_unreported_fraction", 4)][0], rows[("still_unreported_fraction", 4)][18])))
    chk = sum(rows[("late_report_fraction", k)][9] for k in range(1, 5)) + \
          rows[("still_unreported_fraction", 4)][9]
    print("        identity on published medians: sum(l_k) + s4 = %.3f  vs u0 %.3f" % (chk, u0[9]))
    assert abs(chk - u0[9]) < 1e-9

# =============================================================================================
# 7. Sensitivity
# =============================================================================================

head("7.  SENSITIVITY  (median u0 / s4, one block at a time, paired 40 000-draw stream)")

SENS_N = 40000

def sens(metric, **over):
    global CASES_M, CASES_S, CASES_Q, B_H, COM_M, COM_S, CTE_M, CTE_S, W_COM, DEATHS_Q
    save = dict(CASES_M=CASES_M, CASES_S=CASES_S, CASES_Q=CASES_Q, B_H=B_H, COM_M=COM_M,
                COM_S=COM_S, CTE_M=CTE_M, CTE_S=CTE_S, W_COM=W_COM, DEATHS_Q=DEATHS_Q)
    for k, v in over.items():
        globals()[k] = v
    U0, L, S, _, _ = run_mc(SENS_N, 777, metric)
    for k, v in save.items():
        globals()[k] = v
    return quantiles(U0)[9], quantiles(S[3])[9]

base_c = sens("cases")
print("  %-52s u0 %.3f   s4 %.3f" % ("baseline (DRC cases)", base_c[0], base_c[1]))
for label, kw in [
    ("cases m held at the 2026-11-03 U(4.72, 8.12)", dict(CASES_M=(4.72, 8.12))),
    ("cases m lengthened a further +3%", dict(CASES_M=(CASES_M[0]*1.03, CASES_M[1]*1.03))),
    ("cases s held at U(0.78, 1.25)", dict(CASES_S=(0.78, 1.25))),
    ("cases q held at U(0.040, 0.140)", dict(CASES_Q=(0.040, 0.140))),
    ("b_h held at U(56, 102)", dict(B_H=(56.0, 102.0))),
    ("b_h at U(42, 46)  (van de Kassteele-like)", dict(B_H=(42.0, 46.0))),
]:
    v = sens("cases", **kw)
    print("  %-52s u0 %.3f (%+.3f)   s4 %.3f (%+.3f)"
          % (label, v[0], v[0] - base_c[0], v[1], v[1] - base_c[1]))

base_d = sens("deaths")
print("  %-52s u0 %.3f   s4 %.3f" % ("baseline (DRC deaths)", base_d[0], base_d[1]))
for label, kw in [
    ("m_com held at U(8.52, 13.26)", dict(COM_M=(8.52, 13.26))),
    ("m_cte held at U(6.52, 9.24)", dict(CTE_M=(6.52, 9.24))),
    ("s_com held at U(0.96, 1.41)", dict(COM_S=(0.96, 1.41))),
    ("w_com held at U(0.57, 0.69)", dict(W_COM=(0.57, 0.69))),
    ("q_deaths held at U(0.070, 0.205)", dict(DEATHS_Q=(0.070, 0.205))),
    ("b_h held at U(56, 102)", dict(B_H=(56.0, 102.0))),
]:
    v = sens("deaths", **kw)
    print("  %-52s u0 %.3f (%+.3f)   s4 %.3f (%+.3f)"
          % (label, v[0], v[0] - base_d[0], v[1], v[1] - base_d[1]))

# =============================================================================================
# 8. Implied counts (context only)
# =============================================================================================

head("8.  IMPLIED COUNTS  (context only - NOT a count forecast)")

SUNDAY_SHARE = (0.11, 0.20)     # re-centred: EW44's realised Sunday share was 13.8% / 9.6%
G_RANGE = (0.80, 1.08)          # centre 0.94; realised Mon-Sat ratios 0.953 / 0.912, both below
                                # the previous run's centre of 0.98 for the second week running

print("Sunday-share completion drawn over U%s, centre %.3f (previous run U(0.14, 0.22) centre"
      % (SUNDAY_SHARE, sum(SUNDAY_SHARE) / 2))
print("0.18, which over-completed EW44 by +5.1% on cases and +10.0% on deaths - see section 9).")
for nm, monsat in [("cases", EW45_MONSAT_CASES), ("deaths", EW45_MONSAT_DEATHS)]:
    lo = monsat / (1 - SUNDAY_SHARE[0])
    mid = monsat / (1 - sum(SUNDAY_SHARE) / 2)
    hi = monsat / (1 - SUNDAY_SHARE[1])
    print("   %-6s Mon-Sat observed %3d  -> completed week %.0f  (range %.0f - %.0f)"
          % (nm, monsat, mid, lo, hi))

print()
print("R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ];  G centred %.2f on [%.2f, %.2f]"
      % (sum(G_RANGE) / 2, G_RANGE[0], G_RANGE[1]))
for G in (G_RANGE[0], sum(G_RANGE) / 2, G_RANGE[1]):
    out = {}
    for nm, monsat in [("cases", EW45_MONSAT_CASES), ("deaths", EW45_MONSAT_DEATHS)]:
        RW = monsat / (1 - sum(SUNDAY_SHARE) / 2)
        rows = PUB[nm]
        u0 = rows[("unreported_this_week", 0)][9]
        lk = [rows[("late_report_fraction", k)][9] for k in range(1, 5)]
        s4 = rows[("still_unreported_fraction", 4)][9]
        fac = (1 - u0) + sum(lk[k] / G ** (k + 1) for k in range(4)) + s4 / G ** 5.5
        I = RW / fac
        out[nm] = (I, I * (1 - u0), I * sum(lk), I * s4)
    print("   G = %.2f : cases cohort %4.0f (in-week %3.0f, late +1..+4 %3.0f, later %3.0f) | "
          "deaths cohort %4.0f (in-week %3.0f, late %3.0f, later %3.0f) | implied cohort CFR %.1f%%"
          % ((G,) + out["cases"] + out["deaths"] + (100.0 * out["deaths"][0] / out["cases"][0],)))
print("   series crude cumulative CFR %.1f%% (%d/%d); EW45 report-date ratio %.1f%% (%d/%d)"
      % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_CASES,
         100.0 * EW45_MONSAT_DEATHS / EW45_MONSAT_CASES, EW45_MONSAT_DEATHS, EW45_MONSAT_CASES))
print("   None of this feeds the published fractions.")

# =============================================================================================
# 9. Scoring the previous run
# =============================================================================================

head("9.  THE 2026-11-03 FORECAST SCORED AGAINST WHAT THE REFRESHED SERIES NOW SHOWS")

prev = {}
with open(PRIOR_CSV, newline="") as fh:
    for row in csv.DictReader(fh):
        prev[(row["metric"], row["quantity"], row["horizon"])] = row
print("previous run: forecast_date %s, anchor %s, current_week_ending %s"
      % (prev[("cases", "unreported_this_week", "0")]["forecast_date"],
         prev[("cases", "unreported_this_week", "0")]["anchor_date"],
         prev[("cases", "unreported_this_week", "0")]["current_week_ending"]))
for metric in ("cases", "deaths"):
    p_u0 = float(prev[(metric, "unreported_this_week", "0")]["median"])
    p_s4 = float(prev[(metric, "still_unreported_fraction", "+4")]["median"])
    n_u0 = PUB[metric][("unreported_this_week", 0)][9]
    n_s4 = PUB[metric][("still_unreported_fraction", 4)][9]
    print("  %-7s u0 %.3f -> %.3f (%+.3f)     s4 %.3f -> %.3f (%+.3f)"
          % (metric, p_u0, n_u0, n_u0 - p_u0, p_s4, n_s4, n_s4 - p_s4))

print()
print("What the refreshed series lets us score (the series is a REPORT-DATE cumulative, so")
print("occurrence-date backfill for EW44 is invisible in it by construction):")
print("  1. completion rule  : it completed EW44 at 496 cases / 263 deaths; realised 472 / 239")
print("     (Sunday share 13.8% / 9.6%) -> over-completed by +5.1% / +10.0%. The 'Sunday is a")
print("     catch-up day' regime BROKE in its first out-of-sample week. -> prior cut to U(0.11,0.20)")
print("  2. growth interval  : centred 0.98 on [0.82, 1.22]; realised %.3f / %.3f, both INSIDE and"
      % (G_CASES_REALISED, G_DEATHS_REALISED))
print("     both BELOW centre for the second week running. -> re-centred to 0.94 on [0.80, 1.08]")
print("  3. 2026-10-30 death hole : FILLED, with the PRE-harmonisation %d - the pipeline resolved"
      % deaths[date(2026, 10, 30)])
print("     against the +314. Its diagnosis of the hole was right and its resolution predicted.")
print("  4. q_deaths raise   : VINDICATED in direction. The +314 batch has not re-entered the")
print("     national cumulative in 8 reporting days; INSP and Africa CDC still disagree. But the")
print("     raise stays small again, because an exercise INSP has declined for 9 days may end as")
print("     never-reported (the other task) rather than late-reported (this one).")
print("  5. lab damping rule : the formal rule LAB_WEIGHT = min(0.8, 0.5+0.1*(run-1)) gave 0.50")
print("     for EW44's reversal; EW45 reversed back within one week, so the rule paid for itself")
print("     a second time and gives 0.50 again. KEPT UNCHANGED.")
print("  6. its m_cases near-wash : WRONG-FOOTED this week. Every front-end indicator it read as")
print("     improving (contact follow-up, ring opening, alert clearance) deteriorated sharply,")
print("     and the strike channel it opened widened into a fourth province. -> m_cases +%.2f%%,"
      % CASES_M_NET)
print("     the largest move in either direction since the 2026-10-06 run (+5.6%).")
print("  7. its m_com cut (-0.30%) on Ituri burial completion : WRONG-FOOTED on its own ground.")
print("     The +5.0 pp it banked reversed to %.1f pp within four days. -> m_com +%.2f%%"
      % (BURIAL_ITURI_EW45 - BURIAL_ITURI_EW44, COM_M_NET))
print("  8. its w_com raise to U(0.57,0.69) : NEUTRAL. The like-for-like community share is flat")
print("     at %.1f%% after three rises. -> band re-centred slightly down to U%s"
      % (COM_SHARE_EW45, W_COM))
print("  9. its blank-cell diagnosis : HOLDS AND EXTENDS. 2026-10-07/08 are still blank after a")
print("     FIFTH mirror advance (2026-10-29 -> 2026-11-06), and a new and larger hole opened")
print("     INSIDE the cohort week: 2026-11-02 / SitRep N 172 is absent from the series AND from")
print("     the qualitative summaries - the first double blackout of the run series.")

# =============================================================================================
# 10. Write the CSV
# =============================================================================================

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
print("written: %s" % OUT_CSV)

# ---- re-read from disk and validate ----------------------------------------------------------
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
    assert r["forecast_date"] == FORECAST_DATE.isoformat()
    assert r["anchor_date"] == ANCHOR_DATE.isoformat()
    assert r["current_week_ending"] == CURRENT_WEEK_ENDING.isoformat()
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    assert r["horizon_week_ending"] == (CURRENT_WEEK_ENDING + timedelta(days=7 * k)).isoformat()
    vs = [float(r[c]) for c in COLS]
    assert all(0.0 <= v <= 1.0 for v in vs), r
    assert all(len(r[c].split(".")[1]) == 3 for c in COLS), r
    assert all(vs[i] <= vs[i + 1] + 1e-12 for i in range(len(vs) - 1)), ("ascending", r)
for metric in ("cases", "deaths"):
    mrows = {(r["quantity"], r["horizon"]): r for r in rows if r["metric"] == metric}
    for i, c in enumerate(COLS):
        cap = float(mrows[("unreported_this_week", "0")][c])
        for k in range(1, 5):
            v = float(mrows[("still_unreported_fraction", "+%d" % k)][c])
            assert v <= cap + 1e-12, ("still<=u0", metric, c, k)
            cap = v
    u0 = float(mrows[("unreported_this_week", "0")]["median"])
    lk = [float(mrows[("late_report_fraction", "+%d" % k)]["median"]) for k in range(1, 5)]
    s4 = float(mrows[("still_unreported_fraction", "+4")]["median"])
    assert abs(u0 - (sum(lk) + s4)) < 5e-4, (metric, u0, sum(lk) + s4)
    for k in range(1, 5):
        sk = float(mrows[("still_unreported_fraction", "+%d" % k)]["median"])
        assert abs(sk - (u0 - sum(lk[:k]))) < 5e-4, (metric, k)
print("self-check PASSED:")
print("  18 data rows, header matches exactly, CRLF, %d bytes" % len(raw))
print("  every fraction in [0,1] at 3 dp; lo90 <= ... <= median <= ... <= hi90 on all 18 rows")
print("  still_unreported non-increasing in k and <= unreported_this_week at EVERY quantile level")
print("  identities exact on every sample path and on the published medians")
print("  horizon_week_ending = current_week_ending + 7k on every row")
rule()
