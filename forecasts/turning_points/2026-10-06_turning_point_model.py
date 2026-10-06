#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change probability model
2026 Bundibugyo (BDBV) Ebola outbreak - DR Congo
=================================================

forecast_date       2026-10-06 (Tuesday)
information cutoff  2026-10-06T00:00Z
anchor_date         2026-10-02 (Friday; latest date in the DRC series)
horizons +1..+4     first four Sundays strictly after forecast_date
                    2026-10-11, 2026-10-18, 2026-10-25, 2026-11-01
                    days_from_anchor 9, 16, 23, 30

WHAT THIS ESTIMATES
-------------------
The probability that the SHAPE of the curve of NEW reported confirmed cases
(and, separately, NEW confirmed deaths) changes, relative to the regime the
curve is in at the anchor.  It is a regime classification, NOT a count
forecast, NOT spillover, NOT under-ascertainment.

Each horizon is a POINT-IN-TIME SNAPSHOT: the regime AT horizon_date versus
the current (anchor) trajectory - not a cumulative "has a change emerged by
+k".  Probabilities are therefore NOT forced monotone across +1 -> +4.

THE ROUND'S HEADLINE: THE SIGN OF THE REFERENCE SLOPE HAS FLIPPED
-----------------------------------------------------------------
The two consecutive down-weeks that the 2026-09-29 round built on have ended.
Since the trough of 2026-09-25 the trailing-7-day mean of new confirmed cases
has risen on SEVEN CONSECUTIVE DAYS (53.6 -> 64.7 per day, +20.7%), with
national test positivity rising 13.5% -> 17.1% on FEWER samples per day
(396.0 -> 378.4).  The current regime is therefore renewed GROWTH, not
decline.  Everything downstream - the reference slope g0, the classifier
geometry, and the meaning of each regime label - follows from that.

Because the reference slope is now POSITIVE, the classifier of the
2026-09-29 round (written for a declining reference) had to be generalised.
See CLASSIFIER below; the generalisation reduces EXACTLY to the prior
round's rule when g0 < 0.

DATA DISCIPLINE
---------------
Every current-outbreak count used here comes from
    data/processed/DRC_numerical_data_daily.csv
(national cumulative confirmed cases / confirmed deaths, daily).
Qualitative inputs (laboratory effort, contact follow-up, bed occupancy,
security, vaccination) come from data/{context,spread,npi,pharma}-summaries/
and enter ONLY as named scenario weights / parameters, with the evidence in
the comment on each parameter.  Web sources supplied method and parameter
choices only (generation interval, growth-rate -> R mapping, detection
asymmetry, sub-epidemic structure, positivity interpretation, R0 scale) and
are cited in reasoning/2026-10-06_turning-point-forecast-full.md.

The model is CLOSED FORM (Gaussian mixture evaluated with math.erf).  There
is no Monte Carlo and no seed; the numbers are exactly reproducible.

Run:  python3 reasoning/code/2026-10-06_turning_point_model.py
      (writes the CSV; prints the full working)
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os
import sys
from dataclasses import dataclass, field

# ----------------------------------------------------------------------------
# 0.  PIPELINE CONTRACT (fixed by the runtime, verified against the series)
# ----------------------------------------------------------------------------

FORECAST_DATE = dt.date(2026, 10, 6)          # current UTC date
INFO_CUTOFF   = dt.date(2026, 10, 6)          # 2026-10-06T00:00Z
COUNTRY       = "DRC"

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_CSV  = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_DIR     = os.path.join(REPO, "forecasts", "turning_points")
OUT_CSV     = os.path.join(OUT_DIR, f"{FORECAST_DATE.isoformat()}_full.csv")

METRICS = ("cases", "deaths")
EVENTS  = ("continued_trend", "any_substantial_change",
           "plateau", "peak_decline", "reacceleration")

# ----------------------------------------------------------------------------
# 1.  THE SERIES
# ----------------------------------------------------------------------------

def load_series(path: str):
    """national cumulative confirmed cases / deaths, by date, DRC rows only."""
    cases, deaths = {}, {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(row["date"])
            c = row["national_cumulative_confirmed_cases"].strip()
            k = row["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[d] = int(c)
            if k:
                deaths[d] = int(k)
    return cases, deaths


CUM_CASES, CUM_DEATHS = load_series(SERIES_CSV)

# anchor_date = latest date on or before the cutoff reporting either cumulative
# confirmed cases or cumulative confirmed deaths.
ANCHOR_DATE = max(d for d in set(CUM_CASES) | set(CUM_DEATHS) if d <= INFO_CUTOFF)
ANCHOR = {"cases": CUM_CASES[ANCHOR_DATE], "deaths": CUM_DEATHS[ANCHOR_DATE]}

# horizons: first four Sundays strictly after forecast_date
def first_sundays_after(d0: dt.date, n: int):
    out, d = [], d0 + dt.timedelta(days=1)
    while len(out) < n:
        if d.weekday() == 6:                  # Monday=0 ... Sunday=6
            out.append(d)
        d += dt.timedelta(days=1)
    return out

HORIZON_DATES = first_sundays_after(FORECAST_DATE, 4)
HORIZON_LABELS = ("+1", "+2", "+3", "+4")
DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]
H_EFF = [d / 7.0 for d in DAYS_FROM_ANCHOR]   # horizon in weeks from the anchor window

CUM = {"cases": CUM_CASES, "deaths": CUM_DEATHS}


def weekly(metric: str, end: dt.date) -> int:
    """New reported count in the 7 days ENDING `end` (inclusive).

    Computed from cumulative endpoints: cum(end) - cum(end-7).  A trailing
    7-day window contains each weekday exactly once, so it is weekday-balanced
    and needs no day-of-week adjustment.  The horizon windows (7 days ending on
    a Sunday) are balanced in the same way, so anchor and horizon windows are
    directly comparable.  (The anchor date 2026-10-02 is a Friday, so no
    complete Sunday-Saturday week ends at the anchor; the trailing-7 convention
    avoids having to impute a Saturday.)
    """
    c = CUM[metric]
    return c[end] - c[end - dt.timedelta(days=7)]


# weekly series, stepping back from the anchor in 7-day blocks
N_WEEKS_BACK = 12
WEEK_ENDS = [ANCHOR_DATE - dt.timedelta(days=7 * i) for i in range(N_WEEKS_BACK)][::-1]
WEEKLY = {m: [weekly(m, e) for e in WEEK_ENDS] for m in METRICS}

ANCHOR_WEEK = {m: WEEKLY[m][-1] for m in METRICS}   # the base of every Delta

# ----------------------------------------------------------------------------
# 2.  GROWTH READ  (all arithmetic reported in the reasoning file comes from here)
# ----------------------------------------------------------------------------

# Generation interval for the R proxy ONLY (a diagnostic; it does not enter the
# probabilities).  WHO Ebola Response Team, NEJM 2014;371:1481-95: serial
# interval 15.3 +/- 9.3 days -> Gamma shape a = (15.3/9.3)^2, rate b = 15.3/9.3^2.
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2
GI_RATE  = GI_MEAN / (GI_SD ** 2)


def loglin_weekly_slope(vals):
    """OLS slope of ln(value) on week index; returns weekly log growth rate."""
    y = [math.log(v) for v in vals]
    n = len(y)
    tbar = (n - 1) / 2.0
    ybar = sum(y) / n
    sxy = sum((i - tbar) * (y[i] - ybar) for i in range(n))
    sxx = sum((i - tbar) ** 2 for i in range(n))
    return sxy / sxx


def R_from_r(r_daily: float) -> float:
    """Wallinga & Lipsitch 2007, Gamma generation interval: R = (1 + r/b)^a."""
    base = 1.0 + r_daily / GI_RATE
    if base <= 0:
        return 0.0
    return base ** GI_SHAPE


@dataclass
class GrowthRead:
    metric: str
    wow_log: float            # last week-over-week log ratio
    slope3: float             # 3-week log-linear weekly slope
    slope4: float             # 4-week log-linear weekly slope
    slope5: float
    slope9: float             # 9-week ("is this a plateau?") slope
    r14: float                # 14-day daily growth rate
    R14: float
    r7: float                 # 7-day daily growth rate
    R7: float


def growth_read(metric: str) -> GrowthRead:
    w = WEEKLY[metric]
    return GrowthRead(
        metric=metric,
        wow_log=math.log(w[-1] / w[-2]),
        slope3=loglin_weekly_slope(w[-3:]),
        slope4=loglin_weekly_slope(w[-4:]),
        slope5=loglin_weekly_slope(w[-5:]),
        slope9=loglin_weekly_slope(w[-9:]),
        r14=math.log(w[-1] / w[-3]) / 14.0,
        R14=R_from_r(math.log(w[-1] / w[-3]) / 14.0),
        r7=math.log(w[-1] / w[-2]) / 7.0,
        R7=R_from_r(math.log(w[-1] / w[-2]) / 7.0),
    )


READ = {m: growth_read(m) for m in METRICS}

# ---- reference slope g0 -----------------------------------------------------
# JUDGEMENT CALL 1 (carried unchanged from the 2026-09-29 round, deliberately
# NOT re-tuned now that it points the other way): g0 is the most recent
# week-over-week log ratio shrunk 25% toward the 4-week log-linear weekly slope.
# Rationale (unchanged): the last ratio alone over-fits one observation; the
# 4-week slope straddles the turning point.  This round the two disagree in
# SIGN (+0.189 vs -0.109), so the rule acts as a genuine prior-vs-data
# compromise rather than a cosmetic shrink.  Sensitivity over the whole
# defensible range of g0 is printed below and tabulated in the reasoning file.
SHRINK_WOW = 0.75

g0_cases = SHRINK_WOW * READ["cases"].wow_log + (1 - SHRINK_WOW) * READ["cases"].slope4
g0_deaths_own = SHRINK_WOW * READ["deaths"].wow_log + (1 - SHRINK_WOW) * READ["deaths"].slope4

# JUDGEMENT CALL 2: the deaths reference is a 50/50 blend of its own estimate
# and the cases estimate.  Justification: the weekly deaths/cases ratio is
# mechanically stable (printed below), so the death series is essentially the
# case series scaled by ~0.48 with a short lag; its own weekly ratio is the
# noisier of the two and is distorted by single large days (49 deaths on
# 2026-09-26, 38 on 2026-10-02).
DEATHS_OWN_WEIGHT = 0.50
g0_deaths = DEATHS_OWN_WEIGHT * g0_deaths_own + (1 - DEATHS_OWN_WEIGHT) * g0_cases

G0 = {"cases": g0_cases, "deaths": g0_deaths}

# ---- deaths lag echo --------------------------------------------------------
# JUDGEMENT CALL 3 (same formula as the 2026-09-29 round, inputs updated and
# SIGN REVERSED by the data): echo = lag_share * (Delta_cases - Delta_deaths)
# over the anchor window.  Confirmed deaths arrive through two channels:
# community post-mortem-swab confirmations (a case and a death in the same
# event - no lag) and intra-CTE deaths (the lagging channel).  In the anchor
# window 160 of 228 confirmed deaths (70.2%) were community post-mortem swabs
# and 68 (29.8%) were intra-CTE [INSP SitRep N 135-141, spread_summary.json].
# This week deaths rose MORE than cases, so the lagging channel owes a partial
# reversion back toward the case trajectory - the echo is NEGATIVE, where last
# round it was negative for the opposite reason (cases had fallen faster).
DEATH_LAG_SHARE = 0.298          # intra-CTE share of anchor-window confirmed deaths
DEATH_ECHO = DEATH_LAG_SHARE * (READ["cases"].wow_log - READ["deaths"].wow_log)

# JUDGEMENT CALL 3b: the scenario rate paths below are written in absolute
# weekly log-rates calibrated to the CASE series.  For deaths they are shifted
# by (g0_deaths - g0_cases) so that each scenario sits at the SAME distance
# from its own metric's reference.  Without the shift, the deaths distribution
# would sit systematically below a steeper deaths reference and lose
# `continued_trend` mass for a bookkeeping reason rather than a substantive
# one.  The two series are mechanically coupled (sd of the log weekly
# deaths/cases ratio = 0.04 over five windows), so the regime SHAPE is shared;
# what legitimately differs between the metrics is the reference level, the
# observation noise, the measured band and the lag echo - and those, not the
# scenario geometry, are what make the two sets of probabilities differ.
DEATHS_RATE_OFFSET = g0_deaths - g0_cases

# ----------------------------------------------------------------------------
# 3.  THE DECISION BAND  (measured, not assumed)
# ----------------------------------------------------------------------------
# `continued_trend` must not be declared or denied by ordinary reporting noise.
# The band is the MEASURED week-over-week log-ratio sd of this series,
# estimated on the six most recent CLEAN weeks STRICTLY BEFORE the anchor week
# - so the band cannot be inflated by the very move it has to classify.
# "Clean" excludes the 2026-07-22 retrospective-harmonisation dump week and its
# mechanical rebound.
BAND_N_CLEAN_WEEKS = 6
BAND_MARGIN = 0.010              # conservatism margin: only six clean weeks exist


def measured_band(metric: str) -> tuple[float, list[float]]:
    w = WEEKLY[metric]
    # ratios of the weeks strictly before the anchor week, most recent first
    ratios = [math.log(w[i] / w[i - 1]) for i in range(1, len(w) - 1)]
    ratios = ratios[-BAND_N_CLEAN_WEEKS:]
    n = len(ratios)
    mu = sum(ratios) / n
    sd = math.sqrt(sum((x - mu) ** 2 for x in ratios) / (n - 1))
    k = math.ceil((sd + BAND_MARGIN) * 100) / 100.0      # round UP to the 0.01 grid
    return k, ratios


BAND_K = {}
BAND_RATIOS = {}
for m in METRICS:
    BAND_K[m], BAND_RATIOS[m] = measured_band(m)

# ----------------------------------------------------------------------------
# 4.  SCENARIOS
# ----------------------------------------------------------------------------
# Four piecewise-constant weekly log-growth paths for weeks 1-4 after the
# anchor (week 5 repeats week 4; needed because h_eff runs to 4.286).
# The SAME absolute rate paths are used for both metrics, because the regime is
# a property of the epidemic, not of the metric; the metrics differ through
# their own reference slope g0, their own measured band, their own observation
# noise, and (deaths only) the lag echo.
#
# JUDGEMENT CALL 4 - THE WEIGHTS ARE THIS ROUND'S PRINCIPAL JUDGEMENT.
#   S1 + S2 = 0.50  "the renewed growth does not persist"
#   S3 + S4 = 0.50  "it persists or strengthens"
# Last round the equivalent split (around a DECLINING reference) was 0.60 on
# "the decline continues".  What moved it is in each scenario's comment.

@dataclass
class Scenario:
    name: str
    rates: tuple               # weekly log growth for weeks 1,2,3,4 (week 5 = week 4)
    weight: float
    s: float                   # within-scenario sd of the accumulated rate, per sqrt(week)
    why: str


SCENARIOS = [
    Scenario(
        name="S1 rebound transient, decline resumes",
        rates=(-0.05, -0.12, -0.15, -0.15),
        weight=0.17,
        s=0.11,
        why=("The national curve has oscillated all outbreak and no up-move has "
             "yet lasted more than ~2 weeks; over the last two weekly steps the "
             "net is still DOWN (453 vs 501, -9.6%) and the 4-week log-linear "
             "slope is -0.109/wk.  Response capacity is not collapsing: 26 "
             "active laboratories with >4700 samples/day stated capacity (WHO, "
             "20 Sep); national bed occupancy is comfortable (Ituri 37.2%, "
             "North Kivu 63.0%, Haut-Uele 53.6%, Tshopo 45.2% on 2 Oct); "
             "recoveries reached 2213 cumulative with 31 on 2 Oct alone; alert "
             "verification 99.9% and 100% of validated suspects investigated "
             "within 24 h on 1-2 Oct; Haut-Uele (24 -> 21 weekly) and Tshopo "
             "(INSP: 'a lull') are quiescent.  Parag & Donnelly 2022: a single "
             "week of rise off a trough is exactly the regime that generates "
             "false resurgence alarms."),
    ),
    Scenario(
        name="S2 growth decelerates to the high plateau",
        rates=(0.08, 0.03, 0.00, -0.02),
        weight=0.33,
        s=0.10,
        why=("The dominant mode of this series for two months has been a HIGH "
             "PLATEAU with oscillation, not a trend: the nine weekly windows "
             "ending 2026-08-07 ... 2026-10-02 run 535, 634, 615, 487, 577, "
             "591, 501, 375, 453 - a 9-week log-linear slope of only about "
             "-0.02/wk around a mean near 530.  Both the 375 and the 453 sit "
             "inside that envelope.  Chowell 2019/2022: an aggregate of "
             "asynchronous sub-epidemics with uneven control typically flattens "
             "out rather than resolving to a clean trend, and the current "
             "provincial picture is exactly that - Ituri and North Kivu rising, "
             "Haut-Uele and Tshopo flat-to-quiescent."),
    ),
    Scenario(
        name="S3 current growth persists",
        rates=(0.11, 0.11, 0.11, 0.11),
        weight=0.30,
        s=0.09,
        why=("The uptick is corroborated by effort-against-yield and is NOT a "
             "single-day spike.  The trailing-7-day mean of new confirmed cases "
             "rose on seven consecutive days off the 2026-09-25 trough (53.6, "
             "54.7, 56.9, 57.7, 58.6, 61.4, 64.7 per day).  National positivity "
             "rose 13.5% -> 17.1% on FEWER samples per day (396.0 -> 378.4), "
             "the one pattern that cannot be manufactured by testing expansion "
             "(Cuadros et al. 2021) and that, if anything, understates the rise. "
             "It is broad: Ituri positives +22.0% on flat sampling (1403 -> "
             "1395 samples), North Kivu positives +28.0% on sampling DOWN 11.1% "
             "(1170 -> 1040).  Together Ituri and North Kivu are 93.4% of the "
             "anchor week."),
    ),
    Scenario(
        name="S4 sustained re-acceleration",
        rates=(0.14, 0.20, 0.22, 0.22),
        weight=0.20,
        s=0.13,
        why=("The control indicators are deteriorating precisely where the "
             "curve is rising.  National contact follow-up fell to 73.1% on "
             "2 Oct (23 876 of 32 654) with NORTH KIVU at 60.2% (8793 of "
             "14 595) - almost two in five contacts unseen in the province with "
             "the fastest rise and a 59.1% case fatality (late detection).  On "
             "2 Oct only 23.3% of North Kivu's identified case households were "
             "decontaminated (7 of 30) and only 53.8% of Ituri's rings were "
             "opened (21 of 39, a strike at Bunia plus missing teams at "
             "Komanda, Mangala, Mandima).  WHO (20 Sep): timely isolation "
             "within 24 h collapsed 50.4% -> 35.0%; the CDC MMWR branching-"
             "process projections for this pathogen (R0 median 2.51) make the "
             "effective reproduction number scale with isolation coverage, so "
             "that slide is a direct mechanism for R>1.  Geographic expansion "
             "resumed on 2 Oct with Alimbongo (North Kivu) - the first new "
             "health zone since 18 Sep, taking the country to 64 of 167 - "
             "alongside live Kayna, Lubero, Mutwanga and Musienene down the "
             "Lubero axis; ~103 of North Kivu's 364 hospitalised patients "
             "(28%) are still managed outside standardised structures and "
             "INSP/Africa CDC repeat the call to raise NK reception capacity "
             "'rapidly'.  IPC and safe burial were suspended at Nizi for "
             "insecurity (28 Sep); corpses keep moving between zones; ~268 000 "
             "travellers/day cross the monitored points.  Roosa et al. 2020: "
             "models in exactly this setting failed to predict the Feb-2019 "
             "resurgence and under-shot badly."),
    ),
]

assert abs(sum(s.weight for s in SCENARIOS) - 1.0) < 1e-12

# ---- observation noise ------------------------------------------------------
# The anchor window is OBSERVED, so only the horizon window's noise is forecast
# uncertainty.  Deaths are noisier because 70.2% of confirmed deaths are
# community post-mortem-swab events and swab coverage is itself unstable
# (10-27 bodies unswabbed per day in Ituri at the turn of the month; a swab
# defeated by community resistance at Katwa).
SIGMA_OBS = {"cases": 0.10, "deaths": 0.13}

# ---- reporting-artifact shocks ---------------------------------------------
# Priced as Bernoulli events whose hazard accumulates over the window.  Their
# moments are added to EVERY scenario, so they act mostly by WIDENING the
# distribution - the honest effect of a mechanism that can push the reported
# curve either way.
@dataclass
class Shock:
    name: str
    hazard_per_week: float
    log_effect: float
    why: str


SHOCKS = [
    Shock("retrospective harmonisation dump", 0.05, +0.22,
          "Live and unretired: 2026-07-22 added +369 confirmed cases and +236 "
          "confirmed deaths in a single day onto a ~600-case week ('integration "
          "of the harmonised Ituri and North Kivu provincial databases').  Batch "
          "updating is still visible: INSP's Ituri table of 2 Oct still carries "
          "493 confirmed deaths unallocated by health zone, and Africa CDC's "
          "health-worker indicator stepped +26 in one reporting day (24 Sep) and "
          "+12 over two (1 Oct)."),
    Shock("pillar non-reporting / surveillance interruption", 0.08, -0.13,
          "Raised from 0.07 last round.  Africa CDC states it must carry values "
          "forward because national components are missing or irreconcilable "
          "(active health zones absent from reports N 136 and N 140; health-worker "
          "total absent from N 141; traveller components irreconcilable on 27 Sep). "
          "Sud Ubangi, Bas-Uele, Haut-Uele and South Kivu transmit no point-of-"
          "entry report; point-of-entry reporting completeness 93.9% on 2 Oct "
          "(North Kivu 81.0%).  Samples analysed fell to 323 on 2 Oct, the lowest "
          "since mid-September.  A strike cut Ituri ring opening to 53.8% on 2 Oct "
          "and IPC/safe-burial were suspended at Nizi for insecurity on 28 Sep."),
]


def shock_moments(h_eff: float) -> tuple[float, float]:
    """Mean and variance contributed by the independent Bernoulli shocks."""
    mean = 0.0
    var = 0.0
    for sh in SHOCKS:
        p = 1.0 - (1.0 - sh.hazard_per_week) ** h_eff      # accumulated hazard
        mean += p * sh.log_effect
        var += p * (1.0 - p) * sh.log_effect ** 2
    return mean, var


# ----------------------------------------------------------------------------
# 5.  THE CLASSIFIER
# ----------------------------------------------------------------------------
# Quantity classified:
#   Delta(h) = ln( new count in the 7 days ending horizon_date
#                  / new count in the 7 days ending anchor_date )
# i.e. the NET change at the endpoint versus now.  A path that rises then falls
# back, or falls then rises, nets out automatically, and nothing is forced to be
# monotone in h.
#
# With ref(h) = g0 * h_eff ("the current regime persists") and
#      band(h) = k * sqrt(h_eff) (random-walk scaling of the measured noise):
#
#   peak_decline    <=>  Delta <  min(ref, 0) - band
#   reacceleration  <=>  Delta >  max(ref, 0) + band
#   and the interval between lies between two hypotheses - "tracking ref" and
#   "levelled off at zero" - so it is split at the NEARER CENTRE, Delta = ref/2:
#       the side nearer ref  -> continued_trend
#       the side nearer 0    -> plateau
#
# This is exhaustive and mutually exclusive by construction, so the four sum to
# 1 identically.
#
# WHY IT HAD TO BE GENERALISED.  The 2026-09-29 round used
#   peak_decline <=> Delta < ref - band ;  reacceleration <=> Delta > band ;
#   continued_trend <=> ref - band <= Delta < ref/2 ; plateau <=> ref/2 <= Delta <= band
# which is the g0 < 0 case of the rule above.  g0 is now POSITIVE, and under the
# old rule "plateau" would have run from ref/2 (>0) up to +band, i.e. it would
# have described growth rather than levelling off, and "peak_decline" would have
# required a fall steeper than a RISING reference.  The min/max form keeps the
# epidemiological meaning of every label at either sign and reduces exactly to
# the prior rule when g0 < 0.
#
# WHAT EACH LABEL MEANS THIS ROUND (g0 > 0) - this is the biggest change from
# the prior round and the reader must not skip it:
#   continued_trend  the renewed growth simply continues at roughly its current
#                    pace.  The epidemic re-accelerating is the CURRENT state,
#                    so it is NOT the `reacceleration` event.
#   reacceleration   growth becomes markedly FASTER still than it is now.
#   plateau          the rise levels off; the horizon week ends near today's
#                    level, neither sustaining the climb nor turning down.
#   peak_decline     the curve peaks inside the window and ends clearly BELOW
#                    today's level - a genuine turn-down, which under a positive
#                    reference is a real and interpretable event (last round the
#                    same label could only mean "steepen a decline already in
#                    train").

SQRT2 = math.sqrt(2.0)


def Phi(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / SQRT2))


def integrated_rate(rates, h_eff: float) -> float:
    """Integral of the piecewise-constant weekly rate path out to h_eff weeks."""
    total, remaining = 0.0, h_eff
    extended = list(rates) + [rates[-1]]        # week 5 repeats week 4
    for r in extended:
        step = min(1.0, remaining)
        total += r * step
        remaining -= step
        if remaining <= 1e-12:
            break
    return total


def boundaries(g0: float, k: float, h_eff: float):
    ref = g0 * h_eff
    band = k * math.sqrt(h_eff)
    b_peak = min(ref, 0.0) - band
    b_reac = max(ref, 0.0) + band
    b_mid = ref / 2.0
    return ref, band, b_peak, b_mid, b_reac


def regime_probs(metric: str, h_eff: float, g0: float = None,
                 scenarios=None, k: float = None):
    """Mixture probabilities of the four regimes at one horizon."""
    g0 = G0[metric] if g0 is None else g0
    k = BAND_K[metric] if k is None else k
    scen = SCENARIOS if scenarios is None else scenarios

    ref, band, b_peak, b_mid, b_reac = boundaries(g0, k, h_eff)
    a_mean, a_var = shock_moments(h_eff)
    echo = DEATH_ECHO if metric == "deaths" else 0.0

    offset = DEATHS_RATE_OFFSET if metric == "deaths" else 0.0

    p = {"peak_decline": 0.0, "continued_trend": 0.0,
         "plateau": 0.0, "reacceleration": 0.0}
    detail = []
    for sc in scen:
        rates = tuple(r + offset for r in sc.rates)
        mu = integrated_rate(rates, h_eff) + a_mean + echo
        sd = math.sqrt(SIGMA_OBS[metric] ** 2 + (sc.s ** 2) * h_eff + a_var)
        F_peak = Phi((b_peak - mu) / sd)
        F_mid = Phi((b_mid - mu) / sd)
        F_reac = Phi((b_reac - mu) / sd)
        if g0 >= 0:
            # ... b_peak <= b_mid <= b_reac ; plateau is BELOW b_mid
            pk = F_peak
            pl = F_mid - F_peak
            ct = F_reac - F_mid
            re = 1.0 - F_reac
        else:
            # ... b_peak <= b_mid <= b_reac ; continued_trend is BELOW b_mid
            pk = F_peak
            ct = F_mid - F_peak
            pl = F_reac - F_mid
            re = 1.0 - F_reac
        p["peak_decline"] += sc.weight * pk
        p["continued_trend"] += sc.weight * ct
        p["plateau"] += sc.weight * pl
        p["reacceleration"] += sc.weight * re
        detail.append((sc.name, sc.weight, mu, sd, pk, ct, pl, re))
    return p, detail, (ref, band, b_peak, b_mid, b_reac)


# ---- rounding with an exact coherence repair -------------------------------
def round_coherent(p: dict) -> dict:
    """Round to 2 dp, then force both identities to hold EXACTLY.

    The residual is taken off the LARGEST of the three change regimes, and
    continued_trend is then set to 1 - (plateau + peak_decline + reacceleration).
    """
    r = {k: round(v, 2) for k, v in p.items()}
    change_keys = ("plateau", "peak_decline", "reacceleration")
    total = sum(r[k] for k in change_keys) + r["continued_trend"]
    resid = round(1.0 - total, 2)
    if abs(resid) >= 0.005:
        biggest = max(change_keys, key=lambda k: r[k])
        r[biggest] = round(r[biggest] + resid, 2)
    r["continued_trend"] = round(1.0 - sum(r[k] for k in change_keys), 2)
    r = {k: max(0.0, min(1.0, v)) for k, v in r.items()}
    r["any_substantial_change"] = round(sum(r[k] for k in change_keys), 2)
    return r


# ----------------------------------------------------------------------------
# 6.  RUN
# ----------------------------------------------------------------------------

def main(argv=None):
    out = []
    print("=" * 78)
    print("TURNING-POINT / REGIME-CHANGE MODEL - DRC, 2026 Bundibugyo outbreak")
    print("=" * 78)
    print(f"forecast_date     {FORECAST_DATE}  ({FORECAST_DATE.strftime('%A')})")
    print(f"information cutoff{INFO_CUTOFF} 00:00 UTC")
    print(f"anchor_date       {ANCHOR_DATE}  ({ANCHOR_DATE.strftime('%A')})")
    print(f"anchor cases      {ANCHOR['cases']} cumulative confirmed cases")
    print(f"anchor deaths     {ANCHOR['deaths']} cumulative confirmed deaths")
    print("horizons          " + ", ".join(
        f"{lab} {d} (+{n}d, h_eff={h:.4f})"
        for lab, d, n, h in zip(HORIZON_LABELS, HORIZON_DATES, DAYS_FROM_ANCHOR, H_EFF)))
    print()

    print("-" * 78)
    print("WEEKLY SERIES (trailing 7-day windows, from cumulative endpoints)")
    print("-" * 78)
    print(f"{'window ending':>14} {'cases':>7} {'WoW':>7} {'deaths':>7} {'WoW':>7} {'d/c':>6}")
    for i, e in enumerate(WEEK_ENDS):
        c, k = WEEKLY["cases"][i], WEEKLY["deaths"][i]
        wc = f"{WEEKLY['cases'][i]/WEEKLY['cases'][i-1]:.3f}" if i else "   -  "
        wk = f"{WEEKLY['deaths'][i]/WEEKLY['deaths'][i-1]:.3f}" if i else "   -  "
        print(f"{str(e):>14} {c:>7} {wc:>7} {k:>7} {wk:>7} {k/c:>6.3f}")
    print(f"\nanchor window = 7 days ending {ANCHOR_DATE}: "
          f"{ANCHOR_WEEK['cases']} cases, {ANCHOR_WEEK['deaths']} deaths")
    print("NOTE: the window ending 2026-07-24 (808 cases / 461 deaths) contains the")
    print("      2026-07-22 retrospective-harmonisation dump; it and the following")
    print("      window are excluded from the band estimate.")
    print()

    print("-" * 78)
    print("GROWTH READ")
    print("-" * 78)
    for m in METRICS:
        g = READ[m]
        w = WEEKLY[m]
        print(f"[{m}] anchor window {w[-1]}, previous {w[-2]}, two back {w[-3]}")
        print(f"   last week-over-week log ratio  ln({w[-1]}/{w[-2]}) = {g.wow_log:+.6f} /wk"
              f"   (ratio {w[-1]/w[-2]:.4f})")
        print(f"   3-week log-linear weekly slope            = {g.slope3:+.6f} /wk")
        print(f"   4-week log-linear weekly slope            = {g.slope4:+.6f} /wk")
        print(f"   5-week log-linear weekly slope            = {g.slope5:+.6f} /wk")
        print(f"   9-week log-linear weekly slope            = {g.slope9:+.6f} /wk "
              f"  <- the 'high plateau' read")
        print(f"   7-day  daily growth rate r = {g.r7:+.6f}/day  -> R proxy {g.R7:.3f}"
              f"   doubling {math.log(2)/g.r7:.1f} d" if g.r7 > 0 else
              f"   7-day  daily growth rate r = {g.r7:+.6f}/day  -> R proxy {g.R7:.3f}")
        print(f"   14-day daily growth rate r = {g.r14:+.6f}/day -> R proxy {g.R14:.3f}")
        print()
    print(f"generation interval for the R proxy only: Gamma(mean {GI_MEAN}, sd {GI_SD})"
          f" -> shape {GI_SHAPE:.4f}, rate {GI_RATE:.4f}")
    print(f"g0(cases)      = {SHRINK_WOW:.2f}*({READ['cases'].wow_log:+.6f})"
          f" + {1-SHRINK_WOW:.2f}*({READ['cases'].slope4:+.6f}) = {g0_cases:+.6f}/wk"
          f"   (weekly ratio {math.exp(g0_cases):.4f})")
    print(f"g0(deaths,own) = {SHRINK_WOW:.2f}*({READ['deaths'].wow_log:+.6f})"
          f" + {1-SHRINK_WOW:.2f}*({READ['deaths'].slope4:+.6f}) = {g0_deaths_own:+.6f}/wk")
    print(f"g0(deaths)     = 0.50*({g0_deaths_own:+.6f}) + 0.50*({g0_cases:+.6f})"
          f" = {g0_deaths:+.6f}/wk   (weekly ratio {math.exp(g0_deaths):.4f})")
    dc = [WEEKLY['deaths'][i] / WEEKLY['cases'][i] for i in range(-5, 0)]
    print(f"weekly deaths/cases ratio, last 5 windows: "
          + ", ".join(f"{x:.3f}" for x in dc))
    mu_l = sum(math.log(x) for x in dc) / len(dc)
    sd_l = math.sqrt(sum((math.log(x) - mu_l) ** 2 for x in dc) / (len(dc) - 1))
    print(f"   sd of its log = {sd_l:.4f}  -> the two metrics are mechanically coupled")
    print(f"deaths lag echo = {DEATH_LAG_SHARE:.3f} * ({READ['cases'].wow_log:+.6f} "
          f"- {READ['deaths'].wow_log:+.6f}) = {DEATH_ECHO:+.6f}")
    print(f"deaths scenario rate offset = g0(deaths) - g0(cases) = "
          f"{DEATHS_RATE_OFFSET:+.6f}/wk (added to every deaths scenario rate)")
    print()

    print("-" * 78)
    print("DECISION BAND (measured on the 6 clean weeks before the anchor week)")
    print("-" * 78)
    for m in METRICS:
        rs = BAND_RATIOS[m]
        n = len(rs)
        mu = sum(rs) / n
        sd = math.sqrt(sum((x - mu) ** 2 for x in rs) / (n - 1))
        print(f"[{m}] ratios " + ", ".join(f"{x:+.5f}" for x in rs))
        print(f"      sd = {sd:.6f}  + margin {BAND_MARGIN} -> k = {BAND_K[m]:.2f}")
    print()

    print("-" * 78)
    print("SCENARIOS")
    print("-" * 78)
    for sc in SCENARIOS:
        print(f"{sc.name:<42} w={sc.weight:.2f}  s={sc.s:.2f}  "
              f"rates={tuple(f'{r:+.2f}' for r in sc.rates)}")
    print(f"S1+S2 (growth does not persist) = "
          f"{SCENARIOS[0].weight + SCENARIOS[1].weight:.2f}   "
          f"S3+S4 (persists or strengthens) = "
          f"{SCENARIOS[2].weight + SCENARIOS[3].weight:.2f}")
    print()
    print("artifact shocks:")
    for h, lab in zip(H_EFF, HORIZON_LABELS):
        am, av = shock_moments(h)
        print(f"   {lab}: accumulated mean {am:+.5f}, variance {av:.5f} "
              f"(sd contribution {math.sqrt(av):.4f})")
    print()

    print("-" * 78)
    print("BOUNDARIES AND PROBABILITIES")
    print("-" * 78)
    for m in METRICS:
        print(f"\n### {m.upper()}   anchor window = {ANCHOR_WEEK[m]}   "
              f"g0 = {G0[m]:+.6f}/wk   k = {BAND_K[m]:.2f}")
        hdr = (f"{'h':>3} {'ref':>9} {'band':>7} {'b_peak':>9} {'b_mid':>9} "
               f"{'b_reac':>9} | counts: peak< | plateau | trend | >reac")
        print(hdr)
        for lab, hd, h in zip(HORIZON_LABELS, HORIZON_DATES, H_EFF):
            ref, band, bp, bm, br = boundaries(G0[m], BAND_K[m], h)
            base = ANCHOR_WEEK[m]
            if G0[m] >= 0:
                lo, mid, hi = base * math.exp(bp), base * math.exp(bm), base * math.exp(br)
                cnt = f" <{lo:.0f} | {lo:.0f}-{mid:.0f} | {mid:.0f}-{hi:.0f} | >{hi:.0f}"
            else:
                lo, mid, hi = base * math.exp(bp), base * math.exp(bm), base * math.exp(br)
                cnt = f" <{lo:.0f} | {mid:.0f}-{hi:.0f} | {lo:.0f}-{mid:.0f} | >{hi:.0f}"
            print(f"{lab:>3} {ref:>9.4f} {band:>7.4f} {bp:>9.4f} {bm:>9.4f} {br:>9.4f} |{cnt}")

        print()
        for lab, hd, h, nd in zip(HORIZON_LABELS, HORIZON_DATES, H_EFF, DAYS_FROM_ANCHOR):
            p, detail, _ = regime_probs(m, h)
            print(f"  {lab} {hd} (+{nd}d)  per-scenario mu / sd / (peak, trend, plateau, reac):")
            for name, w, mu, sd, pk, ct, pl, re in detail:
                print(f"      w={w:.2f} {name[:38]:<38} mu={mu:+.4f} sd={sd:.4f} "
                      f"({pk:.4f}, {ct:.4f}, {pl:.4f}, {re:.4f})")
            r = round_coherent(p)
            print(f"      raw     : trend {p['continued_trend']:.4f}  plateau {p['plateau']:.4f}"
                  f"  peak {p['peak_decline']:.4f}  reac {p['reacceleration']:.4f}")
            print(f"      ROUNDED : trend {r['continued_trend']:.2f}  change "
                  f"{r['any_substantial_change']:.2f}  (plateau {r['plateau']:.2f}, "
                  f"peak {r['peak_decline']:.2f}, reac {r['reacceleration']:.2f})")
            for ev in EVENTS:
                out.append(dict(
                    forecast_date=FORECAST_DATE.isoformat(),
                    anchor_date=ANCHOR_DATE.isoformat(),
                    days_from_anchor=nd,
                    country=COUNTRY,
                    metric=m,
                    event=ev,
                    horizon=lab,
                    horizon_date=hd.isoformat(),
                    probability=f"{r[ev]:.2f}",
                ))
            print()

    # ---- sensitivity --------------------------------------------------------
    print("-" * 78)
    print("SENSITIVITY 1 - reference slope g0 (cases), whole defensible range")
    print("-" * 78)
    g = READ["cases"]
    variants = [
        (g.slope9, "9-week slope ('this is a plateau')"),
        (g.slope4, "4-week log-linear slope"),
        (g.slope3, "3-week log-linear slope"),
        (g0_cases, "USED: 0.75*WoW + 0.25*4wk"),
        (g.wow_log, "last week-over-week ratio only"),
    ]
    print(f"{'g0/wk':>9}  {'source':<36} {'trend +1..+4':<24} "
          f"{'plateau':<24} {'peak':<24} {'reac'}")
    for gv, lab in variants:
        rows = [round_coherent(regime_probs("cases", h, g0=gv)[0]) for h in H_EFF]
        f = lambda key: " ".join(f"{r[key]:.2f}" for r in rows)
        print(f"{gv:>+9.4f}  {lab:<36} {f('continued_trend'):<24} "
              f"{f('plateau'):<24} {f('peak_decline'):<24} {f('reacceleration')}")
    print()

    print("-" * 78)
    print("SENSITIVITY 2 - scenario weights (cases)")
    print("-" * 78)
    weight_sets = [
        ((0.30, 0.35, 0.22, 0.13), "'the uptick is noise' (prior-round tilt)"),
        ((0.22, 0.34, 0.26, 0.18), "uptick less credible"),
        ((0.17, 0.33, 0.30, 0.20), "USED"),
        ((0.12, 0.28, 0.34, 0.26), "uptick more credible"),
        ((0.08, 0.22, 0.36, 0.34), "resurgence tilt"),
    ]
    print(f"{'weights':<28} {'trend +1..+4':<24} {'plateau':<24} "
          f"{'peak':<24} {'reac'}")
    for ws, lab in weight_sets:
        scen = [Scenario(s.name, s.rates, w, s.s, "") for s, w in zip(SCENARIOS, ws)]
        rows = [round_coherent(regime_probs("cases", h, scenarios=scen)[0]) for h in H_EFF]
        f = lambda key: " ".join(f"{r[key]:.2f}" for r in rows)
        print(f"{str(ws)+' '+lab[:0]:<28} {f('continued_trend'):<24} "
              f"{f('plateau'):<24} {f('peak_decline'):<24} {f('reacceleration')}   {lab}")
    print()

    print("-" * 78)
    print("SENSITIVITY 3 - band width k (cases)")
    print("-" * 78)
    for kv in (0.15, 0.17, 0.19, 0.21, 0.23):
        rows = [round_coherent(regime_probs("cases", h, k=kv)[0]) for h in H_EFF]
        f = lambda key: " ".join(f"{r[key]:.2f}" for r in rows)
        print(f"k={kv:.2f}  trend {f('continued_trend')}   plateau {f('plateau')}"
              f"   peak {f('peak_decline')}   reac {f('reacceleration')}")
    print()

    # ---- verification of the previous round ---------------------------------
    print("-" * 78)
    print("VERIFICATION OF THE 2026-09-29 ROUND (+1 horizon 2026-10-04)")
    print("-" * 78)
    # prior round: anchor 2026-09-26, Sunday-Saturday anchor week 395 cases /
    # 202 deaths, g0 -0.165981 (cases) / -0.135447 (deaths), k 0.17 / 0.20,
    # h_eff 8/7 = 1.142857.  Its +1 window was the week 2026-09-28..2026-10-04.
    prior = {
        "cases":  dict(anchor_week=395, g0=-0.165981, k=0.17,
                       trend=0.54, plateau=0.32, peak=0.11, reac=0.03),
        "deaths": dict(anchor_week=202, g0=-0.135447, k=0.20,
                       trend=0.54, plateau=0.26, peak=0.18, reac=0.02),
    }
    h_prior = 8 / 7.0
    # observed part of the prior +1 window: 2026-09-28 .. 2026-10-02 (5 of 7 days)
    obs_start, obs_end = dt.date(2026, 9, 28), dt.date(2026, 10, 2)
    for m in METRICS:
        c = CUM[m]
        obs5 = c[obs_end] - c[obs_start - dt.timedelta(days=1)]
        # same five weekdays one week earlier, for a like-for-like comparison
        prev5 = (c[obs_end - dt.timedelta(days=7)]
                 - c[obs_start - dt.timedelta(days=8)])
        # completion factor: share of a Mon..Sun week falling in Mon..Fri,
        # measured on the three complete weeks before the prior anchor
        shares = []
        for end in (dt.date(2026, 9, 27), dt.date(2026, 9, 20), dt.date(2026, 9, 13)):
            full = c[end] - c[end - dt.timedelta(days=7)]
            five = c[end - dt.timedelta(days=2)] - c[end - dt.timedelta(days=7)]
            shares.append(five / full)
        share = sum(shares) / len(shares)
        proj = obs5 / share
        pr = prior[m]
        ref = pr["g0"] * h_prior
        band = pr["k"] * math.sqrt(h_prior)
        for label, value in (("observed 5/7 scaled", proj),):
            delta = math.log(value / pr["anchor_week"])
            b_peak = min(ref, 0.0) - band
            b_mid = ref / 2.0
            b_reac = max(ref, 0.0) + band
            if delta < b_peak:
                cls = "peak_decline"
            elif delta < b_mid:
                cls = "continued_trend" if pr["g0"] < 0 else "plateau"
            elif delta <= b_reac:
                cls = "plateau" if pr["g0"] < 0 else "continued_trend"
            else:
                cls = "reacceleration"
            print(f"[{m}] prior anchor week {pr['anchor_week']}; "
                  f"observed {obs_start}..{obs_end} = {obs5} "
                  f"(same 5 weekdays a week earlier = {prev5}, ratio {obs5/prev5:.3f})")
            print(f"      Mon-Fri share of a full week (3 prior weeks) = {share:.4f}"
                  f"  -> projected +1 window = {proj:.0f}")
            print(f"      Delta = ln({proj:.0f}/{pr['anchor_week']}) = {delta:+.4f};"
                  f" ref {ref:+.4f}, band {band:.4f}")
            print(f"      -> classified {cls.upper()};  the prior round assigned it "
                  f"{pr[{'peak_decline':'peak','continued_trend':'trend','plateau':'plateau','reacceleration':'reac'}[cls]]:.2f}"
                  f" (its modal call was continued_trend at {pr['trend']:.2f})")
        print()

    # ---- write --------------------------------------------------------------
    assert len(out) == 40, f"expected 40 rows, got {len(out)}"
    by = {}
    for r in out:
        by.setdefault((r["metric"], r["horizon"]), {})[r["event"]] = float(r["probability"])
    for key, ev in by.items():
        assert abs(ev["continued_trend"] + ev["any_substantial_change"] - 1.0) < 0.011, key
        assert abs(ev["any_substantial_change"]
                   - (ev["plateau"] + ev["peak_decline"] + ev["reacceleration"])) < 0.011, key
        for k2, v in ev.items():
            assert 0.0 <= v <= 1.0, (key, k2, v)
    assert len(by) == 8

    os.makedirs(OUT_DIR, exist_ok=True)
    path = OUT_CSV
    n = 1
    while os.path.exists(path):
        n += 1
        path = os.path.join(OUT_DIR, f"{FORECAST_DATE.isoformat()}_full_v{n}.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "forecast_date", "anchor_date", "days_from_anchor", "country",
            "metric", "event", "horizon", "horizon_date", "probability"])
        w.writeheader()
        w.writerows(out)
    print("-" * 78)
    print(f"WROTE {path}  ({len(out)} rows)  - all self-checks passed")
    print("-" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
