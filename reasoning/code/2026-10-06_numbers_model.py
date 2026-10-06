#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.

forecast_date      2026-10-06  (pipeline runtime contract)
information cutoff 2026-10-06T00:00Z
target             REPORTED, laboratory-CONFIRMED national cumulative cases and deaths
                   (`national_cumulative_confirmed_cases` / `..._confirmed_deaths`)
output             forecasts/numbers/2026-10-06_full.csv   (16 rows, 27-column header)

Run:   python3 reasoning/code/2026-10-06_numbers_model.py

Deterministic (seed 20261006, 200 000 Monte-Carlo paths), pure standard library.
Every number in the CSV is produced here; no forecast value is typed in by hand.
Each judgement call is a NAMED PARAMETER in section P with its evidence in the comment.
The script prints the whole derivation and exits non-zero if any self-check fails.

This forecasts reported COUNTS only - not true epidemic size, not the timing of a
curve-shape change, not spillover, not under-ascertainment.
"""

import csv, datetime, math, os, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUTCSV = os.path.join(ROOT, "forecasts", "numbers", "2026-10-06_full.csv")
PRIORDIR = os.path.join(ROOT, "forecasts", "numbers")

FORECAST_DATE = datetime.date(2026, 10, 6)
CUTOFF        = datetime.date(2026, 10, 6)   # 00:00Z -> nothing published on 10-06 is used
SEED          = 20261006
NPATH         = 200_000

FAIL = []
def check(cond, msg):
    if cond:
        print("  [ok]   " + msg)
    else:
        print("  [FAIL] " + msg)
        FAIL.append(msg)

def hdr(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)

# ---------------------------------------------------------------------------
# A. REFERENCE SERIES AND ANCHOR
# ---------------------------------------------------------------------------
hdr("A. Reference series (the only source of current-outbreak figures)")

S = {}
with open(SERIES, newline="") as fh:
    for r in csv.DictReader(fh):
        c, d = r["national_cumulative_confirmed_cases"], r["national_cumulative_confirmed_deaths"]
        if r["nom"] == "DRC" and c and d:
            S[datetime.date.fromisoformat(r["date"])] = (int(c), int(d))
DATES = sorted(k for k in S if k <= CUTOFF)
ANCHOR_DATE = DATES[-1]
ANCHOR_C, ANCHOR_D = S[ANCHOR_DATE]
print("  anchor_date = %s (%s)" % (ANCHOR_DATE, ANCHOR_DATE.strftime("%A")))
print("  anchor cases  = %d" % ANCHOR_C)
print("  anchor deaths = %d" % ANCHOR_D)
print("  anchor cumulative reported CFR = %.4f" % (ANCHOR_D / ANCHOR_C))
check(ANCHOR_DATE == datetime.date(2026, 10, 2), "anchor_date is 2026-10-02 (latest reported on/before cutoff)")
check((ANCHOR_C, ANCHOR_D) == (8442, 4080), "anchor = 8442 confirmed cases / 4080 confirmed deaths")

# daily increments on consecutive-day pairs only
DAILY = {}
for i in range(1, len(DATES)):
    a, b = DATES[i - 1], DATES[i]
    if (b - a).days == 1:
        DAILY[b] = (S[b][0] - S[a][0], S[b][1] - S[a][1])

def wk(end):
    """7-day new (cases, deaths) ending `end` inclusive."""
    st = end - datetime.timedelta(days=7)
    return (S[end][0] - S[st][0], S[end][1] - S[st][1])

WEEKS = []                                   # anchor-aligned (Friday-ending) weekly table
for k in range(11, -1, -1):
    e = ANCHOR_DATE - datetime.timedelta(days=7 * k)
    if e in S and (e - datetime.timedelta(days=7)) in S:
        c, d = wk(e)
        WEEKS.append((e, c, d))
print("\n  week ending   new cases   new deaths   deaths/cases   ratio vs prev")
prev = None
for e, c, d in WEEKS:
    rr = ("%.3f" % (c / prev)) if prev else "  -  "
    print("  %s %10d %12d %13.4f %13s" % (e, c, d, d / c, rr))
    prev = c
W_CASES = [c for _, c, _ in WEEKS]
W_DEATHS = [d for _, _, d in WEEKS]
ANCHOR_WEEK_C, ANCHOR_WEEK_D = W_CASES[-1], W_DEATHS[-1]
PREV_WEEK_C = W_CASES[-2]
check((ANCHOR_WEEK_C, ANCHOR_WEEK_D) == (453, 228), "anchor week (2026-09-26..10-02) = 453 cases / 228 deaths")
check(PREV_WEEK_C == 375, "previous week (2026-09-19..09-25) = 375 cases")

# ---------------------------------------------------------------------------
# B. FRAME
# ---------------------------------------------------------------------------
hdr("B. Frame")

HORIZ = []
d = FORECAST_DATE + datetime.timedelta(days=1)
while len(HORIZ) < 4:
    if d.weekday() == 6:                      # Sunday
        HORIZ.append(d)
    d += datetime.timedelta(days=1)
DFA = [(h - ANCHOR_DATE).days for h in HORIZ]
print("  forecast_date %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
print("  horizons      %s" % ", ".join("+%d %s (%+d d from anchor)" % (i + 1, h, n)
                                       for i, (h, n) in enumerate(zip(HORIZ, DFA))))
check(HORIZ == [datetime.date(2026, 10, 11), datetime.date(2026, 10, 18),
                datetime.date(2026, 10, 25), datetime.date(2026, 11, 1)],
      "horizons are the first four Sundays strictly after forecast_date")
check(DFA == [9, 16, 23, 30], "days_from_anchor = 9 / 16 / 23 / 30")
SPAN = [DFA[0]] + [DFA[i] - DFA[i - 1] for i in range(1, 4)]
check(SPAN == [9, 7, 7, 7], "+1 `new` covers a 9-day bridging interval, +2..+4 cover 7 days")

# ---------------------------------------------------------------------------
# C. DIAGNOSTICS - reporting artifacts, day-of-week, growth fits
# ---------------------------------------------------------------------------
hdr("C. Diagnostics")

# C1 - the one documented retrospective dump in this outbreak
DUMP_DATE = datetime.date(2026, 7, 22)       # DHIS2 harmonisation of the Ituri / North Kivu DBs
print("  C1 backlog check: %s increment = %s (the documented DHIS2 harmonisation)"
      % (DUMP_DATE, DAILY.get(DUMP_DATE)))
# The longest window actually used to FIT growth is 8 weekly points (section C3) and 56 daily
# points (section C2); the displayed 12-week table is diagnostic only.
MAX_FIT_WEEKS, MAX_FIT_DAYS = 8, 56
first_fitted_week_start = (ANCHOR_DATE - datetime.timedelta(days=7 * MAX_FIT_WEEKS - 1))
first_fitted_day = ANCHOR_DATE - datetime.timedelta(days=MAX_FIT_DAYS - 1)
check(first_fitted_week_start > DUMP_DATE and first_fitted_day > DUMP_DATE,
      "no week or day used to fit growth touches the 2026-07-22 dump "
      "(weekly fits start %s, daily fits start %s)" % (first_fitted_week_start, first_fitted_day))

# C1b - agreement with the one public figure quoted at the cutoff (WHO DON618, 25 Sep 2026)
check(S[datetime.date(2026, 9, 23)] == (7890, 3799),
      "WHO Disease Outbreak News 2026-DON618 (25 Sep 2026): 7 890 confirmed cases / 3 799 deaths "
      "as of 23 Sep 2026 reproduces the in-repo series exactly")

# C2 - Poisson GLM on daily counts: log-linear trend (per week) + day-of-week factors
def irls_poisson(series, window):
    ds = [x for x in sorted(series) if 0 <= (ANCHOR_DATE - x).days < window]
    y = [series[x] for x in ds]
    X = [[1.0, (x - ANCHOR_DATE).days / 7.0] + [1.0 if x.weekday() == k else 0.0 for k in range(1, 7)]
         for x in ds]
    p = len(X[0]); beta = [0.0] * p; beta[0] = math.log(sum(y) / len(y))
    for _ in range(100):
        mu = [math.exp(sum(b * v for b, v in zip(beta, row))) for row in X]
        A = [[0.0] * p for _ in range(p)]; rhs = [0.0] * p
        for row, yy, mm in zip(X, y, mu):
            eta = sum(b * v for b, v in zip(beta, row))
            z = eta + (yy - mm) / mm
            for i in range(p):
                rhs[i] += mm * row[i] * z
                for j in range(p):
                    A[i][j] += mm * row[i] * row[j]
        M = [A[i][:] + [rhs[i]] for i in range(p)]
        for i in range(p):
            pv = max(range(i, p), key=lambda r: abs(M[r][i])); M[i], M[pv] = M[pv], M[i]
            dv = M[i][i]
            for j in range(i, p + 1): M[i][j] /= dv
            for r in range(p):
                if r != i and M[r][i]:
                    f = M[r][i]
                    for j in range(i, p + 1): M[r][j] -= f * M[i][j]
        nb = [M[i][p] for i in range(p)]
        done = max(abs(a - b) for a, b in zip(nb, beta)) < 1e-11
        beta = nb
        if done: break
    mu = [math.exp(sum(b * v for b, v in zip(beta, row))) for row in X]
    disp = sum((yy - mm) ** 2 / mm for yy, mm in zip(y, mu)) / (len(y) - p)
    raw = [1.0] + [math.exp(beta[2 + k - 1]) for k in range(1, 7)]
    m = sum(raw) / 7.0
    return beta[1], [v / m for v in raw], disp

CASE_DAILY = {k: v[0] for k, v in DAILY.items()}
DEATH_DAILY = {k: v[1] for k, v in DAILY.items()}

DOW_WINDOWS = (28, 35, 42, 56)               # DOW_WINDOWS - averaged so no single window sets the index
glm_case = {w: irls_poisson(CASE_DAILY, w) for w in (21, 28, 35, 42, 56)}
glm_death = {w: irls_poisson(DEATH_DAILY, w) for w in (21, 28, 35, 42, 56)}
print("\n  C2 Poisson GLM, daily CASES (trend per week + day-of-week):")
for w in sorted(glm_case):
    b, idx, dp = glm_case[w]
    print("     %2dd  slope %+.4f  ratio %.3f  dispersion %.2f" % (w, b, math.exp(b), dp))
print("  C2 Poisson GLM, daily DEATHS:")
for w in sorted(glm_death):
    b, idx, dp = glm_death[w]
    print("     %2dd  slope %+.4f  ratio %.3f  dispersion %.2f" % (w, b, math.exp(b), dp))

DOW = [sum(glm_case[w][1][k] for w in DOW_WINDOWS) / len(DOW_WINDOWS) for k in range(7)]
DOW = [v * 7.0 / sum(DOW) for v in DOW]
print("\n  adopted day-of-week index (Mon..Sun, mean 1): " + " ".join("%.3f" % v for v in DOW))
check(abs(sum(DOW) - 7.0) < 1e-9, "day-of-week index sums to 7")
check(DOW[6] == min(DOW), "Sunday is the weakest reporting day, as in every prior run")

# weekly-equivalent length of each horizon window, day-of-week weighted
def window_weight(start, end):
    s = sum(DOW[(start + datetime.timedelta(days=i)).weekday()]
            for i in range((end - start).days + 1))
    return s / 7.0
WW = []
st = ANCHOR_DATE + datetime.timedelta(days=1)
for h in HORIZ:
    WW.append(window_weight(st, h)); st = h + datetime.timedelta(days=1)
print("  weekly-equivalent window lengths: " + " ".join("%.4f" % v for v in WW))
check(abs(WW[0] - 9.0 / 7.0) < 0.05 and WW[0] < 9.0 / 7.0,
      "+1 9-day window is worth %.4f weeks - below the naive 9/7 = 1.2857 because it carries "
      "two Sundays and two Saturdays" % WW[0])
for k in (1, 2, 3):
    check(abs(WW[k] - 1.0) < 1e-9, "+%d window is exactly one week (weight 1.0000)" % (k + 1))

# C3 - log-linear OLS on weekly new cases / deaths
def ols(ys):
    n = len(ys); xs = list(range(n))
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    res = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in res) / (n - 2)
    return b, math.sqrt(s2 / sxx)

OLS_WINDOWS = (4, 5, 6, 8)                   # OLS_WINDOWS - same four windows as every prior run
print("\n  C3 log-linear OLS on log(weekly new cases):")
num = den = 0.0
for w in OLS_WINDOWS:
    b, se = ols([math.log(c) for c in W_CASES[-w:]])
    print("     last %2d weeks: slope %+.4f  se %.4f  ratio %.3f" % (w, b, se, math.exp(b)))
    num += b / se ** 2; den += 1 / se ** 2
G_OLS = num / den
print("     inverse-variance blend: %+.4f  (ratio %.3f)" % (G_OLS, math.exp(G_OLS)))
G_GLM = sum(glm_case[w][0] for w in (21, 28, 35, 42)) / 4.0
print("  C3 mean of the four Poisson GLM case slopes (21/28/35/42 d): %+.4f (ratio %.3f)"
      % (G_GLM, math.exp(G_GLM)))
G_TOP = 0.5 * (G_OLS + G_GLM)                # rule, not a judgement: equal say to both fit families
print("  adopted g_top = midpoint of the two pooled reads = %+.4f  (ratio %.4f)"
      % (G_TOP, math.exp(G_TOP)))
check(min(G_OLS, G_GLM) <= G_TOP <= max(G_OLS, G_GLM), "g_top lies between the two pooled top-down reads")

# C4 - week-to-week volatility of the weekly case series (excludes the dump week)
steps = []
for i in range(1, len(W_CASES)):
    if WEEKS[i][0] - datetime.timedelta(days=6) > DUMP_DATE:
        steps.append(math.log(W_CASES[i] / W_CASES[i - 1]))
mstep = sum(steps) / len(steps)
SD_STEP = math.sqrt(sum((s - mstep) ** 2 for s in steps) / (len(steps) - 1))
print("\n  C4 week-to-week log innovation of weekly new cases (n=%d, dump week excluded):"
      % len(steps))
print("     mean %+.4f   sd %.4f" % (mstep, SD_STEP))

# ---------------------------------------------------------------------------
# D. PROVINCIAL DECOMPOSITION (bottom-up), from the in-repo INSP daily splits
# ---------------------------------------------------------------------------
hdr("D. Provincial decomposition")

# Transcribed verbatim from INSP situation reports N 120-141 as quoted in
# data/spread-summaries/spread_summary.json (DRC country record).
# date -> (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
PROV = {
    "2026-09-11": (33, 50, 6, 1, 1, 0), "2026-09-12": (44, 37, 3, 3, 0, 0),
    "2026-09-13": (44, 12, 2, 0, 0, 0), "2026-09-14": (57, 21, 9, 0, 0, 0),
    "2026-09-15": (35, 21, 0, 1, 2, 0), "2026-09-16": (41, 27, 2, 1, 0, 0),
    "2026-09-17": (37, 20, 4, 5, 0, 0), "2026-09-18": (46, 18, 6, 3, 0, 0),
    "2026-09-19": (38, 14, 5, 1, 0, 0), "2026-09-20": (34, 23, 4, 0, 0, 0),
    "2026-09-21": (19, 13, 5, 3, 0, 0), "2026-09-22": (35, 11, 0, 0, 0, 1),
    "2026-09-23": (31, 31, 6, 1, 1, 0), "2026-09-24": (35, 17, 3, 0, 1, 0),
    "2026-09-25": (31,  9, 3, 0, 0, 0), "2026-09-26": (57, 17, 3, 0, 1, 0),
    "2026-09-27": (27, 18, 4, 0, 0, 0), "2026-09-28": (36, 12, 5, 2, 0, 0),
    "2026-09-29": (32, 17, 4, 0, 0, 0), "2026-09-30": (43, 31, 2, 0, 0, 0),
    "2026-10-01": (49, 23, 3, 1, 0, 0), "2026-10-02": (28, 33, 3, 2, 0, 0),
}
PROV = {datetime.date.fromisoformat(k): v for k, v in PROV.items()}
bad = [str(d) for d, v in PROV.items() if sum(v) != CASE_DAILY[d]]
check(not bad, "every INSP daily provincial split sums exactly to the national daily increment "
               "in the reference series (22 days checked)")
if bad:
    print("      mismatching days: " + ", ".join(bad))

PNAMES = ["Ituri", "North Kivu", "Haut-Uele", "Other"]
def prov_week(end):
    tot = [0, 0, 0, 0]
    for i in range(7):
        v = PROV[end - datetime.timedelta(days=i)]
        tot[0] += v[0]; tot[1] += v[1]; tot[2] += v[2]; tot[3] += v[3] + v[4] + v[5]
    return tot
PW = [prov_week(ANCHOR_DATE - datetime.timedelta(days=7 * k)) for k in (2, 1, 0)]
PWE = [ANCHOR_DATE - datetime.timedelta(days=7 * k) for k in (2, 1, 0)]
print("\n  weekly new confirmed cases by province (anchor-aligned weeks)")
print("     province       %s  %s  %s" % tuple(str(x) for x in PWE))
for i, nm in enumerate(PNAMES):
    print("     %-13s %11d %11d %11d" % (nm, PW[0][i], PW[1][i], PW[2][i]))
print("     %-13s %11d %11d %11d" % ("TOTAL", sum(PW[0]), sum(PW[1]), sum(PW[2])))
for j, e in enumerate(PWE):
    check(sum(PW[j]) == dict((d, c) for d, c, _ in WEEKS)[e],
          "provincial split closes exactly on the national weekly total for w/e %s (%d)"
          % (e, sum(PW[j])))

# ---------------------------------------------------------------------------
# P. PARAMETERS - every judgement call, named, with the evidence it rests on
# ---------------------------------------------------------------------------
hdr("P. Parameters")

# -- growth -----------------------------------------------------------------
PROV_STEP1_WEIGHT = 0.50   # weight on the 1-step provincial log step vs the 2-step/week rate.
                           # Kept at the prior run's value: it is a rule, not a per-province call.
PROV_DAMP         = 0.50   # damping applied to every province's blended rate. Literature-warranted
                           # mean reversion (Funk et al. 2019: calibration deteriorates with horizon).
OTHER_FLOOR       = 0.00   # "Other" (Tshopo+Bas-Uele+Sud Ubangi) runs at 5-15 cases/week, so its
                           # realised step is noise, and it is the geographic-expansion channel
                           # (64/167 health zones, 7 provinces; Alimbongo, North Kivu, newly affected
                           # 2026-10-02). Projecting a decline off noise is not defensible: floor at flat.
BOTTOM_UP_WEIGHT  = 0.45   # weight on the bottom-up read in the central growth blend. DOWN from 0.60
                           # last run: the two reads now straddle zero instead of agreeing to 4 d.p.,
                           # so the weight is load-bearing, and the bottom-up gives half its weight to
                           # a single week's step in a series whose week-to-week log sd is ~0.18 (C4).
                           # It stays near one-half because the decomposition closes exactly in all
                           # three weeks and is the only read that sees North Kivu's rebound.
LEVEL_BLEND_PREV  = 0.12   # geometric blend of the anchor week onto the previous week for the level.
                           # The resulting L0 is checked below against the 10-day day-of-week-neutral
                           # trailing rate. Small because the medRxiv rolling-origin evaluation of THIS
                           # outbreak found a recent-7-day-mean baseline the most accurate point
                           # forecaster for confirmed cases at 7-21 days.
PHI               = 0.85   # damped-trend factor; cumulative damping D_k = sum phi^(j-1), j=1..k

# -- deaths -----------------------------------------------------------------
PSI_LAG_W = 0.80   # weight on the CURRENT window's case rate in the incident death ratio.
                   # Raised from 0.65 last run: 160 of the anchor week's 228 confirmed deaths (70%)
                   # were community deaths confirmed by post-mortem swab, which enter the case series
                   # and the death series on the SAME day, so most deaths do not lag at all.
PSI0_MODE = "pooled2"  # psi0 is taken from the data (2-week pooled lag-blended ratio), then nudged
PSI0_NUDGE = 1.006     # to 0.485: within the 2/3/4-week pooled envelope and at its top, because the
                       # anchor week realised 0.521 and the post-mortem share is high and rising.
PSI_DRIFT = 0.000  # no drift: Ituri's falling share of weekly confirmations argues psi down, its
                   # rising post-mortem share argues psi up; the two cancel.

# -- uncertainty ------------------------------------------------------------
SD_LEVEL1   = 0.135  # step-1 log level shock. UP from 0.125: the two most recent weeks differ by 21%
                     # (375 -> 453) and the testing denominator moved the other way, so the level is
                     # less determined than last run.
SD_RW       = 0.145  # per-step log random walk (Funk et al. 2019: calibration "deteriorated rapidly
                     # at longer forecasting horizons"); the medRxiv evaluation of this outbreak found
                     # calibration held at 21 days but never at 28 - our +4 is 30 days from anchor.
SD_OFFSET   = 0.105  # persistent growth offset. UP from 0.085: the bottom-up (+0.039/wk) and top-down
                     # (-0.070/wk) reads now straddle zero, a spread of 0.109 log/week.
P_CONTROL   = 0.25   # control regime from +2. 21-day-over-21-day national decline is -19.7%; Ituri
G_CONTROL   = -0.080 # down over three weeks; Tshopo in a lull; CTE/vaccination capacity still scaling.
P_EXPANSION = 0.28   # expansion regime from +2 - now ABOVE control, a reversal from last run:
G_EXPANSION = +0.085 # North Kivu 118 -> 151 with a new health zone (Alimbongo) and Africa CDC calling
                     # repeatedly for more CTE/CT capacity there; national positivity 9.1% (25 Sep) ->
                     # 20.4% (2 Oct) on a FALLING denominator; ERVEBO stock-out halted Ituri
                     # vaccination 30 Sep-1 Oct; contact follow-up erratic and down to 73.1% (2 Oct).
NB_SIZE_CASES  = 100 # weekly observation noise, cases  (CV ~10% at a 450/week rate)
NB_SIZE_DEATHS = 150 # weekly observation noise, deaths (CV ~10.7% at a 210/week rate); daily
                     # quasi-Poisson dispersion is 2.1-2.8, which understates weekly noise.
PSI_SPREAD = 0.065   # log sd of the psi level. Realised lag-blended psi' over the last five weeks
PSI_WALK   = 0.040   # spans 0.440-0.521 (log sd ~0.068); spread+walk+obs reproduces that envelope.
P_BACKLOG  = 0.09    # per week. One documented retrospective dump (2026-07-22 DHIS2 harmonisation)
BACKLOG_MEDIAN = 110 # in ~16 weeks = 0.063 base, raised because INSP is intermittently omitting
BACKLOG_LOGSD  = 0.55# headline indicators and three provincial databases are still consolidating.
BACKLOG_DEATH_FRAC = 0.60  # the 2026-07-22 dump carried +369 cases / +236 deaths = 0.64 deaths per
                           # dumped case, far above the incident ratio, because retrospective
                           # case-finding is dominated by post-mortem confirmations.
CFR_LO, CFR_HI = 0.43, 0.57  # path-wise guard rail on implied cumulative reported CFR (anchor 48.3%)
CAL_HALF   = 0.5     # half of the coverage-implied correction is applied (section G)
CAL50_CAP  = 1.20

for k, v in sorted(dict(
        PROV_STEP1_WEIGHT=PROV_STEP1_WEIGHT, PROV_DAMP=PROV_DAMP, OTHER_FLOOR=OTHER_FLOOR,
        BOTTOM_UP_WEIGHT=BOTTOM_UP_WEIGHT, LEVEL_BLEND_PREV=LEVEL_BLEND_PREV, PHI=PHI,
        PSI_LAG_W=PSI_LAG_W, PSI_DRIFT=PSI_DRIFT, SD_LEVEL1=SD_LEVEL1, SD_RW=SD_RW,
        SD_OFFSET=SD_OFFSET, P_CONTROL=P_CONTROL, G_CONTROL=G_CONTROL,
        P_EXPANSION=P_EXPANSION, G_EXPANSION=G_EXPANSION, NB_SIZE_CASES=NB_SIZE_CASES,
        NB_SIZE_DEATHS=NB_SIZE_DEATHS, PSI_SPREAD=PSI_SPREAD, PSI_WALK=PSI_WALK,
        P_BACKLOG=P_BACKLOG, BACKLOG_MEDIAN=BACKLOG_MEDIAN,
        BACKLOG_DEATH_FRAC=BACKLOG_DEATH_FRAC, CFR_LO=CFR_LO, CFR_HI=CFR_HI).items()):
    print("  %-20s = %s" % (k, v))

# ---------------------------------------------------------------------------
# E. CENTRAL PATH
# ---------------------------------------------------------------------------
hdr("E. Central path")

print("  E1 bottom-up provincial growth")
adopted = []
for i, nm in enumerate(PNAMES):
    a, b, c = PW[0][i], PW[1][i], PW[2][i]
    s1 = math.log(c / b)
    s2 = math.log(c / a) / 2.0
    r = PROV_STEP1_WEIGHT * s1 + (1 - PROV_STEP1_WEIGHT) * s2
    r *= PROV_DAMP
    if nm == "Other":
        r = max(r, OTHER_FLOOR)
    adopted.append(r)
    print("     %-11s %3d -> %3d -> %3d   1-step %+.4f  2-step/wk %+.4f  adopted %+.4f"
          % (nm, a, b, c, s1, s2, r))
proj = sum(PW[2][i] * math.exp(adopted[i]) for i in range(4))
G_BU = math.log(proj / sum(PW[2]))
print("     one-step projection: " + " + ".join("%.1f" % (PW[2][i] * math.exp(adopted[i])) for i in range(4))
      + " = %.1f" % proj)
print("     g_bu = ln(%.1f / %d) = %+.4f /week   (ratio %.4f)" % (proj, sum(PW[2]), G_BU, math.exp(G_BU)))

G_CEN = BOTTOM_UP_WEIGHT * G_BU + (1 - BOTTOM_UP_WEIGHT) * G_TOP
print("\n  E2 central growth")
print("     g_cen = %.2f x (%+.4f) + %.2f x (%+.4f) = %+.4f /week  (ratio %.4f)"
      % (BOTTOM_UP_WEIGHT, G_BU, 1 - BOTTOM_UP_WEIGHT, G_TOP, G_CEN, math.exp(G_CEN)))
check(min(G_BU, G_TOP) <= G_CEN <= max(G_BU, G_TOP), "g_cen lies between the bottom-up and top-down reads")

L0 = ANCHOR_WEEK_C ** (1 - LEVEL_BLEND_PREV) * PREV_WEEK_C ** LEVEL_BLEND_PREV
print("\n  E3 level")
print("     L0 = %d^%.2f x %d^%.2f = %.1f  (%+.1f%% on the anchor week)"
      % (ANCHOR_WEEK_C, 1 - LEVEL_BLEND_PREV, PREV_WEEK_C, LEVEL_BLEND_PREV, L0,
         100 * (L0 / ANCHOR_WEEK_C - 1)))
# independent check: 10-day day-of-week-neutral trailing weekly-equivalent
t10 = ANCHOR_DATE - datetime.timedelta(days=10)
TR10 = (ANCHOR_C - S[t10][0]) / 10.0 * 7.0
TR14 = (ANCHOR_C - S[ANCHOR_DATE - datetime.timedelta(days=14)][0]) / 14.0 * 7.0
TR21 = (ANCHOR_C - S[ANCHOR_DATE - datetime.timedelta(days=21)][0]) / 21.0 * 7.0
TR28 = (ANCHOR_C - S[ANCHOR_DATE - datetime.timedelta(days=28)][0]) / 28.0 * 7.0
print("     trailing weekly-equivalents: 7d %.0f  10d %.1f  14d %.1f  21d %.1f  28d %.1f"
      % (ANCHOR_WEEK_C, TR10, TR14, TR21, TR28))
check(abs(L0 - TR10) / TR10 < 0.04,
      "L0 (%.1f) reproduces the 10-day day-of-week-neutral trailing rate (%.1f) to within 4%%"
      % (L0, TR10))
check(min(TR14, ANCHOR_WEEK_C) <= L0 <= max(TR21, ANCHOR_WEEK_C),
      "L0 sits inside the envelope of the 7/14/21-day trailing reads")

D = []
acc = 0.0
for k in range(4):
    acc += PHI ** k
    D.append(acc)
RATE = [L0 * math.exp(G_CEN * D[k]) for k in range(4)]
print("\n  E4 damped-trend central path (D_k = %s)" % " ".join("%.4f" % v for v in D))
NEW_C_CEN = [RATE[k] * WW[k] for k in range(4)]
for k in range(4):
    print("     +%d  weekly rate %7.1f   window %.4f wk   central new cases %7.1f"
          % (k + 1, RATE[k], WW[k], NEW_C_CEN[k]))

# deaths: incident ratio estimated under the same lag blend it is used in
print("\n  E5 incident death ratio psi'")
psis = []
for i in range(len(W_CASES) - 1, 0, -1):
    den = PSI_LAG_W * W_CASES[i] + (1 - PSI_LAG_W) * W_CASES[i - 1]
    psis.append((WEEKS[i][0], W_DEATHS[i], den, W_DEATHS[i] / den))
psis = psis[:5][::-1]
for e, dd, den, p in psis:
    print("     w/e %s  deaths %3d  lag-blended denominator %6.1f  psi' %.4f" % (e, dd, den, p))
def pooled(n):
    sel = psis[-n:]
    return sum(x[1] for x in sel) / sum(x[2] for x in sel)
P2, P3, P4 = pooled(2), pooled(3), pooled(4)
print("     pooled over last 2 / 3 / 4 weeks: %.4f / %.4f / %.4f" % (P2, P3, P4))
PSI0 = round(P2 * PSI0_NUDGE, 3)
print("     adopted PSI0 = %.3f" % PSI0)
check(min(P3, P4) <= PSI0 <= max(P2, P3, P4), "PSI0 lies inside the 2/3/4-week pooled psi' envelope")
rep = PSI0 * (PSI_LAG_W * ANCHOR_WEEK_C + (1 - PSI_LAG_W) * PREV_WEEK_C)
print("     anchor-week reproduction: %.3f x %.1f = %.1f vs %d realised (%+.1f%%)"
      % (PSI0, PSI_LAG_W * ANCHOR_WEEK_C + (1 - PSI_LAG_W) * PREV_WEEK_C, rep,
         ANCHOR_WEEK_D, 100 * (rep / ANCHOR_WEEK_D - 1)))
check(abs(rep / ANCHOR_WEEK_D - 1) < 0.12, "PSI0 reproduces the anchor week's deaths to within 12%")

DRATE = []
prev_rate = float(ANCHOR_WEEK_C)
for k in range(4):
    DRATE.append(PSI0 * (PSI_LAG_W * RATE[k] + (1 - PSI_LAG_W) * prev_rate))
    prev_rate = RATE[k]
NEW_D_CEN = [DRATE[k] * WW[k] for k in range(4)]
cc, dd = ANCHOR_C, ANCHOR_D
print("\n  E6 central trajectory (medians will differ slightly - these are the central path)")
for k in range(4):
    cc += NEW_C_CEN[k]; dd += NEW_D_CEN[k]
    print("     +%d %s  new cases %6.1f  new deaths %6.1f  cum %7.0f / %7.0f  implied CFR %.4f"
          % (k + 1, HORIZ[k], NEW_C_CEN[k], NEW_D_CEN[k], cc, dd, dd / cc))
check(CFR_LO < dd / cc < CFR_HI, "central-path implied cumulative CFR stays inside the guard rail")

# ---------------------------------------------------------------------------
# F. MONTE-CARLO - ONE joint predictive distribution over the four intervals
# ---------------------------------------------------------------------------
hdr("F. Simulation")

rng = random.Random(SEED)
def nb(mean, size):
    """Negative-binomial draw via a gamma-Poisson mixture."""
    if mean <= 0: return 0
    lam = rng.gammavariate(size, mean / size)
    # Knuth / normal-approx Poisson
    if lam < 30:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= rng.random()
            if p <= L: return k
            k += 1
    v = int(round(rng.gauss(lam, math.sqrt(lam))))
    return max(v, 0)

NEWC = [[] for _ in range(4)]; NEWD = [[] for _ in range(4)]
CUMC = [[] for _ in range(4)]; CUMD = [[] for _ in range(4)]
for _ in range(NPATH):
    z_level = rng.gauss(0.0, SD_LEVEL1)      # drawn ONCE - carried to all four steps
    z_off   = rng.gauss(0.0, SD_OFFSET)      # drawn ONCE - applied with weight D_k
    u = rng.random()                         # drawn ONCE - regime, applied from +2
    g_reg = G_CONTROL if u < P_CONTROL else (G_EXPANSION if u < P_CONTROL + P_EXPANSION else 0.0)
    z_psi = rng.gauss(0.0, PSI_SPREAD)       # drawn ONCE
    rw = 0.0; psi_rw = 0.0
    prev_rate = float(ANCHOR_WEEK_C)
    c_cum, d_cum = ANCHOR_C, ANCHOR_D
    pc, pd = [], []
    for k in range(4):
        rw += rng.gauss(0.0, SD_RW)
        psi_rw += rng.gauss(0.0, PSI_WALK)
        lr = math.log(L0) + G_CEN * D[k] + z_level + z_off * D[k] + g_reg * (D[k] - 1.0) + rw
        rate = math.exp(lr)
        psi = PSI0 * math.exp(z_psi + psi_rw + PSI_DRIFT * (k + 1))
        drate = psi * (PSI_LAG_W * rate + (1 - PSI_LAG_W) * prev_rate)
        nc = nb(rate * WW[k], NB_SIZE_CASES)
        nd = nb(drate * WW[k], NB_SIZE_DEATHS)
        if rng.random() < P_BACKLOG * WW[k]:
            extra = int(round(math.exp(math.log(BACKLOG_MEDIAN) + rng.gauss(0.0, BACKLOG_LOGSD))))
            nc += extra
            nd += int(round(extra * BACKLOG_DEATH_FRAC))
        c_cum += nc; d_cum += nd
        # path-wise guard rails: deaths non-decreasing and inside the CFR band
        d_cum = min(max(d_cum, int(math.ceil(CFR_LO * c_cum))), int(CFR_HI * c_cum))
        d_cum = max(d_cum, pd[-1] if pd else ANCHOR_D)
        pc.append(c_cum); pd.append(d_cum)
        prev_rate = rate
    prev_c, prev_d = ANCHOR_C, ANCHOR_D
    for k in range(4):
        NEWC[k].append(pc[k] - prev_c); NEWD[k].append(pd[k] - prev_d)
        CUMC[k].append(pc[k]);          CUMD[k].append(pd[k])
        prev_c, prev_d = pc[k], pd[k]
for k in range(4):
    NEWC[k].sort(); NEWD[k].sort(); CUMC[k].sort(); CUMD[k].sort()
print("  %d paths, seed %d" % (NPATH, SEED))
print("  raw medians:")
for k in range(4):
    print("     +%d  new cases %5d  new deaths %4d  cum cases %6d  cum deaths %6d"
          % (k + 1, NEWC[k][NPATH // 2], NEWD[k][NPATH // 2], CUMC[k][NPATH // 2], CUMD[k][NPATH // 2]))

# F2 - where two NAMED scenarios fall in the +4 cumulative-case distribution.
# Quoted verbatim in section 10 of the reasoning file, so the claim is traceable.
def pct_in(sample, v):
    lo, hi = 0, len(sample)
    while lo < hi:
        mid = (lo + hi) // 2
        if sample[mid] < v: lo = mid + 1
        else: hi = mid
    return 100.0 * lo / len(sample)

print("\n  F2 named scenarios, located in the +4 cumulative-case distribution:")
for label, g in (("three-week trend reasserts at g_top = %+.4f/wk" % G_TOP, G_TOP),
                 ("expansion regime sustained at G_EXPANSION = %+.4f/wk" % G_EXPANSION, G_EXPANSION)):
    c = ANCHOR_C
    for k in range(4):
        c += L0 * math.exp(g * (k + 1)) * WW[k]
    print("     %-52s -> cum %6.0f at 2026-11-01 = %4.1f-th percentile"
          % (label, c, pct_in(CUMC[3], c)))

# ---------------------------------------------------------------------------
# G. SCORING THE PRIOR RUNS, AND THE INTERVAL CALIBRATION IT IMPLIES
# ---------------------------------------------------------------------------
hdr("G. Scoring prior runs")

pairs50 = pairs90 = in50 = in90 = 0
plus1 = []
for fn in sorted(os.listdir(PRIORDIR)):
    if not fn.endswith("_full.csv"): continue
    with open(os.path.join(PRIORDIR, fn), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["country"] != "DRC" or r["type"] != "cumulative": continue
            hd = datetime.date.fromisoformat(r["horizon_date"])
            if hd not in S: continue
            obs = S[hd][0] if r["metric"] == "cases" else S[hd][1]
            med = float(r["median"]); lo50 = float(r["lo50"]); hi50 = float(r["hi50"])
            lo90 = float(r["lo90"]); hi90 = float(r["hi90"])
            pairs50 += 1; pairs90 += 1
            in50 += (lo50 <= obs <= hi50); in90 += (lo90 <= obs <= hi90)
            if r["horizon"] == "+1":
                hw = (hi50 - lo50) / 2.0
                plus1.append((r["forecast_date"], r["metric"], str(hd), med, lo50, hi50, obs,
                              (obs - med) / hw * 0.6745 if hw else 0.0))
print("  +1 horizon of every prior run that is now observable:")
print("   run         metric  horizon      median    50%% band        observed    z-ish")
for fd, mt, hd, med, lo, hi, obs, z in plus1:
    print("   %s  %-6s  %s  %8.0f  %6.0f-%-6.0f  %8d  %+6.2f" % (fd, mt, hd, med, lo, hi, obs, z))
if plus1:
    mz = sum(x[7] for x in plus1) / len(plus1)
    print("  mean z-ish over the %d scorable +1 pairs: %+.3f" % (len(plus1), mz))
cov50 = in50 / pairs50; cov90 = in90 / pairs90
print("  all cumulative pairs: %d/%d = %.1f%% inside the 50%% band, %d/%d = %.1f%% inside the 90%%"
      % (in50, pairs50, 100 * cov50, in90, pairs90, 100 * cov90))

def znorm(p):   # inverse standard normal (Acklam)
    a=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00]
    b=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01]
    c=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00]
    d=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00]
    pl,ph=0.02425,1-0.02425
    if p<pl:
        q=math.sqrt(-2*math.log(p));return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p>ph:
        q=math.sqrt(-2*math.log(1-p));return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q=p-0.5;r=q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)

raw = znorm(0.75) / znorm(0.5 + cov50 / 2.0)
CAL50 = min(1.0 + CAL_HALF * (raw - 1.0), CAL50_CAP)
CAL50 = max(CAL50, 1.0)
print("  coverage-implied inner-band scaling %.4f; half applied -> CAL50 = %.4f (cap %.2f)"
      % (raw, CAL50, CAL50_CAP))

def calfac(band):
    return CAL50 if band <= 50 else CAL50 + (1.0 - CAL50) * (band - 50) / 40.0

# ---------------------------------------------------------------------------
# H. QUANTILES AND CSV
# ---------------------------------------------------------------------------
hdr("H. Output")

BANDS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
          "horizon", "horizon_date"] + ["lo%d" % b for b in BANDS] + ["median"] + \
         ["hi%d" % b for b in reversed(BANDS)]

def q(sorted_vals, p):
    i = p * (len(sorted_vals) - 1)
    lo = int(math.floor(i)); hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (i - lo) * (sorted_vals[hi] - sorted_vals[lo])

def row(sample, metric, typ, k):
    med = q(sample, 0.50)
    los, his = [], []
    for b in BANDS:
        f = calfac(b)
        lo = med - f * (med - q(sample, 0.5 - b / 200.0))
        hi = med + f * (q(sample, 0.5 + b / 200.0) - med)
        los.append(lo); his.append(hi)
    vals = [max(0, int(round(v))) for v in los] + [max(0, int(round(med)))] + \
           [max(0, int(round(v))) for v in reversed(his)]
    for i in range(1, len(vals)):
        vals[i] = max(vals[i], vals[i - 1])
    return [str(FORECAST_DATE), str(ANCHOR_DATE), str(DFA[k]), "DRC", metric, typ,
            "+%d" % (k + 1), str(HORIZ[k])] + [str(v) for v in vals]

ROWS = []
for metric, newS, cumS in (("cases", NEWC, CUMC), ("deaths", NEWD, CUMD)):
    for typ, samp in (("new", newS), ("cumulative", cumS)):
        for k in range(4):
            ROWS.append(row(samp[k], metric, typ, k))

# cumulative quantiles must be non-decreasing across horizons at every quantile
for metric in ("cases", "deaths"):
    idx = [i for i, r in enumerate(ROWS) if r[4] == metric and r[5] == "cumulative"]
    for j in range(1, len(idx)):
        for c in range(8, len(HEADER)):
            ROWS[idx[j]][c] = str(max(int(ROWS[idx[j]][c]), int(ROWS[idx[j - 1]][c])))

os.makedirs(os.path.dirname(OUTCSV), exist_ok=True)
with open(OUTCSV, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HEADER); w.writerows(ROWS)
print("  wrote %s (%d rows)" % (OUTCSV, len(ROWS)))
for r in ROWS:
    print("   %-6s %-10s %s %s  median %6s   50%% %6s-%-6s   90%% %6s-%-6s"
          % (r[4], r[5], r[6], r[7], r[17], r[12], r[22], r[8], r[26]))

# ---------------------------------------------------------------------------
# I. SELF-CHECKS
# ---------------------------------------------------------------------------
hdr("I. Self-checks")

with open(OUTCSV, newline="") as fh:
    rd = list(csv.reader(fh))
check(rd[0] == HEADER, "header matches the specified 27 columns exactly")
check(len(rd) == 17, "16 data rows")
check(all(r[3] == "DRC" for r in rd[1:]), "country = DRC on every row")
combos = set((r[4], r[5], r[6]) for r in rd[1:])
check(len(combos) == 16, "all 16 metric x type x horizon combinations present exactly once")
check(all(r[0] == "2026-10-06" for r in rd[1:]), "forecast_date = 2026-10-06 on every row")
check(all(r[1] == "2026-10-02" for r in rd[1:]), "anchor_date = 2026-10-02 on every row")
check(all(r[2] == str(DFA[int(r[6][1:]) - 1]) for r in rd[1:]), "days_from_anchor = 9/16/23/30")
check(all(r[7] == str(HORIZ[int(r[6][1:]) - 1]) for r in rd[1:]), "horizon_date matches the horizon")
ok_int = ok_ord = True
for r in rd[1:]:
    v = [int(x) for x in r[8:]]
    ok_int &= all(x >= 0 for x in v)
    ok_ord &= all(v[i] <= v[i + 1] for i in range(len(v) - 1))
check(ok_int, "every value is a non-negative integer")
check(ok_ord, "lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on all 16 rows")

R = {(r[4], r[5], r[6]): [int(x) for x in r[8:]] for r in rd[1:]}
for m, anc in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    check(all(R[(m, "cumulative", "+1")][i] == anc + R[(m, "new", "+1")][i] for i in range(19)),
          "%s: +1 cumulative = anchor + +1 new at every one of the 19 quantiles" % m)
    check(all(min(R[(m, "cumulative", "+%d" % k)]) >= anc for k in range(1, 5)),
          "%s: every cumulative quantile >= anchor" % m)
    nd = True
    for k in range(2, 5):
        nd &= all(R[(m, "cumulative", "+%d" % k)][i] >= R[(m, "cumulative", "+%d" % (k - 1))][i]
                  for i in range(19))
    check(nd, "%s: cumulative quantiles non-decreasing across horizons at every quantile" % m)
    widen = True
    for typ in ("new", "cumulative"):
        for b in (0, 4, 8):
            for k in range(2, 5):
                w1 = R[(m, typ, "+%d" % k)][18 - b] - R[(m, typ, "+%d" % k)][b]
                w0 = R[(m, typ, "+%d" % (k - 1))][18 - b] - R[(m, typ, "+%d" % (k - 1))][b]
                widen &= w1 >= w0
    check(widen, "%s: interval widths never narrow with horizon (3 bands x 2 types)" % m)
    check(all(R[(m, "new", "+%d" % k)][9] > 0 for k in range(1, 5)),
          "%s: every `new` median is strictly positive" % m)
cfr_ok = True
for k in range(1, 5):
    c = R[("cases", "cumulative", "+%d" % k)][9]
    d = R[("deaths", "cumulative", "+%d" % k)][9]
    cfr_ok &= CFR_LO < d / c < CFR_HI
    print("        implied cumulative CFR at +%d: %.4f" % (k, d / c))
check(cfr_ok, "implied cumulative reported CFR inside the guard rail [%.2f, %.2f] at every horizon"
      % (CFR_LO, CFR_HI))

print("\n" + ("ALL SELF-CHECKS PASSED" if not FAIL else "FAILURES: %d" % len(FAIL)))
sys.exit(1 if FAIL else 0)
