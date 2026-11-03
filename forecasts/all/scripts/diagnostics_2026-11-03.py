#!/usr/bin/env python3.13
"""Diagnostics for the 2026-11-03 combined BDBV forecast (DRC).

Reads the in-repo DRC national series and prints every quantity used in the
reasoning file. Writes nothing.
"""
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"

FORECAST_DATE = dt.date(2026, 11, 3)

rows = list(csv.DictReader(open(SERIES)))
dates, C, D, R, ISO = [], {}, {}, {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    dates.append(d)
    for col, tgt in (("national_cumulative_confirmed_cases", C),
                     ("national_cumulative_confirmed_deaths", D),
                     ("national_cumulative_recovered_cases", R),
                     ("national_suspected_cases_in_isolation", ISO)):
        v = r[col].strip()
        if v:
            tgt[d] = int(v)
dates.sort()
print("series span", dates[0], "->", dates[-1], " n rows", len(dates))

cutoff = FORECAST_DATE
cand = [d for d in dates if d <= cutoff and (d in C or d in D)]
anchor_date = max(cand)
print("anchor_date", anchor_date, "cases", C.get(anchor_date), "deaths", D.get(anchor_date),
      "recovered", R.get(anchor_date))

# missing days in the two metrics over the last 8 weeks
start = anchor_date - dt.timedelta(days=70)
missing_c = [d for d in dates if d >= start and d not in C]
missing_d = [d for d in dates if d >= start and d not in D]
print("missing case days since", start, missing_c)
print("missing death days since", start, missing_d)

def interp(series):
    """linear interpolation over missing days between first and last reported."""
    ks = sorted(series)
    out = {}
    for i in range(len(ks) - 1):
        a, b = ks[i], ks[i + 1]
        out[a] = series[a]
        gap = (b - a).days
        if gap > 1:
            for j in range(1, gap):
                out[a + dt.timedelta(days=j)] = series[a] + (series[b] - series[a]) * j / gap
    out[ks[-1]] = series[ks[-1]]
    return out

Ci, Di = interp(C), interp(D)

def block(series, end, days):
    s = end - dt.timedelta(days=days)
    if end not in series or s not in series:
        return None
    return series[end] - series[s]

print()
print("=== weekly totals, ANCHOR-ALIGNED calendar (weeks ending Saturday =", anchor_date.strftime("%A"), ")")
print(f"{'week ending':12s} {'cases':>7s} {'/day':>7s} {'deaths':>7s} {'/day':>7s} {'D/C':>7s}")
anc_weeks = []
for k in range(11, -1, -1):
    end = anchor_date - dt.timedelta(days=7 * k)
    c = block(Ci, end, 7); d = block(Di, end, 7)
    if c is None or d is None:
        continue
    anc_weeks.append((end, c, d))
    print(f"{end.isoformat():12s} {c:7.1f} {c/7:7.1f} {d:7.1f} {d/7:7.1f} {d/c:7.3f}")

print()
print("=== weekly totals, SUNDAY calendar")
last_sun = anchor_date - dt.timedelta(days=(anchor_date.weekday() + 1) % 7)
print("latest Sunday <= anchor:", last_sun)
sun_weeks = []
for k in range(11, -1, -1):
    end = last_sun - dt.timedelta(days=7 * k)
    c = block(Ci, end, 7); d = block(Di, end, 7)
    if c is None or d is None:
        continue
    sun_weeks.append((end, c, d))
    print(f"{end.isoformat():12s} {c:7.1f} {c/7:7.1f} {d:7.1f} {d/7:7.1f} {d/c:7.3f}")

def growth(vals, label):
    # vals: list of (end, c, d) most recent last
    out = {}
    for name, n in (("7-on-7", 1), ("14-on-14", 2), ("28-on-28", 4)):
        if len(vals) < 2 * n:
            continue
        rec_c = sum(v[1] for v in vals[-n:]); prev_c = sum(v[1] for v in vals[-2*n:-n])
        rec_d = sum(v[2] for v in vals[-n:]); prev_d = sum(v[2] for v in vals[-2*n:-n])
        rc = math.log(rec_c / prev_c) / n
        rd = math.log(rec_d / prev_d) / n
        out[name] = (rec_c, prev_c, rc, rec_d, prev_d, rd)
        print(f"{label} {name:9s} cases {prev_c:7.1f} -> {rec_c:7.1f}  r={rc:+.5f}/wk    "
              f"deaths {prev_d:7.1f} -> {rec_d:7.1f}  r={rd:+.5f}/wk")
    return out

print()
print("=== growth reads")
g_anc = growth(anc_weeks, "anchor-aligned")
print()
g_sun = growth(sun_weeks, "sunday       ")

def loglin(vals, n, idx):
    y = [math.log(v[idx]) for v in vals[-n:]]
    x = list(range(n))
    xb = sum(x) / n; yb = sum(y) / n
    sl = sum((xi - xb) * (yi - yb) for xi, yi in zip(x, y)) / sum((xi - xb) ** 2 for xi in x)
    ic = yb - sl * xb
    fit_end = math.exp(ic + sl * (n - 1))
    resid = [yi - (ic + sl * xi) for xi, yi in zip(x, y)]
    sd = math.sqrt(sum(r * r for r in resid) / max(1, n - 2)) if n > 2 else 0.0
    return sl, fit_end, sd

print()
print("=== log-linear fits (anchor-aligned calendar)")
for n in (4, 5, 8):
    sc, fc, sdc = loglin(anc_weeks, n, 1)
    sd_, fd, sdd = loglin(anc_weeks, n, 2)
    print(f"{n}-week  cases level {fc:7.1f} slope {sc:+.5f}/wk (resid sd {sdc:.3f})   "
          f"deaths level {fd:7.1f} slope {sd_:+.5f}/wk (resid sd {sdd:.3f})")
print(f"4-week mean  cases {sum(v[1] for v in anc_weeks[-4:])/4:7.2f}   "
      f"deaths {sum(v[2] for v in anc_weeks[-4:])/4:7.2f}")

print()
print("=== log-linear fits (Sunday calendar)")
for n in (4, 5, 8):
    sc, fc, sdc = loglin(sun_weeks, n, 1)
    sd_, fd, sdd = loglin(sun_weeks, n, 2)
    print(f"{n}-week  cases level {fc:7.1f} slope {sc:+.5f}/wk (resid sd {sdc:.3f})   "
          f"deaths level {fd:7.1f} slope {sd_:+.5f}/wk (resid sd {sdd:.3f})")
print(f"4-week mean  cases {sum(v[1] for v in sun_weeks[-4:])/4:7.2f}   "
      f"deaths {sum(v[2] for v in sun_weeks[-4:])/4:7.2f}")

print()
print("=== daily new counts, last 28 days (raw; interpolated where the series has a gap)")
for i in range(27, -1, -1):
    d = anchor_date - dt.timedelta(days=i)
    p = d - dt.timedelta(days=1)
    nc = Ci.get(d, float('nan')) - Ci.get(p, float('nan'))
    nd = Di.get(d, float('nan')) - Di.get(p, float('nan'))
    flag = ""
    if d not in C: flag += " [cases interpolated]"
    if d not in D: flag += " [deaths interpolated]"
    print(f"{d} {d.strftime('%a')}  new cases {nc:6.1f}   new deaths {nd:6.1f}"
          f"   iso {ISO.get(d,'')}{flag}")

print()
print("=== CFR reads")
print("cumulative CFR", D[anchor_date] / C[anchor_date])
c28 = block(Ci, anchor_date, 28); d28 = block(Di, anchor_date, 28)
print(f"28-day deaths/cases  {d28:.0f}/{c28:.0f} = {d28/c28:.4f}")
c28l = Ci[anchor_date - dt.timedelta(days=7)] - Ci[anchor_date - dt.timedelta(days=35)]
print(f"28-day deaths / 28-day cases lagged 7d  {d28:.0f}/{c28l:.0f} = {d28/c28l:.4f}")
c14 = block(Ci, anchor_date, 14); d14 = block(Di, anchor_date, 14)
print(f"14-day deaths/cases  {d14:.0f}/{c14:.0f} = {d14/c14:.4f}")

print()
print("=== scoring the 2026-10-27 run (+1 = 2026-11-01, 8-day block 2026-10-25..2026-11-01)")
a = dt.date(2026, 10, 24)
obs_end = dt.date(2026, 10, 31)
oc = C[obs_end] - C[a]; od = D[obs_end] - D[a]
print(f"observed 7 of 8 days: cases {oc}, deaths {od}")
print(f"8-day equivalent: cases {oc*8/7:.1f}, deaths {od*8/7:.1f}")

print()
print("=== recoveries / isolation")
for i in range(14, -1, -1):
    d = anchor_date - dt.timedelta(days=i)
    print(d, "recovered", R.get(d), "iso", ISO.get(d))
