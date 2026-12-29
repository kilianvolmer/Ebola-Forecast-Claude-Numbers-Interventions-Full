#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.
Reported CONFIRMED cases and CONFIRMED deaths, DRC only.

forecast_date 2026-12-29   anchor_date 2026-12-25  (a FRIDAY)
horizons      the first four Sundays strictly after the forecast date:
              +1 2027-01-03 (9d), +2 2027-01-10 (16d), +3 2027-01-17 (23d),
              +4 2027-01-24 (30d)
              so the +1 bridging interval is NINE days (2026-12-26 .. 2027-01-03) and
              +2..+4 are seven days each.  New Year's Day falls inside the +1 window;
              Christmas Day IS the anchor and lies outside every window.

NOTE ON THE ANCHOR.  The series carries rows for 2026-12-26 and 2026-12-27 but NEITHER
carries cumulative confirmed cases or deaths, so the latest date on or before the
information cutoff that reports either cumulative confirmed metric is 2026-12-25.
See SECTION A and SECTION A2.

NEW THIS RUN - the gap rows are informative and the reading is now VALIDATED.
The pipeline metadata records what the grid parser read from the two sitreps whose
confirmed values the non-decreasing rule rejected:  26 Dec -> 47 / 34,  27 Dec -> 59 / 26.
The same thing happened at the previous anchor with 2026-12-19, where the parser read
71 / 43; the series has since been completed and its realised 2026-12-19 increments are
EXACTLY +71 cases and +43 deaths.  The parser is therefore reading the NEW counts of the
day out of a changed grid.  This run uses that, with probability P_GAPTRUE, to condition
the first two days of the +1 window.  See SECTION A2.

Outputs
  forecasts/numbers/2026-12-29_full.csv          16 rows, 27-column schema
Reasoning
  reasoning/2026-12-29_numbers-forecast-full.md

Pure standard library, no network, deterministic (seed below).  Every value in the
published CSV is produced by this script; no forecast number is typed in by hand.
Every judgement call is a named parameter in SECTION P with the evidence it rests on.

Usage
  python3 reasoning/code/2026-12-29_numbers_model.py                # published run
  python3 reasoning/code/2026-12-29_numbers_model.py --no-write     # compute only
  python3 reasoning/code/2026-12-29_numbers_model.py W_3WK=0        # override any P-parameter
  python3 reasoning/code/2026-12-29_numbers_model.py --npath=40000  # faster, non-published
"""

import csv, datetime as dt, glob, json, math, os, random, re, statistics, sys, time

# ----------------------------------------------------------------------------------
# SECTION P - PARAMETERS.  Every judgement call in the forecast is one of these.
# ----------------------------------------------------------------------------------
P = {}

# --- frame (fixed by the pipeline runtime contract; not judgement calls) -----------
P["FORECAST_DATE"]   = "2026-12-29"
P["ANCHOR_DATE"]     = "2026-12-25"   # verified against the series below
P["SEED"]            = 20261229
P["NPATH"]           = 200000         # Monte-Carlo paths of the joint predictive law
P["BRIDGE_DAYS"]     = 9              # length of the +1 window: 2026-12-26 .. 2027-01-03

# --- the 2026-12-26 and 2026-12-27 gap rows ------------------------------------------
# data/processed/DRC_numerical_data_daily_metadata.json records, under "insp_fallback"
# and the last two entries of "insp_gap_fallbacks", that the grid parser read
#   2026-12-26 (SitRep N226):  confirmed cases 47, confirmed deaths 34
#   2026-12-27 (SitRep N227):  confirmed cases 59, confirmed deaths 26
# and that the non-decreasing rule dropped both because they are far below the running
# cumulative.  The SAME situation arose at the previous anchor with 2026-12-19, where
# the parser read 71 and 43 (recorded in reasoning/code/2026-12-22_numbers_model.py as
# DEC19_CASES / DEC19_DEATHS); the series has since been completed and its realised
# 2026-12-19 increments are exactly +71 and +43.  The script ASSERTS that equality below.
# So the parser locks onto the NEW-counts column of a changed grid, and these four
# numbers are the new confirmed counts of 26 and 27 December.
# P_GAPTRUE is the probability that the reading is right.  It is high but not 1: the
# 2026-12-26 parse also returned 229 "suspects in isolation", which is far outside the
# recent 846-1143 range, so that day's grid read is demonstrably partly wrong, while the
# 2026-12-27 parse returned 3963 recovered and 900 in isolation, both coherent.
P["P_GAPTRUE"]       = 0.80
P["GAP_CASES"]       = (47.0, 59.0)   # 26 Dec, 27 Dec
P["GAP_DEATHS"]      = (34.0, 26.0)
# How much the two conditioned days are allowed to move the LEVEL of the remaining 28
# days.  1 = full Bayes (the path shocks are reweighted by the exact Gaussian likelihood
# of the two observed totals); 0 = the two days are pinned but tell us nothing about the
# rest.  0.5 is a discounted (power) likelihood, chosen because the two days are Boxing
# Day and the Sunday after Christmas and the in-repo laboratory volumes say a large part
# of their deficit is deferred throughput, not a lower level: North Kivu analysed 287,
# 230 and 208 samples on 25, 26 and 27 December while new-sample positivity ROSE from
# 13% to 17% to 21% (SECTION C).  Deferred counts come back; a level change does not.
P["GAP_INFORM"]      = 0.50

# --- level estimator ---------------------------------------------------------------
# L0 = exponentially weighted mean of the trailing LEVEL_NWK weekly totals, each
# de-trended to the anchor with THAT METRIC'S OWN projected weekly growth rate
# (G_CASES for cases, G_DEATHS for deaths), so the level and the projection use the
# same trend by construction.  Unchanged from the five previous runs.
P["LEVEL_NWK"]       = 6
P["LEVEL_HALFLIFE"]  = 1.6            # weeks; 38% of the weight on the trailing week
P["DETREND_ON"]      = 1.0

# --- growth blend for cases --------------------------------------------------------
# Four reads.  W_BASE (persistence, growth = 0) is the residual weight.
# The fitted case slope is negative at EVERY window length for the SECOND run running -
# 4wk -0.35, 5wk -2.61, 6wk -1.48, 8wk -0.83, 10wk -1.37, 12wk -1.20, 14wk -0.11 %/wk -
# and this time the trailing week is NOT strike-contaminated: the strike of the response
# providers was lifted on the evening of 17 December and the whole week 19-25 December
# lies after it (SECTION B).  The spread of the reads has also narrowed, from a factor
# median read is -1.20 %/week against -1.54 %/week a week ago, so the signal is if
# anything slightly WEAKER; what has changed is that it is CLEAN.  The three trend
# weights are therefore raised by about a fifth, from 0.14/0.08/0.12 to
# 0.16/0.10/0.14, leaving persistence with 0.60 instead of 0.66.  They are not raised
# further because this script's own backtest (SECTION G) still finds a flat projection
# has the lowest rmse at every horizon in every origin sample, and because the in-repo
# laboratory evidence points the OTHER way: North Kivu new-sample positivity averaged
# about 19% over 20-27 December against about 12.5% over 13-19 December and 9.8% on
# 11-12 December, which is what falling ASCERTAINMENT looks like, not falling
# transmission (SECTION C).
P["W_GLM"]           = 0.16   # 42-day quasi-Poisson GLM on daily counts, damped DOW
P["W_WK"]            = 0.10   # log-linear fit to the 6 trailing weekly totals
P["W_3WK"]           = 0.14   # 3-week aggregate vs the preceding 3-week aggregate
P["W_LAB"]           = 0.00   # testing-denominator read - still DROPPED, see SECTION C
P["LAB_CAP"]         = 0.08   # cap on |G_LAB| if a reader re-enables it
P["GLM_NDAY"]        = 42
P["PHI"]             = 0.85   # weekly damping of the trend: g(w) = G * PHI^w (PHI<1)
P["DOW_DAMP"]        = 0.50   # day-of-week factors raised to this power, then renormalised
P["DOW_NDAY"]        = 56

# --- deaths -------------------------------------------------------------------------
# Deaths are NOT forecast independently.  Each path carries psi(t) = deaths per
# lag-weighted confirmed case, anchored at psi0 = L0_DEATHS / L0_CASES and drifting at
# G_PSI.  G_PSI is the MEAN over PSI_WINDOWS of the empirical-Bayes-shrunk log-linear
# slope of the weekly death/case ratio, the shrink being 1 - SE^2/slope^2 computed from
# the regression's own residuals.  The RULE is unchanged from the 2026-12-08, 12-15 and
# 12-22 runs; only the data move it.
P["PSI_WINDOWS"]     = (6.0, 8.0, 10.0, 12.0, 14.0)
P["PSI_SHRINK_MAX"]  = 1.00   # cap on the empirical-Bayes shrink
P["PSI_SHRINK_MUL"]  = 1.00   # extra multiplier on the averaged shrunk slope (1 = none)
# Lag kernel: the cross-correlation of the 7-day-smoothed logs over the last 100 days
# still peaks at lag 0 and decays monotonically - what the series looks like when a
# large share of confirmed deaths are community deaths confirmed post mortem, so one
# event enters both series on the same day.  Printed and checked in SECTION D.
P["LAG"]             = (0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01)
P["PREANCHOR_RAW_W"] = 0.50   # weight on the raw reported pre-anchor days in the kernel

# --- width: continuous terms --------------------------------------------------------
# Calibrated in SECTION I so that the ORDINARY, UNCONDITIONED branch sd(log new) matches
# the targets below.  The published +1 band is NARROWER than that target because on 80%
# of paths two of its nine days are pinned to the metadata reading (SECTION A2); that
# narrowing is the forecast using the extra information, and it is reported explicitly.
# The four shock scales below are the 2026-12-22 run's values multiplied by 0.82, the
# single factor that makes the achieved ordinary-branch sd match this run's trimmed
# targets at all eight cells at once (SECTION I prints achieved against target).  The
# factor was found by a sweep over the whole profile, not fitted cell by cell.
P["SD_OFFSET"]       = 0.0185 # persistent per-path log-rate offset, enters as eps0*(t/7)
P["SD_RW"]           = 0.0365 # undamped random-walk step on the log level, one per window
P["SD_REPORT"]       = 0.0394 # publication shock, one per window, independent
P["SD_HOLIDAY"]      = 0.0246 # EXTRA publication shock on windows containing a public
                              # holiday.  This run only New Year (2027-01-01), in the +1
                              # window.  Lower than the 2026-12-22 run's 0.035 both
                              # because of the 0.82 recalibration and because the two
                              # days that run was most worried about - 26 and 27
                              # December - are now (probably) observed rather than
                              # forecast.  The two national holidays inside the series
                              # (30 June, 1 August) produced NO reporting dip, so this is
                              # width, NOT a median shift (SECTION B).
P["G_REGIME"]        = 0.028  # +-%/week regime shift switched on after the first window
P["P_CONTROL"]       = 0.28   # P(regime shift downward)
P["P_EXPANSION"]     = 0.26   # P(regime shift upward); very mildly asymmetric now that
                              # every fitted case slope has been negative for two runs,
                              # but still close to symmetric because the laboratory
                              # evidence points the other way (SECTION C) and CDC CFA's
                              # standing assessment names no indicator of rapid control.
P["PSI_SPREAD"]      = 0.020  # persistent per-path psi offset
P["PSI_WALK"]        = 0.088  # per-window psi innovation
P["NB_CASES"]        = 240.0  # gamma shape on a WEEKLY total; CV = sqrt(1/mu + 1/NB)
P["NB_DEATHS"]       = 285.0

# --- width: discrete branches --------------------------------------------------------
# Reconciliation / backlog dump landing in one window.  Base rate: one comparable event
# in 32 weeks of this outbreak (2026-07-22, +369 cases and +236 deaths in a single day).
# Held above that base rate because INSP keeps naming, through 27 December, a strong
# heterogeneity of completeness, promptness and RECONCILIATION of the data, tables
# "frozen at 10 or at 19 December", discrepancies between totals, and confirmed deaths
# in Ituri still to be allocated by health zone; ECDC's 23 December update repeats that
# DRC data are under continuous review and harmonisation.  Stated PER WEEK and scaled by
# window length, so the 9-day +1 window carries 9/7 of it.
P["P_BACKLOG_WK"]    = 0.050
P["BACKLOG_MED"]     = 130.0
P["BACKLOG_LSD"]     = 0.65
P["BACKLOG_DFRAC"]   = 0.60   # the 2026-07-22 precedent carried 236/369 = 0.64 per case
P["BACKLOG_DSD"]     = 0.30
P["P_HARM"]          = 0.000  # external-tracker disagreement branch: still closed, ECDC
P["HARM_MED"]        = 300.0  # 2026-12-23 carries 13 759 / 6 917 as of 21 December,
P["HARM_LSD"]        = 0.50   # which is this series' 2026-12-21 row to the unit.

# --- width calibration targets --------------------------------------------------------
# sd(log new) of the ORDINARY, UNCONDITIONED branch, by horizon.  Set from the realised
# error profile of this deliverable's own published runs and from their realised band
# coverage, both printed in SECTION H.  Over the 76 rows published from 2026-10-06 on,
# the realised error sd is cases 0.077 / 0.109 / 0.120 / 0.109 and deaths 0.125 / 0.149 /
# 0.165 / 0.148, and the bands OVER-COVER at every nominal level (nominal 50% covered
# 78.9%, nominal 80% covered 97.4%, nominal 90% covered 100.0%).  The case targets are
# therefore cut by about 10% from the 2026-12-22 run (0.110/0.124/0.140/0.166) and the
# death targets by about 5-7% (0.136/0.158/0.176/0.198).  They are NOT cut all the way
# to the realised sd, for two reasons: the 76 rows are heavily overlapping (each week's
# four horizons share one anchor and consecutive runs share windows), so the effective
# sample is a fraction of 76; and they all come from an unusually flat stretch - thirteen
# consecutive anchor-aligned weekly case totals inside 408-538 - in which a persistence
# forecast cannot miss by much.  The published bands therefore keep a deliberate
# prudence margin of roughly 1.2-1.4x the realised sd.
P["TGT_SD_CASES"]    = (0.098, 0.110, 0.124, 0.147)
P["TGT_SD_DEATHS"]   = (0.126, 0.147, 0.164, 0.185)
P["TGT_TOL"]         = 0.011  # assertion tolerance, achieved vs target

# --- command-line overrides -----------------------------------------------------------
WRITE = True
for a in sys.argv[1:]:
    if a == "--no-write":
        WRITE = False
    elif a.startswith("--npath="):
        P["NPATH"] = int(a.split("=", 1)[1]); WRITE = False
    elif "=" in a:
        k, v = a.split("=", 1)
        if k not in P:
            raise SystemExit("unknown parameter %r" % k)
        P[k] = type(P[k])(v) if not isinstance(P[k], tuple) else tuple(float(x) for x in v.split(","))
        WRITE = False

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CHECKS = []
def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    if not ok:
        print("  !! FAILED CHECK: %s  %s" % (name, detail))

D = dt.date.fromisoformat
ANCHOR = D(P["ANCHOR_DATE"])
FDATE  = D(P["FORECAST_DATE"])
HZ_DATES = [D("2027-01-03"), D("2027-01-10"), D("2027-01-17"), D("2027-01-24")]
BD   = int(P["BRIDGE_DAYS"])
WSTART = [1, BD + 1, BD + 8, BD + 15]
WEND   = [BD, BD + 7, BD + 14, BD + 21]
TMAX   = WEND[-1]
DFA    = [(h - ANCHOR).days for h in HZ_DATES]
HOLIDAYS = [D("2027-01-01")]   # New Year's Day.  Christmas IS the anchor date.

print("=" * 94)
print("NUMBERS FORECAST - DRC - 2026 Bundibugyo outbreak")
print("forecast_date %s   anchor_date %s (%s)   seed %d   paths %d"
      % (FDATE, ANCHOR, ANCHOR.strftime("%A"), P["SEED"], P["NPATH"]))
print("windows (days from anchor): %s" % "  ".join(
      "+%d %d..%d (%dd)" % (w + 1, WSTART[w], WEND[w], WEND[w] - WSTART[w] + 1) for w in range(4)))
print("=" * 94)

# ----------------------------------------------------------------------------------
# SECTION A - the reference series.  THE ONLY SOURCE OF CURRENT-OUTBREAK COUNTS.
# ----------------------------------------------------------------------------------
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
C, K = {}, {}
ROWDATES = []
for r in csv.DictReader(open(SERIES)):
    d = D(r["date"]); ROWDATES.append(d)
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        K[d] = int(r["national_cumulative_confirmed_deaths"])

check("series anchor is the last date reporting either confirmed metric",
      max(C) == ANCHOR and max(K) == ANCHOR,
      "max(C)=%s max(K)=%s" % (max(C), max(K)))
check("the series carries 2026-12-26 and 2026-12-27 ROWS but no confirmed values on "
      "either, which is why the anchor is 2026-12-25",
      all(D(x) in ROWDATES and D(x) not in C and D(x) not in K
          for x in ("2026-12-26", "2026-12-27")))
ANCHOR_C, ANCHOR_K = C[ANCHOR], K[ANCHOR]
check("anchor cumulative confirmed cases = 14001", ANCHOR_C == 14001, str(ANCHOR_C))
check("anchor cumulative confirmed deaths = 7066", ANCHOR_K == 7066, str(ANCHOR_K))
check("horizons are the first four Sundays after forecast_date",
      all(h.weekday() == 6 for h in HZ_DATES) and HZ_DATES[0] == FDATE + dt.timedelta(days=5))
check("days_from_anchor are 9/16/23/30", DFA == [9, 16, 23, 30], str(DFA))
check("the anchor is a Friday, so the +1 window is 9 days", ANCHOR.weekday() == 4 and BD == 9)
check("window ends line up with the horizon dates",
      all(ANCHOR + dt.timedelta(days=WEND[w]) == HZ_DATES[w] for w in range(4)))
ds_all = sorted(C)
check("the published cumulative series is non-decreasing (no downward revision ever)",
      all(C[ds_all[i]] >= C[ds_all[i - 1]] for i in range(1, len(ds_all)))
      and all(K[d] >= K[p] for p, d in zip(sorted(K)[:-1], sorted(K)[1:])))

def spread_daily(series):
    """Daily increments; a gap of n days is spread evenly over the n days it covers so
    that weekly aggregates are not distorted by a missed sitrep."""
    ds = sorted(series); out = {}
    for i in range(1, len(ds)):
        a, b = ds[i - 1], ds[i]
        gap = (b - a).days
        per = (series[b] - series[a]) / gap
        for j in range(1, gap + 1):
            out[a + dt.timedelta(days=j)] = per
    return out

dC, dK = spread_daily(C), spread_daily(K)
gaps = [str(d) for d in [ANCHOR - dt.timedelta(days=i) for i in range(120)] if d not in C]
print("\n[A] series 2026-05-14 .. %s   %d case rows, %d death rows" % (ANCHOR, len(C), len(K)))
print("    anchor: %d cumulative confirmed cases, %d cumulative confirmed deaths (CFR %.2f%%)"
      % (ANCHOR_C, ANCHOR_K, 100.0 * ANCHOR_K / ANCHOR_C))
print("    reporting gaps in the last 120 days: %s" % (", ".join(sorted(gaps)) or "none"))

# ----------------------------------------------------------------------------------
# SECTION A2 - the two gap rows, and the validation of the metadata reading
# ----------------------------------------------------------------------------------
META = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily_metadata.json")
MJ = json.load(open(META))
gapmeta = {}
for e in MJ.get("insp_gap_fallbacks", []) + [MJ.get("insp_fallback", {})]:
    if e and e.get("date"):
        v = e.get("values", {})
        if "national_cumulative_confirmed_cases" in v:
            gapmeta[e["date"]] = (float(v["national_cumulative_confirmed_cases"]),
                                  float(v.get("national_cumulative_confirmed_deaths", "nan")),
                                  v.get("national_suspected_cases_in_isolation", "-"),
                                  e.get("post_url", ""))
print("\n[A2] THE 2026-12-26 AND 2026-12-27 GAP ROWS")
print("     data/processed/DRC_numerical_data_daily_metadata.json records what the grid")
print("     parser read from the two sitreps whose confirmed values the non-decreasing")
print("     rule rejected:")
for ds in ("2026-12-26", "2026-12-27"):
    g = gapmeta.get(ds)
    print("       %s  cases %.0f  deaths %.0f  (suspects in isolation %s)  %s"
          % (ds, g[0], g[1], g[2], g[3]))
check("the metadata records 47/34 for 2026-12-26",
      gapmeta["2026-12-26"][:2] == (47.0, 34.0), str(gapmeta.get("2026-12-26")))
check("the metadata records 59/26 for 2026-12-27",
      gapmeta["2026-12-27"][:2] == (59.0, 26.0), str(gapmeta.get("2026-12-27")))
check("the published GAP_CASES/GAP_DEATHS parameters equal the metadata reading",
      tuple(P["GAP_CASES"]) == (gapmeta["2026-12-26"][0], gapmeta["2026-12-27"][0])
      and tuple(P["GAP_DEATHS"]) == (gapmeta["2026-12-26"][1], gapmeta["2026-12-27"][1]))

# The validation.  The 2026-12-22 run recorded the same parser event for 2026-12-19 and
# wrote the two numbers into its own parameter block.  Read them back out of that file
# and compare with what the completed series now says the 2026-12-19 increments were.
PRIORCODE = os.path.join(REPO, "reasoning", "code", "2026-12-22_numbers_model.py")
txt = open(PRIORCODE).read()
d19c = float(re.search(r'P\["DEC19_CASES"\]\s*=\s*([\d.]+)', txt).group(1))
d19d = float(re.search(r'P\["DEC19_DEATHS"\]\s*=\s*([\d.]+)', txt).group(1))
real19c = C[D("2026-12-19")] - C[D("2026-12-18")]
real19d = K[D("2026-12-19")] - K[D("2026-12-18")]
print("\n[A2] VALIDATION.  The previous run met the identical situation on 2026-12-19 and")
print("     recorded the parser's reading in reasoning/code/2026-12-22_numbers_model.py:")
print("       parser read for 2026-12-19:   %.0f cases, %.0f deaths" % (d19c, d19d))
print("       the series has since been completed, and its realised 2026-12-19")
print("       increments are:               %d cases, %d deaths" % (real19c, real19d))
print("     13 566 -> 13 637 is +%d and 6 800 -> 6 843 is +%d.  The parser is reading the"
      % (real19c, real19d))
print("     NEW counts of the day out of a changed grid.  One clean out-of-sample test,")
print("     passed exactly on both metrics.  P_GAPTRUE = %.2f (not 1.00: the 2026-12-26"
      % P["P_GAPTRUE"])
print("     parse also returned 229 suspects in isolation, far outside the recent")
print("     %d-%d range, so that day's grid read is demonstrably partly wrong)."
      % (min(int(v) for v in (846, 874, 890, 909, 929, 946, 1036, 1143)),
         max(int(v) for v in (846, 874, 890, 909, 929, 946, 1036, 1143))))
check("the 2026-12-19 parser reading EXACTLY equals the realised 2026-12-19 increments "
      "- this is the evidence that licenses conditioning on the 26/27 December values",
      (d19c, d19d) == (float(real19c), float(real19d)),
      "%s vs %s" % ((d19c, d19d), (real19c, real19d)))
GAPC = sum(P["GAP_CASES"]); GAPD = sum(P["GAP_DEATHS"])
print("     If the reading is right, 26-27 December together carried %.0f confirmed cases"
      % GAPC)
print("     and %.0f confirmed deaths, i.e. the cumulative series will show %d / %d on"
      % (GAPD, ANCHOR_C + GAPC, ANCHOR_K + GAPD))
print("     2026-12-27 once those two rows are completed.  THE ANCHOR DOES NOT MOVE: the")
print("     published series reports no cumulative confirmed value on either date, so")
print("     anchor_date stays 2026-12-25 and days_from_anchor stay 9/16/23/30.  The two")
print("     numbers enter only as a conditioning of the first two days of the +1 window.")

def wsum(dd, end, n=7):
    return sum(dd.get(end - dt.timedelta(days=i), 0.0) for i in range(n))

def logslope(v):
    n = len(v); y = [math.log(x) for x in v]; x = [-k for k in range(n)]
    mx = sum(x) / n; my = sum(y) / n
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)

def slope_se(v):
    """log-linear slope and its standard error, from the regression's own residuals."""
    n = len(v); y = [math.log(x) for x in v]; x = [-k for k in range(n)]
    mx = sum(x) / n; my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a0 = my - b * mx
    s2 = sum((c - (a0 + b * a)) ** 2 for a, c in zip(x, y)) / (n - 2)
    return b, math.sqrt(s2 / sxx)

NWKMAX = 15
WK_C = [wsum(dC, ANCHOR - dt.timedelta(days=7 * k)) for k in range(NWKMAX)]
WK_D = [wsum(dK, ANCHOR - dt.timedelta(days=7 * k)) for k in range(NWKMAX)]
print("\n[A] anchor-aligned (Friday) weekly totals, k=0 is the week ending at the anchor")
print("    k  week ending   new cases  new deaths  deaths/cases")
for k in range(13):
    print("    %2d  %s   %8.0f  %10.0f  %12.4f"
          % (k, ANCHOR - dt.timedelta(days=7 * k), WK_C[k], WK_D[k], WK_D[k] / WK_C[k]))
check("the four most recent weekly case totals are 435/408/490/414",
      [round(x) for x in WK_C[:4]] == [435, 408, 490, 414], str(WK_C[:4]))
check("the four most recent weekly death totals are 266/225/286/264",
      [round(x) for x in WK_D[:4]] == [266, 225, 286, 264], str(WK_D[:4]))
check("the trailing week is UP on the strike week (435 against 408), so the strike dip "
      "has partly unwound", WK_C[0] > WK_C[1])

print("\n[A] rolling 7-day totals ending each of the last 14 days (alignment-free view)")
for i in range(13, -1, -1):
    e = ANCHOR - dt.timedelta(days=i)
    c = sum(dC.get(e - dt.timedelta(days=j), 0.0) for j in range(7))
    k = sum(dK.get(e - dt.timedelta(days=j), 0.0) for j in range(7))
    print("    %s %s  cases %5.0f   deaths %5.0f   psi %.4f" % (e, e.strftime("%a"), c, k, k / c))

print("\n[A] fitted weekly log-slopes (%/week) by window length")
print("    window      4      5      6      8     10     12     14")
for nm, v in (("cases ", WK_C), ("deaths", WK_D)):
    print("    %s %s" % (nm, " ".join("%+6.2f" % (100 * logslope(v[:n])) for n in (4, 5, 6, 8, 10, 12, 14))))
print("    psi    %s" % " ".join("%+6.2f" % (100 * logslope([WK_D[i] / WK_C[i] for i in range(n)]))
                                 for n in (4, 5, 6, 8, 10, 12, 14)))
SLOPES = [logslope(WK_C[:n]) for n in (4, 5, 6, 8, 10, 12, 14)]
check("the fitted case slope is NEGATIVE at every window length for the SECOND run running",
      all(s < 0 for s in SLOPES))
SPREADF = max(abs(s) for s in SLOPES) / min(abs(s) for s in SLOPES)
MEDSLOPE = statistics.median(SLOPES)
PREV_SLOPES = [-0.0393, -0.0182, -0.0070, -0.0206, -0.0154, -0.0085, -0.0025]  # 2026-12-22 run
print("    median read %+.2f %%/week, against %+.2f %%/week at the 2026-12-18 anchor; the"
      % (100 * MEDSLOPE, 100 * statistics.median(PREV_SLOPES)))
print("    reads still span a factor of %.1f (15.9 a week ago), so the SIGN is settled but"
      % SPREADF)
print("    the MAGNITUDE is not.  The trend weights therefore go up only to %.2f in total,"
      % (P["W_GLM"] + P["W_WK"] + P["W_3WK"]))
print("    leaving persistence with the majority.  What changed is not the strength of the")
print("    signal - the central read is slightly WEAKER than a week ago - but its")
print("    cleanliness: a week ago the negative reads were contaminated by the strike days")
print("    of 15-17 December, and the whole of this trailing week is post-strike.")
check("the case reads still span more than a factor of five, which is why persistence "
      "keeps the majority of the weight", SPREADF > 5.0, "%.2f" % SPREADF)
check("the median case read is between -3 and 0 %/week",
      -0.03 < MEDSLOPE < 0.0, "%.5f" % MEDSLOPE)

last10c = [dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(9, -1, -1)]
last10d = [dK.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(9, -1, -1)]
print("\n[A] last 10 daily increments  cases  %s" % " ".join("%.0f" % x for x in last10c))
print("                              deaths %s" % " ".join("%.0f" % x for x in last10d))

print("\n[A] pooled psi over consecutive 3-week blocks (oldest -> newest)")
blocks = []
for a in (9, 6, 3, 0):
    c = sum(WK_C[a:a + 3]); d = sum(WK_D[a:a + 3]); blocks.append(d / c)
    print("    weeks k=%d..%d   deaths %4.0f / cases %4.0f = %.4f" % (a + 2, a, d, c, d / c))
check("pooled 3-week psi rises monotonically over the last 12 weeks",
      all(blocks[i] < blocks[i + 1] for i in range(3)), str(blocks))

# ----------------------------------------------------------------------------------
# SECTION B - reporting-artefact checks
# ----------------------------------------------------------------------------------
print("\n[B] REPORTING-ARTEFACT CHECKS")

dows = {i: [] for i in range(7)}
for i in range(P["DOW_NDAY"]):
    d = ANCHOR - dt.timedelta(days=i)
    if d in dC:
        dows[d.weekday()].append(dC[d])
mall = statistics.mean(v for vs in dows.values() for v in vs)
rawdow = {i: statistics.mean(dows[i]) / mall for i in range(7)}
dmp = {i: rawdow[i] ** P["DOW_DAMP"] for i in range(7)}
mm = statistics.mean(dmp.values())
DOW = {i: dmp[i] / mm for i in range(7)}
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("    day-of-week  raw    %s" % "  ".join("%s %.3f" % (names[i], rawdow[i]) for i in range(7)))
print("                 damped %s" % "  ".join("%s %.3f" % (names[i], DOW[i]) for i in range(7)))
check("damped DOW factors renormalise to mean 1",
      abs(statistics.mean(DOW.values()) - 1.0) < 1e-12)

a2 = statistics.mean([dC[ANCHOR - dt.timedelta(days=i)] / DOW[(ANCHOR - dt.timedelta(days=i)).weekday()]
                      for i in range(2)])
b5 = statistics.mean([dC[ANCHOR - dt.timedelta(days=i)] / DOW[(ANCHOR - dt.timedelta(days=i)).weekday()]
                      for i in range(2, 7)])
print("    tail: last-2 DOW-adjusted mean %.1f/day vs prior-5 %.1f/day -> ratio %.3f"
      % (a2, b5, a2 / b5))
check("the two-day tail is not strongly depressed at this anchor", a2 / b5 > 0.90,
      "%.3f" % (a2 / b5))

print("\n[B] THE STRIKES.  From data/context-summaries/context_summary.json and")
print("    data/npi-summaries/npi_summary.json (INSP daily reporting, 17-27 December):")
print("      * the strike of the RESPONSE PROVIDERS was lifted in the evening of 17")
print("        December, so the ENTIRE trailing week 19-25 December is post-strike;")
print("      * the points of control of Beni, Oicha and Mabalako (North Kivu) were still")
print("        on strike over bonuses unpaid for more than three months on 20 and 21")
print("        December - a points-of-ENTRY function, not case-finding;")
print("      * a strike of the infection-prevention supervisors of the Bas-Uele health")
print("        zones ran from 23 December and was still running on 27 December, and a")
print("        'timid' strike of the decontamination team at Oicha appears on 27")
print("        December.  Bas-Uele carries 13 of the outbreak's 14 001 confirmed cases,")
print("        so it cannot move the national count.")
print("    CONSEQUENCE: unlike the previous run, the trailing week is NOT discounted as a")
print("    strike artefact.  It is 435 against the strike week's 408.  The level")
print("    estimator of SECTION E treats it on its merits, with 38% of the weight.")
STRIKE_DAYS = [D("2026-12-15"), D("2026-12-16"), D("2026-12-17")]
mstrike = statistics.mean([dC[d] / DOW[d.weekday()] for d in STRIKE_DAYS])
mpost = statistics.mean([dC[ANCHOR - dt.timedelta(days=i)] / DOW[(ANCHOR - dt.timedelta(days=i)).weekday()]
                         for i in range(7)])
print("    DOW-adjusted mean of the three strike days %.1f/day against %.1f/day over the"
      % (mstrike, mpost))
print("    seven post-strike days of the trailing week - a %+.1f%% gap, i.e. the dip has"
      % (100 * (mstrike / mpost - 1)))
print("    unwound but the level has NOT rebounded above the pre-strike weeks.")
check("the three strike days are below the post-strike week", mstrike < mpost,
      "%.2f vs %.2f" % (mstrike, mpost))

DOWSUM = [sum(DOW[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(WSTART[w], WEND[w] + 1))
          for w in range(4)]
print("\n[B] DOW-weight of each window, in weeks: %s"
      % "  ".join("+%d %.4f" % (w + 1, DOWSUM[w] / 7.0) for w in range(4)))
print("    -> the +1 window carries %.4f weeks of exposure, NOT 1.0: it is 9 days and it"
      % (DOWSUM[0] / 7.0))
print("       contains TWO Saturdays and TWO Sundays.")
for w in range(1, 4):
    check("DOW sums to 7 over window +%d" % (w + 1), abs(DOWSUM[w] - 7.0) < 1e-9)
check("the +1 window carries more than one week of exposure", DOWSUM[0] > 7.0)

HOLW = [w for w in range(4)
        if any(ANCHOR + dt.timedelta(days=WSTART[w]) <= h <= ANCHOR + dt.timedelta(days=WEND[w])
               for h in HOLIDAYS)]
print("    publication calendar: Christmas Day IS the anchor (2026-12-25) and therefore")
print("    lies outside every window; New Year (2027-01-01) falls in the +1 window, so")
print("    the holiday width term is on +%s this run." % " and +".join(str(w + 1) for w in HOLW))
print("    The series contains two DRC national holidays - 30 June (Independence Day:")
print("    %.0f cases, against %.0f and %.0f on the days either side) and 1 August"
      % (dC[D("2026-06-30")], dC[D("2026-06-29")], dC[D("2026-07-01")]))
print("    (Parents' Day: %.0f, against %.0f and %.0f) - and NEITHER produced a reporting"
      % (dC[D("2026-08-01")], dC[D("2026-07-31")], dC[D("2026-08-02")]))
print("    dip.  Christmas Day itself reported %.0f confirmed cases, against a trailing"
      "\n    seven-day mean of %.1f.  There is therefore no basis for shifting a median"
      % (dC[ANCHOR], WK_C[0] / 7.0))
print("    down for the holiday; the risk enters as EXTRA WIDTH only (SD_HOLIDAY).")
check("the holiday window is +1 only this run", HOLW == [0], str(HOLW))
check("neither in-series national holiday produced a reporting dip",
      dC[D("2026-06-30")] > dC[D("2026-06-29")] and dC[D("2026-08-01")] > dC[D("2026-07-31")] * 0.9)
check("Christmas Day itself was not a low reporting day", dC[ANCHOR] > 0.80 * WK_C[0] / 7.0,
      "%.0f vs mean %.1f" % (dC[ANCHOR], WK_C[0] / 7.0))
print("    The one in-series precedent for a LOST row - 7 and 8 October, covered by the 9")
print("    October report - cost the series nothing: %d on 6 October to %d on 9 October is"
      % (C[D("2026-10-06")], C[D("2026-10-09")]))
print("    %.1f/day across the three days, against %.1f/day for the seven days before."
      % ((C[D("2026-10-09")] - C[D("2026-10-06")]) / 3.0,
         (C[D("2026-10-06")] - C[D("2026-09-29")]) / 7.0))
print("    And 2026-12-19, the previous run's lost row, was completed within the week at")
print("    exactly the value its sitrep carried.  A lost row defers counts; it does not")
print("    destroy them - which is also why the +1 cumulative target is unaffected by the")
print("    two rows that are blank today.")

print("\n[B] BACKLOGS AND REVISIONS.  One comparable event in 32 weeks: 2026-07-22, +369")
print("    cases and +236 deaths in a single day, an empirical rate of %.3f/week."
      % (1.0 / 32.0))
print("    P_BACKLOG_WK = %.3f, scaled by window length: %s" % (P["P_BACKLOG_WK"],
      "  ".join("+%d %.4f" % (w + 1, P["P_BACKLOG_WK"] * (WEND[w] - WSTART[w] + 1) / 7.0)
                for w in range(4))))
print("    The cumulative series has never been revised downward in %d rows (asserted)."
      % len(C))

# ----------------------------------------------------------------------------------
# SECTION C - in-repo laboratory throughput, used only as a consistency check
# ----------------------------------------------------------------------------------
# Daily (positives, samples) for NEW samples from living suspects, as quoted in the
# repository's own extracted summaries (data/context-summaries/context_summary.json and
# data/npi-summaries/npi_summary.json, INSP daily provincial tables).  ONLY counts are
# used.  Nothing about how a sample is handled, processed or analysed is used anywhere.
NK_NEW = [("2026-12-20", 31, 112), ("2026-12-21", 20, 112), ("2026-12-25", 23, 178),
          ("2026-12-26", 16, 96), ("2026-12-27", 25, 117)]
NK_TOTAL_ANALYSED = [("2026-12-22", 321), ("2026-12-23", 309), ("2026-12-24", 315),
                     ("2026-12-25", 287), ("2026-12-26", 230), ("2026-12-27", 208)]
print("\n[C] North Kivu, NEW samples from living suspects (positives / samples), and the")
print("    province's total samples ANALYSED per day.  North Kivu carries about 60% of")
print("    new national confirmations.")
for ds, pos, n in NK_NEW:
    inc = dC.get(D(ds))
    print("      %s  %3d / %3d new samples = %5.1f%%   (series increment %s)"
          % (ds, pos, n, 100.0 * pos / n, ("%3.0f" % inc) if inc is not None else "blank row"))
print("    total analysed per day: %s"
      % "  ".join("%s %d" % (ds[5:], n) for ds, n in NK_TOTAL_ANALYSED))
r_pre = 0.125   # 13-19 December block, as computed by the 2026-12-22 run from the same tables
r_now = sum(p for _, p, _ in NK_NEW) / sum(n for _, _, n in NK_NEW)
print("    new-sample positivity 20-27 December = %.1f%%, against %.1f%% over 13-19"
      % (100 * r_now, 100 * r_pre))
print("    December and 9.8% on 11-12 December (both computed by the 2026-12-22 run from")
print("    the same INSP tables).  Positivity is RISING on a shrinking denominator.")
print("    Throughput fell from %d analysed on 25 December to %d on 26 and %d on 27,"
      % (NK_TOTAL_ANALYSED[3][1], NK_TOTAL_ANALYSED[4][1], NK_TOTAL_ANALYSED[5][1]))
print("    i.e. -%.0f%% across the Christmas days, while new-sample positivity went 13%% ->"
      % (100 * (1 - NK_TOTAL_ANALYSED[5][1] / NK_TOTAL_ANALYSED[3][1])))
print("    17% -> 21%.  TWO CONSEQUENCES, and they point in opposite directions:")
print("      (a) the flat-to-falling confirmed counts are at least partly an")
print("          ASCERTAINMENT effect, which argues AGAINST a large negative trend read")
print("          - hence the trend weights stay a minority at %.2f;"
      % (P["W_GLM"] + P["W_WK"] + P["W_3WK"]))
print("      (b) specifically, the 26-27 December deficit that the conditioning pins")
print("          (%.0f cases over two days) coincides with the lowest throughput of the"
      % GAPC)
print("          month, so it is partly DEFERRED counting - hence GAP_INFORM = %.2f and"
      % P["GAP_INFORM"])
print("          not 1.00 (SECTION A2).")
check("North Kivu new-sample positivity is higher over 20-27 December than over 13-19",
      r_now > r_pre, "%.4f vs %.4f" % (r_now, r_pre))
check("North Kivu testing throughput fell across the Christmas days",
      NK_TOTAL_ANALYSED[5][1] < NK_TOTAL_ANALYSED[3][1])
G_LAB = 0.0
print("    No growth read is taken from this table: INSP has published no single national")
print("    positives/samples line since 5 December, so there are still no two comparable")
print("    national blocks.  W_LAB stays %.2f." % P["W_LAB"])
check("W_LAB is zero", P["W_LAB"] == 0.0)

# ----------------------------------------------------------------------------------
# SECTION D - growth reads
# ----------------------------------------------------------------------------------
def poisson_glm(dd, nday):
    """Poisson GLM log(mu) = a + b*(t/7) + log(DOW), IRLS; returns b and the
    quasi-Poisson dispersion."""
    days = [ANCHOR - dt.timedelta(days=i) for i in range(nday)][::-1]
    y = [dd.get(d, 0.0) for d in days]
    t = [(d - ANCHOR).days / 7.0 for d in days]
    off = [math.log(DOW[d.weekday()]) for d in days]
    a, b = math.log(sum(y) / len(y)), 0.0
    for _ in range(80):
        S = [0.0, 0.0]; H = [[0.0, 0.0], [0.0, 0.0]]
        for yi, ti, oi in zip(y, t, off):
            mu = math.exp(a + b * ti + oi); r = yi - mu
            S[0] += r; S[1] += r * ti
            H[0][0] += mu; H[0][1] += mu * ti; H[1][0] += mu * ti; H[1][1] += mu * ti * ti
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        da = (H[1][1] * S[0] - H[0][1] * S[1]) / det
        db = (-H[1][0] * S[0] + H[0][0] * S[1]) / det
        a += da; b += db
        if abs(da) + abs(db) < 1e-13:
            break
    chi = sum((yi - math.exp(a + b * ti + oi)) ** 2 / math.exp(a + b * ti + oi)
              for yi, ti, oi in zip(y, t, off))
    return b, chi / (len(y) - 2)

print("\n[D] Poisson GLM on daily counts, by window length (%/week)")
for nd in (28, 42, 56):
    bc, dpc = poisson_glm(dC, nd); bd, dpd = poisson_glm(dK, nd)
    print("    %2dd  cases %+6.3f (dispersion %.2f)   deaths %+6.3f (dispersion %.2f)"
          % (nd, 100 * bc, dpc, 100 * bd, dpd))

G_GLM_C, DISP_C = poisson_glm(dC, P["GLM_NDAY"])
G_GLM_D, DISP_D = poisson_glm(dK, P["GLM_NDAY"])
G_WK_C = logslope(WK_C[:P["LEVEL_NWK"]])
G_WK_D = logslope(WK_D[:P["LEVEL_NWK"]])
A3C, B3C = sum(WK_C[0:3]), sum(WK_C[3:6])
A3D, B3D = sum(WK_D[0:3]), sum(WK_D[3:6])
G_3WK_C = math.log(A3C / B3C) / 3.0
G_3WK_D = math.log(A3D / B3D) / 3.0

W_BASE = 1.0 - P["W_GLM"] - P["W_WK"] - P["W_3WK"] - P["W_LAB"]
G_CASES = P["W_GLM"] * G_GLM_C + P["W_WK"] * G_WK_C + P["W_3WK"] * G_3WK_C + P["W_LAB"] * G_LAB
G_DEATHS_BLEND = P["W_GLM"] * G_GLM_D + P["W_WK"] * G_WK_D + P["W_3WK"] * G_3WK_D
check("growth weights sum to 1",
      abs(W_BASE + P["W_GLM"] + P["W_WK"] + P["W_3WK"] + P["W_LAB"] - 1.0) < 1e-12)
check("persistence carries the majority of the weight", W_BASE > 0.5, "%.3f" % W_BASE)

print("\n[D] GROWTH READS FOR CASES (%/week)")
print("    read                                   value   weight")
print("    G_BASE  persistence                   %+6.3f    %.2f" % (0.0, W_BASE))
print("    G_GLM   %d-day Poisson GLM             %+6.3f    %.2f   (quasi-Poisson dispersion %.2f)"
      % (P["GLM_NDAY"], 100 * G_GLM_C, P["W_GLM"], DISP_C))
print("    G_WK    %d trailing weekly totals      %+6.3f    %.2f" % (P["LEVEL_NWK"], 100 * G_WK_C, P["W_WK"]))
print("    G_3WK   %.0f -> %.0f over 3 weeks (%+.2f%%) %+6.3f    %.2f"
      % (B3C, A3C, 100 * (A3C / B3C - 1), 100 * G_3WK_C, P["W_3WK"]))
print("    G_LAB   testing denominator           %+6.3f    %.2f   <- DROPPED (SECTION C)"
      % (100 * G_LAB, P["W_LAB"]))
print("    -> G_CASES = %+.4f %%/week   (2026-12-22 run: -0.329; 2026-12-15 run: +0.099)"
      % (100 * G_CASES))
print("\n[D] the same three reads for deaths: GLM %+.3f, 6-week %+.3f, 3-week %+.3f"
      % (100 * G_GLM_D, 100 * G_WK_D, 100 * G_3WK_D))
print("    -> direct deaths blend %+.4f %%/week (used only as a cross-check)" % (100 * G_DEATHS_BLEND))

print("\n[D] lag kernel check: cross-correlation of the 7-day-smoothed logs, last 100 days")
sm = {}
for i in range(100):
    d = ANCHOR - dt.timedelta(days=i)
    sc = sum(dC.get(d - dt.timedelta(days=j), 0.0) for j in range(7))
    sk = sum(dK.get(d - dt.timedelta(days=j), 0.0) for j in range(7))
    if sc > 0 and sk > 0:
        sm[i] = (math.log(sc), math.log(sk))
def corr(lag):
    xs = [sm[i + lag][0] for i in sorted(sm) if i + lag in sm]
    ys = [sm[i][1] for i in sorted(sm) if i + lag in sm]
    mx = sum(xs) / len(xs); my = sum(ys) / len(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return num / den
cors = [corr(l) for l in range(4)]
print("    lag 0..3: %s" % "  ".join("%.3f" % c for c in cors))
check("the death/case cross-correlation still peaks at lag 0 and decays",
      cors[0] == max(cors), str([round(c, 3) for c in cors]))

print("\n[D] psi = weekly confirmed deaths / weekly confirmed cases")
PSI_ALL = [WK_D[k] / WK_C[k] for k in range(NWKMAX)]
print("    last 14 weekly values: %s" % " ".join("%.3f" % x for x in PSI_ALL[:14]))
shr = []
for nw in P["PSI_WINDOWS"]:
    n = int(nw)
    b, se = slope_se(PSI_ALL[:n])
    s = max(0.0, min(P["PSI_SHRINK_MAX"], 1.0 - (se * se) / (b * b))) if b else 0.0
    shr.append(b * s)
    print("    n=%2d  raw %+6.3f %%/wk   SE %.3f   t %+5.2f   EB shrink %.3f  ->  %+6.3f %%/wk"
          % (n, 100 * b, 100 * se, b / se, s, 100 * b * s))
G_PSI = P["PSI_SHRINK_MUL"] * sum(shr) / len(shr)
G_DEATHS = G_CASES + G_PSI
print("    G_PSI = mean of the shrunk slopes = %+.4f %%/week   (2026-12-22 run: +1.3040)"
      % (100 * G_PSI))
print("    -> G_DEATHS = G_CASES + G_PSI = %+.4f %%/week" % (100 * G_DEATHS))
print("    cross-check against the direct deaths blend %+.4f: gap %+.3f points/week"
      % (100 * G_DEATHS_BLEND, 100 * (G_DEATHS - G_DEATHS_BLEND)))
check("implied and directly blended death growth agree within 1.5 points/week",
      abs(G_DEATHS - G_DEATHS_BLEND) < 0.015, "%.4f" % (G_DEATHS - G_DEATHS_BLEND))
check("G_CASES is within 1 point/week of flat", abs(G_CASES) < 0.01, "%.5f" % G_CASES)
check("G_PSI is positive - the death/case ratio is still drifting up", G_PSI > 0,
      "%.5f" % G_PSI)

# ----------------------------------------------------------------------------------
# SECTION E - the level at the anchor
# ----------------------------------------------------------------------------------
def level(dd, g):
    """EWMA of the trailing weekly totals, each de-trended to the anchor with the
    metric's OWN projected weekly growth g."""
    tot = [wsum(dd, ANCHOR - dt.timedelta(days=7 * k)) for k in range(P["LEVEL_NWK"])]
    y = [math.log(v) for v in tot]
    w = [0.5 ** (k / P["LEVEL_HALFLIFE"]) for k in range(P["LEVEL_NWK"])]
    L = math.exp(sum(wi * (yi + P["DETREND_ON"] * g * k)
                     for wi, yi, k in zip(w, y, range(P["LEVEL_NWK"]))) / sum(w))
    return L, tot, w

L0C, totC, wts = level(dC, G_CASES)
L0D, totD, _   = level(dK, G_DEATHS)
PSI0 = L0D / L0C
print("\n[E] LEVEL AT THE ANCHOR  (EWMA of %d weekly totals, half-life %.1f weeks, each"
      % (P["LEVEL_NWK"], P["LEVEL_HALFLIFE"]))
print("    de-trended to the anchor with that metric's OWN projected growth rate)")
print("    weights  %s   (sum %.4f)" % (" ".join("%.4f" % x for x in wts), sum(wts)))
print("    cases  totals %s  de-trended at %+.4f%%/wk -> L0_CASES  = %.2f/week = %.3f/day"
      % (" ".join("%.0f" % x for x in totC), 100 * G_CASES, L0C, L0C / 7))
print("    deaths totals %s  de-trended at %+.4f%%/wk -> L0_DEATHS = %.2f/week = %.3f/day"
      % (" ".join("%.0f" % x for x in totD), 100 * G_DEATHS, L0D, L0D / 7))
print("    psi0 = L0_DEATHS / L0_CASES = %.4f" % PSI0)
print("    (trailing week %.4f, 3-week pooled %.4f, 6-week pooled %.4f, 12-week pooled %.4f)"
      % (WK_D[0] / WK_C[0], sum(WK_D[:3]) / sum(WK_C[:3]),
         sum(WK_D[:6]) / sum(WK_C[:6]), sum(WK_D[:12]) / sum(WK_C[:12])))
for nm, L0, WK in (("cases", L0C, WK_C), ("deaths", L0D, WK_D)):
    print("    %-6s L0 / trailing week = %.4f;  L0 / 2-week mean = %.4f;  L0 / 3-week mean "
          "= %.4f" % (nm, L0 / WK[0], L0 / (sum(WK[:2]) / 2.0), L0 / (sum(WK[:3]) / 3.0)))
check("L0_CASES within 15% of the trailing week", abs(L0C / WK_C[0] - 1) < 0.15,
      "%.4f" % (L0C / WK_C[0]))
check("L0_DEATHS within 15% of the trailing week", abs(L0D / WK_D[0] - 1) < 0.15,
      "%.4f" % (L0D / WK_D[0]))
check("L0_CASES is within 3% of the trailing THREE-week mean - the level estimator is "
      "essentially three-week persistence, not an extrapolation",
      abs(L0C / (sum(WK_C[:3]) / 3.0) - 1) < 0.03, "%.4f" % (L0C / (sum(WK_C[:3]) / 3.0)))
POOL6 = sum(WK_D[:6]) / sum(WK_C[:6])
check("psi0 sits between the 6-week pooled ratio and the trailing week's ratio",
      POOL6 <= PSI0 <= WK_D[0] / WK_C[0], "%.4f" % PSI0)

# ----------------------------------------------------------------------------------
# SECTION F - the central path
# ----------------------------------------------------------------------------------
PHI = P["PHI"]; lnPHI = math.log(PHI) if PHI < 1.0 else -1e-12
BASE = [0.0] * (TMAX + 1)
for t in range(1, TMAX + 1):
    BASE[t] = (L0C / 7.0) * math.exp(G_CASES * (PHI ** (t / 7.0) - 1.0) / lnPHI) \
              * DOW[(ANCHOR + dt.timedelta(days=t)).weekday()]
PSIT = [0.0] * (TMAX + 1)
for t in range(1, TMAX + 1):
    PSIT[t] = PSI0 * math.exp(G_PSI * (PHI ** (t / 7.0) - 1.0) / lnPHI)
PRE = {}
for j in range(7):
    d = ANCHOR - dt.timedelta(days=j)
    PRE[-j] = P["PREANCHOR_RAW_W"] * dC.get(d, L0C / 7.0) \
              + (1 - P["PREANCHOR_RAW_W"]) * (L0C / 7.0) * DOW[d.weekday()]

def death_window(lam, w, lo=None):
    s = 0.0
    for t in range(lo or WSTART[w], WEND[w] + 1):
        acc = 0.0
        for j, lw in enumerate(P["LAG"]):
            tt = t - j
            acc += lw * (lam[tt] if tt >= 1 else PRE[tt])
        s += PSIT[t] * acc
    return s

CENTRAL_C = [sum(BASE[WSTART[w]:WEND[w] + 1]) for w in range(4)]
CENTRAL_D = [death_window(BASE, w) for w in range(4)]
print("\n[F] CENTRAL PATH, UNCONDITIONED (deterministic, before any shock or conditioning)")
print("    instantaneous case growth at week w = G_CASES * PHI^w:  %s"
      % "  ".join("%+.3f%%" % (100 * G_CASES * PHI ** w) for w in range(1, 5)))
print("    instantaneous psi  growth at week w = G_PSI   * PHI^w:  %s"
      % "  ".join("%+.3f%%" % (100 * G_PSI * PHI ** w) for w in range(1, 5)))
print("    horizon  window                 days   new cases   new deaths   deaths/cases")
for w in range(4):
    s = ANCHOR + dt.timedelta(days=WSTART[w]); e = ANCHOR + dt.timedelta(days=WEND[w])
    print("    +%d       %s..%s   %2d   %9.1f   %10.1f   %12.4f"
          % (w + 1, s, e, WEND[w] - WSTART[w] + 1, CENTRAL_C[w], CENTRAL_D[w],
             CENTRAL_D[w] / CENTRAL_C[w]))
# What the conditioning does to the +1 window, deterministically.
CONDC = GAPC + sum(BASE[3:BD + 1])
BASE_COND = list(BASE)
BASE_COND[1], BASE_COND[2] = P["GAP_CASES"][0], P["GAP_CASES"][1]
CONDD = GAPD + death_window(BASE_COND, 0, lo=3)
print("    CONDITIONED on the metadata reading, the +1 window becomes")
print("      cases  %.0f (observed 26-27 Dec) + %.1f (simulated 28 Dec-3 Jan) = %.1f"
      % (GAPC, sum(BASE[3:BD + 1]), CONDC))
print("      deaths %.0f (observed 26-27 Dec) + %.1f (simulated 28 Dec-3 Jan) = %.1f"
      % (GAPD, CONDD - GAPD, CONDD))
print("    The two observed days carry %.1f cases against the %.1f the unconditioned path"
      % (GAPC, BASE[1] + BASE[2]))
print("    expects for them (%+.1f%%) and %.1f deaths against %.1f (%+.1f%%)."
      % (100 * (GAPC / (BASE[1] + BASE[2]) - 1), GAPD,
         death_window(BASE, 0, lo=1) - death_window(BASE, 0, lo=3),
         100 * (GAPD / (death_window(BASE, 0, lo=1) - death_window(BASE, 0, lo=3)) - 1)))
print("    Published +1 medians are a %.2f/%.2f mixture of the two." % (P["P_GAPTRUE"], 1 - P["P_GAPTRUE"]))
R9C = sum(dC[ANCHOR - dt.timedelta(days=i)] for i in range(BD))
R9D = sum(dK[ANCHOR - dt.timedelta(days=i)] for i in range(BD))
R21C = sum(dC[ANCHOR - dt.timedelta(days=i)] for i in range(21))
R21D = sum(dK[ANCHOR - dt.timedelta(days=i)] for i in range(21))
print("    reality check 1: the %d days ENDING at the anchor reported %.0f cases and %.0f"
      % (BD, R9C, R9D))
print("    deaths; the unconditioned central +1 path is %.1f and %.1f (%+.1f%%, %+.1f%%)."
      % (CENTRAL_C[0], CENTRAL_D[0], 100 * (CENTRAL_C[0] / R9C - 1), 100 * (CENTRAL_D[0] / R9D - 1)))
print("    reality check 2: the 21 days ending at the anchor ran %.2f cases and %.2f deaths"
      % (R21C / 21.0, R21D / 21.0))
print("    a day; %d days at that rate would be %.1f and %.1f - the central +1 path is"
      % (BD, R21C / 21.0 * BD, R21D / 21.0 * BD))
print("    %+.1f%% and %+.1f%% against THAT benchmark."
      % (100 * (CENTRAL_C[0] / (R21C / 21.0 * BD) - 1),
         100 * (CENTRAL_D[0] / (R21D / 21.0 * BD) - 1)))
check("central case path per day is within 15% of the three-week daily rate",
      all(0.85 * R21C / 21.0 < CENTRAL_C[w] / (WEND[w] - WSTART[w] + 1) < 1.15 * R21C / 21.0
          for w in range(4)))
check("the unconditioned +1 case total is within 4% of three-week persistence",
      abs(CENTRAL_C[0] / (R21C / 21.0 * BD) - 1) < 0.04,
      "%.4f" % (CENTRAL_C[0] / (R21C / 21.0 * BD)))
check("the +1 central case total exceeds the +2 total (9 days vs 7)",
      CENTRAL_C[0] > CENTRAL_C[1])
check("conditioning lowers the +1 central case path", CONDC < CENTRAL_C[0])

# ----------------------------------------------------------------------------------
# SECTION G - backtest of the point rule with THIS run's 9/7/7/7 window structure
# ----------------------------------------------------------------------------------
def backtest(dd, gmul, start, nwk=None, hl=None):
    nwk = nwk or P["LEVEL_NWK"]; hl = hl or P["LEVEL_HALFLIFE"]
    res = {h: [] for h in range(4)}; n = 0; o = D(start)
    while o <= ANCHOR - dt.timedelta(days=TMAX):
        tot = [wsum(dd, o - dt.timedelta(days=7 * k)) for k in range(nwk)]
        if min(tot) > 0:
            b = logslope(tot); y = [math.log(v) for v in tot]
            w = [0.5 ** (k / hl) for k in range(nwk)]
            L = math.exp(sum(wi * (yi + gmul * b * k) for wi, yi, k in zip(w, y, range(nwk))) / sum(w))
            g = gmul * b; row = []
            for h in range(4):
                obs = sum(dd.get(o + dt.timedelta(days=t), 0.0)
                          for t in range(WSTART[h], WEND[h] + 1))
                pred = sum((L / 7.0) * math.exp(g * (PHI ** (t / 7.0) - 1) / lnPHI)
                           * DOW[(o + dt.timedelta(days=t)).weekday()]
                           for t in range(WSTART[h], WEND[h] + 1))
                row.append(math.log(obs / pred) if obs > 0 else None)
            if all(x is not None for x in row):
                for h in range(4):
                    res[h].append(row[h])
                n += 1
        o += dt.timedelta(days=1)
    return res, n

print("\n[G] BACKTEST of the point rule with the 9/7/7/7 windows of this run")
print("    (bias = log(observed/predicted); 'gmul' multiplies the metric's own fitted")
print("    six-week slope in BOTH the level de-trending and the projection.)")
GMUL_C = G_CASES / G_WK_C if abs(G_WK_C) > 1e-9 else float("nan")
GMUL_D = G_DEATHS / G_WK_D if abs(G_WK_D) > 1e-9 else float("nan")
print("    This run's own rule is equivalent to gmul = %.2f for cases and %.2f for deaths."
      % (GMUL_C, GMUL_D))
BT = {}
for start in ("2026-09-01", "2026-10-01", "2026-10-20"):
    print("    origins from %s" % start)
    for nm, dd in (("cases", dC), ("deaths", dK)):
        for gmul in (0.0, 0.3, 0.45, 0.7, 1.0):
            res, n = backtest(dd, gmul, start)
            bias = [statistics.mean(res[h]) for h in range(4)]
            rmse = [math.sqrt(sum(x * x for x in res[h]) / len(res[h])) for h in range(4)]
            BT[(start, nm, gmul)] = (bias, rmse, n)
            print("      %-6s gmul=%.2f n=%2d  bias %s   rmse %s   (mean rmse %.3f)"
                  % (nm, gmul, n, " ".join("%+.3f" % x for x in bias),
                     " ".join("%.3f" % x for x in rmse), sum(rmse) / 4))
for st in ("2026-09-01", "2026-10-01", "2026-10-20"):
    check("in sample %s a flat projection beats the full six-week slope on mean rmse (cases)" % st,
          sum(BT[(st, "cases", 0.0)][1]) < sum(BT[(st, "cases", 1.0)][1]))
print("    -> cases: flat still has the lowest rmse at every horizon in every sample, and")
print("       its bias is mildly NEGATIVE in the recent samples, i.e. a flat rule has")
print("       over-predicted.  G_CASES = %+.3f %%/week carries part of that and the"
      % (100 * G_CASES))
print("       regime mixture carries the rest as width.")
print("    level-window sweep (cases, flat, origins from 2026-09-01, mean rmse over 4 horizons)")
BESTLV = None
for nwk in (4, 6, 8, 10):
    for hl in (1.0, 1.6, 3.0):
        r, n = backtest(dC, 0.0, "2026-09-01", nwk=nwk, hl=hl)
        m = sum(math.sqrt(sum(x * x for x in r[h]) / len(r[h])) for h in range(4)) / 4
        if BESTLV is None or m < BESTLV[0]:
            BESTLV = (m, nwk, hl)
        print("      LEVEL_NWK=%2d HALFLIFE=%.1f  n=%2d  mean rmse %.4f" % (nwk, hl, n, m))
r, _ = backtest(dC, 0.0, "2026-09-01")
mnow = sum(math.sqrt(sum(x * x for x in r[h]) / len(r[h])) for h in range(4)) / 4
print("      -> best %.4f at NWK=%d HL=%.1f; this run's setting gives %.4f, a %.1f%% gap."
      % (BESTLV[0], BESTLV[1], BESTLV[2], mnow, 100 * (mnow / BESTLV[0] - 1)))
check("the chosen level window is within 3% of the backtest optimum",
      mnow / BESTLV[0] - 1 < 0.03, "%.4f" % (mnow / BESTLV[0]))

# ----------------------------------------------------------------------------------
# SECTION H - scoring of this deliverable's own previous runs
# ----------------------------------------------------------------------------------
QKEYS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QPCT = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

def pct_of(obs, vals):
    if obs <= vals[0]:
        return 5.0 * min(1.0, obs / max(vals[0], 1e-9))
    if obs >= vals[-1]:
        return 100.0
    for i in range(len(vals) - 1):
        if vals[i] <= obs <= vals[i + 1]:
            if vals[i + 1] == vals[i]:
                return QPCT[i]
            return QPCT[i] + (QPCT[i + 1] - QPCT[i]) * (obs - vals[i]) / (vals[i + 1] - vals[i])
    return 50.0

SCORED, PARTIAL = [], []
for f in sorted(glob.glob(os.path.join(REPO, "forecasts", "numbers", "*_full.csv"))):
    run = os.path.basename(f)[:10]
    for r in csv.DictReader(open(f)):
        if r["type"] != "new" or "lo80" not in r:
            continue
        hd = D(r["horizon_date"])
        prev = D(r["anchor_date"]) if r["horizon"] == "+1" else hd - dt.timedelta(days=7)
        dd = dC if r["metric"] == "cases" else dK
        nd = (hd - prev).days
        vals = [float(r[k]) for k in QKEYS]
        if hd <= ANCHOR:
            obs = sum(dd.get(prev + dt.timedelta(days=i), 0.0) for i in range(1, nd + 1))
            SCORED.append(dict(run=run, metric=r["metric"], hz=r["horizon"], obs=obs, hzdate=hd,
                               med=float(r["median"]), pct=pct_of(obs, vals),
                               err=math.log(max(obs, 1) / max(float(r["median"]), 1)), vals=vals))
        elif prev < ANCHOR < hd:
            seen = [prev + dt.timedelta(days=i) for i in range(1, nd + 1)
                    if prev + dt.timedelta(days=i) <= ANCHOR]
            allp = [prev + dt.timedelta(days=i) for i in range(1, nd + 1)]
            share = sum(DOW[d.weekday()] for d in seen) / sum(DOW[d.weekday()] for d in allp)
            obs = sum(dd.get(d, 0.0) for d in seen)
            PARTIAL.append(dict(run=run, metric=r["metric"], hz=r["horizon"], nseen=len(seen),
                                nd=nd, share=share, obs=obs, scaled=obs / share,
                                med=float(r["median"]), pct=pct_of(obs / share, vals),
                                err=math.log((obs / share) / float(r["median"])), vals=vals))

print("\n[H] THE PREVIOUS RUN (2026-12-22, anchor 2026-12-18).  Its +1 horizon is")
print("    2026-12-27 over a 9-day window 19-27 December.  The series reports 19-25")
print("    December (7 of 9 days); the metadata reading supplies the other two.")
P22 = {}
for x in sorted([y for y in PARTIAL if y["run"] == "2026-12-22"], key=lambda y: y["metric"]):
    P22[x["metric"]] = x
    print("    %-6s %s  %d of %d days reported (DOW share %.4f)  observed %4.0f -> rescaled %6.1f"
          % (x["metric"], x["hz"], x["nseen"], x["nd"], x["share"], x["obs"], x["scaled"]))
    print("            published median %4.0f, 90%% band %4.0f-%4.0f  -> percentile %.0f, "
          "log error %+.3f" % (x["med"], x["vals"][0], x["vals"][18], x["pct"], x["err"]))
print("    Using the metadata reading INSTEAD of the DOW rescaling, the full 9-day window is")
FULL22 = {}
for met, gap in (("cases", GAPC), ("deaths", GAPD)):
    x = P22[met]
    full = x["obs"] + gap
    FULL22[met] = dict(full=full, pct=pct_of(full, x["vals"]),
                       err=math.log(full / x["med"]), med=x["med"], vals=x["vals"])
    print("    %-6s observed 19-25 Dec %4.0f + metadata 26-27 Dec %3.0f = %4.0f  against a"
          % (met, x["obs"], gap, full))
    print("            published median of %4.0f  ->  percentile %.0f, log error %+.3f"
          % (x["med"], FULL22[met]["pct"], FULL22[met]["err"]))
print("    and the implied cumulative on 2026-12-27 is %d cases / %d deaths against"
      % (C[D("2026-12-18")] + FULL22["cases"]["full"], K[D("2026-12-18")] + FULL22["deaths"]["full"]))
print("    published +1 cumulative medians of 14 132 and 7 128.")
check("the 2026-12-22 run's +1 cases row lands inside its own 50% band on the "
      "metadata-completed window",
      FULL22["cases"]["vals"][4] <= FULL22["cases"]["full"] <= FULL22["cases"]["vals"][14],
      "%.0f" % FULL22["cases"]["full"])
check("the 2026-12-22 run's +1 deaths row lands inside its own 50% band likewise",
      FULL22["deaths"]["vals"][4] <= FULL22["deaths"]["full"] <= FULL22["deaths"]["vals"][14],
      "%.0f" % FULL22["deaths"]["full"])

print("\n[H] all partially observable rows at this anchor (window straddles %s)" % ANCHOR)
for x in sorted(PARTIAL, key=lambda y: (y["run"], y["metric"], y["hz"])):
    print("    %s %-6s %s  %d/%d days  observed %4.0f -> %6.1f  median %4.0f  pct %3.0f  "
          "err %+.3f" % (x["run"], x["metric"], x["hz"], x["nseen"], x["nd"], x["obs"],
                         x["scaled"], x["med"], x["pct"], x["err"]))

print("\n[H] the rows that became FULLY observable this week (windows ending 2026-12-20 or")
print("    2026-12-25 - i.e. that the previous run could not score)")
NEWROWS = [x for x in SCORED if x["hzdate"] > D("2026-12-18")]
for x in sorted(NEWROWS, key=lambda y: (y["metric"], y["hzdate"], y["run"])):
    print("    %s %-6s %s  window ending %s  observed %4.0f  median %4.0f  pct %3.0f  err %+.3f"
          % (x["run"], x["metric"], x["hz"], x["hzdate"], x["obs"], x["med"], x["pct"], x["err"]))
check("at least eight rows became newly scorable this week", len(NEWROWS) >= 8, str(len(NEWROWS)))

print("\n[H] mean percentile of the observation, by run (all fully observable 'new' rows)")
for run in sorted(set(x["run"] for x in SCORED)):
    s = [x for x in SCORED if x["run"] == run]
    print("    %s  n=%2d  mean percentile %5.1f   mean log error %+.3f"
          % (run, len(s), statistics.mean(x["pct"] for x in s),
             statistics.mean(x["err"] for x in s)))

print("\n[H] realised error profile by metric and horizon (runs from 2026-10-06 on)")
REAL = {}
sub = [x for x in SCORED if x["run"] >= "2026-10-06"]
for met in ("cases", "deaths"):
    for i, hz in enumerate(("+1", "+2", "+3", "+4")):
        s = [x for x in sub if x["hz"] == hz and x["metric"] == met]
        if not s:
            continue
        e = [x["err"] for x in s]
        REAL[(met, i)] = statistics.pstdev(e)
        print("    %-6s %s n=%d  bias %+.3f  sd %.3f  rmse %.3f"
              % (met, hz, len(s), statistics.mean(e), statistics.pstdev(e),
                 math.sqrt(sum(x * x for x in e) / len(e))))
dall = [x["err"] for x in sub if x["metric"] == "deaths"]
call = [x["err"] for x in sub if x["metric"] == "cases"]
print("    pooled bias: cases %+.3f (n=%d), deaths %+.3f (n=%d)"
      % (statistics.mean(call), len(call), statistics.mean(dall), len(dall)))
check("the case centre is unbiased to within 3 log points", abs(statistics.mean(call)) < 0.03,
      "%.4f" % statistics.mean(call))

print("\n[H] pooled band coverage of the published runs from 2026-10-06 on (n=%d rows)" % len(sub))
for nom, (li, hi) in [(10, (8, 10)), (20, (7, 11)), (30, (6, 12)), (40, (5, 13)),
                      (50, (4, 14)), (60, (3, 15)), (70, (2, 16)), (80, (1, 17)), (90, (0, 18))]:
    cov = sum(1 for x in sub if x["vals"][li] <= x["obs"] <= x["vals"][hi]) / len(sub)
    print("    nominal %2d%% -> covered %5.1f%%" % (nom, 100 * cov))
cov50 = sum(1 for x in sub if x["vals"][4] <= x["obs"] <= x["vals"][14]) / len(sub)
print("    -> the 50%% band still over-covers (%.1f%%), which is why the +2..+4 targets are"
      % (100 * cov50))
print("       trimmed again and the +1 target is trimmed too.")

# ----------------------------------------------------------------------------------
# SECTION I - the joint predictive distribution
# ----------------------------------------------------------------------------------
print("\n[I] SIMULATION: %d paths, seed %d" % (P["NPATH"], P["SEED"]))
random.seed(P["SEED"])
rnd, gauss, gammav = random.random, random.gauss, random.gammavariate
SD_OFF, SD_RW, SD_REP, SD_HOL = P["SD_OFFSET"], P["SD_RW"], P["SD_REPORT"], P["SD_HOLIDAY"]
GREG, PCTL, PEXP = P["G_REGIME"], P["P_CONTROL"], P["P_EXPANSION"]
PSI_SP, PSI_WK = P["PSI_SPREAD"], P["PSI_WALK"]
NBC, NBD = P["NB_CASES"], P["NB_DEATHS"]
BMED, BLSD, BDFR, BDSD = (P["BACKLOG_MED"], P["BACKLOG_LSD"],
                          P["BACKLOG_DFRAC"], P["BACKLOG_DSD"])
PBK = [P["P_BACKLOG_WK"] * (WEND[w] - WSTART[w] + 1) / 7.0 for w in range(4)]
PHM, HMED, HLSD = P["P_HARM"], P["HARM_MED"], P["HARM_LSD"]
LAGK = P["LAG"]
N = P["NPATH"]
PGT, GINF = P["P_GAPTRUE"], P["GAP_INFORM"]
GC1, GC2 = P["GAP_CASES"]; GD1, GD2 = P["GAP_DEATHS"]
GAPC2, GAPD2 = GC1 + GC2, GD1 + GD2
ISHOL = [1.0 if w in HOLW else 0.0 for w in range(4)]
WIDX = [0] * (TMAX + 1)
for w in range(4):
    for t in range(WSTART[w], WEND[w] + 1):
        WIDX[t] = w
WMID = [(WSTART[w] + WEND[w]) / 2.0 for w in range(4)]

# Likelihood variance of the two conditioned days, in logs: Poisson term 1/obs plus the
# extra-Poisson term, the gamma shape being scaled to a 2-day window (NB * 2/7).
LVC = 1.0 / GAPC2 + 1.0 / (NBC * 2.0 / 7.0)
LVD = 1.0 / GAPD2 + 1.0 / (NBD * 2.0 / 7.0)
print("    conditioning: P_GAPTRUE %.2f, GAP_INFORM %.2f; two-day log-likelihood sd"
      % (PGT, GINF))
print("    %.4f (cases) and %.4f (deaths)" % (math.sqrt(LVC), math.sqrt(LVD)))

newC = [[0] * N for _ in range(4)]
newD = [[0] * N for _ in range(4)]
cumC = [[0] * N for _ in range(4)]
cumD = [[0] * N for _ in range(4)]
WT   = [1.0] * N
ISCOND = [False] * N
ordC = [[] for _ in range(4)]      # ordinary, UNCONDITIONED branch - width calibration
ordD = [[] for _ in range(4)]
t0 = time.time()
lam = [0.0] * (TMAX + 1)
ncond = 0
for p in range(N):
    e0 = gauss(0.0, SD_OFF)
    u = rnd()
    greg = GREG if u < PEXP else (-GREG if u < PEXP + PCTL else 0.0)
    rw = 0.0; shift = [0.0] * 4
    for w in range(4):
        rw += gauss(0.0, SD_RW)
        shift[w] = rw + gauss(0.0, SD_REP) + (gauss(0.0, SD_HOL) if ISHOL[w] else 0.0)
    harm_w = int(rnd() * 4) if (PHM > 0 and rnd() < PHM) else -1
    for t in range(1, TMAX + 1):
        lam[t] = BASE[t] * math.exp(e0 * t / 7.0
                                    + greg * (t - BD) / 7.0 * (t > BD)
                                    + shift[WIDX[t]])
    cond = rnd() < PGT
    ISCOND[p] = cond
    if cond:
        ncond += 1
        # likelihood of the two observed days under THIS path, discounted by GAP_INFORM
        mu2c = lam[1] + lam[2]
        mu2d = PSIT[1] * sum(LAGK[j] * (lam[1 - j] if 1 - j >= 1 else PRE[1 - j]) for j in range(7)) \
             + PSIT[2] * sum(LAGK[j] * (lam[2 - j] if 2 - j >= 1 else PRE[2 - j]) for j in range(7))
        ll = -((math.log(GAPC2 / mu2c)) ** 2) / (2 * LVC) \
             - ((math.log(GAPD2 / mu2d)) ** 2) / (2 * LVD)
        WT[p] = math.exp(GINF * ll)
        lam[1] = GC1; lam[2] = GC2          # pin the two days for the kernel and the sums
    accC = 0; accD = 0
    for w in range(4):
        lo = WSTART[w]
        fixC = 0; fixD = 0
        if cond and w == 0:
            # the two observed days are NOT re-sampled: they carry no forecast noise
            fixC = int(GAPC2); fixD = int(GAPD2); lo = 3
        cw = 0.0; dw = 0.0
        for t in range(lo, WEND[w] + 1):
            cw += lam[t]
            a = 0.0
            for j in range(7):
                tt = t - j
                a += LAGK[j] * (lam[tt] if tt >= 1 else PRE[tt])
            dw += PSIT[t] * a
        dw *= math.exp(gauss(0.0, PSI_SP) * WMID[w] / 7.0 + gauss(0.0, PSI_WK))
        plain = True
        if rnd() < PBK[w]:
            b = BMED * math.exp(gauss(0.0, BLSD))
            cw += b
            dw += BDFR * b * math.exp(gauss(0.0, BDSD))
            plain = False
        if w == harm_w:
            dw += HMED * math.exp(gauss(0.0, HLSD))
        g = gammav(NBC, 1.0 / NBC); m = cw * g
        vc = max(0, int(round(gauss(m, math.sqrt(m))))) + fixC
        g = gammav(NBD, 1.0 / NBD); m = dw * g
        vd = max(0, int(round(gauss(m, math.sqrt(m))))) + fixD
        newC[w][p] = vc; newD[w][p] = vd
        accC += vc; accD += vd
        cumC[w][p] = ANCHOR_C + accC
        cumD[w][p] = ANCHOR_K + accD
        if plain and not cond:
            ordC[w].append(vc)
            if w != harm_w:
                ordD[w].append(vd)
print("    done in %.1f s;  %d of %d paths conditioned (%.1f%%)"
      % (time.time() - t0, ncond, N, 100.0 * ncond / N))
# Normalise the importance weights WITHIN the conditioned branch so that the branch
# keeps exactly its share of the sample.  Unconditioned paths keep weight 1.
csum = sum(WT[p] for p in range(N) if ISCOND[p])
ccount = sum(1 for p in range(N) if ISCOND[p])
if ccount:
    scale = ccount / csum
    for p in range(N):
        if ISCOND[p]:
            WT[p] *= scale
WSUM = sum(WT)
print("    importance weights: mean %.4f, min %.4f, max %.4f, effective sample size %.0f"
      % (WSUM / N, min(WT), max(WT), WSUM ** 2 / sum(w * w for w in WT)))
check("the importance weights are well behaved (ESS above 70% of N)",
      WSUM ** 2 / sum(w * w for w in WT) > 0.70 * N,
      "%.0f of %d" % (WSUM ** 2 / sum(w * w for w in WT), N))

print("\n[I] achieved sd(log new) of the ORDINARY, UNCONDITIONED branch vs target")
print("    metric hz   achieved   target   diff")
for met, arr, tgt in (("cases", ordC, P["TGT_SD_CASES"]), ("deaths", ordD, P["TGT_SD_DEATHS"])):
    for w in range(4):
        if len(arr[w]) < 2:
            # only possible under an override that conditions every path (P_GAPTRUE=1);
            # the published run always keeps a 1-P_GAPTRUE unconditioned branch.
            print("    %-6s +%d     (no unconditioned ordinary paths under this override)"
                  % (met, w + 1))
            continue
        a = statistics.pstdev([math.log(max(x, 1)) for x in arr[w]])
        print("    %-6s +%d     %.4f    %.3f   %+.4f" % (met, w + 1, a, tgt[w], a - tgt[w]))
        check("achieved sd within tolerance, %s +%d" % (met, w + 1),
              abs(a - tgt[w]) <= P["TGT_TOL"], "%.4f vs %.3f" % (a, tgt[w]))
print("    PUBLISHED sd (all branches, weighted - this is what the CSV bands show):")
def wsd(vals, wts):
    lv = [math.log(max(x, 1)) for x in vals]
    W = sum(wts); m = sum(w * x for w, x in zip(wts, lv)) / W
    return math.sqrt(sum(w * (x - m) ** 2 for w, x in zip(wts, lv)) / W)
for met, arr in (("cases", newC), ("deaths", newD)):
    print("    %-6s %s" % (met, "  ".join("+%d %.4f" % (w + 1, wsd(arr[w], WT)) for w in range(4))))
print("    The +1 band is NARROWER than the +1 target because on %.0f%% of paths two of"
      % (100 * PGT))
print("    its nine days are pinned to the metadata reading.  That narrowing IS the")
print("    forecast using the extra information; it is not a calibration choice.")

# ----------------------------------------------------------------------------------
# SECTION J - marginal quantiles and the CSV
# ----------------------------------------------------------------------------------
def wquantile(vals, wts, pct):
    """Weighted empirical quantile with linear interpolation on the mid-rank CDF."""
    pairs = sorted(zip(vals, wts))
    W = sum(wts); target = pct / 100.0 * W
    cum = 0.0; prevV = pairs[0][0]
    for v, w in pairs:
        F = cum + w
        if F >= target:
            if F == cum:
                return float(v)
            frac = (target - cum) / w
            return prevV + (v - prevV) * frac if frac < 1.0 else float(v)
        cum = F; prevV = v
    return float(pairs[-1][0])

QC = {}
for met, newA, cumA in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for w in range(4):
        QC[(met, "new", w)] = [int(round(wquantile(newA[w], WT, p))) for p in QPCT]
        QC[(met, "cumulative", w)] = [int(round(wquantile(cumA[w], WT, p))) for p in QPCT]

# Impose exactly, at every quantile, the identity that holds on every path at +1:
# cumulative(+1) = anchor + new(+1).
for met, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_K)):
    QC[(met, "cumulative", 0)] = [anc + x for x in QC[(met, "new", 0)]]
for key in list(QC):
    v = QC[key]
    for i in range(1, len(v)):
        if v[i] < v[i - 1]:
            v[i] = v[i - 1]
for met, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_K)):
    for w in range(4):
        v = QC[(met, "cumulative", w)]
        for i in range(len(v)):
            if v[i] < anc:
                v[i] = anc
            if w > 0 and v[i] < QC[(met, "cumulative", w - 1)][i]:
                v[i] = QC[(met, "cumulative", w - 1)][i]

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
          "horizon", "horizon_date"] + QKEYS
ROWS = []
for met in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for w in range(4):
            ROWS.append([P["FORECAST_DATE"], P["ANCHOR_DATE"], str(DFA[w]), "DRC",
                         met, typ, "+%d" % (w + 1), HZ_DATES[w].isoformat()]
                        + [str(x) for x in QC[(met, typ, w)]])
ORDER = [("cases", "new"), ("cases", "cumulative"), ("deaths", "new"), ("deaths", "cumulative")]
ROWS.sort(key=lambda r: (ORDER.index((r[4], r[5])), int(r[6][1:])))

print("\n[J] MEDIAN TRAJECTORY")
print("    horizon  date        days  new cases  cum cases   new deaths  cum deaths   CFR")
print("    anchor   %s     -          -     %6d           -      %6d   %.2f%%"
      % (ANCHOR, ANCHOR_C, ANCHOR_K, 100.0 * ANCHOR_K / ANCHOR_C))
for w in range(4):
    nc = QC[("cases", "new", w)][9]; cc = QC[("cases", "cumulative", w)][9]
    nd = QC[("deaths", "new", w)][9]; cd = QC[("deaths", "cumulative", w)][9]
    print("    +%d       %s   %2d  %9d  %6d   %10d      %6d   %.2f%%"
          % (w + 1, HZ_DATES[w], WEND[w] - WSTART[w] + 1, nc, cc, nd, cd, 100.0 * cd / cc))
print("    SENSLINE G_CASES %+0.4f G_PSI %+0.4f L0C %.2f L0D %.2f PSI0 %.4f "
      "newC %d %d %d %d newD %d %d %d %d cumC4 %d cumD4 %d"
      % (100 * G_CASES, 100 * G_PSI, L0C, L0D, PSI0,
         QC[("cases", "new", 0)][9], QC[("cases", "new", 1)][9],
         QC[("cases", "new", 2)][9], QC[("cases", "new", 3)][9],
         QC[("deaths", "new", 0)][9], QC[("deaths", "new", 1)][9],
         QC[("deaths", "new", 2)][9], QC[("deaths", "new", 3)][9],
         QC[("cases", "cumulative", 3)][9], QC[("deaths", "cumulative", 3)][9]))

print("\n[J] 90% intervals for the window increments")
for met in ("cases", "deaths"):
    L0 = L0C if met == "cases" else L0D
    for w in range(4):
        v = QC[(met, "new", w)]
        nd_ = WEND[w] - WSTART[w] + 1
        wk = nd_ / 7.0
        print("    %-6s +%d  %4d .. %4d  (median %4d, ratio %.3f; per day %.1f / %.1f / %.1f;"
              % (met, w + 1, v[0], v[18], v[9], v[18] / max(v[0], 1),
                 v[0] / nd_, v[9] / nd_, v[18] / nd_))
        print("              sustained %+.1f%%/wk .. %+.1f%%/wk against L0 = %.1f/week)"
              % (100 * math.log(v[0] / (L0 * wk)) / (DFA[w] / 7.0),
                 100 * math.log(v[18] / (L0 * wk)) / (DFA[w] / 7.0), L0))
print("    for reference, the last 13 anchor-aligned weekly totals ran %.0f..%.0f for cases"
      % (min(WK_C[:13]), max(WK_C[:13])))
print("    and %.0f..%.0f for deaths." % (min(WK_D[:13]), max(WK_D[:13])))

# ----------------------------------------------------------------------------------
# SECTION K - self-checks and output
# ----------------------------------------------------------------------------------
check("16 data rows", len(ROWS) == 16, str(len(ROWS)))
ref = os.path.join(REPO, "forecasts", "numbers", "2026-12-22_full.csv")
if os.path.exists(ref):
    check("header byte-identical to the 2026-12-22 run",
          open(ref).readline().strip() == ",".join(HEADER))
for r in ROWS:
    v = [int(x) for x in r[8:]]
    check("ordering holds, %s %s %s" % (r[4], r[5], r[6]), all(v[i] <= v[i + 1] for i in range(18)))
    check("non-negative, %s %s %s" % (r[4], r[5], r[6]), all(x >= 0 for x in v))
    check("days_from_anchor consistent, %s %s %s" % (r[4], r[5], r[6]),
          int(r[2]) == (D(r[7]) - ANCHOR).days)
    check("country is DRC, %s %s %s" % (r[4], r[5], r[6]), r[3] == "DRC")
    check("forecast_date is 2026-12-29, %s %s %s" % (r[4], r[5], r[6]), r[0] == "2026-12-29")
    check("anchor_date is 2026-12-25, %s %s %s" % (r[4], r[5], r[6]), r[1] == "2026-12-25")
for met, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_K)):
    c1 = QC[(met, "cumulative", 0)]; n1 = QC[(met, "new", 0)]
    check("+1 cumulative = anchor + +1 new at every quantile (%s)" % met,
          all(c1[i] == anc + n1[i] for i in range(19)))
    for w in range(4):
        check("cumulative >= anchor at every quantile (%s +%d)" % (met, w + 1),
              all(x >= anc for x in QC[(met, "cumulative", w)]))
        if w:
            check("cumulative non-decreasing across horizons (%s +%d)" % (met, w + 1),
                  all(a <= b for a, b in zip(QC[(met, "cumulative", w - 1)],
                                             QC[(met, "cumulative", w)])))
check("days_from_anchor are 9/16/23/30 in the CSV",
      sorted(set(int(r[2]) for r in ROWS)) == [9, 16, 23, 30])
check("the +1 window is 9 days and +2..+4 are 7 days",
      [WEND[w] - WSTART[w] + 1 for w in range(4)] == [9, 7, 7, 7])
check("median cumulative cases at +4 exceed the anchor",
      QC[("cases", "cumulative", 3)][9] > ANCHOR_C)
check("median CFR stays inside 45-55%",
      0.45 < QC[("deaths", "cumulative", 3)][9] / QC[("cases", "cumulative", 3)][9] < 0.55)
check("interval width grows with horizon, cases",
      all(QC[("cases", "new", w)][18] / QC[("cases", "new", w)][0]
          < QC[("cases", "new", w + 1)][18] / QC[("cases", "new", w + 1)][0] for w in range(3)))
check("interval width grows with horizon, deaths",
      all(QC[("deaths", "new", w)][18] / QC[("deaths", "new", w)][0]
          < QC[("deaths", "new", w + 1)][18] / QC[("deaths", "new", w + 1)][0] for w in range(3)))
check("the +1 median cumulative cases exceed the metadata-implied 2026-12-27 cumulative",
      QC[("cases", "cumulative", 0)][9] > ANCHOR_C + GAPC)
check("the +1 median cumulative deaths exceed the metadata-implied 2026-12-27 cumulative",
      QC[("deaths", "cumulative", 0)][9] > ANCHOR_K + GAPD)

OUT = os.path.join(REPO, "forecasts", "numbers", "2026-12-29_full.csv")
if WRITE:
    with open(OUT, "w", newline="") as fh:
        wtr = csv.writer(fh, lineterminator="\n")
        wtr.writerow(HEADER)
        for r in ROWS:
            wtr.writerow(r)
    print("\n[K] written %s" % OUT)
else:
    print("\n[K] --no-write: nothing written")

nfail = sum(1 for _, ok, _ in CHECKS if not ok)
print("\n[K] %d self-checks run, %d failed" % (len(CHECKS), nfail))
for n_, ok, d_ in CHECKS:
    if not ok:
        print("      FAILED: %s %s" % (n_, d_))
if nfail:
    sys.exit(1)
print("=" * 94)
