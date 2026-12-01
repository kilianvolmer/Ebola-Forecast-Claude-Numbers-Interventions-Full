#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-12-01 | anchor_date 2026-11-29 | anchor 12 366 confirmed cases /
6 082 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-12-01_full.csv                16 rows
  forecasts/all/turning_points/2026-12-01_full.csv         40 rows
  forecasts/all/spread/2026-12-01_full.csv                 80 rows
  forecasts/all/underreporting/2026-12-01_full.csv          6 rows
  forecasts/all/future_underreporting/2026-12-01_full.csv  18 rows

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-12-01.py` prints every in-repo number quoted there.
No scipy in this image, so the incomplete-gamma CDF in section 8 is a series expansion /
continued fraction.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-12-01.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-12-01_full.csv"

RNG = np.random.default_rng(20261201)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 12, 1)
HORIZON_DATES = [dt.date(2026, 12, 6), dt.date(2026, 12, 13),
                 dt.date(2026, 12, 20), dt.date(2026, 12, 27)]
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
assert ANCHOR_DATE == dt.date(2026, 11, 29), ANCHOR_DATE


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
assert (ANCHOR_C, ANCHOR_D) == (12366, 6082)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 7, 14, 21, 28
assert DAYS_FROM_ANCHOR == [7, 14, 21, 28]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 7, 7, 7, 7
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 11, 29)
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(7 * k) for k in range(1, 5)]
assert HORIZON_WEEK_ENDING == HORIZON_DATES


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the anchor-aligned (SUNDAY) calendar:
#   472 (11-01), 458 (11-08), 442 (11-15), 454 (11-22), 480 (11-29) cases
#   239,          228,         239,         239,         250          deaths
# The dip of 19-20 November (43 and 39 cases on 753 and 625 samples, 5.7% and 6.2% positive)
# did NOT persist: 21-29 November ran 59, 65, 69, 66, 68, 87, 78, 64, 48 with national
# positivity back at 7.8, 17.1, 13.6, 12.4, 13.5, 10.9, 12.1, 11.7 and 11.4%.  The 2026-11-24
# run read that dip as a 7% step down in level (421.1/wk) and the realised 9-day block came in
# at 604 cases, the 85.5th percentile of its +1 distribution -- i.e. the model ran LOW.  The
# level blend is therefore re-weighted AWAY from the "last three days" term that caused it and
# toward the week and the two-week mean, which have been the stable estimators all along.
FIT4_C, FIT5_C, MEAN4_C = 470.0, 463.3, 458.5   # 4-/5-week log-linear fit endpoints; 4-week mean
LAST2_C = 467.0                                  # mean of the last two anchor-aligned weeks
RECENT_C = 454.5    # exponentially weighted (half-life 3 d) mean of the last 10 daily increments
LASTWK_C = 480.0    # the last anchor-aligned week itself
FIT4_D, FIT5_D, MEAN4_D = 249.0, 245.5, 239.0
LAST2_D, RECENT_D, LASTWK_D = 244.5, 234.6, 250.0
LEVEL_W = (0.16, 0.14, 0.12, 0.22, 0.18, 0.18)   # (fit4, fit5, mean4, last2wk, recent, lastweek)
# Last run's weights were (0.18, 0.15, 0.07, 0.17, 0.27, 0.16) with the last element the LAST
# THREE DAYS.  That term is dropped: three days of a series whose day-of-week ratios span
# 0.956-1.097 and whose week-on-week log sd is 0.124 cannot establish a level, and it is what
# produced the 85.5th-percentile miss.  The replacement term is the last complete week.
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C + LEVEL_W[2] * MEAN4_C
           + LEVEL_W[3] * LAST2_C + LEVEL_W[4] * RECENT_C + LEVEL_W[5] * LASTWK_C)   # 466.04
LEVEL_D = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D + LEVEL_W[2] * MEAN4_D
           + LEVEL_W[3] * LAST2_D + LEVEL_W[4] * RECENT_D + LEVEL_W[5] * LASTWK_D)   # 243.90
# Robust cross-checks on LEVEL_C, both immune to the single 87 and the single 48: the MEDIAN of
# the seven daily increments to the anchor (48, 64, 66, 68, 69, 78, 87) is 68/day = 476/wk and
# the 20%-trimmed mean is 69.0/day = 483/wk.  LEVEL_C = 466 sits 2-3% BELOW both, i.e. the blend
# still leans slightly toward the four-week base of 458.5 rather than chasing the week.

# ---- 2.2  deaths per case and dispersion -----------------------------------
CFR_28D = 956.0 / 1834.0                                            # 0.52126
RHO0 = 0.50 * (LEVEL_D / LEVEL_C) + 0.50 * CFR_28D                  # 0.52232
# The reported death-to-case ratio has settled: 7-day 250/480 = 0.5208, 14-day 489/934 = 0.5236,
# 28-day 956/1834 = 0.5213, LEVEL_D/LEVEL_C = 0.5234.  All four within 0.3% of each other, so the
# level-ratio term is restored to an equal weight (0.45 last run, when the case curve had
# apparently turned first and the ratio was inflated to 0.5565).
RHO0_SD = 0.052        # log sd on the anchor ratio (0.058 last run; CUT because the four reads
                       # above now agree to 0.3%)
L0_SD = 0.090          # log sd of the anchor level (0.100 last run).  Cut, but only a little:
                       # the week-on-week log sd of the reported case series over the last 11
                       # weeks fell 0.1359 -> 0.1241 and the residual sd about the 8-week
                       # log-linear fit fell 0.0613 -> 0.0410, yet the level reads still disagree
                       # by 8% between the last week (480) and the EWMA of the last ten days
                       # (454.5).  Target: a +1 block log sd of ~0.12, i.e. just under the
                       # series' own week-on-week benchmark of 0.124.

# ---- 2.3  composition: Ituri versus the extension --------------------------
# Provincial cumulative confirmed-case series parsed from the Ituri and North Kivu entries of
# spread_summary.json (INSP sitreps N°187-199, reporting days 2026-11-17 .. 2026-11-29) plus the
# per-day province splits in the DRC country entry for 16-17 November.  Sunday weeks:
#   week to 2026-11-22  Ituri 199  North Kivu 227  Haut-Uele 27  Tshopo  1   national 454
#   week to 2026-11-29  Ituri 185  North Kivu 255  Haut-Uele 30  Tshopo 10   national 480
# The centre of gravity has moved: Ituri's share is 0.385, the lowest in the record, while North
# Kivu's Beni axis (Beni 28, 21, 12, 15 cases on 26-29 Nov) now carries 53% of the national
# count, and Kibirizi (North Kivu) became the 69th affected health zone on 22 November - the
# first new zone in weeks.
LVL_I_RAW = 0.5 * 185.0 + 0.5 * 192.0        # last week and the two-week mean
LVL_E_RAW = 0.5 * 295.0 + 0.5 * 275.0
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc                      # 185.5 / 280.5

# ---- 2.4  national drift ----------------------------------------------------
# Eleven documented reads of the weekly growth rate (diagnostics §4): the three ratio reads
# (7-on-7 +0.05569, 14-on-14 +0.01854, 28-on-28 -0.01263), the four weekly log-linear fits
# (4wk +0.01675, 5wk +0.00248, 6wk -0.01245, 8wk -0.00638) and the four daily log-linear fits on
# the published reporting-day increments (14d -0.02540, 17d +0.01480, 21d +0.00357, 28d -0.00129).
RAW_NATIONAL_READ = +0.00488        # simple mean of the eleven
# The reads say FLAT.  Two things are set against that: (a) a weak forward prior of -0.020/week
# that a six-month-old outbreak with 30 reporting laboratories, 35 000+ people vaccinated and
# rings now being opened in Ituri (21 of 26 on 29 Nov), Haut-Uele (6 on 29 Nov) and North Kivu
# (819 contacts vaccinated of 6 800) is more likely to be shrinking than growing -- a prior
# corroborated by WHO's own three-week read (1 369 confirmed cases in weeks 44-46 against 1 468
# in weeks 41-43, -6.7%, i.e. -2.3%/week) and by the 28-on-28 ratio read of -1.26%/week; and
# (b) Africa CDC's 15 November statement that the outbreak is "still not under control" with
# over 80% of new cases outside known contact lists, and CDC CFA's 2 November assessment that
# Scenario C (very large, sustained, still rising in places) is the most likely, which is why
# the prior is weak and not strong.
W_READ, R_PRIOR = 0.70, -0.020
R0_NATIONAL = W_READ * RAW_NATIONAL_READ + (1 - W_READ) * R_PRIOR     # -0.00258/week
COMP_READ_I = math.log(185.0 / 199.0)        # -0.07295/week
COMP_READ_E = math.log(295.0 / 255.0)        # +0.14571/week
COMP_SHRINK = 0.20     # 0.15 last run.  Raised slightly because for the first time the component
                       # read is corroborated by something other than the case counts: North Kivu
                       # carries the province's worst contact follow-up (67.8-77.0% all week),
                       # near-saturated suspect beds (83.2% on 27 Nov), the only new health zone,
                       # a recommendation to close private facilities that sequester suspects
                       # (Beni, 28 Nov) and a whole missing alert day (28 Nov) -- while Ituri's
                       # own contact denominator collapsed from 27 955 to 16 447.  It stays well
                       # below 1 because this read has flipped sign in three of the last five
                       # weeks.
_mbar = (LVL_I * COMP_READ_I + LVL_E * COMP_READ_E) / LEVEL_C
R_I_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_I - _mbar)           # -0.02891
R_E_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_E - _mbar)           # +0.01483
# construction pins the exposure-weighted mean of the component drifts to R0_NATIONAL exactly
assert abs((LVL_I * R_I_MU + LVL_E * R_E_MU) / LEVEL_C - R0_NATIONAL) < 1e-12
R_SD = 0.048           # per-component uncertainty on the current drift
R_CLIP = 0.16          # |weekly drift| cap
R_INF_MU, R_INF_SD = -0.025, 0.042   # AR(1) relaxation target (-0.035 last run).  Raised toward
                                     # zero because the realised four weeks have been flat, not
                                     # falling; -0.025/wk is an Rt proxy of 0.946.
R_PHI = 0.78           # weekly AR(1) pull toward R_INF (half-life ~2.8 weeks)
RW_SD = 0.036          # weekly innovation on the drift

P_CP = 0.44            # chance of a regime shift somewhere in the 28-day window
CP_BRANCH_P = [0.40, 0.38, 0.22]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# Extension escalation is raised 0.32 -> 0.38 and control cut 0.46 -> 0.40: North Kivu grew
# +12.3% week on week on the back of Beni, took the only new health zone of the month, missed a
# whole alert day and runs the country's worst contact follow-up, while the control branch keeps
# a large weight for the vaccination scale-up (North Kivu 4 828 -> 6 800 persons vaccinated in
# ten days, doses received 5 500 -> 7 500, contacts vaccinated 496 -> 819; mobile vaccination
# units launched in Mandima, Rwampara, Komanda and Tchomia on 23 Nov; 100% alert verification on
# 28 and 29 Nov; free-of-charge care launched in 14 Ituri health zones on 27 Nov).

ASC_SIG = 0.025        # /wk, persistent ascertainment random walk, cases
ASC_D_SIG = 0.022      # /wk, deaths (post-mortem swab coverage)
RHO_DRIFT_MU = 0.000   # /wk on log rho; the lag below carries the lead-lag effect
RHO_DRIFT_SD = 0.012
LAG_D = 5              # days by which the REPORTED death curve follows the REPORTED case curve.
                       # 62.8% of the cohort week's confirmed deaths are community deaths found
                       # by post-mortem swab (lag ~0 from the case's own detection, because the
                       # death IS the detection), the rest die about a week after confirmation,
                       # so the blended lag is ~0.63 x 0 + 0.37 x 7.5 = 2.8 d on the detection
                       # side and ~5 d once the swab-to-sitrep leg is added.  Renormalised per
                       # path so lamD(0) = rho * lamC(0) exactly.

# ---- 2.5  reporting / observation layer -------------------------------------
SIG_C, SIG_D = 0.058, 0.080    # one-off block observation noise (log sd at a 7-day block).
                               # Cut from 0.062/0.085: no 109-case batch this week; the largest
                               # single-day swing was 87 -> 78 -> 64 -> 48.
P_DEFER, DEFER_LO, DEFER_HI = 0.13, 0.05, 0.22   # a slice of a block's reports slips forward.
                               # North Kivu transmitted NO alert data on 28 November and
                               # returned on 29 November with 1 666 alerts (+47% national alert
                               # volume in one day) - a directly observed transfer, but smaller
                               # than the 17 November batch that set 0.14 last run.
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.060, 0.04, 0.16
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.032, 0.04, 0.18
P_MISS = [0.04, 0.06, 0.08, 0.10]   # chance the horizon Sunday itself carries no sitrep.  TWO
MISS_LO, MISS_HI = 0.7, 1.0         # gaps in the last 60 days (2026-10-09, 3 days; 2026-11-03,
                                    # 2 days) and NONE in the 26 days to the anchor.

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N°169 (reporting day 30 Oct) published a national cumulative confirmed-death total
# of 5 372 incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314); N°170 reverted to 5 103 and every sitrep since (through N°199 of
# 29 Nov) stays on the unharmonised base.  Two more external refusals this week: UKHSA week 47
# (updated 26 Nov) gives 11 762 / 5 775 at 20 Nov and ECDC (entry of 26 Nov) gives 12 021 /
# 5 904 at 24 Nov -- both IDENTICAL to the in-repo series on those dates.  Thirty reporting days
# of non-reappearance cut the forward hazard to ~0.017/week -> P ~ 0.07 over four weeks.
HARM_STEP = 314.0
P_HARM = 0.07
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.30, 0.27, 0.23, 0.20]
P_HARM_SPLIT = 0.40                       # absorbed over two consecutive blocks

# ---- 2.6  turning points ----------------------------------------------------
TP_DELTA = 0.045       # +/-4.5%/week counts as "no substantial change"
# The regime is classified against the model's CENTRAL anchor-week level and central current
# rate, not against each path's own anchor draw -- the convention introduced on 2026-11-10 and
# retained unchanged.

# ---- 2.7  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda; its outbreak was declared over 27 Aug 2026
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40   # lognormal prior on the all-neighbour weekly
                                                   # hazard of >=1 confirmed case
PRESENCE_RATE = 0.130               # documented infectious presences in a land neighbour per
                                    # week: 2 in the 12 weeks to 2026-11-29 (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct) =
                                    # 0.167/wk, trimmed to 0.130 because both downstream chains
                                    # are closed (Kenya's last patient discharged and last 11
                                    # contacts released 11 Nov, 42-day countdown from 12 Nov;
                                    # all 62 Nigerian contacts closed 13 Nov) and Uganda's
                                    # 1 November measures have now been in force four weeks.
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.65                # weight on the zero-count posterior (0.64 last run; one more
                                    # week of zero in all nine neighbours - 161 days now)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province
PROV_FLOW = {                       # 2-week mean weekly confirmed cases + undetected floor.
    "Ituri":     192.0 + UNDETECTED_FLOOR,     # (199 + 185)/2
    "NorthKivu": 241.0 + UNDETECTED_FLOOR,     # (227 + 255)/2  -- now the largest component
    "HautUele":   28.5 + UNDETECTED_FLOOR,     # (27 + 30)/2
    "Tshopo":      5.5 + UNDETECTED_FLOOR,     # (1 + 10)/2
    "BasUele":     0.0 + UNDETECTED_FLOOR,
    "Ubangis":     0.0 + UNDETECTED_FLOOR,
    "SouthKivu":   0.0 + UNDETECTED_FLOOR,     # FULL floor this run (half last run): the
}                                              # provincial episode closed 2026-05-29, but South
                                               # Kivu is absent from the national alert and
                                               # contact tables and its point-of-entry reporting
                                               # completeness is the country's lowest (56%, five
                                               # of nine points), so its zero is weak evidence.
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local).
# The corridor weights are STATIC geography plus the DRC->Uganda passenger volumes in
# data/processed/README_bdbv2026_mobility_data.md; they are unchanged from the 2026-11-24 run.
# What moves this week is PROV_FLOW above and two multipliers.
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, 54% of them through
    # Mutwanga/Mpondwe and Kamango/Busunga (North Kivu) and 593/day through Mahagi/Goli (Ituri).
    # Multiplier stays 0.80 for Uganda's 1 Nov measures (non-essential DRC nationals returned,
    # 21-day quarantine for returning Ugandans, no transit, a no-fly list for contacts); it is
    # NOT cut further because the Butuhe point of control has now been closed since 26 September
    # and because a contact of a confirmed case was validated at the Foner Kasindi control point
    # - the main Uganda crossing - on 23 November and referred to the Bulongo transit centre.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: raised 0.90 -> 0.92.  Haut-Uele, the province that fronts it, still had only
    # three of its 13 laboratories operational on 21, 22 and 25 November, point-of-entry
    # completeness of 57-81%, and on 29 November the two lifeless bodies intercepted at its
    # points of control were NEITHER swabbed NOR secured - a gap INSP itself flags as a critical
    # health-security gap.  Partly offset by two new points of control (Pont Kibali, Pont Nzoro,
    # 23 Nov) and the Aungba screening corridor, which is why the step is +0.02 and not more.
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.92, 0.52),
    # CAR: held at 1.00.  Nord-Ubangi still had 21-35 samples under analysis on 21 and 26 Nov and
    # nine in transport on 27 Nov; Sud-Ubangi transmitted no contact data on 27-29 Nov and
    # reports demotivated community relays and a providers' strike.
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
# 6 082/12 366 = 0.4918; including the pending Ituri harmonisation 6 396/12 366 = 0.5172;
# 28-day 956/1 834 = 0.5213; 14-day 489/934 = 0.5236; last 7 days 250/480 = 0.5208; 2 863
# confirmed cases have no recorded outcome and 1 194 suspected cases are in isolation at the
# anchor, so more deaths are pending.  The three recent-window reads now agree to 0.3%.
CFR_OBS, CFR_OBS_CV = 0.522, 0.030
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]
RHO_D_MED, RHO_D_SIG = 0.645, 0.455         # logit-normal; RAISED from 0.640.  Two movements,
                                            # both dated: the community share of confirmed deaths
                                            # FELL 0.656 -> 0.628 over the cohort week, and North
                                            # Kivu's post-mortem swabbing recovered sharply (5
                                            # bodies swabbed of 72 burials on 18 Nov; 92 burials
                                            # all swabbed on 26 Nov; 79 of 89 on 27 Nov).  Against
                                            # that, Ituri's swabbing stayed poor (51 of 73 bodies
                                            # on 21 Nov, 42 on 23 Nov, 9 on 25 Nov, 17 on 26 Nov,
                                            # 5 on 27 Nov, burial completion 52.8-72%), Haut-Uele
                                            # recorded repeated family refusals of swabbing (23,
                                            # 25, 29 Nov) and 0 of 2 bodies intercepted at its
                                            # crossings were swabbed on 29 Nov.  Net: +0.005 only.
RHO_C_EXTRA = 0.10                          # extra log-sd on rho_C from the direct case-side
                                            # signals that do not run through the CFR identity:
                                            # 43.7-52.3% of investigated suspects transferred to
                                            # isolation on 28-29 Nov, contact follow-up down to
                                            # 74.4% on 28 Nov (four consecutive daily falls, North
                                            # Kivu 67.8-77.0%), private facilities at Beni
                                            # sequestering suspects (28 Nov), unauthorised
                                            # departures from isolation in Bas-Uele without any
                                            # laboratory result, South Kivu unmonitored, and
                                            # samples taken from deaths testing positive about
                                            # twice as often as samples from living suspects.

# ---- 2.9  late reporting ----------------------------------------------------
PM_SHARE_C = 157.0 / 480.0      # 0.3271 of the case cohort is first detected at death by
                                # post-mortem swab: 157 community deaths among the 250 confirmed
                                # deaths of 23-29 Nov, against 480 confirmed cases in the week.
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 157.0 / 250.0    # 0.628 of confirmed deaths are community deaths (0.6459 last
                                # run); INSP's own daily splits 22/13, 18/19, 25/14, 25/10,
                                # 32/15, 21/10, 14/12 over 23-29 November.
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.105, 0.120   # RAISED from 0.095/0.110.  Inside the cohort week
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # (23-29 Nov): Ituri had 65 of 231 samples still
                                              # under analysis on 27 Nov and the results of its
                                              # 73 death samples "remained to be specified" on
                                              # 26 Nov; Bas-Uele had 37 samples under analysis on
                                              # 25 Nov and publishes internally inconsistent
                                              # lines; Nord-Ubangi had 21 under analysis on
                                              # 26 Nov and nine still in transport on 27 Nov;
                                              # Tshopo's Ebola sample-transport circuit was
                                              # disrupted on 22-23 Nov by the withdrawal of its
                                              # dedicated vehicle; Haut-Uele ran three of 13
                                              # laboratories; North Kivu transmitted no alert
                                              # data at all on 28 Nov; and INSP lists poor
                                              # network coverage delaying the upward transmission
                                              # of surveillance data as a national bottleneck on
                                              # 29 Nov.
SCEN_SIG_C, SCEN_SIG_D = 0.34, 0.35
P_DRAG, DRAG_LO, DRAG_HI = 0.25, 0.25, 0.90   # dragged-backlog scenario (0.24 last run)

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
# The CSV carries 3 decimal places, so the Frechet bounds max_i p_i <= ANY <= min(1, sum_i p_i)
# are re-imposed on the ROUNDED per-neighbour values before ANY is written: with hazards of
# 2e-4 .. 2.5e-2/week, rounding nine neighbours to 3 dp can move the sum by up to 0.0045, which
# at +2 is larger than the positive-dependence gap itself.  Clipping is applied to the rounded
# ANY, then the running maximum restores monotonicity (both bounds are non-decreasing in k, so
# the clip survives it), then local is capped by imported.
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
# 8.  LATE REPORTING  (recent-week backfill; cohort 2026-11-23 .. 2026-11-29)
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
    A cohort member with onset/death on cohort day j (0 = 2026-11-23 ... 6 = 2026-11-29) has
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
print(f"LEVEL_C {LEVEL_C:.2f}/wk ({LEVEL_C/7:.2f}/day)   LEVEL_D {LEVEL_D:.2f}/wk   RHO0 {RHO0:.5f}")
print(f"LVL_I {LVL_I:.2f}  LVL_E {LVL_E:.2f}  R_I_MU {R_I_MU:+.5f}  R_E_MU {R_E_MU:+.5f}"
      f"  (exposure-weighted mean {(LVL_I*R_I_MU+LVL_E*R_E_MU)/LEVEL_C:+.5f})")
print(f"RAW_NATIONAL_READ {RAW_NATIONAL_READ:+.5f}  R_PRIOR {R_PRIOR:+.3f}  W_READ {W_READ}")
print(f"R0_NATIONAL {R0_NATIONAL:+.5f}/wk  -> Rt proxy {rt(R0_NATIONAL):.4f}"
      f"   (Gamma GI mean 15.3 d, sd 9.3 d; shape {GI_SHAPE:.3f} scale {GI_SCALE:.4f} d)")
print(f"R_INF_MU {R_INF_MU:+.3f} -> Rt proxy {rt(R_INF_MU):.4f}")
print(f"doubling/halving time at R0_NATIONAL: {math.log(2)/abs(R0_NATIONAL):.1f} weeks")
print(f"Rt proxy at the raw read {RAW_NATIONAL_READ:+.5f}: {rt(RAW_NATIONAL_READ):.4f}")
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
print(f"  log sd of the +1 case block (from the 5th/95th): "
      f"{(math.log(q(newC[0])[-1])-math.log(q(newC[0])[0]))/(2*1.6449):.4f}"
      f"   (series week-on-week log sd 0.1241)")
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
for nm, val in (("flat at the last observed week (480/wk)", 480.0 * B / 7),
                ("flat at the two-week mean (467/wk)", 467.0 * B / 7),
                ("flat at the four-week mean (458.5/wk)", 458.5 * B / 7),
                ("flat at the last 3 days (190/3 per day)", 190.0 / 3 * B),
                ("the central path (LEVEL_C, R0_NATIONAL)",
                 LEVEL_C * B / 7 * math.exp(R0_NATIONAL * (B + 1) / 2 / 7)),
                ("the 7-on-7 read +5.57%/wk continuing from 480",
                 480.0 * B / 7 * math.exp(0.05569 * (B + 1) / 2 / 7)),
                ("last run's central level (421.1/wk) continuing", 421.1 * B / 7)):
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
for k in (0, 3):
    dk = DAYS_FROM_ANCHOR[k]
    print(f"  at +{k+1} the continued_trend band allows the weekly flow "
          f"[{REF_C*math.exp((C_REF_CASES-TP_DELTA)*dk/7):.0f}, "
          f"{REF_C*math.exp((C_REF_CASES+TP_DELTA)*dk/7):.0f}] cases")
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
# the peak_decline boundary read straight off the written Numbers quantiles
for k in range(4):
    bnd = REF_C * math.exp((C_REF_CASES - TP_DELTA) * DAYS_FROM_ANCHOR[k] / 7.0)
    blk = bnd * BLOCK_LEN[k] / 7.0
    print(f"  cases +{k+1}: peak_decline boundary = weekly flow {bnd:.1f} = block {blk:.1f}; "
          f"mass of the written +{k+1} new distribution below it = "
          f"{(newC[k] < blk).mean():.3f}")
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
