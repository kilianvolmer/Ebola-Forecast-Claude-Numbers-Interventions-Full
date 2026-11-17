#!/usr/bin/env python3.13
# =====================================================================================
#  UNDERREPORTING NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-11-17   anchor 2026-11-14   information cutoff 2026-11-17
#
#  Estimand: of all TRUE BDBV cases (by symptom onset) and deaths (by date of death)
#  in DRC up to anchor_date, whether or not they were ever tested, the fraction EVER
#  reported as a confirmed case / confirmed death - INCLUDING reports that arrive
#  after the anchor.  Reports that merely arrive late are NOT underreporting here;
#  they belong to the separate late-reporting / nowcast-delay task.  Section 7's
#  backfill credit is the single step that keeps the two estimands disjoint.
#
#  Run:  python3.13 reasoning/code/2026-11-17_underreporting_model.py
#  Deterministic (numpy default_rng, seed 20261117, 600 000 draws; numpy only - this
#  container has no scipy, and `python3` has no numpy).  Re-running rewrites a
#  byte-identical CSV.
#
#  IN-REPO SOURCES (every current-outbreak figure below traces to one of these)
#    data/processed/DRC_numerical_data_daily.csv            national cumulative series
#    data/processed/DRC_numerical_data_daily_metadata.json  source-conflict record
#    data/spread-summaries/spread_summary.json              INSP sitreps n.178-184,
#                                                           WHO ext. sitrep 25
#    data/npi-summaries/npi_summary.json                    burial / swab / alert /
#                                                           laboratory / ring pillars
#    data/context-summaries/context_summary.json            contact follow-up, WHO
#                                                           weekly community-death
#                                                           split, security, strikes
#
#  WEB SOURCES (background / method only, all population-level; URLs + dates in the
#  reasoning file reasoning/2026-11-17_underreporting-full.md)
#    Izudi & Bajunirwe, J Infect Public Health 2024;17(1):25-34  (BDBV pooled CFR 32.8%)
#    Nishiura et al., PLoS ONE 2009;4(8):e6852                   (CFR delay adjustment)
#    epiverse-trace `cfr` vignette                               (denominator correction)
#    Polonsky et al., Emerg Infect Dis 2021;27(12):3063-72       (capture-recapture)
#    Kratz et al., PLoS ONE 2015;10(6):e0129333                  (2012 Isiro BDBV)
#    MacNeil et al., Emerg Infect Dis 2010;16(12):1969-72        (2007 Uganda BDBV)
#    CDC MMWR 75(35) 10 Sep 2026 and 75(37) 24 Sep 2026          (ascertainment context)
#    Africa CDC / INRB / Imperial (Aug 2026), WHO (Jul 2026), BlueDot, ECDC, Imperial
#                                                                (external anchors)
#    Gignoux 2015, Dalziel 2018, Meltzer 2014, Richardson 2016   (historical analogues)
# =====================================================================================
import csv
import datetime as dt
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

FORECAST_DATE = "2026-11-17"
ANCHOR_DATE = "2026-11-14"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

NDRAW = 600_000
RNG = np.random.default_rng(20261117)
RNG_FIT = np.random.default_rng(777)


def hdr(t):
    print("\n" + "=" * 86 + f"\n{t}\n" + "=" * 86)


# =====================================================================================
# 1.  ANCHOR - read and assert the in-repo national cumulative series
# =====================================================================================
hdr("1.  ANCHOR (data/processed/DRC_numerical_data_daily.csv)")

CSV_PATH = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
RAW = {}
with open(CSV_PATH) as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        RAW[r["date"]] = (r["national_cumulative_confirmed_cases"],
                          r["national_cumulative_confirmed_deaths"],
                          r["national_cumulative_recovered_cases"],
                          r["national_suspected_cases_in_isolation"])

# raw-cell assertions: the anchor, its neighbours, the previous anchor, the 2 Aug cell
# used by rho's cumulative-consistent leg, and the 30 Oct cell that fixes the series on
# the UNHARMONISED track.
assert RAW["2026-11-14"] == ("11376", "5568", "3083", "1681"), RAW["2026-11-14"]
assert RAW["2026-11-13"] == ("11316", "5532", "3069", "1055")
assert RAW["2026-11-08"] == ("10990", "5354", "2951", "966")
assert RAW["2026-11-07"] == ("10920", "5323", "2940", "1010")   # previous anchor
assert RAW["2026-11-06"][0] == "10878"                           # documented conflict
assert RAW["2026-10-30"][1] == "5058"                            # unharmonised track
assert RAW["2026-08-02"][1] == "1707"                            # rho leg
assert max(RAW) == ANCHOR_DATE, f"a later row exists: {max(RAW)}"
assert "2026-11-02" not in RAW, "a row for 2026-11-02 unexpectedly exists"

ANCHOR_CASES = int(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = int(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])
PREV_CASES, PREV_DEATHS = 10920, 5323            # previous anchor 2026-11-07
DEATHS_2AUG = int(RAW["2026-08-02"][1])

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
UNRESOLVED = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}:  {ANCHOR_CASES} confirmed cases, {ANCHOR_DEATHS} confirmed deaths")
print(f"crude confirmed CFR            {ANCHOR_DEATHS}/{ANCHOR_CASES} = {CRUDE_CFR:.5%}  (prev anchor {PREV_DEATHS/PREV_CASES:.5%})")
print(f"recovered {ANCHOR_RECOV}  (+{ANCHOR_RECOV-2940} over 7 d = {(ANCHOR_RECOV-2940)/7:.2f}/day, prev 16.57/day)")
print(f"no recorded outcome           {UNRESOLVED} of {ANCHOR_CASES} = {UNRESOLVED/ANCHOR_CASES:.2%}  (prev 24.33%)")
print(f"resolved-outcome CFR          {RESOLVED_CFR:.4%}  (prev 64.42%)")

# repaired series used for the delay adjustment: 2026-10-07 / -08 cells are blank in the
# file; reconstructed from the itemised sitrep flows n.146 (59 cases / 37 deaths) and
# n.147 (58 / 33) off the published 2026-10-06 cell, and asserted onto the 10-09 cell.
SERIES = {d: (int(c), int(de)) for d, (c, de, _r, _i) in RAW.items() if c and de}
SERIES["2026-10-07"] = (8728 + 59, 4205 + 37)
SERIES["2026-10-08"] = (8787 + 58, 4242 + 33)
assert SERIES["2026-10-08"] == (8845, 4275)
assert SERIES["2026-10-09"] == (8845 + 69, 4275 + 40) == (8914, 4315)

# =====================================================================================
# 2.  ANCHOR PERIOD 8 - 14 November 2026 (INSP sitreps n.178 - 184, all seven days)
#     data/spread-summaries/spread_summary.json, entries DRC / Ituri / North Kivu /
#     Haut-Uele / Tshopo / Nord Ubangi;  laboratory totals from npi_summary entry 5 /
#     context_summary entry 265.
# =====================================================================================
hdr("2.  ANCHOR PERIOD 8 - 14 Nov 2026 (sitreps n.178-184)")

# day : (new cases, community deaths, CTE deaths, cum cases, cum deaths, samples, positives)
WINDOW = {
    "2026-11-08": (70, 22,  9, 10990, 5354, 614, 70),
    "2026-11-09": (52, 19, 14, 11042, 5387, 557, 52),
    "2026-11-10": (72, 30, 16, 11114, 5433, 603, 72),
    "2026-11-11": (83, 28, 10, 11197, 5471, 647, 83),
    "2026-11-12": (57, 19, 15, 11254, 5505, 602, 57),
    "2026-11-13": (62, 14, 13, 11316, 5532, 485, 62),
    "2026-11-14": (60, 14, 22, 11376, 5568, 634, 60),
}
W_CASES = sum(v[0] for v in WINDOW.values())
W_COMM = sum(v[1] for v in WINDOW.values())
W_CTE = sum(v[2] for v in WINDOW.values())
W_DEATHS = W_COMM + W_CTE
W_SAMPLES = sum(v[5] for v in WINDOW.values())
W_POS = sum(v[6] for v in WINDOW.values())

# every itemised flow reconciles EXACTLY with the published cumulative, and the
# laboratory positives reconcile with the confirmations - the cleanest window to date.
assert W_CASES == ANCHOR_CASES - PREV_CASES == 456
assert W_DEATHS == ANCHOR_DEATHS - PREV_DEATHS == 245
assert W_POS == W_CASES, "laboratory positives must equal new confirmations"
for d, v in WINDOW.items():
    assert (int(RAW[d][0]), int(RAW[d][1])) == (v[3], v[4]), d

print(f"itemised cases   {W_CASES} = cumulative movement {ANCHOR_CASES-PREV_CASES}  (EXACT)")
print(f"itemised deaths  {W_COMM} community + {W_CTE} CTE = {W_DEATHS} = movement {ANCHOR_DEATHS-PREV_DEATHS}  (EXACT)")
print(f"incidence        {W_CASES/7:.2f} cases/day   (prev 64.71, {100*(W_CASES/7/64.714-1):+.1f}%)")
print(f"deaths           {W_DEATHS/7:.2f} /day       (prev 31.43, {100*(W_DEATHS/7/31.4286-1):+.1f}%)")
print(f"incremental CFR  {W_DEATHS}/{W_CASES} = {W_DEATHS/W_CASES:.2%}  (prev 48.57%)")
print(f"community share of the window's confirmed deaths {W_COMM}/{W_DEATHS} = {W_COMM/W_DEATHS:.3%}  (prev 64.286%)")
print(f"post-mortem-only confirmations {W_COMM}/{W_CASES} = {W_COMM/W_CASES:.2%}  (prev 30.87%)")
print(f"intra-CTE deaths {W_CTE/7:.2f}/day (prev 10.83);  recoveries {(ANCHOR_RECOV-2940)/7:.2f}/day (prev 16.57)")
print(f"in-facility resolved lethality {W_CTE}/({W_CTE}+{ANCHOR_RECOV-2940}) = {W_CTE/(W_CTE+ANCHOR_RECOV-2940):.1%}  (prev 35.9%)")
print(f"laboratory       {W_SAMPLES/7:.1f} samples/day (prev 460.7, {100*(W_SAMPLES/7/460.67-1):+.1f}%); "
      f"positivity {W_POS}/{W_SAMPLES} = {W_POS/W_SAMPLES:.2%} (prev 13.71%)")

# ---- provincial increments over the window (sitreps n.178-184, per province) --------
# Ituri and Nord-Kivu daily (community, CTE) deaths; the two remaining provinces are
# taken as published totals.  The four province totals must sum to the national flow.
ITURI_DAILY = [(15, 4), (10, 5), (20, 7), (9, 3), (5, 12), (7, 6), (6, 12)]
NK_DAILY = [(6, 4), (8, 9), (9, 9), (17, 7), (13, 3), (5, 6), (8, 8)]
PROV_DEATH_INC = {
    "Ituri": sum(a + b for a, b in ITURI_DAILY),      # 3 594 -> 3 715
    "Nord-Kivu": sum(a + b for a, b in NK_DAILY),     # 1 478 -> 1 590
    "Haut-Uele": 10,                                   #   213 ->   223
    "Tshopo": 2,                                       #    31 ->    33
}
assert PROV_DEATH_INC["Ituri"] == 121 and PROV_DEATH_INC["Nord-Kivu"] == 112
assert sum(PROV_DEATH_INC.values()) == W_DEATHS
PROV_CUM_DEATHS = {"Ituri": 3715, "Nord-Kivu": 1590, "Haut-Uele": 223, "Tshopo": 33}
PROV_CUM_CASES = {"Ituri": 7858, "Nord-Kivu": 2860, "Haut-Uele": 523, "Tshopo": 107}
DW = {k: v / W_DEATHS for k, v in PROV_DEATH_INC.items()}   # death weights for s
print("\ndeath weights over the window:  " +
      "  ".join(f"{k} {v:.5f}" for k, v in DW.items()))
print(f"Ituri incremental CFR  121/244 = {121/244:.2%}  (prev 54.95%)")
print(f"Nord-Kivu incremental CFR 112/163 = {112/163:.2%}  (prev 44.55%)")
print(f"Ituri share of cumulative confirmed deaths {PROV_CUM_DEATHS['Ituri']}/{ANCHOR_DEATHS} = "
      f"{PROV_CUM_DEATHS['Ituri']/ANCHOR_DEATHS:.5f}  (prev 0.67518)")

# =====================================================================================
# 3.  METHOD and the DELAY-ADJUSTED OBSERVED CFR
#     CFR_true = CFR_obs_adj * (p/q).  Exact identity; it yields only the RATIO, so q
#     is built bottom-up (sec. 4), p recovered from the ratio (sec. 5) and blended with
#     an independent funnel prior (sec. 6), then sec. 7 credits back what retrospective
#     reconciliation will still recover.
#     Delay adjustment: Nishiura 2009 / epiverse-trace `cfr`:
#       CFR_adj(T) = D(T) / sum_i c_i F(T - t_i)
#     F = point mass w0 at 0 days (a community death confirmed by post-mortem swab is
#     notified as case AND death the same day) + (1-w0) Gamma(mean 6 d, sd 4 d).
#     w0 is set to rho.  THIS is the step that stops deaths which have not yet occurred
#     or not yet been reported among recent cases from being read as underreporting.
# =====================================================================================
hdr("3.  DELAY-ADJUSTED CFR")


def _lower_gamma_reg(a, x):
    """Regularised lower incomplete gamma P(a,x); series + continued fraction (no scipy)."""
    if x <= 0:
        return 0.0
    if x < a + 1.0:
        term = 1.0 / a
        s = term
        n = a
        for _ in range(500):
            n += 1.0
            term *= x / n
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return 1.0 - math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def delay_cdf(t, w0, mean=6.0, sd=4.0):
    if t < 0:
        return 0.0
    k = (mean / sd) ** 2
    theta = sd ** 2 / mean
    return w0 + (1.0 - w0) * _lower_gamma_reg(k, t / theta)


d0 = dt.date.fromisoformat(min(SERIES))
dT = dt.date.fromisoformat(ANCHOR_DATE)
ndays = (dT - d0).days + 1
cum = np.full(ndays, np.nan)
for d, (c, _de) in SERIES.items():
    cum[(dt.date.fromisoformat(d) - d0).days] = c
idx = np.arange(ndays)
ok = ~np.isnan(cum)
MISSING_DAYS = [(d0 + dt.timedelta(days=int(i))).isoformat() for i in idx[~ok]]
cum = np.interp(idx, idx[ok], cum[ok])
inc = np.diff(np.concatenate([[0.0], cum]))
assert abs(cum[-1] - ANCHOR_CASES) < 1e-9
print(f"reporting days absent from the file and interpolated ({len(MISSING_DAYS)}): {MISSING_DAYS}")
assert MISSING_DAYS == ["2026-05-15", "2026-05-16", "2026-06-12", "2026-06-26",
                        "2026-06-28", "2026-07-16", "2026-07-28", "2026-07-29",
                        "2026-11-02"]


def cfr_adjusted(w0, mean=6.0, sd=4.0):
    T = ndays - 1
    F = np.array([delay_cdf(T - i, w0, mean, sd) for i in range(ndays)])
    den = float(np.dot(inc, F))
    return ANCHOR_DEATHS / den, den


# =====================================================================================
# 4.  DEATH ASCERTAINMENT (bottom-up)
#     q_gap = g * kappa * (a + s R)/(1 + R),   R = rho a / ((1-rho) s)
# =====================================================================================
hdr("4.  DEATH ASCERTAINMENT")

# ---- 4.1  rho : non-CTE share of REPORTED confirmed deaths -------------------------
# pooled over every itemised day 3 Aug - 14 Nov: the previous run published 2 182/3 383
# through 7 November; this window adds 146/245.
POOLED_NUM, POOLED_DEN = 2182 + W_COMM, 3383 + W_DEATHS
POOLED = POOLED_NUM / POOLED_DEN
RHO_CUMCONS = (0.554 * DEATHS_2AUG + POOLED * (ANCHOR_DEATHS - DEATHS_2AUG)) / ANCHOR_DEATHS
RHO_FLOW = W_COMM / W_DEATHS
RHO_WHO = 147 / 220          # WHO ext. sitrep 25, 1-7 Nov (context_summary entry 141)
RHO = 0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO
RHO_SD, RHO_LO, RHO_HI = 0.058, 0.46, 0.82   # sd WIDENED 0.052 -> 0.058, see reasoning
print(f"  pooled itemised 3 Aug - 14 Nov   {POOLED_NUM}/{POOLED_DEN} = {POOLED:.5f}  (prev 0.64499)")
print(f"  cumulative-consistent            {RHO_CUMCONS:.5f}")
print(f"  current flow 8-14 Nov            {RHO_FLOW:.5f}  (prev 0.64286)")
print(f"  WHO week 1-7 Nov (sitrep 25)     147/220 = {RHO_WHO:.5f}  (prev 155/239 = 0.64854)")
print(f"  rho = 0.65*{RHO_CUMCONS:.5f} + 0.22*{RHO_FLOW:.5f} + 0.13*{RHO_WHO:.5f} = {RHO:.5f}  (prev 0.62602)")

# ---- 4.2  a : capture inside a CTE (confirmed inpatients, recorded outcomes) --------
A_ALPHA, A_BETA = 43.23, 1.34                 # mean 0.970, 90% 0.920-0.997; unchanged
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)

# ---- 4.3  s : capture probability of a death in the NON-CTE stream ------------------
# (alert raised -> burial team reaches the body -> post-mortem swab taken -> tested)
#
# The sitreps changed reporting style this window: most days now publish a BODY-REACHED
# denominator rather than an "alerts including N postponed" clause.  The 2x2 design is
# therefore re-instrumented but keeps the same bracketing logic as previous runs:
#   branch A - swabs / published burial ALERTS   : biased DOWN (an alert postponed and
#              swabbed later counts once in the numerator and twice in the denominator)
#   branch B - swabs / bodies actually REACHED   : biased UP  (conditions on reaching
#              the body, so refusals/non-interventions are excluded)
# ... each then averaged death-weighted and pooled-weighted = four readings.
#
# Two documented repairs, applied by rule, not case by case:
#  (i) ALERT DENOMINATOR.  On five of seven Ituri days burials/alerts reproduces the
#      published completion percentage exactly (83, 66, 74, 77, 63 %).  On 13 and 14 Nov
#      it does not (67 burials from a printed "13" alerts; 55/73 = 75% against a printed
#      59%), so the denominator is taken as round(burials / published percentage) =
#      114 and 93.  The rule is validated on the five consistent days.
# (ii) PARTIAL SWAB SUB-COUNTS.  A published swab count below 25% of the same day's
#      burial count is treated as a sub-count of one pillar's contribution, not the
#      day's total, and the day is dropped.  On every clean day swabs are 80-110% of
#      burials.  This drops Ituri 10 Nov (16 of 75 = 21%), Nord-Kivu 9 Nov (4 of 71 = 6%)
#      and Nord-Kivu 11 Nov (7 of 66 = 11%).  A sensitivity re-includes all three.
SWAB_SUBCOUNT_RULE = 0.25
# province : (alert-denominated [swabs, alerts], body-denominated [swabs, bodies])
BURIAL = {
    #           swabs  alerts       swabs  bodies-reached
    "Ituri":     ((300, 553),      (300, 402)),
    "Nord-Kivu": ((99, 127),       (223, 248)),
    "Haut-Uele": ((27, 35),        (29, 32)),
    "Tshopo":    ((1, 37),         (1, 37)),   # failures occur AT the body (refusals,
}                                              # decree non-execution), so conditioning
                                               # on "body reached" does not help here
EXCLUDED_SUBCOUNT = [("Ituri", "2026-11-10", 16, 75),
                     ("Nord-Kivu", "2026-11-09", 4, 71),
                     ("Nord-Kivu", "2026-11-11", 7, 66)]
RATIO_A = {k: v[0][0] / v[0][1] for k, v in BURIAL.items()}
RATIO_B = {k: v[1][0] / v[1][1] for k, v in BURIAL.items()}
S_DW_A = sum(DW[k] * RATIO_A[k] for k in DW)
S_DW_B = sum(DW[k] * RATIO_B[k] for k in DW)
S_PW_A = sum(v[0][0] for v in BURIAL.values()) / sum(v[0][1] for v in BURIAL.values())
S_PW_B = sum(v[1][0] for v in BURIAL.values()) / sum(v[1][1] for v in BURIAL.values())
S_RAW = (S_DW_A + S_DW_B + S_PW_A + S_PW_B) / 4
for k in DW:
    print(f"  {k:<10} branch A {BURIAL[k][0][0]:>3}/{BURIAL[k][0][1]:<3} = {RATIO_A[k]:.5f}"
          f"   branch B {BURIAL[k][1][0]:>3}/{BURIAL[k][1][1]:<3} = {RATIO_B[k]:.5f}")
print(f"  death-weighted A {S_DW_A:.5f}   death-weighted B {S_DW_B:.5f}")
print(f"  pooled-weighted A {S_PW_A:.5f}  pooled-weighted B {S_PW_B:.5f}")
print(f"  s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.75426)")

# ---- 4.4  capture-recapture bound, demographic ceiling, margin ----------------------
# Ituri publishes two partially overlapping death-capture streams.  THIS WINDOW THE
# BOUND IS NOT RE-EVALUABLE: the community-engagement pillar published a death count on
# ONE day only (9 Nov: 43 deaths among 335 community alerts) and its own reporting
# completeness was 8 of 28 Ituri health zones (29%) on 8 Nov, so a small stream B is a
# reporting artefact, not evidence of good coverage.  The conditioning gap is therefore
# CARRIED FORWARD from the previous run and s's dispersion is widened instead.
CR_DAY = {"burial_pillar_alerts": 125, "community_pillar_deaths": 43, "swabs": 78}
ITURI_POP_2026 = 5.00e6          # 4 392 200 in 2020 grown ~2.2%/yr (Wikipedia, 2026-11-03)
CDR_PER_1000 = 8.5               # DRC crude death rate (World Bank 2023)
CEILING_PER_DAY = ITURI_POP_2026 * CDR_PER_1000 / 1000 / 365.25
PHI = 0.3419                     # calibrated in the 2026-10-13/20 runs; unchanged
GAP_CARRIED = 0.11707            # previous run's conditioning gap, carried forward
MARGIN = PHI * GAP_CARRIED * DW["Ituri"]
S_MEAN = S_RAW - MARGIN
S_P05_TARGET = S_MEAN - 0.220    # lower tail WIDENED from 0.198: the bound could not be
                                 # re-measured and Nord-Kivu's branch A rests on 2 days
print(f"  capture-recapture, 9 Nov only:  stream A {CR_DAY['burial_pillar_alerts']}, "
      f"stream B {CR_DAY['community_pillar_deaths']}, swabs {CR_DAY['swabs']}")
print(f"    B < A, so the Chapman bound at maximal nesting collapses to N = A = "
      f"{CR_DAY['burial_pillar_alerts']}; all-cause ceiling {CEILING_PER_DAY:.1f}/day")
print(f"    the one published day is NOT a usable bound -> gap carried forward {GAP_CARRIED:.5f}")
print(f"  margin = {PHI} * {GAP_CARRIED} * {DW['Ituri']:.5f} = {MARGIN:.5f}")
print(f"  s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.73502)")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ----
HARM_DELTA, HARM_NEW_TOTAL = 314, 3750        # Ituri 3 436 -> 3 750, 97% of its HZ
ITURI_GAP_RATE = HARM_DELTA / HARM_NEW_TOTAL
ITURI_DEATH_SHARE = PROV_CUM_DEATHS["Ituri"] / ANCHOR_DEATHS
P_HARM_REAL = 0.75                            # CUT 0.80 -> 0.75 (see reasoning sec. 4.5)
print(f"  Ituri gap rate {HARM_DELTA}/{HARM_NEW_TOTAL} = {ITURI_GAP_RATE:.5f}")
print(f"  Ituri share of national confirmed deaths {ITURI_DEATH_SHARE:.5f}")
print(f"  P(harmonisation real) = {P_HARM_REAL}  (prev 0.80)")

# ---- 4.6  kappa : residual permanent loss (FIXED deficit, arithmetically diluted) ----
KAPPA_DEFICIT = 134.64        # pre-detection period + epi-linked but never lab-confirmed
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"  kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS} = {KAPPA_MEAN:.5f}   (prev 0.97471)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 - CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.12, 0.12, 0.85, 1.60
print(f"lambda (severity uplift of this outbreak) = {LAMBDA_MEAN}   (prev 1.10)")
print(f"CFR_true centre = {CFR_BENCH_MEAN} * {LAMBDA_MEAN} = {CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 - surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (funnel + external anchors)")
STRAND2_PREV = 0.530
ADJ_TESTING = +0.015     # throughput 460.7 -> 591.7/day (+28.4%) AND positivity
                         # 13.71 -> 11.01% : both legs favourable, symmetric rule
ADJ_CASCADE = 0.000      # alert handling better (volume +4.2%, verification 98.3 ->
                         # 99.9%, investigation 99.8%, follow-up flat at 82.0%,
                         # transfers flat at 50.4%) against a collapse of Nord-Kivu's
                         # IPC ring opening (67.0% -> 37.3%) and of its household
                         # decontamination (17-42%, no kits)
ADJ_COMMUNITY = +0.005   # community share of deaths 64.29 -> 59.59% (the single most
                         # direct signal), but post-mortem-only confirmations 30.87 ->
                         # 32.02% and Ituri risk-communication reporting at 8/28 HZ
ADJ_PERIPHERY = -0.020   # Tshopo's burial pillar collapsed (1 swab in 37 alerts);
                         # 0% of bodies intercepted at Ituri's crossings swabbed on
                         # 12, 13 and 14 Nov; 0% transfer of crossing-detected suspects
                         # on 13-14 Nov; ADF mass killings at Mabalako/Aloya losing
                         # suspects and contacts; a new health zone (Watsa) entered
STRAND2 = STRAND2_PREV + ADJ_TESTING + ADJ_CASCADE + ADJ_COMMUNITY + ADJ_PERIPHERY
STRAND2_P05 = 0.245      # absolute lower tail held at 0.285
W_STRAND1, W_STRAND2 = 0.65, 0.35
print(f"strand 2 = {STRAND2_PREV} {ADJ_TESTING:+.3f} (testing) {ADJ_CASCADE:+.3f} (cascade) "
      f"{ADJ_COMMUNITY:+.3f} (community) {ADJ_PERIPHERY:+.3f} (periphery) = {STRAND2:.3f}")
print(f"combination: weighted geometric mean, {W_STRAND1} on strand 1 / {W_STRAND2} on strand 2, capped at p <= q")

# =====================================================================================
# 7.  BACKFILL CREDIT - from the CURRENT gap to the PERMANENT undercount
#     This is the one step that makes this estimand disjoint from the late-reporting
#     task: everything credited back is PENDING (that task); everything left is NEVER
#     reported (this one).
# =====================================================================================
hdr("7.  BACKFILL CREDIT")
BETA_CASES_MEAN, BETA_CASES_P05 = 0.055, 0.004   # held: zero undated case additions this
                                                 # window, but the channel is lumpy (the
                                                 # 22 Jul database integration) and end-
                                                 # of-outbreak review is real (45 deaths
                                                 # surfaced at Mongbwalu)
R_G_MEAN, R_G_P05 = 0.55, 0.20                   # CUT from 0.65: fifteen further
                                                 # reporting days with no re-absorption,
                                                 # and WHO ext. sitrep 25 again publishes
                                                 # the unharmonised total
print(f"beta_cases mean {BETA_CASES_MEAN} (held)   r_g mean {R_G_MEAN} (prev 0.65)")


def fit_beta(mean, p05):
    """Two-parameter Beta pinned to its mean and 5th percentile (bisection on nu)."""
    def q05(nu):
        x = RNG_FIT.beta(mean * nu, (1 - mean) * nu, 200_000)
        return float(np.quantile(x, 0.05))
    lo, hi = 1.5, 4000.0
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if q05(mid) < p05:
            lo = mid
        else:
            hi = mid
    nu = math.sqrt(lo * hi)
    return mean * nu, (1 - mean) * nu


S_ALPHA, S_BETA = fit_beta(S_MEAN, S_P05_TARGET)
S2_ALPHA, S2_BETA = fit_beta(STRAND2, STRAND2_P05)
BC_ALPHA, BC_BETA = fit_beta(BETA_CASES_MEAN, BETA_CASES_P05)
RG_ALPHA, RG_BETA = fit_beta(R_G_MEAN, R_G_P05)
print(f"  s        ~ Beta({S_ALPHA:.3f}, {S_BETA:.3f})")
print(f"  strand2  ~ Beta({S2_ALPHA:.3f}, {S2_BETA:.3f})")
print(f"  beta_c   ~ Beta({BC_ALPHA:.3f}, {BC_BETA:.3f})")
print(f"  r_g      ~ Beta({RG_ALPHA:.3f}, {RG_BETA:.3f})")

# =====================================================================================
# 8.  MONTE CARLO
# =====================================================================================
hdr("8.  MONTE CARLO")


def tnorm(mean, sd, lo, hi, n):
    x = RNG.normal(mean, sd, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = RNG.normal(mean, sd, int(bad.sum()))
        bad = (x < lo) | (x > hi)
    return x


rho = tnorm(RHO, RHO_SD, RHO_LO, RHO_HI, NDRAW)
a = RNG.beta(A_ALPHA, A_BETA, NDRAW)
s = RNG.beta(S_ALPHA, S_BETA, NDRAW)
kappa = tnorm(KAPPA_MEAN, KAPPA_SD, KAPPA_LO, KAPPA_HI, NDRAW)
lam = tnorm(LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI, NDRAW)
cfr_bench = RNG.normal(CFR_BENCH_MEAN, CFR_BENCH_SD, NDRAW)
strand2 = RNG.beta(S2_ALPHA, S2_BETA, NDRAW)
beta_cases = RNG.beta(BC_ALPHA, BC_BETA, NDRAW)
r_g = RNG.beta(RG_ALPHA, RG_BETA, NDRAW)

harm_real = (RNG.random(NDRAW) < P_HARM_REAL).astype(float)
e_ext = RNG.beta(2.0, 2.0, NDRAW)      # how far Ituri's gap rate reaches outside Ituri
g = 1.0 - harm_real * ITURI_GAP_RATE * (ITURI_DEATH_SHARE + e_ext * (1.0 - ITURI_DEATH_SHARE))

CFR_ADJ_POINT, EFF_DEN = cfr_adjusted(RHO)
CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI = 0.025, 0.42, 0.62
cfr_adj = tnorm(CFR_ADJ_POINT, CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI, NDRAW)
print(f"crude CFR {CRUDE_CFR:.5f}  ->  delay-adjusted {CFR_ADJ_POINT:.5f} at w0 = rho = {RHO:.4f}")
print(f"effective denominator {EFF_DEN:.1f} of {ANCHOR_CASES} = {EFF_DEN/ANCHOR_CASES:.4%}")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"  sensitivity w0={w0}, mean={mu}d -> CFR_adj {cfr_adjusted(w0, mu)[0]:.5f}")

# ---- death side ---------------------------------------------------------------------
R = rho * a / ((1.0 - rho) * s)
q_field = kappa * (a + s * R) / (1.0 + R)
q_gap = g * q_field

# ---- case side ----------------------------------------------------------------------
cfr_true = cfr_bench * lam
pq = np.minimum(cfr_true / cfr_adj, 1.0)      # a death must first be a case, and the
                                              # post-mortem swab is the main death route
p_cfr = np.clip(q_gap * pq, 1e-6, 1.0)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)

# ---- sec. 7 backfill ----------------------------------------------------------------
p = p_gap + beta_cases * (1.0 - p_gap)
D_true = ANCHOR_DEATHS / q_gap
agg_bucket = ANCHOR_DEATHS * (1.0 / g - 1.0)
other_bucket = np.maximum(D_true - ANCHOR_DEATHS - agg_bucket, 0.0)
recovered = r_g * agg_bucket + beta_cases * other_bucket
q = np.clip((ANCHOR_DEATHS + recovered) / D_true, 1e-6, 1.0)
p = np.minimum(p, q)
eff_death_credit = (q - q_gap) / np.maximum(1.0 - q_gap, 1e-12)

for nm, v in (("q_gap (current death gap)", q_gap), ("p_gap (current case gap)", p_gap),
              ("q  (deaths, permanent)", q), ("p  (cases, permanent)", p),
              ("s", s), ("g", g), ("rho", rho), ("strand2", strand2),
              ("beta_cases", beta_cases), ("r_g", r_g),
              ("effective death backfill credit", eff_death_credit)):
    lo, me, hi = np.quantile(v, [0.05, 0.50, 0.95])
    print(f"  {nm:<34} median {me:.4f}   90% [{lo:.4f}, {hi:.4f}]")

print("\nimplied corrected totals at the median (context only; the CSV reports rates):")
print(f"  true cases  ~ {ANCHOR_CASES/np.median(p):,.0f}   "
      f"(90% {ANCHOR_CASES/np.quantile(p,0.95):,.0f} - {ANCHOR_CASES/np.quantile(p,0.05):,.0f})"
      f"  => ~{ANCHOR_CASES/np.median(p)-ANCHOR_CASES:,.0f} never captured")
print(f"  true deaths ~ {ANCHOR_DEATHS/np.median(q):,.0f}   "
      f"(90% {ANCHOR_DEATHS/np.quantile(q,0.95):,.0f} - {ANCHOR_DEATHS/np.quantile(q,0.05):,.0f})"
      f"  => ~{ANCHOR_DEATHS/np.median(q)-ANCHOR_DEATHS:,.0f} never captured")
impl_cfr = (ANCHOR_DEATHS / q) / (ANCHOR_CASES / p)
print(f"  implied corrected CFR {np.median(impl_cfr):.4f} "
      f"(90% {np.quantile(impl_cfr,0.05):.4f} - {np.quantile(impl_cfr,0.95):.4f})"
      f"   vs benchmark {CFR_BENCH_MEAN*LAMBDA_MEAN:.4f}")
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.42)")

# =====================================================================================
# 9.  SENSITIVITIES (point recomputation at the medians)
# =====================================================================================
hdr("9.  SENSITIVITIES")

# alternative s if the three dropped partial-sub-count days are re-included
ALT = {"Ituri": ((300 + 16, 553 + 102), (300 + 16, 402 + 75)),
       "Nord-Kivu": ((99 + 4 + 7, 127 + 79 + 84), (223 + 4 + 7, 248 + 71 + 66)),
       "Haut-Uele": BURIAL["Haut-Uele"], "Tshopo": BURIAL["Tshopo"]}
alt_dw_a = sum(DW[k] * ALT[k][0][0] / ALT[k][0][1] for k in DW)
alt_dw_b = sum(DW[k] * ALT[k][1][0] / ALT[k][1][1] for k in DW)
alt_pw_a = sum(v[0][0] for v in ALT.values()) / sum(v[0][1] for v in ALT.values())
alt_pw_b = sum(v[1][0] for v in ALT.values()) / sum(v[1][1] for v in ALT.values())
S_ALT_SUBCOUNTS = (alt_dw_a + alt_dw_b + alt_pw_a + alt_pw_b) / 4 - MARGIN


def point(s_v=None, g_v=None, lam_v=None, rg_v=None, rho_v=None, strand2_v=None):
    s_ = S_MEAN if s_v is None else s_v
    rho_ = RHO if rho_v is None else rho_v
    g_ = (1.0 - ITURI_GAP_RATE * (ITURI_DEATH_SHARE + 0.5 * (1 - ITURI_DEATH_SHARE))) \
        if g_v is None else g_v
    lam_ = LAMBDA_MEAN if lam_v is None else lam_v
    rg_ = R_G_MEAN if rg_v is None else rg_v
    s2_ = STRAND2 if strand2_v is None else strand2_v
    R_ = rho_ * A_MEAN / ((1 - rho_) * s_)
    qg = g_ * KAPPA_MEAN * (A_MEAN + s_ * R_) / (1 + R_)
    pq_ = min(CFR_BENCH_MEAN * lam_ / CFR_ADJ_POINT, 1.0)
    pg = min(math.exp(W_STRAND1 * math.log(qg * pq_) + W_STRAND2 * math.log(s2_)), qg)
    bc = BETA_CASES_MEAN
    p_ = pg + bc * (1 - pg)
    Dt = ANCHOR_DEATHS / qg
    agg = ANCHOR_DEATHS * (1 / g_ - 1)
    oth = max(Dt - ANCHOR_DEATHS - agg, 0.0)
    q_ = (ANCHOR_DEATHS + rg_ * agg + bc * oth) / Dt
    return 1 / min(p_, q_), 1 / q_


for label, kw in (
        ("published point", {}),
        ("s: no capture-recapture margin", dict(s_v=S_RAW)),
        ("s: branch A only, death-weighted", dict(s_v=S_DW_A - MARGIN)),
        ("s: branch B only, death-weighted", dict(s_v=S_DW_B - MARGIN)),
        ("s: partial sub-count days re-included", dict(s_v=S_ALT_SUBCOUNTS)),
        ("s: held at last run's 0.735", dict(s_v=0.73502)),
        ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
        ("g at Ituri rate nationwide", dict(g_v=1 - ITURI_GAP_RATE)),
        ("r_g = 0 (never recovered)", dict(rg_v=0.0)),
        ("r_g = 0.65 (last run's value)", dict(rg_v=0.65)),
        ("r_g = 1 (fully recovered)", dict(rg_v=1.0)),
        ("lambda = 1.00", dict(lam_v=1.00)),
        ("lambda = 1.10 (last run)", dict(lam_v=1.10)),
        ("lambda = 1.25", dict(lam_v=1.25)),
        ("strand 2 = 0.45", dict(strand2_v=0.45)),
        ("strand 2 = 0.62", dict(strand2_v=0.62))):
    fc, fd = point(**kw)
    print(f"  {label:<40} case factor {fc:.2f}   death factor {fd:.2f}")

# =====================================================================================
# 10.  QUANTILES AND CSV
# =====================================================================================
hdr("10.  CSV")
LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
COLS = [f"lo{x}" for x in LEVELS] + ["median"] + [f"hi{x}" for x in reversed(LEVELS)]
PCTS = ([(50 - x / 2) / 100 for x in LEVELS] + [0.50]
        + [(50 + x / 2) / 100 for x in reversed(LEVELS)])
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + COLS

rows = []
for metric, draws in (("cases", p), ("deaths", q)):
    rr = np.quantile(draws, PCTS)
    rr3 = [round(float(v), 3) for v in rr]                    # reporting_rate, 3 dp
    n = len(rr3)
    ur3 = [round(1.0 - rr3[n - 1 - i], 3) for i in range(n)]  # bounds swap sides
    uf2 = [round(1.0 / rr3[n - 1 - i], 2) for i in range(n)]
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                + [f"{v:.3f}" for v in rr3])
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                + [f"{v:.3f}" for v in ur3])
    rows.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                + [f"{v:.2f}" for v in uf2])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"written  {OUT_CSV}")

# =====================================================================================
# 11.  SELF-CHECK, re-read off the written CSV
# =====================================================================================
hdr("11.  SELF-CHECK (re-read off the written CSV)")
with open(OUT_CSV) as fh:
    back = list(csv.reader(fh))
assert back[0] == HEADER, "header mismatch"
assert len(back) == 7, f"expected 6 data rows, got {len(back)-1}"
by = {(r[3], r[4]): [float(x) for x in r[5:]] for r in back[1:]}
assert set(by) == {(m, qq) for m in ("cases", "deaths")
                   for qq in ("reporting_rate", "underreporting_rate", "underreporting_factor")}
assert all(r[0] == FORECAST_DATE and r[1] == ANCHOR_DATE and r[2] == "DRC" for r in back[1:])
assert "horizon" not in back[0] and "days_from_anchor" not in back[0]
for r in back[1:]:
    dp = 2 if r[4] == "underreporting_factor" else 3
    assert all(len(v.split(".")[1]) == dp for v in r[5:]), r[4]

max_r, max_f = 0.0, 0.0
for m in ("cases", "deaths"):
    rr, ur, uf = by[(m, "reporting_rate")], by[(m, "underreporting_rate")], by[(m, "underreporting_factor")]
    assert all(0.0 < v <= 1.0 for v in rr), f"{m}: reporting_rate outside (0,1]"
    assert all(0.0 <= v < 1.0 for v in ur), f"{m}: underreporting_rate outside [0,1)"
    assert all(v >= 1.0 for v in uf), f"{m}: underreporting_factor below 1"
    for v in (rr, ur, uf):
        assert all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)), f"{m}: not ascending"
    n = len(rr)
    for i in range(n):
        max_r = max(max_r, abs(ur[i] - (1.0 - rr[n - 1 - i])))
        max_f = max(max_f, abs(uf[i] - 1.0 / rr[n - 1 - i]))
    print(f"  {m:<7} reporting_rate median {rr[n//2]:.3f}  90% [{rr[0]:.3f}, {rr[-1]:.3f}]   "
          f"factor median {uf[n//2]:.2f}  90% [{uf[0]:.2f}, {uf[-1]:.2f}]")
print(f"  transform coherence: max |ur - (1-rr)| = {max_r:.2e};  max |uf - 1/rr| = {max_f:.2e} (2-dp rounding)")
assert max_r < 1e-9 and max_f < 6e-3
prev = os.path.join(ROOT, "forecasts", "underreporting", "2026-11-10_full.csv")
if os.path.exists(prev):
    with open(prev) as fh:
        assert next(csv.reader(fh)) == HEADER, "header differs from the previous week's CSV"
    print("  header byte-identical to forecasts/underreporting/2026-11-10_full.csv - OK")
print("\nALL SELF-CHECKS PASS")
