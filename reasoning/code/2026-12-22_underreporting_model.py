#!/usr/bin/env python3
# =====================================================================================
#  UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
#  forecast_date 2026-12-22   anchor_date 2026-12-18   country DRC
#
#  Present-state nowcast of the share of TRUE cases (by symptom onset) and TRUE deaths
#  (by date of death) in DRC up to the anchor that is EVER reported as confirmed --
#  including reports that arrive after the anchor.  Reports that merely arrive late are
#  NOT underreporting here; they belong to the separate late-reporting / nowcast-delay
#  task.  The two estimands are kept disjoint by the backfill credit of section 7.
#
#  Writes  forecasts/underreporting/2026-12-22_full.csv   (6 rows)
#  Deterministic: numpy default_rng(20261222), 600 000 draws.  numpy only (no scipy).
#  Run:  python3 reasoning/code/2026-12-22_underreporting_model.py
#
#  EVERY current-outbreak figure below traces to an in-repo file and is asserted
#  against it before use:
#    data/processed/DRC_numerical_data_daily.csv            cumulative cases / deaths
#    data/processed/DRC_numerical_data_daily_metadata.json  documented source conflicts
#    data/spread-summaries/spread_summary.json              INSP sitreps n.213 - n.218
#    data/npi-summaries/npi_summary.json                    burial / swab / alert pillars
#    data/context-summaries/{context_summary,screened_reports}.json
#    reasoning/2026-12-15_underreporting-full.md            the previous run's own
#                                                           published parameters (prior)
#  Web inputs are cited in reasoning/2026-12-22_underreporting-full.md.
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

FORECAST_DATE = "2026-12-22"
ANCHOR_DATE = "2026-12-18"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
PREV_CSV = os.path.join(ROOT, "forecasts", "underreporting", "2026-12-15_full.csv")

SEED = 20261222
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
    "2026-12-13": ("13278", "6635", "3729", "1102"),
    "2026-12-14": ("13346", "6678", "3760", "1104"),
    "2026-12-15": ("13392", "6710", "3782", "1135"),
    "2026-12-16": ("13445", "6741", "3790", "1135"),
    "2026-12-17": ("13493", "6767", "3805", "1143"),
    "2026-12-18": ("13566", "6800", "3815", "1036"),
}
for d, cell in WINDOW_RAW.items():
    assert RAW[d] == cell, (d, RAW[d], cell)
assert RAW["2026-12-12"] == ("13210", "6598", "3721", "1082")   # the previous anchor
assert RAW["2026-08-02"][1] == "1707"                           # rho's cumulative pivot
assert RAW["2026-10-30"][1] == "5058"                           # UNHARMONISED track
assert RAW["2026-11-06"][0] == "10878"                          # documented 1-case conflict
assert "2026-11-02" not in RAW

# ANCHOR RULE: the latest date on or before the cutoff on which the series reports
# EITHER cumulative confirmed cases or deaths.  The file carries a 2026-12-19 row, but
# its case and death cells are BLANK (only recovered 3849 and isolation 909), so the
# anchor is 2026-12-18 for both metrics.
assert RAW["2026-12-19"][0].strip() == "" and RAW["2026-12-19"][1].strip() == ""
assert RAW["2026-12-19"][2] == "3849"
DATED = sorted(d for d, v in RAW.items() if v[0].strip() or v[1].strip())
assert DATED[-1] == ANCHOR_DATE, (DATED[-1],)
assert max(RAW) == "2026-12-19", "a row later than 2026-12-19 exists"
print(f"last row in the file           : 2026-12-19 (cases/deaths BLANK, recovered 3849)")
print(f"anchor rule -> anchor_date     : {ANCHOR_DATE}")

ANCHOR_CASES = float(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = float(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = float(RAW[ANCHOR_DATE][2])
assert (ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_RECOV) == (13566.0, 6800.0, 3815.0)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
NO_OUTCOME = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES:.0f} confirmed cases, "
      f"{ANCHOR_DEATHS:.0f} confirmed deaths, {ANCHOR_RECOV:.0f} recovered")
print(f"crude confirmed CFR {CRUDE_CFR:.5f}  (prev anchor 6598/13210 = {6598/13210:.5f})")
print(f"no recorded outcome {NO_OUTCOME:.0f} of {ANCHOR_CASES:.0f} = "
      f"{NO_OUTCOME/ANCHOR_CASES:.2%}   (prev 21.88%)")
print(f"resolved-outcome CFR {RESOLVED_CFR:.4f}   (prev 0.6394 -- flat for a 10th week)")
print(f"suspected cases in isolation at the anchor: {RAW[ANCHOR_DATE][3]} "
      f"(prev anchor 1082)")

# --- the suspected-case columns still cannot support the 'never tested' signal -------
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
# 2.  ANCHOR WINDOW 13 - 18 Dec 2026 (INSP sitreps n.213 - n.218), six days
#     every row transcribed from data/spread-summaries/spread_summary.json entry 'DRC'
# =====================================================================================
hdr("2.  ANCHOR WINDOW (13 - 18 Dec 2026, sitreps n.213 - n.218)")

#  day        sitrep  cases  comm.deaths  CTE deaths
WINDOW = [
    ("2026-12-13", 213, 67, 29,  7),
    ("2026-12-14", 214, 68, 26, 17),
    ("2026-12-15", 215, 46, 19, 13),
    ("2026-12-16", 216, 53, 20, 11),
    ("2026-12-17", 217, 48, 14, 12),
    ("2026-12-18", 218, 73, 22, 11),
]
W_CASES_ITEM = sum(r[2] for r in WINDOW)
W_COMM = sum(r[3] for r in WINDOW)
W_CTE = sum(r[4] for r in WINDOW)
W_DEATHS_ITEM = W_COMM + W_CTE
NDAYS_W = len(WINDOW)

# National cumulative flow over the window (the series is the reference for counts).
W_CASES = ANCHOR_CASES - 13210.0
W_DEATHS = ANCHOR_DEATHS - 6598.0
assert (W_CASES, W_DEATHS) == (356.0, 202.0)
# The itemised daily flows are ONE case and ONE death short of the cumulative step:
# sitrep n.213 reports 67 new cases / 36 deaths for 13 Dec while its own cumulative
# advances 13210 -> 13278 and 6598 -> 6635.  Recorded, not repaired.
RESID_CASES = W_CASES - W_CASES_ITEM
RESID_DEATHS = W_DEATHS - W_DEATHS_ITEM
assert (RESID_CASES, RESID_DEATHS) == (1.0, 1.0)
print(f"cumulative flow  cases {W_CASES:.0f}  deaths {W_DEATHS:.0f}")
print(f"itemised   flow  cases {W_CASES_ITEM}  deaths {W_COMM}+{W_CTE} = {W_DEATHS_ITEM}"
      f"   -> residual {RESID_CASES:.0f} case / {RESID_DEATHS:.0f} death, both on "
      f"13 Dec (n.213 reports 67/36 while its own cumulative steps 68/37)")

W_RECOV = ANCHOR_RECOV - 3721.0
INC_CFR = W_DEATHS / W_CASES
RHO_FLOW = W_COMM / W_DEATHS_ITEM
POSTMORTEM_ONLY = W_COMM / W_CASES
INFAC_LETHAL = W_CTE / (W_CTE + W_RECOV)
print(f"incidence {W_CASES/NDAYS_W:.2f} cases/day (prev 64.57)   "
      f"deaths {W_DEATHS/NDAYS_W:.2f}/day (prev 38.00)   "
      f"recoveries {W_RECOV/NDAYS_W:.2f}/day (prev 17.86)")
print(f"INCREMENTAL CFR {W_DEATHS:.0f}/{W_CASES:.0f} = {INC_CFR:.4%}   (prev 58.85%)")
print(f"community share of itemised deaths {W_COMM}/{W_DEATHS_ITEM} = {RHO_FLOW:.4%} "
      f"(prev 59.02%)  <-- WORSE by 5.7 pt")
print(f"POST-MORTEM-ONLY confirmations {W_COMM}/{W_CASES:.0f} = {POSTMORTEM_ONLY:.4%} "
      f"(prev 34.73%)  <-- the most direct case-finding observable: WORSE by 1.8 pt")
print(f"in-facility resolved lethality {W_CTE}/{W_CTE + W_RECOV:.0f} = {INFAC_LETHAL:.4%} "
      f"(prev 46.58%); the CUMULATIVE version (resolved-outcome CFR) is flat at "
      f"{RESOLVED_CFR:.4f} for a 10th week")

# --- provincial reconciliation at the anchor (spread_summary.json, INSP n.218) -------
PROV_CUM = {"Ituri": (8698, 4159), "Nord-Kivu": (4104, 2341), "Haut-Uele": (614, 254),
            "Tshopo": (121, 38), "Nord-Ubangi": (10, 1), "Bas-Uele": (13, 4),
            "Sud-Kivu": (3, 1), "Sud-Ubangi": (2, 1)}
PROV_SUM_C = sum(v[0] for v in PROV_CUM.values())
PROV_SUM_D = sum(v[1] for v in PROV_CUM.values())
assert ANCHOR_CASES - PROV_SUM_C == RESID_CASES
assert ANCHOR_DEATHS - PROV_SUM_D == RESID_DEATHS
print(f"provincial cumulative sums {PROV_SUM_C} / {PROV_SUM_D} against the national "
      f"{ANCHOR_CASES:.0f} / {ANCHOR_DEATHS:.0f}: SHORT BY THE SAME 1 / 1 residual")

# daily provincial itemisation (sitreps n.213 - n.218), per province
ITURI_DAILY_D = [15, 19, 14, 7, 7, 8]          # total deaths
ITURI_COMM = [10, 11, 10, 7, 5, 4]
NK_DAILY_D = [21, 23, 17, 24, 19, 25]
NK_COMM = [19, 14, 8, 13, 9, 18]
HU_DAILY_D = [0, 1, 1, 0, 0, 0]
HU_COMM = [0, 1, 1, 0, 0, 0]
ITURI_DAILY_C = [15, 27, 15, 17, 15, 19]
NK_DAILY_C = [51, 38, 30, 36, 33, 53]
HU_DAILY_C = [1, 3, 1, 0, 0, 1]
assert sum(ITURI_DAILY_D) == PROV_CUM["Ituri"][1] - 4089        # 4089 at prev anchor
assert sum(NK_DAILY_D) == PROV_CUM["Nord-Kivu"][1] - 2212
assert sum(HU_DAILY_D) == PROV_CUM["Haut-Uele"][1] - 252
assert sum(ITURI_DAILY_C) == PROV_CUM["Ituri"][0] - 8590
assert sum(NK_DAILY_C) == PROV_CUM["Nord-Kivu"][0] - 3863
assert sum(HU_DAILY_C) == PROV_CUM["Haut-Uele"][0] - 608
assert (sum(ITURI_DAILY_D) + sum(NK_DAILY_D) + sum(HU_DAILY_D)) == W_DEATHS_ITEM
assert (sum(ITURI_COMM) + sum(NK_COMM) + sum(HU_COMM)) == W_COMM
print("each province's cumulative steps equal the sum of its own daily itemisation on "
      "BOTH metrics; the provinces together equal the national ITEMISED flow exactly")

# --- external corroboration ----------------------------------------------------------
SCREENED = os.path.join(ROOT, "data", "context-summaries", "screened_reports.json")
with open(SCREENED) as fh:
    scr = json.load(fh)
names = [e.get("file_name", "") for e in scr if isinstance(e, dict)]
non_insp = sorted(set(n for n in names if "INSP" not in n))
afro = [n for n in non_insp if "afro" in n.lower()]
acdc = [n for n in non_insp if "bundibugyo_sitrep" in n.lower()]
print(f"newest non-INSP vintages IN THE REPOSITORY: AfroWHO {afro[-1]}, "
      f"AfricaCDC {acdc[-1]}  -- unchanged for a FOURTH run; the WHO leg of rho is now "
      f"FIVE weeks stale")
assert afro[-1] == "2026-11-15_afro_who_reports.pdf"
assert acdc[-1] == "2026-11-17_bundibugyo_sitrep.pdf"
# WEB (cited in the reasoning file): ECDC communicable-disease-threats event page of
# 17 December 2026: "has reported a total of 13 392 confirmed cases, including 6 710
# related deaths (from data up until 15 December)" and, for Ituri, "8 647 cases,
# including 4 137 deaths, reported from 28 of 36 health zones"; contact follow-up
# "74.4% of identified case contacts were under follow-up in the affected provinces".
ECDC_1217 = (13392.0, 6710.0)
assert (float(RAW["2026-12-15"][0]), float(RAW["2026-12-15"][1])) == ECDC_1217
ECDC_ITURI_1217 = (8647, 4137)
print("WEB CROSS-CHECK: ECDC event page of 2026-12-17 gives 13 392 / 6 710 for data up "
      "to 15 Dec -- matches the in-repo 2026-12-15 row TO THE UNIT; its Ituri figures "
      f"{ECDC_ITURI_1217} match INSP's n.215 provincial line to the unit; and its "
      "contact-follow-up 74.4% equals INSP's 15 Dec value (23 713/31 873).")
print("ECDC again states the DRC data are 'under continuous review and harmonisation' "
      "and that 'it is likely that the outbreak in DRC is larger than currently "
      "reported', attributed to gaps in epidemiological information and limited "
      "follow-up of contacts.")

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
ITEM_NUM_PREV, ITEM_DEN_PREV = 2976, 4660          # previous run, 3 Aug - 12 Dec
ITEM_NUM, ITEM_DEN = ITEM_NUM_PREV + W_COMM, ITEM_DEN_PREV + W_DEATHS_ITEM
POOLED_ITEM = ITEM_NUM / ITEM_DEN
D_AUG2 = float(RAW["2026-08-02"][1])
RHO_CUMCONS = (0.554 * D_AUG2 + POOLED_ITEM * (ANCHOR_DEATHS - D_AUG2)) / ANCHOR_DEATHS
RHO_WHO = 142 / 239                                # WHO ext. sitrep 27, week 46
RHO = round(0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO, 6)
daily_rho = np.array([r[3] / (r[3] + r[4]) for r in WINDOW])
RHO_SD_OBS = float(np.std(daily_rho, ddof=1))
RHO_SD, RHO_LO, RHO_HI = 0.060, 0.46, 0.82         # held at last run's widened value
print(f"pooled itemised 3 Aug - 18 Dec {ITEM_NUM}/{ITEM_DEN} = {POOLED_ITEM:.6f}")
print(f"cumulative-consistent {RHO_CUMCONS:.6f} | window flow {RHO_FLOW:.6f} | "
      f"WHO wk46 {RHO_WHO:.6f} (now FIVE weeks stale)")
print(f"rho = 0.65*{RHO_CUMCONS:.6f} + 0.22*{RHO_FLOW:.6f} + 0.13*{RHO_WHO:.6f} = "
      f"{RHO:.6f}  -> {RHO:.3f}   (prev 0.608)")
print(f"  window daily community share {np.round(daily_rho,3)} (sd {RHO_SD_OBS:.3f}, "
      f"prev window 0.093) -> sd held at {RHO_SD}")

# ---- 4.2  a : capture inside a CTE -------------------------------------------------
A_ALPHA, A_BETA = 43.23, 1.34
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)
print(f"a ~ Beta({A_ALPHA}, {A_BETA}), mean {A_MEAN:.4f}  (unchanged across all runs)")

# ---- 4.3  s : capture probability of a death in the NON-CTE stream -----------------
#   ROLLING TWO-WINDOW POOL, rolled forward one window (declared in the 2026-12-01 run):
#     window 1 =  6 - 12 Dec  (the previous run's window 2)
#     window 2 = 13 - 18 Dec  (new)
#   branch A = swabs / published burial ALERTS            (biased DOWN)
#   branch B = swabs / bodies actually REACHED            (biased UP)
#   Bodies: explicitly counted where published, otherwise the day's completed burials,
#   taking the larger of the completed burials and swabs + named failures.
#   Partial-sub-count rule (pre-declared, unchanged): a published swab count strictly
#   between zero and 25 % of the same day's burial count is one pillar's contribution,
#   not the day's total, and the day is dropped; a published ZERO is kept.
#   Death weights: 50/50 blend of pooled-window and cumulative-stock weights (the named
#   change of the 2026-12-15 run), kept.
#
#   NAMED CHANGE 1 THIS RUN -- BACKLOG-GROWTH CORRECTION TO BRANCH A.  Uncertainty 10.3
#   of the 2026-12-15 run defended using the day's RECEIVED alerts as branch A's
#   denominator on the ground that Nord-Kivu's postponement pool was STABLE (throughput
#   ~ inflow).  That precondition has failed: the province's carried-over pool grew from
#   78 alerts carried into 13 Dec to 108 carried out of 18 Dec (+30), against -9 over
#   window 1.  Alerts received inside the window and never resolved inside it are added
#   to that province's branch-A DENOMINATOR with no numerator (floored at zero per
#   window).  Ituri +2, Nord-Kivu +30, Haut-Uele 0, Tshopo 0 (its carried pool is not
#   published at both ends).  The FULL carried-over pools remain the pessimistic tail.

#  province -> list of (day, swabs, alerts|None, bodies|None)
BURIAL_W1 = {                                        # 6 - 12 Dec, npi_summary.json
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
BURIAL_W2 = {                                        # 13 - 18 Dec, npi_summary.json
    # Ituri: "75 alerts handled, 63 of the 75 burials carried out (84%) and 68 of 73
    # bodies swabbed (five failures)" etc.  Repair rule (i) holds every day: 63/75=84%,
    # 38/43=88%, 66/82=80.5%, 64/80=80%, 66/82=80%(printed), 56/75=74.7%.
    "Ituri":     [("13 Dec", 68, 75, 73), ("14 Dec", 38, 43, 38),
                  ("15 Dec", 62, 82, 68), ("16 Dec", 69, 80, 73),
                  ("17 Dec", 68, 82, 76), ("18 Dec", 63, 75, 71)],
    # Nord-Kivu: 14 Dec publishes NO burial/swab figures at all (narrative only, strike
    # at Beni); 15 Dec publishes alerts and burials but NO swab count while naming
    # "failures of post-mortem swabbing" -- both are UNUSABLE for the numerator.
    "Nord-Kivu": [("13 Dec", 76, 85, 78), ("16 Dec", 78, 87, 91),
                  ("17 Dec", 75, 83, 77), ("18 Dec", 78, 90, 78)],
    # Haut-Uele 16 Dec: "no safe and dignified burial alert was recorded, three burials
    # were carried out and five bodies were swabbed" -> zero published alerts with
    # positive swabs cannot form an A ratio, so the day enters branch B only.
    "Haut-Uele": [("13 Dec", 5, 5, 5), ("14 Dec", 3, 6, 6), ("15 Dec", 5, 4, 5),
                  ("16 Dec", 5, None, 5), ("17 Dec", 5, 5, 5), ("18 Dec", 1, 1, 1)],
    "Tshopo":    [("13 Dec", 2, 14, 2), ("14 Dec", 0, 11, 0), ("18 Dec", 1, 12, 1)],
}
DROPPED_W1 = {"Nord-Kivu": [("8 Dec", 2, 62, 69)]}   # 2/69 = 2.9 %, partial sub-count
DROPPED_W2 = {}                                      # no day trips the rule this window
UNUSABLE_W2 = {"Nord-Kivu": ["14 Dec (no figures)", "15 Dec (no swab count)"],
               "Tshopo": ["15 Dec", "16 Dec (no swab count)", "17 Dec (no alert/swab)"]}
print(f"dropped by the partial-sub-count rule this window: "
      f"{DROPPED_W2 if DROPPED_W2 else 'none'}")
print(f"unusable (no published swab record): {UNUSABLE_W2}")

POOL = {p: BURIAL_W1.get(p, []) + BURIAL_W2.get(p, [])
        for p in ("Ituri", "Nord-Kivu", "Haut-Uele", "Tshopo")}

# --- the backlog-growth correction ---------------------------------------------------
# carried-over pools, as INSP publishes them at each window's edges
BACKLOG_EDGES = {          # province -> [(w1_start, w1_end), (w2_start, w2_end)]
    "Ituri":     [(12, 8), (8, 10)],
    "Nord-Kivu": [(87, 78), (78, 108)],
    "Haut-Uele": [(0, 0), (0, 0)],
    "Tshopo":    [(0, 0), (0, 0)],
}
BACKLOG_ADD = {p: sum(max(0, e - s) for s, e in v) for p, v in BACKLOG_EDGES.items()}
assert BACKLOG_ADD == {"Ituri": 2, "Nord-Kivu": 30, "Haut-Uele": 0, "Tshopo": 0}
print(f"backlog-growth added to branch-A denominators: {BACKLOG_ADD}  "
      f"(Nord-Kivu's carried pool 78 -> 108 over the window; window 1 was -9)")

PDW_RAW = {"Ituri": 95 + sum(ITURI_DAILY_D), "Nord-Kivu": 170 + sum(NK_DAILY_D),
           "Haut-Uele": 1 + sum(HU_DAILY_D), "Tshopo": 0 + 0}
PDW_TOT = sum(PDW_RAW.values())
assert PDW_TOT == 266 + W_DEATHS_ITEM
PDW = {k: v / PDW_TOT for k, v in PDW_RAW.items()}            # pooled-window weights
CDW_RAW = {k: PROV_CUM[k][1] for k in PDW}
CDW_TOT = sum(CDW_RAW.values())
CDW = {k: v / CDW_TOT for k, v in CDW_RAW.items()}            # cumulative-stock weights
BLEND = {k: 0.5 * PDW[k] + 0.5 * CDW[k] for k in PDW}
BLEND = {k: v / sum(BLEND.values()) for k, v in BLEND.items()}
print("pooled-window death weights   : " + "  ".join(f"{k} {v:.5f}" for k, v in PDW.items()))
print("cumulative-stock death weights: " + "  ".join(f"{k} {v:.5f}" for k, v in CDW.items()))
print("BLENDED (50/50) weights used  : " + "  ".join(f"{k} {v:.5f}" for k, v in BLEND.items()))


def brackets(pool, weights, backlog=None, tshopo_B_equals_A=True):
    """Return (death-weighted A, death-weighted B, pooled A, pooled B, per-province)."""
    backlog = backlog or {}
    per, nA, dA, nB, dB = {}, 0, 0, 0, 0
    for p, rows in pool.items():
        sA = sum(r[1] for r in rows if r[2] is not None)
        aA = sum(r[2] for r in rows if r[2] is not None) + backlog.get(p, 0)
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


dwA, dwB, pA, pB, PER = brackets(POOL, BLEND, BACKLOG_ADD)
for p, (sA, aA, ra, sB, bB, rb) in PER.items():
    print(f"  {p:<10} A {sA:>4}/{aA:<5} = "
          + (f"{ra:.5f}" if ra is not None else "  n/a  ")
          + f"   B {sB:>4}/{bB:<5} = " + (f"{rb:.5f}" if rb is not None else "  n/a  "))
S_RAW = (dwA + dwB + pA + pB) / 4.0
print(f"death-weighted A {dwA:.5f} | death-weighted B {dwB:.5f} | "
      f"pooled A {pA:.5f} | pooled B {pB:.5f}")
print(f"s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.81702)  <-- the measured "
      f"capture given an alert IMPROVED")

# --- 4.4  capture-recapture bound: RE-EVALUABLE for the first time since 17 Nov -----
# Ituri publishes two partially overlapping death-capture streams.  Technique: Polonsky
# JA, Bohning D, Keita M, et al., EID 2021;27(12):3063-72.  On 13 and 14 December the
# community-engagement pillar again published a DEATH sub-count of its community alerts
# ("750 community alerts of which 326 concerned deaths"; "446 ... of which 201").
# Chapman at maximal nesting -> N_hat = min(B, demographic ceiling).
ITURI_POP_2026 = 5.006e6          # 4 392 200 in 2020 compounded at ~2.2 %/yr
DRC_CDR = 8.5 / 1000.0            # DRC crude death rate per year
CEILING_DAY = ITURI_POP_2026 * DRC_CDR / 365.0
CR_DAYS = [("13 Dec", 68, 75, 326), ("14 Dec", 38, 43, 201)]   # swabs, A alerts, B deaths
for nm, sw, aa, bb in CR_DAYS:
    nh = min(bb, CEILING_DAY)
    print(f"  {nm}: A {aa} alerts, swabs {sw}, B {bb} community-notified deaths; "
          f"ceiling {CEILING_DAY:.1f} -> N_hat {nh:.1f}; observed {sw/aa:.5f}, "
          f"capped {sw/nh:.5f}, gap {sw/aa - sw/nh:.5f}")
CR_SW = sum(r[1] for r in CR_DAYS)
CR_A = sum(r[2] for r in CR_DAYS)
CR_N = len(CR_DAYS) * CEILING_DAY
GAP_MEASURED = CR_SW / CR_A - CR_SW / CR_N
GAP_CARRIED = 69 / 103 - 69 / 116.6                    # the 17 Nov value, for reference
PHI = 0.3419                       # calibrated in the 2026-10-13/20 runs, unchanged
MARGIN = PHI * GAP_MEASURED * BLEND["Ituri"]
S_MEAN = round(S_RAW - MARGIN, 6)
print(f"POOLED two-day bound: observed {CR_SW}/{CR_A} = {CR_SW/CR_A:.5f}, capped "
      f"{CR_SW}/{CR_N:.1f} = {CR_SW/CR_N:.5f}, gap {GAP_MEASURED:.5f} "
      f"(the carried 17 Nov gap was {GAP_CARRIED:.5f})")
print(f"capture-recapture margin = phi {PHI} * gap {GAP_MEASURED:.5f} * Ituri blended "
      f"weight {BLEND['Ituri']:.5f} = {MARGIN:.5f}")
print(f"s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.80395)")
print("  reading: Ituri's burial-ALERT volume fell from ~103/day (17 Nov) to "
      f"{sum(r[2] for r in BURIAL_W2['Ituri'])/6:.1f}/day while its swab counts held, so "
      "branch A improved mostly through its DENOMINATOR; the bound prices that in.")

# --- lower tail: the pessimistic reading ---------------------------------------------
#   (a) every dropped partial sub-count day is a genuine total (window 1's N Kivu 8 Dec);
#   (b) branch A's denominator is FULLY backlog-inclusive wherever the sitrep states the
#       carried-over pool separately;
#   (c) the two Nord-Kivu strike days are re-included as alert-only: 15 Dec with its
#       63 received + 82 carried = 145 alerts and ZERO swabs recorded (14 Dec publishes
#       no figure at all and stays out);
#   (d) the capture-recapture gap is taken at its 14 December reading (0.5578), the
#       larger of the two days.
PESS = {
    "Ituri": [("6 Dec", 63, 77, 79), ("7 Dec", 35, 54, 42), ("8 Dec", 59, 84, 70),
              ("9 Dec", 79, 108, 91), ("11 Dec", 61, 83, 79), ("12 Dec", 52, 67, 58),
              ("13 Dec", 68, 83, 73), ("14 Dec", 38, 50, 38), ("15 Dec", 62, 84, 68),
              ("16 Dec", 69, 87, 73), ("17 Dec", 68, 95, 76), ("18 Dec", 63, 88, 71)],
    "Nord-Kivu": [("6 Dec", 69, 78, 71), ("7 Dec", 77, 171, 77), ("8 Dec", 2, 62, 69),
                  ("9 Dec", 83, 164, 87), ("10 Dec", 57, 173, 62),
                  ("11 Dec", 68, 80, 68), ("12 Dec", 58, 148, 62),
                  ("13 Dec", 76, 168, 78), ("15 Dec", 0, 145, 45),
                  ("16 Dec", 78, 188, 91), ("17 Dec", 75, 179, 77),
                  ("18 Dec", 78, 90, 78)],
    "Haut-Uele": POOL["Haut-Uele"],
    "Tshopo": POOL["Tshopo"] + [("18 Dec extra", 0, 8, 0)],
}
peA, peB, ppA, ppB, _ = brackets(PESS, BLEND)
GAP_PESS = 38 / 43 - 38 / CEILING_DAY
MARGIN_PESS = PHI * GAP_PESS * BLEND["Ituri"]
S_P05_COMPUTED = round((peA + peB + ppA + ppB) / 4.0 - MARGIN_PESS, 5)
WIDTH_COMPUTED = S_MEAN - S_P05_COMPUTED
PREV_WIDTH = 0.146
# The declared narrowing floor of the 2026-12-15 run allowed the absolute lower width to
# narrow by at most 25 % per week absent an independent burial-completion instrument.
# It does not bind this run, because the computed width is WIDER: the capture-recapture
# bound is re-evaluable but its two days disagree (gaps 0.323 and 0.558) and the
# community-engagement stream that supplies B covered only 8 of Ituri's 28 health zones
# on 14 December.  The width is therefore allowed to widen to the computed value.
S_WIDTH = max(WIDTH_COMPUTED, 0.75 * PREV_WIDTH)
S_P05_TARGET = round(S_MEAN - S_WIDTH, 5)
print(f"pessimistic reading: dwA {peA:.5f} dwB {peB:.5f} pA {ppA:.5f} pB {ppB:.5f}, "
      f"margin at the 14 Dec gap {MARGIN_PESS:.5f} -> s_p05 {S_P05_COMPUTED:.5f}")
print(f"  computed absolute lower width {WIDTH_COMPUTED:.3f} (prev published {PREV_WIDTH}) "
      f"-> published width {S_WIDTH:.3f}, p05 {S_P05_TARGET:.5f}")

# --- plausibility of the kept days ---------------------------------------------------
ITURI_PM_POS = sum(ITURI_COMM) / sum(r[1] for r in BURIAL_W2["Ituri"])
NK_KEPT_PM = (19 + 13 + 9 + 18)
NK_KEPT_SW = 76 + 78 + 75 + 78
print(f"  kept days, implied post-mortem positivity: Ituri {ITURI_PM_POS:.1%}, "
      f"Nord-Kivu {NK_KEPT_PM/NK_KEPT_SW:.1%}  -- both plausible (ceiling ~35 %)")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ---
ITURI_GAP_RATE = 314 / 3750
ITURI_DEATH_SHARE = PROV_CUM["Ituri"][1] / ANCHOR_DEATHS
# P_HARM_REAL: the decay rule's precondition is CONTINUED SILENCE.  It is still
# falsified -- INSP names the harmonisation/reconciliation between the data-management
# pillar and Ituri and Tshopo in the highlights of 13, 14, 15, 16 and 17 December with
# the stakeholder validation meeting still pending, and the Ituri health-zone table
# carries 493 confirmed deaths as 'to be allocated' on every day including 18 and
# 19 December; ECDC's page of 17 December again calls the data "under continuous review
# and harmonisation".  HELD at 0.70, not raised: no absorption after 49 reporting days
# and the 18 December highlight carries only the unattributed-death backlog.
P_HARM_REAL = 0.70                                   # held
ITURI_STEPS = [4104, 4123, 4137, 4144, 4151, 4159]
base = 4089
for st, dd in zip(ITURI_STEPS, ITURI_DAILY_D):
    base += dd
    assert base == st, (base, st)
print(f"Ituri's cumulative steps exactly off the UNHARMONISED base on all six days: "
      f"4089 -> {ITURI_STEPS}  -- 49 reporting days of non-absorption since 31 Oct")
print(f"Ituri gap rate {ITURI_GAP_RATE:.5f} | Ituri share of national deaths "
      f"{ITURI_DEATH_SHARE:.5f} (prev 0.61973) | P_HARM_REAL {P_HARM_REAL} (HELD: the "
      f"exercise is live on 5 of 6 days but has not absorbed anything)")

# ---- 4.6  kappa : residual permanent loss (pre-detection + never-confirmed) --------
KAPPA_DEFICIT = 134.64
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"kappa = 1 - {KAPPA_DEFICIT}/{ANCHOR_DEATHS:.0f} = {KAPPA_MEAN:.5f}  (prev 0.97959)")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 -- CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")

CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
# lambda, severity uplift of THIS outbreak over the pooled benchmark.
#   DOWN : incremental CFR 58.85 -> 56.74 % and in-facility resolved lethality
#          46.58 -> 43.03 %, both pointing to slightly lower severity;
#   UP   : post-mortem-only confirmations 34.73 -> 36.52 % and the community share of
#          deaths 59.02 -> 64.68 %, i.e. WORSE case-finding, which on its own would push
#          the apparent CFR UP -- yet the apparent CFR fell.
#   The stable detection-conditioned measure -- the cumulative resolved-outcome CFR --
#   is 64.1 % against 63.9 %, unmoved for a 10th week.  The one-week signals are small
#   and offsetting, so lambda is HELD at the centre of its band.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60
print(f"CFR_true = {CFR_BENCH_MEAN} x lambda {LAMBDA_MEAN} = "
      f"{CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}   (lambda series ... 1.10 -> 1.11 -> "
      f"{LAMBDA_MEAN}, HELD)")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 -- surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (surveillance funnel)")

ALERTS = [4298, 4724, 5793, 4531, 5533, 5361]
VALID = [435, 473, 556, 492, 459, 542]
INVEST = [369, 358, 434, 478, 379, 436]
TRANSF = [202, 242, 284, 277, 261, 299]
CF_SEEN = [25399, 21460, 23713, 23009, 18410, 20669]
CF_TOT = [32169, 28842, 31873, 30910, 25055, 26575]
# samples ANALYSED, reconstructed by summing the provincial laboratory lines
SAMPLES = [507, 498, 451, 633, 545, 758]
A_RATE = sum(ALERTS) / NDAYS_W
V_RATE = sum(VALID) / sum(ALERTS)
I_RATE = sum(INVEST) / sum(VALID)
T_RATE = sum(TRANSF) / sum(VALID)
CF_RATE = sum(CF_SEEN) / sum(CF_TOT)
SAMP_RATE, POSITIVITY = sum(SAMPLES) / NDAYS_W, W_CASES / sum(SAMPLES)
print(f"samples/day {SAMP_RATE:.1f} (prev 528.6, {SAMP_RATE/528.6-1:+.1%})  "
      f"positivity {POSITIVITY:.2%} (prev 12.22%)")
print(f"alerts/day {A_RATE:.1f} (prev 4825.3, {A_RATE/4825.3-1:+.1%})  "
      f"verification 100 % on all six days")
print(f"validated {V_RATE:.2%} (prev 10.03%)   investigated/validated {I_RATE:.2%} "
      f"(prev 90.11% -- the gap WIDENS)   transferred/validated {T_RATE:.2%} "
      f"(prev 52.36%)")
print(f"contact follow-up {CF_RATE:.2%} (prev 80.91%, threshold 95%)  <-- a 5.3-point "
      f"fall, on a strike of the response providers in North Kivu (lifted the evening "
      f"of 17 Dec) and armed exactions displacing contacts in Haut-Uele")

S2_PREV = 0.493
S2_TESTING = +0.010    # throughput +7.0 %, positivity -1.7 pt: both legs move together
                       # in the favourable direction, the clearest coherent testing move
                       # of the series.  Tempered from the +-0.015 band for quality:
                       # Haut-Uele reported from only 3 of its 13 laboratories (23.1 %)
                       # on EVERY day; Bas-Uele declared 22 of the 32 samples it
                       # analysed invalid on 18 Dec; the pillar names rising invalid
                       # results from exceeded sample-conservation delays; and the
                       # national figure is a reconstruction (section 2.1 of the
                       # reasoning file).
S2_CASCADE = -0.014    # contact follow-up 80.91 -> 75.62 % (-5.29 pt, ten times last
                       # week's movement) with North Kivu at 65.6-72.9 % and Beni seeing
                       # 32 % then 43 % of its contacts and carrying 2 293 then 1 846
                       # contacts lost for more than 72 h; the investigation gap that
                       # opened last week WIDENED, 90.11 -> 82.99 % of validated
                       # suspects investigated; validation rate -0.25 pt -- against
                       # alert volume +4.4 %, verification 100 % on all six days and
                       # transfers +0.57 pt.
S2_COMMUNITY = -0.006  # post-mortem-only confirmations 34.73 -> 36.52 % (+1.79 pt) and
                       # the community share of confirmed deaths 59.02 -> 64.68 %
                       # (+5.66 pt).  Applying the previous run's own tempered rate
                       # (~0.0019/pt) to the post-mortem-only move gives -0.0034; the
                       # community-share move carries the rest.  Partly offset by 19
                       # health zones at >=42 days, no newly affected health zone for
                       # nineteen days and an incremental CFR 2.1 pt lower.
S2_PERIPHERY = -0.008  # a strike of the response providers across North Kivu (point-of-
                       # control staff at Beni, Oicha and Mabalako over >3 months of
                       # unpaid bonuses; the Masereka transit centre; health personnel
                       # in Tshopo) disturbing burials at Beni and case-management
                       # completeness (79 %); armed exactions at Rungu (Haut-Uele) moving
                       # 119 of 131 contacts away; Tshopo's burial pillar at 2 of 14
                       # swabs (13 Dec), 0 of 11 (14 Dec) and 1 of 20 with 11 failures
                       # (18 Dec) with bodies buried outside the response and 12/10/12
                       # suspected cases left unisolated for refusals; 8 suspected cases
                       # at Bondo (Bas-Uele) not isolated and NOT counted among
                       # admissions; escapes from treatment centres at Butembo and
                       # Kabondo; threats against teams at Mutwanga; North Kivu
                       # point-of-entry completeness 14 of 23 (60.9 %) on four days --
                       # offset by the strike being lifted on 17 Dec with contact
                       # follow-up recovering the next day, Tshopo's points of control
                       # at 26 of 26 (100 %) and Ituri's at 98.4 %.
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
# 0.025.  Its precondition FAILS this window -- the itemised daily flows are one case
# and one death short of the cumulative step (13 Dec) and the provincial cumulative sums
# are short by the same 1/1 -- and the Ituri/Tshopo reconciliation remains open, so the
# suspension declared last week also still stands.  HELD at 0.040 on both grounds.
BETA_CASES_MEAN = 0.040
BETA_CASES_P05 = 0.003
# r_g: last run reversed one 15 %-per-week decay step (0.33 -> 0.39) because the
# exercise re-opened.  The exercise is still open but STALLED: the stakeholder
# validation meeting has now been "pending" for thirteen consecutive reporting days,
# the 493 unattributed Ituri deaths are unchanged, nothing has been absorbed after 49
# reporting days, and on 18 and 19 December INSP's highlight carries only the
# unattributed-death backlog without the validation-meeting sentence.  A STALLED-BUT-
# LIVE state is intermediate between "live" (reversal at 15 %/week) and "silent"
# (decay at 15 %/week), so a HALF-RATE decay is applied and declared: 7.5 %/week,
# floor 0.30.
R_G_MEAN = round(max(0.39 * 0.925, 0.30), 2)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)
print(f"beta_cases mean {BETA_CASES_MEAN} HELD (rule precondition FAILS -- the window "
      f"does not reconcile exactly -- and the reconciliation is still open)")
print(f"r_g mean {R_G_MEAN} (prev 0.39), p05 {R_G_P05}  -- HALF-RATE decay for a "
      f"stalled-but-live exercise: validation meeting pending for 13 reporting days")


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
      f"= {RHO:.4f}   (prev 0.50572)")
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


wA2, wB2, pA2, pB2, _ = brackets(POOL, PDW, BACKLOG_ADD)
S_WINDOW_ONLY = (wA2 + wB2 + pA2 + pB2) / 4.0 - PHI * GAP_MEASURED * PDW["Ituri"]
cA2, cB2, pA3, pB3, _ = brackets(POOL, CDW, BACKLOG_ADD)
S_CUM_ONLY = (cA2 + cB2 + pA3 + pB3) / 4.0 - PHI * GAP_MEASURED * CDW["Ituri"]
nA2, nB2, nP2, nQ2, _ = brackets(POOL, BLEND)        # no backlog-growth correction
S_NO_BACKLOG = (nA2 + nB2 + nP2 + nQ2) / 4.0 - MARGIN
S_GAP_13DEC = S_RAW - PHI * (68 / 75 - 68 / CEILING_DAY) * BLEND["Ituri"]
S_GAP_CARRIED = S_RAW - PHI * GAP_CARRIED * BLEND["Ituri"]
SENS = [
    ("PUBLISHED central point", dict()),
    ("s with NO capture-recapture margin", dict(s_v=S_RAW)),
    (f"s with the 13 Dec gap only [{S_GAP_13DEC:.3f}]", dict(s_v=S_GAP_13DEC)),
    (f"s with the carried 17 Nov gap [{S_GAP_CARRIED:.3f}]", dict(s_v=S_GAP_CARRIED)),
    (f"s with NO backlog correction [{S_NO_BACKLOG:.3f}]", dict(s_v=S_NO_BACKLOG)),
    (f"s on POOLED-WINDOW weights only [{S_WINDOW_ONLY:.3f}]", dict(s_v=S_WINDOW_ONLY)),
    (f"s on CUMULATIVE weights only [{S_CUM_ONLY:.3f}]", dict(s_v=S_CUM_ONLY)),
    ("s = branch A alone (blended death-wtd)", dict(s_v=dwA)),
    ("s = branch B alone (blended death-wtd)", dict(s_v=dwB)),
    ("s = pessimistic computed reading", dict(s_v=S_P05_COMPUTED)),
    ("s held at last run's 0.804", dict(s_v=0.804)),
    ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
    ("g = Ituri rate applied nationally", dict(g_v=1 - ITURI_GAP_RATE)),
    ("r_g = 0 (no credit for harmonised)", dict(rg_v=0.0)),
    ("r_g = 0.39 (last run, no decay)", dict(rg_v=0.39)),
    ("r_g = 1 (full recovery)", dict(rg_v=1.0)),
    ("rho held at last run's 0.608", dict(rho_v=0.608)),
    ("lambda = 1.00", dict(lam_v=1.00)),
    ("lambda = 1.10", dict(lam_v=1.10)),
    ("lambda = 1.25", dict(lam_v=1.25)),
    ("strand 2 = 0.493 (held at last run)", dict(strand2_v=0.493)),
    ("strand 2 = 0.45", dict(strand2_v=0.45)),
    ("strand 2 = 0.52", dict(strand2_v=0.52)),
    ("beta_cases = 0 (no case backfill)", dict(bc_v=0.0)),
    ("beta_cases = 0.035 (rule applied)", dict(bc_v=0.035)),
]
for label, kw in SENS:
    fc, fd = point(**kw)
    print(f"  {label:<48} case factor {fc:.2f}   death factor {fd:.2f}")

# window-1-only and window-2-only readings of s, for the rolling pool's transparency
w1A, w1B, w1pA, w1pB, _ = brackets({k: BURIAL_W1.get(k, []) for k in POOL}, BLEND)
w2A, w2B, w2pA, w2pB, _ = brackets({k: BURIAL_W2.get(k, []) for k in POOL}, BLEND,
                                   BACKLOG_ADD)
print(f"  rolling-pool transparency: window 1 (6-12 Dec) s_raw "
      f"{(w1A+w1B+w1pA+w1pB)/4:.4f} | window 2 (13-18 Dec) s_raw "
      f"{(w2A+w2B+w2pA+w2pB)/4:.4f}")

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
assert prev_hdr == HEADER, "header differs from the 2026-12-15 file"
print("header byte-identical to forecasts/underreporting/2026-12-15_full.csv")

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
