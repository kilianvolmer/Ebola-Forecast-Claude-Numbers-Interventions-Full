#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border BDBV spillover-risk model — forecast date 2026-10-06.

Produces  forecasts/spread/2026-10-06_full.csv  (80 rows) and prints every
diagnostic quoted in  reasoning/2026-10-06_spread-forecast-full.md,
including the full self-check, executed against the file it has just written.

STRUCTURE
---------
    Lambda_i(w) = kappa_i * E(w)  +  c_i_SouthKivu * C(w)
    kappa_i     = sum_p c_ip * m_p * s_p          (per-case corridor intensity)
    P(imported by +k)  = 1 - exp( -sum_{w<=k} Lambda_i(w) )
    P(local    by +k)  = P(imported by +k) * q_i * g_k
    ANY                = Clayton survival copula on the marginals (theta = 0.5)

Every current-outbreak figure traces to an in-repo file:
  * data/processed/DRC_numerical_data_daily.csv        - national cumulative series
  * data/spread-summaries/spread_summary.json          - INSP N 129-141 provincial
                                                         and health-zone splits,
                                                         per-zone last-case dates
  * data/context-summaries/context_summary.json        - WHO risk level, priority
                                                         tiers, invasion-risk list
  * data/npi-summaries/npi_summary.json                - points of entry / control
  * data/processed/README_bdbv2026_mobility_data.md    - DRC->Uganda PoE volumes
  * data/processed/uganda/*.csv                        - Uganda May-Jul 2026 cases

Parameters that are judgment calls carry a PRIOR: tag in their comment.
"""

from __future__ import annotations

import csv
import math
import os
from datetime import date, timedelta

# --------------------------------------------------------------------------
# 0. Runtime contract
# --------------------------------------------------------------------------

FORECAST_DATE = date(2026, 10, 6)          # pipeline runtime contract
INFO_CUTOFF   = "2026-10-06T00:00Z"        # shared issue time
SOURCE_COUNTRIES = "DRC"

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV    = os.path.join(REPO, "forecasts", "spread", "2026-10-06_full.csv")

HEADER = ("forecast_date,anchor_date,days_from_anchor,source_countries,"
          "neighbour_country,event,horizon,horizon_date,probability")

# DRC's nine land-border neighbours, per the task frame.  Kenya is NOT a land
# neighbour of DRC and is excluded this run (it appeared in runs up to
# 2026-09-22 as a second-order neighbour of Uganda).
NEIGHBOURS = [
    "Uganda", "South Sudan", "Rwanda", "Central African Republic",
    "Republic of the Congo", "Burundi", "Tanzania", "Zambia", "Angola",
]

# --------------------------------------------------------------------------
# 1. Source pressure from the in-repo national series
# --------------------------------------------------------------------------

def load_series(path: str) -> list[tuple[date, int, int]]:
    """(date, cumulative confirmed cases, cumulative confirmed deaths)."""
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            cc = row["national_cumulative_confirmed_cases"].strip()
            cd = row["national_cumulative_confirmed_deaths"].strip()
            if not cc:
                continue
            y, m, d = (int(x) for x in row["date"].split("-"))
            out.append((date(y, m, d), int(cc), int(cd) if cd else 0))
    out.sort(key=lambda r: r[0])
    return out


SERIES = load_series(SERIES_CSV)

# anchor = latest date <= cutoff carrying a cumulative confirmed/death value
ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS = [
    r for r in SERIES if r[0] <= FORECAST_DATE][-1]

CUM = {d: c for d, c, _ in SERIES}


def cum_on(d: date) -> int:
    return CUM[d]


def week_total(sunday: date) -> float:
    """New confirmed cases in the Mon..Sun week ending `sunday`."""
    return cum_on(sunday) - cum_on(sunday - timedelta(days=7))


def daily(d: date) -> float:
    return cum_on(d) - cum_on(d - timedelta(days=1))


# Sunday-ending weeks that are fully observed at the anchor.
LAST_FULL_SUNDAY = date(2026, 9, 27)
FIT_WEEKS = 6                      # PRIOR: rolling window, held since 2026-08-11
DAMPING_EXPONENT = 0.55            # PRIOR: damps the fitted ratio, held since 2026-08-11

complete_sundays = [LAST_FULL_SUNDAY - timedelta(days=7 * i) for i in range(7)][::-1]
complete_totals = {s: week_total(s) for s in complete_sundays}

# ---- day-of-week completion of the partial week ending 2026-10-04 ----------
# The anchor is a Friday, so Mon..Fri of the week ending 2026-10-04 are observed
# and Sat/Sun are not.  Complete with the series' own Sat/Sun day-of-week
# factors, averaged over the seven complete weeks above.
sat_factors, sun_factors = [], []
for s in complete_sundays:
    tot = complete_totals[s]
    sat_factors.append(daily(s - timedelta(days=1)) * 7.0 / tot)
    sun_factors.append(daily(s) * 7.0 / tot)
SAT_F = sum(sat_factors) / len(sat_factors)
SUN_F = sum(sun_factors) / len(sun_factors)
MONFRI_FRACTION = (7.0 - SAT_F - SUN_F) / 7.0

PARTIAL_SUNDAY = date(2026, 10, 4)
OBS_MON_FRI = cum_on(ANCHOR_DATE) - cum_on(PARTIAL_SUNDAY - timedelta(days=7))
W0 = OBS_MON_FRI / MONFRI_FRACTION           # completed week ending 2026-10-04
POST_ANCHOR_RESIDUAL = W0 - OBS_MON_FRI      # 2026-10-03 + 2026-10-04, estimated

# ---- log-linear growth fit over the last FIT_WEEKS weekly totals ----------
fit_y = [complete_totals[s] for s in complete_sundays[-(FIT_WEEKS - 1):]] + [W0]
ys = [math.log(v) for v in fit_y]
xs = list(range(len(ys)))
xbar = sum(xs) / len(xs)
ybar = sum(ys) / len(ys)
slope = (sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
         / sum((x - xbar) ** 2 for x in xs))
RATIO_RAW = math.exp(slope)
RATIO = math.exp(DAMPING_EXPONENT * slope)

# ---- horizons: first four Sundays strictly after forecast_date ------------
HORIZON_DATES = []
d = FORECAST_DATE + timedelta(days=1)
while len(HORIZON_DATES) < 4:
    if d.weekday() == 6:
        HORIZON_DATES.append(d)
        d += timedelta(days=7)
    else:
        d += timedelta(days=1)
DAYS_FROM_ANCHOR = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]

# ---- weekly exposure per horizon window ----------------------------------
proj = []
w = W0
for _ in range(4):
    w *= RATIO
    proj.append(w)
EXPOSURE = [POST_ANCHOR_RESIDUAL + proj[0], proj[1], proj[2], proj[3]]
CUM_EXPOSURE = [sum(EXPOSURE[:k + 1]) for k in range(4)]

# --------------------------------------------------------------------------
# 2. Province split of the source pressure
# --------------------------------------------------------------------------
# INSP situation reports N 129-141, reporting days 2026-09-20 .. 2026-10-02,
# quoted verbatim in data/spread-summaries/spread_summary.json.  Each row must
# reconcile exactly with the national daily increment in the numerical series.

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi"]

INSP_DAILY = {
    # reporting day : (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele, Sud Ubangi)
    date(2026, 9, 20): (34, 23, 4, 0, 0, 0),   # N 129
    date(2026, 9, 21): (19, 13, 5, 3, 0, 0),   # N 130
    date(2026, 9, 22): (35, 11, 0, 0, 0, 1),   # N 131 - Sud Ubangi 2nd case
    date(2026, 9, 23): (31, 31, 6, 1, 1, 0),   # N 132
    date(2026, 9, 24): (35, 17, 3, 0, 1, 0),   # N 133
    date(2026, 9, 25): (31,  9, 3, 0, 0, 0),   # N 134
    date(2026, 9, 26): (57, 17, 3, 0, 1, 0),   # N 135
    date(2026, 9, 27): (27, 18, 4, 0, 0, 0),   # N 136
    date(2026, 9, 28): (36, 12, 5, 2, 0, 0),   # N 137
    date(2026, 9, 29): (32, 17, 4, 0, 0, 0),   # N 138
    date(2026, 9, 30): (43, 31, 2, 0, 0, 0),   # N 139
    date(2026, 10, 1): (49, 23, 3, 1, 0, 0),   # N 140
    date(2026, 10, 2): (28, 33, 3, 2, 0, 0),   # N 141 - Alimbongo newly affected
}

for day, split in INSP_DAILY.items():
    assert sum(split) == daily(day), (day, sum(split), daily(day))


def realised_shares(days: list[date]) -> dict[str, float]:
    tot = [0.0] * len(PROVINCES)
    for day in days:
        for i, v in enumerate(INSP_DAILY[day]):
            tot[i] += v
    n = sum(tot)
    return {p: tot[i] / n for i, p in enumerate(PROVINCES)}


days_sorted = sorted(INSP_DAILY)
SHARE_7D = realised_shares(days_sorted[-7:])     # 2026-09-26 .. 2026-10-02
SHARE_13D = realised_shares(days_sorted)         # 2026-09-20 .. 2026-10-02

# Forward shares.  The composition has been stable across the last two weeks
# (Ituri 60.0% / 59.4%, North Kivu 33.3% / 33.1%), unlike the +-15pt swings of
# mid-September, so a SINGLE forward share vector is used for all four horizons
# rather than a drifting one.
#
# Two documented adjustments to the 7d/13d mean:
#   NK_SHIFT   PRIOR: North Kivu is re-accelerating - Alimbongo declared the
#              64th affected health zone on 2026-10-02 (first new zone in two
#              weeks, and the 2nd validated hit of WHO's invasion-risk list
#              after Dungu), NK took 33 of the day's 66 confirmations, and WHO
#              ESR19 put NK at +72.7% over 21 days against Ituri -25.8%.
#   SU_FLOOR   PRIOR: Sud Ubangi's realised 13-day share is 0.0013 and its
#              7-day share 0.0000, but INSP records a SECOND confirmed case in
#              Bulu on 2026-09-22 and reads it as "continued transmission
#              beyond the single imported case"; the province reports only
#              intermittently, which biases its realised share downwards.
NK_SHIFT = 0.0150
SU_FLOOR = 0.0012

_base = {p: 0.5 * (SHARE_7D[p] + SHARE_13D[p]) for p in PROVINCES}

# The five non-Ituri shares are the realised means rounded to 4 dp, with
# NK_SHIFT added to North Kivu and Sud Ubangi replaced by SU_FLOOR.  Ituri then
# takes whatever is left, so the vector sums to exactly 1 BY CONSTRUCTION.
# (An earlier version subtracted a hand-tuned 0.0005 from Ituri to absorb the
# residual; it under-absorbed by 2e-4 and the sum assertion failed.)
_others = {
    "North Kivu": round(_base["North Kivu"] + NK_SHIFT, 4),
    "Haut-Uele":  round(_base["Haut-Uele"], 4),
    "Tshopo":     round(_base["Tshopo"], 4),
    "Bas-Uele":   round(_base["Bas-Uele"], 4),
    "Sud Ubangi": SU_FLOOR,
}
ITURI_INTENDED = round(_base["Ituri"] - NK_SHIFT, 4)
SHARE = dict(_others)
SHARE["Ituri"] = round(1.0 - sum(_others.values()), 10)

# Ituri carries the rounding residual: the 4-dp rounding of the five others
# plus the Sud Ubangi floor uplift (SU_FLOOR - _base["Sud Ubangi"]).  On this
# data that residual is about -7e-4.  Anything materially larger would mean the
# share block had been re-specified rather than merely renormalised, so the gap
# against the intended Ituri share is asserted instead of silently absorbed.
SHARE_RESIDUAL_TOL = 2e-3
assert abs(SHARE["Ituri"] - ITURI_INTENDED) < SHARE_RESIDUAL_TOL, \
    ("Ituri residual too large", SHARE["Ituri"], ITURI_INTENDED)
assert abs(sum(SHARE.values()) - 1.0) < 1e-9, SHARE

# Differential-detection multipliers.  >1 where a reported case stands for more
# undetected transmission (and therefore more unobserved cross-border movement)
# because the province's surveillance / point-of-entry layer is demonstrably
# thinner.  All are PRIOR:, each resting on in-repo facts cited in the
# reasoning file.
MULTIPLIER = {
    "Ituri":      1.0,   # PoE/PoC 100% functional on every day 09-27..10-02
    "North Kivu": 1.0,   # PoE/PoC 100% functional; but see the Vulemba killing
    "Haut-Uele":  1.3,   # PRIOR: absent from the national PoE indicator table;
                         #        highest provincial test positivity (30.0% on
                         #        09-25, 19-20% repeatedly); 4-zone medicine
                         #        stockouts; no water at Wamba GRH/CTE; RECO
                         #        activation delayed
    "Tshopo":     1.2,   # PRIOR: PoE report completeness 44.4% on 09-28, the
                         #        lowest of any province
    "Bas-Uele":   2.5,   # PRIOR: no CTE; Buta transit centre still under
                         #        construction 09-22..10-02; ERVEBO stock zero;
                         #        its PoE alerts sit "outside the indicator table"
    "Sud Ubangi": 2.6,   # PRIOR: a second confirmed case but no PoE presence at
                         #        all, and 10 days of silence since 09-22
}

# --------------------------------------------------------------------------
# 3. Corridor coefficients
# --------------------------------------------------------------------------
# c_ip = detected importations into neighbour i per DRC confirmed case in
# province p, in units of 1e-3 (i.e. importations per 1 000 confirmed cases).
# Bundles corridor movement intensity x P(travel while infectious)
# x (1 - point-of-entry interception) x P(the importation is confirmed and
# reported).  All are PRIOR:; §3(e) of the reasoning file gives the warrant for
# every value that changed this run.

COEF = {
    #                               Ituri   N.Kivu  H-Uele  Tshopo  B-Uele  S.Ubangi
    "Uganda":                   dict(zip(PROVINCES, (0.1250, 0.1950, 0.0170, 0.0064, 0.0020, 0.0020))),
    "South Sudan":              dict(zip(PROVINCES, (0.0420, 0.0033, 0.2250, 0.0065, 0.0170, 0.0030))),
    "Rwanda":                   dict(zip(PROVINCES, (0.0079, 0.0880, 0.0000, 0.0026, 0.0000, 0.0015))),
    "Central African Republic": dict(zip(PROVINCES, (0.0084, 0.0000, 0.0950, 0.0890, 1.0000, 1.2000))),
    "Republic of the Congo":    dict(zip(PROVINCES, (0.0065, 0.0065, 0.0140, 0.1800, 0.1900, 1.0400))),
    "Burundi":                  dict(zip(PROVINCES, (0.0045, 0.0200, 0.0000, 0.0045, 0.0000, 0.0010))),
    "Tanzania":                 dict(zip(PROVINCES, (0.0038, 0.0105, 0.0000, 0.0040, 0.0000, 0.0010))),
    "Zambia":                   dict(zip(PROVINCES, (0.0037, 0.0078, 0.0000, 0.0037, 0.0000, 0.0010))),
    "Angola":                   dict(zip(PROVINCES, (0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0060))),
}

# South Kivu is `ended` (last confirmed case 2026-05-29, 126 days at the
# anchor), so it carries no share; it is kept as a separate, tapering residual
# because its points of entry remain the weakest in the country.
# PRIOR: tapered from [0.50, 0.18, 0.07, 0.03] on two further weeks of silence.
SOUTH_KIVU_RESIDUAL = [0.40, 0.14, 0.05, 0.02]      # case-equivalents per window
COEF_SOUTH_KIVU = {                                  # units of 1e-3
    "Uganda": 0.0150, "South Sudan": 0.0000, "Rwanda": 0.0922,
    "Central African Republic": 0.0000, "Republic of the Congo": 0.0065,
    "Burundi": 0.1356, "Tanzania": 0.0504, "Zambia": 0.0112, "Angola": 0.0041,
}

MILLI = 1e-3

WEIGHT = {p: MULTIPLIER[p] * SHARE[p] for p in PROVINCES}
KAPPA = {n: sum(COEF[n][p] * WEIGHT[p] for p in PROVINCES) * MILLI for n in NEIGHBOURS}

# --------------------------------------------------------------------------
# 4. Establishment (local transmission) and reporting floor
# --------------------------------------------------------------------------
# q_i = P(>=1 DETECTED onward generation | importation).  Branching process
# with a negative-binomial offspring distribution, P = 1 - (k/(k+R))^k with
# k = 0.18 (Althaus 2015): 0.162 at R = 0.3, 0.282 at R = 0.95, 0.400 at
# R = 2.9.  Ordered by how late a first case would plausibly be detected - the
# asymmetry WHO's rapid risk assessment driver (ii) prescribes.  All PRIOR:.
# Unchanged from 2026-09-22: no new regional readiness measurement has been
# published since WHO's 2026-09-13 repeat-readiness average of 55% -> 61%.
Q = {
    "Central African Republic": 0.34, "South Sudan": 0.31,
    "Republic of the Congo": 0.28, "Tanzania": 0.25, "Angola": 0.25,
    "Burundi": 0.24, "Zambia": 0.24, "Rwanda": 0.17, "Uganda": 0.14,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by horizon +k.  PRIOR: held
# unchanged since 2026-08-11.  Guarantees local <= imported and monotonicity.
G = [0.15, 0.40, 0.65, 0.85]

# PRIOR: reporting floor.  Lowered from 0.01 to 0.001 this run: the CSV carries
# three decimals, so a 0.01 floor needlessly collapsed 20+ genuinely
# differentiated cells onto one value.
FLOOR = 0.001

# PRIOR: Clayton dependence parameter for the ANY_NEIGHBOUR aggregate.
# theta = 0 reproduces independence; theta = 0.5 corresponds to a gamma common
# shock of variance 0.5 on the shared source-pressure / detection process.
CLAYTON_THETA = 0.5

# --------------------------------------------------------------------------
# 5. Probabilities
# --------------------------------------------------------------------------

def hazards(n: str) -> list[float]:
    """Cumulative Lambda_i at each of the four horizons."""
    out, run = [], 0.0
    for k in range(4):
        run += KAPPA[n] * EXPOSURE[k] + COEF_SOUTH_KIVU[n] * MILLI * SOUTH_KIVU_RESIDUAL[k]
        out.append(run)
    return out


LAMBDA = {n: hazards(n) for n in NEIGHBOURS}
P_IMP = {n: [1.0 - math.exp(-L) for L in LAMBDA[n]] for n in NEIGHBOURS}
P_LOC = {n: [P_IMP[n][k] * Q[n] * G[k] for k in range(4)] for n in NEIGHBOURS}


def clayton_any(ps: list[float], theta: float) -> float:
    """P(>=1) under a Clayton survival copula; marginals preserved exactly."""
    if theta <= 0.0:
        prod = 1.0
        for p in ps:
            prod *= (1.0 - p)
        return 1.0 - prod
    s = sum((1.0 - p) ** (-theta) for p in ps) - (len(ps) - 1)
    return 1.0 - s ** (-1.0 / theta)


ANY_IMP = [clayton_any([P_IMP[n][k] for n in NEIGHBOURS], CLAYTON_THETA) for k in range(4)]
ANY_LOC = [clayton_any([P_LOC[n][k] for n in NEIGHBOURS], CLAYTON_THETA) for k in range(4)]


def report(p: float) -> float:
    return round(max(p, FLOOR), 3)


# --------------------------------------------------------------------------
# 6. Write the CSV
# --------------------------------------------------------------------------

def write_csv(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [HEADER]
    rows = [(n, P_IMP[n], P_LOC[n]) for n in NEIGHBOURS]
    rows.append(("ANY_NEIGHBOUR", ANY_IMP, ANY_LOC))
    for name, imp, loc in rows:
        for k in range(4):
            for event, series in (("imported_case", imp), ("local_transmission", loc)):
                lines.append(",".join([
                    FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                    str(DAYS_FROM_ANCHOR[k]), SOURCE_COUNTRIES, name, event,
                    f"+{k + 1}", HORIZON_DATES[k].isoformat(),
                    f"{report(series[k]):.3f}",
                ]))
    # CRLF to match every other forecast CSV in this repository (the prior
    # spillover scripts wrote via csv.writer with newline="", whose default
    # line terminator is \r\n).  newline="" stops Python translating it again.
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(lines) + "\r\n")


# --------------------------------------------------------------------------
# 7. Diagnostics and self-check
# --------------------------------------------------------------------------

def diagnostics() -> None:
    print("=" * 74)
    print("ANCHOR  %s  %d confirmed cases / %d confirmed deaths (CFR %.1f%%)"
          % (ANCHOR_DATE, ANCHOR_CASES, ANCHOR_DEATHS,
             100.0 * ANCHOR_DEATHS / ANCHOR_CASES))
    print("CUTOFF  %s   FORECAST DATE %s" % (INFO_CUTOFF, FORECAST_DATE))
    print("HORIZONS " + "  ".join("+%d %s (%dd)" % (i + 1, h, DAYS_FROM_ANCHOR[i])
                                  for i, h in enumerate(HORIZON_DATES)))
    print("-" * 74)
    print("Weekly new confirmed (Sunday-ending):")
    for s in complete_sundays:
        print("   %s  %7.1f" % (s, complete_totals[s]))
    print("   %s  %7.1f  (estimated; %d observed Mon-Fri / %.5f)"
          % (PARTIAL_SUNDAY, W0, OBS_MON_FRI, MONFRI_FRACTION))
    print("day-of-week factors: Sat %.6f  Sun %.6f  Mon-Fri fraction %.6f"
          % (SAT_F, SUN_F, MONFRI_FRACTION))
    print("growth ratio raw %.6f  damped(^%.2f) %.6f" % (RATIO_RAW, DAMPING_EXPONENT, RATIO))
    print("post-anchor residual (10-03 + 10-04) %.3f" % POST_ANCHOR_RESIDUAL)
    print("window exposure   " + "  ".join("%.3f" % e for e in EXPOSURE))
    print("cumulative        " + "  ".join("%.3f" % e for e in CUM_EXPOSURE))
    print("-" * 74)
    print("realised province shares  7d / 13d / forward")
    for p in PROVINCES:
        print("   %-11s %.4f  %.4f  %.4f   (x multiplier %.1f -> weight %.5f)"
              % (p, SHARE_7D[p], SHARE_13D[p], SHARE[p], MULTIPLIER[p], WEIGHT[p]))
    print("   shares sum to %.12f; Ituri carries the rounding residual "
          "%+.6f against its intended %.4f (tolerance %.0e)"
          % (sum(SHARE.values()), SHARE["Ituri"] - ITURI_INTENDED,
             ITURI_INTENDED, SHARE_RESIDUAL_TOL))
    print("-" * 74)
    print("per-case corridor intensity kappa_i (x1e-3) and historical expectation")
    for n in NEIGHBOURS:
        print("   %-26s %.6f    E[importations | %d cases] = %.4f"
              % (n, KAPPA[n] / MILLI, ANCHOR_CASES, KAPPA[n] * ANCHOR_CASES))
    print("-" * 74)

    # Uganda calibration: zero importations since its last case on 2026-06-21
    ug_last = date(2026, 6, 21)
    post = ANCHOR_CASES - cum_on(ug_last)
    exp_ug = KAPPA["Uganda"] * post
    print("Uganda post-closure window: %d DRC confirmed cases since %s, 0 importations"
          % (post, ug_last))
    print("   rule of three upper bound   %.3e per case" % (3.0 / post))
    print("   model rate                  %.3e per case" % KAPPA["Uganda"])
    print("   model expectation %.4f -> P(observe zero) = %.3f"
          % (exp_ug, math.exp(-exp_ug)))
    m = CUM_EXPOSURE[3]
    print("   purely empirical predictive P(>=1 next %.0f cases):"
          "  Jeffreys %.3f   flat %.3f   model +4 %.3f"
          % (m, 1 - (post / (post + m)) ** 0.5, 1 - post / (post + m), P_IMP["Uganda"][3]))

    others = [n for n in NEIGHBOURS if n != "Uganda"]
    exp_zero = sum(KAPPA[n] for n in others) * ANCHOR_CASES
    print("zero-history constraint (8 neighbours, 0 detected importations ever):")
    print("   total expectation %.4f -> P(observe zero) = %.3f"
          % (exp_zero, math.exp(-exp_zero)))
    print("-" * 74)
    print("ANY_NEIGHBOUR, Clayton theta = %.2f (independence would give):" % CLAYTON_THETA)
    ind_i = [clayton_any([P_IMP[n][k] for n in NEIGHBOURS], 0.0) for k in range(4)]
    ind_l = [clayton_any([P_LOC[n][k] for n in NEIGHBOURS], 0.0) for k in range(4)]
    print("   imported  " + "  ".join("%.4f (%.4f)" % (a, b) for a, b in zip(ANY_IMP, ind_i)))
    print("   local     " + "  ".join("%.4f (%.4f)" % (a, b) for a, b in zip(ANY_LOC, ind_l)))
    print("-" * 74)
    print("unrounded -> reported")
    for label, imp, loc in [(n, P_IMP[n], P_LOC[n]) for n in NEIGHBOURS] + \
                           [("ANY_NEIGHBOUR", ANY_IMP, ANY_LOC)]:
        print("   %-26s imp " % label
              + " ".join("%.6f->%.3f" % (v, report(v)) for v in imp))
        print("   %-26s loc " % ""
              + " ".join("%.6f->%.3f" % (v, report(v)) for v in loc))


def self_check(path: str) -> None:
    with open(path, encoding="utf-8") as fh:
        lines = [l.rstrip("\r\n") for l in fh if l.strip()]
    assert lines[0] == HEADER, "header mismatch"
    rows = [l.split(",") for l in lines[1:]]
    assert len(rows) == 80, "row count %d != 80" % len(rows)

    by = {}
    for r in rows:
        assert r[3] == "DRC"
        assert r[4] != "DRC", "DRC must never appear as a neighbour_country"
        by.setdefault((r[4], r[5]), {})[r[6]] = float(r[8])

    names = {r[4] for r in rows}
    assert names == set(NEIGHBOURS) | {"ANY_NEIGHBOUR"}, names
    for n in names:
        assert sum(1 for r in rows if r[4] == n) == 8, n

    for (name, event), vals in by.items():
        seq = [vals["+%d" % k] for k in range(1, 5)]
        assert all(0.0 <= v <= 1.0 for v in seq), (name, event, seq)
        assert all(seq[i] <= seq[i + 1] + 1e-12 for i in range(3)), \
            "not non-decreasing: %s %s %s" % (name, event, seq)

    for name in names:
        for k in range(1, 5):
            loc = by[(name, "local_transmission")]["+%d" % k]
            imp = by[(name, "imported_case")]["+%d" % k]
            assert loc <= imp + 1e-12, "local > imported: %s +%d" % (name, k)

    for event in ("imported_case", "local_transmission"):
        for k in range(1, 5):
            per = [by[(n, event)]["+%d" % k] for n in NEIGHBOURS]
            agg = by[("ANY_NEIGHBOUR", event)]["+%d" % k]
            assert max(per) - 1e-12 <= agg <= min(1.0, sum(per)) + 1e-12, \
                "ANY bound: %s +%d  %.3f <= %.3f <= %.3f" % (event, k, max(per), agg, sum(per))

    for r in rows:
        k = int(r[6][1:])
        assert r[7] == HORIZON_DATES[k - 1].isoformat()
        assert int(r[2]) == DAYS_FROM_ANCHOR[k - 1]
        assert r[1] == ANCHOR_DATE.isoformat()
        assert r[0] == FORECAST_DATE.isoformat()

    print("SELF-CHECK PASSED: 80 rows, header exact, probabilities in [0,1], "
          "non-decreasing +1->+4, local <= imported, ANY bounds satisfied.")


if __name__ == "__main__":
    diagnostics()
    write_csv(OUT_CSV)
    print("\nwrote %s" % OUT_CSV)
    self_check(OUT_CSV)
