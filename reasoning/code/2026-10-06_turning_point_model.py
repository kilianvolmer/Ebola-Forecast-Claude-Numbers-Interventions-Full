#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change probability model
2026 Bundibugyo (BDBV) Ebola outbreak - DR Congo
forecast_date 2026-10-06 | information cutoff 2026-10-06T00:00Z

WHAT THIS PRODUCES
------------------
forecasts/turning_points/2026-10-06_full.csv   (40 rows: 2 metrics x 5 events x 4 horizons)

It estimates, for each metric (new reported confirmed CASES, new confirmed DEATHS)
and each horizon (+1..+4 Sundays after forecast_date), the probability that the
SHAPE of the curve of NEW counts at the horizon differs substantially from the
current (anchor) trajectory.  It forecasts P(regime), never counts.

METHOD IN ONE PARAGRAPH
-----------------------
The classified quantity is  D(h) = ln( new count in the 7 days ending horizon_date
/ new count in the 7 days ending anchor_date ) -- a NET endpoint comparison, so a
path that rises then falls back (or vice-versa) nets out automatically and nothing
is forced monotone in h.  D(h) is given a Gaussian mixture distribution built from
four named epidemiological scenarios (weekly log-growth paths + weights + within-
scenario spread) plus three reporting-artifact shocks.  It is then classified
against a reference path ref(h) = g0 * h_eff ("the current regime persists") and a
decision band band(h) = k * sqrt(h_eff) measured from this series' own week-over-week
noise.  g0 itself is uncertain, so the classifier is integrated over a small,
explicitly weighted set of reference-slope readings (REF_NODES).  Everything is
closed form (math.erf); there is no simulation and no seed, so the numbers are
exactly reproducible.

CHANGE FROM THE 2026-09-29 ROUND (documented in the companion reasoning file)
-----------------------------------------------------------------------------
(1) The classifier is generalised so it stays well defined when the current regime
    is flat or rising (the 09-29 classifier assumed ref < 0 and would have returned
    an empty `continued_trend` region for ref > band).
(2) A degeneracy correction is added: when the reference slope cannot be told apart
    from zero at the resolution of the band, a `plateau` is not a *change*, so the
    indistinguishable share of the plateau region is reassigned to `continued_trend`.
(3) g0 is no longer a single ad-hoc blend of the last week-over-week ratio and the
    4-week slope (the 09-29 round put 0.75 weight on the last ratio; a backtest of
    this series, BACKTEST below, shows that predictor is the WORST of the simple
    ones).  It is a weighted set of readings whose central node is the backtest
    winner, g0 = 0.

DATA DISCIPLINE
---------------
Every current-outbreak count used here is read from the in-repo file
data/processed/DRC_numerical_data_daily.csv.  Surveillance-effort figures quoted in
comments (samples analysed, positivity, provincial splits, coverage indicators) come
from the in-repo summary JSONs under data/{context,spread,npi,pharma}-summaries/.
Web sources supplied methods and population-level parameters only; they are cited in
the companion reasoning file.  No operational biological, laboratory, clinical or
protocol detail enters this model.
"""

import csv
import datetime as dt
import math
import os

# ----------------------------------------------------------------------------------
# 0. Paths and run constants
# ----------------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-10-06_full.csv")

FORECAST_DATE = dt.date(2026, 10, 6)   # pipeline runtime contract (UTC)
CUTOFF        = dt.date(2026, 10, 6)   # information cutoff 2026-10-06T00:00Z
COUNTRY       = "DRC"

# The 2026-07-22 retrospective-harmonisation dump (+369 confirmed cases, +236 confirmed
# deaths in a single day, "integration of the harmonised Ituri and North Kivu provincial
# databases").  Any weekly window containing it is excluded from noise-band estimation
# and from the backtest.
DUMP_DATE = dt.date(2026, 7, 22)

NORM = lambda z: 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))   # standard normal CDF


# ----------------------------------------------------------------------------------
# 1. Load the series (the ONLY source of current-outbreak counts)
# ----------------------------------------------------------------------------------

def load_series():
    cases, deaths = {}, {}
    with open(SERIES_CSV, newline="") as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["date"])
            if d > CUTOFF:
                continue
            if row["national_cumulative_confirmed_cases"].strip():
                cases[d] = int(row["national_cumulative_confirmed_cases"])
            if row["national_cumulative_confirmed_deaths"].strip():
                deaths[d] = int(row["national_cumulative_confirmed_deaths"])
    return cases, deaths


CUM_CASES, CUM_DEATHS = load_series()

# anchor_date = latest date on or before the cutoff on which the series reports either
# cumulative confirmed cases or cumulative confirmed deaths.
ANCHOR_DATE = max(set(CUM_CASES) | set(CUM_DEATHS))
ANCHOR = {"cases": CUM_CASES[ANCHOR_DATE], "deaths": CUM_DEATHS[ANCHOR_DATE]}


def weekly(cum, end, n_weeks):
    """Trailing 7-day new counts, weeks ending `end`, `end`-7, ... (oldest first)."""
    out = []
    for i in range(n_weeks - 1, -1, -1):
        e = end - dt.timedelta(days=7 * i)
        s = e - dt.timedelta(days=7)
        if e in cum and s in cum:
            out.append((e, cum[e] - cum[s]))
        else:
            out = []            # require a contiguous clean run
    return out


# Weekly grid is anchored on anchor_date, so the anchor window is the 7 days ending
# 2026-10-02 (Sat-Fri).  The Sunday-Saturday grid used by WHO's weekly reports is
# carried as a cross-check only (see reasoning file S3.1).
WEEKS = {
    "cases":  weekly(CUM_CASES, ANCHOR_DATE, 9),    # 2026-08-07 ... 2026-10-02
    "deaths": weekly(CUM_DEATHS, ANCHOR_DATE, 9),
}
ANCHOR_WEEK = {m: WEEKS[m][-1][1] for m in WEEKS}    # cases 453, deaths 228


# ----------------------------------------------------------------------------------
# 2. Horizons
# ----------------------------------------------------------------------------------

def first_sundays_after(d, n=4):
    out, cur = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if cur.weekday() == 6:                       # Sunday
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


HORIZON_DATES = first_sundays_after(FORECAST_DATE, 4)         # 10-11, 10-18, 10-25, 11-01
HORIZONS = []
for i, hd in enumerate(HORIZON_DATES, start=1):
    days = (hd - ANCHOR_DATE).days                            # 9, 16, 23, 30
    HORIZONS.append({"label": "+%d" % i, "date": hd, "days": days, "h_eff": days / 7.0})


# ----------------------------------------------------------------------------------
# 3. Growth read (diagnostics; all arithmetic reproduced in the reasoning file)
# ----------------------------------------------------------------------------------

def loglinear_slope(vals):
    """OLS slope of ln(value) on week index -- weekly log growth rate."""
    n = len(vals)
    xs = list(range(n))
    ys = [math.log(v) for v in vals]
    xb, yb = sum(xs) / n, sum(ys) / n
    return (sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
            / sum((x - xb) ** 2 for x in xs))


# Generation interval for the R proxy.  WHO Ebola Response Team, NEJM 2014;371:1481-95:
# serial interval 15.3 +- 9.3 days -> Gamma(shape a, rate b).  Wallinga & Lipsitch,
# Proc R Soc B 2007;274:599-604: R = (1 + r/b)^a for a Gamma generation interval.
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2
GI_RATE = GI_MEAN / GI_SD ** 2


def R_proxy(weekly_log_rate):
    r_daily = weekly_log_rate / 7.0
    return (1.0 + r_daily / GI_RATE) ** GI_SHAPE


def growth_read(metric):
    vals = [v for _, v in WEEKS[metric]]
    ratios = [math.log(vals[i] / vals[i - 1]) for i in range(1, len(vals))]
    r14 = math.log(vals[-1] / vals[-3]) / 14.0                 # per day, over 14 days
    out = {
        "weeks": WEEKS[metric],
        "ratios": ratios,
        "last_wow": ratios[-1],
        "slope3": loglinear_slope(vals[-3:]),
        "slope4": loglinear_slope(vals[-4:]),
        "slope5": loglinear_slope(vals[-5:]),
        "r14_daily": r14,
        "halving_days": (math.log(2.0) / abs(r14)) if r14 else float("inf"),
        "R_last_wow": R_proxy(ratios[-1]),
        "R_14d": R_proxy(r14 * 7.0),
        "R_slope4": R_proxy(loglinear_slope(vals[-4:])),
    }
    return out


READ = {m: growth_read(m) for m in ("cases", "deaths")}


# ----------------------------------------------------------------------------------
# 4. BACKTEST -- which simple predictor of next week's growth actually works here?
#    This is what sets the central reference node (see REF_NODES).
#    Predictors compared, one step ahead, on every one of the 7 weekly phase grids,
#    over every contiguous dump-free stretch:
#       zero        : E[r_{t+1}] = 0            (driftless random walk in log level)
#       slope4      : E[r_{t+1}] = 4-week log-linear slope at t
#       lastWoW     : E[r_{t+1}] = r_t          (persistence)
# ----------------------------------------------------------------------------------

def backtest_pairs(cum):
    pairs = []
    for phase in range(7):
        end = ANCHOR_DATE - dt.timedelta(days=phase)
        run = []
        for i in range(30, -1, -1):
            e = end - dt.timedelta(days=7 * i)
            s = e - dt.timedelta(days=7)
            if e in cum and s in cum and not (s < DUMP_DATE <= e):
                run.append(cum[e] - cum[s])
            else:
                run = []
        for t in range(3, len(run) - 1):
            pairs.append((math.log(run[t] / run[t - 1]),
                          loglinear_slope(run[t - 3:t + 1]),
                          math.log(run[t + 1] / run[t])))
    return pairs


def backtest(cum):
    pr = backtest_pairs(cum)
    rmse = lambda f: math.sqrt(sum((f(a, b) - c) ** 2 for a, b, c in pr) / len(pr))
    return {
        "n": len(pr),
        "zero":    rmse(lambda a, b: 0.0),
        "slope4":  rmse(lambda a, b: b),
        "lastWoW": rmse(lambda a, b: a),
        "half_slope4": rmse(lambda a, b: 0.5 * b),
    }


BACKTEST = {m: backtest(c) for m, c in (("cases", CUM_CASES), ("deaths", CUM_DEATHS))}


def multistep_rmse(cum, h_weeks):
    """Empirical RMSE of ln(N_{t+h}/N_t) under the zero forecast -- used to check that
    the model's predictive spread is not wildly wider or narrower than history."""
    errs = []
    for phase in range(7):
        end = ANCHOR_DATE - dt.timedelta(days=phase)
        run = []
        for i in range(30, -1, -1):
            e = end - dt.timedelta(days=7 * i)
            s = e - dt.timedelta(days=7)
            if e in cum and s in cum and not (s < DUMP_DATE <= e):
                run.append(cum[e] - cum[s])
            else:
                run = []
        for t in range(len(run) - h_weeks):
            errs.append(math.log(run[t + h_weeks] / run[t]))
    return math.sqrt(sum(e * e for e in errs) / len(errs)) if errs else float("nan")


# ----------------------------------------------------------------------------------
# 4b. SURVEILLANCE EFFORT AGAINST YIELD -- the decisive confounder test
#
#   Source (in repo): data/npi-summaries/npi_summary.json record 5 ("Collection and
#   laboratory testing of samples from suspected cases", national, latest report
#   2026-10-03), corroborated line by line by data/context-summaries/
#   context_summary.json record 265 (national positivity, start 2026-09-25).
#   Values are samples analysed and samples positive, per province per day.
#
#   Why it matters (Cuadros/Al Dallal et al., IJERPH 2021;18:4655): a fall in cases
#   together with a fall in positivity on undiminished testing cannot be produced by
#   testing withdrawal, and conversely a RISE in cases together with a RISE in
#   positivity on REDUCED testing cannot be produced by testing expansion -- it is a
#   real rise, and if anything an under-stated one.  Last round this test showed the
#   decline was real; this round it shows the rise is real.
#
#   Two small internal inconsistencies are carried as published and flagged, not
#   patched: on 2026-09-22 one national positive could not be allocated to a province
#   (46 provincial vs 47 national) and on 2026-09-24 the provincial sample totals come
#   to 445 against a published national 446.  Neither affects the direction of the test.
#   Bas-Uele's 18 samples of 2026-10-01 were still pending at Isiro and are excluded.
LAB = {   # date: {province: (samples, positives)}
    "2026-09-19": {"Ituri": (151, 38), "North Kivu": (116, 14), "Haut-Uele": (19, 5),
                   "Tshopo": (4, 1), "Bas-Uele": (2, 0)},
    "2026-09-20": {"Ituri": (116, 34), "North Kivu": (229, 23), "Haut-Uele": (13, 4),
                   "Tshopo": (7, 0), "Bas-Uele": (30, 0)},
    "2026-09-21": {"Ituri": (172, 19), "North Kivu": (180, 13), "Haut-Uele": (27, 5),
                   "Tshopo": (4, 3), "Bas-Uele": (1, 0)},
    "2026-09-22": {"Ituri": (190, 35), "North Kivu": (130, 11), "Haut-Uele": (2, 0),
                   "Tshopo": (4, 0), "Bas-Uele": (2, 0)},
    "2026-09-23": {"Ituri": (257, 31), "North Kivu": (162, 31), "Haut-Uele": (26, 6),
                   "Tshopo": (4, 1), "Bas-Uele": (4, 1)},
    "2026-09-24": {"Ituri": (202, 35), "North Kivu": (218, 17), "Haut-Uele": (12, 3),
                   "Tshopo": (8, 0), "Bas-Uele": (5, 1)},
    "2026-09-25": {"Ituri": (315, 31), "North Kivu": (135, 9), "Haut-Uele": (10, 3),
                   "Tshopo": (13, 0), "Bas-Uele": (1, 0)},
    "2026-09-26": {"Ituri": (212, 57), "North Kivu": (179, 17), "Haut-Uele": (9, 3),
                   "Tshopo": (7, 0), "Bas-Uele": (15, 1)},
    "2026-09-27": {"Ituri": (137, 27), "North Kivu": (109, 18), "Haut-Uele": (21, 4),
                   "Tshopo": (1, 0), "Bas-Uele": (2, 0)},
    "2026-09-28": {"Ituri": (200, 36), "North Kivu": (140, 12), "Haut-Uele": (20, 5),
                   "Tshopo": (10, 2), "Bas-Uele": (10, 0)},
    "2026-09-29": {"Ituri": (175, 32), "North Kivu": (124, 17), "Haut-Uele": (21, 4),
                   "Tshopo": (6, 0), "Bas-Uele": (2, 0)},
    "2026-09-30": {"Ituri": (209, 43), "North Kivu": (230, 31), "Haut-Uele": (18, 2),
                   "Tshopo": (10, 0), "Bas-Uele": (7, 0)},
    "2026-10-01": {"Ituri": (291, 49), "North Kivu": (142, 23), "Haut-Uele": (8, 3),
                   "Tshopo": (11, 1), "Bas-Uele": (0, 0)},
    "2026-10-02": {"Ituri": (171, 28), "North Kivu": (116, 33), "Haut-Uele": (20, 3),
                   "Tshopo": (9, 2), "Bas-Uele": (7, 0)},
}
PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele"]


def effort_yield():
    """Samples/day and positivity, anchor week (2026-09-26..10-02) vs the week before."""
    prev = [d for d in sorted(LAB) if d <= "2026-09-25"]
    cur = [d for d in sorted(LAB) if d >= "2026-09-26"]
    out = []
    for prov in PROVINCES + ["NATIONAL"]:
        row = {"province": prov}
        for lbl, days in (("prev", prev), ("cur", cur)):
            if prov == "NATIONAL":
                sm = sum(sum(LAB[d][p][0] for p in PROVINCES) for d in days)
                po = sum(sum(LAB[d][p][1] for p in PROVINCES) for d in days)
            else:
                sm = sum(LAB[d][prov][0] for d in days)
                po = sum(LAB[d][prov][1] for d in days)
            row[lbl] = (sm, po, sm / len(days), (po / sm if sm else float("nan")))
        out.append(row)
    return out


# ----------------------------------------------------------------------------------
# 5. PARAMETERS -- every judgement call is named here, with the evidence it rests on
# ----------------------------------------------------------------------------------

# 5.1 Decision band k ------------------------------------------------------------
# The band is the MEASURED week-over-week log-ratio sd of this series, taken over the
# clean weeks STRICTLY BEFORE the anchor week (so the band cannot be inflated by the
# very move it has to classify), excluding the 2026-07-22 dump week and its rebound.
# A +0.010 conservatism margin is added (only 7 clean ratios are available) and the
# result is rounded UP to the 0.01 grid.  A wider band makes every change regime
# HARDER to declare, so this is conservative against the forecast's own direction.
BAND_MARGIN = 0.010


def measured_band(metric):
    ratios = READ[metric]["ratios"][:-1]            # exclude the anchor-week ratio
    m = sum(ratios) / len(ratios)
    sd = math.sqrt(sum((r - m) ** 2 for r in ratios) / (len(ratios) - 1))
    return sd, math.ceil((sd + BAND_MARGIN) * 100) / 100.0


BAND_SD = {m: measured_band(m)[0] for m in ("cases", "deaths")}
K = {m: measured_band(m)[1] for m in ("cases", "deaths")}      # cases 0.20, deaths 0.21

# 5.2 Reference-slope nodes -------------------------------------------------------
# g0 = "the current regime", i.e. the weekly log growth rate that `continued_trend`
# means.  This round the readings genuinely disagree -- the last week is up 20.9 %,
# the 3-week slope is -5.0 %/wk, the 4-week slope is -10.9 %/wk -- which is itself
# the signal that the curve is at an inflection.  Rather than collapse that to one
# number, the classifier is integrated over four weighted readings.
#   node A  4-week log-linear slope   "the multi-week decline is the regime and the
#                                      last week was noise"
#   node B  3-week log-linear slope   "the decline has decelerated"
#   node C  zero                      BACKTEST WINNER: across 34 one-step pairs on all
#                                      7 phase grids, the driftless random walk has the
#                                      lowest RMSE (cases 0.164) of every simple
#                                      predictor -- slope4 0.189, persistence 0.222.
#                                      Carries the largest weight for that reason.
#   node D  half the last WoW ratio   "a renewed rise has begun"; halved because
#                                      persistence is the WORST predictor in the
#                                      backtest, so the raw +0.189 is not credible as
#                                      a regime, but the mechanism evidence (S4.1)
#                                      says it cannot be dismissed either.
REF_NODE_WEIGHTS = [0.25, 0.25, 0.35, 0.15]        # A, B, C, D  -- sum 1.00

# 5.3 Deaths/cases coupling -------------------------------------------------------
# The weekly deaths/cases ratio has been 0.4714, 0.5127, 0.4770, 0.4693, 0.5033 over
# the last five weeks: sd(log) = 0.0405.  The death series is mechanically about half
# the case series with a short lag, so each deaths reference node is a 50/50 blend of
# the deaths-own reading and the cases reading.
DEATHS_OWN_WEIGHT = 0.50

# Deaths lag echo.  In the anchor week deaths rose MORE than cases
# (+0.2589 vs +0.1890 in log).  70.2 % of the week's 228 confirmed deaths (160) were
# community post-mortem-swab events -- same-event detections -- and only 29.8 % (68)
# were deaths inside treatment centres, the channel that lags case detection by roughly
# a week.  That lagging share therefore still reflects the LOWER case week before, so
# part of the deaths over-shoot is owed back.
LAG_CHANNEL_SHARE = 0.298                           # intra-CTE share, anchor week
DEATHS_LAG_ECHO = LAG_CHANNEL_SHARE * (READ["cases"]["last_wow"] - READ["deaths"]["last_wow"])

# 5.4 Scenarios -------------------------------------------------------------------
# Weekly log growth rate for weeks 1,2,3,4 after the anchor; week 5 repeats week 4
# (needed because h_eff runs to 4.2857).  `s` is the per-sqrt(week) sd of accumulated
# rate uncertainty WITHIN a scenario (random walk: variance linear in h).
SCENARIOS = [
    dict(name="S1 renewed decline", weight=0.20, s=0.09,
         rates=[-0.09, -0.13, -0.16, -0.16],
         why=("the series' own statistics say single-week moves revert (lag-1 "
              "autocorrelation of the weekly log ratios -0.217; both previous single "
              "up-weeks, 08-14 and 09-04, were followed by a flat-or-down week); the "
              "level is still far below mid-September (64.7/day vs 84.4/day in the week "
              "to 09-11); 12 health zones at >=42 days and 13 at 22-42 days without a "
              "confirmed case (Africa CDC, 29 Sep); North Kivu bed occupancy relieved to "
              "63.0 % and Ituri to 37-39 %; 2 213 cumulative recoveries; Haut-Uele flat, "
              "Tshopo in a declared lull")),
    dict(name="S2 near-critical plateau", weight=0.34, s=0.10,
         rates=[-0.02, -0.02, -0.01, -0.01],
         why=("the R proxy is not distinguishable from 1 -- 1.47 on the last week-over-week "
              "ratio, 0.89 on the 3-week slope, 0.78 on the 4-week slope; the national "
              "curve is an aggregate of asynchronous sub-epidemics (Chowell 2019/2022) "
              "with 56 active health zones in six provinces; every response coverage "
              "indicator is stuck in the 55-85 % range rather than moving")),
    dict(name="S3 moderate re-acceleration", weight=0.29, s=0.11,
         rates=[0.07, 0.08, 0.07, 0.06],
         why=("the anchor week rose 20.9 % while testing FELL 4.4 % and positivity rose "
              "13.5 % -> 17.1 %, which under Cuadros et al. 2021 cannot be manufactured by "
              "testing and means the true rise is at least as large as reported; both "
              "epicentre provinces up (Ituri positives +22 % on flat swabbing, positivity "
              "15.9->19.5 %; North Kivu positives +28 % on 11 % FEWER swabs, positivity "
              "10.1->14.5 %, 28.4 % on 2 Oct); first new health zone in two weeks "
              "(Alimbongo, North Kivu, 2 Oct); community deaths rose to 70.2 % of "
              "confirmations; North Kivu contact follow-up 60.2 % on 2 Oct")),
    dict(name="S4 strong re-acceleration", weight=0.17, s=0.13,
         rates=[0.15, 0.18, 0.17, 0.15],
         why=("response delivery is degrading where the cases are: Ituri ring opening "
              "53.8-62.1 % with team shortages at Komanda, Mangala and Mandima and a "
              "strike of the Bunia teams on 2 Oct, 27 bodies unswabbed on 1 Oct; North "
              "Kivu ring opening 60 %, household decontamination 23.3 %, no IPC kit to any "
              "case household, mean IPC scorecard 42 %; alert verification collapsed to "
              "57.9 % on 30 Sep; ERVEBO stock-outs in Ituri (30 Sep-1 Oct) and Tshopo; no "
              "vaccine lever against BDBV (SAGE, 19 Aug); continued expansion toward the "
              "South Sudan border and the Fluvial Corridor; Roosa et al. 2020 -- models in "
              "exactly this setting failed to predict the Feb-2019 DRC resurgence")),
]
assert abs(sum(s["weight"] for s in SCENARIOS) - 1.0) < 1e-12

# 5.5 Observation noise -----------------------------------------------------------
# The anchor week is observed, so only the horizon week's own noise is forecast
# uncertainty.  Deaths are noisier because 70.2 % of them are community post-mortem-swab
# events and swab coverage is itself unstable (27 bodies unswabbed in Ituri on 1 Oct;
# bodies repeatedly passing out of the response's control at Beni).
SIGMA_OBS = {"cases": 0.09, "deaths": 0.12}

# 5.6 Reporting-artifact shocks ---------------------------------------------------
# Bernoulli mechanisms whose hazard accumulates over the window.  They are priced,
# not discounted: in this series a reporting artifact can itself change the regime.
ARTIFACTS = [
    dict(name="retrospective harmonisation dump", hazard=0.05, effect=+0.22,
         why="the 2026-07-22 event added +369 confirmed cases and +236 confirmed deaths "
             "in one day onto a ~600-case week; the mechanism has never been retired"),
    dict(name="surveillance / reporting interruption", hazard=0.08, effect=-0.14,
         why="Bunia response-team strike on 2 Oct; team and supply shortages at Komanda, "
             "Mangala and Mandima; alert verification at 57.9 % on 30 Sep; whole pillars "
             "reporting nothing (the security pillar's section was empty on 2 Oct)"),
    dict(name="ascertainment / testing recovery", hazard=0.08, effect=+0.12,
         why="only ~378 samples/day are being analysed against a reported national "
             "capacity of more than 4 700/day (WHO, 20 Sep) at 17-20 % positivity, so a "
             "swabbing push would raise REPORTED counts without any change in transmission"),
]


def artifact_moments(h_eff):
    mean = 0.0
    var = 0.0
    for a in ARTIFACTS:
        p = 1.0 - (1.0 - a["hazard"]) ** h_eff
        mean += p * a["effect"]
        var += p * (1.0 - p) * a["effect"] ** 2
    return mean, var


# ----------------------------------------------------------------------------------
# 6. Reference nodes, per metric
# ----------------------------------------------------------------------------------

def reference_nodes(metric):
    c, d = READ["cases"], READ[metric]
    if metric == "cases":
        raw = [c["slope4"], c["slope3"], 0.0, 0.5 * c["last_wow"]]
    else:
        own = [d["slope4"], d["slope3"], 0.0, 0.5 * d["last_wow"]]
        cas = [c["slope4"], c["slope3"], 0.0, 0.5 * c["last_wow"]]
        raw = [DEATHS_OWN_WEIGHT * o + (1 - DEATHS_OWN_WEIGHT) * x for o, x in zip(own, cas)]
    return list(zip(raw, REF_NODE_WEIGHTS))


REF_NODES = {m: reference_nodes(m) for m in ("cases", "deaths")}
G0_MEAN = {m: sum(g * w for g, w in REF_NODES[m]) for m in REF_NODES}


# ----------------------------------------------------------------------------------
# 7. Scenario moments and the classifier
# ----------------------------------------------------------------------------------

def cumulative_rate(rates, h_eff):
    """Integral of the piecewise-constant weekly rate path over [0, h_eff]."""
    total, left = 0.0, h_eff
    week = 0
    while left > 1e-12:
        step = min(1.0, left)
        total += rates[min(week, len(rates) - 1)] * step
        left -= step
        week += 1
    return total


def scenario_moments(metric, sc, h_eff):
    a_mean, a_var = artifact_moments(h_eff)
    mu = cumulative_rate(sc["rates"], h_eff) + a_mean
    if metric == "deaths":
        mu += DEATHS_LAG_ECHO
    sigma = math.sqrt(SIGMA_OBS[metric] ** 2 + sc["s"] ** 2 * h_eff + a_var)
    return mu, sigma


def classify(mu, sigma, ref, band):
    """Partition the D-line into the four mutually exclusive, exhaustive regimes.

    Two hypotheses sit on the line: "the current regime persists" (centre ref) and
    "incidence has levelled off relative to now" (centre 0).

      reacceleration : D >  max(ref, 0) + band      (net level above today's, by more
                                                     than the measured reporting noise)
      peak_decline   : D <  min(ref, 0) - band      (a clear peak then a decline
                                                     materially steeper than any already
                                                     in train)
      in between     : assigned to the NEARER centre, so the boundary is D = ref/2.

    Degeneracy correction.  If ref cannot be told apart from 0 at the resolution of the
    band, then "it levelled off" and "nothing changed" are the same statement, and a
    plateau is not a CHANGE.  lam is the overlapping coefficient of two N(., band^2)
    densities whose centres are ref and 0, lam = 2*Phi(-|ref| / (2*band)); lam = 1 when
    ref = 0 and -> 0 when the two are well separated.  That share of the plateau region
    is reassigned to continued_trend.
    """
    lo = min(ref, 0.0) - band
    hi = max(ref, 0.0) + band
    mid = ref / 2.0

    F = lambda x: NORM((x - mu) / sigma)
    p_peak = F(lo)
    p_reac = 1.0 - F(hi)
    p_lowmid = F(mid) - F(lo)
    p_himid = F(hi) - F(mid)

    if ref < 0:
        cont_raw, plat_raw = p_lowmid, p_himid      # ref below 0: continued is the lower band
    else:
        cont_raw, plat_raw = p_himid, p_lowmid      # ref at/above 0: continued is the upper band

    lam = 2.0 * NORM(-abs(ref) / (2.0 * band))
    plateau = plat_raw * (1.0 - lam)
    continued = cont_raw + plat_raw * lam
    return continued, plateau, p_peak, p_reac


def probabilities(metric, h_eff):
    band = K[metric] * math.sqrt(h_eff)
    acc = [0.0, 0.0, 0.0, 0.0]                      # continued, plateau, peak, reac
    for ref_slope, w_ref in REF_NODES[metric]:
        ref = ref_slope * h_eff
        for sc in SCENARIOS:
            mu, sigma = scenario_moments(metric, sc, h_eff)
            parts = classify(mu, sigma, ref, band)
            for i in range(4):
                acc[i] += w_ref * sc["weight"] * parts[i]
    return dict(continued_trend=acc[0], plateau=acc[1],
                peak_decline=acc[2], reacceleration=acc[3], band=band)


def model_sigma(metric, h_eff):
    """Marginal sd of D(h) under the full mixture -- compared against the empirical
    multi-step RMSE as a spread sanity check."""
    ms = [(sc["weight"],) + scenario_moments(metric, sc, h_eff) for sc in SCENARIOS]
    m = sum(w * mu for w, mu, _ in ms)
    v = sum(w * (s ** 2 + (mu - m) ** 2) for w, mu, s in ms)
    return m, math.sqrt(v)


# ----------------------------------------------------------------------------------
# 8. Rounding with exact coherence
# ----------------------------------------------------------------------------------

def round_coherent(p):
    """Round to 2 dp, then repair so that
         continued_trend + plateau + peak_decline + reacceleration = 1.00 exactly
       and any_substantial_change = plateau + peak_decline + reacceleration exactly.
       The residual is taken off the LARGEST of the three change regimes."""
    r = {k: round(p[k], 2) for k in
         ("continued_trend", "plateau", "peak_decline", "reacceleration")}
    resid = round(1.0 - sum(r.values()), 2)
    if abs(resid) > 1e-9:
        biggest = max(("plateau", "peak_decline", "reacceleration"), key=lambda k: r[k])
        r[biggest] = round(r[biggest] + resid, 2)
    r["continued_trend"] = round(
        1.0 - (r["plateau"] + r["peak_decline"] + r["reacceleration"]), 2)
    r["any_substantial_change"] = round(
        r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
    return r


# ----------------------------------------------------------------------------------
# 9. Run
# ----------------------------------------------------------------------------------

EVENT_ORDER = ["continued_trend", "any_substantial_change",
               "plateau", "peak_decline", "reacceleration"]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country",
          "metric", "event", "horizon", "horizon_date", "probability"]


def main():
    global REF_NODE_WEIGHTS, REF_NODES
    print("=" * 94)
    print("TURNING-POINT MODEL  |  forecast_date %s  |  cutoff %sT00:00Z"
          % (FORECAST_DATE, CUTOFF))
    print("anchor_date %s   cumulative confirmed cases %d   confirmed deaths %d"
          % (ANCHOR_DATE, ANCHOR["cases"], ANCHOR["deaths"]))
    print("anchor week (7 days ending %s): %d confirmed cases, %d confirmed deaths"
          % (ANCHOR_DATE, ANCHOR_WEEK["cases"], ANCHOR_WEEK["deaths"]))
    print("horizons: " + ", ".join("%s %s (+%dd, h_eff %.4f)"
          % (h["label"], h["date"], h["days"], h["h_eff"]) for h in HORIZONS))

    for m in ("cases", "deaths"):
        R = READ[m]
        print("\n--- %s : weekly new counts (7-day windows ending the date) ---" % m.upper())
        prev = None
        for e, v in R["weeks"]:
            tail = "" if prev is None else "   WoW %.4f   ln %+.5f" % (v / prev, math.log(v / prev))
            print("    %s  %5d%s" % (e, v, tail))
            prev = v
        print("  last WoW log ratio        %+.6f /wk" % R["last_wow"])
        print("  3/4/5-week log-linear     %+.6f  %+.6f  %+.6f /wk"
              % (R["slope3"], R["slope4"], R["slope5"]))
        print("  14-day daily growth r     %+.6f /day   (halving/doubling %.1f d)"
              % (R["r14_daily"], R["halving_days"]))
        print("  R proxy  Gamma(%.1f, sd %.1f): last WoW %.3f | 14-day %.3f | 4-week slope %.3f"
              % (GI_MEAN, GI_SD, R["R_last_wow"], R["R_14d"], R["R_slope4"]))
        bt = BACKTEST[m]
        print("  backtest (n=%d one-step pairs, 7 phase grids, dump-free): "
              "zero %.4f | slope4 %.4f | persistence %.4f | 0.5*slope4 %.4f"
              % (bt["n"], bt["zero"], bt["slope4"], bt["lastWoW"], bt["half_slope4"]))
        print("  measured WoW sd (7 clean ratios before the anchor week) %.5f -> k = %.2f"
              % (BAND_SD[m], K[m]))
        print("  reference nodes g0 (slope/weight): "
              + " | ".join("%+.5f x%.2f" % (g, w) for g, w in REF_NODES[m])
              + "   -> weighted mean %+.5f /wk" % G0_MEAN[m])
    print("\n  deaths lag echo added to every deaths scenario mean: %+.5f" % DEATHS_LAG_ECHO)

    print("\n--- surveillance effort against yield (confounder test) ---")
    print("  province      prev wk samples/day  positivity | anchor wk samples/day  positivity |"
          "  d(samples)  d(positives)")
    for r in effort_yield():
        ps, pp, ppd, ppos = r["prev"]
        cs, cp, cpd, cpos = r["cur"]
        print("  %-12s %8.1f %17.1f%% | %12.1f %16.1f%% | %9.1f%% %11.1f%%"
              % (r["province"], ppd, 100 * ppos, cpd, 100 * cpos,
                 100 * (cpd / ppd - 1) if ppd else float("nan"),
                 100 * (cp / pp - 1) if pp else float("nan")))

    print("\n--- scenario mixture ---")
    for sc in SCENARIOS:
        print("  %-28s w=%.2f  s=%.2f  rates %s"
              % (sc["name"], sc["weight"], sc["s"],
                 " ".join("%+.2f" % r for r in sc["rates"])))
    print("  implied mean week-1 rate %+.5f /wk"
          % sum(sc["weight"] * sc["rates"][0] for sc in SCENARIOS))

    print("\n--- artifact shocks (hazard per week / log effect) ---")
    for a in ARTIFACTS:
        print("  %-38s %.2f  %+.2f" % (a["name"], a["hazard"], a["effect"]))
    for h in HORIZONS:
        am, av = artifact_moments(h["h_eff"])
        print("    %s mean %+.5f  var %.5f (sd %.4f)" % (h["label"], am, av, math.sqrt(av)))

    print("\n--- spread check: model marginal sd of D(h) vs empirical zero-forecast RMSE ---")
    for m, cum in (("cases", CUM_CASES), ("deaths", CUM_DEATHS)):
        for i, h in enumerate(HORIZONS, start=1):
            mu, sd = model_sigma(m, h["h_eff"])
            print("  %-6s %s  model mean %+.4f sd %.4f   |   empirical %d-week RMSE %.4f"
                  % (m, h["label"], mu, sd, i, multistep_rmse(cum, i)))

    print("\n--- classifier boundaries (in log, and in weekly counts) ---")
    for m in ("cases", "deaths"):
        base = ANCHOR_WEEK[m]
        for h in HORIZONS:
            band = K[m] * math.sqrt(h["h_eff"])
            print("  %-6s %s band %.4f :" % (m, h["label"], band), end="")
            for g, w in REF_NODES[m]:
                ref = g * h["h_eff"]
                lo, hi, mid = min(ref, 0) - band, max(ref, 0) + band, ref / 2
                print("  [g0=%+.4f -> peak<%d, mid %d, reac>%d]"
                      % (g, round(base * math.exp(lo)), round(base * math.exp(mid)),
                         round(base * math.exp(hi))), end="")
            print()

    rows = []
    print("\n--- probabilities ---")
    print("  metric  h  date        cont   ANY    plat   peak   reac")
    for m in ("cases", "deaths"):
        for h in HORIZONS:
            raw = probabilities(m, h["h_eff"])
            r = round_coherent(raw)
            print("  %-6s %s %s   %.2f   %.2f   %.2f   %.2f   %.2f   (raw %.4f %.4f %.4f %.4f)"
                  % (m, h["label"], h["date"], r["continued_trend"],
                     r["any_substantial_change"], r["plateau"], r["peak_decline"],
                     r["reacceleration"], raw["continued_trend"], raw["plateau"],
                     raw["peak_decline"], raw["reacceleration"]))
            for ev in EVENT_ORDER:
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             h["days"], COUNTRY, m, ev, h["label"],
                             h["date"].isoformat(), "%.2f" % r[ev]])

    # ---- self-check -------------------------------------------------------------
    assert len(rows) == 40, "expected 40 rows, got %d" % len(rows)
    by = {}
    for row in rows:
        by.setdefault((row[4], row[6]), {})[row[5]] = float(row[8])
    for key, ev in by.items():
        assert abs(ev["continued_trend"] + ev["any_substantial_change"] - 1.0) <= 0.011, key
        assert abs(ev["any_substantial_change"]
                   - (ev["plateau"] + ev["peak_decline"] + ev["reacceleration"])) <= 0.011, key
        for v in ev.values():
            assert 0.0 <= v <= 1.0, key
    print("\nself-check passed: 40 rows; coherence and [0,1] bounds hold at every "
          "(metric, horizon).")

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print("wrote %s" % OUT_CSV)

    # ---- sensitivity ------------------------------------------------------------
    print("\n--- sensitivity A: reference-node weights (cases) ---")
    base_w = list(REF_NODE_WEIGHTS)
    for lbl, ws in [("USED  A/B/C/D 0.25/0.25/0.35/0.15", base_w),
                    ("decline reading dominant 0.45/0.30/0.20/0.05", [0.45, 0.30, 0.20, 0.05]),
                    ("flat reading only        0.00/0.00/1.00/0.00", [0.00, 0.00, 1.00, 0.00]),
                    ("rise reading dominant    0.05/0.15/0.35/0.45", [0.05, 0.15, 0.35, 0.45])]:
        REF_NODE_WEIGHTS = ws
        REF_NODES = {m: reference_nodes(m) for m in ("cases", "deaths")}
        line = []
        for h in HORIZONS:
            r = round_coherent(probabilities("cases", h["h_eff"]))
            line.append("%.2f/%.2f/%.2f/%.2f" % (r["continued_trend"], r["plateau"],
                                                 r["peak_decline"], r["reacceleration"]))
        print("  %-46s cont/plat/peak/reac  %s" % (lbl, "  ".join(line)))
    REF_NODE_WEIGHTS = base_w
    REF_NODES = {m: reference_nodes(m) for m in ("cases", "deaths")}

    print("\n--- sensitivity B: scenario weights (cases) ---")
    base_sw = [sc["weight"] for sc in SCENARIOS]
    for lbl, ws in [("USED               0.20/0.34/0.29/0.17", base_sw),
                    ("turn-down credible 0.34/0.34/0.22/0.10", [0.34, 0.34, 0.22, 0.10]),
                    ("pure plateau       0.15/0.55/0.20/0.10", [0.15, 0.55, 0.20, 0.10]),
                    ("rebound credible   0.10/0.26/0.36/0.28", [0.10, 0.26, 0.36, 0.28])]:
        for sc, w in zip(SCENARIOS, ws):
            sc["weight"] = w
        line = []
        for h in HORIZONS:
            r = round_coherent(probabilities("cases", h["h_eff"]))
            line.append("%.2f/%.2f/%.2f/%.2f" % (r["continued_trend"], r["plateau"],
                                                 r["peak_decline"], r["reacceleration"]))
        print("  %-38s cont/plat/peak/reac  %s" % (lbl, "  ".join(line)))
    for sc, w in zip(SCENARIOS, base_sw):
        sc["weight"] = w

    print("\n--- sensitivity C: decision band k (cases) ---")
    base_k = K["cases"]
    for kk in (0.15, 0.17, 0.20, 0.23):
        K["cases"] = kk
        line = []
        for h in HORIZONS:
            r = round_coherent(probabilities("cases", h["h_eff"]))
            line.append("%.2f/%.2f/%.2f/%.2f" % (r["continued_trend"], r["plateau"],
                                                 r["peak_decline"], r["reacceleration"]))
        print("  k=%.2f%s cont/plat/peak/reac  %s"
              % (kk, "  (USED)" if abs(kk - base_k) < 1e-9 else "        ", "  ".join(line)))
    K["cases"] = base_k

    print("\n--- verification of the 2026-09-29 round at its +1 horizon (2026-10-04) ---")
    # That round: anchor 2026-09-26, anchor week 395 cases / 202 deaths,
    # g0 -0.165981 (cases) / -0.135447 (deaths), k 0.17 / 0.20, h_eff 8/7.
    prev = {"cases": dict(base=395, g0=-0.165981, k=0.17,
                          probs=dict(continued_trend=0.54, plateau=0.32,
                                     peak_decline=0.11, reacceleration=0.03)),
            "deaths": dict(base=202, g0=-0.135447, k=0.20,
                           probs=dict(continued_trend=0.54, plateau=0.26,
                                      peak_decline=0.18, reacceleration=0.02))}
    h_eff_prev = 8 / 7.0
    for m in ("cases", "deaths"):
        p = prev[m]
        obs = ANCHOR_WEEK[m]                     # 7 days ending 2026-10-02, the closest
        delta = math.log(obs / p["base"])        # complete week to that round's +1 window
        ref = p["g0"] * h_eff_prev
        band = p["k"] * math.sqrt(h_eff_prev)
        lo, hi, mid = ref - band, band, ref / 2
        realised = ("peak_decline" if delta < lo else
                    "reacceleration" if delta > hi else
                    "continued_trend" if delta < mid else "plateau")
        print("  %-6s observed week %d vs anchor week %d -> D = %+.4f ; ref %+.4f band %.4f "
              "(peak<%.4f, mid %.4f, reac>%.4f) -> %s, which that round gave %.2f "
              "(its modal call was continued_trend %.2f)"
              % (m, obs, p["base"], delta, ref, band, lo, mid, hi, realised,
                 p["probs"][realised], p["probs"]["continued_trend"]))


if __name__ == "__main__":
    main()
