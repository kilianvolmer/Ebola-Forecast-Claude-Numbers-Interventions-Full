#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date         2026-11-03 (Tuesday)
information cutoff    2026-11-03T01:05Z
current_week_ending   2026-11-01 (Sunday)        -> cohort = epi week 44, Mon 26 Oct - Sun 1 Nov
anchor_date           derived from the series    -> 2026-10-31 (Saturday)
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
  data/processed/DRC_numerical_data_daily.csv                (national daily cumulative series)
  data/processed/DRC_numerical_data_daily_metadata.json      (pipeline provenance)
  data/processed/outdated_INSP_reports.csv                   (in-place supersession log)
  data/spread-summaries/spread_summary.json                  (entry 0: daily INSP narrative)
  data/context-summaries/context_summary.json                (entries cited inline)
  data/npi-summaries/npi_summary.json                        (entry 5: laboratory by province)
Web sources are used ONLY for method/benchmark/coherence and are cited in the reasoning file.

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

# --------------------------------------------------------------------------------------------
# 0. Runtime contract
# --------------------------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORECAST_DATE = date(2026, 11, 3)
CUTOFF_TEXT = "2026-11-03T01:05Z"
COUNTRY = "DRC"

SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META_JSON = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
OUTDATED_CSV = os.path.join(REPO, "data", "processed", "outdated_INSP_reports.csv")
SPREAD_JSON = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")
CONTEXT_JSON = os.path.join(REPO, "data", "context-summaries", "context_summary.json")

OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-03_full.csv")
PRIOR_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-10-27_full.csv")

N_REPLICATES = 120_000
SEED = 20261103

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

# published quantile levels, in header order
QLEVELS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
           0.50,
           0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]


def rule(title):
    print("\n" + "=" * 94)
    print(title)
    print("=" * 94)


# --------------------------------------------------------------------------------------------
# 1. Series, derived anchor and cohort week
# --------------------------------------------------------------------------------------------

rule("1. SERIES, DERIVED ANCHOR AND COHORT WEEK  (data/processed/DRC_numerical_data_daily.csv)")

rows = []
with open(SERIES_CSV, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        d = date.fromisoformat(r["date"])
        cases = int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None
        deaths = int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None
        iso = int(r["national_suspected_cases_in_isolation"]) if r["national_suspected_cases_in_isolation"] else None
        rows.append({"date": d, "cases": cases, "deaths": deaths, "iso": iso})

rows.sort(key=lambda r: r["date"])
CASES = {r["date"]: r["cases"] for r in rows if r["cases"] is not None}
DEATHS = {r["date"]: r["deaths"] for r in rows if r["deaths"] is not None}
ISO = {r["date"]: r["iso"] for r in rows if r["iso"] is not None}

# anchor_date = latest date <= forecast_date carrying EITHER cumulative metric  (DERIVED)
anchor_date = max(d for d in (set(CASES) | set(DEATHS)) if d <= FORECAST_DATE)
anchor_cases = CASES[anchor_date]
anchor_deaths = DEATHS[anchor_date]

# current_week_ending = latest Sunday on or before forecast_date  (DERIVED; Sunday = weekday 6)
current_week_ending = FORECAST_DATE - timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
cohort_start = current_week_ending - timedelta(days=6)
HORIZON_WEEK_ENDING = [current_week_ending + timedelta(days=7 * k) for k in range(5)]

print(f"series rows                 : {len(rows)}  ({rows[0]['date']} -> {rows[-1]['date']})")
print(f"anchor_date (derived)       : {anchor_date}  ({anchor_date.strftime('%A')})")
print(f"anchor                      : {anchor_cases} confirmed cases / {anchor_deaths} confirmed deaths")
print(f"current_week_ending (derived): {current_week_ending}  (epi week 44, {cohort_start} .. {current_week_ending})")
missing = [cohort_start + timedelta(days=i) for i in range(7)
           if (cohort_start + timedelta(days=i)) > anchor_date]
observed = 7 - len(missing)
print(f"cohort-week days NOT observed: {[str(d) for d in missing]}   -> {observed} of 7 days observed")
assert observed == 6
print(f"horizon week endings        : {[str(d) for d in HORIZON_WEEK_ENDING[1:]]}")

assert anchor_date == date(2026, 10, 31), anchor_date
assert (anchor_cases, anchor_deaths) == (10467, 5103), (anchor_cases, anchor_deaths)
assert current_week_ending == date(2026, 11, 1)
assert HORIZON_WEEK_ENDING[1:] == [date(2026, 11, 8), date(2026, 11, 15),
                                   date(2026, 11, 22), date(2026, 11, 29)]

# blank cells inside the series (pipeline holes)
blank_cases = [str(r["date"]) for r in rows if r["cases"] is None]
blank_deaths = [str(r["date"]) for r in rows if r["deaths"] is None]
print(f"series rows with NO cumulative cases : {blank_cases}")
print(f"series rows with NO cumulative deaths: {blank_deaths}")

meta = json.load(open(META_JSON, encoding="utf-8"))
gh = meta["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]
ghd = meta["github"]["files"]["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]
print(f"\nGitHub mirror latest_date   : cases {gh['latest_date']} = {gh['latest_value']} ; "
      f"deaths {ghd['latest_date']} = {ghd['latest_value']}   "
      f"(downloaded_this_run={gh['downloaded_this_run']})")
print(f"  -> mirror is {(anchor_date - date.fromisoformat(gh['latest_date'])).days} days behind the anchor; "
      f"2026-10-30 and 2026-10-31 entered via insp_fallback / insp_gap_fallbacks")
fb = meta["insp_fallback"]
print(f"insp_fallback (anchor day)  : {fb['date']}  SitRep N°{fb['report_number']}  {fb['values']}")
for e in meta["insp_gap_fallbacks"]:
    if e["date"] in ("2026-10-07", "2026-10-08", "2026-10-30"):
        print(f"  gap fallback {e['date']}: parser returned cases={e['values'].get('national_cumulative_confirmed_cases')} "
              f"deaths={e['values'].get('national_cumulative_confirmed_deaths')}")
print("  -> 2026-10-07/08 STILL blank (4th consecutive week) although the mirror advanced "
      "2026-10-21 -> 2026-10-29")
print("  -> NEW: 2026-10-30 deaths blank; the parser offered 5372 (the harmonised Ituri value, "
      "§2) and the pipeline declined it")
print("\ngithub_parser_conflicts, EW44-adjacent:")
for c in meta["github_parser_conflicts"]:
    if c["date"] >= "2026-10-20":
        print("  ", c["date"], c["preferred_source"], c["differences"])
sup = list(csv.DictReader(open(OUTDATED_CSV, encoding="utf-8")))
print(f"\noutdated_INSP_reports.csv   : {len(sup)} entries, last {sup[-1]['report_date']} "
      f"-> no new in-place supersession")

# --------------------------------------------------------------------------------------------
# 2. EW44 narrative, traced to data/spread-summaries/spread_summary.json entry 0
#    (INSP SitReps N°164-N°170, reporting days 25-31 October 2026)
# --------------------------------------------------------------------------------------------

rule("2. EW44 DAILY NARRATIVE vs THE SERIES  (spread_summary.json entry 0; SitReps N°164-N°170)")

# date -> (sitrep, new confirmed cases, community deaths, intra-CTE deaths, samples analysed)
NARRATIVE = {
    date(2026, 10, 25): ("164", 96, 40, 6, 479),   # EW43 Sunday, now observed
    date(2026, 10, 26): ("165", 81, 28, 13, 383),
    date(2026, 10, 27): ("166", 52, 20, 12, 474),
    date(2026, 10, 28): ("167", 78, 18, 14, 488),
    date(2026, 10, 29): ("168", 77, 20, 14, 430),
    date(2026, 10, 30): ("169", 63, 23, 9, 439),
    date(2026, 10, 31): ("170", 53, 26, 19, 421),
}
# new confirmations by province, same source
PROV_EW44 = {  # Ituri, Nord-Kivu, Haut-Uele, Tshopo
    date(2026, 10, 26): (36, 36, 6, 3),
    date(2026, 10, 27): (31, 16, 2, 3),
    date(2026, 10, 28): (40, 30, 6, 2),
    date(2026, 10, 29): (28, 45, 3, 1),
    date(2026, 10, 30): (34, 25, 4, 0),
    date(2026, 10, 31): (32, 18, 3, 0),
}

print(f"{'date':<12}{'SitRep':>7}{'cases':>7}{'comm':>6}{'CTE':>5}{'deaths':>8}"
      f"{'samples':>9}{'Δcases(series)':>16}{'Δdeaths(series)':>35}")
ew44_days = [cohort_start + timedelta(days=i) for i in range(6)]
nc = nd = ncom = ncte = nsamp = 0
for d in ew44_days:
    sr, c, com, cte, smp = NARRATIVE[d]
    dc = CASES[d] - CASES[d - timedelta(days=1)]
    if d in DEATHS:
        prev = max(x for x in DEATHS if x < d)
        gap = (d - prev).days
        dd = f"{DEATHS[d] - DEATHS[prev]}" + ("" if gap == 1 else f" (over {gap} d)")
    else:
        dd = "BLANK (harmonised 5372 declined)"
    nc += c; ncom += com; ncte += cte; nsamp += smp; nd += com + cte
    print(f"{str(d):<12}{sr:>7}{c:>7}{com:>6}{cte:>5}{com+cte:>8}{smp:>9}{dc:>16}{dd:>35}")

ew44_cases_series = CASES[date(2026, 10, 31)] - CASES[date(2026, 10, 25)]
ew44_deaths_series = DEATHS[date(2026, 10, 31)] - DEATHS[date(2026, 10, 25)]
print(f"{'EW44 Mon-Sat':<12}{'':>7}{nc:>7}{ncom:>6}{ncte:>5}{nd:>8}{nsamp:>9}"
      f"{ew44_cases_series:>16}{ew44_deaths_series:>35}")

print("\nAxis 1 - community + intra-CTE deaths vs the series increment")
print(f"  {ncom} + {ncte} = {nd}  against the series' {ew44_deaths_series}  -> difference {nd - ew44_deaths_series}")
assert nd == ew44_deaths_series, (nd, ew44_deaths_series)
print("  EXACT.  (EW43 was off by +1, the 21 Oct death correction; EW44 closes exactly.)")

print("\nAxis 2 - narrative new confirmations vs the series increment")
print(f"  narrative {nc}  against the series' {ew44_cases_series}  -> difference {ew44_cases_series - nc}")
print("  The whole difference is 28 October: narrative 78 new cases, series increment 81.  The same")
print("  report shows Yakoma health zone (Nord-Ubangi) appearing in the cumulative table for the first")
print("  time with 3 confirmed cases while the narrative states that no new health zone was affected")
print("  -> a DIRECTLY OBSERVED +3-case backfill into the cumulative (spread_summary 0; spread entry 90).")
assert ew44_cases_series - nc == 3

print("\nAxis 3 - each day's confirmations equal that day's laboratory positives")
print("  6 of 6 days (positives = new confirmations in every SitRep N°165-N°170; context_summary 265).")

print("\nAxis 4 - provincial composition of new confirmations (Mon-Sat)")
it44 = sum(v[0] for v in PROV_EW44.values()); nk44 = sum(v[1] for v in PROV_EW44.values())
hu44 = sum(v[2] for v in PROV_EW44.values()); ts44 = sum(v[3] for v in PROV_EW44.values())
tot44 = it44 + nk44 + hu44 + ts44
IT43, NK43, TOT43 = 219, 177, 422  # EW43 Mon-Sat, prior run §2.3 Axis 4, same source
print(f"  EW43: Ituri {IT43} ({100*IT43/TOT43:.1f}%)  Nord-Kivu {NK43} ({100*NK43/TOT43:.1f}%)")
print(f"  EW44: Ituri {it44} ({100*it44/tot44:.1f}%)  Nord-Kivu {nk44} ({100*nk44/tot44:.1f}%)  "
      f"Haut-Uele {hu44} ({100*hu44/tot44:.1f}%)  Tshopo {ts44} ({100*ts44/tot44:.1f}%)")
print(f"  -> Nord-Kivu's share moved {100*nk44/tot44 - 100*NK43/TOT43:+.1f} pp.  Last week's +9.7 pp "
      f"compositional shift did NOT continue; composition is stable.")

# --------------------------------------------------------------------------------------------
# 3. THE EVENT OF THE WEEK: the 29 October Ituri death harmonisation, published and retracted
# --------------------------------------------------------------------------------------------

rule("3. THE 29 OCTOBER ITURI DEATH HARMONISATION  (context_summary 342; spread_summary 0)")

HARM_ITURI_BEFORE, HARM_ITURI_AFTER = 3436, 3750
HARM_DELTA = HARM_ITURI_AFTER - HARM_ITURI_BEFORE
nat_29 = DEATHS[date(2026, 10, 29)]
print(f"  INSP, exercise of 29 Oct 2026 between the national data-management pillar and the Ituri")
print(f"  provincial incident-management system, affecting 97% of the province's health zones:")
print(f"      Ituri cumulative deaths {HARM_ITURI_BEFORE} -> {HARM_ITURI_AFTER}   (+{HARM_DELTA})")
print(f"  SitRep N°169 (30 Oct) therefore printed a national cumulative of 5372 with CFR 51.6%:")
print(f"      {nat_29} (29 Oct) + 32 (30 Oct daily) + {HARM_DELTA} (harmonisation) = "
      f"{nat_29 + 32 + HARM_DELTA}")
assert nat_29 + 32 + HARM_DELTA == 5372
print(f"  SitRep N°170 (31 Oct) printed {DEATHS[date(2026,10,31)]} with CFR 48.8%, i.e. the "
      f"PRE-harmonisation chain:")
print(f"      {nat_29} + 32 + 45 = {nat_29 + 32 + 45}")
assert nat_29 + 32 + 45 == DEATHS[date(2026, 10, 31)]
print(f"  -> the +{HARM_DELTA}-death batch was published on 30 Oct and RETRACTED from the national")
print(f"     cumulative on 31 Oct.  The repo pipeline left 2026-10-30 deaths BLANK rather than carry")
print(f"     5372 (metadata insp_gap_fallbacks, §1).  Africa CDC's continental brief of 1 Nov 2026")
print(f"     still carries the revision (Ituri 3 750, national CFR 51.6%), so the two public sources")
print(f"     now disagree (context_summary 342).")
print(f"  Magnitude: {HARM_DELTA}/{nat_29} = {100*HARM_DELTA/nat_29:.1f}% of the national cumulative "
      f"confirmed deaths, {100*HARM_DELTA/HARM_ITURI_BEFORE:.1f}% of Ituri's own,")
print(f"             and {HARM_DELTA/ew44_deaths_series:.2f} x one week of national death reporting.")
print(f"  Interval since the only previous observed full reconciliation (22 Jul 2026): "
      f"{(date(2026,10,29) - date(2026,7,22)).days} days.")
print(f"  Interval 22 Jul -> current_week_ending: {(current_week_ending - date(2026,7,22)).days} days "
      f"(the batch is not yet settled).")
print(f"  Related in-repo backlog, NOT republished since 16 Oct (context_summary 67): Ituri's "
      f"health-zone table carried 493 confirmed deaths 'to be allocated' (223/233 in late August).")
print(f"  NOTE the asymmetry: the exercise moved DEATHS only.  Ituri's and the national CASE chain")
print(f"  closed exactly on 30 Oct ({CASES[date(2026,10,29)]} + 63 = {CASES[date(2026,10,30)]}).")
assert CASES[date(2026, 10, 29)] + 63 == CASES[date(2026, 10, 30)]

# --------------------------------------------------------------------------------------------
# 4. Truncation and delay-shape arithmetic
# --------------------------------------------------------------------------------------------

rule("4. TRUNCATION AND DELAY-SHAPE ARITHMETIC")

def wk(end):  # 7-day report-date increment ending `end` (Sunday)
    return (CASES[end] - CASES[end - timedelta(days=7)],
            DEATHS[end] - DEATHS[end - timedelta(days=7)])

def wk_ms(mon):  # Mon-Sat increment of the week starting `mon`
    return (CASES[mon + timedelta(days=5)] - CASES[mon - timedelta(days=1)],
            DEATHS[mon + timedelta(days=5)] - DEATHS[mon - timedelta(days=1)])

print("4.1  Report-date weekly increments")
print(f"{'week ending':<14}{'Δcases 7d':>11}{'Δdeaths 7d':>12}{'Δcases M-S':>12}{'Δdeaths M-S':>13}")
for end in [date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11),
            date(2026, 10, 18), date(2026, 10, 25)]:
    c7, d7 = wk(end)
    cms, dms = wk_ms(end - timedelta(days=6))
    print(f"{str(end):<14}{c7:>11}{d7:>12}{cms:>12}{dms:>13}")
print(f"{'2026-11-01':<14}{'(6d only)':>11}{'':>12}{ew44_cases_series:>12}{ew44_deaths_series:>13}")

c43, d43 = wk_ms(date(2026, 10, 19))
G_CASES_OBS = ew44_cases_series / c43
G_DEATHS_OBS = ew44_deaths_series / d43
print(f"\n  like-for-like EW43 -> EW44 (Mon-Sat):  cases {c43} -> {ew44_cases_series} "
      f"= x{G_CASES_OBS:.3f} ({100*(G_CASES_OBS-1):+.1f}%)")
print(f"                                         deaths {d43} -> {ew44_deaths_series} "
      f"= x{G_DEATHS_OBS:.3f} ({100*(G_DEATHS_OBS-1):+.1f}%)")
print("  -> EW43's +32.8% death surge has REVERSED.  The epidemic is flat-to-decreasing on both")
print("     metrics on the report-date series.  Charniga et al. 2024: in a DECREASING phase long")
print("     delays are over-represented in recent data, so the naive read is biased LONG and the")
print("     dynamical-bias correction says SHORTEN (small, because -1.2% / -9.6% is a weak signal).")

print("\n4.2  The Sunday rhythm (needed to complete the 6-of-7-day cohort week, and a live signal)")
print(f"{'week ending':<14}{'Sunday cases':>14}{'share':>9}{'Sunday deaths':>15}{'share':>9}")
sun_c, sun_d = [], []
for end in [date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11),
            date(2026, 10, 18), date(2026, 10, 25)]:
    c7, d7 = wk(end)
    sc = CASES[end] - CASES[end - timedelta(days=1)]
    sd = DEATHS[end] - DEATHS[end - timedelta(days=1)]
    sun_c.append(sc / c7); sun_d.append(sd / d7)
    print(f"{str(end):<14}{sc:>14}{100*sc/c7:>8.1f}%{sd:>15}{100*sd/d7:>8.1f}%")
print(f"  flat expectation 14.3%.  Last three weeks, cases: "
      f"{', '.join(f'{100*x:.1f}%' for x in sun_c[-3:])}  -> a settled high regime.")
print(f"  Deaths:  {', '.join(f'{100*x:.1f}%' for x in sun_d[-3:])}")

print("\n4.3  Laboratory signal - the expansion signature REVERSES after three weeks")
SAMPLES_EW43, POS_EW43, CASES_EW43 = 3063, 422, 412          # prior run §3.3, same source
samp44, pos44 = nsamp, nc
tpc43 = SAMPLES_EW43 / CASES_EW43
tpc44 = samp44 / ew44_cases_series
print(f"{'':<22}{'samples':>9}{'per day':>10}{'positives':>11}{'positivity':>12}{'tests/case':>12}")
print(f"{'EW43 (19-24 Oct)':<22}{SAMPLES_EW43:>9}{SAMPLES_EW43/6:>10.1f}{POS_EW43:>11}"
      f"{100*POS_EW43/SAMPLES_EW43:>11.2f}%{tpc43:>12.3f}")
print(f"{'EW44 (26-31 Oct)':<22}{samp44:>9}{samp44/6:>10.1f}{pos44:>11}"
      f"{100*pos44/samp44:>11.2f}%{tpc44:>12.3f}")
LAB_THROUGHPUT = (samp44 / 6) / (SAMPLES_EW43 / 6) - 1
LAB_TPC = tpc44 / tpc43 - 1
LAB_POSPP = 100 * pos44 / samp44 - 100 * POS_EW43 / SAMPLES_EW43
print(f"  throughput {100*LAB_THROUGHPUT:+.1f}%/day, tests per confirmed case {100*LAB_TPC:+.1f}%, "
      f"positivity {LAB_POSPP:+.2f} pp")
print("  -> a CONTRACTION signature: fewer tests, higher positivity, fewer tests per case. Points LONG.")
print("  Indicator history: EW38 long, EW39 short, EW40 long, EW41 short, EW42 short, EW43 short,")
print("                     EW44 LONG  -> a first reversal after a run of three.")
print("  Corroborating capacity facts (context_summary 29, 31 Oct): the Beni laboratory (North Kivu)")
print("  signals consumable and equipment needs; the Kisangani laboratory (Tshopo) is in pre-stockout")
print("  with two modules of its platform out of order and its evening power supply interrupted.")

print("\n4.4  Alert cascade (context_summary 209, 215, 134) - the EW43 backlog CLEARED")
CASC_EW44 = {  # day -> (validated, investigated, transferred, uninvestigated)
    date(2026, 10, 26): (581, 557, 293, 24),
    date(2026, 10, 27): (632, 614, 320, 18),
    date(2026, 10, 30): (465, 366, 212, 99),
}
v44 = sum(x[0] for x in CASC_EW44.values()); i44 = sum(x[1] for x in CASC_EW44.values())
t44 = sum(x[2] for x in CASC_EW44.values())
V43, I43, T43 = 3124, 2892, 1554  # EW43, 6 days, prior run §3.4
print(f"  EW43 (6 d): validated {V43}, investigated {I43} ({100*I43/V43:.1f}%), "
      f"transferred {T43} ({100*T43/I43:.1f}% of investigated)")
print(f"  EW44 (3 published days 26, 27, 30 Oct): validated {v44}, investigated {i44} "
      f"({100*i44/v44:.1f}%), transferred {t44} ({100*t44/i44:.1f}%)")
INV_PP = 100 * i44 / v44 - 100 * I43 / V43
REF_PP = 100 * t44 / i44 - 100 * T43 / I43
print(f"  -> investigation {INV_PP:+.1f} pp, referral {REF_PP:+.1f} pp")
print("  Alert VERIFICATION: 23 Oct 84.2% (Nord-Kivu 626 of 2 074 unverified, 972 carried over from")
print("  the previous day) -> 26 Oct 100.0% (4 203 alerts) -> 27 Oct 93.3%.  Mean of the two EW44")
print("  published days 96.7% against 92.3% over EW43's three published days (+4.4 pp).")
print("  Nord-Kivu, 31 Oct: 210 of its 211 validated suspects investigated, ONE left uninvestigated")
print("  against 86 the previous day (context_summary 134).  The named day-scale carry-over of EW43")
print("  did NOT recur: it was the prior run's 'single hardest fact of the week' and it has cleared.")

print("\n4.5  Contact follow-up (context_summary 18) and Ituri ring opening (context_summary 237)")
CFU_EW44 = [84.5, 85.4, 87.2, 84.5, 85.8, 86.6]   # 26-31 Oct, national daily
CFU_EW43 = [77.8, 79.7, 84.8, 89.1, 88.4, 87.1]   # 19-24 Oct, prior run §3.5
CFU_PP = sum(CFU_EW44) / 6 - sum(CFU_EW43) / 6
print(f"  national daily rate, Mon-Sat mean: EW43 {sum(CFU_EW43)/6:.2f}% -> EW44 "
      f"{sum(CFU_EW44)/6:.2f}%   ({CFU_PP:+.2f} pp)")
print("  Provincially split: Ituri 89.3-94.9% (strong); Nord-Kivu 79.3-82.6% and FALLING, 66.2% at")
print("  Beni and 61.9% at Kalunguta on 31 Oct; Tshopo 44.5-73.2%, which INSP attributes to the")
print("  strike of the health personnel and to assaults on the teams; Haut-Uele down to 79.4%.")
RINGS_EW44 = [(23, 30), (28, 34), (27, 35), (31, 35), (15, 24), (27, 33)]   # 26-31 Oct
r44o = sum(a for a, _ in RINGS_EW44); r44e = sum(b for _, b in RINGS_EW44)
R43O, R43E = 134, 185   # EW43, prior run §3.5
RING_PP = 100 * r44o / r44e - 100 * R43O / R43E
print(f"  Ituri ring opening: EW43 {R43O}/{R43E} = {100*R43O/R43E:.1f}%  ->  EW44 {r44o}/{r44e} = "
      f"{100*r44o/r44e:.1f}%   ({RING_PP:+.1f} pp)")
print("  Caveat (context_summary 242), load-bearing: the contact denominator is not comparable day to")
print("  day - 19 853 (25 Oct, Ituri transmitted nothing) -> 34 935 -> 38 538 -> 36 095 -> 37 367 ->")
print("  37 674 -> 36 517 - so precision beyond ~1 pp is not real.")

print("\n4.6  Death channels")
print("  Community / post-mortem (context_summary 70, 237, 341, 303):")
BURIAL_ITURI_EW44 = [(66, 93), (47, 68), (60, 83), (66, 91)]   # 28, 29, 30, 31 Oct
b44o = sum(a for a, _ in BURIAL_ITURI_EW44); b44e = sum(b for _, b in BURIAL_ITURI_EW44)
BURIAL_PP = 100 * b44o / b44e - 66.3   # EW43 66.3%, prior run §3.6
print(f"    Ituri burial completion: EW43 66.3%  ->  EW44 {b44o}/{b44e} = {100*b44o/b44e:.1f}%   "
      f"({BURIAL_PP:+.1f} pp)")
print("    Ituri bodies swabbed, 31 Oct: 59 of 78 (75.6%), 13 swab failures; on the burial-ALERT")
print("    denominator 59/91 = 64.8% against EW43's 66.9% (-2.1 pp, but a single published day).")
print("    North Kivu, 31 Oct: 58 burials on 79 alerts, 59 bodies swabbed, 48 burials POSTPONED, 38")
print("    of them at Beni - against EW43's standing queue of 44-57.  Comparable, now concentrated.")
print("    NEW, absolute stoppages: Tshopo carried out NO safe burial and swabbed none of six bodies")
print("    on 28 Oct, and no burial on 11 alerts on 29 Oct, resuming on 31 Oct with five burials and")
print("    one swab (context_summary 341); Bas-Uele carried out none at all on 31 Oct, its response")
print("    providers being on strike (context_summary 339, 70); none of the four lifeless bodies")
print("    intercepted at points of entry was swabbed on 31 Oct; South Kivu swabbed none of the bodies")
print("    repatriated on 28 and 30 Oct (context_summary 303).")
print("  Intra-treatment-centre (series isolation column; context_summary 62, 157, 194):")
iso43 = [ISO[date(2026, 10, d)] for d in range(19, 25)]
iso44 = [ISO[d] for d in ew44_days]
ISO_PCT = (sum(iso44) / 6) / (sum(iso43) / 6) - 1
print(f"    national isolation census, Mon-Sat mean: {sum(iso43)/6:.1f} -> {sum(iso44)/6:.1f}  "
      f"({100*ISO_PCT:+.1f}%), off the 1 130 record of 22 Oct")
print("    North Kivu centre occupancy 86.3-88.5% against EW43's 84.9-97.9% (the suspect-bed peak of")
print("    97.9% is gone); its share of patients outside the dedicated network 29.5% -> 29.9% (flat);")
print("    Bas-Uele's suspects held in ordinary establishments 118 -> 50; Ituri occupancy only 34-40%.")
print("    AGAINST: the Kasenyi treatment centre (Ituri) did not report at all on 30 and 31 Oct because")
print("    of a strike of its providers; North Kivu's case-management completeness is 71% on 31 Oct")
print("    (79% on 21 Oct); Tshopo's case-management data are not entered in DHIS2; Haut-Uele")
print("    transmitted no case-management data on 29 Oct (context_summary 62, 194).")
W_COM_EW44 = ncom / (ncom + ncte)
print(f"    community share of confirmed deaths, Mon-Sat: EW42 58.3%, EW43 60.0%, EW44 "
      f"{100*W_COM_EW44:.1f}%")

print("\n4.7  Batch channel - the Nowcast-It running-median bound (Tariq et al. 2025)")

def running_median_bound(series_vals, lead_in, total):
    hist = list(lead_in)
    exc = []
    for v in series_vals:
        med = sorted(hist[-3:])[1]
        exc.append(max(0, v - med))
        hist.append(v)
    return exc, sum(exc), sum(exc) / total

dc44 = [CASES[d] - CASES[d - timedelta(days=1)] for d in ew44_days]
dd44 = [NARRATIVE[d][2] + NARRATIVE[d][3] for d in ew44_days]   # narrative = series, Axis 1
exc_c, sum_c, bound_c = running_median_bound(dc44, [60, 88, 96], ew44_cases_series)
exc_d, sum_d, bound_d = running_median_bound(dd44, [46, 38, 46], ew44_deaths_series)
print(f"  cases  EW44 daily {dc44}  excesses {exc_c}  bound {sum_c}/{ew44_cases_series} = {bound_c:.3f}")
print(f"  deaths EW44 daily {dd44}  excesses {exc_d}  bound {sum_d}/{ew44_deaths_series} = {bound_d:.3f}")
print(f"  case bound history: EW42 0.088, EW43 0.112, EW44 {bound_c:.3f}  -> COLLAPSED (no spike at all)")
print(f"  death bound history: EW42 0.109, EW43 0.100, EW44 {bound_d:.3f}")
print("  The running-median rule operates on the PUBLISHED series and therefore cannot see the")
print(f"  +{HARM_DELTA}-death harmonisation of §3 at all, because it was retracted before it settled.")
print(f"  Directly observed case batch this week: the +3 Yakoma cases of 28 Oct = "
      f"{3/ew44_cases_series:.3f} of the week.")

print("\n4.8  What the permitted evidence does NOT let me assess")
for s in [
    "No reporting triangle and no public onset-by-delay matrix for this outbreak: the delay PMF is",
    "  SPECIFIED, not estimated.  This remains the dominant uncertainty.",
    "No turnaround-time series for DRC; WHO still names turnaround-time data capture as a gap, so",
    "  §4.3 is a proxy for the laboratory component of the delay, not a measurement.",
    "No published onset-to-report or death-to-report gap for this outbreak.",
    "The cohort week's Sunday (1 Nov) is not observed at all; §7 completes it with a drawn share.",
    "Alert verification is published on only 2 of the 6 cohort days, the cascade on only 3.",
    "Alert and contact denominators are not comparable day to day; 5-6 of 8 provinces transmit.",
    "Whether the +314-death harmonisation re-enters the national cumulative, and when, is unknown;",
    "  INSP (5 103) and Africa CDC (3 750 for Ituri, CFR 51.6%) currently disagree.",
    "Strike effects (Tshopo health personnel, Bas-Uele and Kasenyi response providers, Haut-Uele",
    "  providers unpaid >2 months) cannot be separated from the other delay drivers.",
    "Security and access enter only as incident counts; their share of the tail is not separable.",
    "Bas-Uele patients discharged without laboratory classification (13 of 52 on 28 Oct, 30 of 75 on",
    "  29 Oct) are NEVER-reported, not late-reported: they belong to the separate underreporting task.",
    "The never-reported fraction is out of scope here.",
]:
    print("  * " + s if not s.startswith("  ") else "    " + s.strip())

# --------------------------------------------------------------------------------------------
# 5. Priors - every judgement call is a named, documented parameter
# --------------------------------------------------------------------------------------------

rule("5. PRIORS - NAMED JUDGEMENT CALLS")

# ---- 5.0 the one methodological change of this run ------------------------------------------
# The laboratory indicator has flip-flopped repeatedly.  The 2026-10-13 run introduced an ad hoc
# half-weight damping; the 2026-10-27 run raised it to 0.7 after three consecutive confirmations.
# EW44 reverses it within one week.  Formalise, symmetrically:
#       LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (run_length - 1))
# which reproduces the 2026-10-27 run's 0.7 (run of 3) and gives 0.5 here (run of 1).
LAB_RUN_LENGTH = 1
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (LAB_RUN_LENGTH - 1))

# ---- 5.1 cases: median routine delay m_cases -------------------------------------------------
M_CASES_MID_PREV = 6.40          # 2026-10-27 midpoint, days
ADJ_CASES_ALERT_CLEARED = -0.018  # the 972-alert Nord-Kivu carry-over did not recur; verification
#                                   84.2% (23 Oct) -> 100%/93.3%; NK uninvestigated 86 -> 1 (31 Oct)
ADJ_CASES_CFU = -0.006            # national contact follow-up +1.18 pp (a fifth of last week's gain)
ADJ_CASES_RING = -0.007           # Ituri ring opening 72.4% -> 79.1% (+6.6 pp)
ADJ_CASES_INVEST = +0.003         # investigation 92.6% -> 91.6% on published days; 30 Oct dip to
#                                   78.7% with 86 of 99 uninvestigated suspects in Nord-Kivu
ADJ_CASES_LAB_RAW = +0.026        # contraction signature: throughput -14.0%/d, tests/case -12.9%,
#                                   positivity +1.55 pp - about the mirror of EW43's expansion
ADJ_CASES_LAB = ADJ_CASES_LAB_RAW * LAB_WEIGHT
ADJ_CASES_LABSUPPLY = +0.005      # Beni consumable/equipment needs; Kisangani pre-stockout, two
#                                   platform modules out of order, evening power interruption (31 Oct)
ADJ_CASES_STRIKES = +0.012        # NEW channel: Tshopo health-personnel strike (follow-up to 44.5%),
#                                   Bas-Uele provider strike, Kasenyi CTE not reporting, Haut-Uele
#                                   providers unpaid >2 months, PK12 Isiro providers resigned
ADJ_CASES_PILLAR = +0.003         # 5-6 of 8 provinces in the alert table; NK case-management
#                                   completeness 71%; Tshopo case-management not in DHIS2
ADJ_CASES_DYNBIAS = -0.002        # cases -1.2% w/w: flat-to-decreasing phase over-represents long
#                                   delays, so the naive read is biased long (Charniga et al. 2024)
CASES_ADJ = (ADJ_CASES_ALERT_CLEARED + ADJ_CASES_CFU + ADJ_CASES_RING + ADJ_CASES_INVEST
             + ADJ_CASES_LAB + ADJ_CASES_LABSUPPLY + ADJ_CASES_STRIKES + ADJ_CASES_PILLAR
             + ADJ_CASES_DYNBIAS)
M_CASES_MID = M_CASES_MID_PREV * (1 + CASES_ADJ)
M_CASES_HALFWIDTH = 1.70          # was 1.68; signals are more two-sided (laboratory reversed, a new
#                                   strike channel, provinces diverging), composition now stable
M_CASES = (M_CASES_MID - M_CASES_HALFWIDTH, M_CASES_MID + M_CASES_HALFWIDTH)
S_CASES = (0.78, 1.25)            # upper end widened 1.22 -> 1.25: episodic, site-level strike
#                                   stoppages fatten the right tail without moving the median

# ---- 5.2 deaths: community post-mortem channel -----------------------------------------------
M_COM_MID_PREV = 10.92
ADJ_COM_ITURI_BURIAL = -0.014     # Ituri burial completion 66.3% (5 d) -> 71.3% (4 d)  (+5.0 pp)
ADJ_COM_ITURI_SWAB = +0.004       # swabs per burial alert 66.9% -> 64.8%, one published day only
ADJ_COM_TSHOPO_STOP = +0.011      # two full days of zero burials and zero post-mortem swabs
ADJ_COM_BASUELE_STRIKE = +0.004   # no burial at all on 31 Oct; provider strike
ADJ_COM_NK_QUEUE = +0.002         # 48 burials postponed, 38 at Beni (worst contact follow-up, 66.2%)
ADJ_COM_DYNBIAS = -0.010          # deaths -9.6% w/w: a clearly decreasing phase on this metric
COM_ADJ = (ADJ_COM_ITURI_BURIAL + ADJ_COM_ITURI_SWAB + ADJ_COM_TSHOPO_STOP
           + ADJ_COM_BASUELE_STRIKE + ADJ_COM_NK_QUEUE + ADJ_COM_DYNBIAS)
M_COM_MID = M_COM_MID_PREV * (1 + COM_ADJ)
M_COM_HALFWIDTH = 2.37
M_COM = (M_COM_MID - M_COM_HALFWIDTH, M_COM_MID + M_COM_HALFWIDTH)
S_COM = (0.96, 1.41)              # upper end 1.37 -> 1.41: province-level ABSOLUTE stoppages
#                                   (Tshopo, Bas-Uele) are a tail, not a median, phenomenon

# ---- 5.3 deaths: intra-treatment-centre channel ----------------------------------------------
M_CTE_MID_PREV = 8.00
ADJ_CTE_CENSUS = -0.012           # national isolation census -3.9%, off the 1 130 record
ADJ_CTE_NK_BEDS = -0.009          # North Kivu suspect-bed peak 97.9% -> centre occupancy <=88.5%
ADJ_CTE_BASUELE = -0.003          # suspects held in ordinary establishments 118 -> 50
ADJ_CTE_NONREPORTING = +0.018     # Kasenyi CTE not reporting on two days; NK case-management
#                                   completeness 71%; Tshopo not in DHIS2; Haut-Uele silent 29 Oct
ADJ_CTE_OUTSIDE = +0.001          # NK share cared for outside the dedicated network 29.5% -> 29.9%
ADJ_CTE_DYNBIAS = -0.010
CTE_ADJ = (ADJ_CTE_CENSUS + ADJ_CTE_NK_BEDS + ADJ_CTE_BASUELE + ADJ_CTE_NONREPORTING
           + ADJ_CTE_OUTSIDE + ADJ_CTE_DYNBIAS)
M_CTE_MID = M_CTE_MID_PREV * (1 + CTE_ADJ)
M_CTE_HALFWIDTH = 1.36
M_CTE = (M_CTE_MID - M_CTE_HALFWIDTH, M_CTE_MID + M_CTE_HALFWIDTH)
S_CTE = (0.56, 0.94)              # upper end 0.90 -> 0.94: strike-driven non-reporting from a named
#                                   treatment centre is episodic

W_COM = (0.57, 0.69)              # community share of confirmed deaths: EW42 58.3, EW43 60.0,
#                                   EW44 62.5 -> band shifted up from (0.55, 0.68)

# ---- 5.4 the lumpy harmonisation / batch channel ---------------------------------------------
Q_CASES = (0.040, 0.140)          # midpoint 0.102 -> 0.090.  The running-median bound COLLAPSED to
#                                   0.000 and the 29 Oct harmonisation moved deaths only (the case
#                                   chain closed exactly).  Held up by: the +3 Yakoma backfill, the
#                                   2026-10-07/08 holes surviving a fourth mirror advance, and a
#                                   harmonisation route demonstrably live.
Q_DEATHS = (0.070, 0.205)         # midpoint 0.127 -> 0.1375.  A +314-death Ituri batch was PUBLISHED
#                                   on 30 Oct (6.2% of the national cumulative, 9.1% of Ituri's) and
#                                   RETRACTED on 31 Oct, so the batch is live and unsettled; the
#                                   493-deep 'to be allocated' block is its visible stock.
A_H = 6.0                         # shortest observed lag from a provincial reconciliation to its
#                                   appearance nationally
B_H = (56.0, 102.0)               # upper end re-anchored on an OBSERVED interval: 22 Jul -> 29 Oct
#                                   = 99 days to the harmonisation, and 22 Jul -> 1 Nov = 102 days
#                                   with the batch still unsettled.  Lower end unchanged, above van
#                                   de Kassteele et al.'s D ~ 42 d for a strong European system.

for name, val in [
    ("LAB_WEIGHT (run-length rule)", LAB_WEIGHT),
    ("cases: sum of adjustments", f"{100*CASES_ADJ:+.2f}%"),
    ("cases m  (days)", f"U({M_CASES[0]:.2f}, {M_CASES[1]:.2f})  mid {M_CASES_MID:.2f}  "
                        f"(was mid {M_CASES_MID_PREV:.2f})"),
    ("cases s", f"U{S_CASES}"),
    ("cases q", f"U{Q_CASES}  mid {sum(Q_CASES)/2:.3f}"),
    ("deaths: community sum", f"{100*COM_ADJ:+.2f}%"),
    ("deaths m_com (days)", f"U({M_COM[0]:.2f}, {M_COM[1]:.2f})  mid {M_COM_MID:.2f}  "
                            f"(was mid {M_COM_MID_PREV:.2f})"),
    ("deaths s_com", f"U{S_COM}"),
    ("deaths: intra-CTE sum", f"{100*CTE_ADJ:+.2f}%"),
    ("deaths m_cte (days)", f"U({M_CTE[0]:.2f}, {M_CTE[1]:.2f})  mid {M_CTE_MID:.2f}  "
                            f"(was mid {M_CTE_MID_PREV:.2f})"),
    ("deaths s_cte", f"U{S_CTE}"),
    ("deaths w_com", f"U{W_COM}  mid {sum(W_COM)/2:.3f}"),
    ("deaths q", f"U{Q_DEATHS}  mid {sum(Q_DEATHS)/2:.4f}"),
    ("b_h (days)", f"U{B_H}   a_h = {A_H}"),
]:
    print(f"  {name:<32} {val}")

print("\n  Per-signal contributions (each a named constant above):")
for nm, v in [("ALERT_CLEARED", ADJ_CASES_ALERT_CLEARED), ("CFU", ADJ_CASES_CFU),
              ("RING", ADJ_CASES_RING), ("INVEST", ADJ_CASES_INVEST),
              (f"LAB (raw {100*ADJ_CASES_LAB_RAW:+.1f}% x {LAB_WEIGHT})", ADJ_CASES_LAB),
              ("LABSUPPLY", ADJ_CASES_LABSUPPLY), ("STRIKES", ADJ_CASES_STRIKES),
              ("PILLAR", ADJ_CASES_PILLAR), ("DYNBIAS", ADJ_CASES_DYNBIAS)]:
    print(f"    cases  {nm:<34} {100*v:+.2f}%")
for nm, v in [("ITURI_BURIAL", ADJ_COM_ITURI_BURIAL), ("ITURI_SWAB", ADJ_COM_ITURI_SWAB),
              ("TSHOPO_STOP", ADJ_COM_TSHOPO_STOP), ("BASUELE_STRIKE", ADJ_COM_BASUELE_STRIKE),
              ("NK_QUEUE", ADJ_COM_NK_QUEUE), ("DYNBIAS", ADJ_COM_DYNBIAS)]:
    print(f"    m_com  {nm:<34} {100*v:+.2f}%")
for nm, v in [("CENSUS", ADJ_CTE_CENSUS), ("NK_BEDS", ADJ_CTE_NK_BEDS),
              ("BASUELE", ADJ_CTE_BASUELE), ("NONREPORTING", ADJ_CTE_NONREPORTING),
              ("OUTSIDE", ADJ_CTE_OUTSIDE), ("DYNBIAS", ADJ_CTE_DYNBIAS)]:
    print(f"    m_cte  {nm:<34} {100*v:+.2f}%")

# --------------------------------------------------------------------------------------------
# 6. Monte Carlo over parameter uncertainty; delay probabilities evaluated analytically
# --------------------------------------------------------------------------------------------

rule("6. MONTE CARLO")

SQRT2 = math.sqrt(2.0)


def lognorm_cdf(t, med, sigma):
    if t <= 0.0:
        return 0.0
    return 0.5 * (1.0 + math.erf((math.log(t) - math.log(med)) / (sigma * SQRT2)))


def unif_cdf(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    return (t - a) / (b - a)


def p_reported_by(T, q, a_h, b_h, comps):
    """P(occurrence day j + delay D <= T), j ~ Uniform{0..6} over the cohort week."""
    tot = 0.0
    for j in range(7):
        t = T - j
        f = q * unif_cdf(t, a_h, b_h)
        for wgt, med, sg in comps:
            f += (1.0 - q) * wgt * lognorm_cdf(t, med, sg)
        tot += f
    return tot / 7.0


def simulate(metric, n, seed, overrides=None):
    o = overrides or {}
    rnd = random.Random(seed)
    cols = {k: [] for k in ("u0", "l1", "l2", "l3", "l4", "s1", "s2", "s3", "s4")}
    m_rng = o.get("m_cases", M_CASES); s_rng = o.get("s_cases", S_CASES)
    mc_rng = o.get("m_com", M_COM); sc_rng = o.get("s_com", S_COM)
    mt_rng = o.get("m_cte", M_CTE); st_rng = o.get("s_cte", S_CTE)
    w_rng = o.get("w_com", W_COM)
    q_rng = o.get("q_cases", Q_CASES) if metric == "cases" else o.get("q_deaths", Q_DEATHS)
    b_rng = o.get("b_h", B_H)
    for _ in range(n):
        q = rnd.uniform(*q_rng)
        b_h = rnd.uniform(*b_rng)
        if metric == "cases":
            comps = [(1.0, rnd.uniform(*m_rng), rnd.uniform(*s_rng))]
        else:
            w = rnd.uniform(*w_rng)
            comps = [(w, rnd.uniform(*mc_rng), rnd.uniform(*sc_rng)),
                     (1.0 - w, rnd.uniform(*mt_rng), rnd.uniform(*st_rng))]
        cum = [p_reported_by(6 + 7 * k, q, A_H, b_h, comps) for k in range(5)]
        u0 = 1.0 - cum[0]
        ls = [cum[k] - cum[k - 1] for k in range(1, 5)]
        ss = [1.0 - cum[k] for k in range(1, 5)]
        # identities, pointwise, on EVERY draw
        assert abs(u0 - (sum(ls) + ss[3])) < 1e-12
        for k in range(4):
            assert abs(ss[k] - (u0 - sum(ls[:k + 1]))) < 1e-12
        assert ss[3] <= ss[2] <= ss[1] <= ss[0] <= u0 + 1e-15
        assert 0.0 <= u0 <= 1.0
        cols["u0"].append(u0)
        for k in range(4):
            cols[f"l{k+1}"].append(ls[k]); cols[f"s{k+1}"].append(ss[k])
    for k in cols:
        cols[k].sort()
    return cols


def quant(sorted_vals, p):
    n = len(sorted_vals)
    idx = p * (n - 1)
    lo = int(math.floor(idx)); hi = min(lo + 1, n - 1)
    return sorted_vals[lo] + (idx - lo) * (sorted_vals[hi] - sorted_vals[lo])


print(f"  {N_REPLICATES:,} replicates, seed {SEED}; delay probabilities evaluated analytically, so")
print("  the only Monte Carlo noise is over parameters.  Identities and monotonicity asserted on")
print("  every draw.")
SIM = {m: simulate(m, N_REPLICATES, SEED + (0 if m == "cases" else 1)) for m in ("cases", "deaths")}

print("\n  Level check against the external benchmarks (mean delay in days):")
for metric in ("cases", "deaths"):
    rnd = random.Random(SEED + 99)
    rt = mx = 0.0
    N = 40000
    for _ in range(N):
        q = rnd.uniform(*(Q_CASES if metric == "cases" else Q_DEATHS))
        b_h = rnd.uniform(*B_H)
        if metric == "cases":
            m = rnd.uniform(*M_CASES); s = rnd.uniform(*S_CASES)
            r = m * math.exp(s * s / 2)
        else:
            w = rnd.uniform(*W_COM)
            mc = rnd.uniform(*M_COM); sc = rnd.uniform(*S_COM)
            mt = rnd.uniform(*M_CTE); st = rnd.uniform(*S_CTE)
            r = w * mc * math.exp(sc * sc / 2) + (1 - w) * mt * math.exp(st * st / 2)
        rt += r
        mx += (1 - q) * r + q * (A_H + b_h) / 2
    print(f"    DRC {metric:<7} routine mean {rt/N:6.2f} d    full mixture mean {mx/N:6.2f} d")
print("    Benchmark: Chowell et al., North Kivu 2018-19, mean reporting delay 11.6 d (95% CI")
print("    11.3-11.9).  The comparable quantity is the ROUTINE mean.  The mixture excess is the")
print("    lumpy channel, pinned to a harmonisation route observed to run 99 days.")

# --------------------------------------------------------------------------------------------
# 7. Sensitivity
# --------------------------------------------------------------------------------------------

rule("7. SENSITIVITY (median u0 / s4, one block at a time, paired 40 000-draw stream)")

SENS_N = 40_000
variations = [
    ("cases", "baseline", {}),
    ("cases", "m held at 2026-10-27's U(4.72, 8.08)", {"m_cases": (4.72, 8.08)}),
    ("cases", "m lengthened +3%", {"m_cases": (M_CASES[0] * 1.03, M_CASES[1] * 1.03)}),
    ("cases", "s held at U(0.78, 1.22)", {"s_cases": (0.78, 1.22)}),
    ("cases", "q held at U(0.046, 0.158)", {"q_cases": (0.046, 0.158)}),
    ("cases", "b_h held at U(56, 94)", {"b_h": (56.0, 94.0)}),
    ("cases", "b_h at U(42, 46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
    ("deaths", "baseline", {}),
    ("deaths", "m_com held at U(8.55, 13.29)", {"m_com": (8.55, 13.29)}),
    ("deaths", "m_cte held at U(6.64, 9.36) (no unwind)", {"m_cte": (6.64, 9.36)}),
    ("deaths", "s_com held at U(0.96, 1.37)", {"s_com": (0.96, 1.37)}),
    ("deaths", "w_com held at U(0.55, 0.68)", {"w_com": (0.55, 0.68)}),
    ("deaths", "q held at U(0.062, 0.192)", {"q_deaths": (0.062, 0.192)}),
    ("deaths", "b_h held at U(56, 94)", {"b_h": (56.0, 94.0)}),
]
base = {}
print(f"  {'metric':<8}{'variation':<46}{'u0':>8}{'Δ':>8}{'s4':>8}{'Δ':>8}")
for metric, label, ov in variations:
    c = simulate(metric, SENS_N, SEED + 7, ov)
    u0 = quant(c["u0"], 0.5); s4 = quant(c["s4"], 0.5)
    if label == "baseline":
        base[metric] = (u0, s4)
        print(f"  {metric:<8}{label:<46}{u0:>8.3f}{'':>8}{s4:>8.3f}{'':>8}")
    else:
        print(f"  {metric:<8}{label:<46}{u0:>8.3f}{u0-base[metric][0]:>+8.3f}"
              f"{s4:>8.3f}{s4-base[metric][1]:>+8.3f}")

# --------------------------------------------------------------------------------------------
# 8. Published quantiles with median coherence
# --------------------------------------------------------------------------------------------

rule("8. PUBLISHED QUANTILES")

PUB = {}
for metric in ("cases", "deaths"):
    cols = SIM[metric]
    raw = {k: [quant(cols[k], p) for p in QLEVELS] for k in cols}
    u0_med = round(raw["u0"][9], 3)
    l_med = [round(raw[f"l{k}"][9], 3) for k in (1, 2, 3, 4)]
    shifts = []
    for k in (1, 2, 3, 4):
        target = u0_med - sum(l_med[:k])
        shift = target - raw[f"s{k}"][9]
        shifts.append(shift)
        raw[f"s{k}"] = [v + shift for v in raw[f"s{k}"]]
    # re-impose, column by column: 0 <= s4 <= s3 <= s2 <= s1 <= u0 <= 1
    for i in range(len(QLEVELS)):
        prev = raw["u0"][i]
        for k in (1, 2, 3, 4):
            raw[f"s{k}"][i] = max(0.0, min(raw[f"s{k}"][i], prev))
            prev = raw[f"s{k}"][i]
    # re-impose ascending order across quantile levels within each row
    for k in raw:
        for i in range(1, len(QLEVELS)):
            if raw[k][i] < raw[k][i - 1]:
                raw[k][i] = raw[k][i - 1]
    PUB[metric] = raw
    print(f"  {metric}: median-coherence shifts on still_unreported k=1..4: "
          f"{', '.join(f'{s:+.4f}' for s in shifts)}")
    raw_s_med = ", ".join("%.4f" % quant(cols["s%d" % k], 0.5) for k in (1, 2, 3, 4))
    print(f"    raw MC medians of still_unreported: {raw_s_med}")

print(f"\n  {'metric':<8}{'u0':>8}{'l+1':>8}{'l+2':>8}{'l+3':>8}{'l+4':>8}"
      f"{'s+1':>8}{'s+2':>8}{'s+3':>8}{'s+4':>8}")
for metric in ("cases", "deaths"):
    r = PUB[metric]
    print(f"  {metric:<8}" + "".join(f"{r[k][9]:>8.3f}" for k in
          ("u0", "l1", "l2", "l3", "l4", "s1", "s2", "s3", "s4")))

print("\n  Backfill speed (share OF THE MISSING FRACTION recovered):")
for metric in ("cases", "deaths"):
    r = PUB[metric]; u0 = r["u0"][9]
    print(f"    {metric:<7} in +1 {100*r['l1'][9]/u0:5.1f}%   within +2 "
          f"{100*(r['l1'][9]+r['l2'][9])/u0:5.1f}%   within +4 "
          f"{100*(u0-r['s4'][9])/u0:5.1f}%   residual after +4 {r['s4'][9]:.3f}")

# --------------------------------------------------------------------------------------------
# 9. Implied counts (context only - NOT a count forecast)
# --------------------------------------------------------------------------------------------

rule("9. IMPLIED COUNTS (context only)")

SUNDAY_SHARE = (0.14, 0.22)   # realised Sunday shares, cases: 19.0%, 20.0%, 18.9% over three weeks;
#                               deaths 19.3%, 18.6%, 16.1%.  The 2026-10-27 run drew U(0.12, 0.21)
#                               centre 0.165 and completed EW43 at 493 cases / 286 deaths against a
#                               realised 508 / 285: deaths exact, cases 2.9% low.  Centre -> 0.18.
G_RANGE = (0.82, 1.22)        # realised EW43 -> EW44 Mon-Sat ratios 0.988 (cases) and 0.904
G_CENTRE = 0.98               # (deaths): both INSIDE the prior run's [0.88, 1.30] but both below
#                               its 1.05 centre, so the centre comes down and the band widens low.
sun_c_mid = sum(SUNDAY_SHARE) / 2
print(f"  Sunday-share completion drawn over U{SUNDAY_SHARE}, centre {sun_c_mid:.3f}")
for metric, ms in (("cases", ew44_cases_series), ("deaths", ew44_deaths_series)):
    lo = ms / (1 - SUNDAY_SHARE[0]); hi = ms / (1 - SUNDAY_SHARE[1]); ce = ms / (1 - sun_c_mid)
    print(f"    {metric:<7} Mon-Sat {ms}  -> completed week {ce:.0f}  (range {lo:.0f} - {hi:.0f})")

print(f"\n  R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ],  G centre {G_CENTRE} on {G_RANGE}")
print(f"  {'':<42}{'G=0.82':>10}{'G=0.98':>10}{'G=1.22':>10}")
imp = {}
for metric, ms in (("cases", ew44_cases_series), ("deaths", ew44_deaths_series)):
    r = PUB[metric]
    R_W = ms / (1 - sun_c_mid)
    row_coh, row_in, row_late, row_vlate = [], [], [], []
    for G in (G_RANGE[0], G_CENTRE, G_RANGE[1]):
        fac = (1 - r["u0"][9]) + sum(r[f"l{k}"][9] / G ** k for k in (1, 2, 3, 4)) + r["s4"][9] / G ** 5.5
        I_W = R_W / fac
        row_coh.append(I_W); row_in.append(I_W * (1 - r["u0"][9]))
        row_late.append(I_W * sum(r[f"l{k}"][9] for k in (1, 2, 3, 4)))
        row_vlate.append(I_W * r["s4"][9])
    imp[metric] = (row_coh, row_in, row_late, row_vlate)
    print(f"  {metric+': eventually-reported EW44 cohort':<42}" + "".join(f"{v:>10.0f}" for v in row_coh))
    print(f"  {'  - in EW44 own report':<42}" + "".join(f"{v:>10.0f}" for v in row_in))
    print(f"  {'  - arriving late, +1..+4':<42}" + "".join(f"{v:>10.0f}" for v in row_late))
    print(f"  {'  - arriving later than +4':<42}" + "".join(f"{v:>10.0f}" for v in row_vlate))
print(f"  {'implied cohort CFR':<42}" +
      "".join(f"{100*imp['deaths'][0][i]/imp['cases'][0][i]:>9.1f}%" for i in range(3)))
print(f"  Diagnostic: the series' crude cumulative CFR is {100*anchor_deaths/anchor_cases:.1f}% "
      f"({anchor_deaths}/{anchor_cases}); EW44's own report-date ratio is "
      f"{100*ew44_deaths_series/ew44_cases_series:.1f}% ({ew44_deaths_series}/{ew44_cases_series}),")
print(f"  down from EW43's 58.0% - consistent with reading (2) of the prior run, that part of EW43's")
print(f"  death increment was a collection queue clearing for deaths of EARLIER weeks.")

# --------------------------------------------------------------------------------------------
# 10. Scoring the 2026-10-27 forecast
# --------------------------------------------------------------------------------------------

rule("10. SCORING THE 2026-10-27 FORECAST (read from the repository; no prior_forecasts/ mount)")

prior = {}
with open(PRIOR_CSV, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        prior[(r["metric"], r["quantity"], r["horizon"])] = float(r["median"])
print(f"  published then: cases u0 {prior[('cases','unreported_this_week','0')]:.3f} / "
      f"s4 {prior[('cases','still_unreported_fraction','+4')]:.3f};  "
      f"deaths u0 {prior[('deaths','unreported_this_week','0')]:.3f} / "
      f"s4 {prior[('deaths','still_unreported_fraction','+4')]:.3f}")
print("""
  What IS scorable.  The series is a report-date cumulative, so occurrence-date backfill for EW43
  is invisible in it by construction: a late EW43 report lands inside a LATER reporting week's
  increment, never as a revision to EW43.  Scorable are (a) the Sunday-completion rule, (b) the
  growth interval, (c) each judgement call against the next week's evidence, (d) the diagnoses.

   1. COMPLETION RULE - exercised for the first time, and good.  It drew the Sunday share over
      U(0.12, 0.21) centre 0.165 and completed EW43 at 493 cases / 286 deaths.  Realised:
      508 / 285.  Deaths exact (+0.4%); cases 2.9% low, the Sunday share coming in at 18.9%.
      -> the centre rises to 0.18 and the band to U(0.14, 0.22): cases have now printed 19.0%,
         20.0% and 18.9% in three consecutive weeks.
   2. GROWTH INTERVAL - fixed.  The 2026-10-20 run missed on the high side; the 2026-10-27 run
      re-centred to 1.05 on [0.88, 1.30] and realised 0.988 (cases) / 0.904 (deaths): both inside,
      but both below centre.  -> centre 0.98 on [0.82, 1.22].
   3. m_cases NEAR-WASH (-0.8%, wide range) - the right call, and for a reason worth keeping: BOTH
      of its decisive signals turned out to be one-week phenomena.  Its biggest 'against' argument
      (the 972-alert Nord-Kivu carry-over, 232 uninvestigated suspects) cleared within days, and its
      biggest 'for' argument (three weeks of laboratory expansion) reversed.  -> hold the wash, keep
      the range wide, and do not let any single front-end indicator drive the median.
   4. THE LABORATORY DAMPING RULE cost it again, and is now FORMALISED.  The 2026-10-27 run raised
      the weight from 0.5 to 0.7 on a run of three same-direction readings; EW44 reversed within one
      week.  The rule becomes LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (run_length - 1)), which reproduces
      0.7 for a run of three and gives 0.5 here.  THIS IS THE METHODOLOGICAL CHANGE OF THIS RUN.
   5. m_cte REVERSAL (+4.0%) - half right, and unwound only slightly.  The record isolation census
      eased 3.9% and North Kivu's 97.9% suspect-bed peak is gone, so part of it was again a one-week
      spike.  But the symmetric lesson the prior run itself drew - do not unwind a capacity judgement
      on one week's easing - is respected: only -1.5%, and the DRIVER has changed from capacity to
      strike-driven non-reporting (Kasenyi silent, NK completeness 71%, Tshopo not in DHIS2).
   6. m_com LENGTHENING (+2.0%) - wrong-footed on its own ground, right on the tail.  Ituri burial
      completion recovered +4.9 pp.  But absolute stoppages opened elsewhere (Tshopo swabbed none of
      six bodies on 28 Oct and performed none of 11 alerts on 29 Oct; Bas-Uele none at all).  -> the
      median comes back -0.3% while s_com widens: this is a tail, not a median, phenomenon.
   7. w_com CUT TO 0.615 - undershot.  EW44 printed 62.5% on the like-for-like basis (EW42 58.3,
      EW43 60.0).  -> band raised to U(0.57, 0.69).
   8. q_cases INCREASE (to 0.102) - over-read.  The running-median bound collapsed from 0.112 to
      0.000, and the 29 Oct harmonisation moved DEATHS only; the national case chain closed exactly.
      -> cut to 0.090, held up only by the +3 Yakoma backfill and the durable blank cells.
   9. q_deaths HELD NEAR FLAT (0.127) - decisively vindicated, and then some.  A +314-death Ituri
      harmonisation was published on 30 Oct and retracted on 31 Oct: 6.2% of the national cumulative
      in one exercise, and still unsettled.  -> raised to 0.1375, and this is the week's real news.
  10. b_h UPPER BOUND of 94 days - the 'overdue counter' proved to be a good proxy for a real
      interval: the next harmonisation landed on 29 Oct, 99 days after 22 July.  -> re-anchored to
      U(56, 102), 102 being 22 Jul -> 1 Nov with the batch not yet settled.
  11. BLANK-CELL DIAGNOSIS holds and extends.  2026-10-07/08 are still blank after the mirror
      advanced 2026-10-21 -> 2026-10-29 (FOURTH week), and a NEW hole opened: 2026-10-30 deaths,
      where the pipeline declined the harmonised 5372.
  12. ECDC COHERENCE - the lag reopened.  Last week ECDC matched the in-repo anchor exactly; this
      week it carries DRC 'as of 29 October 2026 (from data up until 28 October)' = 10 274 / 4 992,
      which matches the in-repo 2026-10-28 row exactly but is three days behind the anchor, and it
      has not picked up the Ituri harmonisation at all.
""")
print(f"  Change versus 2026-10-27:")
for metric in ("cases", "deaths"):
    r = PUB[metric]
    print(f"    {metric:<7} u0 {prior[(metric,'unreported_this_week','0')]:.3f} -> {r['u0'][9]:.3f} "
          f"({r['u0'][9]-prior[(metric,'unreported_this_week','0')]:+.3f})      "
          f"s4 {prior[(metric,'still_unreported_fraction','+4')]:.3f} -> {r['s4'][9]:.3f} "
          f"({r['s4'][9]-prior[(metric,'still_unreported_fraction','+4')]:+.3f})")

# --------------------------------------------------------------------------------------------
# 11. Write the CSV and validate
# --------------------------------------------------------------------------------------------

rule("11. WRITE AND VALIDATE  " + OUT_CSV)

lines = [HEADER]
for metric in ("cases", "deaths"):
    r = PUB[metric]
    plan = [("unreported_this_week", "0", 0, "u0")]
    plan += [("late_report_fraction", f"+{k}", k, f"l{k}") for k in (1, 2, 3, 4)]
    plan += [("still_unreported_fraction", f"+{k}", k, f"s{k}") for k in (1, 2, 3, 4)]
    for quantity, horizon, k, key in plan:
        vals = [f"{v:.3f}" for v in r[key]]
        lines.append(",".join([
            FORECAST_DATE.isoformat(), anchor_date.isoformat(), current_week_ending.isoformat(),
            COUNTRY, metric, quantity, horizon, HORIZON_WEEK_ENDING[k].isoformat()] + vals))

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    fh.write("\r\n".join(lines) + "\r\n")

# re-read and validate from disk
raw_bytes = open(OUT_CSV, "rb").read()
text = raw_bytes.decode("utf-8")
assert raw_bytes.count(b"\r\n") == 19 and raw_bytes.endswith(b"\r\n")
with open(OUT_CSV, newline="", encoding="utf-8") as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    body = list(rdr)
assert ",".join(hdr) == HEADER, hdr
assert len(body) == 18, len(body)
with open(PRIOR_CSV, encoding="utf-8") as fh:
    assert fh.readline().strip() == HEADER
cols = HEADER.split(",")
qcols = cols[8:]
seen = {}
for row in body:
    rec = dict(zip(cols, row))
    assert rec["forecast_date"] == "2026-11-03"
    assert rec["anchor_date"] == "2026-10-31"
    assert rec["current_week_ending"] == "2026-11-01"
    assert rec["country"] == "DRC"
    assert rec["metric"] in ("cases", "deaths")
    assert rec["quantity"] in ("unreported_this_week", "late_report_fraction",
                              "still_unreported_fraction")
    k = 0 if rec["horizon"] == "0" else int(rec["horizon"][1:])
    assert rec["horizon_week_ending"] == HORIZON_WEEK_ENDING[k].isoformat()
    if rec["quantity"] == "unreported_this_week":
        assert rec["horizon"] == "0"
    else:
        assert rec["horizon"] in ("+1", "+2", "+3", "+4")
    vals = [float(rec[c]) for c in qcols]
    for c in qcols:
        assert len(rec[c].split(".")[1]) == 3, rec[c]
    assert all(0.0 <= v <= 1.0 for v in vals)
    assert all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)), rec
    seen[(rec["metric"], rec["quantity"], rec["horizon"])] = vals
assert len(seen) == 18

for metric in ("cases", "deaths"):
    u0 = seen[(metric, "unreported_this_week", "0")]
    ls = [seen[(metric, "late_report_fraction", f"+{k}")] for k in (1, 2, 3, 4)]
    ss = [seen[(metric, "still_unreported_fraction", f"+{k}")] for k in (1, 2, 3, 4)]
    # medians: identities to 3 dp
    assert abs(u0[9] - (sum(l[9] for l in ls) + ss[3][9])) < 1e-9, metric
    for k in range(4):
        assert abs(ss[k][9] - (u0[9] - sum(l[9] for l in ls[:k + 1]))) < 1e-9, (metric, k)
    # at EVERY quantile level: still_unreported non-increasing in k and <= u0
    for i in range(len(qcols)):
        prev = u0[i]
        for k in range(4):
            assert ss[k][i] <= prev + 1e-12, (metric, i, k)
            prev = ss[k][i]
print("  all self-checks passed:")
for s in ["18 data rows; header byte-identical to the 2026-10-27 file; 19 CRLF-terminated lines",
          "every fraction in [0,1], written to exactly 3 decimal places",
          "lo90 <= lo80 <= ... <= median <= ... <= hi90 on all 18 rows",
          "still_unreported non-increasing in k and <= unreported_this_week at EVERY quantile level",
          "u0 = sum(l_k) + s4 and s_k = u0 - sum(l_j) exactly on every sample path, to 3 dp on the "
          "published medians",
          "horizon_week_ending = current_week_ending + 7k on every row",
          "anchor_date / current_week_ending DERIVED from the series and the calendar",
          "file re-read from disk and re-validated"]:
    print("    - " + s)

print(f"\n  wrote {OUT_CSV}  ({len(raw_bytes)} bytes)")
print(f"  HEADLINE  cases  unreported_this_week {seen[('cases','unreported_this_week','0')][9]:.3f} "
      f"(90% PI {seen[('cases','unreported_this_week','0')][0]:.3f} - "
      f"{seen[('cases','unreported_this_week','0')][18]:.3f})")
print(f"            deaths unreported_this_week {seen[('deaths','unreported_this_week','0')][9]:.3f} "
      f"(90% PI {seen[('deaths','unreported_this_week','0')][0]:.3f} - "
      f"{seen[('deaths','unreported_this_week','0')][18]:.3f})")
