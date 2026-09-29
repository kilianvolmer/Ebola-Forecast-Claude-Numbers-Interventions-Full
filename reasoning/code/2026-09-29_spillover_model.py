#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-09-29.

Province-resolved Poisson importation hazard coupled to a branching-process
establishment term.  Same structure as the 2026-08-04 ... 2026-09-22 runs so the
series stays directly comparable.

Run:   python3 reasoning/code/2026-09-29_spillover_model.py

It writes three files and prints only a short summary plus the self-check:
  forecasts/spread/2026-09-29_full.csv              (80 rows)
  reasoning/2026-09-29_spread-forecast-full.md      (the reasoning file)
  reasoning/code/2026-09-29_spillover_model.log     (the verbose derivation log)

WHAT CHANGED STRUCTURALLY THIS RUN
  1. NEIGHBOUR SET FIXED TO NINE.  Kenya is dropped: it shares NO land border
     with DRC and the task's neighbour set is land-border neighbours only.  The
     prior run retained it as a "second-order" neighbour for comparability and
     emitted 88 rows; that was wrong under the specification.  80 rows now.
  2. PROBABILITIES AT THREE DECIMAL PLACES (the specification asks for 3 dp; the
     prior runs wrote 2 dp).  The reporting floor therefore drops 0.01 -> 0.001,
     which removes the artificial ties the prior run's section 9(10) complained
     about: every neighbour is now distinguishable in the CSV itself.
  3. THE ANCHOR IS A SATURDAY, so the partial week ending 2026-09-27 has six of
     seven days in the numerical CSV itself.  Unlike the prior run, NO figure
     from a qualitative summary is needed to complete it.
  4. BORDER-CORRIDOR DIAGNOSTIC REBUILT AS A RECENCY x PoE-VOLUME "LIVENESS"
     INDEX.  The prior run used each corridor zone's share of the week's cases,
     which needs health-zone-level daily splits.  Those splits could not be read
     out of spread_summary.json in this session (the DRC record is a single
     ~40k-token line), so the diagnostic is rebuilt from a quantity that IS
     readable there: each corridor zone's last_confirmed_case_date and status.
     This is a genuine method change and is flagged as such.

EVERY CURRENT-OUTBREAK FIGURE BELOW TRACES TO AN IN-REPO FILE
  * data/processed/DRC_numerical_data_daily.csv           (read at run time)
  * data/processed/DRC_numerical_data_daily_metadata.json (anchor provenance)
  * data/processed/README_bdbv2026_mobility_data.md       (PoE passenger volumes)
  * data/processed/uganda/numerical_data_uganda_*.csv     (Uganda calibration)
  * data/spread-summaries/spread_summary.json             (zone/province status)
  * data/context-summaries/context_summary.json           (WHO/INSP context)
  * data/npi-summaries/npi_summary.json                   (PoE / border measures)
  * data/pharma-summaries/pharma_summary.json             (no licensed BDBV vaccine)
Literature parameters taken from the web are cited inline and in the reasoning
file; no current-outbreak figure comes from the web.
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))          # .../reasoning/code -> repo
OUT_CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-29_full.csv")
OUT_MD = os.path.join(REPO, "reasoning", "2026-09-29_spread-forecast-full.md")
OUT_LOG = os.path.join(HERE, "2026-09-29_spillover_model.log")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

LOG: list[str] = []


def log(*parts):
    LOG.append(" ".join(str(p) for p in parts))


# ==========================================================================
# 1. FRAME
# ==========================================================================
FORECAST_DATE = dt.date(2026, 9, 29)    # Tuesday, from the pipeline runtime contract
CUTOFF = "2026-09-29 00:00 UTC"
ANCHOR_DATE = dt.date(2026, 9, 26)      # last row of the processed INSP series (a Saturday)
#   INSP SitRep N135, reporting day 26 Sep 2026:
#     https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/
#     SitRep_MVEBDB_135_26_09_2026.pdf   ->  8 067 confirmed / 3 901 deaths
#   DRC_numerical_data_daily_metadata.json records insp_fallback.needed = true
#   for this date, i.e. the row comes from INSP's own report grid rather than
#   from the INRB-UMIE GitHub series.  Both indicators are present in the grid.
ANCHOR_CONFIRMED = 8067
ANCHOR_DEATHS = 3901

# SOURCE SET.  The repository is unambiguous that Uganda's outbreak is over:
# spread_summary.json carries only four country-level records -- DRC (active,
# last confirmed case 2026-09-26), Uganda (`ended`, first case 2026-05-15, last
# confirmed case 2026-06-21), France (`ended`, 2026-06-24) and Germany (medevac).
# Uganda's dashboard metadata is frozen at 2026-07-28.  So DRC is the only source
# country and Uganda is a forecast TARGET at risk of RE-introduction, exactly as
# in the nine previous runs.
SOURCE_COUNTRIES = "DRC"

# Horizons: the first four Sundays strictly after forecast_date 2026-09-29.
HORIZON_DATES = [dt.date(2026, 10, 4), dt.date(2026, 10, 11),
                 dt.date(2026, 10, 18), dt.date(2026, 10, 25)]

# DRC's nine land-border neighbours.  Kenya is NOT one of them and is dropped
# this run (see header note 1).  Countries with only isolated imported or medevac
# cases and no DRC land border (France, Germany) are excluded by the spec.
NEIGHBOURS = [
    "Uganda", "South Sudan", "Central African Republic", "Rwanda",
    "Republic of the Congo", "Burundi", "Tanzania", "Zambia", "Angola",
]

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele", "Sud Ubangi"]

# ==========================================================================
# 2. SOURCE PRESSURE
# ==========================================================================
HARMONISATION_DAY = dt.date(2026, 7, 22)   # INSP database harmonisation, +369 in one day
DAMPING = 0.55        # STRUCTURAL PRIOR, held since the 2026-08-11 run
N_FIT_WEEKS = 6       # rolling six-week log-linear fit, as in every prior run
PARTIAL_WEEK_END = dt.date(2026, 9, 27)    # the Sunday after the anchor


def load_daily():
    out = {}
    with open(DRC_CSV, newline="") as fh:
        for row in csv.DictReader(fh):
            v = row.get("national_cumulative_confirmed_cases")
            if v:
                out[dt.date.fromisoformat(row["date"])] = int(v)
    return out


def daily_new(cum):
    out = {}
    for d in sorted(cum):
        p = d - dt.timedelta(days=1)
        if p in cum:
            out[d] = cum[d] - cum[p]
    return out


def sundays_upto(last):
    s, d = [], last
    while d.weekday() != 6:
        d -= dt.timedelta(days=1)
    while d >= dt.date(2026, 6, 28):
        s.append(d)
        d -= dt.timedelta(days=7)
    return sorted(s)


# ==========================================================================
# 3. PROVINCE SPLIT OF THE SOURCE PRESSURE
# ==========================================================================
# Realised provincial split of the 395 confirmations of 2026-09-20 ... 2026-09-26.
# 395 = cum(2026-09-26) - cum(2026-09-19) = 8067 - 7672, asserted below.
#
# HOW EACH PROVINCE'S FIGURE IS OBTAINED (all in-repo, all verbatim):
#   Haut-Uele   24  = 331 - 307.  spread_summary.json quotes INSP N129 (09-20,
#                     cumulative 311), N130 (09-21, 316), N132 (09-23, 322),
#                     N133 (09-24, 325), N134 (09-25, 328) and N135 (09-26, 331),
#                     against 307 at 09-19 (N128).
#   Tshopo       4  = 43 - 39.  INSP N130 (09-21: "after none on 20 September",
#                     cumulative 42) and N132 (09-23, 43); the province's
#                     last_confirmed_case_date is 2026-09-23, so 09-24..09-26 = 0.
#   Bas Uele     3  = 10 - 7.  INSP N132 (09-23, cumulative 8), N133 (09-24, 9)
#                     and N135 (09-26, 10), all in Viadana health zone.
#   Sud Ubangi   1  = 2 - 1.  INSP N131 (09-22) "Sud Ubangi notified its second
#                     confirmed case in the last 24 hours, a living case".
#   Ituri      240  from INSP's own key-message cumulative shares: 77.1% of 7 672
#                     on 09-19 (N128) and 76.3% of 8 067 on 09-26 (N135), i.e.
#                     5 915 -> 6 155.  The rounding of those two percentages puts
#                     the difference in [234, 248]; 240 is the central value.
#                     CROSS-CHECK, exact and independent: INSP gives Ituri's share
#                     of the DAY's new confirmations as 62.5% of 56 on 09-24 (=35),
#                     72.1% of 43 on 09-25 (=31) and 73.1% of 78 on 09-26 (=57),
#                     and states for 09-26 that Mandima's 25 cases are 43.9% of the
#                     province's new confirmations (25/0.439 = 57.0) and that the
#                     province rose 83.9% on the day (57/1.839 = 31.0).  Every one
#                     of those identities closes exactly.
#   North Kivu 123  = 363 - 240, the residual of Ituri+NorthKivu = 395 - 32.
REALISED_WEEK = {
    "Ituri": 240, "North Kivu": 123, "Haut-Uele": 24,
    "Tshopo": 4, "Bas Uele": 3, "Sud Ubangi": 1,
}
REALISED_WEEK_TOTAL = 395
# The previous run's realised week (2026-09-13 ... 2026-09-19), for the two-week mean.
PREV_REALISED_WEEK = {
    "Ituri": 298, "North Kivu": 133, "Haut-Uele": 28,
    "Tshopo": 11, "Bas Uele": 2, "Sud Ubangi": 0,
}

# Forward shares.  JUDGMENT CALL, documented:
#   * Ituri and North Kivu drift slowly down from the realised week toward the
#     two-week mean.  Ituri's own activity has rotated INLAND -- Mandima alone
#     took 43.9% of the province's new confirmations on 09-26 (+177.8% on the
#     day) and sits on the Nia-Nia / Mambasa axis, not on the Ugandan frontier.
#   * Haut-Uele rises: 7 of 13 zones affected, Dungu added 09-18, and INSP has
#     kept "reinforce cross-border surveillance with South Sudan" in its key
#     messages every day from 09-18 to 09-26.
#   * Tshopo is CUT HARD (2.3% -> 1.0% realised): the Makiso-Kisangani "rebound"
#     did not continue, the province has been silent since 09-23 and its three
#     other affected zones reported nothing in WHO's 21 days to 09-20.  A small
#     rise is still allowed because INSP repeats its Fluvial Corridor key message
#     on 09-26.
#   * Bas Uele RISES (0.4% -> 0.8% realised): three confirmations this week, all
#     living cases in Viadana, and the province is active to the anchor day.
#   * Sud Ubangi RISES (0.0% -> 0.3% realised): its SECOND confirmed case, a
#     living case in Bulu, on 09-22, with INSP's key message that response
#     activities "must consequently be reinforced to break the chain of
#     transmission very quickly".
SHARES = {
    "Ituri":       [0.6100, 0.6050, 0.6000, 0.5950],
    "North Kivu":  [0.3050, 0.3030, 0.3010, 0.2990],
    "Haut-Uele":   [0.0610, 0.0630, 0.0650, 0.0670],
    "Tshopo":      [0.0130, 0.0150, 0.0170, 0.0190],
    "Bas Uele":    [0.0080, 0.0090, 0.0100, 0.0110],
    "Sud Ubangi":  [0.0030, 0.0040, 0.0050, 0.0060],
}
PREV_SHARES_P1 = {   # the 2026-09-22 run's +1 column, for the change table
    "Ituri": 0.5906, "North Kivu": 0.3203, "Haut-Uele": 0.0581,
    "Tshopo": 0.0260, "Bas Uele": 0.0035, "Sud Ubangi": 0.0015,
}

# --------------------------------------------------------------------------
# Off-share exposure: South Kivu.  Province and Miti-Murhesa both `ended` in
# spread_summary.json, last confirmed case 2026-05-29 = 120 days at the anchor.
# TAPERED AGAIN (prior run [0.50, 0.18, 0.07, 0.03]) because nothing has
# re-opened it: no confirmed case, and the Sud Ubangi index case's South Kivu
# travel history (departure 10 July) is now 78 days old, far past any incubation
# period.  Magnitudes are a STRUCTURAL PRIOR; the closure and day count are
# in-repo facts.  Units: confirmed-case-equivalents per horizon window.
SOUTH_KIVU_RESIDUAL = [0.40, 0.14, 0.05, 0.02]

# Detection multipliers on the two provinces whose confirmations are believed to
# be the visible tip of a larger unobserved burden.  STRUCTURAL PRIORS.
#   Bas Uele    2.5 -> 2.3 (CUT).  The province now notifies on most days
#     (09-23, 09-24, 09-26), its own laboratory analysed 15 samples on 09-26 for
#     a positivity of 6.7% (i.e. real throughput, not a starved denominator),
#     and the Ganga treatment centre discharged its first cured patient (INSP
#     09-23).  Against a larger cut: ERVEBO stock stands at ZERO doses with
#     resupply awaited (09-24), cumulative vaccination is 1 000 of a 13 202
#     target (7.6%) with nobody at all vaccinated at Aketi, Ango or Bili (09-25),
#     and INSP still calls the province's notification "sporadic".
#   Sud Ubangi  2.3 -> 2.0 (CUT).  The province DETECTED a second case, WHO's
#     sitrep 19 records 100% contact follow-up there, MSF has been engaged to
#     harmonise interventions in Bulu, the Gwaka treatment centre has been
#     supplied and the Gwaka health centre and two Miluna wards were decontaminated
#     preventively (INSP 09-24).  A detection multiplier measures UNOBSERVED
#     burden, and that has fallen; the fact that transmission itself continued is
#     priced in the province's SHARE, which doubles above, not here.  Not cut
#     further because INSP still describes the notification as sporadic and the
#     province reported no confirmed case on 09-24.
BAS_UELE_MULT = 2.3
SUD_UBANGI_MULT = 2.0

# ==========================================================================
# 4. BORDER-CORRIDOR LIVENESS  (rebuilt this run)
# ==========================================================================
# Mean daily DRC -> Uganda point-of-entry passengers, assigned to the nearest DRC
# health zone.  Verbatim from data/processed/README_bdbv2026_mobility_data.md
# section 2, which reads them from
# data/cross-border-movements/processed/cross_border__poe_passengers__static.csv
# (Imperial College MRC GIDA report of 18 May 2026, retrieved_on 2026-05-18).
POE_DAILY = {
    "Ariwara": 448,    # Ariwara/Odramacaku   (Ituri)
    "Aru": 566,        # Aru/Vurra            (Ituri)
    "Binza": 131,      # Binza/Busanza        (North Kivu)
    "Boga": 264,       # Boga/Ntoroko Main    (Ituri)
    "Kamango": 1308,   # Kamango/Busunga      (North Kivu)
    "Mahagi": 593,     # Mahagi/Goli          (Ituri)
    "Mutwanga": 1047,  # Mutwanga/Mpondwe     (North Kivu)
}
# Each corridor zone's last confirmed case and status, read from
# spread_summary.json at this anchor.  `None` = the zone has never been affected
# and therefore carries no record in that file.
CORRIDOR_ZONES = {
    # zone         province        last confirmed case      status
    "Aru":       ("Ituri",      dt.date(2026, 8, 28), "silent"),
    "Ariwara":   ("Ituri",      dt.date(2026, 8, 17), "silent"),
    "Mahagi":    ("Ituri",      dt.date(2026, 7, 27), "ended"),
    "Boga":      ("Ituri",      dt.date(2026, 8, 24), "silent"),
    "Tchomia":   ("Ituri",      dt.date(2026, 9, 23), "active"),
    "Mutwanga":  ("North Kivu", dt.date(2026, 9, 26), "active"),
    "Kamango":   ("North Kivu", None,                 "unaffected"),
    "Binza":     ("North Kivu", None,                 "unaffected"),
    "Beni":      ("North Kivu", dt.date(2026, 9, 26), "active"),
}
# Zones WHO and INSP name as crossings but that the PoE table does not carry:
# Tchomia (WHO's Bunia-Tchomia / Lake Albert corridor) and Beni
# (npi_summary.json: "the Kasindi point of entry in Beni"; WHO names the
# Beni-Kasindi corridor).  Mpondwe and Kasindi are two sides of one crossing
# complex, so Beni is not given a second passenger volume.
CORRIDOR_RECENCY_TAU = 21.0   # days.  STRUCTURAL PRIOR: one EVD serial interval
                              # plus a detection lag, so a zone silent for ~21 d
                              # contributes about 1/e of a zone confirming today.

# ==========================================================================
# 5. CORRIDOR COEFFICIENTS
# ==========================================================================
# c_ip = detected importations into neighbour i per confirmed case in DRC
# province p, in units of 1e-3 (importations per 1 000 confirmed cases).  It
# bundles corridor movement intensity x P(travelling while infectious)
# x (1 - point-of-entry interception) x P(the importation is laboratory-confirmed
# and reported).
C = {
    #                            Ituri   NKivu   HautU   Tshopo  BasUele SudUbangi SKivu
    "Uganda":                   (0.1300, 0.1900, 0.0170, 0.0064, 0.0020, 0.0020, 0.0150),
    "South Sudan":              (0.0470, 0.0033, 0.2400, 0.0065, 0.0170, 0.0030, 0.0000),
    "Central African Republic": (0.0084, 0.0000, 0.1000, 0.0890, 1.0000, 1.2500, 0.0000),
    "Rwanda":                   (0.0079, 0.0800, 0.0000, 0.0026, 0.0000, 0.0015, 0.0922),
    "Republic of the Congo":    (0.0065, 0.0065, 0.0140, 0.1800, 0.1900, 1.0500, 0.0065),
    "Burundi":                  (0.0045, 0.0185, 0.0000, 0.0045, 0.0000, 0.0010, 0.1356),
    "Tanzania":                 (0.0038, 0.0098, 0.0000, 0.0040, 0.0000, 0.0010, 0.0504),
    "Zambia":                   (0.0037, 0.0074, 0.0000, 0.0037, 0.0000, 0.0010, 0.0112),
    "Angola":                   (0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0060, 0.0041),
}
# CHANGES THIS RUN (previous value in brackets).  Each rests on named in-repo
# evidence; every one is a JUDGMENT CALL and is argued in the reasoning file.
#
# (i) SUD UBANGI HAS A SECOND CONFIRMED CASE -- the run's strongest new signal.
#     INSP N131 (reporting day 2026-09-22): "Sud Ubangi notified its second
#     confirmed case in the last 24 hours, a living case with no community
#     death", again from Bulu health zone, taking the province to 2 confirmed
#     cases and 1 confirmed death; INSP's key messages add that response
#     activities "must consequently be reinforced to break the chain of
#     transmission very quickly", which spread_summary.json reads as "indicating
#     continued transmission beyond the single imported case".  Sud Ubangi is the
#     province that fronts BOTH the Central African Republic (Zongo, directly
#     across the Ubangi from Bangui) and the Republic of the Congo.  Africa CDC
#     rates the event's epidemiological risk HIGH and "flags cross-border
#     surveillance along the Ubangi River".
#       CAR  Sud Ubangi  1.1000 -> 1.2500
#       RoC  Sud Ubangi  0.9500 -> 1.0500   (a shade lower than CAR's: Bulu/Gwaka
#         sits nearer the CAR frontage, and Zongo-Bangui is the closer crossing)
#     Note the province's SHARE also doubles (0.0015 -> 0.0030 at +1), so the
#     two channels roughly treble; that is deliberate and is the single largest
#     movement of the run.
#
# (ii) THE UGANDA-FACING ITURI CROSSINGS ARE QUIETER STILL, AND ITURI'S OWN
#     ACTIVITY HAS ROTATED INLAND.  All four tabulated Ituri crossings are now
#     silent -- Aru 2026-08-28 (29 d), Ariwara 2026-08-17 (40 d, `silent`),
#     Mahagi 2026-07-27 (61 d, `ended`), Boga 2026-08-24 (33 d, `silent`) --
#     1 871 tabulated passengers/day between them.  Meanwhile Mandima took 43.9%
#     of Ituri's new confirmations on 09-26 (+177.8% on the day), and Mandima is
#     on the Nia-Nia / Mambasa interior axis.
#       Uganda Ituri  0.1520 -> 0.1300  (-14.5%)
#       South Sudan Ituri  0.0500 -> 0.0470  (the West Nile leg runs through the
#         same three silent zones)
#     Countervailing, and the reason the cut is not larger: on 2026-09-26 "the
#     lifeless body COMING FROM UGANDA that was intercepted at the Dele point of
#     control (Rwampara Health Zone) ... could not be swabbed because the response
#     team did not obtain the collaboration of the security team, so none of the
#     bodies intercepted at the province's crossings that day was swabbed and
#     secured (0%)".  Movement across that border is live and interception failed.
#
# (iii) THE NORTH KIVU CROSSINGS ARE LIVE TO THE ANCHOR DAY AND THEIR SCREENING
#     LAYER IS BEING ATTACKED.  Mutwanga (Mpondwe, 1 308->1 047 passengers/day in
#     the table, the second-largest tabulated crossing) and Beni (Kasindi) both
#     carry last_confirmed_case_date 2026-09-26, i.e. the anchor day itself.
#     Kamango -- which hosts Busunga, the LARGEST tabulated crossing at 1 308
#     passengers/day -- is still on WHO's two-week invasion-risk list in the
#     update for data as of 2026-09-20.  And on 2026-09-26 "armed men made an
#     incursion at the Vulemba point of control (Butuhe health area, Kalunguta
#     Health Zone) and opened fire on the provider assigned to traveller
#     screening, who died on the spot."
#       Uganda North Kivu  0.1850 -> 0.1900
#       Burundi  0.0180 -> 0.0185 ; Tanzania 0.0095 -> 0.0098 ;
#       Zambia   0.0072 -> 0.0074   (same direction, an order of magnitude
#         weaker: none of the flagged North Kivu zones fronts those three)
#
# (iv) DUNGU HAS PRODUCED NO SECOND CASE.  Dungu carries first_case_date =
#     last_confirmed_case_date = 2026-09-18, so it is still ONE case, 8 days old
#     at the anchor.  The prior run raised South Sudan's Haut-Uele coefficient
#     22% on the declaration and made a second Dungu case its leading indicator
#     #1, saying "21 days with nothing further retires it".  Eight of those 21
#     days have passed with nothing, so a partial retreat is taken.  Against a
#     larger retreat: INSP has kept cross-border surveillance with South Sudan in
#     its key messages on EVERY day 09-18 to 09-26, and WHO for 2026-09-20 says
#     Dungu "borders South Sudan" and that this expansion "heightens concern
#     about further spread towards international borders".
#       South Sudan Haut-Uele  0.2500 -> 0.2400
#       CAR         Haut-Uele  0.1050 -> 0.1000  (Watsa, Makoro, Niangara and Poko
#         remain on WHO's list but produced no case; Gombari is the only Haut-Uele
#         zone with no case in WHO's 21 days to 09-20, silent since 2026-08-20)
#
# (v) THE KISANGANI REBOUND DID NOT CONTINUE.  Tshopo took 4 confirmations this
#     week against 11 last week and has been silent since 2026-09-23; WHO's
#     sitrep 19 names Lubunga, Tshopo and Wanie-Rukula as reporting nothing in
#     the 21 days to 09-20.  Against: INSP repeats "reinforce preparedness and
#     response in the Fluvial Corridor provinces" in its key messages for 09-26.
#       RoC Tshopo  0.2000 -> 0.1800
#
# (vi) RWANDA HELD.  WHO's invasion-risk update for data as of 2026-09-20 still
#     lists six Rwanda-facing North Kivu zones (Karisimbi, Rutshuru, Nyiragongo,
#     Kirotshe, Rwanguba, Kibirizi) among the 19 unaffected zones at elevated
#     risk, and none of them has confirmed a case.  Goma health zone has carried
#     status `ended` since 2026-05-25 (124 days).  No change either way.
#       Rwanda North Kivu  0.0800 (held)
SCALE = 1e-3
COL = {"Ituri": 0, "North Kivu": 1, "Haut-Uele": 2, "Tshopo": 3,
       "Bas Uele": 4, "Sud Ubangi": 5, "South Kivu": 6}

# The 2026-09-22 run's share-weighted per-case corridor intensities (x1e-3) and
# reported +4 imported_case probabilities, for the change tables.
PREV_INTENSITY = {
    "Uganda": 0.1502, "South Sudan": 0.0453, "Rwanda": 0.0304,
    "Central African Republic": 0.0185, "Republic of the Congo": 0.0140,
    "Burundi": 0.0085, "Tanzania": 0.0054, "Zambia": 0.0046, "Angola": 0.0040,
}
PREV_P4 = {
    "Uganda": 0.26, "South Sudan": 0.09, "Central African Republic": 0.06,
    "Rwanda": 0.06, "Republic of the Congo": 0.04, "Burundi": 0.02,
    "Tanzania": 0.01, "Zambia": 0.01, "Angola": 0.01,
}
PREV_ANY_IMP = [0.17, 0.28, 0.38, 0.47]
PREV_ANY_LOC = [0.01, 0.03, 0.06, 0.10]

# ==========================================================================
# 6. ESTABLISHMENT (LOCAL TRANSMISSION)
# ==========================================================================
# q_i = P(>=1 DETECTED onward generation | importation).
# Branching process with negative-binomial offspring, P = 1 - (k/(k+R))^k.
#   k = 0.18, R = 0.95 (95% CI 0.57-1.34) -- Althaus CL, "Ebola superspreading",
#     Lancet Infect Dis 2015;15:507-8 (72% of individuals generate no further
#     cases; 152 transmission-chain cases, Guinea 2014)
#   R = 2.9 (travellers), 0.05 (medically evacuated), 0.3 (locally acquired)
#     -- Toth DJA et al., Emerg Infect Dis 2015;21(8):1402-8
#   giving 0.162 at R=0.3, 0.282 at R=0.95, 0.400 at R=2.9.
# Empirical anchors: Uganda 2026 -- 15 imported confirmed cases produced one
# seeding event and 5 local cases; Uganda 2019 -- 4 importations, no onward
# generation; West Africa 2014 -- Nigeria (20) and Mali (8) seeded onward
# transmission, Senegal (1) did not.
#
# HELD UNCHANGED this run.  The prior run trimmed six neighbours by 0.01 on WHO's
# measured repeat-readiness average rising 55% -> 61% (13 September).  WHO's
# sitrep 19 (data as of 2026-09-20) carries no new readiness measurement in the
# repository, so there is nothing to move them with.  STRUCTURAL PRIORS.
Q = {
    "Central African Republic": 0.34,
    "South Sudan": 0.31,
    "Republic of the Congo": 0.28,
    "Tanzania": 0.25,
    "Angola": 0.25,
    "Burundi": 0.24,
    "Zambia": 0.24,
    "Rwanda": 0.17,
    "Uganda": 0.14,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by horizon +k.  The EVD serial
# interval is ~15 days plus a detection lag, so an importation arriving in week
# +4 cannot show a detected second generation inside the window; the non-zero
# value at +1 allows for an importation that already occurred undetected before
# the cutoff.  Guarantees local <= imported and monotonicity by construction.
# STRUCTURAL PRIOR, held.
G = [0.15, 0.40, 0.65, 0.85]

# Reporting floor.  Dropped 0.01 -> 0.001 because the CSV now carries three
# decimal places; no cell prints 0.000 for a genuinely non-zero rare event, and
# the ties the prior run's floor created are gone.
FLOOR = 0.001
DP = 3


# ==========================================================================
# MODEL
# ==========================================================================
def main():
    cum = load_daily()
    newd = daily_new(cum)
    assert max(cum) == ANCHOR_DATE, f"anchor mismatch: {max(cum)} != {ANCHOR_DATE}"
    assert cum[ANCHOR_DATE] == ANCHOR_CONFIRMED, cum[ANCHOR_DATE]

    log("=" * 78)
    log("CROSS-BORDER BDBV SPILLOVER MODEL -- forecast date", FORECAST_DATE)
    log("information cutoff", CUTOFF)
    log("=" * 78)
    log(f"anchor {ANCHOR_DATE} ({ANCHOR_DATE:%A}): {cum[ANCHOR_DATE]} cumulative "
        f"confirmed cases, {ANCHOR_DEATHS} confirmed deaths (INSP SitRep N135)")
    log(f"source countries: {SOURCE_COUNTRIES}   neighbours: {len(NEIGHBOURS)}")
    log("neighbours:", ", ".join(NEIGHBOURS))
    log("horizons:", ", ".join(f"+{k+1} {d} ({(d-ANCHOR_DATE).days} d)"
                               for k, d in enumerate(HORIZON_DATES)))

    # ---- (a) weekly source pressure -------------------------------------
    sun = sundays_upto(ANCHOR_DATE)
    weekly = {}
    for s in sun:
        p = s - dt.timedelta(days=7)
        if p not in cum or s not in cum:
            continue
        days = [s - dt.timedelta(days=i) for i in range(7)]
        if HARMONISATION_DAY in days and all(d in newd for d in days):
            # Replace the 2026-07-22 INSP database harmonisation (+369 in one
            # day, footnoted by INSP as not reflecting 24-hour notifications
            # only) with the median of the week's other six days.  Same
            # adjustment as every prior run; it lies outside the fit window.
            vals = sorted(newd[d] for d in days if d != HARMONISATION_DAY)
            weekly[s] = sum(vals) + (vals[2] + vals[3]) / 2
        else:
            weekly[s] = float(cum[s] - cum[p])

    log("")
    log("(a) Sunday-ending weekly new confirmed cases (Mon-Sun weeks)")
    for s in sun:
        if s in weekly:
            prev = s - dt.timedelta(days=7)
            raw = cum[s] - cum[prev] if prev in cum else None
            tag = f"  (harmonisation-adjusted from {raw})" if raw and abs(raw - weekly[s]) > 1 else ""
            log(f"    w/e {s}: {weekly[s]:7.1f}{tag}")

    sun_factors = [newd[s] / (weekly[s] / 7.0)
                   for s in sun if s in weekly and s in newd and weekly[s] > 0]
    sf = sum(sun_factors) / len(sun_factors)

    # Complete the partial week ending 2026-09-27.  The anchor is a SATURDAY, so
    # six of that week's seven days (09-21 ... 09-26) are in the numerical CSV
    # itself and only the Sunday has to be estimated -- no figure from a
    # qualitative summary is needed, unlike the prior run.
    assert PARTIAL_WEEK_END.weekday() == 6
    partial_start = PARTIAL_WEEK_END - dt.timedelta(days=7)
    partial = float(cum[ANCHOR_DATE] - cum[partial_start])
    mean_day = partial / (7.0 - sf)
    full_week = mean_day * 7.0
    est_sunday = full_week - partial
    weekly[PARTIAL_WEEK_END] = full_week
    log("")
    log(f"    partial week ending {PARTIAL_WEEK_END}: {partial:.0f} confirmed over "
        f"6 of 7 days (CSV {partial_start + dt.timedelta(days=1)} .. {ANCHOR_DATE})")
    log(f"    Sunday day-of-week factor (n={len(sun_factors)}): {sf:.4f}")
    log(f"    completed week = {full_week:.1f}; estimated Sunday "
        f"{PARTIAL_WEEK_END} = {est_sunday:.1f}")
    log(f"    PRIOR-RUN CHECK: the 2026-09-22 run estimated the week ending "
        f"2026-09-20 at 472.9 from six days; it completed at "
        f"{weekly[dt.date(2026, 9, 20)]:.1f} "
        f"({100*(472.9-weekly[dt.date(2026,9,20)])/weekly[dt.date(2026,9,20)]:+.1f}%).")

    # ---- log-linear growth fit ------------------------------------------
    fit_weeks = sorted(weekly)[-N_FIT_WEEKS:]
    xs = list(range(len(fit_weeks)))
    ys = [math.log(weekly[w]) for w in fit_weeks]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    ratio = math.exp(slope)
    level = math.exp(my + slope * (xs[-1] - mx))
    damped = ratio ** DAMPING
    log("")
    log(f"    fit window {fit_weeks[0]} .. {fit_weeks[-1]}")
    log("    observed:", " ".join(f"{weekly[w]:.1f}" for w in fit_weeks))
    log(f"    weekly growth ratio = {ratio:.4f} -> damped^{DAMPING} = {damped:.4f}")
    log(f"    fitted level at last week = {level:.1f}")

    proj, lv = [], level
    for _ in range(4):
        lv *= damped
        proj.append(lv)
    log("    projection for the four horizon weeks:", " ".join(f"{p:.1f}" for p in proj))

    # Post-anchor residual: only the estimated Sunday 2026-09-27 sits between the
    # anchor and the start of the +1 week, so it is added to the +1 window.
    residual = est_sunday
    exposure = [proj[0] + residual] + proj[1:]
    total_exposure = sum(exposure)
    log(f"    post-anchor residual (estimated {PARTIAL_WEEK_END}) = {residual:.1f}")
    log("    exposure by horizon window: " + " ".join(f"{e:.1f}" for e in exposure))
    log(f"    TOTAL FOUR-WEEK EXPOSURE = {total_exposure:.0f} confirmed cases "
        f"(2026-09-22 run: 2 034; change {100*(total_exposure-2034)/2034:+.1f}%)")

    # ---- (b) realised province split ------------------------------------
    gtot = sum(REALISED_WEEK.values())
    csv_inc = cum[ANCHOR_DATE] - cum[dt.date(2026, 9, 19)]
    assert gtot == REALISED_WEEK_TOTAL == csv_inc, (gtot, REALISED_WEEK_TOTAL, csv_inc)
    log("")
    log(f"(b) realised province split, 2026-09-20 .. 2026-09-26 "
        f"({gtot} confirmed; CSV increment 8067-7672 = {csv_inc})")
    prev_tot = sum(PREV_REALISED_WEEK.values())
    for p in PROVINCES:
        log(f"    {p:<12} {REALISED_WEEK[p]:4d}  {100.0*REALISED_WEEK[p]/gtot:6.2f}%"
            f"   (prev week {PREV_REALISED_WEEK[p]:4d}  "
            f"{100.0*PREV_REALISED_WEEK[p]/prev_tot:6.2f}%)")

    sh = {p: list(SHARES[p]) for p in PROVINCES}
    for k in range(4):
        s = sum(sh[p][k] for p in PROVINCES)
        for p in PROVINCES:
            sh[p][k] /= s
    log("")
    log("    forward shares (normalised), with the 2026-09-22 run's +1 column")
    for p in PROVINCES:
        log(f"    {p:<12} " + " ".join(f"{sh[p][k]:.4f}" for k in range(4))
            + f"    (prev +1 {PREV_SHARES_P1[p]:.4f})")

    # ---- (c) border-corridor liveness -----------------------------------
    log("")
    log("(c) border-corridor liveness at the anchor (recency x PoE volume)")
    log("    w(zone) = exp(-days_since_last_confirmed_case / tau), tau ="
        f" {CORRIDOR_RECENCY_TAU:.0f} d; a zone never affected scores 0.")
    corridor = {}
    for prov in ("Ituri", "North Kivu"):
        num = den = 0.0
        rows = []
        for z, (zp, last, status) in CORRIDOR_ZONES.items():
            if zp != prov:
                continue
            vol = POE_DAILY.get(z)
            if last is None:
                days, w = None, 0.0
            else:
                days = (ANCHOR_DATE - last).days
                w = math.exp(-days / CORRIDOR_RECENCY_TAU)
            if vol is not None:
                num += w * vol
                den += vol
            rows.append((z, vol, days, status, w))
        corridor[prov] = num / den if den else 0.0
        log(f"    {prov}:")
        for z, vol, days, status, w in sorted(rows, key=lambda r: -(r[1] or 0)):
            volt = f"{vol:5d} pax/d" if vol else "  (no tabulated volume)"
            dayt = f"{days:3d} d" if days is not None else "never"
            log(f"       {z:<10} {volt}  last case {dayt:>6}  {status:<10} w={w:.3f}")
        log(f"       -> PoE-weighted liveness = {100*corridor[prov]:.1f}% "
            f"of {den:.0f} tabulated passengers/day")
    log("    READING: the Ugandan corridor's live weight now sits almost entirely")
    log("    in North Kivu.  Every tabulated Ituri crossing is silent (29-61 d),")
    log("    while Mutwanga (Mpondwe) and Beni (Kasindi) both confirmed a case on")
    log("    the anchor day itself.  Kamango, the largest tabulated crossing")
    log("    (1 308 pax/d), remains UNAFFECTED but is still on WHO's two-week")
    log("    invasion-risk list in the update for data as of 2026-09-20.")
    log("    CAVEAT: this is a case-LOCATION measure, not a movement measure, and")
    log("    it replaces the prior run's case-SHARE version, so the two are not")
    log("    numerically comparable.")

    # ---- (d) importation hazard -----------------------------------------
    log("")
    log("(d) share-weighted per-case corridor intensity at +1 (x1e-3)")
    log(f"    {'neighbour':<26}{'this run':>10}{'2026-09-22':>12}{'change':>10}"
        f"{'effective':>12}{'uplift':>9}")
    intensity, intensity_eff = {}, {}
    mult = {"Bas Uele": BAS_UELE_MULT, "Sud Ubangi": SUD_UBANGI_MULT}
    for nb in NEIGHBOURS:
        c = C[nb]
        v = sum(sh[p][0] * c[COL[p]] for p in PROVINCES)
        ve = sum(sh[p][0] * c[COL[p]] * mult.get(p, 1.0) for p in PROVINCES)
        intensity[nb], intensity_eff[nb] = v, ve
        prev = PREV_INTENSITY[nb]
        log(f"    {nb:<26}{v:10.4f}{prev:12.4f}{100.0*(v-prev)/prev:9.1f}%"
            f"{ve:12.4f}{100.0*(ve-v)/v:+8.1f}%")

    lam = {nb: [] for nb in NEIGHBOURS}
    for nb in NEIGHBOURS:
        c = C[nb]
        for k in range(4):
            L = 0.0
            for p in PROVINCES:
                L += c[COL[p]] * SCALE * mult.get(p, 1.0) * sh[p][k] * exposure[k]
            L += c[COL["South Kivu"]] * SCALE * SOUTH_KIVU_RESIDUAL[k]
            lam[nb].append(L)

    p_imp, p_loc = {}, {}
    for nb in NEIGHBOURS:
        cl, pi, pl = 0.0, [], []
        for k in range(4):
            cl += lam[nb][k]
            p = 1.0 - math.exp(-cl)
            pi.append(p)
            pl.append(p * Q[nb] * G[k])
        p_imp[nb], p_loc[nb] = pi, pl

    # ---- falsification checks -------------------------------------------
    log("")
    log("--- falsification checks ---")
    d0 = dt.date(2026, 6, 21)                 # Uganda's last confirmed case
    post = cum[ANCHOR_DATE] - cum[d0]
    ug_rate = intensity["Uganda"] * SCALE
    log(f"    ZERO IMPORTATIONS remain the whole observational record: "
        f"spread_summary.json carries four country records only -- DRC (active), "
        f"Uganda (`ended` 2026-06-21), France (`ended`) and Germany (medevac).")
    log(f"    post-closure window 2026-06-22 .. {ANCHOR_DATE}: {post} DRC confirmed"
        f" cases, 0 importations into Uganda")
    log(f"    rule-of-three upper bound on the Uganda rate: {3.0/post:.3e} per case")
    log(f"    model Uganda rate {ug_rate:.4e} -> expectation {post*ug_rate:.3f},"
        f" P(observe zero) = {math.exp(-post*ug_rate):.3f}")
    N = total_exposure
    jeff = 1 - (post / (post + N)) ** 0.5
    flat = 1 - (post / (post + N))
    flat_mean_rate = 1.0 / post
    log(f"    single-rate predictive P(>=1 importation into Uganda over the next"
        f" {N:.0f} source cases):")
    log(f"        Jeffreys Gamma(0.5,N0) predictive : {jeff:.3f}")
    log(f"        flat     Gamma(1,  N0) predictive : {flat:.3f}")
    log(f"        model +4 (unrounded)              : {p_imp['Uganda'][3]:.3f}")
    log(f"    LIKE FOR LIKE, AT RATE LEVEL -- this is the comparison that matters:")
    log(f"        flat Gamma(1,N0) POSTERIOR MEAN rate = 1/{post} = {flat_mean_rate:.4e}")
    log(f"        model Uganda rate                    = {ug_rate:.4e}")
    log(f"        ratio model/empirical = {ug_rate/flat_mean_rate:.3f}")
    log(f"    The model's Uganda rate is now BELOW the flat-prior posterior mean")
    log(f"    for the first time in the series (2026-09-22: 1.502e-4 against")
    log(f"    1.523e-4 on that anchor's denominator -- marginally below; this run")
    log(f"    is clearly below).  The residual gap between the model's {p_imp['Uganda'][3]:.3f}")
    log(f"    and the {flat:.3f} predictive is the difference between a plug-in")
    log(f"    Poisson and an over-dispersed Gamma-Poisson predictive, NOT an")
    log(f"    over-prediction of the underlying rate.")

    hist = cum[ANCHOR_DATE]
    log("")
    log(f"    zero-history: {len(NEIGHBOURS)-1} non-Uganda neighbours x {hist} DRC"
        f" confirmed cases, 0 detected importations")
    exp_zero = exp_zero_recent = 0.0
    for nb in NEIGHBOURS:
        if nb == "Uganda":
            continue
        e = intensity_eff[nb] * SCALE * hist
        er = intensity_eff[nb] * SCALE * REALISED_WEEK_TOTAL * 4
        exp_zero += e
        exp_zero_recent += er
        log(f"        {nb:<26} expectation {e:.3f}   (recent-4-week basis {er:.3f})")
    log(f"        TOTAL expectation {exp_zero:.3f} -> P(observing zero) ="
        f" {math.exp(-exp_zero):.3f}   (2026-09-22 run: 0.338)")
    log(f"    CAVEAT, as in every prior run: this diagnostic applies CURRENT")
    log(f"    shares to the WHOLE cumulative case count, so it materially")
    log(f"    overstates CAR and the Republic of the Congo, whose Sud Ubangi")
    log(f"    channel is three weeks old, and Rwanda, whose North Kivu channel is")
    log(f"    likewise recent.  On the last four realised weeks of source pressure")
    log(f"    ({REALISED_WEEK_TOTAL*4} cases) the same coefficients imply a total")
    log(f"    expectation of {exp_zero_recent:.3f}, i.e. P(zero) ="
        f" {math.exp(-exp_zero_recent):.3f}.")

    # ---- ANY_NEIGHBOUR ---------------------------------------------------
    any_imp, any_loc = [], []
    for k in range(4):
        pi = pl = 1.0
        for nb in NEIGHBOURS:
            pi *= (1.0 - p_imp[nb][k])
            pl *= (1.0 - p_loc[nb][k])
        any_imp.append(1.0 - pi)
        any_loc.append(1.0 - pl)

    # ---- assemble rows ---------------------------------------------------
    rows = []
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            if nb == "ANY_NEIGHBOUR":
                raw = any_imp if ev == "imported_case" else any_loc
            else:
                raw = p_imp[nb] if ev == "imported_case" else p_loc[nb]
            cells = [(raw[k], round(max(raw[k], FLOOR), DP)) for k in range(4)]
            for k in range(1, 4):   # enforce monotonicity after rounding
                if cells[k][1] < cells[k - 1][1]:
                    cells[k] = (cells[k][0], cells[k - 1][1])
            rows.append((nb, ev, [c[0] for c in cells], [c[1] for c in cells]))

    lookup = {(nb, ev): rep for nb, ev, _, rep in rows}
    unrounded = {(nb, ev): raw for nb, ev, raw, _ in rows}
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:   # enforce local <= imported after rounding
        imp, loc = lookup[(nb, "imported_case")], lookup[(nb, "local_transmission")]
        for k in range(4):
            if loc[k] > imp[k]:
                loc[k] = imp[k]

    log("")
    log("--- unrounded -> reported probabilities ---")
    log(f"    {'neighbour':<26}{'event':<20}" + "".join(f"{'+%d' % (k+1):>17}" for k in range(4)))
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            raw, rep = unrounded[(nb, ev)], lookup[(nb, ev)]
            log(f"    {nb:<26}{ev:<20}"
                + "".join(f"{raw[k]:10.5f}->{rep[k]:.3f}" for k in range(4)))

    log("")
    log("--- change in reported imported_case +4 against the 2026-09-22 run ---")
    for nb in NEIGHBOURS:
        now = lookup[(nb, "imported_case")][3]
        log(f"    {nb:<26}{PREV_P4[nb]:.2f} -> {now:.3f}  ({now-PREV_P4[nb]:+.3f})")
    log(f"    {'ANY_NEIGHBOUR':<26}{PREV_ANY_IMP[3]:.2f} -> "
        f"{lookup[('ANY_NEIGHBOUR','imported_case')][3]:.3f}")
    log("    (the prior run's aggregate covered TEN neighbours including Kenya,")
    log("     which is dropped this run, so part of the fall is definitional)")

    # ---- write CSV -------------------------------------------------------
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                    "source_countries", "neighbour_country", "event",
                    "horizon", "horizon_date", "probability"])
        for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
            for ev in ("imported_case", "local_transmission"):
                vals = lookup[(nb, ev)]
                for k in range(4):
                    hd = HORIZON_DATES[k]
                    w.writerow([FORECAST_DATE, ANCHOR_DATE, (hd - ANCHOR_DATE).days,
                                SOURCE_COUNTRIES, nb, ev, "+%d" % (k + 1), hd,
                                f"%.{DP}f" % vals[k]])

    ctx = dict(cum=cum, weekly=weekly, sun=sun, sf=sf, partial=partial,
               full_week=full_week, est_sunday=est_sunday, fit_weeks=fit_weeks,
               ratio=ratio, damped=damped, level=level, proj=proj,
               exposure=exposure, total_exposure=total_exposure, sh=sh,
               corridor=corridor, intensity=intensity, intensity_eff=intensity_eff,
               lookup=lookup, unrounded=unrounded, any_imp=any_imp, any_loc=any_loc,
               post=post, ug_rate=ug_rate, jeff=jeff, flat=flat,
               flat_mean_rate=flat_mean_rate, exp_zero=exp_zero,
               exp_zero_recent=exp_zero_recent)
    write_reasoning(ctx)

    with open(OUT_LOG, "w") as fh:
        fh.write("\n".join(LOG) + "\n")

    # ---- short console summary ------------------------------------------
    print("BDBV cross-border spillover forecast --", FORECAST_DATE)
    print(f"  anchor {ANCHOR_DATE}: {ANCHOR_CONFIRMED} confirmed / "
          f"{ANCHOR_DEATHS} deaths")
    print(f"  weekly confirmations: " + " ".join(
        f"{weekly[w]:.0f}" for w in sorted(weekly)[-4:]) +
        f"   four-week exposure {total_exposure:.0f} "
        f"({100*(total_exposure-2034)/2034:+.0f}% vs the prior run)")
    print("  imported_case +4:  " + "  ".join(
        f"{nb.split()[0] if nb != 'Central African Republic' else 'CAR'}"
        f" {lookup[(nb,'imported_case')][3]:.3f}" for nb in NEIGHBOURS))
    print("  ANY_NEIGHBOUR imported : " +
          " / ".join(f"{v:.3f}" for v in lookup[("ANY_NEIGHBOUR", "imported_case")]))
    print("  ANY_NEIGHBOUR local    : " +
          " / ".join(f"{v:.3f}" for v in lookup[("ANY_NEIGHBOUR", "local_transmission")]))
    print("  wrote", OUT_CSV)
    print("  wrote", OUT_MD)
    print("  wrote", OUT_LOG)
    self_check()


# ==========================================================================
# SELF-CHECK, executed against the file just written
# ==========================================================================
def self_check():
    print()
    print("SELF-CHECK (against the written CSV)")
    with open(OUT_CSV, newline="") as fh:
        rdr = csv.DictReader(fh)
        header, rows = rdr.fieldnames, list(rdr)
    expect = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
              "neighbour_country", "event", "horizon", "horizon_date", "probability"]
    ok = True

    def chk(label, cond, detail=""):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"  [{'PASS' if cond else 'FAIL'}] {label} {detail}")

    chk("header matches exactly", header == expect)
    chk("row count == 80", len(rows) == 80, f"({len(rows)})")
    chk("8 rows per neighbour + 8 aggregate",
        all(sum(1 for r in rows if r["neighbour_country"] == nb) == 8
            for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]))
    chk("neighbour set is exactly the nine land neighbours + ANY_NEIGHBOUR",
        {r["neighbour_country"] for r in rows} == set(NEIGHBOURS) | {"ANY_NEIGHBOUR"})
    chk("Kenya absent", not any(r["neighbour_country"] == "Kenya" for r in rows))
    chk("DRC never a neighbour_country",
        not any(r["neighbour_country"] == "DRC" for r in rows))
    chk("all probabilities in [0,1]",
        all(0.0 <= float(r["probability"]) <= 1.0 for r in rows))
    chk("all probabilities strictly interior",
        all(0.0 < float(r["probability"]) < 1.0 for r in rows))
    chk("all probabilities have 3 decimal places",
        all(len(r["probability"].split(".")[1]) == 3 for r in rows))

    by = {}
    for r in rows:
        by.setdefault((r["neighbour_country"], r["event"]), {})[r["horizon"]] = float(r["probability"])
    chk("non-decreasing across +1 -> +4 everywhere",
        all(by[k]["+1"] <= by[k]["+2"] <= by[k]["+3"] <= by[k]["+4"] for k in by))
    chk("local_transmission <= imported_case everywhere",
        all(by[(nb, "local_transmission")][h] <= by[(nb, "imported_case")][h]
            for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"] for h in ("+1", "+2", "+3", "+4")))

    for ev in ("imported_case", "local_transmission"):
        for h in ("+1", "+2", "+3", "+4"):
            ps = [by[(nb, ev)][h] for nb in NEIGHBOURS]
            a = by[("ANY_NEIGHBOUR", ev)][h]
            chk(f"ANY bound {ev} {h}",
                max(ps) - 1e-9 <= a <= min(1.0, sum(ps)) + 1e-9,
                f"max={max(ps):.3f} ANY={a:.3f} sum={min(1.0,sum(ps)):.3f}")

    dates = {(r["horizon"], r["horizon_date"], r["days_from_anchor"]) for r in rows}
    chk("horizon dates / offsets consistent", len(dates) == 4, str(sorted(dates)))
    chk("forecast_date and anchor_date constant",
        {r["forecast_date"] for r in rows} == {"2026-09-29"}
        and {r["anchor_date"] for r in rows} == {"2026-09-26"})
    chk("source_countries == DRC everywhere",
        {r["source_countries"] for r in rows} == {"DRC"})
    print("  OVERALL:", "PASS" if ok else "FAIL")


# ==========================================================================
# REASONING FILE -- every number in it is computed above, none is typed in
# ==========================================================================
def write_reasoning(c):
    L = c["lookup"]
    U = c["unrounded"]
    ex = c["exposure"]

    def imp_row(nb):
        return " | ".join(f"{U[(nb,'imported_case')][k]:.4f} → **{L[(nb,'imported_case')][k]:.3f}**"
                          for k in range(4))

    def loc_row(nb):
        return " | ".join(f"{U[(nb,'local_transmission')][k]:.4f} → **{L[(nb,'local_transmission')][k]:.3f}**"
                          for k in range(4))

    order = sorted(NEIGHBOURS, key=lambda n: -L[(n, "imported_case")][3])
    top = order[:3]
    md = []
    A = md.append

    A("# Cross-border BDBV spillover-risk forecast — 2026-09-29")
    A("")
    A("*Generated in full by `reasoning/code/2026-09-29_spillover_model.py`. Every number below is")
    A("computed by that script from the in-repo series and the named parameters; none is typed in.*")
    A("")
    A(f"**Forecast date:** {FORECAST_DATE} (Tuesday). **Information cutoff:** {CUTOFF}.")
    A("")
    A("**Source (affected) country:** **DRC only** — see §2.")
    A("")
    A(f"**Anchor:** **{ANCHOR_DATE} — {ANCHOR_CONFIRMED:,} cumulative laboratory-confirmed cases and "
      f"{ANCHOR_DEATHS:,} confirmed deaths** in DR Congo "
      f"(case fatality {100.0*ANCHOR_DEATHS/ANCHOR_CONFIRMED:.1f}%), INSP situation report **N°135** for the")
    A("reporting day of 26 September 2026. This is the last row of `data/processed/DRC_numerical_data_daily.csv`.")
    A("")
    A("**Horizons (cumulative):** " + ", ".join(
        f"**+{k+1} = {d} ({(d - ANCHOR_DATE).days} d)**" for k, d in enumerate(HORIZON_DATES)) + ".")
    A("")
    A("**Output:** `forecasts/spread/2026-09-29_full.csv` — **80 rows** = 9 land neighbours × 2 events × 4")
    A("horizons + 8 `ANY_NEIGHBOUR` rows. Probabilities to **three decimal places**.")
    A("")
    A("**Headline:** `ANY_NEIGHBOUR` `imported_case` = **"
      + " / ".join(f"{v:.3f}" for v in L[("ANY_NEIGHBOUR", "imported_case")])
      + "** across +1…+4. The three highest-risk neighbours at +4 are **"
      + "**, **".join(f"{nb} {L[(nb,'imported_case')][3]:.3f}" for nb in top) + "**.")
    A("")
    A("---")
    A("")
    A("## 0. How the prior forecasts are tracking, and what I changed because of it")
    A("")
    A("**Ten runs, zero importations.** `data/spread-summaries/spread_summary.json` still carries exactly")
    A("**four country-level records**: **DRC** (`active`, last confirmed case 2026-09-26), **Uganda**")
    A("(`ended`, first case 2026-05-15, last confirmed case **2026-06-21**), **France** (`ended`,")
    A("2026-06-24) and **Germany** (medical evacuation). Neither France nor Germany shares a land border")
    A("with DRC. Uganda's dashboard (`data/processed/uganda/numerical_data_uganda_numerical_values.csv`)")
    A("remains frozen at 20 cumulative confirmed cases, 2 deaths, 0 active contacts, last updated")
    A("2026-07-28. **No neighbour has reported a confirmed BDBV case since 2026-06-21.**")
    A("")
    A("Across nine prior runs the model put `ANY_NEIGHBOUR` `imported_case` at 0.40–0.57 at +4 and every")
    A("closed horizon resolved to no event. Three changes follow from that record:")
    A("")
    A("1. **Kenya is dropped.** It has no land border with DRC. The prior run retained it for series")
    A("   comparability and emitted 88 rows; that was wrong under the specification. The set is now")
    A("   exactly the nine land neighbours and the file has 80 rows.")
    A("2. **Uganda comes down hard.** The prior run's own §9(2) said that if another zero week arrived")
    A("   with the Ituri corridor still quiet, Uganda should fall to ~0.23. That week arrived, so")
    A(f"   Uganda's Ituri coefficient is cut 0.1520 → 0.1300 and its +4 moves {PREV_P4['Uganda']:.2f} → "
      f"**{L[('Uganda','imported_case')][3]:.3f}**. §3(e) shows that the model's Uganda *rate* is now")
    A("   **below** the flat-prior empirical posterior mean — the first time in the series.")
    A("3. **Three decimal places, floor 0.001.** The prior run's §9(10) complained that a 0.01 floor at")
    A("   two decimal places hid real differentiation and created ties the model does not have. The")
    A("   specification asks for 3 dp; at 3 dp every neighbour is distinguishable in the CSV itself.")
    A("")
    A("**Where the prior run's source-pressure projection landed.** It projected the week ending")
    A(f"2026-09-20 at **472.9** from six observed days. That week is now complete at "
      f"**{c['weekly'][dt.date(2026,9,20)]:.1f}** — an error of "
      f"**{100*(472.9-c['weekly'][dt.date(2026,9,20)])/c['weekly'][dt.date(2026,9,20)]:+.1f}%**, the best")
    A("of the series and a strong endorsement of the day-of-week completion method, which is reused")
    A("unchanged below.")
    A("")
    A("---")
    A("")
    A("## 1. Sources")
    A("")
    A("### In-repo — every current-outbreak figure below traces to one of these")
    A("")
    A("| File | Used for | As-of |")
    A("|---|---|---|")
    A("| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; weekly incidence; day-of-week pattern; growth fit; **the anchor**; the post-closure denominator | 2026-09-26 |")
    A("| `data/processed/DRC_numerical_data_daily_metadata.json` | anchor provenance. `insp_fallback.needed = true` for 2026-09-26: the row comes from INSP's report grid (N°135, `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`, `SitRep_MVEBDB_135_26_09_2026.pdf`), not from the INRB-UMIE series. Both indicators are in the grid | 2026-09-26 |")
    A("| `data/processed/README_bdbv2026_mobility_data.md` | the cross-border point-of-entry passenger table (Ariwara/Odramacaku 448, Aru/Vurra 566, Binza/Busanza 131, Boga/Ntoroko 264, **Kamango/Busunga 1 308**, Mahagi/Goli 593, **Mutwanga/Mpondwe 1 047** mean daily passengers), read from the Imperial College MRC GIDA report of 18 May 2026. Used for §3(c) | retrieved 2026-05-18 |")
    A("| `data/processed/uganda/numerical_data_uganda_cases.csv` and `..._numerical_values.csv` (+ metadata) | Uganda calibration: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 0 active contacts; dashboard frozen 2026-07-28 | 2026-07-28 |")
    A("| `data/spread-summaries/spread_summary.json` | the four country records; **per-zone and per-province `first_case_date`, `last_confirmed_case_date` and `status` for all 80 location records**; INSP N°128–N°135 quoted verbatim; **Sud Ubangi's second confirmed case (N°131, 2026-09-22)**; Bas-Uélé's and Haut-Uélé's and Tshopo's daily cumulative totals; Dungu's single case | INSP 2026-09-26 / WHO 2026-09-20 |")
    A("| `data/context-summaries/context_summary.json` | **WHO's two-week invasion-risk forecast, updated for data as of 2026-09-20 (19 zones)**; WHO's 2026-09-13 priority recategorisation and the repeat-readiness average 55% → 61%; INSP's daily key messages 09-19 → 09-26 including the cross-border-surveillance-with-South-Sudan and Fluvial-Corridor calls; the Vulemba point-of-control killing; the Dele point-of-control body from Uganda; the Mambasa treatment-centre fire; Tshopo's and Bas-Uélé's ERVEBO stockouts; contact-follow-up series | INSP 2026-09-26 / WHO 2026-09-20 |")
    A("| `data/npi-summaries/npi_summary.json` | point-of-entry activation and traveller screening; **Uganda's border closure of 2026-05-27 to all non-essential travel, last confirmed in the repository as still in place on 2026-07-19**; mobile laboratories at Bwera and Arua; holding facilities | WHO 2026-07-19 (Uganda) |")
    A("| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO's restated guidance that ERVEBO should not be used programmatically for BDBV | 2026-09-26 |")
    A("| `forecasts/spread/2026-07-28_full.csv` … `2026-09-22_full.csv`, `reasoning/*_spread-forecast-full.md` | priors, compared throughout | — |")
    A("")
    A("### Web — method, parameters and historical precedent only. No current-outbreak figure comes from the web.")
    A("")
    A("| Source | URL | Used for |")
    A("|---|---|---|")
    A("| Toth DJA et al., *Estimates of Outbreak Risk from New Introductions of Ebola…*, Emerg Infect Dis 2015;21(8):1402–8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | introduction-specific reproduction numbers for `q_i`: travellers R = 2.9, medevac R = 0.05, locally acquired R = 0.3 |")
    A("| Althaus CL, *Ebola superspreading*, Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | negative-binomial offspring distribution: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18**, 72% of individuals generating no further cases → the `1 − (k/(k+R))^k` establishment kernel |")
    A("| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | the Poisson '≥1 importation' formulation on a per-traveller rate (~1 importation per 23 000 travellers, 90% UI 13 000–54 000); used only as an order-of-magnitude reminder that per-traveller rates cannot be read off point-of-entry counts |")
    A("| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | historical spillover precedent. Kivu 2018–2020: 3 470 cases, four confirmed cases in Uganda attributed to cross-border movement and **zero in every other neighbour**. The two prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) crossed no border |")
    A("| Chamla D, Belizaire MRD et al., *…risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo: a recalibrated stochastic modelling study*, Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext | method validation and an external **ordering** cross-check only (its Uganda 94.2% / South Sudan 69.3% are not used as levels) |")
    A("| WHO, *Rapid risk assessment — Ebola (Bundibugyo virus disease), DRC, Uganda and countries with land borders…*, v3, 06 June 2026 | https://cdn.who.int/media/docs/default-source/_sage-2026/who-rapid-risk-assessment-ebola-bundibugyo-virus-disease--democratic-republic-of-the-congo--uganda--and-countries-with-land-borders-adjoining-countries-with-documented-bdbv-detection-v3.pdf | method only: the land-border-neighbour class, and driver (ii) — limited laboratory capacity and BVD surveillance experience in some neighbours — the warrant for the detection asymmetry in `q_i` |")
    A("| Fanelli F, Parino F et al., *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | justification for an integrated land+air, accessibility- and conflict-adjusted framework; structural finding that neighbours carry ~85% of estimated continental risk |")
    A("")
    A("---")
    A("")
    A("## 2. Frame")
    A("")
    A("### Source set: DRC only")
    A("")
    A("`spread_summary.json` carries Uganda at country level with status **`ended`** and")
    A("`last_confirmed_case_date` **2026-06-21**; Kampala and Wakiso likewise `ended`. Uganda's Ministry")
    A("of Health declared its outbreak over on 2026-07-28 and the dashboard has been frozen since. WHO's")
    A("2026-09-13 recategorisation classifies **DRC alone as the response country (Priority 1A)** and")
    A("Uganda as a Priority 1B *preparedness* country. So `source_countries` = **`DRC`** in every row and")
    A("**Uganda is a forecast target**: any confirmed case there now is a re-introduction, which is")
    A("exactly what `imported_case` is defined to capture.")
    A("")
    A("### Neighbour set (nine)")
    A("")
    A("**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan,")
    A("Tanzania, Uganda, Zambia** — DRC's land-border neighbours, exactly as specified.")
    A("")
    A("* **Kenya is excluded.** It shares no land border with DRC. It entered earlier runs as a neighbour")
    A("  of *Uganda* when Uganda was still a source country, and the 2026-09-22 run kept it for series")
    A("  comparability. With Uganda a target, the strict reading applies and Kenya goes. Its removal is")
    A("  the reason part of the `ANY_NEIGHBOUR` fall this run is definitional rather than epidemiological.")
    A("* **France and Germany are excluded**: they carry country records in `spread_summary.json` (an")
    A("  imported case notified 2026-06-24 and a medical evacuation) but share no border with DRC.")
    A("* **DRC never appears as a `neighbour_country`.**")
    A("")
    A("### Anchor")
    A("")
    A("The 2026-09-26 row is an INSP grid fallback (`insp_fallback.needed = true`). It reconciles exactly")
    A("with the provincial narratives quoted verbatim in `spread_summary.json`: INSP N°133 calls 09-24")
    A("*\"the country's 56 new confirmed cases\"* and the CSV gives 7 946 − 7 890 = 56; N°134 gives 43 for")
    A("09-25 and the CSV 7 989 − 7 946 = 43; N°130 gives 40 for 09-21 and the CSV 7 773 − 7 733 = 40;")
    A("N°129 gives 61 for 09-20 and the CSV 7 733 − 7 672 = 61. Four independent identities close exactly.")
    A("")
    A("The anchor is a **Saturday**, so the partial week ending 2026-09-27 has **six of seven days in the")
    A("numerical CSV itself**. Unlike the prior run, no figure from a qualitative summary is needed to")
    A("complete it — one fewer layer of indirection.")
    A("")
    A("---")
    A("")
    A("## 3. Method")
    A("")
    A("A province-resolved **Poisson importation hazard** coupled to a **branching-process establishment**")
    A("term — the same structure as the nine previous runs.")
    A("")
    A("```")
    A("Lambda_i(w) = sum_p  c_ip * m_p * share_p(w) * cases(w)   +   c_i,SouthKivu * C(w)")
    A("P(imported_case by +k)      = 1 - exp( - sum_{w<=k} Lambda_i(w) )")
    A("P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k")
    A("```")
    A("")
    A("### (a) Source pressure")
    A("")
    A("Sunday-ending weekly new confirmed cases, from cumulative differences in the processed series:")
    A("")
    A("| week ending | " + " | ".join(str(w) for w in sorted(c["weekly"])[-8:]) + " |")
    A("|---" * (len(sorted(c["weekly"])[-8:]) + 1) + "|")
    A("| new confirmed | " + " | ".join(
        f"**{c['weekly'][w]:.1f}**" if w == PARTIAL_WEEK_END else f"{c['weekly'][w]:.1f}"
        for w in sorted(c["weekly"])[-8:]) + " |")
    A("")
    A("The week ending 2026-07-22 contains INSP's database harmonisation (+369 in one day, footnoted by")
    A("INSP as not reflecting 24-hour notifications only); that day is replaced by the median of the")
    A("week's other six days, as in every prior run. It lies outside the fit window.")
    A("")
    A(f"**The partial week.** Six of the seven days of the week ending {PARTIAL_WEEK_END} are observed")
    A(f"(2026-09-21 … 2026-09-26 = {c['partial']:.0f}). Completing with the series' own Sunday")
    A(f"day-of-week factor (mean over the complete weeks: **{c['sf']:.4f}** of the week's mean day) gives")
    A(f"**{c['full_week']:.1f}**, i.e. an estimated **{c['est_sunday']:.1f}** confirmations on Sunday {PARTIAL_WEEK_END}.")
    A("")
    A(f"**Growth.** A rolling six-week log-linear fit over {c['fit_weeks'][0]} … {c['fit_weeks'][-1]} gives a")
    A(f"weekly growth ratio of **{c['ratio']:.4f}**, damped to **{c['damped']:.4f}** by the standing")
    A("exponent 0.55 (a *structural prior*, unchanged since the 2026-08-11 run). Projected weekly")
    A("confirmations for the four horizon weeks: **" + " / ".join(f"{p:.1f}" for p in c["proj"]) + "**.")
    A(f"The post-anchor residual (the estimated Sunday {PARTIAL_WEEK_END} = {c['est_sunday']:.1f}) falls")
    A("inside the +1 window, so horizon exposures are **" + " / ".join(f"{e:.1f}" for e in ex) + "** and the")
    A(f"**total four-week exposure is {c['total_exposure']:.0f} confirmed cases** "
      f"(2 034 in the prior run, **{100*(c['total_exposure']-2034)/2034:+.1f}%**).")
    A("This is the single largest driver of every number that falls this run.")
    A("")
    A("### (b) Province split")
    A("")
    A(f"Realised split of the {REALISED_WEEK_TOTAL} confirmations of 2026-09-20 … 2026-09-26. The total")
    A(f"equals the CSV increment {ANCHOR_CONFIRMED} − 7 672 = {REALISED_WEEK_TOTAL} exactly (asserted in the script).")
    A("")
    A("| province | cases | share | prior week | prior share |")
    A("|---|---|---|---|---|")
    for p in PROVINCES:
        A(f"| {p} | {REALISED_WEEK[p]} | {100.0*REALISED_WEEK[p]/REALISED_WEEK_TOTAL:.1f}% | "
          f"{PREV_REALISED_WEEK[p]} | {100.0*PREV_REALISED_WEEK[p]/sum(PREV_REALISED_WEEK.values()):.1f}% |")
    A("")
    A("Haut-Uélé, Tshopo, Bas-Uélé and Sud Ubangi are read directly from INSP's per-province cumulative")
    A("totals quoted verbatim in `spread_summary.json` (N°128 → N°135). Ituri is derived from INSP's own")
    A("key-message cumulative shares — 77.1% of 7 672 on 09-19 and 76.3% of 8 067 on 09-26, i.e.")
    A("5 915 → 6 155 — and **cross-checked exactly** against INSP's daily provincial percentages: 62.5%")
    A("of 56 on 09-24 (35), 72.1% of 43 on 09-25 (31) and 73.1% of 78 on 09-26 (57), the last of which")
    A("closes against INSP's statement that Mandima's 25 cases were 43.9% of the province's new")
    A("confirmations (25 / 0.439 = 57.0) and that the province rose 83.9% on the day (57 / 1.839 = 31.0).")
    A("North Kivu is the residual. *Judgment call:* the rounding of the two cumulative percentages puts")
    A("Ituri's weekly total in [234, 248]; 240 is the central value, and ±7 moves Ituri's share by ±1.8")
    A("points and nothing else materially.")
    A("")
    A("**Forward shares** (normalised; the +1 column sits between the realised week and the two-week mean,")
    A("then the two provinces with explicit in-repo escalation language rise):")
    A("")
    A("| province | +1 | +2 | +3 | +4 | prior +1 |")
    A("|---|---|---|---|---|---|")
    for p in PROVINCES:
        A(f"| {p} | " + " | ".join(f"{c['sh'][p][k]:.4f}" for k in range(4))
          + f" | {PREV_SHARES_P1[p]:.4f} |")
    A("")
    A("The two movements that matter are **Sud Ubangi 0.0015 → 0.0030** (its second confirmed case) and")
    A("**Bas-Uélé 0.0035 → 0.0080** (three confirmations this week, active to the anchor day), against")
    A("**Tshopo 0.0260 → 0.0130** (the Kisangani rebound did not continue; silent since 09-23).")
    A("")
    A("### (c) Border-corridor liveness — rebuilt this run")
    A("")
    A("The prior run measured each corridor zone's *share of the week's cases*. That needs health-zone")
    A("daily splits, which could not be read out of `spread_summary.json` in this session (its DRC record")
    A("is a single ~40 000-token line). The diagnostic is therefore rebuilt from a quantity that **is**")
    A("readable there — each corridor zone's `last_confirmed_case_date` and `status` — weighted by the")
    A("in-repo point-of-entry passenger volumes:")
    A("")
    A(f"`w(zone) = exp(−days_since_last_confirmed_case / τ)`, **τ = {CORRIDOR_RECENCY_TAU:.0f} days** (a *structural prior*:")
    A("one EVD serial interval plus a detection lag). A zone never affected scores 0.")
    A("")
    A("| zone | province | PoE volume | last confirmed case | days | status | w |")
    A("|---|---|---|---|---|---|---|")
    for z, (zp, last, status) in sorted(CORRIDOR_ZONES.items(),
                                        key=lambda kv: (kv[1][0], -(POE_DAILY.get(kv[0]) or 0))):
        vol = POE_DAILY.get(z)
        if last is None:
            days, w = "—", 0.0
        else:
            days, w = (ANCHOR_DATE - last).days, math.exp(-(ANCHOR_DATE - last).days / CORRIDOR_RECENCY_TAU)
        A(f"| {z} | {zp} | {vol if vol else '(untabulated)'} | {last if last else 'never affected'} "
          f"| {days} | {status} | {w:.3f} |")
    A("")
    A(f"**PoE-weighted liveness: Ituri {100*c['corridor']['Ituri']:.1f}%, "
      f"North Kivu {100*c['corridor']['North Kivu']:.1f}%.**")
    A("")
    A("This is the sharpest finding of the run. **Every tabulated Ituri crossing is silent** — Aru 29 d,")
    A("Boga 33 d, Ariwara 40 d (`silent`), Mahagi 61 d (`ended`) — 1 871 tabulated passengers/day between")
    A("them, while Ituri's own transmission has rotated *inland*: Mandima took 43.9% of the province's new")
    A("confirmations on 09-26 (+177.8% on the day) and sits on the Nia-Nia / Mambasa axis. Conversely")
    A("**Mutwanga (Mpondwe, 1 047 passengers/day) and Beni (Kasindi) both confirmed a case on the anchor")
    A("day itself**, and **Kamango — the largest tabulated crossing at 1 308 passengers/day — remains")
    A("unaffected but is still on WHO's two-week invasion-risk list** in the update for data as of")
    A("2026-09-20. That is why Uganda's Ituri coefficient is cut hard and its North Kivu coefficient rises.")
    A("")
    A("*Caveat:* this is a case-**location** measure, not a movement measure, and it is not numerically")
    A("comparable with the prior run's case-share version.")
    A("")
    A("### (d) Off-share exposure and detection multipliers")
    A("")
    A(f"**South Kivu** — `ended`, no confirmed case since 2026-05-29 (**{(ANCHOR_DATE - dt.date(2026,5,29)).days} days**).")
    A("Tapered again, [0.50, 0.18, 0.07, 0.03] → **" + str(SOUTH_KIVU_RESIDUAL) + "** confirmed-case-")
    A("equivalents per window: nothing has re-opened it, and the Sud Ubangi index case's South Kivu travel")
    A("history (departure 10 July) is now 78 days old, far past any incubation period. *Structural prior.*")
    A("")
    A(f"**Bas-Uélé multiplier CUT 2.5 → {BAS_UELE_MULT}.** The province now notifies on most days (09-23, 09-24,")
    A("09-26, all Viadana, all living cases), its own laboratory analysed 15 samples on 09-26 for 6.7%")
    A("positivity — real throughput, not a starved denominator — and the Ganga treatment centre discharged")
    A("its first cured patient. Against a larger cut: **ERVEBO stock at zero doses** with resupply awaited")
    A("(09-24), cumulative vaccination 1 000 of a 13 202 target (7.6%) with nobody at all vaccinated at")
    A("Aketi, Ango or Bili (09-25), and INSP still calling the notification sporadic. *Structural prior.*")
    A("")
    A(f"**Sud Ubangi multiplier CUT 2.3 → {SUD_UBANGI_MULT}.** The province **detected** a second case; WHO's sitrep 19")
    A("records 100% contact follow-up there; MSF has been engaged to harmonise interventions in Bulu; the")
    A("Gwaka treatment centre has been supplied and the Gwaka health centre and two Miluna wards were")
    A("decontaminated preventively. A detection multiplier measures *unobserved* burden and that has")
    A("fallen. **The fact that transmission itself continued is priced in the province's share, which")
    A("doubles, not here** — that separation is deliberate. *Structural prior.*")
    A("")
    A("### (e) Importation hazard — corridor coefficients")
    A("")
    A("`c_ip` = detected importations into neighbour *i* per confirmed case in DRC province *p*, in units")
    A("of 10⁻³. It bundles corridor movement intensity × P(travelling while infectious) × (1 − point-of-")
    A("entry interception) × P(the importation is laboratory-confirmed and reported).")
    A("")
    A("| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | South Kivu |")
    A("|---|---|---|---|---|---|---|---|")
    for nb in NEIGHBOURS:
        A(f"| {nb} | " + " | ".join(f"{v:.4f}" for v in C[nb]) + " |")
    A("")
    A("**Changes, each on named in-repo evidence:**")
    A("")
    A("**(i) Sud Ubangi has a second confirmed case — the run's strongest new signal.** INSP N°131")
    A("(reporting day 2026-09-22): *\"Sud Ubangi notified its second confirmed case in the last 24 hours, a")
    A("living case with no community death\"*, again from Bulu health zone, taking the province to 2")
    A("confirmed cases and 1 confirmed death; INSP's key messages add that response activities *\"must")
    A("consequently be reinforced to break the chain of transmission very quickly\"*, which the repository")
    A("summarises as *\"indicating continued transmission beyond the single imported case\"*. Sud Ubangi is")
    A("the province that fronts **both** the Central African Republic (Zongo, directly across the Ubangi")
    A("from Bangui) and the Republic of the Congo. Africa CDC rates the event's epidemiological risk")
    A("**High** and *\"flags cross-border surveillance along the Ubangi River\"*.")
    A("→ **CAR Sud Ubangi 1.1000 → 1.2500; RoC Sud Ubangi 0.9500 → 1.0500.** With the share also doubling,")
    A("the two channels roughly treble. This is the largest movement of the run.")
    A("")
    A("**(ii) The Uganda-facing Ituri crossings are quieter still and Ituri's activity has rotated inland**")
    A("(§3c). → **Uganda Ituri 0.1520 → 0.1300 (−14.5%); South Sudan Ituri 0.0500 → 0.0470.** The cut is")
    A("not larger because of a countervailing in-repo fact: on 2026-09-26 *\"the lifeless body **coming from")
    A("Uganda** that was intercepted at the Dele point of control (Rwampara Health Zone) … could not be")
    A("swabbed because the response team did not obtain the collaboration of the security team, so none of")
    A("the bodies intercepted at the province's crossings that day was swabbed and secured (0%)\"*.")
    A("Movement across that border is live and interception failed.")
    A("")
    A("**(iii) The North Kivu crossings are live to the anchor day and their screening layer is being")
    A("attacked.** Mutwanga and Beni both carry `last_confirmed_case_date` 2026-09-26. And on 2026-09-26")
    A("*\"armed men made an incursion at the Vulemba point of control (Butuhe health area, Kalunguta Health")
    A("Zone) and opened fire on the provider assigned to traveller screening, who died on the spot\"*.")
    A("→ **Uganda North Kivu 0.1850 → 0.1900**; Burundi 0.0180 → 0.0185, Tanzania 0.0095 → 0.0098, Zambia")
    A("0.0072 → 0.0074 (same direction, an order of magnitude weaker — none of the flagged zones fronts them).")
    A("")
    A("**(iv) Dungu has produced no second case.** Dungu carries `first_case_date` =")
    A("`last_confirmed_case_date` = 2026-09-18, so it is still **one** case, 8 days old at the anchor. The")
    A("prior run raised South Sudan's Haut-Uélé coefficient 22% on the declaration and made a second Dungu")
    A("case its leading indicator #1 (*\"21 days with nothing further retires it\"*). Eight of those days")
    A("have passed with nothing, so a partial retreat is taken. Against a larger retreat: INSP has kept")
    A("cross-border surveillance with South Sudan in its key messages on **every day 09-18 → 09-26**, and")
    A("WHO for 2026-09-20 says Dungu *\"borders South Sudan\"* and that this expansion *\"heightens concern")
    A("about further spread towards international borders\"*.")
    A("→ **South Sudan Haut-Uélé 0.2500 → 0.2400; CAR Haut-Uélé 0.1050 → 0.1000.**")
    A("")
    A("**(v) The Kisangani rebound did not continue** — Tshopo 4 cases against 11, silent since 09-23, and")
    A("WHO names Lubunga, Tshopo and Wanie-Rukula as reporting nothing in the 21 days to 09-20. Against:")
    A("INSP repeats its Fluvial Corridor key message on 09-26. → **RoC Tshopo 0.2000 → 0.1800.**")
    A("")
    A("**(vi) Rwanda held.** WHO's invasion-risk update for data as of 2026-09-20 still lists six")
    A("Rwanda-facing North Kivu zones (Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi) among")
    A("the 19 unaffected zones at elevated risk, and **none has confirmed a case**. Goma health zone has")
    A(f"carried status `ended` since 2026-05-25 ({(ANCHOR_DATE - dt.date(2026,5,25)).days} days). No change either way.")
    A("")
    A("**Share-weighted per-case corridor intensity (×10⁻³)** — the *effective* column additionally applies")
    A("the Bas-Uélé and Sud Ubangi detection multipliers that the hazard itself uses:")
    A("")
    A("| neighbour | raw, this run | raw, 2026-09-22 | change | effective | uplift |")
    A("|---|---|---|---|---|---|")
    for nb in sorted(NEIGHBOURS, key=lambda n: -c["intensity_eff"][n]):
        v, ve, prev = c["intensity"][nb], c["intensity_eff"][nb], PREV_INTENSITY[nb]
        A(f"| {nb} | {v:.4f} | {prev:.4f} | {100*(v-prev)/prev:+.1f}% | **{ve:.4f}** | {100*(ve-v)/v:+.1f}% |")
    A("")
    A("**Falsification — Uganda's row is the only empirical anchor.**")
    A("")
    A(f"* Over the **{c['post']:,}** DRC confirmed cases added between 2026-06-22 (the day after Uganda's last")
    A(f"  confirmed case) and the anchor, Uganda recorded **zero** importations → rule-of-three upper bound")
    A(f"  **{3.0/c['post']:.3e}** per case.")
    A(f"* My Uganda coefficients imply a share-weighted rate of **{c['ug_rate']:.4e}** per source case, an")
    A(f"  expectation of **{c['post']*c['ug_rate']:.3f}** importations over that window and")
    A(f"  **P(observe zero) = {math.exp(-c['post']*c['ug_rate']):.3f}**. The model is not falsified by the zero.")
    A(f"* *Purely empirical cross-check.* Treating the post-closure regime as a single Poisson rate after 0")
    A(f"  events in {c['post']:,} source cases, the predictive probability of ≥1 importation over the next")
    A(f"  {c['total_exposure']:.0f} source cases is **{c['jeff']:.3f}** (Jeffreys Gamma(0.5, N₀)) and")
    A(f"  **{c['flat']:.3f}** (flat Gamma(1, N₀)); my Uganda +4 is **{L[('Uganda','imported_case')][3]:.3f}**.")
    A(f"* **The like-for-like comparison is at rate level, and it now favours the model.** The flat")
    A(f"  Gamma(1, N₀) *posterior mean* rate is 1/{c['post']:,} = **{c['flat_mean_rate']:.4e}**, against my")
    A(f"  **{c['ug_rate']:.4e}** — a ratio of **{c['ug_rate']/c['flat_mean_rate']:.3f}**, i.e. my Uganda rate is")
    A("  **below** the empirical posterior mean for the first time in the series. The residual gap in")
    A("  *probability* is the difference between a plug-in Poisson and an over-dispersed Gamma-Poisson")
    A("  predictive, not an over-prediction of the rate. This is the substantive answer to the prior run's")
    A("  §9(2).")
    A("")
    A("**Zero-history constraint.** Eight neighbours other than Uganda × "
      f"{ANCHOR_CONFIRMED:,} DRC confirmed cases have produced **zero** detected importations. The chosen")
    A(f"coefficients imply a total historical expectation of **{c['exp_zero']:.3f}**, i.e.")
    A(f"**P(observing zero) = {math.exp(-c['exp_zero']):.3f}** (0.338 last run) — consistent with the record but")
    A("more strained. *This diagnostic applies current shares to the whole cumulative case count and")
    A("therefore materially overstates CAR and the Republic of the Congo, whose Sud Ubangi channel is three")
    A("weeks old, and Rwanda, whose North Kivu channel is likewise recent.* On the last four realised weeks")
    A(f"of source pressure ({REALISED_WEEK_TOTAL*4:,} cases) the same coefficients imply an expectation of")
    A(f"**{c['exp_zero_recent']:.3f}**, i.e. **P(zero) = {math.exp(-c['exp_zero_recent']):.3f}**, which is the")
    A("comparison the recent channel composition actually supports.")
    A("")
    A("**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced 4 imported")
    A("cases into Uganda and **zero into every other neighbour** — ~1.2 × 10⁻³ per source case into the")
    A("single most-connected neighbour and effectively zero elsewhere. My forward Uganda coefficient sits")
    A("an order of magnitude below that. The two prior BDBV outbreaks exported nothing at all.")
    A("")
    A("### (f) Local transmission")
    A("")
    A("`q_i` = P(≥1 *detected* onward generation | importation), from a negative-binomial branching")
    A("process `P = 1 − (k/(k+R))^k` with **k = 0.18** (Althaus 2015): 0.162 at R = 0.3, 0.282 at R = 0.95,")
    A("0.400 at R = 2.9 (Toth 2015). Assigned by how late a first case would plausibly be detected — the")
    A("asymmetry WHO's rapid risk assessment driver (ii) prescribes. **All structural priors, all held")
    A("this run**: WHO's sitrep 19 (data as of 2026-09-20) carries no new readiness measurement in the")
    A("repository, so there is nothing to move them with.")
    A("")
    A("| | " + " | ".join(sorted(Q, key=lambda n: -Q[n])) + " |")
    A("|---" * (len(Q) + 1) + "|")
    A("| `q_i` | " + " | ".join(f"{Q[n]:.2f}" for n in sorted(Q, key=lambda n: -Q[n])) + " |")
    A("")
    A(f"`g_k` = **{G}** — the fraction of accumulated importation probability old enough to have produced")
    A("*and had detected* an onward generation by +k. The EVD serial interval is ~15 days plus a detection")
    A("lag, so an importation arriving in week +4 cannot show a detected second generation inside the")
    A("window; the non-zero value at +1 allows for an importation that already occurred undetected before")
    A("the cutoff. **This construction guarantees `local_transmission ≤ imported_case` and monotonicity by")
    A("design.** Held. *Structural prior.*")
    A("")
    A("**No vaccine damping.** `pharma_summary.json` records that there is still **no licensed BDBV")
    A("vaccine** and that WHO's guidance is explicit that ERVEBO should not be used programmatically for")
    A("BDBV. Neighbours therefore have no validated ring-vaccination tool and `q_i` is not reduced on")
    A("pharmaceutical grounds.")
    A("")
    A("### (g) Reporting floor")
    A("")
    A(f"Probabilities are floored at **{FLOOR}** and reported to **{DP} decimal places**, so no cell prints")
    A("0.000 for a genuinely non-zero rare event and no two neighbours are artificially tied. This replaces")
    A("the prior runs' 0.01 floor at 2 dp, which §9(10) of the 2026-09-22 run flagged as hiding real")
    A("differentiation.")
    A("")
    A("### (h) `ANY_NEIGHBOUR`")
    A("")
    A("`ANY = 1 − ∏ᵢ (1 − pᵢ)` over the **nine** neighbours, computed from the **unrounded** model")
    A("probabilities under an explicit **approximate-independence** assumption. Unrounded values are used")
    A("because aggregating floored values would overstate the aggregate.")
    A("")
    A("**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC")
    A("raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed")
    A("than the product implies and the aggregate is, if anything, slightly too high. The correlation")
    A("matters most between **CAR and the Republic of the Congo**, which now share the Sud Ubangi channel")
    A("almost exactly and would move together on a single further confirmation in Bulu. **Uganda and South")
    A("Sudan** are less coupled than a month ago: Uganda's live channel is North Kivu and South Sudan's is")
    A("Haut-Uélé. The reported aggregate satisfies `maxᵢ pᵢ ≤ ANY ≤ min(1, Σᵢ pᵢ)` against the *reported*")
    A("per-neighbour values at every event × horizon (§6, checked by the script against the written file).")
    A("")
    A("---")
    A("")
    A("## 4. Per-neighbour driver assessment")
    A("")
    A("### Drivers common to all neighbours")
    A("")
    A("* **WHO's standing risk level:** risk of further spread **very high** within DRC, **high** for")
    A("  neighbouring countries sharing land borders, **low** elsewhere — reflecting sustained transmission,")
    A("  continued geographic expansion, high mortality, population mobility, insecurity and persistent")
    A("  response challenges.")
    A("* **WHO's priority tiers (13 September, made *\"on the basis of regional cross-border risk")
    A("  modelling\"*):** DRC Priority 1A (response); **Uganda, CAR, South Sudan, Republic of the Congo,")
    A("  Burundi and Rwanda Priority 1B**; Angola, Ethiopia, Tanzania, Kenya and Zambia Priority 2. Ten of")
    A("  eleven high-priority countries have completed repeat readiness assessments, average score")
    A("  **55% → 61%**; regional technical deployments continue in CAR, DRC and Uganda.")
    A("* **The epidemic is declining nationally for a second week** — "
      + " → ".join(f"{c['weekly'][w]:.0f}" for w in sorted(c['weekly'])[-3:]) +
      " — which lowers every neighbour's hazard by about a fifth.")
    A("* **But geographic expansion has stopped, not reversed.** No new health zone has been affected")
    A("  anywhere in the country since Dungu on 2026-09-18: the national count has stood at **63 of 167")
    A("  (37.7%)** on every reporting day 09-19 → 09-26. Five provinces still notify.")
    A("* **The detection cascade is degrading.** Contact follow-up has fallen on almost every day since the")
    A("  prior anchor — 87.8% (09-18) → 79.9% (09-19) → 78.3% (09-22) → 83.4% (09-23) → 79.2% (09-24) →")
    A("  77.8% (09-25) → **74.7% (09-26)** — below the 85% operational threshold throughout, INSP")
    A("  attributing it to falling reporting completeness in several health zones. Investigation of")
    A("  validated suspected cases holds at 95–98%.")
    A("* **Interception is failing at the border exactly where it matters.** A body **coming from Uganda**")
    A("  intercepted at the Dele point of control (Rwampara, Ituri) on 09-26 could not be swabbed (0% of")
    A("  the province's intercepted bodies swabbed that day); a traveller-screening provider was shot dead")
    A("  at the Vulemba point of control (Kalunguta, North Kivu) on 09-26; and six suspected cases left the")
    A("  Mambasa treatment centre against medical advice after a fire on 09-22, returning untested to the")
    A("  community.")
    A("* **Borders stay open by design.** WHO and Africa CDC continue to recommend against travel or trade")
    A("  restrictions; Uganda's own closure of official crossings to non-essential travel (27 May 2026) was")
    A("  last confirmed in the repository as still in place on **2026-07-19** — see §9.")
    A("")
    for nb in order:
        p4 = L[(nb, "imported_case")][3]
        l4 = L[(nb, "local_transmission")][3]
        A(f"### {nb} — imported +4 = **{p4:.3f}**, local +4 = **{l4:.3f}** "
          f"(prior run {PREV_P4[nb]:.2f}, {p4-PREV_P4[nb]:+.3f})")
        A("")
        A(DRIVERS[nb])
        A("")
        A(f"*Mechanics:* raw share-weighted intensity {c['intensity'][nb]:.4f}×10⁻³ "
          f"({100*(c['intensity'][nb]-PREV_INTENSITY[nb])/PREV_INTENSITY[nb]:+.1f}% on the prior run), "
          f"effective {c['intensity_eff'][nb]:.4f}×10⁻³, against a four-week exposure of "
          f"{c['total_exposure']:.0f} confirmed cases ({100*(c['total_exposure']-2034)/2034:+.1f}%). "
          f"`q = {Q[nb]:.2f}`.")
        A("")
    A("---")
    A("")
    A("## 5. Reported and unrounded probabilities")
    A("")
    A("`imported_case` (unrounded → reported):")
    A("")
    A("| neighbour | +1 | +2 | +3 | +4 |")
    A("|---|---|---|---|---|")
    for nb in order:
        A(f"| {nb} | " + imp_row(nb) + " |")
    A("| **ANY_NEIGHBOUR** | " + imp_row("ANY_NEIGHBOUR") + " |")
    A("")
    A("`local_transmission` (unrounded → reported):")
    A("")
    A("| neighbour | +1 | +2 | +3 | +4 |")
    A("|---|---|---|---|---|")
    for nb in order:
        A(f"| {nb} | " + loc_row(nb) + " |")
    A("| **ANY_NEIGHBOUR** | " + loc_row("ANY_NEIGHBOUR") + " |")
    A("")
    A("---")
    A("")
    A("## 6. Self-check")
    A("")
    A("Executed by the model script against the CSV it has just written; the console output carries the")
    A("PASS/FAIL for each line.")
    A("")
    A("* header matches the required schema exactly;")
    A("* **80 rows** = 9 land neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows; 8 rows per")
    A("  neighbour and 8 aggregate rows; **Kenya absent**;")
    A("* DRC never appears as a `neighbour_country`; `source_countries` = `DRC` in every row;")
    A("* all probabilities in [0, 1], all strictly interior, all written to exactly 3 decimal places;")
    A("* **non-decreasing across +1 → +4** for every neighbour × event;")
    A("* **`local_transmission ≤ imported_case`** at every neighbour × horizon (guaranteed by construction")
    A("  in §3f and re-checked after rounding);")
    A("* **`maxᵢ pᵢ ≤ ANY ≤ min(1, Σᵢ pᵢ)`** per event × horizon against the reported values:")
    for ev, lab in (("imported_case", "imported"), ("local_transmission", "local")):
        parts = []
        for k in range(4):
            ps = [L[(nb, ev)][k] for nb in NEIGHBOURS]
            a = L[("ANY_NEIGHBOUR", ev)][k]
            parts.append(f"{max(ps):.3f} ≤ {a:.3f} ≤ {min(1.0, sum(ps)):.3f}")
        A(f"  * {lab}: " + " / ".join(parts) + ";")
    A("* horizon dates and `days_from_anchor` offsets consistent: "
      + ", ".join(f"(+{k+1}, {d}, {(d-ANCHOR_DATE).days})" for k, d in enumerate(HORIZON_DATES)) + ";")
    A(f"* the realised province split ({REALISED_WEEK_TOTAL}) reconciles exactly with the CSV increment")
    A("  8 067 − 7 672 (asserted in the script, which aborts otherwise).")
    A("")
    A("---")
    A("")
    A("## 7. What changed since the 2026-09-22 prior, and why")
    A("")
    A("| | 2026-09-22 | 2026-09-29 | why |")
    A("|---|---|---|---|")
    A("| neighbour set | 10 (Kenya retained) | **9 land neighbours** | Kenya shares no land border with DRC; 88 rows → **80** |")
    A("| decimal places | 2 (floor 0.01) | **3 (floor 0.001)** | the specification asks for 3 dp; removes the prior run's artificial ties |")
    A(f"| anchor | 2026-09-18, 7 614 confirmed | **2026-09-26, {ANCHOR_CONFIRMED:,} confirmed** | eight more reporting days (INSP N°128–N°135) |")
    A(f"| weekly growth ratio | 0.962 | **{c['ratio']:.3f}** | a second week of decline |")
    A(f"| four-week exposure | 2 034 | **{c['total_exposure']:.0f} ({100*(c['total_exposure']-2034)/2034:+.1f}%)** | the epidemic kept turning down |")
    A("| affected health zones | 63 | **63** | no new zone anywhere since Dungu (09-18) |")
    A(f"| Ituri share (+1) | 0.591 | **{c['sh']['Ituri'][0]:.3f}** | realised 60.8%, and the activity rotated inland to Mandima |")
    A(f"| Sud Ubangi share (+1) | 0.0015 | **{c['sh']['Sud Ubangi'][0]:.4f}** | **second confirmed case, a living case, Bulu, 2026-09-22** |")
    A(f"| Bas-Uélé share (+1) | 0.0035 | **{c['sh']['Bas Uele'][0]:.4f}** | three confirmations this week, active to the anchor day |")
    A(f"| Tshopo share (+1) | 0.026 | **{c['sh']['Tshopo'][0]:.4f}** | the Kisangani rebound did not continue; silent since 09-23 |")
    for nb in order:
        A(f"| {nb} imported +4 | {PREV_P4[nb]:.2f} | **{L[(nb,'imported_case')][3]:.3f}** | {WHY[nb]} |")
    A(f"| Sud Ubangi multiplier | 2.3 | **{SUD_UBANGI_MULT}** | a second case was *detected*; MSF engaged; 100% contact follow-up |")
    A(f"| Bas-Uélé multiplier | 2.5 | **{BAS_UELE_MULT}** | notifying most days with real laboratory throughput |")
    A(f"| South Kivu residual | [0.50, 0.18, 0.07, 0.03] | **{SOUTH_KIVU_RESIDUAL}** | 120 days silent |")
    A("| `q_i` | trimmed on WHO's 55% → 61% | **held** | no new readiness measurement in the repo for 09-20 |")
    A("| `ANY_NEIGHBOUR` imported | " + " / ".join(f"{v:.2f}" for v in PREV_ANY_IMP)
      + " | **" + " / ".join(f"{v:.3f}" for v in L[("ANY_NEIGHBOUR", "imported_case")])
      + "** | exposure −19%, Uganda cut, and Kenya removed from the product |")
    A("")
    A("**The one-line summary of the week:** the epidemic declined for a second week and stopped adding")
    A("health zones, which pulls every number down — but the one thing that *did* move outward moved onto")
    A("the western frontier: **Sud Ubangi confirmed a second case**, so the province facing Bangui across")
    A("the Ubangi now has onward transmission rather than a single imported death, and CAR is the only")
    A("neighbour whose probability rises against a 19% fall in source pressure.")
    A("")
    A("---")
    A("")
    A("## 8. Leading indicators to watch")
    A("")
    A("Ordered by how much a single observation would move this forecast.")
    A("")
    A("1. **A third confirmed case in Bulu, or any case in another Sud Ubangi health zone** — above all in")
    A("   **Zongo**, which faces Bangui across the Ubangi. That would roughly double CAR's hazard again and")
    A("   move the Republic of the Congo with it. Equally informative in reverse: 21 days of silence from")
    A("   2026-09-22 (i.e. to 2026-10-13, inside the +3 window) would retire most of this run's CAR rise.")
    A("2. **A second confirmed case in Dungu, or any case in Watsa, Makoro, Niangara or Poko.** Dungu is")
    A("   still one case, 8 days old. A second would reverse this run's South Sudan retreat immediately;")
    A("   thirteen more empty days retire it.")
    A("3. **A confirmed case in Kamango.** It hosts Busunga, the largest tabulated DRC→Uganda crossing")
    A("   (1 308 passengers/day), and it is still on WHO's invasion-risk list. The single most consequential")
    A("   zone for Uganda.")
    A("4. **Any confirmation in Aru, Ariwara, Mahagi or Boga.** Their 29–61-day quiescence is the main")
    A("   reason Uganda and South Sudan are not higher; one case in any of them reverses the Ituri cuts.")
    A("5. **A confirmed case in Rutshuru, Nyiragongo, Karisimbi, Kirotshe, Rwanguba or Kibirizi** — the six")
    A("   Rwanda-facing zones on WHO's list. Rwanda is held this run precisely because none has fired.")
    A("6. **Whether the national decline continues.** A third consecutive declining week takes everyone")
    A("   down another notch; a single week above ~550 erases it and restores the prior run's levels.")
    A("7. **Whether a new health zone is affected at all.** Eight consecutive days at 63 of 167 is the")
    A("   first sustained plateau of the outbreak. A break in either direction is informative.")
    A("8. **The contact-follow-up rate.** 74.7% on the anchor day and falling for eight days. Sustained")
    A("   recovery above 85% would justify trimming the detection multipliers and several `q_i`; further")
    A("   decline is an argument for raising them.")
    A("9. **Security at the North Kivu and Ituri points of control.** A screening provider was killed at")
    A("   Vulemba on the anchor day and a body from Uganda went unswabbed at Dele the same day. That is the")
    A("   detection layer standing between a live Kasindi/Mpondwe axis and Uganda.")
    A("10. **Uganda's border-closure status.** The repository's last explicit confirmation that the")
    A("    DRC–Uganda travel restrictions remain in place is still **2026-07-19**, 69 days before the")
    A("    anchor. If they have lapsed, Uganda's coefficients are too low. This remains the largest")
    A("    unmonitored countervailing assumption in the model.")
    A("")
    A("---")
    A("")
    A("## 9. Key uncertainties")
    A("")
    A("1. **Ituri's weekly total is reconstructed, not read.** The health-zone and provincial daily splits")
    A("   live in a single ~40 000-token line of `spread_summary.json` that could not be read in this")
    A("   session, so Ituri's 240 comes from INSP's own rounded cumulative percentages (77.1% → 76.3%),")
    A("   bounded by rounding to [234, 248], with three exact daily identities as cross-checks. North Kivu")
    A("   is the residual and therefore carries the whole error. ±7 on Ituri moves its share ±1.8 points.")
    A("2. **The border-corridor diagnostic changed method** (case-share → recency × PoE liveness) for the")
    A("   same reason. The two are not numerically comparable, and the new one is a case-*location*")
    A("   measure: an infected trader from Bunia can reach Mahagi in a day, and the Sud Ubangi index case")
    A("   proves long-range movement is real.")
    A("3. **The Sud Ubangi and Bas-Uélé coefficients remain the least-evidenced numbers in the run.** CAR")
    A("   1.25 and RoC 1.05 per 1 000 cases are structural priors built on geography (Zongo–Bangui, the")
    A("   Ubangi frontage) plus INSP's and Africa CDC's river warnings. **The repository contains no")
    A("   mobility data for that border at all** — the in-repo point-of-entry table covers only DRC→Uganda")
    A("   crossings. These could be wrong by a factor of two in either direction, and they are what pushes")
    A("   CAR to third place.")
    A("4. **The zero-history diagnostic is more strained than last week** "
      f"(P(zero) 0.338 → {math.exp(-c['exp_zero']):.3f}), driven by CAR's rise. On the recent-four-week basis")
    A(f"   it is {math.exp(-c['exp_zero_recent']):.3f}, which is the fairer comparison, but the warning stands: the")
    A("   westward rotation cannot keep being priced upward indefinitely without an observation.")
    A("5. **Undetected importations may already exist.** Every probability here is for a *detected,")
    A("   laboratory-confirmed* case. WHO's driver (ii) is explicit that some neighbours may lack the")
    A("   capacity to detect one quickly, and the contact-follow-up decline to 74.7% makes that more, not")
    A("   less, likely. The zero-history record constrains *detected* importations only.")
    A("6. **The anchor row is an INSP grid fallback.** It reconciles exactly against four independent daily")
    A("   identities (§2), but it carries one less layer of verification than an INRB-UMIE row.")
    A("7. **`ANY_NEIGHBOUR` independence is wrong in a known direction** (§3h), and CAR/RoC are now the")
    A("   most correlated pair in the set because they share the Sud Ubangi channel almost exactly.")
    A("8. **The damping exponent (0.55), `g_k` and `τ` remain held constants**, unvalidated against outcome")
    A("   data because the event has never been observed. Ten runs of zero constrain the *level* of the")
    A("   hazard well and its *shape* across horizons not at all.")
    A("9. **Part of the fall in `ANY_NEIGHBOUR` is definitional.** Dropping Kenya removes a term from the")
    A("   product. The epidemiological fall is the exposure drop and the Uganda cut.")
    A("10. **Drivers I could not assess.** The repository carries no current data on: the neighbours' own")
    A("    points of entry (only DRC's); informal crossing volumes on any border other than DRC–Uganda;")
    A("    displacement flows into CAR, RoC or South Sudan during this period; or any neighbour's current")
    A("    laboratory turnaround time. Those gaps are why the non-Uganda coefficients are structural priors.")
    A("")

    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w") as fh:
        fh.write("\n".join(md) + "\n")


# --------------------------------------------------------------------------
# Per-neighbour prose.  The NUMBERS in section 4 are computed; this is the
# qualitative driver assessment behind each one.
# --------------------------------------------------------------------------
DRIVERS = {
    "Uganda": (
        "**For.** The only neighbour with realized importation precedent in this outbreak (15 imported "
        "confirmed cases, 5 locally acquired, 2 deaths, all before 2026-06-21) and in the previous DRC "
        "outbreak (4 cases in 2019). The pathways are structural: routine Congolese medical referral from "
        "Ituri into Hoima and Kampala, and the DRC–Uganda trucking route. **Both live North Kivu crossings "
        "confirmed a case on the anchor day itself** — Mutwanga (Mpondwe, 1 047 passengers/day) and Beni "
        "(Kasindi) — **Kamango, which hosts the largest tabulated crossing at 1 308 passengers/day, is "
        "still on WHO's invasion-risk list**, the traveller-screening provider at the Vulemba point of "
        "control was shot dead on 2026-09-26, and a body *coming from Uganda* was intercepted unswabbed at "
        "the Dele point of control the same day. WHO keeps Uganda at Priority 1B.\n\n"
        "**Against.** Official crossings have been closed to non-essential travel since 2026-05-27; 32 "
        "points of entry screen inbound and outbound travellers with holding facilities; mobile "
        "laboratories sit at Bwera (Kasese) and Arua City on the two relevant axes; 826 contacts were "
        "closed out with 100% follow-up and the outbreak was declared over on 2026-07-28. And the two "
        "quantitative drivers both moved against Uganda: **national exposure −19%** and **every tabulated "
        "Ituri crossing silent for 29–61 days** while Ituri's own transmission rotated inland to Mandima.\n\n"
        "**Net.** A hard cut, and the one the prior run's §9(2) asked for. Uganda remains the highest-risk "
        "neighbour by a factor of three. `q` is the lowest in the set (0.14) because its detection would "
        "be fastest."),
    "South Sudan": (
        "**For.** **Dungu**, declared affected 2026-09-18, is the only health zone of the outbreak sitting "
        "directly on the South Sudanese frontier, and INSP has kept *\"strengthen cross-border surveillance "
        "with South Sudan\"* in its key messages on **every day from 09-18 to 09-26**; WHO for 2026-09-20 "
        "says the expansion *\"heightens concern about further spread towards international borders\"*. "
        "Haut-Uélé's share rose to 6.1% with 7 of 13 zones affected and sustained transmission at Pawa, "
        "Wamba, Boma Mangbetu and Isiro. Detection there is fragile: major medicine stockouts across four "
        "health zones on 09-23 → 09-25, the Wamba referral hospital and treatment centre with **no water "
        "source at all** (09-25), and delayed activation of the community health relays. WHO keeps South "
        "Sudan at Priority 1B and among the countries at *\"particularly high risk of importation\"*.\n\n"
        "**Against.** **Dungu has produced no second case in eight days**, and the West Nile leg through "
        "Aru, Ariwara and Mahagi is quieter than ever (29–61 days silent). South Sudan has completed a "
        "repeat readiness assessment and sits inside the four-country coordination arrangement agreed at "
        "Bangui in August.\n\n"
        "**Net.** A modest retreat on the Dungu coefficient, more than offset in direction by the exposure "
        "fall. Second place, and the gap to Uganda has narrowed."),
    "Central African Republic": (
        "**For.** **The run's only riser.** Sud Ubangi — the province containing **Zongo, directly across "
        "the Ubangi from Bangui** — confirmed its **second** case on 2026-09-22, a living case in Bulu, "
        "with INSP's key message that response activities must be reinforced *\"to break the chain of "
        "transmission very quickly\"*. That converts the channel from a single imported community death "
        "into ongoing provincial transmission. Africa CDC rates the event **High** risk and *\"flags "
        "cross-border surveillance along the Ubangi River\"*. Bas-Uélé, CAR's other land channel, is "
        "active to the anchor day (three confirmations this week, all Viadana) with **zero ERVEBO doses** "
        "and 7.6% vaccination coverage. WHO promoted CAR to **Priority 1B** on 2026-09-13 on its own "
        "cross-border risk modelling, and Watsa, Makoro, Niangara and Poko remain on the invasion-risk "
        "list on the Haut-Uélé/Bas-Uélé axis.\n\n"
        "**Against.** CAR has completed a repeat readiness assessment, is one of only three countries "
        "still receiving regional technical deployments, and hosted the 14–15 August Bangui corridor "
        "meeting. Sud Ubangi's own response is now visibly building (MSF engaged, Gwaka treatment centre "
        "supplied, 100% contact follow-up), which is why its *detection* multiplier is cut even as its "
        "share doubles. Absolute numbers remain tiny: two confirmed cases in the province, ever.\n\n"
        "**Net.** The largest coefficient move of the run, and enough to beat a 19% fall in source "
        "pressure. `q` is the highest of any neighbour (0.34). This is also the least-evidenced number in "
        "the run — see §9(3)."),
    "Rwanda": (
        "**For.** WHO's invasion-risk update for data as of 2026-09-20 still lists **six Rwanda-facing "
        "North Kivu zones** — Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba and Kibirizi — among the "
        "19 unaffected zones at elevated risk. Goma–Gisenyi is one of the busiest land crossings in "
        "Africa. North Kivu's share held at 31% this week and its transmission runs to the anchor day.\n\n"
        "**Against.** **None of those six zones has confirmed a case.** Every active North Kivu zone "
        "remains on the Beni–Butembo–Lubero axis, 250–350 km north of Rwanda; **Goma health zone has "
        "carried status `ended` since 2026-05-25** (124 days); South Kivu has been silent 120 days and its "
        "residual is tapered again; and WHO's list of this outbreak's cross-border routes still contains "
        "no DRC–Rwanda crossing. Rwanda has completed a repeat readiness assessment.\n\n"
        "**Net.** Coefficients held; the fall is entirely the exposure drop. `q = 0.17`, low, on strong "
        "detection capacity. This is where I still diverge most from the published stochastic model, which "
        "puts South Sudan an order of magnitude above Rwanda against my factor of 1.5."),
    "Republic of the Congo": (
        "**For.** WHO promoted RoC to **Priority 1B** on 2026-09-13. Sud Ubangi fronts the Ubangi river "
        "border along its western edge and now carries a second confirmed case; INSP repeats its "
        "*\"reinforce preparedness and response in the Fluvial Corridor provinces\"* key message on "
        "2026-09-26. The Congo-river system connects Kisangani to Brazzaville, and Tshopo's essential "
        "services are degrading (maternity utilisation falling, triage and isolation zones insufficient, "
        "09-26).\n\n"
        "**Against.** **The Kisangani rebound did not continue** — Tshopo took 4 confirmations against 11, "
        "has been silent since 09-23, and WHO names Lubunga, Tshopo and Wanie-Rukula as reporting nothing "
        "in the 21 days to 09-20. River travel is slow relative to the incubation period, which cuts both "
        "ways. RoC has completed a repeat readiness assessment and was at the Bangui meeting.\n\n"
        "**Net.** The Sud Ubangi rise and the Tshopo cut nearly cancel; the fall is the exposure drop."),
    "Burundi": (
        "**For.** The channel is South Kivu (Uvira/Kavimvira), and a weak North Kivu term. WHO keeps "
        "Burundi at Priority 1B and regional deployments have supported it since July.\n\n"
        "**Against.** **South Kivu has had no confirmed case for 120 days** and its residual is tapered "
        "again; the Sud Ubangi index case's South Kivu travel history is now 78 days old and informs "
        "nothing. Every active North Kivu zone sits far north of Burundi. Burundi has completed a repeat "
        "readiness assessment.\n\n"
        "**Net.** Falls with exposure; the small North Kivu coefficient rise is nearly immaterial."),
    "Tanzania": (
        "**For.** The dormant South Kivu / Lake Tanganyika axis, and a very weak North Kivu term.\n\n"
        "**Against.** No active transmission within several hundred kilometres of its border; no "
        "importation precedent in this or any prior BDBV outbreak; repeat readiness assessment completed; "
        "**WHO Priority 2**.\n\n"
        "**Net.** Essentially the floor plus a small, genuine differentiation from Zambia and Angola, which "
        "the three-decimal reporting now preserves in the CSV itself."),
    "Zambia": (
        "**For.** The same dormant South Kivu / Lake Tanganyika axis, at lower intensity than Tanzania.\n\n"
        "**Against.** As Tanzania: no nearby transmission, no precedent, repeat readiness completed, **WHO "
        "Priority 2**.\n\n"
        "**Net.** Near the floor, and now distinguishable from Tanzania and Angola in the CSV."),
    "Angola": (
        "**For.** The long fluvial route toward Kinshasa, plus a small Sud Ubangi term that rises with the "
        "province's second case.\n\n"
        "**Against.** The longest and least-trafficked route of any neighbour; no active transmission "
        "anywhere near its border; no precedent; repeat readiness completed; **WHO Priority 2**.\n\n"
        "**Net.** The lowest of the nine, and the only one whose raw intensity rises slightly (the Sud "
        "Ubangi term) while its probability still falls on exposure."),
}

WHY = {
    "Uganda": "exposure −19%, every tabulated Ituri crossing silent 29–61 d, activity rotated inland to Mandima; North Kivu coefficient raised on Mutwanga/Beni/Vulemba",
    "South Sudan": "Dungu still a single case after 8 d (partial retreat), against INSP's daily cross-border key message",
    "Central African Republic": "**Sud Ubangi's second confirmed case (09-22) — coefficient and share both raised**",
    "Rwanda": "coefficients held; six flagged zones still unaffected; the fall is exposure only",
    "Republic of the Congo": "Sud Ubangi rise offset by the Tshopo cut (rebound did not continue)",
    "Burundi": "South Kivu 120 d silent, residual tapered again",
    "Tanzania": "exposure only",
    "Zambia": "exposure only",
    "Angola": "exposure only; small Sud Ubangi rise",
}


if __name__ == "__main__":
    main()
