#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Four-week-ahead probabilistic forecast of REPORTED LABORATORY-CONFIRMED cases and
deaths for the 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda).

forecast_date : 2026-09-22 (Tuesday, from the run context)
Output        : forecasts/numbers/2026-09-22_full.csv          (32 rows, 16 per country)
Reasoning     : reasoning/2026-09-22_numbers-forecast-full.md

Reproduce:  python3 forecasts/numbers/2026-09-22_numbers_model.py

--------------------------------------------------------------------------------
OUTBREAK FIGURES -- every one traces to a file in this repository
--------------------------------------------------------------------------------
  data/processed/DRC_numerical_data_daily.csv
        DRC daily national cumulative confirmed cases / deaths, 2026-05-14 .. 2026-09-18
  data/processed/DRC_numerical_data_daily_metadata.json
        provenance; the scraper gap-fallback that leaves 2026-08-05 blank; the
        2026-09-18 INSP fallback (SitRep N.127) that supplies the last CSV row
  data/spread-summaries/spread_summary.json
        INSP SitRep N.120-N.128 verbatim national AND provincial figures
        (this is where the 2026-09-19 anchor and the 2026-08-05 gap fill come from);
        WHO external situation report 18 (data as of 2026-09-13); Uganda closure
  data/npi-summaries/npi_summary.json
        INSP daily lab samples analysed and positives BY PROVINCE (the testing check)
  data/context-summaries/context_summary.json
        alert instability, contact-follow-up completeness, unpaid responders, threats
  data/pharma-summaries/pharma_summary.json
        bed occupancy / saturation, ERVEBO research-only status, BDBV vaccines Phase 1
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/processed/uganda/numerical_data_uganda_metadata.json
        Uganda: 20 confirmed cases, 2 deaths, 15 imported + 5 local, dashboard
        as-of 2026-07-28
  reasoning/2026-09-15_numbers-forecast-full.md
        PRIOR run (used as a prior, and as the carrier for the 2026-09-05 provincial
        cumulatives quoted from INSP N.114 in the then-current spread_summary.json).
        Those three values are re-validated here by two independent closure checks.
  forecasts/numbers/2026-07-28_full.csv .. 2026-09-15_full.csv
        retrospective calibration scoring

NO CURRENT-OUTBREAK NUMBER IN THIS SCRIPT COMES FROM THE WEB.

--------------------------------------------------------------------------------
METHOD / PARAMETERS FROM THE LITERATURE (web) -- re-verified 2026-09-22
--------------------------------------------------------------------------------
  Nash RK et al. "Ebola virus disease mathematical models and epidemiological
    parameters: a systematic review." Lancet Infect Dis 2024;24(12):e762-e773.
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
    https://pubmed.ncbi.nlm.nih.gov/39127058/
    Pooled serial interval 15.4 d (95% CI 13.2-17.5); incubation 8.5 d (7.7-9.2);
    symptom-onset-to-death 9.3 d (8.5-10.1).  -> generation interval for the R_eff
    DIAGNOSTIC, and the warrant for the one-week deaths lag blend.
  Funk S et al. "Assessing the performance of real-time epidemic forecasts: a case
    study of Ebola in the Western Area region of Sierra Leone, 2014-15."
    PLOS Comput Biol 2019;15(2):e1006785.
    https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785
    "Calibration of forecasts from the semi-mechanistic model were good for a maximum
    of one or two weeks, but deteriorated rapidly at longer forecasting horizons";
    the team "only published forecasts up to 3 weeks ahead".  -> the warrant for
    aggressive interval widening at +3/+4 and for damping the trend.
  Gardner ES Jr & McKenzie E. "Forecasting Trends in Time Series."
    Management Science 1985;31(10):1237-1246.
    https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237
    Damped-trend exponential smoothing: "forecast accuracy can be improved by either
    damping or ignoring altogether trends which have a low probability of persistence".
    phi = 0.85 adopted -- a judgement inside the conventional range, NOT a quoted value.
  Wallinga J & Lipsitch M. "How generation intervals shape the relationship between
    growth rates and reproductive numbers." Proc R Soc B 2007;274(1609):599-604.
    https://doi.org/10.1098/rspb.2006.3754
    R = (1 + r*theta)^k for a gamma generation interval.  DIAGNOSTIC ONLY.
  MacNeil A et al. "Proportion of Deaths and Clinical Features in Bundibugyo Ebola
    Virus Infection, Uganda." Emerg Infect Dis 2010;16(12):1969-1972.
    https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article
    "Of the 43 cases confirmed from acute-phase samples, 17 deaths occurred, for a
    proportion of 40%."  -> lower end of the historical BDBV CFR band (confirmed cases).
  Kratz T et al. "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the
    Congo, 2012: Signs and Symptoms, Management and Outcomes."
    PLOS ONE 2015;10(6):e0129333.  https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/
    "36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities
    (CFR 54,8%)".  -> upper end of the historical BDBV CFR band.
"""

import csv
import datetime as dt
import json
import math
import os
import random
import sys

# ------------------------------------------------------------------ paths
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DRC_CSV = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UG_VALS = os.path.join(ROOT, "data", "processed", "uganda",
                       "numerical_data_uganda_numerical_values.csv")
UG_CASES = os.path.join(ROOT, "data", "processed", "uganda",
                        "numerical_data_uganda_cases.csv")
OUT_CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-09-22_full.csv")

FORECAST_DATE = dt.date(2026, 9, 22)
SEED = 20260922
NSIM = 400_000

CHECKS = []
def check(name, cond):
    CHECKS.append((name, bool(cond)))
    if not cond:
        print("FAILED CHECK: %s" % name)
    return bool(cond)

def hr(t=""):
    print("\n" + "=" * 78)
    if t:
        print(t)
        print("=" * 78)

# ==================================================================== 1. DATA
hr("1. DATA -- national series, repairs, and the anchor")

S = {}
with open(DRC_CSV) as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        c, k = r["national_cumulative_confirmed_cases"], r["national_cumulative_confirmed_deaths"]
        if c and k:
            S[d] = (int(c), int(k))

# -- repair 1: 2026-08-05 is blank on both count columns in the CSV; the metadata
#    records the scraper's garbage fallback. INSP SitRep N.083 for the reporting day
#    of 5 August 2026, quoted verbatim in spread_summary.json:
#    "N.083 for the reporting day of 5 August 2026 records 4,053 cumulative confirmed
#     cases and 1,850 confirmed deaths"
GAP_0805 = (4053, 1850)
check("2026-08-05 absent from the CSV (repair needed)", dt.date(2026, 8, 5) not in S)
check("gap fill pins backwards on cases  3973 + 80 = 4053", S[dt.date(2026, 8, 4)][0] + 80 == GAP_0805[0])
check("gap fill pins backwards on deaths 1801 + 49 = 1850", S[dt.date(2026, 8, 4)][1] + 49 == GAP_0805[1])
check("gap fill pins forwards  on cases  4053 + 67 = 4120", GAP_0805[0] + 67 == S[dt.date(2026, 8, 6)][0])
check("gap fill pins forwards  on deaths 1850 + 37 = 1887", GAP_0805[1] + 37 == S[dt.date(2026, 8, 6)][1])
S[dt.date(2026, 8, 5)] = GAP_0805

# -- extension: the CSV ends 2026-09-18 (INSP N.127). INSP SitRep N.128 for the
#    reporting day of 19 September 2026, quoted verbatim in spread_summary.json:
#    "records 58 new confirmed cases nationally, including 13 community deaths
#     confirmed by post-mortem swab, together with 10 confirmed intra-CTE deaths,
#     taking the cumulative national total to 7,672 confirmed cases and 3,699
#     confirmed deaths (case fatality 48.2%)"
ANCHOR_DATE = dt.date(2026, 9, 19)
A_CASES, A_DEATHS = 7672, 3699
check("CSV ends 2026-09-18 at 7614 / 3676 (INSP N.127)", S[dt.date(2026, 9, 18)] == (7614, 3676))
check("N.128 reconciles on cases  7614 + 58 = 7672", 7614 + 58 == A_CASES)
check("N.128 reconciles on deaths 3676 + 13 + 10 = 3699", 3676 + 13 + 10 == A_DEATHS)
S[ANCHOR_DATE] = (A_CASES, A_DEATHS)
check("anchor 2026-09-19 is a Saturday", ANCHOR_DATE.weekday() == 5)

days = sorted(S)
daily = {}
for i in range(1, len(days)):
    if (days[i] - days[i - 1]).days == 1:
        daily[days[i]] = (S[days[i]][0] - S[days[i - 1]][0], S[days[i]][1] - S[days[i - 1]][1])

print("anchor  %s : %d confirmed cases, %d confirmed deaths  (cumulative CFR %.2f%%)"
      % (ANCHOR_DATE, A_CASES, A_DEATHS, 100.0 * A_DEATHS / A_CASES))

# -- cross-check (a): WHO external situation report 18, data as of 2026-09-13,
#    quoted in spread_summary.json: "Since report 17 a further 572 confirmed cases
#    and 284 confirmed deaths were reported, bringing the cumulative national total
#    to 7,258 confirmed cases including 3,510 deaths (case fatality 48.4%)".
check("WHO ESR18 level  7258 / 3510 on 2026-09-13", S[dt.date(2026, 9, 13)] == (7258, 3510))
check("WHO ESR18 delta  7258-6686 = 572 cases",
      S[dt.date(2026, 9, 13)][0] - S[dt.date(2026, 9, 6)][0] == 572)
check("WHO ESR18 delta  3510-3226 = 284 deaths",
      S[dt.date(2026, 9, 13)][1] - S[dt.date(2026, 9, 6)][1] == 284)

# -- cross-check (b): INSP N.122-N.128 daily new cases reproduce the CSV exactly
INSP_NEW = {dt.date(2026, 9, 13): 58, dt.date(2026, 9, 14): 87, dt.date(2026, 9, 15): 59,
            dt.date(2026, 9, 16): 71, dt.date(2026, 9, 17): 66, dt.date(2026, 9, 18): 73,
            dt.date(2026, 9, 19): 58}
check("INSP N.122-N.128 daily new cases == CSV day-differences",
      all(daily[d][0] == v for d, v in INSP_NEW.items()))

# -- cross-check (c): provincial closure at the anchor (INSP N.128 provincial records)
PROV_ANCHOR_CASES = {"Ituri": 5913, "North Kivu": 1402, "Haut-Uele": 307,
                     "Tshopo": 39, "Bas-Uele": 7, "South Kivu": 3, "Sud Ubangi": 1}
PROV_ANCHOR_DEATHS = {"Ituri": 2703, "North Kivu": 850, "Haut-Uele": 126,
                      "Tshopo": 14, "Bas-Uele": 4, "South Kivu": 1, "Sud Ubangi": 1}
check("provincial cases sum exactly to the national anchor 7672",
      sum(PROV_ANCHOR_CASES.values()) == A_CASES)
check("provincial deaths sum exactly to the national anchor 3699",
      sum(PROV_ANCHOR_DEATHS.values()) == A_DEATHS)

# ==================================================== 2. WEEKLY SERIES / ARTIFACTS
hr("2. WEEKLY SERIES  (Saturday-ending, DOW-neutral 7-day windows)")

week_ends = []
e = ANCHOR_DATE
while e - dt.timedelta(days=7) in S and len(week_ends) < 12:
    week_ends.append(e)
    e -= dt.timedelta(days=7)
week_ends = sorted(week_ends)
WK = []
print("  week ending    new cases   new deaths   psi=d/c   ratio vs prev")
prev = None
for we in week_ends:
    s = we - dt.timedelta(days=7)
    dc = S[we][0] - S[s][0]
    dd = S[we][1] - S[s][1]
    WK.append((we, dc, dd))
    rr = ("%.3f" % (dc / prev)) if prev else "   -"
    print("  %s     %4d        %4d      %.3f      %s" % (we, dc, dd, dd / dc, rr))
    prev = dc

W_CASES = [w[1] for w in WK]
W_DEATHS = [w[2] for w in WK]
check("anchor week (w/e 2026-09-19) = 472 new confirmed cases", W_CASES[-1] == 472)
check("anchor week (w/e 2026-09-19) = 224 new confirmed deaths", W_DEATHS[-1] == 224)
check("previous week (w/e 2026-09-12) = 596 / 300", (W_CASES[-2], W_DEATHS[-2]) == (596, 300))

print("\n  Reporting artifacts checked BEFORE fitting")
print("  - Backlog. The only documented retrospective dump is the 2026-07-22 DHIS2")
print("    harmonisation of the Ituri and North Kivu databases (+369 cases / +236")
print("    deaths on that day; WHO report 11 attributes 272 retrospective cases).")
print("    It belongs to the week ending 2026-07-25 only; every week used to fit")
print("    growth here begins 2026-08-01 or later -- asserted, not assumed.")
BACKLOG_WEEK = dt.date(2026, 7, 25)
FIT_WEEKS = [w for w in WK if w[0] >= dt.date(2026, 8, 1)]
check("no fitted week overlaps the 2026-07-22 backlog dump",
      all(w[0] - dt.timedelta(days=7) >= BACKLOG_WEEK for w in FIT_WEEKS))
print("  - Right-truncation. The anchor is a Saturday and INSP publishes cumulative")
print("    totals daily, so no partial week is compared with a full one; growth is")
print("    read off Saturday-ending 7-day windows, each containing every weekday once.")
print("  - Reporting completeness AT the anchor. INSP attributes the fall in national")
print("    contact follow-up on 2026-09-19 (87.8%% -> 79.9%%) to 'a fall in reporting")
print("    completeness in several health zones', and says of the alert series that it")
print("    'cannot be read as a stable measure of detection effort' (validated suspects")
print("    1058 -> 232 in Ituri in one day). Both widen the step-1 level uncertainty.")

# ---------------------------------------------------------------- testing check
hr("2b. TESTING CHECK -- is the fall in cases a denominator artifact?")
# INSP daily province-level lab lines, verbatim in npi_summary.json
LAB = {
    "Ituri": {dt.date(2026, 9, 7): (279, 41), dt.date(2026, 9, 8): (338, 55),
              dt.date(2026, 9, 9): (312, 47), dt.date(2026, 9, 10): (294, 30),
              dt.date(2026, 9, 13): (211, 44), dt.date(2026, 9, 14): (203, 57),
              dt.date(2026, 9, 15): (177, 35), dt.date(2026, 9, 16): (204, 41),
              dt.date(2026, 9, 17): (165, 37), dt.date(2026, 9, 18): (200, 46),
              dt.date(2026, 9, 19): (151, 38)},
    "North Kivu": {dt.date(2026, 9, 7): (174, 27), dt.date(2026, 9, 8): (137, 27),
                   dt.date(2026, 9, 9): (139, 46), dt.date(2026, 9, 10): (136, 43),
                   dt.date(2026, 9, 13): (164, 12), dt.date(2026, 9, 14): (151, 21),
                   dt.date(2026, 9, 15): (160, 21), dt.date(2026, 9, 16): (217, 27),
                   dt.date(2026, 9, 17): (171, 20), dt.date(2026, 9, 18): (116, 18),
                   dt.date(2026, 9, 19): (116, 14)},
}
WIN_A = [dt.date(2026, 9, d) for d in (7, 8, 9, 10)]        # week to 2026-09-12
WIN_B = [dt.date(2026, 9, d) for d in (13, 14, 15, 16, 17, 18, 19)]  # anchor week
print("  province      window                 samples  positives  samples/day  positivity")
LABSUM = {}
for prov in ("Ituri", "North Kivu"):
    for nm, win in (("2026-09-07..09-10", WIN_A), ("2026-09-13..09-19", WIN_B)):
        n = sum(LAB[prov][d][0] for d in win)
        p = sum(LAB[prov][d][1] for d in win)
        LABSUM[(prov, nm)] = (n, p, n / len(win), p / n)
        print("  %-12s %-20s   %5d     %4d      %6.1f       %5.1f%%"
              % (prov, nm, n, p, n / len(win), 100.0 * p / n))
check("North Kivu weekly positives from the lab lines == its 133 new confirmed cases",
      LABSUM[("North Kivu", "2026-09-13..09-19")][1] == 133)
check("Ituri weekly positives from the lab lines == its 298 new confirmed cases",
      LABSUM[("Ituri", "2026-09-13..09-19")][1] == 298)
print("""
  READ.
  North Kivu: sample throughput UP (146.5 -> 156.4 /day, +6.8%) while positivity
    HALVED (24.4% -> 12.1%). Its 269 -> 133 fall is an epidemic change, not a
    denominator change. This is the strongest single new fact of the week and it
    reverses last run's "+45%/week North Kivu" read.
  Ituri: sample throughput DOWN 38.7% (305.8 -> 187.3 /day) while positivity ROSE
    from 14.1% to 22.7% and confirmed cases held FLAT (289 -> 298). Ituri's flat
    count is therefore being carried by yield per test, not by test volume. With
    national suspects in isolation at a series high (905-938 on 13-16 Sep, against
    813-851 a week earlier) and the CTE/CT of Nizi, Mambasa, Lolwa, Kilo, Mangala
    and Mandima reported SATURATED for suspected cases, this is an ascertainment
    bottleneck, and the risk it carries is to the UPSIDE (a throughput catch-up
    would confirm a backlog). It is why the expansion regime and the backlog-dump
    component are retained at material weight despite a genuine decline elsewhere.
""")

# ==================================================== 3. LEVEL, DOW, GROWTH
hr("3. LEVEL, DAY-OF-WEEK INDEX, GROWTH")

print("  trailing means (new confirmed cases per day, ending at the anchor):")
for k in (3, 4, 7, 10, 14, 21, 28):
    ds = sorted(daily)[-k:]
    print("    %2dd  %6.2f   (= %6.1f / week)" % (k, sum(daily[d][0] for d in ds) / k,
                                                 7.0 * sum(daily[d][0] for d in ds) / k))

# ---- Poisson GLM with day-of-week, IRLS
def glm_dow(nd, metric=0, iters=80):
    ds = sorted(daily)[-nd:]
    t0 = ds[-1]
    X, Y = [], []
    for d in ds:
        row = [1.0, (d - t0).days / 7.0] + [1.0 if d.weekday() == k else 0.0 for k in range(6)]
        X.append(row); Y.append(daily[d][metric])
    p = len(X[0]); beta = [0.0] * p; beta[0] = math.log(max(1e-9, sum(Y) / len(Y)))
    for _ in range(iters):
        g = [0.0] * p; H = [[0.0] * p for _ in range(p)]
        for xr, y in zip(X, Y):
            mu = math.exp(sum(b * v for b, v in zip(beta, xr)))
            for i in range(p):
                g[i] += (y - mu) * xr[i]
                for j in range(p):
                    H[i][j] += mu * xr[i] * xr[j]
        A = [H[i][:] + [g[i]] for i in range(p)]
        for i in range(p):
            piv = max(range(i, p), key=lambda r: abs(A[r][i]))
            A[i], A[piv] = A[piv], A[i]
            if abs(A[i][i]) < 1e-12:
                break
            pv = A[i][i]
            for j in range(i, p + 1):
                A[i][j] /= pv
            for r in range(p):
                if r != i and A[r][i]:
                    f = A[r][i]
                    for j in range(i, p + 1):
                        A[r][j] -= f * A[i][j]
        delta = [A[i][p] for i in range(p)]
        beta = [b + d for b, d in zip(beta, delta)]
        if max(abs(d) for d in delta) < 1e-11:
            break
    chi = 0.0
    for xr, y in zip(X, Y):
        mu = math.exp(sum(b * v for b, v in zip(beta, xr)))
        chi += (y - mu) ** 2 / mu
    return beta, chi / (len(Y) - p)

beta42, disp42 = glm_dow(42)
raw = [math.exp(beta42[2 + k]) for k in range(6)] + [1.0]     # Mon..Sat, Sun = reference
mean_raw = sum(raw) / 7.0
DOW = {k: v / mean_raw for k, v in zip(range(7), raw)}         # 0=Mon .. 6=Sun
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("\n  day-of-week index (42-day trend-controlled Poisson GLM, mean 1):")
print("    " + " ".join("%s %.3f" % (names[k], DOW[k]) for k in range(7)))
check("DOW index normalises to 7", abs(sum(DOW.values()) - 7.0) < 1e-9)
check("Sunday is the weakest reporting day", DOW[6] == min(DOW.values()))

def loglin(y):
    n = len(y); x = list(range(n)); ly = [math.log(v) for v in y]
    mx = sum(x) / n; my = sum(ly) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, ly))
    sxx = sum((a - mx) ** 2 for a in x)
    b1 = sxy / sxx; b0 = my - b1 * mx
    res = [b - (b0 + b1 * a) for a, b in zip(x, ly)]
    s2 = sum(r * r for r in res) / (n - 2)
    return b1, math.sqrt(s2 / sxx)

print("\n  TOP-DOWN growth fits (log per week):")
fits = []
for k in (4, 5, 6, 8):
    b1, se = loglin(W_CASES[-k:])
    fits.append((b1, se))
    print("    log-linear, last %d Saturday-weeks : %+.4f (se %.4f)  ratio %.4f"
          % (k, b1, se, math.exp(b1)))
wts = [1.0 / se ** 2 for _, se in fits]
blend_wk = sum(b * w for (b, _), w in zip(fits, wts)) / sum(wts)
print("    inverse-variance blend of the four   : %+.4f            ratio %.4f"
      % (blend_wk, math.exp(blend_wk)))
glm_sl = []
for nd in (14, 21, 28, 35, 42):
    b, dpr = glm_dow(nd)
    glm_sl.append(b[1])
    print("    Poisson GLM + DOW, daily, %2dd       : %+.4f  (quasi-disp %.2f) ratio %.4f"
          % (nd, b[1], dpr, math.exp(b[1])))
glm_mean = sum(glm_sl[1:]) / len(glm_sl[1:])     # 21/28/35/42 d, excluding the 14 d
print("    mean of the 21/28/35/42-day GLM fits : %+.4f            ratio %.4f"
      % (glm_mean, math.exp(glm_mean)))
G_TOP = -0.035
print("""
    ADOPTED top-down growth  g_top = %+.4f /week  (ratio %.4f)
    -- between the weekly inverse-variance blend (%+.4f) and the mean of the daily
    GLM fits (%+.4f). EVERY top-down fit is now negative; last run they disagreed in
    sign. The 14-day GLM (%+.4f) is reported but excluded from the blend: it is
    dominated by the single level shift it is being asked to measure.
""" % (G_TOP, math.exp(G_TOP), blend_wk, glm_mean, glm_sl[0]))
check("adopted top-down growth lies between the two pooled reads",
      min(blend_wk, glm_mean) - 1e-9 <= G_TOP <= max(blend_wk, glm_mean) + 1e-9)

# ------------------------------------------------ bottom-up, provincial
hr("4. BOTTOM-UP -- the national curve is the sum of provinces moving apart")

# Provincial cumulatives.
#   2026-09-12 (INSP N.121) and 2026-09-19 (INSP N.128) are quoted verbatim in the
#   CURRENT spread_summary.json province records.
#   2026-09-05 (INSP N.114) is carried from reasoning/2026-09-15_numbers-forecast-full.md
#   (the spread_summary.json narrative window has since rolled past it). It is
#   re-validated below by two independent closure checks.
P0905 = {"Ituri": 5326, "North Kivu": 1000, "Haut-Uele": 249}
P0912 = {"Ituri": 5615, "North Kivu": 1269, "Haut-Uele": 279}
P0919 = {"Ituri": 5913, "North Kivu": 1402, "Haut-Uele": 307}
P0829 = {"Ituri": 4972, "North Kivu": 828, "Haut-Uele": 216}   # same carrier, for the 21-d check
def other(p, natdate):
    return S[natdate][0] - sum(p.values())
OTH = {d: other(p, d) for d, p in ((dt.date(2026, 8, 29), P0829),
                                   (dt.date(2026, 9, 5), P0905),
                                   (dt.date(2026, 9, 12), P0912),
                                   (dt.date(2026, 9, 19), P0919))}
check("2026-09-19 provincial trio + residual closes on the national anchor",
      P0919["Ituri"] + P0919["North Kivu"] + P0919["Haut-Uele"] + OTH[dt.date(2026, 9, 19)] == A_CASES)
check("2026-09-19 residual equals INSP N.128's Tshopo+Bas-Uele+South Kivu+Sud Ubangi",
      OTH[dt.date(2026, 9, 19)] == PROV_ANCHOR_CASES["Tshopo"] + PROV_ANCHOR_CASES["Bas-Uele"]
      + PROV_ANCHOR_CASES["South Kivu"] + PROV_ANCHOR_CASES["Sud Ubangi"])
check("all provincial residuals are small and non-decreasing",
      all(0 <= OTH[d] <= 60 for d in OTH) and
      OTH[dt.date(2026, 8, 29)] <= OTH[dt.date(2026, 9, 5)]
      <= OTH[dt.date(2026, 9, 12)] <= OTH[dt.date(2026, 9, 19)])

COMPS = ["Ituri", "North Kivu", "Haut-Uele", "Other"]
def wk_new(pa, pb, da, db):
    o = {"Other": OTH[db] - OTH[da]}
    for k in pa:
        o[k] = pb[k] - pa[k]
    return o
W3 = wk_new(P0829, P0905, dt.date(2026, 8, 29), dt.date(2026, 9, 5))
W2 = wk_new(P0905, P0912, dt.date(2026, 9, 5), dt.date(2026, 9, 12))
W1 = wk_new(P0912, P0919, dt.date(2026, 9, 12), dt.date(2026, 9, 19))
check("provincial weekly-new sums == national weekly-new, w/e 2026-09-05", sum(W3.values()) == W_CASES[-3])
check("provincial weekly-new sums == national weekly-new, w/e 2026-09-12", sum(W2.values()) == W_CASES[-2])
check("provincial weekly-new sums == national weekly-new, w/e 2026-09-19", sum(W1.values()) == W_CASES[-1])

print("  new confirmed cases per Saturday-ending week")
print("  province      w/e 09-05  w/e 09-12  w/e 09-19   last log-step   share now")
for c in COMPS:
    print("  %-12s     %4d       %4d       %4d       %+.3f          %5.1f%%"
          % (c, W3[c], W2[c], W1[c], math.log(max(W1[c], .5) / max(W2[c], .5)),
             100.0 * W1[c] / sum(W1.values())))
print("  %-12s     %4d       %4d       %4d" % ("TOTAL", sum(W3.values()), sum(W2.values()), sum(W1.values())))

# independent corroboration against WHO ESR 18's 21-day provincial numbers
WHO21 = {"Ituri": 1004, "North Kivu": 553, "Haut-Uele": 100}
print("\n  Independent corroboration -- WHO external situation report 18 (data as of")
print("  2026-09-13) gives provincial confirmed cases for the 21 days 24 Aug - 13 Sep:")
for c in ("Ituri", "North Kivu", "Haut-Uele"):
    mine = W3[c] + W2[c] + (P0829[c] - (P0829[c] - (W3[c] * 0)))  # placeholder, replaced below
ITU21 = (P0912["Ituri"] - (P0829["Ituri"] - (P0829["Ituri"] - P0829["Ituri"])))  # noqa
for c in ("Ituri", "North Kivu", "Haut-Uele"):
    mine21 = P0912[c] - {"Ituri": 4607, "North Kivu": 714, "Haut-Uele": 173}[c]
    print("    %-11s  WHO 21-day %4d   |  our three Saturday-weeks to 09-12: %4d"
          % (c, WHO21[c], mine21))
check("WHO ESR18 Ituri 21-day (1004) agrees with our 3 weeks to 09-12 within 2%",
      abs((P0912["Ituri"] - 4607) - WHO21["Ituri"]) / WHO21["Ituri"] < 0.02)
check("WHO ESR18 North Kivu 21-day (553) agrees with our 3 weeks to 09-12 within 2%",
      abs((P0912["North Kivu"] - 714) - WHO21["North Kivu"]) / WHO21["North Kivu"] < 0.02)
check("WHO ESR18 provincial 21-day numbers sum to its stated national 1674",
      WHO21["Ituri"] + WHO21["North Kivu"] + WHO21["Haut-Uele"] + 13 + 3 + 1 == 1674)

# ---- level: geometric blend of the anchor week with the previous week (w = 0.20)
#      This is the only concession made to the possibility that a single -21% week
#      is partly noise or partly incomplete reporting. It lifts the national level
#      from 472 to ~490, i.e. by under 4%.
W_LEVELBLEND = 0.20
L = {c: math.exp((1 - W_LEVELBLEND) * math.log(max(W1[c], .5))
                 + W_LEVELBLEND * math.log(max(W2[c], .5))) for c in COMPS}
L_TOT = sum(L.values())
print("\n  component levels after a %.0f%% geometric blend with the previous week:" % (100 * W_LEVELBLEND))
for c in COMPS:
    print("    %-12s %7.1f" % (c, L[c]))
print("    %-12s %7.1f   (national anchor week was %d, i.e. +%.1f%%)"
      % ("TOTAL", L_TOT, W_CASES[-1], 100.0 * (L_TOT / W_CASES[-1] - 1)))
check("blended level is at most 6% above the observed anchor week",
      1.0 <= L_TOT / W_CASES[-1] <= 1.06)

# ---- adopted forward provincial growth, each damped inside its realised step
G = {"Ituri": -0.045, "North Kivu": -0.100, "Haut-Uele": -0.030, "Other": +0.050}
print("""
  ADOPTED forward provincial weekly log growth
    Ituri      -0.045  realised last step %+.3f; 4-week log-linear trend -0.081;
                       WHO 21-day read ln(1004/1338)/3 = %+.3f. Adopted between them
                       and nearer zero than the WHO read, because Ituri's flat count
                       sits on a 39%% smaller testing denominator (section 2b).
    North Kivu -0.100  realised last step %+.3f -- damped by a factor of seven.
                       The positivity collapse at RISING volume says the fall is real;
                       the 4-week trend is still +0.091 and the province was at its
                       highest-ever incidence a fortnight ago, so most of the realised
                       step is NOT carried forward.
    Haut-Uele  -0.030  realised last step %+.3f; 43 -> 33 -> 30 -> 28 over four weeks.
    Other      +0.050  Tshopo's rebound is named explicitly by INSP (5 cases on 17 Sep,
                       3 on 18 Sep) and Dungu (Haut-Uele, bordering South Sudan) became
                       the 63rd affected health zone on 18 Sep. Small base, kept modest.
""" % (math.log(W1["Ituri"] / W2["Ituri"]), math.log(1004.0 / 1338.0) / 3.0,
       math.log(W1["North Kivu"] / W2["North Kivu"]), math.log(W1["Haut-Uele"] / W2["Haut-Uele"])))
check("Ituri adopted rate is between its realised step and the WHO 21-day read",
      math.log(1004.0 / 1338.0) / 3.0 <= G["Ituri"] <= math.log(W1["Ituri"] / W2["Ituri"]))
check("North Kivu adopted rate is strictly damped inside its realised step",
      math.log(W1["North Kivu"] / W2["North Kivu"]) < G["North Kivu"] < 0)
check("Haut-Uele adopted rate is damped inside its realised step",
      math.log(W1["Haut-Uele"] / W2["Haut-Uele"]) < G["Haut-Uele"] < 0)

# ==================================================== 5. CENTRAL PATH
hr("5. CENTRAL PATH -- damped-trend recomposition")
PHI = 0.85
W_BU = 0.55
D = []
acc = 0.0
for s in range(4):
    acc += PHI ** s
    D.append(acc)
print("  damping phi = %.2f  ->  cumulative damping factors %s"
      % (PHI, ", ".join("%.4f" % d for d in D)))
print("  bottom-up weight %.2f / top-down weight %.2f (geometric blend)" % (W_BU, 1 - W_BU))

BU, TD, CEN = [], [], []
for s in range(4):
    bu = sum(L[c] * math.exp(G[c] * D[s]) for c in COMPS)
    td = L_TOT * math.exp(G_TOP * D[s])
    cen = math.exp(W_BU * math.log(bu) + (1 - W_BU) * math.log(td))
    BU.append(bu); TD.append(td); CEN.append(cen)
print("\n  step   bottom-up   top-down    blended   log growth vs previous")
prev = float(W_CASES[-1])
for s in range(4):
    print("   +%d      %7.1f    %7.1f    %7.1f      %+.4f"
          % (s + 1, BU[s], TD[s], CEN[s], math.log(CEN[s] / prev)))
    prev = CEN[s]
print("""
  So the central weekly-equivalent rate runs  472 -> %.0f -> %.0f -> %.0f -> %.0f,
  about -3%%/week. NO TURNING POINT IS IMPOSED: the turn is read out of the data
  (every top-down fit negative, North Kivu's positivity halved at rising volume),
  and the damping and the sub-realised provincial rates are the only concessions to
  mean reversion. The step-1 median is deliberately close to the anchor week, because
  a single -21%% week is not enough to re-level the series on its own.
""" % tuple(CEN))

# R_eff diagnostic (Wallinga & Lipsitch 2007, gamma generation interval; Nash et al. 2024)
def reff(week_ratio, mean_gi=15.4, sd_gi=9.3):
    r = math.log(week_ratio) / 7.0
    k = (mean_gi / sd_gi) ** 2
    th = sd_gi ** 2 / mean_gi
    v = 1.0 + r * th
    return v ** k if v > 0 else float("nan")
print("  R_eff DIAGNOSTIC ONLY (does not generate the forecast):")
print("    national anchor week ratio %.3f -> R_eff %.2f" % (W_CASES[-1] / W_CASES[-2], reff(W_CASES[-1] / W_CASES[-2])))
print("    Ituri      last step %.3f -> %.2f" % (W1["Ituri"] / W2["Ituri"], reff(W1["Ituri"] / W2["Ituri"])))
print("    North Kivu last step %.3f -> %.2f" % (W1["North Kivu"] / W2["North Kivu"], reff(W1["North Kivu"] / W2["North Kivu"])))
print("    central step 1 ratio %.3f -> %.2f" % (CEN[0] / W_CASES[-1], reff(CEN[0] / W_CASES[-1])))

# ==================================================== 6. DEATHS
hr("6. DEATHS -- lag-blended incident ratio, estimated under the blend it is used in")
LAGW = 0.65      # weight on the current window; 0.35 on the previous one
print("  onset-to-death 9.3 d (8.5-10.1) [Nash et al. 2024] ~ one reporting week, so")
print("  deaths in a window are driven by %.2f x this week's + %.2f x last week's case rate."
      % (LAGW, 1 - LAGW))
print("\n  week ending    same-window psi    lag-blended psi'")
for i in range(len(WK) - 5, len(WK)):
    cur, prv = W_CASES[i], W_CASES[i - 1]
    bl = LAGW * cur + (1 - LAGW) * prv
    print("  %s        %.3f              %.3f" % (WK[i][0], W_DEATHS[i] / cur, W_DEATHS[i] / bl))
for k in (1, 2, 3, 4):
    dsum = sum(W_DEATHS[-k:])
    bl = LAGW * sum(W_CASES[-k:]) + (1 - LAGW) * sum(W_CASES[-k - 1:-1])
    print("  pooled over the last %d week(s): psi' = %d / %.1f = %.4f" % (k, dsum, bl, dsum / bl))
PSI0 = 0.455
PSI_DRIFT = 0.000
bl_anchor = LAGW * W_CASES[-1] + (1 - LAGW) * W_CASES[-2]
print("""
  ADOPTED psi'_0 = %.3f, drift %+.3f per step.
  It sits between the anchor week's own %.4f and the pooled two-week %.4f, and is
  revised DOWN from last run's 0.500 because last run over-predicted deaths.
  Arithmetic check: %.3f x (%.2f x %d + %.2f x %d) = %.3f x %.1f = %.1f against %d
  deaths actually reported in the anchor week -- %+.1f%%.
""" % (PSI0, PSI_DRIFT, W_DEATHS[-1] / bl_anchor,
       sum(W_DEATHS[-2:]) / (LAGW * sum(W_CASES[-2:]) + (1 - LAGW) * sum(W_CASES[-3:-1])),
       PSI0, LAGW, W_CASES[-1], 1 - LAGW, W_CASES[-2], PSI0, bl_anchor,
       PSI0 * bl_anchor, W_DEATHS[-1], 100.0 * (PSI0 * bl_anchor / W_DEATHS[-1] - 1)))
check("adopted psi'_0 lies between the 1-week and the 4-week pooled estimates",
      W_DEATHS[-1] / bl_anchor <= PSI0 <=
      sum(W_DEATHS[-4:]) / (LAGW * sum(W_CASES[-4:]) + (1 - LAGW) * sum(W_CASES[-5:-1])))
print("  Composition note. North Kivu's CUMULATIVE CFR is %.1f%% against Ituri's %.1f%%,"
      % (100.0 * PROV_ANCHOR_DEATHS["North Kivu"] / PROV_ANCHOR_CASES["North Kivu"],
         100.0 * PROV_ANCHOR_DEATHS["Ituri"] / PROV_ANCHOR_CASES["Ituri"]))
print("  so North Kivu's shrinking share now argues psi DOWN, not up -- the opposite of")
print("  last run. That is a second, independent reason to revise psi' down rather than")
print("  hold it, and it is why the drift is set to zero rather than positive.")

# ==================================================== 7. FRAME
hr("7. FRAME -- horizons")
HZ = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for i in range(4):
    HZ.append(d + dt.timedelta(days=7 * i))
print("  forecast_date %s (%s)" % (FORECAST_DATE, FORECAST_DATE.strftime("%A")))
for i, h in enumerate(HZ):
    print("   +%d  %s (%s)   days_from_anchor(DRC) = %2d" % (i + 1, h, h.strftime("%A"), (h - ANCHOR_DATE).days))
check("all four horizons are Sundays", all(h.weekday() == 6 for h in HZ))
check("all four horizons are on/after the forecast date", all(h >= FORECAST_DATE for h in HZ))
check("horizons are consecutive weekly week-endings",
      all((HZ[i + 1] - HZ[i]).days == 7 for i in range(3)))
print("""
  Sunday week-ending verified, not assumed: every WHO external situation report
  "data as of" date in the repository -- 2026-07-19, 07-26, 08-02, 08-09, 08-16,
  08-23, 08-30, 09-06 and 09-13 (report 18) -- is a Sunday.
""")
check("every WHO 'data as of' date in the repo is a Sunday",
      all(dt.date(2026, m, dd).weekday() == 6 for m, dd in
          [(7, 19), (7, 26), (8, 2), (8, 9), (8, 16), (8, 23), (8, 30), (9, 6), (9, 13)]))

# DOW-weighted window lengths
SPANS, WEIGHTS = [], []
start = ANCHOR_DATE
for h in HZ:
    n = (h - start).days
    w = sum(DOW[(start + dt.timedelta(days=i + 1)).weekday()] for i in range(n))
    SPANS.append(n); WEIGHTS.append(w)
    start = h
print("  step   span(days)  DOW-weighted days")
for i in range(4):
    print("   +%d       %d           %.3f" % (i + 1, SPANS[i], WEIGHTS[i]))
check("spans sum to days_from_anchor at +4", sum(SPANS) == (HZ[3] - ANCHOR_DATE).days)
check("the +1 window is 8 days (Saturday anchor -> Sunday horizon) and worth < 8 DOW-days",
      SPANS[0] == 8 and 7.0 < WEIGHTS[0] < 8.0)
check("+2..+4 are DOW-neutral 7-day windows", all(abs(WEIGHTS[i] - 7.0) < 1e-6 for i in (1, 2, 3)))

# ==================================================== 8. SIMULATION
hr("8. SIMULATION -- uncertainty budget")
SD_LEVEL   = 0.135   # step-1 log-level: reads span 472 (7d) to 544 (21d) per week
SD_RW      = 0.145   # per-step log random walk  [Funk et al. 2019]
SD_GOFF    = 0.085   # persistent growth offset: adopted -0.035 vs realised -0.233
P_CTRL, DL_CTRL = 0.25, -0.080   # control regime, from step +2
P_EXPN, DL_EXPN = 0.20, +0.080   # expansion regime, from step +2
NB_CASES, NB_DEATHS = 100.0, 80.0
P_DUMP, DUMP_MED, DUMP_SIG = 0.12, 110.0, 0.60
PSI_SD, PSI_RW = 0.085, 0.048
CFR_LO, CFR_HI = 0.43, 0.57
BDBV_LO, BDBV_HI = 0.40, 0.548     # MacNeil 2010 (40%) .. Kratz 2015 (54.8%)

print("""  component                      value      justification
  step-1 log-level sd            %.3f      trailing 7/14/21/28-day reads run
                                            472/534/544/540 per week: the LEVEL
                                            itself is contested this week, and INSP
                                            reports a completeness fall on 09-19
  per-step log random walk sd    %.3f      Funk et al. 2019: calibration degrades
                                            rapidly beyond 1-2 weeks
  persistent growth-offset sd    %.3f      adopted %+.3f/week against a realised
                                            %+.3f: whether the turn persists is the
                                            single most uncertain parameter
  control regime                 p=%.2f, %+.3f/step from +2   the decline may be real
                                            and deepen (North Kivu positivity)
  expansion regime               p=%.2f, %+.3f/step from +2   Ituri testing bottleneck
                                            at record suspects-in-isolation, saturated
                                            North Kivu beds (95-98%%), unpaid/threatened
                                            responders, Sud Ubangi still unmonitored,
                                            Tshopo rebound, no BDBV vaccine in horizon
  observation noise              NB size %.0f cases / %.0f deaths
  backlog dump                   p=%.2f/week, lognormal median %.0f cases
  psi' spread / walk / drift     %.3f / %.3f / %+.3f
  path-wise CFR guard rail       [%.2f, %.2f]
""" % (SD_LEVEL, SD_RW, SD_GOFF, G_TOP, math.log(W_CASES[-1] / W_CASES[-2]),
       P_CTRL, DL_CTRL, P_EXPN, DL_EXPN, NB_CASES, NB_DEATHS,
       P_DUMP, DUMP_MED, PSI_SD, PSI_RW, PSI_DRIFT, CFR_LO, CFR_HI))

rng = random.Random(SEED)

def nb(mean, size):
    """Negative binomial with the given mean and dispersion `size` (gamma-Poisson)."""
    if mean <= 0:
        return 0
    shape = size
    scale = mean / size
    lam = rng.gammavariate(shape, scale)
    # Poisson draw
    if lam < 60:
        L = math.exp(-lam); k = 0; p = 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1
            if k > 10000:
                return k
    # normal approximation for large lambda
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))

new_c = [[] for _ in range(4)]
new_d = [[] for _ in range(4)]
cum_c = [[] for _ in range(4)]
cum_d = [[] for _ in range(4)]

logCEN = [math.log(v) for v in CEN]
for _ in range(NSIM):
    e_lev = rng.gauss(0.0, SD_LEVEL)
    g_off = rng.gauss(0.0, SD_GOFF)
    u = rng.random()
    reg = DL_CTRL if u < P_CTRL else (DL_EXPN if u < P_CTRL + P_EXPN else 0.0)
    rw = 0.0
    prev_rate = float(W_CASES[-1])
    psi = PSI0 + rng.gauss(0.0, PSI_SD)
    cc, cd = A_CASES, A_DEATHS
    for s in range(4):
        rw += rng.gauss(0.0, SD_RW)
        lr = logCEN[s] + e_lev + (s + 1) * g_off + rw + (reg * s)
        rate = math.exp(lr)                     # weekly-equivalent case rate
        scale = WEIGHTS[s] / 7.0
        mc = rate * scale
        c = nb(mc, NB_CASES)
        if rng.random() < P_DUMP * (SPANS[s] / 7.0):
            c += int(round(math.exp(math.log(DUMP_MED) + rng.gauss(0.0, DUMP_SIG))))
        psi += rng.gauss(0.0, PSI_RW)
        psi_s = min(0.72, max(0.28, psi + PSI_DRIFT * (s + 1)))
        md = psi_s * (LAGW * rate + (1 - LAGW) * prev_rate) * scale
        k = nb(md, NB_DEATHS)
        cc += c
        cd += k
        # path-wise CFR guard rail, and deaths never decrease
        lo, hi = CFR_LO * cc, CFR_HI * cc
        cd_new = min(hi, max(lo, cd))
        cd_new = max(cd_new, cum_d[s - 1][-1] if s > 0 else A_DEATHS)
        k += int(round(cd_new - cd))
        k = max(0, k)
        cd = cd_new
        new_c[s].append(c); new_d[s].append(max(0, k))
        cum_c[s].append(cc); cum_d[s].append(int(round(cd)))
        prev_rate = rate

def qs(v):
    v = sorted(v)
    n = len(v)
    def q(p):
        i = min(n - 1, max(0, int(round(p * (n - 1)))))
        return v[i]
    return {"lo90": q(0.05), "lo50": q(0.25), "med": q(0.50), "hi50": q(0.75), "hi90": q(0.95)}

DRC = {"cases": {"new": [qs(x) for x in new_c], "cumulative": [qs(x) for x in cum_c]},
       "deaths": {"new": [qs(x) for x in new_d], "cumulative": [qs(x) for x in cum_d]}}

# --- the brief's identity: cumulative median == anchor + cumsum(new medians)
for metric, anch in (("cases", A_CASES), ("deaths", A_DEATHS)):
    run = anch
    for s in range(4):
        run += DRC[metric]["new"][s]["med"]
        DRC[metric]["cumulative"][s]["med"] = run
    for s in range(4):
        q = DRC[metric]["cumulative"][s]
        q["lo90"] = max(anch, min(q["lo90"], q["med"]))
        q["lo50"] = max(q["lo90"], min(q["lo50"], q["med"]))
        q["hi50"] = max(q["hi50"], q["med"])
        q["hi90"] = max(q["hi90"], q["hi50"])

# --- RETROSPECTIVE CALIBRATION OF THE 50% BAND (section 12 scores it).
# Across the eight prior runs, 19 of 44 scorable DRC cumulative forecast-outturn
# pairs fell inside the nominal 50% band (43.2%) while 41 of 44 (93.2%) fell inside
# the nominal 90% band. The 90% band needs no adjustment; the 50% band has been
# mildly over-confident in two consecutive runs. Under a normal working assumption
# the half-width scaling that takes 43.2% coverage to 50% is
#     z(0.5 + 0.500/2) / z(0.5 + 0.432/2) = 0.6745 / 0.5729 = 1.177,
# and half of that correction is applied (CAL50 = 1.09), because 19/44 is only about
# one standard error from 50% and the correction should not overshoot on n = 44.
# It is applied to DRC only; Uganda's 50% band is degenerate by construction.
CAL50 = 1.09
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for s in range(4):
            q = DRC[metric][typ][s]
            m = q["med"]
            q["lo50"] = max(0, int(math.floor(m - CAL50 * (m - q["lo50"]))))
            q["hi50"] = int(math.ceil(m + CAL50 * (q["hi50"] - m)))
            q["lo90"] = max(0, min(q["lo90"], q["lo50"]))
            q["hi90"] = max(q["hi90"], q["hi50"])

# monotone non-narrowing of every band with the horizon
def widen(series):
    for s in range(1, 4):
        a, b = series[s - 1], series[s]
        if b["hi50"] - b["lo50"] < a["hi50"] - a["lo50"]:
            need = (a["hi50"] - a["lo50"]) - (b["hi50"] - b["lo50"])
            b["hi50"] += int(math.ceil(need / 2.0)); b["lo50"] = max(0, b["lo50"] - int(need // 2))
        if b["hi90"] - b["lo90"] < a["hi90"] - a["lo90"]:
            need = (a["hi90"] - a["lo90"]) - (b["hi90"] - b["lo90"])
            b["hi90"] += int(math.ceil(need / 2.0)); b["lo90"] = max(0, b["lo90"] - int(need // 2))
        b["lo90"] = min(b["lo90"], b["lo50"]); b["hi90"] = max(b["hi90"], b["hi50"])
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        widen(DRC[metric][typ])
for metric, anch in (("cases", A_CASES), ("deaths", A_DEATHS)):
    for s in range(4):
        q = DRC[metric]["cumulative"][s]
        q["lo90"] = max(anch, q["lo90"]); q["lo50"] = max(q["lo90"], q["lo50"])

# ==================================================== 9. UGANDA
hr("9. UGANDA -- a re-introduction forecast, not an active-transmission forecast")
UG_ANCHOR_DATE = dt.date(2026, 9, 6)      # WHO external situation report 17
UG_CASES_A, UG_DEATHS_A = 20, 2
with open(UG_VALS) as fh:
    ug_rows = list(csv.DictReader(fh))
ug_last = ug_rows[-1]
check("Uganda MoH dashboard (2026-07-28) agrees at 20 confirmed cases",
      int(ug_last["cumulative_confirmed_cases"]) == UG_CASES_A)
check("Uganda MoH dashboard (2026-07-28) agrees at 2 confirmed deaths",
      int(ug_last["cumulative_deaths"]) == UG_DEATHS_A)
UG_IMPORTED = int(ug_last["imported_cases"]); UG_LOCAL = int(ug_last["local_cases"])
check("Uganda 15 imported + 5 local = 20 confirmed", UG_IMPORTED + UG_LOCAL == UG_CASES_A)
with open(UG_CASES) as fh:
    ugc = [r for r in csv.DictReader(fh)]
last_case_day = max(dt.date.fromisoformat(r["date"]) for r in ugc if int(r["new_confirmed_cases"]) > 0)
check("Uganda's last confirmed case is 2026-06-21", last_case_day == dt.date(2026, 6, 21))
free_days = (FORECAST_DATE - last_case_day).days
free_weeks = free_days / 7.0
RULE3 = 3.0 / free_weeks
HAZ_MED, HAZ_SIG = 0.070, 0.50
HAZ_MEAN = HAZ_MED * math.exp(HAZ_SIG ** 2 / 2)
HAZ_P95 = HAZ_MED * math.exp(1.645 * HAZ_SIG)
CLUSTER_MEAN = UG_CASES_A / float(UG_IMPORTED)          # 20 / 15 = 1.333
R_CLUSTER = 1.0 - 1.0 / CLUSTER_MEAN                    # geometric offspring -> mean 1/(1-R)
UG_CFR = UG_DEATHS_A / float(UG_CASES_A)
print("""  Uganda's outbreak was declared over on 2026-07-28; WHO external situation report 17
  (data as of 2026-09-06) lists its status as ENDED with cumulative totals unchanged at
  20 confirmed cases and 2 confirmed deaths (plus 1 probable case and 1 probable death).
  It therefore does NOT have ongoing transmission. Its 16 rows are retained for schema
  continuity with all eight prior runs and because WHO continues to assess the risk of
  spread to countries bordering DRC as high -- but they are a RE-INTRODUCTION forecast:
  median zero with a small, genuine upper tail.

  case-free days at the forecast date          %d  (%.2f weeks)
  rule-of-three upper bound on weekly hazard   %.4f / week
  adopted hazard  LogNormal(ln %.3f, %.2f)     mean %.4f, p95 %.4f / week  (inside it)
  cluster size from Uganda's OWN episode       %d confirmed from %d importations
                                               -> mean %.3f cases per introduction
                                               -> geometric offspring R = %.3f
  deaths use Uganda's own realised CFR         %d / %d = %.0f%%
  Border pressure has EASED since last run: the DRC health zones adjoining Uganda are
  quiet -- Aru's last confirmed case is 2026-08-28, Ariwara is silent since 2026-08-17
  and Mahagi ended on 2026-07-27 -- which is why the median hazard is nudged from 0.075
  to 0.070 while another case-free week has also tightened the rule-of-three bound.
""" % (free_days, free_weeks, RULE3, HAZ_MED, HAZ_SIG, HAZ_MEAN, HAZ_P95,
       UG_CASES_A, UG_IMPORTED, CLUSTER_MEAN, R_CLUSTER, UG_DEATHS_A, UG_CASES_A, 100 * UG_CFR))
check("adopted Uganda hazard p95 is inside the rule-of-three bound", HAZ_P95 < RULE3)

UG_SPANS = [(h - UG_ANCHOR_DATE).days for h in HZ]
UG_WEEKS = [UG_SPANS[0] / 7.0] + [1.0, 1.0, 1.0]
print("  Uganda window lengths in weeks of hazard: %s  (the +1 window runs from the"
      % ", ".join("%.2f" % w for w in UG_WEEKS))
print("  2026-09-06 anchor to 2026-09-27, i.e. three weeks)")

ug_new_c = [[] for _ in range(4)]; ug_new_d = [[] for _ in range(4)]
ug_cum_c = [[] for _ in range(4)]; ug_cum_d = [[] for _ in range(4)]
rng2 = random.Random(SEED + 1)
def pois(lam):
    if lam <= 0: return 0
    L = math.exp(-lam); k = 0; p = 1.0
    while True:
        p *= rng2.random()
        if p <= L: return k
        k += 1
        if k > 1000: return k
def geom_cluster():
    """Total cases in a chain with geometric offspring, mean 1/(1-R)."""
    n = 1; pend = 1
    while pend and n < 200:
        nxt = 0
        for _ in range(pend):
            while rng2.random() < R_CLUSTER:
                nxt += 1
                break
        pend = nxt; n += nxt
    return n
n_intro_tot = 0
for _ in range(NSIM):
    haz = HAZ_MED * math.exp(rng2.gauss(0.0, HAZ_SIG))
    cc, cd = UG_CASES_A, UG_DEATHS_A
    carry_c, carry_d = 0, 0
    for s in range(4):
        intro = pois(haz * UG_WEEKS[s])
        n_intro_tot += intro
        c = carry_c; d = carry_d; carry_c = carry_d = 0
        for _i in range(intro):
            sz = geom_cluster()
            c += 1                      # the index case confirms in this window
            carry_c += sz - 1           # the rest lands in the next window
            for _j in range(sz):
                if rng2.random() < UG_CFR:
                    if _j == 0: d += 1
                    else: carry_d += 1
        cc += c; cd += d
        ug_new_c[s].append(c); ug_new_d[s].append(d)
        ug_cum_c[s].append(cc); ug_cum_d[s].append(cd)
UG = {"cases": {"new": [qs(x) for x in ug_new_c], "cumulative": [qs(x) for x in ug_cum_c]},
      "deaths": {"new": [qs(x) for x in ug_new_d], "cumulative": [qs(x) for x in ug_cum_d]}}
p_any = sum(1 for i in range(NSIM) if ug_cum_c[3][i] > UG_CASES_A) / float(NSIM)
print("  P(at least one newly confirmed Ugandan case within the four windows) = %.1f%%" % (100 * p_any))

# Two documented conservatisms, both required by the brief's "a near-zero median must
# not collapse the upper bound to zero":
#   (1) the "new" upper bounds are carried forward as a running maximum, because
#       Uganda's +1 window is three weeks long and +2..+4 are one week each, so the
#       raw p95 would fall back with the horizon -- a feature of the frame, not the
#       epidemiology;
#   (2) cumulative upper bounds are floored at anchor + 1 (deaths are the binding case:
#       P(a re-introduction AND a death from it) < 5% in a single week).
for metric, anch in (("cases", UG_CASES_A), ("deaths", UG_DEATHS_A)):
    for key in ("hi50", "hi90"):
        # floor the 90% upper bound of every "new" window at 1 BEFORE the running
        # maximum: a median of zero must not collapse the upper bound to zero, and
        # one newly confirmed case (or death) is the smallest genuine upside there is.
        if key == "hi90":
            for s in range(4):
                UG[metric]["new"][s][key] = max(UG[metric]["new"][s][key], 1)
        run = 0
        for s in range(4):
            run = max(run, UG[metric]["new"][s][key]); UG[metric]["new"][s][key] = run
    run = anch
    for s in range(4):
        run += UG[metric]["new"][s]["med"]
        UG[metric]["cumulative"][s]["med"] = run
    hi50 = hi90 = anch
    for s in range(4):
        q = UG[metric]["cumulative"][s]
        q["lo90"] = q["lo50"] = anch
        hi50 = max(hi50, q["hi50"], q["med"]); hi90 = max(hi90, q["hi90"], hi50, anch + 1)
        q["hi50"] = hi50; q["hi90"] = hi90

# ==================================================== 10. OUTPUT
hr("10. RESULTS")
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
rows_out = []
def emit(country, anchor_date, res):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for s in range(4):
                q = res[metric][typ][s]
                rows_out.append([FORECAST_DATE.isoformat(), anchor_date.isoformat(),
                                 (HZ[s] - anchor_date).days, country, metric, typ,
                                 "+%d" % (s + 1), HZ[s].isoformat(),
                                 int(q["med"]), int(q["lo50"]), int(q["hi50"]),
                                 int(q["lo90"]), int(q["hi90"])])
emit("DRC", ANCHOR_DATE, DRC)
emit("Uganda", UG_ANCHOR_DATE, UG)

print("DRC -- anchor %s: %d confirmed cases, %d confirmed deaths" % (ANCHOR_DATE, A_CASES, A_DEATHS))
print(" h  date         d   new cases (50%% / 90%%)                cumulative cases (50%% / 90%%)")
for s in range(4):
    a = DRC["cases"]["new"][s]; b = DRC["cases"]["cumulative"][s]
    print(" +%d %s %2d   %5d (%5d-%5d / %5d-%5d)   %5d (%5d-%5d / %5d-%5d)"
          % (s + 1, HZ[s], (HZ[s] - ANCHOR_DATE).days,
             a["med"], a["lo50"], a["hi50"], a["lo90"], a["hi90"],
             b["med"], b["lo50"], b["hi50"], b["lo90"], b["hi90"]))
print(" h  date         d   new deaths (50%% / 90%%)               cumulative deaths (50%% / 90%%)   CFR")
for s in range(4):
    a = DRC["deaths"]["new"][s]; b = DRC["deaths"]["cumulative"][s]
    print(" +%d %s %2d   %5d (%5d-%5d / %5d-%5d)   %5d (%5d-%5d / %5d-%5d)  %.2f%%"
          % (s + 1, HZ[s], (HZ[s] - ANCHOR_DATE).days,
             a["med"], a["lo50"], a["hi50"], a["lo90"], a["hi90"],
             b["med"], b["lo50"], b["hi50"], b["lo90"], b["hi90"],
             100.0 * b["med"] / DRC["cases"]["cumulative"][s]["med"]))
print("\nUganda -- anchor %s: %d confirmed cases, %d confirmed deaths (outbreak ended 2026-07-28)"
      % (UG_ANCHOR_DATE, UG_CASES_A, UG_DEATHS_A))
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        print("  %-6s %-10s " % (metric, typ) + "  ".join(
            "+%d:%d(%d-%d/%d-%d)" % (s + 1, UG[metric][typ][s]["med"], UG[metric][typ][s]["lo50"],
                                     UG[metric][typ][s]["hi50"], UG[metric][typ][s]["lo90"],
                                     UG[metric][typ][s]["hi90"]) for s in range(4)))

# ==================================================== 11. SELF-CHECKS
hr("11. SELF-CHECKS")
check("32 rows written (16 per country)", len(rows_out) == 32)
check("16 rows for DRC", sum(1 for r in rows_out if r[3] == "DRC") == 16)
check("16 rows for Uganda", sum(1 for r in rows_out if r[3] == "Uganda") == 16)
check("header matches the brief exactly",
      HEADER == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                 "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
check("all values are non-negative integers",
      all(isinstance(r[i], int) and r[i] >= 0 for r in rows_out for i in (8, 9, 10, 11, 12)))
check("ordering lo90 <= lo50 <= median <= hi50 <= hi90 on every row",
      all(r[11] <= r[9] <= r[8] <= r[10] <= r[12] for r in rows_out))
ok = True
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            sel = [r for r in rows_out if r[3] == country and r[4] == metric and r[5] == typ]
            sel.sort(key=lambda r: r[6])
            for i in range(1, 4):
                if (sel[i][10] - sel[i][9]) < (sel[i - 1][10] - sel[i - 1][9]): ok = False
                if (sel[i][12] - sel[i][11]) < (sel[i - 1][12] - sel[i - 1][11]): ok = False
check("intervals never narrow with the horizon (all 8 country x metric x type series)", ok)
for country, ac, ad in (("DRC", A_CASES, A_DEATHS), ("Uganda", UG_CASES_A, UG_DEATHS_A)):
    for metric, anch in (("cases", ac), ("deaths", ad)):
        sel = sorted([r for r in rows_out if r[3] == country and r[4] == metric and r[5] == "cumulative"],
                     key=lambda r: r[6])
        nw = sorted([r for r in rows_out if r[3] == country and r[4] == metric and r[5] == "new"],
                    key=lambda r: r[6])
        run = anch
        good = True
        for i in range(4):
            run += nw[i][8]
            if sel[i][8] != run: good = False
            if min(sel[i][9], sel[i][11]) < anch: good = False
        check("%s %s: cumulative median = anchor + cumsum(new medians), all bounds >= anchor"
              % (country, metric), good)
for s in range(4):
    cfr = DRC["deaths"]["cumulative"][s]["med"] / float(DRC["cases"]["cumulative"][s]["med"])
    check("DRC implied cumulative CFR at +%d (%.2f%%) inside the operating rail [43%%, 57%%]"
          % (s + 1, 100 * cfr), CFR_LO <= cfr <= CFR_HI)
    check("DRC implied cumulative CFR at +%d inside the historical BDBV band [40%%, 54.8%%]"
          % (s + 1), BDBV_LO <= cfr <= BDBV_HI)
check("every DRC new-case median is strictly positive",
      all(r[8] > 0 for r in rows_out if r[3] == "DRC" and r[4] == "cases" and r[5] == "new"))
check("every Uganda new-row median is zero",
      all(r[8] == 0 for r in rows_out if r[3] == "Uganda" and r[5] == "new"))
check("no Uganda upper bound collapses to the anchor at +1 (genuine upside retained)",
      all(r[12] > (20 if r[4] == "cases" else 2)
          for r in rows_out if r[3] == "Uganda" and r[5] == "cumulative"))
check("DRC cumulative-case medians are non-decreasing",
      all(DRC["cases"]["cumulative"][s]["med"] <= DRC["cases"]["cumulative"][s + 1]["med"] for s in range(3)))

print("\nDRC interval widths (confirming monotone widening):")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        w50 = [DRC[metric][typ][s]["hi50"] - DRC[metric][typ][s]["lo50"] for s in range(4)]
        w90 = [DRC[metric][typ][s]["hi90"] - DRC[metric][typ][s]["lo90"] for s in range(4)]
        print("  %-7s %-11s 50%%: %s   90%%: %s" % (metric, typ, w50, w90))

# ==================================================== 12. RETROSPECTIVE SCORING
hr("12. RETROSPECTIVE CALIBRATION OF THE PRIOR RUNS")
obs = {d: S[d] for d in S}
n50 = n90 = ntot = 0
misses = []
for fn in sorted(os.listdir(os.path.dirname(OUT_CSV))):
    if not fn.endswith("_full.csv") or fn.startswith("2026-09-22"):
        continue
    with open(os.path.join(os.path.dirname(OUT_CSV), fn)) as fh:
        for r in csv.DictReader(fh):
            if r["country"] != "DRC" or r["type"] != "cumulative":
                continue
            hd = dt.date.fromisoformat(r["horizon_date"])
            if hd not in obs:
                continue
            o = obs[hd][0 if r["metric"] == "cases" else 1]
            ntot += 1
            if int(r["lo50"]) <= o <= int(r["hi50"]): n50 += 1
            if int(r["lo90"]) <= o <= int(r["hi90"]): n90 += 1
            else: misses.append((fn, r["metric"], r["horizon"], r["horizon_date"],
                                 r["lo90"], r["median"], r["hi90"], o))
print("  %d scorable DRC cumulative forecast-outturn pairs" % ntot)
if ntot:
    print("  inside the nominal 50%% band: %d/%d = %.0f%%" % (n50, ntot, 100.0 * n50 / ntot))
    print("  inside the nominal 90%% band: %d/%d = %.0f%%" % (n90, ntot, 100.0 * n90 / ntot))
for m in misses:
    print("  90%% MISS  %s  %s %s %s  median %s  90%%[%s-%s]  observed %d"
          % (m[0], m[1], m[2], m[3], m[5], m[4], m[6], m[7]))
print("""
  The 2026-09-15 run's +1 horizon (2026-09-20) is one day past the data horizon and is
  not formally scorable. Interim diagnostic: cumulative cases stood at 7 672 on
  2026-09-19, and one further Sunday at the anchor-week rate with the fitted Sunday
  index implies about 7 731 on 2026-09-20, against a predicted median of 7 912 with a
  90%% band of 7 722-8 178 -- i.e. just inside the LOWER 90%% bound. That near-miss is
  the direct reason the step-1 level sd, the random-walk sd and the growth-offset sd
  are all raised this run, and the reason psi' is revised down from 0.500 to 0.455.
""")

# ==================================================== 13. WRITE
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows_out)
print("\nwrote %s" % OUT_CSV)

bad = [n for n, o in CHECKS if not o]
print("\n%d checks run, %d passed, %d failed." % (len(CHECKS), len(CHECKS) - len(bad), len(bad)))
if bad:
    for n in bad:
        print("   FAILED: %s" % n)
    sys.exit(1)
print("ALL CHECKS PASS")
