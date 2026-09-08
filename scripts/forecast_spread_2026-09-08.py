#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model - 2026-09-08 run.

Estimates, for each land-border neighbour of the currently affected country
(DR Congo), the cumulative probability by weekly horizons +1..+4 of
  (a) `imported_case`      - >=1 laboratory-confirmed BDBV case detected, and
  (b) `local_transmission` - >=1 onward generation beyond an imported case,
plus an `ANY_NEIGHBOUR` aggregate.

Structure (unchanged since the 2026-08-04 run so that runs are comparable):
  province-resolved Poisson importation hazard
    x branching-process establishment term.

Every outbreak / risk figure is read from, or traced to, an in-repo file:
  data/processed/DRC_numerical_data_daily.csv           (case series, anchor)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance)
  data/processed/uganda/numerical_data_uganda_*.csv     (calibration anchor)
  data/spread-summaries/spread_summary.json             (zone-level geography)
  data/context-summaries/context_summary.json           (risk levels, PoE, corridors)
  data/npi-summaries/npi_summary.json                   (border measures, alerts)
  data/pharma-summaries/pharma_summary.json             (vaccine status)

Method parameters taken from the literature (no current-outbreak figure from
the web) are cited inline; see reasoning/2026-09-08_spread-forecast-full.md.

Usage:  python3 scripts/forecast_spread_2026-09-08.py [--outdir DIR]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import sys

# --------------------------------------------------------------------------- #
# 0. Run frame
# --------------------------------------------------------------------------- #

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FORECAST_DATE = "2026-09-08"          # run context ("today")
ANCHOR_DATE = "2026-09-05"            # as-of date of the newest reliable DRC data
SOURCE_COUNTRIES = "DRC"              # Uganda's outbreak was declared over 2026-07-28

# Weekly reporting week-endings (Sunday, verified against AfroWHO data-as-of
# dates in context_summary.json) falling on/after FORECAST_DATE.
HORIZON_DATES = ["2026-09-13", "2026-09-20", "2026-09-27", "2026-10-04"]

NEIGHBOURS = [
    "Uganda",
    "South Sudan",
    "Central African Republic",
    "Rwanda",
    "Kenya",
    "Republic of the Congo",
    "Burundi",
    "Tanzania",
    "Zambia",
    "Angola",
]

PROBABILITY_FLOOR = 0.01              # no rare-event cell reported as 0.00

# --------------------------------------------------------------------------- #
# 1. Source pressure: DRC weekly confirmed-case incidence
# --------------------------------------------------------------------------- #

# The 2026-07-22 INSP harmonisation of the Ituri and North Kivu provincial
# databases added +369 confirmed cases in one day and is footnoted by INSP as
# not reflecting 24-hour notifications only.  That day is replaced by the
# median of the week's other six days, as in every run since 2026-08-04.
HARMONISATION_WEEK = "2026-07-26"
HARMONISATION_ADJUSTED = 535.5

# Damping exponent applied to the fitted weekly growth ratio.  STRUCTURAL
# PRIOR, held at 0.55 since the 2026-08-11 run (deliberately not refitted to a
# single week's error).
DAMPING_EXPONENT = 0.55

FIT_WEEKS = ["2026-08-02", "2026-08-09", "2026-08-16", "2026-08-23",
             "2026-08-30", "2026-09-06"]


def read_case_series(path: str) -> dict[str, int]:
    """Cumulative national confirmed cases by reporting day."""
    series: dict[str, int] = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            raw = (row.get("national_cumulative_confirmed_cases") or "").strip()
            if not raw:
                continue
            value = int(raw)
            date = row["date"]
            # Drop the 2026-08-06 row: INSP's grid fallback wrote that day's
            # daily-new values (5 / 53 / 3) into the cumulative columns.
            if date == "2026-08-06":
                continue
            series[date] = value
    return series


def weekly_new(series: dict[str, int], week_ending: str) -> int | None:
    prev = (dt.date.fromisoformat(week_ending) - dt.timedelta(days=7)).isoformat()
    if week_ending in series and prev in series:
        return series[week_ending] - series[prev]
    return None


def sunday_factor(series: dict[str, int], sundays: list[str]) -> float:
    """Mean ratio of a Sunday's confirmations to that week's daily mean.

    Used only to complete the partial week ending 2026-09-06, of which six of
    seven days are observed at the anchor.
    """
    ratios = []
    for sun in sundays:
        prev_day = (dt.date.fromisoformat(sun) - dt.timedelta(days=1)).isoformat()
        week = weekly_new(series, sun)
        if sun in series and prev_day in series and week:
            ratios.append((series[sun] - series[prev_day]) / (week / 7.0))
    return sum(ratios) / len(ratios)


def loglinear_ratio(values: list[float]) -> tuple[float, float]:
    """Least-squares log-linear fit -> (weekly growth ratio, fitted last level)."""
    n = len(values)
    xs = list(range(n))
    ys = [math.log(v) for v in values]
    xbar = sum(xs) / n
    ybar = sum(ys) / n
    sxy = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    sxx = sum((x - xbar) ** 2 for x in xs)
    slope = sxy / sxx
    fitted_last = math.exp(ybar + slope * (xs[-1] - xbar))
    return math.exp(slope), fitted_last


# --------------------------------------------------------------------------- #
# 2. Province split of the source pressure  (STRUCTURAL PRIOR, see reasoning)
# --------------------------------------------------------------------------- #

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele", "South Kivu"]

# Realized daily provincial splits of new confirmations, INSP N deg 109-114
# (reporting days 2026-08-31 ... 2026-09-05), quoted verbatim in
# spread_summary.json; Africa CDC executive briefs corroborate 09-02..09-04.
REALIZED_SPLIT = {
    "2026-08-31": {"Ituri": 49, "North Kivu": 32, "Haut-Uele": 5},
    "2026-09-01": {"Ituri": 39, "North Kivu": 20, "Haut-Uele": 4, "Tshopo": 1},
    "2026-09-02": {"Ituri": 60, "North Kivu": 25, "Haut-Uele": 5, "Tshopo": 2},
    "2026-09-03": {"Ituri": 60, "North Kivu": 25, "Haut-Uele": 9},
    "2026-09-04": {"Ituri": 53, "North Kivu": 31, "Haut-Uele": 2},
    "2026-09-05": {"Ituri": 49, "North Kivu": 31, "Haut-Uele": 2},
}

# Forward shares by horizon: Ituri's five-window decline continued, North Kivu
# surged (its share of the day's new cases ran 36.0% on 09-04 and 37.8% on
# 09-05 per INSP's key messages), Haut-Uele fell back, Bas Uele went quiet.
# The North Kivu rise is damped below its realized 32.5% at +1 and allowed to
# drift up; Bas Uele keeps a small non-zero share (16 high-risk contacts under
# post-exposure prophylaxis at Buta and Ganga).
SHARES = {
    "Ituri":      [0.622, 0.615, 0.608, 0.601],
    "North Kivu": [0.315, 0.320, 0.325, 0.330],
    "Haut-Uele":  [0.055, 0.056, 0.057, 0.058],
    "Tshopo":     [0.0055, 0.0055, 0.0055, 0.0055],
    "Bas Uele":   [0.0025, 0.0030, 0.0035, 0.0040],
    "South Kivu": [0.0, 0.0, 0.0, 0.0],
}

# South Kivu residual-cluster term: confirmed-case-equivalents per week.
# The province is 99 days without a confirmed case and carries status `ended`,
# but transmitted no alert data at all on 09-01, 09-03 and 09-05 (no report at
# all on 09-03) while 8 000-9 000 travellers/day continue through the Uvira
# crossings, whose Kavimvira, Kalundu Port SNCC and Baraka points of entry
# still have no isolation facility.  MAGNITUDE IS A STRUCTURAL PRIOR.
SOUTH_KIVU_CLUSTER = [0.60, 0.20, 0.08, 0.04]

# Bas Uele hidden-transmission multiplier.  Cut 2.6 -> 2.1: WHO (23 Aug)
# records new laboratory capacity established at Buta, the province tested
# 3-8 samples on each of 08-31..09-05 with every result negative, two new
# points of control were activated on 09-04 (PK3 Ango, PK5 Dakwa) and ERVEBO
# reached 500 frontline persons plus high-risk contacts at Buta.  Against
# that, it transmitted no point-of-entry report at all on 09-04.
# STRUCTURAL PRIOR.
BAS_UELE_MULTIPLIER = 2.1

# --------------------------------------------------------------------------- #
# 3. Corridor coefficients c_ip  (detected importations per confirmed case in
#    DRC province p), x 1e-3.  STRUCTURAL PRIORS, evidence-anchored per
#    neighbour in the reasoning file; only the marked entries changed.
# --------------------------------------------------------------------------- #

COEF = {
    #                        Ituri    NorthKivu Haut-Uele Tshopo  BasUele  SouthKivu
    "Uganda":                  [0.1680, 0.1890, 0.0170, 0.0064, 0.0020, 0.0150],
    "South Sudan":             [0.0570, 0.0033, 0.1880, 0.0065, 0.0170, 0.0000],
    "Central African Republic": [0.0084, 0.0000, 0.0940, 0.0890, 1.0000, 0.0000],
    "Rwanda":                  [0.0079, 0.0840, 0.0000, 0.0026, 0.0000, 0.0922],
    "Kenya":                   [0.0130, 0.0110, 0.0040, 0.0035, 0.0010, 0.0067],
    "Republic of the Congo":   [0.0065, 0.0065, 0.0140, 0.1730, 0.1900, 0.0065],
    "Burundi":                 [0.0045, 0.0190, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":                [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                  [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                  [0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0041],
}
COEF_PRIOR_RUN = {  # 2026-09-01 values, for the diagnostic table only
    "Uganda":                  [0.1720, 0.2150, 0.0170, 0.0064, 0.0020, 0.0150],
    "South Sudan":             [0.0610, 0.0033, 0.1900, 0.0065, 0.0170, 0.0000],
    "Central African Republic": [0.0084, 0.0000, 0.0950, 0.0880, 1.0000, 0.0000],
    "Rwanda":                  [0.0079, 0.0600, 0.0000, 0.0026, 0.0000, 0.0922],
    "Kenya":                   [0.0130, 0.0107, 0.0040, 0.0035, 0.0010, 0.0067],
    "Republic of the Congo":   [0.0065, 0.0065, 0.0140, 0.1700, 0.1900, 0.0065],
    "Burundi":                 [0.0045, 0.0190, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":                [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                  [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                  [0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0041],
}
SCALE = 1e-3

# --------------------------------------------------------------------------- #
# 4. Establishment term
# --------------------------------------------------------------------------- #

# q_i = P(>=1 detected onward generation | importation).
# Branching process with negative-binomial offspring, P = 1 - (k/(k+R))^k,
# k = 0.18 (Althaus CL, Lancet Infect Dis 2015;15:507-8) gives 0.162 at
# R = 0.3 (Toth et al., EID 2015;21(8) "locally acquired under control"),
# 0.282 at R = 0.95 and 0.400 at R = 2.9 (Toth's traveller R).
# Empirical anchors: Uganda 2026 - 15 importations produced one seeding event
# and 5 local cases; Uganda 2019 - 4 importations, no onward generation;
# West Africa 2014 - Nigeria (20 cases) and Mali (8) seeded onward
# transmission, Senegal (1) did not.
# Assigned higher where first-case detection would be later (WHO's rapid risk
# assessment names insufficient laboratory capacity and limited BVD experience
# as drivers for the land-neighbour class).  ALL STRUCTURAL PRIORS; unchanged
# this run - WHO's repeat-readiness list grew only by adding Uganda (23 Aug),
# and Burundi remains the only neighbour with no repeat assessment on record.
Q = {
    "Central African Republic": 0.36,
    "South Sudan": 0.32,
    "Republic of the Congo": 0.29,
    "Burundi": 0.27,
    "Tanzania": 0.26,
    "Angola": 0.26,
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
# the anchor.  Guarantees local_transmission <= imported_case and monotonicity.
G = [0.15, 0.40, 0.65, 0.85]

# --------------------------------------------------------------------------- #
# 5. Falsification checks against the observed record
# --------------------------------------------------------------------------- #

UGANDA_IMPORTED_CASES = 15        # numerical_data_uganda_numerical_values.csv
UGANDA_LOCAL_CASES = 5            # idem
UGANDA_FIRST_CASE = "2026-05-15"  # numerical_data_uganda_cases.csv
UGANDA_LAST_CASE = "2026-06-21"   # idem; outbreak declared over 2026-07-28
DRC_CUM_AT_UGANDA_FIRST = 8       # DRC_numerical_data_daily.csv, 2026-05-14
DRC_CUM_AT_UGANDA_LAST = 1048     # DRC_numerical_data_daily.csv, 2026-06-21


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=REPO)
    args = ap.parse_args()

    series = read_case_series(
        os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv"))
    anchor_cum = series[ANCHOR_DATE]

    print("=" * 78)
    print(f"BDBV cross-border spillover model - forecast {FORECAST_DATE}")
    print("=" * 78)
    print(f"anchor {ANCHOR_DATE}: {anchor_cum} cumulative confirmed cases "
          f"(INSP SitRep N deg 114, reporting day 05 Sep 2026)")
    print(f"source_countries = {SOURCE_COUNTRIES}   neighbours = {len(NEIGHBOURS)}")

    # ---- 5a. weekly incidence and the partial week ---------------------- #
    observed = {}
    for wk in ["2026-07-19", "2026-07-26", "2026-08-02", "2026-08-09",
               "2026-08-16", "2026-08-23", "2026-08-30"]:
        observed[wk] = float(weekly_new(series, wk))
    partial_days = 6
    partial_new = series[ANCHOR_DATE] - series["2026-08-30"]

    sf = sunday_factor(series, ["2026-08-02", "2026-08-09", "2026-08-16",
                                "2026-08-23", "2026-08-30"])
    # full week = m*7 with Sunday = sf*m and the six observed days summing to
    # partial_new  ->  m = partial_new / (7 - sf)
    week0906_mean = partial_new / (7.0 - sf)
    week0906 = week0906_mean * 7.0
    sunday0906 = week0906_mean * sf

    print("\n-- weekly new confirmed cases (Sunday week-endings) --")
    for wk, v in observed.items():
        tag = f"  (harmonisation-adjusted to {HARMONISATION_ADJUSTED})" \
            if wk == HARMONISATION_WEEK else ""
        print(f"  {wk}: {v:7.1f}{tag}")
    print(f"  2026-09-06: {partial_new} observed over {partial_days} of 7 days "
          f"-> full week estimated {week0906:6.1f} "
          f"(Sunday factor {sf:.3f}, Sunday 09-06 ~ {sunday0906:4.1f})")

    fit_values = []
    for wk in FIT_WEEKS:
        if wk == HARMONISATION_WEEK:
            fit_values.append(HARMONISATION_ADJUSTED)
        elif wk == "2026-09-06":
            fit_values.append(week0906)
        else:
            fit_values.append(observed[wk])
    ratio_raw, fitted_last = loglinear_ratio(fit_values)
    ratio = ratio_raw ** DAMPING_EXPONENT

    print(f"\nlog-linear fit over {FIT_WEEKS[0]}..{FIT_WEEKS[-1]}: "
          f"weekly ratio {ratio_raw:.4f}, damped (^{DAMPING_EXPONENT}) "
          f"{ratio:.4f}; fitted level at last week {fitted_last:.1f}")
    # cross-check: fit excluding the estimated partial week
    ratio_excl, _ = loglinear_ratio(fit_values[:-1])
    print(f"  cross-check excluding the estimated 09-06 week: ratio {ratio_excl:.4f}")

    weekly_cases = []
    level = fitted_last
    for _ in range(4):
        level = level * ratio
        weekly_cases.append(level)

    # partial bucket: anchor is Saturday 2026-09-05, so horizon +1 (week ending
    # 2026-09-13) additionally covers the residual day 2026-09-06.
    partial_bucket = sunday0906
    exposure = [partial_bucket + weekly_cases[0]] + weekly_cases[1:]
    print("\n-- projected confirmed-case exposure by horizon --")
    cum = 0.0
    for k in range(4):
        cum += exposure[k]
        extra = f"  (= {partial_bucket:.1f} residual 09-06 + {weekly_cases[0]:.1f})" \
            if k == 0 else ""
        print(f"  +{k+1} ({HORIZON_DATES[k]}): week {exposure[k]:6.1f}, "
              f"cumulative {cum:7.1f}{extra}")
    total_exposure = cum
    print(f"  four-week total exposure = {total_exposure:.0f} confirmed cases")

    # ---- 5b. realized provincial split --------------------------------- #
    totals = {p: 0 for p in PROVINCES}
    grand = 0
    for day, split in REALIZED_SPLIT.items():
        for prov, n in split.items():
            totals[prov] += n
            grand += n
    print("\n-- realized provincial split of new confirmations, "
          "2026-08-31..2026-09-05 (INSP N deg 109-114) --")
    for p in PROVINCES:
        if totals[p] or p in ("Bas Uele", "South Kivu"):
            print(f"  {p:12} {totals[p]:4d}  ({100*totals[p]/grand:5.2f}%)")
    print(f"  {'total':12} {grand:4d}")
    assert grand == partial_new, (grand, partial_new)

    # ---- 5c. per-week province case loads ------------------------------ #
    prov_cases = {p: [] for p in PROVINCES}
    for k in range(4):
        col = {p: SHARES[p][k] for p in PROVINCES}
        s = sum(col.values())
        for p in PROVINCES:
            prov_cases[p].append(exposure[k] * col[p] / s)

    # ---- 5d. hazards ---------------------------------------------------- #
    lam = {n: [] for n in NEIGHBOURS}
    for n in NEIGHBOURS:
        c = COEF[n]
        for k in range(4):
            v = 0.0
            for j, p in enumerate(PROVINCES):
                cases = prov_cases[p][k]
                if p == "South Kivu":
                    cases = SOUTH_KIVU_CLUSTER[k]
                elif p == "Bas Uele":
                    cases = cases * BAS_UELE_MULTIPLIER
                v += c[j] * SCALE * cases
            lam[n].append(v)

    p_imp = {}
    p_loc = {}
    for n in NEIGHBOURS:
        cumlam = 0.0
        imp, loc = [], []
        for k in range(4):
            cumlam += lam[n][k]
            pi = 1.0 - math.exp(-cumlam)
            imp.append(pi)
            loc.append(pi * Q[n] * G[k])
        p_imp[n] = imp
        p_loc[n] = loc

    # ---- 5e. corridor-intensity diagnostic ------------------------------ #
    print("\n-- share-weighted per-case corridor intensity (x1e-3), "
          "this run vs 2026-09-01 --")
    w = [SHARES[p][0] for p in PROVINCES]
    ws = sum(w)
    for n in NEIGHBOURS:
        now = sum(COEF[n][j] * SHARES[PROVINCES[j]][0] for j in range(6)) / ws
        was = sum(COEF_PRIOR_RUN[n][j] * 0.0 for j in range(6))  # placeholder
        # prior-run shares (2026-09-01): Ituri .697 NK .210 HU .080 Tsh .0075
        # BasUele .0055 SK 0
        prior_shares = [0.697, 0.210, 0.080, 0.0075, 0.0055, 0.0]
        was = sum(COEF_PRIOR_RUN[n][j] * prior_shares[j]
                  for j in range(6)) / sum(prior_shares)
        chg = 100.0 * (now / was - 1.0) if was else float("nan")
        print(f"  {n:26} {now:.4f}   prior {was:.4f}   {chg:+6.1f}%")

    # ---- 5f. falsification against the observed record ------------------ #
    print("\n-- falsification checks --")
    early_n = DRC_CUM_AT_UGANDA_LAST - DRC_CUM_AT_UGANDA_FIRST
    print(f"  Uganda early-corridor rate: {UGANDA_IMPORTED_CASES} imported cases "
          f"per {early_n} DRC confirmed cases "
          f"({UGANDA_IMPORTED_CASES/early_n:.4e} per case)")
    post_n = anchor_cum - DRC_CUM_AT_UGANDA_LAST
    print(f"  Uganda post-closure window: 0 importations over {post_n} DRC "
          f"confirmed cases -> rule-of-three ceiling {3.0/post_n:.3e} per case")

    ug_rate = sum(COEF["Uganda"][j] * SCALE * SHARES[PROVINCES[j]][0]
                  for j in range(6)) / ws
    ug_expected = ug_rate * post_n
    print(f"  model implies Uganda rate {ug_rate:.3e} per case -> "
          f"E[importations] over that window = {ug_expected:.3f}, "
          f"P(observe zero) = {math.exp(-ug_expected):.3f}")

    others = [n for n in NEIGHBOURS if n != "Uganda"]
    total_expect = 0.0
    per_country = {}
    for n in others:
        rate = sum(COEF[n][j] * SCALE * SHARES[PROVINCES[j]][0]
                   for j in range(6)) / ws
        e = rate * anchor_cum
        per_country[n] = e
        total_expect += e
    print(f"  nine other neighbours x {anchor_cum} DRC confirmed cases -> "
          f"E[importations] = {total_expect:.3f}, "
          f"P(observe zero) = {math.exp(-total_expect):.3f}")
    for n in others:
        print(f"      {n:26} {per_country[n]:.3f}")

    # Empirical Poisson predictive cross-check on Uganda's zero record.
    jeff = 1.0 - (post_n / (post_n + total_exposure)) ** 0.5
    flat = 1.0 - (post_n / (post_n + total_exposure)) ** 1.0
    print(f"  empirical predictive P(>=1 Uganda importation over the next "
          f"{total_exposure:.0f} source cases): Jeffreys {jeff:.3f}, "
          f"flat {flat:.3f}; model +4 = {p_imp['Uganda'][3]:.3f}")

    # ---- 5g. aggregate -------------------------------------------------- #
    any_imp, any_loc = [], []
    for k in range(4):
        pi = 1.0
        pl = 1.0
        for n in NEIGHBOURS:
            pi *= (1.0 - p_imp[n][k])
            pl *= (1.0 - p_loc[n][k])
        any_imp.append(1.0 - pi)
        any_loc.append(1.0 - pl)

    # ---- 5h. report and write ------------------------------------------ #
    def rep(x: float) -> float:
        return round(max(x, PROBABILITY_FLOOR), 2)

    print("\n-- reported probabilities (unrounded in brackets) --")
    hdr = f"{'neighbour':26} " + " ".join(f"imp+{k+1:<11}" for k in range(4)) \
        + " " + " ".join(f"loc+{k+1:<11}" for k in range(4))
    print(hdr)
    for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        imp = any_imp if n == "ANY_NEIGHBOUR" else p_imp[n]
        loc = any_loc if n == "ANY_NEIGHBOUR" else p_loc[n]
        cells = " ".join(f"{rep(v):.2f}({v:.4f})" for v in imp) + " " + \
                " ".join(f"{rep(v):.2f}({v:.4f})" for v in loc)
        print(f"{n:26} {cells}")

    anchor = dt.date.fromisoformat(ANCHOR_DATE)
    rows = []
    for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for event, vals in (("imported_case", any_imp if n == "ANY_NEIGHBOUR" else p_imp[n]),
                            ("local_transmission", any_loc if n == "ANY_NEIGHBOUR" else p_loc[n])):
            for k in range(4):
                hd = dt.date.fromisoformat(HORIZON_DATES[k])
                rows.append({
                    "forecast_date": FORECAST_DATE,
                    "anchor_date": ANCHOR_DATE,
                    "days_from_anchor": (hd - anchor).days,
                    "source_countries": SOURCE_COUNTRIES,
                    "neighbour_country": n,
                    "event": event,
                    "horizon": f"+{k+1}",
                    "horizon_date": HORIZON_DATES[k],
                    "probability": f"{rep(vals[k]):.2f}",
                })

    outdir = os.path.join(args.outdir, "forecasts", "spread")
    os.makedirs(outdir, exist_ok=True)
    outpath = os.path.join(outdir, f"{FORECAST_DATE}_full.csv")
    fields = ["forecast_date", "anchor_date", "days_from_anchor",
              "source_countries", "neighbour_country", "event", "horizon",
              "horizon_date", "probability"]
    with open(outpath, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)
    print(f"\nwrote {outpath}  ({len(rows)} rows)")

    # ---- 5i. self-check on the file just written ------------------------ #
    print("\n-- self-check --")
    with open(outpath, newline="") as fh:
        rd = csv.DictReader(fh)
        assert rd.fieldnames == fields, rd.fieldnames
        got = list(rd)
    assert len(got) == 88, len(got)

    by = {}
    for r in got:
        p = float(r["probability"])
        assert 0.0 <= p <= 1.0
        assert 0.0 < p < 1.0, r
        assert len(r["probability"].split(".")[1]) == 2, r
        hd = dt.date.fromisoformat(r["horizon_date"])
        assert hd.weekday() == 6, r                     # Sunday week-endings
        assert int(r["days_from_anchor"]) == (hd - anchor).days, r
        assert r["source_countries"] == SOURCE_COUNTRIES
        assert r["neighbour_country"] != "DRC"
        by[(r["neighbour_country"], r["event"], r["horizon"])] = p

    names = NEIGHBOURS + ["ANY_NEIGHBOUR"]
    for n in names:
        for ev in ("imported_case", "local_transmission"):
            v = [by[(n, ev, f"+{k+1}")] for k in range(4)]
            assert all(v[i] <= v[i + 1] for i in range(3)), (n, ev, v)
        for k in range(4):
            assert by[(n, "local_transmission", f"+{k+1}")] <= \
                   by[(n, "imported_case", f"+{k+1}")], (n, k)
        assert len([1 for r in got if r["neighbour_country"] == n]) == 8, n
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            ps = [by[(n, ev, f"+{k+1}")] for n in NEIGHBOURS]
            agg = by[("ANY_NEIGHBOUR", ev, f"+{k+1}")]
            assert max(ps) <= agg + 1e-9 <= sum(ps) + 1e-9, (ev, k, max(ps), agg, sum(ps))
            print(f"  {ev:18} +{k+1}: max {max(ps):.2f} <= ANY {agg:.2f} "
                  f"<= sum {sum(ps):.2f}  OK")
    print("  88 rows, header matches, monotone, local <= imported, "
          "no 0.00/1.00, Sundays, days_from_anchor consistent  OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
