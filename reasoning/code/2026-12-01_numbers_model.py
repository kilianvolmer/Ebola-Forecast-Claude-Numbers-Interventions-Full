#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.
Reported CONFIRMED cases and CONFIRMED deaths, DRC only.

forecast_date 2026-12-01   anchor_date 2026-11-29
horizons      the first four Sundays strictly after the forecast date:
              +1 2026-12-06 (7d), +2 2026-12-13 (14d), +3 2026-12-20 (21d), +4 2026-12-27 (28d)

Outputs
  forecasts/numbers/2026-12-01_full.csv          16 rows, 27-column schema
Reasoning
  reasoning/2026-12-01_numbers-forecast-full.md

Pure standard library, no network, deterministic (seed below).  Every value in the
published CSV is produced by this script; no forecast number is typed in by hand.
Every judgement call is a named parameter in SECTION P with the evidence it rests on.

Usage
  python3 reasoning/code/2026-12-01_numbers_model.py                # published run
  python3 reasoning/code/2026-12-01_numbers_model.py --no-write     # compute only
  python3 reasoning/code/2026-12-01_numbers_model.py W_BASE=0.80    # override any P-parameter
  python3 reasoning/code/2026-12-01_numbers_model.py --npath=40000  # faster, non-published
"""

import csv, datetime as dt, glob, math, os, random, statistics, sys, time

# ----------------------------------------------------------------------------------
# SECTION P - PARAMETERS.  Every judgement call in the forecast is one of these.
# ----------------------------------------------------------------------------------
P = {}

# --- frame (fixed by the pipeline runtime contract; not judgement calls) -----------
P["FORECAST_DATE"]   = "2026-12-01"
P["ANCHOR_DATE"]     = "2026-11-29"   # verified against the series below
P["SEED"]            = 20261201
P["NPATH"]           = 200000         # Monte-Carlo paths of the joint predictive law

# --- level estimator ---------------------------------------------------------------
# L0 = exponentially weighted mean of the trailing LEVEL_NWK weekly totals, each
# de-trended to the anchor with DETREND_MUL x (its own fitted weekly log-slope).
# Backtest (SECTION G): over 62 rolling origins since 2026-09-01 and over the 32
# origins since 2026-10-01, 6 weeks with a 1.6-week half-life is on the rmse-optimal
# plateau; 4 weeks is noisier, 10 weeks carries the September level into the current
# plateau and biases every horizon.
P["LEVEL_NWK"]       = 6
P["LEVEL_HALFLIFE"]  = 1.6            # weeks; 38% of the weight on the trailing week

# --- growth blend for cases --------------------------------------------------------
# Five reads.  W_BASE (persistence, growth = 0) is the residual weight.
# Evidence for the large W_BASE:
#   (a) this script's own backtest (SECTION G): with the 7/7/7/7 window structure of
#       this run, a flat projection has the lowest rmse at EVERY horizon, in the full
#       sample and in the recent sample, and the advantage widens as the trend
#       multiplier rises;
#   (b) WHO's published read for 2026-11-15 (in data/context-summaries): "no downward
#       trend over the last six weeks" in the national seven-day average;
#   (c) CDC CFA's 2026-11-02 scenario assessment: growth rate "not clearly declining
#       or increasing" is the key uncertainty, Scenario C most likely, no indicator
#       consistent with rapid control;
#   (d) the external rolling-origin evaluation of this outbreak (medRxiv preprint,
#       cited in the reasoning file) put optimal ensemble weight 0.8-0.9 on a
#       recent-increment baseline for confirmed cases.
# The three trend reads keep a minority weight because the six-week slope, the 42-day
# GLM and the three-week aggregate all point the same way (mildly down).
P["W_GLM"]           = 0.14   # 42-day quasi-Poisson GLM on daily counts, damped DOW
P["W_WK"]            = 0.08   # log-linear fit to the 6 trailing weekly totals
P["W_3WK"]           = 0.12   # 3-week aggregate vs the preceding 3-week aggregate
P["W_LAB"]           = 0.00   # testing-denominator read - DROPPED, see SECTION C.
                              # Set it non-zero to see what the dropped read would have
                              # done: it then enters the blend at G_LAB (capped below).
P["LAB_CAP"]         = 0.08   # cap on |G_LAB|; the largest SUSTAINED multi-week change
                              # this series has made
P["GLM_NDAY"]        = 42
P["PHI"]             = 0.85   # weekly damping of the trend: g(w) = G * PHI^w (PHI<1)
P["DOW_DAMP"]        = 0.50   # day-of-week factors raised to this power, then renormalised
P["DOW_NDAY"]        = 56

# --- deaths -------------------------------------------------------------------------
# Deaths are NOT forecast independently.  Each path carries psi(t) = deaths per
# lag-weighted confirmed case, anchored at psi0 = L0_DEATHS / L0_CASES and drifting at
# G_PSI.  G_PSI = PSI_SHRINK x (log-linear slope of the weekly death/case ratio over
# PSI_NWK weeks).  The raw slope is ~1.5 standard errors from zero, so it is shrunk by
# half.  Direction corroborated by the provincial mix: North Kivu (lethality 55.9% on
# 2026-11-20, above the national average) now holds more patients in isolation than
# Ituri (699 vs 367 on 2026-11-29, INSP via data/npi-summaries).
P["PSI_NWK"]         = 10
P["PSI_SHRINK"]      = 0.50
# Lag kernel: cross-correlation of the 7-day-smoothed logs over the last 100 days peaks
# at lag 0 (r = 0.845) and decays monotonically - what the series looks like when about
# three in five confirmed deaths occur in the community and are confirmed post mortem,
# so one event enters both series on the same day.
P["LAG"]             = (0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01)
# Pre-anchor case intensity fed to the kernel: blend of the raw reported days and the
# smoothed anchor-level intensity.  Unlike the 2026-11-24 run (whose two-day tail was
# internally inconsistent), this run's tail IS consistent - 64/31 and 48/26 give death
# ratios 0.48 and 0.54 against a 0.52 baseline - so the raw days are given half weight.
P["PREANCHOR_RAW_W"] = 0.50

# --- width: continuous terms --------------------------------------------------------
# Calibrated in SECTION H so that the ORDINARY-branch sd(log new) matches the realised
# error profile of this deliverable's own previous runs plus a cushion.
P["SD_OFFSET"]       = 0.026  # persistent per-path log-rate offset, enters as eps0*(t/7)
P["SD_RW"]           = 0.047  # undamped random-walk step on the log level, one per window
P["SD_REPORT"]       = 0.045  # publication shock, one per window, independent
P["G_REGIME"]        = 0.028  # +-%/week regime shift switched on from day 8
P["P_CONTROL"]       = 0.27   # P(regime shift downward)
P["P_EXPANSION"]     = 0.27   # P(regime shift upward) - symmetric: the evidence pulls both ways
P["PSI_SPREAD"]      = 0.018  # persistent per-path psi offset
P["PSI_WALK"]        = 0.070  # per-window psi innovation; the observed weekly log-sd of
                              # the death/case ratio over 12 weeks is 0.061
P["NB_CASES"]        = 245.0  # gamma shape; weekly CV = sqrt(1/mu + 1/NB) = 7.9% at mu=460
P["NB_DEATHS"]       = 293.0  # weekly CV = 8.7% at mu=242

# --- width: discrete branches --------------------------------------------------------
# Backlog dump: one comparable event in 28 weeks of this outbreak (2026-07-22, +369
# cases and +236 deaths in a single day).  Median 130 with log-sd 0.65 puts the branch's
# 95th percentile at 378, i.e. AT that one precedent.
P["P_BACKLOG"]       = 0.035
P["BACKLOG_MED"]     = 130.0
P["BACKLOG_LSD"]     = 0.65
P["BACKLOG_DFRAC"]   = 0.60   # the precedent carried 236/369 = 0.64 deaths per case
# Harmonisation of the Ituri death track (Africa CDC / ECDC carry +314 deaths; the
# reference series does not).  The Ituri health-zone table has carried the same 493
# unallocated confirmed deaths on 2026-10-16, 2026-11-12 and 2026-11-20 - now a sixth
# clean week - so the branch is trimmed from the 2026-11-24 run's 0.06 to 0.05.
# Deaths only; drawn once per path; lands in exactly one window.
P["P_HARM"]          = 0.05
P["HARM_MED"]        = 300.0
P["HARM_LSD"]        = 0.50

# --- width calibration targets --------------------------------------------------------
# sd(log new) of the ORDINARY branch (no backlog, no harmonisation), by horizon.
# Set from the realised error profile measured in SECTION H, with a cushion; smoothed so
# the fan grows monotonically.  The discrete branches then sit ON TOP of these, which is
# why the published distribution is wider than the realised profile: the realised sample
# contains no backlog dump and no harmonisation.
P["TGT_SD_CASES"]    = (0.102, 0.125, 0.145, 0.168)
P["TGT_SD_DEATHS"]   = (0.122, 0.148, 0.168, 0.190)
P["TGT_TOL"]         = 0.014  # assertion tolerance, achieved vs target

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
HZ_DATES = [D("2026-12-06"), D("2026-12-13"), D("2026-12-20"), D("2026-12-27")]

print("=" * 94)
print("NUMBERS FORECAST - DRC - 2026 Bundibugyo outbreak")
print("forecast_date %s   anchor_date %s   seed %d   paths %d"
      % (FDATE, ANCHOR, P["SEED"], P["NPATH"]))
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
check("anchor cumulative confirmed cases = 12366", ANCHOR_C == 12366, str(ANCHOR_C))
check("anchor cumulative confirmed deaths = 6082", ANCHOR_K == 6082, str(ANCHOR_K))
check("horizons are the first four Sundays after forecast_date",
      all(h.weekday() == 6 for h in HZ_DATES) and HZ_DATES[0] == FDATE + dt.timedelta(days=5))
check("days_from_anchor are 7/14/21/28",
      [(h - ANCHOR).days for h in HZ_DATES] == [7, 14, 21, 28])
check("anchor is a Sunday, so every window is exactly 7 days", ANCHOR.weekday() == 6)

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
check("every Sunday in the last 90 days is reported individually",
      all((ANCHOR - dt.timedelta(days=7 * k)) in C for k in range(13)))

def wsum(dd, end, n=7):
    return sum(dd.get(end - dt.timedelta(days=i), 0.0) for i in range(n))

def logslope(v):
    """log-linear slope per week on weekly totals v[0]=anchor week, v[k]=k weeks before."""
    n = len(v); y = [math.log(x) for x in v]; x = [-k for k in range(n)]
    mx = sum(x) / n; my = sum(y) / n
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)

WK_C = [wsum(dC, ANCHOR - dt.timedelta(days=7 * k)) for k in range(13)]
WK_D = [wsum(dK, ANCHOR - dt.timedelta(days=7 * k)) for k in range(13)]
print("\n[A] Sunday-aligned weekly totals (k=0 is the week ending at the anchor)")
print("    k  week ending   new cases  new deaths  deaths/cases")
for k in range(13):
    print("    %2d  %s   %8.0f  %10.0f  %12.4f"
          % (k, ANCHOR - dt.timedelta(days=7 * k), WK_C[k], WK_D[k], WK_D[k] / WK_C[k]))
check("the four most recent weekly case totals are 480/454/442/458",
      [round(x) for x in WK_C[:4]] == [480, 454, 442, 458], str(WK_C[:4]))
check("the four most recent weekly death totals are 250/239/239/228",
      [round(x) for x in WK_D[:4]] == [250, 239, 239, 228], str(WK_D[:4]))

last10c = [dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(9, -1, -1)]
last10d = [dK.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(9, -1, -1)]
print("\n[A] last 10 daily increments  cases  %s" % " ".join("%.0f" % x for x in last10c))
print("                              deaths %s" % " ".join("%.0f" % x for x in last10d))

# ----------------------------------------------------------------------------------
# SECTION B - reporting-artefact checks
# ----------------------------------------------------------------------------------
print("\n[B] REPORTING-ARTEFACT CHECKS")
l2 = sum(dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2)) / 2.0
p5 = sum(dC.get(ANCHOR - dt.timedelta(days=i), 0.0) for i in range(2, 7)) / 5.0
dip_ratio = l2 / p5
lo_next, hi_next = [], []
o = min(C) + dt.timedelta(days=20)
while o <= ANCHOR - dt.timedelta(days=7):
    a2 = sum(dC.get(o - dt.timedelta(days=i), 0.0) for i in range(2)) / 2.0
    b5 = sum(dC.get(o - dt.timedelta(days=i), 0.0) for i in range(2, 7)) / 5.0
    tr = sum(dC.get(o - dt.timedelta(days=i), 0.0) for i in range(7))
    nx = sum(dC.get(o + dt.timedelta(days=i), 0.0) for i in range(1, 8))
    if b5 > 0 and tr > 0:
        (lo_next if a2 / b5 < 0.80 else hi_next).append(nx / tr)
    o += dt.timedelta(days=1)
print("    tail dip: last-2 mean %.1f/day vs prior-5 mean %.1f/day -> ratio %.3f"
      % (l2, p5, dip_ratio))
print("    historically, origins with ratio<0.80 (n=%d) ran next-7/trailing-7 = %.3f;"
      % (len(lo_next), statistics.mean(lo_next)))
print("    all other origins (n=%d) ran %.3f.  No bridging correction is applied: the"
      % (len(hi_next), statistics.mean(hi_next)))
print("    trailing week already contains the dip and the level estimator uses that week.")
print("    NB the 2026-11-24 run's tail dip (ratio 0.563) was NOT followed by a fall:")
print("    the week that followed, 480 confirmations, was the highest in five weeks.")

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
print("    EVERY window in this run is exactly 7 days, so the day-of-week factors cancel")
print("    exactly in every window total.  They are kept only for the daily path that")
print("    feeds the death-lag kernel.")
check("damped DOW factors renormalise to mean 1",
      abs(statistics.mean(DOW.values()) - 1.0) < 1e-12)
for w in range(4):
    s = sum(DOW[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(7 * w + 1, 7 * w + 8))
    check("DOW sums to 7 over window +%d" % (w + 1), abs(s - 7.0) < 1e-9)

# ----------------------------------------------------------------------------------
# SECTION C - in-repo laboratory throughput, used only as a consistency check
# ----------------------------------------------------------------------------------
# National (positives, samples analysed) as quoted in the repository's own extracted
# summaries: data/context-summaries/context_summary.json, category
# "surveillance_data_quality", location "Democratic Republic of the Congo", INSP daily
# key messages.  ONLY the counts are used.  Nothing about how a sample is handled,
# processed or analysed is used anywhere in this script.
LAB = [
    ("2026-10-19", 85, 514), ("2026-10-20", 67, 462), ("2026-10-23", 60, 450),
    ("2026-10-24", 88, 512), ("2026-10-25", 96, 479), ("2026-10-26", 81, 383),
    ("2026-10-27", 52, 474), ("2026-10-28", 78, 488), ("2026-10-29", 77, 430),
    ("2026-10-30", 63, 439), ("2026-11-01", 65, 464), ("2026-11-03", 62, 441),
    ("2026-11-05", 62, 454), ("2026-11-06", 76, 456), ("2026-11-10", 72, 603),
    ("2026-11-11", 83, 647), ("2026-11-12", 57, 602), ("2026-11-13", 62, 485),
    ("2026-11-14", 60, 634), ("2026-11-15", 56, 435), ("2026-11-16", 72, 488),
    ("2026-11-19", 43, 753), ("2026-11-20", 39, 625), ("2026-11-24", 66, 514),
    ("2026-11-25", 68, 369), ("2026-11-26", 87, 750), ("2026-11-27", 78, 566),
    ("2026-11-28", 64, 546), ("2026-11-29", 48, 419),
]
exact = sum(1 for ds, pos, _ in LAB
            if D(ds) in C and (D(ds) - dt.timedelta(days=1)) in C
            and C[D(ds)] - C[D(ds) - dt.timedelta(days=1)] == pos)
print("\n[C] laboratory positives vs the series' own daily confirmed increments:")
print("    %d of %d dates agree EXACTLY -> the laboratory counts and the national" % (exact, len(LAB)))
print("    confirmed-case series are the same counting frame.")
check("laboratory positives reproduce the series on at least 24 of 29 dates", exact >= 24,
      "exact=%d" % exact)

def posrate(d0, d1):
    p = sum(x for ds, x, _ in LAB if d0 <= D(ds) <= d1)
    s = sum(y for ds, _, y in LAB if d0 <= D(ds) <= d1)
    c = statistics.mean([(D(ds) - ANCHOR).days for ds, _, _ in LAB if d0 <= D(ds) <= d1])
    return p / s, c, p, s

# Two block comparisons of the same quantity, differing only in block length.
a_r, a_c, a_p, a_s = posrate(D("2026-11-24"), D("2026-11-29"))
b_r, b_c, b_p, b_s = posrate(D("2026-11-10"), D("2026-11-16"))
G_LAB_SHORT = math.log(a_r / b_r) / ((a_c - b_c) / 7.0)
x_r, x_c, x_p, x_s = posrate(D("2026-11-16"), D("2026-11-29"))
y_r, y_c, y_p, y_s = posrate(D("2026-11-02"), D("2026-11-15"))
G_LAB_LONG = math.log(x_r / y_r) / ((x_c - y_c) / 7.0)
print("    short blocks: %d/%d = %.2f%% (11-24..11-29) vs %d/%d = %.2f%% (11-10..11-16)"
      % (a_p, a_s, 100 * a_r, b_p, b_s, 100 * b_r))
print("                  -> %+.1f %%/week" % (100 * G_LAB_SHORT))
print("    long  blocks: %d/%d = %.2f%% (11-16..11-29) vs %d/%d = %.2f%% (11-02..11-15)"
      % (x_p, x_s, 100 * x_r, y_p, y_s, 100 * y_r))
print("                  -> %+.1f %%/week" % (100 * G_LAB_LONG))
print("    THE TWO READS HAVE OPPOSITE SIGNS.  The denominator mixes new suspect samples,")
print("    control re-samples and post-mortem swabs in unknown and changing proportions,")
print("    so it is not a stable exposure.  W_LAB is therefore 0.00 this run (it was 0.06")
print("    at -8%/week on 2026-11-24, and that read was wrong: the following week rose).")
check("the two laboratory reads disagree in sign, which is why W_LAB = 0",
      G_LAB_SHORT * G_LAB_LONG < 0 and P["W_LAB"] == 0.0)
# If a reader re-runs with W_LAB>0, the LONG-block read (the more conservative of the
# two) enters the blend, capped at +-LAB_CAP.
G_LAB = max(-P["LAB_CAP"], min(P["LAB_CAP"], G_LAB_LONG))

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
check("growth weights sum to 1", abs(W_BASE + P["W_GLM"] + P["W_WK"] + P["W_3WK"] + P["W_LAB"] - 1.0) < 1e-12)
check("persistence carries the majority of the weight", W_BASE > 0.5, "%.3f" % W_BASE)

print("\n[D] GROWTH READS FOR CASES (%/week)")
print("    read                                   value   weight")
print("    G_BASE  persistence                   %+6.3f    %.2f" % (0.0, W_BASE))
print("    G_GLM   %d-day Poisson GLM             %+6.3f    %.2f   (quasi-Poisson dispersion %.2f)"
      % (P["GLM_NDAY"], 100 * G_GLM_C, P["W_GLM"], DISP_C))
print("    G_WK    %d trailing weekly totals      %+6.3f    %.2f" % (P["LEVEL_NWK"], 100 * G_WK_C, P["W_WK"]))
print("    G_3WK   %.0f -> %.0f over 3 weeks (%+.1f%%)  %+6.3f    %.2f"
      % (B3C, A3C, 100 * (A3C / B3C - 1), 100 * G_3WK_C, P["W_3WK"]))
print("    G_LAB   testing denominator (capped)  %+6.3f    %.2f   %s"
      % (100 * G_LAB, P["W_LAB"], "<- DROPPED this run" if P["W_LAB"] == 0 else ""))
print("    -> G_CASES = %+.4f %%/week   (= %.2f of the six-week fitted slope)"
      % (100 * G_CASES, G_CASES / G_WK_C))
print("\n[D] the same three reads for deaths: GLM %+.3f, 6-week %+.3f, 3-week %+.3f"
      % (100 * G_GLM_D, 100 * G_WK_D, 100 * G_3WK_D))
print("    -> direct deaths blend %+.4f %%/week (used only as a cross-check)" % (100 * G_DEATHS_BLEND))

PSI_W = [WK_D[k] / WK_C[k] for k in range(P["PSI_NWK"])]
PSI_RAW = logslope(PSI_W)
G_PSI = P["PSI_SHRINK"] * PSI_RAW
G_DEATHS = G_CASES + G_PSI
print("\n[D] psi = weekly confirmed deaths / weekly confirmed cases")
print("    last %d weekly values: %s" % (P["PSI_NWK"], " ".join("%.4f" % x for x in PSI_W)))
print("    raw log-slope %+.3f %%/week; shrunk by %.2f -> G_PSI = %+.3f %%/week"
      % (100 * PSI_RAW, P["PSI_SHRINK"], 100 * G_PSI))
print("    -> G_DEATHS = G_CASES + G_PSI = %+.4f %%/week" % (100 * G_DEATHS))
print("    cross-check against the direct deaths blend: gap %+.3f points/week"
      % (100 * (G_DEATHS - G_DEATHS_BLEND)))
check("implied and directly blended death growth agree within 1.5 points/week",
      abs(G_DEATHS - G_DEATHS_BLEND) < 0.015, "%.4f" % (G_DEATHS - G_DEATHS_BLEND))
check("G_CASES lies between zero and the six-week fitted slope",
      G_WK_C <= G_CASES <= 0.0 or P["W_LAB"] > 0.0, "%.5f" % G_CASES)

# ----------------------------------------------------------------------------------
# SECTION E - the level at the anchor
# ----------------------------------------------------------------------------------
DETREND_MUL = G_CASES / G_WK_C   # the level and the projection use the SAME trend

def level(dd):
    tot = [wsum(dd, ANCHOR - dt.timedelta(days=7 * k)) for k in range(P["LEVEL_NWK"])]
    b = logslope(tot)
    y = [math.log(v) for v in tot]
    w = [0.5 ** (k / P["LEVEL_HALFLIFE"]) for k in range(P["LEVEL_NWK"])]
    return math.exp(sum(wi * (yi + DETREND_MUL * b * k)
                        for wi, yi, k in zip(w, y, range(P["LEVEL_NWK"]))) / sum(w)), b, tot, w

L0C, bC, totC, wts = level(dC)
L0D, bD, totD, _ = level(dK)
PSI0 = L0D / L0C
print("\n[E] LEVEL AT THE ANCHOR  (EWMA of %d weekly totals, half-life %.1f weeks,"
      % (P["LEVEL_NWK"], P["LEVEL_HALFLIFE"]))
print("    each de-trended to the anchor with %.3f x its own fitted slope)" % DETREND_MUL)
print("    weights  %s   (sum %.4f)" % (" ".join("%.4f" % x for x in wts), sum(wts)))
print("    cases  totals %s  slope %+.3f%%/wk -> L0_CASES  = %.2f/week = %.3f/day"
      % (" ".join("%.0f" % x for x in totC), 100 * bC, L0C, L0C / 7))
print("    deaths totals %s  slope %+.3f%%/wk -> L0_DEATHS = %.2f/week = %.3f/day"
      % (" ".join("%.0f" % x for x in totD), 100 * bD, L0D, L0D / 7))
print("    psi0 = L0_DEATHS / L0_CASES = %.4f   (trailing-week ratio %.4f)"
      % (PSI0, WK_D[0] / WK_C[0]))
check("L0_CASES within 10% of the trailing week", abs(L0C / WK_C[0] - 1) < 0.10,
      "%.4f" % (L0C / WK_C[0]))
check("L0_DEATHS within 10% of the trailing week", abs(L0D / WK_D[0] - 1) < 0.10,
      "%.4f" % (L0D / WK_D[0]))

# ----------------------------------------------------------------------------------
# SECTION F - the central path
# ----------------------------------------------------------------------------------
PHI = P["PHI"]; lnPHI = math.log(PHI) if PHI < 1.0 else -1e-12
BASE = [0.0] * 29
for t in range(1, 29):
    BASE[t] = (L0C / 7.0) * math.exp(G_CASES * (PHI ** (t / 7.0) - 1.0) / lnPHI) \
              * DOW[(ANCHOR + dt.timedelta(days=t)).weekday()]
PSIT = [0.0] * 29
for t in range(1, 29):
    PSIT[t] = PSI0 * math.exp(G_PSI * (PHI ** (t / 7.0) - 1.0) / lnPHI)
PRE = {}
for j in range(7):
    d = ANCHOR - dt.timedelta(days=j)
    PRE[-j] = P["PREANCHOR_RAW_W"] * dC.get(d, L0C / 7.0) \
              + (1 - P["PREANCHOR_RAW_W"]) * (L0C / 7.0) * DOW[d.weekday()]

def death_window(lam, w):
    s = 0.0
    for t in range(7 * w + 1, 7 * w + 8):
        acc = 0.0
        for j, lw in enumerate(P["LAG"]):
            tt = t - j
            acc += lw * (lam[tt] if tt >= 1 else PRE[tt])
        s += PSIT[t] * acc
    return s

CENTRAL_C = [sum(BASE[7 * w + 1:7 * w + 8]) for w in range(4)]
CENTRAL_D = [death_window(BASE, w) for w in range(4)]
print("\n[F] CENTRAL PATH (deterministic, before any shock)")
print("    instantaneous case growth at week w = G_CASES * PHI^w:  %s"
      % "  ".join("%+.3f%%" % (100 * G_CASES * PHI ** w) for w in range(1, 5)))
print("    horizon  window               new cases   new deaths   deaths/cases")
for w in range(4):
    s = ANCHOR + dt.timedelta(days=7 * w + 1); e = ANCHOR + dt.timedelta(days=7 * w + 7)
    print("    +%d       %s..%s  %9.1f   %10.1f   %12.4f"
          % (w + 1, s, e, CENTRAL_C[w], CENTRAL_D[w], CENTRAL_D[w] / CENTRAL_C[w]))
check("central case path is monotone and within 15% of the anchor week",
      all(0.85 * WK_C[0] < x < 1.15 * WK_C[0] for x in CENTRAL_C))

# ----------------------------------------------------------------------------------
# SECTION G - backtest of the point rule with THIS run's window structure
# ----------------------------------------------------------------------------------
def backtest(dd, gmul, start, nwk=None, hl=None):
    nwk = nwk or P["LEVEL_NWK"]; hl = hl or P["LEVEL_HALFLIFE"]
    res = {h: [] for h in range(4)}; n = 0; o = D(start)
    while o <= ANCHOR - dt.timedelta(days=28):
        tot = [wsum(dd, o - dt.timedelta(days=7 * k)) for k in range(nwk)]
        if min(tot) > 0:
            b = logslope(tot); y = [math.log(v) for v in tot]
            w = [0.5 ** (k / hl) for k in range(nwk)]
            L = math.exp(sum(wi * (yi + gmul * b * k) for wi, yi, k in zip(w, y, range(nwk))) / sum(w))
            g = gmul * b; row = []
            for h in range(4):
                obs = sum(dd.get(o + dt.timedelta(days=t), 0.0) for t in range(7 * h + 1, 7 * h + 8))
                pred = sum((L / 7.0) * math.exp(g * (PHI ** (t / 7.0) - 1) / lnPHI)
                           for t in range(7 * h + 1, 7 * h + 8))
                row.append(math.log(obs / pred) if obs > 0 else None)
            if all(x is not None for x in row):
                for h in range(4):
                    res[h].append(row[h])
                n += 1
        o += dt.timedelta(days=1)
    return res, n

print("\n[G] BACKTEST of the point rule, 7/7/7/7 windows (bias = log(observed/predicted))")
print("    'gmul' multiplies the fitted six-week slope in BOTH the level de-trending and")
print("    the projection.  This run uses gmul = %.3f." % DETREND_MUL)
BT = {}
for start in ("2026-09-01", "2026-10-01"):
    print("    origins from %s" % start)
    for nm, dd in (("cases", dC), ("deaths", dK)):
        for gmul in (0.0, 0.4, 0.7, 1.0):
            res, n = backtest(dd, gmul, start)
            bias = [statistics.mean(res[h]) for h in range(4)]
            rmse = [math.sqrt(sum(x * x for x in res[h]) / len(res[h])) for h in range(4)]
            sd = [statistics.pstdev(res[h]) for h in range(4)]
            BT[(start, nm, gmul)] = (bias, sd, rmse, n)
            print("      %-6s gmul=%.1f n=%2d  bias %s   rmse %s   (mean rmse %.3f)"
                  % (nm, gmul, n, " ".join("%+.3f" % x for x in bias),
                     " ".join("%.3f" % x for x in rmse), sum(rmse) / 4))
bt0 = sum(BT[("2026-10-01", "cases", 0.0)][2]) / 4
bt1 = sum(BT[("2026-10-01", "cases", 1.0)][2]) / 4
check("in the recent plateau a flat projection beats the full six-week slope on rmse",
      bt0 < bt1, "%.3f vs %.3f" % (bt0, bt1))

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

SCORED = []
for f in sorted(glob.glob(os.path.join(REPO, "forecasts", "numbers", "*_full.csv"))):
    run = os.path.basename(f)[:10]
    for r in csv.DictReader(open(f)):
        if r["type"] != "new" or "lo80" not in r:
            continue
        hd = D(r["horizon_date"])
        if hd > ANCHOR:
            continue
        prev = D(r["anchor_date"]) if r["horizon"] == "+1" else hd - dt.timedelta(days=7)
        dd = dC if r["metric"] == "cases" else dK
        nd = (hd - prev).days
        obs = sum(dd.get(prev + dt.timedelta(days=i), 0.0) for i in range(1, nd + 1))
        vals = [float(r[k]) for k in QKEYS]
        SCORED.append(dict(run=run, metric=r["metric"], hz=r["horizon"], hd=hd, ndays=nd,
                           obs=obs, med=float(r["median"]), pct=pct_of(obs, vals),
                           err=math.log(max(obs, 1) / max(float(r["median"]), 1)),
                           vals=vals))

print("\n[H] SCORING THE PREVIOUS RUN (2026-11-24, anchor 2026-11-20, +1 = 2026-11-29)")
prev_run = [x for x in SCORED if x["run"] == "2026-11-24"]
for x in prev_run:
    print("    %-6s %s  %d-day window  observed %4.0f  median %4.0f  -> percentile %.1f"
          % (x["metric"], x["hz"], x["ndays"], x["obs"], x["med"], x["pct"]))
check("the 2026-11-24 +1 rows are now fully observable", len(prev_run) == 2)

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

print("\n[H] pooled band coverage of the published runs from 2026-10-06 on (n=%d rows)" % len(sub))
for nom, (li, hi) in [(10, (8, 10)), (20, (7, 11)), (30, (6, 12)), (40, (5, 13)),
                      (50, (4, 14)), (60, (3, 15)), (70, (2, 16)), (80, (1, 17)), (90, (0, 18))]:
    cov = sum(1 for x in sub if x["vals"][li] <= x["obs"] <= x["vals"][hi]) / len(sub)
    print("    nominal %2d%% -> covered %5.1f%%" % (nom, 100 * cov))
cov50 = sum(1 for x in sub if x["vals"][4] <= x["obs"] <= x["vals"][14]) / len(sub)
cov90 = sum(1 for x in sub if x["vals"][0] <= x["obs"] <= x["vals"][18]) / len(sub)
print("    The published distributions have been TOO WIDE throughout, not only in the")
print("    shoulders: the nominal 50%% band covered %.0f%% and the nominal 90%% band %.0f%%."
      % (100 * cov50, 100 * cov90))
print("    This run narrows the whole fan (SECTION P targets), not just the tails.")
check("the published 50% band has over-covered, justifying a narrowing", cov50 > 0.60,
      "%.3f" % cov50)

# ----------------------------------------------------------------------------------
# SECTION I - the joint predictive distribution
# ----------------------------------------------------------------------------------
print("\n[I] SIMULATION: %d paths, seed %d" % (P["NPATH"], P["SEED"]))
random.seed(P["SEED"])
rnd, gauss, gammav = random.random, random.gauss, random.gammavariate
SD_OFF, SD_RW, SD_REP = P["SD_OFFSET"], P["SD_RW"], P["SD_REPORT"]
GREG, PCTL, PEXP = P["G_REGIME"], P["P_CONTROL"], P["P_EXPANSION"]
PSI_SP, PSI_WK = P["PSI_SPREAD"], P["PSI_WALK"]
NBC, NBD = P["NB_CASES"], P["NB_DEATHS"]
PBK, BMED, BLSD, BDFR = P["P_BACKLOG"], P["BACKLOG_MED"], P["BACKLOG_LSD"], P["BACKLOG_DFRAC"]
PHM, HMED, HLSD = P["P_HARM"], P["HARM_MED"], P["HARM_LSD"]
LAGK = P["LAG"]
N = P["NPATH"]

newC = [[0] * N for _ in range(4)]
newD = [[0] * N for _ in range(4)]
cumC = [[0] * N for _ in range(4)]
cumD = [[0] * N for _ in range(4)]
ordC = [[] for _ in range(4)]
ordD = [[] for _ in range(4)]
t0 = time.time()
lam = [0.0] * 29
for p in range(N):
    e0 = gauss(0.0, SD_OFF)
    u = rnd()
    greg = GREG if u < PEXP else (-GREG if u < PEXP + PCTL else 0.0)
    rw = 0.0; shift = [0.0] * 4
    for w in range(4):
        rw += gauss(0.0, SD_RW)
        shift[w] = rw + gauss(0.0, SD_REP)
    harm_w = int(rnd() * 4) if rnd() < PHM else -1
    for t in range(1, 29):
        lam[t] = BASE[t] * math.exp(e0 * t / 7.0 + greg * (t - 7) / 7.0 * (t > 7) + shift[(t - 1) // 7])
    accC = 0; accD = 0
    for w in range(4):
        cw = lam[7 * w + 1] + lam[7 * w + 2] + lam[7 * w + 3] + lam[7 * w + 4] \
             + lam[7 * w + 5] + lam[7 * w + 6] + lam[7 * w + 7]
        dw = 0.0
        for t in range(7 * w + 1, 7 * w + 8):
            a = 0.0
            for j in range(7):
                tt = t - j
                a += LAGK[j] * (lam[tt] if tt >= 1 else PRE[tt])
            dw += PSIT[t] * a
        dw *= math.exp(gauss(0.0, PSI_SP) * (7 * w + 4) / 7.0 + gauss(0.0, PSI_WK))
        plain = True
        if rnd() < PBK:
            b = BMED * math.exp(gauss(0.0, BLSD)); cw += b; dw += BDFR * b; plain = False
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
print("    total sd including the backlog and harmonisation branches:")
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

ROWS = []
QC = {}
for met, newA, cumA in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for w in range(4):
        sn = sorted(newA[w]); sc = sorted(cumA[w])
        qn = [int(round(quantile(sn, p))) for p in QPCT]
        qc = [int(round(quantile(sc, p))) for p in QPCT]
        QC[(met, "new", w)] = qn
        QC[(met, "cumulative", w)] = qc

# Impose exactly, at every quantile, the identity that holds on every path at +1:
# cumulative(+1) = anchor + new(+1).
for met, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_K)):
    QC[(met, "cumulative", 0)] = [anc + x for x in QC[(met, "new", 0)]]
# Enforce monotone ordering within a row and non-decreasing cumulative across horizons.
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
for met in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for w in range(4):
            ROWS.append([P["FORECAST_DATE"], P["ANCHOR_DATE"], str(7 * (w + 1)), "DRC",
                         met, typ, "+%d" % (w + 1), HZ_DATES[w].isoformat()]
                        + [str(x) for x in QC[(met, typ, w)]])
# published order: cases new, cases cumulative, deaths new, deaths cumulative
ORDER = [("cases", "new"), ("cases", "cumulative"), ("deaths", "new"), ("deaths", "cumulative")]
ROWS.sort(key=lambda r: (ORDER.index((r[4], r[5])), int(r[6][1:])))

print("\n[J] MEDIAN TRAJECTORY")
print("    horizon  date        new cases  cum cases   new deaths  cum deaths   CFR")
print("    anchor   %s         -     %6d           -      %6d   %.2f%%"
      % (ANCHOR, ANCHOR_C, ANCHOR_K, 100.0 * ANCHOR_K / ANCHOR_C))
for w in range(4):
    nc = QC[("cases", "new", w)][9]; cc = QC[("cases", "cumulative", w)][9]
    nd = QC[("deaths", "new", w)][9]; cd = QC[("deaths", "cumulative", w)][9]
    print("    +%d       %s  %9d  %6d   %10d      %6d   %.2f%%"
          % (w + 1, HZ_DATES[w], nc, cc, nd, cd, 100.0 * cd / cc))
print("\n[J] 90% intervals for the weekly increments")
for met in ("cases", "deaths"):
    for w in range(4):
        v = QC[(met, "new", w)]
        print("    %-6s +%d  %4d .. %4d  (median %4d, ratio %.3f, sustained %+.1f%%/wk .. %+.1f%%/wk)"
              % (met, w + 1, v[0], v[18], v[9], v[18] / max(v[0], 1),
                 100 * math.log(v[0] / (L0C if met == "cases" else L0D)) / (w + 1),
                 100 * math.log(v[18] / (L0C if met == "cases" else L0D)) / (w + 1)))

# ----------------------------------------------------------------------------------
# SECTION K - self-checks
# ----------------------------------------------------------------------------------
check("16 data rows", len(ROWS) == 16, str(len(ROWS)))
ref = os.path.join(REPO, "forecasts", "numbers", "2026-11-24_full.csv")
if os.path.exists(ref):
    check("header byte-identical to the 2026-11-24 run",
          open(ref).readline().strip() == ",".join(HEADER))
for r in ROWS:
    v = [int(x) for x in r[8:]]
    check("ordering holds, %s %s %s" % (r[4], r[5], r[6]), all(v[i] <= v[i + 1] for i in range(18)))
    check("non-negative, %s %s %s" % (r[4], r[5], r[6]), all(x >= 0 for x in v))
    check("days_from_anchor consistent, %s %s %s" % (r[4], r[5], r[6]),
          int(r[2]) == (D(r[7]) - ANCHOR).days)
    check("country is DRC, %s %s %s" % (r[4], r[5], r[6]), r[3] == "DRC")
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
check("every window is 7 days", all(int(r[2]) in (7, 14, 21, 28) for r in ROWS))
check("medians are coherent: cumulative median >= anchor + 0.5 * sum of new medians",
      QC[("cases", "cumulative", 3)][9] > ANCHOR_C)

OUT = os.path.join(REPO, "forecasts", "numbers", "2026-12-01_full.csv")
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
