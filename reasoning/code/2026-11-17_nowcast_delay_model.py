#!/usr/bin/env python3
# =============================================================================================
#  Reporting-delay / backfill nowcast - 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-11-17   cohort = epi week 46 (Mon 9 Nov - Sun 15 Nov 2026)
#
#  WHAT THIS ESTIMATES
#  -------------------
#  Among the DRC cases (by symptom onset) and deaths (by date of death) of the most recent
#  reporting week that WILL EVENTUALLY BE REPORTED AS CONFIRMED:
#     unreported_this_week      (horizon 0)  = fraction not yet reported by current_week_ending
#     late_report_fraction      (+1..+4)     = INCREMENTAL fraction reported during week +k
#     still_unreported_fraction (+1..+4)     = CUMULATIVE fraction not yet reported by end of +k
#  The +4 value is the share arriving AFTER four weeks (very late reports), NOT never-reported
#  cases/deaths - those belong to the separate underreporting task.
#
#  SAFETY BOUNDARY
#  ---------------
#  Population-level surveillance quantities only: counts, coverage shares, completeness
#  percentages, queue lengths, facility-network equipment/consumable availability statements
#  and throughput proxies.  No laboratory, clinical, sample-handling, treatment or other
#  operational protocol detail is used, reproduced or relied on anywhere in this model.
#
#  DATA DISCIPLINE
#  ---------------
#  Every current-outbreak figure traces to an in-repo file:
#     data/processed/DRC_numerical_data_daily.csv            (national daily cumulative series)
#     data/processed/DRC_numerical_data_daily_metadata.json  (pipeline provenance)
#     data/context-summaries/context_summary.json            (qualitative, INSP/WHO/Africa CDC)
#     data/npi-summaries/npi_summary.json                    (qualitative)
#     data/spread-summaries/spread_summary.json              (qualitative, daily INSP narrative)
#  Web sources are used ONLY for method/benchmark delay distributions (section 9 of the
#  reasoning file).  pharma_summary.json is deliberately NOT used (treatment-protocol content).
#
#  Standard library only.  Deterministic: seed 20261117.  Runs in ~1 minute.
# =============================================================================================

import csv
import json
import math
import os
import random
from datetime import date, timedelta

# =============================================================================================
# 1. Run parameters (from the pipeline runtime contract)
# =============================================================================================

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORECAST_DATE = date(2026, 11, 17)
CONTRACT_SERIES_END = date(2026, 11, 14)
CONTRACT_ANCHOR_CASES = 11376
CONTRACT_ANCHOR_DEATHS = 5568
COUNTRY = "DRC"

N_DRAWS = 120000
SEED = 20261117

OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       "%s_full.csv" % FORECAST_DATE.isoformat())
PRIOR_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

QLEVELS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50,
           0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]


def rule(ch="="):
    print(ch * 95)


def head(t):
    print()
    rule()
    print(t)
    rule()


# =============================================================================================
# 2. The series: derive the anchor and the cohort week (nothing here is assumed)
# =============================================================================================

head("2.  SERIES, ANCHOR AND COHORT WEEK  (all derived from the data and the calendar)")

SERIES_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")

cases, deaths, iso, recov = {}, {}, {}, {}
dates_seen = []
with open(SERIES_PATH, newline="") as fh:
    for row in csv.DictReader(fh):
        assert row["nom"] == "DRC"
        d = date.fromisoformat(row["date"])
        dates_seen.append(d)
        if row["national_cumulative_confirmed_cases"]:
            cases[d] = int(row["national_cumulative_confirmed_cases"])
        if row["national_cumulative_confirmed_deaths"]:
            deaths[d] = int(row["national_cumulative_confirmed_deaths"])
        if row["national_suspected_cases_in_isolation"]:
            iso[d] = int(row["national_suspected_cases_in_isolation"])
        if row["national_cumulative_recovered_cases"]:
            recov[d] = int(row["national_cumulative_recovered_cases"])

print("series file        : %s" % os.path.relpath(SERIES_PATH, REPO))
print("dated rows         : %d   first %s   last %s"
      % (len(dates_seen), min(dates_seen), max(dates_seen)))

# anchor_date = latest date on or before the cutoff carrying EITHER cumulative metric
cand = [d for d in sorted(set(list(cases) + list(deaths))) if d <= FORECAST_DATE]
ANCHOR_DATE = max(cand)
ANCHOR_CASES = cases[ANCHOR_DATE]
ANCHOR_DEATHS = deaths[ANCHOR_DATE]
assert ANCHOR_DATE == CONTRACT_SERIES_END, ANCHOR_DATE
assert (ANCHOR_CASES, ANCHOR_DEATHS) == (CONTRACT_ANCHOR_CASES, CONTRACT_ANCHOR_DEATHS)
print("anchor_date        : %s (%s)   anchor = %d confirmed cases / %d confirmed deaths"
      % (ANCHOR_DATE, ANCHOR_DATE.strftime("%A"), ANCHOR_CASES, ANCHOR_DEATHS))

# current_week_ending = latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.strftime("%A") == "Sunday"
assert CURRENT_WEEK_ENDING == date(2026, 11, 15)
COHORT_DAYS = [CURRENT_WEEK_ENDING - timedelta(days=i) for i in range(6, -1, -1)]
HORIZON_WEEK_ENDING = {k: CURRENT_WEEK_ENDING + timedelta(days=7 * k) for k in range(0, 5)}
assert [HORIZON_WEEK_ENDING[k] for k in range(1, 5)] == [
    date(2026, 11, 22), date(2026, 11, 29), date(2026, 12, 6), date(2026, 12, 13)]
print("forecast_date      : %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
print("current_week_ending: %s (%s)  -> cohort = %s .. %s  (epi week 46)"
      % (CURRENT_WEEK_ENDING, CURRENT_WEEK_ENDING.strftime("%A"),
         COHORT_DAYS[0], COHORT_DAYS[-1]))
print("horizons +1..+4    : %s" % ", ".join(str(HORIZON_WEEK_ENDING[k]) for k in range(1, 5)))
print("days_from_anchor   : horizon 0 = %+d d, +1..+4 = %s"
      % ((CURRENT_WEEK_ENDING - ANCHOR_DATE).days,
         ", ".join("%+d d" % (HORIZON_WEEK_ENDING[k] - ANCHOR_DATE).days for k in range(1, 5))))
print("the cohort week extends %d day past the anchor (its Sunday %s is unobserved)"
      % ((CURRENT_WEEK_ENDING - ANCHOR_DATE).days, CURRENT_WEEK_ENDING))

# ---- pipeline provenance and holes -----------------------------------------------------------
with open(META_PATH) as fh:
    META = json.load(fh)

gh = META["github"]["files"]
print()
print("pipeline provenance (metadata json):")
for fn, v in sorted(gh.items()):
    if v["column"] in ("national_cumulative_confirmed_cases",
                       "national_cumulative_confirmed_deaths",
                       "national_suspected_cases_in_isolation"):
        print("   %-38s downloaded_this_run=%-5s latest %s = %s"
              % (v["column"], v["downloaded_this_run"], v["latest_date"], v["latest_value"]))
fb = META["insp_fallback"]
print("   insp_fallback: date %s, SitRep N %s (%s)" % (fb["date"], fb["report_number"],
                                                       fb["filename"]))

span = (max(dates_seen) - min(dates_seen)).days + 1
missing_rows = [min(dates_seen) + timedelta(days=i) for i in range(span)
                if (min(dates_seen) + timedelta(days=i)) not in dates_seen]
blank_cells = [d for d in dates_seen if d not in cases or d not in deaths]
print()
print("   rows ABSENT from the series entirely : %s"
      % ", ".join(str(d) for d in missing_rows if d >= date(2026, 9, 1)))
print("   rows PRESENT but with blank case/death cells : %s"
      % ", ".join(str(d) for d in blank_cells))
assert date(2026, 11, 2) in missing_rows, "the 2026-11-02 row should still be absent"
assert date(2026, 10, 7) in blank_cells and date(2026, 10, 8) in blank_cells
print("   -> 2026-11-02 did NOT fill; 2026-10-07/08 still blank (6th consecutive week).")
print("   -> the cohort week itself (9-14 Nov) has ALL SIX published days, no blank cell and")
print("      no new github/parser conflict: the cleanest cohort week of the run series.")

conf_dates = sorted(c["date"] for c in META["github_parser_conflicts"])
print("   github/parser conflicts, newest 3 : %s   (none inside the cohort week)"
      % ", ".join(conf_dates[-3:]))
assert max(conf_dates) == "2026-11-06"

# the series NEVER revises: values the previous run quoted are unchanged
assert deaths[date(2026, 10, 30)] == 5058, "2026-10-30 still carries the PRE-harmonisation 5058"
assert cases[date(2026, 10, 31)] == 10467 and deaths[date(2026, 10, 31)] == 5103
assert cases[date(2026, 11, 7)] == 10920 and deaths[date(2026, 11, 7)] == 5323
print()
print("   NO value published before the cohort week changed since the 2026-11-10 run")
print("   (2026-10-30 = %d, 2026-10-31 = %d/%d, 2026-11-07 = %d/%d, all unchanged)."
      % (deaths[date(2026, 10, 30)], cases[date(2026, 10, 31)], deaths[date(2026, 10, 31)],
         cases[date(2026, 11, 7)], deaths[date(2026, 11, 7)]))
print("   This REPORT-DATE cumulative never revises: backfill can only appear as an addition")
print("   to a LATER reporting week, never as a correction to the week it belongs to.")

# =============================================================================================
# 3. The cohort week reconciles on three independent axes
# =============================================================================================

head("3.  THE COHORT WEEK (EW46) RECONCILES ON THREE INDEPENDENT AXES")

# (reporting day, new cases, new deaths, community deaths, intra-CTE deaths, samples analysed)
# source: spread_summary.json entry 0 (daily INSP narrative, SitReps N 178-184);
#         npi_summary.json entry 5 and context_summary.json entry 265 for the sample totals.
NARRATIVE = [
    (178, date(2026, 11, 8), 70, 31, 22, 9, 614),
    (179, date(2026, 11, 9), 52, 33, 19, 14, 557),
    (180, date(2026, 11, 10), 72, 46, 30, 16, 603),
    (181, date(2026, 11, 11), 83, 38, 28, 10, 647),
    (182, date(2026, 11, 12), 57, 34, 19, 15, 602),
    (183, date(2026, 11, 13), 62, 27, 14, 13, 485),
    (184, date(2026, 11, 14), 60, 36, 14, 22, 634),
]
NARR = {d: (c, dd, com, cte, smp) for (_, d, c, dd, com, cte, smp) in NARRATIVE}

print("day        SitRep  new cases  new deaths  community  intra-CTE  samples  series dCases dDeaths")
ax1 = ax2 = ax3 = 0
for n, d, c, dd, com, cte, smp in NARRATIVE:
    prev = d - timedelta(days=1)
    sc = cases[d] - cases[prev] if (d in cases and prev in cases) else None
    sd = deaths[d] - deaths[prev] if (d in deaths and prev in deaths) else None
    print("%s  N%3d   %9d  %10d  %9d  %9d  %7d  %12s %7s"
          % (d, n, c, dd, com, cte, smp,
             "-" if sc is None else sc, "-" if sd is None else sd))
    assert com + cte == dd, (d, com, cte, dd)          # axis 1
    ax1 += 1
    if sc is not None:
        assert sc == c and sd == dd, (d, sc, c, sd, dd)  # axis 3
        ax3 += 1

# axis 2: laboratory positives of the day == the day's new confirmations
LAB_POS = {date(2026, 11, 8): 70, date(2026, 11, 9): 52, date(2026, 11, 10): 72,
           date(2026, 11, 11): 83, date(2026, 11, 12): 57, date(2026, 11, 13): 62,
           date(2026, 11, 14): 60}
for d, p in LAB_POS.items():
    assert p == NARR[d][0], (d, p)
    ax2 += 1

print()
print("axis 1  community + intra-CTE deaths = the day's confirmed deaths : %d of %d days" % (ax1, 7))
print("axis 2  laboratory positives of the day = new confirmations       : %d of %d days" % (ax2, 7))
print("axis 3  series increment = narrative new count                    : %d of %d days" % (ax3, 7))
print("        (the table spans Sun 8 Nov - Sat 14 Nov: EW45's Sunday, now observed, plus the")
print("         six published cohort days.  The cohort's OWN Sunday, 15 Nov, lies beyond the")
print("         anchor and is unobserved - that is the whole of this week's missing evidence.)")
print()
print("CONTRAST WITH EW45: that week had a double blackout (no series row AND no narrative for")
print("2 November) and two +-1 github/parser differences. EW46 has neither. The EVIDENCE QUALITY")
print("is materially better this week even where the EVIDENCE ITSELF is worse.")

# =============================================================================================
# 4. Truncation and delay-shape evidence
# =============================================================================================

head("4.  TRUNCATION AND DELAY-SHAPE EVIDENCE, WITH ARITHMETIC")


def week_sun(d):
    return d + timedelta(days=(6 - d.weekday()) % 7)


def monsat(metric, sun):
    """Mon-Sat increment of the week ending on Sunday `sun` (= cum(Sat) - cum(prev Sun))."""
    sat = sun - timedelta(days=1)
    prev = sun - timedelta(days=7)
    return metric[sat] - metric[prev]


def fullweek(metric, sun):
    return metric[sun] - metric[sun - timedelta(days=7)]


print("4.1  Report-date weekly increments (like-for-like Mon-Sat)")
print()
print("  week ending   dCases 7d  dDeaths 7d   dCases Mon-Sat  dDeaths Mon-Sat")
WEEKS = [date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11),
         date(2026, 10, 18), date(2026, 10, 25), date(2026, 11, 1), date(2026, 11, 8),
         date(2026, 11, 15)]
for sun in WEEKS:
    ms_c, ms_d = monsat(cases, sun), monsat(deaths, sun)
    if sun in cases:
        print("  %s   %9d  %10d   %14d  %15d"
              % (sun, fullweek(cases, sun), fullweek(deaths, sun), ms_c, ms_d))
    else:
        print("  %s   %9s  %10s   %14d  %15d  <- cohort week, Sunday unobserved"
              % (sun, "-", "-", ms_c, ms_d))

EW44_MS_C, EW44_MS_D = monsat(cases, date(2026, 11, 1)), monsat(deaths, date(2026, 11, 1))
EW45_MS_C, EW45_MS_D = monsat(cases, date(2026, 11, 8)), monsat(deaths, date(2026, 11, 8))
EW46_MS_C, EW46_MS_D = monsat(cases, date(2026, 11, 15)), monsat(deaths, date(2026, 11, 15))
assert (EW45_MS_C, EW45_MS_D) == (388, 197) and (EW46_MS_C, EW46_MS_D) == (386, 214)

G_CASES_REALISED = EW46_MS_C / EW45_MS_C
G_DEATHS_REALISED = EW46_MS_D / EW45_MS_D
print()
print("  EW45 -> EW46 Mon-Sat ratios: cases %.4f (%+.1f%%), deaths %.4f (%+.1f%%)"
      % (G_CASES_REALISED, 100 * (G_CASES_REALISED - 1),
         G_DEATHS_REALISED, 100 * (G_DEATHS_REALISED - 1)))
print("  Cases are FLAT; deaths are clearly INCREASING - the two metrics have parted company")
print("  for the first time in this run series (both fell last week).")

# ---- 4.2 Sunday-share history, now with EW45 observed ----------------------------------------
print()
print("4.2  Sunday share of the reporting week (the completion rule, now scorable)")
print()
print("  week ending    Sunday share, cases   deaths")
SUN_HIST = []
for sun in WEEKS[:-1]:
    sc = (cases[sun] - cases[sun - timedelta(days=1)]) / fullweek(cases, sun)
    sd = (deaths[sun] - deaths[sun - timedelta(days=1)]) / fullweek(deaths, sun)
    SUN_HIST.append((sun, sc, sd))
    print("  %s            %6.1f %%          %5.1f %%" % (sun, 100 * sc, 100 * sd))
EW45_SUN_C, EW45_SUN_D = SUN_HIST[-1][1], SUN_HIST[-1][2]
print()
print("  The 2026-11-10 run drew the Sunday share over U(0.11, 0.20), centre 0.155, and completed")
print("  EW45 at 459 cases / 233 deaths. EW45's Sunday is now observed: %d cases / %d deaths,"
      % (cases[date(2026, 11, 8)] - cases[date(2026, 11, 7)],
         deaths[date(2026, 11, 8)] - deaths[date(2026, 11, 7)]))
print("  realised week %d / %d, shares %.1f%% / %.1f%%  ->  completion error %+.1f%% / %+.1f%%."
      % (fullweek(cases, date(2026, 11, 8)), fullweek(deaths, date(2026, 11, 8)),
         100 * EW45_SUN_C, 100 * EW45_SUN_D,
         100 * (459 / fullweek(cases, date(2026, 11, 8)) - 1),
         100 * (233 / fullweek(deaths, date(2026, 11, 8)) - 1)))
print("  Both inside the interval, the case share within 0.2% of the centre. THE RULE IS KEPT")
print("  UNCHANGED at U(0.11, 0.20): a rule that has just scored well is not re-fitted.")
SUNDAY_SHARE = (0.11, 0.20)

# ---- 4.3 laboratory block, like-for-like Tue-Sat ----------------------------------------------
print()
print("4.3  Laboratory throughput, like-for-like Tue-Sat (5 published days each side)")


def lab_block(days):
    s = sum(NARR_ALL[d][4] for d in days)
    p = sum(NARR_ALL[d][0] for d in days)
    return s, p, s / len(days), 100.0 * p / s, s / p


# EW45 Tue-Sat from the 2026-11-10 run's own table (spread_summary entry 0, SitReps N173-177)
NARR_ALL = dict(NARR)
NARR_ALL.update({
    date(2026, 11, 3): (62, 34, 18, 16, 441),
    date(2026, 11, 4): (73, 32, 23, 9, 526),
    date(2026, 11, 5): (62, 37, 22, 15, 454),
    date(2026, 11, 6): (76, 35, 22, 13, 456),
    date(2026, 11, 7): (41, 21, 12, 9, 423),
})
EW45_TUESAT = [date(2026, 11, d) for d in (3, 4, 5, 6, 7)]
EW46_TUESAT = [date(2026, 11, d) for d in (10, 11, 12, 13, 14)]
a = lab_block(EW45_TUESAT)
b = lab_block(EW46_TUESAT)
print()
print("                      samples   per day   positives   positivity   tests per confirmed case")
print("  EW45 Tue-Sat  %10d  %8.1f  %10d   %8.2f %%   %12.3f" % (a[0], a[2], a[1], a[3], a[4]))
print("  EW46 Tue-Sat  %10d  %8.1f  %10d   %8.2f %%   %12.3f" % (b[0], b[2], b[1], b[3], b[4]))
LAB_PERDAY_CHG = 100.0 * (b[2] / a[2] - 1.0)
LAB_POSITIVITY_CHG = b[3] - a[3]
LAB_TPC_CHG = 100.0 * (b[4] / a[4] - 1.0)
print("  change        %+9.1f %%            %+6.2f pp            %+6.1f %%"
      % (LAB_PERDAY_CHG, LAB_POSITIVITY_CHG, LAB_TPC_CHG))
print()
print("  More tests, LOWER positivity, MORE tests per confirmed case = the EXPANSION signature,")
print("  which points to a SHORTER confirmation delay. Direction history:")
print("  EW38 long, EW39 short, EW40 long, EW41 short, EW42 short, EW43 short, EW44 long,")
print("  EW45 short, EW46 short  ->  direction run length 2.")
LAB_RUN_LENGTH = 2
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (LAB_RUN_LENGTH - 1))   # symmetric rule adopted 2026-11-03
LAB_PER_PCT = 0.392        # % shortening of m per 1% rise in tests-per-confirmed-case
LAB_TPC_CAP = 8.0          # NEW this run - see below
print("  LAB_WEIGHT = min(0.8, 0.5 + 0.1*(run-1)) = %.2f" % LAB_WEIGHT)
print()
print("  NEW THIS RUN - LAB_TPC_CAP = %.1f %%.  The prior rule was linear (%.3f %% of shortening"
      % (LAB_TPC_CAP, LAB_PER_PCT))
print("  per 1 % of tests-per-confirmed-case, the coefficient implied by the 2026-11-10 run's own")
print("  -2.00 %% for +5.1 %%).  Applied raw to this week's %+.1f %% it would return %.1f %%, five"
      % (LAB_TPC_CHG, -LAB_PER_PCT * LAB_TPC_CHG))
print("  times the largest move the series has ever made.  Two reasons to cap it:")
print("    (a) the denominator is no longer comparable.  The sample totals now explicitly mix")
print("        NEW suspect samples with CONTROL RE-SAMPLES and POST-MORTEM samples - North Kivu")
print("        9 Nov: 131 new, 65 re-samples, 54 from deaths; 13 Nov: 78 new, 35 re-samples,")
print("        37 deaths; Ituri 12 Nov: 29 of 230 are re-samples (npi_summary 5).  Virological")
print("        follow-up is not case-finding, so tests-per-confirmed-case overstates expansion.")
print("    (b) the mapping from throughput to median delay saturates: a laboratory network already")
print("        reporting >5 000 samples/day of capacity does not halve its turnaround by adding")
print("        30 % more runs when the binding constraints are sampling, transport and power.")
LAB_TPC_EFF = min(LAB_TPC_CHG, LAB_TPC_CAP)
print("  effective signal = min(%.1f, %.1f) = %.1f %%" % (LAB_TPC_CHG, LAB_TPC_CAP, LAB_TPC_EFF))

# ---- 4.4 running-median batch bound -----------------------------------------------------------
print()
print("4.4  Running-median batch bound (Nowcast-It rule: a spike replaced by the running median")
print("     of the previous three points; the excess is an UPPER BOUND on the day's batch content)")


def rm_bound(lead_in, vals):
    hist = list(lead_in)
    exc = []
    for v in vals:
        med = sorted(hist[-3:])[1]
        exc.append(max(0.0, v - med))
        hist.append(v)
    return exc


LEAD_C = [cases[date(2026, 11, d)] - cases[date(2026, 11, d - 1)] for d in (6, 7, 8)]
LEAD_D = [deaths[date(2026, 11, d)] - deaths[date(2026, 11, d - 1)] for d in (6, 7, 8)]
EW46_DAYS = [date(2026, 11, d) for d in range(9, 15)]
VAL_C = [NARR[d][0] for d in EW46_DAYS]
VAL_D = [NARR[d][1] for d in EW46_DAYS]
EXC_C = rm_bound(LEAD_C, VAL_C)
EXC_D = rm_bound(LEAD_D, VAL_D)
RM_BOUND_CASES = sum(EXC_C) / EW46_MS_C
RM_BOUND_DEATHS = sum(EXC_D) / EW46_MS_D
print()
print("  cases  lead-in %s  cohort %s  excesses %s  ->  %d/%d = %.3f"
      % (LEAD_C, VAL_C, [int(x) for x in EXC_C], int(sum(EXC_C)), EW46_MS_C, RM_BOUND_CASES))
print("  deaths lead-in %s  cohort %s  excesses %s  ->  %d/%d = %.3f"
      % (LEAD_D, VAL_D, [int(x) for x in EXC_D], int(sum(EXC_D)), EW46_MS_D, RM_BOUND_DEATHS))
print("  Both are ordinary daily wiggle on a base near 60 (cases) and 35 (deaths), not batch")
print("  dumps: the bound is loose.  As in every week since July, the rule is BLIND to the real")
print("  death batch, because the +314 was withdrawn before it settled and so never entered the")
print("  series the rule operates on (4.5).")

# ---- 4.5 the Ituri harmonisation, 17 days parked ----------------------------------------------
print()
print("4.5  The 29 October Ituri harmonisation - still parked, 17 days on")
ITURI_PRE, ITURI_POST = 3436, 3750
HARM = ITURI_POST - ITURI_PRE
assert HARM == 314
assert deaths[date(2026, 10, 29)] + 32 + HARM == 5372     # the chain printed then withdrawn
assert deaths[date(2026, 10, 29)] + 32 + 45 == 5103       # the chain the series carries
DAYS_SINCE_JUL22 = (CURRENT_WEEK_ENDING - date(2026, 7, 22)).days
DAYS_SINCE_HARM = (CURRENT_WEEK_ENDING - date(2026, 10, 29)).days
chain = [(d, deaths[d] - deaths[d - timedelta(days=1)])
         for d in sorted(deaths) if date(2026, 10, 31) <= d <= ANCHOR_DATE
         and (d - timedelta(days=1)) in deaths]
print()
print("  national death chain since the harmonisation (reporting day: increment):")
print("   " + "  ".join("%s:+%d" % (d.strftime("%d%b"), v) for d, v in chain))
print("  smooth, %d-%d a day, NO step anywhere; the national CFR printed 48.7-48.9 %% on every"
      % (min(v for _, v in chain), max(v for _, v in chain)))
print("  reporting day of the cohort week (spread_summary entry 0, SitReps N 179-184).")
print("  -> the +314 has NOT re-entered.  That is %.1f %% of the national cumulative confirmed"
      % (100.0 * HARM / ANCHOR_DEATHS))
print("     deaths and %.2fx one whole week of national death reporting, parked for %d days."
      % (HARM / EW46_MS_D, DAYS_SINCE_HARM))
print("  overdue counter 22 Jul -> %s = %d days (109 last week).  The one harmonisation actually"
      % (CURRENT_WEEK_ENDING, DAYS_SINCE_JUL22))
print("  observed to arrive took 99 days.")
print()
print("  SECOND, INDEPENDENT STALL (new this run, context_summary 67, reporting day 12 Nov):")
ITURI_UNALLOC = 493
print("  the Ituri health-zone table again carries %d confirmed deaths as 'to be allocated' -" % ITURI_UNALLOC)
print("  the SAME figure as on 16 October, i.e. unchanged for %d days - about 13 %% of the"
      % (date(2026, 11, 12) - date(2026, 10, 16)).days)
print("  province's confirmed deaths.  Those deaths ARE in the national cumulative, so this does")
print("  not move the count; it is evidence that RETROSPECTIVE DEATH PROCESSING in the epicentre")
print("  is stalled, which is exactly the channel q_deaths and b_h price.")

# ---- 4.6 front-end cascade --------------------------------------------------------------------
print()
print("4.6  The front-end cascade: a broad recovery, on a visibly shrinking base")

# contact follow-up, national daily % seen (context_summary 18, npi_summary 3)
CFU_EW45 = [("2 Nov", 84.4), ("3 Nov", 83.9), ("4 Nov", 82.7), ("5 Nov", 82.6),
            ("6 Nov", 75.4), ("7 Nov", 69.8)]
CFU_EW46 = [("9 Nov", 79.7), ("10 Nov", 85.5), ("11 Nov", 80.9), ("12 Nov", 82.6),
            ("13 Nov", 83.8), ("14 Nov", 83.1)]
CFU_MEAN_EW45 = sum(v for _, v in CFU_EW45) / len(CFU_EW45)
CFU_MEAN_EW46 = sum(v for _, v in CFU_EW46) / len(CFU_EW46)
CFU_CHG_PP = CFU_MEAN_EW46 - CFU_MEAN_EW45
print()
print("  contact follow-up, Mon-Sat national daily % seen")
print("    EW45  %s  mean %.2f %%" % (" ".join("%s %.1f" % x for x in CFU_EW45), CFU_MEAN_EW45))
print("    EW46  %s  mean %.2f %%" % (" ".join("%s %.1f" % x for x in CFU_EW46), CFU_MEAN_EW46))
print("    change %+.2f pp  (last week: -4.58 pp)" % CFU_CHG_PP)
CFU_DAMP = 0.50            # cut from 0.70 - see below
CONTACTS_13NOV, CONTACTS_14NOV = 33828, 25864
ITURI_C13, ITURI_C14 = 11510, 5298
print("    BUT the base collapsed inside the week (context_summary 242): contacts under follow-up")
print("    fell %d -> %d (-%.1f %%) in a single day, driven by ITURI %d -> %d (-%.0f %%)."
      % (CONTACTS_13NOV, CONTACTS_14NOV, 100 * (1 - CONTACTS_14NOV / CONTACTS_13NOV),
         ITURI_C13, ITURI_C14, 100 * (1 - ITURI_C14 / ITURI_C13)))
print("    The damping on this channel is therefore cut 0.70 -> %.2f." % CFU_DAMP)

# Ituri IPC ring opening (context_summary 237)
RING_EW45_OPEN, RING_EW45_EXP = 62, 89          # pooled 3-5 Nov, prior run
RING_EW46 = [(47, 47), (31, 51)]                # 12 Nov, 14 Nov
RING_ITURI_EW45 = 100.0 * RING_EW45_OPEN / RING_EW45_EXP
RING_ITURI_EW46 = 100.0 * sum(o for o, _ in RING_EW46) / sum(e for _, e in RING_EW46)
print()
print("  Ituri IPC ring opening: EW45 pooled %d/%d = %.1f %% -> EW46 pooled %d/%d = %.1f %%  (%+.1f pp)"
      % (RING_EW45_OPEN, RING_EW45_EXP, RING_ITURI_EW45,
         sum(o for o, _ in RING_EW46), sum(e for _, e in RING_EW46), RING_ITURI_EW46,
         RING_ITURI_EW46 - RING_ITURI_EW45))

# alert cascade (npi_summary 0)
ALERTS_EW46 = [(date(2026, 11, 10), 4157, 99.8, 563, 562, 306),
               (date(2026, 11, 11), 4429, 99.6, 525, 522, 267),
               (date(2026, 11, 12), 2390, 100.0, 349, 349, 210),
               (date(2026, 11, 13), 4384, 100.0, 612, 612, 277),
               (date(2026, 11, 14), 4108, 100.0, 394, 394, 172)]
print()
print("  alert cascade (npi_summary 0)")
print("    day        notified  verified  validated  investigated  transferred (share of investigated)")
for d, n, ver, val, inv, tr in ALERTS_EW46:
    print("    %s %8d  %7.1f %%  %8d  %11d (%.1f %%)  %6d (%.1f %%)"
          % (d, n, ver, val, inv, 100.0 * inv / val, tr, 100.0 * tr / inv))
INVEST_COVER = [100.0 * inv / val for _, _, _, val, inv, _ in ALERTS_EW46]
TRANSFER_EW46 = sum(100.0 * tr / inv for _, _, _, _, inv, tr in ALERTS_EW46) / len(ALERTS_EW46)
TRANSFER_WHO_EW45 = 53.1      # WHO 26 Oct - 1 Nov, isolated+transferred within 24h
print("    investigation coverage %.1f - %.1f %%; verification back to %.1f - 100 %%."
      % (min(INVEST_COVER), max(INVEST_COVER), min(v for _, _, v, _, _, _ in ALERTS_EW46)))
print("    EW45's named backlog - 262 validated suspects NOT investigated on 6 Nov, verification")
print("    92.3 %, narrative and alert table contradicting each other - HAS CLEARED.")
print("    But transfer-within-24h slipped: mean %.1f %% this week against WHO's %.1f %% for"
      % (TRANSFER_EW46, TRANSFER_WHO_EW45))
print("    26 Oct - 1 Nov and 54.9 %% the week before (%+.1f pp)."
      % (TRANSFER_EW46 - TRANSFER_WHO_EW45))

# suspect isolation census (series column) - a STOCK
ISO_EW45 = [iso[date(2026, 11, d)] for d in (3, 4, 5, 6, 7)]
ISO_EW46 = [iso[date(2026, 11, d)] for d in (10, 11, 12, 13, 14)]
ISO_CHG = 100.0 * (sum(ISO_EW46) / len(ISO_EW46)) / (sum(ISO_EW45) / len(ISO_EW45)) - 100.0
ISO_CAP = 10.0
ISO_DAMP = 0.60
ISO_EFF = min(ISO_CHG, ISO_CAP)
print()
print("  suspected cases in isolation (series column, a STOCK = the unclassified queue)")
print("    EW45 Tue-Sat %s mean %.1f" % (ISO_EW45, sum(ISO_EW45) / 5))
print("    EW46 Tue-Sat %s mean %.1f   %+.1f %%" % (ISO_EW46, sum(ISO_EW46) / 5, ISO_CHG))
print("    The queue of suspects awaiting classification jumped by a third while confirmations")
print("    stayed flat.  It is also VOLATILE (651 on 9 Nov against 1 681 on 14 Nov) and its")
print("    definition visibly widened inside the week - North Kivu reports 252 of 604 patients")
print("    'cared for outside the treatment and transit centres' on 10 Nov and Bas-Uele 23")
print("    suspects isolated in ordinary health establishments (context_summary 62).  Capped at")
print("    %.1f %% and damped %.2f: effective signal %.1f %%." % (ISO_CAP, ISO_DAMP, ISO_EFF))

# pending samples at the anchor day
NK_PENDING, NK_TOTAL, YAKOMA_PENDING = 118, 250, 51
print()
print("  PENDING SAMPLES ON THE ANCHOR DAY (context_summary 29, npi_summary 5, 14 Nov):")
print("    North Kivu: %d of the day's %d samples (%.0f %%) still being processed;"
      % (NK_PENDING, NK_TOTAL, 100.0 * NK_PENDING / NK_TOTAL))
print("    Nord-Ubangi: the Yakoma laboratory NON-OPERATIONAL, %d pending samples blocked and NO"
      % YAKOMA_PENDING)
print("    sample taken in the province at all; Bas-Uele sent no sample to Isiro.")
print("    This is the most direct right-truncation evidence of the week: on the last day of the")
print("    observation window a named, counted pool of samples had not been resolved.  On 12 Nov")
print("    the comparable figure was 3 of 309 (1.0 %), so the pool OPENED inside the cohort week.")

# post-mortem vs living positivity
print()
print("  POST-MORTEM vs LIVING POSITIVITY (context_summary 265, 11-14 Nov):")
print("    North Kivu: deaths 15-27 % against 4-12 % for new living suspects; Ituri 19.2 %")
print("    against 12.0 % (12 Nov).  The in-repo summary's own conclusion: 'the high positivity")
print("    of post-mortem samples indicating that a large share of infections is still being")
print("    ascertained only after death'.  A case first ascertained at death carries the")
print("    onset-to-death delay plus the swab delay, not the onset-to-test delay.")

# ---- 4.7 death-channel evidence ---------------------------------------------------------------
print()
print("4.7  Deaths: the community channel")

BURIAL_ITURI_EW45 = 58.9                        # 4 Nov, 53 of 90 alerts
BURIAL_ITURI_EW46_DAYS = [66.0, 63.0, 59.0, 59.0]   # 9, 12, 13, 14 Nov (context_summary 70, 63)
BURIAL_ITURI_EW46 = sum(BURIAL_ITURI_EW46_DAYS) / len(BURIAL_ITURI_EW46_DAYS)
print()
print("  Ituri safe-burial completion: EW45 %.1f %% (4 Nov, the week's only published reading)"
      % BURIAL_ITURI_EW45)
print("  -> EW46 %s mean %.2f %%  (%+.2f pp)"
      % (BURIAL_ITURI_EW46_DAYS, BURIAL_ITURI_EW46, BURIAL_ITURI_EW46 - BURIAL_ITURI_EW45))
print("  (EW44's reading was 72.5 % on 31 Oct, so the recovery is partial: still 10.8 pp below.)")

print()
print("  Ituri post-mortem swab completion: THE INDICATOR DOES NOT RECONCILE WITH ITSELF.")
print("    printed failure shares : 18 % (9 Nov), 12 % (12 Nov), 20 % (13 Nov), 20 % (14 Nov)")
print("                             -> completion 80-88 %, i.e. a large IMPROVEMENT on EW45's 69.0 %")
print("    raw swabbed/failure counts: 38/8 (12 Nov) = 82.6 %, 23/23 (13 Nov) = 50.0 %,")
print("                             44/23 (14 Nov) = 65.7 %  -> mean 66.1 %, a slight DETERIORATION")
print("    The two readings of the same published indicator point opposite ways on the same days.")
print("    ADJ_COM_SWAB is therefore set to ZERO and the ambiguity is carried into s_com instead.")

print()
print("  Tshopo: the burial channel failed COMPLETELY on five named days (context_summary 70, 341,")
print("    npi_summary 112): 0 of 10 alerts on 9 Nov, 0 of 7 with no body swabbed on 11 Nov,")
print("    9 failures and no body swabbed on 12 Nov, 0 of 5 on 13 Nov, 5 bodies left unswabbed on")
print("    14 Nov - INSP attributing it to the non-execution of the provincial decree and to")
print("    community and family resistance.  The summary's own words: 'the deaths of the day")
print("    again escape laboratory ascertainment'.")
print("  North Kivu: postponements 25/day (4 Nov) -> 16, 15, 20 (12-14 Nov), so the QUEUE SHORTENED;")
print("    but 6 bodies (13 Nov) and 2 (14 Nov) were 'secured without a swab' at Mabalako, Vuhovi")
print("    and Manguredjipa - a NEW named leak: a body secured without a swab cannot become a")
print("    confirmed death that day.")
print("  Bas-Uele: no burial by the dedicated teams on 12, 13 or 14 Nov, though 22 swabs at Dakwa")
print("    and Buta.  Haut-Uele: 5 of 7 alerts twice, failures attributed to community resistance.")
print("  Points of control: NONE of the bodies intercepted at Ituri's crossings was swabbed or")
print("    secured on 12, 13 or 14 Nov (0 %), and on 12 Nov a body travelling Mongbwalu -> Bunia")
print("    crossed the Mudzi Bala barrier uncontrolled (context_summary 19, npi_summary 13).")

COM_EW45 = sum(NARR_ALL[d][2] for d in EW45_TUESAT)
TOT_EW45 = sum(NARR_ALL[d][1] for d in EW45_TUESAT)
COM_EW46 = sum(NARR_ALL[d][2] for d in EW46_TUESAT)
TOT_EW46 = sum(NARR_ALL[d][1] for d in EW46_TUESAT)
COM_SHARE_EW45 = 100.0 * COM_EW45 / TOT_EW45
COM_SHARE_EW46 = 100.0 * COM_EW46 / TOT_EW46
print()
print("  community share of confirmed deaths, like-for-like Tue-Sat: EW45 %d/%d = %.1f %% ->"
      % (COM_EW45, TOT_EW45, COM_SHARE_EW45))
print("  EW46 %d/%d = %.1f %%  (%+.1f pp).  Mon-Sat EW46 is %d/%d = %.1f %%."
      % (COM_EW46, TOT_EW46, COM_SHARE_EW46, COM_SHARE_EW46 - COM_SHARE_EW45,
         sum(NARR[d][2] for d in EW46_DAYS), EW46_MS_D,
         100.0 * sum(NARR[d][2] for d in EW46_DAYS) / EW46_MS_D))
print("  w_com is re-centred down accordingly (4.9).")

print()
print("  intra-CTE channel: North Kivu treatment-centre occupancy eased to 41 % (13 Nov) and 35 %")
print("    (14 Nov) - 'the saturation of early November has receded' - but 227 then 153 patients")
print("    were still cared for OUTSIDE a treatment or transit centre, and 252 of 604 on 10 Nov")
print("    (context_summary 62, 365).  Bas-Uele keeps 23-25 suspects in ordinary health")
print("    establishments; Nord-Ubangi has no treatment centre at all.  The providers of the")
print("    Kasenyi treatment centre (Ituri) were on strike over non-payment on 8-13 Nov, 'part of")
print("    the epicentre's treatment capacity remains at a standstill' (context_summary 371, 372).")

# ---- 4.8 what the evidence does NOT allow ------------------------------------------------------
print()
print("4.8  What the permitted evidence does NOT let me assess")
for s in [
    "No reporting triangle and no published onset-date curve for this outbreak, so the delay PMF",
    "  is SPECIFIED, not estimated.  This remains the dominant uncertainty.",
    "No turnaround-time series: WHO still names turnaround-time data capture as a network gap, so",
    "  the most direct measurement of m is absent and 4.3 is only a proxy.",
    "No onset-to-report or death-to-report gap is published by INSP or WHO for this outbreak.",
    "The cohort week's Sunday (15 Nov) is not observed at all, so the week's own completion is an",
    "  inference - though the completion rule has now scored well once (4.2).",
    "The sample totals are 'of the laboratories that transmitted their data' and mix new, control",
    "  re-sample and post-mortem samples in proportions that change daily, so the throughput proxy",
    "  cannot be decomposed.  Hence LAB_TPC_CAP.",
    "The contact, alert and burial denominators are not comparable day to day: the alert table",
    "  covered 6 or 7 of 8 provinces on different days of the cohort week, Haut-Uele's indicators",
    "  were carried as zero on 12 Nov while it reported contacts, and the national contact base",
    "  fell 23.5 % in one day.  Whether Ituri's -54 % is a register clean-up or a loss of",
    "  visibility is NOT determinable from the permitted evidence, and the two have opposite",
    "  implications for the delay.",
    "Ituri's own swab indicator contradicts itself (4.7), so the single most direct death-side",
    "  ascertainment measure is unusable this week.",
    "Whether the +314 Ituri harmonisation ever re-enters the national cumulative is unknown.  If",
    "  it never does, that mass is NEVER-REPORTED (the other task), not late-reported, and",
    "  q_deaths is too high.  No in-repo source settles it 17 days on.",
    "Strike, security, supply and payment-arrears effects cannot be separated from one another.",
    "Never-reported is out of scope here, and EW46 supplies fresh examples: the Yakoma samples",
    "  that could not be taken at all, and Tshopo's unswabbed bodies.  Those belong to the",
    "  separate underreporting task.",
    "No public coherence check of the series was fetched: the run parameters forbid taking any",
    "  current-outbreak figure from the web, so the ECDC/WHO figure pages were not consulted.",
]:
    print("   - " + s if not s.startswith("  ") else "     " + s.strip())

# =============================================================================================
# 5. Priors - every judgement call is a named constant
# =============================================================================================

head("5.  PRIORS - each adjustment is a WEEK-ON-WEEK CHANGE applied to the 2026-11-10 band")

DYNBIAS_PER_PCT = 0.104   # % of m per 1% weekly move (Charniga et al. 2024 direction)
DYNBIAS_CAP = 1.20


def dynbias(ratio):
    """Charniga et al.: increasing epidemic -> short delays over-represented -> correct LONGER;
    decreasing -> long delays over-represented -> correct SHORTER."""
    pct = 100.0 * (ratio - 1.0)
    v = DYNBIAS_PER_PCT * pct
    return max(-DYNBIAS_CAP, min(DYNBIAS_CAP, v))


# ---------------- DRC cases: median m ----------------
# shortening
ADJ_CASES_LAB = -LAB_PER_PCT * LAB_TPC_EFF * LAB_WEIGHT   # capped expansion signature, 4.3
ADJ_CASES_CFU = -0.40 * CFU_CHG_PP * CFU_DAMP             # +2.80 pp, damped 0.50 (base collapsed)
ADJ_CASES_INVESTBACK = -0.90    # the 262-suspect investigation backlog of 6 Nov CLEARED;
#                                 verification 92.3% -> 99.6-100%.  Exactly reverses the
#                                 2026-11-10 run's +0.90 for the same, now-resolved, event.
ADJ_CASES_RING = -0.10 * (RING_ITURI_EW46 - RING_ITURI_EW45) * 0.70   # 0.10%/pp, damped 0.70
ADJ_CASES_STRIKES = -0.30       # PARTIAL unwind of last week's +1.10: the four Viadana points of
#                                 control (Bas-Uele) officially resumed on 13 Nov after talks,
#                                 ending a standstill that had lasted since the strike began;
#                                 offset by three Ituri crossings newly on strike over unpaid
#                                 September/October bonuses and the Kasenyi providers still out.
ADJ_CASES_SECURITY = -0.20      # partial unwind of last week's +1.00: no NEW stoppage opened;
#                                 Avakubi and Butuhe remain closed and Tshopo's threats persist,
#                                 but 3 of 4 resistances were broken on 13 Nov and the Governor
#                                 convened partners and the Bafwasende notability to end the crisis.
ADJ_CASES_DYNBIAS = dynbias(G_CASES_REALISED)
# lengthening
ADJ_CASES_PENDING = +0.90       # 118 of North Kivu's 250 samples of the ANCHOR DAY still being
#                                 processed (1.0% on 12 Nov), plus 51 blocked at Yakoma: a named,
#                                 counted, unresolved pool at the edge of the observation window.
ADJ_CASES_PMASCERT = +0.60      # post-mortem positivity 15-27% (NK) and 19.2% (Ituri) against
#                                 4-12% among living suspects; the in-repo summary concludes a
#                                 large share of infections is ascertained only after death.
ADJ_CASES_CONTACTBASE = +0.70   # Ituri's contact register halved in a day (11 510 -> 5 298) and
#                                 the national base fell 23.5%.  Contacts under follow-up are the
#                                 fastest route from onset to test; a halved register in the
#                                 epicentre removes that route for part of the cohort.
ADJ_CASES_ISOQUEUE = +0.09 * ISO_EFF * ISO_DAMP   # unclassified-suspect queue, capped and damped
ADJ_CASES_LABSUPPLY = +0.30     # Yakoma non-operational with no sampling at all in the province;
#                                 Kisangani in stock-out of buffer and near stock-out of diesel
#                                 (11 Nov); Tshopo pre-stock-out of diesel and persistent invalid
#                                 swabs (8 Nov).  Similar in kind to last week's Buta generator,
#                                 so only the increment is taken.
ADJ_CASES_TRANSFER = +0.16 * (TRANSFER_WHO_EW45 - TRANSFER_EW46)   # 24-h isolation/transfer share
ADJ_CASES_POE = +0.25           # points of control: 0% of suspected cases detected at crossings
#                                 transferred on 13 and 14 Nov in EVERY province; Ituri's own
#                                 narrative reports 23 living alerts and 14 bodies on 14 Nov while
#                                 its indicator table records 5 and 3.

CASES_M_PREV = (4.92, 8.47)
CASES_M_PARTS = [("ADJ_CASES_LAB", ADJ_CASES_LAB), ("ADJ_CASES_CFU", ADJ_CASES_CFU),
                 ("ADJ_CASES_INVESTBACK", ADJ_CASES_INVESTBACK),
                 ("ADJ_CASES_RING", ADJ_CASES_RING), ("ADJ_CASES_STRIKES", ADJ_CASES_STRIKES),
                 ("ADJ_CASES_SECURITY", ADJ_CASES_SECURITY),
                 ("ADJ_CASES_DYNBIAS", ADJ_CASES_DYNBIAS),
                 ("ADJ_CASES_PENDING", ADJ_CASES_PENDING),
                 ("ADJ_CASES_PMASCERT", ADJ_CASES_PMASCERT),
                 ("ADJ_CASES_CONTACTBASE", ADJ_CASES_CONTACTBASE),
                 ("ADJ_CASES_ISOQUEUE", ADJ_CASES_ISOQUEUE),
                 ("ADJ_CASES_LABSUPPLY", ADJ_CASES_LABSUPPLY),
                 ("ADJ_CASES_TRANSFER", ADJ_CASES_TRANSFER),
                 ("ADJ_CASES_POE", ADJ_CASES_POE)]
CASES_M_NET = sum(v for _, v in CASES_M_PARTS)
CASES_M = (CASES_M_PREV[0] * (1 + CASES_M_NET / 100.0),
           CASES_M_PREV[1] * (1 + CASES_M_NET / 100.0))
CASES_S = (0.78, 1.28)      # UNCHANGED: the stoppage set changed composition, not magnitude
Q_CASES_CHG = -2.0          # see below
CASES_Q = (0.045 * (1 + Q_CASES_CHG / 100.0), 0.150 * (1 + Q_CASES_CHG / 100.0))
B_H = (56.0, float(DAYS_SINCE_JUL22))   # 22 Jul -> cohort Sunday; the 29 Oct batch still unsettled
A_H = 6.0

# ---------------- DRC deaths: community ----------------
ADJ_COM_BURIAL = -0.28 * (BURIAL_ITURI_EW46 - BURIAL_ITURI_EW45) * 0.70
ADJ_COM_SWAB = 0.00         # the indicator contradicts itself this week (4.7)
ADJ_COM_TSHOPO = +0.80      # burial channel in TOTAL failure on five named days
ADJ_COM_NK_QUEUE = -0.25    # postponements 25/day -> ~17/day
ADJ_COM_NK_NOSWAB = +0.30   # bodies 'secured without a swab' at Mabalako, Vuhovi, Manguredjipa
ADJ_COM_HU_BU = +0.20       # Haut-Uele 5/7 twice (community resistance); Bas-Uele no burial by
#                             the dedicated teams on three named days
ADJ_COM_POE_BODIES = +0.25  # 0% of bodies intercepted at Ituri's crossings swabbed or secured on
#                             12, 13 and 14 Nov; a body crossed Mudzi Bala uncontrolled on 12 Nov
ADJ_COM_DYNBIAS = dynbias(G_DEATHS_REALISED)

COM_M_PREV = (8.90, 13.85)
COM_M_PARTS = [("ADJ_COM_BURIAL", ADJ_COM_BURIAL), ("ADJ_COM_SWAB", ADJ_COM_SWAB),
               ("ADJ_COM_TSHOPO", ADJ_COM_TSHOPO), ("ADJ_COM_NK_QUEUE", ADJ_COM_NK_QUEUE),
               ("ADJ_COM_NK_NOSWAB", ADJ_COM_NK_NOSWAB), ("ADJ_COM_HU_BU", ADJ_COM_HU_BU),
               ("ADJ_COM_POE_BODIES", ADJ_COM_POE_BODIES), ("ADJ_COM_DYNBIAS", ADJ_COM_DYNBIAS)]
COM_M_NET = sum(v for _, v in COM_M_PARTS)
COM_M = (COM_M_PREV[0] * (1 + COM_M_NET / 100.0), COM_M_PREV[1] * (1 + COM_M_NET / 100.0))
COM_S = (0.96, 1.46)        # +0.02: Tshopo total failure against Ituri recovery = widening spread,
#                             plus an ascertainment indicator that contradicts itself

# ---------------- DRC deaths: intra-CTE ----------------
ISO_PER_PCT_CTE = 0.20      # cut from the prior run's 0.31 to avoid double counting with
#                             ADJ_CTE_OUTSIDE, and because 0.31 was fitted on +-4% census moves
ADJ_CTE_CENSUS = ISO_PER_PCT_CTE * ISO_EFF * ISO_DAMP
ADJ_CTE_OUTSIDE = +0.60     # 252 of 604 NK patients (10 Nov), 212 of 540 (11 Nov), 227 (13 Nov)
#                             and 153 (14 Nov) cared for OUTSIDE a treatment or transit centre;
#                             Bas-Uele's 23-25 suspects in ordinary establishments; Nord-Ubangi
#                             with no treatment centre at all
ADJ_CTE_STRIKE = +0.40      # Kasenyi treatment-centre providers on strike over non-payment 8-13 Nov
ADJ_CTE_NONREPORT = -0.30   # partial unwind of last week's +1.20: the 71%/79% North Kivu
#                             case-management completeness flag is NOT renewed inside the cohort
#                             week.  Only partial, because non-renewal is weak evidence.
ADJ_CTE_OCCUPANCY = -0.35   # NK occupancy 41% (13 Nov) and 35% (14 Nov): 'the saturation of early
#                             November has receded'
ADJ_CTE_DYNBIAS = dynbias(G_DEATHS_REALISED)

CTE_M_PREV = (6.62, 9.38)
CTE_M_PARTS = [("ADJ_CTE_CENSUS", ADJ_CTE_CENSUS), ("ADJ_CTE_OUTSIDE", ADJ_CTE_OUTSIDE),
               ("ADJ_CTE_STRIKE", ADJ_CTE_STRIKE), ("ADJ_CTE_NONREPORT", ADJ_CTE_NONREPORT),
               ("ADJ_CTE_OCCUPANCY", ADJ_CTE_OCCUPANCY), ("ADJ_CTE_DYNBIAS", ADJ_CTE_DYNBIAS)]
CTE_M_NET = sum(v for _, v in CTE_M_PARTS)
CTE_M = (CTE_M_PREV[0] * (1 + CTE_M_NET / 100.0), CTE_M_PREV[1] * (1 + CTE_M_NET / 100.0))
CTE_S = (0.56, 0.99)        # +0.03: the census swung 651 -> 1 681 inside one week

W_COM = (0.545, 0.655)      # mid 0.600, down 0.020: like-for-like community share 61.0 -> 58.0 %
Q_DEATHS_CHG = +2.5
DEATHS_Q = (0.075 * (1 + Q_DEATHS_CHG / 100.0), 0.215 * (1 + Q_DEATHS_CHG / 100.0))

print()
print("DRC cases, median m   (previous U(%.2f, %.2f), mid %.2f d)"
      % (CASES_M_PREV[0], CASES_M_PREV[1], sum(CASES_M_PREV) / 2))
for nm, v in CASES_M_PARTS:
    print("    %-24s %+6.2f %%" % (nm, v))
print("    %-24s %+6.2f %%   -> m = U(%.3f, %.3f), mid %.2f d"
      % ("NET", CASES_M_NET, CASES_M[0], CASES_M[1], sum(CASES_M) / 2))
print("    s = U%s (unchanged) ; q_cases = U(%.3f, %.3f) (%+.1f %%) ; b_h = U(%.0f, %.0f) ; a_h = %.0f"
      % (CASES_S, CASES_Q[0], CASES_Q[1], Q_CASES_CHG, B_H[0], B_H[1], A_H))
print("    q_cases reasoning: the cohort week opened NO new hole (6 of 6 days published, itemised")
print("    and reconciling on three axes, no github/parser conflict), so the 2026-11-10 raise for")
print("    the 2 Nov double blackout is partly released; but 2 Nov did not fill and 2026-10-07/08")
print("    are blank for a sixth week, so the release is only 2 %, not the whole raise.")

print()
print("DRC deaths, community median m_com   (previous U(%.2f, %.2f), mid %.2f d)"
      % (COM_M_PREV[0], COM_M_PREV[1], sum(COM_M_PREV) / 2))
for nm, v in COM_M_PARTS:
    print("    %-24s %+6.2f %%" % (nm, v))
print("    %-24s %+6.2f %%   -> m_com = U(%.3f, %.3f), mid %.2f d"
      % ("NET", COM_M_NET, COM_M[0], COM_M[1], sum(COM_M) / 2))

print()
print("DRC deaths, intra-CTE median m_cte   (previous U(%.2f, %.2f), mid %.2f d)"
      % (CTE_M_PREV[0], CTE_M_PREV[1], sum(CTE_M_PREV) / 2))
for nm, v in CTE_M_PARTS:
    print("    %-24s %+6.2f %%" % (nm, v))
print("    %-24s %+6.2f %%   -> m_cte = U(%.3f, %.3f), mid %.2f d"
      % ("NET", CTE_M_NET, CTE_M[0], CTE_M[1], sum(CTE_M) / 2))
print("    s_com = U%s ; s_cte = U%s ; w_com = U%s" % (COM_S, CTE_S, W_COM))
print("    q_deaths = U(%.4f, %.4f), mid %.4f (%+.1f %%)"
      % (DEATHS_Q[0], DEATHS_Q[1], sum(DEATHS_Q) / 2, Q_DEATHS_CHG))
print("    q_deaths reasoning: the +314 is now confirmed real and confirmed unabsorbed for %d days,"
      % DAYS_SINCE_HARM)
print("    and Ituri's 493 'to be allocated' deaths have not moved in %d days - both say the lumpy"
      % (date(2026, 11, 12) - date(2026, 10, 16)).days)
print("    channel is live and slow.  Held down by the SAME facts read the other way: the longer")
print("    INSP declines the exercise, the more of that mass may end NEVER-reported (the other")
print("    task).  Hence a DECAYING raise: +8.0 % (3 Nov), +5.5 % (10 Nov), +2.5 % now.")

# =============================================================================================
# 6. The delay model
# =============================================================================================

head("6.  THE DELAY MODEL")

print("""
For one cohort member with occurrence day j (0 = Mon 9 Nov .. 6 = Sun 15 Nov, uniform in the week):

    with prob q      -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
    with prob (1-q)  -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)

Present in EW46's own report iff j + D <= 6; present by the end of horizon week +k iff
j + D <= 6 + 7k.  Hence, INSIDE EVERY DRAW,

    u0  = 1 - P(j+D <= 6)
    l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
    s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)

so u0 = sum_k l_k + s_4 and s_k = u0 - sum_{j<=k} l_j hold EXACTLY, and because
s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise they also hold AT EVERY QUANTILE LEVEL.
Each probability is evaluated analytically, P(j+D <= T) = (1/7) sum_{j=0..6} F_D(T-j), so the only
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
    cq = o.get("CASES_Q", CASES_Q)
    dq = o.get("DEATHS_Q", DEATHS_Q)
    bh_rng = o.get("B_H", B_H)
    q = rng.uniform(*(cq if metric == "cases" else dq))
    bh = rng.uniform(*bh_rng)
    if metric == "cases":
        comps = [(1.0, rng.uniform(*o.get("CASES_M", CASES_M)),
                  rng.uniform(*o.get("CASES_S", CASES_S)))]
    else:
        w = rng.uniform(*o.get("W_COM", W_COM))
        comps = [(w, rng.uniform(*o.get("COM_M", COM_M)), rng.uniform(*o.get("COM_S", COM_S))),
                 (1.0 - w, rng.uniform(*o.get("CTE_M", CTE_M)),
                  rng.uniform(*o.get("CTE_S", CTE_S)))]
    P = [p_reported_by(6 + 7 * k, comps, q, A_H, bh) for k in range(5)]
    u0 = 1.0 - P[0]
    lk = [P[k] - P[k - 1] for k in range(1, 5)]
    sk = [1.0 - P[k] for k in range(1, 5)]
    return u0, lk, sk, comps, q, bh


def run_mc(n, seed, metric, over=None):
    rng = random.Random(seed)
    U0, L, S = [], [[] for _ in range(4)], [[] for _ in range(4)]
    mean_routine = 0.0
    mean_mix = 0.0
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


head("7.  MONTE CARLO  (%d replicates, seed %d; identities asserted on EVERY draw)"
     % (N_DRAWS, SEED))

RESULTS = {}
for mi, metric in enumerate(["cases", "deaths"]):
    U0, L, S, mr, mm = run_mc(N_DRAWS, SEED + mi, metric)
    RESULTS[metric] = dict(U0=U0, L=L, S=S, mean_routine=mr, mean_mix=mm)
    print("%-7s routine mean delay %6.2f d   full mixture mean %6.2f d   raw MC median u0 %.4f  s4 %.4f"
          % (metric, mr, mm, quantiles(U0)[9], quantiles(S[3])[9]))

print()
print("LEVEL CHECK.  Chowell et al. (Epidemics 27:123-131), North Kivu 2018-19: mean reporting")
print("delay 11.6 d (95% CI 11.3-11.9).  The comparable quantity is the CASE ROUTINE mean, here")
print("%.2f d (%+.1f %% vs the point estimate; the 2026-11-10 run printed 11.62 d)."
      % (RESULTS["cases"]["mean_routine"], 100.0 * (RESULTS["cases"]["mean_routine"] / 11.6 - 1.0)))
print("The excess of the MIXTURE mean (%.2f d) over that CI is entirely the lumpy channel, pinned"
      % RESULTS["cases"]["mean_mix"])
print("to a harmonisation route observed to run 99 days and now %d days unsettled on its second"
      % DAYS_SINCE_HARM)
print("instance, in an outbreak more than twice the size of the 2018-19 one.")
print()
print("External anchor (epiforecasts.io BVD outbreak-size analysis, data to 6 Sep 2026, last")
print("updated 9 Sep 2026, re-fetched 2026-11-17 and UNCHANGED): onset-to-report Gamma with")
print("implied mean ~4 d, onset-to-death (two convolved Gammas) implied mean ~13 d, and an")
print("onset-to-NOTIFICATION delay of mean ~20 d which that analysis deliberately does not use.")
print("Report-as-confirmed sits downstream of detection, so a routine case mean of %.1f d and a"
      % RESULTS["cases"]["mean_routine"])
print("death mean of %.1f d sit between those two anchors, as they should.  NO current-outbreak"
      % RESULTS["deaths"]["mean_routine"])
print("count is taken from that page.")

# =============================================================================================
# 8. Published quantiles with exact median coherence
# =============================================================================================

head("8.  PUBLISHED QUANTILES")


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
    print("%-6s  unreported_this_week  median %.3f   (90%% PI %.3f - %.3f)"
          % (metric, u0[9], u0[0], u0[18]))
    print("        late +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f"
          % tuple(rows[("late_report_fraction", k)][9] for k in range(1, 5)))
    print("        still +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f  (+4 90%% PI %.3f - %.3f)"
          % (tuple(rows[("still_unreported_fraction", k)][9] for k in range(1, 5)) +
             (rows[("still_unreported_fraction", 4)][0],
              rows[("still_unreported_fraction", 4)][18])))
    chk = sum(rows[("late_report_fraction", k)][9] for k in range(1, 5)) + \
        rows[("still_unreported_fraction", 4)][9]
    print("        identity on published medians: sum(l_k) + s4 = %.3f  vs u0 %.3f" % (chk, u0[9]))
    assert abs(chk - u0[9]) < 1e-9
    share1 = rows[("late_report_fraction", 1)][9] / u0[9]
    share14 = sum(rows[("late_report_fraction", k)][9] for k in range(1, 5)) / u0[9]
    print("        of the MISSING mass, %.0f %% arrives in week +1 and %.0f %% within four weeks."
          % (100 * share1, 100 * share14))

# =============================================================================================
# 9. Sensitivity
# =============================================================================================

head("9.  SENSITIVITY  (median u0 / s4, one block at a time, paired 40 000-draw stream)")

SENS_N = 40000


def sens(metric, **over):
    U0, L, S, _, _ = run_mc(SENS_N, SEED + (0 if metric == "cases" else 1), metric, over)
    return quantiles(U0)[9], quantiles(S[3])[9]


CASES_SENS = [
    ("baseline (DRC cases)", {}),
    ("cases m held at 2026-11-10's U(4.92, 8.47)", dict(CASES_M=CASES_M_PREV)),
    ("cases m lengthened a further +3 %", dict(CASES_M=(CASES_M[0] * 1.03, CASES_M[1] * 1.03))),
    ("LAB_TPC_CAP removed (raw -8.40 % lab signal)",
     dict(CASES_M=(CASES_M_PREV[0] * (1 + (CASES_M_NET - ADJ_CASES_LAB
                                           - LAB_PER_PCT * LAB_TPC_CHG * LAB_WEIGHT) / 100.0),
                   CASES_M_PREV[1] * (1 + (CASES_M_NET - ADJ_CASES_LAB
                                           - LAB_PER_PCT * LAB_TPC_CHG * LAB_WEIGHT) / 100.0)))),
    ("cases s held at U(0.78, 1.25)", dict(CASES_S=(0.78, 1.25))),
    ("cases q held at 2026-11-10's U(0.045, 0.150)", dict(CASES_Q=(0.045, 0.150))),
    ("b_h held at U(56, 109)", dict(B_H=(56.0, 109.0))),
    ("b_h at U(42, 46)  (van de Kassteele-like)", dict(B_H=(42.0, 46.0))),
]
DEATHS_SENS = [
    ("baseline (DRC deaths)", {}),
    ("deaths m_com held at U(8.90, 13.85)", dict(COM_M=COM_M_PREV)),
    ("deaths m_cte held at U(6.62, 9.38)", dict(CTE_M=CTE_M_PREV)),
    ("deaths s_com held at U(0.96, 1.44)", dict(COM_S=(0.96, 1.44))),
    ("deaths w_com held at U(0.565, 0.675)", dict(W_COM=(0.565, 0.675))),
    ("deaths q held at U(0.075, 0.215)", dict(DEATHS_Q=(0.075, 0.215))),
    ("deaths b_h held at U(56, 109)", dict(B_H=(56.0, 109.0))),
    ("deaths b_h at U(42, 46)", dict(B_H=(42.0, 46.0))),
]
for metric, grid in (("cases", CASES_SENS), ("deaths", DEATHS_SENS)):
    base = None
    for label, over in grid:
        u, s = sens(metric, **over)
        if base is None:
            base = (u, s)
            print("  %-46s u0 %.3f        s4 %.3f" % (label, u, s))
        else:
            print("  %-46s u0 %.3f (%+.3f) s4 %.3f (%+.3f)"
                  % (label, u, u - base[0], s, s - base[1]))
    print()

# =============================================================================================
# 10. Implied counts (context only - NOT a count forecast)
# =============================================================================================

head("10.  IMPLIED COUNTS (context only - NOT a count forecast)")

print("The published series is by REPORT DATE, so a reporting week's total mixes occurrence weeks.")
print("Under week-on-week growth G of the eventually-reported occurrence cohort,")
print("    R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ].")
print("EW46 is covered 6 of 7 days, so R_W must first be completed with the Sunday share.")
print()
SUN_MID = sum(SUNDAY_SHARE) / 2
RW_C = EW46_MS_C / (1 - SUN_MID)
RW_D = EW46_MS_D / (1 - SUN_MID)
print("  Sunday share U(%.2f, %.2f), centre %.3f  (rule KEPT from the 2026-11-10 run, 4.2)"
      % (SUNDAY_SHARE[0], SUNDAY_SHARE[1], SUN_MID))
print("  cases : Mon-Sat %d  -> completed week %.0f   (range %.0f - %.0f)"
      % (EW46_MS_C, RW_C, EW46_MS_C / (1 - SUNDAY_SHARE[0]), EW46_MS_C / (1 - SUNDAY_SHARE[1])))
print("  deaths: Mon-Sat %d  -> completed week %.0f   (range %.0f - %.0f)"
      % (EW46_MS_D, RW_D, EW46_MS_D / (1 - SUNDAY_SHARE[0]), EW46_MS_D / (1 - SUNDAY_SHARE[1])))
print()
G_CENTRE, G_LO, G_HI = 1.00, 0.84, 1.16
print("  G centred %.2f on [%.2f, %.2f].  Realised Mon-Sat ratios: %.3f (cases) and %.3f (deaths)."
      % (G_CENTRE, G_LO, G_HI, G_CASES_REALISED, G_DEATHS_REALISED))
print("  The 2026-11-10 run centred 0.94 on [0.80, 1.08]: the case ratio landed INSIDE but above")
print("  its centre and the DEATH ratio landed just OUTSIDE its upper edge (%.3f > 1.08), so the"
      % G_DEATHS_REALISED)
print("  interval is re-centred on 1.00 and widened.")
print()
for G in (G_LO, G_CENTRE, G_HI):
    out = {}
    for nm, RW in (("cases", RW_C), ("deaths", RW_D)):
        u0 = PUB[nm][("unreported_this_week", 0)][9]
        lk = [PUB[nm][("late_report_fraction", k)][9] for k in range(1, 5)]
        s4 = PUB[nm][("still_unreported_fraction", 4)][9]
        fac = (1 - u0) + sum(lk[k] / G ** (k + 1) for k in range(4)) + s4 / G ** 5.5
        I = RW / fac
        out[nm] = (I, I * (1 - u0), I * sum(lk), I * s4)
    print("   G = %.2f : cases cohort %4.0f (in-week %3.0f, late +1..+4 %3.0f, later %3.0f) | "
          "deaths cohort %4.0f (in-week %3.0f, late %3.0f, later %3.0f) | implied cohort CFR %.1f %%"
          % ((G,) + out["cases"] + out["deaths"] + (100.0 * out["deaths"][0] / out["cases"][0],)))
print("   series crude cumulative CFR %.1f %% (%d/%d); EW46 report-date ratio %.1f %% (%d/%d)"
      % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_CASES,
         100.0 * EW46_MS_D / EW46_MS_C, EW46_MS_D, EW46_MS_C))
print()
print("   READ THE CFR DIAGNOSTIC WITH CARE THIS WEEK.  At G = 1 the bracket collapses to 1 for")
print("   both metrics, so the implied cohort CFR is identically the completed week's own")
print("   report-date ratio (%.1f %%) and carries no information.  The diagnostic is informative"
      % (100.0 * RW_D / RW_C))
print("   only away from G = 1, and there it says that the crude cumulative CFR of %.1f %% is"
      % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES))
print("   recovered at G = 0.84, i.e. only if the cohort is SHRINKING.  The deeper reason the")
print("   diagnostic is weak this week is that a SINGLE shared G is no longer appropriate: the")
print("   two metrics' realised Mon-Sat growth parted company (%.3f vs %.3f).  The identity is"
      % (G_CASES_REALISED, G_DEATHS_REALISED))
print("   kept single-G for comparability with earlier runs, and this is recorded as its limit.")
print("   None of this feeds the published fractions.")

# =============================================================================================
# 11. Scoring the previous runs
# =============================================================================================

head("11.  THE 2026-11-10 FORECAST SCORED AGAINST WHAT THE REFRESHED SERIES NOW SHOWS")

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
print("WHAT IS AND IS NOT SCORABLE.  The series is a REPORT-DATE cumulative that never revises")
print("(asserted in section 2), so occurrence-date backfill for EW45 is invisible in it BY")
print("CONSTRUCTION: a late EW45 report appears inside a LATER reporting week's increment, never")
print("as a correction to EW45.  What IS scorable: the completion rule, the growth interval, each")
print("judgement call against the next week's evidence, and the pipeline diagnoses.")
print()
for line in [
    "1. COMPLETION RULE - PASSED, and decisively.  It drew U(0.11, 0.20) centre 0.155 and completed",
    "   EW45 at 459 cases / 233 deaths.  Realised: %d / %d (Sunday shares %.1f %% / %.1f %%), i.e."
    % (fullweek(cases, date(2026, 11, 8)), fullweek(deaths, date(2026, 11, 8)),
       100 * EW45_SUN_C, 100 * EW45_SUN_D),
    "   errors of %+.1f %% and %+.1f %% against the previous run's +5.1 %% / +10.0 %%.  KEPT UNCHANGED."
    % (100 * (459 / fullweek(cases, date(2026, 11, 8)) - 1),
       100 * (233 / fullweek(deaths, date(2026, 11, 8)) - 1)),
    "2. GROWTH INTERVAL - HALF FAILED.  Centred 0.94 on [0.80, 1.08]; realised %.3f (cases, inside"
    % G_CASES_REALISED,
    "   but above centre) and %.3f (deaths, just OUTSIDE the upper edge).  Deaths and cases have"
    % G_DEATHS_REALISED,
    "   parted company.  -> re-centred to 1.00 on [0.84, 1.16].",
    "3. q_deaths / the harmonisation - VINDICATED AGAIN, and the raise decays again.  The +314 has",
    "   not re-entered in %d days; the death chain is smooth and the CFR printed 48.7-48.9 %% every"
    % DAYS_SINCE_HARM,
    "   day of the cohort week.  A SECOND stalled channel surfaced: Ituri's 493 'to be allocated'",
    "   deaths unchanged for %d days.  -> q_deaths +2.5 %% (after +8.0 %%, +5.5 %%), b_h to U(56, %d)."
    % ((date(2026, 11, 12) - date(2026, 10, 16)).days, DAYS_SINCE_JUL22),
    "4. THE LAB DAMPING RULE - PASSED ON DIRECTION, FAILED ON SCALE.  Its run-length rule correctly",
    "   gives weight %.2f for a second consecutive 'short' reading.  But its LINEAR magnitude rule,"
    % LAB_WEIGHT,
    "   fed this week's %+.1f %% tests-per-confirmed-case, returns %.1f %% - five times the largest"
    % (LAB_TPC_CHG, -LAB_PER_PCT * LAB_TPC_CHG),
    "   move the series has ever made, from a denominator that now openly mixes new, re-sample and",
    "   post-mortem specimens.  -> LAB_TPC_CAP = %.1f %% added.  This is the methodological change" % LAB_TPC_CAP,
    "   of the run, and the sensitivity grid prices it explicitly.",
    "5. ITS m_cases +4.26 % - WRONG-FOOTED FOR THE SECOND WEEK RUNNING, in the opposite direction.",
    "   It raised m on six deteriorating front-end indicators.  FOUR of the six reversed within one",
    "   week: contact follow-up %+.2f pp, Ituri ring opening %+.1f pp, the 262-suspect investigation"
    % (CFU_CHG_PP, RING_ITURI_EW46 - RING_ITURI_EW45),
    "   backlog cleared, and the Viadana strike front formally lifted on 13 Nov.  The lesson is now",
    "   recorded twice: SINGLE-WEEK FRONT-END MOVES IN THIS OUTBREAK MEAN-REVERT.  This run",
    "   therefore produces a NEAR-WASH on m_cases (%+.2f %%) built from fourteen separately named," % CASES_M_NET,
    "   separately damped channels, seven each way, and spends the uncertainty on s rather than m.",
    "6. ITS m_com +4.44 %% - PARTLY WRONG-FOOTED.  Ituri burial completion recovered %+.2f pp (but is"
    % (BURIAL_ITURI_EW46 - BURIAL_ITURI_EW45),
    "   still 10.8 pp below EW44), while Tshopo's burial channel failed completely on five days.",
    "   -> m_com %+.2f %%, driven mostly by the dynamical-bias term now that deaths are rising." % COM_M_NET,
    "7. ITS w_com RE-CENTRING DOWN - CONFIRMED.  The like-for-like community share fell %.1f -> %.1f %%."
    % (COM_SHARE_EW45, COM_SHARE_EW46),
    "   -> w_com to U%s, mid %.3f." % (W_COM, sum(W_COM) / 2),
    "8. ITS BLANK-CELL DIAGNOSIS - HOLDS, but the cohort week is CLEAN.  2026-11-02 did not fill and",
    "   2026-10-07/08 are blank for a sixth week, so the durable holes are confirmed durable; but",
    "   EW46 published all six of its days with no blank cell and no github/parser conflict.",
    "   -> q_cases released by only 2 %.",
    "9. TAIL DRIFT - FLAGGED.  s4 has risen every week since 2026-09-29 (cases 0.098 -> %.3f, deaths"
    % PUB["cases"][("still_unreported_fraction", 4)][9],
    "   0.170 -> %.3f), largely because b_h is re-anchored on an overdue counter that grows by 7"
    % PUB["deaths"][("still_unreported_fraction", 4)][9],
    "   days a week.  The 'b_h held at U(56, 109)' sensitivity row prices exactly that mechanism.",
    "   The drift is defensible only while the lumpy channel stays LATE rather than NEVER; the",
    "   decaying q_deaths raise is the brake applied against it.",
]:
    print("   " + line if not line.startswith("   ") else line)

# =============================================================================================
# 12. Write the CSV and self-check
# =============================================================================================

head("12.  WRITE AND SELF-CHECK")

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
            assert v <= cap + 1e-12, ("still_unreported must be non-increasing and <= u0",
                                      metric, c, k)
            cap = v
    u0m = float(mrows[("unreported_this_week", "0")]["median"])
    lsum = sum(float(mrows[("late_report_fraction", "+%d" % k)]["median"]) for k in range(1, 5))
    s4 = float(mrows[("still_unreported_fraction", "+4")]["median"])
    assert abs(u0m - (lsum + s4)) < 1e-9, (metric, u0m, lsum, s4)
    for k in range(1, 5):
        sk = float(mrows[("still_unreported_fraction", "+%d" % k)]["median"])
        pref = sum(float(mrows[("late_report_fraction", "+%d" % j)]["median"])
                   for j in range(1, k + 1))
        assert abs(sk - (u0m - pref)) < 1e-9, (metric, k)
print("self-check: 18 rows, header byte-identical to the 2026-11-10 file, CRLF, all fractions in")
print("[0,1] at 3 dp, rows ascending lo90..hi90, still_unreported non-increasing in k and <= u0 at")
print("EVERY quantile level, both identities exact on the published medians and on every draw.")
print()
print("bytes written: %d" % len(raw))
rule()
