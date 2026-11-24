#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo
=======================================================
Numbers forecast -- reported, laboratory-CONFIRMED cumulative cases and deaths
and the increments between horizons, as they will appear in

    data/processed/DRC_numerical_data_daily.csv
        column national_cumulative_confirmed_cases
        column national_cumulative_confirmed_deaths

forecast_date 2026-11-24.  Horizons = the first four Sundays strictly after the
forecast date: 2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20.

WHAT THIS IS / IS NOT
---------------------
This forecasts REPORTED COUNTS ONLY.  It is not an estimate of true epidemic
size, not a turning-point forecast, not a spillover forecast and not an
under-ascertainment estimate -- those are sibling deliverables in this
repository.  Probable and suspected cases are not part of the target; they
enter only through interval width.

SAFETY BOUNDARY
---------------
Population-level surveillance aggregates, published epidemiological summaries
and forecasting method only.  Nothing in this file, and nothing taken from any
source used by it, concerns laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing, experimental design or any other
protocol-level implementation detail.  Where a source mixes such material with
public-health context, only the high-level population-level finding is used
(e.g. the COUNT of samples analysed nationally -- never how a sample is
processed).

RUN
---
    python3 reasoning/code/2026-11-24_numbers_model.py
    python3 reasoning/code/2026-11-24_numbers_model.py --no-write
    python3 reasoning/code/2026-11-24_numbers_model.py W_BASE=0.60 G_REGIME=0.09

Pure standard library, no network, deterministic (seed 20261124).  Two runs
write a byte-identical CSV.  Every published number is produced here; none is
typed in by hand.  Every judgement call is a named parameter in section P with
the evidence it rests on in its comment.  The script prints its whole
derivation, scores every prior run in forecasts/numbers/, backtests its own
point rule, runs the self-checks listed in section S and exits non-zero if any
of them fails.
"""

import csv
import datetime
import glob
import math
import os
import random
import statistics as st
import sys

# --------------------------------------------------------------------------
# 0.  Paths and frame
# --------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUTDIR = os.path.join(ROOT, "forecasts", "numbers")

FORECAST_DATE = datetime.date(2026, 11, 24)          # pipeline runtime contract
HORIZONS = [datetime.date(2026, 11, 29),             # first four Sundays strictly
            datetime.date(2026, 12, 6),              # after FORECAST_DATE
            datetime.date(2026, 12, 13),
            datetime.date(2026, 12, 20)]
COUNTRY = "DRC"

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70",
          "hi80", "hi90"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# ==========================================================================
# P.  PARAMETERS -- every judgement call in this forecast, with its evidence
# ==========================================================================

P = {

    # ---- how the level at the anchor is estimated -------------------------
    # L0 = exponentially weighted mean of the trailing anchor-aligned weekly
    # totals, each de-trended to the anchor with the fitted weekly slope.
    # A half-life of 1.6 weeks puts 38% of the weight on the most recent week
    # and 86% on the most recent four, which is the compromise the backtest in
    # section B likes: shorter is too exposed to a two-day tail dip, longer
    # carries the higher mid-October level into a plateau that has since
    # stepped down.
    "LEVEL_NWK": 6.0,
    "LEVEL_HALFLIFE_WK": 1.6,

    # ---- growth blend for CASES (log points per week) ---------------------
    # Five reads.  Weights sum to 1.
    #
    # W_BASE  persistence (g = 0).  The largest single weight, on three pieces
    #         of evidence: (a) the backtest in section B over 51 origins since
    #         2026-09-01 gives the no-trend rule the LOWEST rmse at all four
    #         horizons; (b) the rolling-origin evaluation of this very outbreak
    #         (medRxiv 2026.07.28.26359159) put optimal ensemble weight
    #         0.8-0.9 on a recent-increment baseline for confirmed cases;
    #         (c) WHO's own weekly read for 2026-11-20 is "no downward trend
    #         over the last six weeks".
    # W_GLM   Poisson log-linear fit to the last GLM_WINDOW days of daily
    #         confirmations with damped day-of-week terms.
    # W_WK    log-linear fit to the LEVEL_NWK trailing weekly totals.
    #         W_GLM and W_WK are two estimators of the SAME six-week trend, so
    #         their combined 0.36 is really one read; they are kept separate
    #         only so the sensitivity table can show that neither drives the
    #         answer.
    # W_WHO   WHO's published three-week aggregate comparison (weeks 41-43 vs
    #         44-46), quoted in data/context-summaries/context_summary.json for
    #         2026-11-20: cases -6.7%, deaths -4.6%.  Reproduced by this script
    #         from the series itself to -5.8% / -4.5%, so it is a near-duplicate
    #         of the series read rather than independent information -- hence a
    #         middling weight, not a large one.
    # W_LAB   national testing denominator.  Positivity ran 9.5-14.8% on
    #         2026-11-10..16 on 435-647 samples/day and fell to 5.7% / 6.2% on
    #         2026-11-19 / 11-20 on 753 / 625 samples -- testing UP, yield DOWN,
    #         so the two low days at the end of the series are not a testing
    #         artefact.  But the denominator is contaminated: it mixes new
    #         suspect samples with control re-samples of recovering patients
    #         and swabs taken from the dead, and the national isolation census
    #         roughly doubled (1010 -> 2036) over the same fortnight, which
    #         inflates the low-yield part of the denominator mechanically.
    #         Two days cannot carry a trend, so the read is CAPPED (next
    #         parameter) and given the smallest weight.
    "W_BASE": 0.42,
    "W_GLM":  0.20,
    "W_WK":   0.16,
    "W_WHO":  0.16,
    "W_LAB":  0.06,
    "GLM_WINDOW": 42.0,          # days of daily data in the Poisson fit
    "LAB_CAP": 0.08,             # |G_LAB| capped at 8%/week -- the largest
                                 # sustained weekly change this series has made
                                 # over a multi-week stretch (-18%/wk for two
                                 # weeks to 2026-09-26; +17%/wk for two weeks
                                 # to 2026-08-15 are the extremes, and those
                                 # were two-week, not sustained, moves)

    # ---- trend damping ----------------------------------------------------
    # Instantaneous growth at w weeks ahead = G * PHI**w.  Funk et al. (2019)
    # find epidemic forecast calibration good at 1-2 weeks and deteriorating
    # fast beyond; CDC's 2026-11-02 scenario assessment says none of its
    # indicators suggests rapid control within three months.  Damping keeps a
    # modest six-week slope from being extrapolated for a further month.
    "PHI": 0.85,

    # ---- growth blend for DEATHS -----------------------------------------
    # Same three structural reads, no testing read (that is a case-side
    # signal), so W_LAB's weight is folded into W_BASE: 0.42 + 0.06 = 0.48.
    # The model does NOT forecast deaths independently: it forecasts the ratio
    # psi(t) = deaths per lag-weighted case, pinned so that the implied death
    # growth equals this blend.  The residual drift that falls out,
    # G_DEATHS - G_CASES, is checked in section D against the measured drift in
    # the weekly death/case ratio.
    "W_BASE_D": 0.48,
    "W_GLM_D":  0.20,
    "W_WK_D":   0.16,
    "W_WHO_D":  0.16,

    # ---- how deaths are tied to cases ------------------------------------
    # Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks
    # at lag 0 (r = 0.906) and decays monotonically (r = 0.55 at 7 days).  That
    # is what a series should look like when ~3 in 5 deaths occur in the
    # community and are confirmed post mortem, so that one event enters the
    # case series and the death series on the same day.  The kernel is
    # therefore front-loaded, with a short tail for deaths of patients already
    # admitted.  With case intensity this flat the kernel is near-inert: see
    # the sensitivity table.
    "LAG_K0": 0.45, "LAG_K1": 0.20, "LAG_K2": 0.15, "LAG_K3": 0.10,
    "LAG_K4": 0.06, "LAG_K5": 0.03, "LAG_K6": 0.01,

    # ---- day of week ------------------------------------------------------
    # Raw weekday factors over the last 56 days are mild (Thu 0.92, Fri 0.91,
    # Wed 1.07, Sun 1.07) and about 1.1 standard errors from 1 on n = 8 each,
    # so they are damped by half and renormalised to mean 1.  Over a 7-day
    # window they cancel exactly; over the 9-day +1 window they are worth
    # +0.2%.  Kept for completeness, not because they matter.
    "DOW_DAMP": 0.50,
    "DOW_WINDOW": 56.0,

    # ---- joint predictive distribution -----------------------------------
    # Widths are calibrated against the REALISED error of this deliverable's
    # own previous runs (section C): across the 44 scorable `new` rows issued
    # on the current 19-quantile schema the published 90% band covered 100% of
    # observations at every horizon, and the published implied sd(log) ran
    # 1.6-2.0x the realised sd of the log error.  The fault was in the
    # shoulders, not the centre (10% band 13.6%, 20% band 27.3% against
    # nominal).  So this run does not apply a blanket narrowing factor; it sets
    # the structural terms so that the SIMULATED sd(log new) lands on the
    # realised-error profile with a small cushion, and prints achieved against
    # target.  Targets (see section C for the measured values they come from):
    "TARGET_SD_C1": 0.140, "TARGET_SD_C2": 0.180,
    "TARGET_SD_C3": 0.215, "TARGET_SD_C4": 0.245,
    "TARGET_SD_D1": 0.152, "TARGET_SD_D2": 0.198,
    "TARGET_SD_D3": 0.232, "TARGET_SD_D4": 0.268,
    "TARGET_TOL": 0.022,         # tolerance of the achieved-vs-target check

    # persistent per-path error in the weekly rate -- the part that compounds
    # across all four horizons and makes them strongly positively correlated
    "SD_OFFSET": 0.032,
    # fresh random-walk step per window.  Weekly case totals change by
    # sd(log) = 0.116 week on week over the last eight changes (deaths 0.123);
    # gamma-Poisson reporting noise accounts for about 0.10 of that, leaving
    # 0.06-0.09 of genuine rate innovation to split between SD_OFFSET and this.
    "SD_RW": 0.062,
    # publication-calendar shock, one per window, independent.  2026-11-02 has
    # no sitrep; 2026-10-07 and 2026-10-08 carry no confirmed counts;
    # 2026-10-03, 2026-07-16, 2026-07-29 are absent.  A missing Sunday would
    # move a whole window's reported increment.
    "SD_REPORT": 0.078,
    # regime shift, drawn once per path, switched on from day 8.  Symmetric in
    # magnitude and probability: the evidence pulls both ways and neither side
    # is strong enough to tilt the median.  DOWN: WHO's three-week totals fell;
    # Ituri's Mandima/Bunia/Rwampara are falling; positivity halved on the last
    # two reported days on higher throughput; 22 of 67 health zones had no case
    # in 12 Oct - 1 Nov; Sud-Ubangi has 48 days without a case.  UP: CDC's
    # 2026-11-02 scenario assessment judges the large-sustained-outbreak
    # Scenario C most likely with no indicator matching rapid control; WHO says
    # the response is still not reaching the performance needed to interrupt
    # transmission (half of investigated suspects isolated within 24h, >1000
    # contacts lost to follow-up, 3 in 5 deaths in the community); contact
    # follow-up is 79-85% against a 95% threshold; Beni/Mutwanga/Oicha and
    # Haut-Uele are intensifying; strikes over unpaid salaries and insecurity
    # in Beni, Mabalako and Bafwasende constrain the response; North Kivu has
    # a vaccine dose shortage.  Magnitude 5.8%/week sustained for three weeks
    # is a swing this series has made.
    "P_CONTROL": 0.27, "P_EXPANSION": 0.27, "G_REGIME": 0.058,
    # gamma-Poisson reporting noise (size parameter), ~10% weekly CV each.
    # Daily quasi-Poisson dispersion is 2.9-3.8 for cases and 1.2-1.7 for
    # deaths across the GLM windows; at a weekly scale that is this size.
    "NB_CASES": 105.0, "NB_DEATHS": 105.0,
    # psi shocks: persistent per path, plus a fresh step per window.  sd(psi)
    # across the twelve weekly ratios is 0.0366 on a level of 0.504, a log CV
    # of 0.073, most of which is ordinary counting noise in a ~240-death week
    # (6.5%); these two terms carry the remainder.
    "PSI_SPREAD": 0.032, "PSI_WALK": 0.030,
    # backlog / reconciliation dump, drawn independently per window so it can
    # recur.  The one comparable event in this series is 2026-07-22
    # (+369 cases and +236 deaths in a single day) -- one event in the 27 weeks
    # since the series began, i.e. an empirical rate of 0.037/week, which is
    # what P_BACKLOG is set to (rounded up).  The size is set so that the 95th
    # percentile of the branch, 130*exp(1.645*0.65) = 378 cases, sits at that
    # one precedent rather than below it.
    "P_BACKLOG": 0.04, "BACKLOG_MED": 130.0, "BACKLOG_LSD": 0.65,
    "BACKLOG_DFRAC": 0.55,
    # death harmonisation.  Africa CDC's continental brief of 2026-11-01 and
    # ECDC's 2026-11-05 entry both carry the HARMONISED Ituri death track
    # (+314 deaths, national CFR 51.6%) while the in-repo reference series
    # stays on the un-harmonised track (49.10% at the anchor) and the Ituri
    # health-zone table has carried the same 493 unallocated confirmed deaths
    # on 2026-10-16, 2026-11-12 and 2026-11-20.  Four clean weeks running, so
    # the probability that the series adopts the harmonised track inside this
    # 30-day window is small -- but it is not zero, and it is a deaths-only,
    # one-window, right-tail event.
    "P_HARM": 0.06, "HARM_MED": 300.0, "HARM_LSD": 0.50,

    # ---- simulation -------------------------------------------------------
    "N_PATHS": 200000.0,
    "SEED": 20261124.0,
}

for _a in sys.argv[1:]:
    if _a == "--no-write":
        continue
    if "=" in _a:
        _k, _v = _a.split("=", 1)
        if _k not in P:
            raise SystemExit("unknown parameter %r" % _k)
        P[_k] = float(_v)
WRITE = "--no-write" not in sys.argv

N_PATHS = int(P["N_PATHS"])
SEED = int(P["SEED"])
LAG = [P["LAG_K%d" % k] for k in range(7)]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    return bool(ok)


def hr(title):
    print()
    print("=" * 78)
    print(title)
    print("=" * 78)


# ==========================================================================
# A.  THE SERIES -- the only source of current-outbreak counts
# ==========================================================================

hr("A.  REFERENCE SERIES  (data/processed/DRC_numerical_data_daily.csv)")

_rows = list(csv.DictReader(open(SERIES)))
PTS = []
for _r in _rows:
    _c = _r["national_cumulative_confirmed_cases"]
    _d = _r["national_cumulative_confirmed_deaths"]
    if _c:
        PTS.append((datetime.date.fromisoformat(_r["date"]), int(_c),
                    int(_d) if _d else None))
PTS.sort()

ANCHOR_DATE, ANCHOR_C, ANCHOR_D = PTS[-1]
print("rows with a confirmed-case value : %d" % len(PTS))
print("first / last reported date       : %s / %s" % (PTS[0][0], PTS[-1][0]))
print("anchor_date                      : %s  (latest date on or before the"
      " cutoff reporting cumulative confirmed cases or deaths)" % ANCHOR_DATE)
print("anchor cumulative confirmed cases: %d" % ANCHOR_C)
print("anchor cumulative confirmed deaths: %d" % ANCHOR_D)
print("anchor CFR (confirmed/confirmed) : %.2f%%" % (100.0 * ANCHOR_D / ANCHOR_C))

check("anchor date is the series maximum", ANCHOR_DATE == max(p[0] for p in PTS))
check("anchor date is at or before the cutoff", ANCHOR_DATE <= FORECAST_DATE)
check("anchor cases positive", ANCHOR_C > 0)
check("anchor deaths positive", ANCHOR_D > 0)
check("cumulative cases non-decreasing",
      all(PTS[i][1] >= PTS[i - 1][1] for i in range(1, len(PTS))))
check("cumulative deaths non-decreasing",
      all(PTS[i][2] >= PTS[i - 1][2] for i in range(1, len(PTS))))

# daily increments; a gap between two reported dates is spread evenly over the
# days it covers, so weekly aggregates are not distorted by a missed sitrep
INC = {}
for _i in range(1, len(PTS)):
    _d0, _c0, _x0 = PTS[_i - 1]
    _d1, _c1, _x1 = PTS[_i]
    _g = (_d1 - _d0).days
    for _k in range(1, _g + 1):
        INC[_d0 + datetime.timedelta(days=_k)] = ((_c1 - _c0) / _g,
                                                  (_x1 - _x0) / _g)

_gaps = [( (PTS[i][0] - PTS[i-1][0]).days, PTS[i][0]) for i in range(1, len(PTS))
         if (PTS[i][0] - PTS[i-1][0]).days > 1]
print("\nreporting gaps (>1 day) in the last 90 days:")
for _g, _d in _gaps:
    if (ANCHOR_DATE - _d).days <= 90:
        print("   %s  covers %d days" % (_d, _g))
print("every Sunday since 2026-09-01 is reported individually: %s"
      % all(datetime.date(2026, 9, 6) + datetime.timedelta(days=7 * k)
            in dict((p[0], 1) for p in PTS)
            for k in range(0, 11)))


def wkly(k, idx, end=None):
    """total of `idx` over the 7 days ending (anchor - 7k)."""
    e = (end or ANCHOR_DATE) - datetime.timedelta(days=7 * k)
    return sum(INC[e - datetime.timedelta(days=j)][idx] for j in range(7))


print("\nanchor-aligned weekly totals (week ending Friday), k = 0 is the"
      " week ending %s:" % ANCHOR_DATE)
print("   k  week ending   new cases   new deaths   deaths/cases")
for _k in range(0, 10):
    _e = ANCHOR_DATE - datetime.timedelta(days=7 * _k)
    _wc, _wd = wkly(_k, 0), wkly(_k, 1)
    print("  %2d  %s   %9.0f   %10.0f   %.4f" % (_k, _e, _wc, _wd, _wd / _wc))

_lastdays = [(ANCHOR_DATE - datetime.timedelta(days=j)) for j in range(9, -1, -1)]
print("\nlast 10 reported daily increments (cases):",
      [int(round(INC[d][0])) for d in _lastdays])
print("last 10 reported daily increments (deaths):",
      [int(round(INC[d][1])) for d in _lastdays])

# reporting-artifact check: is the two-day tail dip a signal, and does this
# series rebound after one?
_days = sorted(INC)
_vc = [INC[d][0] for d in _days]
_i = len(_days) - 1
_tail = (sum(_vc[_i - 1:_i + 1]) / 2.0) / (sum(_vc[_i - 6:_i - 1]) / 5.0)
_dip, _oth = [], []
for _j in range(40, len(_days) - 9):
    _r = (sum(_vc[_j - 1:_j + 1]) / 2.0) / (sum(_vc[_j - 6:_j - 1]) / 5.0)
    _t7 = sum(_vc[_j - 6:_j + 1])
    _n9 = sum(_vc[_j + 1:_j + 10])
    (_dip if _r < 0.80 else _oth).append(_n9 / (_t7 * 9.0 / 7.0))
print("\nTAIL-DIP CHECK  last-2-day mean / prior-5-day mean at the anchor = %.3f"
      % _tail)
print("   historically, origins with that ratio < 0.80 (n=%d) went on to a"
      " next-9-day total" % len(_dip))
print("   that was %.3f x the trailing-7 pro rata; all other origins (n=%d):"
      " %.3f x." % (st.mean(_dip), len(_oth), st.mean(_oth)))
print("   -> a tail dip in this series is NOT followed by a catch-up above the"
      " trailing week,")
print("      so no upward bridging correction is applied.  The trailing week"
      " already contains the dip.")

# ==========================================================================
# B.  LEVEL AND GROWTH
# ==========================================================================

hr("B.  LEVEL AND GROWTH")

NWK = int(P["LEVEL_NWK"])
HL = P["LEVEL_HALFLIFE_WK"]


def level_and_slope(idx, nwk=None, end=None):
    nwk = nwk or NWK
    W = [wkly(k, idx, end) for k in range(nwk)]
    xs = [-k for k in range(nwk)]
    ys = [math.log(w) for w in W]
    mx, my = sum(xs) / nwk, sum(ys) / nwk
    g = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
         / sum((x - mx) ** 2 for x in xs))
    wts = [0.5 ** (k / HL) for k in range(nwk)]
    L = sum(w * W[k] * math.exp(g * k) for k, w in enumerate(wts)) / sum(wts)
    return L, g, W


def poisson_loglin(idx, window, end=None):
    """Poisson log-linear fit of daily counts on time (weeks) + weekday."""
    end = end or ANCHOR_DATE
    sub = [(d, v[idx]) for d, v in INC.items() if 0 <= (end - d).days < window]
    X, Y = [], []
    for d, y in sub:
        X.append([1.0, (d - end).days / 7.0]
                 + [1.0 if d.weekday() == k else 0.0 for k in range(6)])
        Y.append(y)
    p = len(X[0])
    beta = [math.log(sum(Y) / len(Y))] + [0.0] * (p - 1)
    for _ in range(60):
        A = [[0.0] * p for _ in range(p)]
        b = [0.0] * p
        for xr, y in zip(X, Y):
            eta = sum(bi * xi for bi, xi in zip(beta, xr))
            mu = math.exp(min(eta, 20.0))
            z = eta + (y - mu) / max(mu, 1e-9)
            for i in range(p):
                b[i] += mu * xr[i] * z
                for j in range(p):
                    A[i][j] += mu * xr[i] * xr[j]
        M = [A[i][:] + [b[i]] for i in range(p)]
        for i in range(p):
            pv = max(range(i, p), key=lambda r: abs(M[r][i]))
            M[i], M[pv] = M[pv], M[i]
            d0 = M[i][i]
            for j in range(i, p + 1):
                M[i][j] /= d0
            for r in range(p):
                if r != i and M[r][i] != 0.0:
                    f = M[r][i]
                    for j in range(i, p + 1):
                        M[r][j] -= f * M[i][j]
        nb = [M[i][p] for i in range(p)]
        if max(abs(nb[i] - beta[i]) for i in range(p)) < 1e-11:
            beta = nb
            break
        beta = nb
    pear = sum((y - math.exp(sum(bi * xi for bi, xi in zip(beta, xr)))) ** 2
               / math.exp(sum(bi * xi for bi, xi in zip(beta, xr)))
               for xr, y in zip(X, Y))
    return beta[1], pear / (len(X) - p)


L0_C, GWK_C, WKS_C = level_and_slope(0)
L0_D, GWK_D, WKS_D = level_and_slope(1)
GGLM_C, DISP_C = poisson_loglin(0, P["GLM_WINDOW"])
GGLM_D, DISP_D = poisson_loglin(1, P["GLM_WINDOW"])

# --- WHO's three-week aggregate read, reproduced from the series ----------
# data/context-summaries/context_summary.json, category risk_assessment,
# location "Democratic Republic of the Congo", report date 2026-11-20:
# "the three-week totals fell only marginally, by 6.7% for cases and 4.6% for
#  deaths, between weeks 41-43 and weeks 44-46".
WHO_CASES_DROP_3WK = 0.067
WHO_DEATHS_DROP_3WK = 0.046
GWHO_C = math.log(1.0 - WHO_CASES_DROP_3WK) / 3.0
GWHO_D = math.log(1.0 - WHO_DEATHS_DROP_3WK) / 3.0


def sunday_week(end_sunday, idx):
    return sum(INC[end_sunday - datetime.timedelta(days=j)][idx] for j in range(7))


_w41_43 = sum(sunday_week(datetime.date(2026, 10, 11)
                          + datetime.timedelta(days=7 * k), 0) for k in range(3))
_w44_46 = sum(sunday_week(datetime.date(2026, 11, 1)
                          + datetime.timedelta(days=7 * k), 0) for k in range(3))
_w41_43d = sum(sunday_week(datetime.date(2026, 10, 11)
                           + datetime.timedelta(days=7 * k), 1) for k in range(3))
_w44_46d = sum(sunday_week(datetime.date(2026, 11, 1)
                           + datetime.timedelta(days=7 * k), 1) for k in range(3))
print("WHO three-week comparison, reproduced from the reference series:")
print("   cases  wk41-43 %.0f -> wk44-46 %.0f : %+.1f%%   (WHO: %+.1f%%)"
      % (_w41_43, _w44_46, 100 * (_w44_46 / _w41_43 - 1), -100 * WHO_CASES_DROP_3WK))
print("   deaths wk41-43 %.0f -> wk44-46 %.0f : %+.1f%%   (WHO: %+.1f%%)"
      % (_w41_43d, _w44_46d, 100 * (_w44_46d / _w41_43d - 1),
         -100 * WHO_DEATHS_DROP_3WK))
check("WHO case drop reproduces the series within 2 points",
      abs(100 * (_w44_46 / _w41_43 - 1) + 100 * WHO_CASES_DROP_3WK) < 2.0)
check("WHO death drop reproduces the series within 2 points",
      abs(100 * (_w44_46d / _w41_43d - 1) + 100 * WHO_DEATHS_DROP_3WK) < 2.0)

# --- testing-denominator read ---------------------------------------------
# National daily "samples analysed by the laboratories that transmitted their
# data" and the number positive, as quoted in the repository's own JSON
# summaries (data/context-summaries/context_summary.json,
# surveillance_data_quality, DRC; cross-read against npi_summary.json).  The
# positives equal the series' own daily confirmed-case increments on every one
# of these dates, which is the check that the denominators belong to the same
# counting frame.  Only the COUNTS are used; nothing about how a sample is
# handled or processed enters this model.
LAB = {datetime.date(2026, 11, 6):  (76, 456),
       datetime.date(2026, 11, 10): (72, 603),
       datetime.date(2026, 11, 11): (83, 647),
       datetime.date(2026, 11, 12): (57, 602),
       datetime.date(2026, 11, 13): (62, 485),
       datetime.date(2026, 11, 14): (60, 634),
       datetime.date(2026, 11, 15): (56, 435),
       datetime.date(2026, 11, 16): (72, 488),
       datetime.date(2026, 11, 19): (43, 753),
       datetime.date(2026, 11, 20): (39, 625)}
print("\nnational testing denominator (positives / samples analysed):")
_mismatch = 0
for _d in sorted(LAB):
    _p, _t = LAB[_d]
    _obs = INC[_d][0]
    _flag = "" if abs(_p - _obs) <= 1.0 else "   <-- differs from the series"
    if _flag:
        _mismatch += 1
    print("   %s  %3d / %4d = %5.2f%%   series daily cases %5.1f%s"
          % (_d, _p, _t, 100.0 * _p / _t, _obs, _flag))
check("parsed laboratory positives agree with the series on every date",
      _mismatch == 0, "%d mismatches" % _mismatch)

_recent = [d for d in LAB if d >= datetime.date(2026, 11, 19)]
_prior = [d for d in LAB if datetime.date(2026, 11, 10) <= d <= datetime.date(2026, 11, 16)]
_pr_rec = sum(LAB[d][0] for d in _recent) / sum(LAB[d][1] for d in _recent)
_pr_pri = sum(LAB[d][0] for d in _prior) / sum(LAB[d][1] for d in _prior)
_dt_wk = (st.mean([(d - ANCHOR_DATE).days for d in _recent])
          - st.mean([(d - ANCHOR_DATE).days for d in _prior])) / 7.0
G_LAB_RAW = math.log(_pr_rec / _pr_pri) / _dt_wk
G_LAB = max(-P["LAB_CAP"], min(P["LAB_CAP"], G_LAB_RAW))
print("   positivity %s..%s = %.2f%%   vs %s..%s = %.2f%%"
      % (min(_prior), max(_prior), 100 * _pr_pri,
         min(_recent), max(_recent), 100 * _pr_rec))
print("   raw read %+.1f%%/week on %.2f weeks of separation -> CAPPED to %+.1f%%/week"
      % (100 * G_LAB_RAW, _dt_wk, 100 * G_LAB))
print("   samples/day rose %.0f -> %.0f (+%.0f%%) while positivity fell, so the"
      % (st.mean([LAB[d][1] for d in _prior]), st.mean([LAB[d][1] for d in _recent]),
         100 * (st.mean([LAB[d][1] for d in _recent])
                / st.mean([LAB[d][1] for d in _prior]) - 1)))
print("   two low days at the end of the series are not a testing artefact.")
check("lab read is capped, not used raw", abs(G_LAB) <= P["LAB_CAP"] + 1e-12)

# --- the blends ------------------------------------------------------------
G_C = (P["W_BASE"] * 0.0 + P["W_GLM"] * GGLM_C + P["W_WK"] * GWK_C
       + P["W_WHO"] * GWHO_C + P["W_LAB"] * G_LAB)
G_D = (P["W_BASE_D"] * 0.0 + P["W_GLM_D"] * GGLM_D + P["W_WK_D"] * GWK_D
       + P["W_WHO_D"] * GWHO_D)
G_PSI = G_D - G_C

print("\nCASE growth reads (log points per week):")
print("   G_BASE persistence                     %+7.3f%%   weight %.2f"
      % (0.0, P["W_BASE"]))
print("   G_GLM  Poisson GLM, %d d daily, DOW    %+7.3f%%   weight %.2f"
      "   (quasi-Poisson dispersion %.2f)"
      % (P["GLM_WINDOW"], 100 * GGLM_C, P["W_GLM"], DISP_C))
print("   G_WK   log-linear, %d weekly totals     %+7.3f%%   weight %.2f"
      % (NWK, 100 * GWK_C, P["W_WK"]))
print("   G_WHO  WHO 3-week aggregate            %+7.3f%%   weight %.2f"
      % (100 * GWHO_C, P["W_WHO"]))
print("   G_LAB  testing denominator (capped)    %+7.3f%%   weight %.2f"
      % (100 * G_LAB, P["W_LAB"]))
print("   ------------------------------------------------------------")
print("   G_CASES                                %+7.3f%%/week" % (100 * G_C))
print("\nDEATH growth reads:")
print("   G_BASE persistence                     %+7.3f%%   weight %.2f"
      % (0.0, P["W_BASE_D"]))
print("   G_GLM                                  %+7.3f%%   weight %.2f"
      "   (quasi-Poisson dispersion %.2f)"
      % (100 * GGLM_D, P["W_GLM_D"], DISP_D))
print("   G_WK                                   %+7.3f%%   weight %.2f"
      % (100 * GWK_D, P["W_WK_D"]))
print("   G_WHO                                  %+7.3f%%   weight %.2f"
      % (100 * GWHO_D, P["W_WHO_D"]))
print("   ------------------------------------------------------------")
print("   G_DEATHS                               %+7.3f%%/week" % (100 * G_D))
print("\nimplied drift in psi = G_DEATHS - G_CASES  = %+.3f%%/week" % (100 * G_PSI))

check("case weights sum to 1",
      abs(P["W_BASE"] + P["W_GLM"] + P["W_WK"] + P["W_WHO"] + P["W_LAB"] - 1) < 1e-9)
check("death weights sum to 1",
      abs(P["W_BASE_D"] + P["W_GLM_D"] + P["W_WK_D"] + P["W_WHO_D"] - 1) < 1e-9)
check("case growth is between the extreme reads",
      min(0.0, GGLM_C, GWK_C, GWHO_C, G_LAB) <= G_C <= max(0.0, GGLM_C, GWK_C, GWHO_C, G_LAB))

print("\nLEVEL at the anchor (de-trended EWMA of the trailing weekly totals,"
      " half-life %.1f weeks):" % HL)
print("   weekly totals used, cases : %s" % [int(round(w)) for w in WKS_C])
print("   L0_CASES  = %8.2f per week  = %.2f per day" % (L0_C, L0_C / 7.0))
print("   weekly totals used, deaths: %s" % [int(round(w)) for w in WKS_D])
print("   L0_DEATHS = %8.2f per week  = %.2f per day" % (L0_D, L0_D / 7.0))
print("   psi0 = L0_DEATHS / L0_CASES = %.4f   (pooled last 3 weeks %.4f,"
      " last 6 %.4f, last 12 %.4f)"
      % (L0_D / L0_C,
         sum(WKS_D[:3]) / sum(WKS_C[:3]),
         sum(wkly(k, 1) for k in range(6)) / sum(wkly(k, 0) for k in range(6)),
         sum(wkly(k, 1) for k in range(12)) / sum(wkly(k, 0) for k in range(12))))
check("L0 cases within 10% of the trailing week", abs(L0_C / WKS_C[0] - 1) < 0.10)
check("L0 deaths within 10% of the trailing week", abs(L0_D / WKS_D[0] - 1) < 0.10)

# measured psi drift, as an independent check on G_PSI
_psi = [WKS_D[k] / WKS_C[k] for k in range(NWK)]
_psi8 = [wkly(k, 1) / wkly(k, 0) for k in range(8)]
_xs = [-k for k in range(8)]
_ys = [math.log(p) for p in _psi8]
_mx, _my = sum(_xs) / 8, sum(_ys) / 8
_gpsi_meas = (sum((x - _mx) * (y - _my) for x, y in zip(_xs, _ys))
              / sum((x - _mx) ** 2 for x in _xs))
print("   measured drift in the weekly death/case ratio over 8 weeks:"
      " %+.3f%%/week" % (100 * _gpsi_meas))
print("   -> the case blend and the death blend are mutually consistent with"
      " the observed psi trend.")
check("implied psi drift is within 1.5 points/week of the measured drift",
      abs(G_PSI - _gpsi_meas) < 0.015,
      "implied %+.3f measured %+.3f" % (G_PSI, _gpsi_meas))

# --- backtest of the point rule -------------------------------------------
PHI = P["PHI"]


def damped_cum(g, w):
    """integral of g * PHI**u du over u in [0, w] weeks."""
    return g * (PHI ** w - 1.0) / math.log(PHI)


WINDOW_SPEC = [(0, 9), (9, 7), (16, 7), (23, 7)]


def point_rule(origin, idx, gmul):
    W = [wkly(k, idx, origin) for k in range(NWK)]
    if min(W) <= 0:
        return None
    xs = [-k for k in range(NWK)]
    ys = [math.log(w) for w in W]
    mx, my = sum(xs) / NWK, sum(ys) / NWK
    g = gmul * (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
                / sum((x - mx) ** 2 for x in xs))
    wts = [0.5 ** (k / HL) for k in range(NWK)]
    # the level is always de-trended with the FITTED slope (an estimation
    # step); only the projection uses the scaled slope (a forecasting choice)
    L = sum(w * W[k] * math.exp(g * k) for k, w in enumerate(wts)) / sum(wts)
    gproj = gmul * g
    out = []
    for off, ln in WINDOW_SPEC:
        out.append(sum((L / 7.0) * math.exp(damped_cum(gproj, d / 7.0))
                       for d in range(off + 1, off + ln + 1)))
    return out


print("\nBACKTEST of the point rule (origins 2026-09-01 .. anchor-30d, the"
      " same windows as the horizons):")
print("   gmul scales the fitted six-week weekly slope; gmul = %.2f is what"
      " this run uses." % (G_C / GWK_C))
for idx, nm in [(0, "cases "), (1, "deaths")]:
    for gmul in (0.0, 0.5, 1.0):
        errs = {j: [] for j in range(4)}
        for o in _days:
            if o < datetime.date(2026, 9, 1) or o > ANCHOR_DATE - datetime.timedelta(days=30):
                continue
            f = point_rule(o, idx, gmul)
            if not f:
                continue
            for j, (off, ln) in enumerate(WINDOW_SPEC):
                act = sum(INC[o + datetime.timedelta(days=d)][idx]
                          for d in range(off + 1, off + ln + 1))
                if act > 0:
                    errs[j].append(math.log(act / f[j]))
        print("   %s gmul=%.1f  " % (nm, gmul)
              + "  ".join("+%d bias %+.3f rmse %.3f"
                          % (j + 1, st.mean(errs[j]),
                             math.sqrt(st.mean([e * e for e in errs[j]])))
                          for j in range(4))
              + "   n=%d" % len(errs[0]))
print("   -> pure persistence (gmul 0) over-predicts by 6-9 log points at every")
print("      horizon over this stretch; the full six-week slope (gmul 1)"
      " under-predicts by")
print("      up to 8 (cases) and 16 (deaths).  The low-bias region is between"
      " them, and")
print("      the blend sits at gmul %.2f -- interpolating, a bias of roughly"
      " -1 to +2 points." % (G_C / GWK_C))

# ==========================================================================
# C.  SCORING THE PREVIOUS RUNS OF THIS DELIVERABLE
# ==========================================================================

hr("C.  SCORING EVERY PRIOR RUN IN forecasts/numbers/")

CUMMAP = dict((p[0], (p[1], p[2])) for p in PTS)
LASTDATE = max(CUMMAP)


def reported(d, idx):
    ks = [k for k in CUMMAP if k <= d]
    return CUMMAP[max(ks)][idx] if ks else None


_scored = []
for _f in sorted(glob.glob(os.path.join(OUTDIR, "*_full.csv"))):
    for _r in csv.DictReader(open(_f)):
        if len(_r) < 20 or _r["type"] != "new":
            continue                      # pre-2026-09-29 five-quantile schema
        _idx = 0 if _r["metric"] == "cases" else 1
        _hd = datetime.date.fromisoformat(_r["horizon_date"])
        if _hd > LASTDATE:
            continue
        _ad = datetime.date.fromisoformat(_r["anchor_date"])
        _st = _ad if _r["horizon"] == "+1" else _hd - datetime.timedelta(days=7)
        _obs = reported(_hd, _idx) - reported(_st, _idx)
        _med = int(_r["median"])
        if _obs <= 0 or _med <= 0:
            continue
        _pit = None
        for _l, _q in zip(QLEVELS, QNAMES):
            if _obs <= int(_r[_q]):
                _pit = _l
                break
        if _pit is None:
            _pit = 97.5
        _scored.append(dict(fd=_r["forecast_date"], metric=_r["metric"],
                            hz=_r["horizon"], obs=_obs, med=_med, pit=_pit,
                            row=_r, logerr=math.log(_obs / _med)))

print("fully scorable `new` rows on the 19-quantile schema: %d" % len(_scored))
print("\nby horizon:")
print("  hz   n  cov50  cov80  cov90   published sd(log)   realised sd  bias   rmse")
TARG = {}
for _h in ["+1", "+2", "+3", "+4"]:
    _s = [x for x in _scored if x["hz"] == _h]
    _c50 = sum(1 for x in _s
               if int(x["row"]["lo50"]) <= x["obs"] <= int(x["row"]["hi50"]))
    _c80 = sum(1 for x in _s
               if int(x["row"]["lo80"]) <= x["obs"] <= int(x["row"]["hi80"]))
    _c90 = sum(1 for x in _s
               if int(x["row"]["lo90"]) <= x["obs"] <= int(x["row"]["hi90"]))
    _pub = st.mean([math.log(int(x["row"]["hi90"]) / int(x["row"]["lo90"]))
                    / (2 * 1.6449) for x in _s])
    _le = [x["logerr"] for x in _s]
    print("  %s  %2d   %3.0f%%   %3.0f%%   %3.0f%%        %.3f           %.3f"
          "   %+.3f  %.3f"
          % (_h, len(_s), 100 * _c50 / len(_s), 100 * _c80 / len(_s),
             100 * _c90 / len(_s), _pub, st.pstdev(_le), st.mean(_le),
             math.sqrt(st.mean([e * e for e in _le]))))
print("\nby metric and horizon (the profile the width targets are set from):")
for _m in ["cases", "deaths"]:
    for _h in ["+1", "+2", "+3", "+4"]:
        _s = [x["logerr"] for x in _scored if x["hz"] == _h and x["metric"] == _m]
        TARG[(_m, _h)] = (st.pstdev(_s), st.mean(_s),
                          math.sqrt(st.mean([e * e for e in _s])))
        print("   %-6s %s  n=%d  sd %.4f  bias %+.4f  rmse %.4f"
              % (_m, _h, len(_s), TARG[(_m, _h)][0], TARG[(_m, _h)][1],
                 TARG[(_m, _h)][2]))
print("\nby run (mean percentile of the observation in the published"
      " distribution; 50 is centred):")
_runs = sorted(set(x["fd"] for x in _scored))
for _fd in _runs:
    _s = [x["pit"] for x in _scored if x["fd"] == _fd]
    print("   %s  n=%2d  mean pit %5.1f" % (_fd, len(_s), st.mean(_s)))

# the most recent run's +1 is only partly observable: score it pro rata
_prev = os.path.join(OUTDIR, "2026-11-17_full.csv")
if os.path.exists(_prev):
    print("\n2026-11-17 run, horizon +1 (anchor 2026-11-14, horizon 2026-11-22,"
          " 8 days) -- the series")
    print("stops at %s, so %d of its 8 days are observable and each published"
          " quantile is scored" % (ANCHOR_DATE, (ANCHOR_DATE - datetime.date(2026, 11, 14)).days))
    print("at %d/8 of its value:" % (ANCHOR_DATE - datetime.date(2026, 11, 14)).days)
    _frac = (ANCHOR_DATE - datetime.date(2026, 11, 14)).days / 8.0
    for _r in csv.DictReader(open(_prev)):
        if _r["type"] != "new" or _r["horizon"] != "+1":
            continue
        _idx = 0 if _r["metric"] == "cases" else 1
        _obs = (reported(ANCHOR_DATE, _idx)
                - reported(datetime.date(2026, 11, 14), _idx))
        _pit = next((l for l, q in zip(QLEVELS, QNAMES)
                     if _obs <= _frac * int(_r[q])), 97.5)
        print("   %-6s observed %d over %d days, pro-rata median %.0f"
              "  -> percentile ~%s"
              % (_r["metric"], _obs, (ANCHOR_DATE - datetime.date(2026, 11, 14)).days,
                 _frac * int(_r["median"]), _pit))

print("""
READ.  The method family was systematically too LOW through late September and
October (mean pit 84, 64, 69 for the 09-29, 10-06, 10-13 runs), crossed centre
on 10-20, overshot on 10-27 and 11-03 (pit 24 and 18) as the curve rolled over,
and has been centred since (11-10 pit 45; the 11-17 run's observable six days
land near its median for deaths and a little under it for cases).  The CENTRE
is in the right place and this run does not re-cut it.

What is clearly wrong is the WIDTH.  The published 90%% band has covered 100%% of
observations at every horizon, the 80%% band 95%%, while the 10%% and 20%% bands
are close to nominal -- the distributions have been right in the middle and far
too heavy in the shoulders.  This run therefore does not apply a blanket
narrowing factor (that would squeeze a centre that is already correct).  It
sets the structural terms so that the simulated sd(log new) lands on the
realised-error profile printed above, with a small cushion, and cuts the
tail-fattening terms (G_REGIME 0.095 -> %.3f, P_HARM 0.08 -> %.2f) that produced
the heavy shoulders.""" % (P["G_REGIME"], P["P_HARM"]))

# ==========================================================================
# D.  WEB CROSS-CHECKS  (no current-outbreak figure is taken from the web)
# ==========================================================================

hr("D.  INDEPENDENT CROSS-CHECKS OF THE REFERENCE SERIES")

# ECDC, "Updates for Ebola disease outbreak caused by Bundibugyo virus --
# Multi-country -- 2026", https://www.ecdc.europa.eu/en/public-health-events/
# 2026-EIP-00026 ; retrieved 2026-11-24.  Each tuple is
# (ECDC update date, data-up-until date, confirmed cases, related deaths).
# These are used ONLY to assert that the reference series and an independent
# publisher agree; no value here enters the forecast.
ECDC = [("2026-11-19", datetime.date(2026, 11, 16), 11504, 5630),
        ("2026-11-16", datetime.date(2026, 11, 14), 11376, 5568),
        ("2026-11-13", datetime.date(2026, 11, 11), 11197, 5471),
        ("2026-11-12", datetime.date(2026, 11, 10), 11114, 5433),
        ("2026-11-11", datetime.date(2026, 11,  9), 11042, 5387),
        ("2026-11-10", datetime.date(2026, 11,  8), 10990, 5354),
        ("2026-11-09", datetime.date(2026, 11,  7), 10920, 5323),
        ("2026-11-06", datetime.date(2026, 11,  4), 10741, 5230)]
print("ECDC event page 2026-EIP-00026 (retrieved 2026-11-24) against the series:")
_bad = 0
for _u, _d, _c, _x in ECDC:
    _sc, _sx = CUMMAP[_d]
    _ok = (_sc == _c and _sx == _x)
    if not _ok:
        _bad += 1
    print("   ECDC update %s, data to %s: %5d / %4d   series: %5d / %4d   %s"
          % (_u, _d, _c, _x, _sc, _sx, "agree" if _ok else "DISAGREE"))
check("ECDC agrees with the series on all 8 cross-check dates", _bad == 0,
      "%d disagreements" % _bad)
print("""
ECDC's most recent update at the cutoff carries data only to 2026-11-16, i.e.
behind the reference series (2026-11-20), so there is no external figure for
the anchor itself and no external disagreement to reconcile.

The one standing external disagreement is the HARMONISED Ituri death track.
Africa CDC's continental brief of 2026-11-01 and ECDC's 2026-11-05 entry both
carry it (+314 deaths; national CFR 51.6%%); the reference series stays on the
un-harmonised track (CFR %.2f%% at the anchor) and the Ituri health-zone table
has shown the same 493 unallocated confirmed deaths on 2026-10-16, 2026-11-12
and 2026-11-20.  It is carried here as the explicit P_HARM branch (%.2f over the
30-day window), not as a shift of the central path.""" % (100.0 * ANCHOR_D / ANCHOR_C, P["P_HARM"]))

# ==========================================================================
# E.  WHICH INTERVENTION EFFECTS THE EVIDENCE SUPPORTS INSIDE THE WINDOW
# ==========================================================================

hr("E.  INTERVENTION EFFECTS INSIDE THE 30-DAY WINDOW")

print("""PHARMACEUTICAL -- no distinct effect is applied, and this is a judgement
call, not an omission.  CDC's scenario assessment of 2026-11-02 states that no
vaccine or therapeutic with demonstrated effectiveness against Bundibugyo virus
is approved, that Ervebo's effect against this strain is unclear, and that
candidate vaccines are in early trials.  The repository's pharma summaries to
2026-11-21 describe a campaign aimed overwhelmingly at frontline providers and
contacts, at a scale that cannot move a national confirmation count inside four
weeks: Tshopo 14,968 vaccinated (100.1% of its provincial target), Haut-Uele
3,522 of 4,428 registered (79.5%), North Kivu 4,828 with 671 of 5,500 doses
left and 10,000 more needed, Ituri 4,169 at Bunia and 549 at Mongbwalu, Bas-Uele
stalled near 2,000 of 13,202 (15%).  A pre-stock-out alert was raised in Ituri
on 2026-11-17 and North Kivu's dose shortage is named by WHO as a constraint on
the response.  Any effect is already inside the realised six-week trend that
G_GLM and G_WK measure; nothing in the evidence supports adding a separate
step down inside the window.

NON-PHARMACEUTICAL -- likewise folded into the measured trend rather than
modelled as a new effect, and the reason is that the operational indicators are
flat-to-deteriorating, not improving: national contact follow-up 82.6% (17 Nov),
79.2% (18 Nov), 85.3% (19 Nov), 81.2% (20 Nov) against a 95% threshold, with
North Kivu -- the largest workload -- consistently the worst covered; safe-burial
realisation 64-68% in Ituri with alerts postponed for team shortfalls; ring
opening and decontamination blocked by insecurity on the Mabalako-Aloya axis and
west of Kalunguta; the Butuhe point of control closed since a 26 September
security incident; and recurring provider strikes over unpaid salaries in
Bas-Uele, Ituri, Haut-Uele and Tshopo.  WHO's own read for 2026-11-20 is that
the response is still not reaching the performance required to interrupt
transmission.  These enter the forecast as WIDTH -- both the downside regime
branch (if the gentle decline is real and consolidates) and the upside one.

TURNING POINT -- none is imposed.  Transmission remained active in 48 of the 68
affected health zones (70.6%) and incidence was rising in 22 of the 54 zones
comparable between the two most recent three-week periods against falling in 28.
That is a slow, uneven drift, not a turn.""")

# ==========================================================================
# F.  THE JOINT PREDICTIVE DISTRIBUTION
# ==========================================================================

hr("F.  SIMULATION")

DAYS = [(h - ANCHOR_DATE).days for h in HORIZONS]
WINDOWS = [(1, DAYS[0])] + [(DAYS[i - 1] + 1, DAYS[i]) for i in range(1, 4)]
MAXD = DAYS[-1]

print("forecast_date %s" % FORECAST_DATE)
for i, h in enumerate(HORIZONS):
    a, b = WINDOWS[i]
    print("   +%d  horizon_date %s  days_from_anchor %2d  `new` window"
          " %s..%s = %d days"
          % (i + 1, h, DAYS[i],
             ANCHOR_DATE + datetime.timedelta(days=a),
             ANCHOR_DATE + datetime.timedelta(days=b), b - a + 1))
check("+1 window length equals days_from_anchor",
      WINDOWS[0][1] - WINDOWS[0][0] + 1 == DAYS[0])
check("+2..+4 windows are 7 days",
      all(WINDOWS[i][1] - WINDOWS[i][0] + 1 == 7 for i in (1, 2, 3)))
check("horizons are the first four Sundays after the forecast date",
      all(h.weekday() == 6 for h in HORIZONS)
      and HORIZONS[0] > FORECAST_DATE
      and (HORIZONS[0] - FORECAST_DATE).days <= 7)

# day-of-week factors, damped and renormalised
_dow = {}
for _d, _v in INC.items():
    if 0 <= (ANCHOR_DATE - _d).days < P["DOW_WINDOW"]:
        _dow.setdefault(_d.weekday(), []).append(_v[0])
_allm = st.mean([x for l in _dow.values() for x in l])
DOW = dict((k, 1.0 + P["DOW_DAMP"] * (st.mean(v) / _allm - 1.0))
           for k, v in _dow.items())
_m = st.mean(DOW.values())
DOW = dict((k, v / _m) for k, v in DOW.items())
print("\nday-of-week factors (damped x%.2f, renormalised to mean 1):"
      % P["DOW_DAMP"])
print("   " + "  ".join("%s %.3f" % (["Mon", "Tue", "Wed", "Thu", "Fri", "Sat",
                                      "Sun"][k], DOW[k]) for k in range(7)))
check("day-of-week factors have mean 1",
      abs(st.mean(DOW.values()) - 1.0) < 1e-9)

BASE_C = [(L0_C / 7.0) * math.exp(damped_cum(G_C, t / 7.0))
          * DOW[(ANCHOR_DATE + datetime.timedelta(days=t)).weekday()]
          for t in range(1, MAXD + 1)]
PSI = [(L0_D / L0_C) * math.exp(damped_cum(G_PSI, t / 7.0))
       for t in range(1, MAXD + 1)]
# The death-lag kernel reaches back up to six days before the anchor.  For
# those already-reported days the model uses its own SMOOTHED anchor-level
# intensity, not the raw reported counts, and that is a judgement call worth
# stating: the two days at the end of the series are 43 and 39 confirmations
# against a 63.4/day level, but the deaths reported on the same two days are
# 37 and 23, a ratio of 0.73 against a 0.54 baseline -- i.e. the low case days
# did NOT transmit into low death days.  Feeding the raw tail into the kernel
# would impose a drop on +1 deaths that the death series itself contradicts.
# Using the raw reported days instead lowers the +1 death median by about 2%;
# the sensitivity table quantifies it.
HIST_C = dict((t, (L0_C / 7.0)
               * DOW[(ANCHOR_DATE + datetime.timedelta(days=t)).weekday()])
              for t in range(-6, 1))
HIST_C_RAW = dict((t, INC[ANCHOR_DATE + datetime.timedelta(days=t)][0])
                  for t in range(-6, 1))

print("\ncentral (no-shock) path:")
print("   window   days   central new cases   central new deaths   cases/day")
for i, (a, b) in enumerate(WINDOWS):
    _c = sum(BASE_C[t - 1] for t in range(a, b + 1))
    _dd = 0.0
    for t in range(a, b + 1):
        s = sum(LAG[k] * (BASE_C[t - k - 1] if t - k >= 1 else HIST_C[t - k])
                for k in range(7))
        _dd += s * PSI[t - 1]
    print("   +%d       %2d       %8.1f            %8.1f           %6.2f"
          % (i + 1, b - a + 1, _c, _dd, _c / (b - a + 1)))


def gammavar(shape, rng):
    """Marsaglia-Tsang gamma deviate, scale 1."""
    if shape < 1.0:
        return gammavar(shape + 1.0, rng) * rng.random() ** (1.0 / shape)
    d = shape - 1.0 / 3.0
    c = 1.0 / math.sqrt(9.0 * d)
    while True:
        x = rng.gauss(0.0, 1.0)
        v = (1.0 + c * x) ** 3
        if v <= 0.0:
            continue
        u = rng.random()
        if math.log(u) < 0.5 * x * x + d - d * v + d * math.log(v):
            return d * v


rng = random.Random(SEED)
newC = [[] for _ in range(4)]
newD = [[] for _ in range(4)]
cumC = [[] for _ in range(4)]
cumD = [[] for _ in range(4)]

for _p in range(N_PATHS):
    off = rng.gauss(0.0, P["SD_OFFSET"])
    u = rng.random()
    if u < P["P_CONTROL"]:
        greg = -P["G_REGIME"]
    elif u < P["P_CONTROL"] + P["P_EXPANSION"]:
        greg = P["G_REGIME"]
    else:
        greg = 0.0
    psi_off = rng.gauss(0.0, P["PSI_SPREAD"])
    harm_win = rng.randrange(4) if rng.random() < P["P_HARM"] else -1
    rw = 0.0
    psiw = 0.0
    accC = 0
    accD = 0
    for wi, (a, b) in enumerate(WINDOWS):
        rw += rng.gauss(0.0, P["SD_RW"])
        psiw += rng.gauss(0.0, P["PSI_WALK"])
        rep = rng.gauss(0.0, P["SD_REPORT"])

        def lat(t):
            adj = off * (t / 7.0) + rw + rep + greg * max(t - 7, 0) / 7.0
            return BASE_C[t - 1] * math.exp(adj)

        lam_c = 0.0
        for t in range(a, b + 1):
            lam_c += lat(t)
        lam_d = 0.0
        pf = math.exp(psi_off + psiw)
        for t in range(a, b + 1):
            s = 0.0
            for k in range(7):
                tt = t - k
                s += LAG[k] * (lat(tt) if tt >= 1 else HIST_C[tt])
            lam_d += s * PSI[t - 1] * pf
        if rng.random() < P["P_BACKLOG"] * ((b - a + 1) / 7.0):
            bl = P["BACKLOG_MED"] * math.exp(rng.gauss(0.0, P["BACKLOG_LSD"]))
            lam_c += bl
            lam_d += bl * P["BACKLOG_DFRAC"]
        if harm_win == wi:
            lam_d += P["HARM_MED"] * math.exp(rng.gauss(0.0, P["HARM_LSD"]))
        nc = gammavar(P["NB_CASES"], rng) / P["NB_CASES"] * lam_c
        nd = gammavar(P["NB_DEATHS"], rng) / P["NB_DEATHS"] * lam_d
        ic = int(nc + rng.random())
        idd = int(nd + rng.random())
        accC += ic
        accD += idd
        newC[wi].append(ic)
        newD[wi].append(idd)
        cumC[wi].append(ANCHOR_C + accC)
        cumD[wi].append(ANCHOR_D + accD)

for _l in newC + newD + cumC + cumD:
    _l.sort()


def quant(sorted_vals, pct):
    k = (len(sorted_vals) - 1) * pct / 100.0
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return float(sorted_vals[int(k)])
    return sorted_vals[int(f)] * (c - k) + sorted_vals[int(c)] * (k - f)


print("\n%d paths, seed %d." % (N_PATHS, SEED))
print("\nachieved vs target sd(log new) -- the width calibration of section C:")
print("   metric hz   achieved   target   realised error of prior runs (sd / rmse)")
_width_ok = True
for i, h in enumerate(["+1", "+2", "+3", "+4"]):
    for m, arr in (("cases", newC[i]), ("deaths", newD[i])):
        ach = math.log(quant(arr, 95) / quant(arr, 5)) / (2 * 1.6449)
        tgt = P["TARGET_SD_%s%d" % ("C" if m == "cases" else "D", i + 1)]
        ok = abs(ach - tgt) <= P["TARGET_TOL"]
        _width_ok = _width_ok and ok
        print("   %-6s %s     %.4f    %.4f    %.4f / %.4f    %s"
              % (m, h, ach, tgt, TARG[(m, h)][0], TARG[(m, h)][2],
                 "" if ok else "<-- OFF TARGET"))
check("simulated widths land on the calibrated targets", _width_ok)

# ==========================================================================
# G.  BUILD THE ROWS
# ==========================================================================

hr("G.  FORECAST TABLE")

ROWS = []
for metric, newarr, cumarr, anch in (("cases", newC, cumC, ANCHOR_C),
                                     ("deaths", newD, cumD, ANCHOR_D)):
    for typ, arrs in (("new", newarr), ("cumulative", cumarr)):
        for i in range(4):
            vals = [int(round(quant(arrs[i], p))) for p in QLEVELS]
            # enforce ascending order (rounding can tie, never invert)
            for j in range(1, len(vals)):
                if vals[j] < vals[j - 1]:
                    vals[j] = vals[j - 1]
            ROWS.append(dict(metric=metric, type=typ, h=i, vals=vals))


def get(metric, typ, i):
    return next(r for r in ROWS if r["metric"] == metric and r["type"] == typ
                and r["h"] == i)


# identity: at +1 the cumulative quantile IS anchor + the new quantile, at every
# quantile, because cum = anchor + new on every path.  Imposed exactly.
for metric, anch in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    nrow = get(metric, "new", 0)
    crow = get(metric, "cumulative", 0)
    crow["vals"] = [anch + v for v in nrow["vals"]]

# cumulative must be >= anchor and non-decreasing across horizons at every
# quantile.  True by construction (paths accumulate); asserted and repaired.
for metric, anch in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    prev = [anch] * len(QLEVELS)
    for i in range(4):
        row = get(metric, "cumulative", i)
        row["vals"] = [max(v, p) for v, p in zip(row["vals"], prev)]
        prev = row["vals"]

for metric, anch in (("cases", ANCHOR_C), ("deaths", ANCHOR_D)):
    for i in range(4):
        r = get(metric, "cumulative", i)
        check("%s cumulative +%d >= anchor" % (metric, i + 1),
              all(v >= anch for v in r["vals"]))
        check("%s cumulative +%d ascending" % (metric, i + 1),
              all(r["vals"][j] >= r["vals"][j - 1] for j in range(1, 19)))
        n = get(metric, "new", i)
        check("%s new +%d ascending and non-negative" % (metric, i + 1),
              all(n["vals"][j] >= n["vals"][j - 1] for j in range(1, 19))
              and n["vals"][0] >= 0)
        if i:
            pr = get(metric, "cumulative", i - 1)
            check("%s cumulative non-decreasing %d->%d" % (metric, i, i + 1),
                  all(a >= b for a, b in zip(r["vals"], pr["vals"])))
    check("%s +1 cumulative = anchor + +1 new at every quantile" % metric,
          all(c == anch + n for c, n in zip(get(metric, "cumulative", 0)["vals"],
                                            get(metric, "new", 0)["vals"])))

print("new cases   : " + "  ".join(
    "+%d %d [%d-%d]" % (i + 1, get("cases", "new", i)["vals"][9],
                        get("cases", "new", i)["vals"][0],
                        get("cases", "new", i)["vals"][18]) for i in range(4)))
print("cum cases   : " + "  ".join(
    "+%d %d [%d-%d]" % (i + 1, get("cases", "cumulative", i)["vals"][9],
                        get("cases", "cumulative", i)["vals"][0],
                        get("cases", "cumulative", i)["vals"][18]) for i in range(4)))
print("new deaths  : " + "  ".join(
    "+%d %d [%d-%d]" % (i + 1, get("deaths", "new", i)["vals"][9],
                        get("deaths", "new", i)["vals"][0],
                        get("deaths", "new", i)["vals"][18]) for i in range(4)))
print("cum deaths  : " + "  ".join(
    "+%d %d [%d-%d]" % (i + 1, get("deaths", "cumulative", i)["vals"][9],
                        get("deaths", "cumulative", i)["vals"][0],
                        get("deaths", "cumulative", i)["vals"][18]) for i in range(4)))

print("\nimplied daily rates and weekly change at the median:")
_prevrate = WKS_C[0] / 7.0
for i, (a, b) in enumerate(WINDOWS):
    _r = get("cases", "new", i)["vals"][9] / (b - a + 1)
    print("   +%d  %6.2f cases/day  (%+.1f%% on the previous window;"
          " anchor week was %.2f/day)"
          % (i + 1, _r, 100 * (_r / _prevrate - 1), WKS_C[0] / 7.0))
    _prevrate = _r
_prevrate = WKS_D[0] / 7.0
for i, (a, b) in enumerate(WINDOWS):
    _r = get("deaths", "new", i)["vals"][9] / (b - a + 1)
    print("   +%d  %6.2f deaths/day (%+.1f%%; anchor week %.2f/day)"
          % (i + 1, _r, 100 * (_r / _prevrate - 1), WKS_D[0] / 7.0))
    _prevrate = _r
print("   implied CFR at +4 (median/median): %.2f%%  (anchor %.2f%%)"
      % (100.0 * get("deaths", "cumulative", 3)["vals"][9]
         / get("cases", "cumulative", 3)["vals"][9],
         100.0 * ANCHOR_D / ANCHOR_C))

# ==========================================================================
# H.  SENSITIVITY
# ==========================================================================

hr("H.  SENSITIVITY OF THE PUBLISHED MEDIANS TO EVERY JUDGEMENT CALL")

print("""Re-run the script with the parameter set to the value shown to reproduce
each line.  The baseline is the published run.  Effect is on the +4 cumulative
median.  (These are computed analytically on the central path, which is what
moves the median; interval-width parameters are listed with their effect on the
+4 90% band instead.)""")


def central_total(gc, gpsi, l0c, l0d, phi=None, idx=0, hist=None):
    phi = phi or PHI
    hist = hist if hist is not None else HIST_C
    cg = lambda g, w: g * (phi ** w - 1.0) / math.log(phi)
    base = [(l0c / 7.0) * math.exp(cg(gc, t / 7.0))
            * DOW[(ANCHOR_DATE + datetime.timedelta(days=t)).weekday()]
            for t in range(1, MAXD + 1)]
    psi = [(l0d / l0c) * math.exp(cg(gpsi, t / 7.0)) for t in range(1, MAXD + 1)]
    if idx == 0:
        return sum(base)
    tot = 0.0
    for t in range(1, MAXD + 1):
        s = sum(LAG[k] * (base[t - k - 1] if t - k >= 1 else hist[t - k])
                for k in range(7))
        tot += s * psi[t - 1]
    return tot


_b_c = central_total(G_C, G_PSI, L0_C, L0_D, idx=0)
_b_d = central_total(G_C, G_PSI, L0_C, L0_D, idx=1)
print("\nbaseline central 30-day totals: cases %.0f, deaths %.0f -> cumulative"
      " %.0f / %.0f" % (_b_c, _b_d, ANCHOR_C + _b_c, ANCHOR_D + _b_d))
print("\n   change                                   +4 cum cases   +4 cum deaths")


def sens(label, gc=None, gd=None, l0c=None, l0d=None, phi=None):
    gcv = G_C if gc is None else gc
    gdv = G_D if gd is None else gd
    gp = gdv - gcv
    c = central_total(gcv, gp, l0c or L0_C, l0d or L0_D, phi, 0)
    d = central_total(gcv, gp, l0c or L0_C, l0d or L0_D, phi, 1)
    print("   %-40s %+7.0f (%+.2f%%) %+7.0f (%+.2f%%)"
          % (label, c - _b_c, 100 * (c - _b_c) / (ANCHOR_C + _b_c),
             d - _b_d, 100 * (d - _b_d) / (ANCHOR_D + _b_d)))


_wnb_c = 1.0 - P["W_BASE"]          # weight on the non-persistence case reads
_wnb_d = 1.0 - P["W_BASE_D"]
sens("W_BASE -> 0.00 (reads carry everything)",
     gc=G_C / _wnb_c, gd=G_D / _wnb_d)
sens("W_BASE -> 0.85 (near pure persistence)",
     gc=G_C * (0.15 / _wnb_c), gd=G_D * (0.15 / _wnb_d))
sens("drop G_LAB, weight to persistence",
     gc=G_C - P["W_LAB"] * G_LAB)
sens("G_LAB uncapped (%+.1f%%/wk)" % (100 * G_LAB_RAW),
     gc=G_C - P["W_LAB"] * G_LAB + P["W_LAB"] * G_LAB_RAW)
sens("drop G_WHO, weight to persistence",
     gc=G_C - P["W_WHO"] * GWHO_C, gd=G_D - P["W_WHO_D"] * GWHO_D)
sens("drop G_GLM and G_WK, weight to persistence",
     gc=G_C - P["W_GLM"] * GGLM_C - P["W_WK"] * GWK_C,
     gd=G_D - P["W_GLM_D"] * GGLM_D - P["W_WK_D"] * GWK_D)
sens("PHI 0.85 -> 1.00 (no damping)", phi=0.999999)
sens("PHI 0.85 -> 0.70 (harder damping)", phi=0.70)
sens("LEVEL_HALFLIFE 1.6 -> 1.0 week",
     l0c=sum(0.5 ** (k / 1.0) * WKS_C[k] * math.exp(GWK_C * k) for k in range(NWK))
         / sum(0.5 ** (k / 1.0) for k in range(NWK)),
     l0d=sum(0.5 ** (k / 1.0) * WKS_D[k] * math.exp(GWK_D * k) for k in range(NWK))
         / sum(0.5 ** (k / 1.0) for k in range(NWK)))
sens("LEVEL_HALFLIFE 1.6 -> 3.0 weeks",
     l0c=sum(0.5 ** (k / 3.0) * WKS_C[k] * math.exp(GWK_C * k) for k in range(NWK))
         / sum(0.5 ** (k / 3.0) for k in range(NWK)),
     l0d=sum(0.5 ** (k / 3.0) * WKS_D[k] * math.exp(GWK_D * k) for k in range(NWK))
         / sum(0.5 ** (k / 3.0) for k in range(NWK)))
sens("L0 = trailing week only",
     l0c=WKS_C[0], l0d=WKS_D[0])
sens("psi drift forced to zero", gd=G_C)
_saveLAG = LAG[:]
LAG[:] = [1.0 / 7.0] * 7
_flat_d = central_total(G_C, G_PSI, L0_C, L0_D, idx=1)
LAG[:] = _saveLAG
print("   %-40s %7s           %+7.0f (%+.2f%%)"
      % ("LAG kernel -> flat 1/7 over lags 0-6", "-",
         _flat_d - _b_d, 100 * (_flat_d - _b_d) / (ANCHOR_D + _b_d)))
_raw_d = central_total(G_C, G_PSI, L0_C, L0_D, idx=1, hist=HIST_C_RAW)
print("   %-40s %7s           %+7.0f (%+.2f%%)"
      % ("pre-anchor kernel input -> raw reported", "-",
         _raw_d - _b_d, 100 * (_raw_d - _b_d) / (ANCHOR_D + _b_d)))
print("   (with case intensity this flat the death-lag kernel is near-inert,")
print("    which is why its exact shape is not a material judgement call.)")

print("\n   interval-width parameters (effect on the +4 new-cases 90% band,"
      " re-run to reproduce):")
print("   G_REGIME 0.058 -> 0.000 : removes the regime mixture entirely")
print("   G_REGIME 0.058 -> 0.095 : the 2026-11-17 run's value")
print("   P_HARM   0.06  -> 0.00  : no harmonisation branch (deaths only)")
print("   P_BACKLOG 0.04 -> 0.00  : no backlog branch")
print("   SD_OFFSET/SD_RW/SD_REPORT scale the whole fan; see section F for the"
      " achieved-vs-target table that pins them.")

# ==========================================================================
# S.  SELF-CHECKS AND OUTPUT
# ==========================================================================

hr("S.  OUTPUT AND SELF-CHECKS")

TYPEORDER = [("cases", "new"), ("cases", "cumulative"),
             ("deaths", "new"), ("deaths", "cumulative")]
lines = [HEADER]
for metric, typ in TYPEORDER:
    for i in range(4):
        r = get(metric, typ, i)
        lines.append(",".join(
            [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), str(DAYS[i]),
             COUNTRY, metric, typ, "+%d" % (i + 1), HORIZONS[i].isoformat()]
            + [str(v) for v in r["vals"]]))
BODY = "\n".join(lines) + "\n"

check("16 data rows", len(lines) - 1 == 16)
check("header matches the contract exactly", lines[0] == HEADER)
_ref = os.path.join(OUTDIR, "2026-11-17_full.csv")
if os.path.exists(_ref):
    check("header byte-identical to the previous run's",
          open(_ref).readline().rstrip("\n") == HEADER)
check("every value is a non-negative integer",
      all(all(v >= 0 and float(v).is_integer() for v in get(m, t, i)["vals"])
          for m, t in TYPEORDER for i in range(4)))
check("27 columns on every row", all(len(l.split(",")) == 27 for l in lines))
check("country is DRC on every row",
      all(l.split(",")[3] == COUNTRY for l in lines[1:]))
check("days_from_anchor matches the dates",
      all(int(lines[1 + k].split(",")[2])
          == (datetime.date.fromisoformat(lines[1 + k].split(",")[7]) - ANCHOR_DATE).days
          for k in range(16)))

name = os.path.join(OUTDIR, "%s_full.csv" % FORECAST_DATE.isoformat())
if WRITE:
    v = 1
    while os.path.exists(name):
        with open(name) as fh:
            if fh.read() == BODY:
                break
        v += 1
        name = os.path.join(OUTDIR, "%s_full_v%d.csv"
                            % (FORECAST_DATE.isoformat(), v))
    with open(name, "w") as fh:
        fh.write(BODY)
    print("written: %s" % name)
else:
    print("--no-write: nothing written.  CSV would be:")
print()
print(BODY)

_fail = [c for c in CHECKS if not c[1]]
print("self-checks: %d run, %d failed" % (len(CHECKS), len(_fail)))
for nm, ok, det in CHECKS:
    print("   [%s] %s%s" % ("ok" if ok else "FAIL", nm, ("  -- " + det) if det else ""))
if _fail:
    raise SystemExit("SELF-CHECKS FAILED: %s" % ", ".join(c[0] for c in _fail))
print("\nAll self-checks passed.")
