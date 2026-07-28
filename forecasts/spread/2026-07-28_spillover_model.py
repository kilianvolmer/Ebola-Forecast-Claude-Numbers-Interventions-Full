#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model, forecast date 2026-07-28.

Structure (mobility-weighted Poisson importation hazard + branching-process
establishment), see reasoning/2026-07-28_spread-forecast-full.md for sources.

  1. Project DRC weekly new laboratory-confirmed cases N_w for the four
     forecast weeks by log-linear fit to complete Sunday-ending weeks
     (data/processed/DRC_numerical_data_daily.csv).
  2. For each neighbour i, an "exposure basin" share s_i(w) of national
     incidence (which affected health zones physically feed that border) and a
     per-basin-case effective export-and-detect rate kappa_i.
        Lambda_i(w) = kappa_i * s_i(w) * N_w
     P(imported_case by +k) = 1 - exp(-sum_{w<=k} Lambda_i(w))
  3. P(local_transmission by +k) = P(imported by +k) * q_i * g_k
     q_i = P(>=1 onward generation | importation), branching process with
     negative-binomial offspring (Lloyd-Smith 2005; Althaus 2015 k=0.18),
     anchored on Uganda's realised 15 imported -> 5 local cases.
     g_k = fraction of the importation-probability mass that has had time to
     produce AND have detected an onward generation by week +k
     (EVD serial interval ~15 d + detection lag).

Calibration anchor (in-repo): Uganda recorded 15 imported confirmed cases
(data/processed/uganda/numerical_data_uganda_numerical_values.csv, as-of
2026-07-21) while DRC accumulated ~1040 confirmed cases between the first
Ugandan case (2026-05-15) and the last (2026-06-21)
=> kappa_UG(early, unmitigated corridor) = 15/1040 = 1.44e-2 per source case.
All neighbour kappas are expressed as a fraction of that anchor and are
additionally constrained by the fact that ZERO importations have been detected
in any of the nine neighbours over the 3200 confirmed cases to 2026-07-25.
"""
import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.join(REPO, ""))  # forecasts/spread -> repo root
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

FORECAST_DATE = dt.date(2026, 7, 28)
ANCHOR_DATE = dt.date(2026, 7, 25)          # latest DRC numerical data point
SOURCE_COUNTRIES = "DRC;Uganda"
HORIZON_DATES = [dt.date(2026, 8, 2), dt.date(2026, 8, 9),
                 dt.date(2026, 8, 16), dt.date(2026, 8, 23)]

# ---------------------------------------------------------------- 1. incidence
def weekly_new_confirmed():
    path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = list(csv.DictReader(open(path)))
    pts = [(dt.date.fromisoformat(r["date"]),
            int(r["national_cumulative_confirmed_cases"])) for r in rows]
    wk = {}
    for d, c in pts:
        we = d + dt.timedelta(days=(6 - d.weekday()) % 7)
        wk[we] = (d, c)
    out, prev = [], None
    for we in sorted(wk):
        d, c = wk[we]
        if prev is not None:
            out.append((we, d, c - prev))
        prev = c
    return out


WEEKLY = weekly_new_confirmed()
# complete weeks only, drop the 2026-07-26 week (6 days, inflated by the
# 22 July INSP harmonisation of the Ituri/North Kivu provincial databases)
FIT = [(we, n) for we, d, n in WEEKLY
       if dt.date(2026, 6, 14) <= we <= dt.date(2026, 7, 19)]
xs = list(range(len(FIT)))
ys = [math.log(n) for _, n in FIT]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
GROWTH = math.exp(b)                       # weekly multiplicative growth

# Level anchor: observed run-rate over the six days 2026-07-20..25, EXCLUDING
# 22 July, on which INSP integrated the harmonised Ituri/North Kivu provincial
# databases (+369 confirmed in one day, explicitly footnoted by INSP as not
# reflecting 24-hour notifications only).
CUM = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
       for r in csv.DictReader(
           open(os.path.join(REPO, "data", "processed",
                             "DRC_numerical_data_daily.csv")))}
daily = [CUM[dt.date(2026, 7, d)] - CUM[dt.date(2026, 7, d - 1)]
         for d in (20, 21, 23, 24, 25)]    # 22 July harmonisation excluded
RUN_RATE = 7.0 * sum(daily) / len(daily)   # cases per week at the anchor
# project weeks +1..+4 with damped growth: the response is scaling (16 labs,
# 48 affected HZs) so pure exponential is an upper bound; damping 0.6.
DAMP = 0.6
N_WEEK = [RUN_RATE * (GROWTH ** DAMP) ** (k + 1) for k in range(4)]

# ------------------------------------------------- 2. basins and export rates
KAPPA_UG_EARLY = 15.0 / 1040.0             # 1.44e-2 detected importations/case

# neighbour: (basin share of national weekly incidence at +1, share at +4,
#             kappa as a fraction of KAPPA_UG_EARLY, q_i)
# Basin share and kappa fraction are structural priors, each justified from
# in-repo evidence in the reasoning file.
NEIGHBOURS = {
    #                        s(+1)   s(+4)  kappa_frac   q_i
    "South Sudan":          (0.040, 0.060,   0.1240,    0.35),
    "Rwanda":               (0.085, 0.080,   0.0258,    0.20),
    "Kenya":                (1.000, 1.000,   0.00123,   0.20),
    "Burundi":              (0.085, 0.080,   0.0108,    0.28),
    "Central African Republic": (0.030, 0.045, 0.0165,  0.38),
    "Tanzania":             (1.000, 1.000,   0.00050,   0.25),
    "Republic of the Congo": (1.000, 1.000,  0.00041,   0.32),
    "Zambia":               (1.000, 1.000,   0.00031,   0.25),
    "Angola":               (1.000, 1.000,   0.00024,   0.28),
}
ORDER = ["Republic of the Congo", "Central African Republic", "South Sudan",
         "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

# lag weights: fraction of accumulated importation probability that could have
# produced a *detected* onward generation by the end of week +k
G = [0.15, 0.40, 0.65, 0.85]
FLOOR = 0.01                              # rare-event reporting floor at 2 dp


def cumulative(name):
    s1, s4, kf, q = NEIGHBOURS[name]
    kappa = kf * KAPPA_UG_EARLY
    lam, imp, loc = 0.0, [], []
    for k in range(4):
        s = s1 + (s4 - s1) * (k / 3.0)
        lam += kappa * s * N_WEEK[k]
        p_imp = 1.0 - math.exp(-lam)
        imp.append(p_imp)
        loc.append(p_imp * q * G[k])
    return imp, loc


def r2(x):
    return max(FLOOR, round(x + 1e-12, 2))


def main():
    raw = {n: cumulative(n) for n in ORDER}
    rounded = {n: ([r2(v) for v in raw[n][0]], [r2(v) for v in raw[n][1]])
               for n in ORDER}
    # enforce local <= imported and monotonicity after rounding
    for n in ORDER:
        imp, loc = rounded[n]
        for k in range(4):
            loc[k] = min(loc[k], imp[k])
            if k:
                imp[k] = max(imp[k], imp[k - 1])
                loc[k] = max(loc[k], loc[k - 1])

    # ANY_NEIGHBOUR = 1 - prod(1 - p_i) under approximate independence, computed
    # from the UNROUNDED model probabilities: many per-neighbour local-
    # transmission cells sit on the 0.01 two-dp reporting floor, so aggregating
    # the rounded values would badly overstate the aggregate at short horizons.
    # The reported aggregate still satisfies max_i p_i <= ANY <= sum_i p_i
    # against the reported per-neighbour values (asserted below).
    anyrow = {"imported_case": [], "local_transmission": []}
    for ev, idx in (("imported_case", 0), ("local_transmission", 1)):
        for k in range(4):
            prod = 1.0
            for n in ORDER:
                prod *= (1.0 - raw[n][idx][k])
            anyrow[ev].append(r2(1.0 - prod))
        for k in range(1, 4):               # enforce non-decreasing
            anyrow[ev][k] = max(anyrow[ev][k], anyrow[ev][k - 1])

    out = os.path.join(REPO, "forecasts", "spread",
                       f"{FORECAST_DATE.isoformat()}_full.csv")
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                    "source_countries", "neighbour_country", "event",
                    "horizon", "horizon_date", "probability"])
        for n in ORDER + ["ANY_NEIGHBOUR"]:
            for ev, idx in (("imported_case", 0), ("local_transmission", 1)):
                for k in range(4):
                    p = anyrow[ev][k] if n == "ANY_NEIGHBOUR" else rounded[n][idx][k]
                    hd = HORIZON_DATES[k]
                    w.writerow([FORECAST_DATE, ANCHOR_DATE,
                                (hd - ANCHOR_DATE).days, SOURCE_COUNTRIES, n,
                                ev, f"+{k+1}", hd, f"{p:.2f}"])

    # ---- diagnostics -------------------------------------------------------
    print("weekly new confirmed (complete weeks used for fit):")
    for we, n in FIT:
        print(f"  {we}  {n}")
    print(f"fitted weekly growth = {GROWTH:.4f} (damped {GROWTH**DAMP:.4f})")
    print(f"anchor run-rate (20-25 Jul excl. 22 Jul harmonisation) = "
          f"{RUN_RATE:.0f} confirmed cases/week")
    print("projected N_week +1..+4:", [round(v) for v in N_WEEK],
          " total =", round(sum(N_WEEK)))
    print(f"kappa_UG(early) = {KAPPA_UG_EARLY:.5f} per source confirmed case")
    print("implied kappa_i (per basin case) and historical expected "
          "importations to 2026-07-25:")
    hist_nat = 3200.0
    for n in ORDER:
        s1, s4, kf, q = NEIGHBOURS[n]
        kap = kf * KAPPA_UG_EARLY
        print(f"   {n:28s} kappa={kap:.2e}  "
              f"E[hist imports]={kap*s1*hist_nat:.3f}")
    print()
    print(f"{'neighbour':28s} {'imported +1..+4 (unrounded)':44s} "
          f"{'local +1..+4 (unrounded)'}")
    for n in ORDER:
        i, l = raw[n]
        print(f"{n:28s} {' '.join(f'{v:.4f}' for v in i):44s} "
              f"{' '.join(f'{v:.4f}' for v in l)}")
    print("\nANY imported :", anyrow["imported_case"])
    print("ANY local    :", anyrow["local_transmission"])
    for ev, idx in (("imported_case", 0), ("local_transmission", 1)):
        for k in range(4):
            ps = [rounded[n][idx][k] for n in ORDER]
            assert max(ps) - 1e-9 <= anyrow[ev][k] <= sum(ps) + 1e-9, (ev, k)
    print("\nwrote", out)


if __name__ == "__main__":
    main()
