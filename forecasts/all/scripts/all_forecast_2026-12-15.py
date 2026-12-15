#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-12-15 | anchor_date 2026-12-12 (a SATURDAY) | anchor 13 210 confirmed
cases / 6 598 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-12-15_full.csv                16 rows
  forecasts/all/turning_points/2026-12-15_full.csv         40 rows
  forecasts/all/spread/2026-12-15_full.csv                 80 rows
  forecasts/all/underreporting/2026-12-15_full.csv          6 rows
  forecasts/all/future_underreporting/2026-12-15_full.csv  18 rows

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-12-15.py` prints every in-repo number quoted there.
The level and growth inputs are RE-DERIVED FROM THE SERIES inside this script and asserted
against the diagnostics values, so no level number is typed in by hand.
No scipy in this image, so the incomplete-gamma CDF in section 8 is a series expansion /
continued fraction.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-12-15.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-12-15_full.csv"

RNG = np.random.default_rng(20261215)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 12, 15)
HORIZON_DATES = [dt.date(2026, 12, 20), dt.date(2026, 12, 27),
                 dt.date(2027, 1, 3), dt.date(2027, 1, 10)]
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
assert ANCHOR_DATE == dt.date(2026, 12, 12), ANCHOR_DATE
assert ANCHOR_DATE.strftime("%a") == "Sat"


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
ANCHOR_R = int(Ri(ANCHOR_DATE))
assert (ANCHOR_C, ANCHOR_D, ANCHOR_R) == (13210, 6598, 3721)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 8, 15, 22, 29
assert DAYS_FROM_ANCHOR == [8, 15, 22, 29]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 8, 7, 7, 7
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 12, 13)         # ONE DAY PAST the anchor
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(7 * k) for k in range(1, 5)]
assert HORIZON_WEEK_ENDING == HORIZON_DATES


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


# ---- level / growth inputs RE-DERIVED from the series ----------------------
def block(end, n):
    return wk(Ci, end, n), wk(Di, end, n)


def weekly(i):
    """(cases, deaths) in the anchor-aligned week ending i weeks before the anchor."""
    return block(ANCHOR_DATE - dt.timedelta(7 * i), 7)


def _fit(nw):
    """log-linear fit on the last nw anchor-aligned weeks -> (slope/wk, endpoint) per metric"""
    ysc = [math.log(weekly(i)[0]) for i in range(nw - 1, -1, -1)]
    ysd = [math.log(weekly(i)[1]) for i in range(nw - 1, -1, -1)]
    xs = list(range(nw))
    mx = sum(xs) / nw
    den = sum((x - mx) ** 2 for x in xs)

    def sl(ys):
        my = sum(ys) / nw
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den

    def ep(ys, s):
        return math.exp(sum(ys) / nw + s * (nw - 1 - mx))

    sc, sd_ = sl(ysc), sl(ysd)
    return sc, sd_, ep(ysc, sc), ep(ysd, sd_)


FIT4_SC, FIT4_SD, FIT4_C, FIT4_D = _fit(4)
FIT5_SC, FIT5_SD, FIT5_C, FIT5_D = _fit(5)
FIT6_SC, FIT6_SD, _, _ = _fit(6)
FIT8_SC, FIT8_SD, _, _ = _fit(8)
MEAN4_C = sum(weekly(i)[0] for i in range(4)) / 4.0
MEAN4_D = sum(weekly(i)[1] for i in range(4)) / 4.0
LAST2_C, LAST2_D = block(ANCHOR_DATE, 14)[0] / 2.0, block(ANCHOR_DATE, 14)[1] / 2.0
LASTWK_C, LASTWK_D = weekly(0)

# EWMA (half-life 3 days) of the last ten published daily increments, x7
_rep = sorted(d for d in C if C[d] is not None)
_inc = {}
for a, b in zip(_rep, _rep[1:]):
    g = (b - a).days
    for j in range(g):
        _inc[b - dt.timedelta(g - 1 - j)] = ((C[b] - C[a]) / g, (D[b] - D[a]) / g)
_nc = _nd = _w = 0.0
for i in range(10):
    d = ANCHOR_DATE - dt.timedelta(i)
    w_ = 0.5 ** (i / 3.0)
    _nc += w_ * _inc[d][0]
    _nd += w_ * _inc[d][1]
    _w += w_
RECENT_C, RECENT_D = _nc / _w * 7.0, _nd / _w * 7.0

# cross-check against diagnostics_2026-12-15.py section 3
for got, want in ((FIT4_C, 452.84), (FIT5_C, 454.93), (MEAN4_C, 458.50), (LAST2_C, 446.00),
                  (RECENT_C, 439.70), (LASTWK_C, 452.00), (FIT4_D, 272.97), (FIT5_D, 270.18),
                  (MEAN4_D, 257.50), (LAST2_D, 271.00), (RECENT_D, 252.39), (LASTWK_D, 266.00)):
    assert abs(got - want) < 0.06, (got, want)

# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the anchor-aligned (SATURDAY) calendar:
#   453 (11-07), 456 (11-14), 445 (11-21), 497 (11-28), 440 (12-05), 452 (12-12) cases
#   220,          245,         242,         246,         276,         266          deaths
# The 2026-12-08 run's +1 block (2026-12-05..2026-12-13) is 7 of 8 days observed: 452 cases
# and 266 deaths, i.e. a flat-extrapolated 516.6 cases (45.4th percentile of that run's +1
# distribution) and 304.0 deaths (54.2nd percentile).  BOTH metrics landed near the middle for
# the first time in this task's history, and the death-level repair made on 2026-12-08 is the
# reason.  The level machinery is therefore KEPT STRUCTURALLY UNCHANGED on both metrics; what
# moves below is only what the data moved.
LEVEL_W = (0.16, 0.14, 0.12, 0.22, 0.18, 0.18)   # (fit4, fit5, mean4, last2wk, recent, lastweek)
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C + LEVEL_W[2] * MEAN4_C
           + LEVEL_W[3] * LAST2_C + LEVEL_W[4] * RECENT_C + LEVEL_W[5] * LASTWK_C)   # 449.79
LEVEL_D_BLEND = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D + LEVEL_W[2] * MEAN4_D
                 + LEVEL_W[3] * LAST2_D + LEVEL_W[4] * RECENT_D + LEVEL_W[5] * LASTWK_D)  # 265.33
# Robust cross-checks on LEVEL_C: the seven daily increments to the anchor are
# 48, 52, 53, 68, 68, 81, 82; their MEDIAN is 68/day = 476/wk and the 20%-trimmed mean is
# 64.4/day = 450.8/wk.  LEVEL_C = 449.79 sits essentially ON the trimmed mean and 5.5% below
# the median -- the six estimators now span 439.7 (EWMA) to 476.0 (robust median), a range of
# 8% against 12% last week, so the level is better identified than at any point since October.

# ---- 2.2  deaths per case and dispersion -----------------------------------
# The death step of 2026-12-05 PERSISTED but did not grow: the anchor week carries 266 deaths
# on 452 cases, a ratio of 0.5885 against 0.6273 the week before and 0.495/0.544/0.537 in the
# three weeks before that.  Reads: 7d 0.58850, 14d 0.60762, 28d 0.56161, level-ratio 0.58990,
# published cumulative 0.49947, outcome-known 6 598/(6 598+3 721) = 0.63940.
CFR_7D = block(ANCHOR_DATE, 7)[1] / block(ANCHOR_DATE, 7)[0]        # 0.58850
CFR_14D = block(ANCHOR_DATE, 14)[1] / block(ANCHOR_DATE, 14)[0]     # 0.60762
CFR_28D = block(ANCHOR_DATE, 28)[1] / block(ANCHOR_DATE, 28)[0]     # 0.56161
RHO0 = 0.50 * (LEVEL_D_BLEND / LEVEL_C) + 0.30 * CFR_14D + 0.20 * CFR_28D    # 0.58956
LEVEL_D = RHO0 * LEVEL_C            # 265.2/wk -- the model's death level AND the 3.2 reference
# The formula is UNCHANGED from the 2026-12-08 run, which scored 54.2 on its +1 death block
# after four consecutive runs that were low; re-tuning a repaired blend after one good call
# would be the error.  What the week adds:
#   (a) the outcome-recording catch-up of the previous week UNWOUND -- weekly recoveries fell
#       190 -> 125 and the outcome-unknown pool (cases - deaths - recoveries) rose again
#       2 830 -> 2 891 after falling for the first time last week -- so the deaths printed this
#       week are NOT a recovery-recording artefact;
#   (b) the step is no longer growing: the weekly ratio eased 0.6273 -> 0.5885 and the eleven
#       death growth reads now average +0.79%/wk against +6.50%/wk last week;
#   (c) the community share of confirmed deaths fell for a second week, 0.655 -> 0.6232 ->
#       0.5902 (157 of 266), so a smaller share of counted deaths now depends on a post-mortem
#       swab;
#   (d) North Kivu, whose cumulative case fatality is the country's highest (57.3% on 10-12 Dec
#       per the INSP sitreps) is now 270 of the 452 weekly cases (59.7%), so composition keeps
#       pushing the national ratio up even with no change inside either province.
RHO0_SD = 0.070        # log sd on the anchor ratio (0.080 last run).  CUT, because the four
                       # ratio reads now span 0.5616-0.6076 (+/-4% about 0.5896) against +/-6.5%
                       # last run.  90% band on the anchor ratio [0.525, 0.662].
L0_SD = 0.088          # log sd of the anchor level (0.095 last run).  Cut for the same reason:
                       # the six level estimators span 8% against 12%, and the week-on-week log
                       # sd fell 0.1130 -> 0.0977 (cases).

# ---- 2.3  composition: Ituri versus the extension --------------------------
# Provincial weekly confirmed cases rebuilt from the per-day province splits in the national
# entry of spread_summary.json (sitreps N 206-212); the week reconciles EXACTLY to the national
# series (170 + 270 + 11 + 1 = 452):
#   week to 2026-12-05  Ituri 171  North Kivu 253  Haut-Uele 14  Tshopo  2   national 440
#   week to 2026-12-12  Ituri 170  North Kivu 270  Haut-Uele 11  Tshopo  1   national 452
WK_I = (171.0, 170.0)
WK_E = (269.0, 282.0)       # North Kivu + Haut-Uele + Tshopo
assert WK_I[1] + WK_E[1] == LASTWK_C and WK_I[0] + WK_E[0] == weekly(1)[0]
COMP_READ_I = math.log(WK_I[1] / WK_I[0])        # -0.00587/week  (Ituri exactly flat)
COMP_READ_E = math.log(WK_E[1] / WK_E[0])        # +0.04720/week  (North Kivu alone +6.50%)
LVL_I_RAW = 0.5 * WK_I[1] + 0.5 * (WK_I[0] + WK_I[1]) / 2
LVL_E_RAW = 0.5 * WK_E[1] + 0.5 * (WK_E[0] + WK_E[1]) / 2
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc                      # 170.6 / 279.2
COMP_SHRINK = 0.22     # 0.15 last run.  RAISED, because this week's component read is a much
                       # cleaner transmission signal than last week's.  The extension's +4.7%
                       # is almost entirely NORTH KIVU, 96% of the extension, rising 253 -> 270
                       # (+6.5%) while its treatment network filled up: 685 patients at beds on
                       # 10 December at 80% occupancy with SUSPECT beds 98% full (268 of 273),
                       # 682 on 11 December and 673 on 12 December with suspect beds still 95%
                       # full, and its contact follow-up the country's weakest on every day
                       # (66.4% on 6 Dec, 76.5-80.5% thereafter).  The extension's two falls are
                       # Haut-Uele 14 -> 11 and Tshopo 2 -> 1, both tiny and both detection:
                       # Haut-Uele's point-of-entry reporting completeness collapsed to 29.4%
                       # (five of 17 points) on 12 December with NO alert raised at its
                       # crossings, and Tshopo collected 46 samples over 7-11 December for a
                       # SINGLE analysed valid result.  Ituri is exactly flat (171 -> 170).

# ---- 2.4  national drift ----------------------------------------------------
# Eleven documented reads of the weekly growth rate (diagnostics section 4): the three ratio
# reads, the four weekly log-linear fits and the four daily log-linear fits on the published
# reporting-day increments.
RATIO_READS_C = [math.log(block(ANCHOR_DATE, n)[0]
                          / block(ANCHOR_DATE - dt.timedelta(n), n)[0]) / (n / 7)
                 for n in (7, 14, 28)]


def _daily_fit(nd):
    pts = [(-(ANCHOR_DATE - d).days, _inc[d]) for d in _inc if 0 <= (ANCHOR_DATE - d).days < nd]
    n = len(pts)
    xs = [p[0] for p in pts]
    mx = sum(xs) / n
    den = sum((x - mx) ** 2 for x in xs)
    yc = [math.log(max(p[1][0], 0.5)) for p in pts]
    yd = [math.log(max(p[1][1], 0.5)) for p in pts]
    myc, myd = sum(yc) / n, sum(yd) / n
    return (sum((x - mx) * (y - myc) for x, y in zip(xs, yc)) / den * 7,
            sum((x - mx) * (y - myd) for x, y in zip(xs, yd)) / den * 7)


DAILY_FITS = [_daily_fit(nd) for nd in (14, 17, 21, 28)]
READS_C = RATIO_READS_C + [FIT4_SC, FIT5_SC, FIT6_SC, FIT8_SC] + [f[0] for f in DAILY_FITS]
READS_D = ([math.log(block(ANCHOR_DATE, n)[1]
                     / block(ANCHOR_DATE - dt.timedelta(n), n)[1]) / (n / 7) for n in (7, 14, 28)]
           + [FIT4_SD, FIT5_SD, FIT6_SD, FIT8_SD] + [f[1] for f in DAILY_FITS])
RAW_NATIONAL_READ = sum(READS_C) / len(READS_C)        # -0.00897/wk
RAW_DEATH_READ = sum(READS_D) / len(READS_D)           # +0.00786/wk
# The case reads say FLAT for the sixth week running.  R_PRIOR is HELD at -0.018/week -- not
# because nothing happened, but because the two sides of the week cancel and neither is yet in
# the counts.
#   FOR control: vaccination in the growth province resumed at the highest pace of the whole
#     outbreak after the stock-out -- North Kivu vaccinated 232, 288, 346, 513 and 458 people on
#     8-12 December for a cumulative 9 336 of 10 500 doses received (7 499 on 6 December), with
#     1 163 doses left; Ituri stands at 6 174 vaccinated of 10 100 doses received; INSP reports
#     on every day 7-12 December that 19 health zones have passed 42 days without a confirmed
#     case and five more are between 22 and 42 days; Bas-Uele (62 days) and Sud-Ubangi (79 days)
#     both crossed the 42-day threshold and their provincial episodes are recorded as ENDED,
#     Nord-Ubangi is 30 days silent; the national contact denominator STABILISED at 30 215 -
#     31 581 after the -28% collapse of the previous week, with the rate 75.0-83.8%; 1 774 of
#     the 3 388 investigated suspected cases of the week were transferred to a transit or
#     treatment centre (52.4%) against 280 of 531 (47%) a week earlier; Ituri's treatment
#     network ran at 27-30% occupancy.
#   AGAINST control: WHO stated publicly on 8 December that it EXPECTS A SURGE in Ituri areas
#     that had previously come under control, attributing it to the armed conflict - fighting on
#     the Bunia road blocked supplies for about two weeks, violence closed 18 health facilities
#     in the Nizi area and displaced roughly 80% of its population, and an attack killed two
#     workers of a WHO contractor transporting Ebola supplies (Al Jazeera, 2026-12-08); INSP
#     records an influx of about 4 000 people displaced from the Nizi health zone into Bunia
#     (28 November), an armed incursion that emptied the Mambunga and Vube health areas of Rungu
#     (1 December), two bodies from an ADF-attributed attack at Belabela (Mandima) left unsampled
#     (7 December), a payment commission taken hostage at Ganga in Bas-Uele (11-12 December), and
#     health-personnel strike movements named as a coordination challenge on 10, 11 and 12
#     December; North Kivu's suspect beds are 95-98% full; Haut-Uele's border reporting collapsed
#     to 29.4%.
W_READ, R_PRIOR = 0.70, -0.018
R0_NATIONAL = W_READ * RAW_NATIONAL_READ + (1 - W_READ) * R_PRIOR     # -0.01168/week
_mbar = (LVL_I * COMP_READ_I + LVL_E * COMP_READ_E) / LEVEL_C
R_I_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_I - _mbar)           # -0.01893
R_E_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_E - _mbar)           # -0.00725
assert abs((LVL_I * R_I_MU + LVL_E * R_E_MU) / LEVEL_C - R0_NATIONAL) < 1e-12
R_SD = 0.048           # per-component uncertainty on the current drift
R_CLIP = 0.16          # |weekly drift| cap
R_INF_MU, R_INF_SD = -0.022, 0.042   # AR(1) relaxation target, held with R_PRIOR
R_PHI = 0.78           # weekly AR(1) pull toward R_INF (half-life ~2.8 weeks)
RW_SD = 0.036          # weekly innovation on the drift

P_CP = 0.48            # chance of a regime shift somewhere in the 29-day window (0.46 last run).
CP_BRANCH_P = [0.33, 0.35, 0.32]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# Re-balanced from [0.36, 0.32, 0.32] and P_CP raised, because this week produced a NAMED, DATED
# mechanism on each side and they point opposite ways (see 2.4): the vaccination recovery and the
# 19 silent health zones on the control side, WHO's explicit expectation of an Ituri surge and
# North Kivu's saturated suspect beds on the other.  EXTENSION ESCALATION is now the largest
# branch because North Kivu actually rose 6.5% this week and is 59.7% of the national count;
# ITURI REBOUND is held at 0.32 on the WHO statement and the Nizi displacement; CONTROL is cut
# marginally to 0.33 because almost none of the vaccination recovery can reach REPORTED counts
# inside a 29-day window given a ~15-day generation interval.

ASC_SIG = 0.028        # /wk, persistent ascertainment random walk, cases (0.030 last run)
ASC_D_SIG = 0.025      # /wk, deaths (0.026).  Both cut slightly: the contact denominator
                       # stabilised (30 215 - 31 581 on 8-12 December against a four-day collapse
                       # 39 496 -> 28 319 the week before), alert verification stayed at 100% on
                       # six of seven days on 4 249 - 5 944 alerts a day, and North Kivu and
                       # Ituri analysed essentially every sample received (290/290, 299/301,
                       # 210/217, 306 and 189, 270, 206).  Not cut further because Haut-Uele's
                       # border reporting fell to 29.4% and Tshopo produced one valid result from
                       # 46 samples over five days.
RHO_DRIFT_MU = +0.005  # /wk on log rho.  The raw ratio drift is RAW_DEATH_READ -
RHO_DRIFT_SD = 0.026   # RAW_NATIONAL_READ = +0.00786 - (-0.00897) = +1.68%/wk, a quarter of last
RHO_CAP = 0.72         # week's read.  Carried forward at ONE THIRD of the read because
RHO_FLOOR = 0.30       # +1.68%/wk from RHO0 = 0.5896 would reach the outcome-known ratio of
                       # 0.6394 in ln(0.6394/0.5896)/0.0168 = 4.8 weeks, i.e. just outside the
                       # window.  RHO_DRIFT_SD cut 0.030 -> 0.026 as the reads converged.
LAG_D = 5              # days by which the REPORTED death curve follows the REPORTED case curve.
                       # 59% of the anchor week's confirmed deaths are community deaths found by
                       # post-mortem swab (lag ~0 from the case's own detection, because the
                       # death IS the detection); the rest die about a week after confirmation.
                       # Renormalised per path so lamD(0) = rho * lamC(0) exactly.

# ---- 2.5  reporting / observation layer -------------------------------------
SIG_C, SIG_D = 0.058, 0.085    # one-off block observation noise (log sd at a 7-day block).
                               # SIG_C cut 0.060 -> 0.058: the week's case increments span
                               # 48-82 (ratio 1.71) against 48-90 (1.88) last week.  SIG_D held:
                               # the death increments still span 23-52 (ratio 2.26).
P_DEFER, DEFER_LO, DEFER_HI = 0.13, 0.05, 0.22   # a slice of a block's reports slips forward.
                               # Directly observed again this week: Bas-Uele carried 36 samples
                               # "in report" between the health-zone offices and the laboratory
                               # with none analysed on 11 December, North Kivu left six of 306
                               # samples under analysis on 12 December, and Tshopo turned 46
                               # samples collected over 7-11 December into one valid result.
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.065, 0.04, 0.16
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.040, 0.04, 0.18
P_MISS = [0.04, 0.11, 0.14, 0.05]   # chance the horizon day itself carries no sitrep.  Base
MISS_LO, MISS_HI = 0.7, 1.0         # rate: EIGHT reporting-day gaps in 202 reporting days
                                    # (11 missing days in 213 calendar days = 5.2%), ONE of them
                                    # in the last 60 days and none in the 39 days to the anchor.
                                    # +2 (horizon day 27 December, two days after Christmas) and
                                    # +3 (3 January, two days after New Year) are raised because
                                    # three of the eight gaps in the whole series fall in a
                                    # public-holiday fortnight (2026-06-27 g2 and 2026-06-29 g2
                                    # either side of Independence Day, and the 3-day batch
                                    # reported 2026-07-30).  +4 (10 January) returns to base.

# ---- the end-of-year holiday reporting displacement -------------------------
# THE CALENDAR MOVED ONE BLOCK CLOSER.  Last run Christmas sat in +3 and New Year in +4, so the
# displaced reports left the window.  This run block +2 (21-27 December) contains CHRISTMAS,
# block +3 (28 December - 3 January) contains NEW YEAR, and block +4 (4-10 January) is the
# POST-HOLIDAY RECOVERY WEEK -- so most of what is displaced comes BACK INSIDE the window.  The
# in-repo precedent is dip-then-batch, not loss: the 30 July sitrep arrived as a 3-day,
# 245-case/100-death batch.  Method reference for treating the two-week window around New Year
# as the surveillance-disruption window: Nsoesie et al., PLOS ONE 2015.
P_HOL = 0.55
HOL2_LO, HOL2_HI = 0.03, 0.13   # share of block +2's reported flow displaced (Christmas week)
HOL2_TO_3, HOL2_TO_4 = 0.60, 0.40   # where it lands (nothing leaves the window from +2)
HOL3_LO, HOL3_HI = 0.04, 0.15   # share of block +3's reported flow displaced (New Year week)
HOL3_TO_NEXT = 0.70             # 70% lands in block +4, 30% beyond the window (mid-January)

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N 169 (reporting day 30 Oct) published a national cumulative confirmed-death total
# of 5 372 incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314); N 170 reverted and every sitrep through N 212 of 12 December stays on
# the unharmonised base.  Both external trackers reproduce the in-repo series EXACTLY again:
# UKHSA week 49 gives 12 888 / 6 416 as of 7 December (the in-repo value to the unit) and ECDC's
# entry of 10 December gives 12 956 / 6 445, which is the in-repo 8 December row.  BUT the
# reconciliation is now a live, dated, daily-reported process: INSP records on every day 6-12
# December that the harmonisation of the national and the Ituri/Tshopo provincial databases is
# under way, that a validation meeting with stakeholders will be held, and that 493 confirmed
# deaths remain carried on a separate "to be allocated" line in Ituri.  Forty-three reporting
# days of non-occurrence would cut a constant hazard to ~0.012/week, but the window now contains
# the year end AND an announced validation meeting, so the net is a small rise.
HARM_STEP = 314.0
P_HARM = 0.09
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.20, 0.26, 0.28, 0.26]   # tilted to the year-end blocks +2 and +3
P_HARM_SPLIT = 0.40                       # absorbed over two consecutive blocks

# ---- 2.6  turning points ----------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/week counts as "no substantial change"
# The regime is classified against the model's CENTRAL anchor-week level and central current
# rate, not against each path's own anchor draw -- the convention introduced on 2026-11-10 and
# retained unchanged.  REF_D is the model's own anchor death flow RHO0 x LEVEL_C.

# ---- 2.7  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda; its outbreak was declared over 27 Aug 2026
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior on the all-neighbour weekly
                                                   # hazard of >=1 confirmed case
PRESENCE_RATE = 0.105               # documented infectious presences in a land neighbour per
                                    # week: 2 in the 14 weeks to 2026-12-12 (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct) =
                                    # 0.143/wk, trimmed to 0.105 (0.120 last run) because both
                                    # downstream chains are now formally closed: UKHSA week 49
                                    # records NIGERIA DECLARED EBOLA-FREE ON 7 DECEMBER 2026
                                    # after 42 days, and Kenya has had no case since 19 October.
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.67                # weight on the zero-count posterior (0.66 last run; one more
                                    # week of zero in all nine neighbours - 174 days now, over
                                    # which DRC has reported 12 162 further confirmed cases)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province with live transmission
ENDED_FLOOR = 2.0                   # ... per province whose episode has passed 42 days.  NEW
                                    # this run: INSP records on 10 December that Bas-Uele has
                                    # gone 62 days and Sud-Ubangi 79 days without a confirmed
                                    # case, both explicitly past the 42-day threshold with no
                                    # contact left under follow-up, and Nord-Ubangi 30 days.
PROV_FLOW = {                       # 2-week mean weekly confirmed cases + an undetected floor
    "Ituri":     170.5 + UNDETECTED_FLOOR,     # (171 + 170)/2
    "NorthKivu": 261.5 + UNDETECTED_FLOOR,     # (253 + 270)/2  -- the largest component
    "HautUele":   12.5 + UNDETECTED_FLOOR,     # (14 + 11)/2
    "Tshopo":      1.5 + UNDETECTED_FLOOR,     # (2 + 1)/2
    "BasUele":     0.0 + ENDED_FLOOR,          # 62 days, episode ended
    "Ubangis":     0.0 + ENDED_FLOOR,          # Sud-Ubangi 79 days ended, Nord-Ubangi 30 silent
    "SouthKivu":   0.0 + UNDETECTED_FLOOR,     # South Kivu is still absent from the national
}                                              # alert table and has the country's weakest
                                               # point-of-entry coverage, so its zero stays weak
                                               # evidence and it keeps the FULL floor.
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local).
# The corridor weights are STATIC geography plus the DRC->Uganda passenger volumes in
# data/processed/README_bdbv2026_mobility_data.md; unchanged since the 2026-11-24 run.
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, 54% of them through
    # Mutwanga/Mpondwe and Kamango/Busunga (North Kivu) and 593/day through Mahagi/Goli (Ituri).
    # Multiplier held at 0.80.  North Kivu -- the Ugandan corridor's own province -- is now the
    # national growth engine (270 of 452 cases) and Beni, Butembo, Katwa, Mabalako, Mutwanga and
    # Vuhovi were all still active on 12 December; INSP reports shelters and sanitary
    # installations under construction at the Makeke, Barriere Mavivi, Matombo (3 Dec) and Foner
    # Kasindi (10 Dec) points of control, which is the only tightening recorded on the DRC side.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: raised 0.95 -> 0.97 for a DETECTION reason, not an incidence one.  Haut-Uele,
    # the province that fronts it, saw its point-of-entry reporting completeness fall 82.4%
    # (10 Dec) -> 29.4%, five of 17 points (12 Dec), WITH NO ALERT RAISED at its crossings that
    # day; its contact follow-up was the country's weakest at 63.9% (10 Dec), 73.9% and 75.4%;
    # only 5% of its alerts on 12 December came from the community against 67% from active
    # search, with security constraints keeping community relays out of villages in the Pawa and
    # Boma Mangbetu health zones; and Watsa -- its zone nearest the South Sudan axis -- reported
    # 2 of the province's 3 new cases on 12 December for 31 cumulative.
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.97, 0.52),
    # CAR: held at 1.00 while its EXPOSURE falls with the Ubangi/Bas-Uele floors.  Nord-Ubangi's
    # laboratory still cannot preserve its samples or its RP033/RP038 kits for want of a freezer
    # (8 Dec), the province registered NO activity at all at its crossings on 11 December and
    # only 66 travellers on 12 December, and only 22 of Bas-Uele's 61 sites were covered (36%)
    # on 11 December with the national border-hygiene services not functional there.
    "Central African Republic": ({"Ubangis": .85, "BasUele": .60, "HautUele": .10, "Tshopo": .03}, 1.00, 0.52),
    "Rwanda":                   ({"NorthKivu": .10, "Ituri": .03, "SouthKivu": .25}, 0.75, 0.24),
    "Burundi":                  ({"SouthKivu": .35, "NorthKivu": .05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis": .45, "Tshopo": .10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu": .02, "SouthKivu": .05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu": .010}, 0.55, 0.33),
    "Angola":                   ({"Ituri": .002, "NorthKivu": .002}, 0.55, 0.33),
}

# ---- 2.8  underreporting ----------------------------------------------------
# observed confirmed CFR on an "ever reported" basis.  Reads: published cumulative
# 6 598/13 210 = 0.4995; with the pending Ituri harmonisation 6 912/13 210 = 0.5232; 28-day
# 1 030/1 834 = 0.5616; 14-day 542/892 = 0.6076; last 7 days 266/452 = 0.5885; outcome-known
# 6 598/(6 598+3 721) = 0.6394 (an upper bound only, because recoveries are reported far later
# than deaths); 2 891 confirmed cases still have no recorded outcome.
CFR_OBS, CFR_OBS_CV = 0.565, 0.048    # 0.550 / 0.045 last run.  Moved up by the same logic as
                                      # last run -- just above the 28-day read and below the
                                      # 14-day -- because BOTH flow reads rose (0.549 -> 0.562
                                      # and 0.557 -> 0.608).  The 7-day read of 0.5885 is now
                                      # BELOW the 14-day, so the step is being absorbed into the
                                      # base rather than extended.  CV raised a notch for the
                                      # 0.4995-0.6394 span of the six reads.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]; unchanged.
                                            # This is a property of the pathogen and the care
                                            # available, not of reporting, so it does not move
                                            # with the weekly ratio.
RHO_D_MED, RHO_D_SIG = 0.670, 0.435         # logit-normal; raised 0.665 -> 0.670 (a small move,
                                            # a quarter of last week's).  FOR: the community
                                            # share of confirmed deaths fell for a second week,
                                            # 0.655 -> 0.623 -> 0.590, so fewer counted deaths
                                            # depend on a post-mortem swab; death ALERTS rose
                                            # through the week (151, 138, 179, 180, 143, 198, 205
                                            # a day) on 100% verification; North Kivu sampled 163
                                            # of its 204 validated alerts (79.9%) on 12 December;
                                            # Ituri investigated 172 of 180 validated suspects
                                            # (95.6%) and transferred 96 of 101 (95.0%) that day.
                                            # AGAINST: INSP names "the low proportion of
                                            # post-mortem swabs owing to the refusal of families"
                                            # a major national challenge on 11 December; two
                                            # bodies from an ADF-attributed attack at Belabela
                                            # (Mandima, Ituri) were not sampled on 7 December; a
                                            # body at the PK15 point of control on the Banalia
                                            # axis (Tshopo) could not be intercepted on 12
                                            # December because the taxi drivers refused to
                                            # collaborate; Bas-Uele's single death alert of 4
                                            # December produced neither burial nor swab and its
                                            # community death alerts are explicitly described as
                                            # not reaching the system; and Haut-Uele raised NO
                                            # alert at its crossings on 12 December.
RHO_C_EXTRA = 0.11                          # extra log-sd on rho_C from the direct case-side
                                            # signals that do not run through the CFR identity.
RHO_C_TILT = +0.020                         # NEW, and named: a +2% multiplicative tilt on rho_C
                                            # to carry the direct case-side signals that moved
                                            # the RIGHT way this week, which the CFR identity
                                            # alone would miss.  (i) The share of CASES first
                                            # detected at death FELL 0.391 -> 0.347 (157 of 452),
                                            # the first fall in four weeks -- fewer cases are
                                            # being found only when they die.  (ii) The contact
                                            # denominator stabilised at 30 215 - 31 581 after the
                                            # previous week's 28% collapse, with Ituri at
                                            # 90.7-93.0% follow-up.  (iii) 1 774 of 3 388
                                            # investigated suspected cases were transferred to a
                                            # transit or treatment centre (52.4%) against 47% a
                                            # week earlier.  (iv) Ituri took 66, 87 and 70 new
                                            # suspect admissions a day at only 27-30% bed
                                            # occupancy, so detection there is not
                                            # capacity-limited.  The tilt is deliberately small
                                            # because the countervailing evidence is real: Africa
                                            # CDC's over-80%-outside-known-contacts figure still
                                            # stands, Tshopo's sampling produced one valid result
                                            # from 46 samples, and 18 Tshopo suspects refused
                                            # isolation on 12 December.

# ---- 2.9  late reporting ----------------------------------------------------
# Cohort: 2026-12-07 .. 2026-12-13.  The series ends 2026-12-12, so the LAST cohort day has no
# visible first reports at all -- the same geometry as last run.  The shares below are read over
# the six cohort days that are present and cross-checked against the full anchor-aligned week.
PM_SHARE_C = 0.340              # share of the case cohort first detected at death by
                                # post-mortem swab.  Reads: 121 community deaths / 370 cases over
                                # the six cohort days present = 0.3270; 157/452 = 0.3473 over the
                                # full anchor-aligned week.  DOWN sharply from 0.400 last run --
                                # the single most important late-reporting change, because this
                                # arm has a mean delay of 10.5 d against 4.2 d, so the blended
                                # case delay shortens and the cohort is less right-truncated.
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 0.578            # community share of confirmed deaths: 121/214 = 0.5654 over the
                                # six cohort days present, 157/266 = 0.5902 over the full week.
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.118, 0.132   # RAISED a notch from 0.115/0.130.  Inside the
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # cohort week: Tshopo collected or received 46
                                              # samples over 7-11 December for ONE analysed valid
                                              # result; Bas-Uele carried 36 samples "in report"
                                              # between the health-zone offices and the
                                              # laboratory with none analysed on 11 December and
                                              # recorded five non-conforming samples at Ganga;
                                              # the laboratory pillar names the conservation of
                                              # samples and reagents -- excessive room heat, no
                                              # freezer or refrigerator in Bas-Uele and
                                              # Nord-Ubangi -- as a structural constraint on 10,
                                              # 11 and 12 December; health-personnel strike
                                              # movements are named as a coordination challenge
                                              # on 10-12 December with their impact on the
                                              # functioning of the health areas stated explicitly
                                              # on 12 December; and the community-engagement
                                              # pillar's members in Tshopo are still unpaid, with
                                              # duplicated names on the payment lists.
SCEN_SIG_C, SCEN_SIG_D = 0.34, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.27, 0.25, 0.90   # dragged-backlog scenario
# The holiday compresses the reporting TIME available between cohort day 17 (24 December) and
# cohort day 27 (3 January) -- i.e. inside the +2 and +3 late-report weeks -- and then STOPS, so
# the +4 week (4-10 January) runs at normal speed and recovers the tail.  This is the same event
# as P_HOL in 2.5 and uses the same probability.
LR_HOL_START, LR_HOL_END = 17, 27
LR_HOL_LO, LR_HOL_HI = 0.55, 0.90   # effective fraction of a normal reporting day inside it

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

NW = 6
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
# effective reported deaths-per-case ratio on each path/day, CLIPPED to [RHO_FLOOR, RHO_CAP]
rho_eff = np.clip(rho[None, :] * np.exp(np.maximum(TW, 0.0)[:, None] * rho_dr[None, :]),
                  RHO_FLOOR, RHO_CAP)
# deaths follow the LAGGED case intensity, renormalised so lamD(0) = rho * lamC(0) on every path
lamC_lag = np.empty_like(lamC)
lamC_lag[LAG_D:] = lamC[:-LAG_D]
lamC_lag[:LAG_D] = lamC[0][None, :]          # only used for days < D0+LAG_D, outside every block
lamD = (lamC_lag * (lamC[idx[0]] / lamC_lag[idx[0]])[None, :] * rho_eff
        * np.exp(AD - AC))
assert np.allclose(lamD[idx[0]], lamC[idx[0]] * np.clip(rho, RHO_FLOOR, RHO_CAP), rtol=1e-10)

BLOCK_DAYS, s = [], 1
for L in BLOCK_LEN:
    BLOCK_DAYS.append(list(range(s, s + L)))
    s += L
latC = np.stack([lamC[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
latD = np.stack([lamD[[idx[d] for d in blk]].sum(0) for blk in BLOCK_DAYS])
# the anchor block has the SAME length as block 0 (8 days), so the deferral carry-in is unbiased
ANCHOR_BLK = list(range(-(BLOCK_LEN[0] - 1), 1))
anchor_blkC = lamC[[idx[d] for d in ANCHOR_BLK]].sum(0)
anchor_blkD = lamD[[idx[d] for d in ANCHOR_BLK]].sum(0)

hol_on = RNG.random(N) < P_HOL          # ONE holiday draw, shared by cases and deaths
hol_f2 = np.where(hol_on, RNG.uniform(HOL2_LO, HOL2_HI, N), 0.0)
hol_f3 = np.where(hol_on, RNG.uniform(HOL3_LO, HOL3_HI, N), 0.0)


def observe(lat, anchor_blk, sig, p_dump, dump_lo, dump_hi, harm=None):
    """Turn latent block flows into REPORTED block totals: one-off block noise, a missing
    horizon-day carry-forward, a deferral transfer, the end-of-year holiday displacement, a
    generic backlog dump, and (deaths only) the Ituri harmonisation step."""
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
    # end-of-year holiday displacement.  Block +2 (Christmas week) sheds hol_f2, 60% of which
    # lands in +3 and 40% in +4; block +3 (New Year week) then sheds hol_f3, 70% of which lands
    # in +4 and 30% beyond the window.  +4 is the post-holiday recovery week and RECEIVES.
    moved2 = hol_f2 * obs[1]
    obs[1] = obs[1] - moved2
    obs[2] = obs[2] + HOL2_TO_3 * moved2
    obs[3] = obs[3] + HOL2_TO_4 * moved2
    moved3 = hol_f3 * obs[2]
    obs[2] = obs[2] - moved3
    obs[3] = obs[3] + HOL3_TO_NEXT * moved3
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
    for metric, nw_, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn = np.round(q(nw_)).astype(int)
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
for metric, nw_, cm, anc in (("cases", newC[0], cumC[0], ANCHOR_C),
                             ("deaths", newD[0], cumD[0], ANCHOR_D)):
    assert np.all(np.round(q(cm)).astype(int) == anc + np.round(q(nw_)).astype(int)), metric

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
# The CSV carries 3 decimal places, so the Frechet bounds max_i p_i <= ANY <= min(1, sum_i p_i)
# are re-imposed on the ROUNDED per-neighbour values before ANY is written; the clip is then
# made monotone by a running maximum (both bounds are non-decreasing in k), then local is
# capped by imported.
for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
    for nb in CORRIDOR:
        for k in range(4):
            dct[(nb, k)] = round(dct[(nb, k)], 3)
    run = 0.0
    for k in range(4):
        lo = max(dct[(nb_, k)] for nb_ in CORRIDOR)
        hi = min(1.0, sum(dct[(nb_, k)] for nb_ in CORRIDOR))
        a = min(max(round(dct[("ANY_NEIGHBOUR", k)], 3), lo), hi)
        run = max(run, a)
        dct[("ANY_NEIGHBOUR", k)] = run
for k in range(4):
    p_loc[("ANY_NEIGHBOUR", k)] = min(p_loc[("ANY_NEIGHBOUR", k)],
                                      p_imp[("ANY_NEIGHBOUR", k)])
    assert (max(p_loc[(nb, k)] for nb in CORRIDOR) <= p_loc[("ANY_NEIGHBOUR", k)] + 1e-12
            <= min(1.0, sum(p_loc[(nb, k)] for nb in CORRIDOR)) + 1e-12)
    assert (max(p_imp[(nb, k)] for nb in CORRIDOR) <= p_imp[("ANY_NEIGHBOUR", k)] + 1e-12
            <= min(1.0, sum(p_imp[(nb, k)] for nb in CORRIDOR)) + 1e-12)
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
rho_C = np.clip(rho_D * cfr_true / cfr_obs * math.exp(RHO_C_TILT)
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
# 8.  LATE REPORTING  (recent-week backfill; cohort 2026-12-07 .. 2026-12-13)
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
        s_ = dl.copy()
        for _ in range(400):
            ap = ap + 1.0
            dl = dl * xs / ap
            s_ = s_ + dl
            if np.all(np.abs(dl) < np.abs(s_) * 1e-14):
                break
        out[small] = s_ * np.exp(-xs + k * np.log(np.maximum(xs, 1e-300)) - lg)
    xl = x[~small]
    if xl.size:
        tiny = 1e-300
        b = xl + 1.0 - k
        c_ = np.full(xl.shape, 1.0 / tiny)
        d_ = 1.0 / b
        h = d_.copy()
        for i in range(1, 400):
            an = -i * (i - k)
            b = b + 2.0
            d_ = an * d_ + b
            d_ = np.where(np.abs(d_) < tiny, tiny, d_)
            c_ = b + an / c_
            c_ = np.where(np.abs(c_) < tiny, tiny, c_)
            d_ = 1.0 / d_
            dl = d_ * c_
            h = h * dl
            if np.all(np.abs(dl - 1.0) < 1e-14):
                break
        out[~small] = 1.0 - np.exp(-xl + k * np.log(xl) - lg) * h
    return np.clip(out, 0.0, 1.0)


def cohort_fracs(n, pm_share, m1, s1, m2, s2, admin_share, scen_sig):
    """Share of the cohort reported by day index T, for n scenarios.
    A cohort member with onset/death on cohort day j (0 = 2026-12-07 ... 6 = 2026-12-13) has
    6 - j days of reporting time before current_week_ending; the primary event is taken at the
    middle of its day (Park et al. 2024: naive CDF differencing with an exactly known primary
    event is biased downward, so the half-day censoring offset is carried).
    Reporting time between cohort days LR_HOL_START (24 Dec) and LR_HOL_END (3 Jan) is
    COMPRESSED on holiday scenarios and runs at normal speed again afterwards."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)
    hol = RNG.random(n) < P_HOL
    holfrac = np.where(hol, RNG.uniform(LR_HOL_LO, LR_HOL_HI, n), 1.0)

    def eff(T):
        """effective elapsed reporting days at calendar day index T (per scenario)"""
        if T <= LR_HOL_START:
            return np.full(n, float(T))
        if T <= LR_HOL_END:
            return LR_HOL_START + (T - LR_HOL_START) * holfrac
        return (LR_HOL_START + (LR_HOL_END - LR_HOL_START) * holfrac
                + (T - LR_HOL_END))

    def Rfun(T):
        Te = eff(T)
        acc = np.zeros(n)
        for j in range(7):
            t = Te - j + 0.5
            f = (pm_share * gamma_cdf(t / scale, m1, s1)
                 + (1 - pm_share) * gamma_cdf(t / scale, m2, s2))
            f = (1 - admin_share) * f + admin_share * gamma_cdf(t / scale, ADMIN_MEAN, ADMIN_SD)
            acc += f
        return acc / 7.0

    R6 = Rfun(6)
    unrep = 1.0 - R6
    Rk = [Rfun(6 + 7 * k) for k in range(1, 5)]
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
print(f"forecast_date {FORECAST_DATE} | anchor {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')}) = "
      f"{ANCHOR_C} cases / {ANCHOR_D} deaths / {ANCHOR_R} recovered")
print(f"horizons {[h.isoformat() for h in HORIZON_DATES]}  days_from_anchor {DAYS_FROM_ANCHOR}")
print(f"block lengths {BLOCK_LEN}  current_week_ending {CURRENT_WEEK_ENDING} "
      f"(cohort {CURRENT_WEEK_ENDING - dt.timedelta(6)} .. {CURRENT_WEEK_ENDING})")
print()
print("LEVEL INPUTS (re-derived from the series, asserted against diagnostics section 3)")
print(f"  cases : fit4 {FIT4_C:.2f}  fit5 {FIT5_C:.2f}  mean4 {MEAN4_C:.2f}  last2wk {LAST2_C:.2f}"
      f"  ewma {RECENT_C:.2f}  lastwk {LASTWK_C:.2f}")
print(f"  deaths: fit4 {FIT4_D:.2f}  fit5 {FIT5_D:.2f}  mean4 {MEAN4_D:.2f}  last2wk {LAST2_D:.2f}"
      f"  ewma {RECENT_D:.2f}  lastwk {LASTWK_D:.2f}")
print(f"  weights {LEVEL_W}")
print(f"LEVEL_C {LEVEL_C:.2f}/wk ({LEVEL_C/7:.2f}/day)   LEVEL_D_BLEND {LEVEL_D_BLEND:.2f}/wk")
print(f"  CFR reads 7d {CFR_7D:.5f}  14d {CFR_14D:.5f}  28d {CFR_28D:.5f}  "
      f"level-ratio {LEVEL_D_BLEND/LEVEL_C:.5f}  cumulative {ANCHOR_D/ANCHOR_C:.5f}  "
      f"outcome-known {ANCHOR_D/(ANCHOR_D+ANCHOR_R):.5f}")
print(f"RHO0 = 0.50*{LEVEL_D_BLEND/LEVEL_C:.5f} + 0.30*{CFR_14D:.5f} + 0.20*{CFR_28D:.5f} "
      f"= {RHO0:.5f}  ->  LEVEL_D {LEVEL_D:.2f}/wk ({LEVEL_D/7:.2f}/day)")
print(f"LVL_I {LVL_I:.2f}  LVL_E {LVL_E:.2f}  R_I_MU {R_I_MU:+.5f}  R_E_MU {R_E_MU:+.5f}"
      f"  (exposure-weighted mean {(LVL_I*R_I_MU+LVL_E*R_E_MU)/LEVEL_C:+.5f})")
print(f"  COMP_READ_I {COMP_READ_I:+.5f}  COMP_READ_E {COMP_READ_E:+.5f}  "
      f"mbar {_mbar:+.5f}  COMP_SHRINK {COMP_SHRINK}")
print(f"case reads   : " + ", ".join(f"{x:+.5f}" for x in READS_C))
print(f"  mean {RAW_NATIONAL_READ:+.5f}")
print(f"death reads  : " + ", ".join(f"{x:+.5f}" for x in READS_D))
print(f"  mean {RAW_DEATH_READ:+.5f}; raw ratio drift "
      f"{RAW_DEATH_READ-RAW_NATIONAL_READ:+.5f}/wk -> RHO_DRIFT_MU {RHO_DRIFT_MU:+.3f}")
print(f"  weeks from RHO0 {RHO0:.4f} to the outcome-known ceiling "
      f"{ANCHOR_D/(ANCHOR_D+ANCHOR_R):.4f} at the RAW ratio drift: "
      f"{math.log((ANCHOR_D/(ANCHOR_D+ANCHOR_R))/RHO0)/(RAW_DEATH_READ-RAW_NATIONAL_READ):.2f}")
print(f"R0_NATIONAL = {W_READ}*({RAW_NATIONAL_READ:+.5f}) + {1-W_READ:.2f}*({R_PRIOR:+.3f}) "
      f"= {R0_NATIONAL:+.5f}/wk  -> Rt proxy {rt(R0_NATIONAL):.4f}")
print(f"  (Gamma GI mean 15.3 d, sd 9.3 d; shape {GI_SHAPE:.3f} scale {GI_SCALE:.4f} d)")
print(f"R_INF_MU {R_INF_MU:+.3f} -> Rt proxy {rt(R_INF_MU):.4f}; Rt at the raw read "
      f"{rt(RAW_NATIONAL_READ):.4f}; halving time {math.log(2)/abs(R0_NATIONAL):.1f} weeks")
print()
print("=" * 78)
print("NUMBERS (medians and 90% intervals)")
print("=" * 78)
for k in range(4):
    for metric, nw_, cm in (("cases", newC[k], cumC[k]), ("deaths", newD[k], cumD[k])):
        qn, qc = q(nw_), q(cm)
        print(f"  +{k+1} {HORIZON_DATES[k]} ({BLOCK_LEN[k]}d) {metric:6s} new {qn[9]:8.1f} "
              f"[{qn[0]:7.1f},{qn[-1]:8.1f}]  width {100*(qn[-1]-qn[0])/qn[9]:5.1f}% of median"
              f" | cum {qc[9]:9.1f} [{qc[0]:9.1f},{qc[-1]:9.1f}]")
print("  implied reported deaths/cases on the medians: "
      + ", ".join(f"{q(newD[k])[9]/q(newC[k])[9]:.3f}" for k in range(4)))
print("  weekly-equivalent median flow per block: "
      + ", ".join(f"{q(newC[k])[9]*7/BLOCK_LEN[k]:.1f}" for k in range(4))
      + " cases | "
      + ", ".join(f"{q(newD[k])[9]*7/BLOCK_LEN[k]:.1f}" for k in range(4)) + " deaths")
print(f"  log sd of the +1 case block (from the 5th/95th): "
      f"{(math.log(q(newC[0])[-1])-math.log(q(newC[0])[0]))/(2*1.6449):.4f}"
      f"   deaths {(math.log(q(newD[0])[-1])-math.log(q(newD[0])[0]))/(2*1.6449):.4f}"
      f"   (series week-on-week log sd cases 0.0977, deaths 0.1035)")
print(f"  P(harmonisation inside the window) {P_HARM}; realised {harm_on.mean():.3f};"
      f"  P(holiday displacement) {P_HOL}; realised {hol_on.mean():.3f}")
for k in range(4):
    nh = newD[k][~harm_on]
    print(f"    deaths +{k+1} excluding harmonisation paths: median {np.percentile(nh,50):.0f} "
          f"90% [{np.percentile(nh,5):.0f}, {np.percentile(nh,95):.0f}]")
for k in (1, 2, 3):
    nh = newC[k][~hol_on]
    nhd = newD[k][~hol_on]
    print(f"    +{k+1} excluding holiday paths: cases median {np.percentile(nh,50):.0f} "
          f"(against {q(newC[k])[9]:.0f} overall); deaths {np.percentile(nhd,50):.0f} "
          f"(against {q(newD[k])[9]:.0f})")
q1 = q(newC[0])
q1d = q(newD[0])


def pctl(x, qs):
    if x <= qs[0]:
        return 5.0 * x / qs[0]
    if x >= qs[-1]:
        return 95.0
    for i in range(len(qs) - 1):
        if qs[i] <= x <= qs[i + 1]:
            return QLEVELS[i] + (x - qs[i]) / (qs[i + 1] - qs[i]) * (QLEVELS[i + 1] - QLEVELS[i])


B = BLOCK_LEN[0]
print(f"  SCENARIOS against the written +1 ({B}-day) case distribution:")
for nm, val in (("flat at the last observed week (452/wk)", LASTWK_C * B / 7),
                ("flat at the two-week mean (446/wk)", LAST2_C * B / 7),
                ("flat at the four-week mean (458.5/wk)", MEAN4_C * B / 7),
                ("flat at the robust median of the last 7 days (476/wk)", 476.0 * B / 7),
                ("flat at the 20%-trimmed mean of the last 7 days (450.8/wk)", 450.8 * B / 7),
                ("flat at the EWMA (439.7/wk)", RECENT_C * B / 7),
                ("the central path (LEVEL_C, R0_NATIONAL)",
                 LEVEL_C * B / 7 * math.exp(R0_NATIONAL * (B + 1) / 2 / 7)),
                ("last run's central level (460.6/wk) continuing", 460.6 * B / 7)):
    print(f"    '{nm}': block {val:.1f} -> percentile {pctl(val, q1):.1f}")
print(f"  SCENARIOS against the written +1 ({B}-day) DEATH distribution:")
for nm, val in (("flat at the last observed week (266/wk)", LASTWK_D * B / 7),
                ("flat at the previous week (276/wk)", 276.0 * B / 7),
                ("flat at the two-week mean (271/wk)", LAST2_D * B / 7),
                ("flat at the four-week mean (257.5/wk)", MEAN4_D * B / 7),
                ("flat at the EWMA (252.4/wk)", RECENT_D * B / 7),
                ("the central path (LEVEL_D, R0_NATIONAL+RHO_DRIFT_MU)",
                 LEVEL_D * B / 7 * math.exp(C_REF_DEATHS * (B + 1) / 2 / 7)),
                ("last run's central level (261.6/wk) continuing", 261.6 * B / 7)):
    print(f"    '{nm}': block {val:.1f} -> percentile {pctl(val, q1d):.1f}")
print()
print("=" * 78)
print("TURNING POINTS")
print("=" * 78)
print(f"  reference level cases {REF_C:.1f}/wk, deaths {REF_D:.1f}/wk; "
      f"C_cases {C_REF_CASES:+.5f}, C_deaths {C_REF_DEATHS:+.5f}; band +/-{TP_DELTA}")
print(f"  continued_trend set (cases) lg in [{C_REF_CASES-TP_DELTA:+.4f}, "
      f"{C_REF_CASES+TP_DELTA:+.4f}]; plateau is the sliver "
      f"({C_REF_CASES+TP_DELTA:+.4f}, {TP_DELTA:+.4f}], width {TP_DELTA-(C_REF_CASES+TP_DELTA):.4f}")
print(f"  continued_trend set (deaths) lg in [{C_REF_DEATHS-TP_DELTA:+.4f}, "
      f"{C_REF_DEATHS+TP_DELTA:+.4f}]; plateau sliver width "
      f"{TP_DELTA-(C_REF_DEATHS+TP_DELTA):.4f}")
for k in (0, 3):
    dk = DAYS_FROM_ANCHOR[k]
    print(f"  at +{k+1} the continued_trend band allows the weekly case flow "
          f"[{REF_C*math.exp((C_REF_CASES-TP_DELTA)*dk/7):.0f}, "
          f"{REF_C*math.exp((C_REF_CASES+TP_DELTA)*dk/7):.0f}]")
for metric in ("cases", "deaths"):
    for k in range(4):
        p, r, med_lg = tp_table[(metric, k)]
        lt = tp_latent[(metric, k)]
        print(f"  {metric:6s} +{k+1}  median lg {med_lg:+.4f}/wk | raw "
              + " ".join(f"{e[:4]}={p[e]:.3f}" for e in EVENTS)
              + " | written " + " ".join(f"{e[:4]}={r[e]:.2f}" for e in EVENTS))
        print(f"            latent-only: cont={lt[0]:.3f} plat={lt[1]:.3f} "
              f"peak={lt[2]:.3f} reac={lt[3]:.3f}")
for k in range(4):
    bnd = REF_C * math.exp((C_REF_CASES - TP_DELTA) * DAYS_FROM_ANCHOR[k] / 7.0)
    blk = bnd * BLOCK_LEN[k] / 7.0
    print(f"  cases +{k+1}: peak_decline boundary = weekly flow {bnd:.1f} = block {blk:.1f}; "
          f"mass of the written +{k+1} new distribution below it = {(newC[k] < blk).mean():.3f}")
for k in range(4):
    bnd = REF_D * math.exp((C_REF_DEATHS - TP_DELTA) * DAYS_FROM_ANCHOR[k] / 7.0)
    blk = bnd * BLOCK_LEN[k] / 7.0
    print(f"  deaths +{k+1}: peak_decline boundary = weekly flow {bnd:.1f} = block {blk:.1f}; "
          f"mass below it = {(newD[k] < blk).mean():.3f}")
print()
print("=" * 78)
print("SPILLOVER")
print("=" * 78)
print(f"  exposure-weighted zero-record weeks {EXPO_WEEKS:.2f}; "
      f"days of zero {(ANCHOR_DATE - LAST_NEIGHBOUR_CASE).days}; "
      f"DRC confirmed cases since {int(Ci(ANCHOR_DATE) - Ci(LAST_NEIGHBOUR_CASE))}")
print(f"  LAM_A {LAM_A:.5f}/wk, LAM_B {LAM_B:.5f}/wk -> LAM_ANY_TARGET {LAM_ANY_TARGET:.5f}/wk")
for nb in NEIGHBOURS:
    print(f"  {nb:26s} E {E_i[nb]:8.2f}  share {share[nb]/tot_share:.4f}  "
          f"lambda {LAM_I[nb]:.5f}/wk  Ituri share {S_i[nb]:.3f}  q_local {Q_i[nb]:.2f}"
          f"  imp {[round(p_imp[(nb,k)],3) for k in range(4)]}  loc +4 {p_loc[(nb,3)]:.3f}")
print(f"  ANY_NEIGHBOUR imported {[round(p_imp[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
print(f"  ANY_NEIGHBOUR local    {[round(p_loc[('ANY_NEIGHBOUR',k)],3) for k in range(4)]}")
for k in range(4):
    mx = max(p_imp[(nb, k)] for nb in NEIGHBOURS)
    sm = sum(p_imp[(nb, k)] for nb in NEIGHBOURS)
    print(f"    +{k+1} bounds imported: max {mx:.3f} <= ANY {p_imp[('ANY_NEIGHBOUR',k)]:.3f} "
          f"<= sum {min(1.0, sm):.3f}")
    mxl = max(p_loc[(nb, k)] for nb in NEIGHBOURS)
    sml = sum(p_loc[(nb, k)] for nb in NEIGHBOURS)
    print(f"    +{k+1} bounds local   : max {mxl:.3f} <= ANY {p_loc[('ANY_NEIGHBOUR',k)]:.3f} "
          f"<= sum {min(1.0, sml):.3f}")
print(f"  implied weekly all-neighbour hazard from the written +4: "
      f"{-math.log(1-p_imp[('ANY_NEIGHBOUR',3)])/(DAYS_FROM_ANCHOR[3]/7):.5f}/wk")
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
print(f"  implied true cumulative cases {ANCHOR_C/RHO_C_MED:,.0f}  "
      f"deaths {ANCHOR_D/RHO_D_MED_SIM:,.0f}")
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
print("written:", ", ".join(str((OUT / d_ / TAG)) for d_ in
                            ("numbers", "turning_points", "spread", "underreporting",
                             "future_underreporting")))
