#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-12-08 | anchor_date 2026-12-05 (a SATURDAY) | anchor 12 758 confirmed
cases / 6 332 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-12-08_full.csv                16 rows
  forecasts/all/turning_points/2026-12-08_full.csv         40 rows
  forecasts/all/spread/2026-12-08_full.csv                 80 rows
  forecasts/all/underreporting/2026-12-08_full.csv          6 rows
  forecasts/all/future_underreporting/2026-12-08_full.csv  18 rows

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-12-08.py` prints every in-repo number quoted there.
The level and growth inputs are RE-DERIVED FROM THE SERIES inside this script and asserted
against the diagnostics values, so no level number is typed in by hand.
No scipy in this image, so the incomplete-gamma CDF in section 8 is a series expansion /
continued fraction.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-12-08.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-12-08_full.csv"

RNG = np.random.default_rng(20261208)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 12, 8)
HORIZON_DATES = [dt.date(2026, 12, 13), dt.date(2026, 12, 20),
                 dt.date(2026, 12, 27), dt.date(2027, 1, 3)]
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
assert ANCHOR_DATE == dt.date(2026, 12, 5), ANCHOR_DATE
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
assert (ANCHOR_C, ANCHOR_D, ANCHOR_R) == (12758, 6332, 3596)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 8, 15, 22, 29
assert DAYS_FROM_ANCHOR == [8, 15, 22, 29]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 8, 7, 7, 7
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 12, 6)          # ONE DAY PAST the anchor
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

# cross-check against diagnostics_2026-12-08.py section 5
for got, want in ((FIT4_C, 459.2), (FIT5_C, 460.3), (MEAN4_C, 459.5), (LAST2_C, 468.5),
                  (RECENT_C, 473.67), (LASTWK_C, 440.0), (FIT4_D, 266.42), (FIT5_D, 268.66),
                  (MEAN4_D, 252.25), (LAST2_D, 261.0), (RECENT_D, 280.35), (LASTWK_D, 276.0)):
    assert abs(got - want) < 0.06, (got, want)

# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the anchor-aligned (SATURDAY) calendar:
#   453 (11-07), 456 (11-14), 445 (11-21), 497 (11-28), 440 (12-05) cases
#   220,          245,         242,         246,         276          deaths
# The 2026-12-01 run's +1 block (2026-11-30..2026-12-06) is 6 of 7 days observed: 392 cases
# and 250 deaths, i.e. a flat-extrapolated 457.3 cases (44.4th percentile of that run's +1
# distribution -- a good call) and 291.7 deaths (89.4th percentile -- a MISS on the low side).
# The case-level blend is therefore KEPT UNCHANGED (it has now scored 42nd, 86th and 44th on
# the last three runs and its structure was repaired only two weeks ago); the DEATH side is
# where this run does its work (2.2).
LEVEL_W = (0.16, 0.14, 0.12, 0.22, 0.18, 0.18)   # (fit4, fit5, mean4, last2wk, recent, lastweek)
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C + LEVEL_W[2] * MEAN4_C
           + LEVEL_W[3] * LAST2_C + LEVEL_W[4] * RECENT_C + LEVEL_W[5] * LASTWK_C)   # 460.58
LEVEL_D_BLEND = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D + LEVEL_W[2] * MEAN4_D
                 + LEVEL_W[3] * LAST2_D + LEVEL_W[4] * RECENT_D + LEVEL_W[5] * LASTWK_D)  # 268.07
# Robust cross-checks on LEVEL_C: the seven daily increments to the anchor are
# 48, 51, 58, 60, 66, 67, 90; their MEDIAN is 60/day = 420/wk and the 20%-trimmed mean is
# 60.4/day = 422.8/wk, i.e. BOTH BELOW LEVEL_C = 460.6 (last run both sat above it).  The gap
# is the single 90 of Saturday 5 December (43 Ituri against 15 the day before, on 20.3%
# positivity) which both robust estimators discard and which the 2-week mean (468.5), the
# 14-day flow (468.5/wk) and the 28-day flow (459.5/wk) all absorb.  LEVEL_C sits 4.7% above
# the last week and 9.7% above the robust median: that is the deliberate consequence of the
# rule adopted on 2026-12-01 -- do not let a short window move the level - and it is the rule
# that produced the 44th-percentile call this week.

# ---- 2.2  deaths per case and dispersion -----------------------------------
# THE STORY OF THE WEEK.  Reported deaths stepped up: daily increments 2026-11-30..12-05 are
# 40, 40, 47, 49, 31, 43 (41.7/day) against 35, 37, 39, 35, 47, 31, 26 (35.7/day) in the seven
# days before.  The anchor-aligned week carries 276 deaths against 246, and the reported
# death-to-case ratio reads 0.6273 (7d), 0.5571 (14d), 0.5490 (28d), 0.5820 (level ratio) and
# 0.4963 (published cumulative) -- a spread of 7% against 0.3% last run.
CFR_7D = block(ANCHOR_DATE, 7)[1] / block(ANCHOR_DATE, 7)[0]        # 0.62727
CFR_14D = block(ANCHOR_DATE, 14)[1] / block(ANCHOR_DATE, 14)[0]     # 0.55710
CFR_28D = block(ANCHOR_DATE, 28)[1] / block(ANCHOR_DATE, 28)[0]     # 0.54897
RHO0 = 0.50 * (LEVEL_D_BLEND / LEVEL_C) + 0.30 * CFR_14D + 0.20 * CFR_28D    # 0.56794
LEVEL_D = RHO0 * LEVEL_C            # 261.6/wk -- the model's death level AND the §3.2 reference
# Why this blend and not last run's 0.50 level-ratio + 0.50 28-day: the 28-day window now
# straddles the step, so a third of the weight is moved onto the 14-day read.  The result,
# 261.6/wk = 37.4 deaths/day, sits between the four-week base (252.25/wk) and the last week
# (276/wk) and 10% below the last SIX days (291.7/wk equivalent).  The step is treated as
# PART real and PART outcome-recording catch-up, on five dated in-repo observations:
#   (a) RECOVERIES jumped with deaths - 190 in the anchor week against 141, 182, 143, 116 in
#       the four before - and the outcome-unknown pool (cases - deaths - recoveries) FELL for
#       the first time in the record shown, 2 856 -> 2 830, after rising every week from 2 364
#       on 17 October.  A pure incidence rise cannot do that; an outcome-recording catch-up can.
#   (b) the step is present in BOTH main provinces, so it is not compositional: Ituri's weekly
#       deaths/cases went 91/197 = 0.462 -> 99/171 = 0.579 and North Kivu's 145/253 = 0.573 ->
#       168/253 = 0.664 (province cumulative series, sitreps N°187-205).
#   (c) it ran for five consecutive days (daily d/c 0.667, 0.690, 0.712, 0.731, 0.608 on
#       30 Nov - 4 Dec), so it is not one batch day.
#   (d) North Kivu's cumulative case fatality (56.8%) is well above Ituri's (47.4%) and North
#       Kivu is now 57.5% of the national weekly count, which supports a genuinely higher
#       forward ratio.
#   (e) the reported ratio is bounded above: the outcome-KNOWN ratio is 6 332/(6 332+3 596) =
#       0.6378, so a weekly d/c sustained near 0.63 would already be at the ceiling.
RHO0_SD = 0.080        # log sd on the anchor ratio (0.052 last run).  RAISED by half because
                       # the four reads now span 0.549-0.627 (+/-6.5% about 0.568) where last
                       # run they agreed to 0.3%.  90% band on the anchor ratio [0.498, 0.648].
L0_SD = 0.095          # log sd of the anchor level (0.090 last run).  Raised slightly: the
                       # week-on-week log sd fell (0.124 -> 0.113) but the level estimators now
                       # disagree by 12% between the robust median (420/wk) and the EWMA
                       # (473.7/wk), against 8% last run.

# ---- 2.3  composition: Ituri versus the extension --------------------------
# Provincial weekly confirmed cases rebuilt from the Ituri and North Kivu cumulative series in
# spread_summary.json (sitreps N°187-205) plus the per-day province splits in the national
# entry; both anchor-aligned weeks reconcile EXACTLY to the national series
# (197+253+38+9 = 497 and 171+253+14+2 = 440):
#   week to 2026-11-28  Ituri 197  North Kivu 253  Haut-Uele 38  Tshopo  9   national 497
#   week to 2026-12-05  Ituri 171  North Kivu 253  Haut-Uele 14  Tshopo  2   national 440
WK_I = (197.0, 171.0)
WK_E = (300.0, 269.0)       # North Kivu + Haut-Uele + Tshopo
assert WK_I[1] + WK_E[1] == LASTWK_C and WK_I[0] + WK_E[0] == weekly(1)[0]
COMP_READ_I = math.log(WK_I[1] / WK_I[0])        # -0.14154/week
COMP_READ_E = math.log(WK_E[1] / WK_E[0])        # -0.10907/week
LVL_I_RAW = 0.5 * WK_I[1] + 0.5 * (WK_I[0] + WK_I[1]) / 2
LVL_E_RAW = 0.5 * WK_E[1] + 0.5 * (WK_E[0] + WK_E[1]) / 2
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc                      # 180.0 / 280.6
COMP_SHRINK = 0.15     # 0.20 last run.  CUT, because the extension's -10.9% read is no longer
                       # a transmission signal: North Kivu, 94% of the extension, was EXACTLY
                       # flat (253 -> 253), and the whole of the fall is Haut-Uele 38 -> 14 and
                       # Tshopo 9 -> 2 in two provinces whose detection demonstrably failed
                       # inside the week -- Haut-Uele ran three of its 13 laboratories (23%) on
                       # 3 December and its point-of-entry completeness fell 82% -> 71%, and
                       # Tshopo sampled two of 19 validated suspected cases on 4 December,
                       # took no post-mortem swab at all that day and carried over all 12 of
                       # its safe-burial alerts.  Ituri's own -14.2% comes with a contact list
                       # that collapsed 17 568 -> 6 756 (-62%) in four days.

# ---- 2.4  national drift ----------------------------------------------------
# Eleven documented reads of the weekly growth rate (diagnostics §4): the three ratio reads,
# the four weekly log-linear fits and the four daily log-linear fits on the published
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
RAW_NATIONAL_READ = sum(READS_C) / len(READS_C)        # -0.00410/wk
RAW_DEATH_READ = sum(READS_D) / len(READS_D)           # +0.06500/wk
# The case reads say FLAT for the fifth week running.  The forward prior is WEAKENED from
# -0.020 to -0.018/week because the control evidence deteriorated inside the window even as
# the counts stayed flat: North Kivu's Ervebo stock fell to 523 doses on 1 December, 213 on
# 2 December and FOUR on 3 December (cumulative 7 495 vaccinated), and Haut-Uele had used
# 6 099 of its 6 100 doses by 2 December and stood at zero on 5 December before 4 000 new
# doses reached Durba on 4 December (80 vaccinated on 5 December); the national contact
# denominator fell 39 496 -> 28 319 (-28%) in four days, concentrated in Ituri (-62%); about
# half of investigated suspected cases stayed outside isolation on every day 1-5 December
# (280 of 531); and armed incursions scattered the population of two Haut-Uele health areas
# (Rungu, 1 Dec) with their listed contacts and community relays.  Against that: NO new health
# zone for two weeks (69 of 178 since 22 November), bed occupancy falling in both main
# provinces (North Kivu 718 -> 613 patients, Ituri 370 -> 312), the suspect-isolation census
# down 2 208 (21 Nov) -> 1 019 (5 Dec), and 100 motorcycles and five ambulances delivered to
# North Kivu on 2 December.
W_READ, R_PRIOR = 0.70, -0.018
R0_NATIONAL = W_READ * RAW_NATIONAL_READ + (1 - W_READ) * R_PRIOR     # -0.00827/week
_mbar = (LVL_I * COMP_READ_I + LVL_E * COMP_READ_E) / LEVEL_C
R_I_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_I - _mbar)           # -0.01124
R_E_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_E - _mbar)           # -0.00637
assert abs((LVL_I * R_I_MU + LVL_E * R_E_MU) / LEVEL_C - R0_NATIONAL) < 1e-12
R_SD = 0.048           # per-component uncertainty on the current drift
R_CLIP = 0.16          # |weekly drift| cap
R_INF_MU, R_INF_SD = -0.022, 0.042   # AR(1) relaxation target (-0.025 last run); raised toward
                                     # zero with R_PRIOR and for the same reasons.
R_PHI = 0.78           # weekly AR(1) pull toward R_INF (half-life ~2.8 weeks)
RW_SD = 0.036          # weekly innovation on the drift

P_CP = 0.46            # chance of a regime shift somewhere in the 29-day window (0.44)
CP_BRANCH_P = [0.36, 0.32, 0.32]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# Re-balanced from [0.40, 0.38, 0.22].  CONTROL is cut for the two provincial vaccine
# stock-outs above.  EXTENSION ESCALATION is cut because North Kivu was exactly flat this week
# (253 -> 253) after +12% last week and took no new health zone.  ITURI REBOUND is raised
# sharply, 0.22 -> 0.32, because Ituri's fall to 171 coincides with a 62% collapse of its own
# contact list in four days and ended with 43 cases on 5 December against 15 on 4 December on
# the week's highest positivity (20.3%) -- a fall that may be detection, not transmission.

ASC_SIG = 0.030        # /wk, persistent ascertainment random walk, cases (0.025 last run)
ASC_D_SIG = 0.026      # /wk, deaths (0.022).  Both raised: the contact denominator fell 28% in
                       # four days, Tshopo's sample collection collapsed on 4 December, Bas-Uele
                       # recorded 18 unauthorised isolation departures of 23 exits on 3 December
                       # and no burial or swab for its single death alert on 4 December, and on
                       # 5 December the response was refused access by the security services to
                       # a notified lifeless body at the Aero Matari military camp (Isiro).
RHO_DRIFT_MU = +0.006  # /wk on log rho.  The eleven death reads average +6.5%/week, but that
RHO_DRIFT_SD = 0.030   # CANNOT persist: a flat case curve with a weekly d/c growing at 6.5%/wk
RHO_CAP = 0.72         # would pass the outcome-known ceiling of 0.638 within three weeks.  The
RHO_FLOOR = 0.30       # read is therefore shrunk by a factor of ten to +0.6%/week and the
                       # effective ratio is clipped to [0.30, 0.72].  SD raised 0.012 -> 0.030
                       # because the direction of the ratio over four weeks (catch-up unwinding
                       # vs a genuinely higher forward CFR) is the single biggest open question
                       # in this run.
LAG_D = 5              # days by which the REPORTED death curve follows the REPORTED case curve.
                       # 63% of the cohort week's confirmed deaths are community deaths found by
                       # post-mortem swab (lag ~0 from the case's own detection, because the
                       # death IS the detection); the rest die about a week after confirmation.
                       # Renormalised per path so lamD(0) = rho * lamC(0) exactly.

# ---- 2.5  reporting / observation layer -------------------------------------
SIG_C, SIG_D = 0.060, 0.085    # one-off block observation noise (log sd at a 7-day block),
                               # raised from 0.058/0.085 and 0.080: the last seven daily case
                               # increments span 48-90 and the deaths 26-49.
P_DEFER, DEFER_LO, DEFER_HI = 0.13, 0.05, 0.22   # a slice of a block's reports slips forward.
                               # North Kivu's ambulance data were only 63% complete on
                               # 5 December (a strike at the Masereka transit centre plus five
                               # health zones missing) and it carried 65 burial alerts over to
                               # the next day on 2 December; Ituri carried 12 over on 5 December.
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.065, 0.04, 0.16
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.040, 0.04, 0.18
P_MISS = [0.04, 0.05, 0.10, 0.14]   # chance the horizon day itself carries no sitrep.  Base
MISS_LO, MISS_HI = 0.7, 1.0         # rate: EIGHT reporting-day gaps in 195 reporting days
                                    # (11 missing days in 206 calendar days = 5.3%), two of them
                                    # in the last 60 days.  +3 and +4 are RAISED because their
                                    # horizon days (27 December, 3 January) follow Christmas and
                                    # New Year: three of the eight gaps in the whole series fall
                                    # in the fortnight around Independence Day (2026-06-27 gap 2,
                                    # 2026-06-29 gap 2) and end-July (2026-07-30 gap 3).

# ---- the end-of-year holiday reporting depression ---------------------------
# Block +3 (21-27 December) contains Christmas and block +4 (28 December - 3 January) contains
# New Year.  In-repo precedent: the June/July public-holiday fortnights carry three of the
# series' eight reporting-day gaps and the 30 July sitrep arrived as a 3-day, 245-case batch.
# External method reference: Nsoesie et al., PLOS ONE 2015, treat "the 2-week period that
# covered New Year's Day" as the surveillance-disruption window for ILI, listing surveillance
# REPORTING alongside mixing and care-seeking as the affected channels.
P_HOL = 0.55
HOL3_LO, HOL3_HI = 0.02, 0.12   # share of block +3's reported flow displaced
HOL3_TO_NEXT = 0.50             # half of it lands in block +4, half beyond the window
HOL4_LO, HOL4_HI = 0.04, 0.18   # share of block +4's reported flow displaced into January

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N°169 (reporting day 30 Oct) published a national cumulative confirmed-death
# total of 5 372 incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314); N°170 reverted and every sitrep through N°205 of 5 December stays on
# the unharmonised base.  Both external trackers reproduce the in-repo series EXACTLY again:
# UKHSA week 48 gives 12 426 / 6 122 as of 30 November (the in-repo value to the unit) and
# ECDC's entry of 3 December gives 12 484 / 6 162 with data to 1 December, with Ituri at
# 8 320 / 3 932 -- the in-repo province figure for 1 December.  Thirty-six reporting days of
# non-occurrence would cut a constant hazard to ~0.014/week, but the window now contains the
# YEAR END, the natural occasion for an annual consolidation, so the net is a small rise.
HARM_STEP = 314.0
P_HARM = 0.08
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.22, 0.24, 0.26, 0.28]   # tilted to the LATER blocks for the year-end occasion
P_HARM_SPLIT = 0.40                       # absorbed over two consecutive blocks

# ---- 2.6  turning points ----------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/week counts as "no substantial change"
# The regime is classified against the model's CENTRAL anchor-week level and central current
# rate, not against each path's own anchor draw -- the convention introduced on 2026-11-10 and
# retained unchanged.  REF_D is the model's own anchor death flow RHO0 x LEVEL_C, not the
# six-term death blend, so that the central path starts exactly at the reference on both
# metrics (last run the two coincided; this run they differ by 2.4%).

# ---- 2.7  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda; its outbreak was declared over 27 Aug 2026
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior on the all-neighbour weekly
                                                   # hazard of >=1 confirmed case
PRESENCE_RATE = 0.120               # documented infectious presences in a land neighbour per
                                    # week: 2 in the 13 weeks to 2026-12-05 (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct) =
                                    # 0.154/wk, trimmed to 0.120 because both downstream chains
                                    # are closed (UKHSA week 48: Kenya no case since 19 October
                                    # with no transmission outside the cluster; Nigeria no
                                    # additional case) and Uganda's 1 November measures have now
                                    # been in force five weeks.
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.66                # weight on the zero-count posterior (0.65 last run; one more
                                    # week of zero in all nine neighbours - 167 days now)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province
PROV_FLOW = {                       # 2-week mean weekly confirmed cases + undetected floor
    "Ituri":     184.0 + UNDETECTED_FLOOR,     # (197 + 171)/2
    "NorthKivu": 253.0 + UNDETECTED_FLOOR,     # (253 + 253)/2  -- the largest component
    "HautUele":   26.0 + UNDETECTED_FLOOR,     # (38 + 14)/2
    "Tshopo":      5.5 + UNDETECTED_FLOOR,     # (9 + 2)/2
    "BasUele":     0.0 + UNDETECTED_FLOOR,
    "Ubangis":     0.0 + UNDETECTED_FLOOR,
    "SouthKivu":   0.0 + UNDETECTED_FLOOR,     # South Kivu is absent from the national alert
}                                              # table on every day 1-5 December and its
                                               # point-of-entry completeness is the country's
                                               # lowest (56%), so its zero stays weak evidence.
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local).
# The corridor weights are STATIC geography plus the DRC->Uganda passenger volumes in
# data/processed/README_bdbv2026_mobility_data.md; unchanged since the 2026-11-24 run.
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, 54% of them through
    # Mutwanga/Mpondwe and Kamango/Busunga (North Kivu) and 593/day through Mahagi/Goli (Ituri).
    # Multiplier held at 0.80: Uganda's 1 November measures are now five weeks old, but INSP
    # reports persistent security threats against health providers on the Butembo axis on 4 and
    # 5 December and an attempted sabotage of the Ngongolio health centre (Beni) on 1 December,
    # i.e. the corridor's DRC side is not getting tighter.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: raised 0.92 -> 0.95.  Haut-Uele, the province that fronts it, ran three of
    # its 13 laboratories (23%) on 3 December, its point-of-entry completeness fell from 82% to
    # 71% (12 of 17 points) on 5 December, an armed incursion emptied the Mambunga and Vube
    # health areas (Rungu) on 1 December and scattered their listed contacts and community
    # relays, and on 5 December the response team was REFUSED ACCESS by the security services to
    # a notified lifeless body at the Aero Matari point of control (Isiro), so that alert could
    # be neither investigated nor sampled.
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.95, 0.52),
    # CAR: held at 1.00.  Nord-Ubangi's GeneXpert was installed at Yakoma on 4 December but its
    # detection kits and reagents are still a pending request to WHO and IMA; Sud-Ubangi's
    # contact indicators were 'not available' on every day 1-5 December and its assessed private
    # facilities returned an infection-prevention score of 6% on 4 December.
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
# 6 332/12 758 = 0.4963; with the pending Ituri harmonisation 6 646/12 758 = 0.5209; 28-day
# 1 009/1 838 = 0.5490; 14-day 522/937 = 0.5571; last 7 days 276/440 = 0.6273; outcome-known
# 6 332/(6 332+3 596) = 0.6378 (an upper bound only, because recoveries are reported far later
# than deaths); 2 830 confirmed cases still have no recorded outcome.
CFR_OBS, CFR_OBS_CV = 0.550, 0.045    # 0.522 / 0.030 last run.  Moved up to just above the
                                      # 28-day read and just below the 14-day read; the 7-day
                                      # read of 0.627 is given little weight because one week of
                                      # outcome catch-up should not move a CUMULATIVE nowcast.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]; unchanged
RHO_D_MED, RHO_D_SIG = 0.665, 0.440         # logit-normal; RAISED 0.645 -> 0.665.  Reported
                                            # deaths rose 12% in a week while the community
                                            # share of confirmed deaths FELL 0.655 -> 0.623 and
                                            # recoveries rose 35%, i.e. the outcome side of the
                                            # death count caught up.  North Kivu's burials ran
                                            # 66/68, 78/80 and 74/80.  Against that: Tshopo took
                                            # NO post-mortem swab on 4 December and carried over
                                            # all 12 burial alerts; Bas-Uele's single death alert
                                            # on 4 December produced neither burial nor swab;
                                            # Ituri ran 62-86% burial completion with 11-19 swab
                                            # failures a day; one North Kivu body was neither
                                            # swabbed nor secured after community resistance on
                                            # 1 December; seven bodies intercepted in Ituri on
                                            # 3 December were moved without immediate swabbing;
                                            # and a body at the Aero Matari military camp could
                                            # not be reached at all on 5 December.
RHO_C_EXTRA = 0.11                          # extra log-sd on rho_C from the direct case-side
                                            # signals that do not run through the CFR identity:
                                            # the share of CASES first detected at death rose
                                            # 0.327 -> 0.391 in one week; the contact denominator
                                            # fell 28% nationally and 62% in Ituri; 280 of 531
                                            # investigated suspected cases stayed outside
                                            # isolation; Tshopo sampled two of 19 validated
                                            # suspects on 4 December; Bas-Uele recorded 18
                                            # unauthorised isolation departures of 23 exits on
                                            # 3 December; South Kivu is absent from the alert
                                            # table on every day of the window.

# ---- 2.9  late reporting ----------------------------------------------------
# Cohort: 2026-11-30 .. 2026-12-06.  The series ends 2026-12-05, so the LAST cohort day has no
# visible first reports at all -- the opposite of last run, when the series ended exactly at
# current_week_ending.  The shares below are read over the six cohort days that are present.
PM_SHARE_C = 0.400              # share of the case cohort first detected at death by
                                # post-mortem swab.  Reads: 158 community deaths / 392 cases
                                # over the six cohort days present = 0.4031; 172/440 = 0.3909
                                # over the full anchor-aligned week.  Up sharply from 0.327 last
                                # run -- the single most important late-reporting change,
                                # because this arm has a mean delay of 10.5 d against 4.2 d.
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 0.632            # community share of confirmed deaths over the six cohort days
                                # present (158/250); 172/276 = 0.6232 over the full week.
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.115, 0.130   # RAISED from 0.105/0.120.  Inside the cohort week:
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # Tshopo sampled two of 19 validated suspects and
                                              # took no post-mortem swab on 4 December, carrying
                                              # over all 12 safe-burial alerts; Haut-Uele ran
                                              # three of 13 laboratories on 3 December;
                                              # Nord-Ubangi's new GeneXpert at Yakoma still
                                              # awaits kits and reagents; North Kivu carried 65
                                              # burial alerts into the next day on 2 December and
                                              # Ituri 12 on 5 December; a strike at the Masereka
                                              # transit centre plus five silent health zones left
                                              # North Kivu's ambulance data 63% complete on
                                              # 5 December; and INSP records for 5 December that
                                              # delays in paying September and October bonuses
                                              # are causing GENERAL DEMOTIVATION of front-line
                                              # providers, with airtime and internet shortages
                                              # at points of control.
SCEN_SIG_C, SCEN_SIG_D = 0.34, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.27, 0.25, 0.90   # dragged-backlog scenario (0.25 last run)
# The +3 and +4 late-report weeks (21-27 December, 28 December - 3 January) fall in the holiday
# window, so the reporting TIME available in them is compressed on holiday scenarios.
LR_HOL_DAY = 20                 # cohort day index of 2026-12-20 (= horizon_week_ending +2)
LR_HOL_LO, LR_HOL_HI = 0.55, 0.90   # effective fraction of a normal reporting day after it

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
hol_f3 = np.where(hol_on, RNG.uniform(HOL3_LO, HOL3_HI, N), 0.0)
hol_f4 = np.where(hol_on, RNG.uniform(HOL4_LO, HOL4_HI, N), 0.0)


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
    # end-of-year holiday displacement: block +3 (Christmas week) sheds hol_f3, half of which
    # lands in block +4 and half in January; block +4 (New Year week) sheds hol_f4 into January.
    moved3 = hol_f3 * obs[2]
    obs[2] = obs[2] - moved3
    obs[3] = obs[3] + HOL3_TO_NEXT * moved3
    obs[3] = obs[3] * (1.0 - hol_f4)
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
# 8.  LATE REPORTING  (recent-week backfill; cohort 2026-11-30 .. 2026-12-06)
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
    A cohort member with onset/death on cohort day j (0 = 2026-11-30 ... 6 = 2026-12-06) has
    6 - j days of reporting time before current_week_ending; the primary event is taken at the
    middle of its day (Park et al. 2024: naive CDF differencing with an exactly known primary
    event is biased downward, so the half-day censoring offset is carried).
    Reporting time after LR_HOL_DAY (= 2026-12-20) is COMPRESSED on holiday scenarios."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)
    hol = RNG.random(n) < P_HOL
    holfrac = np.where(hol, RNG.uniform(LR_HOL_LO, LR_HOL_HI, n), 1.0)

    def eff(T):
        """effective elapsed reporting days at calendar day index T (per scenario)"""
        if T <= LR_HOL_DAY:
            return np.full(n, float(T))
        return LR_HOL_DAY + (T - LR_HOL_DAY) * holfrac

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
print("LEVEL INPUTS (re-derived from the series, asserted against diagnostics §5)")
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
print(f"case reads   : " + ", ".join(f"{x:+.5f}" for x in READS_C))
print(f"  mean {RAW_NATIONAL_READ:+.5f}")
print(f"death reads  : " + ", ".join(f"{x:+.5f}" for x in READS_D))
print(f"  mean {RAW_DEATH_READ:+.5f}  (shrunk to RHO_DRIFT_MU {RHO_DRIFT_MU:+.3f} on log rho)")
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
      f"   (series week-on-week log sd cases 0.1130, deaths 0.1093)")
print(f"  P(harmonisation inside the window) {P_HARM}; realised {harm_on.mean():.3f};"
      f"  P(holiday depression) {P_HOL}; realised {hol_on.mean():.3f}")
for k in range(4):
    nh = newD[k][~harm_on]
    print(f"    deaths +{k+1} excluding harmonisation paths: median {np.percentile(nh,50):.0f} "
          f"90% [{np.percentile(nh,5):.0f}, {np.percentile(nh,95):.0f}]")
for k in (2, 3):
    nh = newC[k][~hol_on]
    print(f"    cases +{k+1} excluding holiday paths: median {np.percentile(nh,50):.0f} "
          f"(against {q(newC[k])[9]:.0f} overall)")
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
for nm, val in (("flat at the last observed week (440/wk)", LASTWK_C * B / 7),
                ("flat at the two-week mean (468.5/wk)", LAST2_C * B / 7),
                ("flat at the four-week mean (459.5/wk)", MEAN4_C * B / 7),
                ("flat at the robust median of the last 7 days (420/wk)", 420.0 * B / 7),
                ("flat at the EWMA (473.7/wk)", RECENT_C * B / 7),
                ("flat at the last 8 observed days (504 in 8 d)", 504.0),
                ("the central path (LEVEL_C, R0_NATIONAL)",
                 LEVEL_C * B / 7 * math.exp(R0_NATIONAL * (B + 1) / 2 / 7)),
                ("last run's central level (466.0/wk) continuing", 466.0 * B / 7)):
    print(f"    '{nm}': block {val:.1f} -> percentile {pctl(val, q1):.1f}")
print(f"  SCENARIOS against the written +1 ({B}-day) DEATH distribution:")
for nm, val in (("flat at the last observed week (276/wk)", LASTWK_D * B / 7),
                ("flat at the last 6 days (41.67/day)", 250.0 / 6 * B),
                ("flat at the two-week mean (261/wk)", LAST2_D * B / 7),
                ("flat at the four-week mean (252.25/wk)", MEAN4_D * B / 7),
                ("the central path (LEVEL_D, R0_NATIONAL+RHO_DRIFT_MU)",
                 LEVEL_D * B / 7 * math.exp(C_REF_DEATHS * (B + 1) / 2 / 7)),
                ("last run's central level (243.9/wk) continuing", 243.9 * B / 7)):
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
