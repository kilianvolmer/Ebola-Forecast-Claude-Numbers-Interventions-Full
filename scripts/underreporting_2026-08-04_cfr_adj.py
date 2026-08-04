"""Delay-adjusted (right-censoring-corrected) confirmed CFR for the DRC BDBV outbreak.

Data source (in-repo, authoritative): data/processed/DRC_numerical_data_daily.csv
  = INSP daily situation reports (provenance in DRC_numerical_data_daily_metadata.json).

Method: Nishiura et al. (2009) / Russell et al. (2020) right-censoring correction
    CFR_adj(T) = D(T) / sum_i c_i * F(T - t_i)
with c_i the incident confirmed cases on day t_i and F the CDF of the delay from
case notification to death notification.

Delay model: in this outbreak a large share of confirmed deaths are COMMUNITY deaths
confirmed by post-mortem swab, i.e. the case and the death are notified on the same
day (zero delay).  So F is a mixture:
    F(t) = w0 * 1{t>=0} + (1-w0) * Gamma_CDF(t; mean mu, sd sd)
with w0 = share of confirmed deaths that are non-CTE (community/other-facility) deaths.
"""
import csv
import datetime as dt
import numpy as np
from scipy import stats

CSV = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full/data/processed/DRC_numerical_data_daily.csv"

rows = []
with open(CSV) as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        c = r["national_cumulative_confirmed_cases"]
        k = r["national_cumulative_confirmed_deaths"]
        if c:
            rows.append((d, int(c), int(k) if k else None))
rows.sort()
t0, T = rows[0][0], rows[-1][0]
print(f"series {t0} .. {T}  ({len(rows)} sitrep days)")
print(f"anchor cumulative: cases={rows[-1][1]}  deaths={rows[-1][2]}  "
      f"crude CFR={rows[-1][2]/rows[-1][1]:.4f}")

# --- daily grid: linearly interpolate cumulative cases over sitrep gaps, then difference
days = [(d - t0).days for d, _, _ in rows]
cum = [c for _, c, _ in rows]
grid = np.arange(0, days[-1] + 1)
cum_i = np.interp(grid, days, cum)
inc = np.diff(np.concatenate([[0.0], cum_i]))          # incident confirmed cases per day
assert abs(inc.sum() - cum[-1]) < 1e-6
Dobs = rows[-1][2]
Tidx = grid[-1]


def cfr_adj(w0, mu, sd):
    """delay-adjusted CFR at the anchor."""
    shape = (mu / sd) ** 2
    scale = sd ** 2 / mu
    lag = Tidx - grid                                   # days elapsed since each cohort
    F = w0 + (1.0 - w0) * stats.gamma.cdf(lag, a=shape, scale=scale)
    return Dobs / float((inc * F).sum())


crude = Dobs / cum[-1]
print(f"\ncrude CFR                                  = {crude:.4f}")
base = cfr_adj(0.59, 6.0, 4.0)
print(f"delay-adjusted, w0=0.59  mu=6 sd=4          = {base:.4f}   <-- central")
print("\nsensitivity")
for w0 in (0.45, 0.51, 0.59, 0.63, 0.75):
    for mu, sd in ((4.0, 3.0), (6.0, 4.0), (9.0, 6.0)):
        print(f"  w0={w0:.2f} mu={mu:.0f} sd={sd:.0f} -> {cfr_adj(w0, mu, sd):.4f}")

# effective denominator inflation
shape = (6.0 / 4.0) ** 2
scale = 4.0 ** 2 / 6.0
F = 0.59 + 0.41 * stats.gamma.cdf(Tidx - grid, a=shape, scale=scale)
print(f"\neffective denominator = {(inc*F).sum():.1f} of {cum[-1]} reported cases "
      f"({(inc*F).sum()/cum[-1]*100:.1f}%)")
