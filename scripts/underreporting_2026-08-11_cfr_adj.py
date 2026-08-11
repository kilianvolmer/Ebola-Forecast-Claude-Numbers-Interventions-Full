#!/usr/bin/env python3
"""
Delay-adjusted (deconvolved) confirmed case fatality ratio for the DRC arm of the
2026 Bundibugyo virus disease outbreak, at anchor_date = 2026-08-07.

Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. "Early epidemiological
assessment of the virulence of emerging infectious diseases: a case study of an influenza
pandemic." PLoS ONE 2009;4(8):e6852 (PMID 19718434); as implemented for outbreak severity in
Russell TW et al. Euro Surveill 2020 and the epiverse-trace `cfr` package (cfr_static()).

    CFR_adj(T) = D(T) / sum_i c_i * F(T - t_i)

with c_i the daily incident *confirmed* cases and F the CDF of the delay from case
notification to death notification.  Because a majority of confirmed deaths in this outbreak
are community deaths confirmed by post-mortem swab (case and death notified on the same day),
F is a mixture: point mass w0 at delay 0 plus (1 - w0) on a Gamma with mean mu and sd 4 d.

ALL outbreak figures are in-repo:
  * data/processed/DRC_numerical_data_daily.csv           (INSP SitRep series)
  * data/processed/DRC_numerical_data_daily_metadata.json (provenance / INSP sitrep numbers)
  * data/spread-summaries/spread_summary.json             (INSP SitRep n 083/084/085,
                                                           Africa CDC briefs 80/81/82)
No figure in this script comes from the web.
"""

import csv
import datetime as dt
import json
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

ANCHOR = dt.date(2026, 8, 7)

# ---------------------------------------------------------------------------------------
# 1. Assemble the cumulative confirmed case / death series
# ---------------------------------------------------------------------------------------
# In-repo corrections applied to the raw daily CSV (all documented in the reasoning file):
#   * the row dated 2026-08-06 carries (cases=5, deaths=53, recovered=3, suspected=4): these are
#     not cumulative values, it is a failed grid parse of the INSP fallback (see
#     DRC_numerical_data_daily_metadata.json -> insp_gap_fallbacks). DROPPED.
#   * the last row is dated 2026-08-08 but carries 4209/1916, which spread_summary.json attributes
#     to INSP SitRep n 085 *for the reporting day of 7 August 2026* (Africa CDC executive brief
#     No. 82 for reporting date 7 August 2026 gives the identical 4209/1916/828). RE-DATED to
#     2026-08-07, which is the as-of date of the counts.
#   * reporting days 2026-08-05 and 2026-08-06 are missing from the CSV; their values are taken
#     from spread_summary.json (INSP SitRep n 083: 4053/1850 for 5 August; Africa CDC brief No. 80
#     gives 4053/1851 -- INSP, the national authority, is preferred; INSP SitRep n 084: 4120/1887
#     for 6 August, identical in Africa CDC brief No. 81).
DROP_DATES = {dt.date(2026, 8, 6)}
REDATE = {dt.date(2026, 8, 8): dt.date(2026, 8, 7)}
EXTRA = {  # reporting_day: (cum_cases, cum_deaths)  -- source: spread_summary.json
    dt.date(2026, 8, 5): (4053, 1850),
    dt.date(2026, 8, 6): (4120, 1887),
}


def load_series():
    rows = {}
    with open(CSV) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d in DROP_DATES:
                continue
            d = REDATE.get(d, d)
            c = r["national_cumulative_confirmed_cases"]
            k = r["national_cumulative_confirmed_deaths"]
            if not c or not k:
                continue
            rows[d] = (int(c), int(k))
    rows.update(EXTRA)
    return sorted(rows.items())


def daily_grid(series, anchor):
    """Linear interpolation of the cumulative counts onto a daily grid, then differencing."""
    days = [(d - series[0][0]).days for d, _ in series]
    cases = [v[0] for _, v in series]
    deaths = [v[1] for _, v in series]
    T = (anchor - series[0][0]).days
    grid_c, grid_d = [], []
    for t in range(T + 1):
        for j in range(1, len(days)):
            if days[j] >= t:
                t0, t1 = days[j - 1], days[j]
                w = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                grid_c.append(cases[j - 1] + w * (cases[j] - cases[j - 1]))
                grid_d.append(deaths[j - 1] + w * (deaths[j] - deaths[j - 1]))
                break
        else:
            grid_c.append(cases[-1])
            grid_d.append(deaths[-1])
    inc = [grid_c[0]] + [max(0.0, grid_c[i] - grid_c[i - 1]) for i in range(1, len(grid_c))]
    return inc, grid_c, grid_d


# ---------------------------------------------------------------------------------------
# 2. Delay distribution and delay-adjusted CFR
# ---------------------------------------------------------------------------------------
def gamma_cdf(x, shape, scale):
    """Regularised lower incomplete gamma P(shape, x/scale) by series / continued fraction."""
    if x <= 0:
        return 0.0
    a, xx = shape, x / scale
    if xx < a + 1.0:
        term = 1.0 / a
        total = term
        n = a
        for _ in range(1000):
            n += 1.0
            term *= xx / n
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        return total * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
    # continued fraction for Q(a,x)
    tiny = 1e-300
    b = xx + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q = math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
    return 1.0 - q


def F(u, w0, mu, sd=4.0):
    """CDF of the case-report -> death-report delay: mass w0 at 0, rest Gamma(mu, sd)."""
    if u < 0:
        return 0.0
    shape = (mu / sd) ** 2
    scale = sd ** 2 / mu
    return w0 + (1.0 - w0) * gamma_cdf(u, shape, scale)


def cfr_adjusted(inc, deaths_T, w0, mu):
    T = len(inc) - 1
    denom = sum(inc[i] * F(T - i, w0, mu) for i in range(T + 1))
    return deaths_T / denom, denom


def main():
    series = load_series()
    inc, cum_c, cum_d = daily_grid(series, ANCHOR)
    C, D = cum_c[-1], cum_d[-1]
    print(f"series {series[0][0]} .. {series[-1][0]}  ({len(series)} sitrep rows)")
    print(f"anchor {ANCHOR}: cumulative confirmed cases {C:.0f}, confirmed deaths {D:.0f}")
    print(f"crude confirmed CFR = {D / C:.4f}")
    print()
    print("delay-adjusted CFR (w0 = same-day/post-mortem-swab mass, mu = mean delay of the rest)")
    base = None
    for w0 in (0.45, 0.55, 0.60, 0.65, 0.75):
        row = []
        for mu in (4.0, 6.0, 9.0):
            v, den = cfr_adjusted(inc, D, w0, mu)
            row.append(f"mu={mu:>3.0f}d: {v:.4f} (den {den:6.0f}, {100 * den / C:4.1f}% of C)")
            if abs(w0 - 0.60) < 1e-9 and abs(mu - 6.0) < 1e-9:
                base = v
        print(f"  w0={w0:.2f}  " + " | ".join(row))
    print()
    print(f"CENTRAL (w0=0.60, mu=6d): CFR_adj = {base:.4f}")
    # weekly crude CFR trajectory, for the ascertainment-drift narrative
    print()
    print("crude confirmed CFR trajectory (in-repo INSP series):")
    for d, (c, k) in series:
        if d.weekday() == 6 or d == series[-1][0]:
            print(f"  {d}  {c:5d} cases  {k:5d} deaths  CFR {k / c:.3f}")
    return base


if __name__ == "__main__":
    main()
