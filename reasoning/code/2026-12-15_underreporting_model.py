#!/usr/bin/env python3
# =====================================================================================
#  UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-12-15   anchor_date 2026-12-12   country DRC
#
#  Present-state nowcast of the share of TRUE cases (by symptom onset) and TRUE deaths
#  (by date of death) in DRC up to the anchor that is EVER reported as confirmed --
#  including reports that arrive after the anchor.  Reports that merely arrive late are
#  NOT underreporting here; they belong to the separate late-reporting / nowcast-delay
#  task.  The two estimands are kept disjoint by the backfill credit of section 7.
#
#  Writes  forecasts/underreporting/2026-12-15_full.csv   (6 rows)
#  Deterministic: numpy default_rng(20261215), 600 000 draws.  numpy only (no scipy).
#  Run:  python3 reasoning/code/2026-12-15_underreporting_model.py
#
#  EVERY current-outbreak figure below traces to an in-repo file and is asserted
#  against it before use:
#    data/processed/DRC_numerical_data_daily.csv            cumulative cases / deaths
#    data/processed/DRC_numerical_data_daily_metadata.json  documented source conflicts
#    data/spread-summaries/spread_summary.json              INSP sitreps n.206 - n.212
#    data/npi-summaries/npi_summary.json                    burial / swab / alert pillars
#    data/context-summaries/{context_summary,screened_reports}.json
#    reasoning/2026-12-08_underreporting-full.md            the previous run's own
#                                                           published parameters (prior)
#  Web inputs are cited in reasoning/2026-12-15_underreporting-full.md.
# =====================================================================================
import csv
import datetime as dt
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
for _ in range(4):                       # resolve the repo root from either location
    if os.path.isdir(os.path.join(ROOT, "data", "processed")):
        break
    ROOT = os.path.dirname(ROOT)
assert os.path.isdir(os.path.join(ROOT, "data", "processed")), "repo root not found"

FORECAST_DATE = "2026-12-15"
ANCHOR_DATE = "2026-12-12"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
PREV_CSV = os.path.join(ROOT, "forecasts", "underreporting", "2026-12-08_full.csv")

SEED = 20261215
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
        RAW[r[1]] = (r[2], r[3], r[4], r[7])       # cases, deaths, recovered, isolation

assert COLS_IN[2] == "national_cumulative_confirmed_cases"
assert COLS_IN[3] == "national_cumulative_confirmed_deaths"
assert COLS_IN[4] == "national_cumulative_recovered_cases"
assert COLS_IN[5] == "national_cumulative_suspected_cases"
assert COLS_IN[6] == "national_cumulative_suspected_deaths"
assert COLS_IN[7] == "national_suspected_cases_in_isolation"
assert COLS_IN[8] == "national_suspected_cases_under_investigation"

# --- the anchor window, cell by cell, exactly as the file carries it -----------------
WINDOW_RAW = {
    "2026-12-06": ("12840", "6384", "3612", "970"),
    "2026-12-07": ("12888", "6416", "3637", "1013"),
    "2026-12-08": ("12956", "6445", "3658", "1073"),
    "2026-12-09": ("13037", "6495", "3671", "1082"),
    "2026-12-10": ("13105", "6545", "3683", "1053"),
    "2026-12-11": ("13158", "6575", "3715", "1083"),
    "2026-12-12": ("13210", "6598", "3721", "1082"),
}
for d, cell in WINDOW_RAW.items():
    assert RAW[d] == cell, (d, RAW[d], cell)
assert RAW["2026-12-05"] == ("12758", "6332", "3596", "1019")   # the previous anchor
assert RAW["2026-08-02"][1] == "1707"                           # rho's cumulative pivot
assert RAW["2026-10-30"][1] == "5058"                           # UNHARMONISED track
assert RAW["2026-11-06"][0] == "10878"                          # documented 1-case conflict
assert max(RAW) == ANCHOR_DATE, "a later row exists"
assert "2026-11-02" not in RAW

ANCHOR_CASES = float(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = float(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = float(RAW[ANCHOR_DATE][2])
assert (ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_RECOV) == (13210.0, 6598.0, 3721.0)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
NO_OUTCOME = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES:.0f} confirmed cases, "
      f"{ANCHOR_DEATHS:.0f} confirmed deaths, {ANCHOR_RECOV:.0f} recovered")
print(f"crude confirmed CFR {CRUDE_CFR:.5f}  (prev anchor 6332/12758 = {6332/12758:.5f})")
print(f"no recorded outcome {NO_OUTCOME:.0f} of {ANCHOR_CASES:.0f} = "
      f"{NO_OUTCOME/ANCHOR_CASES:.2%}   (prev 22.18%)")
print(f"resolved-outcome CFR {RESOLVED_CFR:.4f}   (prev 0.6378 -- flat for a 9th week)")
print(f"suspected cases in isolation at the anchor: {RAW[ANCHOR_DATE][3]} "
      f"(prev anchor 1019)")

# --- the suspected-case columns cannot support the 'never tested' signal -------------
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

# --- documented source conflicts: unchanged this window -----------------------------
META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
with open(META) as fh:
    meta = json.load(fh)
conf = json.dumps(meta)
assert '"5372"' in conf and '"5058"' in conf, "the 30 Oct harmonisation conflict is gone"
print("metadata conflict list re-read; the 2026-10-30 (5058/5372) and 2026-11-06 "
      "(10878/10879) entries are intact")

# =====================================================================================
# 2.  ANCHOR WINDOW 6 - 12 Dec 2026 (INSP sitreps n.206 - n.212), seven days
#     every row transcribed from data/spread-summaries/spread_summary.json entry 'DRC'
# =====================================================================================
hdr("2.  ANCHOR WINDOW (6 - 12 Dec 2026, sitreps n.206 - n.212)")

#  day        sitrep  cases  comm.deaths  CTE deaths
WINDOW = [
    ("2026-12-06", 206, 82, 36, 16),
    ("2026-12-07", 207, 48, 15, 17),
    ("2026-12-08", 208, 68, 15, 14),
    ("2026-12-09", 209, 81, 35, 15),
    ("2026-12-10", 210, 68, 27, 23),
    ("2026-12-11", 211, 53, 15, 15),
    ("2026-12-12", 212, 52, 14,  9),
]
W_CASES = sum(r[2] for r in WINDOW)
W_COMM = sum(r[3] for r in WINDOW)
W_CTE = sum(r[4] for r in WINDOW)
W_DEATHS = W_COMM + W_CTE
NDAYS_W = len(WINDOW)

assert W_CASES == ANCHOR_CASES - 12758, (W_CASES,)
assert W_DEATHS == ANCHOR_DEATHS - 6332, (W_DEATHS,)
print(f"cases {W_CASES} = 13210 - 12758  OK        deaths {W_COMM}+{W_CTE} = {W_DEATHS} "
      f"= 6598 - 6332  OK  (national community/CTE split reconciles exactly)")

W_RECOV = ANCHOR_RECOV - 3596
INC_CFR = W_DEATHS / W_CASES
RHO_FLOW = W_COMM / W_DEATHS
POSTMORTEM_ONLY = W_COMM / W_CASES
INFAC_LETHAL = W_CTE / (W_CTE + W_RECOV)
print(f"incidence {W_CASES/NDAYS_W:.2f} cases/day (prev 65.33)   "
      f"deaths {W_DEATHS/NDAYS_W:.2f}/day (prev 41.67)   "
      f"recoveries {W_RECOV/NDAYS_W:.2f}/day (prev 29.17)")
print(f"INCREMENTAL CFR {W_DEATHS}/{W_CASES} = {INC_CFR:.4%}   (prev 63.78%)")
print(f"community share of itemised deaths {W_COMM}/{W_DEATHS} = {RHO_FLOW:.4%} "
      f"(prev 63.20%)")
print(f"POST-MORTEM-ONLY confirmations {W_COMM}/{W_CASES} = {POSTMORTEM_ONLY:.4%} "
      f"(prev 40.31%)  <-- the most direct case-finding observable: IMPROVES 5.6 pt")
print(f"in-facility resolved lethality {W_CTE}/{W_CTE + W_RECOV:.0f} = {INFAC_LETHAL:.4%} "
      f"(prev 34.46%) -- conditions on detection, but its denominator (recoveries) fell "
      f"39 % on lumpy daily values 16,25,21,13,12,32,6; the CUMULATIVE version "
      f"(resolved-outcome CFR) is flat at {RESOLVED_CFR:.4f}")

# --- provincial reconciliation at the anchor (spread_summary.json, INSP n.212) -------
PROV_CUM = {"Ituri": (8590, 4089), "Nord-Kivu": (3863, 2212), "Haut-Uele": (608, 252),
            "Tshopo": (121, 38), "Nord-Ubangi": (10, 1), "Bas-Uele": (13, 4),
            "Sud-Kivu": (3, 1), "Sud-Ubangi": (2, 1)}
assert sum(v[0] for v in PROV_CUM.values()) == ANCHOR_CASES
assert sum(v[1] for v in PROV_CUM.values()) == ANCHOR_DEATHS
PROV_DW = {"Ituri": 4089 - 3994, "Nord-Kivu": 2212 - 2042,
           "Haut-Uele": 252 - 251, "Tshopo": 38 - 38}
assert sum(PROV_DW.values()) == W_DEATHS
PROV_CW = {"Ituri": 8590 - 8420, "Nord-Kivu": 3863 - 3593,
           "Haut-Uele": 608 - 597, "Tshopo": 121 - 120}
assert sum(PROV_CW.values()) == W_CASES
# daily provincial itemisation (sitreps n.206 - n.212), per province
ITURI_DAILY_D = [20, 9, 9, 20, 18, 15, 4]
NK_DAILY_D = [31, 23, 20, 30, 32, 15, 19]
HU_DAILY_D = [1, 0, 0, 0, 0, 0, 0]
ITEMISED_PROV_DEATHS = sum(ITURI_DAILY_D) + sum(NK_DAILY_D) + sum(HU_DAILY_D)
RECONC_ITEM_DEATHS = W_DEATHS - ITEMISED_PROV_DEATHS
assert RECONC_ITEM_DEATHS == 0, RECONC_ITEM_DEATHS
print(f"provincial CUMULATIVE sums match the national anchor on BOTH metrics  OK")
print(f"daily provincial itemisation totals {ITEMISED_PROV_DEATHS} = national "
      f"{W_DEATHS}  -> the window reconciles EXACTLY (prev window was 3 short)")
ITURI_COMM = [13, 4, 3, 15, 10, 7, 1]
NK_COMM = [22, 11, 12, 20, 17, 8, 13]
assert sum(ITURI_COMM) + sum(NK_COMM) + 1 == W_COMM        # Haut-Uele's single death
assert sum(ITURI_DAILY_D) == PROV_DW["Ituri"]
assert sum(NK_DAILY_D) == PROV_DW["Nord-Kivu"]

# --- external corroboration ----------------------------------------------------------
SCREENED = os.path.join(ROOT, "data", "context-summaries", "screened_reports.json")
with open(SCREENED) as fh:
    scr = json.load(fh)
names = [e.get("file_name", "") for e in scr if isinstance(e, dict)]
non_insp = sorted(n for n in names if "INSP" not in n)
print(f"newest non-INSP vintages IN THE REPOSITORY: {non_insp[-3:]}  "
      f"(AfricaCDC 17 Nov, AfroWHO 15 Nov -- unchanged for a third run)")
assert not any(n.startswith("2026-11-18") or n.startswith("2026-11-2")
               or n.startswith("2026-12") for n in non_insp)
# WEB (cited in the reasoning file): ECDC communicable-disease-threats event page,
# updated 10 December 2026 16:00, "As of 9 December 2026, DRC has reported a total of
# 12 956 confirmed cases, including 6 445 related deaths" (data up to 8 December).
ECDC_1210 = (12956.0, 6445.0)
assert (float(RAW["2026-12-08"][0]), float(RAW["2026-12-08"][1])) == ECDC_1210
print("WEB CROSS-CHECK: ECDC event page of 2026-12-10 gives 12 956 / 6 445 for data up "
      "to 8 Dec -- matches the in-repo 2026-12-08 row TO THE UNIT. First external "
      "vintage covering the window in three runs.")
print("ECDC also states the DRC data are 'under continuous review and harmonisation' "
      "and that 'it is likely that the outbreak in DRC is larger than currently "
      "reported'; its contact-follow-up figure 81.6% equals INSP's 8 Dec value.")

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
print("no day of the anchor window is missing from the series")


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
ITEM_NUM_PREV, ITEM_DEN_PREV = 2819, 4394          # previous run, 3 Aug - 5 Dec
ITEM_NUM, ITEM_DEN = ITEM_NUM_PREV + W_COMM, ITEM_DEN_PREV + W_DEATHS
POOLED_ITEM = ITEM_NUM / ITEM_DEN
D_AUG2 = float(RAW["2026-08-02"][1])
RHO_CUMCONS = (0.554 * D_AUG2 + POOLED_ITEM * (ANCHOR_DEATHS - D_AUG2)) / ANCHOR_DEATHS
RHO_WHO = 142 / 239                                # WHO ext. sitrep 27, week 46
RHO = round(0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO, 6)
daily_rho = np.array([r[3] / (r[3] + r[4]) for r in WINDOW])
RHO_SD_OBS = float(np.std(daily_rho, ddof=1))
RHO_SD, RHO_LO, RHO_HI = 0.060, 0.46, 0.82         # widened 0.058 -> 0.060, see below
print(f"pooled itemised 3 Aug - 12 Dec {ITEM_NUM}/{ITEM_DEN} = {POOLED_ITEM:.6f}")
print(f"cumulative-consistent {RHO_CUMCONS:.6f} | window flow {RHO_FLOW:.6f} | "
      f"WHO wk46 {RHO_WHO:.6f} (now FOUR weeks stale)")
print(f"rho = 0.65*{RHO_CUMCONS:.6f} + 0.22*{RHO_FLOW:.6f} + 0.13*{RHO_WHO:.6f} = "
      f"{RHO:.6f}  -> {RHO:.3f}   (prev 0.618)")
print(f"  window daily community share {np.round(daily_rho,3)} (sd {RHO_SD_OBS:.3f}, "
      f"prev window 0.041) -> sd widened to {RHO_SD}")

# ---- 4.2  a : capture inside a CTE -------------------------------------------------
A_ALPHA, A_BETA = 43.23, 1.34
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)
print(f"a ~ Beta({A_ALPHA}, {A_BETA}), mean {A_MEAN:.4f}  (unchanged across all runs)")

# ---- 4.3  s : capture probability of a death in the NON-CTE stream -----------------
#   ROLLING TWO-WINDOW POOL, rolled forward one window (declared in the 2026-12-01 run):
#     window 1 = 30 Nov -  5 Dec  (the previous run's window 2)
#     window 2 =  6 Dec - 12 Dec  (new)
#   branch A = swabs / published burial ALERTS            (biased DOWN)
#   branch B = swabs / bodies actually REACHED            (biased UP)
#   Partial-sub-count rule (pre-declared, unchanged): a published swab count strictly
#   between zero and 25 % of the same day's burial count is one pillar's contribution,
#   not the day's total, and the day is dropped; a published ZERO is kept.
#   NAMED CHANGE THIS RUN: the death weights used for the two death-weighted brackets
#   are a 50/50 blend of the POOLED-WINDOW death weights (what previous runs used) and
#   the CUMULATIVE death weights at the anchor.  s is measured on the current window but
#   applied to the whole STOCK of deaths up to the anchor, and the two weightings have
#   diverged sharply (Nord-Kivu 62 % of the window against 34 % of the stock; Ituri,
#   the WORSE-capturing province, 36 % against 62 %).  This is the direct answer to
#   uncertainty 10.7 of the 2026-12-08 run, which called the mismatch "the largest
#   structural caveat on the death side".  Both end points are printed as sensitivities.

#  province -> list of (day, swabs, alerts|None, bodies|None)
BURIAL_W1 = {                                        # 30 Nov - 5 Dec, npi_summary.json
    "Ituri":     [("30 Nov", 65, 85, 75), ("1 Dec", 14, 60, 43), ("2 Dec", 71, 92, 77),
                  ("4 Dec", 47, 63, 54), ("5 Dec", 48, 70, 61)],
    "Nord-Kivu": [("30 Nov", 69, 77, 74), ("1 Dec", 58, 68, 66), ("2 Dec", 75, 80, 78),
                  ("4 Dec", 76, 88, 78), ("5 Dec", 78, 88, 80)],
    "Haut-Uele": [("30 Nov", 2, None, 3), ("1 Dec", 8, None, 9), ("2 Dec", 1, None, 2),
                  ("3 Dec", 5, None, 5), ("4 Dec", 3, None, 3), ("5 Dec", 2, None, 2)],
    "Tshopo":    [("4 Dec", 0, 12, 0), ("5 Dec", 2, 13, 2)],
}
BURIAL_W2 = {                                        # 6 - 12 Dec, npi_summary.json
    "Ituri":     [("6 Dec", 63, 77, 79), ("7 Dec", 35, 54, 42), ("8 Dec", 59, 84, 70),
                  ("9 Dec", 79, 108, 91), ("11 Dec", 61, 80, 79), ("12 Dec", 52, 67, 58)],
    "Nord-Kivu": [("6 Dec", 69, 78, 71), ("7 Dec", 77, 84, 77), ("9 Dec", 83, 92, 87),
                  ("10 Dec", 57, 75, 62), ("11 Dec", 68, 80, 68), ("12 Dec", 58, 72, 62)],
    "Haut-Uele": [("6 Dec", 5, 5, 5), ("7 Dec", 2, 3, 2), ("8 Dec", 2, 2, 2),
                  ("9 Dec", 6, 7, 6), ("10 Dec", 3, 3, 3), ("11 Dec", 3, 4, 3),
                  ("12 Dec", 5, 5, 5)],
    "Tshopo":    [("7 Dec", 1, 11, 1), ("8 Dec", 1, 12, 1), ("9 Dec", 1, 8, 1),
                  ("10 Dec", 0, 13, 0), ("11 Dec", 1, 17, 1), ("12 Dec", 3, 12, 3)],
}
# dropped this window by the partial-sub-count rule (swabs < 25 % of burials):
DROPPED_W2 = {"Nord-Kivu": [("8 Dec", 2, 62, 69)]}   # 2/69 = 2.9 %
# unusable this window (no burial/swab record published at all):
UNUSABLE_W2 = {"Ituri": ["10 Dec"], "Tshopo": ["6 Dec"]}
print(f"dropped by the partial-sub-count rule: {DROPPED_W2}")
print(f"unusable (no published burial/swab record): {UNUSABLE_W2}")

POOL = {p: BURIAL_W1.get(p, []) + BURIAL_W2.get(p, [])
        for p in ("Ituri", "Nord-Kivu", "Haut-Uele", "Tshopo")}

PDW_RAW = {"Ituri": 90 + 95, "Nord-Kivu": 151 + 170, "Haut-Uele": 6 + 1, "Tshopo": 3 + 0}
PDW_TOT = sum(PDW_RAW.values())
assert PDW_TOT == 250 + 266
PDW = {k: v / PDW_TOT for k, v in PDW_RAW.items()}            # pooled-window weights
CDW_RAW = {k: PROV_CUM[k][1] for k in PDW}
CDW_TOT = sum(CDW_RAW.values())
CDW = {k: v / CDW_TOT for k, v in CDW_RAW.items()}            # cumulative-stock weights
BLEND = {k: 0.5 * PDW[k] + 0.5 * CDW[k] for k in PDW}
BLEND = {k: v / sum(BLEND.values()) for k, v in BLEND.items()}
print("pooled-window death weights   : " + "  ".join(f"{k} {v:.5f}" for k, v in PDW.items()))
print("cumulative-stock death weights: " + "  ".join(f"{k} {v:.5f}" for k, v in CDW.items()))
print("BLENDED (50/50) weights used  : " + "  ".join(f"{k} {v:.5f}" for k, v in BLEND.items()))


def brackets(pool, weights, tshopo_B_equals_A=True):
    """Return (death-weighted A, death-weighted B, pooled A, pooled B, per-province)."""
    per, nA, dA, nB, dB = {}, 0, 0, 0, 0
    for p, rows in pool.items():
        sA = sum(r[1] for r in rows if r[2] is not None)
        aA = sum(r[2] for r in rows if r[2] is not None)
        sB = sum(r[1] for r in rows if r[3] is not None)
        bB = sum(r[3] for r in rows if r[3] is not None)
        if p == "Tshopo" and tshopo_B_equals_A:
            sB, bB = sA, aA        # failures occur AT the body: reaching it does not help
        ra = sA / aA if aA else None
        rb = sB / bB if bB else None
        per[p] = (sA, aA, ra, sB, bB, rb)
        nA += sA; dA += aA; nB += sB; dB += bB
    dwA = sum(weights[p] * per[p][2] for p in per if per[p][2] is not None)
    wA = sum(weights[p] for p in per if per[p][2] is not None)
    dwB = sum(weights[p] * per[p][5] for p in per if per[p][5] is not None)
    wB = sum(weights[p] for p in per if per[p][5] is not None)
    return dwA / wA, dwB / wB, nA / dA, nB / dB, per


dwA, dwB, pA, pB, PER = brackets(POOL, BLEND)
for p, (sA, aA, ra, sB, bB, rb) in PER.items():
    print(f"  {p:<10} A {sA:>4}/{aA:<5} = "
          + (f"{ra:.5f}" if ra is not None else "  n/a  ")
          + f"   B {sB:>4}/{bB:<5} = " + (f"{rb:.5f}" if rb is not None else "  n/a  "))
S_RAW = (dwA + dwB + pA + pB) / 4.0
print(f"death-weighted A {dwA:.5f} | death-weighted B {dwB:.5f} | "
      f"pooled A {pA:.5f} | pooled B {pB:.5f}")
print(f"s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.81704)")

# --- 4.4  capture-recapture margin: NOT re-evaluable; the 17 Nov gap is carried -----
# Ituri's community-engagement pillar last published a DEATH sub-count of its community
# alerts on 9 Nov ("335 community alerts ... including 43 deaths"); it publishes none in
# 30 Nov - 12 Dec, so the 17 Nov conditioning gap is carried, as previous runs did.
GAP_CARRIED = 69 / 103 - 69 / 116.6
PHI = 0.3419                       # calibrated in the 2026-10-13/20 runs, unchanged
MARGIN = PHI * GAP_CARRIED * BLEND["Ituri"]
S_MEAN = round(S_RAW - MARGIN, 6)
print(f"capture-recapture margin = phi {PHI} * gap {GAP_CARRIED:.5f} * Ituri blended "
      f"weight {BLEND['Ituri']:.5f} = {MARGIN:.5f}")
print(f"s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.80730)")

# --- lower tail: the world in which the partial-sub-count rule is WRONG -------------
#   (a) every dropped partial sub-count is a genuine total, AND
#   (b) branch A's denominator is backlog-inclusive wherever the sitrep states the
#       carried-over pool separately (Nord-Kivu 5 Dec 88+86=174, 7 Dec 84+87=171,
#       9 Dec 92+72=164, 10 Dec 75+98=173, 12 Dec 72+76=148; Ituri 11 Dec 83 alerts
#       handled rather than the 80 on which INSP computes its own completion).
PESS = {
    "Ituri": [("30 Nov", 65, 85, 75), ("1 Dec", 14, 60, 43), ("2 Dec", 71, 92, 77),
              ("3 Dec", 11, 82, 47), ("4 Dec", 47, 63, 54), ("5 Dec", 48, 70, 61),
              ("6 Dec", 63, 77, 79), ("7 Dec", 35, 54, 42), ("8 Dec", 59, 84, 70),
              ("9 Dec", 79, 108, 91), ("11 Dec", 61, 83, 79), ("12 Dec", 52, 67, 58)],
    "Nord-Kivu": [("30 Nov", 69, 77, 74), ("1 Dec", 58, 68, 66), ("2 Dec", 75, 80, 78),
                  ("4 Dec", 76, 88, 78), ("5 Dec", 78, 174, 80),
                  ("6 Dec", 69, 78, 71), ("7 Dec", 77, 171, 77), ("8 Dec", 2, 62, 69),
                  ("9 Dec", 83, 164, 87), ("10 Dec", 57, 173, 62),
                  ("11 Dec", 68, 80, 68), ("12 Dec", 58, 148, 62)],
    "Haut-Uele": POOL["Haut-Uele"],
    "Tshopo": POOL["Tshopo"],
}
peA, peB, ppA, ppB, _ = brackets(PESS, BLEND)
S_P05_COMPUTED = round((peA + peB + ppA + ppB) / 4.0 - MARGIN, 5)
WIDTH_COMPUTED = S_MEAN - S_P05_COMPUTED
PREV_WIDTH = 0.195
# DECLARED NARROWING FLOOR: absent an independent external instrument covering burial
# completion, the absolute lower width of s may narrow by at most 25 % in one week.
# The ECDC vintage of 10 Dec corroborates the COUNTS, not burial completion, so the
# floor binds this run.
WIDTH_FLOOR = round(0.75 * PREV_WIDTH, 3)
S_WIDTH = max(WIDTH_COMPUTED, WIDTH_FLOOR)
S_P05_TARGET = round(S_MEAN - S_WIDTH, 5)
print(f"pessimistic reading: dwA {peA:.5f} dwB {peB:.5f} pA {ppA:.5f} pB {ppB:.5f} "
      f"-> s_p05 {S_P05_COMPUTED:.5f} (computed width {WIDTH_COMPUTED:.3f})")
print(f"  declared narrowing floor 0.75 x {PREV_WIDTH} = {WIDTH_FLOOR} BINDS "
      f"-> published width {S_WIDTH:.3f}, p05 {S_P05_TARGET:.5f}")

# --- independent falsification of the one dropped day --------------------------------
#   Nord-Kivu 8 Dec published 2 swabs while 12 Nord-Kivu community deaths were confirmed
#   by post-mortem swab that same day, and the province's laboratory line for 8 Dec
#   records 73 samples FROM DEATHS received and analysed.  The '2' cannot be the day's
#   total.  On the kept days the implied post-mortem positivity is plausible throughout.
print(f"  falsification of the dropped day: Nord-Kivu 8 Dec published 2 swabs against "
      f"12 same-day post-mortem-confirmed community deaths (implied positivity "
      f"{12/2:.0%}) and a laboratory line of 73 samples from deaths")
ITURI_KEPT_POS = (13 + 4 + 3 + 15 + 7 + 1) / 349
NK_KEPT_POS = (22 + 11 + 20 + 17 + 8 + 13) / 412
print(f"  kept days, implied post-mortem positivity: Ituri {ITURI_KEPT_POS:.1%}, "
      f"Nord-Kivu {NK_KEPT_POS:.1%}  -- both plausible (ceiling ~35 %)")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ---
ITURI_GAP_RATE = 314 / 3750
ITURI_DEATH_SHARE = PROV_CUM["Ituri"][1] / ANCHOR_DEATHS
# P_HARM_REAL decayed 0.03 per further week of CONTINUED SILENCE (floor 0.60).  The
# precondition has FAILED: INSP's highlights on all seven days of the window report that
# "a work of harmonisation and reconciliation of the data is under way between the team
# of the Data Management pillar and the provinces of Ituri and Tshopo" with a
# stakeholder validation meeting pending, and record that "493 deaths remain
# unattributed to any health zone in Ituri"; ECDC's page of 10 Dec independently says
# the DRC data are "under continuous review and harmonisation".  The decay is therefore
# reversed by one step and a little more: a live exercise naming the affected province
# is positive evidence that the discrepancy is real.
P_HARM_REAL = 0.70                                   # prev 0.65
ITURI_STEPS = [4014, 4023, 4032, 4052, 4070, 4085, 4089]
base = 3994
for st, dd in zip(ITURI_STEPS, ITURI_DAILY_D):
    base += dd
    assert base == st, (base, st)
print(f"Ituri's cumulative steps exactly off the UNHARMONISED base on all seven days: "
      f"3994 -> {ITURI_STEPS}  -- 43 reporting days of non-absorption since 31 Oct")
print(f"Ituri gap rate {ITURI_GAP_RATE:.5f} | Ituri share of national deaths "
      f"{ITURI_DEATH_SHARE:.5f} (prev 0.63076) | P_HARM_REAL {P_HARM_REAL} (prev 0.65, "
      f"RAISED: the silence that drove the decay rule has ended)")

# ---- 4.6  kappa : residual permanent loss (pre-detection + never-confirmed) --------
KAPPA_DEFICIT = 134.64
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS:.0f} = {KAPPA_MEAN:.5f}  (prev 0.97874)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 -- CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")

CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
# lambda, severity uplift of THIS outbreak over the pooled benchmark.
#   DOWN : incremental CFR 63.78 -> 58.85 %, post-mortem-only confirmations
#          40.31 -> 34.73 %, community share of deaths 63.20 -> 59.02 %
#   UP   : in-facility resolved lethality 34.46 -> 46.58 %, but ONLY because recoveries
#          fell 39 % on lumpy daily values (16,25,21,13,12,32,6) while intra-CTE deaths
#          were flat; the CUMULATIVE resolved-outcome CFR is unchanged at 63.9 % for a
#          ninth week, so the detection-conditioned signal is noise this week.
#   The movement that drove last week's downward nudge has reversed, so lambda returns
#   to the centre of its stable band.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60
print(f"CFR_true = {CFR_BENCH_MEAN} x lambda {LAMBDA_MEAN} = "
      f"{CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}   (lambda series ... 1.11 -> 1.10 -> "
      f"{LAMBDA_MEAN})")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 -- surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (surveillance funnel)")

ALERTS = [4249, 4400, 5944, 4955, 4593, 4849, 4787]
VALID = [361, 499, 566, 566, 439, 510, 447]
INVEST = [361, 499, 566, 444, 370, 439, 374]
TRANSF = [150, 262, 385, 267, 216, 275, 219]
CF_SEEN = [23316, 25659, 24647, 25394, 24700, 26019, 25712]
CF_TOT = [31078, 31581, 30215, 30309, 30877, 31420, 31353]
# samples ANALYSED, reconstructed by summing the provincial laboratory lines
SAMPLES = [527, 421, 607, 578, 461, 531, 575]
A_RATE = sum(ALERTS) / NDAYS_W
V_RATE = sum(VALID) / sum(ALERTS)
I_RATE = sum(INVEST) / sum(VALID)
T_RATE = sum(TRANSF) / sum(VALID)
CF_RATE = sum(CF_SEEN) / sum(CF_TOT)
SAMP_RATE, POSITIVITY = sum(SAMPLES) / NDAYS_W, W_CASES / sum(SAMPLES)
print(f"samples/day {SAMP_RATE:.1f} (prev 531.5, {SAMP_RATE/531.5-1:+.1%})  "
      f"positivity {POSITIVITY:.2%} (prev 12.29%)")
print(f"alerts/day {A_RATE:.1f} (prev 5193.5, {A_RATE/5193.5-1:+.1%})  "
      f"verification 100 % on 6 of 7 days (98.5 % on 8 Dec)")
print(f"validated {V_RATE:.2%} (prev 9.87%)   investigated/validated {I_RATE:.2%} "
      f"(prev 100% -- a NEW gap)   transferred/validated {T_RATE:.2%} (prev 49.43%)")
print(f"contact follow-up {CF_RATE:.2%} (prev 81.45%, threshold 95%); contact pool "
      f"stable at {CF_TOT[0]} -> {CF_TOT[-1]} after the early-December collapse")

S2_PREV = 0.496
S2_TESTING = 0.000     # throughput -0.5 %, positivity -0.07 pt: both flat.  Offsetting
                       # caveats: only 3 of 13 Haut-Uele laboratories (23 %) on five
                       # days; Nord-Kivu analysis backlogs (259 of 293 on 11 Dec);
                       # Tshopo 2 of 13 swabs and 10 of 28 suspect samples on 9 Dec;
                       # Bas-Uele 6 samples received and none analysed on 11 Dec.
S2_CASCADE = -0.006    # alert volume -7.1 %; a NEW investigation gap (10 % of validated
                       # suspects never investigated: 78.4 % on 9 Dec, 83.7 % on 12 Dec);
                       # contact follow-up -0.54 pt; INSP's own alert/validation figures
                       # documented as not moving coherently (566 carried forward
                       # unchanged on 8 AND 9 Dec; components not summing on 8 Dec) --
                       # against a +0.16 pt validation rate, transfers 49.4 -> 52.4 %
                       # and seven provinces transmitting on all seven days.
S2_COMMUNITY = +0.010  # post-mortem-only confirmations 40.31 -> 34.73 % (-5.58 pt), the
                       # most direct case-finding observable, plus community share of
                       # deaths 63.20 -> 59.02 %.  Applying the previous run's own
                       # tempered rate (~0.0019/pt) symmetrically gives +0.0106.
S2_PERIPHERY = -0.007  # Tshopo's burial pillar at 0 of 13 alerts (10 Dec), 1 of 17
                       # (11 Dec), 3 of 12 (12 Dec), 8 refusals of isolation (11 Dec) and
                       # 18 suspected cases left unisolated (12 Dec); a confirmed case
                       # absconded from Viadana (Bas-Uele); 14 unauthorised exits at
                       # Dakwa (6 Dec); 10 discharges without medical advice in Ituri;
                       # two ADF-linked bodies unswabbed at Mandima (7 Dec); three bodies
                       # unsecured at Musienene/Kalunguta (12 Dec); Haut-Uele point-of-
                       # entry completeness 23.5-29.4 % and contact follow-up 63.9 %;
                       # Bas-Uele 22 of 61 control points; strikes given explicit
                       # operational effect on 12 Dec -- offset by Tshopo's points of
                       # control at 30 of 30 and 100 % reporting, security escorts for
                       # burial teams at Beni, and 19 health zones at >=42 days with no
                       # confirmed case.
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

# beta_cases: the declared rule is -0.005 per FURTHER EXACTLY-reconciling window, floor
# 0.025.  The precondition IS met (the daily provincial itemisation reconciles exactly),
# but the rule is SUSPENDED while a documented reconciliation exercise is open: INSP's
# highlights on all seven days report the harmonisation/reconciliation between the data-
# management pillar and Ituri and Tshopo with a validation meeting pending, 493 Ituri
# deaths remain unattributed to any health zone, and ECDC states the data are under
# continuous review and harmonisation.  Cutting the backfill credit in the week the
# response announces a live reconciliation would be perverse.
BETA_CASES_MEAN = 0.040
BETA_CASES_P05 = 0.003
# r_g: the 15 %-per-week decay was a hazard discount for continued NON-ABSORPTION WITH
# NO SIGN OF THE EXERCISE.  The exercise is now explicitly live, so one decay step is
# reversed at the same rate (0.33 / 0.85 = 0.388), capped at 0.45 because the +314 has
# still not actually been absorbed after 43 reporting days.
R_G_MEAN = round(min(0.33 / 0.85, 0.45), 2)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)
print(f"beta_cases mean {BETA_CASES_MEAN} HELD (rule precondition met, rule SUSPENDED "
      f"while the Ituri/Tshopo reconciliation is open)")
print(f"r_g mean {R_G_MEAN} (prev 0.33), p05 {R_G_P05}  -- decay REVERSED one step: "
      f"INSP's silence ended, the exercise is live on all seven days")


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
      f"= {RHO:.4f}   (prev 0.50278)")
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
print(f"  death:case ascertainment ratio {np.median(q)/np.median(p):.3f}   (prev 1.49)")

# =====================================================================================
# 9.  SENSITIVITIES (point recomputation at the medians)
# =====================================================================================
hdr("9.  SENSITIVITIES")


def point(s_v=None, g_v=None, lam_v=None, rg_v=None, rho_v=None, strand2_v=None,
          bc_v=None, cfr_adj_v=None, pharm_v=None):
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


wA2, wB2, pA2, pB2, _ = brackets(POOL, PDW)
S_WINDOW_ONLY = (wA2 + wB2 + pA2 + pB2) / 4.0 - PHI * GAP_CARRIED * PDW["Ituri"]
cA2, cB2, pA3, pB3, _ = brackets(POOL, CDW)
S_CUM_ONLY = (cA2 + cB2 + pA3 + pB3) / 4.0 - PHI * GAP_CARRIED * CDW["Ituri"]
SENS = [
    ("PUBLISHED central point", dict()),
    ("s with NO capture-recapture margin", dict(s_v=S_RAW)),
    (f"s on POOLED-WINDOW weights only [{S_WINDOW_ONLY:.3f}]", dict(s_v=S_WINDOW_ONLY)),
    (f"s on CUMULATIVE weights only [{S_CUM_ONLY:.3f}]", dict(s_v=S_CUM_ONLY)),
    ("s = branch A alone (blended death-wtd)", dict(s_v=dwA)),
    ("s = branch B alone (blended death-wtd)", dict(s_v=dwB)),
    ("s = pessimistic computed reading", dict(s_v=S_P05_COMPUTED)),
    ("s = published 5th percentile", dict(s_v=S_P05_TARGET)),
    ("s held at last run's 0.807", dict(s_v=0.807)),
    ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
    ("g = Ituri rate applied nationally", dict(g_v=1 - ITURI_GAP_RATE)),
    ("r_g = 0 (no credit for harmonised)", dict(rg_v=0.0)),
    ("r_g = 0.33 (last run, no reversal)", dict(rg_v=0.33)),
    ("r_g = 1 (full recovery)", dict(rg_v=1.0)),
    ("lambda = 1.00", dict(lam_v=1.00)),
    ("lambda = 1.10 (last run)", dict(lam_v=1.10)),
    ("lambda = 1.25", dict(lam_v=1.25)),
    ("strand 2 = 0.496 (held at last run)", dict(strand2_v=0.496)),
    ("strand 2 = 0.45", dict(strand2_v=0.45)),
    ("strand 2 = 0.55", dict(strand2_v=0.55)),
    ("beta_cases = 0 (no case backfill)", dict(bc_v=0.0)),
    ("beta_cases = 0.035 (rule applied)", dict(bc_v=0.035)),
]
for label, kw in SENS:
    fc, fd = point(**kw)
    print(f"  {label:<46} case factor {fc:.2f}   death factor {fd:.2f}")

# Nord-Kivu 8 Dec KEPT as a genuine total (the partial-sub-count rule switched off)
POOL_KEEP8 = {k: (v + DROPPED_W2[k] if k in DROPPED_W2 else v) for k, v in POOL.items()}
k1, k2, k3, k4, _ = brackets(POOL_KEEP8, BLEND)
s_keep8 = (k1 + k2 + k3 + k4) / 4.0 - MARGIN
fc, fd = point(s_v=s_keep8)
print(f"  {'Nord-Kivu 8 Dec kept (rule off)':<46} case factor {fc:.2f}   "
      f"death factor {fd:.2f}   [s = {s_keep8:.3f}]")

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
assert prev_hdr == HEADER, "header differs from the 2026-12-08 file"
print("header byte-identical to forecasts/underreporting/2026-12-08_full.csv")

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
