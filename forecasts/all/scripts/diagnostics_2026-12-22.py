#!/usr/bin/env python3
"""
Evidence extraction for the combined 2026-12-22 forecast run (DR Congo, 2026 Bundibugyo
virus disease outbreak).  WRITES NOTHING.  Every in-repo number quoted in
forecasts/all/reasoning/2026-12-22_all-forecast-full.md is printed here.

NOTE ON THE FEED.  data/processed/DRC_numerical_data_daily.csv carries a row for 2026-12-19
whose national_cumulative_confirmed_cases and ..._deaths cells are EMPTY (only recovered
3 849 and under-investigation 909 are present).  The spec therefore puts
anchor_date = 2026-12-18 (13 566 / 6 800).  But the same repository's
data/spread-summaries/spread_summary.json records INSP situation report N 219 for the
reporting day of 19 December 2026: "71 new confirmed cases ... and 43 confirmed deaths
(28 community deaths confirmed by post-mortem swab and 15 deaths in treatment centres),
bringing the cumulative national total to 13 637 confirmed cases and 6 843 confirmed deaths".
13 566 + 71 = 13 637 and 6 800 + 43 = 6 843, so the sitrep is internally consistent with the
processed series.  This script therefore builds an EXTENDED series with 2026-12-19 filled in
from that in-repo file, uses it for all level / growth / ratio reads (OBS_END = 2026-12-19),
and keeps ANCHOR = 2026-12-18 for the CSV frame.

Run: /usr/local/bin/python3.13 forecasts/all/scripts/diagnostics_2026-12-22.py
"""
from __future__ import annotations
import csv, math, bisect, glob, os, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
FORECAST_DATE = dt.date(2026, 12, 22)
HORIZONS = [dt.date(2026, 12, 27), dt.date(2027, 1, 3),
            dt.date(2027, 1, 10), dt.date(2027, 1, 17)]

rows = list(csv.DictReader(open(SERIES)))


def _i(v):
    v = (v or "").strip()
    return int(v) if v else None


C = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_cases"]) for r in rows}
D = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_confirmed_deaths"]) for r in rows}
R = {dt.date.fromisoformat(r["date"]): _i(r["national_cumulative_recovered_cases"]) for r in rows}
S = {dt.date.fromisoformat(r["date"]): _i(r["national_suspected_cases_in_isolation"]) for r in rows}

ANCHOR = max(d for d in C if (C[d] is not None or D[d] is not None) and d <= FORECAST_DATE)
assert ANCHOR == dt.date(2026, 12, 18)

# ---- the in-repo sitrep fill for 2026-12-19 (spread_summary.json, INSP N 219) -------------
OBS_END = dt.date(2026, 12, 19)
SITREP_19 = (13637, 6843)
assert C[OBS_END] is None and D[OBS_END] is None          # blank in the processed CSV
assert SITREP_19 == (C[ANCHOR] + 71, D[ANCHOR] + 43)
Cx, Dx = dict(C), dict(D)
Cx[OBS_END], Dx[OBS_END] = SITREP_19


def interp(series):
    ks = sorted(k for k in series if series[k] is not None)

    def f(d):
        if d in series and series[d] is not None:
            return float(series[d])
        i = bisect.bisect_left(ks, d)
        if i == 0:
            return float(series[ks[0]])
        if i >= len(ks):
            return float(series[ks[-1]])
        a, b = ks[i - 1], ks[i]
        return series[a] + (d - a).days / (b - a).days * (series[b] - series[a])
    return f


Ci, Di, Ri = interp(Cx), interp(Dx), interp(R)
Ci_raw, Di_raw = interp(C), interp(D)


def wk(f, end, n=7):
    return f(end) - f(end - dt.timedelta(n))


print("=" * 78)
print("1.  FRAME")
print("=" * 78)
print(f"forecast_date        {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"anchor_date          {ANCHOR} ({ANCHOR.strftime('%A')})")
print(f"anchor               {int(Ci(ANCHOR))} confirmed cases / {int(Di(ANCHOR))} confirmed deaths"
      f" / {int(Ri(ANCHOR))} recovered / {S[ANCHOR]} suspected in isolation")
print(f"OBS_END (in-repo sitrep fill) {OBS_END} ({OBS_END.strftime('%A')}) "
      f"{int(Ci(OBS_END))} / {int(Di(OBS_END))} / {int(Ri(OBS_END))} recovered / "
      f"{S[OBS_END]} in isolation")
print(f"  2026-12-19 increment taken from spread_summary.json (INSP N 219): "
      f"+{int(Ci(OBS_END)-Ci(ANCHOR))} cases, +{int(Di(OBS_END)-Di(ANCHOR))} deaths")
print(f"outcome-unknown pool at ANCHOR {int(Ci(ANCHOR)-Di(ANCHOR)-Ri(ANCHOR))}; "
      f"at OBS_END {int(Ci(OBS_END)-Di(OBS_END)-Ri(OBS_END))}")
dfa = [(h - ANCHOR).days for h in HORIZONS]
print(f"horizons             {[h.isoformat() for h in HORIZONS]}")
print(f"days_from_anchor     {dfa}   block lengths "
      f"{[dfa[0]] + [dfa[i]-dfa[i-1] for i in range(1,4)]}")
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f"current_week_ending  {cwe} ({cwe.strftime('%A')}); cohort {cwe-dt.timedelta(6)} .. {cwe}")
print(f"  anchor is {(cwe-ANCHOR).days} day(s) BEFORE current_week_ending; "
      f"OBS_END is {(cwe-OBS_END).days} day(s) before it")
print(f"block +1 {ANCHOR+dt.timedelta(1)} .. {HORIZONS[0]}  ({dfa[0]} d, contains CHRISTMAS 25 Dec;"
      f" its first day {OBS_END} is OBSERVED)")
print(f"block +2 {HORIZONS[0]+dt.timedelta(1)} .. {HORIZONS[1]}  (contains NEW YEAR 1 Jan)")
print(f"block +3 {HORIZONS[1]+dt.timedelta(1)} .. {HORIZONS[2]}  (post-holiday recovery week)")
print(f"block +4 {HORIZONS[2]+dt.timedelta(1)} .. {HORIZONS[3]}  (normal week)")

print()
print("=" * 78)
print("2.  WEEKLY SERIES on the OBS_END-aligned (SATURDAY) calendar")
print("=" * 78)
print(f"{'week ending':12s} {'cases':>6s} {'/day':>6s} {'deaths':>7s} {'/day':>6s} "
      f"{'d/c':>6s} {'recov':>6s} {'pool':>6s}")
for i in range(13, -1, -1):
    e = OBS_END - dt.timedelta(7 * i)
    c, d_, r_ = wk(Ci, e), wk(Di, e), wk(Ri, e)
    pool = Ci(e) - Di(e) - Ri(e)
    print(f"{e.isoformat():12s} {c:6.0f} {c/7:6.1f} {d_:7.0f} {d_/7:6.1f} {d_/c:6.3f} "
          f"{r_:6.0f} {pool:6.0f}")

print()
print("daily published increments, last 21 days (12-19 from the sitrep):")
rep = sorted(d for d in Cx if Cx[d] is not None)
inc = {}
for a, b in zip(rep, rep[1:]):
    g = (b - a).days
    for j in range(g):
        inc[b - dt.timedelta(g - 1 - j)] = ((Cx[b] - Cx[a]) / g, (Dx[b] - Dx[a]) / g)
for i in range(20, -1, -1):
    d = OBS_END - dt.timedelta(i)
    c_, dd = inc[d]
    print(f"  {d} {d.strftime('%a')}  cases {c_:6.1f}  deaths {dd:6.1f}  d/c "
          f"{dd/c_ if c_ else float('nan'):5.3f}")

print()
print("trailing flow windows at OBS_END:")
for n in (2, 3, 5, 7, 10, 14, 21, 28):
    c_, d_ = wk(Ci, OBS_END, n), wk(Di, OBS_END, n)
    print(f"  last {n:2d} days  cases {c_:7.1f} ({c_/n:5.2f}/day = {c_/n*7:6.1f}/wk)   "
          f"deaths {d_:6.1f} ({d_/n:5.2f}/day = {d_/n*7:6.1f}/wk)   d/c {d_/c_:.4f}")

print()
print("robust estimators on the seven daily increments to OBS_END:")
inc7 = sorted(inc[OBS_END - dt.timedelta(i)][0] for i in range(7))
ind7 = sorted(inc[OBS_END - dt.timedelta(i)][1] for i in range(7))
print(f"  cases  {inc7}  median {inc7[3]:.1f}/day = {inc7[3]*7:.1f}/wk  "
      f"20%-trimmed mean {sum(inc7[1:-1])/5:.2f}/day = {sum(inc7[1:-1])/5*7:.1f}/wk")
print(f"  deaths {ind7}  median {ind7[3]:.1f}/day = {ind7[3]*7:.1f}/wk  "
      f"20%-trimmed mean {sum(ind7[1:-1])/5:.2f}/day = {sum(ind7[1:-1])/5*7:.1f}/wk")
strike = [inc[dt.date(2026, 12, d)][0] for d in (14, 15, 16, 17)]
post = [inc[dt.date(2026, 12, d)][0] for d in (18, 19)]
pre = [inc[dt.date(2026, 12, d)][0] for d in (6, 7, 8, 9, 10, 11, 12)]
print(f"  STRIKE window 14-17 Dec: {strike} mean {sum(strike)/4:.2f}/day = {sum(strike)/4*7:.1f}/wk")
print(f"  POST-strike 18-19 Dec  : {post} mean {sum(post)/2:.2f}/day = {sum(post)/2*7:.1f}/wk")
print(f"  PRE-strike 6-12 Dec    : mean {sum(pre)/7:.2f}/day = {sum(pre)/7*7:.1f}/wk")

print()
print("=" * 78)
print("3.  LEVEL INPUTS (exactly as the model re-derives them, anchored at OBS_END)")
print("=" * 78)


def weekly(i):
    e = OBS_END - dt.timedelta(7 * i)
    return wk(Ci, e), wk(Di, e)


def fit(nw):
    ysc = [math.log(weekly(i)[0]) for i in range(nw - 1, -1, -1)]
    ysd = [math.log(weekly(i)[1]) for i in range(nw - 1, -1, -1)]
    xs = list(range(nw))
    mx = sum(xs) / nw
    den = sum((x - mx) ** 2 for x in xs)

    def sl(ys):
        my = sum(ys) / nw
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den

    def ep(ys, s):
        return math.exp(sum(ys) / nw + s * (nw - 1 - mx))
    sc, sd_ = sl(ysc), sl(ysd)
    return sc, sd_, ep(ysc, sc), ep(ysd, sd_)


F4 = fit(4); F5 = fit(5); F6 = fit(6); F8 = fit(8)
MEAN4_C = sum(weekly(i)[0] for i in range(4)) / 4
MEAN4_D = sum(weekly(i)[1] for i in range(4)) / 4
LAST2_C, LAST2_D = wk(Ci, OBS_END, 14) / 2, wk(Di, OBS_END, 14) / 2
LASTWK_C, LASTWK_D = weekly(0)
nc = nd = w = 0.0
for i in range(10):
    d = OBS_END - dt.timedelta(i)
    w_ = 0.5 ** (i / 3.0)
    nc += w_ * inc[d][0]; nd += w_ * inc[d][1]; w += w_
RECENT_C, RECENT_D = nc / w * 7, nd / w * 7
print(f"  fit4   slope_c {F4[0]:+.5f}  endpoint_c {F4[2]:7.2f} | slope_d {F4[1]:+.5f}  "
      f"endpoint_d {F4[3]:7.2f}")
print(f"  fit5   slope_c {F5[0]:+.5f}  endpoint_c {F5[2]:7.2f} | slope_d {F5[1]:+.5f}  "
      f"endpoint_d {F5[3]:7.2f}")
print(f"  fit6   slope_c {F6[0]:+.5f}                   | slope_d {F6[1]:+.5f}")
print(f"  fit8   slope_c {F8[0]:+.5f}                   | slope_d {F8[1]:+.5f}")
print(f"  mean4  {MEAN4_C:7.2f} / {MEAN4_D:7.2f}   last2wk {LAST2_C:7.2f} / {LAST2_D:7.2f}")
print(f"  EWMA(hl 3 d, last 10 daily) {RECENT_C:7.2f} / {RECENT_D:7.2f}   "
      f"lastweek {LASTWK_C:7.2f} / {LASTWK_D:7.2f}")
W = (0.16, 0.14, 0.12, 0.22, 0.18, 0.18)
LEVEL_C = (W[0]*F4[2] + W[1]*F5[2] + W[2]*MEAN4_C + W[3]*LAST2_C + W[4]*RECENT_C + W[5]*LASTWK_C)
LEVEL_D_BLEND = (W[0]*F4[3] + W[1]*F5[3] + W[2]*MEAN4_D + W[3]*LAST2_D + W[4]*RECENT_D
                 + W[5]*LASTWK_D)
print(f"  weights {W}")
print(f"  LEVEL_C {LEVEL_C:.5f}/wk ({LEVEL_C/7:.4f}/day)   LEVEL_D_BLEND {LEVEL_D_BLEND:.5f}/wk")
print(f"  spread of the six case estimators: {min(F4[2],F5[2],MEAN4_C,LAST2_C,RECENT_C,LASTWK_C):.1f}"
      f" .. {max(F4[2],F5[2],MEAN4_C,LAST2_C,RECENT_C,LASTWK_C):.1f} = "
      f"{100*(max(F4[2],F5[2],MEAN4_C,LAST2_C,RECENT_C,LASTWK_C)/min(F4[2],F5[2],MEAN4_C,LAST2_C,RECENT_C,LASTWK_C)-1):.1f}%")
CFR7 = wk(Di, OBS_END, 7) / wk(Ci, OBS_END, 7)
CFR14 = wk(Di, OBS_END, 14) / wk(Ci, OBS_END, 14)
CFR28 = wk(Di, OBS_END, 28) / wk(Ci, OBS_END, 28)
print(f"  CFR reads: 7d {CFR7:.5f}  14d {CFR14:.5f}  28d {CFR28:.5f}  "
      f"level-ratio {LEVEL_D_BLEND/LEVEL_C:.5f}")
print(f"             published cumulative {Di(OBS_END)/Ci(OBS_END):.5f}  "
      f"outcome-known {Di(OBS_END)/(Di(OBS_END)+Ri(OBS_END)):.5f}  "
      f"with pending Ituri harmonisation {(Di(OBS_END)+314)/Ci(OBS_END):.5f}")
RHO0 = 0.50 * (LEVEL_D_BLEND / LEVEL_C) + 0.30 * CFR14 + 0.20 * CFR28
print(f"  RHO0 = 0.50*{LEVEL_D_BLEND/LEVEL_C:.5f} + 0.30*{CFR14:.5f} + 0.20*{CFR28:.5f} "
      f"= {RHO0:.5f}  ->  LEVEL_D {RHO0*LEVEL_C:.2f}/wk ({RHO0*LEVEL_C/7:.2f}/day)")

print()
print("=" * 78)
print("4.  GROWTH READS")
print("=" * 78)
reads_c, reads_d = [], []
for n in (7, 14, 28):
    rc = math.log(wk(Ci, OBS_END, n) / wk(Ci, OBS_END - dt.timedelta(n), n)) / (n / 7)
    rd = math.log(wk(Di, OBS_END, n) / wk(Di, OBS_END - dt.timedelta(n), n)) / (n / 7)
    reads_c.append(rc); reads_d.append(rd)
    print(f"  {n:2d}-on-{n:2d}  cases {wk(Ci,OBS_END,n):6.0f} <- "
          f"{wk(Ci,OBS_END-dt.timedelta(n),n):6.0f}  r {rc:+.5f}/wk | "
          f"deaths {wk(Di,OBS_END,n):5.0f} <- {wk(Di,OBS_END-dt.timedelta(n),n):5.0f}  r {rd:+.5f}/wk")
for nm, f_ in (("4wk", F4), ("5wk", F5), ("6wk", F6), ("8wk", F8)):
    reads_c.append(f_[0]); reads_d.append(f_[1])
    print(f"  weekly log-linear fit {nm}: cases {f_[0]:+.5f}  deaths {f_[1]:+.5f}")


def daily_fit(nd_):
    pts = [(-(OBS_END - d).days, inc[d]) for d in inc if 0 <= (OBS_END - d).days < nd_]
    n = len(pts); xs = [p[0] for p in pts]; mx = sum(xs) / n
    den = sum((x - mx) ** 2 for x in xs)
    yc = [math.log(max(p[1][0], 0.5)) for p in pts]
    yd = [math.log(max(p[1][1], 0.5)) for p in pts]
    myc, myd = sum(yc) / n, sum(yd) / n
    return (sum((x - mx) * (y - myc) for x, y in zip(xs, yc)) / den * 7,
            sum((x - mx) * (y - myd) for x, y in zip(xs, yd)) / den * 7)


for nd_ in (14, 17, 21, 28):
    a, b = daily_fit(nd_)
    reads_c.append(a); reads_d.append(b)
    print(f"  daily log-linear fit last {nd_:2d} increments: cases {a:+.5f}  deaths {b:+.5f}")
RAWC = sum(reads_c)/len(reads_c); RAWD = sum(reads_d)/len(reads_d)
print(f"  ELEVEN-READ MEAN  cases {RAWC:+.5f}/wk   deaths {RAWD:+.5f}/wk")
print(f"  raw ratio drift (deaths - cases) {RAWD-RAWC:+.5f}/wk")
lr = [math.log(weekly(i)[0] / weekly(i + 1)[0]) for i in range(11)]
ld = [math.log(weekly(i)[1] / weekly(i + 1)[1]) for i in range(11)]
m = sum(lr) / 11; md = sum(ld) / 11
print(f"  week-on-week log-ratio sd over 11 weeks: cases "
      f"{math.sqrt(sum((x-m)**2 for x in lr)/10):.4f}  deaths "
      f"{math.sqrt(sum((x-md)**2 for x in ld)/10):.4f}")
res_c, res_d = [], []
for i in range(8):
    res_c.append(math.log(weekly(i)[0]) - (math.log(F8[2]) + F8[0] * (-i)))
    res_d.append(math.log(weekly(i)[1]) - (math.log(F8[3]) + F8[1] * (-i)))
print(f"  residual sd about the 8-week log-linear fit: cases "
      f"{math.sqrt(sum(x*x for x in res_c)/7):.4f}  deaths {math.sqrt(sum(x*x for x in res_d)/7):.4f}")
GI_SHAPE, GI_SCALE = (15.3 / 9.3) ** 2, 9.3 ** 2 / 15.3
print(f"  Rt proxy (Gamma GI mean 15.3 d sd 9.3 d; shape {GI_SHAPE:.3f} scale {GI_SCALE:.4f} d):"
      f" at raw read {(1+RAWC/7*GI_SCALE)**GI_SHAPE:.4f}")

print()
print("day-of-week ratios since 2026-09-01 (published increments / 7-day centred mean):")
dow = {k: [] for k in range(7)}
d = dt.date(2026, 9, 1)
while d <= OBS_END:
    if d - dt.timedelta(3) >= min(inc) and d + dt.timedelta(3) <= OBS_END:
        base = sum(inc[d + dt.timedelta(j)][0] for j in range(-3, 4)) / 7
        if base > 0:
            dow[(d.weekday() + 1) % 7].append(inc[d][0] / base)
    d += dt.timedelta(1)
names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
print("  " + "  ".join(f"{names[k]} {sum(dow[k])/len(dow[k]):.3f}" for k in range(7)))

print()
print("=" * 78)
print("5.  REPORTING-DAY GAPS (the P_MISS base rate)")
print("=" * 78)
repc = sorted(d for d in C if C[d] is not None)          # the PROCESSED series, not the fill
gaps = [(b, (b - a).days) for a, b in zip(repc, repc[1:]) if (b - a).days > 1]
print(f"  {len(gaps)} gaps in {len(repc)} reporting days with a published case total; "
      f"{sum(g-1 for _, g in gaps)} missing days in {(repc[-1]-repc[0]).days+1} calendar days "
      f"= {100*sum(g-1 for _,g in gaps)/((repc[-1]-repc[0]).days+1):.1f}%")
for b, g in gaps:
    print(f"    reported {b} covering {g} days")
print(f"  PLUS the 2026-12-19 row, present but with EMPTY case/death cells (a ninth hole, "
      f"and the most recent day of all)")
print(f"  gaps in the last 60 days: {[str(b) for b,_ in gaps if (ANCHOR-b).days < 60]}")

print()
print("=" * 78)
print("6.  PROVINCIAL COMPOSITION  (from spread_summary.json daily province splits)")
print("=" * 78)
# per-day province splits, INSP sitreps N 213-219 (reporting days 2026-12-13 .. 2026-12-19),
# transcribed from the national entry of data/spread-summaries/spread_summary.json
SPLIT = {  # date -> (Ituri, NorthKivu, HautUele, Tshopo)
    dt.date(2026, 12, 13): (15, 51, 1, 0),
    dt.date(2026, 12, 14): (27, 38, 3, 0),
    dt.date(2026, 12, 15): (15, 30, 1, 0),
    dt.date(2026, 12, 16): (17, 36, 0, 0),
    dt.date(2026, 12, 17): (15, 33, 0, 0),
    dt.date(2026, 12, 18): (19, 53, 1, 0),
    dt.date(2026, 12, 19): (25, 46, 0, 0),
}
PREV = (170, 270, 11, 1)   # week to 2026-12-12, from the 2026-12-15 run's diagnostics
tot = [sum(SPLIT[d][j] for d in SPLIT) for j in range(4)]
print(f"  week to 2026-12-19  Ituri {tot[0]}  North Kivu {tot[1]}  Haut-Uele {tot[2]}  "
      f"Tshopo {tot[3]}  sum {sum(tot)}  (national series {LASTWK_C:.0f})")
print(f"  week to 2026-12-12  Ituri {PREV[0]}  North Kivu {PREV[1]}  Haut-Uele {PREV[2]}  "
      f"Tshopo {PREV[3]}  sum {sum(PREV)}  (national series {weekly(1)[0]:.0f})")
I0_, I1 = float(PREV[0]), float(tot[0])
E0_, E1 = float(sum(PREV[1:])), float(sum(tot[1:]))
print(f"  COMP_READ_I = ln({I1}/{I0_}) = {math.log(I1/I0_):+.5f}/wk")
print(f"  COMP_READ_E = ln({E1}/{E0_}) = {math.log(E1/E0_):+.5f}/wk  "
      f"(North Kivu alone {math.log(tot[1]/PREV[1]):+.5f})")
print(f"  Ituri share of the week {tot[0]/sum(tot):.3f} (was {PREV[0]/sum(PREV):.3f}); "
      f"North Kivu share {tot[1]/sum(tot):.3f} (was {PREV[1]/sum(PREV):.3f})")

print()
print("  community vs treatment-centre confirmed deaths, by reporting day (sitreps N 213-219):")
CD = {dt.date(2026, 12, 13): (29, 7), dt.date(2026, 12, 14): (26, 17),
      dt.date(2026, 12, 15): (19, 13), dt.date(2026, 12, 16): (20, 11),
      dt.date(2026, 12, 17): (14, 12), dt.date(2026, 12, 18): (22, 11),
      dt.date(2026, 12, 19): (28, 15)}
cs = sum(v[0] for v in CD.values()); ts = sum(v[1] for v in CD.values())
print(f"    community {cs}  treatment-centre {ts}  total {cs+ts} "
      f"(series week {LASTWK_D:.0f})  community share {cs/(cs+ts):.4f}")
print(f"    previous week (N 206-212): community 157, in-centre 109, share {157/266:.4f}")
print(f"    share of the week's CASES first detected at death: {cs}/{LASTWK_C:.0f} = "
      f"{cs/LASTWK_C:.4f}   (previous week 157/452 = {157/452:.4f})")
coh = [d for d in CD if d >= dt.date(2026, 12, 14)]
cc = sum(CD[d][0] for d in coh); nn = sum(inc[d][0] for d in coh)
dd = sum(CD[d][0] + CD[d][1] for d in coh)
print(f"    over the SIX cohort days present (2026-12-14..19): community deaths {cc}, "
      f"cases {nn:.0f} -> {cc/nn:.4f}; deaths {dd} -> community share {cc/dd:.4f}")

print()
print("=" * 78)
print("7.  SCORE OF THE PREVIOUS RUNS  (each horizon on ITS OWN block)")
print("=" * 78)
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QC = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


def pct(x, qs):
    if x <= qs[0]:
        return 5.0 * x / qs[0] if qs[0] else 0.0
    if x >= qs[-1]:
        return 95.0
    for i in range(len(qs) - 1):
        if qs[i] <= x <= qs[i + 1]:
            return QL[i] + (x - qs[i]) / (qs[i + 1] - qs[i]) * (QL[i + 1] - QL[i])


for f in sorted(glob.glob(str(ROOT / "forecasts/all/numbers/*_full.csv")))[-6:]:
    rs = list(csv.DictReader(open(f)))
    anc = dt.date.fromisoformat(rs[0]["anchor_date"])
    print(f"  --- {os.path.basename(f)} (anchor {anc}) ---")
    for r in rs:
        if r["type"] != "new":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        k = int(r["horizon"][1:])
        blk_end = hd
        blk_start = anc if k == 1 else hd - dt.timedelta(7)
        obs_end = min(blk_end, OBS_END)
        if obs_end <= blk_start:
            continue
        f_ = Ci if r["metric"] == "cases" else Di
        got = f_(obs_end) - f_(blk_start)
        full = (blk_end - blk_start).days
        seen = (obs_end - blk_start).days
        est = got * full / seen
        qs = [float(r[c]) for c in QC]
        tag = "" if seen == full else f" ({seen}/{full} d, extrapolated)"
        print(f"    {r['horizon']} {r['metric']:6s} block {blk_start}..{blk_end} "
              f"realised {est:7.1f}{tag} vs median {float(r['median']):7.1f} "
              f"-> percentile {pct(est, qs):5.1f}")

print()
print("  turning-point resolution of the 2026-12-15 run (its own convention):")
LVLC15, LVLD15 = 449.79, 265.18
C15C, C15D = -0.01168, -0.00668
realC = wk(Ci, OBS_END, 7)       # 7 of its 8 block days observed; weekly-equivalent
realD = wk(Di, OBS_END, 7)
for nm, rl, ref, Cv in (("cases", realC, LVLC15, C15C), ("deaths", realD, LVLD15, C15D)):
    lg = math.log(rl / ref) / (8 / 7)
    reg = ("continued_trend" if abs(lg - Cv) <= 0.045 else
           "plateau" if abs(lg) <= 0.045 else
           "peak_decline" if lg < Cv else "reacceleration")
    print(f"    {nm:6s} weekly-equivalent {rl:6.1f} vs REF {ref:6.2f} -> lg {lg:+.5f}/wk "
          f"-> {reg}  (band [{Cv-0.045:+.4f}, {Cv+0.045:+.4f}])")

print()
print("  spillover record:")
LAST_NB = dt.date(2026, 6, 21)
print(f"    last confirmed case in any DRC land neighbour: {LAST_NB} (Uganda) -> "
      f"{(ANCHOR-LAST_NB).days} days / {(ANCHOR-LAST_NB).days/7:.1f} weeks of zero at the anchor")
print(f"    DRC confirmed cases reported since then: {int(Ci(ANCHOR)-Ci(LAST_NB))}")
expo, d = 0.0, OBS_END
while d - dt.timedelta(7) >= LAST_NB:
    expo += wk(Ci, d) / wk(Ci, OBS_END)
    d -= dt.timedelta(7)
tail = (d - LAST_NB).days
if tail > 0:
    expo += (tail / 7.0) * (wk(Ci, d) / wk(Ci, OBS_END))
print(f"    exposure-weighted anchor-week equivalents of zero: {expo:.2f}")
for f in sorted(glob.glob(str(ROOT / "forecasts/all/spread/*_full.csv")))[-3:]:
    rs = [r for r in csv.DictReader(open(f))
          if r["neighbour_country"] == "ANY_NEIGHBOUR" and r["event"] == "imported_case"]
    print(f"    {os.path.basename(f)}: ANY imported "
          f"{[r['probability'] for r in rs]}  (all resolved to ZERO)")

print()
print("=" * 78)
print(f"8.  LATE-REPORTING COHORT READS  (cohort {cwe-dt.timedelta(6)} .. {cwe})")
print("=" * 78)
print(f"  series ends {OBS_END} (with the sitrep fill), cohort ends {cwe}: the LAST cohort day "
      f"has no visible first reports")
print(f"  PM_SHARE_C read (six cohort days present): {cc}/{nn:.0f} = {cc/nn:.4f}; "
      f"full week to OBS_END {cs}/{LASTWK_C:.0f} = {cs/LASTWK_C:.4f}")
print(f"  COMM_SHARE_D read (six cohort days present): {cc}/{dd} = {cc/dd:.4f}; "
      f"full week to OBS_END {cs}/{cs+ts} = {cs/(cs+ts):.4f}")
print()
print("  national alert cascade, 13-19 December (npi_summary.json):")
AL = {13: (4298, 435, 369, 202, 171), 14: (4724, 473, 358, 242, 118),
      15: (5793, 556, 434, 284, 160), 16: (4531, 492, 478, 277, 166),
      17: (5533, 459, 379, 261, 134), 18: (5361, 542, 436, 299, 145),
      19: (5172, 447, 356, 252, 126)}
tn = sum(v[0] for v in AL.values()); tv = sum(v[1] for v in AL.values())
ti = sum(v[2] for v in AL.values()); tt = sum(v[3] for v in AL.values())
td = sum(v[4] for v in AL.values())
print(f"    alerts notified {tn} (prev wk 33 777); validated {tv} (prev 3 388); "
      f"investigated {ti} ({100*ti/tv:.1f}%); transferred {tt} ({100*tt/tv:.1f}%, prev 52.4%)")
print(f"    DEATH alerts {td} (prev wk 1 194) = {100*td/1194-100:+.1f}%")
print()
print("  contact follow-up, 12-19 December (npi_summary.json):")
CF = {12: (82.0, 78.5), 13: (79.0, 74.9), 14: (74.4, 70.2), 15: (74.4, 66.0),
      16: (74.4, 65.6), 17: (73.5, 67.6), 18: (77.8, 72.9), 19: (78.9, 75.7)}
for k, v in CF.items():
    print(f"    {k} Dec national {v[0]:.1f}%  North Kivu {v[1]:.1f}%")
print("    provider strike in Beni/Oicha/Mabalako from 14 Dec, LIFTED the evening of 17 Dec")
print()
print("done.")
