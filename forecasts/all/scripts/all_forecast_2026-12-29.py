#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
COMBINED forecast set for the 2026 Bundibugyo virus disease outbreak, DR Congo.
forecast_date 2026-12-29 | information cutoff 2026-12-29T01:14Z

Writes, on ONE shared frame and ONE joint simulation:

  forecasts/all/numbers/2026-12-29_full.csv              16 rows
  forecasts/all/turning_points/2026-12-29_full.csv       40 rows
  forecasts/all/spread/2026-12-29_full.csv               80 rows
  forecasts/all/underreporting/2026-12-29_full.csv        6 rows
  forecasts/all/future_underreporting/2026-12-29_full.csv 18 rows

Every current-outbreak figure in section 2 traces to an in-repo file; the sources are
listed in forecasts/all/reasoning/2026-12-29_all-forecast-full.md.

Run:  python3 -I forecasts/all/scripts/all_forecast_2026-12-29.py
"""
import csv
import datetime as dt
import math
import os
from pathlib import Path

import numpy as np

RNG = np.random.default_rng(20261229)
N = 250_000          # paths for the numbers / turning-point joint distribution
N_LR = 120_000       # scenarios for the late-reporting cohort
N_SP = 200_000       # paths for the spillover hazard integration

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
OUT = REPO / "forecasts" / "all"
TAG = "2026-12-29_full.csv"

QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

# ============================================================================
# 1.  SHARED FRAME   (identical in every CSV that carries these columns)
# ============================================================================
FORECAST_DATE = dt.date(2026, 12, 29)
CUTOFF = dt.datetime(2026, 12, 29, 1, 14)
COUNTRY = "DRC"

# anchor: the latest date on or before the cutoff on which the reference series
# data/processed/DRC_numerical_data_daily.csv reports cumulative confirmed cases or deaths.
# The 2026-12-26 and 2026-12-27 rows carry BLANKS in both confirmed columns, so:
ANCHOR_DATE = dt.date(2026, 12, 25)
ANCHOR_C, ANCHOR_D = 14001, 7066

# The same two days ARE published by INSP and are carried, with their cumulative national
# totals, in the in-repo data/spread-summaries/spread_summary.json (sitreps N 226 and N 227):
#   2026-12-26  14 082 / 7 114      2026-12-27  14 141 / 7 139
# The sitrep narrative reconciles EXACTLY with the CSV on 2026-12-25 (14 001 / 7 066), on
# 2026-12-24 (13 946 / 7 021) and on every earlier day checked, so the two days are treated
# as OBSERVED, not forecast.  They sit INSIDE the +1 block and enter it as a fixed bridge.
OBS_END = dt.date(2026, 12, 27)
OBS_C, OBS_D = 14141, 7139
BRIDGE_C, BRIDGE_D = OBS_C - ANCHOR_C, OBS_D - ANCHOR_D      # 140 cases, 73 deaths

HORIZONS = [dt.date(2027, 1, 3), dt.date(2027, 1, 10),
            dt.date(2027, 1, 17), dt.date(2027, 1, 24)]
DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZONS]        # 9, 16, 23, 30
FWD_LEN = [(h - OBS_END).days - ((HORIZONS[i - 1] - OBS_END).days if i else 0)
           for i, h in enumerate(HORIZONS)]                          # 7, 7, 7, 7
BLOCK_LEN = [DAYS_FROM_ANCHOR[0]] + [7, 7, 7]                        # 9, 7, 7, 7
CURRENT_WEEK_ENDING = dt.date(2026, 12, 27)   # latest Sunday on or before forecast_date
HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * (k + 1)) for k in range(4)]
assert HORIZON_WEEK_ENDING == HORIZONS
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

# ============================================================================
# 2.  EVIDENCE AND PARAMETERS      (every judgement call is a named constant)
# ============================================================================
# ---- 2.1  the reported weekly flow -----------------------------------------
# Sunday-to-Sunday increments of the national cumulative confirmed series (CSV, plus the
# in-repo sitrep fill for 12-26/12-27).  diagnostics_2026-12-29.py section [3]:
#   cases  ... 472 458 442 454 480 474 438 431 432
#   deaths ... 239 228 239 239 250 302 251 244 260
# Fitted log slopes, cases:  4wk -2.90%/wk   8wk -0.78%/wk  12wk -0.94%/wk; 7-on-7 +0.23%,
# 14-on-14 -2.72%/wk, 28-on-28 -0.81%/wk.  Rt proxy (14-day generation time) 0.943.
# Deaths: 4wk -4.66%/wk, 8wk +1.63%/wk, 12wk +0.93%/wk; 7-on-7 +6.56%.
LEVEL_C = 432.0          # cases/week reported in the week ending OBS_END
LEVEL_D = 260.0          # deaths/week reported in the same week

# ---- 2.2  composition -------------------------------------------------------
# Provincial weekly increments from the in-repo sitrep narrative (diagnostics section [4]):
#   week ending   Ituri   North Kivu   other   total    NK share
#   2026-11-29      185        255        40     480      53.1%
#   2026-12-06      187        271        16     474      57.2%
#   2026-12-13      153        272        13     438      62.1%
#   2026-12-20      141        284         6     431      65.9%
#   2026-12-27      107        317         8     432      73.4%
# Ituri's fitted 4-week log slope is -16.1%/wk; the extension's is +4.0%/wk.
LVL_I = 107.0 / 7.0      # Ituri daily reported flow at day 0
LVL_E = 325.0 / 7.0      # extension (North Kivu + Haut-Uele + Tshopo + rest) daily flow
assert abs((LVL_I + LVL_E) * 7 - LEVEL_C) < 1e-9

L0_SD = 0.085            # lognormal sd on each component's day-0 level.  TIGHTER than last
                         # run's 0.094: the last three weekly flows are 438/431/432, a +-1%
                         # band, and the +1 block now has TWO already-observed days.
R_I_MU = -0.140          # Ituri weekly log drift.  The 4-week fit is -16.1%/wk and the last
                         # weekly ratio 107/141 = 0.759, but declines decelerate, so -14%.
R_E_MU = +0.022          # extension weekly log drift.  The CUMULATIVE-based 4-week fit is
                         # +4.0%/wk, but 33 of the week's 317 North Kivu cases were a
                         # RETROSPECTIVE addition on 26 December (diagnostics [5]); on
                         # notified daily lines North Kivu ran 272, 284, 284 - flat.  +2.2%
                         # sits between the two reads.
R_SD = 0.052
R_PHI = 0.78             # weekly AR(1) persistence of the drift
RW_SD = 0.036            # weekly drift innovation
R_INF_MU, R_INF_SD = -0.020, 0.042    # long-run drift the AR(1) relaxes toward
R_CLIP = 0.42

P_CP = 0.46              # a regime shift somewhere in the 28-day window
CP_BRANCH_P = [0.30, 0.42, 0.28]
CP_DI = [-0.055, +0.010, +0.085]      # control / extension escalation / Ituri rebound
CP_DE = [-0.060, +0.080, +0.010]
# Branch weights moved toward EXTENSION ESCALATION (0.36 -> 0.42) on this week's evidence:
# North Kivu is 73.4% of the national flow and its hotspots (Beni, Oicha, Katwa, Kalunguta,
# Butembo, Mutwanga) all appear in the 25-27 December daily lists; national contact follow-up
# COLLAPSED to 71.2% on 27 December (North Kivu 65.4%, Mutwanga 30.4%, Beni 60.1% with 1 107
# contacts never seen) against a stated 95% threshold; North Kivu's Ervebo stock is down to
# 130 of 14 500 doses; Ituri's frontline-provider campaign CLOSED on 24 December and
# Haut-Uele's STOPPED for a budget overrun.  Against that, the control branch keeps 0.30:
# WHO/UNICEF/IMA deliveries continued through the holidays, the Beni training hub with UK-MED
# is being accelerated, North Kivu's vaccination arrears were cleared, and Ituri - still 63%
# of the cumulative total - is falling fast and genuinely.

ASC_SIG, ASC_D_SIG = 0.030, 0.028     # persistent weekly ascertainment random walks

# ---- 2.3  deaths ------------------------------------------------------------
RHO0 = 0.596             # reported deaths per reported case at day 0.  28-day read 0.5955,
                         # 14-day 0.5840, 7-day 0.6019, level ratio 260/432 = 0.6019.
RHO0_SD = 0.060
RHO_DRIFT_MU, RHO_DRIFT_SD = +0.005, 0.024
                         # POSITIVE central drift: North Kivu's cumulative case fatality is
                         # 57.3% against Ituri's 47.9%, and North Kivu's share of the weekly
                         # flow has gone 53.1 -> 57.2 -> 62.1 -> 65.9 -> 73.4%.  A pure
                         # composition shift of that size adds about +0.5%/week to the
                         # national reported death-to-case ratio on its own.
RHO_FLOOR, RHO_CAP = 0.32, 0.78
LAG_D = 5                # days from a case being reported to its death being reported

# ---- 2.4  block observation layer ------------------------------------------
SIG_C, SIG_D = 0.055, 0.085           # one-off block noise (sd for a 7-day forward block)
# NEW YEAR displacement.  Only block 0 (2026-12-28 .. 2027-01-03) contains a public holiday
# (31 December / 1 January); blocks +2..+4 are ordinary weeks, so - unlike the 2026-12-22 run,
# whose +1 and +2 blocks straddled Christmas AND New Year - only one block sheds here.
# Evidence that the holidays move reported mass: the reference CSV lost BOTH 26 and 27
# December; the suspected-in-isolation column collapsed to 229 on 26 December and recovered to
# 900 on the 27th; North Kivu transmitted no contact-follow-up data on 25 December, Haut-Uele
# none on the 26th and Ituri's four largest health zones none on the 27th.
P_HOL = 0.55
HOL1_LO, HOL1_HI = 0.020, 0.090
HOL_TO_1, HOL_TO_2 = 0.65, 0.35       # where the shed mass lands
HOL_D_MULT = 0.75                     # deaths are displaced less: a death inside a treatment
                                      # centre is counted the same day.
# CHRISTMAS carry-IN to block 0: reports held over 25-27 December that land in the following
# week.  Partly offsets the shed above, which is what the week ending 27 December itself shows
# - it held at 432 only because of a +34 retrospective addition on the 26th.
P_XMAS_IN, XMAS_IN_LO, XMAS_IN_HI = 0.50, 0.010, 0.045
P_DEFER, DEFER_LO, DEFER_HI = 0.14, 0.04, 0.20
P_DUMP_C, P_DUMP_D = 0.26, 0.22       # retrospective additions to the cumulative series.
DUMP_LO, DUMP_HI = 0.02, 0.09         # MEASURED instance: on 26 December the national
                                      # cumulative rose 81 cases and 48 deaths against a
                                      # stated 47 new cases and 34 new deaths - a +34 case
                                      # and +14 death retrospective add, 33 of the cases in
                                      # North Kivu (diagnostics [5]).
P_MISS = [0.08, 0.12, 0.06, 0.05]     # a block loses a publication day to the next block
MISS_LO, MISS_HI = 0.7, 1.0
BRIDGE_SD = 0.010                     # the 26-27 December bridge is published data; the small
                                      # sd carries the risk that the reference CSV harmonises
                                      # to a slightly different value when it is backfilled.

# ---- 2.5  the Kisangani (Kisanga island) branch, NEW this run ---------------
# In-repo, sitrep N 227 for 27 December (spread_summary.json, Tshopo / Makiso-Kisangani /
# "Kisanga, Tshopo Province"): "the confirmation of Ebola on the island of Kisanga at
# Kisangani, after more than 30 community deaths, announced on 26 December 2026 by the
# provincial Minister of Health without the number of cases being communicated, so the extent
# of the transmission detected on the island is not reflected in the province's published
# figures, which still record no new confirmed case that day."  Tshopo's provincial table is
# unchanged at 125 cases / 41 deaths.  Part of that cluster should enter the national series
# inside this window; the size and the timing are both unknown.
P_KIS = 0.30
KIS_D_LO, KIS_D_HI = 8.0, 40.0        # extra confirmed DEATHS entered in one block
KIS_RATIO_LO, KIS_RATIO_HI = 0.60, 1.00   # entered deaths / entered cases
KIS_BLOCK_P = [0.35, 0.35, 0.20, 0.10]

# ---- 2.6  turning points ----------------------------------------------------
TP_DELTA = 0.045         # +-4.5%/week is "no substantial change"
# Regimes are classified against the model's CENTRAL day-0 weekly level and its CENTRAL
# current rate, not against each path's own level draw (convention of 2026-11-10, retained).
# The one-off reporting layer is INSIDE the classified quantity, because the spec defines the
# regimes on the reported series and says reporting artifacts can change them.

# ---- 2.7  spillover ---------------------------------------------------------
LAST_NEIGHBOUR_CASE = dt.date(2026, 6, 21)   # Uganda's last confirmed case in this outbreak
PRIOR_MED, PRIOR_LO, PRIOR_HI = 0.10, 0.02, 0.40
PRESENCE_RATE = 0.095        # documented infectious presences in a LAND neighbour per week:
                             # 2 in the 16 weeks to OBS_END (the Kenya index transiting
                             # Kampala on 2 October, the Nigeria index flying out of Uganda on
                             # 3 October) = 0.125/wk, trimmed to 0.095 (0.100 last run)
                             # because both downstream chains are now formally closed - ECDC
                             # records Nigeria declared Ebola-free on 7 December and Kenya on
                             # 23 December - and no third presence in twelve weeks.
P_PRESENCE_TO_CONFIRMED = 0.25
OTHER_NEIGHBOUR_UPLIFT = 1.10
W_ZERO_RECORD = 0.69         # 0.68 last run; one more week of zero in all nine neighbours
EXPO_POW = 0.75
LOCAL_LAG_MEAN, LOCAL_LAG_SD = 11.0, 4.0
# import -> first LOCALLY ACQUIRED case confirmed.  A gamma lag rather than the fixed 11 days
# used up to the 2026-12-22 run: the observed instances (Uganda's driver, Kenya's household and
# health-worker contacts) were confirmed anywhere from about a week to three weeks after the
# index, so a point lag puts a hard and false zero on the short horizons.
FRAILTY_SD, IDIO_SD = 0.55, 0.30
TRAJ_POW = 0.90
UNDETECTED_FLOOR = 3.0
ENDED_FLOOR = 2.0
KISANGANI_UPLIFT = 8.0       # Tshopo-only exposure uplift for the Kisanga island cluster:
                             # >30 community deaths, no case count published, the provincial
                             # table recording none.  Kisangani is a Congo-river port, so the
                             # uplift reaches Republic of the Congo and CAR through the
                             # fluvial corridor weights as well as South Sudan through Haut-Uele.
PROV_FLOW = {                # 2-week mean weekly confirmed cases + an undetected floor
    "Ituri":     124.0 + UNDETECTED_FLOOR,     # (141 + 107)/2
    "NorthKivu": 300.5 + UNDETECTED_FLOOR,     # (284 + 317)/2 -- 73.4% of the national flow
    "HautUele":    3.5 + UNDETECTED_FLOOR,     # (3 + 4)/2
    "Tshopo":      2.0 + UNDETECTED_FLOOR + KISANGANI_UPLIFT,   # (0 + 4)/2
    "BasUele":     0.0 + ENDED_FLOOR,          # 79 days since its last confirmed case
    "Ubangis":     0.0 + ENDED_FLOOR,          # Sud-Ubangi 96 days; Nord-Ubangi 46 days
    "SouthKivu":   0.0 + UNDETECTED_FLOOR,     # still absent from the national alert table
}
# neighbour -> (province corridor weights, detection/connectivity multiplier, q_local).
# Corridor weights are STATIC geography plus the DRC->Uganda passenger volumes recorded in
# data/processed/README_bdbv2026_mobility_data.md; unchanged since the 2026-11-24 run.
CORRIDOR = {
    # Uganda: 4 357 passengers/day across seven DRC->Uganda crossings, of which Kamango/Busunga
    # (1 308/day) and Mutwanga/Mpondwe (1 047/day) -- 54% of the whole corridor -- sit in the
    # Beni and Mutwanga health zones, which are the two leading hotspots of the week.  Mahagi/
    # Goli (593/day), Aru/Vurra (566) and Ariwara/Odramacaku (448) sit in Ituri, which is
    # falling.  Multiplier held at 0.80: more cases next to the corridor, but seven North Kivu
    # points of control (Beni, Oicha, Mabalako) have been on strike over unpaid bonuses since
    # 14 December with no report of a return, and the province declared only 16 of its 23
    # strategic sites (69.6%) on 24 December.
    "Uganda":                   ({"Ituri": .62, "NorthKivu": .80, "HautUele": .25, "Tshopo": .05}, 0.80, 0.36),
    # South Sudan: exposure FALLS again with Haut-Uele's flow (6.5 -> 3.5 cases/week before the
    # floor).  Multiplier held at 0.97: Haut-Uele transmitted NO contact-follow-up data at all
    # on 26 December, raised no alert at all across its crossings on 25 December with report
    # completeness of 29%, keeps only three of its 13 laboratories reporting (23.1%), has had
    # its frontline vaccination STOPPED for a budget overrun, and the Rungu health zone's 96
    # displaced contacts have now been out of follow-up for more than three weeks after ADF
    # exactions.  A confirmed case imported from Beni died at Watsa on 27 December.
    "South Sudan":              ({"Ituri": .25, "HautUele": .65, "BasUele": .35, "Tshopo": .02}, 0.97, 0.52),
    # CAR: held at the maximum 1.00.  What remains on its border is unobserved: Nord-Ubangi and
    # Sud-Ubangi carry no contact under follow-up at all, Bas-Uele activated NO strategic point
    # of entry or control on 25 December and had its national border-hygiene services inactive,
    # and MSF's withdrawal from the Yakoma and Wapinda health zones of Nord-Ubangi takes effect
    # 31 December, inside this window.
    "Central African Republic": ({"Ubangis": .85, "BasUele": .60, "HautUele": .10, "Tshopo": .03}, 1.00, 0.52),
    "Rwanda":                   ({"NorthKivu": .10, "Ituri": .03, "SouthKivu": .25}, 0.75, 0.24),
    "Burundi":                  ({"SouthKivu": .35, "NorthKivu": .05}, 0.70, 0.42),
    "Republic of the Congo":    ({"Ubangis": .45, "Tshopo": .10}, 0.85, 0.42),
    "Tanzania":                 ({"NorthKivu": .02, "SouthKivu": .05}, 0.60, 0.38),
    "Zambia":                   ({"NorthKivu": .010}, 0.55, 0.33),
    "Angola":                   ({"Ituri": .002, "NorthKivu": .002}, 0.55, 0.33),
}

# ---- 2.8  underreporting ----------------------------------------------------
CFR_OBS, CFR_OBS_CV = 0.592, 0.050
# Reads at OBS_END: published cumulative 7 139/14 141 = 0.5048; last 7 days 260/432 = 0.6019;
# last 14 days 504/863 = 0.5840; last 28 days 1 057/1 775 = 0.5955; outcome-known ceiling
# 7 139/(7 139+3 963) = 0.6430 with 3 039 confirmed cases still without a recorded outcome and
# 900 suspected cases in isolation.  The ORDER of the flow reads INVERTED this week (28-day
# now ABOVE the 14-day) because North Kivu, whose cumulative case fatality is 57.3% against
# Ituri's 47.9%, went from 65.9% to 73.4% of the weekly flow.  0.592 sits just BELOW the
# 28-day read and ABOVE the 14-day, inside the 0.584-0.602 flow band; the CV is widened
# 0.046 -> 0.050 because the band itself is wider and is being moved by composition.
CFR_TRUE_MED, CFR_TRUE_SIG = 0.408, 0.255     # logit-normal; 90% CI ~ [0.30, 0.52]; unchanged
RHO_D_MED, RHO_D_SIG = 0.645, 0.450
# CUT 0.660 -> 0.645 and widened 0.440 -> 0.450.  AGAINST death ascertainment this week:
#  * KISANGA ISLAND - Ebola confirmed at Kisangani on 26 December only AFTER more than 30
#    community deaths, with no case figure communicated and the provincial table still
#    recording none.  A cluster of that size going uncounted in a provincial capital is the
#    single most concrete observation of death under-ascertainment in the record so far.
#  * National contact follow-up fell to 71.2% (16 400 of 23 018) on 27 December - North Kivu
#    65.4%, Mutwanga 30.4%, Beni 60.1% with 1 107 contacts NEVER seen - against 95% required.
#  * Tshopo carried out only five of 14 post-mortem swabs on family refusals and sampled only
#    10 of 35 suspects (29%); 87% of its validated suspects were not transferred on 21 Dec.
#  * Haut-Uele transmitted no follow-up data on 26 December; Rungu's 96 contacts have been
#    displaced by armed exactions for over three weeks; Watsa had 35-98 contacts never seen.
#  * Beni's Butsili health centre was vandalised and Masereka's nurses threatened with weapons
#    on 26 December; only three of North Kivu's 36 incidents were resolved within 48 hours.
# FOR death ascertainment: the community share of confirmed deaths FELL 0.648 -> 0.601
# (146 of 243 over the cohort week), so proportionally more counted deaths occurred inside a
# treatment centre where they are counted automatically; alert verification held at 100%;
# North Kivu analysed 287 of 289 samples on 25 December.  Net -0.015, roughly the size of last
# week's cut, because this is a CUMULATIVE nowcast and one week is ~3% of the denominator.
RHO_C_EXTRA = 0.13          # extra log-sd on rho_C from case-side signals outside the CFR
                            # identity (0.12 last run); widened for the same reasons.
RHO_C_TILT = 0.000          # retired on 2026-12-22 and held at zero: the case-side signals
                            # are mixed again (share of cases first detected at death roughly
                            # flat at 0.367 against 0.370; contact LISTING rose by 1 137 in
                            # North Kivu; but follow-up, alert validation 10.9% -> 7.0% and
                            # transfer all degraded over the holidays).

# ---- 2.9  late reporting ----------------------------------------------------
# Cohort: 2026-12-21 .. 2026-12-27 = the seven days ending current_week_ending.  The series,
# with the in-repo sitrep fill, now runs to 2026-12-27, so for the first time in several runs
# the cohort's LAST day has visible first reports.
PM_SHARE_C = 0.365          # share of the case cohort first detected at death by post-mortem
                            # swab: 146 community deaths / 398 notified new cases over the
                            # cohort week = 0.367; 146/432 = 0.338 against the cumulative
                            # increment.  (0.360 last run.)
CASE_PM_MEAN, CASE_PM_SD = 10.5, 4.5
CASE_FAST_MEAN, CASE_FAST_SD = 4.2, 3.0
COMM_SHARE_D = 0.600        # community share of confirmed deaths over the cohort week:
                            # 146/243 = 0.601 (24/14, 26/12, 12/7, 28/15, 25/20, 14/20, 17/9
                            # community/treatment-centre on 21-27 December).  DOWN from 0.630.
DEATH_COMM_MEAN, DEATH_COMM_SD = 2.9, 2.6
DEATH_TC_MEAN, DEATH_TC_SD = 0.6, 0.8
ADMIN_SHARE_C, ADMIN_SHARE_D = 0.140, 0.160   # RAISED from 0.128/0.150.  Inside the cohort
ADMIN_MEAN, ADMIN_SD = 14.0, 9.0              # week: the Kisanga island cluster was confirmed
                            # on 26 December with no case count released; North Kivu carried
                            # 26 then 38 samples still in progress on 23-24 December; Haut-Uele
                            # reported only three of its 13 laboratories all week and no
                            # contact data on the 26th; Bas-Uele deferred six haemolysed
                            # samples of 20 on 25 December; the reference CSV itself has not
                            # yet absorbed 26-27 December; and the MEASURED retrospective
                            # additions of 26 December (+34 cases, +14 deaths) are cohort-week
                            # reports that arrived late.
SCEN_SIG_C, SCEN_SIG_D = 0.36, 0.37
P_DRAG, DRAG_LO, DRAG_HI = 0.33, 0.25, 0.90
# Effective-clock compressions on the cohort (cohort day 0 = 2026-12-21):
#   CERTAIN holiday segment, cohort days 4-8 (25-28 December).  The existence is observed -
#   the CSV lost both 26 and 27 December, the isolation column collapsed to 229 on the 26th,
#   North Kivu transmitted no contact data on the 25th, Haut-Uele none on the 26th and Ituri's
#   four largest health zones none on the 27th.  Only the magnitude is uncertain.
LR_C1_START, LR_C1_END, LR_C1_LO, LR_C1_HI = 4.0, 8.0, 0.60, 0.92
#   NEW YEAR segment, cohort days 10-15 (31 December - 5 January), with probability P_HOL -
#   the same latent event as the numbers-side holiday displacement.
LR_C2_START, LR_C2_END, LR_C2_LO, LR_C2_HI = 10.0, 15.0, 0.55, 0.90

# ============================================================================
# 3.  LATENT DAILY PATHS      (day 0 = OBS_END = 2026-12-27)
# ============================================================================
D0 = -LAG_D - 2
D1 = (HORIZONS[-1] - OBS_END).days                   # 28 forward days
DAYS = np.arange(D0, D1 + 1)
idx = {int(d): i for i, d in enumerate(DAYS)}


def _norm(sd, size):
    return RNG.normal(0.0, sd, size)


I0 = LVL_I * np.exp(_norm(L0_SD, N))
E0 = LVL_E * np.exp(_norm(L0_SD, N))

rI = np.clip(R_I_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rE = np.clip(R_E_MU + _norm(R_SD, N), -R_CLIP, R_CLIP)
rinf = R_INF_MU + _norm(R_INF_SD, N)

cp_on = RNG.random(N) < P_CP
cp_branch = RNG.choice(3, N, p=CP_BRANCH_P)
cp_week = RNG.uniform(0.0, D1 / 7.0, N)
dI = np.where(cp_on, np.array(CP_DI)[cp_branch], 0.0)
dE = np.where(cp_on, np.array(CP_DE)[cp_branch], 0.0)

NW = 5
eps = _norm(RW_SD, (NW, N))
TW = (DAYS - 0.5) / 7.0


def drift_path(r0, dcp):
    """cumulative log drift at the MIDDLE of each day, per path."""
    out = np.zeros((DAYS.size, N), dtype=np.float32)
    cum = np.zeros(N)
    prev_t = 0.0
    r_cur = r0.copy()
    for i, t in enumerate(TW):
        if t <= 0:
            out[i] = (r0 * t).astype(np.float32)
            continue
        dtw = t - prev_t
        decay = R_PHI ** dtw
        wk_i = min(int(t), NW - 1)
        r_new = rinf + (r_cur - rinf) * decay + eps[wk_i] * math.sqrt(dtw)
        r_eff = 0.5 * (r_cur + r_new) + np.where(t >= cp_week, dcp, 0.0)
        cum = cum + np.clip(r_eff, -R_CLIP, R_CLIP) * dtw
        out[i] = cum.astype(np.float32)
        r_cur = r_new
        prev_t = t
    return out


GI = drift_path(rI, dI)
GE = drift_path(rE, dE)
lamC = (I0 * np.exp(GI.astype(np.float64))) + (E0 * np.exp(GE.astype(np.float64)))
lamC = lamC.astype(np.float32)
del GI, GE

# ascertainment random walks (persistent; sd grows as sqrt(t))
zc = _norm(1.0, (DAYS.size, N)).astype(np.float32)
zd = _norm(1.0, (DAYS.size, N)).astype(np.float32)
ascC = np.ones((DAYS.size, N), dtype=np.float32)
ascD = np.ones((DAYS.size, N), dtype=np.float32)
accC = np.zeros(N, dtype=np.float32)
accD = np.zeros(N, dtype=np.float32)
step = math.sqrt(1.0 / 7.0)
for i, d in enumerate(DAYS):
    if d > 0:
        accC = accC + zc[i] * (ASC_SIG * step)
        accD = accD + zd[i] * (ASC_D_SIG * step)
    ascC[i] = np.exp(accC)
    ascD[i] = np.exp(accD)
del zc, zd

rho0 = RHO0 * np.exp(_norm(RHO0_SD, N))
rho_drift = RHO_DRIFT_MU + _norm(RHO_DRIFT_SD, N)

K = lamC[idx[0]] / lamC[idx[-LAG_D]]        # per-path renormaliser: lamD(0) = rho0*lamC(0)

# ---- block sums of the FORWARD days -----------------------------------------
blkC = np.zeros((4, N))
blkD = np.zeros((4, N))
for k in range(4):
    lo = 1 + 7 * k
    for d in range(lo, lo + FWD_LEN[k]):
        i = idx[d]
        blkC[k] += lamC[i] * ascC[i]
        rho = np.clip(rho0 * np.exp(rho_drift * (d - 0.5) / 7.0), RHO_FLOOR, RHO_CAP)
        blkD[k] += rho * lamC[idx[d - LAG_D]] * K * ascD[i]

# assert the death anchor identity holds exactly at day 0
_rho0eff = np.clip(rho0, RHO_FLOOR, RHO_CAP)
assert np.allclose(_rho0eff * lamC[idx[-LAG_D]] * K, _rho0eff * lamC[idx[0]], rtol=1e-5)

daily_mean_C = blkC / np.array(FWD_LEN)[:, None]
daily_mean_D = blkD / np.array(FWD_LEN)[:, None]
del lamC, ascC, ascD

# ============================================================================
# 4.  BLOCK OBSERVATION LAYER
# ============================================================================
def observe(blk, daily_mean, sig, p_dump, hol_mult, bridge, kis_add):
    """Apply the reported-series observation layer to the four forward blocks and add the
    already-observed 26-27 December bridge to block 0.  Mass is MOVED between blocks, never
    destroyed, except where it leaves the window past +4."""
    b = blk.copy()

    # (a) New Year displacement out of block 0, and the Christmas backlog carried INTO it
    hol = RNG.random(N) < P_HOL
    f1 = np.where(hol, RNG.uniform(HOL1_LO, HOL1_HI, N) * hol_mult, 0.0)
    m1 = b[0] * f1
    b[0] -= m1
    b[1] += HOL_TO_1 * m1
    b[2] += HOL_TO_2 * m1
    xin = ((RNG.random(N) < P_XMAS_IN) * RNG.uniform(XMAS_IN_LO, XMAS_IN_HI, N)
           * hol_mult * daily_mean[0] * 7)
    b[0] += xin

    # (b) deferral between consecutive blocks, with a matched carry-IN into block 0
    carry_in = (RNG.random(N) < P_DEFER) * RNG.uniform(DEFER_LO, DEFER_HI, N) * daily_mean[0] * 7
    out_prev = carry_in
    for k in range(4):
        b[k] += out_prev
        f = (RNG.random(N) < P_DEFER) * RNG.uniform(DEFER_LO, DEFER_HI, N)
        out_prev = b[k] * f
        b[k] -= out_prev
    # out_prev past +4 leaves the window

    # (c) retrospective additions / backlog dumps
    for k in range(4):
        up = (RNG.random(N) < p_dump) * RNG.uniform(DUMP_LO, DUMP_HI, N)
        b[k] *= (1.0 + up)

    # (d) a missing publication day inside a block, carried to the next block
    moved = np.zeros(N)
    for k in range(4):
        b[k] += moved
        lost = (RNG.random(N) < P_MISS[k]) * RNG.uniform(MISS_LO, MISS_HI, N) * daily_mean[k]
        lost = np.minimum(lost, b[k])
        b[k] -= lost
        moved = lost

    # (e) one-off block noise
    for k in range(4):
        s = sig * math.sqrt(7.0 / FWD_LEN[k])
        b[k] *= np.exp(RNG.normal(0.0, s, N) - 0.5 * s ** 2)

    # (f) the Kisangani (Kisanga island) cluster branch
    for k in range(4):
        b[k] += kis_add[k]

    # (g) the already-observed 26-27 December days are part of the +1 block
    b[0] += bridge * np.exp(RNG.normal(0.0, BRIDGE_SD, N) - 0.5 * BRIDGE_SD ** 2)
    return np.maximum(b, 0.0)


kis_on = RNG.random(N) < P_KIS
kis_blk = RNG.choice(4, N, p=KIS_BLOCK_P)
kis_d = np.where(kis_on, RNG.uniform(KIS_D_LO, KIS_D_HI, N), 0.0)
kis_c = kis_d / RNG.uniform(KIS_RATIO_LO, KIS_RATIO_HI, N)
kisC = [np.where(kis_blk == k, kis_c, 0.0) for k in range(4)]
kisD = [np.where(kis_blk == k, kis_d, 0.0) for k in range(4)]

newC = observe(blkC, daily_mean_C, SIG_C, P_DUMP_C, 1.0, BRIDGE_C, kisC)
newD = observe(blkD, daily_mean_D, SIG_D, P_DUMP_D, HOL_D_MULT, BRIDGE_D, kisD)

cumC = ANCHOR_C + np.cumsum(newC, axis=0)
cumD = ANCHOR_D + np.cumsum(newD, axis=0)

# ============================================================================
# 5.  NUMBERS CSV
# ============================================================================
def qrow(arr):
    return [str(int(round(v))) for v in np.percentile(arr, QLEVELS)]


(OUT / "numbers").mkdir(parents=True, exist_ok=True)
num_rows = []
for metric, new, cum in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for typ, src in (("new", new), ("cumulative", cum)):
        for k in range(4):
            num_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             str(DAYS_FROM_ANCHOR[k]), COUNTRY, metric, typ,
                             f"+{k+1}", HORIZONS[k].isoformat()] + qrow(src[k]))
NUM_HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
              "horizon_date," + ",".join(QNAMES))
with open(OUT / "numbers" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(NUM_HEADER.split(","))
    w.writerows(num_rows)

# ---- internal consistency ---------------------------------------------------
for k in range(4):
    qn = np.percentile(newC[k], QLEVELS)
    qc = np.percentile(cumC[k], QLEVELS)
    assert (qc >= ANCHOR_C - 1e-9).all()
    if k == 0:
        assert np.allclose(qc, ANCHOR_C + qn, atol=1.0)
for k in range(1, 4):
    assert (np.percentile(cumC[k], QLEVELS) >= np.percentile(cumC[k - 1], QLEVELS) - 1e-6).all()
    assert (np.percentile(cumD[k], QLEVELS) >= np.percentile(cumD[k - 1], QLEVELS) - 1e-6).all()

# ============================================================================
# 6.  TURNING POINTS   (classified on the SAME paths as section 5)
# ============================================================================
# central latent weekly flow, no changepoint, no noise, no reporting layer
def central_weekly():
    r_i, r_e, rinf0 = R_I_MU, R_E_MU, R_INF_MU
    wi, we = LVL_I * 7, LVL_E * 7
    out = [wi + we]
    for _ in range(4):
        r_i_new = rinf0 + (r_i - rinf0) * R_PHI
        r_e_new = rinf0 + (r_e - rinf0) * R_PHI
        wi *= math.exp(0.5 * (r_i + r_i_new))
        we *= math.exp(0.5 * (r_e + r_e_new))
        r_i, r_e = r_i_new, r_e_new
        out.append(wi + we)
    return out


CW = central_weekly()
C_CASES = math.log(CW[4] / CW[0]) / 4.0
C_DEATHS = C_CASES + RHO_DRIFT_MU
REF_C, REF_D = LEVEL_C, RHO0 * LEVEL_C

tp_rows = []
tp_prob = {}
for metric, new, C, REF in (("cases", newC, C_CASES, REF_C),
                            ("deaths", newD, C_DEATHS, REF_D)):
    for k in range(4):
        wk = new[k] * 7.0 / BLOCK_LEN[k]
        lg = np.log(np.maximum(wk, 1e-9) / REF) / (DAYS_FROM_ANCHOR[k] / 7.0)
        cont = np.abs(lg - C) <= TP_DELTA
        plat = (~cont) & (np.abs(lg) <= TP_DELTA)
        peak = (~cont) & (~plat) & (lg < C)
        reac = (~cont) & (~plat) & (lg >= C)
        assert np.all(cont.astype(int) + plat + peak + reac == 1)
        p = dict(continued_trend=cont.mean(), plateau=plat.mean(),
                 peak_decline=peak.mean(), reacceleration=reac.mean())
        p["any_substantial_change"] = p["plateau"] + p["peak_decline"] + p["reacceleration"]
        # round to 2 dp so the written numbers satisfy the identities exactly
        r = {kk: round(v, 2) for kk, v in p.items()}
        r["any_substantial_change"] = round(r["plateau"] + r["peak_decline"]
                                            + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - r["any_substantial_change"], 2)
        tp_prob[(metric, k)] = (p, r)
        for ev in ("continued_trend", "any_substantial_change", "plateau",
                   "peak_decline", "reacceleration"):
            tp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            str(DAYS_FROM_ANCHOR[k]), COUNTRY, metric, ev,
                            f"+{k+1}", HORIZONS[k].isoformat(), f"{r[ev]:.2f}"])

(OUT / "turning_points").mkdir(parents=True, exist_ok=True)
TP_HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
             "horizon_date,probability")
with open(OUT / "turning_points" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(TP_HEADER.split(","))
    w.writerows(tp_rows)

# ============================================================================
# 7.  SPILLOVER
# ============================================================================
def lognormal_from_quantiles(med, lo, hi):
    s = (math.log(hi) - math.log(lo)) / (2 * 1.6448536269514722)
    return math.log(med), s


mu_p, sd_p = lognormal_from_quantiles(PRIOR_MED, PRIOR_LO, PRIOR_HI)

# "anchor-week equivalents" of zero: each elapsed week since Uganda's last confirmed case,
# weighted by that week's DRC confirmed-case flow relative to the OBS_END week.  The weekly
# flows are read straight off the reference CSV data/processed/DRC_numerical_data_daily.csv
# (forward-filled where a day is blank, and with the in-repo sitrep fill at OBS_END), so no
# current-outbreak figure here is typed in by hand.
def _read_cumulative_cases():
    path = REPO / "data" / "processed" / "DRC_numerical_data_daily.csv"
    vals = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            v = r["national_cumulative_confirmed_cases"]
            if v not in (None, ""):
                vals[dt.date.fromisoformat(r["date"])] = int(v)
    vals[OBS_END] = OBS_C            # the in-repo sitrep fill for 2026-12-27
    return vals


_CUM = _read_cumulative_cases()
_CUM_DATES = sorted(_CUM)


def _cum_at(d):
    """last published cumulative on or before d"""
    lo = [x for x in _CUM_DATES if x <= d]
    return _CUM[lo[-1]] if lo else _CUM[_CUM_DATES[0]]


def _week_flow(end):
    return _cum_at(end) - _cum_at(end - dt.timedelta(days=7))


anchor_weeks, _d = 0.0, OBS_END
while _d - dt.timedelta(days=7) >= LAST_NEIGHBOUR_CASE:
    anchor_weeks += _week_flow(_d) / float(_week_flow(OBS_END))
    _d -= dt.timedelta(days=7)
_tail = (_d - LAST_NEIGHBOUR_CASE).days
if _tail > 0:
    anchor_weeks += (_tail / 7.0) * (_week_flow(_d) / float(_week_flow(OBS_END)))
assert abs(_week_flow(OBS_END) - LEVEL_C) < 1e-9

# posterior mean of a Poisson rate with 0 events in `anchor_weeks` exposure under the
# lognormal prior.  On a LOG-spaced grid the measure dlambda is proportional to lambda, which
# cancels the 1/lambda of the lognormal density, so the weight is exp(-z^2/2) alone.
grid = np.exp(np.linspace(math.log(1e-4), math.log(3.0), 8000))
post = np.exp(-0.5 * ((np.log(grid) - mu_p) / sd_p) ** 2) * np.exp(-grid * anchor_weeks)
LAM_A = float((grid * post).sum() / post.sum())
LAM_B = PRESENCE_RATE * P_PRESENCE_TO_CONFIRMED * OTHER_NEIGHBOUR_UPLIFT
LAM_ANY = W_ZERO_RECORD * LAM_A + (1 - W_ZERO_RECORD) * LAM_B

expo = {}
for nb, (wts, mult, _q) in CORRIDOR.items():
    expo[nb] = mult * sum(wt * PROV_FLOW[p] for p, wt in wts.items())
share = {nb: expo[nb] ** EXPO_POW for nb in CORRIDOR}
tot = sum(share.values())
share = {nb: v / tot for nb, v in share.items()}
lam_nb = {nb: LAM_ANY * share[nb] for nb in CORRIDOR}

# the hazard is scaled day by day by the SAME simulated national trajectory as sections 5-6
traj = np.array([CW[0]] + CW[1:]) / CW[0]          # central weekly multiplier by week
WIN_DAYS = [(h - CUTOFF.date()).days for h in HORIZONS]     # 5, 12, 19, 26
assert WIN_DAYS == [5, 12, 19, 26]

M = np.exp(RNG.normal(0.0, FRAILTY_SD, N_SP) - 0.5 * FRAILTY_SD ** 2)
p_imp, p_loc = {}, {}
H = {nb: np.zeros(N_SP) for nb in CORRIDOR}
HL = {nb: np.zeros(N_SP) for nb in CORRIDOR}
idio = {nb: np.exp(RNG.normal(0.0, IDIO_SD, N_SP) - 0.5 * IDIO_SD ** 2) for nb in CORRIDOR}
cur = {nb: np.zeros(N_SP) for nb in CORRIDOR}
curL = {nb: np.zeros(N_SP) for nb in CORRIDOR}
# deterministic per-day weights: w_imp[d] = importation hazard share of day d (relative to
# lam/7), w_loc[d] = share of the LOCAL hazard that has materialised by day d, obtained by
# convolving the importation hazard with the gamma import->local-confirmation lag.
_lagF = gamma_cdf_days = None


def _gamma_cdf_scalar(x, mean, sd):
    k = (mean / sd) ** 2
    theta = sd ** 2 / mean
    # regularised lower incomplete gamma by simple series (x is small here)
    xx = max(x, 0.0) / theta
    if xx <= 0:
        return 0.0
    ap, s, dl = k, 1.0 / k, 1.0 / k
    for _ in range(600):
        ap += 1.0
        dl *= xx / ap
        s += dl
        if abs(dl) < abs(s) * 1e-14:
            break
    return min(max(s * math.exp(-xx + k * math.log(xx) - math.lgamma(k)), 0.0), 1.0)


LAGF = [_gamma_cdf_scalar(t, LOCAL_LAG_MEAN, LOCAL_LAG_SD) for t in range(0, WIN_DAYS[-1] + 2)]
for day in range(1, WIN_DAYS[-1] + 1):
    wk = min(int((day - 1) / 7.0), 4)
    scale = traj[wk] ** TRAJ_POW
    # local hazard accrued on `day` = sum over importation days s<=day of (hazard on s) x
    # (probability the lag is exactly day-s), i.e. the increment of the convolution.
    loc_w = 0.0
    for s in range(1, day + 1):
        sc = traj[min(int((s - 1) / 7.0), 4)] ** TRAJ_POW
        loc_w += sc * (LAGF[day - s + 1] - LAGF[day - s])
    for nb, (_wts, _m, qloc) in CORRIDOR.items():
        cur[nb] = cur[nb] + lam_nb[nb] / 7.0 * scale * M * idio[nb]
        curL[nb] = curL[nb] + lam_nb[nb] / 7.0 * loc_w * M * idio[nb] * qloc
    if day in WIN_DAYS:
        k = WIN_DAYS.index(day)
        for nb in CORRIDOR:
            p_imp[(nb, k)] = float((1 - np.exp(-cur[nb])).mean())
            p_loc[(nb, k)] = float((1 - np.exp(-curL[nb])).mean())
        tot_i = sum(cur[nb] for nb in CORRIDOR)
        tot_l = sum(curL[nb] for nb in CORRIDOR)
        p_imp[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_i)).mean())
        p_loc[("ANY_NEIGHBOUR", k)] = float((1 - np.exp(-tot_l)).mean())

# round, enforce monotonicity, local<=imported and the Frechet bounds ON THE ROUNDED VALUES
for nb in list(CORRIDOR) + ["ANY_NEIGHBOUR"]:
    for dct in (p_imp, p_loc):
        run = 0.0
        for k in range(4):
            run = max(run, round(dct[(nb, k)], 3))
            dct[(nb, k)] = run
for nb in CORRIDOR:
    for k in range(4):
        p_loc[(nb, k)] = min(p_loc[(nb, k)], p_imp[(nb, k)])
for dct in (p_imp, p_loc):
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
sp_rows = []
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for ev, dct in (("imported_case", p_imp), ("local_transmission", p_loc)):
        for k in range(4):
            sp_rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                            str(DAYS_FROM_ANCHOR[k]), COUNTRY, nb, ev,
                            f"+{k+1}", HORIZONS[k].isoformat(), f"{dct[(nb, k)]:.3f}"])
SP_HEADER = ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
             "event,horizon,horizon_date,probability")
with open(OUT / "spread" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(SP_HEADER.split(","))
    w.writerows(sp_rows)

# ============================================================================
# 8.  UNDERREPORTING  (present-state nowcast at the anchor)
# ============================================================================
NU = 400_000


def logitnorm(med, sig, n):
    z = math.log(med / (1 - med)) + RNG.normal(0.0, sig, n)
    return 1.0 / (1.0 + np.exp(-z))


cfr_true = logitnorm(CFR_TRUE_MED, CFR_TRUE_SIG, NU)
rho_D = logitnorm(RHO_D_MED, RHO_D_SIG, NU)
cfr_obs = CFR_OBS * np.exp(RNG.normal(0.0, CFR_OBS_CV, NU) - 0.5 * CFR_OBS_CV ** 2)
rho_C = rho_D * cfr_true / cfr_obs * math.exp(RHO_C_TILT) \
    * np.exp(RNG.normal(0.0, RHO_C_EXTRA, NU) - 0.5 * RHO_C_EXTRA ** 2)
rho_C = np.clip(rho_C, 1e-4, 1.0)
rho_D = np.clip(rho_D, 1e-4, 1.0)
assert 0.5048 < CFR_OBS < 0.6430      # published cumulative < CFR_OBS < outcome-known ceiling

(OUT / "underreporting").mkdir(parents=True, exist_ok=True)
ur_rows = []
UR_MED = {}
for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
    q = np.percentile(rr, QLEVELS)
    UR_MED[metric] = round(float(q[9]), 3)
    base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(), COUNTRY, metric]
    rr3 = [round(float(v), 3) for v in q]
    ur_rows.append(base + ["reporting_rate"] + [f"{v:.3f}" for v in rr3])
    ur_rows.append(base + ["underreporting_rate"] + [f"{1 - v:.3f}" for v in rr3[::-1]])
    ur_rows.append(base + ["underreporting_factor"] + [f"{1 / v:.2f}" for v in rr3[::-1]])
UR_HEADER = ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QNAMES))
with open(OUT / "underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(UR_HEADER.split(","))
    w.writerows(ur_rows)

# ============================================================================
# 9.  LATE REPORTING (recent-week backfill)
# ============================================================================
def gamma_cdf(x, mean, sd):
    k = (mean / sd) ** 2
    theta = sd ** 2 / mean
    from math import lgamma
    x = np.maximum(np.asarray(x, dtype=float) / theta, 0.0)
    # regularised lower incomplete gamma P(k, x) by series / continued fraction
    out = np.zeros_like(x)
    small = x < k + 1.0
    xs = x[small]
    if xs.size:
        ap = k
        s = np.ones_like(xs) / k
        dl = s.copy()
        for _ in range(300):
            ap += 1.0
            dl = dl * xs / ap
            s = s + dl
            if np.all(np.abs(dl) < np.abs(s) * 1e-12):
                break
        out[small] = s * np.exp(-xs + k * np.log(np.maximum(xs, 1e-300)) - lgamma(k))
    xl = x[~small]
    if xl.size:
        b = xl + 1.0 - k
        c = np.full_like(xl, 1e300)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 400):
            an = -i * (i - k)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < 1e-300, 1e-300, d)
            c = b + an / c
            c = np.where(np.abs(c) < 1e-300, 1e-300, c)
            d = 1.0 / d
            de = d * c
            h = h * de
            if np.all(np.abs(de - 1.0) < 1e-12):
                break
        q = np.exp(-xl + k * np.log(np.maximum(xl, 1e-300)) - lgamma(k)) * h
        out[~small] = 1.0 - q
    return np.clip(out, 0.0, 1.0)


def cohort_fracs(n, pm_share, m1, s1, m2, s2, admin_share, scen_sig):
    """Share of the cohort reported by the END of cohort day T.
    Cohort day 0 = 2026-12-21 ... day 6 = 2026-12-27 = current_week_ending.  A member's
    primary event (onset, or date of death) sits at the MIDDLE of its day; the observation
    point is the END of day T.  Reporting TIME runs on an effective clock that is compressed
    over the Christmas segment (cohort days 4-8, CERTAIN) and, on holiday scenarios, over the
    New Year segment (cohort days 10-15)."""
    scale = np.exp(RNG.normal(0.0, scen_sig, n) - 0.5 * scen_sig ** 2)
    drag = RNG.random(n) < P_DRAG
    scale = scale * np.where(drag, 1.0 + RNG.uniform(DRAG_LO, DRAG_HI, n), 1.0)
    hol = RNG.random(n) < P_HOL
    f2 = np.where(hol, RNG.uniform(LR_C2_LO, LR_C2_HI, n), 1.0)
    f1 = RNG.uniform(LR_C1_LO, LR_C1_HI, n)          # CERTAIN; only its size is uncertain

    def eff(x):
        a = min(max(x, 0.0), LR_C1_START)
        b = min(max(x - LR_C1_START, 0.0), LR_C1_END - LR_C1_START) * f1
        c = min(max(x - LR_C1_END, 0.0), LR_C2_START - LR_C1_END)
        d = min(max(x - LR_C2_START, 0.0), LR_C2_END - LR_C2_START) * f2
        e = max(x - LR_C2_END, 0.0)
        return a + b + c + d + e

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
LR_HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
             "horizon_week_ending," + ",".join(QNAMES))
with open(OUT / "future_underreporting" / TAG, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(LR_HEADER.split(","))
    w.writerows(lr_rows)

# ============================================================================
# 10.  CONSOLE REPORT  (everything the reasoning file quotes)
# ============================================================================
print("=" * 78)
print("COMBINED FORECAST  forecast_date %s   anchor %s  (%d cases / %d deaths)"
      % (FORECAST_DATE, ANCHOR_DATE, ANCHOR_C, ANCHOR_D))
print("observed bridge 26-27 Dec (in-repo sitrep fill): +%d cases / +%d deaths  -> %d / %d"
      % (BRIDGE_C, BRIDGE_D, OBS_C, OBS_D))
print("=" * 78)

print("\n--- 1. NUMBERS (medians and 90%% intervals) ---")
for metric, new, cum in (("cases", newC, cumC), ("deaths", newD, cumD)):
    for k in range(4):
        qn = np.percentile(new[k], [5, 50, 95])
        qc = np.percentile(cum[k], [5, 50, 95])
        print("  %-6s +%d %s (%d d): new %6.0f [%5.0f-%6.0f]   cum %7.0f [%7.0f-%7.0f]"
              % (metric, k + 1, HORIZONS[k], BLOCK_LEN[k], qn[1], qn[0], qn[2],
                 qc[1], qc[0], qc[2]))
print("  weekly-equivalent median case flow: %s"
      % [round(float(np.percentile(newC[k], 50)) * 7 / BLOCK_LEN[k], 1) for k in range(4)])
print("  weekly-equivalent median death flow: %s"
      % [round(float(np.percentile(newD[k], 50)) * 7 / BLOCK_LEN[k], 1) for k in range(4)])
print("  implied reported death/case on the medians: %s"
      % [round(float(np.percentile(newD[k], 50)) / float(np.percentile(newC[k], 50)), 3)
         for k in range(4)])
for metric, new in (("cases", newC), ("deaths", newD)):
    wd = [100 * (np.percentile(new[k], 95) - np.percentile(new[k], 5))
          / np.percentile(new[k], 50) for k in range(4)]
    print("  %-6s 90%% width as %% of median, new: %s" % (metric, [round(v, 1) for v in wd]))
print("  central latent weekly flow (no changepoint, no reporting layer): %s"
      % [round(v, 1) for v in CW])
print("  central weekly rate C_cases = %+.5f/wk (Rt proxy %.3f);  C_deaths = %+.5f/wk"
      % (C_CASES, math.exp(2 * C_CASES), C_DEATHS))

print("\n  scenario placement in the written +1 (9-day) case distribution:")
for name, wkly in (("flat at the last week (432/wk)", 432.0),
                   ("flat at the 2-week mean (431.5/wk)", 431.5),
                   ("flat at the 4-week mean (443.8/wk)", 443.75),
                   ("flat at the notified-only level (398/wk)", 398.0),
                   ("continue the 4-wk fit -2.90%/wk", 432.0 * math.exp(-0.0290 * 9 / 7))):
    # the +1 block is the 2 already-observed days plus 7 forward days, so a "flat at W per
    # week" scenario implies a block of BRIDGE + W
    blk = BRIDGE_C + wkly
    print("    %-42s -> %6.0f  pct %5.1f" % (name, blk, 100 * (newC[0] < blk).mean()))

print("\n--- 2. TURNING POINTS ---")
for metric in ("cases", "deaths"):
    for k in range(4):
        p, r = tp_prob[(metric, k)]
        print("  %-6s +%d  cont %.2f | any %.2f = plat %.2f + peak %.2f + reacc %.2f"
              % (metric, k + 1, r["continued_trend"], r["any_substantial_change"],
                 r["plateau"], r["peak_decline"], r["reacceleration"]))
print("  continued_trend band, cases : lg in [%+.4f, %+.4f];  plateau sliver (%+.4f, %+.4f]"
      % (C_CASES - TP_DELTA, C_CASES + TP_DELTA, C_CASES + TP_DELTA, TP_DELTA))
print("  continued_trend band, deaths: lg in [%+.4f, %+.4f];  plateau sliver (%+.4f, %+.4f]"
      % (C_DEATHS - TP_DELTA, C_DEATHS + TP_DELTA, C_DEATHS + TP_DELTA, TP_DELTA))
print("  peak_decline boundary read off the Numbers distribution:")
for metric, new, C, REF in (("cases", newC, C_CASES, REF_C), ("deaths", newD, C_DEATHS, REF_D)):
    for k in range(4):
        bnd = REF * math.exp((C - TP_DELTA) * DAYS_FROM_ANCHOR[k] / 7.0) * BLOCK_LEN[k] / 7.0
        print("    %-6s +%d block boundary %7.1f -> mass below %.3f (written %.2f)"
              % (metric, k + 1, bnd, (new[k] < bnd).mean(),
                 tp_prob[(metric, k)][1]["peak_decline"]))

print("\n--- 3. SPILLOVER ---")
print("  anchor-week equivalents of zero since %s : %.2f" % (LAST_NEIGHBOUR_CASE, anchor_weeks))
print("  LAM_A %.5f/wk  LAM_B %.5f/wk  LAM_ANY %.5f/wk" % (LAM_A, LAM_B, LAM_ANY))
for nb in sorted(CORRIDOR, key=lambda x: -expo[x]):
    print("  %-26s E=%7.2f share=%.4f lam=%.5f/wk  imported %s  local +4 %.3f"
          % (nb, expo[nb], share[nb], lam_nb[nb],
             [round(p_imp[(nb, k)], 3) for k in range(4)], p_loc[(nb, 3)]))
print("  ANY_NEIGHBOUR imported %s" % [round(p_imp[("ANY_NEIGHBOUR", k)], 3) for k in range(4)])
print("  ANY_NEIGHBOUR local    %s" % [round(p_loc[("ANY_NEIGHBOUR", k)], 3) for k in range(4)])
for k in range(4):
    mx = max(p_imp[(nb, k)] for nb in CORRIDOR)
    sm = sum(p_imp[(nb, k)] for nb in CORRIDOR)
    print("    +%d imported bounds: %.3f <= %.3f <= %.3f"
          % (k + 1, mx, p_imp[("ANY_NEIGHBOUR", k)], min(1.0, sm)))

print("\n--- 4. UNDERREPORTING ---")
for metric, rr in (("cases", rho_C), ("deaths", rho_D)):
    q = np.percentile(rr, [5, 25, 50, 75, 95])
    print("  %-6s reporting_rate  median %.3f  50%% [%.3f, %.3f]  90%% [%.3f, %.3f]"
          % (metric, q[2], q[1], q[3], q[0], q[4]))
print("  implied CFR_true on the medians = CFR_OBS * rho_C / rho_D = %.3f * %.3f / %.3f = %.4f"
      % (CFR_OBS, UR_MED["cases"], UR_MED["deaths"],
         CFR_OBS * UR_MED["cases"] / UR_MED["deaths"]))
print("  implied TRUE cumulative to the anchor: %.0f cases, %.0f deaths (reported %d / %d)"
      % (ANCHOR_C / UR_MED["cases"], ANCHOR_D / UR_MED["deaths"], ANCHOR_C, ANCHOR_D))

print("\n--- 5. LATE REPORTING (cohort 2026-12-21 .. 2026-12-27) ---")
for metric, unrep, late, still in (("cases", unrepC, lateC, stillC),
                                   ("deaths", unrepD, lateD, stillD)):
    print("  %-6s unreported_this_week %.3f | late %s | still %s"
          % (metric, np.median(unrep), [round(float(np.median(v)), 3) for v in late],
             [round(float(np.median(v)), 3) for v in still]))
    s = float(np.median(unrep))
    print("         identity on the written medians: %.3f vs sum %.3f"
          % (s, sum(float(np.median(v)) for v in late) + float(np.median(still[3]))))
print("  share of the cohort's TRUE cases reported by +k = reporting_rate x (1 - still_+k):")
for metric, still, rr in (("cases", stillC, UR_MED["cases"]),
                          ("deaths", stillD, UR_MED["deaths"])):
    print("    %-6s %s" % (metric, [round(rr * (1 - float(np.median(v))), 3) for v in still]))

print("\nWritten:")
for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    print("  %s" % (OUT / sub / TAG))
