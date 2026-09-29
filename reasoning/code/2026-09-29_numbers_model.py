#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast for the 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.

forecast_date        2026-09-29 (pipeline runtime contract)
information cutoff   2026-09-29 00:00 UTC
target               REPORTED, laboratory-CONFIRMED cumulative cases and deaths
                     (national_cumulative_confirmed_cases / _deaths) and the
                     increments between horizons, as they appear in INSP reporting.
horizons             +1 2026-10-04, +2 2026-10-11, +3 2026-10-18, +4 2026-10-25
                     (the first four Sundays strictly after forecast_date)

This script is the single producer of every number in
forecasts/numbers/2026-09-29_full.csv.  No forecast value is typed in by hand:
each one falls out of the Monte-Carlo below.  Every judgement call is a NAMED
parameter in section P with the evidence it rests on in its comment.

Run:  python3 reasoning/code/2026-09-29_numbers_model.py
It prints the full derivation and exits non-zero if any self-check fails.

Pure standard library (no numpy in this environment).

--------------------------------------------------------------------------
SOURCES
--------------------------------------------------------------------------
IN-REPO (the only source of current-outbreak figures):
  data/processed/DRC_numerical_data_daily.csv
      DRC national daily cumulative confirmed cases / deaths, 2026-05-14 ..
      2026-09-26.  This is the reference series for every count.
  data/processed/DRC_numerical_data_daily_metadata.json
      provenance of the scrape (INSP sitrep GitHub mirror INRB-UMIE/BDBV2026-Data).
  data/spread-summaries/spread_summary.json
      INSP SitRep N-129 .. N-135 verbatim national and provincial daily figures
      (used for the provincial decomposition and the daily lab lines), and the
      national reconciliation quoted in section D.
  data/npi-summaries/npi_summary.json
      INSP daily national samples analysed / positives; national and provincial
      contact-follow-up rates (used for interval width, not for the central path).
  data/context-summaries/context_summary.json
      security incidents, stockouts, refusals, facility failures (interval width).
  data/pharma-summaries/pharma_summary.json
      vaccine / therapeutic status (used to rule an intervention turning point
      IN or OUT inside the window).
  forecasts/numbers/2026-07-28_full.csv .. 2026-09-22_full.csv
      retrospective scoring of this deliverable's own prior runs.
  reasoning/2026-09-22_numbers-forecast-full.md
      prior forecast, used as a prior and for the provincial cumulatives at
      2026-09-19 (re-validated here by exact closure against the national total).

WEB (method and high-level parameters only; no current-outbreak count):
  Nash RK et al., "Ebola virus disease mathematical models and epidemiological
      parameters: a systematic review", Lancet Infect Dis 2024;24(12):e762-e773.
      https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
      Pooled symptom-onset-to-death 9.3 d (8.5-10.1) ~ one reporting week ->
      warrant for the one-week lag blend in the deaths model.
  Funk S et al., "Assessing the performance of real-time epidemic forecasts:
      ... Ebola in Western Area, Sierra Leone, 2014-15", PLOS Comput Biol
      2019;15(2):e1006785.
      https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785
      "Calibration ... was good for a maximum of one or two weeks, but
      deteriorated rapidly at longer forecasting horizons" -> warrant for the
      per-step random-walk widening and for damping the trend.
  Gardner ES Jr & McKenzie E, "Forecasting Trends in Time Series",
      Management Science 1985;31(10):1237-1246.
      https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237
      Damped-trend exponential smoothing; PHI below is a judgement inside the
      conventional range, not a quoted value.
  MacNeil A et al., "Proportion of Deaths and Clinical Features in Bundibugyo
      Ebola Virus Infection, Uganda", Emerg Infect Dis 2010;16(12):1969-1972.
      https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article  (40% of confirmed)
  Kratz T et al., "Ebola Virus Disease Outbreak in Isiro, DRC, 2012",
      PLOS ONE 2015;10(6):e0129333.
      https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/  (CFR 54.8%)
      -> historical BDBV confirmed-case CFR band [40.0%, 54.8%] used as a guard rail.
All five re-checked against the prior run's citations on 2026-09-29; none supplies
a current-outbreak count.
"""

import csv
import math
import os
import random
import sys
from datetime import date, timedelta

# --------------------------------------------------------------------------
# 0. Paths and frame
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
FCDIR = os.path.join(ROOT, "forecasts", "numbers")
OUT_CSV = os.path.join(FCDIR, "2026-09-29_full.csv")

FORECAST_DATE = date(2026, 9, 29)          # runtime contract (a Tuesday)
HORIZON_DATES = [date(2026, 10, 4), date(2026, 10, 11),
                 date(2026, 10, 18), date(2026, 10, 25)]
SEED = 20260929
NDRAW = 200_000

failures = []


def check(cond, msg):
    """Record a self-check.  The script exits non-zero if any fails."""
    if not cond:
        failures.append(msg)
    return cond


def say(*a):
    print(*a)


# --------------------------------------------------------------------------
# P. NAMED PARAMETERS -- every judgement call in this forecast, with its warrant
# --------------------------------------------------------------------------

# --- central path -----------------------------------------------------------
LEVEL_BLEND_PREV = 0.12
#   Geometric weight put on the PREVIOUS week's new-case total when setting the
#   level the forecast starts from.  Judgement.  Down from 0.20 last run because
#   the decline is now TWO consecutive weeks (596 -> 472 -> 395) and is
#   corroborated by testing (throughput up, positivity down, section E), so the
#   anchor week is far less likely to be a one-week accident.  Kept non-zero
#   because the anchor week ENDED on its highest day (78 cases on 2026-09-26,
#   national positivity back to 18.5%, INSP: "a marked rise ... concentrated in
#   Mandima health zone", Mandima 9 -> 25, +177.8%).

BOTTOM_UP_WEIGHT = 0.60
#   Geometric weight on the provincial (bottom-up) growth read versus the
#   national (top-down) fits.  Judgement.  Up from 0.55 last run because the
#   provincial decomposition now closes EXACTLY against the national total at
#   both ends of the anchor week (section D) and rests on two independently
#   published provincial cumulatives (Ituri 6 155, Bas-Uele 10), not on carried
#   values alone.

PROV_DAMP = 0.50
#   Single damping factor applied to every province's blended realised weekly
#   log-step to get its adopted forward rate.  Gardner & McKenzie 1985: trends
#   with a low probability of persistence should be damped.  One global factor
#   rather than per-province judgements, so the bottom-up path cannot be tuned
#   province by province.

PROV_STEP1_WEIGHT = 0.50
#   Weight on the most recent single weekly log-step versus the two-week average
#   step when forming each province's realised rate.  Judgement: equal weight.

OTHER_FLOOR = 0.0
#   Floor on the adopted weekly log-growth of the "Other provinces" component
#   (Tshopo, Bas-Uele, South Kivu, Sud Ubangi).  Its realised step is a decline
#   on counts of 8-13/week, which is noise, and this component is the
#   geographic-expansion channel: 7 provinces and 63/167 health zones affected,
#   Dungu (Haut-Uele, bordering South Sudan) newly affected 2026-09-18,
#   Sud Ubangi's 2nd case 2026-09-22, Bas-Uele 7 -> 10 cases in the anchor week.
#   A projected decline there is not defensible, so it is floored at flat.

PHI = 0.85
#   Damped-trend parameter (Gardner & McKenzie 1985).  Judgement inside the
#   conventional 0.80-0.98 range; 0.85 as in the previous eight runs of this
#   deliverable, for comparability.

# --- deaths -----------------------------------------------------------------
PSI_LAG_W = 0.65
#   Weight on the CURRENT week's case rate in the lag blend that drives deaths;
#   1 - PSI_LAG_W = 0.35 on the previous week.  Warrant: Nash et al. 2024 pooled
#   symptom-onset-to-death 9.3 d (8.5-10.1), i.e. a little over one reporting
#   week, so deaths in a week are driven mostly by that week's and partly by the
#   previous week's incidence.
PSI0 = 0.470
#   Adopted incident death-to-case ratio under that same lag blend.  Asserted
#   below to lie between the 2-week pooled (0.4545) and 4-week pooled (0.4778)
#   realised values.  Up from 0.455 last run because the anchor week realised
#   0.4787.
PSI_DRIFT = 0.000
#   Per-step drift in psi.  Zero: the two composition arguments now point in
#   opposite directions.  Ituri (cumulative CFR 46.0%) has risen to 61% of
#   weekly confirmations, which argues psi DOWN; but Ituri's own community-death
#   share rose sharply in the anchor week (27 of its 57 cases on 2026-09-26 were
#   post-mortem community confirmations), which argues psi UP.

# --- uncertainty budget -----------------------------------------------------
SD_LEVEL1 = 0.125
#   Log sd of the level at step 1.  Down from 0.135 last run: the trailing
#   7/10/14-day weekly-equivalents (395 / 414 / 434) now agree on direction, and
#   the provincial decomposition closes exactly.  Still large, because national
#   contact follow-up fell through the anchor week (84.5% -> 74.7%) and the last
#   day of the week was its highest.
SD_RW = 0.145
#   Per-step log random-walk sd.  Funk et al. 2019: EVD forecast calibration
#   "deteriorated rapidly at longer forecasting horizons".  Unchanged.
SD_OFFSET = 0.085
#   Sd of a PERSISTENT growth offset applied to every step (whether the turn
#   continues at the adopted rate).  Held at last run's value.  The DIRECTION of
#   the trend is now well supported (two consecutive weeks, plus the testing
#   denominators), but its MAGNITUDE is not: the adopted -8.7%/week is a heavily
#   damped read of realised steps of -21% and -16%.  At this sd a continuation
#   of the realised rate to +4 sits near the 15th-20th percentile rather than in
#   the extreme tail, which is where a scenario with this much support belongs.
P_CONTROL = 0.28
G_CONTROL = -0.080
#   Control regime (from step +2): the decline deepens.  Warrant: national
#   weekly test positivity fell from ~18% to ~13.9% while daily throughput rose;
#   North Kivu has now fallen for two consecutive weeks (269 -> 133 -> 121);
#   every top-down fit is negative for the second run running; and the
#   retrospective scoring in section H shows this deliverable has over-predicted
#   at +1 more often than it has under-predicted, the two most recent scorable
#   runs by about 1.3 half-widths.
P_EXPANSION = 0.22
G_EXPANSION = +0.085
#   Expansion regime (from step +2): the reported decline stalls or reverses.
#   Warrant, all in-repo and all dated inside the anchor week: Ituri's daily
#   count jumped to 57 on 2026-09-26 with INSP flagging "a marked rise ...
#   concentrated in Mandima" (9 -> 25, +177.8%) and national positivity back to
#   18.5%; national contact follow-up fell 84.5% -> 74.7% (Ituri 85.5% -> 73.2%);
#   a response worker was shot dead at the Vulemba control point (Kalunguta,
#   North Kivu) on 2026-09-26; six suspected cases left the Mambasa ETC after a
#   hospital fire; ERVEBO stock stands at zero doses in Bas-Uele; a rumour
#   attributing child deaths to the vaccine circulates in North Kivu; the Wamba
#   referral hospital and ETC have no water source.  Below P_CONTROL: the net
#   tilt is to control, but the expansion weight stays large because the anchor
#   week ENDED on a flare, not on a trough.
NB_SIZE_CASES = 100.0
NB_SIZE_DEATHS = 80.0
#   Negative-binomial dispersion ("size") for weekly observation noise on cases
#   and deaths.  Fitted daily quasi-Poisson dispersion on this series runs
#   1.7-2.6, which understates weekly noise once reporting-day effects are
#   aggregated; these values give weekly CVs of 10.0% and 11.2%.
P_BACKLOG = 0.11
BACKLOG_MEDIAN = 110.0
BACKLOG_SIGMA = 0.55
BACKLOG_DEATH_FRAC = 0.60
#   A backlog dump carries deaths as well as cases, and skews fatal: the one
#   documented dump (2026-07-22) added +369 cases and +236 deaths to the CSV,
#   a ratio of 0.64, well above the incident psi' of ~0.47, because
#   retrospective case-finding is dominated by post-mortem community
#   confirmations.  Set at 0.60, slightly below the single observation, so the
#   upper tail is not fitted to n = 1.  Without this the model's upper tail
#   would imply an implausibly low CFR on exactly the paths where a dump lands.
#   Per-week probability and lognormal size of a retrospective backlog dump into
#   confirmed cases.  Base rate: one documented dump (the 2026-07-22 DHIS2
#   harmonisation of the Ituri and North Kivu provincial databases, +369 cases
#   in the CSV that day) in ~14 weeks of reporting = 0.071.  Raised to 0.11
#   because Ituri's sample throughput, though recovered from 187/day to ~240/day,
#   is still below its early-September ~306/day, so some lab backlog may remain.
PSI_SPREAD = 0.080
PSI_WALK = 0.045
#   Sd of the initial psi draw and of its per-step random walk.  Realised
#   lag-blended psi over the last five weeks spans 0.4346-0.5304.
CFR_LO, CFR_HI = 0.43, 0.57
#   Operating guard rail on the implied cumulative reported CFR, applied
#   path-wise.  Wider than the historical BDBV band because the reported CFR of
#   this outbreak has sat at 48% for months.
BDBV_CFR_LO, BDBV_CFR_HI = 0.400, 0.548
#   Historical BDBV confirmed-case CFR band (MacNeil 2010 / Kratz 2015), used as
#   a sanity assertion on the reported cumulative CFR at every horizon.

# --- interval calibration ---------------------------------------------------
CAL50_CAP = 1.20
#   Cap on the inner-band width correction derived from the retrospective
#   scoring in section H, so a small sample cannot blow the bands out.
CAL_HALF = 0.5
#   Only HALF of the coverage-implied correction is applied (shrinkage: the
#   scored sample is ~50 pairs, so the empirical coverage carries roughly one
#   standard error of slack).


# --------------------------------------------------------------------------
# A. Load the reference series
# --------------------------------------------------------------------------
def load_series(path):
    cases, deaths = {}, {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["nom"] != "DRC":
                continue
            d = date.fromisoformat(row["date"])
            c = row["national_cumulative_confirmed_cases"].strip()
            k = row["national_cumulative_confirmed_deaths"].strip()
            if c:
                cases[d] = int(c)
            if k:
                deaths[d] = int(k)
    return cases, deaths


CASES, DEATHS = load_series(SERIES)

say("=" * 78)
say("DRC BDBV 2026 -- numbers forecast, forecast_date 2026-09-29")
say("=" * 78)
say("\n--- A. Reference series ---")
say("  file            : data/processed/DRC_numerical_data_daily.csv")
say("  cases   : %d rows, %s .. %s" % (len(CASES), min(CASES), max(CASES)))
say("  deaths  : %d rows, %s .. %s" % (len(DEATHS), min(DEATHS), max(DEATHS)))

# --------------------------------------------------------------------------
# B. Anchor
#    anchor_date = latest date <= cutoff with EITHER cumulative reported.
#    The information cutoff is 2026-09-29 00:00 UTC and the series ends
#    2026-09-26, which is also the latest INSP reporting day represented in the
#    qualitative summaries (SitRep N-135, published 2026-09-27).  There is no
#    later sitrep in the repository, so -- unlike the 2026-09-22 run, which
#    could advance its anchor one day past the CSV using a quoted sitrep -- the
#    anchor here is exactly the last CSV row.
# --------------------------------------------------------------------------
ANCHOR_DATE = max(d for d in set(CASES) | set(DEATHS) if d <= FORECAST_DATE)
ANCHOR_CASES = CASES[ANCHOR_DATE]
ANCHOR_DEATHS = DEATHS[ANCHOR_DATE]

check(ANCHOR_DATE == date(2026, 9, 26), "anchor_date is 2026-09-26")
check((ANCHOR_CASES, ANCHOR_DEATHS) == (8067, 3901), "anchor values 8067 / 3901")
check(ANCHOR_DATE.weekday() == 5, "anchor is a Saturday (day-of-week neutral weeks)")

say("\n--- B. Anchor ---")
say("  anchor_date  : %s (%s)" % (ANCHOR_DATE, ANCHOR_DATE.strftime("%A")))
say("  cases        : %d" % ANCHOR_CASES)
say("  deaths       : %d" % ANCHOR_DEATHS)
say("  reported CFR : %.2f%%" % (100.0 * ANCHOR_DEATHS / ANCHOR_CASES))

DFA = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]
check(DFA == [8, 15, 22, 29], "days_from_anchor = 8,15,22,29")
SPANS = [DFA[0]] + [DFA[i] - DFA[i - 1] for i in range(1, 4)]
check(SPANS == [8, 7, 7, 7], "+1 spans 8 days (bridging), +2..+4 span 7")
check(all(h.weekday() == 6 for h in HORIZON_DATES), "horizons are Sundays")
check(all(h > FORECAST_DATE for h in HORIZON_DATES), "horizons strictly after forecast_date")

say("\n--- C. Frame ---")
for i, h in enumerate(HORIZON_DATES):
    say("  +%d  %s  days_from_anchor=%2d  span=%d d" % (i + 1, h, DFA[i], SPANS[i]))
say("  The +1 window 2026-09-27..2026-10-04 is a BRIDGING interval of 8 days")
say("  and contains two Sundays; +2..+4 are ordinary 7-day weeks.")


# --------------------------------------------------------------------------
# D. Weekly (Saturday-ending) series, and the provincial decomposition
# --------------------------------------------------------------------------
def week_ends(n, last):
    return [last - timedelta(days=7 * i) for i in range(n - 1, -1, -1)]


WKS = week_ends(9, ANCHOR_DATE)          # 2026-08-01 .. 2026-09-26
W_CASES, W_DEATHS = [], []
for w in WKS:
    p = w - timedelta(days=7)
    W_CASES.append(CASES[w] - CASES[p])
    W_DEATHS.append(DEATHS[w] - DEATHS[p])

say("\n--- D. Saturday-ending weekly series (day-of-week neutral) ---")
say("  %-12s %7s %7s %7s %8s" % ("week ending", "cases", "deaths", "psi", "ratio"))
for i, w in enumerate(WKS):
    r = "" if i == 0 else "%.3f" % (W_CASES[i] / W_CASES[i - 1])
    say("  %-12s %7d %7d %7.3f %8s"
        % (w, W_CASES[i], W_DEATHS[i], W_DEATHS[i] / W_CASES[i], r))

check(W_CASES[-1] == 395, "anchor-week new confirmed cases = 395")
check(W_DEATHS[-1] == 202, "anchor-week new confirmed deaths = 202")
check(W_CASES[-2] == 472 and W_CASES[-3] == 596, "previous two weeks 472 and 596")

# Trailing weekly-equivalents (level diagnostics)
say("\n  trailing weekly-equivalent new cases:")
for n in (7, 10, 14, 21, 28):
    tot = CASES[ANCHOR_DATE] - CASES[ANCHOR_DATE - timedelta(days=n)]
    say("    %2d d: %5.1f/day -> %5.1f per week" % (n, tot / n, 7.0 * tot / n))

# -- Provincial decomposition -----------------------------------------------
# Weekly new confirmed cases by province.  All figures traced to in-repo files.
#
# w/e 2026-09-12 and w/e 2026-09-19: INSP provincial cumulatives quoted in
#   data/spread-summaries/spread_summary.json (SitRep N-121, N-128) and carried
#   in reasoning/2026-09-22_numbers-forecast-full.md section 3.4.
# w/e 2026-09-26: summed from the INSP daily provincial splits quoted verbatim
#   in data/spread-summaries/spread_summary.json for reporting days 20-26 Sep:
#     20 Sep: Ituri 34, North Kivu 23, Haut-Uele 4                       = 61
#     21 Sep: Ituri 19, North Kivu 13, Haut-Uele 5, Tshopo 3             = 40
#     22 Sep: Ituri 35, North Kivu 11, Sud Ubangi 1                      = 47
#     23 Sep: Ituri 31, North Kivu 31, Haut-Uele 6, Bas-Uele 1, Tshopo 1 = 70
#     24 Sep: Ituri 35, North Kivu 17, Haut-Uele 3, Bas-Uele 1           = 56
#     25 Sep: Ituri 31, North Kivu  9, Haut-Uele 3                       = 43
#     26 Sep: Ituri 57, North Kivu 17, Haut-Uele 3, Bas-Uele 1           = 78
PROV = ["Ituri", "North Kivu", "Haut-Uele", "Other"]
PROV_WK = {                       # w/e 09-12, w/e 09-19, w/e 09-26
    "Ituri":      [289, 298, 242],
    "North Kivu": [269, 133, 121],
    "Haut-Uele":  [30, 28, 24],
    "Other":      [8, 13, 8],
}
# Closure check 1: provincial weeks sum to the national weekly totals.
for j, w in enumerate(W_CASES[-3:]):
    check(sum(PROV_WK[p][j] for p in PROV) == w,
          "provincial weekly split closes on national week %d (%d)" % (j, w))

# Closure check 2: provincial cumulatives at 2026-09-19 (INSP N-128) plus the
# anchor week's provincial new cases reproduce BOTH the national anchor and the
# two provincial cumulatives INSP published independently on 2026-09-26.
CUM_0919 = {"Ituri": 5913, "North Kivu": 1402, "Haut-Uele": 307,
            "Tshopo": 39, "Bas-Uele": 7, "South Kivu": 3, "Sud Ubangi": 1}
check(sum(CUM_0919.values()) == CASES[date(2026, 9, 19)],
      "INSP N-128 provincial cumulatives sum to the 2026-09-19 national total")
ITURI_0926 = CUM_0919["Ituri"] + PROV_WK["Ituri"][2]
BASUELE_0926 = CUM_0919["Bas-Uele"] + 3          # 23,24,26 Sep, 1 each
check(ITURI_0926 == 6155,
      "Ituri cumulative reproduces INSP N-135's published 6,155 (got %d)" % ITURI_0926)
check(BASUELE_0926 == 10,
      "Bas-Uele cumulative reproduces INSP N-135's published 10 (got %d)" % BASUELE_0926)
check(sum(CUM_0919.values()) + sum(PROV_WK[p][2] for p in PROV) == ANCHOR_CASES,
      "provincial build-up reproduces the national anchor 8,067")

say("\n  provincial weekly new confirmed cases")
say("  %-12s %8s %8s %8s %10s %10s" % ("province", "w/e 9-12", "w/e 9-19",
                                       "w/e 9-26", "1-step log", "2-step log"))
PROV_R = {}
for p in PROV:
    a, b, c = PROV_WK[p]
    s1 = math.log(c / b)
    s2 = math.log(c / a) / 2.0
    r = PROV_STEP1_WEIGHT * s1 + (1 - PROV_STEP1_WEIGHT) * s2
    adopted = PROV_DAMP * r
    if p == "Other":
        adopted = max(adopted, OTHER_FLOOR)
    PROV_R[p] = adopted
    say("  %-12s %8d %8d %8d %10.4f %10.4f   -> adopted %+.4f/week"
        % (p, a, b, c, s1, s2, adopted))

g_bu = math.log(sum(PROV_WK[p][2] * math.exp(PROV_R[p]) for p in PROV) / W_CASES[-1])
say("  implied bottom-up national step-1 log growth: %+.4f/week (ratio %.4f)"
    % (g_bu, math.exp(g_bu)))


# --------------------------------------------------------------------------
# E. Reporting artifacts and the testing check, BEFORE any fitting
# --------------------------------------------------------------------------
# National samples analysed / positives, from INSP daily lab lines quoted in
# data/npi-summaries/npi_summary.json and data/spread-summaries/spread_summary.json:
#   22 Sep 328 samples / 47 positive (14.3%)
#   23 Sep 453 / 70 (15.5%)   24 Sep 446 / 56 (12.6%)
#   25 Sep 474 / 43 ( 9.1%)   26 Sep 422 / 78 (18.5%)
NAT_SAMPLES_LAST5 = 328 + 453 + 446 + 474 + 422
NAT_POS_LAST5 = 47 + 70 + 56 + 43 + 78
# Previous week, from the same source (province-level lines were all that INSP
# published then): Ituri 1 311 samples / 298 positive over 13-19 Sep, North Kivu
# 1 095 / 133 over the same window.
PREV_SAMPLES_2P = 1311 + 1095
PREV_POS_2P = 298 + 133
check(PREV_POS_2P == PROV_WK["Ituri"][1] + PROV_WK["North Kivu"][1],
      "previous-week lab positives equal the two provinces' confirmed cases")
say("\n--- E. Reporting artifacts and the testing check ---")
say("  Backlog: the only documented retrospective dump is the 2026-07-22 DHIS2")
say("    harmonisation (+369 cases that day).  It belongs to the week ending")
say("    2026-07-25 only; every week fitted here begins 2026-08-01 or later.")
check(min(WKS) >= date(2026, 8, 1), "no fitted week touches the 2026-07-22 dump")
say("  Right-truncation: INSP publishes cumulative totals daily and the anchor")
say("    is a Saturday, so no partial week is compared with a full one.")
say("  Testing denominator, 22-26 Sep: %d samples, %d positive -> %.1f%% positivity"
    % (NAT_SAMPLES_LAST5, NAT_POS_LAST5, 100.0 * NAT_POS_LAST5 / NAT_SAMPLES_LAST5))
say("    = %.0f samples/day, against ~%.0f/day for Ituri+North Kivu alone in the"
    % (NAT_SAMPLES_LAST5 / 5.0, PREV_SAMPLES_2P / 7.0))
say("    previous week at %.1f%% positivity.  Throughput UP, positivity DOWN:"
    % (100.0 * PREV_POS_2P / PREV_SAMPLES_2P))
say("    the fall in confirmations is NOT a denominator artifact.")
say("  Ituri specifically: 187 samples/day (13-19 Sep, 22.7% positive) ->")
say("    202/315/212 on 24/25/26 Sep (17.3%/9.8%/26.9%).  Last run's largest")
say("    named upside risk -- 'a throughput catch-up would reveal a backlog' --")
say("    has now been TESTED: throughput recovered ~29% and cases still fell.")
say("  Counter-signal: national contact follow-up fell through the week,")
say("    84.5% (21 Sep) -> 83.4% -> 79.2% -> 77.8% -> 74.7% (26 Sep), Ituri")
say("    85.5% -> 73.2%.  Detection effort on the contact side is weakening.")
say("  Data-quality note, no effect on the target: the CSV column")
say("    national_suspected_cases_in_isolation carries 453/446/474 on 23-25 Sep,")
say("    which are INSP's DAILY SAMPLES ANALYSED, not patients in isolation")
say("    (INSP N-134 gives 828 in isolation on 25 Sep, N-135 gives 773 on 26 Sep).")
say("    The apparent halving of that column is a scraping artifact and is")
say("    deliberately NOT read as an epidemiological signal.")


# --------------------------------------------------------------------------
# F. Growth: top-down fits
# --------------------------------------------------------------------------
def ols_loglin(y):
    n = len(y)
    ly = [math.log(v) for v in y]
    mt = (n - 1) / 2.0
    my = sum(ly) / n
    sxx = sum((i - mt) ** 2 for i in range(n))
    sxy = sum((i - mt) * (ly[i] - my) for i in range(n))
    b = sxy / sxx
    a = my - b * mt
    rss = sum((ly[i] - (a + b * i)) ** 2 for i in range(n))
    se = math.sqrt(rss / (n - 2) / sxx) if n > 2 else float("inf")
    return b, se


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-14:
            raise ValueError("singular")
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r == c:
                continue
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def poisson_glm_dow(ndays):
    """Poisson GLM of daily new confirmed cases on a linear trend (per week)
    plus day-of-week dummies, over the last `ndays` days ending at the anchor.
    Returns (weekly log-growth, day-of-week index normalised to mean 1)."""
    days = [ANCHOR_DATE - timedelta(days=i) for i in range(ndays - 1, -1, -1)]
    y, X = [], []
    for i, d in enumerate(days):
        prev = d - timedelta(days=1)
        if d not in CASES or prev not in CASES:
            raise ValueError("gap at %s" % d)
        y.append(CASES[d] - CASES[prev])
        dow = d.weekday()                       # 0=Mon reference
        row = [1.0, (i - (ndays - 1) / 2.0) / 7.0] + [1.0 if dow == k else 0.0
                                                      for k in range(1, 7)]
        X.append(row)
    p = len(X[0])
    beta = [math.log(max(1.0, sum(y) / len(y)))] + [0.0] * (p - 1)
    for _ in range(60):
        A = [[0.0] * p for _ in range(p)]
        rhs = [0.0] * p
        for i in range(len(y)):
            eta = sum(X[i][j] * beta[j] for j in range(p))
            mu = math.exp(min(20.0, eta))
            z = eta + (y[i] - mu) / mu
            for a in range(p):
                rhs[a] += mu * X[i][a] * z
                for b2 in range(p):
                    A[a][b2] += mu * X[i][a] * X[i][b2]
        nb = solve(A, rhs)
        if max(abs(nb[j] - beta[j]) for j in range(p)) < 1e-10:
            beta = nb
            break
        beta = nb
    eff = [0.0] + beta[2:]                      # Mon=0 reference
    ex = [math.exp(e) for e in eff]
    m = sum(ex) / 7.0
    return beta[1], [v / m for v in ex]         # index order Mon..Sun


say("\n--- F. Growth ---")
say("  top-down log-linear fits on Saturday-ending weekly new cases")
lin = []
for n in (4, 5, 6, 8):
    b, se = ols_loglin(W_CASES[-n:])
    lin.append((b, se))
    say("    last %d weeks: %+.4f/week (se %.4f, ratio %.4f)" % (n, b, se, math.exp(b)))
wsum = sum(1.0 / s ** 2 for _, s in lin)
g_lin = sum(b / s ** 2 for b, s in lin) / wsum
say("    inverse-variance blend: %+.4f/week (ratio %.4f)" % (g_lin, math.exp(g_lin)))

say("  top-down Poisson GLM (trend + day-of-week) on daily new cases")
glms = []
DOW_INDEX = None
for nd in (21, 28, 35, 42):
    g, idx = poisson_glm_dow(nd)
    glms.append(g)
    if nd == 42:
        DOW_INDEX = idx
    say("    last %d days: %+.4f/week (ratio %.4f)" % (nd, g, math.exp(g)))
g_glm = sum(glms) / len(glms)
say("    mean of the four: %+.4f/week (ratio %.4f)" % (g_glm, math.exp(g_glm)))

# Adopted top-down rate: the midpoint of the two pooled reads.  No extra
# judgement -- a rule, so the two families get equal say.
g_td = 0.5 * (g_lin + g_glm)
check(min(g_lin, g_glm) <= g_td <= max(g_lin, g_glm),
      "adopted g_top lies between the two pooled top-down reads")
say("    ADOPTED g_top = %+.4f/week (ratio %.4f)" % (g_td, math.exp(g_td)))

names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
say("  day-of-week index (42-day trend-controlled Poisson GLM, mean 1):")
say("    " + "  ".join("%s %.3f" % (names[i], DOW_INDEX[i]) for i in range(7)))

# DOW-weighted length of the 8-day +1 bridging window (2026-09-27..2026-10-04)
w1_days = [ANCHOR_DATE + timedelta(days=k) for k in range(1, DFA[0] + 1)]
W1_EFF = sum(DOW_INDEX[d.weekday()] for d in w1_days)
F = [W1_EFF / 7.0, 1.0, 1.0, 1.0]
check(len(w1_days) == 8 and sum(1 for d in w1_days if d.weekday() == 6) == 2,
      "+1 window is 8 days containing two Sundays")
say("  +1 window carries %.3f day-of-week-weighted days (not 8.000);" % W1_EFF)
say("    scaling factor on the weekly-equivalent rate F1 = %.4f" % F[0])

# Blended central growth
g_cen = BOTTOM_UP_WEIGHT * g_bu + (1 - BOTTOM_UP_WEIGHT) * g_td
say("  BLENDED central log growth = %.2f*%+.4f + %.2f*%+.4f = %+.4f/week (ratio %.4f)"
    % (BOTTOM_UP_WEIGHT, g_bu, 1 - BOTTOM_UP_WEIGHT, g_td, g_cen, math.exp(g_cen)))

# Level
L0 = math.exp((1 - LEVEL_BLEND_PREV) * math.log(W_CASES[-1])
              + LEVEL_BLEND_PREV * math.log(W_CASES[-2]))
say("  starting level = 395^%.2f * 472^%.2f = %.1f  (+%.1f%% on the anchor week)"
    % (1 - LEVEL_BLEND_PREV, LEVEL_BLEND_PREV, L0, 100.0 * (L0 / W_CASES[-1] - 1)))
check(1.0 <= L0 / W_CASES[-1] <= 1.05, "level blend lifts the anchor week by <=5%")

# Damped-trend cumulative factors
DAMP = []
s = 0.0
for k in range(4):
    s += PHI ** k
    DAMP.append(s)
check(abs(DAMP[0] - 1.0) < 1e-12, "damping factor at +1 is 1")
say("  damped-trend cumulative factors (phi=%.2f): %s"
    % (PHI, ", ".join("%.4f" % d for d in DAMP)))

CENTRAL = [L0 * math.exp(g_cen * DAMP[k]) for k in range(4)]
say("  central weekly-equivalent case rate: %s"
    % ", ".join("%.1f" % c for c in CENTRAL))
say("  (anchor week %d -> %s; about %+.1f%%/week at +1 easing to %+.1f%%/week at +4)"
    % (W_CASES[-1], " -> ".join("%.0f" % c for c in CENTRAL),
       100.0 * (CENTRAL[0] / W_CASES[-1] - 1),
       100.0 * (CENTRAL[3] / CENTRAL[2] - 1)))
say("  NO turning point is imposed: the decline is read out of the data")
say("  (every top-down fit negative, two consecutive falling weeks, positivity")
say("  down at higher throughput).  Damping and PROV_DAMP are the only")
say("  concessions to mean reversion.")


# --------------------------------------------------------------------------
# G. Deaths: lag-blended incident ratio, estimated under the blend it is used in
# --------------------------------------------------------------------------
say("\n--- G. Deaths ---")
say("  psi' = deaths_t / (%.2f*cases_t + %.2f*cases_{t-1})   [Nash et al. 2024:"
    % (PSI_LAG_W, 1 - PSI_LAG_W))
say("   onset-to-death 9.3 d (8.5-10.1) ~ one reporting week]")
den, psis = [], []
for i in range(1, len(W_CASES)):
    d = PSI_LAG_W * W_CASES[i] + (1 - PSI_LAG_W) * W_CASES[i - 1]
    den.append(d)
    psis.append(W_DEATHS[i] / d)
    if i >= len(W_CASES) - 5:
        say("    w/e %s  same-window %.3f   lag-blended psi' %.4f"
            % (WKS[i], W_DEATHS[i] / W_CASES[i], psis[-1]))
pool = {}
for n in (1, 2, 3, 4):
    pool[n] = sum(W_DEATHS[-n:]) / sum(den[-n:])
say("  pooled psi' over the last 1/2/3/4 weeks: %s"
    % " / ".join("%.4f" % pool[n] for n in (1, 2, 3, 4)))
check(pool[2] <= PSI0 <= pool[4],
      "PSI0 lies between the 2-week and 4-week pooled psi' (%.4f, %.4f)"
      % (pool[2], pool[4]))
pred_anchor = PSI0 * den[-1]
say("  ADOPTED psi'_0 = %.3f, drift %+.3f/step" % (PSI0, PSI_DRIFT))
say("  arithmetic check: %.3f * (%.2f*%d + %.2f*%d) = %.3f * %.2f = %.1f"
    % (PSI0, PSI_LAG_W, W_CASES[-1], 1 - PSI_LAG_W, W_CASES[-2], PSI0,
       den[-1], pred_anchor))
say("    against %d deaths realised in the anchor week -> %+.1f%%"
    % (W_DEATHS[-1], 100.0 * (pred_anchor / W_DEATHS[-1] - 1)))
check(abs(pred_anchor / W_DEATHS[-1] - 1) < 0.06,
      "adopted psi' reproduces the anchor week to within 6%")


# --------------------------------------------------------------------------
# H. Retrospective calibration of this deliverable's own prior runs
# --------------------------------------------------------------------------
say("\n--- H. Retrospective scoring of prior runs (DRC cumulative rows) ---")
in50 = tot50 = in90 = tot90 = 0
plus1_rows = []
for fn in sorted(os.listdir(FCDIR)):
    if not fn.endswith("_full.csv") or fn == os.path.basename(OUT_CSV):
        continue                      # never score this run against itself
    with open(os.path.join(FCDIR, fn), newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("country") != "DRC" or row["type"] != "cumulative":
                continue
            hd = date.fromisoformat(row["horizon_date"])
            obs_map = CASES if row["metric"] == "cases" else DEATHS
            if hd not in obs_map:
                if row["horizon"] == "+1":
                    plus1_rows.append((fn, row, hd, None))
                continue
            obs = obs_map[hd]
            tot50 += 1
            tot90 += 1
            if int(row["lo50"]) <= obs <= int(row["hi50"]):
                in50 += 1
            if int(row["lo90"]) <= obs <= int(row["hi90"]):
                in90 += 1
            if row["horizon"] == "+1":
                plus1_rows.append((fn, row, hd, obs))

say("  50%% band: %d/%d = %.1f%%   90%% band: %d/%d = %.1f%%"
    % (in50, tot50, 100.0 * in50 / tot50, in90, tot90, 100.0 * in90 / tot90))
say("\n  +1 horizon of every prior run:")
say("  %-22s %-7s %-12s %8s %8s %8s %8s" %
    ("run", "metric", "horizon date", "median", "lo50-hi50", "obs", "z-ish"))
for fn, row, hd, obs in plus1_rows:
    med = int(row["median"])
    if obs is None:
        say("  %-22s %-7s %-12s %8d  %5d-%-5d  %8s  (not yet observed)"
            % (fn, row["metric"], hd, med, int(row["lo50"]), int(row["hi50"]), "-"))
    else:
        hw = (int(row["hi90"]) - int(row["lo90"])) / 2.0
        say("  %-22s %-7s %-12s %8d  %5d-%-5d  %8d  %+.2f"
            % (fn, row["metric"], hd, med, int(row["lo50"]), int(row["hi50"]),
               obs, (obs - med) / hw * 1.645))

# Coverage-implied inner-band correction, half-applied and capped (CAL_HALF,
# CAL50_CAP).  Under a normal working assumption, empirical coverage c of a
# nominal 50% band implies a half-width scaling of z(0.75)/z(0.5+c/2).
cov50 = in50 / tot50
z75 = 0.6744897501960817


def zq(p):
    # Acklam / Moro-style rational approximation to the normal quantile.
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > 1 - pl:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


raw_cal = z75 / zq(0.5 + cov50 / 2.0)
CAL50 = 1.0 + CAL_HALF * (raw_cal - 1.0)
CAL50 = max(1.0, min(CAL50_CAP, CAL50))
say("\n  empirical 50%% coverage %.1f%% -> implied half-width scaling %.3f;"
    % (100.0 * cov50, raw_cal))
say("  half of it applied and capped at %.2f -> CAL50 = %.4f" % (CAL50_CAP, CAL50))
say("  The 90%% band scored %.1f%% and is left alone; the correction is tapered"
    % (100.0 * in90 / tot90))
say("  linearly from CAL50 at the 50% band to 1.000 at the 90% band.")


def cal_factor(level):
    """Width multiplier for a nominal central interval of `level` percent."""
    if level <= 50:
        return CAL50
    return 1.0 + (CAL50 - 1.0) * (90.0 - level) / 40.0


# --------------------------------------------------------------------------
# I. Monte-Carlo simulation of the joint predictive distribution
# --------------------------------------------------------------------------
rng = random.Random(SEED)


def rpois(lam):
    if lam <= 0:
        return 0
    if lam < 30:
        L = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1
    # Normal approximation with continuity correction; the Gamma layer below
    # dominates the variance at these means, so the error is negligible.
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def rnbinom(mu, size):
    """Negative binomial as a Gamma-Poisson mixture."""
    if mu <= 0:
        return 0
    lam = rng.gammavariate(size, mu / size)
    return rpois(lam)


say("\n--- I. Simulation ---")
say("  %d paths, seed %d.  Per step the log weekly-equivalent case rate takes"
    % (NDRAW, SEED))
say("  the central increment plus: a step-1 level shock (sd %.3f), a random walk"
    % SD_LEVEL1)
say("  (sd %.3f/step), a persistent growth offset (sd %.3f), and a regime draw"
    % (SD_RW, SD_OFFSET))
say("  (control %.0f%% at %+.3f/step, expansion %.0f%% at %+.3f/step, from +2)."
    % (100 * P_CONTROL, G_CONTROL, 100 * P_EXPANSION, G_EXPANSION))
say("  Observed weekly counts are negative binomial (size %.0f cases / %.0f deaths)"
    % (NB_SIZE_CASES, NB_SIZE_DEATHS))
say("  and a backlog dump is added with p=%.2f/week (lognormal median %.0f cases,"
    % (P_BACKLOG, BACKLOG_MEDIAN))
say("  carrying %.2f deaths per dumped case, as the 2026-07-22 dump did)."
    % BACKLOG_DEATH_FRAC)
say("  Deaths use psi' x (%.2f*rate_k + %.2f*rate_{k-1}), with the cumulative"
    % (PSI_LAG_W, 1 - PSI_LAG_W))
say("  path clipped into the CFR guard rail [%.0f%%, %.0f%%] and forced non-decreasing."
    % (100 * CFR_LO, 100 * CFR_HI))

new_c = [[] for _ in range(4)]
new_d = [[] for _ in range(4)]
cum_c = [[] for _ in range(4)]
cum_d = [[] for _ in range(4)]
BACKLOG_MU = math.log(BACKLOG_MEDIAN)

for _ in range(NDRAW):
    lvl_shock = rng.gauss(0.0, SD_LEVEL1)
    offset = rng.gauss(0.0, SD_OFFSET)
    u = rng.random()
    reg = G_CONTROL if u < P_CONTROL else (G_EXPANSION if u < P_CONTROL + P_EXPANSION else 0.0)
    psi = PSI0 + rng.gauss(0.0, PSI_SPREAD)
    walk = 0.0
    prev_rate = float(W_CASES[-1])
    cc, cd = ANCHOR_CASES, ANCHOR_DEATHS
    for k in range(4):
        walk += rng.gauss(0.0, SD_RW)
        eff = (lvl_shock + walk + offset * DAMP[k]
               + (reg * (DAMP[k] - 1.0) if k >= 1 else 0.0))
        rate = CENTRAL[k] * math.exp(eff)

        mu_c = rate * F[k]
        obs_c = rnbinom(mu_c, NB_SIZE_CASES)
        dump = 0
        if rng.random() < P_BACKLOG:
            dump = int(round(math.exp(rng.gauss(BACKLOG_MU, BACKLOG_SIGMA))))
            obs_c += dump

        psi = max(0.20, min(0.80, psi + PSI_DRIFT + rng.gauss(0.0, PSI_WALK)))
        mu_d = psi * (PSI_LAG_W * rate + (1 - PSI_LAG_W) * prev_rate) * F[k]
        obs_d = rnbinom(mu_d, NB_SIZE_DEATHS) + int(round(dump * BACKLOG_DEATH_FRAC))

        cc += obs_c
        cd += obs_d
        # path-wise CFR guard rail, and deaths can never fall
        cd = max(ANCHOR_DEATHS, min(int(CFR_HI * cc), max(int(CFR_LO * cc), cd)))

        new_c[k].append(obs_c)
        new_d[k].append(cd - (ANCHOR_DEATHS if k == 0 else cum_d[k - 1][-1]))
        cum_c[k].append(cc)
        cum_d[k].append(cd)
        prev_rate = rate

for k in range(4):
    for arr in (new_c[k], new_d[k], cum_c[k], cum_d[k]):
        arr.sort()


def q(sorted_arr, p):
    n = len(sorted_arr)
    x = p * (n - 1)
    lo = int(math.floor(x))
    hi = min(n - 1, lo + 1)
    return sorted_arr[lo] + (x - lo) * (sorted_arr[hi] - sorted_arr[lo])


LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]


def quantile_row(sorted_arr):
    """Median plus calibrated lo/hi at the nine nominal central levels."""
    med = q(sorted_arr, 0.50)
    los, his = [], []
    for L in LEVELS:
        f = cal_factor(L)
        lo = med + f * (q(sorted_arr, (50 - L / 2.0) / 100.0) - med)
        hi = med + f * (q(sorted_arr, (50 + L / 2.0) / 100.0) - med)
        los.append(lo)
        his.append(hi)
    return los, med, his


# --------------------------------------------------------------------------
# J. Assemble the CSV rows, enforcing every structural identity
# --------------------------------------------------------------------------
HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
          "horizon,horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

raw = {}
for metric, arrs_new, arrs_cum, anchor in (
        ("cases", new_c, cum_c, ANCHOR_CASES),
        ("deaths", new_d, cum_d, ANCHOR_DEATHS)):
    for k in range(4):
        raw[(metric, "new", k)] = quantile_row(arrs_new[k])
        raw[(metric, "cumulative", k)] = quantile_row(arrs_cum[k])


def finalise(los, med, his):
    """Round, clip at zero, and force lo90<=...<=lo10<=median<=hi10<=...<=hi90."""
    lo = [max(0, int(round(v))) for v in los]
    hi = [max(0, int(round(v))) for v in his]
    m = max(0, int(round(med)))
    # los are given widest-first (90..10): must be non-decreasing
    for i in range(1, len(lo)):
        lo[i] = max(lo[i], lo[i - 1])
    for i in range(len(lo)):
        lo[i] = min(lo[i], m)
    for i in range(len(lo) - 2, -1, -1):
        lo[i] = min(lo[i], lo[i + 1])
    # his are given widest-first (90..10): must be non-increasing
    for i in range(1, len(hi)):
        hi[i] = min(hi[i], hi[i - 1])
    for i in range(len(hi)):
        hi[i] = max(hi[i], m)
    for i in range(len(hi) - 2, -1, -1):
        hi[i] = max(hi[i], hi[i + 1])
    return lo, m, hi


FINAL = {}
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    # new rows first
    for k in range(4):
        FINAL[(metric, "new", k)] = finalise(*raw[(metric, "new", k)])
    # +1 cumulative is the anchor plus the +1 new row at EVERY quantile
    lo, m, hi = FINAL[(metric, "new", 0)]
    FINAL[(metric, "cumulative", 0)] = ([anchor + v for v in lo], anchor + m,
                                        [anchor + v for v in hi])
    # +2..+4 cumulative from the simulation, then forced >= anchor and
    # non-decreasing across horizons at every quantile
    for k in range(1, 4):
        lo, m, hi = finalise(*raw[(metric, "cumulative", k)])
        plo, pm, phi = FINAL[(metric, "cumulative", k - 1)]
        lo = [max(a, b, anchor) for a, b in zip(lo, plo)]
        hi = [max(a, b, anchor) for a, b in zip(hi, phi)]
        m = max(m, pm, anchor)
        lo = [min(v, m) for v in lo]
        hi = [max(v, m) for v in hi]
        for i in range(1, len(lo)):
            lo[i] = max(lo[i], lo[i - 1])
            hi[i] = min(hi[i], hi[i - 1])
        for i in range(len(lo) - 2, -1, -1):
            lo[i] = min(lo[i], lo[i + 1])
            hi[i] = max(hi[i], hi[i + 1])
        FINAL[(metric, "cumulative", k)] = (lo, m, hi)

rows = []
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for k in range(4):
            lo, m, hi = FINAL[(metric, typ, k)]
            rows.append([str(FORECAST_DATE), str(ANCHOR_DATE), str(DFA[k]), "DRC",
                         metric, typ, "+%d" % (k + 1), str(HORIZON_DATES[k])]
                        + [str(v) for v in lo] + [str(m)]
                        + [str(v) for v in reversed(hi)])

# --------------------------------------------------------------------------
# K. Self-checks
# --------------------------------------------------------------------------
check(len(rows) == 16, "16 rows")
for r in rows:
    vals = [int(v) for v in r[8:]]
    check(all(v >= 0 for v in vals), "non-negative: %s" % r[:8])
    check(all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)),
          "ascending lo90..hi90: %s" % r[:8])
    check(r[3] == "DRC", "country is DRC")

for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    nlo, nm, nhi = FINAL[(metric, "new", 0)]
    clo, cm, chi = FINAL[(metric, "cumulative", 0)]
    check(cm == anchor + nm and clo == [anchor + v for v in nlo]
          and chi == [anchor + v for v in nhi],
          "+1 cumulative = anchor + +1 new at every quantile (%s)" % metric)
    prev = None
    for k in range(4):
        lo, m, hi = FINAL[(metric, "cumulative", k)]
        check(min(lo) >= anchor, "cumulative lo90 >= anchor (%s +%d)" % (metric, k + 1))
        if prev is not None:
            check(all(a >= b for a, b in zip(lo, prev[0])) and m >= prev[1]
                  and all(a >= b for a, b in zip(hi, prev[2])),
                  "cumulative non-decreasing across horizons (%s +%d)" % (metric, k + 1))
        prev = (lo, m, hi)

for k in range(4):
    cc = FINAL[("cases", "cumulative", k)][1]
    dd = FINAL[("deaths", "cumulative", k)][1]
    cfr = dd / cc
    check(CFR_LO <= cfr <= CFR_HI, "implied CFR inside guard rail at +%d" % (k + 1))
    check(BDBV_CFR_LO <= cfr <= BDBV_CFR_HI,
          "implied CFR inside the historical BDBV band at +%d" % (k + 1))
    check(FINAL[("cases", "new", k)][1] > 0, "new-case median positive at +%d" % (k + 1))

# interval widths must not narrow with the horizon
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for band in (0, 4, 8):          # 90%, 50%, 10%
            w = [FINAL[(metric, typ, k)][2][band] - FINAL[(metric, typ, k)][0][band]
                 for k in range(4)]
            check(all(w[i] <= w[i + 1] + 1 for i in range(3)),
                  "interval width non-narrowing (%s %s band %d): %s"
                  % (metric, typ, LEVELS[band], w))

# --------------------------------------------------------------------------
# L. Results and output
# --------------------------------------------------------------------------
say("\n--- L. Results (DRC, anchor %s: %d cases / %d deaths) ---"
    % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS))
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        say("\n  %s, %s" % (metric, typ))
        say("   %-4s %-12s %4s %8s %17s %17s %17s"
            % ("h", "date", "d", "median", "50% (lo50-hi50)", "80%", "90%"))
        for k in range(4):
            lo, m, hi = FINAL[(metric, typ, k)]
            say("   +%-3d %-12s %4d %8d   %7d-%-7d   %7d-%-7d   %7d-%-7d"
                % (k + 1, HORIZON_DATES[k], DFA[k], m,
                   lo[4], hi[4], lo[1], hi[1], lo[0], hi[0]))

say("\n  implied cumulative reported CFR at the medians:")
for k in range(4):
    cc = FINAL[("cases", "cumulative", k)][1]
    dd = FINAL[("deaths", "cumulative", k)][1]
    say("    +%d %s  %d / %d = %.2f%%" % (k + 1, HORIZON_DATES[k], dd, cc,
                                          100.0 * dd / cc))

if failures:
    say("\nSELF-CHECK FAILURES (%d):" % len(failures))
    for f in failures:
        say("  - " + f)
    sys.exit(1)

with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)

say("\nAll self-checks passed.")
say("Wrote %s (%d data rows)" % (OUT_CSV, len(rows)))
