#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date        2026-12-22   (Tuesday)
information cutoff   2026-12-22   (shared issue time, pipeline runtime contract)
anchor_date          2026-12-18   (Friday; last dated row of the DRC daily series carrying a
                                   cumulative confirmed case or death value -- the 2026-12-19 row
                                   exists but carries only recoveries and the isolation census)
current_week_ending  2026-12-20   (Sunday; epi week 51, Mon 14 Dec - Sun 20 Dec 2026)
country              DRC

SCOPE.  Reporting DELAY only.  The denominator is the cohort of epi-week-51 cases (by symptom
onset) and deaths (by date of death) that will EVENTUALLY be reported as confirmed.  Cases and
deaths that are never reported at all are EXCLUDED (separate underreporting task).

The script produces EVERY value written to
    forecasts/future_underreporting/2026-12-22_full.csv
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
OUTCSV = os.path.join(OUTDIR, "2026-12-22_full.csv")
PRIORCSV = os.path.join(OUTDIR, "2026-12-15_full.csv")

SEED = 20261222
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

FORECAST_DATE = D("2026-12-22")
dated = sorted(set(cases) | set(deaths))
ANCHOR = max(d for d in dated if d <= FORECAST_DATE)
assert ANCHOR == D("2026-12-18"), ANCHOR
assert cases[ANCHOR] == 13_566 and deaths[ANCHOR] == 6_800, (cases[ANCHOR], deaths[ANCHOR])
assert D("2026-12-19") not in cases and D("2026-12-19") not in deaths
assert iso[D("2026-12-19")] == 909            # the 19 Dec row exists, but with no cumulative counts

CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)   # latest Sunday
assert CWE == D("2026-12-20") and CWE.weekday() == 6, CWE
COHORT = [CWE - dt.timedelta(days=6 - i) for i in range(7)]                  # Mon 14 .. Sun 20 Dec
assert COHORT[0] == D("2026-12-14") and COHORT[-1] == CWE
HORIZ = [CWE + dt.timedelta(days=7 * k) for k in range(5)]
assert [h.isoformat() for h in HORIZ[1:]] == \
       ["2026-12-27", "2027-01-03", "2027-01-10", "2027-01-17"], HORIZ

print(f"  series file                 {os.path.relpath(SERIES, REPO)}")
print(f"  dated rows                  {len(rows)}  ({rows[0]['date']} -> {rows[-1]['date']})")
print(f"  forecast_date               {FORECAST_DATE}")
print(f"  anchor_date (derived)       {ANCHOR}  ({ANCHOR.strftime('%A')})")
print(f"  anchor                      {cases[ANCHOR]:,} confirmed cases / {deaths[ANCHOR]:,} confirmed deaths")
print(f"  current_week_ending (calc)  {CWE}  ({CWE.strftime('%A')}) = epi week 51")
print(f"  cohort days                 {COHORT[0]} .. {COHORT[-1]}")
print(f"  horizon week endings        {', '.join(h.isoformat() for h in HORIZ[1:])}")
print(f"  cohort days WITH a cumulative series value   "
      f"{sum(1 for d in COHORT if d in cases)} of 7  (Mon 14 - Fri 18 Dec)")
print( "  cohort days WITH an INSP narrative day line  6 of 7  (Mon 14 - Sat 19 Dec, SitReps 214-219)")
print( "  -> the cohort week is right-truncated in the DATA on TWO levels this run: Sunday 20 Dec is")
print( "     not published at all, and Saturday 19 Dec is published only in the narrative (SitRep")
print( "     N 219: 71 new cases / 43 new deaths, cumulative 13 637 / 6 843) and NOT in the series")
print( "     file, whose 19 Dec row carries only recoveries (3 849) and the isolation census (909).")
print( "     The published fractions use NO completion rule; only the implied counts of section 10 do.")

hole_days = [D("2026-11-02")]
blank_days = [D("2026-10-07"), D("2026-10-08"), D("2026-12-19")]
print("\n  pipeline holes, full inventory:")
for d in hole_days:
    print(f"    {d}  no row at all                  -> consecutive weeks absent: 7")
for d in blank_days:
    tag = "NEW this run (inside the cohort week)" if d == D("2026-12-19") else "consecutive weeks blank: 11"
    print(f"    {d}  row present, both cumulative metrics blank -> {tag}")
assert all(d not in cases and d not in deaths for d in hole_days + blank_days)
for d in COHORT[:-2]:
    assert d in cases and d in deaths, d
print("    all five series-published cohort days (14-18 Dec) carry BOTH metrics with no blank cell")

# ----------------------------------------------------------------------------------------------
# 1.  NO-REVISION ASSERTION
# ----------------------------------------------------------------------------------------------
rule("1.  THE SERIES NEVER REVISES -- asserted against every value the 2026-12-15 run quoted")
NOREV = {"2026-10-30": (10_414, 5_058), "2026-10-31": (10_467, 5_103),
         "2026-11-07": (10_920, 5_323), "2026-11-14": (11_376, 5_568),
         "2026-11-20": (11_762, 5_775), "2026-11-22": (11_886, 5_832),
         "2026-11-29": (12_366, 6_082), "2026-12-05": (12_758, 6_332),
         "2026-12-06": (12_840, 6_384), "2026-12-12": (13_210, 6_598)}
for k, (c, dd) in NOREV.items():
    assert cases[D(k)] == c and deaths[D(k)] == dd, k
    print(f"    {k}  {c:,} / {dd:,}   unchanged")
print("  Every value the previous run quoted -- INCLUDING ITS OWN ANCHOR (2026-12-12 = 13 210 /")
print("  6 598) -- is unchanged in this vintage.  No case or death value has ever been revised in")
print("  place in this file; the only change ever observed in its history was a blank cell being")
print("  filled (2026-10-30's death cell, between the 2026-11-03 and 2026-11-10 vintages).")
print("  => backfill can only ever appear as an ADDITION to a LATER reporting week, never as a")
print("     correction to the week it belongs to, so occurrence-date backfill is invisible in this")
print("     series by construction and the published fractions remain unscorable (section 8).")

# ----------------------------------------------------------------------------------------------
# 2.  WEEKLY INCREMENTS AND THE METRIC-LEVEL DYNAMICAL-BIAS TERM
# ----------------------------------------------------------------------------------------------
rule("2.  REPORT-DATE WEEKLY INCREMENTS AND THE DYNAMICAL-BIAS TERM")


def week_inc(end, series):
    return series[end] - series[end - dt.timedelta(days=7)]


for wk in ["2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29", "2026-12-06", "2026-12-13"]:
    e = D(wk)
    print(f"    full week ending {wk}   dcases {week_inc(e, cases):4d}   ddeaths {week_inc(e, deaths):4d}")
EW50_FULL_C = week_inc(D("2026-12-13"), cases)
EW50_FULL_D = week_inc(D("2026-12-13"), deaths)
assert (EW50_FULL_C, EW50_FULL_D) == (438, 251)

# ---- the narrative day table of the cohort week (SitReps N 214-219, spread_summary 0/8) --------
#      date          N    cases deaths comm  cte  Ituri  NK   HU   NKdeath NKcomm NKcte
DAYS = [
    ("2026-12-14", 214, 68, 43, 26, 17, 27, 38, 3, 23, 14, 9),
    ("2026-12-15", 215, 46, 32, 19, 13, 15, 30, 1, 17,  8, 9),
    ("2026-12-16", 216, 53, 31, 20, 11, 17, 36, 0, 24, 13, 11),
    ("2026-12-17", 217, 48, 26, 14, 12, 15, 33, 0, 19,  9, 10),
    ("2026-12-18", 218, 73, 33, 22, 11, 19, 53, 1, 25, 18, 7),
    ("2026-12-19", 219, 71, 43, 28, 15, 25, 46, 0, 32, 19, 13),
]
EW51_MS_C = sum(r[2] for r in DAYS)
EW51_MS_D = sum(r[3] for r in DAYS)
EW50_MS_C, EW50_MS_D = 370, 214          # 2026-12-15 run, SitReps N 207-212, Mon-Sat of EW50
assert (EW51_MS_C, EW51_MS_D) == (359, 208)
print(f"\n    EW50 Mon-Sat  {EW50_MS_C} cases / {EW50_MS_D} deaths   (full EW50 now observed: "
      f"{EW50_FULL_C} / {EW50_FULL_D})")
print(f"    EW51 Mon-Sat  {EW51_MS_C} cases / {EW51_MS_D} deaths   (Sun 20 Dec not published; the")
print( "                  19 Dec day line comes from SitRep N 219 via spread_summary 0, and is")
print(f"                  consistent with the series to the unit: 13 566 + 71 = 13 637 and")
print( "                  6 800 + 43 = 6 843, the cumulative pair SitRep N 219 itself publishes.")
G_C = EW51_MS_C / EW50_MS_C
G_D = EW51_MS_D / EW50_MS_D
print(f"    LIKE-FOR-LIKE Mon-Sat ratio   cases {G_C:.4f} ({100*(G_C-1):+.2f} %)"
      f"   deaths {G_D:.4f} ({100*(G_D-1):+.2f} %)")
# series-only cross-check (Mon-Fri), which needs no narrative input at all
MF51_C = cases[D("2026-12-18")] - cases[D("2026-12-13")]
MF51_D = deaths[D("2026-12-18")] - deaths[D("2026-12-13")]
MF50_C = cases[D("2026-12-11")] - cases[D("2026-12-06")]
MF50_D = deaths[D("2026-12-11")] - deaths[D("2026-12-06")]
print(f"    SERIES-ONLY cross-check, Mon-Fri   cases {MF51_C}/{MF50_C} = {MF51_C/MF50_C:.4f}"
      f"   deaths {MF51_D}/{MF50_D} = {MF51_D/MF50_D:.4f}")
print( "    The Mon-Fri window is far more negative than the Mon-Sat window because 18-19 Dec are")
print( "    the two largest days of the week (73 and 71 cases).  The Mon-Sat pairing is used, as in")
print( "    every previous run; the Mon-Fri pair is carried in the sensitivity grid.")

DYNBIAS_PER_PCT = 0.104          # % of delay lengthening per 1 % weekly RISE (Charniga et al. 2024)
DYNBIAS_CAP = 1.20               # %


def dynbias(pct):
    return max(-DYNBIAS_CAP, min(DYNBIAS_CAP, DYNBIAS_PER_PCT * pct))


ADJ_CASES_DYNBIAS = dynbias(100 * (G_C - 1))
print(f"    ADJ_CASES_DYNBIAS = {DYNBIAS_PER_PCT} x {100*(G_C-1):.2f} = {ADJ_CASES_DYNBIAS:+.3f} %")

# ----------------------------------------------------------------------------------------------
# 3.  THE RECONCILIATION AXES
# ----------------------------------------------------------------------------------------------
rule("3.  NARRATIVE DAY TABLE AND THE RECONCILIATION AXES (SitReps N 214-219)")
print("   day         N    cases deaths  comm  cte   Ituri   NK   HU    NKdth NKcom NKcte")
ax1 = ax3c = ax3d = ax4 = ax5 = 0
n3 = 0
for (ds, n, c, dd, com, cte, it, nk, hu, nkd, nkc, nkt) in DAYS:
    print(f"   {ds}  {n}   {c:4d}  {dd:4d}   {com:4d} {cte:4d}   {it:5d} {nk:4d} {hu:3d}"
          f"    {nkd:4d} {nkc:4d} {nkt:4d}")
    ax1 += (com + cte == dd)
    ax4 += (it + nk + hu == c)
    ax5 += (nkc + nkt == nkd)
    if D(ds) in cases:
        n3 += 1
        ax3c += (cases[D(ds)] - cases[D(ds) - dt.timedelta(days=1)] == c)
        ax3d += (deaths[D(ds)] - deaths[D(ds) - dt.timedelta(days=1)] == dd)
print(f"\n   axis 1  community + intra-CTE = the day's confirmed deaths        {ax1} of 6")
print(f"   axis 3  series increment       = narrative new count       cases {ax3c} of {n3},"
      f" deaths {ax3d} of {n3}  (19 Dec has no series value)")
print(f"   axis 4  provincial counts sum  = the day's national cases         {ax4} of 6")
print(f"   axis 5  North Kivu community + intra-CTE = its own deaths         {ax5} of 6")
assert ax1 == 6 and ax3c == n3 == 5 and ax3d == 5 and ax4 == 6 and ax5 == 6
print("   ALL FIVE AXES CLOSE EXACTLY on every day that carries the needed counts.")

# axis 2: the Ituri specimen-origin route (npi 5 lab lines against spread 1 confirmations)
#          date, new-sample positives, death/post-mortem positives, Ituri confirmations
ITURI_ORIGIN = [("2026-12-14", 16, 11, 27),
                ("2026-12-15", 5, 10, 15),
                ("2026-12-19", 16, 9, 25)]
print("\n   axis 2  ITURI SPECIMEN-ORIGIN ROUTE (the w_od measurement) -- counts, three days:")
for ds, newp, pmp, conf in ITURI_ORIGIN:
    ok = (newp + pmp == conf)
    print(f"      {ds}  new-sample positives {newp:3d} + post-mortem/death positives {pmp:3d}"
          f" = {newp+pmp:3d}  vs {conf:3d} Ituri confirmations  [{'OK' if ok else 'FAIL'}]")
    assert ok, ds
print("      -> EXACT on all three days that carry counts (14, 15 and 19 Dec), for a second week.")
print("         Repeat / re-sampling positives are NOT new confirmations on any of the three days,")
print("         so the identity 'confirmed case = new-sample positive OR post-mortem positive'")
print("         holds, and the national post-mortem share can be read off the day table.")
print("      -> CAVEAT: on 19 Dec INSP labels Ituri's third sample class 'virological follow-up'")
print("         rather than 'deaths'; the identity still closes on the counts, but that day's")
print("         label is not the same, and the ratio rows of section 5.6 exclude it.")
print("      -> North Kivu again does NOT reconcile the same way (14 Dec 25 new-sample positives +")
print("         14 death positives = 39 against 38 confirmed; 15 Dec 19 + 8 = 27 against 30), so")
print("         its confirmation lag is bounded, not measured; charged to ADJ_CASES_PROVREPORT.")

COM_51 = sum(r[4] for r in DAYS)
CTE_51 = sum(r[5] for r in DAYS)
COM_50, CTE_50 = 121, 93                 # 2026-12-15 run, Mon-Sat of EW50
COM_49, CTE_49 = 158, 92                 # 2026-12-15 run, Mon-Sat of EW49
assert COM_51 + CTE_51 == EW51_MS_D and COM_50 + CTE_50 == EW50_MS_D
NK_D_51 = sum(r[9] for r in DAYS)
NK_DEATH_SHARE = NK_D_51 / EW51_MS_D
NK_C_SHARE = sum(r[7] for r in DAYS) / EW51_MS_C
print(f"\n   North Kivu carries {NK_D_51}/{EW51_MS_D} = {100*NK_DEATH_SHARE:.1f} % of the week's confirmed"
      f" deaths and {100*NK_C_SHARE:.1f} % of its cases")

# ---- the channel decomposition: last week's THROTTLE, this week's CATCH-UP --------------------
rule("3b.  THE DEATH CHANNELS REVERSE: last week's throttled channel is the one that REBOUNDED")
G_COM = COM_51 / COM_50
G_CTE = CTE_51 / CTE_50
print(f"   Mon-Sat community deaths {COM_50} -> {COM_51}   ({100*(G_COM-1):+.2f} %)")
print(f"   Mon-Sat intra-CTE deaths {CTE_50} -> {CTE_51}   ({100*(G_CTE-1):+.2f} %)")
print(f"   Mon-Sat confirmed deaths {EW50_MS_D} -> {EW51_MS_D}   ({100*(G_D-1):+.2f} %)")
print(f"   Mon-Sat confirmed cases  {EW50_MS_C} -> {EW51_MS_C}   ({100*(G_C-1):+.2f} %)")
THROTTLE_ATTRIB_DAMP = 0.55      # unchanged rule; the indicator itself is negative this week
SUPPRESSION = 1.0 - (G_COM / G_C)
print(f"\n   raw suppression  = 1 - (community ratio / case ratio) = 1 - {G_COM:.4f}/{G_C:.4f} "
      f"= {100*SUPPRESSION:.2f} %  -- NEGATIVE")
THROTTLE_PER_PCT = 0.040
ADJ_COM_THROTTLE = THROTTLE_PER_PCT * 100 * max(0.0, SUPPRESSION) * THROTTLE_ATTRIB_DAMP
print(f"   ADJ_COM_THROTTLE = {THROTTLE_PER_PCT} x max(0, {100*SUPPRESSION:.2f}) x "
      f"{THROTTLE_ATTRIB_DAMP} = {ADJ_COM_THROTTLE:+.3f} %   (the channel is not throttled this week)")
print( "\n   WHAT THE SIGN FLIP MEANS.  The 2026-12-15 run read EW50's -23.4 % fall in reported")
print( "   community deaths as a THROTTLE (a pipeline failure) rather than a true decline, and")
print( "   corrected the count 121 -> 135.0.  That reading makes a falsifiable prediction: the")
print( "   suppressed deaths must come back.  Test, on the case ratio as the trend:")
print(f"      no-throttle reading predicts EW51 community = {COM_50} x {G_C:.4f} = {COM_50*G_C:.1f}")
print(f"      throttle reading     predicts EW51 community = 135.0 x {G_C:.4f} = {135.0*G_C:.1f}")
print(f"      OBSERVED                                     = {COM_51}")
print(f"      errors: no-throttle {100*(COM_50*G_C/COM_51-1):+.1f} %,  throttle "
      f"{100*(135.0*G_C/COM_51-1):+.1f} %   -> the throttle reading is vindicated")
print( "   And it rebounded while the North Kivu burial-alert queue reached the HIGHEST level of")
print( "   the run series (section 5.7): the channel was clearing EW50's backlog, not EW51's.")

# ---- the dynamical-bias rule for the two death channels (NEW, named) --------------------------
DYNBIAS_CHANNEL_CLEAN = {"community": False, "cte": False}
print("\n   RULE (new this run, applied symmetrically): a death channel's dynamical-bias term is")
print("   read off the CHANNEL's own report-date ratio only when that channel's throughput")
print("   indicators are stable within the week.  When a channel is documented as disrupted OR as")
print("   catching up, its own ratio is delay-driven, and the METRIC-level ratio is used instead.")
print("     community: catching up (rebound +6.6 % against a record queue)            -> metric")
print("     intra-CTE: disrupted (provider strike 14-17 Dec, Beni 'ville morte' 16 Dec,")
print("                escapes and refusals of transfer, 7 unanswered ambulance calls) -> metric")
ADJ_COM_DYNBIAS = dynbias(100 * (G_D - 1))
ADJ_CTE_DYNBIAS = dynbias(100 * (G_D - 1))
print(f"   ADJ_COM_DYNBIAS = ADJ_CTE_DYNBIAS = {DYNBIAS_PER_PCT} x {100*(G_D-1):.2f} "
      f"= {ADJ_COM_DYNBIAS:+.3f} %   (both alternatives are in the sensitivity grid)")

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


LEAD_C = [cases[D(x)] - cases[D(x) - dt.timedelta(days=1)] for x in
          ["2026-12-11", "2026-12-12", "2026-12-13"]]
LEAD_D = [deaths[D(x)] - deaths[D(x) - dt.timedelta(days=1)] for x in
          ["2026-12-11", "2026-12-12", "2026-12-13"]]
exc_c, bound_c = batch_bound(LEAD_C, [r[2] for r in DAYS])
exc_d, bound_d = batch_bound(LEAD_D, [r[3] for r in DAYS])
print(f"   cases  daily {[r[2] for r in DAYS]}   lead-in {LEAD_C}   excesses {exc_c}"
      f"   bound {sum(exc_c)}/{EW51_MS_C} = {bound_c:.3f}   (EW50 0.035, EW49 0.099, EW48 0.088)")
print(f"   deaths daily {[r[3] for r in DAYS]}   lead-in {LEAD_D}   excesses {exc_d}"
      f"   bound {sum(exc_d)}/{EW51_MS_D} = {bound_d:.3f}   (EW50 0.168, EW49 0.136, EW48 0.112)")
print( "   The CASE bound is the HIGHEST of the run series, and its excess is concentrated on")
print( "   18-19 Dec (73 and 71 against a running median near 50) -- the two days AFTER the North")
print( "   Kivu provider strike was lifted on the evening of 17 December.  That is a strike-and-")
print( "   release catch-up at a 2-3 day scale, NOT the months-long harmonisation batch the q")
print( "   channel models, so q_cases is raised only modestly (section 7.1).")

# ----------------------------------------------------------------------------------------------
# 5.  PIPELINE EVIDENCE, WITH ARITHMETIC
# ----------------------------------------------------------------------------------------------
rule("5.  PIPELINE EVIDENCE, WITH ARITHMETIC")

# ---- 5.1 laboratory throughput ---------------------------------------------------------------
#        day            NK          Ituri       HautUele  Tshopo    BasUele   NordUbangi
LAB51 = [("2026-12-14", (260, 229), (245, 245), (24, 24), (0, 0),  (0, 0),   (0, 0)),
         ("2026-12-15", (274, 273), (203, 160), (17, 17), (0, 0),  (1, 1),   (4, 4)),
         ("2026-12-16", (384, 376), (228, 228), (27, 27), (0, 0),  (2, 2),   (0, 0)),
         ("2026-12-17", (275, 272), (244, 244), (19, 19), (8, 8),  (59, 24), (1, 1)),
         ("2026-12-18", (462, 435), (266, 266), (25, 25), (0, 0),  (21, 21), (3, 3)),
         ("2026-12-19", (311, 292), (231, 231), (62, 62), (10, 10), (2, 2),  (4, 4))]
REC51 = sum(sum(p[0] for p in row[1:]) for row in LAB51)
AN51 = sum(sum(p[1] for p in row[1:]) for row in LAB51)
print("   provincial laboratory lines (npi 5, ctx 29), received / analysed:")
for row in LAB51:
    r = sum(p[0] for p in row[1:]); a = sum(p[1] for p in row[1:])
    print(f"      {row[0]}   received {r:5d}   analysed {a:5d}   pending {r-a:4d}")
print(f"      WEEK        received {REC51:5d}   analysed {AN51:5d}   pending {REC51-AN51:4d}")
REC50, AN50 = 3_256, 3_164            # 2026-12-15 run, same construction
print(f"      EW50 Mon-Sat (same construction)  received {REC50}   analysed {AN50}")
print( "      NAMED CONTRADICTION: on 17 Dec INSP states 275 samples RECEIVED and 277 ANALYSED in")
print( "      North Kivu with three still under analysis.  The analysed figure is taken as 275-3 =")
print( "      272 (the conservative reading) and the contradiction is charged to PROVREPORT.")
tpc50r, tpc51r = REC50 / EW50_MS_C, REC51 / EW51_MS_C
print(f"\n   tests per confirmed case, RECEIVED : EW50 {tpc50r:.3f} -> EW51 {tpc51r:.3f}  "
      f"({100*(tpc51r/tpc50r-1):+.2f} %)")
LAB_DELTA = 100 * (tpc51r / tpc50r - 1)
LAB_TPC_CAP = 8.0
LAB_WEIGHT = 0.70         # HELD: no rule exists for a third step of the direction run
LAB_FLIPFLOP_DAMP = 1.00  # no direction reversal (expansion, expansion, expansion)
LAB_COEF = -0.392
LAB_CAPPED = max(-LAB_TPC_CAP, min(LAB_TPC_CAP, LAB_DELTA))
ADJ_CASES_LAB = LAB_COEF * LAB_CAPPED * LAB_WEIGHT * LAB_FLIPFLOP_DAMP
print(f"   ADJ_CASES_LAB = {LAB_COEF} x {LAB_CAPPED:+.3f} (capped from {LAB_DELTA:+.2f}) x "
      f"{LAB_WEIGHT} x {LAB_FLIPFLOP_DAMP} = {ADJ_CASES_LAB:+.3f} %")
print( "   THE CAP BINDS FOR THE FIRST TIME IN THE RUN SERIES, and this is the largest single")
print( "   channel of the week.  The rule is NOT changed to soften it (that would be fitting the")
print( "   rule to the answer); instead the channel is removed outright in the sensitivity grid.")

PEND_PCT = 100.0 * (REC51 - AN51) / REC51
PENDING_PER_PP = 0.1034            # calibrated on the 2026-12-01 run: +0.90 % at 8.70 %
ADJ_CASES_PENDING = PENDING_PER_PP * PEND_PCT
print(f"\n   pending share  EW48 8.70 % -> EW49 6.09 % -> EW50 2.83 % -> EW51 {PEND_PCT:.2f} %")
print(f"   ADJ_CASES_PENDING = {PENDING_PER_PP} x {PEND_PCT:.2f} = {ADJ_CASES_PENDING:+.3f} %")
print( "   The pool REFILLED: the formula that was vindicated last week by a clearing pool now")
print( "   charges more, with no hand intervention.  Largest single pending day: North Kivu's 31 of")
print( "   260 on 14 Dec and 27 of 462 on 18 Dec; Ituri carried 43 of 203 in progress on 15 Dec.")

# ---- 5.2 contact follow-up and its base ------------------------------------------------------
CFU50 = [81.2, 81.6, 83.8, 80.0, 82.8, 82.0]
CFU51 = [74.4, 74.4, 74.4, 73.5, 77.8, 78.9]
dCFU = sum(CFU51) / 6 - sum(CFU50) / 6
BASE50 = [31_581, 30_215, 30_309, 30_877, 31_420, 31_353]
BASE51 = [28_842, 31_873, 30_910, 25_055, 26_575, 25_986]
dBASE_IN = 100 * (BASE51[-1] / BASE51[0] - 1)
SWING = max(abs(100 * (BASE51[i + 1] / BASE51[i] - 1)) for i in range(5))
SWING50 = max(abs(100 * (BASE50[i + 1] / BASE50[i] - 1)) for i in range(5))
CFU_DAMP = 0.70
CFU_BASE_ARTEFACT_TRIGGER = 15.0        # on the within-week first->last change (existing rule)
CFU_BASE_SWING_TRIGGER = 15.0           # NEW: on the largest day-to-day change
CFU_BASE_ARTEFACT_DAMP = 0.50 if (abs(dBASE_IN) > CFU_BASE_ARTEFACT_TRIGGER or
                                  SWING > CFU_BASE_SWING_TRIGGER) else 1.00
ADJ_CASES_CFU = -0.40 * dCFU * CFU_DAMP * CFU_BASE_ARTEFACT_DAMP
print(f"\n   contact follow-up, Mon-Sat means   EW50 {sum(CFU50)/6:.2f} % -> EW51 {sum(CFU51)/6:.2f} %"
      f"  ({dCFU:+.2f} pp)   -- the largest fall of the run series")
print(f"   register within the week {BASE51[0]:,} -> {BASE51[-1]:,}  ({dBASE_IN:+.2f} %), largest")
print(f"   day-to-day swing {SWING:.1f} % (17 Dec, Ituri's listed contacts 8 872 -> 4 027).")
print(f"   NEW RULE CFU_BASE_SWING_TRIGGER = {CFU_BASE_SWING_TRIGGER} % on the largest daily swing")
print(f"   -> CFU_BASE_ARTEFACT_DAMP = {CFU_BASE_ARTEFACT_DAMP:.2f}.  The rule is NOT retro-fitted:")
print(f"   EW50's largest daily swing was {SWING50:.1f} %, so it would have left EW50 undamped.")
print(f"   ADJ_CASES_CFU = -0.40 x {dCFU:.2f} x {CFU_DAMP} x {CFU_BASE_ARTEFACT_DAMP} "
      f"= {ADJ_CASES_CFU:+.3f} %")
print( "   Substance: North Kivu fell 78.5 % (12 Dec) -> 70.2 -> 66.0 -> 65.6 -> 67.6 -> 72.9 ->")
print( "   75.7 %, concentrating 84 % of the country's unseen contacts at its trough, with Beni at")
print( "   32 % on 17 Dec and 2 293 contacts lost to follow-up for more than 72 hours, in a")
print( "   documented strike of the response providers lifted only on the evening of 17 December.")

UNWIND_FLOOR = 0.75


def unwind(prior, target, label):
    """A reversal of a previously cited condition is taken at UNWIND_FLOOR in its first week."""
    v = prior - UNWIND_FLOOR * (prior - target) if target < prior else target
    print(f"   {label:28s} {prior:+.3f} -> target {target:+.3f}  at UNWIND_FLOOR -> {v:+.3f} %")
    return v


print("\n   partial unwinds (UNWIND_FLOOR = 0.75):")
ADJ_CASES_LABSECURITY = unwind(0.022, 0.000, "ADJ_CASES_LABSECURITY")
# contact base: RE-ESCALATED, not unwound -- the instability returned inside the cohort week
ADJ_CASES_CONTACTBASE = +0.350
print(f"   {'ADJ_CASES_CONTACTBASE':28s} +0.163 -> RE-ESCALATED to {ADJ_CASES_CONTACTBASE:+.3f} % "
      f"(swing {SWING:.1f} %, Ituri dropping Bunia and Rwampara from its own denominator)")

# ---- 5.3 the front-end cascade ---------------------------------------------------------------
#         day            alerts verified validated investigated transferred  death-alerts
CASC51 = [("2026-12-14", 4724, 4724, 473, 358, 242, 118),
          ("2026-12-15", 5793, 5793, 556, 434, 284, 160),
          ("2026-12-16", 4531, 4531, 492, 478, 277, 166),
          ("2026-12-17", 5533, 5533, 459, 379, 261, 134),
          ("2026-12-18", 5361, 5361, 542, 436, 299, 145),
          ("2026-12-19", 5172, 5172, 447, 356, 252, 126)]
ALERT50 = [4400, 5944, 4955, 4593, 4849, 4787]
VALID50, INVEST50, TRANS50 = 3027, 2692, 1624
DALERT50 = [138, 179, 180, 143, 198, 205]
A51 = sum(r[1] for r in CASC51)
dALERT = 100 * (A51 / sum(ALERT50) - 1)
ALERTVOL_PER_PCT = 0.250 / 22.3        # calibrated on the 2026-12-08 run: -0.250 % at +22.3 %
ADJ_CASES_ALERTVOL = -ALERTVOL_PER_PCT * dALERT
print(f"\n   national alert volume   EW50 mean {sum(ALERT50)/6:.0f} -> EW51 mean {A51/6:.0f}"
      f"  ({dALERT:+.2f} %); verification 100 % on ALL SIX days (EW50: 98.5 % on 8 Dec)")
print(f"   ADJ_CASES_ALERTVOL = -{ALERTVOL_PER_PCT:.5f} x {dALERT:+.2f} = {ADJ_CASES_ALERTVOL:+.3f} %")

VAL51 = sum(r[3] for r in CASC51)
INV51 = sum(r[4] for r in CASC51)
TR51 = sum(r[5] for r in CASC51)
inv_rate51 = INV51 / VAL51
inv_rate50 = INVEST50 / VALID50
INVEST_PER_PP = 0.045
ADJ_CASES_INVESTGAP = INVEST_PER_PP * 100 * (1.0 - inv_rate51)
print(f"\n   validated alerts INVESTIGATED  EW49 100.0 % -> EW50 {100*inv_rate50:.1f} % -> "
      f"EW51 {100*inv_rate51:.1f} %   (daily 75.7 / 78.1 / 97.2 / 82.6 / 80.4 / 79.6)")
print(f"   ADJ_CASES_INVESTGAP = {INVEST_PER_PP} x {100*(1-inv_rate51):.2f} pp shortfall from complete"
      f" investigation = {ADJ_CASES_INVESTGAP:+.3f} %")
print( "   (The absolute-shortfall form reproduces the 2026-12-15 value exactly at its own input:")
print(f"    {INVEST_PER_PP} x {100*(1-inv_rate50):.2f} = {INVEST_PER_PP*100*(1-inv_rate50):+.3f} %"
      " against the +0.498 % published then, so no recalibration is involved.)")

tr_rate51 = TR51 / VAL51
tr_rate50 = TRANS50 / VALID50
dTR = 100 * (tr_rate51 - tr_rate50)
TRANSFER_DAMP = 1.00     # RELEASED: no internally inconsistent cascade day this week
ADJ_CASES_TRANSFER = -0.16 * dTR * TRANSFER_DAMP
print(f"\n   transferred / validated   EW50 {100*tr_rate50:.2f} % -> EW51 {100*tr_rate51:.2f} % "
      f"({dTR:+.2f} pp);  transferred / INVESTIGATED {100*TRANS50/INVEST50:.1f} % -> "
      f"{100*TR51/INV51:.1f} %")
print(f"   ADJ_CASES_TRANSFER = -0.16 x {dTR:.2f} x {TRANSFER_DAMP} = {ADJ_CASES_TRANSFER:+.3f} %")

# ---- 5.4 rings and household decontamination -------------------------------------------------
RING_IT51 = [(18, 22), (11, 18), (13, 17), (18, 24), (14, 14), (19, 24)]
RING_IT50 = [(24, 30), (10, 10), (19, 23), (20, 23), (17, 23), (15, 18)]
r_it51 = sum(a for a, b in RING_IT51) / sum(b for a, b in RING_IT51)
r_it50 = sum(a for a, b in RING_IT50) / sum(b for a, b in RING_IT50)
dRING = 100 * (r_it51 - r_it50)
RING_DAMP = 0.70
ADJ_CASES_RING = -0.10 * dRING * RING_DAMP
RING_NK51 = [(15, 44), (7, 63), (21, 29), (37, 45), (37, 49)]     # 15 Dec not published
HH_NK51 = [(7, 38), (9, 66), (9, 26), (18, 54), (21, 49)]
RING_NK50 = [(35, 49), (22, 36), (37, 49), (31, 43), (31, 36), (30, 52)]
HH_NK50 = [(16, 48), (19, 34), (24, 49), (24, 44), (26, 40), (5, 31)]
f = lambda L: 100 * sum(a for a, b in L) / sum(b for a, b in L)
dNKRING = f(RING_NK51) - f(RING_NK50)
dNKHH = f(HH_NK51) - f(HH_NK50)
NKRING_DAMP = 0.33
ADJ_CASES_NKRING = -0.10 * (0.5 * (dNKRING + dNKHH)) * NKRING_DAMP
print(f"\n   Ituri ring opening   {100*r_it50:.1f} % -> {100*r_it51:.1f} % ({dRING:+.1f} pp)"
      f"   ADJ_CASES_RING = {ADJ_CASES_RING:+.3f} %")
print(f"   North Kivu rings     {f(RING_NK50):.1f} % -> {f(RING_NK51):.1f} % ({dNKRING:+.1f} pp);"
      f"  households {f(HH_NK50):.1f} % -> {f(HH_NK51):.1f} % ({dNKHH:+.1f} pp)")
print(f"   ADJ_CASES_NKRING = -0.10 x {0.5*(dNKRING+dNKHH):.2f} x {NKRING_DAMP} "
      f"= {ADJ_CASES_NKRING:+.3f} %   (ring activation collapsed to 7 of 63 = 11.1 % on 16 Dec)")

# ---- 5.5 unclassified-suspect stock ----------------------------------------------------------
ISO50 = [iso[D(x)] for x in ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10",
                             "2026-12-11", "2026-12-12"]]
ISO51 = [iso[d] for d in COHORT[:-1]]          # 14..19 Dec, all six published in the series column
dISO = 100 * (sum(ISO51) / sum(ISO50) - 1)
ISO_CAP, ISO_DAMP = 10.0, 0.60
ISO_CAPPED = max(-ISO_CAP, min(ISO_CAP, dISO))
ADJ_CASES_ISOQUEUE = 0.09 * ISO_CAPPED * ISO_DAMP
ADJ_CTE_CENSUS = 0.12 * ISO_CAPPED * ISO_DAMP
print(f"\n   unclassified-suspect stock (series column)  EW50 mean {sum(ISO50)/6:.1f} -> "
      f"EW51 mean {sum(ISO51)/6:.1f}  ({dISO:+.2f} %)   daily {ISO51}")
print(f"   ADJ_CASES_ISOQUEUE = 0.09 x {ISO_CAPPED:.2f} x {ISO_DAMP} = {ADJ_CASES_ISOQUEUE:+.3f} %")

# ---- 5.6 post-mortem ascertainment ratio -----------------------------------------------------
PM_RATIO = [26.0/19.0, 17.2/17.2, 17.0/11.0, 26.0/18.0, 6.7/11.5]
pm_mean = sum(PM_RATIO) / len(PM_RATIO)
PMASCERT_PER_RATIO = 0.450 / (2.70 - 1.0)        # calibrated on EW49 (2.1-3.3x, mid 2.70 -> +0.450)
ADJ_CASES_PMASCERT_TARGET = PMASCERT_PER_RATIO * max(0.0, pm_mean - 1.0)
print(f"\n   post-mortem / new-sample positivity ratio, five province-days that publish BOTH on the")
print(f"   same definition: {[round(x,2) for x in PM_RATIO]}  mean {pm_mean:.2f}"
      f"   (EW50 1.39, EW49 2.70)")
ADJ_CASES_PMASCERT = unwind(0.190, ADJ_CASES_PMASCERT_TARGET, "ADJ_CASES_PMASCERT")

ADJ_CASES_SECURITY = +0.400
ADJ_CASES_PROVREPORT = +0.500      # HELD: see the list printed below
ADJ_CASES_STRIKES = +0.400         # RAISED from +0.200
ADJ_CASES_NETWORK = +0.100
print("\n   ADJ_CASES_STRIKES raised 0.200 -> +0.400: seven points of control of the Beni, Oicha and")
print("   Mabalako health zones on strike since 14 Dec over more than three months of unpaid")
print("   bonuses and STILL on strike on 19 Dec; the strike of the response providers (lifted only")
print("   on the evening of 17 Dec) paralysed infection-prevention and safe-burial activities in")
print("   North Kivu and is named by INSP as the cause of the province's contact-follow-up fall.")
print("\n   ADJ_CASES_PROVREPORT held at +0.500.  Twelve named holes inside the cohort week:")
for s in ["Haut-Uele laboratory reporting 3 of 13 laboratories (23.1 %) on EVERY day 14-19 Dec",
          "Haut-Uele point-of-entry completeness 5 of 17 points (29 %) on 14 Dec",
          "Ituri risk-communication reporting 8 of 28 health zones (28.6 %) on 14 Dec, 12 of 28 after",
          "Ituri contact-follow-up data covering 12 health zones on 18 Dec (no Bunia, no Rwampara)",
          "   and 14 on 19 Dec (still no Bunia) -- the epicentre's own denominator is incomplete",
          "Bunia general referral hospital and the Kasenyi treatment centre unreachable on 19 Dec",
          "Bas-Uele risk-communication reports 4 of 13 (15 Dec) and 5 of 13 (17 Dec); no health zone",
          "   reaching 50 % of its expected alerts (17 Dec)",
          "Boma Mangbetu transmitting no contact-follow-up data at all on 19 Dec",
          "17 Dec: North Kivu states 275 samples received and 277 analysed, three still pending",
          "burial tables internally inconsistent on 13 and 16 Dec (ctx 463): North Kivu's flows",
          "   flagged by INSP itself as 'to be verified', Ituri's health-zone table showing more",
          "   burials than alerts at five zones, Bas-Uele's summary all zeros against a planned alert",
          "only seven of the eight affected provinces transmitting alert data on every day",
          "Sud-Ubangi's bed data of 8-10 December still being carried forward on 19 December",
          "no consolidated security data for North Kivu on 16 and 19 Dec; the safeguarding reporting",
          "   perimeter covering 3 of North Kivu's 34 health zones (8.8 %)"]:
    print("      * " + s if not s.startswith("   ") else "      " + s)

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
BUR_IT51 = [(38, 43), (66, 82), (64, 80), (66, 82), (56, 75), (57, 73)]
BUR_IT50 = [(39, 54), (62, 84), (62, 108), (67, 83), (50, 67)]      # 10 Dec not published
bur51 = sum(100.0 * a / b for a, b in BUR_IT51) / len(BUR_IT51)
bur50 = sum(100.0 * a / b for a, b in BUR_IT50) / len(BUR_IT50)
BURIAL_DAMP = 0.50
ADJ_COM_BURIAL = -0.28 * (bur51 - bur50) * BURIAL_DAMP
print(f"   Ituri safe-burial completion  EW50 {bur50:.2f} % -> EW51 {bur51:.2f} %  "
      f"({bur51-bur50:+.2f} pp, six published days against five)")
print(f"   ADJ_COM_BURIAL = -0.28 x {bur51-bur50:.2f} x {BURIAL_DAMP} = {ADJ_COM_BURIAL:+.3f} %"
      "   -- the week's largest death-side CREDIT")

NK_QUEUE = [82, 99, 96, 110, 108, 101]   # alerts deferred at end of day, 14-19 Dec
NKBACKLOG_PER_ALERT = 0.850 / 87.0       # calibrated on EW49's anchor-day queue of 87 -> +0.850
ADJ_COM_NKBACKLOG = NKBACKLOG_PER_ALERT * (sum(NK_QUEUE) / len(NK_QUEUE))
print(f"\n   North Kivu burial-alert queue deferred at end of day: {NK_QUEUE} "
      f"(mean {sum(NK_QUEUE)/6:.1f}; EW50 mean 85.5, EW49 two observations 65 and 87)")
print( "   14 Dec is read off the 15 Dec carry-over (82) and 18 Dec off the 19 Dec carry-over (108);")
print( "   INSP's own 15->16 Dec carry-over is internally inconsistent (99 deferred, 101 carried).")
print(f"   ADJ_COM_NKBACKLOG = {NKBACKLOG_PER_ALERT:.5f} x {sum(NK_QUEUE)/6:.1f} "
      f"= {ADJ_COM_NKBACKLOG:+.3f} %   -- the HIGHEST queue of the run series")

NK_SWABS = [78, 75, 78, 65]              # 16, 17, 18, 19 Dec (14-15 Dec not published)
nk_med = sorted(NK_SWABS)[len(NK_SWABS) // 2]
nk_deficit = 100 * (1 - sum(NK_SWABS) / (nk_med * len(NK_SWABS)))
NKSWAB_PER_PCT = 0.0302                  # one third of EW49's multi-week Ituri swab channel
ADJ_COM_NKSWAB = NKSWAB_PER_PCT * nk_deficit * NK_DEATH_SHARE
print(f"\n   North Kivu post-mortem swabs {NK_SWABS} (no collapse day; EW50 had TWO on 8 Dec)")
print(f"   running median {nk_med}, weekly deficit {nk_deficit:.1f} % (EW50 15.3 %), NK share of the")
print(f"   week's confirmed deaths {100*NK_DEATH_SHARE:.1f} %")
print(f"   ADJ_COM_NKSWAB = {NKSWAB_PER_PCT} x {nk_deficit:.1f} x {NK_DEATH_SHARE:.3f} "
      f"= {ADJ_COM_NKSWAB:+.3f} %")

DALERT51 = [r[6] for r in CASC51]
dDAL_WOW = 100 * (sum(DALERT51) / sum(DALERT50) - 1)
edge51 = sum(DALERT51[4:]) / 2.0
body51 = sum(DALERT51[:4]) / 4.0
dDAL_EDGE = 100 * (edge51 / body51 - 1)
DEATHALERT_EDGE_PER_PCT = 0.550 / 37.9   # calibrated on EW48: last day 108 vs first-five mean 173.8
DEATHALERT_WOW_PER_PCT = ALERTVOL_PER_PCT
ADJ_COM_DEATHALERTS = (DEATHALERT_EDGE_PER_PCT * max(0.0, -dDAL_EDGE)
                       + DEATHALERT_WOW_PER_PCT * max(0.0, -dDAL_WOW))
print(f"\n   national death alerts  EW50 {DALERT50} (mean {sum(DALERT50)/6:.1f})")
print(f"                          EW51 {DALERT51} (mean {sum(DALERT51)/6:.1f}, {dDAL_WOW:+.1f} % w/w)")
print(f"   edge indicator (last two days vs first four) {edge51:.1f} vs {body51:.1f} = {dDAL_EDGE:+.1f} %")
print(f"   ADJ_COM_DEATHALERTS = {DEATHALERT_EDGE_PER_PCT:.5f} x {max(0.0,-dDAL_EDGE):.1f} + "
      f"{DEATHALERT_WOW_PER_PCT:.5f} x {max(0.0,-dDAL_WOW):.1f} = {ADJ_COM_DEATHALERTS:+.3f} %")
print( "   (The hand-set-then-unwound constant becomes a two-term formula: the edge term is")
print( "    calibrated to reproduce the EW48 charge of +0.55 % at its own -37.9 % edge collapse, and")
print( "    the week-on-week term uses the case-side alert-volume coefficient.  Applied to EW50 the")
print( "    formula returns 0.000 %, against the +0.034 % unwind remnant published then.)")
ADJ_COM_SWABCOLLAPSE = unwind(0.156, 0.100, "ADJ_COM_SWABCOLLAPSE")   # Ituri failures 4-13 %
ADJ_COM_ITURIPENDING = unwind(0.019, 0.000, "ADJ_COM_ITURIPENDING")
ADJ_COM_BASUELE = +0.150
ADJ_COM_SECURITY = +0.400
ADJ_COM_TSHOPO = +0.250        # RAISED from +0.150
ADJ_COM_HAUTUELE = +0.080      # NEW channel
print("\n   ADJ_COM_TSHOPO raised 0.150 -> +0.250, and a new ADJ_COM_HAUTUELE = +0.080 is opened.")
for s in ["14 Dec Tshopo: 11 community burial alerts, NEITHER a swab NOR a burial carried out",
          "18 Dec Tshopo: 12 alerts plus eight carried over, ONE swab, 11 swab attempts failed,",
          "       eight alerts deferred again, no safe and dignified burial",
          "19 Dec Tshopo: 54 alerts received (62 with the carry-over), 14 failures, 48 deferrals,",
          "       and NO post-mortem swab at all -- the province's alert volume multiplied by five",
          "14 Dec Haut-Uele: three of six burials, and ALL THREE attempted post-mortem swabs failed;",
          "       a secured body taken back by its family at Watsa, another left at the morgue",
          "19 Dec Haut-Uele: the single alert swabbed but with no complete description of the death",
          "both provinces together carry under 2 % of the week's confirmed deaths, so both charges",
          "       are capped small"]:
    print("      " + s)
print("\n   ADJ_COM_SECURITY held at +0.400: Beni 'ville morte' on 16 Dec with seven ambulance calls")
print("   unanswered and incidents and escapes at the treatment centre; a further shutdown averted")
print("   at Musienene on 17 Dec; threats against the teams at Mutwanga on 19 Dec; 119 of Rungu's")
print("   131 contacts displaced by armed exactions; insecurity blocking the response at Teturi;")
print("   two mining-landslide deaths at Ituri's crossings that could not be swabbed (15 Dec).")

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
    "ADJ_COM_HAUTUELE": ADJ_COM_HAUTUELE,
}

# ---- 5.8 death side: the intra-CTE channel ----------------------------------------------------
print("\n   DEATHS -- intra-CTE channel")
NK_OCC = [76.3, 76.5, 77.4, 81.7]        # North Kivu overall bed occupancy, 14-17 Dec (npi 11)
OCC_PER_PP = 0.020
dOCC = NK_OCC[-1] - NK_OCC[0]
ADJ_CTE_OCCUPANCY = OCC_PER_PP * dOCC
print(f"   North Kivu bed occupancy 14-17 Dec {NK_OCC}  ({dOCC:+.1f} pp); 18-19 Dec publish a patient")
print( "   census but no ratio.  Suspect beds stood at 93 % on 16 Dec.")
print(f"   ADJ_CTE_OCCUPANCY = {OCC_PER_PP} x {dOCC:.1f} = {ADJ_CTE_OCCUPANCY:+.3f} %")
ADJ_CTE_RECONCILE = +0.450        # HELD
ADJ_CTE_NORDUBANGI = +0.050       # RE-ESCALATED from +0.012
ADJ_CTE_STRIKE = +0.450           # RAISED from +0.300
ADJ_CTE_STOCKOUT = +0.100
ADJ_CTE_UNAUTHEXIT = +0.200       # RAISED from +0.150
print("\n   ADJ_CTE_RECONCILE HELD at +0.450: INSP reports the Ituri/Tshopo harmonisation as under")
print("   way on every day 14-19 Dec -- the FOURTEENTH consecutive day since 6 December -- with the")
print("   validation meeting still pending and 493 Ituri deaths still carried on a separate 'to be")
print("   allocated' line on 18 and 19 December.  The announced revision has neither landed nor")
print("   been withdrawn, so the charge is neither unwound nor escalated.")
print("   ADJ_CTE_STRIKE raised to +0.450 (Masereka transit-centre stoppage persisted 15-16 Dec;")
print("   escapes and refusals of decontamination, transfer and investigation at Beni on 16 Dec).")
print("   ADJ_CTE_UNAUTHEXIT raised to +0.200 (departures without medical advice at Bambu 15 Dec,")
print("   Mambasa 16 Dec, three of 90 exits 17 Dec; two patients escaped in Haut-Uele 19 Dec).")
print("   ADJ_CTE_NORDUBANGI re-escalated to +0.050 (MSF ceasing activities in the Yakoma and")
print("   Wapinda health zones, support ending 31 December).")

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
    "   situation report 27, data as of 15 November 2026 -- now 33 DAYS STALE at the anchor day; a",
    "   search of all four summary files finds no situation report 28 anywhere in the repository.",
    "No death-to-report delay is published for either death channel.",
    "No turnaround-time series: section 5.1's tests-per-case is a proxy, and its cap BINDS this week.",
    "THE CENTRAL AMBIGUITY OF THIS RUN: the cohort week straddles a documented provider strike",
    "   (14-17 Dec, lifted on the evening of the 17th) and its release.  Whether the 18-19 Dec case",
    "   surge (73, 71) is catch-up of strike-delayed confirmations or a genuine rise in incidence",
    "   is NOT determinable from report-date counts, and the two readings pull the delay estimate",
    "   in opposite directions.  Both are carried in the grid (Mon-Fri vs Mon-Sat growth window).",
    "WHETHER THE COMMUNITY REBOUND IS COMPLETE is also not determinable: EW51's community deaths",
    "   contain an unknown mixture of EW50-occurrence backfill and EW51-occurrence reports.",
    "INSP contradicts itself inside or adjacent to the cohort week on at least four counts (North",
    "   Kivu 275 received / 277 analysed; 99 deferred carried as 101; burial tables showing more",
    "   burials than alerts at five Ituri zones; Bas-Uele's all-zero summary against a planned",
    "   alert).  Which side is right is not determinable; both readings are carried.",
    "North Kivu's confirmations again exceed its same-day specimen-origin positives, so its",
    "   confirmation lag is bounded, not measured.",
    "Whether the 29 Oct Ituri +314 ever re-enters is unknown 51 days on; whether the announced",
    "   Ituri/Tshopo reconciliation and the 493 unallocated deaths land inside the forecast window",
    "   is unknown after fourteen days of daily announcement.  q_deaths prices it as a probability.",
    "Strike, security, supply, payment-arrears and 'ville morte' effects cannot be separated.",
    "THE HOLIDAY CHANNEL STILL HAS NO IN-OUTBREAK EVIDENCE: this outbreak began in May 2026 and has",
    "   never passed an end-of-year period, so HOLIDAY_DEFER_PROB remains pure prior -- and this",
    "   week it reaches INTO l_1 for the first time (section 7b).",
    "Never-reported is out of scope here; EW51 supplies fresh examples (the two mining-landslide",
    "   bodies at Ituri's crossings, the body taken back by its family at Watsa, Tshopo's 48",
    "   deferred alerts with no swab) -- those belong to the separate underreporting task.",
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


# base bands: unchanged since the 2026-12-01 run.  Each run's ADJ_* set is a COMPLETE re-statement
# of the deviation from that baseline, never a compounding of last week's bands.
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
# in-week route: 1 - (post-mortem-confirmed community deaths / the week's confirmed cases).
# No throttle correction this week: the community channel is not suppressed (section 3b).
PM_SHARE_INWEEK = COM_51 / EW51_MS_C
W_OD_INWEEK = 1.0 - PM_SHARE_INWEEK
W_OD_SHIFT = round(W_OD_BLEND * (W_OD_INWEEK - 0.76), 2)

# w_com: NEW RULE -- a three-week mean of the community share of confirmed deaths, because the
# cohort's eventual composition is structural while any ONE week's reported share is exactly the
# quantity that differential reporting delay contaminates (EW50 proved it in one direction, EW51
# in the other).  EW50 enters at the throttle-corrected value published by the 2026-12-15 run.
COM_SHARE_49 = COM_49 / (COM_49 + CTE_49)
COM_SHARE_50_CORR = 0.5921
COM_SHARE_51 = COM_51 / EW51_MS_D
W_COM_MID = (COM_SHARE_49 + COM_SHARE_50_CORR + COM_SHARE_51) / 3.0
W_COM_HALF = 0.055
W_COM_BAND = (W_COM_MID - W_COM_HALF, W_COM_MID + W_COM_HALF)

Q_CASES = (0.0449 + 0.010, 0.1499 + 0.010)      # RAISED: highest case batch bound of the run series
Q_DEATHS = (0.0901, 0.2357)                     # HELD: the announced reconciliation is unchanged
A_H = 6.0
B_H = (56.0, 150.0)        # 22 Jul -> 19 Dec = 150 d overdue; 29 Oct batch 51 d unsettled

# holiday deferral, day index from Mon 14 Dec = 0  ->  24 Dec = day 10, 4 Jan = day 21
HOLIDAY_START, HOLIDAY_END = 10, 21
HOLIDAY_DEFER = (0.08, 0.30)
HOLIDAY_EXTRA = (5.0, 14.0)

print(f"   w_od  base {W_OD_BASE} mid 0.760; in-week route (post-mortem share "
      f"{100*PM_SHARE_INWEEK:.1f} %) -> {W_OD_INWEEK:.3f}  (EW50 route 0.648)")
print(f"         blend {W_OD_BLEND} -> shift {W_OD_SHIFT:+.2f} -> "
      f"U({W_OD_BASE[0]+W_OD_SHIFT:.2f}, {W_OD_BASE[1]+W_OD_SHIFT:.2f}) mid "
      f"{np.mean(W_OD_BASE)+W_OD_SHIFT:.3f}   (EW50 mid 0.700)")
print(f"   w_com three-week mean of the community share: EW49 {COM_SHARE_49:.3f}, EW50 corrected "
      f"{COM_SHARE_50_CORR:.3f}, EW51 {COM_SHARE_51:.3f} -> mid {W_COM_MID:.3f}")
print(f"         band U({W_COM_BAND[0]:.3f}, {W_COM_BAND[1]:.3f})   (EW50 mid 0.550)")
print(f"   q_cases  U({Q_CASES[0]:.4f}, {Q_CASES[1]:.4f}) mid {np.mean(Q_CASES):.4f}"
      f"   (batch bound rose 0.035 -> {bound_c:.3f}; the mid stays WELL BELOW the bound because the")
print( "            bound's excess is a 2-3 day strike-release catch-up, not a months-long batch)")
print(f"   q_deaths U({Q_DEATHS[0]:.4f}, {Q_DEATHS[1]:.4f}) mid {np.mean(Q_DEATHS):.4f}"
      f"   (batch bound fell 0.168 -> {bound_d:.3f}, so the bound no longer binds the mid; the band")
print( "            is held because the evidence that set it -- the announced, still-unlanded")
print( "            Ituri/Tshopo reconciliation and the 493 unallocated deaths -- is unchanged)")
print(f"   b_h U{B_H}, a_h {A_H}")
print(f"   HOLIDAY channel: days {HOLIDAY_START}-{HOLIDAY_END} (24 Dec - 4 Jan), defer prob "
      f"U{HOLIDAY_DEFER}, extra delay U{HOLIDAY_EXTRA} d")

rule("7b.  FRAME CHANGE: THE HOLIDAY WINDOW NOW REACHES INTO l_1")
print("   Cohort day 0 is Mon 14 Dec, so 24 Dec is day 10 and 4 Jan is day 21.")
print("   horizon thresholds (days from Mon 14 Dec):  u0 <= 6 | +1 <= 13 | +2 <= 20 | +3 <= 27 | +4 <= 34")
print("   2026-12-08 run: window opened on day 24 -> touched l_3, l_4 and s_4 only.")
print("   2026-12-15 run: window opened on day 17 -> touched l_2 as well.")
print("   THIS run:       window opens on day 10, INSIDE the +1 week (days 7-13), so for the first")
print("   time it moves mass out of l_1.  It still CANNOT touch u0 (day <= 6), because 10 > 6:")
print("   THE HEADLINE REMAINS PROVABLY FREE OF THE HOLIDAY PRIOR.  The +1 week ending 27 December")
print("   is the week that contains Christmas, which is exactly why the channel now bites there.")

THRESH = [6, 13, 20, 27, 34]
BINS = list(range(HOLIDAY_START, HOLIDAY_END))      # 10..20, midpoints 10.5..20.5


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
        w = np.mean(W_COM_BAND)
        q = np.mean(Q_DEATHS)
    mean1 = mm[0] * math.exp(ss[0] ** 2 / 2)
    mean2 = mm[1] * math.exp(ss[1] ** 2 / 2)
    routine = w * mean1 + (1 - w) * mean2
    full = (1 - q) * routine + q * (A_H + np.mean(B_H)) / 2
    print(f"   {metric:7s} channel means {mean1:6.2f} d / {mean2:6.2f} d   routine mixture {routine:6.2f} d"
          f"   full mixture {full:6.2f} d")
print("   EW50 run for comparison: cases 7.95 / 19.73, routine 11.49, full 15.54;")
print("                            deaths 25.12 / 11.21, routine 18.86, full 24.38.")
print("   benchmarks: WHO this outbreak, onset-to-report median 5 d / p90 14 d -> mean 6.90 d;")
print("               epiforecasts.io onset-to-report ~4 d, onset-to-death ~13 d, onset-to-")
print("               notification ~20 d (data to 6 Sep 2026, re-fetched 2026-12-22, UNCHANGED);")
print("               Chowell et al., North Kivu 2018-19, mean reporting delay 11.6 d (CI 11.3-11.9).")

# ----------------------------------------------------------------------------------------------
# 8.  SCORING THE 2026-12-15 RUN
# ----------------------------------------------------------------------------------------------
rule("8.  SCORING THE 2026-12-15 RUN AGAINST WHAT HAS SINCE BEEN OBSERVED")
prior = {}
for r in csv.DictReader(open(PRIORCSV, newline="")):
    prior[(r["metric"], r["quantity"], r["horizon"])] = r
print(f"   published 2026-12-15: cases u0 {prior[('cases','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('cases','still_unreported_fraction','+4')]['median']};"
      f"  deaths u0 {prior[('deaths','unreported_this_week','0')]['median']}"
      f" / s4 {prior[('deaths','still_unreported_fraction','+4')]['median']}")
print("   The fractions themselves remain UNSCORABLE (section 1).  What IS scorable:")
SUN_INC_C = cases[D("2026-12-13")] - cases[D("2026-12-12")]
SUN_INC_D = deaths[D("2026-12-13")] - deaths[D("2026-12-12")]
SUN_REAL_C = SUN_INC_C / EW50_FULL_C
SUN_REAL_D = SUN_INC_D / EW50_FULL_D
print(f"\n   (a) COMPLETION RULE -- RESOLVED, BOTH METRICS INSIDE.  EW50's Sunday 13 Dec increment is "
      f"{SUN_INC_C} cases / {SUN_INC_D} deaths.")
print(f"       realised Sunday share  cases {100*SUN_REAL_C:.2f} %  (band U(10.0, 19.5) %)  INSIDE")
print(f"                              deaths {100*SUN_REAL_D:.2f} % (band U( 8.5, 18.5) %)  INSIDE")
print(f"       implied full week      cases 434 vs realised {EW50_FULL_C}  ({100*(434/EW50_FULL_C-1):+.1f} %)")
print(f"                              deaths 247 vs realised {EW50_FULL_D}  ({100*(247/EW50_FULL_D-1):+.1f} %)")
print( "       -> widening the DEATH Sunday band on the high side after the EW49 miss was right;")
print( "          both bands are held unchanged this run.")
print(f"\n   (b) GROWTH INTERVAL -- BOTH INSIDE.  Realised Mon-Sat ratios: cases {G_C:.3f} (band")
print(f"       [0.90, 1.08]) and deaths {G_D:.3f} (band widened last run to [0.82, 1.18]).  The")
print( "       death band, broken in both directions in consecutive weeks, held at its first test.")
print( "\n   (c) THE THROTTLE READING OF EW50 -- VINDICATED, AND QUANTITATIVELY.  See section 3b:")
print(f"       the throttle-corrected prediction for EW51's community deaths was {135.0*G_C:.1f} and the")
print(f"       no-throttle prediction {COM_50*G_C:.1f}; the observed figure is {COM_51}.  THROTTLE_ATTRIB_DAMP")
print( "       = 0.55 is therefore kept as a rule, even though its indicator is negative this week.")
print( "\n   (d) ADJ_COM_NKBACKLOG, made a formula last run -- RIGHT AGAIN AND WORSE.  The queue did")
print(f"       not clear: 85.5 -> {sum(NK_QUEUE)/6:.1f}, the highest of the run series, and the formula")
print( "       raised the charge from +0.835 % to "
      f"{ADJ_COM_NKBACKLOG:+.3f} % with no hand intervention.")
print( "\n   (e) ADJ_CASES_PENDING and ADJ_CASES_ALERTVOL, both formulas -- BOTH SELF-CORRECTED.")
print(f"       The pending pool refilled (2.83 -> {PEND_PCT:.2f} %) and alerts rebounded ({dALERT:+.1f} %)")
print( "       after last week's -5.2 %; each formula moved on its own.  This is the case FOR")
print( "       converting hand-set constants into formulas, and two more are converted this run.")
print( "\n   (f) ADJ_CASES_CONTACTBASE, unwound to +0.163 last run -- UNWOUND TOO FAR.  The register")
print(f"       destabilised again inside this cohort week (largest daily swing {SWING:.1f} %, Ituri")
print( "       dropping Bunia and Rwampara from its own denominator).  -> re-escalated to +0.350,")
print( "       and a second artefact trigger is added on the largest DAILY swing.")
print( "\n   (g) ADJ_CASES_CFU, a -0.121 % credit last run for a +0.43 pp improvement -- THE")
print(f"       IMPROVEMENT REVERSED HARD ({dCFU:+.2f} pp).  The channel is now the second largest")
print( "       case-side charge; the credit was harmless but the direction call was wrong.")
print( "\n   (h) ADJ_CTE_OCCUPANCY, sign-flipped and made a formula last run -- RIGHT.  Occupancy")
print(f"       rose again across the cohort week ({NK_OCC[0]:.1f} -> {NK_OCC[-1]:.1f} %), with suspect beds")
print( "       at 93 % on 16 Dec, so the flip from credit to charge is confirmed.")
print( "\n   (i) w_od AS A MEASUREMENT -- HELD.  The Ituri specimen-origin identity closed exactly on")
print(f"       all three days that carry counts for a second week, and the route reads {W_OD_INWEEK:.3f}")
print( "       against 0.648 last week, so the shift to base is unchanged at -0.06.")
print( "\n   (j) q_deaths's break of six decaying raises -- NOT YET RESOLVED.  The Ituri/Tshopo")
print( "       reconciliation has now been announced as in progress on fourteen consecutive days")
print( "       without landing, and the 493 unallocated deaths are unchanged.  Band held.")
print( "\n   (k) THE DEATH DYNAMICAL-BIAS DECOMPOSITION -- GENERALISED.  Last run took the community")
print( "       term off the case ratio because the community channel was throttled.  This week")
print( "       BOTH channels are contaminated (one catching up, one strike-disrupted), so the rule")
print( "       is generalised and stated symmetrically in section 3b.")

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
    assert fh.readline().strip() == HEADER, "header must match the 2026-12-15 file exactly"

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
SUN_C = (0.100, 0.195)      # observed Sunday shares of full weeks: 14.3 10.0 17.3 15.5 %
SUN_D = (0.085, 0.185)      # observed:                             9.2 10.4 17.2 14.7 %
print("   observed Sunday shares of the last four fully observed weeks (computed from the series):")
for wk in ["2026-11-22", "2026-11-29", "2026-12-06", "2026-12-13"]:
    e = D(wk)
    sc = (cases[e] - cases[e - dt.timedelta(days=1)]) / week_inc(e, cases)
    sd = (deaths[e] - deaths[e - dt.timedelta(days=1)]) / week_inc(e, deaths)
    print(f"      {wk}   cases {100*sc:5.1f} %   deaths {100*sd:5.1f} %")
RW_C = EW51_MS_C / (1 - np.mean(SUN_C))
RW_D = EW51_MS_D / (1 - np.mean(SUN_D))
print(f"\n   COMPLETION RULE (one day only, Sun 20 Dec), used ONLY here:")
print(f"      cases  Sunday share U{SUN_C} mid {np.mean(SUN_C):.4f} -> R_W = {EW51_MS_C}/(1-s) = {RW_C:.0f}")
print(f"      deaths Sunday share U{SUN_D} mid {np.mean(SUN_D):.4f} -> R_W = {EW51_MS_D}/(1-s) = {RW_D:.0f}")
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
PRIOR_NET = {"cases": 0.773, "com": 1.969, "cte": 0.905}
MF_DYN = dynbias(100 * (MF51_C / MF50_C - 1))
GRID = {
    "cases": [
        ("baseline (DRC cases)", {}),
        ("2026-12-15 parameter set entire", {"net": PRIOR_NET["cases"], "w_od": (0.64, 0.76),
                                             "q": (0.04565, 0.15065), "b_h": (56.0, 143.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.45, 0.45)}),
        ("w_od = 1 (pure WHO channel)", {"w_od": (1.0, 1.0)}),
        ("w_od UNBLENDED at the in-week route U(0.58,0.70)", {"w_od": (0.58, 0.70)}),
        ("m_od at WHO's raw 5 d, no truncation allowance", {"m_od": (5.0, 5.0)}),
        ("net case adjustment set to zero", {"net": 0.0}),
        ("LAB channel removed (its cap binds)", {"net": NET_CASES - ADJ_CASES_LAB}),
        ("CFU and NKRING removed (the strike channels)",
         {"net": NET_CASES - ADJ_CASES_CFU - ADJ_CASES_NKRING}),
        ("CFU undamped (artefact damp released to 1.00)",
         {"net": NET_CASES + ADJ_CASES_CFU}),
        ("growth read on the SERIES-ONLY Mon-Fri window",
         {"net": NET_CASES - ADJ_CASES_DYNBIAS + MF_DYN}),
        ("s_od held at U(0.70,0.90)", {"s_od": (0.70, 0.90)}),
        ("cases q held at the 2026-12-15 band", {"q": (0.04565, 0.15065)}),
        ("b_h held at U(56,143)", {"b_h": (56.0, 143.0)}),
        ("b_h at U(42,46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
    ],
    "deaths": [
        ("baseline (DRC deaths)", {}),
        ("2026-12-15 parameter set entire", {"net_com": PRIOR_NET["com"], "net_cte": PRIOR_NET["cte"],
                                             "w_com": (0.495, 0.605), "q": (0.0901, 0.2357),
                                             "b_h": (56.0, 143.0)}),
        ("holiday channel OFF", {"hol": (0.0, 0.0)}),
        ("holiday defer prob at 0.45 (severe)", {"hol": (0.45, 0.45)}),
        ("dynbias read off EACH CHANNEL's own ratio",
         {"net_com": NET_COM - ADJ_COM_DYNBIAS + dynbias(100 * (G_COM - 1)),
          "net_cte": NET_CTE - ADJ_CTE_DYNBIAS + dynbias(100 * (G_CTE - 1))}),
        ("ADJ_COM_NKBACKLOG removed", {"net_com": NET_COM - ADJ_COM_NKBACKLOG}),
        ("ADJ_COM_BURIAL credit removed", {"net_com": NET_COM - ADJ_COM_BURIAL}),
        ("ADJ_CTE_RECONCILE removed", {"net_cte": NET_CTE - ADJ_CTE_RECONCILE}),
        ("deaths m_com shortened 20 % (fast-swab reading)",
         {"m_com": (BASE["m_com"][0] * 0.8, BASE["m_com"][1] * 0.8)}),
        ("w_com at the RAW current-week share (one-week rule)",
         {"w_com": (COM_SHARE_51 - W_COM_HALF, COM_SHARE_51 + W_COM_HALF)}),
        ("w_com held at the 2026-12-15 U(0.495,0.605)", {"w_com": (0.495, 0.605)}),
        ("net death adjustments set to zero", {"net_com": 0.0, "net_cte": 0.0}),
        ("deaths q raised +0.008 (reconciliation lands)",
         {"q": (Q_DEATHS[0] + 0.008, Q_DEATHS[1] + 0.008)}),
        ("deaths b_h held at U(56,143)", {"b_h": (56.0, 143.0)}),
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

rule("11b.  ISOLATING THE HOLIDAY CHANNEL -- it moves the SHAPE, not the tail, this week")
print("   (paired 40 000-draw stream; medians of the whole profile, holiday ON vs OFF)")
for metric in ("cases", "deaths"):
    out = {}
    for tag, over in (("ON ", {}), ("OFF", {"hol": (0.0, 0.0)})):
        r2 = np.random.default_rng(SEED + 7)
        u0, l, s = profile(r2, NSENS, metric, over)
        out[tag] = (float(np.median(u0)), [float(np.median(x)) for x in l], float(np.median(s[3])))
    for tag in ("ON ", "OFF"):
        u, lv, s4 = out[tag]
        print(f"      {metric:7s} holiday {tag}  u0 {u:.3f}   l {[round(x,3) for x in lv]}   s4 {s4:.3f}")
    du = out["ON "][0] - out["OFF"][0]
    dl = [out["ON "][1][k] - out["OFF"][1][k] for k in range(4)]
    print(f"      {metric:7s} difference    u0 {du:+.3f}   l {[round(x,3) for x in dl]}"
          f"   s4 {out['ON '][2]-out['OFF'][2]:+.3f}")
print("   The window (days 10-21) now sits almost entirely INSIDE the four-horizon span, and the")
print("   longest deferral it can impose lands on day 21+14 = 35, barely past the +4 threshold of")
print("   34.  So this week the channel moves mass from l_1 into l_2 and l_3 and leaves s_4")
print("   essentially untouched -- the opposite of the 2026-12-08 run, where it fattened the tail.")

rule("12.  WHAT CHANGED THIS RUN")
print("""
   EVIDENCE
    1. The cohort week straddles a DOCUMENTED PROVIDER STRIKE.  Seven points of control in Beni,
       Oicha and Mabalako went on strike on 14 December over more than three months of unpaid
       bonuses and were still on strike on 19 December; the wider strike of response providers
       paralysed infection-prevention and safe-burial work in North Kivu and was lifted only on
       the evening of 17 December.  Contact follow-up fell 81.9 -> 75.6 % (North Kivu to 65.6 %,
       Beni to 32 %), ring activation collapsed to 7 of 63 on 16 December, and the two days after
       the lifting are the two largest case days of the week (73, 71).
    2. THE DEATH CHANNELS REVERSED.  Community deaths 121 -> 129 (+6.6 %) while intra-CTE deaths
       93 -> 79 (-15.1 %) and the metric as a whole fell 2.8 %.  The channel that rebounded is
       exactly the one the 2026-12-15 run diagnosed as throttled, and it rebounded to within
       1.5 % of that run's throttle-corrected prediction while the North Kivu burial-alert queue
       grew to the HIGHEST level of the run series (mean 99.3, peak 110).
    3. The case pipeline improved in capacity (tests per confirmed case +16.2 %, verification
       100 % on all six days, transfer rate up) and worsened in reach (investigation of validated
       alerts 88.9 -> 82.2 %, contact follow-up -6.3 pp, North Kivu rings -19.3 pp and households
       -18.8 pp, pending samples 2.83 -> 4.55 %).
    4. Post-mortem ascertainment failed outright in two provinces: Tshopo took no swab at all on
       19 December against 62 alerts with the carry-over, and Haut-Uele failed all three of its
       attempted swabs on 14 December.
    5. The announced Ituri/Tshopo reconciliation is now in its FOURTEENTH consecutive day without
       landing, with 493 Ituri deaths still unallocated.

   METHOD
    (a) THE DEATH DYNAMICAL-BIAS RULE IS GENERALISED AND STATED SYMMETRICALLY: a channel's own
        report-date ratio is used only when that channel's throughput is stable; a channel that
        is catching up (community) or disrupted (intra-CTE) takes the metric-level ratio.  Both
        channels take the metric ratio this week; the alternative is in the grid.
    (b) w_com BECOMES A THREE-WEEK MEAN of the community share, because the cohort's eventual
        composition is structural and a single week's reported share is exactly what differential
        delay contaminates -- demonstrated in one direction by EW50 and in the other by EW51.
    (c) ADJ_COM_DEATHALERTS, a hand-set-then-unwound constant, BECOMES A TWO-TERM FORMULA (an
        edge term calibrated on the EW48 collapse, a week-on-week term on the case-side
        alert-volume coefficient).  Applied to EW50 it returns 0.000 %.
    (d) ADJ_CASES_INVESTGAP is restated as an ABSOLUTE shortfall from complete investigation; the
        restated form reproduces the 2026-12-15 value at the 2026-12-15 input.
    (e) A SECOND CONTACT-REGISTER ARTEFACT TRIGGER is added on the largest DAILY swing (15 %),
        because the within-week first-to-last test missed a register that moved -18.9 % in a day.
        It would not have bound on EW50, so it is not retro-fitted.
    (f) THE HOLIDAY WINDOW NOW REACHES INTO l_1 (24 Dec is day 10 of this cohort), so for the
        first time the +1 week carries the deferral.  u0 remains provably free of it.
    (g) TRANSFER_DAMP released to 1.00 (no internally inconsistent cascade day); LAB_WEIGHT held
        at 0.70 with the tests-per-case CAP BINDING for the first time, and the channel removed
        outright in the grid rather than softened by a new damp.
    (h) q_cases raised +0.010 on the highest case batch bound of the run series, with the reason
        the bound is high (strike-release catch-up) named as the reason the raise stays modest;
        q_deaths held; b_h re-anchored to U(56, 150).
    (i) ADJ_CASES_CONTACTBASE re-escalated to +0.350; ADJ_COM_TSHOPO raised to +0.250; a new
        ADJ_COM_HAUTUELE = +0.080; ADJ_CASES_STRIKES and ADJ_CTE_STRIKE raised.
""")
print("done.")
