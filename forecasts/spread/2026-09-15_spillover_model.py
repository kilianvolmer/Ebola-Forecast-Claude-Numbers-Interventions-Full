#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-09-15.

Province-resolved Poisson importation hazard coupled to a branching-process
establishment term.  Same structure as the 2026-08-04 / 08-11 / 08-18 / 08-25 /
09-01 / 09-08 runs so the series is directly comparable; this run adds a
seventh source province (Sud Ubangi, newly affected 2026-09-10).

Every outbreak figure below traces to an in-repo file:
  * data/processed/DRC_numerical_data_daily.csv          (+ its metadata json)
  * data/processed/uganda/numerical_data_uganda_*.csv    (+ metadata json)
  * data/spread-summaries/spread_summary.json
  * data/context-summaries/context_summary.json
  * data/npi-summaries/npi_summary.json
  * data/pharma-summaries/pharma_summary.json

Method parameters taken from the literature are cited inline.

Writes  forecasts/spread/2026-09-15_full.csv  and prints every diagnostic
quoted in reasoning/2026-09-15_spread-forecast-full.md, including the
falsification checks and the full self-check, which it executes against the
file it has just written.

Run:  python3 forecasts/spread/2026-09-15_spillover_model.py
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-15_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

# ==========================================================================
# 1. FRAME
# ==========================================================================
FORECAST_DATE = dt.date(2026, 9, 15)   # Tuesday, from the run context
ANCHOR_DATE = dt.date(2026, 9, 12)     # INSP SitRep N deg 121, reporting day 12 Sep 2026
#   https://insp.cd/sitrep-n121-mvebdb-12-09-2026/
#   SitRep_MVEBDB_121_12_09_2026.pdf
# Uganda's outbreak was declared over by its Ministry of Health on 2026-07-28
# (Africa CDC executive brief No. 71); WHO external situation report 17, data
# as of 2026-09-06, lists Uganda's outbreak status as "ended", last confirmed
# case 2026-06-21.  So the only *source* country is DRC and Uganda is a
# forecast TARGET at risk of re-introduction.
SOURCE_COUNTRIES = "DRC"

# Weekly reporting week-endings are Sundays this outbreak: every AfroWHO
# data-as-of date in context_summary.json (2026-05-24 ... 2026-09-06, incl.
# WHO external sitrep 17 "data as of 6 September 2026") is a Sunday.
# forecast_date 2026-09-15 is a Tuesday, so the next four week-endings on or
# after it are:
HORIZON_DATES = [dt.date(2026, 9, 20), dt.date(2026, 9, 27),
                 dt.date(2026, 10, 4), dt.date(2026, 10, 11)]

NEIGHBOURS = [
    "Uganda", "South Sudan", "Central African Republic", "Rwanda", "Kenya",
    "Republic of the Congo", "Burundi", "Tanzania", "Zambia", "Angola",
]

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo",
             "Bas Uele", "Sud Ubangi"]

# ==========================================================================
# 2. SOURCE PRESSURE
# ==========================================================================
# Sunday-ending weekly new confirmed cases in DRC, from cumulative differences
# in data/processed/DRC_numerical_data_daily.csv.  Every value used below is
# read from that file at run time (see load_weekly()).
#
# The week ending 2026-07-26 contains INSP's 2026-07-22 harmonisation of the
# Ituri and North Kivu provincial databases (+369 confirmed in a single day,
# footnoted by INSP as not reflecting 24-hour notifications only).  That day is
# replaced by the median of the week's other six days -- the same adjustment as
# the six previous runs, kept for comparability.  It sits outside the fitting
# window in any case.
HARMONISATION_DAY = dt.date(2026, 7, 22)

# Damping exponent on the fitted weekly growth ratio.  STRUCTURAL PRIOR,
# unchanged since the 2026-08-11 run; holding it constant avoids refitting a
# smoothing parameter to a single week's error.
DAMPING = 0.55

N_FIT_WEEKS = 6        # rolling six-week log-linear fit, as in every prior run


def load_daily():
    """Cumulative confirmed cases by date from the in-repo INSP series."""
    out = {}
    with open(DRC_CSV, newline="") as fh:
        for row in csv.DictReader(fh):
            v = row.get("national_cumulative_confirmed_cases")
            if v:
                out[dt.date.fromisoformat(row["date"])] = int(v)
    return out


def daily_new(cum):
    """New confirmed cases per day (only where the previous day is observed)."""
    out = {}
    for d in sorted(cum):
        p = d - dt.timedelta(days=1)
        if p in cum:
            out[d] = cum[d] - cum[p]
    return out


def sundays_upto(last):
    """All Sunday week-endings present in the series, oldest first."""
    s = []
    d = last
    while d.weekday() != 6:          # 6 == Sunday
        d -= dt.timedelta(days=1)
    while d >= dt.date(2026, 6, 28):
        s.append(d)
        d -= dt.timedelta(days=7)
    return sorted(s)


# ==========================================================================
# 3. PROVINCE SPLIT OF THE SOURCE PRESSURE
# ==========================================================================
# Realised provincial splits of new confirmations over the seven reporting days
# since the previous anchor, 2026-09-06 ... 2026-09-12, taken from INSP
# situation reports N deg 115-121 as quoted verbatim in spread_summary.json.
# The daily rows sum exactly to the national daily increments in the CSV, and
# the provincial cumulative totals at 2026-09-11 and 2026-09-12 sum exactly to
# the national 7 113 / 7 200 confirmed and 3 437 / 3 475 deaths, so the two
# in-repo routes to the anchor reconcile with no residual.
REALISED = {
    #  day            Ituri  NK  HU  Tshopo  BasUele  SudUbangi
    dt.date(2026, 9, 6):  (39, 39, 4, 0, 0, 0),
    dt.date(2026, 9, 7):  (41, 27, 3, 0, 0, 0),
    dt.date(2026, 9, 8):  (55, 27, 2, 2, 0, 0),
    dt.date(2026, 9, 9):  (47, 46, 6, 0, 0, 0),
    dt.date(2026, 9, 10): (30, 43, 6, 0, 0, 1),
    dt.date(2026, 9, 11): (33, 50, 6, 1, 1, 0),
    dt.date(2026, 9, 12): (44, 37, 3, 3, 0, 0),
}

# Forward shares.  North Kivu's realised share is damped slightly below its
# realised level at +1 (a seven-day window whose daily NK share swung
# 47.6 / 38.0 / 31.4 / 46.5 / 53.8 / 54.9 / 42.5 % is noisy) and allowed to
# drift up, continuing the trend WHO's own 21-day comparison corroborates
# (NK share of newly reported cases 16.7% -> 25.9%; Ituri 77.1% -> 66.5%;
# Haut-Uele 5.7% -> 6.8%, external situation report 17, data as of
# 2026-09-06).  Small non-zero Bas Uele and Sud Ubangi terms are STRUCTURAL
# PRIORS.  Columns are normalised below.
SHARES = {
    "Ituri":       [0.5000, 0.4920, 0.4840, 0.4760],
    "North Kivu":  [0.4370, 0.4440, 0.4510, 0.4580],
    "Haut-Uele":   [0.0505, 0.0510, 0.0515, 0.0520],
    "Tshopo":      [0.0090, 0.0092, 0.0094, 0.0096],
    "Bas Uele":    [0.0020, 0.0024, 0.0028, 0.0032],
    "Sud Ubangi":  [0.0015, 0.0017, 0.0019, 0.0021],
}

# --------------------------------------------------------------------------
# Off-share exposure terms
# --------------------------------------------------------------------------
# South Kivu -- province and Miti-Murhesa both carry status "ended" in
# spread_summary.json, last confirmed case 2026-05-29 (106 days at the anchor).
# Against closing it out entirely: its reporting stays dark (no alert data on
# several September days), and npi_summary.json records on 2026-09-12 that the
# Kavimvira, Kalundu Port SNCC and Baraka points of entry STILL have no
# isolation facility.  New this run: INSP records the Sud Ubangi index case as
# a man who "had left South Kivu Province on 10 July 2026" -- a travel history,
# not necessarily an infection source (62 days exceeds the BDBV incubation
# period, and the case transited Kisangani), but evidence that the South Kivu
# axis is not yet informative-silent.  The residual cluster term is therefore
# HELD rather than cut again.  Magnitudes are a STRUCTURAL PRIOR; the closure,
# the day count and the reporting blackout are in-repo facts.
SOUTH_KIVU_RESIDUAL = [0.60, 0.20, 0.08, 0.04]   # confirmed-case-equivalents/wk

# Detection multipliers on the two provinces whose confirmations are believed
# to be the visible tip of a larger unobserved burden.  STRUCTURAL PRIORS;
# the facts each rests on are in-repo.
#   Bas Uele  m = 2.1 -> 2.4 (CHANGED, RAISED -- last week's cut is reversed).
#     Detection there deteriorated materially over the reporting week:
#       * the Rubi Lisanga reference health centre has been CLOSED FOR 23 DAYS,
#         interrupting the priority activities of Buta health zone (INSP 09-10);
#       * the Buta ERVEBO stock-out that began 09-05 was still suspending
#         vaccination of front-line personnel and detainees on 09-11 and 09-12;
#       * roads impassable, community-engagement actors demotivated and "weak
#         transmission of reports from the health zones" (INSP 09-12);
#       * a patient ESCAPED from isolation on 09-12 (one of only two exits);
#       * no point-of-entry report at all was received from Bas-Uele on 09-09
#         or 09-10.
#     Against: Ganga still confirmed a case on 09-11 and seven patients remained
#     in isolation on 09-12, so the province is not reporting-dark.
#   Sud Ubangi m = 2.4 -> 2.8 (CHANGED, RAISED).  Declared affected 2026-09-10
#     on a single post-mortem community death; contact listing still only "under
#     way" on 09-11; ALL of its alert indicators (received, verified, validated,
#     investigated, transferred) are carried as "not available" for BOTH 09-11
#     and 09-12, and the province appears in none of the report's point-of-entry,
#     IPC, case-management, RCCE or logistics sections.  Its reporting is
#     therefore strictly worse than Bas-Uele's, so its multiplier is set above
#     Bas-Uele's rather than beside it.
BAS_UELE_MULT = 2.4
SUD_UBANGI_MULT = 2.8

# ==========================================================================
# 4. CORRIDOR COEFFICIENTS
# ==========================================================================
# c_ip = detected importations into neighbour i per confirmed case in DRC
# province p, in units of 1e-3 (importations per 1 000 confirmed cases).
# It bundles corridor movement intensity x P(travelling while infectious)
# x (1 - point-of-entry interception) x P(the importation is laboratory
# -confirmed and reported).
#
# Changes this run are marked CHANGED / NEW and justified in the reasoning file.
#
# Two pieces of evidence drive every change below.
#
# (i) THE NORTHERN-ITURI BORDER AXIS IS QUIET.  INSP N°121 (09-12) breaks
#     Ituri's 44 confirmations down as Bunia 14, Rwampara 6, Komanda 5,
#     Nia-Nia 5, Mongbwalu 4, Damas 3, Lita 3, Mangala 2, Mandima 1, Tchomia 1 --
#     NOT ONE case in Aru, Ariwara or Mahagi, the three health zones that make up
#     WHO's named Ariwara-Aru-Mahagi corridor to Uganda's West Nile region and
#     onward to Eastern Equatoria, South Sudan.  spread_summary.json puts their
#     last confirmed cases at Aru 2026-08-28 (15 d), Ariwara 2026-08-17 (26 d)
#     and Mahagi 2026-07-27 (47 d, status `silent`).  Ituri's residual activity
#     has instead rotated WEST along the Bunia-Komanda-Mambasa-Nia-Nia-Kisangani
#     axis.  So the Ituri coefficients of the two border-corridor neighbours
#     (Uganda, South Sudan) are cut.
#
# (ii) THE NORTH KIVU SURGE IS IN THE FAR NORTH OF THE PROVINCE.  WHO external
#     situation report 17 (data as of 2026-09-06) records North Kivu at its
#     highest incidence since the outbreak began, past 1 000 cumulative confirmed
#     cases, and the province took 45.1% of the reporting week's confirmations.
#     But spread_summary.json puts every active North Kivu health zone on the
#     Beni-Butembo-Lubero axis (Beni, Butembo, Katwa, Oicha, Kyondo, Masereka,
#     Musienene, Kalunguta, Lubero, Vuhovi, Mabalako, Mutwanga, Biena,
#     Manguredjipa, Kayna) -- 250-350 km from the Rwandan and Burundian borders --
#     while GOMA health zone has carried status `ended` since 2026-05-25 (110 d).
#     The province's share rise is therefore NOT passed through one-for-one to
#     the southern-border neighbours: their North Kivu coefficients are cut to
#     partly offset it, so that the share rise still raises them, but by less
#     than proportionally.  Uganda's North Kivu coefficient (Beni-Kasindi, which
#     sits ON the surging axis) is cut only slightly, and for the different
#     reason that a seventh week of zero detected importations out of a SURGING
#     North Kivu is itself evidence the coefficient was set too high.
C = {
    #                          Ituri    NKivu   HautU   Tshopo  BasUele SudUbangi SKivu
    "Uganda":                 (0.1600, 0.1820, 0.0170, 0.0064, 0.0020, 0.0020, 0.0150),
    "South Sudan":            (0.0540, 0.0033, 0.2050, 0.0065, 0.0170, 0.0030, 0.0000),
    "Central African Republic":(0.0084, 0.0000, 0.0940, 0.0890, 1.0000, 1.1000, 0.0000),
    "Rwanda":                 (0.0079, 0.0620, 0.0000, 0.0026, 0.0000, 0.0015, 0.0922),
    "Kenya":                  (0.0130, 0.0110, 0.0040, 0.0035, 0.0010, 0.0010, 0.0067),
    "Republic of the Congo":  (0.0065, 0.0065, 0.0140, 0.1730, 0.1900, 0.9500, 0.0065),
    "Burundi":                (0.0045, 0.0160, 0.0000, 0.0045, 0.0000, 0.0010, 0.1356),
    "Tanzania":               (0.0038, 0.0085, 0.0000, 0.0040, 0.0000, 0.0010, 0.0504),
    "Zambia":                 (0.0037, 0.0065, 0.0000, 0.0037, 0.0000, 0.0010, 0.0112),
    "Angola":                 (0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0060, 0.0041),
}
# CHANGED this run (previous value in brackets):
#   Uganda      Ituri  0.1680 -> 0.1600   northern-Ituri corridor quiet, (i)
#               NKivu  0.1890 -> 0.1820   seventh zero week out of a surging NK
#   South Sudan Ituri  0.0570 -> 0.0540   Aru/Ariwara/Mahagi quiet, (i)
#               HautU  0.1880 -> 0.2050   RAISED: Haut-Uele's own detection
#                 degraded sharply this week -- point-of-entry reporting
#                 completeness 54.5-64.0% with five points (Dusu, Apodo, Aungba,
#                 Gossamu, Doko) off-network, a TOTAL stock-out of visibility and
#                 communication materials across all its affected health zones
#                 (09-09 -> 09-11), response providers unpaid for more than two
#                 months, a persistent refusal of enumeration at Tely (Isiro) and
#                 a circulating rumour that the sick are being shut in at Isiro
#                 general referral hospital.  Haut-Uele is South Sudan's
#                 principal remaining channel now that northern Ituri is quiet,
#                 and worse detection in the source province means more
#                 undetected infectious movement across that border.
#   Rwanda      NKivu  0.0840 -> 0.0620   (ii), and one further piece of
#                 evidence: WHO's own list of this outbreak's cross-border
#                 routes -- "the Ariwara-Aru-Mahagi corridor ... and the
#                 Bunia-Nizi-Mahagi, Bunia-Tchomia (Lake Albert) and
#                 Beni-Kasindi corridors" -- contains NO DRC-Rwanda crossing.
#                 WHO names Butembo-Beni-Goma only as an INTERNAL corridor
#                 connecting the epicentre to a major population centre.  The
#                 net effect of the share rise and this cut is that Rwanda is
#                 held roughly flat rather than raised.
#   Burundi     NKivu  0.0190 -> 0.0160   (ii)
#   Tanzania    NKivu  0.0095 -> 0.0085   (ii)
#   Zambia      NKivu  0.0072 -> 0.0065   (ii)
# Sud Ubangi is a NEW column this run for every neighbour.  Its two large
# entries are CAR 1.1000 and Republic of the Congo 0.9500: Sud Ubangi is the
# DRC province that fronts the Ubangi river border with the Republic of the
# Congo along its whole western edge and that contains Zongo, directly opposite
# BANGUI, the CAR capital and the principal CAR-DRC crossing.  INSP's key
# messages of 2026-09-11 and 09-12 call for preparedness and response to be
# strengthened in "the provinces of the Fluvial Corridor", placing the Congo/
# Ubangi river axis among the priority actions.  The magnitudes are STRUCTURAL
# PRIORS; the province's affected status, its reporting blackout and INSP's
# fluvial-corridor warning are in-repo facts.
SCALE = 1e-3
COL = {"Ituri": 0, "North Kivu": 1, "Haut-Uele": 2, "Tshopo": 3,
       "Bas Uele": 4, "Sud Ubangi": 5, "South Kivu": 6}

# Previous run's share-weighted per-case corridor intensities (x1e-3), for the
# change diagnostic printed below.  Source: reasoning/2026-09-08_spread-
# forecast-full.md section 3(d).
PREV_INTENSITY = {
    "Uganda": 0.1650, "South Sudan": 0.0469, "Central African Republic": 0.0134,
    "Rwanda": 0.0314, "Kenya": 0.0118, "Republic of the Congo": 0.0083,
    "Burundi": 0.0088, "Tanzania": 0.0054, "Zambia": 0.0046, "Angola": 0.0039,
}

# ==========================================================================
# 5. ESTABLISHMENT (LOCAL TRANSMISSION)
# ==========================================================================
# q_i = P(>=1 DETECTED onward generation | importation).
# Branching process with negative-binomial offspring, P = 1 - (k/(k+R))^k.
#   k = 0.18 (95% CI 0.10-0.26), R = 0.95 (95% CI 0.57-1.34)
#     -- Althaus CL, "Ebola superspreading", Lancet Infect Dis 2015;15:507-8
#   R = 2.9 (travellers), 0.05 (medevac), 0.3 (locally acquired under control)
#     -- Toth DJA et al., Emerg Infect Dis 2015;21(8):1402-8
#   giving 0.162 at R=0.3, 0.282 at R=0.95, 0.400 at R=2.9.
# Empirical anchors: Uganda 2026 -- 15 imported confirmed cases produced one
# seeding event and 5 local cases (CDC EID 2026;32(10) early action review, and
# data/processed/uganda/numerical_data_uganda_numerical_values.csv);
# Uganda 2019 -- 4 importations, no onward generation (CDC outbreak history);
# West Africa 2014 -- Nigeria (20) and Mali (8) seeded onward transmission,
# Senegal (1) did not.
# Values are ordered by how late a first case would plausibly be detected, which
# is exactly the asymmetry WHO's own rapid risk assessment prescribes.
# STRUCTURAL PRIORS.
Q = {
    "Central African Republic": 0.35,   # CHANGED 0.36 -> 0.35
    "South Sudan": 0.32,
    "Republic of the Congo": 0.29,
    "Tanzania": 0.26,
    "Angola": 0.26,
    "Burundi": 0.25,                    # CHANGED 0.27 -> 0.25
    "Zambia": 0.25,
    "Rwanda": 0.17,
    "Kenya": 0.17,
    "Uganda": 0.14,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by horizon +k.  The EVD serial
# interval is ~15 days plus a detection lag, so an importation arriving in week
# +4 cannot show a detected second generation inside the window; the non-zero
# value at +1 allows for an importation that already occurred undetected before
# the anchor.  This construction guarantees local <= imported and monotonicity
# by design.  STRUCTURAL PRIOR, held.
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
          f"{cum[ANCHOR_DATE]} cumulative confirmed cases")

    # ---- (a) weekly source pressure, with the 07-22 harmonisation adjustment
    sun = sundays_upto(ANCHOR_DATE)
    weekly = {}
    for s in sun:
        p = s - dt.timedelta(days=7)
        if p not in cum or s not in cum:
            continue
        days = [s - dt.timedelta(days=i) for i in range(7)]
        if HARMONISATION_DAY in days and all(d in newd for d in days):
            vals = [newd[d] for d in days if d != HARMONISATION_DAY]
            weekly[s] = sum(vals) + (sorted(vals)[2] + sorted(vals)[3]) / 2
        else:
            weekly[s] = float(cum[s] - cum[p])

    print("\n(a) Sunday-ending weekly new confirmed cases")
    for s in sun:
        if s in weekly:
            raw = cum[s] - cum[s - dt.timedelta(days=7)] if s - dt.timedelta(days=7) in cum else None
            tag = "  (harmonisation-adjusted from %d)" % raw if raw and abs(raw - weekly[s]) > 1 else ""
            print(f"    w/e {s}: {weekly[s]:7.1f}{tag}")

    # complete the partial week ending 2026-09-13 (anchor is a Saturday)
    part_end = ANCHOR_DATE + dt.timedelta(days=1)
    assert part_end.weekday() == 6
    obs_days = [part_end - dt.timedelta(days=i) for i in range(1, 7)]
    partial = sum(newd[d] for d in obs_days)
    sun_factors = []
    for s in sun:
        if s in weekly and s in newd and weekly[s] > 0:
            sun_factors.append(newd[s] / (weekly[s] / 7.0))
    sf = sum(sun_factors) / len(sun_factors)
    mean_day = partial / (7.0 - sf)
    full_week = mean_day * 7.0
    residual = full_week - partial            # the estimated Sunday 2026-09-13
    print(f"\n    partial week ending {part_end}: {partial} confirmed over 6 of 7 days")
    print(f"    Sunday day-of-week factor (n={len(sun_factors)}): {sf:.4f}")
    print(f"    completed week = {full_week:.1f}; estimated Sunday {part_end} = {residual:.1f}")
    weekly[part_end] = full_week

    # ---- log-linear growth fit over the rolling six-week window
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
    print(f"    weekly growth ratio = {ratio:.4f}  -> damped^{DAMPING} = {damped:.4f}")
    print(f"    fitted level at last week = {level:.1f}")

    proj = []
    lv = level
    for _ in range(4):
        lv *= damped
        proj.append(lv)
    print("    projection weeks +1..+4:", " ".join(f"{p:.1f}" for p in proj))
    exposure = [proj[0] + residual] + proj[1:]   # 09-13 residual falls inside +1
    total_exposure = sum(exposure)
    print(f"    exposure by horizon window: " + " ".join(f"{e:.1f}" for e in exposure))
    print(f"    TOTAL FOUR-WEEK EXPOSURE = {total_exposure:.0f} confirmed cases")

    # ---- (b) realised province split
    tot = [0] * 6
    for day, vals in REALISED.items():
        for i, v in enumerate(vals):
            tot[i] += v
    gtot = sum(tot)
    print("\n(b) realised province split, 2026-09-06 .. 2026-09-12 "
          f"({gtot} confirmed; CSV increment {cum[ANCHOR_DATE] - cum[dt.date(2026,9,5)]})")
    for i, p in enumerate(PROVINCES):
        print(f"    {p:<12} {tot[i]:4d}  {100.0*tot[i]/gtot:6.2f}%")

    # normalise forward shares
    sh = {p: list(SHARES[p]) for p in PROVINCES}
    for k in range(4):
        s = sum(sh[p][k] for p in PROVINCES)
        for p in PROVINCES:
            sh[p][k] /= s
    print("\n    forward shares (normalised)")
    for p in PROVINCES:
        print(f"    {p:<12} " + " ".join(f"{sh[p][k]:.4f}" for k in range(4)))

    # ---- (d) importation hazard
    print("\n(d) share-weighted per-case corridor intensity (x1e-3)")
    print(f"    {'neighbour':<26}{'this run':>10}{'2026-09-08':>12}{'change':>10}")
    intensity = {}
    for nb in NEIGHBOURS:
        c = C[nb]
        v = sum(sh[p][0] * c[COL[p]] for p in PROVINCES)
        intensity[nb] = v
        prev = PREV_INTENSITY[nb]
        print(f"    {nb:<26}{v:10.4f}{prev:12.4f}{100.0*(v-prev)/prev:9.1f}%")
    # The table above is the RAW share-weighted intensity, directly comparable
    # with the 2026-09-08 run's published figure.  It excludes the Bas Uele and
    # Sud Ubangi detection multipliers, which the hazard below does apply; for
    # CAR and the Republic of the Congo, whose exposure runs mainly through
    # those two provinces, the raw figure understates the change.  The
    # multiplier-inclusive ("effective") intensity is therefore printed too.
    print("\n    effective (multiplier-inclusive) intensity at +1 (x1e-3)")
    eff = {}
    for nb in NEIGHBOURS:
        c = C[nb]
        m = {"Bas Uele": BAS_UELE_MULT, "Sud Ubangi": SUD_UBANGI_MULT}
        v = sum(sh[p][0] * c[COL[p]] * m.get(p, 1.0) for p in PROVINCES)
        eff[nb] = v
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
    print(f"    post-closure window 2026-06-22 .. {ANCHOR_DATE}: {post} DRC confirmed cases,"
          " 0 importations into Uganda")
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
        pi = 1.0
        pl = 1.0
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
                r = max(raw[k], FLOOR)
                cells.append((raw[k], round(r, 2)))
            # enforce monotonicity after rounding (rounding can only tie, never invert)
            for k in range(1, 4):
                if cells[k][1] < cells[k - 1][1]:
                    cells[k] = (cells[k][0], cells[k - 1][1])
            print(f"    {nb:<26}{ev:<20}" +
                  "".join(f"{c[0]:10.4f}->{c[1]:.2f}" for c in cells))
            rows.append((nb, ev, [c[1] for c in cells]))

    # local <= imported after rounding
    lookup = {(nb, ev): v for nb, ev, v in rows}
    for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        imp = lookup[(nb, "imported_case")]
        loc = lookup[(nb, "local_transmission")]
        for k in range(4):
            if loc[k] > imp[k]:
                loc[k] = imp[k]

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
    mono = all(by[k]["+1"] <= by[k]["+2"] <= by[k]["+3"] <= by[k]["+4"] for k in by)
    chk("non-decreasing across +1 -> +4 for every neighbour/event", mono)
    le = all(by[(nb, "local_transmission")][h] <= by[(nb, "imported_case")][h]
             for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"] for h in ("+1", "+2", "+3", "+4"))
    chk("local_transmission <= imported_case everywhere", le)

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
