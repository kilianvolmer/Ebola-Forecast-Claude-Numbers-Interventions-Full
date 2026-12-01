#!/usr/bin/env python3.13
# =====================================================================================
#  UNDERREPORTING NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-12-01   anchor 2026-11-29   information cutoff 2026-12-01
#
#  Estimand: of all TRUE BDBV cases (by symptom onset) and deaths (by date of death)
#  in DRC up to anchor_date, whether or not they were ever tested, the fraction EVER
#  reported as a confirmed case / confirmed death - INCLUDING reports that arrive
#  after the anchor.  Reports that merely ARRIVE LATE are NOT underreporting here;
#  they belong to the separate late-reporting / nowcast-delay task.  Section 7's
#  backfill credit is the single step that keeps the two estimands disjoint.
#
#  Run:  python3.13 reasoning/code/2026-12-01_underreporting_model.py
#  Deterministic (numpy default_rng, seed 20261201, 600 000 draws; numpy only - this
#  container has no scipy, and `python3` has no numpy).  Re-running rewrites a
#  byte-identical CSV.
#
#  IN-REPO SOURCES (every current-outbreak figure below traces to one of these)
#    data/processed/DRC_numerical_data_daily.csv            national cumulative series
#    data/processed/DRC_numerical_data_daily_metadata.json  source-conflict record
#    data/spread-summaries/spread_summary.json              INSP sitreps n.191-199,
#                                                           provincial cumulatives,
#                                                           WHO ext. sitrep 27 (stale)
#    data/npi-summaries/npi_summary.json                    burial / swab / alert /
#                                                           laboratory / ring pillars
#    data/context-summaries/context_summary.json            contact follow-up, WHO
#                                                           weekly community-death
#                                                           split, security, strikes
#    data/context-summaries/screened_reports.json           which vintages exist
#
#  WEB SOURCES (background / method only, all population-level; URLs + dates in the
#  reasoning file reasoning/2026-12-01_underreporting-full.md)
#    Izudi & Bajunirwe, J Infect Public Health 2024;17(1):25-34  (BDBV pooled CFR 32.8%)
#    Nishiura et al., PLoS ONE 2009;4(8):e6852                   (CFR delay adjustment)
#    epiverse-trace `cfr` vignette                               (denominator correction)
#    Polonsky et al., Emerg Infect Dis 2021;27(12):3063-72       (capture-recapture)
#    Kratz et al., PLoS ONE 2015;10(6):e0129333                  (2012 Isiro BDBV)
#    MacNeil et al., Emerg Infect Dis 2010;16(12):1969-72        (2007 Uganda BDBV)
#    CDC CFA scenario assessment, 2 Nov 2026 (data to 31 Oct)    (detection fraction)
#    CDC MMWR 75(35) 10 Sep 2026 and 75(37) 24 Sep 2026          (ascertainment context)
#    Africa CDC / INRB / Imperial (Aug 2026), WHO (Jul 2026), BlueDot, ECDC, Imperial
#                                                                (external anchors)
#    Gignoux 2015, Dalziel 2018, Meltzer 2014, Richardson 2016   (historical analogues)
# =====================================================================================
import csv
import datetime as dt
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

FORECAST_DATE = "2026-12-01"
ANCHOR_DATE = "2026-11-29"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

NDRAW = 600_000
RNG = np.random.default_rng(20261201)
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

# --- assert every raw cell of the anchor window before anything is derived from it ---
WINDOW = ["2026-11-21", "2026-11-22", "2026-11-23", "2026-11-24", "2026-11-25",
          "2026-11-26", "2026-11-27", "2026-11-28", "2026-11-29"]
EXPECT = {
    "2026-11-21": ("11821", "5810", "3265", "2208"),
    "2026-11-22": ("11886", "5832", "3282", "2124"),
    "2026-11-23": ("11955", "5867", "3307", "1161"),
    "2026-11-24": ("12021", "5904", "3332", "1092"),
    "2026-11-25": ("12089", "5943", "3349", "1248"),
    "2026-11-26": ("12176", "5978", "3363", "1183"),
    "2026-11-27": ("12254", "6025", "3387", "1160"),
    "2026-11-28": ("12318", "6056", "3406", "1222"),
    "2026-11-29": ("12366", "6082", "3421", "1194"),
}
for d, exp in EXPECT.items():
    assert RAW[d] == exp, (d, RAW[d], exp)
# previous run's anchor row, the 2 August cell used by rho, the documented conflicts
assert RAW["2026-11-20"] == ("11762", "5775", "3240", "2036")
assert RAW["2026-08-02"][1] == "1707"            # DEATHS_2AUG, used by rho
assert RAW["2026-10-30"][1] == "5058"            # series on the UNHARMONISED track
assert RAW["2026-11-06"][0] == "10878"           # documented 1-case github/parser conflict
assert "2026-11-02" not in RAW                   # row absent entirely
assert max(RAW) == ANCHOR_DATE, "a later row exists than the stated anchor"

ANCHOR_CASES = int(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = int(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])
DEATHS_2AUG = int(RAW["2026-08-02"][1])
PREV_CASES, PREV_DEATHS = 11762, 5775            # previous anchor, 2026-11-20
PREV_RECOV = 3240

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
NO_OUTCOME = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES} confirmed cases, {ANCHOR_DEATHS} confirmed deaths, "
      f"{ANCHOR_RECOV} recovered")
print(f"crude confirmed CFR            {CRUDE_CFR:.5%}   (prev anchor {PREV_DEATHS/PREV_CASES:.5%})")
print(f"confirmed cases with no outcome {NO_OUTCOME} = {NO_OUTCOME/ANCHOR_CASES:.2%}")
print(f"resolved-outcome CFR            {RESOLVED_CFR:.4%}")
print(f"suspected cases in isolation at the anchor: {RAW[ANCHOR_DATE][3]} "
      f"(was {RAW['2026-11-20'][3]} at the previous anchor) - qualitative use only")

# The suspected-case columns cannot supply a 'suspected cases never tested' denominator:
with open(CSV_PATH) as fh:
    rows = [r for r in csv.DictReader(fh) if r["nom"] == "DRC"]
susp_c = [(r["date"], r["national_cumulative_suspected_cases"]) for r in rows
          if r["national_cumulative_suspected_cases"].strip()]
susp_d = [(r["date"], r["national_cumulative_suspected_deaths"]) for r in rows
          if r["national_cumulative_suspected_deaths"].strip()]
susp_u = [(r["date"], r["national_suspected_cases_under_investigation"]) for r in rows
          if r["national_suspected_cases_under_investigation"].strip()]
print(f"last non-blank national_cumulative_suspected_cases      {susp_c[-1]}")
print(f"last non-blank national_cumulative_suspected_deaths     {susp_d[-1]}")
print(f"last non-blank national_suspected_cases_under_investig. {susp_u[-1]}")
assert susp_c[-1][0] < ANCHOR_DATE and susp_d[-1][0] < ANCHOR_DATE
print("  -> 'suspected cases never tested' CANNOT be quantified from the repository.")

# --- provincial reconciliation at the anchor (spread_summary.json, INSP n.199) -------
PROV_CASES = {"Ituri": 8265, "Nord-Kivu": 3371, "Haut-Uele": 583, "Tshopo": 119}
PROV_DEATHS = {"Ituri": 3904, "Nord-Kivu": 1891, "Haut-Uele": 245, "Tshopo": 35}
SMALL_CASES, SMALL_DEATHS = 10 + 13 + 3 + 2, 1 + 4 + 1 + 1   # N-Ubangi, Bas-Uele, S-Kivu, S-Ubangi
assert sum(PROV_CASES.values()) + SMALL_CASES == ANCHOR_CASES
assert sum(PROV_DEATHS.values()) + SMALL_DEATHS == ANCHOR_DEATHS
PROV_PREV_D = {"Ituri": 3791, "Nord-Kivu": 1708, "Haut-Uele": 234, "Tshopo": 35}
PROV_PREV_C = {"Ituri": 8028, "Nord-Kivu": 3055, "Haut-Uele": 542, "Tshopo": 109}
DD = {k: PROV_DEATHS[k] - PROV_PREV_D[k] for k in PROV_DEATHS}
DC = {k: PROV_CASES[k] - PROV_PREV_C[k] for k in PROV_CASES}
print("provincial window increments  cases", DC, " deaths", DD)

# =====================================================================================
# 2.  ANCHOR WINDOW 21 - 29 Nov 2026 (INSP sitreps n.191 - n.199), all nine days itemised
# =====================================================================================
hdr("2.  ANCHOR WINDOW 21 - 29 November 2026 (sitreps n.191 - n.199)")
#        day          new  comm  cte  samples
DAILY = {"2026-11-21": (59, 23, 12, 752),
         "2026-11-22": (65, 18, 4, 310),
         "2026-11-23": (69, 22, 13, 505),
         "2026-11-24": (66, 18, 19, 514),
         "2026-11-25": (68, 25, 14, 369),
         "2026-11-26": (87, 25, 10, 750),
         "2026-11-27": (78, 32, 15, 566),
         "2026-11-28": (64, 21, 10, 546),
         "2026-11-29": (48, 14, 12, 419)}
W_CASES = sum(v[0] for v in DAILY.values())
W_COMM = sum(v[1] for v in DAILY.values())
W_CTE = sum(v[2] for v in DAILY.values())
W_DEATHS_ITEM = W_COMM + W_CTE
W_SAMPLES = sum(v[3] for v in DAILY.values())
NDAYS_W = len(DAILY)
assert W_CASES == ANCHOR_CASES - PREV_CASES == 604, W_CASES
assert W_DEATHS_ITEM == ANCHOR_DEATHS - PREV_DEATHS == 307, W_DEATHS_ITEM
assert sum(DD.values()) == 307 and sum(DC.values()) == 604
W_RECOV = ANCHOR_RECOV - PREV_RECOV
print(f"cases {W_CASES} over {NDAYS_W} d = {W_CASES/NDAYS_W:.2f}/day (prev 64.33); "
      f"deaths {W_DEATHS_ITEM} = {W_DEATHS_ITEM/NDAYS_W:.2f}/day (prev 34.50)")
print(f"itemised death split reconciles EXACTLY with the cumulative movement "
      f"({W_DEATHS_ITEM} = {ANCHOR_DEATHS}-{PREV_DEATHS}); laboratory positives "
      f"{W_CASES} = confirmations {W_CASES}")
print(f"incremental CFR            {W_DEATHS_ITEM/W_CASES:.4%}  (prev window 53.63%)")
print(f"community share of deaths  {W_COMM/W_DEATHS_ITEM:.4%}  (prev 64.59%)")
print(f"post-mortem-only share of confirmations {W_COMM/W_CASES:.4%}  (prev 34.97%)")
print(f"recoveries {W_RECOV} = {W_RECOV/NDAYS_W:.2f}/day (prev 26.17); "
      f"intra-CTE deaths {W_CTE/NDAYS_W:.2f}/day (prev 12.33)")
INFAC_LETH = W_CTE / (W_CTE + W_RECOV)
print(f"in-facility resolved lethality {W_CTE}/{W_CTE+W_RECOV} = {INFAC_LETH:.4%} "
      f"(prev 32.0%, before that 40.9%)")
print(f"samples {W_SAMPLES} = {W_SAMPLES/NDAYS_W:.1f}/day (prev 602.0); "
      f"pooled positivity {W_CASES/W_SAMPLES:.4%} (prev 10.69%)")
for k in DD:
    print(f"  {k:<10} incremental CFR {DD[k]}/{DC[k]} = "
          f"{(DD[k]/DC[k] if DC[k] else float('nan')):.4%}   "
          f"cumulative CFR {PROV_DEATHS[k]/PROV_CASES[k]:.4%}")

# window death weights (measured where s is measured) and cumulative death weights
DW = {k: DD[k] / W_DEATHS_ITEM for k in DD}
CW = {k: PROV_DEATHS[k] / ANCHOR_DEATHS for k in DD}
print("window death weights    ", {k: round(v, 5) for k, v in DW.items()})
print("cumulative death weights", {k: round(v, 5) for k, v in CW.items()})

# =====================================================================================
# 3.  METHOD and the DELAY-ADJUSTED OBSERVED CFR
#     CFR_true = CFR_obs_adj * (p/q).  Exact identity; it yields only the RATIO, so q
#     is built bottom-up (sec. 4), p recovered from the ratio (sec. 5) and blended with
#     an independent funnel prior (sec. 6), then sec. 7 credits back what retrospective
#     reconciliation will still recover.
#     Delay adjustment: Nishiura 2009 / epiverse-trace `cfr`:
#       CFR_adj(T) = D(T) / sum_i c_i F(T - t_i)
#     F = point mass w0 at 0 days (a community death confirmed by post-mortem swab is
#     notified as case AND death the same day) + (1-w0) Gamma(mean 6 d, sd 4 d), w0 = rho.
#     THIS is the step that stops deaths which have not yet occurred or not yet been
#     reported among recent cases from being read as underreporting.
# =====================================================================================
hdr("3.  DELAY-ADJUSTED CFR")

SERIES = {}
for d, (c, de, _r, _i) in RAW.items():
    if c.strip() and de.strip():
        SERIES[d] = (float(c), float(de))
# documented repair of the two blank cells of 7 and 8 October, from the itemised sitrep
# flows (n.146: +59/+37, n.147: +58/+33) off the published 6 October cell
assert not RAW["2026-10-07"][0].strip() and not RAW["2026-10-08"][0].strip()
c6, d6 = SERIES["2026-10-06"]
SERIES["2026-10-07"] = (c6 + 59, d6 + 37)
SERIES["2026-10-08"] = (c6 + 59 + 58, d6 + 37 + 33)
assert SERIES["2026-10-08"] == (8845.0, 4275.0)
assert SERIES["2026-10-09"] == (8914.0, 4315.0)       # +69 / +40, consistent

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
        de_ = d * c
        h *= de_
        if abs(de_ - 1.0) < 1e-14:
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
print("no day of the anchor window is missing")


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
# pooled over every itemised day 3 Aug - 29 Nov: the previous run published 2 463/3 837
# through 20 November; this window adds 198/307.
POOLED_NUM, POOLED_DEN = 2463 + W_COMM, 3837 + W_DEATHS_ITEM
POOLED = POOLED_NUM / POOLED_DEN
RHO_CUMCONS = (0.554 * DEATHS_2AUG + POOLED * (ANCHOR_DEATHS - DEATHS_2AUG)) / ANCHOR_DEATHS
RHO_FLOW = W_COMM / W_DEATHS_ITEM
RHO_WHO = 142 / 239          # WHO external sitrep 27, week 46 (9-15 Nov) - NOW TWO WEEKS STALE
RHO = 0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO
RHO_SD, RHO_LO, RHO_HI = 0.058, 0.46, 0.82
print(f"pooled itemised 3 Aug - 29 Nov  {POOLED_NUM}/{POOLED_DEN} = {POOLED:.5f}")
print(f"cumulative-consistent {RHO_CUMCONS:.5f} | current flow {RHO_FLOW:.5f} | "
      f"WHO wk46 {RHO_WHO:.5f} (stale: no WHO ext. sitrep 28 in the repository)")
print(f"rho = 0.65*{RHO_CUMCONS:.5f} + 0.22*{RHO_FLOW:.5f} + 0.13*{RHO_WHO:.5f} = {RHO:.5f}"
      f"  (prev run 0.61969)")
daily_rho = [v[1] / (v[1] + v[2]) for v in DAILY.values()]
print(f"  daily community share this window ranged {min(daily_rho):.3f} - {max(daily_rho):.3f}"
      f" (sd {np.std(daily_rho, ddof=1):.3f}) -> sd held at {RHO_SD}")

# ---- 4.2  a : capture inside a CTE (already-confirmed inpatients, recorded outcomes)
A_ALPHA, A_BETA = 43.23, 1.34
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)
print(f"a ~ Beta({A_ALPHA}, {A_BETA}), mean {A_MEAN:.4f}  (unchanged across all runs)")

# ---- 4.3  s : capture probability of a death in the NON-CTE stream -----------------
# 2x2 bracketing, each branch averaged death-weighted and pooled-weighted:
#   branch A = swabs / published burial ALERTS        (biased DOWN)
#   branch B = swabs / bodies actually REACHED        (biased UP)
# Partial-sub-count rule (unchanged, pre-declared): a published swab count strictly
# between zero and 25% of the same day's burial count is a pillar sub-total, not the
# day's total, so the day is dropped; a published ZERO is kept as a genuine failure.
# A day with NO published swab count at all is unusable.
#
# CHANGE THIS RUN, NAMED: s is measured on a ROLLING TWO-WINDOW POOL of clean
# province-days (15 - 29 Nov) rather than on the single window.  Reason: the previous
# run's own uncertainty #2 recorded that "the oscillation is wider than the underlying
# machinery plausibly moves ... the weekly instrument is noisy", and this window only
# 10 of 36 province-days are usable (against 16 of 24 last window), so a single-window
# read is thinner than ever.  The single-window value is printed as a sensitivity.

# --- window 2 (21 - 29 Nov), from npi_summary.json, INSP daily burial-pillar lines ---
#   province: (swabs, alerts, bodies-reached)  on the CLEAN days only
W2_CLEAN = {  # Ituri 21,23,28 Nov | N-Kivu 22,24,27 | Haut-Uele 21,22,23 | Tshopo 27
    "Ituri":      (51 + 42 + 56, 78 + 83 + 76, 73 + 51 + 62),
    "Nord-Kivu":  (57 + 77 + 79, 67 + 89 + 94, 58 + 82 + 89),
    "Haut-Uele":  (4 + 3 + 2,    5 + 4 + 3,    5 + 3 + 3),
    "Tshopo":     (4,            11,           11),
}
# dropped by the partial-sub-count rule: Ituri 25 Nov (9/48 = 18.8%), 26 Nov (17/69 =
# 24.6%), 27 Nov (5/59 = 8.5%); N-Kivu 21 Nov (5/72 = 6.9%), 25 Nov (1/52 = 1.9%);
# Haut-Uele 27 Nov (7/58 = 12.1%).   Unusable for want of ANY published swab count:
# Ituri 22, 24, 29 Nov; N-Kivu 23, 26, 28, 29; Haut-Uele 24, 26, 28, 29; Tshopo 23,
# 25, 26, 28, 29.
W2_ALL = {   # every day with a published swab count, dropped days re-included
    "Ituri":      (51 + 42 + 9 + 17 + 5 + 56, 78 + 83 + 74 + 100 + 81 + 76,
                   73 + 51 + 48 + 69 + 59 + 62),
    "Nord-Kivu":  (5 + 57 + 77 + 1 + 79, 84 + 67 + 89 + 77 + 94, 72 + 58 + 82 + 52 + 89),
    "Haut-Uele":  (4 + 3 + 2 + 7, 5 + 4 + 3 + 71, 5 + 3 + 3 + 58),
    "Tshopo":     (4, 11, 11),
}
# --- window 1 (15 - 20 Nov): the PREVIOUS RUN's own published clean-day totals -------
W1_CLEAN = {"Ituri": (218, 313, 286), "Nord-Kivu": (234, 317, 253),
            "Haut-Uele": (22, 32, 26), "Tshopo": (8, 40, 40)}
W1_DEATHS = {"Ituri": 76, "Nord-Kivu": 118, "Haut-Uele": 11, "Tshopo": 2}   # sum 207
assert sum(W1_DEATHS.values()) == 207

POOL = {k: tuple(W1_CLEAN[k][i] + W2_CLEAN[k][i] for i in range(3)) for k in W2_CLEAN}
POOL_ALL = {k: tuple(W1_CLEAN[k][i] + W2_ALL[k][i] for i in range(3)) for k in W2_ALL}
PDW_D = {k: W1_DEATHS[k] + DD[k] for k in DD}
PDW = {k: v / sum(PDW_D.values()) for k, v in PDW_D.items()}   # two-window death weights


def brackets(tbl, weights, tshopo_B_equals_A=True):
    """Return (death-weighted A, death-weighted B, pooled A, pooled B, per-province)."""
    per = {}
    for k, (sw, al, bo) in tbl.items():
        A = sw / al
        B = sw / bo
        if k == "Tshopo" and tshopo_B_equals_A:
            B = A          # Tshopo's failures occur AT THE BODY, so conditioning on
                           # 'body reached' does not help there (same as every prior run)
        per[k] = (A, B)
    dwA = sum(weights[k] * per[k][0] for k in per)
    dwB = sum(weights[k] * per[k][1] for k in per)
    pA = sum(v[0] for v in tbl.values()) / sum(v[1] for v in tbl.values())
    pB_den = sum((v[1] if k == "Tshopo" and tshopo_B_equals_A else v[2])
                 for k, v in tbl.items())
    pB = sum(v[0] for v in tbl.values()) / pB_den
    return dwA, dwB, pA, pB, per


S_DW_A, S_DW_B, S_P_A, S_P_B, PER = brackets(POOL, PDW)
S_RAW = (S_DW_A + S_DW_B + S_P_A + S_P_B) / 4.0
print("two-window pooled clean-day counts (swabs, alerts, bodies) and branch ratios:")
for k in POOL:
    print(f"  {k:<10} {POOL[k]}   A {PER[k][0]:.5f}   B {PER[k][1]:.5f}   "
          f"two-window death weight {PDW[k]:.5f}")
print(f"death-weighted A {S_DW_A:.5f} | death-weighted B {S_DW_B:.5f} | "
      f"pooled A {S_P_A:.5f} | pooled B {S_P_B:.5f}")
print(f"s_raw (mean of the four) = {S_RAW:.5f}")

# single-window alternatives (printed, not published)
S_W2_ONLY = sum(brackets(W2_CLEAN, DW)[:4]) / 4.0
S_CUMW = sum(brackets(POOL, CW)[:4]) / 4.0
S_W2_ALLDAYS = sum(brackets(W2_ALL, DW)[:4]) / 4.0
S_POOL_ALLDAYS = sum(brackets(POOL_ALL, PDW)[:4]) / 4.0

# --- 4.4  capture-recapture margin: NOT re-evaluable this window --------------------
# Ituri's community-engagement pillar last published a DEATH sub-count of its community
# alerts on 9 November (335 alerts including 43 deaths); in the 21-29 Nov window it
# publishes only a bare alert count (61 on 25 Nov).  The 17 November conditioning gap
# is therefore carried forward, as previous runs did when the bound was unavailable.
PHI = 0.3419                 # calibrated in the 2026-10-13/20 runs, unchanged
GAP_CARRIED = 0.07788        # 17 Nov: 69/103 observed vs 69/116.6 capped -> 0.07788
MARGIN = PHI * GAP_CARRIED * PDW["Ituri"]
S_MEAN = S_RAW - MARGIN
print(f"capture-recapture margin = phi {PHI} * gap {GAP_CARRIED} * Ituri weight "
      f"{PDW['Ituri']:.5f} = {MARGIN:.5f}")
print(f"s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev run 0.75329)")

# --- lower tail: the world in which the partial-sub-count rule is WRONG -------------
# window 2's all-days-re-included reading computed above; window 1's is the previous
# run's own published 0.52332 (its dropped days' alert denominators are not in the
# repository text, so the two windows' pessimistic readings are averaged).
S_P05_W1 = 0.52332
S_P05_TARGET = (S_P05_W1 + S_W2_ALLDAYS) / 2.0
print(f"5th percentile pinned to the 'sub-count rule is wrong' world: "
      f"mean({S_P05_W1:.5f}, {S_W2_ALLDAYS:.5f}) = {S_P05_TARGET:.5f}  "
      f"(absolute width {S_MEAN - S_P05_TARGET:.3f}; prev run 0.230)")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ---
ITURI_GAP_RATE = 314 / 3750
ITURI_DEATH_SHARE = PROV_DEATHS["Ituri"] / ANCHOR_DEATHS
# P_HARM_REAL decays 0.03 per FURTHER WEEK of continued non-absorption, floor 0.60.
# 31 Oct - 29 Nov is now THIRTY reporting days with no re-absorption (21 at the previous
# anchor), i.e. 9/7 of a further week; INSP has not mentioned the exercise since n.173
# (3 Nov) and no WHO / ECDC / Africa CDC vintage covers this window at all.
P_HARM_REAL = round(max(0.72 - 0.03 * (9 / 7), 0.60), 2)
print(f"Ituri gap rate {ITURI_GAP_RATE:.5f} | Ituri share of national deaths "
      f"{ITURI_DEATH_SHARE:.5f} (prev 0.65645) | P_HARM_REAL {P_HARM_REAL} (prev 0.72)")
# verify the unharmonised track is intact day by day over the window
it_cum = [3804, 3815, 3832, 3843, 3854, 3863, 3879, 3895, 3904]
it_day = [13, 11, 17, 11, 11, 9, 16, 16, 9]
base = 3791
for v, dv in zip(it_cum, it_day):
    base += dv
    assert base == v, (base, v)
assert base == PROV_DEATHS["Ituri"]
print("  Ituri's published cumulative advances by exactly the day's itemised deaths on "
      "all nine days -> still on the UNHARMONISED track")

# ---- 4.6  kappa : residual permanent loss (pre-detection + never-confirmed) --------
KAPPA_DEFICIT = 134.64                   # fixed deficit, diluted by the growing cumulative
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS} = {KAPPA_MEAN:.5f}  (prev 0.97669)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 - CFR DECONVOLUTION
# =====================================================================================
hdr("5.  STRAND 1 - CFR DECONVOLUTION")
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367     # Izudi & Bajunirwe 2024, BDBV pooled
# lambda: severity uplift of this outbreak over the pooled benchmark.
# This window the two lethality signals point OPPOSITE ways: in-facility resolved
# lethality rose 32.0% -> 37.6% (but only because recoveries fell 23%/day while
# intra-CTE deaths were flat), while the incremental CFR fell 53.6% -> 50.8% and
# Nord-Kivu's incremental CFR fell 60.5% -> 57.9%.  Net: back to the series centre.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60
print(f"CFR_true = {CFR_BENCH_MEAN} x lambda {LAMBDA_MEAN} = "
      f"{CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}   (lambda series ... 1.10 -> 1.12 -> 1.10 -> "
      f"{LAMBDA_MEAN})")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 - SURVEILLANCE FUNNEL + EXTERNAL ANCHORS
# =====================================================================================
hdr("6.  STRAND 2 - SURVEILLANCE FUNNEL")
# measured legs of the funnel over the window (all from the in-repo summaries)
ALERTS = [2931, 3580, 4739, 3629, 4844, 5004, 4879, 2380, 3492]
VALID = [360, 433, 562, 446, 489, 518, 529, 263, 342]
TRANSF = [163, 196, 242, 224, 278, 261, 249, 115, 179]
CT_SEEN = [29200, 24696, 24760, 29867, 38131, 28109, 29250, 34199, 30216]
CT_DEN = [36324, 32645, 31924, 35105, 46424, 35472, 37674, 45944, 38832]
print(f"alerts {sum(ALERTS)} = {sum(ALERTS)/9:.1f}/day (prev 4151.5, {sum(ALERTS)/9/4151.5-1:+.1%})"
      f"  | verification 100% on every day")
print(f"validated {sum(VALID)}/{sum(ALERTS)} = {sum(VALID)/sum(ALERTS):.2%}")
print(f"transfer of validated suspects {sum(TRANSF)}/{sum(VALID)} = "
      f"{sum(TRANSF)/sum(VALID):.2%} (prev 51.56%)")
print(f"contact follow-up {sum(CT_SEEN)}/{sum(CT_DEN)} = {sum(CT_SEEN)/sum(CT_DEN):.2%} "
      f"(prev 82.46%; 95% operational threshold)")
print(f"testing {W_SAMPLES/9:.1f} samples/day (prev 602.0, {W_SAMPLES/9/602.0-1:+.1%}); "
      f"positivity {W_CASES/W_SAMPLES:.2%} (prev 10.69%)")
S2_PREV = 0.533
S2_TESTING = -0.012     # BOTH legs unfavourable (throughput -12.7%, positivity +2.1pts);
                        # tempered from the symmetric 0.015 because the daily total covers
                        # "only the laboratories that transmitted their data"
S2_CASCADE = -0.012     # alerts -5.0%, transfers 51.6 -> 48.4%, follow-up 82.5 -> 78.9%,
                        # and Nord-Kivu absent from the national alert table on 28 Nov
S2_COMMUNITY = +0.006   # post-mortem-only confirmations 35.0 -> 32.8%, the FIRST
                        # improvement in four runs; community death share flat at 64.5%
S2_PERIPHERY = -0.010   # Bafwasende response suspended after a community relay was
                        # assassinated; PK12 Isiro control point destroyed; Avakubi,
                        # Iga-Barriere, Butuhe non-functional; Haut-Uele 3 of 13 labs;
                        # 52% sample non-conformity at Buta; 9 of 21 Bas-Uele exits
                        # unauthorised and untested; 0 of 2 bodies swabbed at Haut-Uele's
                        # crossings on 29 Nov.  Halved from -0.020 by Ituri's 15/15 labs,
                        # eased bed pressure, Tshopo's 7/7 resistances broken, PoE's 75th
                        # positive case.
STRAND2 = round(S2_PREV + S2_TESTING + S2_CASCADE + S2_COMMUNITY + S2_PERIPHERY, 3)
STRAND2_WIDTH = 0.285                       # absolute lower width, held
STRAND2_P05 = round(STRAND2 - STRAND2_WIDTH, 3)
print(f"strand 2 = {S2_PREV} {S2_TESTING:+.3f} (testing) {S2_CASCADE:+.3f} (cascade) "
      f"{S2_COMMUNITY:+.3f} (community) {S2_PERIPHERY:+.3f} (periphery) = {STRAND2}")
print(f"  5th percentile {STRAND2_P05} (absolute width {STRAND2_WIDTH}, held)")
W_STRAND1, W_STRAND2 = 0.65, 0.35

# =====================================================================================
# 7.  BACKFILL CREDIT - from the CURRENT gap to the PERMANENT undercount
# =====================================================================================
hdr("7.  BACKFILL CREDIT")
# beta_cases 0.045 -> 0.040: a THIRD consecutive window with no case-side reconciliation
# item at all, and the first in which the itemised death split also reconciles EXACTLY
# with the cumulative movement (307 = 307).  Rule: -0.005 per further exactly-reconciling
# window, floored at 0.025 (end-of-outbreak retrospective review is a real channel - 45
# previously unnotified community deaths surfaced at Mongbwalu - and the flow is lumpy:
# the 22 July Ituri/Nord-Kivu database integration moved cases 2 536 -> 2 905 in one day).
BETA_CASES_MEAN = round(max(0.045 - 0.005, 0.025), 3)
BETA_CASES_P05 = 0.003
# r_g: probability-of-eventual-publication decay, 0.85 per further week of
# non-absorption, floored at 0.30.  0.47 -> 0.47 * 0.85^(9/7).
R_G_DECAY, R_G_FLOOR = 0.85, 0.30
R_G_MEAN = round(max(0.47 * R_G_DECAY ** (9 / 7), R_G_FLOOR), 2)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)
print(f"beta_cases mean {BETA_CASES_MEAN} (prev 0.045)   r_g mean {R_G_MEAN} (prev 0.47), "
      f"p05 {R_G_P05}")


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
print(f"  harmonised-track comparator: ({ANCHOR_DEATHS}+314)/{ANCHOR_CASES} = "
      f"{(ANCHOR_DEATHS+314)/ANCHOR_CASES:.5f}  (carried in g, not in CFR_adj's centre)")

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

for nm, v in (("q_gap (current death gap)", q_gap), ("p/q (CFR deconvolution ratio)", pq),
              ("p_cfr (strand 1)", p_cfr), ("p_gap (current case gap)", p_gap),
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
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.43)")

# =====================================================================================
# 9.  SENSITIVITIES (point recomputation at the medians)
# =====================================================================================
hdr("9.  SENSITIVITIES")


def point(s_v=None, g_v=None, lam_v=None, rg_v=None, rho_v=None, strand2_v=None,
          bc_v=None):
    s_ = S_MEAN if s_v is None else s_v
    rho_ = RHO if rho_v is None else rho_v
    g_ = (1.0 - ITURI_GAP_RATE * (ITURI_DEATH_SHARE + 0.5 * (1 - ITURI_DEATH_SHARE))) \
        if g_v is None else g_v
    lam_ = LAMBDA_MEAN if lam_v is None else lam_v
    rg_ = R_G_MEAN if rg_v is None else rg_v
    s2_ = STRAND2 if strand2_v is None else strand2_v
    bc = BETA_CASES_MEAN if bc_v is None else bc_v
    R_ = rho_ * A_MEAN / ((1 - rho_) * s_)
    qg = g_ * KAPPA_MEAN * (A_MEAN + s_ * R_) / (1 + R_)
    pq_ = min(CFR_BENCH_MEAN * lam_ / CFR_ADJ_POINT, 1.0)
    pg = min(math.exp(W_STRAND1 * math.log(qg * pq_) + W_STRAND2 * math.log(s2_)), qg)
    p_ = pg + bc * (1 - pg)
    Dt = ANCHOR_DEATHS / qg
    agg = ANCHOR_DEATHS * (1 / g_ - 1)
    oth = max(Dt - ANCHOR_DEATHS - agg, 0.0)
    q_ = (ANCHOR_DEATHS + rg_ * agg + bc * oth) / Dt
    return 1 / min(p_, q_), 1 / q_


for label, kw in (
        ("published point", {}),
        ("s: no capture-recapture margin", dict(s_v=S_RAW)),
        ("s: THIS window only (not pooled)", dict(s_v=S_W2_ONLY - MARGIN)),
        ("s: branch A only, two-window death-wtd", dict(s_v=S_DW_A - MARGIN)),
        ("s: branch B only, two-window death-wtd", dict(s_v=S_DW_B - MARGIN)),
        ("s: sub-count days re-included (pooled)", dict(s_v=S_POOL_ALLDAYS)),
        ("s: sub-count days re-incl, this window", dict(s_v=S_W2_ALLDAYS)),
        ("s: cumulative death weights", dict(s_v=S_CUMW - MARGIN)),
        ("s: held at last run's 0.753", dict(s_v=0.75329)),
        ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
        ("g at Ituri rate nationwide", dict(g_v=1 - ITURI_GAP_RATE)),
        ("r_g = 0 (never recovered)", dict(rg_v=0.0)),
        ("r_g = 0.47 (last run's value)", dict(rg_v=0.47)),
        ("r_g = 1 (fully recovered)", dict(rg_v=1.0)),
        ("beta_cases = 0.045 (last run)", dict(bc_v=0.045)),
        ("beta_cases = 0 (no backfill at all)", dict(bc_v=0.0)),
        ("lambda = 1.00", dict(lam_v=1.00)),
        ("lambda = 1.10 (last run)", dict(lam_v=1.10)),
        ("lambda = 1.25", dict(lam_v=1.25)),
        ("strand 2 = 0.533 (held at last run)", dict(strand2_v=0.533)),
        ("strand 2 = 0.45", dict(strand2_v=0.45)),
        ("strand 2 = 0.62", dict(strand2_v=0.62))):
    fc, fd = point(**kw)
    print(f"  {label:<42} case factor {fc:.2f}   death factor {fd:.2f}")

# =====================================================================================
# 10.  QUANTILES AND CSV
# =====================================================================================
hdr("10.  CSV")
LEVELS = [90, 80, 70, 60, 50, 40, 30, 20, 10]
COLS = [f"lo{x}" for x in LEVELS] + ["median"] + [f"hi{x}" for x in reversed(LEVELS)]
PCTS = ([(50 - x / 2) / 100 for x in LEVELS] + [0.50]
        + [(50 + x / 2) / 100 for x in reversed(LEVELS)])
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + COLS

rows_out = []
for metric, draws in (("cases", p), ("deaths", q)):
    rr = np.quantile(draws, PCTS)
    rr3 = [round(float(v), 3) for v in rr]                    # reporting_rate, 3 dp
    n = len(rr3)
    ur3 = [round(1.0 - rr3[n - 1 - i], 3) for i in range(n)]  # bounds swap sides
    uf2 = [round(1.0 / rr3[n - 1 - i], 2) for i in range(n)]
    rows_out.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "reporting_rate"]
                    + [f"{v:.3f}" for v in rr3])
    rows_out.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_rate"]
                    + [f"{v:.3f}" for v in ur3])
    rows_out.append([FORECAST_DATE, ANCHOR_DATE, COUNTRY, metric, "underreporting_factor"]
                    + [f"{v:.2f}" for v in uf2])

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows_out)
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

PREV_CSV = os.path.join(ROOT, "forecasts", "underreporting", "2026-11-24_full.csv")
with open(PREV_CSV) as fh:
    prev_hdr = next(csv.reader(fh))
assert prev_hdr == HEADER, "header differs from the 2026-11-24 file"
print("header byte-identical to forecasts/underreporting/2026-11-24_full.csv")

max_r, max_f = 0.0, 0.0
for m in ("cases", "deaths"):
    rr = by[(m, "reporting_rate")]
    ur = by[(m, "underreporting_rate")]
    uf = by[(m, "underreporting_factor")]
    assert all(0.0 < v <= 1.0 for v in rr), f"{m}: reporting_rate outside (0,1]"
    assert all(0.0 <= v < 1.0 for v in ur), f"{m}: underreporting_rate outside [0,1)"
    assert all(v >= 1.0 for v in uf), f"{m}: underreporting_factor < 1"
    for seq, nm in ((rr, "reporting_rate"), (ur, "underreporting_rate"),
                    (uf, "underreporting_factor")):
        assert all(seq[i] <= seq[i + 1] + 1e-12 for i in range(len(seq) - 1)), f"{m}/{nm} order"
    n = len(rr)
    for i in range(n):
        max_r = max(max_r, abs(ur[i] - (1.0 - rr[n - 1 - i])))
        max_f = max(max_f, abs(uf[i] - 1.0 / rr[n - 1 - i]))
    print(f"  {m:<6} reporting_rate median {rr[n//2]:.3f}  90% [{rr[0]:.3f}, {rr[-1]:.3f}]  "
          f"| underreporting_factor median {uf[n//2]:.2f}  90% [{uf[0]:.2f}, {uf[-1]:.2f}]")
print(f"transform coherence: max |ur - (1-rr_rev)| = {max_r:.1e};  "
      f"max |uf - 1/rr_rev| = {max_f:.1e} (2-dp rounding)")
assert max_r < 1e-9 and max_f < 6e-3
print("ALL CHECKS PASS: 6 rows, header exact, (0,1] / [0,1) / >=1, monotone, coherent.")
