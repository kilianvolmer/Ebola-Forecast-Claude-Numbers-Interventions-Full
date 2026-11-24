#!/usr/bin/env python3
# =============================================================================================
#  Reporting-delay / backfill nowcast - 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-11-24   cohort = epi week 47 (Mon 16 Nov - Sun 22 Nov 2026)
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
#  Standard library only.  Deterministic: seed 20261124.  Runs in ~1-2 minutes.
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

FORECAST_DATE = date(2026, 11, 24)
CONTRACT_SERIES_END = date(2026, 11, 20)
CONTRACT_ANCHOR_CASES = 11762
CONTRACT_ANCHOR_DEATHS = 5775
COUNTRY = "DRC"

N_DRAWS = 120000
SEED = 20261124

OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       "%s_full.csv" % FORECAST_DATE.isoformat())
PRIOR_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-17_full.csv")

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
assert CURRENT_WEEK_ENDING == date(2026, 11, 22)
COHORT_DAYS = [CURRENT_WEEK_ENDING - timedelta(days=i) for i in range(6, -1, -1)]
HORIZON_WEEK_ENDING = {k: CURRENT_WEEK_ENDING + timedelta(days=7 * k) for k in range(0, 5)}
assert [HORIZON_WEEK_ENDING[k] for k in range(1, 5)] == [
    date(2026, 11, 29), date(2026, 12, 6), date(2026, 12, 13), date(2026, 12, 20)]
print("forecast_date      : %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
print("current_week_ending: %s (%s)  -> cohort = %s .. %s  (epi week 47)"
      % (CURRENT_WEEK_ENDING, CURRENT_WEEK_ENDING.strftime("%A"),
         COHORT_DAYS[0], COHORT_DAYS[-1]))
print("horizons +1..+4    : %s" % ", ".join(str(HORIZON_WEEK_ENDING[k]) for k in range(1, 5)))
print("days_from_anchor   : horizon 0 = %+d d, +1..+4 = %s"
      % ((CURRENT_WEEK_ENDING - ANCHOR_DATE).days,
         ", ".join("%+d d" % (HORIZON_WEEK_ENDING[k] - ANCHOR_DATE).days for k in range(1, 5))))
print("THE COHORT WEEK EXTENDS %d DAYS PAST THE ANCHOR: Sat 21 and Sun 22 Nov are BOTH"
      % (CURRENT_WEEK_ENDING - ANCHOR_DATE).days)
print("unobserved, against ONE unobserved day in each of the previous seven runs.  Only 5 of the")
print("cohort's 7 days are published, so the week's own evidence base is thinner than usual.")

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
print("   -> 2026-11-02 did NOT fill (3rd week); 2026-10-07/08 blank for a SEVENTH week.")
print("   -> the five published cohort days (16-20 Nov) carry both metrics, no blank cell.")

conf_dates = sorted(c["date"] for c in META["github_parser_conflicts"])
print("   github/parser conflicts, newest 3 : %s   (none inside the cohort week)"
      % ", ".join(conf_dates[-3:]))
assert max(conf_dates) == "2026-11-06"

# the series NEVER revises: values the previous run quoted are unchanged
assert deaths[date(2026, 10, 30)] == 5058, "2026-10-30 still carries the PRE-harmonisation 5058"
assert cases[date(2026, 10, 31)] == 10467 and deaths[date(2026, 10, 31)] == 5103
assert cases[date(2026, 11, 7)] == 10920 and deaths[date(2026, 11, 7)] == 5323
assert cases[date(2026, 11, 14)] == 11376 and deaths[date(2026, 11, 14)] == 5568
print()
print("   NO value published before the cohort week changed since the 2026-11-17 run")
print("   (2026-10-30 = %d, 2026-10-31 = %d/%d, 2026-11-07 = %d/%d, 2026-11-14 = %d/%d:"
      % (deaths[date(2026, 10, 30)], cases[date(2026, 10, 31)], deaths[date(2026, 10, 31)],
         cases[date(2026, 11, 7)], deaths[date(2026, 11, 7)],
         cases[date(2026, 11, 14)], deaths[date(2026, 11, 14)]))
print("   the previous run's own anchor, all unchanged).")
print("   This REPORT-DATE cumulative never revises: backfill can only appear as an addition")
print("   to a LATER reporting week, never as a correction to the week it belongs to.")

# =============================================================================================
# 3. The cohort week against three independent axes
# =============================================================================================

head("3.  THE COHORT WEEK (EW47) AGAINST THREE INDEPENDENT AXES")

# (SitRep, reporting day, new cases, new deaths, community deaths, intra-CTE deaths, samples)
# source: spread_summary.json entry 0 (daily INSP narrative, SitReps N 185-190);
#         npi_summary.json entry 5 and context_summary.json entry 265 for the sample totals.
NARRATIVE = [
    (185, date(2026, 11, 15), 56, 25, 18, 7, 435),
    (186, date(2026, 11, 16), 72, 39, 20, 19, 488),
    (187, date(2026, 11, 17), 109, 48, 34, 14, 668),
    (188, date(2026, 11, 18), 67, 37, 24, 13, 643),
    (189, date(2026, 11, 19), 43, 37, 22, 15, 753),
    (190, date(2026, 11, 20), 39, 23, 17, 6, 625),
]
NARR = {d: (c, dd, com, cte, smp) for (_, d, c, dd, com, cte, smp) in NARRATIVE}

print("day        SitRep  new cases  new deaths  community  intra-CTE  samples  series dCases dDeaths")
ax1 = ax2 = ax3c = ax3d = 0
AX3_FAIL = []
for n, d, c, dd, com, cte, smp in NARRATIVE:
    prev = d - timedelta(days=1)
    sc = cases[d] - cases[prev] if (d in cases and prev in cases) else None
    sd = deaths[d] - deaths[prev] if (d in deaths and prev in deaths) else None
    print("%s  N%3d   %9d  %10d  %9d  %9d  %7d  %12s %7s%s"
          % (d, n, c, dd, com, cte, smp,
             "-" if sc is None else sc, "-" if sd is None else sd,
             "   <- deaths differ by %+d" % (sd - dd) if (sd is not None and sd != dd) else ""))
    assert com + cte == dd, (d, com, cte, dd)          # axis 1
    ax1 += 1
    if sc is not None:
        assert sc == c, (d, sc, c)
        ax3c += 1
        if sd == dd:
            ax3d += 1
        else:
            AX3_FAIL.append((d, sd, dd))

# axis 2: laboratory positives of the day == the day's new confirmations
LAB_POS = {date(2026, 11, 15): 56, date(2026, 11, 16): 72, date(2026, 11, 17): 109,
           date(2026, 11, 18): 67, date(2026, 11, 19): 43, date(2026, 11, 20): 39}
for d, p in LAB_POS.items():
    assert p == NARR[d][0], (d, p)
    ax2 += 1

print()
print("axis 1  community + intra-CTE deaths = the day's confirmed deaths : %d of %d days" % (ax1, 6))
print("axis 2  laboratory positives of the day = new confirmations       : %d of %d days" % (ax2, 6))
print("axis 3  series increment = narrative new count, CASES             : %d of %d days" % (ax3c, 6))
print("axis 3  series increment = narrative new count, DEATHS            : %d of %d days" % (ax3d, 6))
for d, sd, dd in AX3_FAIL:
    print("        MISMATCH on %s: series %+d, narrative %d (20+19) - a %+d-death difference,"
          % (d, sd, dd, sd - dd))
    print("        the first axis-3 failure since the 2026-11-03 run.  Small, but a reconciliation")
    print("        discrepancy inside the cohort week: it is why q_cases/q_deaths are not released.")
assert len(AX3_FAIL) == 1 and AX3_FAIL[0][0] == date(2026, 11, 16)
print()
print("The table spans Sun 15 Nov (EW46's Sunday, now observed) through Fri 20 Nov.  The cohort's")
print("OWN Saturday AND Sunday (21-22 Nov) are unobserved - twice the missing evidence of any")
print("previous run in this series.")

# =============================================================================================
# 4. Truncation and delay-shape evidence
# =============================================================================================

head("4.  TRUNCATION AND DELAY-SHAPE EVIDENCE, WITH ARITHMETIC")


def monfri(metric, sun):
    """Mon-Fri increment of the week ending on Sunday `sun` (= cum(Fri) - cum(prev Sun))."""
    return metric[sun - timedelta(days=2)] - metric[sun - timedelta(days=7)]


def fullweek(metric, sun):
    return metric[sun] - metric[sun - timedelta(days=7)]


print("4.1  Report-date weekly increments (like-for-like Mon-Fri, because the anchor is a Friday)")
print()
print("  week ending   dCases 7d  dDeaths 7d   dCases Mon-Fri  dDeaths Mon-Fri  Sat+Sun share c / d")
WEEKS = [date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11), date(2026, 10, 18),
         date(2026, 10, 25), date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 15),
         date(2026, 11, 22)]
SATSUN_HIST = []
for sun in WEEKS:
    mf_c, mf_d = monfri(cases, sun), monfri(deaths, sun)
    if sun in cases:
        fc, fd = fullweek(cases, sun), fullweek(deaths, sun)
        sc, sd = (fc - mf_c) / fc, (fd - mf_d) / fd
        SATSUN_HIST.append((sun, sc, sd))
        print("  %s   %9d  %10d   %14d  %15d   %5.3f / %5.3f" % (sun, fc, fd, mf_c, mf_d, sc, sd))
    else:
        print("  %s   %9s  %10s   %14d  %15d   <- cohort week, Sat+Sun unobserved"
              % (sun, "-", "-", mf_c, mf_d))

EW46_MF_C, EW46_MF_D = monfri(cases, date(2026, 11, 15)), monfri(deaths, date(2026, 11, 15))
EW47_MF_C, EW47_MF_D = monfri(cases, date(2026, 11, 22)), monfri(deaths, date(2026, 11, 22))
assert (EW46_MF_C, EW46_MF_D) == (326, 178) and (EW47_MF_C, EW47_MF_D) == (330, 182)

G_CASES_REALISED = EW47_MF_C / EW46_MF_C
G_DEATHS_REALISED = EW47_MF_D / EW46_MF_D
print()
print("  EW46 -> EW47 Mon-Fri ratios: cases %.4f (%+.2f%%), deaths %.4f (%+.2f%%)"
      % (G_CASES_REALISED, 100 * (G_CASES_REALISED - 1),
         G_DEATHS_REALISED, 100 * (G_DEATHS_REALISED - 1)))
print("  Both metrics are now very slightly RISING and have re-converged: last week they parted")
print("  company (cases -0.5 %, deaths +8.6 %).  The death growth has decelerated sharply.")
print()
print("  WITHIN-WEEK SHAPE (the week's most striking feature):")
print("    cases  16-20 Nov: %s" % [NARR[date(2026, 11, d)][0] for d in range(16, 21)])
print("    deaths 16-20 Nov: %s" % [NARR[date(2026, 11, d)][1] for d in range(16, 21)])
print("    A spike of 109 on 17 Nov (+51.4 % on the previous day, 71 of the 109 in North Kivu),")
print("    then 67, 43, 39 - the two lowest daily case counts since early October, with national")
print("    positivity at 5.7 % and 6.2 % on 19-20 Nov, the lowest of the series, on the two")
print("    LARGEST sample days of the series (753 and 625).  The 17 Nov spike is almost certainly")
print("    the North Kivu pending-sample pool of 14 Nov (118 of 250 samples still being processed,")
print("    context_summary 29) clearing: a documented 2-3-day LABORATORY backlog, not a")
print("    months-long harmonisation.  That belongs in the DISPERSION of the routine channel, not")
print("    in the median and not in the lumpy channel q (4.5).")

# ---- 4.2 Sat+Sun completion rule --------------------------------------------------------------
print()
print("4.2  The completion rule must change: TWO days are unobserved, not one")
print()
ss_c = [x[1] for x in SATSUN_HIST]
ss_d = [x[2] for x in SATSUN_HIST]
print("  Sat+Sun share of the reporting week, 8 observed weeks")
print("    cases  %s  mean %.3f  last 3 mean %.3f"
      % (" ".join("%.3f" % v for v in ss_c), sum(ss_c) / len(ss_c), sum(ss_c[-3:]) / 3))
print("    deaths %s  mean %.3f  last 3 mean %.3f"
      % (" ".join("%.3f" % v for v in ss_d), sum(ss_d) / len(ss_d), sum(ss_d[-3:]) / 3))
SATSUN_SHARE = (0.21, 0.31)
print("  SATSUN_SHARE = U(%.2f, %.2f), centre %.3f." % (SATSUN_SHARE + (sum(SATSUN_SHARE) / 2,)))
print("  Centred on the NOVEMBER regime (last three weeks 0.245-0.285 on both metrics), not on")
print("  the 8-week mean, because the weekend share stepped down at the start of November and")
print("  because the previous run's Sunday-share rule over-predicted the share and therefore")
print("  OVER-completed the week (4.8, item 1).  It feeds the implied counts only.")

# ---- 4.3 laboratory block, like-for-like Mon-Fri ----------------------------------------------
print()
print("4.3  Laboratory throughput, like-for-like Mon-Fri (5 published days each side)")

NARR_ALL = dict(NARR)
# EW46 Mon-Fri from the 2026-11-17 run's own table (spread_summary entry 0, SitReps N179-183)
NARR_ALL.update({
    date(2026, 11, 9): (52, 33, 19, 14, 557),
    date(2026, 11, 10): (72, 46, 30, 16, 603),
    date(2026, 11, 11): (83, 38, 28, 10, 647),
    date(2026, 11, 12): (57, 34, 19, 15, 602),
    date(2026, 11, 13): (62, 27, 14, 13, 485),
})
EW46_MONFRI = [date(2026, 11, d) for d in (9, 10, 11, 12, 13)]
EW47_MONFRI = [date(2026, 11, d) for d in (16, 17, 18, 19, 20)]


def lab_block(days):
    s = sum(NARR_ALL[d][4] for d in days)
    p = sum(NARR_ALL[d][0] for d in days)
    return s, p, s / len(days), 100.0 * p / s, s / p


a = lab_block(EW46_MONFRI)
b = lab_block(EW47_MONFRI)
print()
print("                      samples   per day   positives   positivity   tests per confirmed case")
print("  EW46 Mon-Fri  %10d  %8.1f  %10d   %8.2f %%   %12.3f" % (a[0], a[2], a[1], a[3], a[4]))
print("  EW47 Mon-Fri  %10d  %8.1f  %10d   %8.2f %%   %12.3f" % (b[0], b[2], b[1], b[3], b[4]))
LAB_PERDAY_CHG = 100.0 * (b[2] / a[2] - 1.0)
LAB_POSITIVITY_CHG = b[3] - a[3]
LAB_TPC_CHG = 100.0 * (b[4] / a[4] - 1.0)
print("  change        %+9.1f %%            %+6.2f pp            %+6.2f %%"
      % (LAB_PERDAY_CHG, LAB_POSITIVITY_CHG, LAB_TPC_CHG))
print()
print("  More tests, LOWER positivity, MORE tests per confirmed case = the EXPANSION signature,")
print("  pointing to a SHORTER confirmation delay.  Direction history: EW38 long, EW39 short,")
print("  EW40 long, EW41 short, EW42 short, EW43 short, EW44 long, EW45 short, EW46 short,")
print("  EW47 short -> direction run length 3.")
LAB_RUN_LENGTH = 3
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (LAB_RUN_LENGTH - 1))   # symmetric rule adopted 2026-11-03
LAB_PER_PCT = 0.392        # % shortening of m per 1% rise in tests-per-confirmed-case
LAB_TPC_CAP = 8.0          # introduced 2026-11-17; KEPT - see below
LAB_TPC_EFF = min(LAB_TPC_CHG, LAB_TPC_CAP)
print("  LAB_WEIGHT = min(0.8, 0.5 + 0.1*(run-1)) = %.2f" % LAB_WEIGHT)
print("  LAB_TPC_CAP = %.1f %% KEPT: the sample totals still openly mix new suspect samples with"
      % LAB_TPC_CAP)
print("  control re-samples and post-mortem samples (19 Nov North Kivu: 113 new, 130 follow-up")
print("  controls, 15 from deaths - npi_summary 5), so tests-per-confirmed-case still overstates")
print("  case-finding expansion; and WHO states for 15 Nov that the priority has shifted 'from")
print("  expansion to consolidation', i.e. the throughput-to-turnaround mapping is saturating.")
print("  effective signal = min(%.2f, %.1f) = %.2f %%" % (LAB_TPC_CHG, LAB_TPC_CAP, LAB_TPC_EFF))

# ---- 4.4 THE NEW EVIDENCE: a published onset-to-report delay for THIS outbreak -----------------
print()
print("4.4  *** NEW THIS RUN - WHO PUBLISHES AN ONSET-TO-REPORT DELAY FOR THIS OUTBREAK ***")
WHO_MED = 5.0
WHO_P90 = 14.0
WHO_SIGMA = math.log(WHO_P90 / WHO_MED) / 1.2815515655446004
print("""
  context_summary entry 405 (WHO external situation report 27, data as of 15 November 2026):
  'confirmed cases recorded in the DHIS2 line list by week of symptom onset ... declined
  gradually ... to 370 in week 43 and 306 in week 44, but ... weeks 44 to 46 are still
  incomplete because of the delay between symptom onset and reporting, whose MEDIAN IS FIVE
  DAYS and whose 90TH PERCENTILE IS 14 DAYS.'

  Every previous run in this series listed the absence of exactly this quantity as THE dominant
  uncertainty ('No onset-to-report or death-to-report gap is published by INSP or WHO for this
  outbreak' - reasoning/2026-11-17..., 3.8).  It is now published, and it is in-repo.""")
print("  A lognormal with median %.1f d and 90th percentile %.1f d has sigma = ln(%.0f/%.0f)/1.2816"
      % (WHO_MED, WHO_P90, WHO_P90, WHO_MED))
print("  = %.4f and mean %.2f d." % (WHO_SIGMA, WHO_MED * math.exp(WHO_SIGMA ** 2 / 2)))
print("""
  THREE REASONS IT CANNOT BE ADOPTED RAW.

  (a) It is RIGHT-TRUNCATED.  WHO computed it from the line list as it stood on 15 November:
      cases still unreported contribute nothing, so the tail is censored.  Charniga et al. 2024:
      'Not accounting for right truncation can lead to underestimating the mean delay', and
      'Right truncation causes the observed forward distribution to be shorter than the true
      underlying [one]'; Park et al. put the understatement at 'up to 50 %' for a FAST-GROWING
      epidemic with long delays.  This outbreak is flat to slightly declining (WHO: 1 369
      confirmed cases in weeks 44-46 against 1 468 in weeks 41-43, -6.7 %), and Charniga et al.
      add that 'in a declining epidemic, right truncation will have a smaller impact', so the
      correction belongs at the SMALL end of that range.
  (b) It is measured on the ONSET-DATED SUBSET only.  Only cases with a recorded symptom-onset
      date appear in that curve.  The one published coverage figure for this outbreak
      (context_summary 67, INSP analyses for 27 July 2026) is that the symptom-onset curve
      covered 2 567 of 3 360 confirmed cases - 76.4 %.  The missing quarter is predominantly the
      post-mortem-ascertained cases, which are the SLOWEST to be confirmed.  The cohort this task
      forecasts is ALL cases that will eventually be reported as confirmed, including those.
  (c) 'Reporting' into DHIS2 is not identical to appearing in the INSP national cumulative, and
      the direction of that difference is not determinable from the permitted evidence.

  SO THE CASE MODEL IS RESTRUCTURED INTO TWO ROUTINE CHANNELS (the methodological change of the
  run): a fast ONSET-DATED channel anchored on the WHO measurement, and a slow NON-ONSET-DATED /
  POST-MORTEM-ASCERTAINED channel anchored on the published onset-to-death delay.  The mixture
  weight is the onset-dated share w_od.""")

# ---- internal cross-check of the onset-dated share ---------------------------------------------
print("  CROSS-CHECK OF w_od FROM THE SAME WHO PARAGRAPH (independent of the July figure).")
print("  If the onset-week curve contains only the onset-dated cases, then for onset week w")
print("      (onset-week count as of 15 Nov) = w_od * I_w * F_od(days elapsed),")
print("  and in a flat epidemic I_w is approximated by the REPORT-week increment of the series.")


def lnorm_cdf_raw(x, med, sig):
    if x <= 0.0:
        return 0.0
    return 0.5 * (1.0 + math.erf((math.log(x) - math.log(med)) / (sig * math.sqrt(2.0))))


def avg_F(lo, med, sig):
    return sum(lnorm_cdf_raw(lo + i, med, sig) for i in range(7)) / 7.0


WHO_W43, WHO_W44 = 370, 306
RW43 = fullweek(cases, date(2026, 10, 25))
RW44 = fullweek(cases, date(2026, 11, 1))
F43 = avg_F(21, WHO_MED, WHO_SIGMA)          # week 43 ended 25 Oct: 21-27 days to 15 Nov
F44 = avg_F(14, WHO_MED, WHO_SIGMA)          # week 44 ended  1 Nov: 14-20 days to 15 Nov
WOD_43 = WHO_W43 / (RW43 * F43)
WOD_44 = WHO_W44 / (RW44 * F44)
print("    week 43: onset count %d, report-week increment %d, F_od(21..27) = %.3f -> w_od = %.3f"
      % (WHO_W43, RW43, F43, WOD_43))
print("    week 44: onset count %d, report-week increment %d, F_od(14..20) = %.3f -> w_od = %.3f"
      % (WHO_W44, RW44, F44, WOD_44))
print("    Both land on %.2f-%.2f, against the independent July figure of 2 567/3 360 = %.3f."
      % (min(WOD_43, WOD_44), max(WOD_43, WOD_44), 2567 / 3360))
print("    Three independent routes to the same number, so w_od ~ U(0.70, 0.82), mid 0.76.")
print("    CAVEAT: the cross-check assumes the report-week increment approximates the true onset-")
print("    week incidence.  If the report-date series is itself running ahead on a backlog, w_od")
print("    is lower than this; that direction is NOT determinable from the permitted evidence.")
W_OD = (0.70, 0.82)

# ---- 4.5 running-median batch bound -----------------------------------------------------------
print()
print("4.5  Running-median batch bound (Nowcast-It rule: a spike replaced by the running median")
print("     of the previous three points; the excess is an UPPER BOUND on the day's batch content)")


def rm_bound(lead_in, vals):
    hist = list(lead_in)
    exc = []
    for v in vals:
        med = sorted(hist[-3:])[1]
        exc.append(max(0.0, v - med))
        hist.append(v)
    return exc


LEAD_C = [cases[date(2026, 11, d)] - cases[date(2026, 11, d - 1)] for d in (13, 14, 15)]
LEAD_D = [deaths[date(2026, 11, d)] - deaths[date(2026, 11, d - 1)] for d in (13, 14, 15)]
EW47_DAYS = [date(2026, 11, d) for d in range(16, 21)]
VAL_C = [cases[d] - cases[d - timedelta(days=1)] for d in EW47_DAYS]
VAL_D = [deaths[d] - deaths[d - timedelta(days=1)] for d in EW47_DAYS]
EXC_C = rm_bound(LEAD_C, VAL_C)
EXC_D = rm_bound(LEAD_D, VAL_D)
RM_BOUND_CASES = sum(EXC_C) / EW47_MF_C
RM_BOUND_DEATHS = sum(EXC_D) / EW47_MF_D
print()
print("  cases  lead-in %s  cohort %s  excesses %s  ->  %d/%d = %.3f"
      % (LEAD_C, VAL_C, [int(x) for x in EXC_C], int(sum(EXC_C)), EW47_MF_C, RM_BOUND_CASES))
print("  deaths lead-in %s  cohort %s  excesses %s  ->  %d/%d = %.3f"
      % (LEAD_D, VAL_D, [int(x) for x in EXC_D], int(sum(EXC_D)), EW47_MF_D, RM_BOUND_DEATHS))
print("  The case bound MORE THAN DOUBLED (0.085 -> %.3f), driven almost entirely by 17 Nov."
      % RM_BOUND_CASES)
print("  It is an UPPER bound and it is attributable: North Kivu had 118 of 250 samples still")
print("  being processed on 14 Nov and contributed 71 of the 109 confirmations on 17 Nov.  A")
print("  2-3-day laboratory backlog is DISPERSION of the routine channel, not a new lumpy-channel")
print("  mass, so it widens s_od and does NOT raise q_cases (q_cases moves only on the 16 Nov")
print("  reconciliation discrepancy of section 3).")

# ---- 4.6 the Ituri harmonisation --------------------------------------------------------------
print()
print("4.6  The 29 October Ituri harmonisation - still parked, and the sibling stall is confirmed")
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
print("  smooth, %d-%d a day, NO step anywhere; the national CFR printed 48.9 %% on 16-18 Nov and"
      % (min(v for _, v in chain), max(v for _, v in chain)))
print("  49.1 % on 19-20 Nov (spread_summary entry 0, SitReps N 186-190).")
print("  -> the +%d has NOT re-entered.  That is %.1f %% of the national cumulative confirmed"
      % (HARM, 100.0 * HARM / ANCHOR_DEATHS))
print("     deaths and %.2fx one Mon-Fri block of national death reporting, parked for %d days."
      % (HARM / EW47_MF_D, DAYS_SINCE_HARM))
print("  overdue counter 22 Jul -> %s = %d days (116 last week).  The one harmonisation actually"
      % (CURRENT_WEEK_ENDING, DAYS_SINCE_JUL22))
print("  observed to arrive took 99 days.")
ITURI_UNALLOC = 493
UNALLOC_DAYS = (date(2026, 11, 20) - date(2026, 10, 16)).days
print()
print("  THE SIBLING STALL IS NOW CONFIRMED A THIRD TIME (context_summary 67): the Ituri health-")
print("  zone table of 20 November again carries %d confirmed deaths 'to be allocated' - the same"
      % ITURI_UNALLOC)
print("  figure as on 16 October and 12 November, i.e. unchanged for %d days." % UNALLOC_DAYS)
print("  Those deaths ARE already in the national cumulative, so this does not move the count; it")
print("  is independent evidence that RETROSPECTIVE DEATH PROCESSING in the epicentre is stalled.")
print("  Read the other way it is also evidence that part of that mass may end NEVER-reported -")
print("  the other task's - which is why the q_deaths raise keeps decaying (+8.0, +5.5, +2.5, now")
print("  +1.0 %).")

# ---- 4.7 front-end cascade --------------------------------------------------------------------
print()
print("4.7  The front-end cascade")

CFU_EW46 = [("9 Nov", 79.7), ("10 Nov", 85.5), ("11 Nov", 80.9), ("12 Nov", 82.6), ("13 Nov", 83.8)]
CFU_EW47 = [("16 Nov", 81.6), ("17 Nov", 82.6), ("18 Nov", 79.2), ("19 Nov", 85.3), ("20 Nov", 81.2)]
CFU_MEAN_EW46 = sum(v for _, v in CFU_EW46) / len(CFU_EW46)
CFU_MEAN_EW47 = sum(v for _, v in CFU_EW47) / len(CFU_EW47)
CFU_CHG_PP = CFU_MEAN_EW47 - CFU_MEAN_EW46
CFU_DAMP = 0.70            # restored from 0.50: the denominator is comparable again (below)
print()
print("  contact follow-up, Mon-Fri national daily % seen (context_summary 18)")
print("    EW46  %s  mean %.2f %%" % (" ".join("%s %.1f" % x for x in CFU_EW46), CFU_MEAN_EW46))
print("    EW47  %s  mean %.2f %%" % (" ".join("%s %.1f" % x for x in CFU_EW47), CFU_MEAN_EW47))
print("    change %+.2f pp  (damping restored 0.50 -> %.2f, see the base below)" % (CFU_CHG_PP, CFU_DAMP))
BASE_EW46 = [33900, 36863, 38645, 36990, 33828]
BASE_EW47 = [35570, 33019, 32524, 29891, 35643]
BASE_CHG = 100.0 * (sum(BASE_EW47) / sum(BASE_EW46) - 1.0)
print()
print("  THE CONTACT REGISTER COLLAPSE OF LAST WEEK REVERSED WITHIN ONE DAY.  The 2026-11-17 run")
print("  carried ADJ_CASES_CONTACTBASE = +0.70 for a national base that fell 33 828 -> 25 864")
print("  (-23.5 %) on 14 Nov, driven by Ituri 11 510 -> 5 298 (-54 %).  The base was 35 559 again")
print("  on 15 Nov and %d on the anchor day (context_summary 18): it was a one-day TRANSMISSION"
      % BASE_EW47[-1])
print("  artefact, not a register collapse.  Mon-Fri base %.0f -> %.0f (%+.1f %%), a gentle"
      % (sum(BASE_EW46) / 5, sum(BASE_EW47) / 5, BASE_CHG))
print("  decline consistent with WHO's week-46 average of 34 521 against 36 005 in week 45")
print("  (-4.1 %) and with the Director-General's note of 11 Nov that 'more than 1 000 contacts")
print("  had been lost to follow-up'.  So the +0.70 is unwound, net of a small residual.")

RING_EW46 = [(41, 46), (46, 54), (47, 47), (31, 51), (40, 54)]      # 9, 10, 12, 14, 15 Nov
RING_EW47 = [(23, 28), (16, 26), (29, 49)]                           # 16, 17, 18 Nov
RING_P46 = 100.0 * sum(o for o, _ in RING_EW46) / sum(e for _, e in RING_EW46)
RING_P47 = 100.0 * sum(o for o, _ in RING_EW47) / sum(e for _, e in RING_EW47)
RING_DAMP = 0.50           # cut from 0.70 - see below
print()
print("  Ituri IPC ring opening (context_summary 237), pooled over the days with ring counts:")
print("    EW46 %d/%d = %.1f %%   EW47 %d/%d = %.1f %%   (%+.1f pp)"
      % (sum(o for o, _ in RING_EW46), sum(e for _, e in RING_EW46), RING_P46,
         sum(o for o, _ in RING_EW47), sum(e for _, e in RING_EW47), RING_P47,
         RING_P47 - RING_P46))
print("    The damping is cut 0.70 -> %.2f.  The daily series reads 89.1, 85.2, 100, 60.8, 74.1," % RING_DAMP)
print("    82.1, 61.5, 59.2 % over eleven days on expected-ring denominators of 46, 54, 47, 51,")
print("    54, 28, 26, 49: it is dominated by denominator movement, and the lesson this run")
print("    series has now recorded twice in both directions is that single-week front-end moves")
print("    in this outbreak mean-revert.")

ALERTS_EW47 = [(date(2026, 11, 16), 4232, 100.0, 529, 529, 263),
               (date(2026, 11, 17), 4258, 100.0, 444, 444, 245),
               (date(2026, 11, 18), 4495, 100.0, 527, 527, 271),
               (date(2026, 11, 19), 4565, 100.0, 518, 518, 283),
               (date(2026, 11, 20), 4604, 100.0, 573, 573, 292)]
print()
print("  alert cascade (npi_summary 0)")
print("    day        notified  verified  validated  investigated  transferred (share of investigated)")
for d, n, ver, val, inv, tr in ALERTS_EW47:
    print("    %s %8d  %7.1f %%  %8d  %11d (%.1f %%)  %6d (%.1f %%)"
          % (d, n, ver, val, inv, 100.0 * inv / val, tr, 100.0 * tr / inv))
TRANSFER_EW47 = sum(100.0 * tr / inv for _, _, _, _, inv, tr in ALERTS_EW47) / len(ALERTS_EW47)
TRANSFER_EW46 = sum(100.0 * tr / inv for inv, tr in
                    [(562, 306), (522, 267), (349, 210), (612, 277), (394, 172)]) / 5
print("    Verification and investigation coverage were 100 % on ALL FIVE cohort days - the")
print("    cleanest front end of the run series.  Transfer within 24 h improved: mean %.2f %%"
      % TRANSFER_EW47)
print("    against %.2f %% for EW46's five published days (%+.2f pp); WHO's week-46 figure over"
      % (TRANSFER_EW46, TRANSFER_EW47 - TRANSFER_EW46))
print("    9-14 Nov was 1 488/2 942 = 50.6 %.  Alert NOTIFICATION volume rose every day of the")
print("    week, 4 232 -> 4 604.")

ISO_EW46 = [iso[d] for d in EW46_MONFRI]
ISO_EW47 = [iso[d] for d in EW47_MONFRI]
ISO_CHG = 100.0 * (sum(ISO_EW47) / sum(ISO_EW46)) - 100.0
ISO_CAP = 10.0
ISO_DAMP = 0.60
ISO_EFF = min(ISO_CHG, ISO_CAP)
print()
print("  suspected cases in isolation (series column, a STOCK = the unclassified queue)")
print("    EW46 Mon-Fri %s mean %.1f" % (ISO_EW46, sum(ISO_EW46) / 5))
print("    EW47 Mon-Fri %s mean %.1f   %+.1f %%" % (ISO_EW47, sum(ISO_EW47) / 5, ISO_CHG))
print("    A SECOND consecutive large rise (+35.2 %% then %+.1f %%) while confirmations stayed" % ISO_CHG)
print("    flat.  Capped at %.1f %% and damped %.2f: effective signal %.1f %%.  The cap is doing"
      % (ISO_CAP, ISO_DAMP, ISO_EFF))
print("    almost all the work, which is the point: the indicator repeats values across days")
print("    (1 743 on both 16 and 17 Nov) and its definition visibly widened in EW46.")

print()
print("  PENDING SAMPLES - THE DIRECT RIGHT-TRUNCATION EVIDENCE, AND IT CLEARED AT THE EPICENTRE")
print("    (context_summary 29, npi_summary 5)")
print("      14 Nov (last week's anchor): 118 of North Kivu's 250 samples still being processed;")
print("                                   Yakoma laboratory non-operational, 51 samples blocked.")
print("      15 Nov: 60 of Ituri's samples still in process; 51 Nord-Ubangi samples pending.")
print("      16 Nov: 1 of North Kivu's 165 samples still being analysed; 8 in progress Nord-Ubangi.")
print("      19 Nov: 26 pending at Buta (Bas-Uele); 26 under analysis in Nord-Ubangi.")
print("      20 Nov (THIS anchor): all 15 of Ituri's laboratories operational (100 %), 320 samples")
print("                            tested, NONE LEFT IN PROCESS; North Kivu 208 received and")
print("                            analysed.  The residual pool is confined to the two newly")
print("                            affected provinces: Buta 19 received, 10 analysed, 7 declared")
print("                            non-conforming, 2 under analysis, 2 referred on; Nord-Ubangi")
print("                            17 analysed, 2 invalid, 16 carried over.")
print("    The named, counted pool that sat at last week's observation edge has RESOLVED in the")
print("    two provinces that carry ~90 % of national cases, and survives only where the case")
print("    numbers are negligible (Bas-Uele and Nord-Ubangi returned no positive on 19-20 Nov).")

print()
print("  POST-MORTEM vs LIVING POSITIVITY (context_summary 265): the gap NARROWED sharply.")
print("    EW46: North Kivu deaths 15-27 % against 4-12 % for living suspects; Ituri 19.2 %.")
print("    EW47 (19 Nov): North Kivu 2.7 % among new samples (3 of 113), 6.7 % among swabs taken")
print("    from the dead (1 of 15) and 0 % among 130 follow-up controls.  Still a ~2.5x ratio but")
print("    at a fraction of the level, so the 2026-11-17 run's +0.60 for post-mortem ascertainment")
print("    is partly released.")

# ---- 4.8 death-channel evidence ---------------------------------------------------------------
print()
print("4.8  Deaths: the community channel - the week's dominant signal")

BURIAL_ITURI_EW46 = [66.0, 63.0, 59.0, 59.0, 80.7]    # 9, 12, 13, 14, 15 Nov
BURIAL_ITURI_EW47 = [75.0, 64.0, 80.7, 66.2, 68.0]    # 16, 17, 18, 19, 20 Nov
B46 = sum(BURIAL_ITURI_EW46) / len(BURIAL_ITURI_EW46)
B47 = sum(BURIAL_ITURI_EW47) / len(BURIAL_ITURI_EW47)
BURIAL_DAMP = 0.50          # cut from 0.70, same mean-reversion argument as the rings
print()
print("  Ituri safe-burial COMPLETION (context_summary 63, 70): EW46 %s mean %.2f %% ->"
      % (BURIAL_ITURI_EW46, B46))
print("  EW47 %s mean %.2f %%  (%+.2f pp)" % (BURIAL_ITURI_EW47, B47, B47 - B46))
SWAB_ITURI = [(date(2026, 11, 16), 85), (date(2026, 11, 17), 69), (date(2026, 11, 18), 11),
              (date(2026, 11, 19), 10), (date(2026, 11, 20), 8)]
SWAB_NK = [(date(2026, 11, 17), 75), (date(2026, 11, 18), 5), (date(2026, 11, 19), 2),
           (date(2026, 11, 20), 59)]
print()
print("  BUT POST-MORTEM SWABBING COLLAPSED IN BOTH MAIN PROVINCES IN THE LAST THREE DAYS OF THE")
print("  COHORT WEEK, while burials carried on (context_summary 70):")
print("    Ituri   bodies swabbed: %s" % ", ".join("%s %d" % (d.strftime("%d %b"), v) for d, v in SWAB_ITURI))
print("    N Kivu  bodies swabbed: %s" % ", ".join("%s %d" % (d.strftime("%d %b"), v) for d, v in SWAB_NK))
print("    Ituri completed 71 of 88 alerts on 18 Nov but swabbed ELEVEN bodies; 49 of 74 on 19 Nov")
print("    with TEN swabbed; 59 of 87 on 20 Nov with EIGHT swabbed and 22 burial failures (23 %).")
print("    A confirmed COMMUNITY death requires a post-mortem swab, so a body buried without one")
print("    cannot become a confirmed death on that day.  Yet the reported community deaths of")
print("    those same days were 24, 22 and 17 - i.e. the pipeline was running on swabs taken")
print("    EARLIER.  That is direct, dated evidence of a swab-to-report lag AND of a pool of")
print("    deaths of 18-20 Nov that cannot yet have been ascertained.")
print("    THE ADJUSTMENT IS HELD WELL BELOW FACE VALUE: a 90 % fall in daily swabbing would")
print("    imply a far larger move, but a large part of that mass is NEVER-reported (the other")
print("    task), North Kivu recovered to 59 swabs on the anchor day, and the indicator is one")
print("    province-day count with no denominator published on 19-20 Nov.")

print()
print("  Tshopo PARTLY recovered.  WHO's week-46 measure has completion rising 34.7 % -> 62.2 %")
print("  (23 of 37) with national refusals falling 151 -> 52 and national completion flat at")
print("  90.4 %; in EW47 Tshopo carried out 4 of 11 alerts with 1 body swabbed (17 Nov), 1 of 4")
print("  (19 Nov) and a single burial after a resistance was broken (20 Nov), with three secured")
print("  bodies still held awaiting their families.  Weak, but no longer the TOTAL failure on")
print("  five named days that earned last week's +0.80, so that is partly unwound.")
print("  North Kivu: 3 bodies left unsecured after failures at Kalunguta and Musienene and 2 more")
print("  unsecured and unswabbed at Mutwanga and Vuhovi on 20 Nov; postponements ~19-22/day")
print("  against ~17 last week.  Nord-Ubangi: the Yakoma death alert of 19 Nov could not lead to")
print("  a burial at all 'because of a problem of mobility' (context_summary 394).")
print("  Points of control: Ituri's pillar recorded its 73rd positive - a body intercepted on")
print("  18 Nov whose swab returned positive on 19 Nov, a working ONE-DAY channel - and Bas-Uele")
print("  swabbed 50 % of its intercepted bodies on 20 Nov, against 0 % everywhere last week; but")
print("  a body at Pk25 Koteli went unswabbed because of a total strike of the health centre's")
print("  providers, and no intercepted body was swabbed outside Ituri and Bas-Uele.")

COM_EW46 = sum(NARR_ALL[d][2] for d in EW46_MONFRI)
TOT_EW46 = sum(NARR_ALL[d][1] for d in EW46_MONFRI)
COM_EW47 = sum(NARR_ALL[d][2] for d in EW47_MONFRI)
TOT_EW47 = sum(NARR_ALL[d][1] for d in EW47_MONFRI)
COM_SHARE_EW46 = 100.0 * COM_EW46 / TOT_EW46
COM_SHARE_EW47 = 100.0 * COM_EW47 / TOT_EW47
print()
print("  community share of confirmed deaths, like-for-like Mon-Fri: EW46 %d/%d = %.1f %% ->"
      % (COM_EW46, TOT_EW46, COM_SHARE_EW46))
print("  EW47 %d/%d = %.1f %%  (%+.1f pp) - the first clear RISE after last week's fall."
      % (COM_EW47, TOT_EW47, COM_SHARE_EW47, COM_SHARE_EW47 - COM_SHARE_EW46))

print()
print("4.9  Deaths: the intra-CTE channel - saturation returned")
print("  North Kivu treatment-centre occupancy (context_summary 365): 41 % (13 Nov) and 35 %")
print("  (14 Nov) last week -> 72 % (17 Nov), 82.7 % (18 Nov), 83.2 % (19 Nov), 82.7 % (20 Nov),")
print("  with 88-90 % for the suspect beds and INSP's own words that 'the saturation of the")
print("  suspect beds has returned'.  Patients cared for OUTSIDE the treatment and transit network")
print("  in the province: 263, 279, 243, 240 (17-20 Nov), mean 256, against 211 last week (+21 %).")
print("  Ituri held 611 patients on the anchor day with weak reception capacity named at Kilo,")
print("  Mangala, Mandima and Biakato; Nord-Ubangi ran at 160 % then 125 % at Wapinda.")
print("  Treatment-centre INPUT availability at the epicentre: four of the six Bunia-area centres")
print("  transmitting data (66.7 %) were in confirmed stock-out of essential inputs on 17 AND")
print("  18 Nov, one of them for seven days (context_summary 408).")
print("  Against those: the Kasenyi treatment-centre strike is NOT renewed inside the cohort week")
print("  (last named 13 Nov), so last week's +0.40 is unwound in full.")

# ---- 4.10 what the evidence does NOT allow -----------------------------------------------------
print()
print("4.10  What the permitted evidence does NOT let me assess")
for s in [
    "Still NO reporting triangle and no published onset-date CURVE by delay for this outbreak.",
    "  WHO now publishes two SUMMARY STATISTICS of the onset-to-report delay (median 5 d, p90",
    "  14 d) but not the distribution, not a confidence interval, not the sample it was computed",
    "  on and not the truncation adjustment, if any.  The delay PMF is therefore still SPECIFIED,",
    "  not estimated - but it is now specified around a measured anchor rather than around",
    "  external analogues, which is the single biggest change in this run.",
    "No DEATH-to-report delay is published, for either the community or the intra-CTE channel.",
    "  The death block therefore keeps the structure and level of the previous runs, adjusted",
    "  only week-on-week.  Two pieces of this week's evidence pull it in OPPOSITE directions and",
    "  neither can be resolved: the one-day swab-to-result turnaround observed at Mudzi Bala says",
    "  the fast part of the community channel may be much shorter than m_com; the three-day",
    "  swabbing collapse says the slow part is much longer.  A sensitivity row prices the first.",
    "No turnaround-time series.  WHO still names 'turnaround-time monitoring' as a network gap on",
    "  15 November, so 4.3 remains a proxy.",
    "The sample totals are 'of the laboratories that transmitted their data' and mix new, control",
    "  re-sample and post-mortem specimens in proportions that change daily.  Hence LAB_TPC_CAP.",
    "The onset-dated share w_od rests on a 27 July coverage figure and on a cross-check that",
    "  assumes the report-week increment approximates true onset-week incidence.  If the report-",
    "  date series is itself running ahead on a backlog, w_od is lower and u0 higher.",
    "TWO of the cohort's seven days are unobserved, against one in every previous run.  The",
    "  weekend completion is therefore a larger inference than before, and the Sunday-share rule",
    "  it replaces has just half-failed.",
    "Whether the 17 Nov spike is a cleared laboratory backlog or a genuine burst of transmission",
    "  is not directly determinable; the attribution to North Kivu's 118 pending samples of",
    "  14 November is an inference from two in-repo facts, not a published statement.",
    "Whether the +314 Ituri harmonisation ever re-enters is unknown 24 days on.  If it never",
    "  does, that mass is NEVER-reported (the other task) and q_deaths is too high.",
    "Strike, security, supply and payment-arrears effects cannot be separated from one another.",
    "Never-reported is out of scope here, and EW47 supplies fresh examples: the seven samples",
    "  declared non-conforming at Buta, the bodies buried without a swab, the Yakoma death alert",
    "  that could not be reached at all.  Those belong to the separate underreporting task.",
    "No public coherence check of the series was fetched: the run parameters forbid taking any",
    "  current-outbreak figure from the web.",
]:
    print("   - " + s if not s.startswith("  ") else "     " + s.strip())

# =============================================================================================
# 5. Priors - every judgement call is a named constant
# =============================================================================================

head("5.  PRIORS - each ADJ_* is a WEEK-ON-WEEK CHANGE applied to the previous band")

DYNBIAS_PER_PCT = 0.104   # % of m per 1% weekly move (Charniga et al. 2024 direction)
DYNBIAS_CAP = 1.20


def dynbias(ratio):
    """Charniga et al. 2024: 'During the increasing phase of an epidemic, patients who were
    infected recently are overrepresented in the recent data, leading to underestimation of
    delay intervals.  Conversely, when the epidemic is decreasing ... overestimation.'
    So an increasing epidemic -> correct the measured delay LONGER."""
    pct = 100.0 * (ratio - 1.0)
    return max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * pct))


# ---------------- DRC cases: the two routine channels ----------------
# shortening
ADJ_CASES_LAB = -LAB_PER_PCT * LAB_TPC_EFF * LAB_WEIGHT   # capped expansion signature, 4.3
ADJ_CASES_PENDING = -0.90       # FULL unwind: the named pool that sat at last week's observation
#                                 edge resolved.  All 15 Ituri laboratories operational with NO
#                                 sample left in process on the anchor day; North Kivu 1 of 165
#                                 on 16 Nov against 118 of 250 on 14 Nov.
ADJ_CASES_CONTACTBASE = -0.55   # unwind of last week's +0.70 (the Ituri register "collapse" was a
#                                 one-day transmission artefact and reversed within 24 h), net of
#                                 +0.15 for the gentler real decline in the base (-7.5 % Mon-Fri,
#                                 WHO -4.1 % week on week, >1 000 contacts lost to follow-up).
ADJ_CASES_PMASCERT = -0.30      # partial release of last week's +0.60: the post-mortem/living
#                                 positivity gap narrowed from 15-27 % vs 4-12 % to 6.7 % vs 2.7 %.
ADJ_CASES_TRANSFER = -0.16 * (TRANSFER_EW47 - TRANSFER_EW46)   # 24-h isolation/transfer share
ADJ_CASES_POE = -0.15           # partial unwind of last week's +0.25: suspected cases detected at
#                                 the crossings WERE transferred in Ituri, North Kivu and Bas-Uele
#                                 on 20 Nov (100 %) against 0 % in every province last week.
# lengthening
ADJ_CASES_RING = -0.10 * (RING_P47 - RING_P46) * RING_DAMP     # Ituri rings 81.3 -> 66.0 %
ADJ_CASES_CFU = -0.40 * CFU_CHG_PP * CFU_DAMP                  # contact follow-up -0.52 pp
ADJ_CASES_ISOQUEUE = +0.09 * ISO_EFF * ISO_DAMP                # unclassified queue, capped/damped
ADJ_CASES_SECURITY = +0.30      # NEW named blockage: ring opening and decontamination in North
#                                 Kivu hampered by security on the Mabalako-Aloya axis and west of
#                                 Kalunguta on 17 AND 18 Nov, only 3 of 24 identified households
#                                 decontaminated; Avakubi still closed; Butuhe closed since the
#                                 incident of 26 Sep, now confirmed on 20 Nov at ~2 months.
ADJ_CASES_STRIKES = +0.10       # composition roughly unchanged: Kasenyi not renewed, but Tchomia
#                                 out on 17, 18 and 20 Nov, a Bas-Uele providers' strike on 17 Nov,
#                                 a total strike at the Pk25 Koteli health centre on 20 Nov, and
#                                 generalised payment delays named across four provinces on 16 Nov.
ADJ_CASES_LABSMALLPROV = +0.25  # the residual pending pool in the two newly affected provinces:
#                                 26 awaiting processing at Buta and 26 under analysis in Nord-
#                                 Ubangi on 19 Nov; 7 of 19 Buta samples non-conforming, 2 invalid
#                                 of 17 in Nord-Ubangi and 16 carried over on 20 Nov; INSP calls a
#                                 second testing platform in Nord-Ubangi 'an absolute necessity'.
ADJ_CASES_DYNBIAS = dynbias(G_CASES_REALISED)

CASES_M_PARTS = [("ADJ_CASES_LAB", ADJ_CASES_LAB),
                 ("ADJ_CASES_PENDING", ADJ_CASES_PENDING),
                 ("ADJ_CASES_CONTACTBASE", ADJ_CASES_CONTACTBASE),
                 ("ADJ_CASES_PMASCERT", ADJ_CASES_PMASCERT),
                 ("ADJ_CASES_TRANSFER", ADJ_CASES_TRANSFER),
                 ("ADJ_CASES_POE", ADJ_CASES_POE),
                 ("ADJ_CASES_RING", ADJ_CASES_RING),
                 ("ADJ_CASES_CFU", ADJ_CASES_CFU),
                 ("ADJ_CASES_ISOQUEUE", ADJ_CASES_ISOQUEUE),
                 ("ADJ_CASES_SECURITY", ADJ_CASES_SECURITY),
                 ("ADJ_CASES_STRIKES", ADJ_CASES_STRIKES),
                 ("ADJ_CASES_LABSMALLPROV", ADJ_CASES_LABSMALLPROV),
                 ("ADJ_CASES_DYNBIAS", ADJ_CASES_DYNBIAS)]
CASES_M_NET = sum(v for _, v in CASES_M_PARTS)
SCALE = 1.0 + CASES_M_NET / 100.0

# Base bands BEFORE this week's adjustments.
#   onset-dated channel: WHO median 5.0 d, scaled by U(0.88, 1.32).  The lower edge allows the
#   WHO figure to be slightly HIGH (DHIS2 entry could lag the SitRep laboratory tally); the upper
#   edge is a 32 % right-truncation inflation, well inside Park et al.'s 'up to 50 %' for a fast-
#   growing epidemic, and this one is flat to declining, where Charniga et al. say the impact is
#   smaller.
OD_M_BASE = (WHO_MED * 0.88, WHO_MED * 1.32)
OD_S_BASE = (0.70, 1.00)        # WHO-implied sigma 0.803; upper end raised for the censored tail
#                                 and for the 17 Nov laboratory-backlog lumpiness (4.5)
#   non-onset-dated / post-mortem-ascertained channel: anchored on the published onset-to-death
#   delay (epiforecasts.io, two convolved Gammas, implied mean ~13 d) plus a swab-and-result lag
#   that the in-repo evidence dates at 1 day when it works and days-to-weeks when it does not.
PM_M_BASE = (12.0, 17.0)
PM_S_BASE = (0.60, 0.95)

OD_M = (OD_M_BASE[0] * SCALE, OD_M_BASE[1] * SCALE)
OD_S = OD_S_BASE
PM_M = (PM_M_BASE[0] * SCALE, PM_M_BASE[1] * SCALE)
PM_S = PM_S_BASE

Q_CASES_CHG = +1.5          # the 16 Nov reconciliation discrepancy (section 3); 2026-11-02 still
#                             absent for a third week and 2026-10-07/08 blank for a seventh.
CASES_Q = (0.044 * (1 + Q_CASES_CHG / 100.0), 0.147 * (1 + Q_CASES_CHG / 100.0))
B_H = (56.0, float(DAYS_SINCE_JUL22))   # 22 Jul -> cohort Sunday; the 29 Oct batch still unsettled
A_H = 6.0

# ---------------- DRC deaths: community ----------------
ADJ_COM_SWABCOLLAPSE = +1.20   # Ituri 85 -> 69 -> 11 -> 10 -> 8 bodies swabbed; North Kivu
#                                75 -> 5 -> 2 -> 59.  Held far below face value (4.8).
ADJ_COM_BURIAL = -0.28 * (B47 - B46) * BURIAL_DAMP
ADJ_COM_TSHOPO = -0.40         # partial unwind of +0.80: WHO's week-46 completion 34.7 -> 62.2 %,
#                                national refusals 151 -> 52; Tshopo still weak but swabbing again.
ADJ_COM_NK_NOSWAB = +0.10      # 3 bodies unsecured at Kalunguta/Musienene and 2 unsecured and
#                                unswabbed at Mutwanga/Vuhovi on 20 Nov - the same named leak as
#                                last week at a slightly wider scale, so only the increment.
ADJ_COM_NK_QUEUE = +0.05       # postponements ~19-22/day against ~17 last week
ADJ_COM_POE_BODIES = -0.10     # partial unwind of +0.25: Bas-Uele swabbed 50 % of intercepted
#                                bodies and Ituri's 73rd point-of-entry positive went from
#                                interception (18 Nov) to positive result (19 Nov) in one day.
ADJ_COM_NORDUBANGI = +0.15     # the Yakoma death alert of 19 Nov could not lead to a burial at all
#                                for want of mobility - logistics now blocking burial operations
ADJ_COM_DYNBIAS = dynbias(G_DEATHS_REALISED)

COM_M_PREV = (9.046, 14.077)
COM_M_PARTS = [("ADJ_COM_SWABCOLLAPSE", ADJ_COM_SWABCOLLAPSE),
               ("ADJ_COM_BURIAL", ADJ_COM_BURIAL), ("ADJ_COM_TSHOPO", ADJ_COM_TSHOPO),
               ("ADJ_COM_NK_NOSWAB", ADJ_COM_NK_NOSWAB), ("ADJ_COM_NK_QUEUE", ADJ_COM_NK_QUEUE),
               ("ADJ_COM_POE_BODIES", ADJ_COM_POE_BODIES),
               ("ADJ_COM_NORDUBANGI", ADJ_COM_NORDUBANGI),
               ("ADJ_COM_DYNBIAS", ADJ_COM_DYNBIAS)]
COM_M_NET = sum(v for _, v in COM_M_PARTS)
COM_M = (COM_M_PREV[0] * (1 + COM_M_NET / 100.0), COM_M_PREV[1] * (1 + COM_M_NET / 100.0))
COM_S = (0.96, 1.48)        # +0.02: Ituri's swabbing collapsed while its burials held, North Kivu
#                             collapsed then recovered in one day, and WHO's weekly Tshopo measure
#                             contradicts INSP's daily one - dispersion the median cannot carry

# ---------------- DRC deaths: intra-CTE ----------------
ISO_PER_PCT_CTE = 0.12      # cut from 0.20: a THIRD consecutive capped rise in a stock indicator
#                             whose definition widened would otherwise compound without check
ADJ_CTE_CENSUS = ISO_PER_PCT_CTE * ISO_EFF * ISO_DAMP
ADJ_CTE_OCCUPANCY = +0.70   # saturation returned: North Kivu 41 %/35 % -> 72, 82.7, 83.2, 82.7 %
#                             (88-90 % on suspect beds).  Reverses last week's -0.35 and adds the
#                             same again for the new, higher level.
ADJ_CTE_OUTSIDE = +0.25     # patients cared for outside the network in North Kivu 263, 279, 243,
#                             240 (mean 256 against 211, +21 %); Ituri 611 hospitalised with weak
#                             reception at four named sites; Nord-Ubangi at 160 % then 125 %.
ADJ_CTE_STOCKOUT = +0.30    # four of six Bunia-area treatment centres transmitting data (66.7 %)
#                             in confirmed stock-out of essential inputs on 17 and 18 Nov
ADJ_CTE_STRIKE = -0.40      # FULL unwind: the Kasenyi strike is not renewed inside the cohort week
ADJ_CTE_DYNBIAS = dynbias(G_DEATHS_REALISED)

CTE_M_PREV = (6.782, 9.610)
CTE_M_PARTS = [("ADJ_CTE_CENSUS", ADJ_CTE_CENSUS), ("ADJ_CTE_OCCUPANCY", ADJ_CTE_OCCUPANCY),
               ("ADJ_CTE_OUTSIDE", ADJ_CTE_OUTSIDE), ("ADJ_CTE_STOCKOUT", ADJ_CTE_STOCKOUT),
               ("ADJ_CTE_STRIKE", ADJ_CTE_STRIKE), ("ADJ_CTE_DYNBIAS", ADJ_CTE_DYNBIAS)]
CTE_M_NET = sum(v for _, v in CTE_M_PARTS)
CTE_M = (CTE_M_PREV[0] * (1 + CTE_M_NET / 100.0), CTE_M_PREV[1] * (1 + CTE_M_NET / 100.0))
CTE_S = (0.56, 1.00)        # +0.01: the census swung again on a widened definition

W_COM_PREV = (0.545, 0.655)
W_COM_SHIFT = (COM_SHARE_EW47 - COM_SHARE_EW46) / 100.0
W_COM = (W_COM_PREV[0] + W_COM_SHIFT, W_COM_PREV[1] + W_COM_SHIFT)
Q_DEATHS_CHG = +1.0
DEATHS_Q = (0.0769 * (1 + Q_DEATHS_CHG / 100.0), 0.2204 * (1 + Q_DEATHS_CHG / 100.0))

print()
print("DRC cases - the routine block is RESTRUCTURED this run (4.4).  The ADJ_* net is applied to")
print("BOTH channels, because the WHO measurement is dated 15 November - the previous cohort")
print("week's own end - so there is no vintage mismatch to correct for.")
for nm, v in CASES_M_PARTS:
    print("    %-26s %+6.3f %%" % (nm, v))
print("    %-26s %+6.3f %%" % ("NET", CASES_M_NET))
print("    onset-dated   m_od = U(%.3f, %.3f) d, mid %.2f   s_od = U%s"
      % (OD_M[0], OD_M[1], sum(OD_M) / 2, OD_S))
print("    post-mortem   m_pm = U(%.3f, %.3f) d, mid %.2f   s_pm = U%s"
      % (PM_M[0], PM_M[1], sum(PM_M) / 2, PM_S))
print("    w_od = U%s, mid %.3f ; q_cases = U(%.4f, %.4f) (%+.1f %%) ; b_h = U(%.0f, %.0f) ; a_h = %.0f"
      % (W_OD, sum(W_OD) / 2, CASES_Q[0], CASES_Q[1], Q_CASES_CHG, B_H[0], B_H[1], A_H))

print()
print("DRC deaths, community median m_com   (previous U(%.3f, %.3f), mid %.2f d)"
      % (COM_M_PREV[0], COM_M_PREV[1], sum(COM_M_PREV) / 2))
for nm, v in COM_M_PARTS:
    print("    %-26s %+6.3f %%" % (nm, v))
print("    %-26s %+6.3f %%   -> m_com = U(%.3f, %.3f), mid %.2f d"
      % ("NET", COM_M_NET, COM_M[0], COM_M[1], sum(COM_M) / 2))
print()
print("DRC deaths, intra-CTE median m_cte   (previous U(%.3f, %.3f), mid %.2f d)"
      % (CTE_M_PREV[0], CTE_M_PREV[1], sum(CTE_M_PREV) / 2))
for nm, v in CTE_M_PARTS:
    print("    %-26s %+6.3f %%" % (nm, v))
print("    %-26s %+6.3f %%   -> m_cte = U(%.3f, %.3f), mid %.2f d"
      % ("NET", CTE_M_NET, CTE_M[0], CTE_M[1], sum(CTE_M) / 2))
print("    s_com = U%s ; s_cte = U%s" % (COM_S, CTE_S))
print("    w_com = U(%.3f, %.3f), mid %.3f  (shifted %+.3f on the like-for-like Mon-Fri community"
      % (W_COM[0], W_COM[1], sum(W_COM) / 2, W_COM_SHIFT))
print("    share of confirmed deaths, %.1f -> %.1f %%)" % (COM_SHARE_EW46, COM_SHARE_EW47))
print("    q_deaths = U(%.4f, %.4f), mid %.4f (%+.1f %%, the fourth decaying raise after"
      % (DEATHS_Q[0], DEATHS_Q[1], sum(DEATHS_Q) / 2, Q_DEATHS_CHG))
print("    +8.0, +5.5, +2.5): the +314 is %d days parked and the 493 unallocated Ituri deaths are"
      % DAYS_SINCE_HARM)
print("    %d days unchanged, but the longer both stay out the more of that mass is NEVER-reported."
      % UNALLOC_DAYS)

# =============================================================================================
# 6. The delay model
# =============================================================================================

head("6.  THE DELAY MODEL")

print("""
For one cohort member with occurrence day j (0 = Mon 16 Nov .. 6 = Sun 22 Nov, uniform in week):

    with prob q      -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
    with prob (1-q)  -> routine pipeline,
                        cases  : w_od  * Lognormal(m_od,  s_od)      <- WHO-anchored, onset-dated
                               + (1-w_od) * Lognormal(m_pm, s_pm)    <- post-mortem-ascertained
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)

Present in EW47's own report iff j + D <= 6; present by the end of horizon week +k iff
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
    bh_rng = o.get("B_H", B_H)
    bh = rng.uniform(*bh_rng)
    if metric == "cases":
        q = rng.uniform(*o.get("CASES_Q", CASES_Q))
        single = o.get("SINGLE_LOGNORMAL")      # sensitivity: the 2026-11-17 structure
        if single:
            comps = [(1.0, rng.uniform(*single[0]), rng.uniform(*single[1]))]
        else:
            w = rng.uniform(*o.get("W_OD", W_OD))
            comps = [(w, rng.uniform(*o.get("OD_M", OD_M)), rng.uniform(*o.get("OD_S", OD_S))),
                     (1.0 - w, rng.uniform(*o.get("PM_M", PM_M)),
                      rng.uniform(*o.get("PM_S", PM_S)))]
    else:
        q = rng.uniform(*o.get("DEATHS_Q", DEATHS_Q))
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
print("LEVEL CHECK.")
print("  (a) WHO, this outbreak, data to 15 Nov (context_summary 405): onset-to-report MEDIAN 5 d,")
print("      p90 14 d, implied lognormal mean %.2f d.  That measures the ONSET-DATED channel, whose"
      % (WHO_MED * math.exp(WHO_SIGMA ** 2 / 2)))
print("      modelled mean here is %.2f d - %.0f %% above the raw figure, the right-truncation and"
      % (sum(OD_M) / 2 * math.exp((sum(OD_S) / 2) ** 2 / 2),
         100 * (sum(OD_M) / 2 * math.exp((sum(OD_S) / 2) ** 2 / 2)
                / (WHO_MED * math.exp(WHO_SIGMA ** 2 / 2)) - 1)))
print("      definitional allowance of 4.4.")
print("  (b) epiforecasts.io BVD outbreak-size analysis (data to 6 Sep 2026, last updated 9 Sep,")
print("      re-fetched 2026-11-24 and UNCHANGED): onset-to-report Gamma implied mean ~4 d,")
print("      onset-to-death (two convolved Gammas) implied mean ~13 d, onset-to-NOTIFICATION mean")
print("      ~20 d which that analysis deliberately does not use.  The modelled post-mortem")
print("      channel's mean is %.2f d, i.e. the onset-to-death anchor plus a swab-and-result lag,"
      % (sum(PM_M) / 2 * math.exp((sum(PM_S) / 2) ** 2 / 2)))
print("      and it sits below the notification anchor as it should.")
print("  (c) Chowell et al., North Kivu 2018-19: mean reporting delay 11.6 d (95 % CI 11.3-11.9).")
print("      The comparable quantity is the CASE ROUTINE mean, here %.2f d (%+.1f %%); the"
      % (RESULTS["cases"]["mean_routine"], 100 * (RESULTS["cases"]["mean_routine"] / 11.6 - 1)))
print("      2026-11-17 run printed 11.51 d.  The fall is DELIBERATE: a direct measurement inside")
print("      this outbreak outranks a 2018-19 external analogue for a different (report-date)")
print("      quantity in an outbreak less than half the size.  The sensitivity grid prices it.")
print("  (d) The excess of the full mixture mean (%.2f d) over all of these is the lumpy channel,"
      % RESULTS["cases"]["mean_mix"])
print("      pinned to a harmonisation route observed to run 99 days and now %d days unsettled."
      % DAYS_SINCE_HARM)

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
PREV_SINGLE = ((4.873 * SCALE, 8.389 * SCALE), (0.78, 1.28))   # the 2026-11-17 structure, rescaled


def sens(metric, **over):
    U0, L, S, _, _ = run_mc(SENS_N, SEED + (0 if metric == "cases" else 1), metric, over)
    return quantiles(U0)[9], quantiles(S[3])[9]


CASES_SENS = [
    ("baseline (DRC cases)", {}),
    ("*** 2026-11-17 SINGLE-LOGNORMAL structure, same ADJ", dict(SINGLE_LOGNORMAL=PREV_SINGLE)),
    ("w_od = 1 (pure WHO channel, no post-mortem one)", dict(W_OD=(1.0, 1.0))),
    ("w_od at U(0.62, 0.74) (slower composition)", dict(W_OD=(0.62, 0.74))),
    ("m_od at WHO's raw 5 d, no truncation allowance",
     dict(OD_M=(4.75 * SCALE, 5.25 * SCALE))),
    ("m_pm shortened to U(10, 13)", dict(PM_M=(10.0 * SCALE, 13.0 * SCALE))),
    ("s_od held at U(0.70, 0.90)", dict(OD_S=(0.70, 0.90))),
    ("LAB_TPC_CAP removed (raw lab signal)",
     dict(OD_M=(OD_M_BASE[0] * (1 + (CASES_M_NET - ADJ_CASES_LAB
                                     - LAB_PER_PCT * LAB_TPC_CHG * LAB_WEIGHT) / 100.0),
                OD_M_BASE[1] * (1 + (CASES_M_NET - ADJ_CASES_LAB
                                     - LAB_PER_PCT * LAB_TPC_CHG * LAB_WEIGHT) / 100.0)))),
    ("cases q held at 2026-11-17's U(0.044, 0.147)", dict(CASES_Q=(0.044, 0.147))),
    ("b_h held at U(56, 116)", dict(B_H=(56.0, 116.0))),
    ("b_h at U(42, 46)  (van de Kassteele-like)", dict(B_H=(42.0, 46.0))),
]
DEATHS_SENS = [
    ("baseline (DRC deaths)", {}),
    ("deaths m_com held at U(9.046, 14.077)", dict(COM_M=COM_M_PREV)),
    ("deaths m_com shortened 20 % (fast-swab reading)",
     dict(COM_M=(COM_M[0] * 0.80, COM_M[1] * 0.80))),
    ("deaths m_cte held at U(6.782, 9.610)", dict(CTE_M=CTE_M_PREV)),
    ("deaths s_com held at U(0.96, 1.46)", dict(COM_S=(0.96, 1.46))),
    ("deaths w_com held at U(0.545, 0.655)", dict(W_COM=W_COM_PREV)),
    ("deaths q held at U(0.0769, 0.2204)", dict(DEATHS_Q=(0.0769, 0.2204))),
    ("deaths b_h held at U(56, 116)", dict(B_H=(56.0, 116.0))),
    ("deaths b_h at U(42, 46)", dict(B_H=(42.0, 46.0))),
]
for metric, grid in (("cases", CASES_SENS), ("deaths", DEATHS_SENS)):
    base = None
    for label, over in grid:
        u, s = sens(metric, **over)
        if base is None:
            base = (u, s)
            print("  %-52s u0 %.3f        s4 %.3f" % (label, u, s))
        else:
            print("  %-52s u0 %.3f (%+.3f) s4 %.3f (%+.3f)"
                  % (label, u, u - base[0], s, s - base[1]))
    print()

# =============================================================================================
# 10. Implied counts (context only - NOT a count forecast)
# =============================================================================================

head("10.  IMPLIED COUNTS (context only - NOT a count forecast)")

print("The published series is by REPORT DATE, so a reporting week's total mixes occurrence weeks.")
print("Under week-on-week growth G of the eventually-reported occurrence cohort,")
print("    R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ].")
print("EW47 is covered 5 of 7 days, so R_W must first be completed with the SAT+SUN share.")
print()
SS_MID = sum(SATSUN_SHARE) / 2
RW_C = EW47_MF_C / (1 - SS_MID)
RW_D = EW47_MF_D / (1 - SS_MID)
print("  Sat+Sun share U(%.2f, %.2f), centre %.3f  (rule REBUILT this run, 4.2)"
      % (SATSUN_SHARE[0], SATSUN_SHARE[1], SS_MID))
print("  cases : Mon-Fri %d  -> completed week %.0f   (range %.0f - %.0f)"
      % (EW47_MF_C, RW_C, EW47_MF_C / (1 - SATSUN_SHARE[0]), EW47_MF_C / (1 - SATSUN_SHARE[1])))
print("  deaths: Mon-Fri %d  -> completed week %.0f   (range %.0f - %.0f)"
      % (EW47_MF_D, RW_D, EW47_MF_D / (1 - SATSUN_SHARE[0]), EW47_MF_D / (1 - SATSUN_SHARE[1])))
print("  (EW46's realised full week was %d / %d, so EW47 is implied %+.1f %% / %+.1f %%.)"
      % (fullweek(cases, date(2026, 11, 15)), fullweek(deaths, date(2026, 11, 15)),
         100 * (RW_C / fullweek(cases, date(2026, 11, 15)) - 1),
         100 * (RW_D / fullweek(deaths, date(2026, 11, 15)) - 1)))
print()
G_CENTRE, G_LO, G_HI = 1.00, 0.86, 1.14
print("  G centred %.2f on [%.2f, %.2f].  Realised Mon-Fri ratios: %.4f (cases) and %.4f (deaths),"
      % (G_CENTRE, G_LO, G_HI, G_CASES_REALISED, G_DEATHS_REALISED))
print("  and the realised FULL-week EW46/EW45 ratios were %.3f / %.3f - all four inside the"
      % (fullweek(cases, date(2026, 11, 15)) / fullweek(cases, date(2026, 11, 8)),
         fullweek(deaths, date(2026, 11, 15)) / fullweek(deaths, date(2026, 11, 8))))
print("  previous run's [0.84, 1.16].  The interval is narrowed slightly because the two metrics")
print("  have re-converged after one week apart.")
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
print("   series crude cumulative CFR %.1f %% (%d/%d); EW47 Mon-Fri report-date ratio %.1f %% (%d/%d)"
      % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_CASES,
         100.0 * EW47_MF_D / EW47_MF_C, EW47_MF_D, EW47_MF_C))
print()
print("   The same degeneracy as last week applies: at G = 1 the bracket collapses to 1 for both")
print("   metrics and the implied cohort CFR is identically the completed week's report-date ratio")
print("   (%.1f %%), so the diagnostic carries information only away from G = 1.  None of this"
      % (100.0 * RW_D / RW_C))
print("   feeds the published fractions.")

# =============================================================================================
# 11. Scoring the previous runs
# =============================================================================================

head("11.  THE 2026-11-17 FORECAST SCORED AGAINST WHAT THE REFRESHED SERIES NOW SHOWS")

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

EW46_SUN_C = (cases[date(2026, 11, 15)] - cases[date(2026, 11, 14)]) / fullweek(cases, date(2026, 11, 15))
EW46_SUN_D = (deaths[date(2026, 11, 15)] - deaths[date(2026, 11, 14)]) / fullweek(deaths, date(2026, 11, 15))
print()
print("WHAT IS AND IS NOT SCORABLE.  The series is a REPORT-DATE cumulative that never revises")
print("(asserted in section 2), so occurrence-date backfill for EW46 is invisible in it BY")
print("CONSTRUCTION.  What IS scorable: the completion rule, the growth interval, each judgement")
print("call against the next week's evidence, and the pipeline diagnoses.")
print()
for line in [
    "1. COMPLETION RULE - HALF FAILED, and is REBUILT.  It drew the Sunday share over U(0.11, 0.20)",
    "   centre 0.155 and completed EW46 at 457 cases / 253 deaths.  Realised: %d / %d, Sunday"
    % (fullweek(cases, date(2026, 11, 15)), fullweek(deaths, date(2026, 11, 15))),
    "   shares %.1f %% (cases, inside but in the bottom quarter) and %.1f %% (deaths, BELOW the"
    % (100 * EW46_SUN_C, 100 * EW46_SUN_D),
    "   lower edge).  Completion errors %+.1f %% and %+.1f %%, both over-completions, against"
    % (100 * (457 / fullweek(cases, date(2026, 11, 15)) - 1),
       100 * (253 / fullweek(deaths, date(2026, 11, 15)) - 1)),
    "   +0.2 %/+2.2 % the week before.  -> the rule is rebuilt for Sat+Sun (two unobserved days",
    "   now) and centred on the NOVEMBER regime rather than the 8-week mean (4.2).",
    "2. GROWTH INTERVAL - PASSED.  1.00 on [0.84, 1.16]; realised full-week EW46/EW45 %.3f / %.3f"
    % (fullweek(cases, date(2026, 11, 15)) / fullweek(cases, date(2026, 11, 8)),
       fullweek(deaths, date(2026, 11, 15)) / fullweek(deaths, date(2026, 11, 8))),
    "   and Mon-Fri EW47/EW46 %.4f / %.4f - all inside.  -> narrowed to [0.86, 1.14]."
    % (G_CASES_REALISED, G_DEATHS_REALISED),
    "3. q_deaths / the harmonisation - VINDICATED A FOURTH TIME.  The +314 has not re-entered in",
    "   %d days; the death chain is smooth and the CFR printed 48.9-49.1 %% every day.  The 493" % DAYS_SINCE_HARM,
    "   unallocated Ituri deaths are confirmed a THIRD time at the same value, %d days on."
    % UNALLOC_DAYS,
    "   -> q_deaths +1.0 %% (after +8.0, +5.5, +2.5), b_h to U(56, %d)." % DAYS_SINCE_JUL22,
    "4. ITS ADJ_CASES_CONTACTBASE +0.70 - WRONG, AND REVERSED WITHIN ONE DAY.  The 23.5 % national",
    "   and 54 % Ituri fall of 14 Nov was a reporting artefact: the base was back to 35 559 on",
    "   15 Nov.  -> unwound.  THIS IS THE THIRD CONSECUTIVE RUN IN WHICH A SINGLE-DAY FRONT-END",
    "   MOVE MEAN-REVERTED, and it is why RING_DAMP and BURIAL_DAMP are both cut to 0.50 here.",
    "5. ITS ADJ_CASES_PENDING +0.90 - CORRECT AT THE TIME, NOW RESOLVED.  118 of North Kivu's 250",
    "   samples pending on 14 Nov; 1 of 165 on 16 Nov; zero left in process in Ituri on 20 Nov.",
    "   The pool most likely surfaced as the 17 Nov spike of 109 (71 of them in North Kivu), which",
    "   is exactly the backfill this task estimates, arriving inside the following reporting week.",
    "   -> unwound in full, and the episode is carried into s_od as dispersion, not into q.",
    "6. ITS LAB_TPC_CAP - KEPT AND VINDICATED.  The raw signal this week is %+.2f %%, well inside"
    % LAB_TPC_CHG,
    "   the cap, so the cap does not bind hard; but the denominator problem it was built for is",
    "   now explicit in the source (19 Nov North Kivu: 113 new, 130 follow-up controls, 15 deaths).",
    "7. ITS w_com RE-CENTRING DOWN - PARTLY REVERSED.  The like-for-like Mon-Fri community share",
    "   rose %.1f -> %.1f %%.  -> w_com shifted back up by %+.3f."
    % (COM_SHARE_EW46, COM_SHARE_EW47, W_COM_SHIFT),
    "8. ITS BLANK-CELL DIAGNOSIS - HOLDS.  2026-11-02 still absent (3rd week), 2026-10-07/08 blank",
    "   for a seventh.  A NEW +-2 death discrepancy appeared on 16 Nov, so q_cases is raised 1.5 %",
    "   rather than released.",
    "9. TAIL DRIFT - BROKEN ON THE CASE SIDE.  s4_cases had risen every week since 2026-09-29",
    "   (0.098 -> 0.133); the structural change of 4.4 brings it back to %.3f.  On the death side"
    % PUB["cases"][("still_unreported_fraction", 4)][9],
    "   it continues (0.225 -> %.3f), driven by b_h re-anchoring on an overdue counter that grows"
    % PUB["deaths"][("still_unreported_fraction", 4)][9],
    "   7 days a week; the 'b_h held at U(56, 116)' row prices exactly that mechanism, and the",
    "   decaying q_deaths raise remains the brake.",
    "10. THE RUN SERIES SINCE THE DENOMINATOR CHANGE (2026-09-29): u0_cases has sat in 0.794-0.805",
    "    for eight consecutive runs on a model with no direct delay measurement.  This run has one,",
    "    and it moves the number.  That is the point of the exercise, not a failure of stability.",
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
print("self-check: 18 rows, header byte-identical to the 2026-11-17 file, CRLF, all fractions in")
print("[0,1] at 3 dp, rows ascending lo90..hi90, still_unreported non-increasing in k and <= u0 at")
print("EVERY quantile level, both identities exact on the published medians and on every draw.")
print()
print("bytes written: %d" % len(raw))
rule()
