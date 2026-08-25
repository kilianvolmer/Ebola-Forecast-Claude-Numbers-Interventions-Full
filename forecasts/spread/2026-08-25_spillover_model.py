#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border BDBV spillover-risk model - forecast date 2026-08-25.

Structure (unchanged since the 2026-08-04 run, so the runs stay comparable):

    a province-resolved Poisson importation hazard
      x  a branching-process establishment term.

Every outbreak / risk figure is read from, or traced to, an in-repo file:

  data/processed/DRC_numerical_data_daily.csv          national cumulative confirmed cases
  data/processed/DRC_numerical_data_daily_metadata.json provenance + the known parse defects
  data/processed/uganda/numerical_data_uganda_cases.csv Uganda case series (ended 2026-06-21)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv 15 imported / 5 local of 20
  data/spread-summaries/spread_summary.json            affected set, per-zone last-case dates,
                                                       INSP daily provincial splits
  data/context-summaries/context_summary.json          WHO risk levels, corridors, PoE volumes,
                                                       readiness tiers
  data/npi-summaries/npi_summary.json                  PoE activation, provider strike, Uganda
                                                       border measures
  data/pharma-summaries/pharma_summary.json            no licensed BDBV vaccine (Phase I only)

Method parameters taken from the literature (web), never outbreak figures:

  Althaus CL, Ebola superspreading, Lancet Infect Dis 2015;15:507-8
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext
    negative-binomial offspring distribution, R = 0.95 (0.57-1.34), k = 0.18 (0.10-0.26),
    72% of cases generate no secondary case.
  Toth DJA et al., Estimates of Outbreak Risk from New Introductions of Ebola with Immediate
    and Delayed Transmission Control, Emerg Infect Dis 2015;21(8)
    https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article
    R = 2.9 for travellers, 0.05 for medical evacuations, Rc = 0.3 for locally acquired cases
    under control; branching-process framework for P(outbreak | introduction).
  ECDC, Estimation of the importation risk of Bundibugyo virus into the EU/EEA, June 2026
    https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026
    Poisson ">=1 importation" formulation on a per-traveller rate (~1 per 23 000 travellers,
    90% UI 13 000-54 000); used only as an order-of-magnitude sanity bound.
  Fanelli F, Parino F, Pelle MA, Wang B et al., Importation risk and preparedness priorities
    across Africa in the 2026 Bundibugyo Ebola outbreak
    https://www.evmodelers.org/publication/26fanimp/
    neighbours carry ~85% of continental importation risk; largest readiness gaps are
    South Sudan, Burundi and the Central African Republic.
  CDC, History of Ebola Outbreaks  https://www.cdc.gov/ebola/outbreaks/index.html
    historical spillover precedent (Nigeria/Mali/Senegal 2014; Kivu 2018-2020 -> 4 cases into
    Uganda and zero elsewhere; BDBV Uganda 2007 n=131, DRC 2012 n=62, neither exported).

Run:  python3 forecasts/spread/2026-08-25_spillover_model.py
"""

import csv
import datetime as dt
import json
import math
import os
import sys

# --------------------------------------------------------------------------------------
# 0. Paths and frame
# --------------------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "spread", "2026-08-25_full.csv")

FORECAST_DATE = dt.date(2026, 8, 25)          # Tuesday, from the run context
ANCHOR_DATE = dt.date(2026, 8, 22)            # INSP sitrep N deg 0100, reporting day 22 Aug 2026
ANCHOR_CASES = 5514                           # cumulative laboratory-confirmed cases
ANCHOR_DEATHS = 2642                          # cumulative confirmed deaths

# Weekly reporting week-endings are Sundays: every AfroWHO data-as-of date in
# context_summary.json from 2026-05-24 to 2026-08-16 is a Sunday.
HORIZON_DATES = [dt.date(2026, 8, 30), dt.date(2026, 9, 6),
                 dt.date(2026, 9, 13), dt.date(2026, 9, 20)]

SOURCE_COUNTRIES = "DRC"   # Uganda's outbreak was declared over on 2026-07-28 (spread_summary
                           # status "ended", last confirmed case 2026-06-21), so Uganda is a
                           # forecast target (re-introduction), not a source.

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Central African Republic", "Kenya",
              "Republic of the Congo", "Burundi", "Tanzania", "Zambia", "Angola"]

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele"]

# --------------------------------------------------------------------------------------
# 1. Source pressure - weekly (Sunday-ending) new confirmed cases in DRC
# --------------------------------------------------------------------------------------


def load_drc_series():
    """Cumulative national confirmed cases by date, with the two documented defects repaired.

    Defect 1 - the 2026-08-06 row carries daily-new values (5 / 53 / 3) misparsed into the
      cumulative columns (metadata insp_gap_fallbacks entry for 2026-08-06). Dropped.
    Defect 2 - the 2026-08-21 and 2026-08-22 rows come from the INSP grid fallback
      (metadata insp_fallback, post_url https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/) and
      picked up the wrong grid cells: the value written into the confirmed-cases column is the
      confirmed-*deaths* figure. INSP's own text, quoted in spread_summary.json, gives
      5 458 / 2 606 for reporting day 2026-08-21 (N deg 099) and 5 514 / 2 642 for reporting
      day 2026-08-22 (N deg 0100). WHO/INSP is the more authoritative source on a matching
      date, so the series is reconciled to the sitrep figures.
    """
    series = {}
    with open(DRC_CSV, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            v = row["national_cumulative_confirmed_cases"]
            if v:
                series[dt.date.fromisoformat(row["date"])] = int(v)
    series.pop(dt.date(2026, 8, 6), None)
    series[dt.date(2026, 8, 21)] = 5458
    series[dt.date(2026, 8, 22)] = 5514
    keys = sorted(series)
    for a, b in zip(keys, keys[1:]):
        assert series[b] >= series[a], f"non-monotone cumulative series at {a}->{b}"
    return series


SERIES = load_drc_series()
assert SERIES[ANCHOR_DATE] == ANCHOR_CASES

# Realized Sunday-ending weeks. The week ending 2026-07-26 contains the 2026-07-22 INSP
# harmonisation of the Ituri and North Kivu provincial databases (+369 confirmed in one day,
# footnoted by INSP as not reflecting 24-hour notifications only); that day is replaced by the
# median of the week's other six days, giving 535.5 - the same adjustment as the three
# previous runs, kept for comparability.
WEEKS = [
    (dt.date(2026, 7, 19), 460.0),
    (dt.date(2026, 7, 26), 535.5),   # harmonisation-adjusted (raw 839)
    (dt.date(2026, 8, 2), 540.0),
    (dt.date(2026, 8, 9), 579.0),
    (dt.date(2026, 8, 16), 640.0),
]

# The week ending 2026-08-23 is incomplete at the anchor: six of its seven days are observed.
OBS_6D = SERIES[dt.date(2026, 8, 22)] - SERIES[dt.date(2026, 8, 16)]      # 493
RESIDUAL_DAY = OBS_6D / 6.0                                              # impute 2026-08-23
WEEK_0823 = OBS_6D + RESIDUAL_DAY
WEEKS.append((dt.date(2026, 8, 23), WEEK_0823))


def loglinear_ratio(values):
    xs = list(range(len(values)))
    ys = [math.log(v) for v in values]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    b = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
         / sum((x - mx) ** 2 for x in xs))
    return math.exp(b)


FIT_RATIO = loglinear_ratio([v for _, v in WEEKS[-5:]])   # last five adjusted weeks
DAMPING = 0.55                                            # structural prior, see reasoning S3(a)
GROWTH = FIT_RATIO ** DAMPING

PROJECTED = [WEEK_0823 * GROWTH ** k for k in range(1, 5)]   # weeks ending 08-30 ... 09-20

# The single day between the anchor and the start of the +1 reporting week (2026-08-23) is
# already spent; it feeds the +1 hazard as a partial bucket.
EXPOSURE = [RESIDUAL_DAY + PROJECTED[0], PROJECTED[1], PROJECTED[2], PROJECTED[3]]

# --------------------------------------------------------------------------------------
# 2. Province split of the source pressure
# --------------------------------------------------------------------------------------

# Realized daily provincial splits of new confirmations over the seven reporting days
# 2026-08-16 ... 2026-08-22 (INSP N deg 094-0100, quoted verbatim in spread_summary.json;
# Africa CDC ESB No. 91 corroborates 2026-08-16).
REALIZED_SPLIT = {
    #  reporting day : (Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele)
    dt.date(2026, 8, 16): (63, 11, 1, 1, 0),
    dt.date(2026, 8, 17): (52, 26, 6, 0, 0),
    dt.date(2026, 8, 18): (82, 12, 8, 0, 1),
    dt.date(2026, 8, 19): (56, 18, 7, 0, 0),
    dt.date(2026, 8, 20): (63, 17, 5, 0, 0),
    dt.date(2026, 8, 21): (62, 18, 3, 0, 0),
    dt.date(2026, 8, 22): (35, 16, 4, 0, 0),
}
REALIZED_TOT = [sum(v[i] for v in REALIZED_SPLIT.values()) for i in range(5)]
REALIZED_N = sum(REALIZED_TOT)
REALIZED_SHARE = [t / REALIZED_N for t in REALIZED_TOT]

# Forward shares. North Kivu's share has risen in each of the last three windows
# (12.8% -> 17.1% -> 20.8%); it is continued mildly upward (structural prior). Tshopo and
# Bas Uele are given small non-zero floors: Tshopo last confirmed 2026-08-16 and WHO
# (2026-08-16) flags the Kisangani hub; Bas Uele added a second health zone on 2026-08-18.
SHARES = [
    # Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele
    [0.725, 0.210, 0.058, 0.0035, 0.0035],
    [0.720, 0.214, 0.058, 0.0035, 0.0035],
    [0.716, 0.218, 0.058, 0.0035, 0.0035],
    [0.712, 0.222, 0.058, 0.0035, 0.0035],
]
SHARES = [[s / sum(row) for s in row] for row in SHARES]

# Bas Uele carries an undetected-chain multiplier: neither of its two confirmations has a
# stated route (Buta, a post-mortem community death with onset 2026-08-01; Viadana, a living
# case on 2026-08-18), the province has no confirmatory laboratory of its own and its
# readiness is being built from a low base. The multiplier is cut 4.0 -> 3.0 this run because
# the second zone makes part of the previously hypothesised hidden transmission visible.
BAS_UELE_MULT = 3.0

# South Kivu residual cluster, in confirmed-case-equivalents per week. The province has had no
# confirmed case since 2026-05-29 (85 days at the anchor), reports no active contact, and the
# samples analysed at Miti-Murhesa on 2026-08-21 and 2026-08-22 were all negative.
SOUTH_KIVU_CLUSTER = [1.0, 0.3, 0.1, 0.05]

# --------------------------------------------------------------------------------------
# 3. Corridor coefficients - detected importations per confirmed case in a source province
# --------------------------------------------------------------------------------------
# Units: 1e-3, i.e. importations per 1 000 confirmed cases in that province.
# "prior" = the value used by the 2026-08-18 run, for auditability.

C = {  # neighbour: [Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele, South Kivu]
    "Uganda":                   [0.1620, 0.2050, 0.0170, 0.0064, 0.0020, 0.0159],
    "South Sudan":              [0.0560, 0.0033, 0.1750, 0.0065, 0.0150, 0.0000],
    "Rwanda":                   [0.0079, 0.0620, 0.0000, 0.0026, 0.0000, 0.0922],
    "Central African Republic": [0.0084, 0.0000, 0.0900, 0.0850, 1.0000, 0.0000],
    "Kenya":                    [0.0130, 0.0105, 0.0040, 0.0033, 0.0010, 0.0067],
    "Republic of the Congo":    [0.0065, 0.0065, 0.0140, 0.1650, 0.1800, 0.0065],
    "Burundi":                  [0.0045, 0.0195, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":                 [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                   [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                   [0.0041, 0.0041, 0.0000, 0.0082, 0.0025, 0.0041],
}
C_PRIOR = {
    "Uganda":                   [0.1540, 0.1580, 0.0170, 0.0064, 0.0020, 0.0159],
    "South Sudan":              [0.0500, 0.0033, 0.1850, 0.0065, 0.0150, 0.0000],
    "Rwanda":                   [0.0079, 0.0640, 0.0000, 0.0026, 0.0000, 0.0922],
    "Central African Republic": [0.0084, 0.0000, 0.0800, 0.0900, 0.7000, 0.0000],
    "Kenya":                    [0.0130, 0.0100, 0.0040, 0.0033, 0.0010, 0.0067],
    "Republic of the Congo":    [0.0065, 0.0065, 0.0140, 0.1700, 0.1500, 0.0065],
    "Burundi":                  [0.0045, 0.0200, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":                 [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":                   [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":                   [0.0041, 0.0041, 0.0000, 0.0082, 0.0020, 0.0041],
}
SCALE = 1e-3

# P(>=1 detected onward generation | importation). Branching process with negative-binomial
# offspring, P = 1 - (k/(k+R))^k, k = 0.18 (Althaus 2015): 0.16 at R = 0.3 (Toth's locally
# acquired under immediate control), 0.28 at R = 0.95, 0.40 at R = 2.9 (Toth's traveller R).
# Assigned higher where a first case would be found later. Structural priors.
Q = {
    "Central African Republic": 0.36,   # 0.38 -> 0.36: repeat readiness assessment completed
    "South Sudan": 0.32,
    "Republic of the Congo": 0.29,      # 0.30 -> 0.29: repeat readiness assessment completed
    "Burundi": 0.27,                    # no repeat readiness assessment anywhere in the repo
    "Tanzania": 0.26,
    "Angola": 0.26,
    "Zambia": 0.25,
    "Rwanda": 0.17,
    "Kenya": 0.17,
    "Uganda": 0.14,                     # 1 seeding event in 15 importations (2026); 0 in 4 (2019)
}

# Fraction of accumulated importation probability old enough to have produced AND had detected
# an onward generation by +k. EVD serial interval ~15 days plus a detection lag.
G = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01


def branching_p(R, k=0.18):
    return 1.0 - (k / (k + R)) ** k


# --------------------------------------------------------------------------------------
# 4. Hazards and probabilities
# --------------------------------------------------------------------------------------

def weekly_province_cases():
    """Confirmed-case-equivalents feeding each neighbour's hazard, by week."""
    out = []
    for w in range(4):
        row = {p: EXPOSURE[w] * SHARES[w][i] for i, p in enumerate(PROVINCES)}
        row["Bas Uele"] *= BAS_UELE_MULT
        row["South Kivu"] = SOUTH_KIVU_CLUSTER[w]
        out.append(row)
    return out


WEEKLY = weekly_province_cases()
COLS = PROVINCES + ["South Kivu"]


def hazards(neigh):
    coef = C[neigh]
    return [sum(coef[i] * SCALE * WEEKLY[w][p] for i, p in enumerate(COLS)) for w in range(4)]


def probabilities():
    res = {}
    for n in NEIGHBOURS:
        lam = hazards(n)
        cum = 0.0
        imp, loc = [], []
        for k in range(4):
            cum += lam[k]
            p_imp = 1.0 - math.exp(-cum)
            imp.append(p_imp)
            loc.append(p_imp * Q[n] * G[k])
        res[n] = {"lambda": lam, "imported_case": imp, "local_transmission": loc}
    # ANY_NEIGHBOUR from the UNROUNDED per-neighbour values, under approximate independence.
    any_imp, any_loc = [], []
    for k in range(4):
        pi = 1.0
        pl = 1.0
        for n in NEIGHBOURS:
            pi *= (1.0 - res[n]["imported_case"][k])
            pl *= (1.0 - res[n]["local_transmission"][k])
        any_imp.append(1.0 - pi)
        any_loc.append(1.0 - pl)
    res["ANY_NEIGHBOUR"] = {"lambda": [float("nan")] * 4,
                            "imported_case": any_imp, "local_transmission": any_loc}
    return res


RES = probabilities()


def report(p):
    return round(max(p, FLOOR), 2)


# --------------------------------------------------------------------------------------
# 5. Falsification checks against the observed record
# --------------------------------------------------------------------------------------

def historical_expectation():
    """Expected detected importations to date under the chosen coefficients.

    Applies each neighbour's coefficients to the realized cumulative confirmed cases of the
    whole outbreak, split with the realized recent provincial shares as a stand-in for the
    outbreak-long split (Ituri has dominated throughout, 83.6% of cumulative cases at the
    anchor per INSP N deg 0100). Deliberately crude: it is a falsification screen, not a fit.
    """
    total = ANCHOR_CASES
    split = {"Ituri": 0.836, "North Kivu": 0.129, "Haut-Uele": 0.031,
             "Tshopo": 0.0027, "Bas Uele": 0.0004, "South Kivu": 0.0002}
    out = {}
    for n in NEIGHBOURS:
        coef = C[n]
        out[n] = sum(coef[i] * SCALE * split[p] * total for i, p in enumerate(COLS))
    return out


HIST = historical_expectation()


def uganda_post_closure():
    """Uganda's zero-importation window since its last confirmed case (2026-06-21)."""
    n_cases = SERIES[ANCHOR_DATE] - SERIES[dt.date(2026, 6, 21)]
    coef = C["Uganda"]
    split = {"Ituri": 0.78, "North Kivu": 0.17, "Haut-Uele": 0.045,
             "Tshopo": 0.004, "Bas Uele": 0.0006, "South Kivu": 0.0004}
    exp = sum(coef[i] * SCALE * split[p] * n_cases for i, p in enumerate(COLS))
    return n_cases, exp, math.exp(-exp), 3.0 / n_cases


# --------------------------------------------------------------------------------------
# 6. Write the CSV
# --------------------------------------------------------------------------------------

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"]


def write_csv(path):
    rows = []
    for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for event in ("imported_case", "local_transmission"):
            for k in range(4):
                hd = HORIZON_DATES[k]
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             (hd - ANCHOR_DATE).days, SOURCE_COUNTRIES, n, event,
                             f"+{k + 1}", hd.isoformat(),
                             f"{report(RES[n][event][k]):.2f}"])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    return rows


# --------------------------------------------------------------------------------------
# 7. Self-check - re-reads the file just written and asserts every stated condition
# --------------------------------------------------------------------------------------

def self_check(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rdr = csv.reader(fh)
        head = next(rdr)
        rows = list(rdr)
    ok = True

    def chk(cond, msg):
        nonlocal ok
        print(("  PASS  " if cond else "  FAIL  ") + msg)
        ok = ok and bool(cond)

    chk(head == HEADER, "header matches the specification")
    chk(len(rows) == 88, f"row count = {len(rows)} (10 neighbours x 2 events x 4 horizons + 8)")

    vals = {}
    for r in rows:
        fd, ad, dfa, sc, nc, ev, hz, hd, pr = r
        vals[(nc, ev, hz)] = float(pr)
        assert fd == "2026-08-25" and ad == "2026-08-22"
        assert sc == SOURCE_COUNTRIES
        assert (dt.date.fromisoformat(hd) - dt.date.fromisoformat(ad)).days == int(dfa)
        assert dt.date.fromisoformat(hd).weekday() == 6, "horizon date is a Sunday"
        assert len(pr.split(".")[1]) == 2, "probability written to exactly 2 dp"

    chk(all(0.0 <= v <= 1.0 for v in vals.values()), "all probabilities in [0, 1]")
    chk(all(0.0 < v < 1.0 for v in vals.values()), "no cell is exactly 0.00 or 1.00")

    names = NEIGHBOURS + ["ANY_NEIGHBOUR"]
    mono = all(vals[(n, e, f"+{k}")] <= vals[(n, e, f"+{k + 1}")]
               for n in names for e in ("imported_case", "local_transmission")
               for k in range(1, 4))
    chk(mono, "non-decreasing across +1 -> +4 for every neighbour x event")

    dom = all(vals[(n, "local_transmission", f"+{k}")] <= vals[(n, "imported_case", f"+{k}")]
              for n in names for k in range(1, 5))
    chk(dom, "local_transmission <= imported_case at every neighbour x horizon")

    for e in ("imported_case", "local_transmission"):
        for k in range(1, 5):
            ps = [vals[(n, e, f"+{k}")] for n in NEIGHBOURS]
            a = vals[("ANY_NEIGHBOUR", e, f"+{k}")]
            chk(max(ps) <= a + 1e-9 <= sum(ps) + 1e-9,
                f"max <= ANY <= sum for {e} {k}: {max(ps):.2f} <= {a:.2f} <= {sum(ps):.2f}")

    chk(all(vals.get((n, e, f"+{k}")) is not None for n in names
            for e in ("imported_case", "local_transmission") for k in range(1, 5)),
        "8 rows present for every neighbour and for the aggregate")
    chk("DRC" not in names, "DRC never appears as a neighbour_country")
    return ok


# --------------------------------------------------------------------------------------
# 8. Diagnostics
# --------------------------------------------------------------------------------------

def main():
    print("=" * 88)
    print("BDBV cross-border spillover model - forecast date 2026-08-25")
    print("=" * 88)
    print(f"source countries : {SOURCE_COUNTRIES}  (Uganda's outbreak declared over 2026-07-28)")
    print(f"anchor           : {ANCHOR_DATE}  {ANCHOR_CASES} confirmed cases / "
          f"{ANCHOR_DEATHS} confirmed deaths (INSP N.0100)")
    print(f"horizons         : " + ", ".join(f"+{i+1}={d} ({(d-ANCHOR_DATE).days}d)"
                                             for i, d in enumerate(HORIZON_DATES)))

    print("\n-- source pressure ---------------------------------------------------------")
    for d, v in WEEKS:
        print(f"   week ending {d}: {v:8.1f} confirmed")
    print(f"   week ending 2026-08-23 is 6/7 observed ({OBS_6D}); day 7 imputed at the "
          f"six-day mean ({RESIDUAL_DAY:.1f})")
    print(f"   weekly ratios      : "
          + ", ".join(f"{WEEKS[i][1]/WEEKS[i-1][1]:.3f}" for i in range(1, len(WEEKS))))
    print(f"   5-week log-linear fit ratio = {FIT_RATIO:.4f}; damped^{DAMPING} = {GROWTH:.4f}")
    print(f"   projection weeks +1..+4    : "
          + ", ".join(f"{v:.0f}" for v in PROJECTED))
    print(f"   exposure (incl. 2026-08-23 partial bucket) = "
          + ", ".join(f"{v:.0f}" for v in EXPOSURE)
          + f"  | four-week total {sum(EXPOSURE):.0f}")

    print("\n-- realized provincial split, reporting days 2026-08-16..22 ----------------")
    for d in sorted(REALIZED_SPLIT):
        v = REALIZED_SPLIT[d]
        print(f"   {d}: Ituri {v[0]:3d}  NK {v[1]:3d}  HU {v[2]:3d}  Tshopo {v[3]:2d}  "
              f"BasUele {v[4]:2d}  total {sum(v):3d}")
    print("   totals      : " + "  ".join(f"{p} {t} ({s:.1%})"
                                          for p, t, s in zip(PROVINCES, REALIZED_TOT,
                                                             REALIZED_SHARE)))
    print(f"   national new confirmations over the window = {REALIZED_N}")

    print("\n-- branching-process establishment reference (Althaus k=0.18) --------------")
    for R in (0.3, 0.95, 2.9):
        print(f"   P(>=1 onward generation | introduction) at R={R:4.2f} : {branching_p(R):.3f}")

    print("\n-- coefficient changes vs the 2026-08-18 run (x1e-3) -----------------------")
    for n in NEIGHBOURS:
        diffs = [(COLS[i], C_PRIOR[n][i], C[n][i])
                 for i in range(6) if abs(C[n][i] - C_PRIOR[n][i]) > 1e-9]
        if diffs:
            print(f"   {n:26s} " + "; ".join(
                f"{p} {a:.4f}->{b:.4f} ({(b/a-1)*100:+.0f}%)" if a else f"{p} {a:.4f}->{b:.4f}"
                for p, a, b in diffs))
        else:
            print(f"   {n:26s} unchanged")

    print("\n-- falsification: zero detected importations anywhere to date --------------")
    tot = sum(HIST[n] for n in NEIGHBOURS if n != "Uganda")
    for n in sorted(NEIGHBOURS, key=lambda x: -HIST[x]):
        print(f"   E[importations to anchor] {n:26s} {HIST[n]:.3f}")
    print(f"   nine non-Uganda neighbours: E = {tot:.3f}, "
          f"P(observe zero) = {math.exp(-tot):.3f}   (observed: zero)")
    n_cases, exp_u, p0_u, r3 = uganda_post_closure()
    print(f"   Uganda since 2026-06-21   : {n_cases} DRC confirmed cases, E = {exp_u:.3f}, "
          f"P(observe zero) = {p0_u:.3f}   (observed: zero)")
    print(f"   rule-of-three ceiling      : {r3:.2e} importations per DRC confirmed case")
    print(f"   early-corridor rate (15 importations / 1 040 cases) : "
          f"{15/1040:.2e} per case")
    jeff = 1.0 - (n_cases / (n_cases + sum(EXPOSURE))) ** 0.5
    flat = 1.0 - (n_cases / (n_cases + sum(EXPOSURE)))
    print(f"   empirical Poisson cross-check on the same record, P(>=1 importation into "
          f"Uganda over the next {sum(EXPOSURE):.0f} source cases):")
    print(f"     Jeffreys Gamma(0.5, N) {jeff:.3f}   flat Gamma(1, N) {flat:.3f}   "
          f"model +4 {RES['Uganda']['imported_case'][3]:.3f}")

    print("\n-- weekly hazards and probabilities ----------------------------------------")
    print(f"   {'neighbour':26s} {'lam1':>7s} {'lam4':>7s} | "
          + " ".join(f"imp+{k+1:<4d}" for k in range(4)) + " | "
          + " ".join(f"loc+{k+1:<4d}" for k in range(4)))
    for n in NEIGHBOURS:
        r = RES[n]
        print(f"   {n:26s} {r['lambda'][0]:7.4f} {r['lambda'][3]:7.4f} | "
              + " ".join(f"{p:6.4f}  " for p in r["imported_case"]) + "| "
              + " ".join(f"{p:6.4f}  " for p in r["local_transmission"]))
    r = RES["ANY_NEIGHBOUR"]
    print(f"   {'ANY_NEIGHBOUR':26s} {'':7s} {'':7s} | "
          + " ".join(f"{p:6.4f}  " for p in r["imported_case"]) + "| "
          + " ".join(f"{p:6.4f}  " for p in r["local_transmission"]))

    print("\n-- reported (2 dp, floored at 0.01) ----------------------------------------")
    print(f"   {'neighbour':26s} " + " ".join(f"imp+{k+1}" for k in range(4)) + "   "
          + " ".join(f"loc+{k+1}" for k in range(4)))
    for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        r = RES[n]
        print(f"   {n:26s} " + " ".join(f"{report(p):.2f} " for p in r["imported_case"])
              + "  " + " ".join(f"{report(p):.2f} " for p in r["local_transmission"]))

    rows = write_csv(OUT_CSV)
    print(f"\nwrote {len(rows)} rows to {OUT_CSV}")

    print("\n-- self-check --------------------------------------------------------------")
    ok = self_check(OUT_CSV)
    print("\nSELF-CHECK: " + ("ALL CHECKS PASSED" if ok else "FAILURES PRESENT"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
