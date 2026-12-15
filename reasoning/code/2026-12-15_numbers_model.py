#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.
Reported CONFIRMED cases and CONFIRMED deaths, DRC only.

forecast_date 2026-12-15   anchor_date 2026-12-12  (a SATURDAY)
horizons      the first four Sundays strictly after the forecast date:
              +1 2026-12-20 (8d), +2 2026-12-27 (15d), +3 2027-01-03 (22d), +4 2027-01-10 (29d)
              so the +1 bridging interval is EIGHT days and +2..+4 are seven days each.
              The +2 window spans Christmas and the +3 window spans New Year.

Outputs
  forecasts/numbers/2026-12-15_full.csv          16 rows, 27-column schema
Reasoning
  reasoning/2026-12-15_numbers-forecast-full.md

Pure standard library, no network, deterministic (seed below).  Every value in the
published CSV is produced by this script; no forecast number is typed in by hand.
Every judgement call is a named parameter in SECTION P with the evidence it rests on.

Usage
  python3 reasoning/code/2026-12-15_numbers_model.py                # published run
  python3 reasoning/code/2026-12-15_numbers_model.py --no-write     # compute only
  python3 reasoning/code/2026-12-15_numbers_model.py W_3WK=0        # override any P-parameter
  python3 reasoning/code/2026-12-15_numbers_model.py --npath=40000  # faster, non-published
"""

import csv, datetime as dt, glob, math, os, random, statistics, sys, time

# ----------------------------------------------------------------------------------
# SECTION P - PARAMETERS.  Every judgement call in the forecast is one of these.
# ----------------------------------------------------------------------------------
P = {}

# --- frame (fixed by the pipeline runtime contract; not judgement calls) -----------
P["FORECAST_DATE"]   = "2026-12-15"
P["ANCHOR_DATE"]     = "2026-12-12"   # verified against the series below
P["SEED"]            = 20261215
P["NPATH"]           = 200000         # Monte-Carlo paths of the joint predictive law
P["BRIDGE_DAYS"]     = 8              # length of the +1 window: 2026-12-13 .. 2026-12-20

# --- level estimator ---------------------------------------------------------------
# L0 = exponentially weighted mean of the trailing LEVEL_NWK weekly totals, each
# de-trended to the anchor with THAT METRIC'S OWN projected weekly growth rate
# (G_CASES for cases, G_DEATHS for deaths), so the level and the projection use the
# same trend by construction.  This REPLACES the 2026-12-08 run's DETREND_MUL =
# G_CASES / G_WK_C, which is undefined at this anchor: the six-week fitted case slope
# is -0.022 %/week, essentially zero, so that ratio explodes and its clamp would bind
# arbitrarily.  DETREND_ON = 0 turns de-trending off entirely (see the sensitivity
# table) - it moves L0_CASES by -0.1 % and L0_DEATHS by -2.3 %.
P["LEVEL_NWK"]       = 6
P["LEVEL_HALFLIFE"]  = 1.6            # weeks; 38% of the weight on the trailing week
P["DETREND_ON"]      = 1.0

# --- growth blend for cases --------------------------------------------------------
# Four reads.  W_BASE (persistence, growth = 0) is the residual weight.
# The fitted case slope STILL has no stable sign at the new anchor:
#   4wk -0.75, 5wk -0.29, 6wk -0.02, 8wk -1.48, 10wk -0.41, 12wk +0.32, 14wk -0.60 %/wk,
#   and the Poisson GLM gives -0.50 (28d), -0.01 (42d), -1.61 (56d) %/wk, while the
#   three-week aggregate has turned POSITIVE (+2.58 % over three weeks).
#   (a) this script's own backtest (SECTION G): a flat projection has the lowest rmse
#       at every horizon in both the full and the recent sample, and is nearly
#       unbiased in the recent sample;
#   (b) CDC CFA's 2026-11-02 scenario assessment (re-checked 2026-12-15, unchanged):
#       reported cases "may have stabilized ... but this is uncertain";
#   (c) the external rolling-origin evaluation of this outbreak put optimal ensemble
#       weight 0.8-0.9 on a recent-increment baseline for confirmed cases.
# Weights are carried over UNCHANGED from the 2026-12-08 and 2026-12-01 runs, so the
# blend moves only because the reads themselves moved.
P["W_GLM"]           = 0.14   # 42-day quasi-Poisson GLM on daily counts, damped DOW
P["W_WK"]            = 0.08   # log-linear fit to the 6 trailing weekly totals
P["W_3WK"]           = 0.12   # 3-week aggregate vs the preceding 3-week aggregate
P["W_LAB"]           = 0.00   # testing-denominator read - DROPPED, see SECTION C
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
# the regression's own residuals.  Unchanged rule from the 2026-12-08 run, which this
# week's scoring vindicated (SECTION H).
P["PSI_WINDOWS"]     = (6.0, 8.0, 10.0, 12.0, 14.0)
P["PSI_SHRINK_MAX"]  = 1.00   # cap on the empirical-Bayes shrink
P["PSI_SHRINK_MUL"]  = 1.00   # extra multiplier on the averaged shrunk slope (1 = none)
# Lag kernel: cross-correlation of the 7-day-smoothed logs over the last 100 days peaks
# at lag 0 (r = 0.683) and decays monotonically (0.626, 0.558, 0.476 at 1, 2, 3 days) -
# what the series looks like when a large share of confirmed deaths are community
# deaths confirmed post mortem, so one event enters both series on the same day.
P["LAG"]             = (0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01)
# Pre-anchor case intensity fed to the kernel.  The last two reported days (53 cases /
# 30 deaths and 52 / 23) give death ratios 0.57 and 0.44 against a 0.58 baseline, i.e.
# the second is low but neither is extreme, so the raw reported days keep half the
# weight, as in the two previous runs.
P["PREANCHOR_RAW_W"] = 0.50

# --- width: continuous terms --------------------------------------------------------
# Calibrated in SECTION I so that the ORDINARY-branch sd(log new) matches the targets
# below, which are set from the realised error profile of this deliverable's own runs.
P["SD_OFFSET"]       = 0.0235  # persistent per-path log-rate offset, enters as eps0*(t/7)
P["SD_RW"]           = 0.047  # undamped random-walk step on the log level, one per window
P["SD_REPORT"]       = 0.047  # publication shock, one per window, independent
P["SD_HOLIDAY"]      = 0.030  # EXTRA publication shock applied to the +2 and +3 windows,
                              # which span Christmas (2026-12-25) and New Year
                              # (2027-01-01).  See SECTION B: the two national holidays
                              # inside the series (30 June, 1 August) produced no
                              # reporting dip, so this is width, NOT a median shift.
P["G_REGIME"]        = 0.028  # +-%/week regime shift switched on after the first window
P["P_CONTROL"]       = 0.27   # P(regime shift downward)
P["P_EXPANSION"]     = 0.27   # P(regime shift upward) - symmetric: evidence pulls both ways
P["PSI_SPREAD"]      = 0.020  # persistent per-path psi offset
P["PSI_WALK"]        = 0.092  # per-window psi innovation; the observed weekly log-sd of
                              # the death/case ratio over 12 weeks is 0.094
P["NB_CASES"]        = 245.0  # gamma shape; weekly CV = sqrt(1/mu + 1/NB) = 7.9% at mu=456
P["NB_DEATHS"]       = 293.0  # weekly CV = 8.5% at mu=265

# --- width: discrete branches --------------------------------------------------------
# Reconciliation / backlog dump landing in one window.  Base rate: one comparable event
# in 30 weeks of this outbreak (2026-07-22, +369 cases and +236 deaths in a single day)
# = 0.033/week.  Raised by half this run because INSP reports on EVERY day from 6 to 12
# December that a harmonisation and reconciliation of the national database with the
# Ituri and Tshopo provincial bases is under way with a validation meeting still to be
# held, and states that "the figures currently published for Ituri and Tshopo may still
# be revised"; ECDC's 10 December update repeats that DRC data are under review and
# harmonisation.  BACKLOG_DSD lets the death share of such an event vary, because the
# reconciliation is explicitly about deaths (493 Ituri deaths still unallocated).
P["P_BACKLOG"]       = 0.050
P["BACKLOG_MED"]     = 130.0
P["BACKLOG_LSD"]     = 0.65
P["BACKLOG_DFRAC"]   = 0.60   # the 2026-07-22 precedent carried 236/369 = 0.64 per case
P["BACKLOG_DSD"]     = 0.30   # lognormal spread on that death share
# The 2026-12-08 run carried a separate deaths-only P_HARM branch for the Africa CDC /
# ECDC harmonised Ituri death track (+314).  THAT DISAGREEMENT HAS CLOSED: ECDC's
# 2026-12-10 update carries 12 956 confirmed cases and 6 445 confirmed deaths for DRC
# as of 9 December, which is exactly this series' 2026-12-08 row, and its provincial
# breakdown sums to the same national totals.  The branch is therefore removed, and the
# remaining revision risk is carried by P_BACKLOG above.
P["P_HARM"]          = 0.000
P["HARM_MED"]        = 300.0
P["HARM_LSD"]        = 0.50

# --- width calibration targets --------------------------------------------------------
# sd(log new) of the ORDINARY branch (no backlog), by horizon.  Derivation: start from
# the 2026-12-08 run's targets - cases (0.108, 0.125, 0.145, 0.172), deaths (0.135,
# 0.160, 0.182, 0.205) - which this week's scoring validated at +1 (the observation
# landed at the 45th percentile for cases and the 55th for deaths), then trim every
# cell by about 2% because pooled band coverage over the 60 scorable rows from
# 2026-10-06 on is still generous (nominal 50% covered 73.3%, 80% covered 96.7%, 90%
# covered 100%).  The trim is deliberately small: only two rows issued since the
# 2026-12-01 narrowing have been scorable, and an active data reconciliation (SECTION
# P, P_BACKLOG) is a live source of width.  For reference the realised error sd of the
# published runs from 2026-10-06 on, n = 9/8/7/6 rows per cell, is
# cases 0.083 / 0.119 / 0.134 / 0.124 and deaths 0.134 / 0.163 / 0.187 / 0.170; every
# target sits at or above it except deaths +4, where the realised cell (n=6) sits
# implausibly below deaths +3.
P["TGT_SD_CASES"]    = (0.106, 0.123, 0.142, 0.169)
P["TGT_SD_DEATHS"]   = (0.132, 0.157, 0.178, 0.201)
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
HZ_DATES = [D("2026-12-20"), D("2026-12-27"), D("2027-01-03"), D("2027-01-10")]
BD   = int(P["BRIDGE_DAYS"])
WSTART = [1, BD + 1, BD + 8, BD + 15]
WEND   = [BD, BD + 7, BD + 14, BD + 21]
TMAX   = WEND[-1]
DFA    = [(h - ANCHOR).days for h in HZ_DATES]
HOLIDAYS = [D("2026-12-25"), D("2027-01-01")]   # Christmas and New Year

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
for r in csv.DictReader(open(SERIES)):
    d = D(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        K[d] = int(r["national_cumulative_confirmed_deaths"])

check("series anchor is the last reported date", max(C) == ANCHOR and max(K) == ANCHOR,
      "max(C)=%s max(K)=%s" % (max(C), max(K)))
ANCHOR_C, ANCHOR_K = C[ANCHOR], K[ANCHOR]
check("anchor cumulative confirmed cases = 13210", ANCHOR_C == 13210, str(ANCHOR_C))
check("anchor cumulative confirmed deaths = 6598", ANCHOR_K == 6598, str(ANCHOR_K))
check("horizons are the first four Sundays after forecast_date",
      all(h.weekday() == 6 for h in HZ_DATES) and HZ_DATES[0] == FDATE + dt.timedelta(days=5))
check("days_from_anchor are 8/15/22/29", DFA == [8, 15, 22, 29], str(DFA))
check("the anchor is a Saturday, so the +1 window is 8 days", ANCHOR.weekday() == 5 and BD == 8)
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
print("\n[A] anchor-aligned (Saturday) weekly totals, k=0 is the week ending at the anchor")
print("    k  week ending   new cases  new deaths  deaths/cases")
for k in range(13):
    print("    %2d  %s   %8.0f  %10.0f  %12.4f"
          % (k, ANCHOR - dt.timedelta(days=7 * k), WK_C[k], WK_D[k], WK_D[k] / WK_C[k]))
check("the four most recent weekly case totals are 452/440/497/445",
      [round(x) for x in WK_C[:4]] == [452, 440, 497, 445], str(WK_C[:4]))
check("the four most recent weekly death totals are 266/276/246/242",
      [round(x) for x in WK_D[:4]] == [266, 276, 246, 242], str(WK_D[:4]))

print("\n[A] fitted weekly log-slopes (%/week) by window length")
print("    window      4      5      6      8     10     12     14")
for nm, v in (("cases ", WK_C), ("deaths", WK_D)):
    print("    %s %s" % (nm, " ".join("%+6.2f" % (100 * logslope(v[:n])) for n in (4, 5, 6, 8, 10, 12, 14))))
print("    psi    %s" % " ".join("%+6.2f" % (100 * logslope([WK_D[i] / WK_C[i] for i in range(n)]))
                                 for n in (4, 5, 6, 8, 10, 12, 14)))
check("the fitted case slope changes sign across window lengths (hence a large W_BASE)",
      max(logslope(WK_C[:n]) for n in (4, 5, 6, 8, 10, 12, 14)) > 0 >
      min(logslope(WK_C[:n]) for n in (4, 5, 6, 8, 10, 12, 14)))
check("the fitted psi slope is positive at EVERY window length",
      all(logslope([WK_D[i] / WK_C[i] for i in range(n)]) > 0 for n in (4, 5, 6, 8, 10, 12, 14)))
check("the fitted deaths slope is positive at EVERY window length",
      all(logslope(WK_D[:n]) > 0 for n in (4, 5, 6, 8, 10, 12, 14)))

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

l2 = sum(dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2)) / 2.0
p5 = sum(dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2, 7)) / 5.0
a2 = statistics.mean([dC[ANCHOR - dt.timedelta(days=i)] / DOW[(ANCHOR - dt.timedelta(days=i)).weekday()]
                      for i in range(2)])
b5 = statistics.mean([dC[ANCHOR - dt.timedelta(days=i)] / DOW[(ANCHOR - dt.timedelta(days=i)).weekday()]
                      for i in range(2, 7)])
print("    tail: last-2 mean %.1f/day vs prior-5 mean %.1f/day -> RAW ratio %.3f" % (l2, p5, l2 / p5))
print("          the last two days are Friday and Saturday, the two LIGHTEST reporting")
print("          days (damped factors %.3f and %.3f), so the day-of-week-adjusted ratio"
      % (DOW[4], DOW[5]))
print("          is %.3f, not %.3f." % (a2 / b5, l2 / p5))
l2d = sum(dK.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2)) / 2.0
p5d = sum(dK.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2, 7)) / 5.0
print("    deaths tail: %.1f vs %.1f -> raw ratio %.3f" % (l2d, p5d, l2d / p5d))

# Is a low two-day tail informative about the next eight days?  Historical test, with
# the SAME 8-day bridging window and the SAME DOW exposure correction.
def tail_test(start):
    lowr, othr = [], []
    o = D(start)
    while o <= ANCHOR - dt.timedelta(days=BD):
        a = statistics.mean([dC[o - dt.timedelta(days=i)] / DOW[(o - dt.timedelta(days=i)).weekday()]
                             for i in range(2)])
        b = statistics.mean([dC[o - dt.timedelta(days=i)] / DOW[(o - dt.timedelta(days=i)).weekday()]
                             for i in range(2, 7)])
        tr = sum(dC[o - dt.timedelta(days=i)] for i in range(7))
        nx = sum(dC.get(o + dt.timedelta(days=i), 0.0) for i in range(1, BD + 1))
        expo = sum(DOW[(o + dt.timedelta(days=t)).weekday()] for t in range(1, BD + 1)) / 7.0
        if tr > 0 and b > 0:
            (lowr if a / b < 0.85 else othr).append(nx / (tr * expo))
        o += dt.timedelta(days=1)
    return lowr, othr
print("    is a low two-day tail informative?  next-8-day total / (trailing-7 total x the")
print("    DOW exposure of those 8 days), split on the DOW-adjusted tail ratio < 0.85:")
TT = {}
for start in ("2026-08-15", "2026-09-01", "2026-10-01"):
    lo, ot = tail_test(start)
    TT[start] = (statistics.mean(lo), statistics.mean(ot), len(lo), len(ot))
    print("      origins from %s   low tail n=%2d mean %.4f   other n=%2d mean %.4f"
          % (start, len(lo), statistics.mean(lo), len(ot), statistics.mean(ot)))
print("    The sign of the effect FLIPS with the sample window (-4.1% from 2026-09-01,")
print("    +0.9% from 2026-10-01), so the two-day tail carries no usable information.")
print("    NO bridging correction is applied in either direction.  This is deliberately")
print("    the same discipline that the 2026-11-24 run failed when it let a short, noisy")
print("    diagnostic move the central path.")
check("the two-day tail diagnostic is NOT robust to the sample window, so it is ignored",
      (TT["2026-09-01"][0] - TT["2026-09-01"][1]) * (TT["2026-10-01"][0] - TT["2026-10-01"][1]) < 0)

DOWSUM = [sum(DOW[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(WSTART[w], WEND[w] + 1))
          for w in range(4)]
print("    DOW-weight of each window, in weeks: %s"
      % "  ".join("+%d %.4f" % (w + 1, DOWSUM[w] / 7.0) for w in range(4)))
print("    -> the +1 window carries %.4f weeks of exposure, NOT 1.0: it is 8 days and it"
      % (DOWSUM[0] / 7.0))
print("       contains TWO Sundays (13 and 20 December), the heaviest reporting day.")
for w in range(1, 4):
    check("DOW sums to 7 over window +%d" % (w + 1), abs(DOWSUM[w] - 7.0) < 1e-9)
check("the +1 window carries more than one week of exposure", DOWSUM[0] > 7.0)

HOLW = [w for w in range(4)
        if any(ANCHOR + dt.timedelta(days=WSTART[w]) <= h <= ANCHOR + dt.timedelta(days=WEND[w])
               for h in HOLIDAYS)]
print("    publication calendar: Christmas (2026-12-25) falls in the +2 window and New")
print("    Year (2027-01-01) in the +3 window, so the holiday risk is on +%s this run"
      % " and +".join(str(w + 1) for w in HOLW))
print("    (it was on +4 in the 2026-12-08 run).  The series contains two DRC national")
print("    holidays - 30 June (Independence Day: %.0f cases, against %.0f and %.0f on the"
      % (dC[D("2026-06-30")], dC[D("2026-06-29")], dC[D("2026-07-01")]))
print("    days either side) and 1 August (Parents' Day: %.0f, against %.0f and %.0f) -"
      % (dC[D("2026-08-01")], dC[D("2026-07-31")], dC[D("2026-08-02")]))
print("    and NEITHER produced a reporting dip.  INSP has published a daily sitrep on")
print("    every Sunday and every public holiday in the series.  There is therefore no")
print("    evidential basis for shifting the +2 or +3 median down; the risk enters as")
print("    EXTRA WIDTH only (SD_HOLIDAY).")
check("the holiday windows are +2 and +3 this run", HOLW == [1, 2], str(HOLW))
check("neither in-series national holiday produced a reporting dip",
      dC[D("2026-06-30")] > dC[D("2026-06-29")] and dC[D("2026-08-01")] > dC[D("2026-07-31")] * 0.9)

# ----------------------------------------------------------------------------------
# SECTION C - in-repo laboratory throughput, used only as a consistency check
# ----------------------------------------------------------------------------------
# Daily (positives, samples analysed) as quoted in the repository's own extracted
# summaries: data/context-summaries/context_summary.json and data/npi-summaries/
# npi_summary.json, INSP daily reporting.  ONLY the counts are used.  Nothing about how
# a sample is handled, processed or analysed is used anywhere in this script.
# To 5 December INSP published a single NATIONAL line.  From 6 December it publishes
# only provincial splits, so the two blocks below are not the same aggregate and the
# table is used ONLY to answer one question: are the low counts of 11 and 12 December a
# reporting artefact, or real?
LAB_NAT = [   # national: positives, samples analysed
    ("2026-11-24", 66, 514), ("2026-11-25", 68, 369), ("2026-11-26", 87, 750),
    ("2026-11-27", 78, 566), ("2026-11-28", 64, 546), ("2026-11-29", 48, 419),
    ("2026-11-30", 60, 514), ("2026-12-01", 58, 543), ("2026-12-02", 66, 567),
    ("2026-12-03", 67, 491), ("2026-12-04", 51, 631), ("2026-12-05", 90, 443),
]
# North Kivu + Ituri, NEW samples from living suspects only (positives, samples)
LAB_NEW = [
    ("2026-12-06", 26 + 19, 134 + 107), ("2026-12-07", 22 + 7, 93 + 61),
    ("2026-12-08", 30 + 25, 195 + 135), ("2026-12-09", 21 + 24, 188 + 92),
    ("2026-12-10", 15 + 14, 98 + 58),   ("2026-12-11", 16 + 15, 169 + 116),
    ("2026-12-12", 13 + 13, 194 + 102),
]
exact = sum(1 for ds, pos, _ in LAB_NAT
            if D(ds) in C and (D(ds) - dt.timedelta(days=1)) in C
            and C[D(ds)] - C[D(ds) - dt.timedelta(days=1)] == pos)
print("\n[C] national laboratory positives vs the series' own daily confirmed increments")
print("    (to 5 December, the last day INSP published a single national line):")
print("    %d of %d dates agree EXACTLY -> the laboratory counts and the national" % (exact, len(LAB_NAT)))
print("    confirmed-case series are the same counting frame.")
check("laboratory positives reproduce the series on at least 10 of 12 dates", exact >= 10,
      "exact=%d" % exact)
print("    North Kivu + Ituri, NEW samples from living suspects only, 6-12 December:")
for ds, pos, n in LAB_NEW:
    print("      %s  %3d positives of %3d new samples = %5.1f%%   (series increment %3.0f)"
          % (ds, pos, n, 100.0 * pos / n, dC[D(ds)]))
r_end = sum(p for ds, p, _ in LAB_NEW[-2:]) / sum(n for ds, _, n in LAB_NEW[-2:])
r_pre = sum(p for ds, p, _ in LAB_NEW[:5]) / sum(n for ds, _, n in LAB_NEW[:5])
print("    positivity on new samples fell from %.1f%% (6-10 Dec) to %.1f%% (11-12 Dec) on the"
      % (100 * r_pre, 100 * r_end))
print("    LARGEST new-sample denominators of the week (%d and %d against a 6-10 Dec mean"
      % (LAB_NEW[-2][2], LAB_NEW[-1][2]))
print("    of %.0f).  A backlog or a throughput failure raises or holds the numerator on a"
      % statistics.mean([n for _, _, n in LAB_NEW[:5]]))
print("    smaller denominator; this lowered the numerator on a LARGER one.  The low counts")
print("    of 11 and 12 December are therefore REAL, not an artefact to be corrected away -")
print("    which is also why no upward bridging correction is applied in SECTION B.")
check("the end-of-week positivity fall came on a larger, not smaller, denominator",
      r_end < r_pre and
      statistics.mean([n for _, _, n in LAB_NEW[-2:]]) > statistics.mean([n for _, _, n in LAB_NEW[:5]]))
G_LAB = 0.0
print("    No growth read is taken from this table.  The 1-5 December national line and the")
print("    6-12 December provincial new-sample line are different aggregates, so no two")
print("    comparable blocks exist; and within 6-12 December alone a 4-day vs 3-day split")
print("    gives an absurd -79 %%/week.  W_LAB stays %.2f." % P["W_LAB"])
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
print("    -> G_CASES = %+.4f %%/week" % (100 * G_CASES))
print("    NOTE the sign change from the 2026-12-08 run (-0.350 %/week): the three-week")
print("    case aggregate has gone from -2.12 %% to %+.2f %%, so the only read that was"
      % (100 * (A3C / B3C - 1)))
print("    pulling the blend down is now pulling it (slightly) up.  The blend is +0.1 %/week,")
print("    i.e. flat to three significant figures of the weekly total.")
print("\n[D] the same three reads for deaths: GLM %+.3f, 6-week %+.3f, 3-week %+.3f"
      % (100 * G_GLM_D, 100 * G_WK_D, 100 * G_3WK_D))
print("    -> direct deaths blend %+.4f %%/week (used only as a cross-check)" % (100 * G_DEATHS_BLEND))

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
print("    G_PSI = mean of the shrunk slopes = %+.4f %%/week" % (100 * G_PSI))
print("    -> G_DEATHS = G_CASES + G_PSI = %+.4f %%/week" % (100 * G_DEATHS))
print("    cross-check against the direct deaths blend %+.4f: gap %+.3f points/week"
      % (100 * G_DEATHS_BLEND, 100 * (G_DEATHS - G_DEATHS_BLEND)))
check("implied and directly blended death growth agree within 1.5 points/week",
      abs(G_DEATHS - G_DEATHS_BLEND) < 0.015, "%.4f" % (G_DEATHS - G_DEATHS_BLEND))
check("both routes give POSITIVE death growth", G_DEATHS > 0 and G_DEATHS_BLEND > 0)
check("G_CASES is within 1 point/week of flat", abs(G_CASES) < 0.01, "%.5f" % G_CASES)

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
check("L0_CASES within 10% of the trailing week", abs(L0C / WK_C[0] - 1) < 0.10,
      "%.4f" % (L0C / WK_C[0]))
check("L0_DEATHS within 10% of the trailing week", abs(L0D / WK_D[0] - 1) < 0.10,
      "%.4f" % (L0D / WK_D[0]))
POOL6 = sum(WK_D[:6]) / sum(WK_C[:6])
check("psi0 sits between the 6-week pooled ratio and the trailing-week ratio",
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

def death_window(lam, w):
    s = 0.0
    for t in range(WSTART[w], WEND[w] + 1):
        acc = 0.0
        for j, lw in enumerate(P["LAG"]):
            tt = t - j
            acc += lw * (lam[tt] if tt >= 1 else PRE[tt])
        s += PSIT[t] * acc
    return s

CENTRAL_C = [sum(BASE[WSTART[w]:WEND[w] + 1]) for w in range(4)]
CENTRAL_D = [death_window(BASE, w) for w in range(4)]
print("\n[F] CENTRAL PATH (deterministic, before any shock)")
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
print("    per-day central rates: cases %s"
      % "  ".join("%.2f" % (CENTRAL_C[w] / (WEND[w] - WSTART[w] + 1)) for w in range(4)))
print("                          deaths %s"
      % "  ".join("%.2f" % (CENTRAL_D[w] / (WEND[w] - WSTART[w] + 1)) for w in range(4)))
R8C = sum(dC[ANCHOR - dt.timedelta(days=i)] for i in range(BD))
R8D = sum(dK[ANCHOR - dt.timedelta(days=i)] for i in range(BD))
print("    reality check: the %d days ENDING at the anchor reported %.0f cases and %.0f"
      % (BD, R8C, R8D))
print("    deaths; the central +1 path is %.1f and %.1f, i.e. %+.1f%% and %+.1f%%."
      % (CENTRAL_C[0], CENTRAL_D[0], 100 * (CENTRAL_C[0] / R8C - 1), 100 * (CENTRAL_D[0] / R8D - 1)))
check("central case path per day is within 15% of the anchor week's rate",
      all(0.85 * WK_C[0] / 7 < CENTRAL_C[w] / (WEND[w] - WSTART[w] + 1) < 1.15 * WK_C[0] / 7
          for w in range(4)))
check("the +1 central case total exceeds the +2 total (8 days vs 7)",
      CENTRAL_C[0] > CENTRAL_C[1])
check("the central +1 window is BELOW the realised 8 days ending at the anchor, both metrics",
      CENTRAL_C[0] < R8C and CENTRAL_D[0] < R8D)

# ----------------------------------------------------------------------------------
# SECTION G - backtest of the point rule with THIS run's 8/7/7/7 window structure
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

print("\n[G] BACKTEST of the point rule with the 8/7/7/7 windows of this run")
print("    (bias = log(observed/predicted); 'gmul' multiplies the metric's own fitted")
print("    six-week slope in BOTH the level de-trending and the projection.)")
GMUL_C = G_CASES / G_WK_C if abs(G_WK_C) > 1e-9 else float("nan")
GMUL_D = G_DEATHS / G_WK_D if abs(G_WK_D) > 1e-9 else float("nan")
print("    This run's own rule is equivalent to gmul = %.2f for cases (an ill-defined"
      % GMUL_C)
print("    ratio - the six-week case slope is -0.02 %/week, which is why DETREND_MUL was")
print("    replaced) and gmul = %.2f for deaths." % GMUL_D)
BT = {}
for start in ("2026-09-01", "2026-10-01"):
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
bt0 = sum(BT[("2026-10-01", "cases", 0.0)][1]) / 4
bt1 = sum(BT[("2026-10-01", "cases", 1.0)][1]) / 4
check("in the recent plateau a flat projection beats the full six-week slope on rmse",
      bt0 < bt1, "%.3f vs %.3f" % (bt0, bt1))
check("a flat rule UNDER-predicts deaths in the recent sample at every horizon",
      all(x > 0 for x in BT[("2026-10-01", "deaths", 0.0)][0]),
      str(BT[("2026-10-01", "deaths", 0.0)][0]))
print("    -> cases: flat has the lowest rmse at every horizon in both samples and is")
print("       nearly unbiased in the recent one.  deaths: the flat rule UNDER-predicts by")
print("       3-6% at every horizon in the recent sample, which is the backtest's version")
print("       of the positive psi drift that SECTION D measures.")
print("    level-window sweep (cases, flat, origins from 2026-09-01, mean rmse over 4 horizons)")
for nwk in (4, 6, 8, 10):
    for hl in (1.0, 1.6, 3.0):
        r, n = backtest(dC, 0.0, "2026-09-01", nwk=nwk, hl=hl)
        m = sum(math.sqrt(sum(x * x for x in r[h]) / len(r[h])) for h in range(4)) / 4
        print("      LEVEL_NWK=%2d HALFLIFE=%.1f  n=%2d  mean rmse %.4f" % (nwk, hl, n, m))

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

print("\n[H] THE PREVIOUS RUN (2026-12-08, anchor 2026-12-05) against what has since been")
print("    reported.  Its +1 horizon is 2026-12-13 and the series stops at 2026-12-12, so")
print("    7 of its 8 days are reported.  The observation is rescaled by the DOW weight of")
print("    the seven reported days and compared with the published quantiles.")
for x in [y for y in PARTIAL if y["run"] == "2026-12-08"]:
    print("    %-6s %s  %d of %d days reported (DOW share %.4f)  observed %4.0f  ->  %6.1f"
          % (x["metric"], x["hz"], x["nseen"], x["nd"], x["share"], x["obs"], x["scaled"]))
    print("            published median %4.0f, 90%% band %4.0f-%4.0f  ->  percentile %.0f, log error %+.3f"
          % (x["med"], x["vals"][0], x["vals"][18], x["pct"], x["err"]))
p08 = {y["metric"]: y for y in PARTIAL if y["run"] == "2026-12-08"}
check("the 2026-12-08 +1 cases row was well centred", abs(p08["cases"]["err"]) < 0.05,
      "%.3f" % p08["cases"]["err"])
check("the 2026-12-08 +1 deaths row was well centred - the psi raise was right",
      abs(p08["deaths"]["err"]) < 0.05, "%.3f" % p08["deaths"]["err"])

print("\n[H] the EIGHT rows that became fully observable this week - every published row")
print("    whose window is 2026-11-30 .. 2026-12-06 (474 cases and 302 deaths observed)")
NEW8 = [x for x in SCORED if x["hzdate"] == D("2026-12-06")]
for x in sorted(NEW8, key=lambda y: (y["run"], y["metric"])):
    print("    %s %-6s %s  observed %4.0f  median %4.0f  percentile %3.0f  log error %+.3f"
          % (x["run"], x["metric"], x["hz"], x["obs"], x["med"], x["pct"], x["err"]))
check("eight rows became fully observable this week", len(NEW8) == 8, str(len(NEW8)))
check("EVERY deaths row for that window was more than 20% low - the psi diagnosis the "
      "2026-12-08 run made from a partial observation",
      all(x["err"] > 0.20 for x in NEW8 if x["metric"] == "deaths"),
      str([round(x["err"], 3) for x in NEW8 if x["metric"] == "deaths"]))
check("every cases row for that window was within 10%",
      all(abs(x["err"]) < 0.10 for x in NEW8 if x["metric"] == "cases"),
      str([round(x["err"], 3) for x in NEW8 if x["metric"] == "cases"]))
d01 = [x for x in SCORED if x["run"] == "2026-12-01" and x["metric"] == "deaths" and x["hz"] == "+1"]
check("the 2026-12-01 run's +1 deaths row did land near the top of its band, as the "
      "2026-12-08 partial read predicted", d01 and d01[0]["pct"] > 85,
      "%.0f" % d01[0]["pct"] if d01 else "")
print("    Every one of the four deaths rows is 22-24% low and every one of the four cases")
print("    rows is within 9%.  The 2026-12-08 run read exactly this from a 6/7-day partial")
print("    observation and raised G_PSI from +0.551 to +1.373 %/week in response; the rule")
print("    that produced that number is kept unchanged here and now reads +%.3f %%/week."
      % (100 * G_PSI))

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
check("the case centre is unbiased to within 2 log points", abs(statistics.mean(call)) < 0.02,
      "%.4f" % statistics.mean(call))

print("\n[H] pooled band coverage of the published runs from 2026-10-06 on (n=%d rows)" % len(sub))
for nom, (li, hi) in [(10, (8, 10)), (20, (7, 11)), (30, (6, 12)), (40, (5, 13)),
                      (50, (4, 14)), (60, (3, 15)), (70, (2, 16)), (80, (1, 17)), (90, (0, 18))]:
    cov = sum(1 for x in sub if x["vals"][li] <= x["obs"] <= x["vals"][hi]) / len(sub)
    print("    nominal %2d%% -> covered %5.1f%%" % (nom, 100 * cov))
cov50 = sum(1 for x in sub if x["vals"][4] <= x["obs"] <= x["vals"][14]) / len(sub)
check("the published 50% band still over-covers, which is why the fan is trimmed slightly",
      cov50 > 0.55, "%.3f" % cov50)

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
PBK, BMED, BLSD, BDFR, BDSD = (P["P_BACKLOG"], P["BACKLOG_MED"], P["BACKLOG_LSD"],
                               P["BACKLOG_DFRAC"], P["BACKLOG_DSD"])
PHM, HMED, HLSD = P["P_HARM"], P["HARM_MED"], P["HARM_LSD"]
LAGK = P["LAG"]
N = P["NPATH"]
ISHOL = [1.0 if w in HOLW else 0.0 for w in range(4)]
WIDX = [0] * (TMAX + 1)
for w in range(4):
    for t in range(WSTART[w], WEND[w] + 1):
        WIDX[t] = w
WMID = [(WSTART[w] + WEND[w]) / 2.0 for w in range(4)]

newC = [[0] * N for _ in range(4)]
newD = [[0] * N for _ in range(4)]
cumC = [[0] * N for _ in range(4)]
cumD = [[0] * N for _ in range(4)]
ordC = [[] for _ in range(4)]
ordD = [[] for _ in range(4)]
t0 = time.time()
lam = [0.0] * (TMAX + 1)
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
    accC = 0; accD = 0
    for w in range(4):
        cw = 0.0
        for t in range(WSTART[w], WEND[w] + 1):
            cw += lam[t]
        dw = 0.0
        for t in range(WSTART[w], WEND[w] + 1):
            a = 0.0
            for j in range(7):
                tt = t - j
                a += LAGK[j] * (lam[tt] if tt >= 1 else PRE[tt])
            dw += PSIT[t] * a
        dw *= math.exp(gauss(0.0, PSI_SP) * WMID[w] / 7.0 + gauss(0.0, PSI_WK))
        plain = True
        if rnd() < PBK:
            b = BMED * math.exp(gauss(0.0, BLSD))
            cw += b
            dw += BDFR * b * math.exp(gauss(0.0, BDSD))
            plain = False
        if w == harm_w:
            dw += HMED * math.exp(gauss(0.0, HLSD))
        g = gammav(NBC, 1.0 / NBC); m = cw * g
        vc = max(0, int(round(gauss(m, math.sqrt(m)))))
        g = gammav(NBD, 1.0 / NBD); m = dw * g
        vd = max(0, int(round(gauss(m, math.sqrt(m)))))
        newC[w][p] = vc; newD[w][p] = vd
        accC += vc; accD += vd
        cumC[w][p] = ANCHOR_C + accC
        cumD[w][p] = ANCHOR_K + accD
        if plain:
            ordC[w].append(vc)
            if w != harm_w:
                ordD[w].append(vd)
print("    done in %.1f s" % (time.time() - t0))

print("\n[I] achieved sd(log new) of the ORDINARY branch vs target")
print("    metric hz   achieved   target   diff")
for met, arr, tgt in (("cases", ordC, P["TGT_SD_CASES"]), ("deaths", ordD, P["TGT_SD_DEATHS"])):
    for w in range(4):
        a = statistics.pstdev([math.log(max(x, 1)) for x in arr[w]])
        print("    %-6s +%d     %.4f    %.3f   %+.4f" % (met, w + 1, a, tgt[w], a - tgt[w]))
        check("achieved sd within tolerance, %s +%d" % (met, w + 1),
              abs(a - tgt[w]) <= P["TGT_TOL"], "%.4f vs %.3f" % (a, tgt[w]))
print("    total sd including the reconciliation/backlog branch:")
for met, arr in (("cases", newC), ("deaths", newD)):
    print("    %-6s %s" % (met, "  ".join("+%d %.4f" % (w + 1,
          statistics.pstdev([math.log(max(x, 1)) for x in arr[w]])) for w in range(4))))

# ----------------------------------------------------------------------------------
# SECTION J - marginal quantiles and the CSV
# ----------------------------------------------------------------------------------
def quantile(sorted_v, pct):
    n = len(sorted_v); k = (n - 1) * pct / 100.0
    f = int(math.floor(k)); c = min(f + 1, n - 1)
    return sorted_v[f] + (sorted_v[c] - sorted_v[f]) * (k - f)

QC = {}
for met, newA, cumA in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for w in range(4):
        sn = sorted(newA[w]); sc = sorted(cumA[w])
        QC[(met, "new", w)] = [int(round(quantile(sn, p))) for p in QPCT]
        QC[(met, "cumulative", w)] = [int(round(quantile(sc, p))) for p in QPCT]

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
ref = os.path.join(REPO, "forecasts", "numbers", "2026-12-08_full.csv")
if os.path.exists(ref):
    check("header byte-identical to the 2026-12-08 run",
          open(ref).readline().strip() == ",".join(HEADER))
for r in ROWS:
    v = [int(x) for x in r[8:]]
    check("ordering holds, %s %s %s" % (r[4], r[5], r[6]), all(v[i] <= v[i + 1] for i in range(18)))
    check("non-negative, %s %s %s" % (r[4], r[5], r[6]), all(x >= 0 for x in v))
    check("days_from_anchor consistent, %s %s %s" % (r[4], r[5], r[6]),
          int(r[2]) == (D(r[7]) - ANCHOR).days)
    check("country is DRC, %s %s %s" % (r[4], r[5], r[6]), r[3] == "DRC")
    check("forecast_date is 2026-12-15, %s %s %s" % (r[4], r[5], r[6]), r[0] == "2026-12-15")
    check("anchor_date is 2026-12-12, %s %s %s" % (r[4], r[5], r[6]), r[1] == "2026-12-12")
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
check("days_from_anchor are 8/15/22/29 in the CSV",
      sorted(set(int(r[2]) for r in ROWS)) == [8, 15, 22, 29])
check("the +1 window is 8 days and +2..+4 are 7 days",
      [WEND[w] - WSTART[w] + 1 for w in range(4)] == [8, 7, 7, 7])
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

OUT = os.path.join(REPO, "forecasts", "numbers", "2026-12-15_full.csv")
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
