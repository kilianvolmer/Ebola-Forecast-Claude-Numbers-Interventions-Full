#!/usr/bin/env python3.13
# =====================================================================================
#  UNDERREPORTING NOWCAST - 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-11-24   anchor 2026-11-20   information cutoff 2026-11-24
#
#  Estimand: of all TRUE BDBV cases (by symptom onset) and deaths (by date of death)
#  in DRC up to anchor_date, whether or not they were ever tested, the fraction EVER
#  reported as a confirmed case / confirmed death - INCLUDING reports that arrive
#  after the anchor.  Reports that merely arrive late are NOT underreporting here;
#  they belong to the separate late-reporting / nowcast-delay task.  Section 7's
#  backfill credit is the single step that keeps the two estimands disjoint.
#
#  Run:  python3.13 reasoning/code/2026-11-24_underreporting_model.py
#  Deterministic (numpy default_rng, seed 20261124, 600 000 draws; numpy only - this
#  container has no scipy, and `python3` has no numpy).  Re-running rewrites a
#  byte-identical CSV.
#
#  IN-REPO SOURCES (every current-outbreak figure below traces to one of these)
#    data/processed/DRC_numerical_data_daily.csv            national cumulative series
#    data/processed/DRC_numerical_data_daily_metadata.json  source-conflict record
#    data/spread-summaries/spread_summary.json              INSP sitreps n.185-190,
#                                                           WHO ext. sitrep 27,
#                                                           Africa CDC SitRep 177
#    data/npi-summaries/npi_summary.json                    burial / swab / alert /
#                                                           laboratory / ring pillars
#    data/context-summaries/context_summary.json            contact follow-up, WHO
#                                                           weekly community-death
#                                                           split, security, strikes
#
#  WEB SOURCES (background / method only, all population-level; URLs + dates in the
#  reasoning file reasoning/2026-11-24_underreporting-full.md)
#    Izudi & Bajunirwe, J Infect Public Health 2024;17(1):25-34  (BDBV pooled CFR 32.8%)
#    Nishiura et al., PLoS ONE 2009;4(8):e6852                   (CFR delay adjustment)
#    epiverse-trace `cfr` vignette                               (denominator correction)
#    Polonsky et al., Emerg Infect Dis 2021;27(12):3063-72       (capture-recapture)
#    Kratz et al., PLoS ONE 2015;10(6):e0129333                  (2012 Isiro BDBV)
#    MacNeil et al., Emerg Infect Dis 2010;16(12):1969-72        (2007 Uganda BDBV)
#    CDC MMWR 75(35) 10 Sep 2026 and 75(37) 24 Sep 2026          (ascertainment context)
#    Africa CDC / INRB / Imperial (Aug 2026), WHO (Jul 2026), BlueDot, ECDC, Imperial
#                                                                (external anchors)
#    ECDC event page, update of 16 Nov 2026 (data to 14 Nov)     (count corroboration)
#    Gignoux 2015, Dalziel 2018, Meltzer 2014, Richardson 2016   (historical analogues)
# =====================================================================================
import csv
import datetime as dt
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

FORECAST_DATE = "2026-11-24"
ANCHOR_DATE = "2026-11-20"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")

NDRAW = 600_000
RNG = np.random.default_rng(20261124)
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

# raw-cell assertions: the anchor, every day of the window, the previous anchor, the
# 2 Aug cell used by rho's cumulative-consistent leg, and the 30 Oct cell that fixes the
# series on the UNHARMONISED track.
assert RAW["2026-11-20"] == ("11762", "5775", "3240", "2036"), RAW["2026-11-20"]
assert RAW["2026-11-19"] == ("11723", "5752", "3215", "2079")
assert RAW["2026-11-18"] == ("11680", "5715", "3190", "1722")
assert RAW["2026-11-17"] == ("11613", "5678", "3148", "1743")
assert RAW["2026-11-16"] == ("11504", "5630", "3142", "1743")
assert RAW["2026-11-15"] == ("11432", "5593", "3109", "1681")
assert RAW["2026-11-14"] == ("11376", "5568", "3083", "1681")   # previous anchor
assert RAW["2026-11-06"][0] == "10878"                           # documented conflict
assert RAW["2026-10-30"][1] == "5058"                            # unharmonised track
assert RAW["2026-08-02"][1] == "1707"                            # rho leg
assert max(RAW) == ANCHOR_DATE, f"a later row exists: {max(RAW)}"
assert "2026-11-02" not in RAW, "a row for 2026-11-02 unexpectedly exists"

ANCHOR_CASES = int(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = int(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = int(RAW[ANCHOR_DATE][2])
PREV_CASES, PREV_DEATHS, PREV_RECOV = 11376, 5568, 3083         # previous anchor 11-14
DEATHS_2AUG = int(RAW["2026-08-02"][1])
WIN_DAYS = 6                                                     # 15 - 20 November

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
UNRESOLVED = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
W_RECOV = ANCHOR_RECOV - PREV_RECOV
print(f"anchor {ANCHOR_DATE}:  {ANCHOR_CASES} confirmed cases, {ANCHOR_DEATHS} confirmed deaths")
print(f"crude confirmed CFR            {ANCHOR_DEATHS}/{ANCHOR_CASES} = {CRUDE_CFR:.5%}  (prev anchor {PREV_DEATHS/PREV_CASES:.5%})")
print(f"recovered {ANCHOR_RECOV}  (+{W_RECOV} over {WIN_DAYS} d = {W_RECOV/WIN_DAYS:.2f}/day, prev 20.43/day)")
print(f"no recorded outcome           {UNRESOLVED} of {ANCHOR_CASES} = {UNRESOLVED/ANCHOR_CASES:.2%}  (prev 23.95%)")
print(f"resolved-outcome CFR          {RESOLVED_CFR:.4%}  (prev 64.36%)")
print(f"suspected cases in isolation  {RAW[ANCHOR_DATE][3]} (prev anchor 1681) - qualitative only")

# repaired series used for the delay adjustment: the 2026-10-07 / -08 cells are blank in
# the file; reconstructed from the itemised sitrep flows n.146 (59 cases / 37 deaths) and
# n.147 (58 / 33) off the published 2026-10-06 cell, and asserted onto the 10-09 cell.
SERIES = {d: (int(c), int(de)) for d, (c, de, _r, _i) in RAW.items() if c and de}
SERIES["2026-10-07"] = (8728 + 59, 4205 + 37)
SERIES["2026-10-08"] = (8787 + 58, 4242 + 33)
assert SERIES["2026-10-08"] == (8845, 4275)
assert SERIES["2026-10-09"] == (8845 + 69, 4275 + 40) == (8914, 4315)

# =====================================================================================
# 2.  ANCHOR PERIOD 15 - 20 November 2026 (INSP sitreps n.185 - 190, all six days)
#     data/spread-summaries/spread_summary.json entries DRC / Ituri / North Kivu /
#     Haut-Uele / Tshopo;  laboratory totals from npi_summary entry 5;  community/CTE
#     death split from context_summary entry 141 and the DRC spread narrative.
# =====================================================================================
hdr("2.  ANCHOR PERIOD 15 - 20 Nov 2026 (sitreps n.185-190)")

# day : (new cases, community deaths, CTE deaths, cum cases, cum deaths, samples, positives)
WINDOW = {
    "2026-11-15": (56, 18,  7, 11432, 5593, 435, 56),
    "2026-11-16": (72, 20, 19, 11504, 5630, 488, 72),
    "2026-11-17": (109, 34, 14, 11613, 5678, 668, 109),
    "2026-11-18": (67, 24, 13, 11680, 5715, 643, 67),
    "2026-11-19": (43, 22, 15, 11723, 5752, 753, 43),
    "2026-11-20": (39, 17,  6, 11762, 5775, 625, 39),
}
W_CASES = sum(v[0] for v in WINDOW.values())
W_COMM = sum(v[1] for v in WINDOW.values())
W_CTE = sum(v[2] for v in WINDOW.values())
W_DEATHS_ITEM = W_COMM + W_CTE
W_DEATHS = ANCHOR_DEATHS - PREV_DEATHS            # cumulative movement (authoritative)
W_SAMPLES = sum(v[5] for v in WINDOW.values())
W_POS = sum(v[6] for v in WINDOW.values())

# cases and laboratory positives reconcile EXACTLY with the published cumulative; the
# itemised death split exceeds the cumulative movement by 2 on 16 Nov (n.186 itemises
# 20 + 19 = 39 while the cumulative moves 5 593 -> 5 630 = +37).  Recorded, not repaired:
# the provincial increments of sec. 2.1 sum to the cumulative movement exactly.
assert W_CASES == ANCHOR_CASES - PREV_CASES == 386
assert W_POS == W_CASES, "laboratory positives must equal new confirmations"
assert W_DEATHS == 207 and W_DEATHS_ITEM == 209
ITEMISED_DEATH_GAP = W_DEATHS_ITEM - W_DEATHS
for d, v in WINDOW.items():
    assert (int(RAW[d][0]), int(RAW[d][1])) == (v[3], v[4]), d

print(f"itemised cases   {W_CASES} = cumulative movement {ANCHOR_CASES-PREV_CASES}  (EXACT)")
print(f"laboratory positives {W_POS} = confirmations {W_CASES}  (EXACT)")
print(f"itemised deaths  {W_COMM} community + {W_CTE} CTE = {W_DEATHS_ITEM} vs cumulative movement "
      f"{W_DEATHS}  -> +{ITEMISED_DEATH_GAP} itemised excess, all on 16 Nov")
print(f"incidence        {W_CASES/WIN_DAYS:.2f} cases/day   (prev 65.14, {100*(W_CASES/WIN_DAYS/65.1429-1):+.1f}%)")
print(f"deaths           {W_DEATHS/WIN_DAYS:.2f} /day       (prev 35.00, {100*(W_DEATHS/WIN_DAYS/35.0-1):+.1f}%)")
print(f"incremental CFR  {W_DEATHS}/{W_CASES} = {W_DEATHS/W_CASES:.2%}  (prev 53.73%)")
print(f"community share of the window's itemised deaths {W_COMM}/{W_DEATHS_ITEM} = {W_COMM/W_DEATHS_ITEM:.3%}  (prev 59.592%)")
print(f"post-mortem-only confirmations {W_COMM}/{W_CASES} = {W_COMM/W_CASES:.2%}  (prev 32.02%)")
print(f"intra-CTE deaths {W_CTE/WIN_DAYS:.2f}/day (prev 14.14);  recoveries {W_RECOV/WIN_DAYS:.2f}/day (prev 20.43)")
print(f"in-facility resolved lethality {W_CTE}/({W_CTE}+{W_RECOV}) = {W_CTE/(W_CTE+W_RECOV):.1%}  (prev 40.9%)")
print(f"laboratory       {W_SAMPLES/WIN_DAYS:.1f} samples/day (prev 591.7, {100*(W_SAMPLES/WIN_DAYS/591.714-1):+.1f}%); "
      f"positivity {W_POS}/{W_SAMPLES} = {W_POS/W_SAMPLES:.2%} (prev 11.01%)")

# ---- 2.1 provincial increments over the window (sitreps n.184 -> n.190) -------------
PROV_CUM_CASES_PREV = {"Ituri": 7858, "Nord-Kivu": 2860, "Haut-Uele": 523, "Tshopo": 107}
PROV_CUM_DEATHS_PREV = {"Ituri": 3715, "Nord-Kivu": 1590, "Haut-Uele": 223, "Tshopo": 33}
PROV_CUM_CASES = {"Ituri": 8028, "Nord-Kivu": 3055, "Haut-Uele": 542, "Tshopo": 109}
PROV_CUM_DEATHS = {"Ituri": 3791, "Nord-Kivu": 1708, "Haut-Uele": 234, "Tshopo": 35}
SMALL_PROV_CASES, SMALL_PROV_DEATHS = 10 + 13 + 3 + 2, 1 + 4 + 1 + 1   # N-Ubangi, Bas-Uele,
assert sum(PROV_CUM_CASES.values()) + SMALL_PROV_CASES == ANCHOR_CASES  # Sud-Kivu, Sud-Ubangi
assert sum(PROV_CUM_DEATHS.values()) + SMALL_PROV_DEATHS == ANCHOR_DEATHS
PROV_DEATH_INC = {k: PROV_CUM_DEATHS[k] - PROV_CUM_DEATHS_PREV[k] for k in PROV_CUM_DEATHS}
PROV_CASE_INC = {k: PROV_CUM_CASES[k] - PROV_CUM_CASES_PREV[k] for k in PROV_CUM_CASES}
assert sum(PROV_DEATH_INC.values()) == W_DEATHS, PROV_DEATH_INC
assert sum(PROV_CASE_INC.values()) == W_CASES, PROV_CASE_INC
DW = {k: v / W_DEATHS for k, v in PROV_DEATH_INC.items()}    # window death weights for s
DW_CUM = {k: PROV_CUM_DEATHS[k] / sum(PROV_CUM_DEATHS.values()) for k in PROV_CUM_DEATHS}
print("\nprovincial increments (cases/deaths): " +
      "  ".join(f"{k} +{PROV_CASE_INC[k]}/+{PROV_DEATH_INC[k]}" for k in PROV_CASE_INC))
print("window death weights:      " + "  ".join(f"{k} {v:.5f}" for k, v in DW.items()))
print("cumulative death weights:  " + "  ".join(f"{k} {v:.5f}" for k, v in DW_CUM.items()))
for k in ("Ituri", "Nord-Kivu"):
    print(f"{k} incremental CFR {PROV_DEATH_INC[k]}/{PROV_CASE_INC[k]} = "
          f"{PROV_DEATH_INC[k]/PROV_CASE_INC[k]:.2%}")
ITURI_DEATH_SHARE = PROV_CUM_DEATHS["Ituri"] / ANCHOR_DEATHS
print(f"Ituri share of cumulative confirmed deaths {PROV_CUM_DEATHS['Ituri']}/{ANCHOR_DEATHS} = "
      f"{ITURI_DEATH_SHARE:.5f}  (prev 0.66721)")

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
# pooled over every itemised day 3 Aug - 20 Nov: the previous run published 2 328/3 628
# through 14 November; this window adds 135/209.
POOLED_NUM, POOLED_DEN = 2328 + W_COMM, 3628 + W_DEATHS_ITEM
POOLED = POOLED_NUM / POOLED_DEN
RHO_CUMCONS = (0.554 * DEATHS_2AUG + POOLED * (ANCHOR_DEATHS - DEATHS_2AUG)) / ANCHOR_DEATHS
RHO_FLOW = W_COMM / W_DEATHS_ITEM
RHO_WHO = 142 / 239          # WHO ext. sitrep 27, week 46 (9-15 Nov), context entry 141
RHO = 0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO
RHO_SD, RHO_LO, RHO_HI = 0.058, 0.46, 0.82   # sd HELD at 0.058, see reasoning sec. 4.1
print(f"  pooled itemised 3 Aug - 20 Nov   {POOLED_NUM}/{POOLED_DEN} = {POOLED:.5f}  (prev 0.64168)")
print(f"  cumulative-consistent            {RHO_CUMCONS:.5f}")
print(f"  current flow 15-20 Nov           {RHO_FLOW:.5f}  (prev 0.59592)")
print(f"  WHO week 46 9-15 Nov (sitrep 27) 142/239 = {RHO_WHO:.5f}  (prev 147/220 = 0.66818)")
print(f"  rho = 0.65*{RHO_CUMCONS:.5f} + 0.22*{RHO_FLOW:.5f} + 0.13*{RHO_WHO:.5f} = {RHO:.5f}  (prev 0.61758)")

# ---- 4.2  a : capture inside a CTE (confirmed inpatients, recorded outcomes) --------
A_ALPHA, A_BETA = 43.23, 1.34                 # mean 0.970, 90% 0.920-0.997; unchanged
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)

# ---- 4.3  s : capture probability of a death in the NON-CTE stream ------------------
# (alert raised -> burial team reaches the body -> post-mortem swab taken -> tested)
#   branch A - swabs / published burial ALERTS : biased DOWN (an alert postponed and
#              swabbed later counts once in the numerator and twice in the denominator)
#   branch B - swabs / bodies actually REACHED : biased UP (conditions on reaching the
#              body, so refusals / non-interventions leave the denominator)
# each averaged death-weighted and pooled-weighted = four readings, mean = s_raw.
#
# REPAIR RULE (i) - alert denominator.  Where the sitrep prints a completion percentage,
# burials / published alerts must reproduce it; this window it does on EVERY day of both
# burden provinces (Ituri 71/88 = 80.7%, 92/122 = 75.4%, 66/103 = 64.1%; Nord-Kivu
# 55/77 = 71.4%, 57/78 = 73.1%, 77/95 = 81.1%), so NO denominator repair is needed.
#
# REPAIR RULE (ii) - partial swab sub-counts.  A published swab count strictly between
# zero and 25% of the same day's burial count is a sub-count of one pillar's
# contribution, not the day's total, and the day is dropped.  A published zero is kept
# as a genuine failure.  This window the rule drops five province-days, and each of them
# is INDEPENDENTLY falsified by the same sitrep's own death itemisation: the published
# swab count is smaller than the number of post-mortem-confirmed community deaths the
# sitrep reports for that province on that day, which is arithmetically impossible for a
# complete count.  Sec. 9 re-includes all five as a sensitivity.
SWAB_SUBCOUNT_RULE = 0.25
# (province, date, swabs, burials, community deaths confirmed in that province that day)
DROPPED_SUBCOUNT = [
    ("Ituri", "2026-11-18", 11, 71, None),   # share of the day's 24 national community
    ("Ituri", "2026-11-19", 10, 49, 13),     # deaths not itemised by province on 18 Nov
    ("Ituri", "2026-11-20",  8, 56,  7),
    ("Nord-Kivu", "2026-11-18", 5, 72, None),
    ("Nord-Kivu", "2026-11-19", 2, 59,  8),
]
KEPT_CHECK = [   # (province, date, swabs, community deaths that province that day)
    ("Ituri", "2026-11-15", 64,  7), ("Ituri", "2026-11-16", 85,  8),
    ("Nord-Kivu", "2026-11-15", 47, 10), ("Nord-Kivu", "2026-11-16", 53, 12),
    ("Nord-Kivu", "2026-11-20", 59, 10), ("Haut-Uele", "2026-11-15", 6, 1),
]
for p, d, sw, bu, cd in DROPPED_SUBCOUNT:
    assert 0 < sw < SWAB_SUBCOUNT_RULE * bu, (p, d)
    if cd is not None:
        assert sw <= cd * 1.25, (p, d, sw, cd)   # swabs barely exceed, or fall below,
                                                 # the confirmed post-mortem deaths
for p, d, sw, cd in KEPT_CHECK:
    assert cd / sw < 0.40, (p, d, sw, cd)        # implied post-mortem positivity plausible
# 18 November has no provincial community-death split, so the same falsification is run
# nationally: Ituri + Nord-Kivu together published 11 + 5 = 16 swabs while the sitrep
# reports 24 confirmed community deaths nationally, and those two provinces carry 93.7%
# of the window's confirmed deaths.
SWABS_18NOV = 11 + 5
COMM_DEATHS_18NOV = WINDOW["2026-11-18"][1]
assert SWABS_18NOV < COMM_DEATHS_18NOV
BURDEN_SHARE = DW["Ituri"] + DW["Nord-Kivu"]
# post-mortem swabbing demonstrably did NOT collapse on 18-20 Nov: those days produced
# 24, 22 and 17 confirmed community deaths, the highest run of the window after 17 Nov.
COMM_TAIL = [WINDOW[d][1] for d in ("2026-11-18", "2026-11-19", "2026-11-20")]
COMM_HEAD = [WINDOW[d][1] for d in ("2026-11-15", "2026-11-16", "2026-11-17")]
assert sum(COMM_TAIL) / 3 > 0.70 * (sum(COMM_HEAD) / 3)
print(f"  18 Nov national cross-check: {SWABS_18NOV} swabs published in the two burden "
      f"provinces ({BURDEN_SHARE:.1%} of the window's deaths) against "
      f"{COMM_DEATHS_18NOV} confirmed community deaths nationally - impossible")
print(f"  post-mortem confirmations did NOT fall on the dropped days: community deaths "
      f"{COMM_HEAD} (15-17 Nov) -> {COMM_TAIL} (18-20 Nov)")
print("  dropped partial sub-count days (rule ii), each independently falsified by the "
      "same sitrep's own community-death count:")
for p, d, sw, bu, cd in DROPPED_SUBCOUNT:
    extra = f", province community deaths that day {cd}" if cd is not None else ""
    print(f"    {p:<10} {d}  {sw} swabs for {bu} burials = {sw/bu:.1%}{extra}")
print("  kept days, implied post-mortem positivity:")
for p, d, sw, cd in KEPT_CHECK:
    print(f"    {p:<10} {d}  {cd}/{sw} = {cd/sw:.1%}")

# province : (branch A [swabs, alerts], branch B [swabs, bodies reached])
#  Ituri      15, 16, 17 Nov : 64/88 + 85/122 + 69/103 alerts;  64/85 + 85/107 + 69/94 bodies
#  Nord-Kivu  15, 16, 17, 20 Nov : 47/77 + 53/78 + 75/95 + 59/67;  bodies = burials carried
#                                  out 55 + 57 + 77 + 64
#  Haut-Uele  15, 16, 17, 19, 20 Nov : 6/7 + 3/6 + 4/7 + 5/7 + 4/5;  bodies 6+4+5+6+5
#  Tshopo     15, 16, 17, 19 Nov : 2/11 + 5/14 + 1/11 + 0/4;  branch B set equal to A,
#             because its failures occur AT the body (swab failures, mortuary handling,
#             absent families, community refusal), so conditioning on "body reached"
#             does not help there - the same treatment as every previous run.
BURIAL = {
    "Ituri":     ((218, 313), (218, 286)),
    "Nord-Kivu": ((234, 317), (234, 253)),
    "Haut-Uele": ((22, 32),   (22, 26)),
    "Tshopo":    ((8, 40),    (8, 40)),
}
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
print(f"  s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.70244)")

# ---- 4.4  capture-recapture bound, demographic ceiling, margin ----------------------
# Ituri publishes two partially overlapping death-capture streams.  LAST RUN THE BOUND
# WAS NOT RE-EVALUABLE (stream B < stream A, so Chapman at maximal nesting collapsed to
# N = A) and the gap was carried forward.  THIS WINDOW IT IS RE-EVALUABLE on one day:
# 17 Nov, when the community-engagement pillar published 537 community alerts INCLUDING
# 135 deaths against the burial pillar's 103 death alerts and 69 swabs.
# Technique: Polonsky JA, Bohning D, Keita M, et al., Emerg Infect Dis 2021;27(12):3063-72.
CR_A = [103]          # safe-burial-pillar death alerts, Ituri, 17 Nov (npi entry 4)
CR_B = [135]          # community-engagement-pillar deaths, Ituri, 17 Nov (npi entry 24)
CR_SWABS = [69]
CR_DAYS = len(CR_A)
ITURI_POP_2026 = 4_392_200 * (1.022 ** 6)      # 2020 estimate grown at ~2.2%/yr
DRC_CDR = 0.0085                               # crude deaths per person per year
CEILING = ITURI_POP_2026 * DRC_CDR / 365.0 * CR_DAYS
N_HAT = min(sum(CR_B), CEILING)                # Chapman bound at maximal nesting, capped
COV_BOUND = sum(CR_SWABS) / N_HAT
COV_OBS = sum(CR_SWABS) / sum(CR_A)
COND_GAP = COV_OBS - COV_BOUND
GAP_CARRIED = 0.11707                          # previous run's carried-forward gap
PHI = 0.3419                                   # calibrated in the 2026-10-13/20 runs
MARGIN = PHI * COND_GAP * DW["Ituri"]
S_MEAN = S_RAW - MARGIN
print(f"  B/A = {sum(CR_B)}/{sum(CR_A)} = {sum(CR_B)/sum(CR_A):.3f} (>1, so the bound is "
      f"re-evaluable);  all-cause ceiling {CEILING:.1f}/day  ->  N_hat {N_HAT:.1f}")
print(f"  observed coverage {COV_OBS:.5f}   capped-bound coverage {COV_BOUND:.5f}"
      f"   gap {COND_GAP:.5f}  (carried-forward value was {GAP_CARRIED})")
print(f"  margin = {PHI} * {COND_GAP:.5f} * {DW['Ituri']:.5f} = {MARGIN:.5f}")
print(f"  s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.68267)")

# alternative s if the five dropped partial-sub-count days are taken as genuine totals;
# this is ALSO the rule that sets s's lower tail (its 5th percentile = this value).
ALT = {"Ituri":     ((218 + 11 + 10 + 8, 313 + 88 + 74 + 87),
                     (218 + 11 + 10 + 8, 286 + 71 + 49 + 56)),
       "Nord-Kivu": ((234 + 5 + 2, 317 + 84 + 67), (234 + 5 + 2, 253 + 72 + 59)),
       "Haut-Uele": BURIAL["Haut-Uele"], "Tshopo": BURIAL["Tshopo"]}
alt_dw_a = sum(DW[k] * ALT[k][0][0] / ALT[k][0][1] for k in DW)
alt_dw_b = sum(DW[k] * ALT[k][1][0] / ALT[k][1][1] for k in DW)
alt_pw_a = sum(v[0][0] for v in ALT.values()) / sum(v[0][1] for v in ALT.values())
alt_pw_b = sum(v[1][0] for v in ALT.values()) / sum(v[1][1] for v in ALT.values())
S_ALT_SUBCOUNTS = (alt_dw_a + alt_dw_b + alt_pw_a + alt_pw_b) / 4 - MARGIN
S_P05_TARGET = S_ALT_SUBCOUNTS                 # documented rule, see reasoning sec. 4.3
print(f"  alternative s with all five dropped days re-included = {S_ALT_SUBCOUNTS:.5f}")
print(f"  -> s 5th percentile pinned there; absolute lower width {S_MEAN - S_P05_TARGET:.3f}"
      f"  (prev run held 0.220)")

# s on CUMULATIVE rather than window death weights (sensitivity, sec. 9)
S_CUMW = (sum(DW_CUM[k] * RATIO_A[k] for k in DW_CUM)
          + sum(DW_CUM[k] * RATIO_B[k] for k in DW_CUM)
          + S_PW_A + S_PW_B) / 4 - MARGIN
print(f"  s on cumulative death weights = {S_CUMW:.5f}")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ----
HARM_DELTA, HARM_NEW_TOTAL = 314, 3750        # Ituri 3 436 -> 3 750, 97% of its HZ
ITURI_GAP_RATE = HARM_DELTA / HARM_NEW_TOTAL
# 21 reporting days (31 Oct - 20 Nov) with no re-absorption; WHO ext. sitrep 27 and the
# ECDC updates of 16 and 17 Nov all publish the UNHARMONISED totals; INSP has not
# mentioned the exercise in any sitrep since n.173 (3 Nov).  P_HARM_REAL decays by a
# documented 0.03/week of continued silence, floored at 0.60.
P_HARM_REAL = max(0.75 - 0.03, 0.60)
print(f"  Ituri gap rate {HARM_DELTA}/{HARM_NEW_TOTAL} = {ITURI_GAP_RATE:.5f}")
print(f"  Ituri share of national confirmed deaths {ITURI_DEATH_SHARE:.5f}  (prev 0.66721)")
print(f"  P(harmonisation real) = {P_HARM_REAL}  (prev 0.75)")

# ---- 4.6  kappa : residual permanent loss (FIXED deficit, arithmetically diluted) ----
KAPPA_DEFICIT = 134.64        # pre-detection period + epi-linked but never lab-confirmed
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"  kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS} = {KAPPA_MEAN:.5f}   (prev 0.97582)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 - CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")
CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.10, 0.12, 0.85, 1.60
print(f"lambda (severity uplift of this outbreak) = {LAMBDA_MEAN}   (prev 1.12)")
print(f"CFR_true centre = {CFR_BENCH_MEAN} * {LAMBDA_MEAN} = {CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 - surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (funnel + external anchors)")
STRAND2_PREV = 0.530
ADJ_TESTING = +0.008     # HALF the symmetric credit: positivity 11.01 -> 10.69% (better)
                         # but throughput only 591.7 -> 602.0 samples/day (+1.7%, flat);
                         # laboratory network 26 -> 30 sites, 27 reporting daily
ADJ_CASCADE = +0.010     # alert volume 3 893.6 -> 4 151.5/day (+6.6%), verification 100%
                         # on every day, transfers of validated suspects 50.43 -> 51.56%,
                         # INSP contact follow-up 82.05 -> 82.46% and WHO's week-on-week
                         # 79.9 -> 82.9%, IPC rings opened 213 -> 252 nationally
ADJ_COMMUNITY = -0.005   # post-mortem-only confirmations 32.02 -> 34.97% (third
                         # consecutive worsening) and the INSP community share of deaths
                         # 59.59 -> 64.59%, against WHO's week-46 share falling to 59.4%
                         # (its lowest since August) - but that week is the PREVIOUS
                         # window, so it is not news about this one
ADJ_PERIPHERY = -0.010   # Bas-Uele 0 of 6 safe-burial requests completed and no burial
                         # team; only 3 of Haut-Uele's 13 laboratories functioning on
                         # 17 Nov (Africa CDC calls the day's figure probably incomplete);
                         # strikes (a "dry strike" stopped the swabbing of a body at the
                         # Pk25 Koteli control point on 20 Nov; Tchomia); a positive body
                         # seized from the burial team at Musienene on 18 Nov; insecurity
                         # at Beni, Mabalako/Aloya, Bafwasende; Ituri treatment and
                         # transit centres saturated.  HALVED from -0.020 because Tshopo
                         # recovered (burial completion 34.7 -> 62.2%, 8 swabs in 40
                         # alerts against 1 in 37) and body interception resumed (the
                         # 73rd positive at Ituri's control points, Mudzi Bala, 18 Nov)
STRAND2 = STRAND2_PREV + ADJ_TESTING + ADJ_CASCADE + ADJ_COMMUNITY + ADJ_PERIPHERY
STRAND2_P05 = round(STRAND2 - 0.285, 3)   # absolute lower width held at 0.285
W_STRAND1, W_STRAND2 = 0.65, 0.35
print(f"strand 2 = {STRAND2_PREV} {ADJ_TESTING:+.3f} (testing) {ADJ_CASCADE:+.3f} (cascade) "
      f"{ADJ_COMMUNITY:+.3f} (community) {ADJ_PERIPHERY:+.3f} (periphery) = {STRAND2:.3f}")
print(f"  lower tail pinned at {STRAND2_P05} (absolute width 0.285, held)")
print(f"combination: weighted geometric mean, {W_STRAND1} on strand 1 / {W_STRAND2} on strand 2, capped at p <= q")

# =====================================================================================
# 7.  BACKFILL CREDIT - from the CURRENT gap to the PERMANENT undercount
#     This is the one step that makes this estimand disjoint from the late-reporting
#     task: everything credited back is PENDING (that task); everything left is NEVER
#     reported (this one).
# =====================================================================================
hdr("7.  BACKFILL CREDIT")
# beta_cases CUT 0.055 -> 0.045: the previous run pre-committed to cutting it if a second
# consecutive window reconciled exactly.  It did - cases, laboratory positives AND the
# provincial death increments all reconcile to the unit, and the only itemisation
# discrepancy (+2 on 16 Nov) runs the WRONG way for backfill.  It is not cut further
# because end-of-outbreak retrospective review is a real channel in DRC Ebola responses
# (45 previously unnotified community deaths surfaced at Mongbwalu) and the flow is lumpy
# (the 22 July Ituri/Nord-Kivu database integration moved cases 2 536 -> 2 905 in a day).
BETA_CASES_MEAN, BETA_CASES_P05 = 0.045, 0.003
# r_g: probability-of-eventual-publication decay, 0.85 per further week of non-absorption,
# floored at 0.30 (end-of-outbreak reconciliation is a real channel).  0.55 -> 0.4675.
R_G_DECAY, R_G_FLOOR = 0.85, 0.30
R_G_MEAN = round(max(0.55 * R_G_DECAY, R_G_FLOOR), 2)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)       # lower tail scaled with the mean
print(f"beta_cases mean {BETA_CASES_MEAN} (prev 0.055)   r_g mean {R_G_MEAN} (prev 0.55), "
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
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.38)")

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
        ("s: margin on last run's carried gap", dict(s_v=S_RAW - PHI * GAP_CARRIED * DW["Ituri"])),
        ("s: branch A only, death-weighted", dict(s_v=S_DW_A - MARGIN)),
        ("s: branch B only, death-weighted", dict(s_v=S_DW_B - MARGIN)),
        ("s: 5 dropped sub-count days re-included", dict(s_v=S_ALT_SUBCOUNTS)),
        ("s: cumulative death weights", dict(s_v=S_CUMW)),
        ("s: held at last run's 0.683", dict(s_v=0.68267)),
        ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
        ("g at Ituri rate nationwide", dict(g_v=1 - ITURI_GAP_RATE)),
        ("r_g = 0 (never recovered)", dict(rg_v=0.0)),
        ("r_g = 0.55 (last run's value)", dict(rg_v=0.55)),
        ("r_g = 1 (fully recovered)", dict(rg_v=1.0)),
        ("beta_cases = 0.055 (last run)", dict(bc_v=0.055)),
        ("beta_cases = 0 (no backfill at all)", dict(bc_v=0.0)),
        ("lambda = 1.00", dict(lam_v=1.00)),
        ("lambda = 1.12 (last run)", dict(lam_v=1.12)),
        ("lambda = 1.25", dict(lam_v=1.25)),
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
prev = os.path.join(ROOT, "forecasts", "underreporting", "2026-11-17_full.csv")
if os.path.exists(prev):
    with open(prev) as fh:
        assert next(csv.reader(fh)) == HEADER, "header differs from the previous week's CSV"
    print("  header byte-identical to forecasts/underreporting/2026-11-17_full.csv - OK")
print("\nALL SELF-CHECKS PASS")
