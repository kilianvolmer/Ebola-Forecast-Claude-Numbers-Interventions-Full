#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-11-24 | anchor_date 2026-11-20 | anchor 11 762 confirmed cases /
5 775 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-11-24_full.csv                16 rows
  forecasts/all/turning_points/2026-11-24_full.csv         40 rows
  forecasts/all/spread/2026-11-24_full.csv                 80 rows
  forecasts/all/underreporting/2026-11-24_full.csv          6 rows
  forecasts/all/future_underreporting/2026-11-24_full.csv  18 rows

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-11-24.py` prints every in-repo number quoted there.
No scipy in this image, so the incomplete-gamma CDF in section 8 is a series expansion /
continued fraction.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-11-24.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-11-24_full.csv"

RNG = np.random.default_rng(20261124)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 11, 24)
HORIZON_DATES = [dt.date(2026, 11, 29), dt.date(2026, 12, 6),
                 dt.date(2026, 12, 13), dt.date(2026, 12, 20)]
COUNTRY = "DRC"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = v.strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}

ANCHOR_DATE = max(d for d in C if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)
assert ANCHOR_DATE == dt.date(2026, 11, 20), ANCHOR_DATE


def _interp(series):
    ks = sorted(k for k in series if series[k] is not None)

    def f(d):
        if d in series and series[d] is not None:
            return float(series[d])
        i = bisect.bisect_left(ks, d)
        if i == 0:
            return float(series[ks[0]])
        if i >= len(ks):
            return float(series[ks[-1]])
        a, b = ks[i - 1], ks[i]
        return series[a] + (d - a).days / (b - a).days * (series[b] - series[a])

    return f


Ci, Di, Ri = _interp(C), _interp(D), _interp(R)
ANCHOR_C, ANCHOR_D = int(Ci(ANCHOR_DATE)), int(Di(ANCHOR_DATE))
assert (ANCHOR_C, ANCHOR_D) == (11762, 5775)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 9, 16, 23, 30
assert DAYS_FROM_ANCHOR == [9, 16, 23, 30]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 9, 7, 7, 7
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 11, 22)
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(7 * k) for k in range(1, 5)]
assert HORIZON_WEEK_ENDING == HORIZON_DATES


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the anchor-aligned (Friday) calendar:
#   538 (10-30), 464 (11-06), 438 (11-13), 446 (11-20) cases
#   255,          244,         230,         243          deaths
# The WEEK is flat (446 vs 438, +1.8%) and the matched 6-reporting-day windows are EXACTLY flat
# (386 cases on 11-09..11-14 and 386 on 11-15..11-20).  What is new is a WITHIN-week break: the
# daily series ran 56, 72, 109, 67, 43, 39 over 11-15..11-20, i.e. a 109 batch on 17 Nov (INSP
# N°187, +51.4% on the previous day, 71 of them North Kivu) followed by two days at 43 and 39 -
# the two lowest since early September - on the LARGEST sample volumes of the record (753 samples
# on 19 Nov at 5.7% positive, 625 on 20 Nov at 6.2%, against 11.24% over the week to 14 Nov).
# North Kivu's positivity among NEW samples from living suspects fell 16.0% (15 Nov) to 2.7%
# (19 Nov) and 4% (20 Nov).  Two days is weak evidence and the 17 Nov batch could have emptied
# the pipeline, so the level blend carries the recent days at a real but minority weight.
FIT4_C, FIT5_C, MEAN4_C = 428.2, 443.4, 471.5   # 4-/5-week log-linear fit endpoints; 4-week mean
LAST2_C = 442.0                                  # mean of the last two anchor-aligned weeks
RECENT_C = 421.2    # exponentially weighted (half-life 3 d) mean of the last 10 daily increments
LAST3_C = 347.7     # last 3 daily increments (43+39+67 = 149) x 7/3
FIT4_D, FIT5_D, MEAN4_D = 235.5, 233.5, 243.0
LAST2_D, RECENT_D, LAST3_D = 236.5, 235.2, 226.3
LEVEL_W = (0.18, 0.15, 0.07, 0.17, 0.27, 0.16)   # (fit4, fit5, mean4, last2wk, recent, last3d)
# Cross-check on the resulting LEVEL_C: the MEDIAN of the last seven daily increments
# (60, 56, 72, 109, 67, 43, 39) is 60/day = 420/week, and the 20%-trimmed mean of the same seven
# (dropping 109 and 39) is 59.6/day = 417/week.  Both robust estimators land within 1% of the
# blend, which is the main reason the blend is set where it is rather than at the raw weekly 446.
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C + LEVEL_W[2] * MEAN4_C
           + LEVEL_W[3] * LAST2_C + LEVEL_W[4] * RECENT_C + LEVEL_W[5] * LAST3_C)   # 425.1
LEVEL_D = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D + LEVEL_W[2] * MEAN4_D
           + LEVEL_W[3] * LAST2_D + LEVEL_W[4] * RECENT_D + LEVEL_W[5] * LAST3_D)   # 234.8
# reported deaths per reported case at the anchor: half the level ratio, half the pooled 28-day
# ratio (972/1886 = 0.5154).  The weekly ratio has run 0.474, 0.526, 0.525, 0.545 and the 14-day
# read is 0.5351: the ratio is at a local high because the case curve has turned first and the
# death curve follows it with a short lag.
CFR_28D = 972.0 / 1886.0
RHO0 = 0.45 * (LEVEL_D / LEVEL_C) + 0.55 * CFR_28D                 # 0.5339
# the level-ratio term is down-weighted 0.50 -> 0.45 this run because it is mechanically inflated
# by the case curve turning first: LEVEL_D/LEVEL_C = 0.5565 against a 28-day 0.5154 and a
# cumulative 0.4910.  The resulting 0.534 sits between the 14-day read (0.5351) and the single
# last week (0.5448), above the 28-day read, which is where a lagged metric should sit while the
# curve it lags is falling.
RHO0_SD = 0.058        # log sd on the anchor ratio (0.056 last run; the ratio sits at a local
                       # high, so its anchor value is less certain)
L0_SD = 0.100          # log sd of the anchor level (0.062 last run; RAISED hard because the week
                       # (446) and the last two days (41/day = 287/wk) disagree by 35% and the
                       # blend has to straddle both.  The resulting total log-sd of the +1 block
                       # (~0.14) is calibrated to the EMPIRICAL week-on-week log sd of the
                       # reported case series over the last 11 weeks, 0.136 - last run's band was
                       # materially narrower than that benchmark.

# ---- 2.2  two components: Ituri and the "extension" -------------------------
# Weekly confirmed cases by component, from the INSP province splits in spread_summary.json,
# rescaled so each week sums to the national series (the weeks to 11-13 and 11-20 need almost no
# rescaling: all seven sitrep days are published, parsed totals 437 and 446 against 438 and 446):
#   Ituri     282, 239, 246, 212, 241, 198
#   Extension 219, 222, 292, 252, 198, 248
# The component read has now FLIPPED SIGN THREE WEEKS RUNNING (2026-11-10 run: Ituri -0.045 /
# extension +0.020, both wrong; 2026-11-17 run: Ituri +0.005 / extension -0.019, both wrong
# again; this week Ituri -19.5% and the extension +22.8%).  On matched 6-reporting-day windows
# the direction is the opposite of the weekly read again (Ituri 204 -> 170, North Kivu 140 ->
# 195).  The component signal is therefore treated as uninformative at a one-week horizon: the
# drifts are pinned to the national drift and only 15% of the component spread is kept.
LVL_I_RAW = (LEVEL_W[0] * 206.3 + LEVEL_W[1] * 209.1 + LEVEL_W[2] * 224.3
             + LEVEL_W[3] * 219.25 + LEVEL_W[4] * 199.7 + LEVEL_W[5] * 191.3)    # 207.00
LVL_E_RAW = (LEVEL_W[0] * 219.5 + LEVEL_W[1] * 232.1 + LEVEL_W[2] * 247.2
             + LEVEL_W[3] * 222.75 + LEVEL_W[4] * 221.5 + LEVEL_W[5] * 156.3)    # 217.25
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc
# national current drift.  Thirteen documented reads, all printed by diagnostics section 2 under
# "cases MODEL read set": the five ratio reads (7on7 +0.01810, 14on14 -0.06265, 28on28 -0.00013,
# Sunday 7on7 -0.03556, Sunday 14on14 -0.04258), the four WEEKLY log-linear fit slopes
# (-0.06203, -0.02718, -0.02523, -0.00665 over 4/5/6/8 weeks) and the four DAILY log-linear fit
# slopes (-0.02979, -0.06531, -0.02782, -0.06185 over the last 14/17/21/28 daily increments).
# The 4-on-4 and 5-on-5 reads are excluded because both windows are dominated by the 109-case
# day of 17 November, and the 10-day daily fit is excluded as numerically unstable (-0.269/wk).
# Simple mean = -0.03297/week.
# Shrunk 10% toward zero, because this epidemic has repeatedly produced apparent declines that
# reversed (the five weeks that followed a down week in the last 11 changed by -25.1%, +20.8%,
# +16.7%, -5.6%, +1.8%) and because Africa CDC stated on 15 Nov that the outbreak is "still not
# under control".
RAW_NATIONAL_READ = -0.03297
NATIONAL_SHRINK = 0.90
R0_NATIONAL = RAW_NATIONAL_READ * NATIONAL_SHRINK                   # -0.0310/week
# component reads (simple mean of six: 7on7, 2-week, 4-week span, fit4, fit5, fit8)
COMP_READ_I, COMP_READ_E = -0.06731, +0.03022
COMP_SHRINK = 0.15     # 0.50 last run; cut because the component read flipped sign a third time
_mbar = (LVL_I * COMP_READ_I + LVL_E * COMP_READ_E) / LEVEL_C
R_I_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_I - _mbar)          # -0.0385
R_E_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_E - _mbar)          # -0.0239
# by construction (LVL_I*R_I_MU + LVL_E*R_E_MU)/LEVEL_C == R0_NATIONAL exactly
R_SD = 0.050           # per-component uncertainty on the current drift (0.042 last run; raised
                       # again after the third consecutive component sign flip)
R_CLIP = 0.16          # |weekly drift| cap
# relaxation of the drift toward a long-run target over the window.  -0.035/wk, i.e. essentially
# NO assumed acceleration beyond the current rate: Ervebo delivery scaled hard in the cohort week
# (North Kivu 3 352 persons vaccinated on 14 Nov -> 3 637 (16 Nov) -> 3 901 (17 Nov) -> 4 370
# (18 Nov) -> 4 828 (19 Nov), doses received 3 600 -> 5 500; Tshopo 14 823 cumulative; Haut-Uele
# 2 653 of 3 300 pre-registered frontline providers (80.4%); Ituri 4 169 at Bunia + 549 at
# Mongbwalu), alert verification ran 100% on 15-17 Nov and Sud-Ubangi has completed 48 days with
# no new positive case.  Against that, Africa CDC's 15 Nov statement that >80% of new cases arise
# outside known contact lists, the 51% isolation rate of investigated suspects on 20 Nov, and
# Haut-Uele transmitting no alert data at all on 17, 19 and 20 Nov keep the target mild and its
# sd wide.
R_INF_MU, R_INF_SD = -0.035, 0.042
R_PHI = 0.76           # weekly AR(1) pull toward R_INF (half-life ~2.5 weeks)
RW_SD = 0.038          # weekly innovation on the drift (0.035 last run)

# ---- 2.3  changepoint mixture ----------------------------------------------
P_CP = 0.44            # chance of a regime shift somewhere in the 30-day window
CP_BRANCH_P = [0.46, 0.32, 0.22]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# control 0.42 -> 0.46 for the vaccination scale-up above and the positivity fall; extension
# escalation 0.33 -> 0.32 (North Kivu rose 140 -> 195 over matched 6-day windows and a positive
# body was snatched from the burial team at Musienene on 18 Nov, but its new-sample positivity
# collapsed to 2.7-4%); Ituri rebound 0.25 -> 0.22 because Ituri fell 204 -> 170 on the same
# matched windows with all 15 of its laboratories operational and no sample left in process on
# 20 Nov, so its lower count is not a testing artefact.

# ---- 2.4  reporting-side terms ---------------------------------------------
ASC_SIG = 0.025        # /wk, persistent ascertainment random walk, cases
ASC_D_SIG = 0.022      # /wk, deaths (post-mortem swab coverage)
RHO_DRIFT_MU = 0.000   # /wk on log rho (+0.002 last run).  Set to zero: the lag below already
RHO_DRIFT_SD = 0.013   # carries the "deaths follow a falling case curve" effect through the
                       # dynamics, and the two remaining composition forces point opposite ways
                       # - North Kivu, which carries the highest provincial case fatality
                       # (55.4-55.5% against a national 48.9%), took 50.5% of the last six days'
                       # cases and is unlikely to hold that share (pushes the ratio down), while
                       # post-mortem detection is still rising as a share of ascertainment
                       # (pushes it up).
LAG_D = 5              # days by which the REPORTED death curve follows the REPORTED case curve.
                       # 34.6% of confirmed cases are first detected at death by post-mortem swab
                       # (lag 0 by construction); the remainder are confirmed alive and die a
                       # median of roughly a week later, so the blended lag is about
                       # 0.654 x 7.5 = 4.9 days.  It is kept this short rather than set at 7+
                       # because the empirical cross-correlation of the 7-day-smoothed log daily
                       # series over the last 60 days peaks at lag 0 (+0.609) and falls away
                       # monotonically to +0.11 at lag 10.  NEW THIS RUN: it matters now because
                       # the case curve turned down inside the last three days of the series
                       # while the death curve had not yet moved (243 deaths in the week to
                       # 20 Nov against 230 the week before), so forcing deaths to fall in step
                       # with cases from the anchor would over-call the death decline.  The
                       # construction below renormalises so that lamD(0) = rho * lamC(0) on
                       # EVERY path - the lag changes the forward dynamics, not the anchor.
SIG_C, SIG_D = 0.062, 0.085    # one-off block observation noise (log sd at a 7-day block);
                               # residual sd of log weekly counts about the 8-week fit is
                               # 0.0613 / 0.0560, part of which is already in the process noise
P_DEFER, DEFER_LO, DEFER_HI = 0.14, 0.05, 0.24   # a slice of a block's reports slips forward.
                       # RAISED from 0.12/(0.05,0.22): the 109-case day of 17 Nov followed by 43
                       # and 39 is a directly observed block-to-block transfer.
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.065, 0.04, 0.16   # 0.055 last run, raised for the same reason
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.035, 0.04, 0.18   # 0.030 last run
# the horizon date is a Sunday; if no sitrep is published for it the series carries the Saturday
# value, so the block loses ~1 day of flow to the next block.  Only ONE hole sits in the 32 days
# to the anchor (2026-11-02), as last run; the repository's own feed is four days behind the
# cutoff (no 21-23 Nov sitrep is in it), which is a feed lag rather than a series hole.
P_MISS = [0.04, 0.06, 0.08, 0.10]
MISS_LO, MISS_HI = 0.7, 1.0

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N°169 (reporting day 30 Oct) published a national cumulative confirmed-death total
# of 5 372 incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314) across 97% of its health zones; Africa CDC carried it on 1 Nov.  N°170
# reverted to 5 103 and every sitrep since (N°171, 173-190) stays on the unharmonised base, as do
# UKHSA week 46 (added 19 Nov: 11 376 / 5 568 at 14 Nov) and ECDC (updated 19 Nov: 11 504 / 5 630
# at 16 Nov), both of which reproduce the in-repo series exactly.  Twenty-one reporting days of
# non-reappearance and two further external refusals cut the forward hazard to ~0.022/week
# -> P ~ 0.09 over four weeks (0.15 last run).
HARM_STEP = 314.0
P_HARM = 0.09
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.30, 0.27, 0.23, 0.20]
P_HARM_SPLIT = 0.40                       # absorbed over two consecutive blocks

# ---- 2.5  turning points ----------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/week counts as "no substantial change"
# The regime is classified against the model's CENTRAL anchor-week level and central current
# rate, not against each path's own anchor draw -- the convention introduced on 2026-11-10 and
# retained because it has twice scored correctly (the realised weeks to 14 Nov and, on the flat
# extrapolation, to 22 Nov both classified as continued_trend for both metrics).

# ---- 2.6  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda; its outbreak was declared over 27 Aug 2026
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior on the all-neighbour weekly
                                                   # hazard of >=1 confirmed case
PRESENCE_RATE = 0.140               # documented infectious presences in a land neighbour per
                                    # week: 2 in the 11 weeks to 2026-11-20 (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct) =
                                    # 0.182/wk, trimmed harder than last run (0.175) because
                                    # Uganda's 1 Nov measures have been in force three weeks,
                                    # Kenya has had no patient under treatment and no contact
                                    # under follow-up since 11 Nov (42-day countdown from
                                    # 12 Nov) and all 62 Nigerian contacts closed on 13 Nov.
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.64                # weight on the zero-count posterior (0.62 last run; one more
                                    # week of zero in all nine neighbours)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province
PROV_FLOW = {                       # 4-week mean weekly confirmed cases + undetected floor
    "Ituri":     224.3 + UNDETECTED_FLOOR,
    "NorthKivu": 210.1 + UNDETECTED_FLOOR,
    "HautUele":   28.9 + UNDETECTED_FLOOR,
    "Tshopo":      7.6 + UNDETECTED_FLOOR,
    "BasUele":     0.0 + UNDETECTED_FLOOR,
    "Ubangis":     0.5 + UNDETECTED_FLOOR,
    "SouthKivu":   0.0 + 1.5,       # provincial episode closed 2026-05-29 -> half floor
}
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local)
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, 54% of them through
    # Mutwanga/Mpondwe and Kamango/Busunga (North Kivu) and 593/day through Mahagi/Goli.  The
    # multiplier stays at 0.80 and q_local at 0.36 for Uganda's 1 Nov measures; the Butuhe point
    # of control (North Kivu) has now been closed since 26 Sep, so one axis passes without any
    # health control, which is why the multiplier is not cut further.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: raised 0.88 -> 0.90.  Haut-Uele transmitted NO alert data on 17, 19 and 20 Nov
    # (all its alert indicators carried as zero), only three of its 13 laboratories are functional
    # (23.1%) and only 10 of its 14 points of control reported, so the province that fronts South
    # Sudan is the one whose activity is most understated by construction.
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.90, 0.52),
    # CAR: cut back 1.05 -> 1.00.  Nord-Ubangi's own laboratory has now effectively started
    # analyses (15 Nov) and analysed 17 samples on 20 Nov, and Sud-Ubangi has completed 48 days
    # without a new positive case, so last run's "understated by construction" uplift lapses.
    "Central African Republic": ({"Ubangis": .85, "BasUele": .60, "HautUele": .10, "Tshopo": .03}, 1.00, 0.52),
    "Rwanda":                   ({"NorthKivu": .10, "Ituri": .03, "SouthKivu": .25}, 0.75, 0.24),
    "Burundi":                  ({"SouthKivu": .35, "NorthKivu": .05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis": .45, "Tshopo": .10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu": .02, "SouthKivu": .05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu": .010}, 0.55, 0.33),
    "Angola":                   ({"Ituri": .002, "NorthKivu": .002}, 0.55, 0.33),
}

# ---- 2.7  underreporting ----------------------------------------------------
# observed confirmed CFR on an "ever reported" basis.  Reads: published cumulative
# 5 775/11 762 = 0.4910; including the pending Ituri harmonisation 6 089/11 762 = 0.5177;
# 28-day 972/1 886 = 0.5154; 28-day with a 3-day case lag 0.5136; 14-day 473/884 = 0.5351;
# last 7 days 243/446 = 0.5448; 2 747 confirmed cases have no recorded outcome and 2 036
# suspected cases are in isolation at the anchor, so more deaths are pending.
CFR_OBS, CFR_OBS_CV = 0.527, 0.030
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]
RHO_D_MED, RHO_D_SIG = 0.640, 0.460         # logit-normal; CUT from 0.655 because post-mortem
                                            # swabbing fell away sharply at the end of the week
                                            # (Ituri swabbed 85 bodies on 16 Nov but only 11 on
                                            # 18 Nov, 10 on 19 Nov and 8 on 20 Nov; North Kivu
                                            # completed 72 burials from 84 death alerts on 18 Nov
                                            # with 5 bodies swabbed) while the community share of
                                            # confirmed deaths ROSE 0.596 -> 0.646, i.e. more of
                                            # the deaths that ARE counted are found only at
                                            # death, on a swabbing system that is losing capacity
RHO_C_EXTRA = 0.10                          # extra log-sd on rho_C from the direct case-side
                                            # signals (alert cascade, access, external anchors)

# ---- 2.8  late reporting ----------------------------------------------------
PM_SHARE_C = 133.7 / 386.0      # 0.3464 of the case cohort is first detected at death by
                                # post-mortem swab (135 community deaths of the 209 split over
                                # the six reporting days 15-20 Nov, scaled to the period's 207
                                # confirmed deaths = 133.7, against 386 confirmed cases)
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 135.0 / 209.0    # 0.6459 of confirmed deaths are community deaths (0.5959 last
                                # week), consistent with Africa CDC's 15 Nov statement that over
                                # 65% of deaths occur in the community
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.095, 0.110   # RAISED from 0.085/0.100.  Inside the cohort week
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # (16-22 Nov) Haut-Uele transmitted no alert data
                                              # at all on 17, 19 and 20 Nov and only 3 of its 13
                                              # laboratories are functional; Tshopo notified 0
                                              # cases on four of six days and reported a
                                              # pre-stockout of cryotubes on 19 Nov; Sud-Ubangi's
                                              # contact data were unavailable on 20 Nov; the Buta
                                              # laboratory (Bas-Uele) is overheating, declared 7
                                              # of 19 samples non-conforming on 20 Nov and had 26
                                              # awaiting processing on 19 Nov; Nord-Ubangi states
                                              # an absolute necessity for a second platform.
                                              # Against that, alert verification ran 100% on
                                              # 15-17 Nov and all 15 Ituri laboratories were
                                              # operational with no sample in process on 20 Nov.
SCEN_SIG_C, SCEN_SIG_D = 0.34, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.24, 0.25, 0.90   # dragged-backlog scenario (0.22 last run), for the
                                              # Bas-Uele / Nord-Ubangi backlogs above

# ============================================================================
# 3.  LATENT DAILY PATHS
# ============================================================================
D0, D1 = -20, DAYS_FROM_ANCHOR[-1]
DAYS = np.arange(D0, D1 + 1)
idx = {int(d): i for i, d in enumerate(DAYS)}


def _norm(sd, size):
    return RNG.normal(0.0, sd, size)


I0 = LVL_I / 7.0 * np.exp(_norm(L0_SD, N))
E0 = LVL_E / 7.0 * np.exp(_norm(L0_SD, N))

rI = np.clip(R_I_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rE = np.clip(R_E_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rinf = R_INF_MU + _norm(R_INF_SD, N)

cp_on = RNG.random(N) < P_CP
cp_branch = RNG.choice(3, N, p=CP_BRANCH_P)
cp_week = RNG.uniform(0.0, D1 / 7.0, N)      # when in the window the shift bites (weeks)
dI = np.where(cp_on, np.array(CP_DI)[cp_branch], 0.0)
dE = np.where(cp_on, np.array(CP_DE)[cp_branch], 0.0)

NW = 5
eps = _norm(RW_SD, (NW, N))                  # weekly drift innovations, shared by the components

TW = (DAYS - 0.5) / 7.0                      # mid-day time in weeks since the anchor


def drift_path(r0, dcp):
    """cumulative log growth from the anchor to each day, for an AR(1) drift relaxing toward
    rinf, with the changepoint step added from cp_week onward."""
    out = np.zeros((DAYS.size, N))
    cum = np.zeros(N)
    prev_t = 0.0
    r_cur = r0.copy()
    for i, t in enumerate(TW):
        if t <= 0:
            out[i] = r0 * t
            continue
        dtw = t - prev_t
        decay = R_PHI ** dtw
        wk_i = min(int(t), NW - 1)
        r_new = rinf + (r_cur - rinf) * decay + eps[wk_i] * math.sqrt(dtw)
        r_eff = 0.5 * (r_cur + r_new) + np.where(t >= cp_week, dcp, 0.0)
        cum = cum + np.clip(r_eff, -R_CLIP, R_CLIP) * dtw
        out[i] = cum
        r_cur = r_new
        prev_t = t
    return out


GI = drift_path(rI, dI)
GE = drift_path(rE, dE)

zc = _norm(1.0, (NW, N))
zd = _norm(1.0, (NW, N))


def asc_path(z, sig):
    out = np.zeros((DAYS.size, N))
    for i, t in enumerate(TW):
        tt = max(t, 0.0)
        k = int(tt)
        acc = z[:k].sum(axis=0) if k else 0.0
        frac = tt - k
        acc = acc + (z[k] * math.sqrt(frac) if k < NW and frac > 0 else 0.0)
        out[i] = sig * acc
    return out


AC = asc_path(zc, ASC_SIG)
AD = asc_path(zd, ASC_D_SIG)

lamI = I0[None, :] * np.exp(GI + AC)
lamE = E0[None, :] * np.exp(GE + AC)
lamC = lamI + lamE

rho = RHO0 * np.exp(_norm(RHO0_SD, N))
rho_dr = RHO_DRIFT_MU + _norm(RHO_DRIFT_SD, N)
# deaths follow the LAGGED case intensity, renormalised so lamD(0) = rho * lamC(0) on every path
lamC_lag = np.empty_like(lamC)
lamC_lag[LAG_D:] = lamC[:-LAG_D]
lamC_lag[:LAG_D] = lamC[0][None, :]          # only used for days < D0+LAG_D, outside every block
lamD = (lamC_lag * (lamC[idx[0]] / lamC_lag[idx[0]])[None, :] * rho[None, :]
        * np.exp(np.maximum(TW, 0.0)[:, None] * rho_dr[None, :] + AD - AC))
assert np.allclose(lamD[idx[0]], lamC[idx[0]] * rho, rtol=1e-10)

BLOCK_DAYS, s = [], 1
for L in BLOCK_LEN:
    BLOCK_DAYS.append(list(range(s, s + L)))
    s += L
latC = np.stack([lamC[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
latD = np.stack([lamD[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
# the anchor block has the SAME length as block 0, so the deferral carry-in is unbiased
ANCHOR_BLK = list(range(-(BLOCK_LEN[0] - 1), 1))
anchor_blkC = lamC[[idx[d] for d in ANCHOR_BLK]].sum(0)
anchor_blkD = lamD[[idx[d] for d in ANCHOR_BLK]].sum(0)


def observe(lat, anchor_blk, sig, p_dump, dump_lo, dump_hi, harm=None):
    """Turn latent block flows into REPORTED block totals: one-off block noise, a missing-Sunday
    carry-forward, a deferral transfer, a generic backlog dump, and (deaths only) the Ituri
    harmonisation step."""
    obs = np.empty_like(lat)
    for k in range(4):
        obs[k] = lat[k] * np.exp(_norm(sig * math.sqrt(7.0 / BLOCK_LEN[k]), N))
    for k in range(4):
        on = RNG.random(N) < P_MISS[k]
        lost = np.where(on, RNG.uniform(MISS_LO, MISS_HI, N) * obs[k] / BLOCK_LEN[k], 0.0)
        obs[k] = obs[k] - lost
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + lost
    for k in range(-1, 4):
        on = RNG.random(N) < P_DEFER
        fr = np.where(on, RNG.uniform(DEFER_LO, DEFER_HI, N), 0.0)
        src = anchor_blk if k == -1 else obs[k]
        moved = fr * src
        if k >= 0:
            obs[k] = obs[k] - moved
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + moved
    on = RNG.random(N) < p_dump
    blk = RNG.integers(0, 4, N)
    frac = RNG.uniform(dump_lo, dump_hi, N)
    for k in range(4):
        obs[k] = obs[k] + np.where(on & (blk == k), frac * obs[k], 0.0)
    if harm is not None:
        hon, hblk, hsize, hsplit = harm
        first = np.where(hsplit, 0.60, 1.00) * hsize
        second = np.where(hsplit, 0.40, 0.00) * hsize
        for k in range(4):
            obs[k] = obs[k] + np.where(hon & (hblk == k), first, 0.0)
            if k >= 1:
                obs[k] = obs[k] + np.where(hon & (hblk == k - 1), second, 0.0)
    return np.maximum(obs, 0.0)


harm_on = RNG.random(N) < P_HARM
harm_blk = RNG.choice(4, N, p=HARM_BLOCK_P)
harm_size = HARM_STEP * RNG.uniform(HARM_FRAC_LO, HARM_FRAC_HI, N)
harm_split = harm_on & (RNG.random(N) < P_HARM_SPLIT)

newC = observe(latC, anchor_blkC, SIG_C, P_DUMP_C, DUMP_LO_C, DUMP_HI_C)
newD = observe(latD, anchor_blkD, SIG_D, P_DUMP_D, DUMP_LO_D, DUMP_HI_D,
               harm=(harm_on, harm_blk, harm_size, harm_split))
cumC = ANCHOR_C + np.cumsum(newC, axis=0)
cumD = ANCHOR_D + np.cumsum(newD, axis=0)


def q(a):
    return np.percentile(a, QLEVELS)


# ============================================================================
# 4.  NUMBERS
# ============================================================================
(OUT / "numbers").mkdir(parents=True, exist_ok=True)
num_rows = []
for k in range(4):
    for metric, nw, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn = np.round(q(nw)).astype(int)
        qc = np.round(q(cm)).astype(int)
        base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                DAYS_FROM_ANCHOR[k], COUNTRY, metric]
        num_rows.append(base + ["new", f"+{k+1}", HORIZON_DATES[k].isoformat()] + list(qn))
        num_rows.append(base + ["cumulative", f"+{k+1}", HORIZON_DATES[k].isoformat()] + list(qc))
num_rows.sort(key=lambda r: (r[2], {"cases": 0, "deaths": 1}[r[4]],
                             {"new": 0, "cumulative": 1}[r[5]]))
with open(OUT / "numbers" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
                "horizon_date," + ",".join(QCOLS)).split(","))
    w.writerows(num_rows)
for metric, nw, cm, anc in (("cases", newC[0], cumC[0], ANCHOR_C),
                            ("deaths", newD[0], cumD[0], ANCHOR_D)):
    assert np.all(np.round(q(cm)).astype(int) == anc + np.round(q(nw)).astype(int)), metric

# ============================================================================
# 5.  TURNING POINTS  (from the same paths)
# ============================================================================
def flow7(lam, end_day):
    return 7.0 * lam[idx[end_day]]


REF_C, REF_D = LEVEL_C, LEVEL_D
C_REF_CASES = R0_NATIONAL
C_REF_DEATHS = R0_NATIONAL + RHO_DRIFT_MU
EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
REP_WK_C = np.stack([newC[k] * 7.0 / BLOCK_LEN[k] for k in range(4)])
REP_WK_D = np.stack([newD[k] * 7.0 / BLOCK_LEN[k] for k in range(4)])
tp_rows, tp_table, tp_latent = [], {}, {}
for metric, lam, rep, ref, Cref in (("cases", lamC, REP_WK_C, REF_C, C_REF_CASES),
                                    ("deaths", lamD, REP_WK_D, REF_D, C_REF_DEATHS)):
    for k in range(4):
        dk = DAYS_FROM_ANCHOR[k]
        lgl = np.log(flow7(lam, dk) / ref) / (dk / 7.0)
        cl = np.abs(lgl - Cref) <= TP_DELTA
        pl = (~cl) & (np.abs(lgl) <= TP_DELTA)
        tp_latent[(metric, k)] = (float(cl.mean()), float(pl.mean()),
                                  float(((~cl) & (~pl) & (lgl < Cref)).mean()),
                                  float(((~cl) & (~pl) & (lgl >= Cref)).mean()))
        lg = np.log(np.maximum(rep[k], 1e-6) / ref) / (dk / 7.0)
        cont = np.abs(lg - Cref) <= TP_DELTA
        plat = (~cont) & (np.abs(lg) <= TP_DELTA)
        peak = (~cont) & (~plat) & (lg < Cref)
        reac = (~cont) & (~plat) & (lg >= Cref)
        p = {"continued_trend": float(cont.mean()), "plateau": float(plat.mean()),
             "peak_decline": float(peak.mean()), "reacceleration": float(reac.mean())}
        p["any_substantial_change"] = p["plateau"] + p["peak_decline"] + p["reacceleration"]
        r = {e: round(p[e], 2) for e in EVENTS}
        r["any_substantial_change"] = round(r["plateau"] + r["peak_decline"]
                                            + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
        tp_table[(metric, k)] = (p, r, float(np.median(lg)))
        for e in EVENTS:
            tp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), dk, COUNTRY,
                            metric, e, f"+{k+1}", HORIZON_DATES[k].isoformat(), f"{r[e]:.2f}"])
(OUT / "turning_points").mkdir(parents=True, exist_ok=True)
with open(OUT / "turning_points" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
                "horizon_date,probability").split(","))
    w.writerows(tp_rows)

# ============================================================================
# 6.  SPILLOVER
# ============================================================================
zero_start = LAST_NEIGHBOUR_CASE + dt.timedelta(days=1)
expo, d = 0.0, ANCHOR_DATE
while d - dt.timedelta(days=7) >= zero_start - dt.timedelta(days=1):
    expo += wk(Ci, d) / wk(Ci, ANCHOR_DATE)
    d -= dt.timedelta(days=7)
tail = (d - zero_start).days + 1
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, ANCHOR_DATE))
EXPO_WEEKS = expo

mu = math.log(PRIOR_MED)
sig = (math.log(PRIOR_HI) - math.log(PRIOR_LO)) / (2 * 1.6449)
gl = RNG.lognormal(mu, sig, 2_000_000)
wgt = np.exp(-EXPO_WEEKS * gl)
LAM_A = float((gl * wgt).sum() / wgt.sum())          # zero-count posterior mean weekly hazard
LAM_B = PRESENCE_RATE * P_PRESENCE_TO_CONFIRMED * OTHER_NEIGHBOUR_UPLIFT
LAM_ANY_TARGET = W_ZERO_RECORD * LAM_A + (1 - W_ZERO_RECORD) * LAM_B

E_i, S_i, Q_i = {}, {}, {}
for nb, (wts, m, qloc) in CORRIDOR.items():
    e = sum(wts.get(p, 0.0) * PROV_FLOW[p] for p in PROV_FLOW) * m
    E_i[nb] = e
    S_i[nb] = (wts.get("Ituri", 0.0) * PROV_FLOW["Ituri"] * m / e) if e > 0 else 0.0
    Q_i[nb] = qloc
share = {nb: E_i[nb] ** EXPO_POW for nb in E_i}
tot_share = sum(share.values())
LAM_I = {nb: LAM_ANY_TARGET * share[nb] / tot_share for nb in share}

M = np.exp(_norm(FRAILTY_SD, N) - 0.5 * FRAILTY_SD ** 2)
fdays = np.arange(1, D1 + 1)
lamI0, lamE0 = lamI[idx[0]], lamE[idx[0]]
H, HL = {}, {}
for nb in CORRIDOR:
    sI = S_i[nb]
    tr = np.empty((fdays.size, N))
    for i, dd in enumerate(fdays):
        tr[i] = (sI * lamI[idx[dd]] / lamI0 + (1 - sI) * lamE[idx[dd]] / lamE0) ** TRAJ_POW
    idio = np.exp(_norm(IDIO_SD, N) - 0.5 * IDIO_SD ** 2)
    haz = (LAM_I[nb] / 7.0 * M * idio)[None, :] * tr
    cum = np.cumsum(haz, axis=0)
    H[nb] = cum
    lag = np.zeros_like(cum)
    lag[LOCAL_LAG_D:] = cum[:-LOCAL_LAG_D]
    HL[nb] = lag * Q_i[nb]
    assert np.all(HL[nb] <= cum + 1e-12)

sp_rows, p_imp, p_loc = [], {}, {}
for k, dk in enumerate(DAYS_FROM_ANCHOR):
    i = dk - 1
    tot_i = np.zeros(N)
    tot_l = np.zeros(N)
    for nb in CORRIDOR:
        p_imp[(nb, k)] = float((1 - np.exp(-H[nb][i])).mean())
        p_loc[(nb, k)] = float((1 - np.exp(-HL[nb][i])).mean())
        tot_i += H[nb][i]
        tot_l += HL[nb][i]
    p_imp[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_i)).mean())
    p_loc[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_l)).mean())
for nb in list(CORRIDOR) + ["ANY_NEIGHBOUR"]:
    for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(1, 4):
            dct[(nb, k)] = max(dct[(nb, k)], dct[(nb, k - 1)])
    for k in range(4):
        p_loc[(nb, k)] = min(p_loc[(nb, k)], p_imp[(nb, k)])
(OUT / "spread").mkdir(parents=True, exist_ok=True)
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(4):
            sp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            DAYS_FROM_ANCHOR[k], COUNTRY, nb, ev, f"+{k+1}",
                            HORIZON_DATES[k].isoformat(), f"{dct[(nb, k)]:.3f}"])
with open(OUT / "spread" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
                "event,horizon,horizon_date,probability").split(","))
    w.writerows(sp_rows)

# ============================================================================
# 7.  UNDERREPORTING  (present-state nowcast, no horizons)
# ============================================================================
def logitn(med, s, n):
    z = math.log(med / (1 - med)) + RNG.normal(0.0, s, n)
    return 1.0 / (1.0 + np.exp(-z))


cfr_true = logitn(CFR_TRUE_MED, CFR_TRUE_SIG, N_UR)
rho_D = logitn(RHO_D_MED, RHO_D_SIG, N_UR)
cfr_obs = CFR_OBS * np.exp(RNG.normal(0.0, CFR_OBS_CV, N_UR) - 0.5 * CFR_OBS_CV ** 2)
rho_C = np.clip(rho_D * cfr_true / cfr_obs
                * np.exp(RNG.normal(0.0, RHO_C_EXTRA, N_UR) - 0.5 * RHO_C_EXTRA ** 2),
                0.02, 1.0)
(OUT / "underreporting").mkdir(parents=True, exist_ok=True)
ur_rows = []
for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
    qr = np.percentile(rr, QLEVELS)
    qw = np.round(qr, 3)
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), COUNTRY, metric]
    ur_rows.append(base + ["reporting_rate"] + [f"{v:.3f}" for v in qw])
    ur_rows.append(base + ["underreporting_rate"] + [f"{1 - v:.3f}" for v in qw[::-1]])
    ur_rows.append(base + ["underreporting_factor"] + [f"{1 / v:.2f}" for v in qw[::-1]])
with open(OUT / "underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(","))
    w.writerows(ur_rows)
RHO_C_MED = float(np.percentile(rho_C, 50))
RHO_D_MED_SIM = float(np.percentile(rho_D, 50))

# ============================================================================
# 8.  LATE REPORTING  (recent-week backfill; cohort 2026-11-16 .. 2026-11-22)
# ============================================================================
def gamma_cdf(x, mean_, sd_):
    """regularised lower incomplete gamma P(k, x/theta) by series / continued fraction."""
    k = (mean_ / sd_) ** 2
    th = sd_ ** 2 / mean_
    x = np.maximum(np.asarray(x, dtype=float), 0.0) / th
    out = np.zeros_like(x)
    lg = math.lgamma(k)
    small = x < k + 1.0
    xs = x[small]
    if xs.size:
        ap = np.full(xs.shape, k)
        dl = np.full(xs.shape, 1.0 / k)
        s = dl.copy()
        for _ in range(400):
            ap = ap + 1.0
            dl = dl * xs / ap
            s = s + dl
            if np.all(np.abs(dl) < np.abs(s) * 1e-14):
                break
        out[small] = s * np.exp(-xs + k * np.log(np.maximum(xs, 1e-300)) - lg)
    xl = x[~small]
    if xl.size:
        tiny = 1e-300
        b = xl + 1.0 - k
        c = np.full(xl.shape, 1.0 / tiny)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 400):
            an = -i * (i - k)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < tiny, tiny, d)
            c = b + an / c
            c = np.where(np.abs(c) < tiny, tiny, c)
            d = 1.0 / d
            dl = d * c
            h = h * dl
            if np.all(np.abs(dl - 1.0) < 1e-14):
                break
        out[~small] = 1.0 - np.exp(-xl + k * np.log(xl) - lg) * h
    return np.clip(out, 0.0, 1.0)


def cohort_fracs(n, pm_share, m1, s1, m2, s2, admin_share, scen_sig):
    """Share of the cohort reported by day index T, for n scenarios.
    A cohort member with onset/death on cohort day j (0 = 2026-11-16 ... 6 = 2026-11-22) has
    6 - j days of reporting time before current_week_ending; the primary event is taken at the
    middle of its day (Park et al. 2024: naive CDF differencing with an exactly known primary
    event is biased downward, so the half-day censoring offset is carried)."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)

    def Rfun(T):
        acc = np.zeros(n)
        for j in range(7):
            t = T - j + 0.5
            f = (pm_share * gamma_cdf(t / scale, m1, s1)
                 + (1 - pm_share) * gamma_cdf(t / scale, m2, s2))
            f = (1 - admin_share) * f + admin_share * gamma_cdf(t / scale, ADMIN_MEAN, ADMIN_SD)
            acc += f
        return acc / 7.0

    R6 = Rfun(6.0)
    unrep = 1.0 - R6
    Rk = [Rfun(6.0 + 7.0 * k) for k in range(1, 5)]
    late = [Rk[0] - R6] + [Rk[k] - Rk[k - 1] for k in range(1, 4)]
    still = [1.0 - r for r in Rk]
    assert np.allclose(unrep, sum(late) + still[3], atol=1e-10)
    for k in range(4):
        assert np.allclose(still[k], unrep - sum(late[:k + 1]), atol=1e-10)
    return unrep, late, still


unrepC, lateC, stillC = cohort_fracs(N_LR, PM_SHARE_C, CASE_PM_MEAN, CASE_PM_SD,
                                     CASE_FAST_MEAN, CASE_FAST_SD, ADMIN_SHARE_C, SCEN_SIG_C)
unrepD, lateD, stillD = cohort_fracs(N_LR, COMM_SHARE_D, DEATH_COMM_MEAN, DEATH_COMM_SD,
                                     DEATH_TC_MEAN, DEATH_TC_SD, ADMIN_SHARE_D, SCEN_SIG_D)
(OUT / "future_underreporting").mkdir(parents=True, exist_ok=True)
lr_rows = []
for metric, unrep, late, still in (("cases", unrepC, lateC, stillC),
                                   ("deaths", unrepD, lateD, stillD)):
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
            CURRENT_WEEK_ENDING.isoformat(), COUNTRY, metric]
    lr_rows.append(base + ["unreported_this_week", "0", CURRENT_WEEK_ENDING.isoformat()]
                   + [f"{v:.3f}" for v in np.percentile(unrep, QLEVELS)])
    for k in range(4):
        lr_rows.append(base + ["late_report_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in np.percentile(late[k], QLEVELS)])
    for k in range(4):
        lr_rows.append(base + ["still_unreported_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in np.percentile(still[k], QLEVELS)])
with open(OUT / "future_underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
                "horizon_week_ending," + ",".join(QCOLS)).split(","))
    w.writerows(lr_rows)

# ============================================================================
# 9.  CONSOLE SUMMARY  (every number quoted in the reasoning file)
# ============================================================================
GI_SHAPE, GI_SCALE = (15.3 / 9.3) ** 2, 9.3 ** 2 / 15.3


def rt(r_week):
    return (1.0 + (r_week / 7.0) * GI_SCALE) ** GI_SHAPE


print("=" * 78)
print("FRAME")
print("=" * 78)
print(f"forecast_date {FORECAST_DATE} | anchor {ANCHOR_DATE} = {ANCHOR_C} cases / {ANCHOR_D} deaths")
print(f"horizons {[h.isoformat() for h in HORIZON_DATES]}  days_from_anchor {DAYS_FROM_ANCHOR}")
print(f"block lengths {BLOCK_LEN}  current_week_ending {CURRENT_WEEK_ENDING}")
print()
print(f"LEVEL_C {LEVEL_C:.2f}/wk ({LEVEL_C/7:.2f}/day)   LEVEL_D {LEVEL_D:.2f}/wk   RHO0 {RHO0:.4f}")
print(f"LVL_I {LVL_I:.2f}  LVL_E {LVL_E:.2f}  R_I_MU {R_I_MU:+.4f}  R_E_MU {R_E_MU:+.4f}"
      f"  (exposure-weighted mean {(LVL_I*R_I_MU+LVL_E*R_E_MU)/LEVEL_C:+.5f})")
print(f"R0_NATIONAL {R0_NATIONAL:+.5f}/wk  -> Rt proxy {rt(R0_NATIONAL):.4f}"
      f"   (Gamma GI mean 15.3 d, sd 9.3 d; shape {GI_SHAPE:.3f} scale {GI_SCALE:.4f} d)")
print(f"R_INF_MU {R_INF_MU:+.3f} -> Rt proxy {rt(R_INF_MU):.4f}")
print(f"halving time at R0_NATIONAL: {math.log(2)/abs(R0_NATIONAL):.1f} weeks")
print()
print("=" * 78)
print("NUMBERS (medians and 90% intervals)")
print("=" * 78)
for k in range(4):
    for metric, nw, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn, qc = q(nw), q(cm)
        print(f"  +{k+1} {HORIZON_DATES[k]} {metric:6s} new {qn[9]:8.1f} "
              f"[{qn[0]:7.1f},{qn[-1]:8.1f}]  width {100*(qn[-1]-qn[0])/qn[9]:5.1f}% of median"
              f" | cum {qc[9]:9.1f} [{qc[0]:9.1f},{qc[-1]:9.1f}]")
print("  implied reported deaths/cases on the medians: "
      + ", ".join(f"{q(newD[k])[9]/q(newC[k])[9]:.3f}" for k in range(4)))
print("  weekly-equivalent median flow per block: "
      + ", ".join(f"{q(newC[k])[9]*7/BLOCK_LEN[k]:.1f}" for k in range(4))
      + " cases | "
      + ", ".join(f"{q(newD[k])[9]*7/BLOCK_LEN[k]:.1f}" for k in range(4)) + " deaths")
print(f"  P(harmonisation step inside the window) = {P_HARM}; realised in paths {harm_on.mean():.3f}")
for k in range(4):
    nh = newD[k][~harm_on]
    print(f"    deaths +{k+1} excluding harmonisation paths: median {np.percentile(nh,50):.0f} "
          f"90% [{np.percentile(nh,5):.0f}, {np.percentile(nh,95):.0f}]")
q1 = q(newC[0])


def pctl(x, qs):
    if x <= qs[0]:
        return 5.0 * x / qs[0]
    if x >= qs[-1]:
        return 95.0
    for i in range(len(qs) - 1):
        if qs[i] <= x <= qs[i + 1]:
            return QLEVELS[i] + (x - qs[i]) / (qs[i + 1] - qs[i]) * (QLEVELS[i + 1] - QLEVELS[i])


B = BLOCK_LEN[0]
for nm, val in (("flat at the last observed week (446/wk)", 446 * B / 7),
                ("flat at the last 6 reporting days (386/6 per day)", 386 / 6 * B),
                ("flat at the last 3 days (149/3 per day)", 149 / 3 * B),
                ("flat at the last 2 days (82/2 per day)", 82 / 2 * B),
                ("the central path (LEVEL_C, R0_NATIONAL)",
                 LEVEL_C * B / 7 * math.exp(R0_NATIONAL * (B + 1) / 2 / 7)),
                ("the 4-week fitted slope -6.2%/wk continuing from 446",
                 446 * B / 7 * math.exp(-0.06203 * (B + 1) / 2 / 7))):
    print(f"    scenario '{nm}': {B}-day block {val:.1f} -> percentile "
          f"{pctl(val, q1):.1f} of the +1 case distribution")
print()
print("=" * 78)
print("TURNING POINTS")
print("=" * 78)
print(f"  reference level cases {REF_C:.1f}/wk, deaths {REF_D:.1f}/wk; "
      f"C_cases {C_REF_CASES:+.5f}, C_deaths {C_REF_DEATHS:+.5f}; band +/-{TP_DELTA}")
print(f"  continued_trend set is lg in [{C_REF_CASES-TP_DELTA:+.4f}, {C_REF_CASES+TP_DELTA:+.4f}] "
      f"(cases); plateau is the sliver ({C_REF_CASES+TP_DELTA:+.4f}, {TP_DELTA:+.4f}], width "
      f"{TP_DELTA-(C_REF_CASES+TP_DELTA):.4f}")
print(f"  at +1 the continued_trend band allows the weekly flow "
      f"[{REF_C*math.exp((C_REF_CASES-TP_DELTA)*DAYS_FROM_ANCHOR[0]/7):.0f}, "
      f"{REF_C*math.exp((C_REF_CASES+TP_DELTA)*DAYS_FROM_ANCHOR[0]/7):.0f}] cases; at +4 "
      f"[{REF_C*math.exp((C_REF_CASES-TP_DELTA)*DAYS_FROM_ANCHOR[3]/7):.0f}, "
      f"{REF_C*math.exp((C_REF_CASES+TP_DELTA)*DAYS_FROM_ANCHOR[3]/7):.0f}]")
for metric in ("cases", "deaths"):
    for k in range(4):
        p, r, med_lg = tp_table[(metric, k)]
        lt = tp_latent[(metric, k)]
        print(f"  {metric:6s} +{k+1}  median lg {med_lg:+.4f}/wk | raw "
              + " ".join(f"{e[:4]}={p[e]:.3f}" for e in EVENTS)
              + " | written " + " ".join(f"{e[:4]}={r[e]:.2f}" for e in EVENTS))
        print(f"            latent-only sensitivity: cont={lt[0]:.3f} plat={lt[1]:.3f} "
              f"peak={lt[2]:.3f} reac={lt[3]:.3f}")
for k in range(4):
    lg = np.log(np.maximum(REP_WK_D[k][~harm_on], 1e-6) / REF_D) / (DAYS_FROM_ANCHOR[k] / 7.0)
    cont = np.abs(lg - C_REF_DEATHS) <= TP_DELTA
    plat = (~cont) & (np.abs(lg) <= TP_DELTA)
    peak = (~cont) & (~plat) & (lg < C_REF_DEATHS)
    reac = (~cont) & (~plat) & (lg >= C_REF_DEATHS)
    print(f"  deaths +{k+1} EXCLUDING harmonisation paths: cont={cont.mean():.3f} "
          f"plat={plat.mean():.3f} peak={peak.mean():.3f} reac={reac.mean():.3f}")
print()
print("=" * 78)
print("SPILLOVER")
print("=" * 78)
print(f"  exposure-weighted zero-record weeks {EXPO_WEEKS:.2f}; LAM_A {LAM_A:.4f}/wk, "
      f"LAM_B {LAM_B:.4f}/wk -> LAM_ANY_TARGET {LAM_ANY_TARGET:.4f}/wk")
for nb in NEIGHBOURS:
    print(f"  {nb:26s} lambda {LAM_I[nb]:.5f}/wk  Ituri share {S_i[nb]:.3f}  q_local {Q_i[nb]:.2f}"
          f"  imp {[round(p_imp[(nb,k)],3) for k in range(4)]}  loc +4 {p_loc[(nb,3)]:.3f}")
print(f"  ANY_NEIGHBOUR imported {[round(p_imp[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
print(f"  ANY_NEIGHBOUR local    {[round(p_loc[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
for k in range(4):
    mx = max(p_imp[(nb, k)] for nb in NEIGHBOURS)
    sm = sum(p_imp[(nb, k)] for nb in NEIGHBOURS)
    print(f"    +{k+1} bounds imported: max {mx:.3f} <= ANY {p_imp[('ANY_NEIGHBOUR',k)]:.3f} "
          f"<= sum {min(1.0, sm):.3f}")
print()
print("=" * 78)
print("UNDERREPORTING")
print("=" * 78)
print(f"  rho_C median {RHO_C_MED:.3f}  90% [{np.percentile(rho_C,5):.3f}, "
      f"{np.percentile(rho_C,95):.3f}]  factor {1/RHO_C_MED:.2f}")
print(f"  rho_D median {RHO_D_MED_SIM:.3f}  90% [{np.percentile(rho_D,5):.3f}, "
      f"{np.percentile(rho_D,95):.3f}]  factor {1/RHO_D_MED_SIM:.2f}")
print(f"  implied CFR_true = CFR_obs * rho_C / rho_D at the medians: "
      f"{CFR_OBS * RHO_C_MED / RHO_D_MED_SIM:.4f}  (prior median {CFR_TRUE_MED})")
print(f"  implied true cumulative cases {ANCHOR_C/RHO_C_MED:,.0f}  deaths {ANCHOR_D/RHO_D_MED_SIM:,.0f}")
print()
print("=" * 78)
print(f"LATE REPORTING  (cohort {CURRENT_WEEK_ENDING - dt.timedelta(6)} .. {CURRENT_WEEK_ENDING})")
print("=" * 78)
for metric, unrep, late, still, rr in (("cases", unrepC, lateC, stillC, RHO_C_MED),
                                       ("deaths", unrepD, lateD, stillD, RHO_D_MED_SIM)):
    m = lambda a: float(np.percentile(a, 50))
    print(f"  {metric:6s} unreported_this_week {m(unrep):.3f} | late "
          + " ".join(f"{m(l):.3f}" for l in late)
          + " | still " + " ".join(f"{m(s):.3f}" for s in still))
    print(f"         median identity check: "
          f"{m(late[0])+m(late[1])+m(late[2])+m(late[3])+m(still[3]):.3f}"
          f" vs unreported {m(unrep):.3f}")
    print(f"         reporting_rate x (1 - still_+k) = "
          + ", ".join(f"{rr*(1-m(s)):.3f}" for s in still)
          + f"   (converges on rho = {rr:.3f}); reported by the cohort's own week "
          f"{rr*(1-m(unrep)):.3f}")
print()
print(f"steady state check: LEVEL_C / rho_C = {LEVEL_C/RHO_C_MED:,.0f} true onsets/week; "
      f"x rho_C = {LEVEL_C:,.1f} reported/week")
print("mean blended case delay: "
      f"{PM_SHARE_C*CASE_PM_MEAN + (1-PM_SHARE_C)*CASE_FAST_MEAN:.2f} d "
      f"({(1-ADMIN_SHARE_C)*(PM_SHARE_C*CASE_PM_MEAN+(1-PM_SHARE_C)*CASE_FAST_MEAN)+ADMIN_SHARE_C*ADMIN_MEAN:.2f} d with the administrative arm)")
print("mean blended death delay: "
      f"{COMM_SHARE_D*DEATH_COMM_MEAN + (1-COMM_SHARE_D)*DEATH_TC_MEAN:.2f} d "
      f"({(1-ADMIN_SHARE_D)*(COMM_SHARE_D*DEATH_COMM_MEAN+(1-COMM_SHARE_D)*DEATH_TC_MEAN)+ADMIN_SHARE_D*ADMIN_MEAN:.2f} d with the administrative arm)")
print("written:", ", ".join(str((OUT / d / TAG)) for d in
                            ("numbers", "turning_points", "spread", "underreporting",
                             "future_underreporting")))
