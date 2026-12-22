#!/usr/bin/env python3.13
"""
Combined forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date 2026-12-22 | anchor_date 2026-12-18 (a FRIDAY) | anchor 13 566 confirmed
cases / 6 800 confirmed deaths.  One shared frame, one set of Monte-Carlo paths, five CSVs:

  forecasts/all/numbers/2026-12-22_full.csv                16 rows
  forecasts/all/turning_points/2026-12-22_full.csv         40 rows
  forecasts/all/spread/2026-12-22_full.csv                 80 rows
  forecasts/all/underreporting/2026-12-22_full.csv          6 rows
  forecasts/all/future_underreporting/2026-12-22_full.csv  18 rows

THE ONE STRUCTURAL CHANGE THIS RUN.  data/processed/DRC_numerical_data_daily.csv carries a
2026-12-19 row whose confirmed case and death cells are EMPTY, so the spec's anchor_date is
2026-12-18.  But data/spread-summaries/spread_summary.json records INSP situation report N 219
for the reporting day of 19 December 2026 -- 71 new confirmed cases, 43 confirmed deaths,
cumulative 13 637 / 6 843 -- and 13 566 + 71 = 13 637, 6 800 + 43 = 6 843.  That day is the
FIRST day of the +1 block, so it is carried as an OBSERVED day (with a small revision noise)
and every level / growth / ratio read is taken at OBS_END = 2026-12-19.  The CSV frame keeps
anchor_date = 2026-12-18 and anchor = 13 566 / 6 800 exactly as the spec requires.

Every judgement call is a NAMED CONSTANT in section 2 with the evidence that sets it in the
comment beside it; `diagnostics_2026-12-22.py` prints every in-repo number quoted there.
The level and growth inputs are RE-DERIVED FROM THE SERIES inside this script and asserted
against the diagnostics values, so no level number is typed in by hand.
No scipy in this image, so the incomplete-gamma CDF in section 8 is a series expansion /
continued fraction.

Run:  /usr/local/bin/python3.13 forecasts/all/scripts/all_forecast_2026-12-22.py
"""
from __future__ import annotations
import csv, math, bisect, datetime as dt
from pathlib import Path
import numpy as np

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "forecasts/all"
TAG = "2026-12-22_full.csv"

RNG = np.random.default_rng(20261222)
N = 250_000        # latent daily paths (numbers / turning points / spillover)
N_UR = 400_000     # underreporting draws
N_LR = 120_000     # late-reporting delay scenarios

# ============================================================================
# 1.  SHARED FRAME  (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 12, 22)
HORIZON_DATES = [dt.date(2026, 12, 27), dt.date(2027, 1, 3),
                 dt.date(2027, 1, 10), dt.date(2027, 1, 17)]
COUNTRY = "DRC"
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = (v or "").strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}

ANCHOR_DATE = max(d for d in C if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)
assert ANCHOR_DATE == dt.date(2026, 12, 18), ANCHOR_DATE
assert ANCHOR_DATE.strftime("%a") == "Fri"

# ---- the in-repo sitrep fill (spread_summary.json, INSP N 219, reporting day 2026-12-19) ---
OBS_END = dt.date(2026, 12, 19)
OBS_NEW_C, OBS_NEW_D = 71, 43            # "71 new confirmed cases ... 43 confirmed deaths"
assert C[OBS_END] is None and D[OBS_END] is None        # blank in the processed CSV
assert C[ANCHOR_DATE] + OBS_NEW_C == 13637              # the sitrep's own cumulative
assert D[ANCHOR_DATE] + OBS_NEW_D == 6843
Cx, Dx = dict(C), dict(D)
Cx[OBS_END] = C[ANCHOR_DATE] + OBS_NEW_C
Dx[OBS_END] = D[ANCHOR_DATE] + OBS_NEW_D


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


Ci, Di, Ri = _interp(Cx), _interp(Dx), _interp(R)
ANCHOR_C, ANCHOR_D = int(Ci(ANCHOR_DATE)), int(Di(ANCHOR_DATE))
ANCHOR_R = int(Ri(ANCHOR_DATE))
assert (ANCHOR_C, ANCHOR_D, ANCHOR_R) == (13566, 6800, 3815)

DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]        # 9, 16, 23, 30
assert DAYS_FROM_ANCHOR == [9, 16, 23, 30]
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [DAYS_FROM_ANCHOR[i] - DAYS_FROM_ANCHOR[i - 1]
                                     for i in range(1, 4)]                # 9, 7, 7, 7
# block +1 is 9 days (2026-12-19 .. 2026-12-27); its FIRST day is observed, so only 8 of them
# are simulated forward from OBS_END.
FWD_LEN = [BLOCK_LEN[0] - 1] + BLOCK_LEN[1:]                              # 8, 7, 7, 7
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING == dt.date(2026, 12, 20)        # TWO days past the anchor
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(7 * k) for k in range(1, 5)]
assert HORIZON_WEEK_ENDING == HORIZON_DATES


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


# ---- level / growth inputs RE-DERIVED from the series, anchored at OBS_END ----------------
def block(end, n):
    return wk(Ci, end, n), wk(Di, end, n)


def weekly(i):
    """(cases, deaths) in the OBS_END-aligned week ending i weeks before OBS_END."""
    return block(OBS_END - dt.timedelta(7 * i), 7)


def _fit(nw):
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
LAST2_C, LAST2_D = block(OBS_END, 14)[0] / 2.0, block(OBS_END, 14)[1] / 2.0
LASTWK_C, LASTWK_D = weekly(0)

# EWMA (half-life 3 days) of the last ten published daily increments, x7
_rep = sorted(d for d in Cx if Cx[d] is not None)
_inc = {}
for a, b in zip(_rep, _rep[1:]):
    g = (b - a).days
    for j in range(g):
        _inc[b - dt.timedelta(g - 1 - j)] = ((Cx[b] - Cx[a]) / g, (Dx[b] - Dx[a]) / g)
_nc = _nd = _w = 0.0
for i in range(10):
    d = OBS_END - dt.timedelta(i)
    w_ = 0.5 ** (i / 3.0)
    _nc += w_ * _inc[d][0]
    _nd += w_ * _inc[d][1]
    _w += w_
RECENT_C, RECENT_D = _nc / _w * 7.0, _nd / _w * 7.0

# cross-check against diagnostics_2026-12-22.py section 3
for got, want in ((FIT4_C, 425.04), (FIT5_C, 435.84), (MEAN4_C, 454.00), (LAST2_C, 439.50),
                  (RECENT_C, 432.08), (LASTWK_C, 427.00), (FIT4_D, 256.02), (FIT5_D, 259.94),
                  (MEAN4_D, 258.25), (LAST2_D, 255.50), (RECENT_D, 243.84), (LASTWK_D, 245.00)):
    assert abs(got - want) < 0.06, (got, want)

# ============================================================================
# 2.  PARAMETERS  (every judgement call, with the evidence that sets it)
# ============================================================================
# ---- 2.1  anchor level -----------------------------------------------------
# Weekly reported confirmed totals on the OBS_END-aligned (SATURDAY) calendar:
#   456 (11-14), 445 (11-21), 497 (11-28), 440 (12-05), 452 (12-12), 427 (12-19) cases
#   245,          242,         246,         276,         266,         245          deaths
# SCORE OF THE 2026-12-15 RUN.  Its +1 block (2026-12-12..2026-12-20) is 7 of 8 days observed
# at 427 cases and 245 deaths, i.e. a flat-extrapolated 488.0 against a median of 510 (34.3rd
# percentile) and 280.0 against 302 (30.0th).  BOTH metrics landed low, and so did every other
# run's block that covered the same week (2026-12-08 +2: 30.9 / 33.3; 2026-12-01 +3: 34.2 /
# 50.6).  The reason is DATED AND NAMED: a strike of the response providers in the Beni, Oicha
# and Mabalako health zones of North Kivu ran from 14 December and was LIFTED THE EVENING OF
# 17 DECEMBER (npi_summary.json / context_summary.json).  Daily confirmations were 68, 46, 53,
# 48 on 14-17 December (53.75/day = 376.2/wk) against 64.57/day = 452.0/wk in the pre-strike
# week and 72.00/day = 504.0/wk on 18-19 December after it was lifted.  The level machinery is
# therefore kept STRUCTURALLY UNCHANGED -- six runs of +1 case percentiles now read 30.7, 42.1,
# 85.5, 57.1, 47.9, 34.3 (mean 49.6) and deaths 43.0, 40.0, 70.0, 92.2, 53.3, 30.0 (mean 54.8),
# so there is no systematic bias to repair -- and the strike enters through ONE named growth
# correction (2.4) and one named deaths-only backlog term (2.5), not through the weights.
LEVEL_W = (0.16, 0.14, 0.12, 0.22, 0.18, 0.18)   # (fit4, fit5, mean4, last2wk, recent, lastweek)
LEVEL_C = (LEVEL_W[0] * FIT4_C + LEVEL_W[1] * FIT5_C + LEVEL_W[2] * MEAN4_C
           + LEVEL_W[3] * LAST2_C + LEVEL_W[4] * RECENT_C + LEVEL_W[5] * LASTWK_C)   # 434.83
LEVEL_D_BLEND = (LEVEL_W[0] * FIT4_D + LEVEL_W[1] * FIT5_D + LEVEL_W[2] * MEAN4_D
                 + LEVEL_W[3] * LAST2_D + LEVEL_W[4] * RECENT_D + LEVEL_W[5] * LASTWK_D)  # 252.55
# Robust cross-checks on LEVEL_C: the seven daily increments to OBS_END are
# 46, 48, 53, 68, 68, 71, 73; their MEDIAN is 68/day = 476.0/wk and the 20%-trimmed mean is
# 61.6/day = 431.2/wk.  The six blend estimators span only 425.0-454.0 (6.8%) -- TIGHTER than
# last week's 8% -- but that narrowness is SPURIOUS, because all six load on the same
# strike-contaminated week.  The honest spread is the daily one: 376.2/wk (strike days) to
# 504.0/wk (the two days after it was lifted), a 34% range.  That is why L0_SD goes UP.
L0_SD = 0.094          # log sd of the anchor level (0.088 last run).  RAISED for the reason
                       # just given, even though the blend estimators converged: the week's
                       # own daily increments disagree by a third from end to end, and the
                       # 2-week total (879 cases = 439.5/wk), which spans both the strike and
                       # its catch-up and is therefore strike-neutral, sits 1.1% ABOVE the
                       # blend.  The blend is left where the data put it; the width carries
                       # the doubt.

# ---- 2.2  deaths per case and dispersion -----------------------------------
# Reads at OBS_END: 7d 245/427 = 0.57377, 14d 511/879 = 0.58134, 28d 1 033/1 816 = 0.56883,
# level-ratio 0.58080, published cumulative 6 843/13 637 = 0.50180, outcome-known
# 6 843/(6 843+3 849) = 0.64001.  The four FLOW reads now span only +/-1.1% about 0.5786,
# against +/-4% last run: the December death step has been absorbed into the base.
CFR_7D = block(OBS_END, 7)[1] / block(OBS_END, 7)[0]        # 0.57377
CFR_14D = block(OBS_END, 14)[1] / block(OBS_END, 14)[0]     # 0.58134
CFR_28D = block(OBS_END, 28)[1] / block(OBS_END, 28)[0]     # 0.56883
RHO0 = 0.50 * (LEVEL_D_BLEND / LEVEL_C) + 0.30 * CFR_14D + 0.20 * CFR_28D    # 0.57857
LEVEL_D = RHO0 * LEVEL_C            # 251.6/wk -- the model's death level AND the 3.2 reference
# The formula is UNCHANGED for the third run running.  What the week adds:
#   (a) the outcome pool kept growing (2 891 -> 2 945) on 128 weekly recoveries against 125,
#       so there is still no outcome-recording catch-up distorting the death flow;
#   (b) the ratio stopped moving: 0.627 -> 0.588 -> 0.574 on the weekly read, and the 7-day
#       read is BELOW the 14-day for the second week running;
#   (c) composition keeps pushing the other way: North Kivu, whose cumulative case fatality is
#       the country's highest (57.0-57.2% on 13-19 December per the INSP sitreps), is now
#       287 of the 427 weekly cases (67.4%) against 59.7% last week.
RHO0_SD = 0.063        # log sd on the anchor ratio (0.070 last run).  CUT, because the four
                       # ratio reads converged to +/-1.1%; NOT cut further because the week's
                       # daily d/c still ranges 0.452-0.696 and the week-on-week death log sd
                       # ROSE 0.1035 -> 0.1078.  90% band on the anchor ratio [0.522, 0.641].

# ---- 2.3  composition: Ituri versus the extension --------------------------
# Provincial weekly confirmed cases rebuilt from the per-day province splits in the national
# entry of spread_summary.json (sitreps N 213-219); the week reconciles to 426 against the
# national series' 427 (the 13 December sitrep prints 67 new cases where the cumulative moves
# by 68, a one-case reclassification):
#   week to 2026-12-12  Ituri 170  North Kivu 270  Haut-Uele 11  Tshopo 1   national 452
#   week to 2026-12-19  Ituri 133  North Kivu 287  Haut-Uele  6  Tshopo 0   national 427
WK_I = (170.0, 133.0)
WK_E = (282.0, 293.0)       # North Kivu + Haut-Uele + Tshopo
COMP_READ_I = math.log(WK_I[1] / WK_I[0])        # -0.24545/week  (Ituri down 21.8%)
COMP_READ_E = math.log(WK_E[1] / WK_E[0])        # +0.03827/week  (North Kivu alone +6.11%)
LVL_I_RAW = 0.5 * WK_I[1] + 0.5 * (WK_I[0] + WK_I[1]) / 2
LVL_E_RAW = 0.5 * WK_E[1] + 0.5 * (WK_E[0] + WK_E[1]) / 2
_sc = LEVEL_C / (LVL_I_RAW + LVL_E_RAW)
LVL_I, LVL_E = LVL_I_RAW * _sc, LVL_E_RAW * _sc                      # 143.0 / 291.8
COMP_SHRINK = 0.15     # 0.22 last run.  CUT BACK, because this week's component read is partly
                       # a DETECTION read -- the mirror image of last week's, when it was a
                       # clean transmission read and the shrink was raised.  Ituri's -21.8% is
                       # NOT corroborated by its own surveillance: its contact-follow-up table
                       # covered "only 12 health zones and excluding Bunia and Rwampara" on
                       # 18 December and 14 health zones "still excluding Bunia" on 19 December
                       # -- Bunia being one of its largest zones; its post-mortem swab failures
                       # jumped to nine of 71 (12%) on 18 December and nine of 68 on 19 December
                       # against three of 73 (4%) on 16 December; two mining-landslide deaths at
                       # its crossings could not be swabbed (15 December); insecurity blocks the
                       # response around the cases at Teturi (Mambasa, 13 December); and its
                       # contacts under follow-up swung 8 600 -> 4 658 -> 8 872 -> 4 027 -> 6 531
                       # across the week.  North Kivu's +6.1% IS corroborated (third consecutive
                       # rise, 90-93% suspect-bed occupancy, Beni dominating every daily
                       # hotspot list), so the tilt keeps its sign; the shrink carries the doubt.

# ---- 2.4  national drift ----------------------------------------------------
RATIO_READS_C = [math.log(block(OBS_END, n)[0]
                          / block(OBS_END - dt.timedelta(n), n)[0]) / (n / 7)
                 for n in (7, 14, 28)]


def _daily_fit(nd):
    pts = [(-(OBS_END - d).days, _inc[d]) for d in _inc if 0 <= (OBS_END - d).days < nd]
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
READS_D = ([math.log(block(OBS_END, n)[1]
                     / block(OBS_END - dt.timedelta(n), n)[1]) / (n / 7) for n in (7, 14, 28)]
           + [FIT4_SD, FIT5_SD, FIT6_SD, FIT8_SD] + [f[1] for f in DAILY_FITS])
RAW_NATIONAL_READ = sum(READS_C) / len(READS_C)        # -0.03216/wk
RAW_DEATH_READ = sum(READS_D) / len(READS_D)           # -0.03025/wk
# THE STRIKE CORRECTION, derived rather than asserted.  Three of the eleven case reads are
# strongly contaminated by the 14-17 December provider strike:
#   * the 7-on-7 ratio read.  The strike-neutral counterfactual for the anchor week is the
#     2-week total, 879/2 = 439.5/wk, which spans both the strike and its catch-up; that would
#     make the read ln(439.5/452) = -0.02803 instead of -0.05690, i.e. +0.02887.
#   * the 14- and 17-increment daily log-linear fits (-0.06620 and -0.06464), whose slope is
#     driven by the same four depressed days sitting between two high pre-strike days and two
#     high post-strike ones; a correction of the same order (+0.03) applies to each.
# Spread over eleven reads: (0.02887 + 0.03 + 0.03)/11 = +0.0081/wk.
STRIKE_READ_ADJ = +0.008
W_READ, R_PRIOR = 0.70, -0.018
# R_PRIOR is HELD at -0.018/week for the third run.  FOR a stronger prior: the strike was
# lifted on the evening of 17 December and contact follow-up turned immediately (73.5% on
# 17 Dec -> 77.8% -> 78.9%, North Kivu 67.6% -> 72.9% -> 75.7%); a 4 000-dose Ervebo
# RESUPPLY reached North Kivu on 18 December (doses received 10 500 -> 14 500, 3 856
# remaining at 19 December) after the province had been down to 242 doses, and the TUMAINI
# vaccination project was launched at Beni on 19 December; 19 health zones have passed 42 days
# without a confirmed case and Nord-Ubangi is 5 days short of the threshold; no new health zone
# has been affected since 22 November (69 of 178, 38.8%, every day of the window); Ituri fell
# 21.8%.  AGAINST: North Kivu rose for a third week and is now 67.4% of the national count,
# with Beni heading every daily hotspot list; the Beni health zone saw only 32% of its contacts
# on 17 December and 55% on 19 December, with 1 341 contacts LOST TO FOLLOW-UP for more than
# 72 hours -- future cases that are not under observation; a 'ville morte' shutdown on
# 16 December left seven ambulance calls unanswered at Beni, with demonstrations, escapes from
# the treatment centre and refusals of decontamination, transfer and investigation; MSF
# announced it will cease activities in the Yakoma and Wapinda health zones of Nord-Ubangi
# after 31 December; Haut-Uele's Ervebo stock is at ZERO; the Rungu health zone saw 12 of its
# 131 contacts (9.2%) on 18 December, 119 having fled armed exactions; the investigation rate
# of validated suspected cases fell from 97.2% (16 Dec) to 79.6-82.6%.  WHO's published
# expectation of a surge in Ituri (8 December) still stands.  No pharmaceutical effect is
# carried explicitly: WHO states that no approved vaccine or specific treatment exists for
# Bundibugyo virus disease, the Ervebo deployment here is investigational/compassionate, and
# with a ~15-day generation interval almost none of an 18 December resupply can reach REPORTED
# counts inside this window.  It enters only through the `control` changepoint branch below.
R0_NATIONAL = W_READ * (RAW_NATIONAL_READ + STRIKE_READ_ADJ) + (1 - W_READ) * R_PRIOR
_mbar = (LVL_I * COMP_READ_I + LVL_E * COMP_READ_E) / LEVEL_C
R_I_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_I - _mbar)
R_E_MU = R0_NATIONAL + COMP_SHRINK * (COMP_READ_E - _mbar)
assert abs((LVL_I * R_I_MU + LVL_E * R_E_MU) / LEVEL_C - R0_NATIONAL) < 1e-12
R_SD = 0.050           # per-component uncertainty on the current drift (0.048).  Raised a
                       # notch: the two components' reads are 28 percentage points apart this
                       # week (-24.5% Ituri, +3.8% extension) against 5 points last week.
R_CLIP = 0.16          # |weekly drift| cap
R_INF_MU, R_INF_SD = -0.022, 0.042   # AR(1) relaxation target, held with R_PRIOR
R_PHI = 0.78           # weekly AR(1) pull toward R_INF (half-life ~2.8 weeks)
RW_SD = 0.036          # weekly innovation on the drift

P_CP = 0.48            # chance of a regime shift somewhere in the 30-day window (held).
CP_BRANCH_P = [0.34, 0.36, 0.30]       # control / extension escalation / Ituri rebound
CP_DI = [-0.055, +0.010, +0.080]       # added weekly drift, Ituri
CP_DE = [-0.055, +0.075, +0.010]       # added weekly drift, extension
# Re-balanced from [0.33, 0.35, 0.32].  CONTROL up a notch on the strike resolution and the
# 4 000-dose resupply into the growth province; EXTENSION ESCALATION stays the largest branch
# because North Kivu has now risen three weeks running and is two thirds of the national count;
# ITURI REBOUND trimmed because Ituri's own count fell hard this week -- but it is NOT cut
# further, because a fall that is partly a reporting gap (Bunia missing from the province's own
# contact table) is exactly the kind of fall that returns to the counts.

ASC_SIG = 0.032        # /wk, persistent ascertainment random walk, cases (0.028 last run)
ASC_D_SIG = 0.029      # /wk, deaths (0.025).  BOTH RAISED: ascertainment demonstrably moved
                       # inside the week.  National contact follow-up 82.0% (12 Dec) -> 79.0 ->
                       # 74.4 -> 74.4 -> 74.4 -> 73.5 -> 77.8 -> 78.9%; North Kivu 78.5% ->
                       # 65.6% at the trough -> 75.7%.  Investigation of validated suspected
                       # cases 97.2% (16 Dec) -> 82.6 -> 80.4 -> 79.6%.  DEATH alerts fell
                       # 1 194 -> 1 020 (-14.6%) while total alerts rose 33 777 -> 35 412.
                       # These are reporting-rate movements, not transmission, and they are the
                       # channel through which a repeat of this week's shock would act.
RHO_DRIFT_MU = +0.003  # /wk on log rho (0.005 last run).  The raw ratio drift has collapsed to
RHO_DRIFT_SD = 0.024   # RAW_DEATH_READ - RAW_NATIONAL_READ = -0.03025 - (-0.03216) =
RHO_CAP = 0.72         # +0.00190/wk, an eighth of last week's +0.0168.  One third of that is
RHO_FLOOR = 0.30       # +0.0006; it is held at +0.003 because North Kivu -- the province with
                       # the country's highest cumulative lethality -- went from 59.7% to 67.4%
                       # of the national weekly count, which lifts the national ratio by
                       # composition alone.  The outcome-known ceiling 0.64001 is 10.6% above
                       # RHO0, i.e. 35 weeks away at +0.003/wk, so the drift cannot run away.
LAG_D = 5              # days by which the REPORTED death curve follows the REPORTED case curve.
                       # 64.8% of the week's confirmed deaths were community deaths found by
                       # post-mortem swab (lag ~0 from the case's own detection, because the
                       # death IS the detection); the rest die about a week after confirmation.
                       # Renormalised per path so lamD(0) = rho * lamC(0) exactly.

# ---- 2.5  reporting / observation layer -------------------------------------
OBS_SIG_C, OBS_SIG_D = 0.030, 0.040   # revision noise on the ALREADY-OBSERVED 2026-12-19 day.
                                      # It is an in-repo sitrep figure that the processed CSV
                                      # has not yet carried, and the 13 December sitrep already
                                      # differs from the cumulative series by one case, so the
                                      # day is carried as observed-with-noise, not as exact.
SIG_C, SIG_D = 0.058, 0.088    # one-off block observation noise (log sd at a 7-day block),
                               # applied to the FORWARD part of each block.  SIG_C held: the
                               # week's case increments span 46-73 (ratio 1.59) against 1.71
                               # last week.  SIG_D raised 0.085 -> 0.088: the burial pillar
                               # deferred 96-110 death alerts a day in North Kivu through the
                               # window, which makes the death block lumpier than the daily
                               # increments alone suggest.
P_DEFER, DEFER_LO, DEFER_HI = 0.15, 0.05, 0.22   # a slice of a block's reports slips forward
                               # (0.13 last run).  RAISED on a directly observed, dated backlog:
                               # North Kivu deferred 99 (15 Dec), 96 (16 Dec), 110 (17 Dec) and
                               # 101 (19 Dec) death alerts to the following day; Tshopo recorded
                               # 48 deferrals and took NO swab at all on 19 December; Ituri
                               # deferred 7-13 alerts at the end of each day; Bas-Uele carried
                               # six of 58 weekly samples as non-conforming.
P_DUMP_C, DUMP_LO_C, DUMP_HI_C = 0.065, 0.04, 0.16
P_DUMP_D, DUMP_LO_D, DUMP_HI_D = 0.040, 0.04, 0.18
P_MISS = [0.11, 0.14, 0.06, 0.05]   # chance the HORIZON DAY itself carries no usable sitrep
MISS_LO, MISS_HI = 0.7, 1.0         # row.  Base rate: EIGHT reporting-day gaps in 208 reporting
                                    # days (11 missing days in 219 calendar days = 5.0%), ONE in
                                    # the last 60 days -- PLUS the 2026-12-19 row, which exists
                                    # but whose case and death cells are EMPTY, a ninth hole and
                                    # the most recent day of all, which is why the base is 0.05
                                    # rather than lower.  +1 (horizon day 27 December, two days
                                    # after Christmas) and +2 (3 January, two days after New
                                    # Year) are raised because three of the eight gaps in the
                                    # whole series fall in a public-holiday fortnight
                                    # (2026-06-27 g2 and 2026-06-29 g2 either side of
                                    # Independence Day, and the 3-day batch reported 2026-07-30).
P_STRIKE_D, STRIKE_D_LO, STRIKE_D_HI = 0.60, 0.02, 0.07
                               # DEATHS ONLY: the strike's burial/swab backlog that had not yet
                               # cleared at OBS_END lands in block +1.  North Kivu was still
                               # carrying 101 deferred death alerts on 19 December against 78 on
                               # 13 December, and Tshopo 48 with no swab taken; Haut-Uele failed
                               # all three of its post-mortem swabs on 14 December.  Magnitude is
                               # a 2-7% uplift on the +1 death block, applied on 60% of paths.
                               # No case-side twin: the case catch-up is already visible in the
                               # 73 and 71 printed on 18-19 December.

# ---- the end-of-year holiday reporting displacement -------------------------
# THE CALENDAR MOVED ONE BLOCK CLOSER AGAIN.  Block +1 (19-27 December) contains CHRISTMAS,
# block +2 (28 December - 3 January) contains NEW YEAR, block +3 (4-10 January) is the
# POST-HOLIDAY RECOVERY WEEK and block +4 (11-17 January) is a normal week.  NOTHING now leaves
# the window: everything displaced from +1 and +2 lands in +2, +3 or +4.  The in-repo precedent
# is dip-then-batch, not loss: the 30 July sitrep arrived as a 3-day, 245-case/100-death batch.
# Method reference for treating the fortnight around New Year as the surveillance-disruption
# window: Nsoesie et al., PLOS ONE 2015.
P_HOL = 0.55
# Block +1's forward part is EIGHT days, not seven, so the same displaced quantity -- "about
# one reporting day's worth, give or take" -- is a smaller SHARE of it: the 7-day figures
# 0.03-0.13 (0.21-0.91 days) are scaled by 7/8.
HOL1_LO, HOL1_HI = 0.03 * 7 / 8, 0.13 * 7 / 8   # share of +1's FORWARD flow displaced
HOL1_TO_2, HOL1_TO_3 = 0.60, 0.40
HOL2_LO, HOL2_HI = 0.04, 0.15   # share of block +2's flow displaced (New Year week)
HOL2_TO_3, HOL2_TO_4 = 0.70, 0.30

# ---- the Ituri mortality harmonisation -------------------------------------
# INSP sitrep N 169 (reporting day 30 Oct) published a national cumulative confirmed-death
# total of 5 372 incorporating a 29 Oct harmonisation that raised Ituri's cumulative deaths
# 3 436 -> 3 750 (+314); N 170 reverted and every sitrep through N 219 of 19 December stays on
# the unharmonised base.  Both external trackers reproduce the in-repo series EXACTLY again:
# UKHSA week 50 gives 13 210 / 6 598 as of 12 December and ECDC's 17 December entry gives
# 13 392 / 6 710 with data to 15 December, both in-repo rows to the unit.  The Ituri health-zone
# table still carries 493 confirmed deaths 'to be allocated' on every day 13-19 December -- but
# the "harmonisation meeting with the stakeholders will be held for validation" language, which
# ran every day 6-17 December, DROPS OUT of the 18 and 19 December highlights, leaving only the
# 493 line.  Fifty reporting days of non-occurrence would cut a constant hazard to ~0.010/week
# (P ~ 0.042 over 30 days); the window contains the year end, which is when books are closed.
HARM_STEP = 314.0
P_HARM = 0.09                             # held: the weaker language and the longer run of
                                          # non-occurrence are offset by the year end.
HARM_FRAC_LO, HARM_FRAC_HI = 0.75, 1.45   # it may be re-cut, or widened to other provinces
HARM_BLOCK_P = [0.26, 0.30, 0.24, 0.20]   # tilted to the year-end blocks +1 and +2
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
PRESENCE_RATE = 0.100               # documented infectious presences in a land neighbour per
                                    # week: 2 in the 15 weeks to OBS_END (the Kenya index in
                                    # Kampala 2 Oct, the Nigeria index leaving Uganda 3 Oct) =
                                    # 0.133/wk, trimmed to 0.100 (0.105 last run) because both
                                    # downstream chains are formally closed (Nigeria declared
                                    # Ebola-free 7 December, Kenya no case since 19 October) and
                                    # no third presence has been documented in eleven weeks.
P_PRESENCE_TO_CONFIRMED = 0.25      # a transit traveller usually leaves before confirmation
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.68                # weight on the zero-count posterior (0.67 last run; one
                                    # more week of zero in all nine neighbours - 180 days at
                                    # the anchor, over which DRC has reported 12 518 further
                                    # confirmed cases)
EXPO_POW = 0.75                     # flattens the corridor allocation
LOCAL_LAG_D = 11                    # import -> first locally acquired confirmed case
FRAILTY_SD, IDIO_SD = 0.55, 0.30    # shared and per-neighbour hazard frailty
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0              # cases/week per affected province with live transmission
ENDED_FLOOR = 2.0                   # ... per province whose episode has passed 42 days:
                                    # Sud-Ubangi 87 days and Bas-Uele 70 days at 18 December,
                                    # both explicitly past the threshold; Nord-Ubangi 37 days.
PROV_FLOW = {                       # 2-week mean weekly confirmed cases + an undetected floor
    "Ituri":     151.5 + UNDETECTED_FLOOR,     # (170 + 133)/2
    "NorthKivu": 278.5 + UNDETECTED_FLOOR,     # (270 + 287)/2  -- two thirds of the national
    "HautUele":    8.5 + UNDETECTED_FLOOR,     # (11 + 6)/2
    "Tshopo":      0.5 + UNDETECTED_FLOOR,     # (1 + 0)/2
    "BasUele":     0.0 + ENDED_FLOOR,          # 70 days, episode ended
    "Ubangis":     0.0 + ENDED_FLOOR,          # Sud-Ubangi 87 days ended, Nord-Ubangi 37 silent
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
    # Multiplier held at 0.80.  North Kivu -- the Ugandan corridor's own province -- is now TWO
    # THIRDS of the national count (287 of 427), with Beni, Mutwanga, Butembo, Katwa, Kalunguta,
    # Kyondo, Mabalako, Oicha and Musienene all appearing in the daily hotspot lists of 13-19
    # December.  Against that, SEVEN of its points of control (Beni, Oicha, Mabalako) were ON
    # STRIKE from 14 December and had not returned by 19 December, and only 16 of 23 strategic
    # sites are declared (69.6%) with report completeness 60.9% -- a detection loss on exactly
    # the corridor that matters.  The two effects are left to cancel in the multiplier and to
    # show up in the exposure instead.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: held at 0.97.  Haut-Uele's point-of-entry completeness RECOVERED (29% on
    # 13-14 December to 76-82% on 15-19 December) but its laboratory reporting stayed at three
    # of 13 (23.1%) all week with a sample table that does not reconcile (62 samples against 55
    # positives on 19 December), its contact follow-up was the second lowest in the country
    # (77.4%), its Ervebo stock is at ZERO since 16 December, community resistance defeated all
    # three of its post-mortem swabs on 14 December with a secured body taken back by its family
    # at Watsa, and the Rungu health zone saw 12 of its 131 contacts (9.2%) on 18 December after
    # 119 fled armed exactions.  Its EXPOSURE falls with Haut-Uele's flow (11 -> 6 cases).
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.97, 0.52),
    # CAR: held at the maximum 1.00 because what remains on its border is unobserved and is
    # about to become more so -- MSF announced on 13 December that it will cease activities in
    # the Yakoma and Wapinda health zones of Nord-Ubangi, support ending 31 December, so the
    # province loses its main clinical and logistical support inside this forecast window;
    # Nord-Ubangi registered 0% point-of-entry report completeness and no traveller at all on
    # 13 December; and Bas-Uele covered only 28-30 of its 61 sites (46-49%) with the national
    # border-hygiene services not functional.
    "Central African Republic": ({"Ubangis": .85, "BasUele": .60, "HautUele": .10, "Tshopo": .03}, 1.00, 0.52),
    "Rwanda":                   ({"NorthKivu": .10, "Ituri": .03, "SouthKivu": .25}, 0.75, 0.24),
    "Burundi":                  ({"SouthKivu": .35, "NorthKivu": .05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis": .45, "Tshopo": .10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu": .02, "SouthKivu": .05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu": .010}, 0.55, 0.33),
    "Angola":                   ({"Ituri": .002, "NorthKivu": .002}, 0.55, 0.33),
}

# ---- 2.8  underreporting ----------------------------------------------------
CFR_OBS, CFR_OBS_CV = 0.572, 0.046    # 0.565 / 0.048 last run.  Same rule as the last three
                                      # runs -- just above the 28-day read (0.56883) and below
                                      # the 14-day (0.58134).  CV cut a notch because the four
                                      # flow reads converged to a +/-1.1% band, but NOT further,
                                      # because the published cumulative (0.50180) and the
                                      # outcome-known ceiling (0.64001) still bracket a 28%
                                      # span and 2 945 confirmed cases have no recorded outcome.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255   # logit-normal; 90% CI ~ [0.30, 0.52]; unchanged.
                                            # A property of the pathogen and the care available,
                                            # not of reporting, so it does not move weekly.
RHO_D_MED, RHO_D_SIG = 0.660, 0.440         # logit-normal; CUT 0.670 -> 0.660 and widened
                                            # 0.435 -> 0.440.  The community share of confirmed
                                            # deaths REVERSED, 0.655 -> 0.623 -> 0.590 ->
                                            # 0.6475 (158 of 244), so more counted deaths again
                                            # depend on a post-mortem swab; DEATH alerts fell
                                            # 1 194 -> 1 020 (-14.6%) while total alerts rose;
                                            # Haut-Uele failed all three of its post-mortem
                                            # swabs on 14 December with community resistance at
                                            # Isiro, Wamba and Watsa and a secured body taken
                                            # back by its family; Ituri's swab failures rose to
                                            # 12% (nine of 71, nine of 68) on 18-19 December and
                                            # two mining-landslide deaths could not be swabbed;
                                            # Tshopo took NO swab at all on 19 December against
                                            # 14 failures and 48 deferrals, and only two of 14
                                            # on 13 December; North Kivu's burial backlog ran at
                                            # 96-110 deferred alerts a day.  AGAINST: North Kivu
                                            # left no body unswabbed on 18 December and swabbed
                                            # 65-78 a day; verification stayed at 100%.  The cut
                                            # is one and a half times last week's rise and no
                                            # more, because this is a CUMULATIVE nowcast and one
                                            # degraded week is ~3% of the cumulative denominator.
RHO_C_EXTRA = 0.12                          # extra log-sd on rho_C from the direct case-side
                                            # signals that do not run through the CFR identity
                                            # (0.11).  Widened for the same reason.
RHO_C_TILT = 0.000                          # +0.020 last run; the direct case-side signals
                                            # REVERSED this week.  (i) The share of CASES first
                                            # detected at death rose 0.347 -> 0.370 (158 of 427).
                                            # (ii) National contact follow-up fell 82.0% -> 73.5%
                                            # before recovering only to 78.9%, with the Beni
                                            # health zone at 32-55% and 1 341-2 293 contacts lost
                                            # to follow-up for more than 72 hours.  (iii) The
                                            # investigation rate of validated suspected cases
                                            # fell 97.2% -> 79.6%.  AGAINST: alerts notified rose
                                            # 33 777 -> 35 412 on 100% verification, the transfer
                                            # rate held (53.4% against 52.4%), and the strike
                                            # that caused most of this was lifted on 17 December,
                                            # so the degradation is transient.  The tilt is
                                            # therefore RETIRED rather than reversed -- the
                                            # evidence that justified +0.020 has gone, but a
                                            # single degraded week is ~3% of a cumulative
                                            # denominator and does not warrant a negative tilt
                                            # on the whole outbreak to date.  The widened
                                            # RHO_C_EXTRA carries the extra doubt instead.

# ---- 2.9  late reporting ----------------------------------------------------
# Cohort: 2026-12-14 .. 2026-12-20, which is EXACTLY the strike week.  The series runs to
# 2026-12-19 (with the sitrep fill), so the LAST cohort day has no visible first reports.
PM_SHARE_C = 0.360              # share of the case cohort first detected at death by
                                # post-mortem swab.  Reads: 129 community deaths / 359 cases
                                # over the six cohort days present = 0.3593; 158/427 = 0.3700
                                # over the full week to OBS_END.  UP from 0.340 -- this arm has
                                # a mean delay of 10.5 d against 4.2 d, so the blended case
                                # delay lengthens and the cohort is MORE right-truncated.
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5        # onset -> death -> swab -> result -> sitrep
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0     # onset -> alert -> validation -> investigation ->
                                            # transfer -> laboratory -> sitrep
COMM_SHARE_D = 0.630            # community share of confirmed deaths: 129/208 = 0.6202 over the
                                # six cohort days present, 158/244 = 0.6475 over the full week.
                                # UP sharply from 0.578.
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.128, 0.150   # RAISED from 0.118/0.132, the deaths arm by more.
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # Inside the cohort week: North Kivu deferred 99,
                                              # 96, 110 and 101 death alerts on 15, 16, 17 and
                                              # 19 December with its burial flows "disturbed by
                                              # the strike of the providers at Beni"; Tshopo
                                              # recorded 14 swab failures and 48 deferrals and
                                              # took no swab at all on 19 December; Haut-Uele's
                                              # laboratory reporting completeness stayed at three
                                              # of 13 (23.1%) with 62 samples against 55
                                              # positives on 19 December; Bas-Uele's laboratory
                                              # still has no freezer or refrigerator and
                                              # declared six of 58 weekly samples non-conforming;
                                              # and the coordination pillar names strikes over
                                              # unpaid bonuses as paralysing field activities on
                                              # every day 14-19 December.
SCEN_SIG_C, SCEN_SIG_D = 0.36, 0.37           # scenario spread (0.34 / 0.35)
P_DRAG, DRAG_LO, DRAG_HI = 0.31, 0.25, 0.90   # dragged-backlog scenario (0.27)
# THE STRIKE COMPRESSION, new this run and CERTAIN rather than a scenario: the provider strike
# ran 14-17 December, i.e. cohort days 0-3, and was lifted the evening of 17 December.  On those
# four days the reporting machinery ran at a fraction LR_STR of normal speed.  The magnitude is
# uncertain, the existence is not.
LR_STR_START, LR_STR_END = 0.0, 4.0
LR_STR_LO, LR_STR_HI = 0.60, 0.90
# The holiday compresses the reporting time available between cohort day 10 (24 December) and
# cohort day 21 (4 January) and then stops.  Same latent event and same probability as P_HOL.
LR_HOL_START, LR_HOL_END = 10.0, 21.0
LR_HOL_LO, LR_HOL_HI = 0.55, 0.90

# ============================================================================
# 3.  LATENT DAILY PATHS   (day 0 = OBS_END = 2026-12-19)
# ============================================================================
D0, D1 = -20, DAYS_FROM_ANCHOR[-1] - 1      # day 29 = 2027-01-17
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

TW = (DAYS - 0.5) / 7.0                      # mid-day time in weeks since day 0


def drift_path(r0, dcp):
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
rho_eff = np.clip(rho[None, :] * np.exp(np.maximum(TW, 0.0)[:, None] * rho_dr[None, :]),
                  RHO_FLOOR, RHO_CAP)
lamC_lag = np.empty_like(lamC)
lamC_lag[LAG_D:] = lamC[:-LAG_D]
lamC_lag[:LAG_D] = lamC[0][None, :]
lamD = (lamC_lag * (lamC[idx[0]] / lamC_lag[idx[0]])[None, :] * rho_eff
        * np.exp(AD - AC))
assert np.allclose(lamD[idx[0]], lamC[idx[0]] * np.clip(rho, RHO_FLOOR, RHO_CAP), rtol=1e-10)

# forward block day ranges, counted from day 0 = OBS_END = 2026-12-19
FWD_DAYS, s = [], 1
for L in FWD_LEN:
    FWD_DAYS.append(list(range(s, s + L)))
    s += L
assert s - 1 == D1
latC = np.stack([lamC[[idx[d] for d in blk]].sum(0) for blk in FWD_DAYS])
latD = np.stack([lamD[[idx[d] for d in blk]].sum(0) for blk in FWD_DAYS])
# the anchor block for the deferral carry-in has the SAME length as forward block 0 (8 days)
ANCHOR_BLK = list(range(-(FWD_LEN[0] - 1), 1))
anchor_blkC = lamC[[idx[d] for d in ANCHOR_BLK]].sum(0)
anchor_blkD = lamD[[idx[d] for d in ANCHOR_BLK]].sum(0)

hol_on = RNG.random(N) < P_HOL          # ONE holiday draw, shared by cases and deaths
hol_f1 = np.where(hol_on, RNG.uniform(HOL1_LO, HOL1_HI, N), 0.0)
hol_f2 = np.where(hol_on, RNG.uniform(HOL2_LO, HOL2_HI, N), 0.0)


def observe(lat, anchor_blk, sig, p_dump, dump_lo, dump_hi, obs_day, obs_sig,
            harm=None, strike=None):
    """Turn latent forward block flows into REPORTED block totals, then add the OBSERVED
    2026-12-19 day to block +1.  Order: one-off block noise on the forward part, the
    end-of-year holiday displacement, a deferral transfer, the strike backlog (deaths only),
    the Ituri harmonisation step (deaths only), the observed day, a generic backlog dump, and
    finally the missing-horizon-day carry-forward (which acts on the whole published block)."""
    obs = np.empty_like(lat)
    for k in range(4):
        obs[k] = lat[k] * np.exp(_norm(sig * math.sqrt(7.0 / FWD_LEN[k]), N))
    # end-of-year holiday displacement.  Block +1's FORWARD part (20-27 December, Christmas
    # week) sheds hol_f1, 60% of which lands in +2 and 40% in +3; block +2 (New Year week) then
    # sheds hol_f2, 70% to +3 and 30% to +4.  NOTHING leaves the window.
    moved1 = hol_f1 * obs[0]
    obs[0] = obs[0] - moved1
    obs[1] = obs[1] + HOL1_TO_2 * moved1
    obs[2] = obs[2] + HOL1_TO_3 * moved1
    moved2 = hol_f2 * obs[1]
    obs[1] = obs[1] - moved2
    obs[2] = obs[2] + HOL2_TO_3 * moved2
    obs[3] = obs[3] + HOL2_TO_4 * moved2
    for k in range(-1, 4):
        on = RNG.random(N) < P_DEFER
        fr = np.where(on, RNG.uniform(DEFER_LO, DEFER_HI, N), 0.0)
        src = anchor_blk if k == -1 else obs[k]
        moved = fr * src
        if k >= 0:
            obs[k] = obs[k] - moved
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + moved
    if strike is not None:
        son, sfr = strike
        obs[0] = obs[0] + np.where(son, sfr * obs[0], 0.0)
    if harm is not None:
        hon, hblk, hsize, hsplit = harm
        first = np.where(hsplit, 0.60, 1.00) * hsize
        second = np.where(hsplit, 0.40, 0.00) * hsize
        for k in range(4):
            obs[k] = obs[k] + np.where(hon & (hblk == k), first, 0.0)
            if k >= 1:
                obs[k] = obs[k] + np.where(hon & (hblk == k - 1), second, 0.0)
    # the already-observed 2026-12-19 day, with a small revision noise
    obs[0] = obs[0] + obs_day * np.exp(_norm(obs_sig, N) - 0.5 * obs_sig ** 2)
    on = RNG.random(N) < p_dump
    blk = RNG.integers(0, 4, N)
    frac = RNG.uniform(dump_lo, dump_hi, N)
    for k in range(4):
        obs[k] = obs[k] + np.where(on & (blk == k), frac * obs[k], 0.0)
    for k in range(4):
        miss = RNG.random(N) < P_MISS[k]
        lost = np.where(miss, RNG.uniform(MISS_LO, MISS_HI, N) * obs[k] / BLOCK_LEN[k], 0.0)
        obs[k] = obs[k] - lost
        if k + 1 <= 3:
            obs[k + 1] = obs[k + 1] + lost
    return np.maximum(obs, 0.0)


harm_on = RNG.random(N) < P_HARM
harm_blk = RNG.choice(4, N, p=HARM_BLOCK_P)
harm_size = HARM_STEP * RNG.uniform(HARM_FRAC_LO, HARM_FRAC_HI, N)
harm_split = harm_on & (RNG.random(N) < P_HARM_SPLIT)
strike_on = RNG.random(N) < P_STRIKE_D
strike_fr = RNG.uniform(STRIKE_D_LO, STRIKE_D_HI, N)

newC = observe(latC, anchor_blkC, SIG_C, P_DUMP_C, DUMP_LO_C, DUMP_HI_C,
               OBS_NEW_C, OBS_SIG_C)
newD = observe(latD, anchor_blkD, SIG_D, P_DUMP_D, DUMP_LO_D, DUMP_HI_D,
               OBS_NEW_D, OBS_SIG_D,
               harm=(harm_on, harm_blk, harm_size, harm_split),
               strike=(strike_on, strike_fr))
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
# the latent-only comparison uses the model's own day-of-horizon intensity; day index of the
# horizon counted from OBS_END is DAYS_FROM_ANCHOR[k] - 1
tp_rows, tp_table, tp_latent = [], {}, {}
for metric, lam, rep, ref, Cref in (("cases", lamC, REP_WK_C, REF_C, C_REF_CASES),
                                    ("deaths", lamD, REP_WK_D, REF_D, C_REF_DEATHS)):
    for k in range(4):
        dk = DAYS_FROM_ANCHOR[k]
        dday = dk - 1                                    # days from OBS_END to the horizon
        lgl = np.log(flow7(lam, dday) / ref) / (dk / 7.0)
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
expo, d = 0.0, OBS_END
while d - dt.timedelta(days=7) >= zero_start - dt.timedelta(days=1):
    expo += wk(Ci, d) / wk(Ci, OBS_END)
    d -= dt.timedelta(days=7)
tail = (d - zero_start).days + 1
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, OBS_END))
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
# THE HAZARD WINDOW IS THE SPEC'S WINDOW, corrected this run.  The event is ">=1 confirmed case
# reported in the country AFTER THE INFORMATION CUTOFF and by horizon_date", so the window runs
# 2026-12-23 .. horizon_date: 5, 12, 19 and 26 days, not the 9/16/23/30 days from the anchor
# that the 2026-11-10 .. 2026-12-15 runs used.  Days are counted from OBS_END = 2026-12-19, so
# the cutoff sits at day CUTOFF_DAY = 3 and the +k horizon at day DAYS_FROM_ANCHOR[k] - 1.
CUTOFF_DAY = (FORECAST_DATE - OBS_END).days          # 3
assert CUTOFF_DAY == 3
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
i0 = CUTOFF_DAY - 1             # cumulative hazard already spent by the end of the cutoff day
for k, dk in enumerate(DAYS_FROM_ANCHOR):
    i = dk - 2                      # index into fdays (which starts at day 1)
    tot_i = np.zeros(N)
    tot_l = np.zeros(N)
    for nb in CORRIDOR:
        hi_ = H[nb][i] - H[nb][i0]
        hl_ = np.maximum(HL[nb][i] - HL[nb][i0], 0.0)
        p_imp[(nb, k)] = float((1 - np.exp(-hi_)).mean())
        p_loc[(nb, k)] = float((1 - np.exp(-hl_)).mean())
        tot_i += hi_
        tot_l += hl_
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
# made monotone by a running maximum, then local is capped by imported.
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
# 8.  LATE REPORTING  (recent-week backfill; cohort 2026-12-14 .. 2026-12-20)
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
    """Share of the cohort reported by the END of cohort day T, for n scenarios.
    Cohort day 0 = 2026-12-14 ... day 6 = 2026-12-20 = current_week_ending.  A member's primary
    event (onset, or date of death) is placed at the MIDDLE of its day -- the censoring
    correction EpiNow2 / Park et al. 2024 require, because naive CDF differencing treats the
    primary event as occurring at a known exact time and is biased downward.
    Reporting TIME is measured on an effective clock eff(.) that runs slow during the provider
    strike (calendar days 0-4, i.e. 14-17 December, lifted the evening of the 17th) and, on
    holiday scenarios, between calendar days 10 and 21 (24 December - 3 January); elsewhere it
    runs at one effective day per calendar day.  A member with its event at calendar time
    j + 0.5 has eff(T + 1) - eff(j + 0.5) effective days of reporting time by the end of day T."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)
    hol = RNG.random(n) < P_HOL
    holfrac = np.where(hol, RNG.uniform(LR_HOL_LO, LR_HOL_HI, n), 1.0)
    strfrac = RNG.uniform(LR_STR_LO, LR_STR_HI, n)        # CERTAIN, only its size is uncertain

    def eff(x):
        """effective reporting days elapsed by continuous calendar time x (per scenario)"""
        a = min(max(x, 0.0), LR_STR_END) * strfrac
        b = min(max(x - LR_STR_END, 0.0), LR_HOL_START - LR_STR_END)
        c = min(max(x - LR_HOL_START, 0.0), LR_HOL_END - LR_HOL_START) * holfrac
        d = max(x - LR_HOL_END, 0.0)
        return a + b + c + d

    def Rfun(T):
        Te = eff(T + 1.0)
        acc = np.zeros(n)
        for j in range(7):
            t = np.maximum(Te - eff(j + 0.5), 0.0)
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
print(f"OBS_END {OBS_END} (in-repo sitrep N 219 fill) = {int(Ci(OBS_END))} / {int(Di(OBS_END))}"
      f"  -> +1 block carries {OBS_NEW_C} observed cases and {OBS_NEW_D} observed deaths")
print(f"horizons {[h.isoformat() for h in HORIZON_DATES]}  days_from_anchor {DAYS_FROM_ANCHOR}")
print(f"block lengths {BLOCK_LEN} (forward {FWD_LEN})  current_week_ending {CURRENT_WEEK_ENDING} "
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
      f"level-ratio {LEVEL_D_BLEND/LEVEL_C:.5f}  cumulative {Di(OBS_END)/Ci(OBS_END):.5f}  "
      f"outcome-known {Di(OBS_END)/(Di(OBS_END)+Ri(OBS_END)):.5f}")
print(f"RHO0 = 0.50*{LEVEL_D_BLEND/LEVEL_C:.5f} + 0.30*{CFR_14D:.5f} + 0.20*{CFR_28D:.5f} "
      f"= {RHO0:.5f}  ->  LEVEL_D {LEVEL_D:.2f}/wk ({LEVEL_D/7:.2f}/day)")
print(f"LVL_I {LVL_I:.2f}  LVL_E {LVL_E:.2f}  R_I_MU {R_I_MU:+.5f}  R_E_MU {R_E_MU:+.5f}"
      f"  (exposure-weighted mean {(LVL_I*R_I_MU+LVL_E*R_E_MU)/LEVEL_C:+.5f})")
print(f"  COMP_READ_I {COMP_READ_I:+.5f}  COMP_READ_E {COMP_READ_E:+.5f}  "
      f"mbar {_mbar:+.5f}  COMP_SHRINK {COMP_SHRINK}")
print(f"case reads   : " + ", ".join(f"{x:+.5f}" for x in READS_C))
print(f"  mean {RAW_NATIONAL_READ:+.5f}  + STRIKE_READ_ADJ {STRIKE_READ_ADJ:+.4f} = "
      f"{RAW_NATIONAL_READ+STRIKE_READ_ADJ:+.5f}")
print(f"death reads  : " + ", ".join(f"{x:+.5f}" for x in READS_D))
print(f"  mean {RAW_DEATH_READ:+.5f}; raw ratio drift "
      f"{RAW_DEATH_READ-RAW_NATIONAL_READ:+.5f}/wk -> RHO_DRIFT_MU {RHO_DRIFT_MU:+.3f}")
print(f"R0_NATIONAL = {W_READ}*({RAW_NATIONAL_READ+STRIKE_READ_ADJ:+.5f}) + "
      f"{1-W_READ:.2f}*({R_PRIOR:+.3f}) = {R0_NATIONAL:+.5f}/wk  -> Rt proxy "
      f"{rt(R0_NATIONAL):.4f}")
print(f"  (Gamma GI mean 15.3 d, sd 9.3 d; shape {GI_SHAPE:.3f} scale {GI_SCALE:.4f} d)")
print(f"R_INF_MU {R_INF_MU:+.3f} -> Rt proxy {rt(R_INF_MU):.4f}; Rt at the uncorrected raw read "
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
      f"   (series week-on-week log sd cases 0.0798, deaths 0.1078)")
for k in range(4):
    qn = q(newC[k]); qd = q(newD[k])
    print(f"    +{k+1} 90% width as % of median: cases {100*(qn[-1]-qn[0])/qn[9]:.1f}  "
          f"deaths {100*(qd[-1]-qd[0])/qd[9]:.1f}")
print(f"  P(harmonisation inside the window) {P_HARM}; realised {harm_on.mean():.3f};"
      f"  P(holiday displacement) {P_HOL}; realised {hol_on.mean():.3f}")
for k in range(4):
    nh = newD[k][~harm_on]
    print(f"    deaths +{k+1} excluding harmonisation paths: median {np.percentile(nh,50):.0f} "
          f"90% [{np.percentile(nh,5):.0f}, {np.percentile(nh,95):.0f}]")
for k in range(4):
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
for nm, val in (("flat at the last observed week (427/wk)", LASTWK_C * B / 7),
                ("flat at the two-week mean (439.5/wk)", LAST2_C * B / 7),
                ("flat at the four-week mean (454/wk)", MEAN4_C * B / 7),
                ("flat at the robust median of the last 7 days (476/wk)", 476.0 * B / 7),
                ("flat at the 20%-trimmed mean of the last 7 days (431.2/wk)", 431.2 * B / 7),
                ("flat at the EWMA (432.1/wk)", RECENT_C * B / 7),
                ("flat at the two post-strike days (504/wk)", 504.0 * B / 7),
                ("flat at the four strike days (376.2/wk)", 376.2 * B / 7),
                ("the central path (LEVEL_C, R0_NATIONAL), observed day held at 71",
                 OBS_NEW_C + LEVEL_C * (B - 1) / 7 * math.exp(R0_NATIONAL * (B) / 2 / 7)),
                ("last run's central level (449.8/wk) continuing", 449.8 * B / 7)):
    print(f"    '{nm}': block {val:.1f} -> percentile {pctl(val, q1):.1f}")
print(f"  SCENARIOS against the written +1 ({B}-day) DEATH distribution:")
for nm, val in (("flat at the last observed week (245/wk)", LASTWK_D * B / 7),
                ("flat at the two-week mean (255.5/wk)", LAST2_D * B / 7),
                ("flat at the four-week mean (258.25/wk)", MEAN4_D * B / 7),
                ("flat at the EWMA (243.8/wk)", RECENT_D * B / 7),
                ("the central path (LEVEL_D, R0+RHO_DRIFT), observed day held at 43",
                 OBS_NEW_D + LEVEL_D * (B - 1) / 7 * math.exp(C_REF_DEATHS * (B) / 2 / 7)),
                ("last run's central level (265.2/wk) continuing", 265.2 * B / 7)):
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
      f"days of zero at the anchor {(ANCHOR_DATE - LAST_NEIGHBOUR_CASE).days}; "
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
WIN_DAYS = [(h - FORECAST_DATE).days for h in HORIZON_DATES]        # 5, 12, 19, 26
print(f"  hazard window after the cutoff, in days: {WIN_DAYS}")
print(f"  implied weekly all-neighbour hazard from the written +4: "
      f"{-math.log(1-p_imp[('ANY_NEIGHBOUR',3)])/(WIN_DAYS[3]/7):.5f}/wk  "
      f"(2026-12-15 run: {-math.log(1-0.146)/(29/7):.5f}/wk on its 29-day anchor window)")
print(f"  for continuity with the 2026-12-15 convention, the same hazard over the 30-day "
      f"anchor window would be ANY imported +4 = "
      f"{1-math.exp(math.log(1-p_imp[('ANY_NEIGHBOUR',3)])*30/WIN_DAYS[3]):.3f}")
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
      f"deaths {ANCHOR_D/RHO_D_MED_SIM:,.0f}   (reported {ANCHOR_C} / {ANCHOR_D})")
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
