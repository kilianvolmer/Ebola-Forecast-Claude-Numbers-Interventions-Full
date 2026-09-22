#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-09-22.

Province-resolved Poisson importation hazard coupled to a branching-process
establishment term.  Same structure as the 2026-08-04 ... 2026-09-15 runs so the
series is directly comparable.

New this run: a PoE-weighted BORDER-CORRIDOR CASE SHARE computed from the
health-zone-level INSP splits (spread_summary.json) and the in-repo cross-border
point-of-entry passenger table (data/processed/README_bdbv2026_mobility_data.md).
It replaces a hand-waved "the corridor is quiet" judgement with a measured
quantity and is printed as diagnostic (c) below.

Every outbreak figure below traces to an in-repo file:
  * data/processed/DRC_numerical_data_daily.csv          (+ its metadata json)
  * data/processed/README_bdbv2026_mobility_data.md      (PoE passenger volumes)
  * data/processed/uganda/numerical_data_uganda_*.csv    (+ metadata json)
  * data/spread-summaries/spread_summary.json
  * data/context-summaries/context_summary.json
  * data/npi-summaries/npi_summary.json
  * data/pharma-summaries/pharma_summary.json

Method parameters taken from the literature are cited inline.

Writes  forecasts/spread/2026-09-22_full.csv  and prints every diagnostic quoted
in reasoning/2026-09-22_spread-forecast-full.md, including the falsification
checks and the full self-check, which it executes against the file it has just
written.

Run:  python3 forecasts/spread/2026-09-22_spillover_model.py
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-22_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

# ==========================================================================
# 1. FRAME
# ==========================================================================
FORECAST_DATE = dt.date(2026, 9, 22)   # Tuesday, from the run context
ANCHOR_DATE = dt.date(2026, 9, 18)     # last row of the processed INSP series
#   INSP SitRep N deg 127, reporting day 18 Sep 2026:
#   https://insp.cd/sitrep-n127-mvebdb-18-09-2026/
#   SitRep_MVEBDB_127_18_09_2026.pdf   ->  7 614 confirmed / 3 676 deaths
#   (metadata json: insp_fallback.needed = true for this date; the figures are
#   reconciled verbatim against spread_summary.json's quotation of N deg 127.)
#
# SOURCE SET.  The task framing names "DRC + Uganda" as affected.  The repository
# is unambiguous that UGANDA'S OUTBREAK IS OVER, and the standing instruction is
# to adjust the set if the affected set changes:
#   * spread_summary.json carries Uganda at country level with status `ended`,
#     first case 2026-05-15, last confirmed case 2026-06-21 (Kampala and Wakiso
#     likewise `ended`);
#   * Uganda's Ministry of Health declared the outbreak over on 2026-07-28;
#   * the Uganda dashboard metadata is frozen at 2026-07-28 ("Updated 56 days
#     ago"), 20 cumulative confirmed cases, 2 deaths, 0 active contacts;
#   * WHO external situation report 18 (data as of 2026-09-13) reports no new
#     case anywhere outside DRC.
# So the only SOURCE country is DRC and Uganda is a forecast TARGET at risk of
# RE-introduction -- as in all eight previous runs, which keeps the CSV schema
# and the nine-run series directly comparable.
SOURCE_COUNTRIES = "DRC"

# Weekly reporting week-endings are Sundays this outbreak: every AfroWHO
# data-as-of date in context_summary.json is a Sunday, most recently WHO external
# situation report 18, "data as of 13 September 2026".  forecast_date 2026-09-22
# is a Tuesday, so the next four week-endings on or after it are:
HORIZON_DATES = [dt.date(2026, 9, 27), dt.date(2026, 10, 4),
                 dt.date(2026, 10, 11), dt.date(2026, 10, 18)]

NEIGHBOURS = [
    "Uganda", "South Sudan", "Rwanda", "Central African Republic",
    "Republic of the Congo", "Kenya", "Burundi", "Tanzania", "Zambia", "Angola",
]

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo",
             "Bas Uele", "Sud Ubangi"]

# ==========================================================================
# 2. SOURCE PRESSURE
# ==========================================================================
HARMONISATION_DAY = dt.date(2026, 7, 22)   # INSP database harmonisation, +369
DAMPING = 0.55        # STRUCTURAL PRIOR, held since the 2026-08-11 run
N_FIT_WEEKS = 6       # rolling six-week log-linear fit, as in every prior run

# Post-anchor days already observed in the repository but not in the numerical
# CSV: INSP SitRep N deg 128 (reporting day 2026-09-19) as quoted verbatim in
# spread_summary.json gives 7 672 cumulative confirmed, i.e. 58 new confirmed on
# 2026-09-19 (7 672 - 7 614, reconciling exactly with the CSV anchor row).
NEW_2026_09_19 = 58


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
    s = []
    d = last
    while d.weekday() != 6:
        d -= dt.timedelta(days=1)
    while d >= dt.date(2026, 6, 28):
        s.append(d)
        d -= dt.timedelta(days=7)
    return sorted(s)


# ==========================================================================
# 3. PROVINCE SPLIT OF THE SOURCE PRESSURE
# ==========================================================================
# Realised provincial splits of new confirmations over the seven reporting days
# since the previous anchor, 2026-09-13 ... 2026-09-19, taken from INSP situation
# reports N deg 122-128 as quoted verbatim in spread_summary.json.  The week's
# total (472) equals the cumulative increment 7 672 - 7 200 exactly.
REALISED = {
    #  day             Ituri  NK  HU  Tshopo  BasUele  SudUbangi
    dt.date(2026, 9, 13): (44, 12, 2, 0, 0, 0),
    dt.date(2026, 9, 14): (57, 21, 9, 0, 0, 0),
    dt.date(2026, 9, 15): (35, 21, 0, 1, 2, 0),
    dt.date(2026, 9, 16): (41, 27, 2, 1, 0, 0),
    dt.date(2026, 9, 17): (37, 20, 4, 5, 0, 0),
    dt.date(2026, 9, 18): (46, 18, 6, 3, 0, 0),
    dt.date(2026, 9, 19): (38, 14, 5, 1, 0, 0),
}

# Health-zone splits of the same week, from the same INSP reports (used only for
# the border-corridor diagnostic in section (c)).
ITURI_ZONES = {
    dt.date(2026, 9, 13): {"Bunia": 19, "Rwampara": 6, "Mongbwalu": 5, "Komanda": 3,
                           "Lita": 3, "Nizi": 3, "Nia-Nia": 2, "Tchomia": 2, "Mangala": 1},
    dt.date(2026, 9, 14): {"Bunia": 20, "Mandima": 9, "Rwampara": 7, "Nia-Nia": 6,
                           "Nizi": 5, "Mongbwalu": 3, "Lita": 2, "Mangala": 2,
                           "Tchomia": 2, "Komanda": 1},
    dt.date(2026, 9, 15): {"Bunia": 8, "Mangala": 7, "Nizi": 5, "Mongbwalu": 4,
                           "Nia-Nia": 3, "Rwampara": 3, "Tchomia": 2, "Damas": 1,
                           "Fataki": 1, "Mandima": 1},
    dt.date(2026, 9, 16): {"Bunia": 9, "Nia-Nia": 5, "Bambu": 4, "Mambasa": 4,
                           "Mangala": 4, "Lita": 3, "Rwampara": 3, "Komanda": 2,
                           "Mandima": 2, "Mongbwalu": 2, "Fataki": 1, "Kilo": 1, "Nizi": 1},
    dt.date(2026, 9, 17): {"Bunia": 15, "Nizi": 5, "Mongbwalu": 4, "Rwampara": 4,
                           "Bambu": 3, "Komanda": 3, "Lita": 2, "Rimba": 1},
    dt.date(2026, 9, 18): {"Bunia": 11, "Nia-Nia": 9, "Rwampara": 7, "Komanda": 5,
                           "Mangala": 5, "Lita": 3, "Mongbwalu": 3, "Bambu": 1,
                           "Nizi": 1, "Nyankunde": 1},
    dt.date(2026, 9, 19): {"Bunia": 8, "Mongbwalu": 7, "Bambu": 6, "Nizi": 5,
                           "Nia-Nia": 4, "Rwampara": 3, "Mangala": 2, "Fataki": 1,
                           "Komanda": 1, "Lita": 1},
}
NK_ZONES = {
    dt.date(2026, 9, 13): {"Beni": 6, "Butembo": 3, "Biena": 1, "Kyondo": 1, "Musienene": 1},
    dt.date(2026, 9, 14): {"Katwa": 10, "Beni": 3, "Kalunguta": 2, "Biena": 1, "Butembo": 1,
                           "Manguredjipa": 1, "Masereka": 1, "Musienene": 1, "Vuhovi": 1},
    dt.date(2026, 9, 15): {"Beni": 10, "Kalunguta": 4, "Butembo": 2, "Masereka": 2,
                           "Vuhovi": 2, "Oicha": 1},
    dt.date(2026, 9, 16): {"Beni": 14, "Katwa": 3, "Mabalako": 3, "Butembo": 2, "Kyondo": 2,
                           "Manguredjipa": 1, "Masereka": 1, "Musienene": 1},
    dt.date(2026, 9, 17): {"Beni": 8, "Kalunguta": 4, "Butembo": 2, "Katwa": 2,
                           "Mutwanga": 2, "Mabalako": 1, "Musienene": 1},
    dt.date(2026, 9, 18): {"Beni": 8, "Butembo": 3, "Katwa": 2, "Kalunguta": 1,
                           "Mabalako": 1, "Musienene": 1, "Oicha": 1, "Vuhovi": 1},
    dt.date(2026, 9, 19): {"Beni": 4, "Butembo": 3, "Kalunguta": 2, "Katwa": 2,
                           "Lubero": 1, "Musienene": 1, "Vuhovi": 1},
}

# Mean daily DRC -> Uganda point-of-entry passengers, assigned to the nearest DRC
# health zone.  Verbatim from the in-repo mobility-data review
# data/processed/README_bdbv2026_mobility_data.md, section 2, which reads them
# from data/cross-border-movements/processed/cross_border__poe_passengers__static.csv
# (Imperial College MRC GIDA report of 18 May 2026, retrieved_on 2026-05-18).
POE_DAILY = {
    "Ariwara": 448,    # Ariwara/Odramacaku      (Ituri)
    "Aru": 566,        # Aru/Vurra               (Ituri)
    "Binza": 131,      # Binza/Busanza           (North Kivu)
    "Boga": 264,       # Boga/Ntoroko Main       (Ituri)
    "Kamango": 1308,   # Kamango/Busunga         (North Kivu)
    "Mahagi": 593,     # Mahagi/Goli             (Ituri)
    "Mutwanga": 1047,  # Mutwanga/Mpondwe        (North Kivu)
}
# Zones that host or directly feed a DRC -> Uganda crossing.  The four Ituri and
# three North Kivu zones above, plus two zones that WHO names as cross-border
# routes but that the PoE table does not carry: Tchomia (the Bunia-Tchomia /
# Lake Albert corridor) and Beni (npi_summary.json records "the Kasindi point of
# entry in Beni"; WHO names the Beni-Kasindi corridor).
BORDER_ZONES = {
    "Ituri": ["Aru", "Ariwara", "Mahagi", "Boga", "Tchomia"],
    "North Kivu": ["Mutwanga", "Kamango", "Binza", "Beni"],
}

# Forward shares.  Ituri's share rebounded hard this week (63.1% realised against
# 48.5% last week) while North Kivu's fell (28.2% against 45.1%) and its daily
# counts are falling monotonically (27 -> 20 -> 18 -> 14 over 09-16 ... 09-19).
# The +1 column sits between the realised week and the two-week mean (Ituri
# 55.0%, NK 37.6%), then Ituri and NK drift slowly down while the two provinces
# with explicit in-repo escalation language rise: Haut-Uele (Dungu newly affected
# 2026-09-18) and Tshopo (INSP describes a "rebound of transmission" on 09-17 and
# 09-18).  Small non-zero Bas Uele and Sud Ubangi terms are STRUCTURAL PRIORS
# (Bas Uele notified on 09-15 only; Sud Ubangi has two community deaths with
# samples at INRB and results awaited, INSP 09-18).  Columns normalised below.
SHARES = {
    "Ituri":       [0.5900, 0.5850, 0.5800, 0.5750],
    "North Kivu":  [0.3200, 0.3160, 0.3120, 0.3080],
    "Haut-Uele":   [0.0580, 0.0610, 0.0640, 0.0670],
    "Tshopo":      [0.0260, 0.0295, 0.0330, 0.0365],
    "Bas Uele":    [0.0035, 0.0040, 0.0045, 0.0050],
    "Sud Ubangi":  [0.0015, 0.0020, 0.0025, 0.0030],
}

# --------------------------------------------------------------------------
# Off-share exposure terms
# --------------------------------------------------------------------------
# South Kivu -- province and Miti-Murhesa both `ended` in spread_summary.json,
# last confirmed case 2026-05-29 (112 days at the anchor).  Against closing it
# out: the province "transmitted no alert data at all for 18 September 2026",
# its point-of-entry reporting completeness is stuck at 55.6% (five of nine) on
# both 17 and 18 September, and the Kavimvira / Kalundu Port SNCC / Baraka points
# of entry still have no isolation facility.  TAPERED, not cut to zero: the
# Sud Ubangi index case's South Kivu travel history is now 70 days old, well past
# any incubation period, so it no longer informs this term.
# Magnitudes are a STRUCTURAL PRIOR; the closure, the day count and the reporting
# blackout are in-repo facts.
SOUTH_KIVU_RESIDUAL = [0.50, 0.18, 0.07, 0.03]   # confirmed-case-equivalents/wk

# Detection multipliers on the two provinces whose confirmations are believed to
# be the visible tip of a larger unobserved burden.  STRUCTURAL PRIORS; the facts
# each rests on are in-repo.
#   Bas Uele  m = 2.4 -> 2.5 (RAISED).  Only 14 of 41 points of control activated
#     on 15 September (34.1%) and 16 of 41 on 16 September (39.0%), "with no
#     trained health personnel and mobility and connectivity problems at the
#     crossings"; the province still has NO treatment or transit centre and NO
#     ambulance (INSP and Africa CDC, 13 / 17 / 18 / 19 Sep); on 19 September the
#     two rings opened in Viadana left every identified household and health
#     facility undecontaminated for want of WASH kits; the province is absent
#     from the national point-of-entry table.  Against: it notified on 09-15.
#   Sud Ubangi m = 2.8 -> 2.3 (CUT -- the largest single change of the run).
#     Last week's 2.8 rested on the province transmitting NOTHING.  That has
#     partly changed: it transmitted alert data on 15, 17 and 18 September (3, 15
#     and 50 alerts), its contact-follow-up denominator was finally re-measured
#     (41.0% carried unchanged 13-16 Sep -> 73.5% on 17 Sep -> 100%, 42/42, on
#     18 Sep), infection-prevention inputs and a rapid intervention team were
#     deployed, and 358 risk-communication home visits reached 1 790 people on
#     18 September.  It is NOT cut further because reporting remains intermittent
#     (no alert data on 14, 16 or 19 September) and the province still "appears
#     in none of the report's point-of-entry or case-management sections".
BAS_UELE_MULT = 2.5
SUD_UBANGI_MULT = 2.3

# ==========================================================================
# 4. CORRIDOR COEFFICIENTS
# ==========================================================================
# c_ip = detected importations into neighbour i per confirmed case in DRC
# province p, in units of 1e-3 (importations per 1 000 confirmed cases).  It
# bundles corridor movement intensity x P(travelling while infectious)
# x (1 - point-of-entry interception) x P(the importation is laboratory-confirmed
# and reported).
C = {
    #                          Ituri    NKivu   HautU   Tshopo  BasUele SudUbangi SKivu
    "Uganda":                 (0.1520, 0.1850, 0.0170, 0.0064, 0.0020, 0.0020, 0.0150),
    "South Sudan":            (0.0500, 0.0033, 0.2500, 0.0065, 0.0170, 0.0030, 0.0000),
    "Central African Republic":(0.0084, 0.0000, 0.1050, 0.0890, 1.0000, 1.1000, 0.0000),
    "Rwanda":                 (0.0079, 0.0800, 0.0000, 0.0026, 0.0000, 0.0015, 0.0922),
    "Republic of the Congo":  (0.0065, 0.0065, 0.0140, 0.2000, 0.1900, 0.9500, 0.0065),
    "Kenya":                  (0.0130, 0.0110, 0.0040, 0.0035, 0.0010, 0.0010, 0.0067),
    "Burundi":                (0.0045, 0.0180, 0.0000, 0.0045, 0.0000, 0.0010, 0.1356),
    "Tanzania":               (0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0010, 0.0504),
    "Zambia":                 (0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0010, 0.0112),
    "Angola":                 (0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0060, 0.0041),
}
# CHANGED this run (previous value in brackets).  Four pieces of NEW in-repo
# evidence drive every change; each is quoted in the reasoning file.
#
# (i) DUNGU.  INSP N deg 127 (09-18) declares a 63rd affected health zone, DUNGU
#     in Haut-Uele, "newly affected on this day and BORDERING SOUTH SUDAN", and
#     INSP adds "the reinforcement of cross-border surveillance with South Sudan"
#     to its key messages on both 09-18 and 09-19.  This is the first health zone
#     of the outbreak that sits directly on the South Sudanese frontier, turning
#     Haut-Uele from an onward channel (via northern Ituri) into a direct border
#     front.
#       South Sudan HautU  0.2050 -> 0.2500
#       South Sudan Ituri  0.0540 -> 0.0500  (the West Nile corridor is quieter
#         still: 0 of Ituri's 298 cases this week in Aru, Ariwara or Mahagi; last
#         confirmed cases Aru 2026-08-28 (21 d), Ariwara 2026-08-17 (32 d),
#         Mahagi 2026-07-27 (53 d); WHO's 21-day review names Ariwara, Mahagi,
#         Adja, Aungba and Kambala among the zones reporting no case.)
#
# (ii) WHO'S OWN TWO-WEEK INVASION-RISK FORECAST, data as of 2026-09-13, names 20
#     unaffected health zones at elevated risk, "in descending order of predicted
#     risk Rethy, Watsa, Nyarambe, Biringi, Dungu, Makoro, Karisimbi, Angumu,
#     Rutshuru, Nyiragongo, Niangara, Linga, Kirotshe, Bafwagbogbo, Alimbongo,
#     Jiba, Poko, Rwanguba, Kamango and Kibirizi".  Dungu was on that list and
#     became affected five days later, so the list has demonstrated forecast
#     skill in this outbreak.  It contains SIX Rwanda-facing North Kivu zones
#     (Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi), KAMANGO --
#     which hosts Busunga, the HIGHEST-volume DRC->Uganda crossing in the in-repo
#     PoE table at 1 308 passengers/day -- and Watsa, Makoro, Niangara and Poko
#     on the Haut-Uele / Bas-Uele axis towards South Sudan and CAR.
#       Rwanda   NKivu  0.0620 -> 0.0800  (partly reversing last week's cut; the
#         cut's warrant was that all activity sat 250-350 km north of Rwanda, and
#         WHO's own model now puts six border zones at elevated two-week risk)
#       Uganda   NKivu  0.1820 -> 0.1850  (Kamango, plus (iii) below)
#       Burundi  NKivu  0.0160 -> 0.0180 ; Tanzania 0.0085 -> 0.0095 ;
#       Zambia   NKivu  0.0065 -> 0.0072  (same reason, an order of magnitude
#         weaker: none of the six zones fronts those three countries)
#       CAR      HautU  0.0940 -> 0.1050  (Watsa, Makoro, Niangara, Poko; and a
#         body intercepted at the PK10 Poko-road point of control in Isiro on
#         17 September was "forcibly recovered by the family before it could be
#         swabbed", so 0% of bodies intercepted in the province that day were
#         swabbed and secured, against 100% in North Kivu)
#
# (iii) THE NORTH KIVU BORDER-CORRIDOR SHARE IS HIGH EVEN AS THE PROVINCE FALLS.
#     See diagnostic (c): 55 of North Kivu's 133 confirmations this week (41.4%)
#     are in zones that host or feed a DRC->Uganda crossing (Beni 53 = Kasindi;
#     Mutwanga 2 = Mpondwe, 1 047 passengers/day), against 6 of Ituri's 298
#     (2.0%, all Tchomia).  Uganda's North Kivu coefficient is therefore held
#     (nudged up) even though the province's share of national cases fell from
#     45.1% to 28.2%, while its Ituri coefficient is cut again.
#       Uganda Ituri 0.1600 -> 0.1520
#
# (iv) THE FLUVIAL AXIS KEEPS ESCALATING.  Tshopo's share tripled (1.0% -> 2.3%)
#     on a Makiso-Kisangani cluster that INSP twice calls a "rebound of
#     transmission" (09-17, 09-18), with nosocomial spread at the DHK health
#     establishment (seventh and eighth front-line providers confirmed on 09-18,
#     10 of 24 staff classed high-risk) and a provisional closure of DHK under
#     consideration.  INSP repeats its "strengthen preparedness and response in
#     the provinces of the Fluvial Corridor" key message on every one of 09-13 to
#     09-19.  Africa CDC's executive brief No. 113 records the Sud Ubangi index
#     case as having travelled "using public river transport (baleiniere)",
#     categorises the epidemiological risk as HIGH on that ground and "flags
#     cross-border surveillance along the Ubangi River".  And WHO recategorised
#     countries on 2026-09-13 "on the basis of regional cross-border risk
#     modelling": the REPUBLIC OF THE CONGO and the CENTRAL AFRICAN REPUBLIC both
#     move up from Priority 2 to Priority 1B.
#       Republic of the Congo Tshopo 0.1730 -> 0.2000
SCALE = 1e-3
COL = {"Ituri": 0, "North Kivu": 1, "Haut-Uele": 2, "Tshopo": 3,
       "Bas Uele": 4, "Sud Ubangi": 5, "South Kivu": 6}

# Previous run's share-weighted per-case corridor intensities (x1e-3), for the
# change diagnostic.  Source: reasoning/2026-09-15_spread-forecast-full.md S3(d).
PREV_INTENSITY = {
    "Uganda": 0.1605, "South Sudan": 0.0389, "Central African Republic": 0.0134,
    "Rwanda": 0.0311, "Kenya": 0.0115, "Republic of the Congo": 0.0102,
    "Burundi": 0.0093, "Tanzania": 0.0057, "Zambia": 0.0047, "Angola": 0.0039,
}
# Previous run's reported +4 imported_case probabilities, for the change table.
PREV_P4 = {
    "Uganda": 0.31, "South Sudan": 0.09, "Rwanda": 0.07,
    "Central African Republic": 0.05, "Republic of the Congo": 0.03,
    "Kenya": 0.03, "Burundi": 0.02, "Tanzania": 0.01, "Zambia": 0.01,
    "Angola": 0.01,
}

# ==========================================================================
# 5. ESTABLISHMENT (LOCAL TRANSMISSION)
# ==========================================================================
# q_i = P(>=1 DETECTED onward generation | importation).
# Branching process with negative-binomial offspring, P = 1 - (k/(k+R))^k.
#   k = 0.18, R = 0.95 (95% CI 0.57-1.34) -- Althaus CL, "Ebola superspreading",
#     Lancet Infect Dis 2015;15:507-8 (72% of individuals generate no further
#     cases; 152 transmission-chain cases, Guinea 2014)
#   R = 2.9 (travellers), 0.05 (medically evacuated), 0.3 (locally acquired)
#     -- Toth DJA et al., Emerg Infect Dis 2015;21(8):1402-8, re-verified
#        verbatim 2026-09-22
#   giving 0.162 at R=0.3, 0.282 at R=0.95, 0.400 at R=2.9.
# Empirical anchors: Uganda 2026 -- 15 imported confirmed cases produced one
# seeding event and 5 local cases; Uganda 2019 -- 4 importations, no onward
# generation; West Africa 2014 -- Nigeria (20) and Mali (8) seeded onward
# transmission, Senegal (1) did not.
#
# CHANGED this run: WHO reports for 2026-09-13 that ten of the 11 high-priority
# countries have completed repeat readiness assessments and that "their average
# score [rose] from 55% to 61%".  That is a measured, in-repo improvement in the
# capacity that q_i represents, so the six neighbours whose q sat above the
# well-prepared floor are each trimmed by 0.01.  Rwanda, Kenya and Uganda are
# unchanged: they were already at the fast-detection end and their q is not what
# the readiness average is measuring.  STRUCTURAL PRIORS.
Q = {
    "Central African Republic": 0.34,   # 0.35 -> 0.34
    "South Sudan": 0.31,                # 0.32 -> 0.31
    "Republic of the Congo": 0.28,      # 0.29 -> 0.28
    "Tanzania": 0.25,                   # 0.26 -> 0.25
    "Angola": 0.25,                     # 0.26 -> 0.25
    "Burundi": 0.24,                    # 0.25 -> 0.24
    "Zambia": 0.24,                     # 0.25 -> 0.24
    "Rwanda": 0.17,
    "Kenya": 0.17,
    "Uganda": 0.14,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by horizon +k.  The EVD serial
# interval is ~15 days plus a detection lag, so an importation arriving in week
# +4 cannot show a detected second generation inside the window; the non-zero
# value at +1 allows for an importation that already occurred undetected before
# the anchor.  Guarantees local <= imported and monotonicity by construction.
# STRUCTURAL PRIOR, held.
G = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01   # reporting floor so no cell prints 0.00 for a non-zero rare event


# ==========================================================================
# MODEL
# ==========================================================================
def main():
    cum = load_daily()
    newd = daily_new(cum)
    assert max(cum) == ANCHOR_DATE, f"anchor mismatch: {max(cum)}"
    print("=" * 78)
    print("CROSS-BORDER BDBV SPILLOVER MODEL -- forecast date", FORECAST_DATE)
    print("=" * 78)
    print(f"anchor {ANCHOR_DATE} ({ANCHOR_DATE:%A}): "
          f"{cum[ANCHOR_DATE]} cumulative confirmed cases (INSP SitRep N127)")
    print(f"source countries: {SOURCE_COUNTRIES}   neighbours: {len(NEIGHBOURS)}")

    # ---- (a) weekly source pressure
    sun = sundays_upto(ANCHOR_DATE)
    weekly = {}
    for s in sun:
        p = s - dt.timedelta(days=7)
        if p not in cum or s not in cum:
            continue
        days = [s - dt.timedelta(days=i) for i in range(7)]
        if HARMONISATION_DAY in days and all(d in newd for d in days):
            vals = sorted(newd[d] for d in days if d != HARMONISATION_DAY)
            weekly[s] = sum(vals) + (vals[2] + vals[3]) / 2
        else:
            weekly[s] = float(cum[s] - cum[p])

    print("\n(a) Sunday-ending weekly new confirmed cases")
    for s in sun:
        if s in weekly:
            raw = cum[s] - cum[s - dt.timedelta(days=7)] if s - dt.timedelta(days=7) in cum else None
            tag = "  (harmonisation-adjusted from %d)" % raw if raw and abs(raw - weekly[s]) > 1 else ""
            print(f"    w/e {s}: {weekly[s]:7.1f}{tag}")

    # Sunday day-of-week factor over the complete weeks
    sun_factors = [newd[s] / (weekly[s] / 7.0)
                   for s in sun if s in weekly and s in newd and weekly[s] > 0]
    sf = sum(sun_factors) / len(sun_factors)

    # Complete the partial week ending 2026-09-20.  The anchor is a FRIDAY, so
    # five of that week's seven days are in the CSV; the sixth (2026-09-19) comes
    # from INSP N128 as quoted in spread_summary.json.
    part_end = dt.date(2026, 9, 20)
    assert part_end.weekday() == 6
    partial = (cum[ANCHOR_DATE] - cum[dt.date(2026, 9, 13)]) + NEW_2026_09_19
    mean_day = partial / (7.0 - sf)
    full_week = mean_day * 7.0
    est_sunday = full_week - partial
    weekly[part_end] = full_week
    print(f"\n    partial week ending {part_end}: {partial} confirmed over 6 of 7 days")
    print(f"      (CSV 09-14..09-18 = {cum[ANCHOR_DATE] - cum[dt.date(2026,9,13)]},"
          f" + INSP N128 09-19 = {NEW_2026_09_19})")
    print(f"    Sunday day-of-week factor (n={len(sun_factors)}): {sf:.4f}")
    print(f"    completed week = {full_week:.1f}; estimated Sunday {part_end} = {est_sunday:.1f}")

    # ---- log-linear growth fit
    fit_weeks = sorted(weekly)[-N_FIT_WEEKS:]
    xs = list(range(len(fit_weeks)))
    ys = [math.log(weekly[w]) for w in fit_weeks]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    ratio = math.exp(slope)
    level = math.exp(my + slope * (xs[-1] - mx))
    damped = ratio ** DAMPING
    print(f"\n    fit window {fit_weeks[0]} .. {fit_weeks[-1]}")
    print("    observed:", " ".join(f"{weekly[w]:.1f}" for w in fit_weeks))
    print(f"    weekly growth ratio = {ratio:.4f} -> damped^{DAMPING} = {damped:.4f}")
    print(f"    fitted level at last week = {level:.1f}")

    proj = []
    lv = level
    for _ in range(4):
        lv *= damped
        proj.append(lv)
    print("    projection weeks +1..+4:", " ".join(f"{p:.1f}" for p in proj))

    # Post-anchor residual: 2026-09-19 (observed, INSP N128) and the estimated
    # Sunday 2026-09-20 both sit between the anchor and the +1 window
    # (2026-09-21 .. 2026-09-27), so they are added to +1.
    residual = NEW_2026_09_19 + est_sunday
    exposure = [proj[0] + residual] + proj[1:]
    total_exposure = sum(exposure)
    print(f"    post-anchor residual (09-19 observed + 09-20 estimated) = {residual:.1f}")
    print("    exposure by horizon window: " + " ".join(f"{e:.1f}" for e in exposure))
    print(f"    TOTAL FOUR-WEEK EXPOSURE = {total_exposure:.0f} confirmed cases")

    # ---- (b) realised province split
    tot = [0] * 6
    for day, vals in REALISED.items():
        for i, v in enumerate(vals):
            tot[i] += v
    gtot = sum(tot)
    csv_inc = cum[ANCHOR_DATE] - cum[dt.date(2026, 9, 12)] + NEW_2026_09_19
    print(f"\n(b) realised province split, 2026-09-13 .. 2026-09-19"
          f" ({gtot} confirmed; cumulative increment {csv_inc})")
    assert gtot == csv_inc, (gtot, csv_inc)
    for i, p in enumerate(PROVINCES):
        print(f"    {p:<12} {tot[i]:4d}  {100.0*tot[i]/gtot:6.2f}%")

    sh = {p: list(SHARES[p]) for p in PROVINCES}
    for k in range(4):
        s = sum(sh[p][k] for p in PROVINCES)
        for p in PROVINCES:
            sh[p][k] /= s
    print("\n    forward shares (normalised)")
    for p in PROVINCES:
        print(f"    {p:<12} " + " ".join(f"{sh[p][k]:.4f}" for k in range(4)))

    # ---- (c) border-corridor diagnostic (NEW this run)
    print("\n(c) border-corridor case share, 2026-09-13 .. 2026-09-19")
    print("    share of each province's confirmations in health zones that host or")
    print("    directly feed a DRC->Uganda crossing, with the crossing's mean daily")
    print("    passenger volume from the in-repo PoE table")
    for prov, zones_by_day in (("Ituri", ITURI_ZONES), ("North Kivu", NK_ZONES)):
        agg = {}
        for day, zz in zones_by_day.items():
            for z, v in zz.items():
                agg[z] = agg.get(z, 0) + v
        ptot = sum(agg.values())
        border = {z: agg.get(z, 0) for z in BORDER_ZONES[prov]}
        bsum = sum(border.values())
        poe_total = sum(POE_DAILY[z] for z in BORDER_ZONES[prov] if z in POE_DAILY)
        print(f"    {prov:<11} total {ptot:4d} cases; border zones "
              + ", ".join(f"{z} {border[z]}" for z in BORDER_ZONES[prov])
              + f"  -> {bsum}/{ptot} = {100.0*bsum/ptot:.1f}%"
              + f"   (those zones' tabulated PoEs carry {poe_total} passengers/day)")

    # ---- (d) importation hazard
    print("\n(d) share-weighted per-case corridor intensity (x1e-3)")
    print(f"    {'neighbour':<26}{'this run':>10}{'2026-09-15':>12}{'change':>10}")
    intensity = {}
    for nb in NEIGHBOURS:
        c = C[nb]
        v = sum(sh[p][0] * c[COL[p]] for p in PROVINCES)
        intensity[nb] = v
        prev = PREV_INTENSITY[nb]
        print(f"    {nb:<26}{v:10.4f}{prev:12.4f}{100.0*(v-prev)/prev:9.1f}%")
    print("\n    effective (multiplier-inclusive) intensity at +1 (x1e-3)")
    for nb in NEIGHBOURS:
        c = C[nb]
        m = {"Bas Uele": BAS_UELE_MULT, "Sud Ubangi": SUD_UBANGI_MULT}
        v = sum(sh[p][0] * c[COL[p]] * m.get(p, 1.0) for p in PROVINCES)
        print(f"    {nb:<26}{v:10.4f}   (raw {intensity[nb]:.4f},"
              f" uplift {100.0*(v-intensity[nb])/intensity[nb]:+.1f}%)")

    lam = {nb: [] for nb in NEIGHBOURS}
    for nb in NEIGHBOURS:
        c = C[nb]
        for k in range(4):
            cases = exposure[k]
            L = 0.0
            for p in PROVINCES:
                mult = 1.0
                if p == "Bas Uele":
                    mult = BAS_UELE_MULT
                elif p == "Sud Ubangi":
                    mult = SUD_UBANGI_MULT
                L += c[COL[p]] * SCALE * mult * sh[p][k] * cases
            L += c[COL["South Kivu"]] * SCALE * SOUTH_KIVU_RESIDUAL[k]
            lam[nb].append(L)

    p_imp, p_loc = {}, {}
    for nb in NEIGHBOURS:
        cumlam, pi, pl = 0.0, [], []
        for k in range(4):
            cumlam += lam[nb][k]
            p = 1.0 - math.exp(-cumlam)
            pi.append(p)
            pl.append(p * Q[nb] * G[k])
        p_imp[nb], p_loc[nb] = pi, pl

    # ---- falsification checks
    print("\n--- falsification checks ---")
    d0 = dt.date(2026, 6, 21)                 # Uganda's last confirmed case
    post = cum[ANCHOR_DATE] - cum[d0]
    print(f"    post-closure window 2026-06-22 .. {ANCHOR_DATE}: {post} DRC confirmed"
          " cases, 0 importations into Uganda")
    print(f"    rule-of-three upper bound on the Uganda rate: {3.0/post:.3e} per case")
    ug = intensity["Uganda"] * SCALE
    print(f"    model Uganda rate {ug:.3e} -> expectation {post*ug:.3f},"
          f" P(observe zero) = {math.exp(-post*ug):.3f}")
    N = total_exposure
    print(f"    single-rate predictive P(>=1 importation into Uganda over the next"
          f" {N:.0f} source cases):")
    print(f"        Jeffreys Gamma(0.5,N0): {1-(post/(post+N))**0.5:.3f}")
    print(f"        flat     Gamma(1,  N0): {1-(post/(post+N)):.3f}")
    print(f"        model +4 (unrounded)  : {p_imp['Uganda'][3]:.3f}")

    hist = cum[ANCHOR_DATE]
    exp_zero = 0.0
    print(f"    zero-history: 9 non-Uganda neighbours x {hist} DRC confirmed cases,"
          " 0 detected importations")
    for nb in NEIGHBOURS:
        if nb == "Uganda":
            continue
        e = intensity[nb] * SCALE * hist
        exp_zero += e
        print(f"        {nb:<26} expectation {e:.3f}")
    print(f"        TOTAL expectation {exp_zero:.3f} -> P(observing zero) ="
          f" {math.exp(-exp_zero):.3f}")

    # ---- (g) ANY_NEIGHBOUR from UNROUNDED probabilities
    any_imp, any_loc = [], []
    for k in range(4):
        pi, pl = 1.0, 1.0
        for nb in NEIGHBOURS:
            pi *= (1.0 - p_imp[nb][k])
            pl *= (1.0 - p_loc[nb][k])
        any_imp.append(1.0 - pi)
        any_loc.append(1.0 - pl)

    # ---- report table
    print("\n--- unrounded / reported probabilities ---")
    print(f"    {'neighbour':<26}{'event':<20}" + "".join(f"{'+%d'%(k+1):>16}" for k in range(4)))
    rows = []
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            if nb == "ANY_NEIGHBOUR":
                raw = any_imp if ev == "imported_case" else any_loc
            else:
                raw = p_imp[nb] if ev == "imported_case" else p_loc[nb]
            cells = []
            for k in range(4):
                cells.append((raw[k], round(max(raw[k], FLOOR), 2)))
            for k in range(1, 4):
                if cells[k][1] < cells[k - 1][1]:
                    cells[k] = (cells[k][0], cells[k - 1][1])
            print(f"    {nb:<26}{ev:<20}" +
                  "".join(f"{c[0]:10.4f}->{c[1]:.2f}" for c in cells))
            rows.append((nb, ev, [c[1] for c in cells]))

    lookup = {(nb, ev): v for nb, ev, v in rows}
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        imp = lookup[(nb, "imported_case")]
        loc = lookup[(nb, "local_transmission")]
        for k in range(4):
            if loc[k] > imp[k]:
                loc[k] = imp[k]

    print("\n--- change in reported imported_case +4 vs the 2026-09-15 run ---")
    for nb in NEIGHBOURS:
        now = lookup[(nb, "imported_case")][3]
        print(f"    {nb:<26}{PREV_P4[nb]:.2f} -> {now:.2f}  ({now-PREV_P4[nb]:+.2f})")

    # ---- write CSV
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
                                "%.2f" % vals[k]])
    print(f"\nwrote {OUT_CSV}")

    self_check()


# ==========================================================================
# SELF-CHECK, executed against the file just written
# ==========================================================================
def self_check():
    print("\n" + "=" * 78)
    print("SELF-CHECK (against the written CSV)")
    print("=" * 78)
    with open(OUT_CSV, newline="") as fh:
        rdr = csv.DictReader(fh)
        header = rdr.fieldnames
        rows = list(rdr)
    expect = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
              "neighbour_country", "event", "horizon", "horizon_date", "probability"]
    ok = True

    def chk(label, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        print(f"    [{'PASS' if cond else 'FAIL'}] {label} {detail}")

    chk("header matches", header == expect)
    chk("row count == 88", len(rows) == 88, f"({len(rows)})")
    chk("8 rows per neighbour + 8 aggregate",
        all(sum(1 for r in rows if r["neighbour_country"] == nb) == 8
            for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]))
    chk("no source country appears as a neighbour",
        not any(r["neighbour_country"] == "DRC" for r in rows))
    chk("all probabilities in [0,1]",
        all(0.0 <= float(r["probability"]) <= 1.0 for r in rows))
    chk("all probabilities strictly interior (never 0.00 or 1.00)",
        all(0.0 < float(r["probability"]) < 1.0 for r in rows))

    by = {}
    for r in rows:
        by.setdefault((r["neighbour_country"], r["event"]), {})[r["horizon"]] = float(r["probability"])
    chk("non-decreasing across +1 -> +4 for every neighbour/event",
        all(by[k]["+1"] <= by[k]["+2"] <= by[k]["+3"] <= by[k]["+4"] for k in by))
    chk("local_transmission <= imported_case everywhere",
        all(by[(nb, "local_transmission")][h] <= by[(nb, "imported_case")][h]
            for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"] for h in ("+1", "+2", "+3", "+4")))

    for ev in ("imported_case", "local_transmission"):
        for h in ("+1", "+2", "+3", "+4"):
            ps = [by[(nb, ev)][h] for nb in NEIGHBOURS]
            a = by[("ANY_NEIGHBOUR", ev)][h]
            chk(f"ANY bound {ev} {h}", max(ps) <= a + 1e-9 <= sum(ps) + 1e-9,
                f"max={max(ps):.2f} ANY={a:.2f} sum={sum(ps):.2f}")

    dates = {(r["horizon"], r["horizon_date"], r["days_from_anchor"]) for r in rows}
    chk("horizon dates / offsets consistent", len(dates) == 4, sorted(dates))
    print("\n    OVERALL:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
