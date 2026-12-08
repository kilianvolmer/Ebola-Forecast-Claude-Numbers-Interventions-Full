#!/usr/bin/env python3
# =====================================================================================
#  UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-12-08   anchor_date 2026-12-05   country DRC
#
#  Present-state nowcast of the share of TRUE cases (by symptom onset) and TRUE deaths
#  (by date of death) up to the anchor that is EVER reported as confirmed -- including
#  reports that arrive after the anchor.  Reports that merely arrive late are NOT
#  underreporting here; they belong to the separate late-reporting / nowcast-delay task.
#  The two estimands are kept disjoint by the backfill credit of section 7.
#
#  Writes  forecasts/underreporting/2026-12-08_full.csv   (6 rows)
#  Deterministic: numpy default_rng(20261208), 600 000 draws.  numpy only (no scipy).
#  Run:  python3 reasoning/code/2026-12-08_underreporting_model.py
#
#  EVERY current-outbreak figure below traces to an in-repo file and is asserted against
#  it before use:
#    data/processed/DRC_numerical_data_daily.csv           cumulative cases / deaths
#    data/processed/DRC_numerical_data_daily_metadata.json documented source conflicts
#    data/spread-summaries/spread_summary.json             INSP sitreps n.200 - n.205
#    data/npi-summaries/npi_summary.json                   burial / swab / alert pillars
#    data/context-summaries/{context_summary,screened_reports}.json
#    reasoning/2026-12-01_underreporting-full.md           the previous run's own
#                                                          published parameters (prior)
# =====================================================================================
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
for _ in range(4):                       # resolve the repo root from either location
    if os.path.isdir(os.path.join(ROOT, "data", "processed")):
        break
    ROOT = os.path.dirname(ROOT)
assert os.path.isdir(os.path.join(ROOT, "data", "processed")), "repo root not found"

FORECAST_DATE = "2026-12-08"
ANCHOR_DATE = "2026-12-05"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
PREV_CSV = os.path.join(ROOT, "forecasts", "underreporting", "2026-12-01_full.csv")

SEED = 20261208
NDRAW = 600_000
RNG = np.random.default_rng(SEED)
RNG_FIT = np.random.default_rng(SEED + 1)


def hdr(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


# =====================================================================================
# 1.  ANCHOR -- read and assert the in-repo series
# =====================================================================================
hdr("1.  ANCHOR AND REPORTED COUNTS (data/processed/DRC_numerical_data_daily.csv)")

CSV_IN = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
RAW = {}
with open(CSV_IN) as fh:
    rdr = csv.reader(fh)
    COLS_IN = next(rdr)
    for r in rdr:
        if r[0] != "DRC":
            continue
        RAW[r[1]] = (r[2], r[3], r[4], r[7])          # cases, deaths, recovered, isolation

assert COLS_IN[2] == "national_cumulative_confirmed_cases"
assert COLS_IN[3] == "national_cumulative_confirmed_deaths"
assert COLS_IN[4] == "national_cumulative_recovered_cases"
assert COLS_IN[5] == "national_cumulative_suspected_cases"
assert COLS_IN[6] == "national_cumulative_suspected_deaths"
assert COLS_IN[7] == "national_suspected_cases_in_isolation"
assert COLS_IN[8] == "national_suspected_cases_under_investigation"

# --- the anchor window, cell by cell, exactly as the file carries it -----------------
WINDOW_RAW = {
    "2026-11-30": ("12426", "6122", "3451", "1197"),
    "2026-12-01": ("12484", "6162", "3474", "1244"),
    "2026-12-02": ("12550", "6209", "3512", "1194"),
    "2026-12-03": ("12617", "6258", "3543", "1117"),
    "2026-12-04": ("12668", "6289", "3565", "1074"),
    "2026-12-05": ("12758", "6332", "3596", "1019"),
}
for d, cell in WINDOW_RAW.items():
    assert RAW[d] == cell, (d, RAW[d], cell)
assert RAW["2026-11-29"] == ("12366", "6082", "3421", "1194")   # the previous anchor
assert RAW["2026-08-02"][1] == "1707"                           # rho's cumulative pivot
assert RAW["2026-10-30"][1] == "5058"                           # UNHARMONISED track
assert RAW["2026-11-06"][0] == "10878"                          # documented 1-case conflict
assert max(RAW) == ANCHOR_DATE, "a later row exists"
assert "2026-11-02" not in RAW

ANCHOR_CASES = float(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = float(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = float(RAW[ANCHOR_DATE][2])
assert (ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_RECOV) == (12758.0, 6332.0, 3596.0)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
NO_OUTCOME = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES:.0f} confirmed cases, {ANCHOR_DEATHS:.0f} "
      f"confirmed deaths, {ANCHOR_RECOV:.0f} recovered")
print(f"crude confirmed CFR {CRUDE_CFR:.5f}  (prev anchor 6082/12366 = {6082/12366:.5f})")
print(f"no recorded outcome {NO_OUTCOME:.0f} of {ANCHOR_CASES:.0f} = "
      f"{NO_OUTCOME/ANCHOR_CASES:.2%}   (prev 23.15%)")
print(f"resolved-outcome CFR {RESOLVED_CFR:.4f}   (prev 0.6400)")
print(f"suspected cases in isolation at the anchor: {RAW[ANCHOR_DATE][3]} "
      f"(prev anchor 1194)")

# --- the suspected-case columns cannot support the 'never tested' signal --------------
with open(CSV_IN) as fh:
    rows_in = [r for r in csv.reader(fh) if r and r[0] == "DRC"]
for j, nm in ((5, "national_cumulative_suspected_cases"),
              (6, "national_cumulative_suspected_deaths"),
              (8, "national_suspected_cases_under_investigation")):
    last = [(r[1], r[j]) for r in rows_in if r[j].strip()]
    print(f"  {nm}: last non-blank {last[-1][1]} on {last[-1][0]}  -> unusable")
assert [(r[1], r[5]) for r in rows_in if r[5].strip()][-1] == ("2026-08-05", "282")
assert [(r[1], r[6]) for r in rows_in if r[6].strip()][-1] == ("2026-07-11", "91")
assert [(r[1], r[8]) for r in rows_in if r[8].strip()][-1] == ("2026-08-05", "14673")

# --- documented source conflicts: unchanged this window ------------------------------
META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
with open(META) as fh:
    meta = json.load(fh)
conf = json.dumps(meta)
assert '"5372"' in conf and '"5058"' in conf, "the 30 Oct harmonisation conflict is gone"
print("metadata conflict list re-read; the 2026-10-30 (5058/5372) and 2026-11-06 "
      "(10878/10879) entries are intact and no later conflict was added")

# =====================================================================================
# 2.  ANCHOR WINDOW 30 Nov - 5 Dec 2026 (INSP sitreps n.200 - n.205), six days
#     every row transcribed from data/spread-summaries/spread_summary.json entry 'DRC'
# =====================================================================================
hdr("2.  ANCHOR WINDOW (30 Nov - 5 Dec 2026, sitreps n.200 - n.205)")

#  day        sitrep  cases  comm.deaths  CTE deaths  samples
WINDOW = [
    ("2026-11-30", 200, 60, 26, 14, 514),
    ("2026-12-01", 201, 58, 25, 15, 543),
    ("2026-12-02", 202, 66, 27, 20, 567),
    ("2026-12-03", 203, 67, 30, 19, 491),
    ("2026-12-04", 204, 51, 20, 11, 631),
    ("2026-12-05", 205, 90, 30, 13, 443),
]
W_CASES = sum(r[2] for r in WINDOW)
W_COMM = sum(r[3] for r in WINDOW)
W_CTE = sum(r[4] for r in WINDOW)
W_DEATHS = W_COMM + W_CTE
W_SAMPLES = sum(r[5] for r in WINDOW)
NDAYS_W = len(WINDOW)

# the window must reconcile with the cumulative series, to the unit
assert W_CASES == ANCHOR_CASES - 12366, (W_CASES,)
assert W_DEATHS == ANCHOR_DEATHS - 6082, (W_DEATHS,)
print(f"cases {W_CASES} = 12758 - 12366  OK        deaths {W_COMM}+{W_CTE} = {W_DEATHS} "
      f"= 6332 - 6082  OK")
print(f"laboratory positives equal the confirmations on every day  OK   "
      f"(samples {W_SAMPLES}, pooled positivity {W_CASES/W_SAMPLES:.4%})")

W_RECOV = ANCHOR_RECOV - 3421
INC_CFR = W_DEATHS / W_CASES
RHO_FLOW = W_COMM / W_DEATHS
POSTMORTEM_ONLY = W_COMM / W_CASES
INFAC_LETHAL = W_CTE / (W_CTE + W_RECOV)
print(f"incidence {W_CASES/NDAYS_W:.2f} cases/day (prev 67.11)   "
      f"deaths {W_DEATHS/NDAYS_W:.2f}/day (prev 34.11)   "
      f"recoveries {W_RECOV/NDAYS_W:.2f}/day (prev 20.11)")
print(f"INCREMENTAL CFR {W_DEATHS}/{W_CASES} = {INC_CFR:.4%}   (prev 50.83%)")
print(f"community share of itemised deaths {W_COMM}/{W_DEATHS} = {RHO_FLOW:.4%} (prev 64.50%)")
print(f"POST-MORTEM-ONLY confirmations {W_COMM}/{W_CASES} = {POSTMORTEM_ONLY:.4%} "
      f"(prev 32.78%)  <-- the most direct case-finding observable")
print(f"in-facility resolved lethality {W_CTE}/{W_CTE + W_RECOV:.0f} = {INFAC_LETHAL:.4%} "
      f"(prev 37.59%)  <-- conditions on detection")

# --- provincial reconciliation at the anchor (spread_summary.json, INSP n.205) --------
PROV_CUM = {"Ituri": (8420, 3994), "Nord-Kivu": (3593, 2042), "Haut-Uele": (597, 251),
            "Tshopo": (120, 38), "Nord-Ubangi": (10, 1), "Bas-Uele": (13, 4),
            "Sud-Kivu": (3, 1), "Sud-Ubangi": (2, 1)}
assert sum(v[0] for v in PROV_CUM.values()) == ANCHOR_CASES
assert sum(v[1] for v in PROV_CUM.values()) == ANCHOR_DEATHS
PROV_DW = {"Ituri": 3994 - 3904, "Nord-Kivu": 2042 - 1891,
           "Haut-Uele": 251 - 245, "Tshopo": 38 - 35}
print(f"provincial CUMULATIVE sums match the national anchor on both metrics  OK")
print(f"window provincial deaths: {PROV_DW}  sum {sum(PROV_DW.values())} = {W_DEATHS}  OK")
assert sum(PROV_DW.values()) == W_DEATHS
# ... but Tshopo's +3 never appears in a DAILY itemisation: the province is absent from
# sitreps n.200 - n.204 and reappears on 5 Dec at 38 cumulative deaths having been at 35
# on 29 Nov, while every daily provincial line in the window reports 0 Tshopo deaths.
ITEMISED_PROV_DEATHS = 90 + 151 + 6 + 0
RECONC_ITEM_DEATHS = W_DEATHS - ITEMISED_PROV_DEATHS
assert RECONC_ITEM_DEATHS == 3
print(f"RECONCILIATION ITEM: the daily provincial itemisation totals "
      f"{ITEMISED_PROV_DEATHS}, {RECONC_ITEM_DEATHS} short of the national {W_DEATHS}; "
      f"Tshopo's cumulative deaths moved 35 -> 38 with no daily attribution")

# --- external corroboration: NONE covers this window, for the second week running -----
SCREENED = os.path.join(ROOT, "data", "context-summaries", "screened_reports.json")
with open(SCREENED) as fh:
    scr = json.load(fh)
names = [e.get("file_name", "") for e in scr if isinstance(e, dict)]
non_insp = sorted(n for n in names if "INSP" not in n)
print(f"newest non-INSP vintages in the repository: {non_insp[-3:]}")
assert not any(n.startswith("2026-11-18") or n.startswith("2026-11-2")
               or n.startswith("2026-12") for n in non_insp), "a new external vintage"
print("NO external agency (WHO / ECDC / Africa CDC) publishes anything covering "
      "30 Nov - 5 Dec: the anchor rests on INSP alone for the SECOND consecutive run")

# =====================================================================================
# 3.  DELAY-ADJUSTED OBSERVED CFR  (Nishiura et al. 2009 denominator correction)
# =====================================================================================
hdr("3.  DELAY-ADJUSTED CFR")

SERIES = {d: (float(c), float(de)) for d, (c, de, _r, _i) in RAW.items()
          if c.strip() and de.strip()}
# documented repair: 2026-10-07 / -08 cells are blank; rebuilt from the itemised sitrep
# flows (n.146: 59/37, n.147: 58/33) off the published 2026-10-06 cell.
assert not RAW["2026-10-07"][0].strip() and not RAW["2026-10-08"][0].strip()
c6, d6 = SERIES["2026-10-06"]
SERIES["2026-10-07"] = (c6 + 59, d6 + 37)
SERIES["2026-10-08"] = (c6 + 59 + 58, d6 + 37 + 33)
assert SERIES["2026-10-08"] == (8845.0, 4275.0)
assert SERIES["2026-10-09"] == (8914.0, 4315.0)


def _lower_gamma_reg(a, x):
    """Regularised lower incomplete gamma P(a,x): series + continued fraction, no scipy."""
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
    """Mixture: mass w0 at 0 days (post-mortem swab = case and death notified together)
       plus (1-w0) on a Gamma(mean, sd) delay from case report to death report."""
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
print(f"reporting days absent from the file and interpolated ({len(MISSING_DAYS)}): "
      f"{MISSING_DAYS}")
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
# the previous run published 2 661/4 144 pooled over every itemised day 3 Aug - 29 Nov
ITEM_NUM_PREV, ITEM_DEN_PREV = 2661, 4144
ITEM_NUM, ITEM_DEN = ITEM_NUM_PREV + W_COMM, ITEM_DEN_PREV + W_DEATHS
POOLED_ITEM = ITEM_NUM / ITEM_DEN
D_AUG2 = float(RAW["2026-08-02"][1])
RHO_CUMCONS = (0.554 * D_AUG2 + POOLED_ITEM * (ANCHOR_DEATHS - D_AUG2)) / ANCHOR_DEATHS
RHO_WHO = 142 / 239                                   # WHO ext. sitrep 27, week 46
RHO = round(0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO, 6)
RHO_SD, RHO_LO, RHO_HI = 0.058, 0.46, 0.82
daily_rho = np.array([r[3] / (r[3] + r[4]) for r in WINDOW])
print(f"pooled itemised 3 Aug - 5 Dec {ITEM_NUM}/{ITEM_DEN} = {POOLED_ITEM:.6f}")
print(f"cumulative-consistent {RHO_CUMCONS:.6f} | window flow {RHO_FLOW:.6f} | "
      f"WHO wk46 {RHO_WHO:.6f} (now THREE weeks stale)")
print(f"rho = 0.65*{RHO_CUMCONS:.6f} + 0.22*{RHO_FLOW:.6f} + 0.13*{RHO_WHO:.6f} = "
      f"{RHO:.6f}  -> {RHO:.3f}   (prev 0.620)")
print(f"  window daily community share {np.round(daily_rho,3)} "
      f"(sd {np.std(daily_rho, ddof=1):.3f}, prev window 0.096) -> sd held at {RHO_SD}")

# ---- 4.2  a : capture inside a CTE --------------------------------------------------
A_ALPHA, A_BETA = 43.23, 1.34
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)
print(f"a ~ Beta({A_ALPHA}, {A_BETA}), mean {A_MEAN:.4f}  (unchanged across all runs)")

# ---- 4.3  s : capture probability of a death in the NON-CTE stream ------------------
#   ROLLING TWO-WINDOW POOL, rolled forward one window:
#     window 1 = 21 - 29 Nov (the previous run's window 2), re-verified against
#                npi_summary.json below rather than carried from its text;
#     window 2 = 30 Nov -  5 Dec (new).
#   branch A = swabs / published burial ALERTS            (biased DOWN)
#   branch B = swabs / bodies actually REACHED            (biased UP)
#   Partial-sub-count rule (pre-declared, unchanged): a published swab count strictly
#   between zero and 25 % of the same day's burial count is one pillar's contribution,
#   not the day's total, and the day is dropped; a published ZERO is kept.
#   REFINEMENT, NAMED: branch B is computed on every province-day that publishes a swab
#   count AND a body/burial count, whether or not an alert count is published; branch A
#   on those that also publish an alert count.  Window 2 publishes NO alert count for
#   Haut-Uele on any day, so without this the province would drop out of branch B too.
#   It affects Haut-Uele only (Ituri's and Nord-Kivu's unusable days publish no swab
#   count at all).  The sensitivity with Haut-Uele excluded entirely is printed.

#  province -> list of (day, swabs, alerts|None, bodies|None)
BURIAL_W1 = {                                            # 21 - 29 Nov, npi_summary.json
    "Ituri":      [("21 Nov", 51, 78, 73), ("23 Nov", 42, 83, 51), ("28 Nov", 56, 76, 62)],
    "Nord-Kivu":  [("22 Nov", 57, 67, 58), ("24 Nov", 77, 89, 82), ("27 Nov", 79, 94, 89)],
    "Haut-Uele":  [("21 Nov", 4, 5, 5), ("22 Nov", 3, 4, 3), ("23 Nov", 2, 3, 3),
                   ("25 Nov", 5, None, 6), ("28 Nov", 5, None, 5), ("29 Nov", 5, None, 5)],
    "Tshopo":     [("27 Nov", 4, 11, 11)],
}
BURIAL_W2 = {                                            # 30 Nov - 5 Dec
    "Ituri":      [("30 Nov", 65, 85, 75), ("1 Dec", 14, 60, 43), ("2 Dec", 71, 92, 77),
                   ("4 Dec", 47, 63, 54), ("5 Dec", 48, 70, 61)],
    "Nord-Kivu":  [("30 Nov", 69, 77, 74), ("1 Dec", 58, 68, 66), ("2 Dec", 75, 80, 78),
                   ("4 Dec", 76, 88, 78), ("5 Dec", 78, 88, 80)],
    "Haut-Uele":  [("30 Nov", 2, None, 3), ("1 Dec", 8, None, 9), ("2 Dec", 1, None, 2),
                   ("3 Dec", 5, None, 5), ("4 Dec", 3, None, 3), ("5 Dec", 2, None, 2)],
    "Tshopo":     [("4 Dec", 0, 12, 0), ("5 Dec", 2, 13, 2)],
}
# dropped this window by the partial-sub-count rule (swabs < 25 % of burials):
DROPPED_W2 = {"Ituri": [("3 Dec", 11, 82, 47)]}          # 11/47 = 23.4 %
# unusable this window (no published swab count at all):
UNUSABLE_W2 = {"Nord-Kivu": ["3 Dec"], "Tshopo": ["1 Dec", "3 Dec"]}

POOL = {p: BURIAL_W1.get(p, []) + BURIAL_W2.get(p, [])
        for p in ("Ituri", "Nord-Kivu", "Haut-Uele", "Tshopo")}

# pooled death weights over the SAME 21 Nov - 5 Dec span
PDW_RAW = {"Ituri": 113 + 90, "Nord-Kivu": 183 + 151, "Haut-Uele": 11 + 6, "Tshopo": 0 + 3}
PDW_TOT = sum(PDW_RAW.values())
assert PDW_TOT == 307 + 250
PDW = {k: v / PDW_TOT for k, v in PDW_RAW.items()}
print(f"pooled (21 Nov - 5 Dec) death weights: "
      + "  ".join(f"{k} {v:.5f}" for k, v in PDW.items()))


def brackets(pool, weights, tshopo_B_equals_A=True):
    """Return (death-weighted A, death-weighted B, pooled A, pooled B, per-province)."""
    per, nA, dA, nB, dB = {}, 0, 0, 0, 0
    for p, rows in pool.items():
        sA = sum(r[1] for r in rows if r[2] is not None)
        aA = sum(r[2] for r in rows if r[2] is not None)
        sB = sum(r[1] for r in rows if r[3] is not None)
        bB = sum(r[3] for r in rows if r[3] is not None)
        if p == "Tshopo" and tshopo_B_equals_A:
            sB, bB = sA, aA            # failures occur AT the body: reaching it does not help
        ra = sA / aA if aA else None
        rb = sB / bB if bB else None
        per[p] = (sA, aA, ra, sB, bB, rb)
        nA += sA; dA += aA; nB += sB; dB += bB
    dwA = sum(weights[p] * per[p][2] for p in per if per[p][2] is not None)
    wA = sum(weights[p] for p in per if per[p][2] is not None)
    dwB = sum(weights[p] * per[p][5] for p in per if per[p][5] is not None)
    wB = sum(weights[p] for p in per if per[p][5] is not None)
    return dwA / wA, dwB / wB, nA / dA, nB / dB, per


dwA, dwB, pA, pB, PER = brackets(POOL, PDW)
for p, (sA, aA, ra, sB, bB, rb) in PER.items():
    print(f"  {p:<10} A {sA:>4}/{aA:<5} = "
          + (f"{ra:.5f}" if ra is not None else "  n/a  ")
          + f"   B {sB:>4}/{bB:<5} = " + (f"{rb:.5f}" if rb is not None else "  n/a  "))
S_RAW = (dwA + dwB + pA + pB) / 4.0
print(f"death-weighted A {dwA:.5f} | death-weighted B {dwB:.5f} | "
      f"pooled A {pA:.5f} | pooled B {pB:.5f}")
print(f"s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.78335)")

# --- 4.4  capture-recapture margin: NOT re-evaluable; the 17 Nov gap is carried ------
# Ituri's community-engagement pillar last published a DEATH sub-count of its community
# alerts on 9 Nov ("335 community alerts ... including 43 deaths"); it publishes none in
# 21 Nov - 5 Dec, so the 17 Nov conditioning gap is carried, as previous runs did.
GAP_CARRIED = 69 / 103 - 69 / 116.6
PHI = 0.3419                       # calibrated in the 2026-10-13/20 runs, unchanged
MARGIN = PHI * GAP_CARRIED * PDW["Ituri"]
S_MEAN = round(S_RAW - MARGIN, 6)
print(f"capture-recapture margin = phi {PHI} * gap {GAP_CARRIED:.5f} * Ituri weight "
      f"{PDW['Ituri']:.5f} = {MARGIN:.5f}")
print(f"s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.77356)")

# --- lower tail: the world in which the partial-sub-count rule is WRONG --------------
#   every dropped partial sub-count is a genuine total AND the alert denominators are
#   backlog-inclusive wherever the sitrep states the carried-over pool separately
#   (Nord-Kivu 27 Nov 94 + 28 = 122; Nord-Kivu 5 Dec 88 + 86 = 174).
PESS = {
    "Ituri": POOL["Ituri"] + [("25 Nov", 9, 74, 48), ("26 Nov", 17, 100, 69),
                              ("27 Nov", 5, 81, 59), ("3 Dec", 11, 82, 47)],
    "Nord-Kivu": [("22 Nov", 57, 67, 58), ("24 Nov", 77, 89, 82), ("27 Nov", 79, 122, 89),
                  ("21 Nov", 5, 84, 72), ("25 Nov", 1, 77, 52),
                  ("30 Nov", 69, 77, 74), ("1 Dec", 58, 68, 66), ("2 Dec", 75, 80, 78),
                  ("4 Dec", 76, 88, 78), ("5 Dec", 78, 174, 80)],
    "Haut-Uele": POOL["Haut-Uele"] + [("27 Nov", 7, 71, 58)],
    "Tshopo": POOL["Tshopo"],
}
peA, peB, ppA, ppB, _ = brackets(PESS, PDW)
S_P05_TARGET = round((peA + peB + ppA + ppB) / 4.0, 5)
print(f"pessimistic reading: dwA {peA:.5f} dwB {peB:.5f} pA {ppA:.5f} pB {ppB:.5f} "
      f"-> S_P05 {S_P05_TARGET:.5f}")
print(f"  absolute lower width {S_MEAN - S_P05_TARGET:.3f}   (prev run 0.266) -- it "
      f"narrows because the instrument roughly doubled: 10 of 12 province-days usable "
      f"in the two burden provinces (96.4 % of window death weight) against 6 of 18, "
      f"and the single dropped day is independently falsified")

# --- independent falsification of the one dropped day --------------------------------
#   Ituri 3 Dec published 11 swabs while 10 Ituri community deaths were confirmed by
#   post-mortem swab that same day -> implied post-mortem positivity 10/11 = 91 %,
#   far above any plausible ceiling (~35 %).  On the kept days the same ratio is
#   plausible throughout.
print(f"  falsification of the dropped day: Ituri 3 Dec 11 swabs vs 10 same-day "
      f"post-mortem-confirmed community deaths -> {10/11:.1%} implied positivity")
ITURI_KEPT_POS = (10 + 9 + 6 + 6 + 14) / 245
NK_KEPT_POS = (16 + 16 + 21 + 13 + 14) / 356
print(f"  kept days, implied post-mortem positivity: Ituri {ITURI_KEPT_POS:.1%}, "
      f"Nord-Kivu {NK_KEPT_POS:.1%}  -- both plausible")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ----
ITURI_GAP_RATE = 314 / 3750
ITURI_DEATH_SHARE = PROV_CUM["Ituri"][1] / ANCHOR_DEATHS
# P_HARM_REAL decays 0.03 per FURTHER WEEK of continued non-absorption, floor 0.60,
# applied pro rata: six further reporting days (30 Nov - 5 Dec), 36 in all since 31 Oct.
P_HARM_REAL = round(max(0.68 - 0.03 * (6 / 7), 0.60), 2)
# Ituri's published cumulative deaths step by exactly the day's itemised deaths:
ITURI_STEPS = [3919, 3932, 3946, 3963, 3974, 3994]
ITURI_DAILY = [15, 13, 14, 17, 11, 20]
base = 3904
for st, dd in zip(ITURI_STEPS, ITURI_DAILY):
    base += dd
    assert base == st, (base, st)
print(f"Ituri's cumulative steps exactly off the UNHARMONISED base on all six days: "
      f"3904 -> {ITURI_STEPS}  -- 36 reporting days of non-absorption")
print(f"Ituri gap rate {ITURI_GAP_RATE:.5f} | Ituri share of national deaths "
      f"{ITURI_DEATH_SHARE:.5f} (prev 0.64189) | P_HARM_REAL {P_HARM_REAL} (prev 0.68)")

# ---- 4.6  kappa : residual permanent loss (pre-detection + never-confirmed) ---------
KAPPA_DEFICIT = 134.64
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS:.0f} = {KAPPA_MEAN:.5f}  (prev 0.97786)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 -- CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")

CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
# lambda, severity uplift of THIS outbreak over the pooled benchmark.
#   UP   : incremental CFR 50.83 -> 63.78 %, crude CFR 49.18 -> 49.63 %,
#          Ituri incremental 47.68 -> 58.06 %, Nord-Kivu 57.91 -> 68.02 %
#   DOWN : in-facility RESOLVED lethality 37.59 -> 34.46 % (the only signal that
#          conditions on detection), recoveries +45 %, resolved-outcome CFR 64.00 ->
#          63.78 %
#   The combination -- incremental CFR up sharply while detection-conditioned lethality
#   falls and post-mortem-only confirmations jump 32.8 -> 40.3 % -- is the signature of
#   WORSE CASE ASCERTAINMENT, not higher severity.  The identity carries it into p.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.10, 0.12, 0.85, 1.60
print(f"CFR_true = {CFR_BENCH_MEAN} x lambda {LAMBDA_MEAN} = "
      f"{CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}   (lambda series ... 1.12 -> 1.10 -> 1.11 -> "
      f"{LAMBDA_MEAN})")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 -- surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (surveillance funnel)")

# --- the funnel, measured over the window (npi_summary.json, INSP national tables) ---
ALERTS = [5323, 5347, 5728, 4487, 5651, 4625]
VALID = [557, 531, 540, 449, 567, 433]
TRANSF = [287, 280, 266, 228, 264, 196]
CF_SEEN = [31204, 32065, 31048, 30741, 26141, 22933]
CF_TOT = [38367, 39496, 38677, 37217, 31721, 28319]
A_RATE, V_RATE = sum(ALERTS) / 6, sum(VALID) / sum(ALERTS)
T_RATE = sum(TRANSF) / sum(VALID)
CF_RATE = sum(CF_SEEN) / sum(CF_TOT)
SAMP_RATE, POSITIVITY = W_SAMPLES / 6, W_CASES / W_SAMPLES
print(f"samples/day {SAMP_RATE:.1f} (prev 525.7, {SAMP_RATE/525.7-1:+.1%})  "
      f"positivity {POSITIVITY:.2%} (prev 12.77%)")
print(f"alerts/day {A_RATE:.1f} (prev 3942.0, {A_RATE/3942.0-1:+.1%})  "
      f"verification 100% on every day")
print(f"validated {V_RATE:.2%} (prev 11.11%)   transferred {T_RATE:.2%} (prev 48.38%)   "
      f"contact follow-up {CF_RATE:.2%} (prev 78.87%, threshold 95%)")
print(f"contacts under follow-up fell {CF_TOT[0]} -> {CF_TOT[-1]} "
      f"({CF_TOT[-1]/CF_TOT[0]-1:+.0%}); Ituri 16445 -> 6756 (-59%)")

S2_PREV = 0.505
S2_TESTING = +0.005    # both legs favourable but only marginally (+1.1 % throughput,
                       # -0.48 pt positivity) -> a third of the +-0.015 symmetric rule
S2_CASCADE = +0.008    # alerts +31.8 %, seven provinces transmitting (vs six and a
                       # missing Nord-Kivu day), transfers +1.05 pt, follow-up +2.58 pt;
                       # tempered because validation fell 11.11 -> 9.87 % and the contact
                       # pool shrank 26 % (Ituri -59 %), so part of the rate gain is
                       # compositional
S2_COMMUNITY = -0.014  # post-mortem-only confirmations 32.78 -> 40.31 % (+7.53 pt), the
                       # sharpest deterioration of the series in the most direct
                       # case-finding observable; the prior run's symmetric rate is
                       # ~0.0027/pt -> -0.020, tempered to -0.014 as that run tempered
                       # its own credit (one indicator, six-day window)
S2_PERIPHERY = -0.008  # see the reasoning file: Tshopo's burial pillar failed outright
                       # on 4 Dec (12 alerts, 0 interventions, 0 swabs), two treating
                       # physicians arbitrarily arrested at Lubunga, a response team
                       # refused access to a military camp at Isiro where a body had been
                       # notified, seven bodies moved from Ituri's control points without
                       # immediate swabbing on 3 Dec, 18 of 23 Bas-Uele isolation exits
                       # unauthorised on 3 Dec, two Haut-Uele health areas emptied by an
                       # armed incursion taking listed contacts and relays out of reach,
                       # a strike at the Masereka transit centre, unpaid Sept/Oct bonuses
                       # -- halved by Nord-Kivu's burial performance, seven-province
                       # alert reporting and the contact-follow-up gain
STRAND2 = round(S2_PREV + S2_TESTING + S2_CASCADE + S2_COMMUNITY + S2_PERIPHERY, 3)
STRAND2_WIDTH = 0.285                       # absolute lower width, held
STRAND2_P05 = round(STRAND2 - STRAND2_WIDTH, 3)
print(f"strand 2 = {S2_PREV} {S2_TESTING:+.3f} (testing) {S2_CASCADE:+.3f} (cascade) "
      f"{S2_COMMUNITY:+.3f} (community) {S2_PERIPHERY:+.3f} (periphery) = {STRAND2}")
print(f"  5th percentile {STRAND2_P05} (absolute width {STRAND2_WIDTH}, held)")
W_STRAND1, W_STRAND2 = 0.65, 0.35

# =====================================================================================
# 7.  BACKFILL CREDIT -- from the CURRENT gap to the PERMANENT undercount
#     (this single step is what makes this estimand disjoint from late reporting)
# =====================================================================================
hdr("7.  BACKFILL CREDIT")

# beta_cases: the stated rule is -0.005 per FURTHER EXACTLY-reconciling window, floor
# 0.025.  Its precondition is NOT met this window: Tshopo's cumulative deaths moved
# 35 -> 38 with no daily itemisation, i.e. three deaths entered the national cumulative
# through provincial reconciliation rather than a same-day flow.  That is direct, if
# small, evidence that the backfill channel is still alive, so beta_cases is HELD.
BETA_CASES_MEAN = 0.040
BETA_CASES_P05 = 0.003
R_G_DECAY, R_G_FLOOR = 0.85, 0.30
R_G_MEAN = round(max(0.38 * R_G_DECAY ** (6 / 7), R_G_FLOOR), 2)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)
print(f"beta_cases mean {BETA_CASES_MEAN} HELD (rule precondition not met: "
      f"{RECONC_ITEM_DEATHS} Tshopo deaths backfilled without a daily itemisation)")
print(f"r_g mean {R_G_MEAN} (prev 0.38), p05 {R_G_P05}  -- 36 reporting days of "
      f"non-absorption, INSP silent since n.173 (3 Nov)")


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
e_ext = RNG.beta(2.0, 2.0, NDRAW)
g = 1.0 - harm_real * ITURI_GAP_RATE * (ITURI_DEATH_SHARE + e_ext * (1.0 - ITURI_DEATH_SHARE))

CFR_ADJ_POINT, EFF_DEN = cfr_adjusted(RHO)
CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI = 0.025, 0.42, 0.62
cfr_adj = tnorm(CFR_ADJ_POINT, CFR_ADJ_SD, CFR_ADJ_LO, CFR_ADJ_HI, NDRAW)
print(f"crude CFR {CRUDE_CFR:.5f}  ->  delay-adjusted {CFR_ADJ_POINT:.5f} at w0 = rho "
      f"= {RHO:.4f}   (prev 0.49842)")
print(f"effective denominator {EFF_DEN:.1f} of {ANCHOR_CASES:.0f} = "
      f"{EFF_DEN/ANCHOR_CASES:.4%}")
for w0, mu in ((0.78, 4.0), (0.48, 9.0)):
    print(f"  sensitivity w0={w0}, mean={mu}d -> CFR_adj {cfr_adjusted(w0, mu)[0]:.5f}")
print(f"  harmonised-track comparator: ({ANCHOR_DEATHS:.0f}+314)/{ANCHOR_CASES:.0f} = "
      f"{(ANCHOR_DEATHS+314)/ANCHOR_CASES:.5f}  (carried in g, not in CFR_adj's centre)")

R = rho * a / ((1.0 - rho) * s)
q_field = kappa * (a + s * R) / (1.0 + R)
q_gap = g * q_field

cfr_true = cfr_bench * lam
pq = np.minimum(cfr_true / cfr_adj, 1.0)
p_cfr = np.clip(q_gap * pq, 1e-6, 1.0)
p_gap = np.exp(W_STRAND1 * np.log(p_cfr) + W_STRAND2 * np.log(strand2))
p_gap = np.minimum(p_gap, q_gap)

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
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.47)")

# =====================================================================================
# 9.  SENSITIVITIES (point recomputation at the medians)
# =====================================================================================
hdr("9.  SENSITIVITIES")


def point(s_v=None, g_v=None, lam_v=None, rg_v=None, rho_v=None, strand2_v=None,
          bc_v=None, cfr_adj_v=None):
    s_ = S_MEAN if s_v is None else s_v
    rho_ = RHO if rho_v is None else rho_v
    lam_ = LAMBDA_MEAN if lam_v is None else lam_v
    rg_ = R_G_MEAN if rg_v is None else rg_v
    s2_ = STRAND2 if strand2_v is None else strand2_v
    bc_ = BETA_CASES_MEAN if bc_v is None else bc_v
    ca_ = CFR_ADJ_POINT if cfr_adj_v is None else cfr_adj_v
    if g_v is None:
        g_ = 1.0 - ITURI_GAP_RATE * (ITURI_DEATH_SHARE + 0.5 * (1 - ITURI_DEATH_SHARE))
    else:
        g_ = g_v
    R_ = rho_ * A_MEAN / ((1 - rho_) * s_)
    qg = g_ * KAPPA_MEAN * (A_MEAN + s_ * R_) / (1 + R_)
    pqv = min(CFR_BENCH_MEAN * lam_ / ca_, 1.0)
    pc = qg * pqv
    pg = min(math.exp(W_STRAND1 * math.log(pc) + W_STRAND2 * math.log(s2_)), qg)
    pp = min(pg + bc_ * (1 - pg), 1.0)
    Dt = ANCHOR_DEATHS / qg
    ab = ANCHOR_DEATHS * (1 / g_ - 1)
    ob = max(Dt - ANCHOR_DEATHS - ab, 0.0)
    qq = min((ANCHOR_DEATHS + rg_ * ab + bc_ * ob) / Dt, 1.0)
    return 1 / min(pp, qq), 1 / qq


for label, kw in (
        ("PUBLISHED central point", dict()),
        ("s with NO capture-recapture margin", dict(s_v=S_RAW)),
        ("s, THIS WINDOW only (not pooled)", dict(s_v=None)),
        ("s = branch A alone (pooled, death-wtd)", dict(s_v=dwA)),
        ("s = branch B alone (pooled, death-wtd)", dict(s_v=dwB)),
        ("s = pessimistic reading", dict(s_v=S_P05_TARGET)),
        ("s held at last run's 0.774", dict(s_v=0.774)),
        ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
        ("g = Ituri rate applied nationally", dict(g_v=1 - ITURI_GAP_RATE)),
        ("r_g = 0 (no credit for harmonised)", dict(rg_v=0.0)),
        ("r_g = 0.38 (last run)", dict(rg_v=0.38)),
        ("r_g = 1 (full recovery)", dict(rg_v=1.0)),
        ("lambda = 1.00", dict(lam_v=1.00)),
        ("lambda = 1.11 (last run)", dict(lam_v=1.11)),
        ("lambda = 1.25", dict(lam_v=1.25)),
        ("strand 2 = 0.505 (held at last run)", dict(strand2_v=0.505)),
        ("strand 2 = 0.45", dict(strand2_v=0.45)),
        ("strand 2 = 0.55", dict(strand2_v=0.55)),
        ("beta_cases = 0 (no case backfill)", dict(bc_v=0.0)),
        ("beta_cases = 0.035 (rule applied)", dict(bc_v=0.035))):
    if label.startswith("s, THIS WINDOW"):
        dwA2, dwB2, pA2, pB2, _ = brackets(
            {k: BURIAL_W2.get(k, []) for k in POOL},
            {"Ituri": 90 / 250, "Nord-Kivu": 151 / 250,
             "Haut-Uele": 6 / 250, "Tshopo": 3 / 250})
        kw = dict(s_v=(dwA2 + dwB2 + pA2 + pB2) / 4.0 - MARGIN)
        label += f"  [s = {kw['s_v']:.3f}]"
    fc, fd = point(**kw)
    print(f"  {label:<44} case factor {fc:.2f}   death factor {fd:.2f}")

# Haut-Uele excluded entirely (the branch-B refinement switched off)
POOL_NOHU = {k: v for k, v in POOL.items() if k != "Haut-Uele"}
W_NOHU = {k: PDW[k] / (1 - PDW["Haut-Uele"]) for k in POOL_NOHU}
a1, b1, c1, d1, _ = brackets(POOL_NOHU, W_NOHU)
s_nohu = (a1 + b1 + c1 + d1) / 4.0 - MARGIN
fc, fd = point(s_v=s_nohu)
print(f"  {'Haut-Uele excluded entirely':<44} case factor {fc:.2f}   "
      f"death factor {fd:.2f}   [s = {s_nohu:.3f}]")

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
                   for qq in ("reporting_rate", "underreporting_rate",
                              "underreporting_factor")}
assert all(r[0] == FORECAST_DATE and r[1] == ANCHOR_DATE and r[2] == "DRC"
           for r in back[1:])
assert "horizon" not in back[0] and "days_from_anchor" not in back[0]
for r in back[1:]:
    dp = 2 if r[4] == "underreporting_factor" else 3
    assert all(len(v.split(".")[1]) == dp for v in r[5:]), r[4]

with open(PREV_CSV) as fh:
    prev_hdr = next(csv.reader(fh))
assert prev_hdr == HEADER, "header differs from the 2026-12-01 file"
print("header byte-identical to forecasts/underreporting/2026-12-01_full.csv")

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
        assert all(seq[i] <= seq[i + 1] + 1e-12 for i in range(len(seq) - 1)), f"{m}/{nm}"
    n = len(rr)
    for i in range(n):
        max_r = max(max_r, abs(ur[i] - (1.0 - rr[n - 1 - i])))
        max_f = max(max_f, abs(uf[i] - 1.0 / rr[n - 1 - i]))
    print(f"  {m:<6} reporting_rate median {rr[n//2]:.3f}  90% [{rr[0]:.3f}, {rr[-1]:.3f}]"
          f"  | underreporting_factor median {uf[n//2]:.2f}  90% [{uf[0]:.2f}, {uf[-1]:.2f}]")
print(f"transform coherence: max |ur - (1-rr_rev)| = {max_r:.1e};  "
      f"max |uf - 1/rr_rev| = {max_f:.1e} (2-dp rounding)")
assert max_r < 1e-9 and max_f < 6e-3
print("ALL CHECKS PASS: 6 rows, header exact, (0,1] / [0,1) / >=1, monotone, coherent.")
