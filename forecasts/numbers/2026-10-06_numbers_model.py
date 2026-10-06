#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
 NUMBERS FORECAST -- 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
 forecast_date 2026-10-06 | information cutoff 2026-10-06T00:00Z
================================================================================

 WHAT THIS PRODUCES
   forecasts/numbers/2026-10-06_full.csv -- 16 rows (metric x type x horizon),
   median and nested central 10..90% intervals for REPORTED, LABORATORY-
   CONFIRMED cumulative cases/deaths and the increments between horizons.

 WHAT THIS IS NOT
   Not true epidemic size, not under-ascertainment, not the timing of a
   curve-shape change, not spillover. Those are sibling deliverables.

 CONTRACT
   * every forecast number is COMPUTED here; none is typed in
   * every judgement call is a NAMED PARAMETER in section P with its evidence
     in the comment
   * every current-outbreak figure traces to data/processed/ or to a verbatim
     INSP sitrep figure quoted in data/{spread,npi,context,pharma}-summaries/
   * the script prints its whole derivation and asserts its own self-checks;
     it exits non-zero if any check fails
   * deterministic: fixed seed, numpy default_rng

 RUN
   python3 reasoning/code/2026-10-06_numbers_model.py
================================================================================
"""

import csv
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

# ------------------------------------------------------------------------------
# 0. FRAME (from the pipeline runtime contract; anchor re-derived from the CSV)
# ------------------------------------------------------------------------------
FORECAST_DATE = date(2026, 10, 6)
CUTOFF        = date(2026, 10, 6)          # information cutoff 2026-10-06T00:00Z
COUNTRY       = "DRC"
SEED          = 20261006
NDRAW         = 200_000

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_DIR    = os.path.join(ROOT, "forecasts", "numbers")
OUT_CSV    = os.path.join(OUT_DIR, "2026-10-06_full.csv")

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

BANDS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
QUANTS = ([(50 - b / 2) / 100 for b in BANDS] + [0.50] +
          [(50 + b / 2) / 100 for b in reversed(BANDS)])

def say(s=""):
    print(s)

def rule(t):
    say("\n" + "=" * 78)
    say(t)
    say("=" * 78)

# ==============================================================================
# P. PARAMETERS -- every judgement call in this forecast, with its warrant
# ==============================================================================
# --- growth: how the two reads of the trend are combined -----------------------
BOTTOM_UP_WEIGHT  = 0.50   # was 0.60 last run. The provincial (bottom-up) and
                           # time-series (top-down) reads AGREED to 4 d.p. last
                           # week; this week they DISAGREE by ~9 pp/week
                           # (bottom-up ~+2%/wk vs top-down ~-6%/wk). When the
                           # blend is doing real work it should not be tilted
                           # toward the read that uses the least history, so the
                           # weight returns to an even split.
PROV_STEP1_WEIGHT = 0.50   # provincial rate = 50% one-step + 50% two-step/week.
PROV_DAMP         = 0.50   # Gardner & McKenzie 1985: damp a trend with low
                           # probability of persistence. Rule, not per-province.
OTHER_FLOOR       = 0.0    # "Other" (Tshopo/Bas-Uele/South Kivu/Sud Ubangi) runs
                           # at 5-13 cases/week -- its realised step is noise, and
                           # it is the geographic-expansion channel (7 provinces,
                           # 64/167 health zones after Alimbongo was added
                           # 2026-10-02). Projecting a decline there is not
                           # defensible, so it is floored at flat.
PHI               = 0.85   # damped-trend factor, held at the value used by the
                           # previous nine runs so the runs stay comparable.

# --- level ---------------------------------------------------------------------
LEVEL_BLEND_PREV  = 0.20   # geometric blend of the anchor week (453) with the
                           # previous week (375). Raised from 0.12: the two most
                           # recent weekly reads now disagree by 19% in log, and
                           # the trailing 7/14/21/28-day weekly-equivalents
                           # (453/414/443/480) are NOT monotone, so the anchor
                           # week is less obviously the right level than last
                           # week's was. Cross-check: the blended level lands
                           # within ~2% of the 21-day trailing mean.

# --- day-of-week ----------------------------------------------------------------
DOW_WINDOW_DAYS   = 56     # 8 complete weeks ending at the anchor
DOW_SHRINK        = 0.50   # shrink each DOW index halfway to 1.0. The indices
                           # rest on 8 observations per weekday and no single day
                           # is significant on its own; the pattern (Sun lowest
                           # for cases) is stable but its magnitude is not.

# --- deaths ---------------------------------------------------------------------
PSI_LAG_W         = 0.75   # weight on the SAME window in the deaths lag blend.
                           # Raised from 0.65. Warrant: 57-79% of confirmed deaths
                           # in the anchor week were COMMUNITY deaths ascertained
                           # by post-mortem swab (INSP N°136-141), i.e. the case
                           # and the death are confirmed on the SAME reporting
                           # day, so most reported deaths carry no reporting lag
                           # behind their own confirmation at all. Nash et al.
                           # 2024 onset-to-death 9.3 d still motivates a lagged
                           # component for the intra-CTE deaths.
PSI0              = None   # set by rule in section 6: inside [2-wk pool, 5-wk pool]
PSI_DRIFT         = None   # per step -- DERIVED in section 6 from the projected
                           # shift in provincial composition toward North Kivu,
                           # whose cumulative CFR is 59.1% against Ituri's 46.0%.
PSI_DRIFT_DAMP    = 0.50   # the one judgement in that derivation: the composition
                           # shift rests on the already-damped provincial rates
                           # and the provincial CFRs are CUMULATIVE, not incident,
                           # ratios, so only half of the implied drift is taken.

# --- simulation: dispersion and dependence --------------------------------------
SD_LEVEL1   = 0.135  # log sd of the step-1 level shock, drawn once per path and
                     # carried to all four steps. Up from 0.125: the 375 -> 453
                     # reversal means the current rate is less well pinned down.
SD_RW       = 0.145  # per-step log random walk. Funk et al. 2019: calibration
                     # "deteriorated rapidly at longer forecasting horizons".
SD_OFFSET   = 0.100  # persistent growth offset, drawn once, applied with weight
                     # D_k. Up from 0.085: the mean weekly log step over the last
                     # 7 steps is -0.048 with standard error 0.072, i.e. the trend
                     # is NOT statistically distinguishable from flat, and the two
                     # structural reads straddle zero.
P_CONTROL   = 0.24   # regime mixture, applied from +2 with weight (D_k - 1).
G_CONTROL   = -0.080 # Down from 0.28: last week's control evidence (positivity
                     # falling at rising throughput) REVERSED -- national
                     # positivity rose 13.8% -> 16.8% while throughput fell
                     # 425 -> 391 samples/day.
P_EXPANSION = 0.28   # Up from 0.22: North Kivu's per-day confirmations rose 29%
G_EXPANSION = 0.090  # and it opened a new health zone (Alimbongo, 4 cases
                     # incl. 2 deaths, 2026-10-02); NK contact follow-up fell to
                     # 60.2% on 2026-10-02; ring opening in NK fell to 60.0%.
NB_SIZE_CASES  = 100.0  # negative-binomial observation noise on the weekly count
NB_SIZE_DEATHS = 80.0   # (weekly CV ~10.0% / ~11.2% at these levels)
P_BACKLOG         = 0.11  # per week. One documented retrospective dump in ~19
BACKLOG_MEDIAN    = 110.0 # weeks (2026-07-22 DHIS2 harmonisation, +369/+236)
BACKLOG_LOGSD     = 0.55  # = 0.053 base, raised: Ituri still attributes unswabbed
BACKLOG_DEATH_FRAC= 0.60  # bodies to want of inputs/teams at Mandima, and INSP
                          # N°141 notes 493 Ituri confirmed deaths still to be
                          # allocated by health zone. The dump carries deaths at
                          # 0.60/case because the one documented dump did
                          # (236/369 = 0.64).
PSI_SPREAD = 0.080  # log sd of the path-wise level of psi'
PSI_WALK   = 0.045  # per-step log random walk on psi'
CFR_LO, CFR_HI = 0.43, 0.57   # operating guard rail on cumulative reported CFR
BDBV_CFR_LO, BDBV_CFR_HI = 0.400, 0.548  # historical BDBV confirmed-case CFR band
                          # MacNeil 2010 (40.0%) .. Kratz 2015 (54.8%)
CAL_HALF   = 0.50   # apply half of the coverage-implied interval correction
CAL50_CAP  = 1.20   # hard cap on that correction

# ==============================================================================
# 1. THE REFERENCE SERIES AND THE ANCHOR
# ==============================================================================
rule("1. REFERENCE SERIES  data/processed/DRC_numerical_data_daily.csv")

CASES, DEATHS = {}, {}
with open(SERIES_CSV, newline="") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        d = date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]:
            CASES[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            DEATHS[d] = int(r["national_cumulative_confirmed_deaths"])

reported = sorted(set(CASES) | set(DEATHS))
ANCHOR_DATE = max(d for d in reported if d <= CUTOFF)
A_CASES, A_DEATHS = CASES[ANCHOR_DATE], DEATHS[ANCHOR_DATE]
assert ANCHOR_DATE == date(2026, 10, 2), ANCHOR_DATE
assert (A_CASES, A_DEATHS) == (8442, 4080)

say(f"series spans {reported[0]} .. {reported[-1]}  ({len(reported)} reporting days)")
say(f"ANCHOR  {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')}): "
    f"{A_CASES:,} confirmed cases, {A_DEATHS:,} confirmed deaths "
    f"(reported CFR {100*A_DEATHS/A_CASES:.2f}%)")

# --- horizons ------------------------------------------------------------------
HOR = []
d = FORECAST_DATE + timedelta(days=1)
while len(HOR) < 4:
    if d.weekday() == 6:                      # Sunday
        HOR.append(d)
    d += timedelta(days=1)
assert HOR == [date(2026, 10, 11), date(2026, 10, 18),
               date(2026, 10, 25), date(2026, 11, 1)], HOR
DFA   = [(h - ANCHOR_DATE).days for h in HOR]
SPANS = [DFA[0]] + [7, 7, 7]
assert DFA == [9, 16, 23, 30] and sum(SPANS) == DFA[-1] == 30

say("\nhorizon  date         days_from_anchor  span of the `new` window")
for k in range(4):
    tag = f"{SPANS[k]} d bridging ({ANCHOR_DATE + timedelta(days=1)} .. {HOR[k]})" \
          if k == 0 else f"{SPANS[k]} d ({HOR[k]-timedelta(days=6)} .. {HOR[k]})"
    say(f"  +{k+1}     {HOR[k]}        {DFA[k]:2d}              {tag}")

# ==============================================================================
# 2. RECONCILIATION -- the anchor week against the INSP sitreps (all in-repo)
# ==============================================================================
rule("2. RECONCILIATION AND REPORTING ARTIFACTS")

# INSP sitreps N°136..N°141, reporting days 27 Sep .. 2 Oct 2026, verbatim in
# data/spread-summaries/spread_summary.json (DRC country record).
INSP_DAILY = {                       # day -> (new confirmed cases, confirmed deaths)
    date(2026, 9, 27): (49, 23), date(2026, 9, 28): (55, 30),
    date(2026, 9, 29): (53, 28), date(2026, 9, 30): (76, 36),
    date(2026, 10, 1): (76, 24), date(2026, 10, 2): (66, 38),
}
for d_, (nc, nd) in INSP_DAILY.items():
    p = d_ - timedelta(days=1)
    assert CASES[d_] - CASES[p] == nc, (d_, nc)
    assert DEATHS[d_] - DEATHS[p] == nd, (d_, nd)
say("(a) INSP N°136-141 daily national counts reproduce the CSV day-differences")
say("    cases  27 Sep..2 Oct: " + ", ".join(str(INSP_DAILY[k][0]) for k in sorted(INSP_DAILY))
    + f"  = {sum(v[0] for v in INSP_DAILY.values())}")
say("    deaths 27 Sep..2 Oct: " + ", ".join(str(INSP_DAILY[k][1]) for k in sorted(INSP_DAILY))
    + f"  = {sum(v[1] for v in INSP_DAILY.values())}")

# Provincial closure at BOTH ends of the anchor week.
PROV_0926 = {"Ituri": 6155, "North Kivu": 1523, "Haut-Uele": 331,
             "Tshopo": 43, "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
PROV_1002 = {"Ituri": 6370, "North Kivu": 1657, "Haut-Uele": 352,
             "Tshopo": 48, "Bas-Uele": 10, "South Kivu": 3, "Sud Ubangi": 2}
assert sum(PROV_0926.values()) == CASES[date(2026, 9, 26)] == 8067
assert sum(PROV_1002.values()) == A_CASES == 8442
say("(b) provincial cumulatives published by INSP close EXACTLY on the national")
say(f"    2026-09-26: {' + '.join(str(v) for v in PROV_0926.values())} = {sum(PROV_0926.values())}")
say(f"    2026-10-02: {' + '.join(str(v) for v in PROV_1002.values())} = {sum(PROV_1002.values())}")

# Laboratory closure: national positives == national new confirmed cases.
LAB = {date(2026, 9, 28): (380, 55), date(2026, 9, 29): (328, 53),
       date(2026, 9, 30): (474, 76), date(2026, 10, 1): (452, 76),
       date(2026, 10, 2): (323, 66)}
for d_, (n, pos) in LAB.items():
    assert pos == INSP_DAILY[d_][0]
lab_n   = sum(v[0] for v in LAB.values())
lab_pos = sum(v[1] for v in LAB.values())
# previous week, INSP N°131-135 (22-26 Sep), same source
LAB_PREV = {date(2026, 9, 22): (328, 47), date(2026, 9, 23): (453, 70),
            date(2026, 9, 24): (446, 56), date(2026, 9, 25): (474, 43),
            date(2026, 9, 26): (422, 78)}
prev_n   = sum(v[0] for v in LAB_PREV.values())
prev_pos = sum(v[1] for v in LAB_PREV.values())
say("(c) laboratory closure: 'positive sample' == 'new confirmed case' on every day")
say(f"    28 Sep-2 Oct : {lab_n:,} samples, {lab_pos} positive -> "
    f"{100*lab_pos/lab_n:5.2f}% positivity, {lab_n/len(LAB):5.1f} samples/day")
say(f"    22-26 Sep    : {prev_n:,} samples, {prev_pos} positive -> "
    f"{100*prev_pos/prev_n:5.2f}% positivity, {prev_n/len(LAB_PREV):5.1f} samples/day")
say("    => THROUGHPUT DOWN ~8%, POSITIVITY UP 3.0 pp, CONFIRMATIONS UP.")
say("       A testing/denominator artifact would show the OPPOSITE signs.")
say("       The rise in confirmed cases is NOT a testing artifact; if anything")
say("       the slightly lower throughput understates it.")
assert lab_pos / lab_n > prev_pos / prev_n and lab_n / len(LAB) < prev_n / len(LAB_PREV)

# Backlog: the only documented retrospective dump in this outbreak.
DUMP = date(2026, 7, 22)
say(f"(d) backlog: the only documented retrospective dump is {DUMP} (DHIS2 "
    f"harmonisation, +{CASES[DUMP]-CASES[DUMP-timedelta(days=1)]} cases / "
    f"+{DEATHS[DUMP]-DEATHS[DUMP-timedelta(days=1)]} deaths). Every week fitted")
say("    below begins 2026-08-08 or later, so it is PROVED irrelevant, not")
say("    assumed away.")
say("(e) right-truncation: INSP publishes cumulative totals daily and every")
say("    fitted window is a full 7 days, so no partial week meets a full one.")
say("(f) a non-target column is mis-scraped and is deliberately NOT read as")
say("    signal: `national_suspected_cases_in_isolation` carried INSP's daily")
say("    SAMPLES ANALYSED for 23-25 Sep. The target columns are unaffected.")

# ==============================================================================
# 3. THE WEEKLY SERIES (Friday-ending, day-of-week neutral)
# ==============================================================================
rule("3. WEEKLY SERIES -- 7-day windows ending on the anchor weekday (Friday)")

NWEEK = 8
wk_end = [ANCHOR_DATE - timedelta(days=7 * i) for i in range(NWEEK)][::-1]
for e in wk_end + [e - timedelta(days=7) for e in wk_end[:1]]:
    assert e in CASES and e in DEATHS, e
W_C = [CASES[e] - CASES[e - timedelta(days=7)] for e in wk_end]
W_D = [DEATHS[e] - DEATHS[e - timedelta(days=7)] for e in wk_end]
assert wk_end[0] - timedelta(days=6) > DUMP          # no fitted week touches the dump

say("week ending   new cases   new deaths   psi=d/c   ratio vs prev")
for i, e in enumerate(wk_end):
    rr = f"{W_C[i]/W_C[i-1]:5.3f}" if i else "  -  "
    star = "  <- ANCHOR WEEK" if i == NWEEK - 1 else ""
    say(f"  {e}      {W_C[i]:5d}       {W_D[i]:5d}     {W_D[i]/W_C[i]:.3f}     {rr}{star}")

steps = [math.log(W_C[i] / W_C[i - 1]) for i in range(1, NWEEK)]
mstep = sum(steps) / len(steps)
sdstep = math.sqrt(sum((s - mstep) ** 2 for s in steps) / (len(steps) - 1))
se = sdstep / math.sqrt(len(steps))
say(f"\nmean weekly log step over the last {len(steps)} steps = {mstep:+.4f}"
    f"  (sd {sdstep:.3f}, se {se:.3f})")
say(f"  -> 95% interval for the mean step: [{mstep-1.96*se:+.4f}, {mstep+1.96*se:+.4f}]"
    f"  i.e. weekly ratio [{math.exp(mstep-1.96*se):.3f}, {math.exp(mstep+1.96*se):.3f}]")
say("  The trend is NOT statistically distinguishable from flat. This is the")
say("  single most important fact behind SD_OFFSET and the width of the bands.")

say("\ntrailing weekly-equivalent new cases (ending at the anchor):")
for nd in (7, 14, 21, 28):
    say(f"  {nd:2d} d : {(A_CASES - CASES[ANCHOR_DATE - timedelta(days=nd)]) * 7 / nd:6.1f}")
say("  Not monotone -> the current LEVEL is genuinely ambiguous (LEVEL_BLEND_PREV).")

# ==============================================================================
# 4. DAY-OF-WEEK INDEX AND THE +1 BRIDGING FACTOR
# ==============================================================================
rule("4. DAY-OF-WEEK INDEX AND THE 9-DAY BRIDGING WINDOW AT +1")

def dow_index(series, shrink):
    tot = {w: [0, 0] for w in range(7)}
    d_ = ANCHOR_DATE - timedelta(days=DOW_WINDOW_DAYS - 1)
    while d_ <= ANCHOR_DATE:
        p = d_ - timedelta(days=1)
        if d_ in series and p in series:
            tot[d_.weekday()][0] += series[d_] - series[p]
            tot[d_.weekday()][1] += 1
        d_ += timedelta(days=1)
    means = {w: tot[w][0] / tot[w][1] for w in range(7)}
    gm = sum(means.values()) / 7.0
    raw = {w: means[w] / gm for w in range(7)}
    idx = {w: 1.0 + (1.0 - shrink) * (raw[w] - 1.0) for w in range(7)}
    s = sum(idx.values()) / 7.0
    return {w: idx[w] / s for w in range(7)}, raw, means

IDX_C, RAW_C, MEAN_C = dow_index(CASES, DOW_SHRINK)
IDX_D, RAW_D, MEAN_D = dow_index(DEATHS, DOW_SHRINK)
NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
say(f"fitted on the {DOW_WINDOW_DAYS} days ending {ANCHOR_DATE} (8 complete weeks); "
    f"shrunk {DOW_SHRINK:.0%} toward 1.0")
say("       cases/day  raw idx  used    deaths/day  raw idx  used")
for w in range(7):
    say(f"  {NAMES[w]}   {MEAN_C[w]:6.2f}    {RAW_C[w]:.3f}   {IDX_C[w]:.3f}"
        f"     {MEAN_D[w]:6.2f}    {RAW_D[w]:.3f}   {IDX_D[w]:.3f}")

def bridge_factor(idx):
    s = 0.0
    d_ = ANCHOR_DATE + timedelta(days=1)
    while d_ <= HOR[0]:
        s += idx[d_.weekday()]
        d_ += timedelta(days=1)
    return s / 7.0, s

F1_C, sumC = bridge_factor(IDX_C)
F1_D, sumD = bridge_factor(IDX_D)
say(f"\nThe +1 window {ANCHOR_DATE+timedelta(days=1)} .. {HOR[0]} is {SPANS[0]} days: "
    "a full week PLUS an extra Saturday and Sunday.")
say(f"  cases : day-of-week-weighted days = {sumC:.3f}  -> F1_CASES  = {F1_C:.4f}")
say(f"  deaths: day-of-week-weighted days = {sumD:.3f}  -> F1_DEATHS = {F1_D:.4f}")
assert 9.0 / 7.0 * 0.92 < F1_C < 9.0 / 7.0 * 1.02

# ==============================================================================
# 5. GROWTH -- two structural reads, blended by rule
# ==============================================================================
rule("5. GROWTH")

# ---- 5a. top-down: log-linear OLS on the weekly series -------------------------
def ols_log(y):
    n = len(y)
    x = list(range(n))
    ly = [math.log(v) for v in y]
    mx, my = sum(x) / n, sum(ly) / n
    sxx = sum((xi - mx) ** 2 for xi in x)
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, ly)) / sxx
    a = my - b * mx
    resid = [yi - (a + b * xi) for xi, yi in zip(x, ly)]
    s2 = sum(r * r for r in resid) / (n - 2) if n > 2 else float("nan")
    return b, math.sqrt(s2 / sxx) if n > 2 else float("nan")

say("(a) log-linear OLS on log(weekly new cases), Friday-ending windows")
say("    window      slope (log/week)   se      weekly ratio")
tops, wts = [], []
for w in (4, 5, 6, 8):
    b, sb = ols_log(W_C[-w:])
    say(f"    last {w} wks   {b:+.4f}        {sb:.4f}    {math.exp(b):.3f}")
    tops.append(b); wts.append(1.0 / sb ** 2)
g_ols = sum(b * w_ for b, w_ in zip(tops, wts)) / sum(wts)
say(f"    inverse-variance blend  {g_ols:+.4f}                {math.exp(g_ols):.3f}")

# ---- 5b. top-down: Poisson GLM on daily counts, trend + day-of-week ------------
def poisson_glm_trend(series, ndays):
    """log mu = a + b * t_weeks + sum(dow dummies).  IRLS, numpy."""
    ds, y = [], []
    d_ = ANCHOR_DATE - timedelta(days=ndays - 1)
    while d_ <= ANCHOR_DATE:
        p = d_ - timedelta(days=1)
        if d_ in series and p in series:
            ds.append(d_); y.append(series[d_] - series[p])
        d_ += timedelta(days=1)
    y = np.asarray(y, float)
    t = np.asarray([(d_ - ANCHOR_DATE).days / 7.0 for d_ in ds])
    X = [np.ones_like(t), t]
    for w in range(1, 7):
        X.append(np.asarray([1.0 if d_.weekday() == w else 0.0 for d_ in ds]))
    X = np.column_stack(X)
    beta = np.zeros(X.shape[1]); beta[0] = math.log(max(y.mean(), 1e-9))
    for _ in range(80):
        eta = X @ beta
        mu = np.exp(np.clip(eta, -30, 30))
        W = mu
        z = eta + (y - mu) / np.maximum(mu, 1e-9)
        A = X.T @ (W[:, None] * X)
        bnew = np.linalg.solve(A + 1e-10 * np.eye(X.shape[1]), X.T @ (W * z))
        if np.max(np.abs(bnew - beta)) < 1e-11:
            beta = bnew; break
        beta = bnew
    return float(beta[1]), len(y)

say("\n(b) Poisson GLM on daily new cases: linear trend (per week) + day-of-week")
say("    window     n    slope (log/week)   weekly ratio")
glms = []
for nd in (21, 28, 35, 42):
    b, n = poisson_glm_trend(CASES, nd)
    say(f"    last {nd:2d} d  {n:2d}      {b:+.4f}          {math.exp(b):.3f}")
    glms.append(b)
g_glm = sum(glms) / len(glms)
say(f"    mean of the four   {g_glm:+.4f}          {math.exp(g_glm):.3f}")

G_TOP = 0.5 * (g_ols + g_glm)
say(f"\n    ADOPTED g_top = midpoint of the two pooled reads = {G_TOP:+.4f}/week "
    f"(ratio {math.exp(G_TOP):.3f})")
assert min(g_ols, g_glm) <= G_TOP <= max(g_ols, g_glm)

# ---- 5c. bottom-up: provincial decomposition -----------------------------------
# Three exactly-closing provincial windows (all INSP-published, all in-repo):
#   A  2026-09-13..09-19  (7 d, Saturday-ending) -- from INSP N°121 / N°128
#   B  2026-09-20..09-26  (7 d, Saturday-ending) -- from INSP N°128 / N°135
#   C  2026-09-27..10-02  (6 d)                  -- from INSP N°135 / N°141
PROV_A = {"Ituri": 298, "North Kivu": 133, "Haut-Uele": 28, "Other": 13}   # 472
PROV_B = {"Ituri": 242, "North Kivu": 121, "Haut-Uele": 24, "Other":  8}   # 395
PROV_C = {"Ituri": 215, "North Kivu": 134, "Haut-Uele": 21, "Other":  5}   # 375
assert sum(PROV_A.values()) == CASES[date(2026,9,19)] - CASES[date(2026,9,12)] == 472
assert sum(PROV_B.values()) == CASES[date(2026,9,26)] - CASES[date(2026,9,19)] == 395
assert sum(PROV_C.values()) == A_CASES - CASES[date(2026,9,26)] == 375
for p in ("Ituri", "North Kivu", "Haut-Uele"):
    assert PROV_1002[p] - PROV_0926[p] == PROV_C[p]

DAYS_A, DAYS_B, DAYS_C = 7, 7, 6
CEN_A, CEN_B, CEN_C = -16.0, -9.0, -2.5    # window centres, days from the anchor
say("\n(c) bottom-up: provincial decomposition")
say("    windows (all three close EXACTLY on the national series):")
say(f"      A 2026-09-13..09-19 ({DAYS_A} d) total {sum(PROV_A.values())}")
say(f"      B 2026-09-20..09-26 ({DAYS_B} d) total {sum(PROV_B.values())}")
say(f"      C 2026-09-27..10-02 ({DAYS_C} d) total {sum(PROV_C.values())}")
say("\n    province      A/day   B/day   C/day   1-step/wk  2-step/wk  adopted")
PROV_RATE, PROV_LVL = {}, {}
for p in PROV_A:
    a, b, c = PROV_A[p]/DAYS_A, PROV_B[p]/DAYS_B, PROV_C[p]/DAYS_C
    r1 = math.log(c / b) / ((CEN_C - CEN_B) / 7.0)
    r2 = math.log(c / a) / ((CEN_C - CEN_A) / 7.0)
    r = PROV_STEP1_WEIGHT * r1 + (1 - PROV_STEP1_WEIGHT) * r2
    adopted = PROV_DAMP * r
    if p == "Other":
        adopted = max(adopted, OTHER_FLOOR)
    PROV_RATE[p] = adopted
    say(f"    {p:<12} {a:6.2f}  {b:6.2f}  {c:6.2f}   {r1:+.4f}    {r2:+.4f}   {adopted:+.4f}")

# provincial LEVELS = the anchor week (Friday-ending 09-26..10-02), rebuilt from
# the published cumulatives at 2026-09-25 and 2026-10-02.
PROV_0925 = {"Ituri": 6098, "North Kivu": 1506, "Haut-Uele": 328,
             "Tshopo": 43, "Bas-Uele": 9, "South Kivu": 3, "Sud Ubangi": 2}
assert sum(PROV_0925.values()) == CASES[date(2026, 9, 25)] == 7989
PROV_W0 = {"Ituri": PROV_1002["Ituri"] - PROV_0925["Ituri"],
           "North Kivu": PROV_1002["North Kivu"] - PROV_0925["North Kivu"],
           "Haut-Uele": PROV_1002["Haut-Uele"] - PROV_0925["Haut-Uele"],
           "Other": sum(PROV_1002[q] - PROV_0925[q]
                        for q in ("Tshopo", "Bas-Uele", "South Kivu", "Sud Ubangi"))}
assert sum(PROV_W0.values()) == W_C[-1] == 453
say("\n    anchor-week (2026-09-26..10-02) provincial levels, closing on 453:")
say("      " + ", ".join(f"{k} {v}" for k, v in PROV_W0.items())
    + f"  = {sum(PROV_W0.values())}")

bu = sum(v * math.exp(PROV_RATE[k]) for k, v in PROV_W0.items())
G_BU = math.log(bu / sum(PROV_W0.values()))
say("\n    one-step bottom-up national projection:")
say("      " + " + ".join(f"{v}*e^({PROV_RATE[k]:+.4f})" for k, v in PROV_W0.items()))
say("      = " + " + ".join(f"{v*math.exp(PROV_RATE[k]):.1f}" for k, v in PROV_W0.items())
    + f" = {bu:.1f}")
say(f"      g_bu = ln({bu:.1f} / {sum(PROV_W0.values())}) = {G_BU:+.4f}/week "
    f"(ratio {math.exp(G_BU):.3f})")

G_CEN = BOTTOM_UP_WEIGHT * G_BU + (1 - BOTTOM_UP_WEIGHT) * G_TOP
say(f"\n    g_cen = {BOTTOM_UP_WEIGHT:.2f}*({G_BU:+.4f}) + "
    f"{1-BOTTOM_UP_WEIGHT:.2f}*({G_TOP:+.4f}) = {G_CEN:+.4f}/week "
    f"(ratio {math.exp(G_CEN):.3f})")
say("    The two reads STRADDLE ZERO and the blend is therefore near-flat. No")
say("    turning point is imposed in either direction: PHI and PROV_DAMP are the")
say("    only concessions to mean reversion.")

# ---- 5d. level and the damped-trend central path -------------------------------
L0 = W_C[-1] ** (1 - LEVEL_BLEND_PREV) * W_C[-2] ** LEVEL_BLEND_PREV
say(f"\n(d) level  L0 = {W_C[-1]}^{1-LEVEL_BLEND_PREV:.2f} * {W_C[-2]}^{LEVEL_BLEND_PREV:.2f}"
    f" = {L0:.1f}   ({100*(L0/W_C[-1]-1):+.1f}% on the anchor week)")
trail21 = (A_CASES - CASES[ANCHOR_DATE - timedelta(days=21)]) * 7 / 21
say(f"    cross-check: the 21-day trailing weekly mean is {trail21:.1f} "
    f"({100*(L0/trail21-1):+.1f}% from L0) -- two different routes to the same level")
assert 0.90 * W_C[-1] <= L0 <= 1.02 * W_C[-1]

D = []
acc = 0.0
for k in range(4):
    acc += PHI ** k
    D.append(acc)
say(f"\n(e) damped trend, PHI = {PHI}; cumulative factors D = "
    + ", ".join(f"{x:.4f}" for x in D))
RATE_C = [L0 * math.exp(G_CEN * Dk) for Dk in D]
say("    step   rate = L0*e^(g_cen*D)    weekly-equivalent new cases")
for k in range(4):
    say(f"    +{k+1}     {L0:.1f} * e^({G_CEN*D[k]:+.4f})        {RATE_C[k]:7.1f}")
say(f"    i.e. {W_C[-1]} -> " + " -> ".join(f"{r:.0f}" for r in RATE_C)
    + f"   ({100*(math.exp(G_CEN)-1):+.1f}%/week at +1, damping to "
      f"{100*(RATE_C[3]/RATE_C[2]-1):+.1f}%/week at +4)")

# ==============================================================================
# 6. DEATHS
# ==============================================================================
rule("6. DEATHS")

say(f"Lag blend: psi'_t = deaths_t / ({PSI_LAG_W}*cases_t + {1-PSI_LAG_W:.2f}*cases_(t-1))")
say("week ending   same-window psi   lag-blended psi'")
psis, psi_num, psi_den = [], [], []
for i in range(NWEEK - 5, NWEEK):
    den = PSI_LAG_W * W_C[i] + (1 - PSI_LAG_W) * W_C[i - 1]
    psis.append(W_D[i] / den); psi_num.append(W_D[i]); psi_den.append(den)
    say(f"  {wk_end[i]}        {W_D[i]/W_C[i]:.4f}            {W_D[i]/den:.4f}")
pool = lambda n: sum(psi_num[-n:]) / sum(psi_den[-n:])
say("\npooled psi' over the last 1/2/3/4/5 weeks: "
    + " / ".join(f"{pool(n):.4f}" for n in (1, 2, 3, 4, 5)))
PSI0 = 0.5 * (pool(2) + pool(5))
say(f"\nADOPTED PSI0 = midpoint of the 2-week and 5-week pools = {PSI0:.4f}  (rule)")
assert min(pool(2), pool(5)) <= PSI0 <= max(pool(2), pool(5))
chk = PSI0 * psi_den[-1]
say(f"  anchor-week check: {PSI0:.4f} * {psi_den[-1]:.1f} = {chk:.1f} deaths vs "
    f"{W_D[-1]} realised  ({100*(chk/W_D[-1]-1):+.1f}%)")
say("  The anchor week realised psi' = %.4f, above every pool: shrinking a high"
    % psis[-1])
say("  week toward the pool is deliberate, and PSI_SPREAD/PSI_WALK carry the rest.")

# PSI_DRIFT, derived from the projected shift in provincial composition.
PCFR = {"Ituri": 2933/6370, "North Kivu": 979/1657, "Haut-Uele": 146/352, "Other": 16/48}
say("\nPSI_DRIFT is DERIVED, not free. Provincial cumulative CFR at the anchor:")
say("  " + ", ".join(f"{k} {100*v:.1f}%" for k, v in PCFR.items()))
def mixcfr(step):
    w = {k: PROV_W0[k] * math.exp(PROV_RATE[k] * step) for k in PROV_W0}
    tot = sum(w.values())
    return sum(w[k] * PCFR[k] for k in w) / tot
c0, c4 = mixcfr(0.0), mixcfr(D[3])
drift_derived = (c4 - c0) / 4.0
PSI_DRIFT = PSI_DRIFT_DAMP * drift_derived
say(f"  composition-weighted CFR now {c0:.4f}; after {D[3]:.3f} damped steps {c4:.4f}")
say(f"  -> implied drift {drift_derived:+.5f}/step; x PSI_DRIFT_DAMP "
    f"{PSI_DRIFT_DAMP} -> PSI_DRIFT = {PSI_DRIFT:+.5f}/step")
say(f"  over four steps that lifts psi by {4*PSI_DRIFT:+.4f}, i.e. ~{400*PSI_DRIFT/PSI0:.1f}%"
    " of its level -- small, and it is the only non-zero drift in the deaths model.")
assert 0.0 <= PSI_DRIFT <= abs(drift_derived) + 1e-9

# ==============================================================================
# 7. INTERVENTION EFFECTS INSIDE THE WINDOW -- assessed, not assumed
# ==============================================================================
rule("7. INTERVENTION EFFECTS INSIDE THE FOUR-WEEK WINDOW")
say("""PHARMACEUTICAL -- no curve-bending effect is possible inside this window and
  none is modelled. From data/pharma-summaries/pharma_summary.json (Africa CDC /
  INSP, reporting days to 2026-10-02): ERVEBO is deployed only to front-line
  providers and as compassionate vaccination, in very small numbers against
  province-scale populations -- Bas-Uele 1,147 people = 8.7% of a 13,202 target
  (2 Oct), Ituri cumulative 817 (30 Sep), Sud Ubangi 300 doses acquired. A
  temporary ERVEBO stock-out HALTED vaccination in Ituri, the epicentre, on
  30 Sep, with no vaccination figure published for the province on 1 or 2 Oct.
  No BDBV-effective vaccine or therapeutic is in programmatic use; the
  Ervebo/Bundibugyo question is an evaluation, not a deployed intervention.
  -> no pharmaceutical term enters the model.

NON-PHARMACEUTICAL -- capacity is being added but the measurable indicators moved
  the WRONG way in the anchor week, which is why P_EXPANSION now exceeds
  P_CONTROL for the first time in this deliverable:
    * national contact follow-up 2 Oct = 73.1% (23,876/32,654), DOWN from 81.3%,
      against a 95% operational target; North Kivu collapsed to 60.2%
      (8,793/14,595)  [npi_summary.json]
    * North Kivu ring opening fell to 60.0% (15 of 25 expected rings, 2 Oct) and
      household decontamination to 23.3% (7 of 30), INSP attributing it to
      community resistance and to the lack of teams and mobility
    * Ituri: 10 of its bodies went unswabbed on 2 Oct for want of inputs/teams at
      Mandima or family refusal; safe burials 49 of 69 alerts (71.0%)
    * a new health zone, Alimbongo (North Kivu), was affected on 2 Oct with 4
      confirmed cases including 2 deaths -> 64 of 167 health zones
    * Bas-Uele still has no standardised treatment centre and no ambulance;
      chlorine stock 25 kg and diesel out of stock
  Against that: a Mabalako/Mangina treatment centre was validated by the local
  security council (2 Oct), the CTE Meteo extension and the Bafwasende and Buta
  centres are under construction, alert investigation ran at ~100% all week, and
  transfers to treatment/transit centres rose through the week.
  -> no net NPI-driven inflection is centred; the NPI evidence enters only
     through the regime mixture and the interval widths.""")

# ==============================================================================
# 8. SCORING THE PRIOR RUNS OF THIS DELIVERABLE
# ==============================================================================
rule("8. HOW THE PRIOR RUNS SCORED")

pairs, plus1 = [], []
for fn in sorted(os.listdir(OUT_DIR)):
    if not fn.endswith("_full.csv"):
        continue
    with open(os.path.join(OUT_DIR, fn), newline="") as fh:
        for r in csv.DictReader(fh):
            if r["country"] != "DRC" or r["type"] != "cumulative":
                continue
            hd = date.fromisoformat(r["horizon_date"])
            obs = (CASES if r["metric"] == "cases" else DEATHS).get(hd)
            if obs is None or hd > ANCHOR_DATE:
                continue
            med = float(r["median"])
            in50 = float(r["lo50"]) <= obs <= float(r["hi50"])
            in90 = float(r["lo90"]) <= obs <= float(r["hi90"])
            hw = (float(r["hi50"]) - float(r["lo50"])) / 2.0
            z = (obs - med) / hw * 0.6745 if hw > 0 else 0.0
            pairs.append((in50, in90))
            if r["horizon"] == "+1":
                plus1.append((fn[:10], r["metric"], hd, med,
                              float(r["lo50"]), float(r["hi50"]), obs, z))
n = len(pairs)
c50 = sum(a for a, _ in pairs) / n
c90 = sum(b for _, b in pairs) / n
say(f"{n} DRC cumulative forecast-outturn pairs now scorable "
    f"(horizon_date <= {ANCHOR_DATE}):")
say(f"  inside the nominal 50% band: {sum(a for a,_ in pairs)}/{n} = {100*c50:.1f}%")
say(f"  inside the nominal 90% band: {sum(b for _,b in pairs)}/{n} = {100*c90:.1f}%")

say("\n+1 horizon of every prior run (cumulative):")
say("  run         metric  horizon_date   median     50% band        observed   z")
for run, met, hd, med, lo, hi, obs, z in plus1:
    say(f"  {run}  {met:<6}  {hd}    {med:8.0f}  {lo:7.0f}-{hi:<7.0f} {obs:8d}  {z:+.2f}")
mz = sum(p[-1] for p in plus1) / len(plus1)
say(f"  mean z over the {len(plus1)} scorable +1 pairs = {mz:+.3f}")

# The 2026-09-29 run's +1 (2026-10-04) is two days past the series and is NOT
# formally scorable. Interim diagnostic, built only from in-repo numbers:
proj_c = A_CASES + sum(W_C[-1] / 7.0 * IDX_C[d_.weekday()]
                       for d_ in (date(2026,10,3), date(2026,10,4)))
proj_d = A_DEATHS + sum(W_D[-1] / 7.0 * IDX_D[d_.weekday()]
                        for d_ in (date(2026,10,3), date(2026,10,4)))
say("\nINTERIM DIAGNOSTIC on last run's +1 (2026-10-04), two days past the series.")
say(f"  Carrying the anchor-week rate forward with the fitted day-of-week index:")
say(f"    cases  {A_CASES} -> ~{proj_c:.0f} vs the 2026-09-29 run's median 8493 "
    f"(50% 8424-8575, 90% 8350-8712)")
say(f"    deaths {A_DEATHS} -> ~{proj_d:.0f} vs its median 4106 "
    f"(50% 4067-4151, 90% 4024-4226)")
say("  Both land ABOVE the median, cases near the top of the 50% band: last run")
say("  UNDER-predicted, after three runs that over-predicted. That is why this")
say("  run does not carry a downward tilt and why SD_OFFSET is widened instead.")

z_half = 0.6745
z_emp = 0.0
try:
    from statistics import NormalDist
    z_emp = NormalDist().inv_cdf(0.5 + c50 / 2.0)
except Exception:
    z_emp = z_half
CAL50_RAW = z_half / z_emp if z_emp > 0 else 1.0
CAL50 = 1.0 + CAL_HALF * (CAL50_RAW - 1.0)
CAL50 = max(1.0, min(CAL50, CAL50_CAP))
say(f"\nInterval calibration: realised 50% coverage {100*c50:.1f}% implies a "
    f"half-width scaling of {CAL50_RAW:.4f};")
say(f"  CAL_HALF={CAL_HALF} of it is applied -> CAL50 = {CAL50:.4f}, tapered "
    "linearly to 1.000 at the 90% band")
say(f"  (90% coverage {100*c90:.1f}% is well calibrated and is left alone)")

# ==============================================================================
# 9. SIMULATION -- one joint predictive distribution over the four intervals
# ==============================================================================
rule("9. SIMULATION")

rng = np.random.default_rng(SEED)
N = NDRAW

eps_level = rng.normal(0.0, SD_LEVEL1, N)          # drawn ONCE, carried to all steps
offset    = rng.normal(0.0, SD_OFFSET,  N)          # drawn ONCE, weight D_k
u = rng.random(N)                                   # regime, drawn ONCE, from +2
g_reg = np.where(u < P_CONTROL, G_CONTROL,
         np.where(u < P_CONTROL + P_EXPANSION, G_EXPANSION, 0.0))
rw = rng.normal(0.0, SD_RW, (N, 4)).cumsum(axis=1)  # fresh each step, accumulates
psi_lvl = PSI0 * np.exp(rng.normal(0.0, PSI_SPREAD, N))
psi_rw  = rng.normal(0.0, PSI_WALK, (N, 4)).cumsum(axis=1)

def nb(mean, size):
    """negative binomial with given mean and dispersion `size` (gamma-Poisson)."""
    mean = np.maximum(mean, 1e-9)
    lam = rng.gamma(size, mean / size)
    return rng.poisson(lam).astype(float)

new_c = np.zeros((N, 4)); new_d = np.zeros((N, 4))
prev_rate = np.full(N, float(W_C[-1]))              # weekly-equivalent, anchor week
for k in range(4):
    logr = (math.log(L0) + G_CEN * D[k] + eps_level
            + offset * D[k] + g_reg * (D[k] - 1.0) + rw[:, k])
    rate = np.exp(logr)                                           # weekly-equivalent
    psi  = np.clip(psi_lvl * np.exp(psi_rw[:, k]) + PSI_DRIFT * (k + 1), 0.05, 0.95)
    drate = psi * (PSI_LAG_W * rate + (1.0 - PSI_LAG_W) * prev_rate)

    fc = F1_C if k == 0 else 1.0
    fd = F1_D if k == 0 else 1.0
    c = nb(rate * fc, NB_SIZE_CASES)
    d_ = nb(drate * fd, NB_SIZE_DEATHS)

    # backlog dump: a retrospective reallocation landing in this window
    span_w = SPANS[k] / 7.0
    hit = rng.random(N) < (1.0 - (1.0 - P_BACKLOG) ** span_w)
    dump = np.where(hit, rng.lognormal(math.log(BACKLOG_MEDIAN), BACKLOG_LOGSD, N), 0.0)
    c += dump
    d_ += dump * BACKLOG_DEATH_FRAC

    new_c[:, k] = c
    new_d[:, k] = d_
    prev_rate = rate

cum_c = A_CASES + new_c.cumsum(axis=1)
cum_d = A_DEATHS + new_d.cumsum(axis=1)

# path-wise guard rails: non-decreasing cumulative deaths, CFR inside [LO, HI]
cum_d = np.maximum.accumulate(np.maximum(cum_d, A_DEATHS), axis=1)
cum_d = np.clip(cum_d, CFR_LO * cum_c, CFR_HI * cum_c)
cum_d = np.maximum.accumulate(np.maximum(cum_d, A_DEATHS), axis=1)
new_d = np.diff(np.column_stack([np.full(N, float(A_DEATHS)), cum_d]), axis=1)
new_d = np.maximum(new_d, 0.0)

say(f"{N:,} Monte-Carlo paths, seed {SEED}.")
say("Dependence between horizons -- what makes cumulative bands widen faster than")
say("`new` bands:  PERSISTENT across all four steps: the step-1 level shock "
    f"(sd {SD_LEVEL1}),")
say(f"  the growth offset (sd {SD_OFFSET}, weight D_k) and the regime (weight "
    "D_k - 1, from +2).")
say(f"  FRESH each step: the random walk (sd {SD_RW}, accumulating as sqrt(k)) and")
say("  the negative-binomial observation noise. So a path that is high at +2 is")
say("  high at +3 and +4 as well, and those errors add into the cumulative.")

# ==============================================================================
# 10. QUANTILES, CALIBRATION AND THE CSV
# ==============================================================================
rule("10. QUANTILES AND OUTPUT")

def cal_factor(band):
    """CAL50 in full at every band <= 50, tapered linearly to 1.000 at 90."""
    if band <= 50:
        return CAL50
    return 1.0 + (CAL50 - 1.0) * (90 - band) / 40.0

def quantile_row(sample, floor=None):
    med = float(np.quantile(sample, 0.5))
    out = {}
    for b in BANDS:
        lo = float(np.quantile(sample, (50 - b / 2) / 100))
        hi = float(np.quantile(sample, (50 + b / 2) / 100))
        f = cal_factor(b)
        out[f"lo{b}"] = med - (med - lo) * f
        out[f"hi{b}"] = med + (hi - med) * f
    out["median"] = med
    vals = [out[f"lo{b}"] for b in BANDS] + [med] + [out[f"hi{b}"] for b in reversed(BANDS)]
    vals = [max(0.0, v) for v in vals]
    if floor is not None:
        vals = [max(floor, v) for v in vals]
    vals = sorted(vals)
    ints = [int(round(v)) for v in vals]
    for i in range(1, len(ints)):
        ints[i] = max(ints[i], ints[i - 1])
    return ints

ROWS = []
NEWQ = {"cases": [], "deaths": []}
for metric, new, cum, anchor in (("cases", new_c, cum_c, A_CASES),
                                 ("deaths", new_d, cum_d, A_DEATHS)):
    for k in range(4):
        q = quantile_row(new[:, k])
        NEWQ[metric].append(q)
        ROWS.append((metric, "new", k, q))
    for k in range(4):
        if k == 0:
            # +1 cumulative == anchor + +1 new at EVERY quantile, exactly
            q = [anchor + v for v in NEWQ[metric][0]]
        else:
            q = quantile_row(cum[:, k], floor=float(anchor))
            prev = [r for m, t, kk, r in ROWS if m == metric and t == "cumulative" and kk == k - 1][0]
            q = [max(a, b) for a, b in zip(q, prev)]
        ROWS.append((metric, "cumulative", k, q))

ROWS.sort(key=lambda r: ({"cases": 0, "deaths": 1}[r[0]],
                         {"new": 0, "cumulative": 1}[r[1]], r[2]))

os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    for metric, typ, k, q in ROWS:
        w.writerow([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), DFA[k],
                    COUNTRY, metric, typ, f"+{k+1}", HOR[k].isoformat()] + q)
say(f"written -> {os.path.relpath(OUT_CSV, ROOT)}")

MID = len(QUANTS) // 2
def show(metric, typ):
    say(f"\n{metric} / {typ}")
    say("  h  date         span  median      50% band          80% band          90% band")
    for metric_, typ_, k, q in ROWS:
        if metric_ != metric or typ_ != typ:
            continue
        say(f"  +{k+1} {HOR[k]}   {SPANS[k]}d  {q[MID]:7d}  "
            f"{q[4]:7d}-{q[14]:<7d}  {q[1]:7d}-{q[17]:<7d}  {q[0]:7d}-{q[18]:<7d}")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        show(m, t)

say("\nimplied cumulative reported CFR at the medians:")
cm = {(m, t, k): q[MID] for m, t, k, q in ROWS}
for k in range(4):
    say(f"  +{k+1} {HOR[k]}: {cm[('deaths','cumulative',k)]} / "
        f"{cm[('cases','cumulative',k)]} = "
        f"{100*cm[('deaths','cumulative',k)]/cm[('cases','cumulative',k)]:.2f}%"
        f"   (anchor {100*A_DEATHS/A_CASES:.2f}%)")

say("\nmedian new cases/day and new deaths/day against the anchor week:")
say(f"  anchor week (7 d): {W_C[-1]/7:.1f} cases/day, {W_D[-1]/7:.1f} deaths/day")
for k in range(4):
    say(f"  +{k+1}: {cm[('cases','new',k)]/SPANS[k]:.1f} cases/day, "
        f"{cm[('deaths','new',k)]/SPANS[k]:.1f} deaths/day")

say("\ninterval widths (must not narrow with horizon):")
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        w50 = [q[14] - q[4] for mm, tt, k, q in ROWS if mm == m and tt == t]
        w90 = [q[18] - q[0] for mm, tt, k, q in ROWS if mm == m and tt == t]
        say(f"  {m:<6} {t:<10} 50%: " + ", ".join(f"{x:5d}" for x in w50)
            + "   90%: " + ", ".join(f"{x:5d}" for x in w90))

# scenario probabilities -- what the joint distribution actually says
say("\nwhat the joint distribution says about named scenarios:")
w4 = new_c[:, 3]
say(f"  P(+4 weekly new cases < 300, i.e. the pre-anchor decline resumes and holds) "
    f"= {float((w4 < 300).mean()):.3f}")
say(f"  P(+4 weekly new cases > 550, i.e. a clear resurgence)                       "
    f"= {float((w4 > 550).mean()):.3f}")
say(f"  P(cumulative cases at +4 above 11,000)                                      "
    f"= {float((cum_c[:, 3] > 11000).mean()):.3f}")
say(f"  P(cumulative cases at +4 below 9,500, i.e. a sharp sustained turn)          "
    f"= {float((cum_c[:, 3] < 9500).mean()):.3f}")
say(f"  P(cumulative deaths at +4 above 5,000)                                      "
    f"= {float((cum_d[:, 3] > 5000).mean()):.3f}")
say(f"  P(at least one backlog-style retrospective dump in the 30 days)             "
    f"= {1 - (1 - P_BACKLOG) ** (30/7):.3f}")

say("\nwhy anchor + sum(new medians) != cumulative medians at +2..+4 "
    "(quantiles do not add):")
for m, anchor in (("cases", A_CASES), ("deaths", A_DEATHS)):
    s = anchor
    line = []
    for k in range(4):
        s += cm[(m, "new", k)]
        line.append(f"+{k+1}: {s} vs {cm[(m,'cumulative',k)]}")
    say(f"  {m}: " + " | ".join(line))

# ==============================================================================
# 11. SELF-CHECKS
# ==============================================================================
rule("11. SELF-CHECKS")
ok = []
def check(name, cond):
    ok.append((name, bool(cond)))

with open(OUT_CSV, newline="") as fh:
    rd = list(csv.reader(fh))
check("header matches the specified 27 columns exactly", rd[0] == HEADER)
check("16 data rows", len(rd) - 1 == 16)
body = rd[1:]
check("country == DRC on every row", all(r[3] == COUNTRY for r in body))
check("all 16 metric x type x horizon combinations present exactly once",
      len({(r[4], r[5], r[6]) for r in body}) == 16)
check("forecast_date / anchor_date correct on every row",
      all(r[0] == "2026-10-06" and r[1] == "2026-10-02" for r in body))
check("days_from_anchor 9/16/23/30 matched to +1..+4",
      all(int(r[2]) == DFA[int(r[6][1:]) - 1] for r in body))
check("horizon_date 2026-10-11/18/25 and 2026-11-01",
      all(r[7] == HOR[int(r[6][1:]) - 1].isoformat() for r in body))
nums = {(r[4], r[5], r[6]): [int(x) for x in r[8:]] for r in body}
check("every value a non-negative integer",
      all(v >= 0 for vs in nums.values() for v in vs))
check("lo90<=lo80<=..<=median<=..<=hi90 on all 16 rows",
      all(vs == sorted(vs) for vs in nums.values()))
check("new at +1 covers the 9-day bridging interval", SPANS[0] == DFA[0] == 9)
check("new at +2..+4 covers 7 days each", SPANS[1:] == [7, 7, 7])
check("spans sum to days_from_anchor at +4", sum(SPANS) == DFA[3])
for m, a in (("cases", A_CASES), ("deaths", A_DEATHS)):
    check(f"{m}: +1 cumulative == anchor + +1 new at ALL 19 quantiles",
          all(c == a + n_ for c, n_ in zip(nums[(m, "cumulative", "+1")],
                                           nums[(m, "new", "+1")])))
    check(f"{m}: every cumulative quantile >= anchor",
          all(v >= a for k in range(1, 5) for v in nums[(m, "cumulative", f"+{k}")]))
    check(f"{m}: cumulative quantiles non-decreasing across horizons",
          all(all(x <= y for x, y in zip(nums[(m, "cumulative", f"+{k}")],
                                         nums[(m, "cumulative", f"+{k+1}")]))
              for k in range(1, 4)))
    check(f"{m}: every new median strictly positive",
          all(nums[(m, "new", f"+{k}")][MID] > 0 for k in range(1, 5)))
for m in ("cases", "deaths"):
    for t in ("new", "cumulative"):
        for b_i, b in ((0, 90), (1, 80), (4, 50)):
            w = [nums[(m, t, f"+{k}")][18 - b_i] - nums[(m, t, f"+{k}")][b_i]
                 for k in range(1, 5)]
            check(f"{m}/{t}: {b}% width non-narrowing with horizon",
                  all(w[i] <= w[i + 1] for i in range(3)))
for k in range(1, 5):
    for qi in (0, MID, 18):
        c_ = nums[("cases", "cumulative", f"+{k}")][qi]
        d_ = nums[("deaths", "cumulative", f"+{k}")][qi]
        check(f"+{k} q{qi}: implied CFR inside the operating guard rail",
              CFR_LO - 1e-9 <= d_ / c_ <= CFR_HI + 1e-9)
        check(f"+{k} q{qi}: implied CFR inside the historical BDBV band",
              BDBV_CFR_LO <= d_ / c_ <= BDBV_CFR_HI)
check("no fitted week touches the 2026-07-22 DHIS2 dump",
      wk_end[0] - timedelta(days=6) > DUMP)
check("g_top lies between the two pooled top-down reads",
      min(g_ols, g_glm) <= G_TOP <= max(g_ols, g_glm))
check("g_cen lies between the bottom-up and top-down reads",
      min(G_BU, G_TOP) <= G_CEN <= max(G_BU, G_TOP))
check("PSI0 lies between the 2-week and 5-week pooled psi'",
      min(pool(2), pool(5)) <= PSI0 <= max(pool(2), pool(5)))
check("level blend moves the anchor week by <= 5%", abs(L0 / W_C[-1] - 1) <= 0.05)
check("provincial split closes on the national in all three fitted windows",
      sum(PROV_A.values()) == 472 and sum(PROV_B.values()) == 395
      and sum(PROV_C.values()) == 375)
check("anchor-week provincial levels close on 453", sum(PROV_W0.values()) == W_C[-1])
check("positivity rose while throughput fell (not a testing artifact)",
      lab_pos / lab_n > prev_pos / prev_n and lab_n / 5 < prev_n / 5)

for name, good in ok:
    say(("  PASS  " if good else "  FAIL  ") + name)
nfail = sum(1 for _, g in ok if not g)
say(f"\n{len(ok) - nfail}/{len(ok)} checks pass.")
if nfail:
    sys.exit(1)
say("\nAll self-checks pass.")
