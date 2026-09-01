#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-09-01.

Province-resolved Poisson importation hazard coupled to a branching-process
establishment term.  Same structure as the 2026-08-04 / 08-11 / 08-18 / 08-25
runs so the series is directly comparable.

Every outbreak figure below traces to an in-repo file:
  * data/processed/DRC_numerical_data_daily.csv          (+ its metadata json)
  * data/processed/uganda/numerical_data_uganda_*.csv    (+ metadata json)
  * data/spread-summaries/spread_summary.json
  * data/context-summaries/context_summary.json
  * data/npi-summaries/npi_summary.json
  * data/pharma-summaries/pharma_summary.json

Method parameters taken from the literature are cited inline.

Writes  forecasts/spread/2026-09-01_full.csv  and prints every diagnostic
quoted in reasoning/2026-09-01_spread-forecast-full.md, including the
falsification checks and the full self-check.
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_CSV = os.path.join(REPO, "forecasts", "spread", "2026-09-01_full.csv")

# --------------------------------------------------------------------------
# 1. FRAME
# --------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 9, 1)          # Tuesday, from the run context
ANCHOR_DATE = dt.date(2026, 8, 30)           # INSP SitRep N deg 108, reporting day 30 Aug 2026
SOURCE_COUNTRIES = "DRC"                     # Uganda's outbreak declared over 2026-07-28 (MoH)

# Weekly reporting week-endings are Sundays this outbreak: every AfroWHO
# data-as-of date in context_summary.json from 2026-05-24 to 2026-08-16 is a
# Sunday, and the anchor 2026-08-30 is itself a Sunday.
HORIZON_DATES = [dt.date(2026, 9, 6), dt.date(2026, 9, 13),
                 dt.date(2026, 9, 20), dt.date(2026, 9, 27)]

NEIGHBOURS = [
    "Uganda", "South Sudan", "Central African Republic", "Rwanda", "Kenya",
    "Republic of the Congo", "Burundi", "Tanzania", "Zambia", "Angola",
]

# --------------------------------------------------------------------------
# 2. SOURCE PRESSURE
# --------------------------------------------------------------------------
# Sunday-ending weekly new confirmed cases in DRC, from cumulative differences
# in the repaired INSP series (spread_summary.json quotes INSP's own text for
# every reporting day; DRC_numerical_data_daily.csv agrees where it is clean).
#
#   w/e 2026-07-19  2423 - 1963 =  460
#   w/e 2026-07-26  3262 - 2423 =  839  -> adjusted 535.5 (see note)
#   w/e 2026-08-02  3802 - 3262 =  540
#   w/e 2026-08-09  4381 - 3802 =  579
#   w/e 2026-08-16  5021 - 4381 =  640
#   w/e 2026-08-23  5584 - 5021 =  563
#   w/e 2026-08-30  6100 - 5584 =  516
#
# The 2026-07-22 INSP harmonisation of the Ituri and North Kivu provincial
# databases added +369 confirmations in one day and is footnoted by INSP as not
# reflecting 24-hour notifications only; that day is replaced by the median of
# the week's other six days, giving 535.5 -- the same adjustment as the four
# previous runs, kept for comparability.  It is outside the fitting window.
WEEKLY = [
    ("2026-07-19", 460.0),
    ("2026-07-26", 535.5),
    ("2026-08-02", 540.0),
    ("2026-08-09", 579.0),
    ("2026-08-16", 640.0),
    ("2026-08-23", 563.0),
    ("2026-08-30", 516.0),
]
FIT_WINDOW = WEEKLY[-5:]          # 2026-08-02 .. 2026-08-30
DAMPING_EXPONENT = 0.55           # structural prior, unchanged from 2026-08-25


def fitted_weekly_ratio(window):
    """Log-linear least-squares fit of weekly incidence -> weekly growth ratio."""
    ys = [math.log(v) for _, v in window]
    n = len(ys)
    xs = list(range(n))
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    return math.exp(sxy / sxx)


RATIO_FIT = fitted_weekly_ratio(FIT_WINDOW)
RATIO_USED = RATIO_FIT ** DAMPING_EXPONENT
BASE_WEEK = WEEKLY[-1][1]
# The anchor coincides exactly with a reporting week-ending, so there is no
# partial bucket between the anchor and the +1 reporting week.
PROJECTED = [BASE_WEEK * RATIO_USED ** (k + 1) for k in range(4)]

# --------------------------------------------------------------------------
# 3. PROVINCE SPLIT OF THE SOURCE PRESSURE
# --------------------------------------------------------------------------
# Realized daily provincial splits of new confirmations over the seven reporting
# days 2026-08-24 .. 2026-08-30 (INSP N deg 102-108, quoted verbatim in
# spread_summary.json; Africa CDC ESB corroborates through 2026-08-28):
#
#   day     Ituri  N.Kivu  Haut-Uele  Tshopo  Bas-Uele  total
#   08-24     61      7        3         0       1        72
#   08-25     34     18        5         0       0        57
#   08-26     52     22        5         2       0        81
#   08-27     43     13       11         2       0        69
#   08-28     66     12        4         0       0        82
#   08-29     61     28        7         0       0        96
#   08-30     44      8        6         0       1        59
#   total    361    108       41         4       2       516
#   share  69.96%  20.93%   7.95%   0.78%   0.39%
#
# Windows: 08-04..07 Ituri 78.5 / NK 12.8 / HU 8.1;  08-08..15 75.7/17.1/6.6;
#          08-16..22 72.8/20.8/6.0/0.18/0.18;  08-24..30 70.0/20.9/7.95/.78/.39
# Ituri's share is continuing to fall, North Kivu has plateaued at ~21%,
# Haut-Uele rebounded and Tshopo/Bas-Uele both stepped up.  Structural prior:
# continue Ituri's decline mildly, hold North Kivu, hold Haut-Uele at its new
# level, keep Tshopo at the realized share and let Bas-Uele drift up.
SHARES = {
    "Ituri":       [0.6970, 0.6940, 0.6910, 0.6880],
    "North Kivu":  [0.2100, 0.2110, 0.2120, 0.2130],
    "Haut-Uele":   [0.0800, 0.0810, 0.0820, 0.0830],
    "Tshopo":      [0.0075, 0.0075, 0.0075, 0.0075],
    "Bas-Uele":    [0.0055, 0.0060, 0.0065, 0.0070],
    "South Kivu":  [0.0000, 0.0000, 0.0000, 0.0000],
}
for k in range(4):                       # normalise each horizon column
    tot = sum(SHARES[p][k] for p in SHARES)
    for p in SHARES:
        SHARES[p][k] /= tot

# Two off-share exposure terms ------------------------------------------------
# South Kivu: no confirmed case since 2026-05-29 (93 days at the anchor), the
# province and Miti-Murhesa are both `ended` in spread_summary.json, and the
# province transmitted no alert data at all for 26, 28 and 30 August and zero
# alerts on 29 August.  The closure is an in-repo fact; the *reporting blackout*
# argues against cutting the residual term to nothing.  Magnitude: structural
# prior, in confirmed-case-equivalents per week.
SOUTH_KIVU_CLUSTER = [0.80, 0.25, 0.10, 0.05]

# Bas-Uele undetected-chain multiplier.  The province now has FOUR confirmed
# cases in THREE health zones (Buta 08-12, Viadana 08-18, Ganga 08-24 and
# 08-30), none with a stated route, two of them community deaths found only on
# post-mortem swab; it still has no confirmatory laboratory of its own and its
# point-of-entry reporting completeness ran 22.2-60% over the window.  Against
# that, a fourth zone (Koteli) now has functioning points of control generating
# alerts, ERVEBO frontline vaccination began at Buta on 26 August and IPC inputs
# reached Bili, Titule and Bondo on 30 August -- i.e. more of the hypothesised
# hidden transmission is becoming visible.  Multiplier cut 3.0 -> 2.6 while the
# provincial share rises.  Structural prior.
BAS_UELE_MULTIPLIER = 2.6

# --------------------------------------------------------------------------
# 4. CORRIDOR COEFFICIENTS
# --------------------------------------------------------------------------
# c[i][p] = detected importations into neighbour i per confirmed case in DRC
# province p (x 1e-3, i.e. importations per 1 000 confirmed cases).  Bundles
# corridor movement intensity x P(travelling while infectious) x
# (1 - point-of-entry interception) x P(the importation is laboratory-confirmed
# and reported).  Structural priors informed by the named in-repo evidence
# discussed in the reasoning file; only Uganda's row has an empirical anchor.
PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "South Kivu"]
C = {
    #                          Ituri   N.Kivu  Haut-U   Tshopo  Bas-U   S.Kivu
    "Uganda":                 [0.1720, 0.2150, 0.0170, 0.0064, 0.0020, 0.0150],
    "South Sudan":            [0.0610, 0.0033, 0.1900, 0.0065, 0.0170, 0.0000],
    "Central African Republic": [0.0084, 0.0000, 0.0950, 0.0880, 1.0000, 0.0000],
    "Rwanda":                 [0.0079, 0.0600, 0.0000, 0.0026, 0.0000, 0.0922],
    "Kenya":                  [0.0130, 0.0107, 0.0040, 0.0035, 0.0010, 0.0067],
    "Republic of the Congo":  [0.0065, 0.0065, 0.0140, 0.1700, 0.1900, 0.0065],
    "Burundi":                [0.0045, 0.0190, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":               [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                 [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                 [0.0041, 0.0041, 0.0000, 0.0082, 0.0027, 0.0041],
}
PRIOR_C = {   # 2026-08-25 values, for the change table
    "Uganda":                 [0.1620, 0.2050, 0.0170, 0.0064, 0.0020, 0.0159],
    "South Sudan":            [0.0560, 0.0033, 0.1750, 0.0065, 0.0150, 0.0000],
    "Central African Republic": [0.0084, 0.0000, 0.0900, 0.0850, 1.0000, 0.0000],
    "Rwanda":                 [0.0079, 0.0620, 0.0000, 0.0026, 0.0000, 0.0922],
    "Kenya":                  [0.0130, 0.0105, 0.0040, 0.0033, 0.0010, 0.0067],
    "Republic of the Congo":  [0.0065, 0.0065, 0.0140, 0.1650, 0.1800, 0.0065],
    "Burundi":                [0.0045, 0.0195, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":               [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                 [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                 [0.0041, 0.0041, 0.0000, 0.0082, 0.0025, 0.0041],
}
SCALE = 1e-3

# --------------------------------------------------------------------------
# 5. ESTABLISHMENT TERM
# --------------------------------------------------------------------------
# q_i = P(>=1 *detected* onward generation | importation).  Branching process
# with negative-binomial offspring, P = 1 - (k/(k+R))^k, k = 0.18
# (Althaus CL, Ebola superspreading, Lancet Infect Dis 2015;15:507-8):
#   R = 0.30 (Toth 2015 "locally acquired under control") -> 0.162
#   R = 0.95 (Althaus point estimate)                     -> 0.282
#   R = 2.90 (Toth 2015 traveller R)                      -> 0.400
# Empirical anchors: Uganda 2026 -- 15 importations produced one seeding event
# and 5 local cases (~7%); Uganda 2019 -- 4 importations, no onward generation;
# West Africa 2014 -- Nigeria and Mali seeded onward transmission, Senegal did
# not.  Higher where first-case detection would be later.  Structural priors.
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
# produced AND had detected an onward generation by +k.  EVD serial interval
# ~15 days plus a detection lag, so an importation arriving in week +4 cannot
# show a detected second generation inside the window; the non-zero value at +1
# allows for an importation that already occurred undetected before the anchor.
# Guarantees local_transmission <= imported_case and monotonicity by design.
G = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01


def nb_establish(R, k=0.18):
    return 1.0 - (k / (k + R)) ** k


# --------------------------------------------------------------------------
# 6. HAZARD AND PROBABILITIES
# --------------------------------------------------------------------------
def weekly_lambda(nb, week_idx):
    """Poisson importation hazard for neighbour `nb` in week +(week_idx+1)."""
    cases = PROJECTED[week_idx]
    c = C[nb]
    lam = 0.0
    for j, prov in enumerate(PROVINCES):
        if prov == "South Kivu":
            exposure = SOUTH_KIVU_CLUSTER[week_idx]
        elif prov == "Bas-Uele":
            exposure = cases * SHARES[prov][week_idx] * BAS_UELE_MULTIPLIER
        else:
            exposure = cases * SHARES[prov][week_idx]
        lam += c[j] * SCALE * exposure
    return lam


results = {}
for nb in NEIGHBOURS:
    cum_lam, imp, loc = 0.0, [], []
    for k in range(4):
        cum_lam += weekly_lambda(nb, k)
        p_imp = 1.0 - math.exp(-cum_lam)
        imp.append(p_imp)
        loc.append(p_imp * Q[nb] * G[k])
    results[nb] = {"imported_case": imp, "local_transmission": loc}

# ANY_NEIGHBOUR from the UNROUNDED per-neighbour probabilities, under an
# explicit approximate-independence assumption.  Unrounded rather than rounded
# values are used because many cells sit on the 0.01 reporting floor and
# aggregating ten floored values would badly overstate the aggregate.
any_nb = {"imported_case": [], "local_transmission": []}
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        prod = 1.0
        for nb in NEIGHBOURS:
            prod *= (1.0 - results[nb][ev][k])
        any_nb[ev].append(1.0 - prod)


def report(p):
    return round(max(p, FLOOR), 2)


# --------------------------------------------------------------------------
# 7. WRITE THE CSV
# --------------------------------------------------------------------------
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"]

rows = []
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    src = results[nb] if nb in results else any_nb
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            hd = HORIZON_DATES[k]
            rows.append([
                FORECAST_DATE.isoformat(),
                ANCHOR_DATE.isoformat(),
                (hd - ANCHOR_DATE).days,
                SOURCE_COUNTRIES,
                nb,
                ev,
                "+%d" % (k + 1),
                hd.isoformat(),
                "%.2f" % report(src[ev][k]),
            ])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)

# --------------------------------------------------------------------------
# 8. DIAGNOSTICS
# --------------------------------------------------------------------------
print("=" * 78)
print("FRAME")
print("=" * 78)
print("forecast_date   %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
print("anchor_date     %s (%s)  INSP SitRep N-108: 6 100 confirmed / 2 950 deaths"
      % (ANCHOR_DATE, ANCHOR_DATE.strftime("%A")))
print("source_countries %s" % SOURCE_COUNTRIES)
for k, hd in enumerate(HORIZON_DATES):
    print("  +%d  %s (%s)  days_from_anchor=%d"
          % (k + 1, hd, hd.strftime("%A"), (hd - ANCHOR_DATE).days))

print()
print("=" * 78)
print("SOURCE PRESSURE")
print("=" * 78)
for d, v in WEEKLY:
    print("  w/e %s  %7.1f" % (d, v))
ratios = [WEEKLY[i][1] / WEEKLY[i - 1][1] for i in range(len(WEEKLY) - 4, len(WEEKLY))]
print("  last four weekly ratios: " + ", ".join("%.3f" % r for r in ratios))
print("  fitted weekly growth ratio (5-week log-linear) = %.4f" % RATIO_FIT)
print("  damped (exponent %.2f)                         = %.4f" % (DAMPING_EXPONENT, RATIO_USED))
print("  projected weeks +1..+4 = " + ", ".join("%.0f" % p for p in PROJECTED))
print("  four-week exposure     = %.0f confirmed cases" % sum(PROJECTED))
print("  (prior run 2026-08-25 projected 2 484 over its four weeks: %+.1f%%)"
      % (100.0 * (sum(PROJECTED) / 2484.0 - 1.0)))

print()
print("=" * 78)
print("SHARE-WEIGHTED PER-CASE CORRIDOR INTENSITY (x 1e-3), THIS RUN vs PRIOR")
print("=" * 78)


def weighted_intensity(coeffs):
    tot = 0.0
    for j, prov in enumerate(PROVINCES):
        if prov == "South Kivu":
            continue
        w = SHARES[prov][0] * (BAS_UELE_MULTIPLIER if prov == "Bas-Uele" else 1.0)
        tot += coeffs[j] * w
    return tot


for nb in NEIGHBOURS:
    now, before = weighted_intensity(C[nb]), weighted_intensity(PRIOR_C[nb])
    print("  %-26s %.4f  (prior %.4f, %+.1f%%)" % (nb, now, before, 100 * (now / before - 1)))

print()
print("=" * 78)
print("FALSIFICATION CHECKS AGAINST THE OBSERVED ZERO-IMPORTATION RECORD")
print("=" * 78)
# Uganda: last confirmed case 2026-06-21 (numerical_data_uganda_cases.csv);
# DRC cumulative confirmed on 2026-06-21 was 1 048, at the anchor 6 100.
UG_WINDOW_CASES = 6100 - 1048
ug_rate = weighted_intensity(C["Uganda"]) * SCALE
ug_exp = ug_rate * UG_WINDOW_CASES
print("  Uganda post-closure window (2026-06-22 .. anchor): %d DRC confirmed cases"
      % UG_WINDOW_CASES)
print("    rule-of-three ceiling on the rate  <= %.2e per source case" % (3.0 / UG_WINDOW_CASES))
print("    model rate                          = %.2e per source case" % ug_rate)
print("    E[importations] = %.3f   P(observe zero) = %.3f" % (ug_exp, math.exp(-ug_exp)))
fw = sum(PROJECTED)
print("    empirical Jeffreys Gamma(0.5,N) predictive P(>=1 in next %.0f cases) = %.3f"
      % (fw, 1.0 - (UG_WINDOW_CASES / (UG_WINDOW_CASES + fw)) ** 0.5))
print("    empirical flat    Gamma(1.0,N) predictive P(>=1 in next %.0f cases) = %.3f"
      % (fw, 1.0 - (UG_WINDOW_CASES / (UG_WINDOW_CASES + fw))))
print("    model Uganda imported_case at +4                                    = %.3f"
      % results["Uganda"]["imported_case"][3])

# Nine non-Uganda neighbours vs the whole-outbreak record.
tot_exp = 0.0
print("  Non-Uganda neighbours, whole outbreak (6 100 DRC confirmed cases, zero importations):")
for nb in NEIGHBOURS:
    if nb == "Uganda":
        continue
    e = weighted_intensity(C[nb]) * SCALE * 6100
    tot_exp += e
    print("    %-26s E = %.3f" % (nb, e))
print("    TOTAL E = %.3f   P(observe zero) = %.3f" % (tot_exp, math.exp(-tot_exp)))

print()
print("=" * 78)
print("BRANCHING-PROCESS ESTABLISHMENT REFERENCE (Althaus 2015 k = 0.18)")
print("=" * 78)
for R in (0.30, 0.95, 2.90):
    print("  R = %.2f -> P(>=1 onward generation) = %.3f" % (R, nb_establish(R)))

print()
print("=" * 78)
print("REPORTED (and unrounded) PROBABILITIES")
print("=" * 78)
hdr = "%-26s " % "neighbour" + " ".join("imp+%d      " % (k + 1) for k in range(4))
print(hdr)
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    src = results[nb] if nb in results else any_nb
    line = "%-26s " % nb
    line += " ".join("%.2f(%.4f)" % (report(src["imported_case"][k]), src["imported_case"][k])
                     for k in range(4))
    print(line)
print()
print("%-26s " % "neighbour" + " ".join("loc+%d      " % (k + 1) for k in range(4)))
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    src = results[nb] if nb in results else any_nb
    line = "%-26s " % nb
    line += " ".join("%.2f(%.4f)" % (report(src["local_transmission"][k]),
                                     src["local_transmission"][k]) for k in range(4))
    print(line)

# --------------------------------------------------------------------------
# 9. SELF-CHECK -- re-read the CSV just written and assert every condition
# --------------------------------------------------------------------------
print()
print("=" * 78)
print("SELF-CHECK (re-reading the written CSV)")
print("=" * 78)
with open(OUT_CSV) as fh:
    rd = list(csv.DictReader(fh))
assert list(rd[0].keys()) == HEADER, "header mismatch"
print("  header matches spec                                           OK")
assert len(rd) == 88, "expected 88 rows, got %d" % len(rd)
print("  88 rows (10 neighbours x 2 events x 4 horizons + 8 aggregate)  OK")

by = {}
for r in rd:
    by.setdefault((r["neighbour_country"], r["event"]), {})[r["horizon"]] = float(r["probability"])
    assert 0.0 <= float(r["probability"]) <= 1.0
    assert r["forecast_date"] == "2026-09-01" and r["anchor_date"] == "2026-08-30"
    assert r["source_countries"] == SOURCE_COUNTRIES
    assert r["neighbour_country"] != "DRC"
    hd = dt.date.fromisoformat(r["horizon_date"])
    assert hd.strftime("%A") == "Sunday"
    assert int(r["days_from_anchor"]) == (hd - ANCHOR_DATE).days
    assert len(r["probability"].split(".")[1]) == 2
print("  all probabilities in [0,1], 2 dp, Sunday horizons, days_from_anchor OK")
print("  source_countries constant; DRC never appears as a neighbour       OK")

for (nb, ev), d in by.items():
    seq = [d["+%d" % k] for k in range(1, 5)]
    assert all(seq[i] <= seq[i + 1] + 1e-12 for i in range(3)), (nb, ev, seq)
    assert all(0.0 < v < 1.0 for v in seq), (nb, ev, seq)
print("  non-decreasing +1 -> +4 for every neighbour x event; no 0.00/1.00  OK")

for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for k in range(1, 5):
        assert by[(nb, "local_transmission")]["+%d" % k] <= by[(nb, "imported_case")]["+%d" % k] + 1e-12
print("  local_transmission <= imported_case everywhere                    OK")

for ev in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        ps = [by[(nb, ev)]["+%d" % k] for nb in NEIGHBOURS]
        a = by[("ANY_NEIGHBOUR", ev)]["+%d" % k]
        assert max(ps) - 1e-12 <= a <= sum(ps) + 1e-12, (ev, k, max(ps), a, sum(ps))
        print("  %-19s +%d : max %.2f <= ANY %.2f <= sum %.2f            OK"
              % (ev, k, max(ps), a, sum(ps)))

print()
print("Wrote %s" % OUT_CSV)
