#!/usr/bin/env python3
# =====================================================================================
#  UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease, DR Congo
#  forecast_date 2026-12-29   anchor_date 2026-12-25   country DRC
#
#  Estimand: of all TRUE BDBV cases (by symptom onset) and deaths (by date of death) in
#  DRC up to the anchor, whether or not they were ever tested, the fraction EVER
#  reported as a confirmed case / confirmed death, INCLUDING reports that arrive after
#  the anchor.  Reports merely pending are NOT underreporting here -- they belong to the
#  parallel late-reporting (nowcast-delay) task.  Section 7's backfill credit is the one
#  explicit step that keeps the two estimands disjoint.
#
#  Present-state nowcast keyed to anchor_date.  No +1..+4 horizons, no horizon column.
#
#  Method (unchanged in structure from every previous run of this series):
#     q_gap = g * kappa * (a + s R)/(1 + R),  R = rho a /((1-rho) s)       (deaths)
#     p/q   = CFR_true / CFR_obs_adj                                      (identity)
#     p_gap = geometric blend of (q_gap * p/q) and a surveillance-funnel prior
#     p, q  = gap + backfill credit                                       (permanence)
#
#  numpy only (no scipy in this environment); deterministic given SEED.
# =====================================================================================
import csv
import datetime as dt
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))          # <repo>/reasoning/code
ROOT = os.path.dirname(os.path.dirname(HERE))              # <repo>

FORECAST_DATE = "2026-12-29"
ANCHOR_DATE = "2026-12-25"
COUNTRY = "DRC"
OUT_CSV = os.path.join(ROOT, "forecasts", "underreporting", f"{FORECAST_DATE}_full.csv")
PREV_CSV = os.path.join(ROOT, "forecasts", "underreporting", "2026-12-22_full.csv")

SEED = 20261229
NDRAW = 600_000
RNG = np.random.default_rng(SEED)
RNG_FIT = np.random.default_rng(SEED + 1)


def hdr(t):
    print("\n" + "=" * 86)
    print(t)
    print("=" * 86)


# =====================================================================================
# 1.  ANCHOR AND REPORTED COUNTS -- in-repo series is the reference for ALL counts
# =====================================================================================
hdr("1.  ANCHOR (data/processed/DRC_numerical_data_daily.csv)")

CSV_IN = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
RAW = {}
with open(CSV_IN) as fh:
    rd = csv.reader(fh)
    HEAD = next(rd)
    for row in rd:
        # nom,date,cum_conf_cases,cum_conf_deaths,cum_recovered,cum_susp_cases,
        # cum_susp_deaths,susp_in_isolation,susp_under_investigation
        RAW[row[1]] = (row[2], row[3], row[4], row[7])
assert HEAD[2] == "national_cumulative_confirmed_cases"
assert HEAD[3] == "national_cumulative_confirmed_deaths"

# --- the anchor window, cell by cell, exactly as the file carries it ------------------
WINDOW_RAW = {
    "2026-12-19": ("13637", "6843", "3849", "909"),
    "2026-12-20": ("13709", "6879", "3858", "946"),
    "2026-12-21": ("13759", "6917", "3885", "890"),
    "2026-12-22": ("13828", "6955", "3908", "929"),
    "2026-12-23": ("13875", "6974", "3921", "909"),
    "2026-12-24": ("13946", "7021", "3937", "874"),
    "2026-12-25": ("14001", "7066", "3945", "846"),
}
for d, v in WINDOW_RAW.items():
    assert RAW[d] == v, (d, RAW[d], v)
assert RAW["2026-12-18"] == ("13566", "6800", "3815", "1036")   # previous anchor
assert RAW["2026-08-02"][1] == "1707"                           # used by rho
assert RAW["2026-10-30"][1] == "5058"                           # UNHARMONISED track
assert RAW["2026-11-06"][0] == "10878"                          # documented conflict
assert "2026-11-02" not in RAW

# the file's last two rows are BLANK on both metrics -> the anchor is 25 December
assert RAW["2026-12-26"][0] == "" and RAW["2026-12-26"][1] == ""
assert RAW["2026-12-27"][0] == "" and RAW["2026-12-27"][1] == ""
assert RAW["2026-12-27"][2] == "3963"            # only recovered is carried on 27 Dec
DATED = sorted(d for d, v in RAW.items() if v[0].strip() or v[1].strip())
assert DATED[-1] == ANCHOR_DATE, DATED[-3:]
print(f"last dated row on either metric = {DATED[-1]}  (2026-12-26 and -27 are blank on "
      f"both metrics; 2026-12-27 carries only recovered 3 963)")

ANCHOR_CASES = float(RAW[ANCHOR_DATE][0])
ANCHOR_DEATHS = float(RAW[ANCHOR_DATE][1])
ANCHOR_RECOV = float(RAW[ANCHOR_DATE][2])
assert (ANCHOR_CASES, ANCHOR_DEATHS, ANCHOR_RECOV) == (14001.0, 7066.0, 3945.0)

CRUDE_CFR = ANCHOR_DEATHS / ANCHOR_CASES
NO_OUTCOME = ANCHOR_CASES - ANCHOR_DEATHS - ANCHOR_RECOV
RESOLVED_CFR = ANCHOR_DEATHS / (ANCHOR_DEATHS + ANCHOR_RECOV)
print(f"anchor {ANCHOR_DATE}: {ANCHOR_CASES:.0f} confirmed cases, "
      f"{ANCHOR_DEATHS:.0f} confirmed deaths, {ANCHOR_RECOV:.0f} recovered")
print(f"crude confirmed CFR {CRUDE_CFR:.5f}  (prev anchor 6800/13566 = "
      f"{6800/13566:.5f}, a SEVENTH consecutive weekly rise)")
print(f"no recorded outcome {NO_OUTCOME:.0f} of {ANCHOR_CASES:.0f} = "
      f"{NO_OUTCOME/ANCHOR_CASES:.2%}  (prev 21.75%)")
print(f"resolved-outcome CFR {RESOLVED_CFR:.5f}  (prev 0.64064 -- flat for an 11th week)")
print(f"suspected cases in isolation at the anchor {RAW[ANCHOR_DATE][3]} (prev 1036)")

# --- the suspected-case columns still cannot support the 'never tested' signal -------
LAST_SUSP = {}
with open(CSV_IN) as fh:
    rd = csv.reader(fh)
    next(rd)
    for row in rd:
        for col, name in ((5, "national_cumulative_suspected_cases"),
                          (6, "national_cumulative_suspected_deaths"),
                          (8, "national_suspected_cases_under_investigation")):
            if row[col].strip():
                LAST_SUSP[name] = (row[1], row[col])
assert LAST_SUSP["national_cumulative_suspected_cases"] == ("2026-08-05", "282")
assert LAST_SUSP["national_cumulative_suspected_deaths"] == ("2026-07-11", "91")
assert LAST_SUSP["national_suspected_cases_under_investigation"] == ("2026-08-05", "14673")
print("suspected-case columns last carry a value on " +
      ", ".join(f"{k.split('_')[-2]+'_'+k.split('_')[-1]}: {v[0]} = {v[1]}"
                for k, v in LAST_SUSP.items()))
print("  -> 'suspected cases never tested' remains the ONE named signal the permitted "
      "evidence cannot quantify (the alert cascade of section 6 is its proxy)")

# --- documented source conflicts ------------------------------------------------------
import json  # noqa: E402
META = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily_metadata.json")
with open(META) as fh:
    MD = json.load(fh)
CONF = {e["date"]: e for e in MD["github_parser_conflicts"]}
assert CONF["2026-10-30"]["differences"][0]["github_value"] == "5058"
assert CONF["2026-10-30"]["differences"][0]["resolution"] == "github_retained"
assert CONF["2026-11-06"]["differences"][0]["github_value"] == "10878"
# From 2026-11-26 onward the metadata's "parser_value" is the day's INCREMENT, not a
# rival cumulative; those rows are an independent read of the daily flows, and on every
# day of this window they equal the sitrep's own itemised new cases / new deaths.
PARSER_INC = {d: {x["column"]: x["parser_value"] for x in CONF[d]["differences"]}
              for d in WINDOW_RAW if d in CONF}
print("metadata parser increments over the window (an independent read of the flows):")
for d in sorted(PARSER_INC):
    print(f"   {d}: +{PARSER_INC[d]['national_cumulative_confirmed_cases']} cases / "
          f"+{PARSER_INC[d]['national_cumulative_confirmed_deaths']} deaths")

# =====================================================================================
# 2.  ANCHOR PERIOD 19 - 25 DECEMBER 2026 (INSP sitreps n.219 - n.225)
#     source: data/spread-summaries/spread_summary.json, entry 'DRC' (and the four
#     provincial entries); every figure below is a published sitrep line.
# =====================================================================================
hdr("2.  ANCHOR PERIOD 19-25 DEC (sitreps n.219-225)")

#        day      sitrep  new cases  community deaths  intra-CTE deaths
WINDOW = [("2026-12-19", 219,  71, 28, 15),
          ("2026-12-20", 220,  72, 26, 10),
          ("2026-12-21", 221,  50, 24, 14),
          ("2026-12-22", 222,  69, 26, 12),
          ("2026-12-23", 223,  47, 12,  7),
          ("2026-12-24", 224,  71, 28, 15),
          ("2026-12-25", 225,  55, 25, 20)]
NDAYS_W = len(WINDOW)
W_CASES_ITEM = sum(r[2] for r in WINDOW)
W_COMM = sum(r[3] for r in WINDOW)
W_CTE = sum(r[4] for r in WINDOW)
W_DEATHS_ITEM = W_COMM + W_CTE
# the cumulative steps the SERIES itself carries
W_CASES = ANCHOR_CASES - 13566.0
W_DEATHS = ANCHOR_DEATHS - 6800.0
RESID_CASES = W_CASES - W_CASES_ITEM
RESID_DEATHS = W_DEATHS - W_DEATHS_ITEM
assert (W_CASES, W_DEATHS) == (435.0, 266.0)
assert (W_CASES_ITEM, W_DEATHS_ITEM) == (435, 262)
# the itemised daily cases agree with the metadata parser increments to the unit
for d, _n, c, _cm, _ct in WINDOW:
    assert int(PARSER_INC[d]["national_cumulative_confirmed_cases"]) == c, d
W_RECOV = ANCHOR_RECOV - 3815.0
INC_CFR = W_DEATHS / W_CASES
RHO_FLOW = W_COMM / W_DEATHS_ITEM
POSTMORTEM_ONLY = W_COMM / W_CASES
INFAC_LETHAL = W_CTE / (W_CTE + W_RECOV)
print(f"window cases {W_CASES_ITEM} (cumulative step {W_CASES:.0f}, residual "
      f"{RESID_CASES:+.0f} -- the case side reconciles EXACTLY this week)")
print(f"window deaths itemised {W_DEATHS_ITEM} (cumulative step {W_DEATHS:.0f}, residual "
      f"{RESID_DEATHS:+.0f} -- traced to ITURI on 24 Dec, whose cumulative advanced 18 "
      f"against 14 itemised)")
print(f"incidence {W_CASES/NDAYS_W:.2f} cases/day (prev 59.33, "
      f"{W_CASES/NDAYS_W/59.333-1:+.1%}); deaths {W_DEATHS/NDAYS_W:.2f}/day (prev 33.67)")
print(f"incremental CFR {INC_CFR:.4%} (prev 56.74%)  <-- +4.4 pt")
print(f"community share of itemised window deaths {RHO_FLOW:.4%} (prev 64.68%, flat)")
print(f"post-mortem-only confirmations {POSTMORTEM_ONLY:.4%} (prev 36.52%)  "
      f"<-- +2.3 pt, the highest of the series")
print(f"in-facility resolved lethality {INFAC_LETHAL:.4%} (prev 43.03%); recoveries "
      f"{W_RECOV/NDAYS_W:.2f}/day (prev 15.67)")
daily_rho_arr = np.array([r[3] / (r[3] + r[4]) for r in WINDOW])
print(f"daily community share {np.round(daily_rho_arr,3)} (sd "
      f"{float(np.std(daily_rho_arr, ddof=1)):.3f}, prev window 0.091)")

# --- provincial reconciliation at the anchor (spread_summary.json, n.225/n.224/n.223) -
PROV_CUM = {"Ituri": (8830, 4235), "Nord-Kivu": (4399, 2526), "Haut-Uele": (618, 256),
            "Tshopo": (125, 41), "Nord-Ubangi": (10, 1), "Bas-Uele": (13, 4),
            "Sud-Kivu": (3, 1), "Sud-Ubangi": (2, 1)}
PROV_SUM_C = sum(v[0] for v in PROV_CUM.values())
PROV_SUM_D = sum(v[1] for v in PROV_CUM.values())
print(f"provincial cumulative sums {PROV_SUM_C} cases / {PROV_SUM_D} deaths against the "
      f"national {ANCHOR_CASES:.0f} / {ANCHOR_DEATHS:.0f}  "
      f"({PROV_SUM_C-ANCHOR_CASES:+.0f} / {PROV_SUM_D-ANCHOR_DEATHS:+.0f}: both are the "
      f"LEGACY 13 December residual, carried unchanged from the previous anchor; the "
      f"window's own provincial steps reconcile with the national step on both metrics)")

# daily provincial itemisation over the window (deaths: total, community; cases)
ITURI_DAILY_D = [11, 12, 11, 10, 3, 14, 11]
ITURI_COMM = [9, 5, 6, 4, 3, 9, 7]
NK_DAILY_D = [32, 24, 26, 25, 15, 29, 34]
NK_COMM = [19, 21, 18, 19, 8, 19, 18]
HU_DAILY_D = [0, 0, 1, 0, 1, 0, 0]
TSHOPO_DAILY_D = [0, 0, 0, 3, 0, 0, 0]
ITURI_DAILY_C = [25, 23, 15, 19, 16, 20, 14]
NK_DAILY_C = [46, 48, 35, 47, 28, 50, 41]
HU_DAILY_C = [0, 1, 0, 0, 3, 0, 0]
TSHOPO_DAILY_C = [0, 0, 0, 3, 0, 1, 0]
# every province's cumulative step equals the sum of its own itemisation, EXCEPT Ituri's
# deaths, which run 4 ahead (the 24 December residual).
assert sum(ITURI_DAILY_C) == PROV_CUM["Ituri"][0] - 8698
assert sum(NK_DAILY_C) == PROV_CUM["Nord-Kivu"][0] - 4104
assert sum(NK_DAILY_D) == PROV_CUM["Nord-Kivu"][1] - 2341
assert sum(HU_DAILY_C) == PROV_CUM["Haut-Uele"][0] - 614
assert sum(HU_DAILY_D) == PROV_CUM["Haut-Uele"][1] - 254
assert sum(TSHOPO_DAILY_C) == PROV_CUM["Tshopo"][0] - 121
assert sum(TSHOPO_DAILY_D) == PROV_CUM["Tshopo"][1] - 38
assert PROV_CUM["Ituri"][1] - 4159 - sum(ITURI_DAILY_D) == 4
# the national daily deaths equal the sum of the provincial daily deaths
for i, (d, _n, _c, cm, ct) in enumerate(WINDOW):
    assert (ITURI_DAILY_D[i] + NK_DAILY_D[i] + HU_DAILY_D[i] + TSHOPO_DAILY_D[i]
            == cm + ct), d
print("national daily deaths = sum of the provincial daily deaths on all seven days")
print(f"  window death weights: Nord-Kivu {sum(NK_DAILY_D)/W_DEATHS:.2%}, Ituri "
      f"{(PROV_CUM['Ituri'][1]-4159)/W_DEATHS:.2%}, Haut-Uele "
      f"{sum(HU_DAILY_D)/W_DEATHS:.2%}, Tshopo {sum(TSHOPO_DAILY_D)/W_DEATHS:.2%}")

# --- external corroboration (web, cited in the reasoning file) -----------------------
SCREENED = os.path.join(ROOT, "data", "context-summaries", "screened_reports.json")
with open(SCREENED) as fh:
    SCR = json.load(fh)
newest = {}
for e in SCR:
    k = e["source"]
    v = e["file_name"][:10]
    if k not in newest or v > newest[k]:
        newest[k] = v
assert newest["AfroWHO"] == "2026-11-15" and newest["AfricaCDC"] == "2026-11-17"
print(f"newest non-INSP vintages in-repo: AfroWHO {newest['AfroWHO']}, "
      f"AfricaCDC {newest['AfricaCDC']}  -> the WHO leg of rho is SIX weeks stale")
# ECDC event page of 23 Dec 2026 (retrieved 2026-12-29): DRC 13 759 / 6 917 with data to
# 21 Dec; Ituri 8 761 / 4 193; Nord-Kivu 4 233 / 2 423; Haut-Uele 615 / 255; Tshopo
# 121 / 38; "78.6% of identified case contacts were under follow-up".
assert RAW["2026-12-21"][0] == "13759" and RAW["2026-12-21"][1] == "6917"
print("ECDC 23 Dec 2026 matches the in-repo 2026-12-21 row (13 759 / 6 917) to the unit,"
      " and its provincial lines match INSP n.221 to the unit")

# =====================================================================================
# 3.  DELAY-ADJUSTED OBSERVED CFR
# =====================================================================================
hdr("3.  DELAY-ADJUSTED OBSERVED CFR")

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
    """Mixture: mass w0 at 0 days (post-mortem swab: case and death notified together)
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
    i = (dt.date.fromisoformat(d) - d0).days
    if 0 <= i < ndays:
        cum[i] = c
idx = np.arange(ndays)
ok = ~np.isnan(cum)
MISSING_DAYS = [(d0 + dt.timedelta(days=int(i))).isoformat() for i in idx[~ok]]
cum = np.interp(idx, idx[ok], cum[ok])
inc = np.diff(np.concatenate([[0.0], cum]))
assert abs(cum[-1] - ANCHOR_CASES) < 1e-9
assert MISSING_DAYS == ["2026-05-15", "2026-05-16", "2026-06-12", "2026-06-26",
                        "2026-06-28", "2026-07-16", "2026-07-28", "2026-07-29",
                        "2026-11-02"]
print(f"reporting days absent from the file and interpolated ({len(MISSING_DAYS)}): "
      f"{MISSING_DAYS}")
print("no day of the anchor window is missing from the series")


def cfr_adjusted(w0, mean=6.0, sd=4.0):
    T = ndays - 1
    F = np.array([delay_cdf(T - i, w0, mean, sd) for i in range(ndays)])
    den = float(np.dot(inc, F))
    return ANCHOR_DEATHS / den, den


# =====================================================================================
# 4.  DEATH ASCERTAINMENT (bottom-up)
# =====================================================================================
hdr("4.  DEATH ASCERTAINMENT")

# ---- 4.1  rho : non-CTE share of REPORTED confirmed deaths -------------------------
ITEM_NUM_PREV, ITEM_DEN_PREV = 3106, 4861          # previous run, 3 Aug - 18 Dec
ITEM_NUM, ITEM_DEN = ITEM_NUM_PREV + W_COMM, ITEM_DEN_PREV + W_DEATHS_ITEM
POOLED_ITEM = ITEM_NUM / ITEM_DEN
D_AUG2 = float(RAW["2026-08-02"][1])
RHO_CUMCONS = (0.554 * D_AUG2 + POOLED_ITEM * (ANCHOR_DEATHS - D_AUG2)) / ANCHOR_DEATHS
RHO_WHO = 142 / 239                                # WHO ext. sitrep 27, week 46
RHO = round(0.65 * RHO_CUMCONS + 0.22 * RHO_FLOW + 0.13 * RHO_WHO, 6)
RHO_SD, RHO_LO, RHO_HI = 0.060, 0.46, 0.82         # held
print(f"pooled itemised 3 Aug - 25 Dec {ITEM_NUM}/{ITEM_DEN} = {POOLED_ITEM:.6f}")
print(f"cumulative-consistent {RHO_CUMCONS:.6f} | window flow {RHO_FLOW:.6f} | "
      f"WHO wk46 {RHO_WHO:.6f} (SIX weeks stale)")
print(f"rho = 0.65*{RHO_CUMCONS:.6f} + 0.22*{RHO_FLOW:.6f} + 0.13*{RHO_WHO:.6f} = "
      f"{RHO:.6f}  -> {RHO:.3f}   (prev 0.621 -- essentially unchanged)")

# ---- 4.2  a : capture inside a CTE -------------------------------------------------
A_ALPHA, A_BETA = 43.23, 1.34
A_MEAN = A_ALPHA / (A_ALPHA + A_BETA)
print(f"a ~ Beta({A_ALPHA}, {A_BETA}), mean {A_MEAN:.4f}  (unchanged across all runs)")

# ---- 4.3  s : capture probability of a death in the NON-CTE stream -----------------
#   ROLLING TWO-WINDOW POOL, rolled forward one window:
#     window 1 = 13 - 18 Dec   (the previous run's window 2, re-verified below)
#     window 2 = 19 - 25 Dec   (new)
#   branch A = swabs / published burial ALERTS            (biased DOWN)
#   branch B = swabs / bodies actually REACHED            (biased UP)
#   Partial-sub-count rule (pre-declared): a published swab count strictly between zero
#   and 25 % of the same day's burial count is one pillar's contribution, not the day's
#   total, and the day is dropped; a published ZERO is kept.  NO day of window 2 trips
#   it (Tshopo's zeros are published zeros and are kept).
#   Death weights: 50/50 blend of pooled-window and cumulative-stock weights, kept.
#
#   NAMED CHANGE 1 THIS RUN -- BACKLOG-CLEARANCE CAP ON BRANCH B.  Where a province's
#   completed burials exceed the day's RECEIVED alerts, the excess are bodies alerted on
#   an EARLIER day; several of them were already swabbed then (North Kivu swabbed 95
#   bodies on 22 Dec while postponing 98 alerts, then carried out 140 burials on 23 Dec).
#   Counting them again in the later day's branch-B denominator double-counts them with
#   no numerator.  Where INSP does not publish a body count, branch B's denominator is
#   therefore  max(swabs + named failures, min(burials, alerts received)).  Where INSP
#   DOES publish a body count (Ituri, every day of this window) that published count is
#   used unchanged.  The uncapped reading is printed as a sensitivity.
#
#   Backlog-growth correction to branch A (NAMED CHANGE 1 of the 2026-12-22 run) is
#   KEPT and recomputed: alerts received inside a window and never resolved inside it
#   are added to that province's branch-A denominator with no numerator, floored at zero
#   per window.  This week Ituri's carried pool ran 10 -> 9 and Nord-Kivu's 108 -> 77,
#   so BOTH corrections are zero; Tshopo's ran 8 -> 69, so +61 enters its denominator.

#  province -> list of (day, swabs, alertsA|None, bodiesB|None)
BURIAL_W1 = {                                      # 13 - 18 Dec (prev run's window 2)
    "Ituri":     [("13 Dec", 68, 75, 73), ("14 Dec", 38, 43, 38), ("15 Dec", 62, 82, 68),
                  ("16 Dec", 69, 80, 73), ("17 Dec", 68, 82, 76), ("18 Dec", 63, 75, 71)],
    "Nord-Kivu": [("13 Dec", 76, 85, 78), ("16 Dec", 78, 87, 91), ("17 Dec", 75, 83, 77),
                  ("18 Dec", 78, 90, 78)],
    "Haut-Uele": [("13 Dec", 5, 5, 5), ("14 Dec", 3, 6, 6), ("15 Dec", 5, 4, 5),
                  ("16 Dec", 5, None, 5), ("17 Dec", 5, 5, 5), ("18 Dec", 1, 1, 1)],
    "Tshopo":    [("13 Dec", 2, 14, None), ("14 Dec", 0, 11, None),
                  ("18 Dec", 1, 12, None)],
}
BURIAL_W2 = {                                      # 19 - 25 Dec, npi_summary.json
    # Ituri: INSP publishes alerts (incl. carried), burials, bodies and swabs each day.
    "Ituri":     [("19 Dec", 62, 73, 68), ("20 Dec", 61, 76, 66), ("21 Dec", 42, 53, 50),
                  ("22 Dec", 58, 81, 73), ("23 Dec", 43, 62, 52), ("24 Dec", 49, 66, 58),
                  ("25 Dec", 42, 51, 47)],
    # Nord-Kivu: alerts RECEIVED; bodies by the capped rule above.  24 Dec publishes no
    # burial figures at all and is unusable.
    "Nord-Kivu": [("19 Dec", 65, 74, 74), ("20 Dec", 63, 76, 74), ("21 Dec", 88, 109, 94),
                  ("22 Dec", 95, 100, 100), ("23 Dec", 88, 96, 96), ("25 Dec", 73, 78, 77)],
    "Haut-Uele": [("19 Dec", 1, 1, 1), ("20 Dec", 2, 3, 3), ("21 Dec", 3, 3, 4),
                  ("22 Dec", 4, 8, 7), ("23 Dec", 1, 1, 2), ("24 Dec", 4, 5, 5),
                  ("25 Dec", 4, 5, 5)],
    # Tshopo: published zeros are kept.  21 and 25 Dec publish no figures.
    "Tshopo":    [("19 Dec", 0, 54, None), ("20 Dec", 0, 3, None), ("22 Dec", 4, 17, None),
                  ("23 Dec", 0, 16, None), ("24 Dec", 2, 16, None)],
}
POOL = {p: BURIAL_W1.get(p, []) + BURIAL_W2.get(p, [])
        for p in set(BURIAL_W1) | set(BURIAL_W2)}
USABLE_W2 = sum(len(v) for v in BURIAL_W2.values())
print(f"usable province-days in window 2: {USABLE_W2} of 28 "
      f"(Nord-Kivu 24 Dec and Tshopo 21 and 25 Dec publish no burial figures)")

BACKLOG_EDGES = {          # province -> [(w1_start, w1_end), (w2_start, w2_end)]
    "Ituri": [(8, 10), (10, 9)],          # carried-over pools at the window edges
    "Nord-Kivu": [(78, 108), (108, 77)],
    "Tshopo": [(None, None), (8, 69)],    # 62 to process of 54 received on 19 Dec
}
BACKLOG_ADD = {p: sum(max(0, e - s) for s, e in v if s is not None)
               for p, v in BACKLOG_EDGES.items()}
BACKLOG_ADD.setdefault("Haut-Uele", 0)
print("branch-A backlog-growth additions: " +
      "  ".join(f"{k} +{v}" for k, v in sorted(BACKLOG_ADD.items())))

PDW_RAW = {"Ituri": 70 + (PROV_CUM["Ituri"][1] - 4159),
           "Nord-Kivu": 129 + sum(NK_DAILY_D),
           "Haut-Uele": 2 + sum(HU_DAILY_D),
           "Tshopo": 0 + sum(TSHOPO_DAILY_D)}
PDW_TOT = sum(PDW_RAW.values())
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
for p, (sA, aA, ra, sB, bB, rb) in sorted(PER.items()):
    print(f"  {p:<10} A {sA:>4}/{aA:<5} = "
          + (f"{ra:.5f}" if ra is not None else "  n/a  ")
          + f"   B {sB:>4}/{bB:<5} = " + (f"{rb:.5f}" if rb is not None else "  n/a  "))
S_RAW = (dwA + dwB + pA + pB) / 4.0
print(f"death-weighted A {dwA:.5f} | death-weighted B {dwB:.5f} | "
      f"pooled A {pA:.5f} | pooled B {pB:.5f}")
print(f"s_raw = mean of the four = {S_RAW:.5f}   (prev run 0.84209)")

# --- 4.4  capture-recapture bound -- now measurable on THREE in-regime days ----------
# Ituri publishes two partially overlapping death-capture streams.  Technique: Polonsky
# JA, Bohning D, Keita M, et al., EID 2021;27(12):3063-72.  The community-engagement
# pillar published a DEATH sub-count of its community alerts on 20, 22, 23 and 25 Dec.
# Chapman at maximal nesting -> N_hat = min(B, demographic ceiling).
ITURI_POP_2026 = 5.006e6          # 4 392 200 in 2020 compounded at ~2.2 %/yr
DRC_CDR = 8.5 / 1000.0            # DRC crude death rate per year
CEILING_DAY = ITURI_POP_2026 * DRC_CDR / 365.0
CR_ALL = [("20 Dec", 61, 76, 285), ("22 Dec", 58, 81, 185), ("23 Dec", 43, 62, 370),
          ("25 Dec", 42, 51, 49)]      # swabs, branch-A alerts, community-notified deaths
CR_DAYS = [r for r in CR_ALL if r[3] > CEILING_DAY]     # in-regime days only
CR_OUT = [r for r in CR_ALL if r[3] <= CEILING_DAY]
for nm, sw, aa, bb in CR_ALL:
    nh = min(bb, CEILING_DAY)
    tag = "IN REGIME" if bb > CEILING_DAY else "out of regime (B below the ceiling AND "\
                                               "below the alert count) -- DECLINED"
    print(f"  {nm}: A {aa} alerts, swabs {sw}, B {bb} community-notified deaths; "
          f"ceiling {CEILING_DAY:.1f} -> N_hat {nh:.1f}; observed {sw/aa:.5f}, capped "
          f"{sw/nh:.5f}, gap {sw/aa - sw/nh:.5f}   [{tag}]")
CR_SW = sum(r[1] for r in CR_DAYS)
CR_A = sum(r[2] for r in CR_DAYS)
CR_N = len(CR_DAYS) * CEILING_DAY
GAP_MEASURED = CR_SW / CR_A - CR_SW / CR_N
GAP_PREV = 106 / 118 - 106 / (2 * CEILING_DAY)        # the 13/14 Dec pooled gap
PHI = 0.3419                       # calibrated in the 2026-10-13/20 runs, unchanged
MARGIN = PHI * GAP_MEASURED * BLEND["Ituri"]
S_MEAN = round(S_RAW - MARGIN, 6)
print(f"POOLED three-day bound: observed {CR_SW}/{CR_A} = {CR_SW/CR_A:.5f}, capped "
      f"{CR_SW}/{CR_N:.1f} = {CR_SW/CR_N:.5f}, gap {GAP_MEASURED:.5f} "
      f"(last run's measured gap was {GAP_PREV:.5f})")
print(f"capture-recapture margin = phi {PHI} * gap {GAP_MEASURED:.5f} * Ituri blended "
      f"weight {BLEND['Ituri']:.5f} = {MARGIN:.5f}")
print(f"s = {S_RAW:.5f} - {MARGIN:.5f} = {S_MEAN:.5f}   (prev 0.76885)")

# --- lower tail: the pre-declared pessimistic rule ------------------------------------
#   (a) every dropped partial sub-count day is a genuine total  -- none this window;
#   (b) branch A's denominator is FULLY backlog-inclusive wherever the carried-over pool
#       is published separately (Ituri's end-of-day postponed pools added day by day,
#       Nord-Kivu's received + carried, Tshopo's 54+8 and 16+72);
#   (c) branch B reverts to the UNCAPPED rule max(burials, swabs + named failures);
#   (d) the capture-recapture gap is taken at its largest single-day reading (23 Dec).
PESS = {
    "Ituri": [("13 Dec", 68, 83, 73), ("14 Dec", 38, 50, 38), ("15 Dec", 62, 84, 68),
              ("16 Dec", 69, 87, 73), ("17 Dec", 68, 95, 76), ("18 Dec", 63, 88, 71),
              ("19 Dec", 62, 82, 68), ("20 Dec", 61, 88, 66), ("21 Dec", 42, 65, 50),
              ("22 Dec", 58, 88, 73), ("23 Dec", 43, 69, 52), ("24 Dec", 49, 79, 58),
              ("25 Dec", 42, 60, 47)],
    "Nord-Kivu": [("13 Dec", 76, 168, 78), ("15 Dec", 0, 145, 45), ("16 Dec", 78, 188, 91),
                  ("17 Dec", 75, 179, 77), ("18 Dec", 78, 90, 78),
                  ("19 Dec", 65, 182, 77), ("20 Dec", 63, 76, 74), ("21 Dec", 88, 205, 94),
                  ("22 Dec", 95, 100, 100), ("23 Dec", 88, 189, 140),
                  ("25 Dec", 73, 140, 77)],
    "Haut-Uele": POOL["Haut-Uele"],
    "Tshopo": [("13 Dec", 2, 14, None), ("14 Dec", 0, 11, None), ("18 Dec", 1, 20, None),
               ("19 Dec", 0, 62, None), ("20 Dec", 0, 7, None), ("22 Dec", 4, 17, None),
               ("23 Dec", 0, 16, None), ("24 Dec", 2, 88, None)],
}
peA, peB, ppA, ppB, _ = brackets(PESS, BLEND)
GAP_PESS = 43 / 62 - 43 / CEILING_DAY
MARGIN_PESS = PHI * GAP_PESS * BLEND["Ituri"]
S_P05_COMPUTED = round((peA + peB + ppA + ppB) / 4.0 - MARGIN_PESS, 5)
WIDTH_COMPUTED = S_MEAN - S_P05_COMPUTED
PREV_WIDTH = 0.162
# declared floor: absent an independent burial-completion instrument the absolute lower
# width may narrow by at most 25 % per week.
S_WIDTH = max(WIDTH_COMPUTED, 0.75 * PREV_WIDTH)
S_P05_TARGET = round(S_MEAN - S_WIDTH, 5)
print(f"pessimistic reading: dwA {peA:.5f} dwB {peB:.5f} pA {ppA:.5f} pB {ppB:.5f}, "
      f"margin at the 23 Dec gap {MARGIN_PESS:.5f} -> s_p05 {S_P05_COMPUTED:.5f}")
print(f"  computed absolute lower width {WIDTH_COMPUTED:.3f} (prev published "
      f"{PREV_WIDTH}; the 25 %-narrowing floor would allow {0.75*PREV_WIDTH:.3f}) "
      f"-> published width {S_WIDTH:.3f}, p05 {S_P05_TARGET:.5f}")

# plausibility of the kept days
ITURI_PM_POS = sum(ITURI_COMM) / sum(r[1] for r in BURIAL_W2["Ituri"])
NK_KEPT_PM = 19 + 21 + 18 + 19 + 8 + 18
NK_KEPT_SW = sum(r[1] for r in BURIAL_W2["Nord-Kivu"])
print(f"  kept days, implied post-mortem positivity: Ituri {ITURI_PM_POS:.1%}, "
      f"Nord-Kivu {NK_KEPT_PM/NK_KEPT_SW:.1%}  -- both plausible (ceiling ~35 %)")

# ---- 4.5  g : national aggregation completeness (the 29 Oct Ituri harmonisation) ---
ITURI_GAP_RATE = 314 / 3750
ITURI_DEATH_SHARE = PROV_CUM["Ituri"][1] / ANCHOR_DEATHS
# P_HARM_REAL: whether the +314 Ituri deaths of 29 October are REAL.  Silence is
# evidence about whether they will ever be PUBLISHED, not about whether they exist, so
# P_HARM_REAL is HELD at 0.70 while r_g (below) takes the decay.
P_HARM_REAL = 0.70
print(f"Ituri gap rate {ITURI_GAP_RATE:.5f} | Ituri share of national deaths "
      f"{ITURI_DEATH_SHARE:.5f} (prev 0.61162) | P_HARM_REAL {P_HARM_REAL} (HELD)")
print("  56 reporting days (31 Oct - 25 Dec) with no re-absorption; the Ituri/Tshopo "
      "harmonisation highlight is NOT carried on any day after 19 December")

# ---- 4.6  kappa : residual permanent loss (pre-detection + never-confirmed) --------
#   (i) the pre-detection period and (ii) deaths epidemiologically linked but never
#   laboratory-confirmed.  A FIXED deficit, diluted by the growth of the cumulative.
KAPPA_DEFICIT_BASE = 134.64
# NAMED CHANGE 2 THIS RUN -- THE KISANGA ISLAND CLUSTER.  INSP's sitrep n.227 (reporting
# day 27 Dec, published 28 Dec) records that "the confirmation of Ebola on Kisanga island
# in Kisangani, after more than 30 community deaths, was announced on 26 December by the
# provincial Minister of Health, without any number of cases being communicated", while
# Tshopo's provincial table records NO new confirmed case; n.227 also gives 46 of the
# province's 64 community deaths as having had a safe and dignified burial (71.9%).
# These are deaths that occurred BEFORE the anchor and are not in the confirmed count.
# They enter kappa (never laboratory-confirmed), not s: Tshopo's death weight in s is
# 0.6 % of the national stock, which is exactly the weighting that cannot see a province
# whose ascertainment has collapsed.
KISANGA_DEATHS = 36.0          # ">more than 30"; 64 is the province-wide community-death
                               # stock on 27 Dec, used as the upper anchor
KISANGA_NEVER_CONF = 0.60      # share never laboratory-confirmed: the bodies were buried
                               # before the cluster was recognised, Tshopo took 6 swabs on
                               # 106 alerts over the window, 5 of 14 post-mortem swabs on
                               # 22 Dec, and a forced burial without SDB is documented
KAPPA_EXTRA = KISANGA_DEATHS * KISANGA_NEVER_CONF
KAPPA_DEFICIT = KAPPA_DEFICIT_BASE + KAPPA_EXTRA
KAPPA_MEAN = 1.0 - KAPPA_DEFICIT / ANCHOR_DEATHS
KAPPA_SD, KAPPA_LO, KAPPA_HI = 0.028, 0.86, 1.0
print(f"kappa deficit = {KAPPA_DEFICIT_BASE} (base) + {KISANGA_DEATHS}x"
      f"{KISANGA_NEVER_CONF} = {KAPPA_DEFICIT:.2f} deaths")
print(f"kappa = 1 - {KAPPA_DEFICIT:.2f}/{ANCHOR_DEATHS:.0f} = {KAPPA_MEAN:.5f}  "
      f"(prev 0.98020; without the Kisanga term it would be "
      f"{1-KAPPA_DEFICIT_BASE/ANCHOR_DEATHS:.5f})")

# =====================================================================================
# 5.  CASE ASCERTAINMENT, STRAND 1 -- CFR deconvolution
# =====================================================================================
hdr("5.  CASE ASCERTAINMENT, STRAND 1 (CFR deconvolution)")

CFR_BENCH_MEAN, CFR_BENCH_SD = 0.328, 0.0367   # Izudi & Bajunirwe 2024, BDBV pooled
# lambda, severity uplift of THIS outbreak over the pooled benchmark.
#   This week the apparent CFR rose (incremental CFR 56.74 -> 61.15 %) AT THE SAME TIME
#   as case-finding worsened (post-mortem-only confirmations 36.52 -> 38.85 %, the
#   highest of the series) and in-facility resolved lethality FELL (43.03 -> 41.70 %).
#   That is the signature of an ascertainment-driven apparent CFR, not of rising
#   severity, and the stable detection-conditioned measure -- the cumulative
#   resolved-outcome CFR -- is 64.17 % against 64.06 %, unmoved for an 11th week.
#   lambda is therefore HELD at the centre of its band.
LAMBDA_MEAN, LAMBDA_SD, LAMBDA_LO, LAMBDA_HI = 1.11, 0.12, 0.85, 1.60
print(f"CFR_true = {CFR_BENCH_MEAN} x lambda {LAMBDA_MEAN} = "
      f"{CFR_BENCH_MEAN*LAMBDA_MEAN:.5f}   (lambda HELD for a third week)")

# =====================================================================================
# 6.  CASE ASCERTAINMENT, STRAND 2 -- surveillance funnel + external anchors
# =====================================================================================
hdr("6.  CASE ASCERTAINMENT, STRAND 2 (surveillance funnel)")

ALERTS = [5172, 4553, 5649, 5665, 5949, 5362, 4150]
VALID = [447, 291, 493, 462, 517, 585, 291]
INVEST = [356, 249, 358, 393, 394, 403, 231]
TRANSF = [252, 135, 221, 259, 232, 238, 124]
CF_SEEN = [20494, 21343, 24137, 21385, 24486, 20980, 6502]
CF_TOT = [25986, 27561, 30712, 26443, 31038, 26150, 7698]
# samples ANALYSED, reconstructed by summing the provincial laboratory lines; 20 and
# 21 December publish no provincial analysed counts and are omitted (5 usable days).
SAMPLES = [549, None, None, 514, 525, 517, 497]
SAMP_DAYS = [i for i, v in enumerate(SAMPLES) if v is not None]
A_RATE = sum(ALERTS) / NDAYS_W
V_RATE = sum(VALID) / sum(ALERTS)
I_RATE = sum(INVEST) / sum(VALID)
T_RATE = sum(TRANSF) / sum(VALID)
CF_RATE = sum(CF_SEEN) / sum(CF_TOT)
CF_RATE_EX25 = sum(CF_SEEN[:-1]) / sum(CF_TOT[:-1])     # 25 Dec excludes North Kivu
SAMP_RATE = sum(SAMPLES[i] for i in SAMP_DAYS) / len(SAMP_DAYS)
POSITIVITY = (sum(WINDOW[i][2] for i in SAMP_DAYS)
              / sum(SAMPLES[i] for i in SAMP_DAYS))
print(f"samples/day {SAMP_RATE:.1f} on {len(SAMP_DAYS)} usable days (prev 565.3, "
      f"{SAMP_RATE/565.3-1:+.1%})  positivity {POSITIVITY:.2%} (prev 10.50%, "
      f"{POSITIVITY-0.1050:+.2%} pt)  -- BOTH legs move adversely")
print(f"alerts/day {A_RATE:.1f} (prev 5040.0, {A_RATE/5040.0-1:+.1%})  "
      f"verification 100 % on all seven days")
print(f"validated {V_RATE:.2%} (prev 9.78%)   investigated/validated {I_RATE:.2%} "
      f"(prev 82.99%)   transferred/validated {T_RATE:.2%} (prev 52.93%)")
print(f"contact follow-up {CF_RATE:.2%} (prev 75.62%, threshold 95%); excluding 25 Dec, "
      f"whose national figure omits North Kivu entirely, {CF_RATE_EX25:.2%}")

S2_PREV = 0.475
# Movement rates are the previous run's own implied rates, applied symmetrically:
#   contact follow-up ~0.0019/pt, investigation ~0.0007/pt, transfer ~0.0007/pt,
#   validation ~0.0008/pt, alert volume ~0.0002 per % change.
S2_TESTING = -0.010    # throughput -8.0 % on the five reconstructable days and
                       # positivity +1.5 pt: both legs move together ADVERSELY, the
                       # mirror image of last week.  Tempered from the +-0.015 band:
                       # 20 and 21 Dec publish no provincial analysed counts at all, the
                       # window spans Christmas, Haut-Uele reported from only 3 of its 13
                       # laboratories (23.1 %) on EVERY day, Bas-Uele declared 13 of 26
                       # samples non-conforming on 21 Dec, Tshopo sampled 10 of 35
                       # suspects (29 %) on 22 Dec, and North Kivu carried 26 then 38
                       # samples unanalysed on 23 and 24 Dec.
S2_CASCADE = -0.002    # contact follow-up RECOVERED 75.62 -> 79.35 % (+3.73 pt, credited
                       # at the tempered +3.49 pt of the perimeter-consistent reading
                       # because 25 Dec's national figure excludes North Kivu) and alert
                       # volume rose 3.5 % with verification complete on all seven days
                       # -- against the validated share 9.78 -> 8.46 % (-1.33 pt), the
                       # investigation ratio 82.99 -> 77.25 % (-5.74 pt) and transfers
                       # 52.93 -> 47.34 % (-5.59 pt), both gaps widening for a second
                       # week.  Net just negative.
S2_COMMUNITY = -0.004  # post-mortem-only confirmations 36.52 -> 38.85 % (+2.33 pt), the
                       # highest reading of the outbreak: nearly two in five of the
                       # window's confirmations were of someone never found alive.  The
                       # community share of confirmed deaths is flat (64.68 -> 64.50 %).
                       # Tshopo's transmission resumed through three confirmed COMMUNITY
                       # deaths at Kabondo (22 Dec), i.e. detected only at death.  Partly
                       # offset by 26 consecutive days with no newly affected health zone
                       # and Nord-Ubangi passing 42 days (a third cleared province).
S2_PERIPHERY = -0.006  # Kisanga island (Kisangani): Ebola confirmed after MORE THAN 30
                       # community deaths, announced 26 Dec, with no case count given and
                       # no new confirmed case in Tshopo's table; Tshopo's burial pillar
                       # fully collapsed (0 swabs on 54 alerts 19 Dec, 0 on 3 the 20th,
                       # 0 on 16 the 23rd, 2 on 16 with 18 failures the 24th) with a
                       # forced burial without SDB documented; 87 % of Tshopo's validated
                       # alerts not isolated (24 Dec); INSP itself names "the low
                       # performance of post-mortem swabs on bodies" and "the low
                       # reporting of community alerts and of deaths linked to community
                       # resistance"; Haut-Uele's burial capture fell to 19 of 26 alerts
                       # with community resistance at Watsa and Durba, 96 Rungu contacts
                       # still displaced by armed exactions and never-seen Watsa contacts
                       # rising 34 -> 98; Ituri's community-engagement reporting fell to
                       # 6 of 28 health zones (21.4 %); four bodies left unsecured at
                       # Musienene; strikes continuing in Tshopo and at North Kivu's
                       # points of control -- offset by North Kivu's burial backlog
                       # SHRINKING 108 -> 77, Beni's contact follow-up recovering from
                       # 32-43 % to 55-63 %, and Tshopo's points of control at 26 of 26.
                       # Tempered to -0.006 because the Kisanga cluster is also carried
                       # on the death side through kappa and reaches p through the
                       # identity (a declared partial overlap).
STRAND2 = round(S2_PREV + S2_TESTING + S2_CASCADE + S2_COMMUNITY + S2_PERIPHERY, 3)
STRAND2_WIDTH = 0.285                       # absolute lower width, held
STRAND2_P05 = round(STRAND2 - STRAND2_WIDTH, 3)
print(f"strand 2 = {S2_PREV} {S2_TESTING:+.3f} (testing) {S2_CASCADE:+.3f} (cascade) "
      f"{S2_COMMUNITY:+.3f} (community) {S2_PERIPHERY:+.3f} (periphery) = {STRAND2}")
print(f"  5th percentile {STRAND2_P05} (absolute width {STRAND2_WIDTH}, held)")
W_STRAND1, W_STRAND2 = 0.65, 0.35

# =====================================================================================
# 7.  BACKFILL CREDIT -- from the CURRENT gap to the PERMANENT undercount
# =====================================================================================
hdr("7.  BACKFILL CREDIT")

# beta_cases: the declared rule is -0.005 per FURTHER EXACTLY-reconciling window, floor
# 0.025, suspended while the Ituri/Tshopo reconciliation is open.  The CASE side does
# reconcile exactly this week (435 = 435 = 132+295+4+4), but the suspension stands: the
# reconciliation has not been declared closed (it has gone quiet), the DEATH side
# carries a new +4 residual in Ituri on 24 December, the provincial case sums are still
# one short of the national cumulative from 13 December, ECDC of 23 December again
# describes the DRC data as "under continuous review and harmonisation", and the Kisanga
# island cluster is direct evidence of stock outside the national database.  HELD.
BETA_CASES_MEAN = 0.040
BETA_CASES_P05 = 0.003
# r_g: the Ituri/Tshopo harmonisation highlight, named on 13 of the previous 14 reporting
# days, is NOT carried on any day from 20 to 27 December, and the 493 unattributed Ituri
# deaths were last reported on 19 December.  The state reverts from "stalled but live"
# to SILENT, so the originally declared FULL decay applies:
#     r_g <- max(0.85 * r_g_prev, 0.30)
R_G_MEAN = round(max(0.85 * 0.36, 0.30), 3)
R_G_P05 = round(0.20 * R_G_MEAN / 0.55, 2)
print(f"beta_cases mean {BETA_CASES_MEAN} HELD (the case window reconciles exactly but "
      f"the suspension stands)")
print(f"r_g mean {R_G_MEAN} (prev 0.36), p05 {R_G_P05}  -- FULL 15 %/week decay: the "
      f"exercise has gone silent again after 56 reporting days without absorption")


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
      f"= {RHO:.4f}   (prev 0.50675)")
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
              ("s", s), ("g", g), ("rho", rho), ("kappa", kappa), ("strand2", strand2),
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
          bc_v=None, cfr_adj_v=None, kappa_v=None):
    s_ = S_MEAN if s_v is None else s_v
    rho_ = RHO if rho_v is None else rho_v
    lam_ = LAMBDA_MEAN if lam_v is None else lam_v
    rg_ = R_G_MEAN if rg_v is None else rg_v
    s2_ = STRAND2 if strand2_v is None else strand2_v
    bc_ = BETA_CASES_MEAN if bc_v is None else bc_v
    ca_ = CFR_ADJ_POINT if cfr_adj_v is None else cfr_adj_v
    ka_ = KAPPA_MEAN if kappa_v is None else kappa_v
    if g_v is None:
        g_ = 1.0 - ITURI_GAP_RATE * (ITURI_DEATH_SHARE + 0.5 * (1 - ITURI_DEATH_SHARE))
    else:
        g_ = g_v
    R_ = rho_ * A_MEAN / ((1 - rho_) * s_)
    qg = g_ * ka_ * (A_MEAN + s_ * R_) / (1 + R_)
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
# uncapped branch B (the pre-NAMED-CHANGE-1 rule): North Kivu's 23 Dec backlog-clearance
# day counts all 140 burials as bodies reached.
UNCAP = {p: list(v) for p, v in POOL.items()}
UNCAP["Nord-Kivu"] = [r if r[0] != "23 Dec" else ("23 Dec", 88, 96, 140)
                      for r in UNCAP["Nord-Kivu"]]
UNCAP["Nord-Kivu"] = [r if r[0] != "19 Dec" else ("19 Dec", 65, 74, 77)
                      for r in UNCAP["Nord-Kivu"]]
uA, uB, upA, upB, _ = brackets(UNCAP, BLEND, BACKLOG_ADD)
S_UNCAPPED = (uA + uB + upA + upB) / 4.0 - MARGIN
# s with Tshopo dropped entirely: its collapsed burial pillar is 0.6 % of the death
# stock but 10 % of the POOLED denominators, so the pooled brackets are sensitive to it.
NO_TSH = {k: v for k, v in POOL.items() if k != "Tshopo"}
NO_TSH_W = {k: BLEND[k] / (1 - BLEND["Tshopo"]) for k in NO_TSH}
tA, tB, tpA, tpB, _ = brackets(NO_TSH, NO_TSH_W,
                               {k: v for k, v in BACKLOG_ADD.items() if k != "Tshopo"})
S_NO_TSHOPO = (tA + tB + tpA + tpB) / 4.0 - PHI * GAP_MEASURED * NO_TSH_W["Ituri"]
S_GAP_PREV = S_RAW - PHI * GAP_PREV * BLEND["Ituri"]
S_NO_CR = S_RAW
SENS = [
    ("PUBLISHED central point", dict()),
    (f"s with NO capture-recapture margin [{S_NO_CR:.3f}]", dict(s_v=S_NO_CR)),
    (f"s at last run's measured gap 0.444 [{S_GAP_PREV:.3f}]", dict(s_v=S_GAP_PREV)),
    (f"s with branch B UNCAPPED [{S_UNCAPPED:.3f}]", dict(s_v=S_UNCAPPED)),
    (f"s with NO backlog correction [{S_NO_BACKLOG:.3f}]", dict(s_v=S_NO_BACKLOG)),
    (f"s on POOLED-WINDOW weights only [{S_WINDOW_ONLY:.3f}]", dict(s_v=S_WINDOW_ONLY)),
    (f"s on CUMULATIVE weights only [{S_CUM_ONLY:.3f}]", dict(s_v=S_CUM_ONLY)),
    (f"s EXCLUDING Tshopo altogether [{S_NO_TSHOPO:.3f}]", dict(s_v=S_NO_TSHOPO)),
    ("s = branch A alone (blended death-wtd)", dict(s_v=dwA)),
    ("s = branch B alone (blended death-wtd)", dict(s_v=dwB)),
    ("s = pessimistic computed reading", dict(s_v=S_P05_COMPUTED)),
    ("s held at last run's 0.769", dict(s_v=0.769)),
    ("kappa WITHOUT the Kisanga island term",
     dict(kappa_v=1 - KAPPA_DEFICIT_BASE / ANCHOR_DEATHS)),
    ("kappa with Kisanga at 64 deaths x 0.75",
     dict(kappa_v=1 - (KAPPA_DEFICIT_BASE + 48) / ANCHOR_DEATHS)),
    ("g = 1 (harmonisation spurious)", dict(g_v=1.0)),
    ("g = Ituri rate applied nationally", dict(g_v=1 - ITURI_GAP_RATE)),
    ("r_g = 0 (no credit for harmonised)", dict(rg_v=0.0)),
    ("r_g = 0.333 (half-rate decay instead)", dict(rg_v=0.333)),
    ("r_g = 0.36 (last run, no decay)", dict(rg_v=0.36)),
    ("r_g = 1 (full recovery)", dict(rg_v=1.0)),
    ("rho held at last run's 0.621", dict(rho_v=0.621)),
    ("lambda = 1.00", dict(lam_v=1.00)),
    ("lambda = 1.10", dict(lam_v=1.10)),
    ("lambda = 1.25", dict(lam_v=1.25)),
    ("strand 2 = 0.475 (held at last run)", dict(strand2_v=0.475)),
    ("strand 2 = 0.43", dict(strand2_v=0.43)),
    ("strand 2 = 0.50", dict(strand2_v=0.50)),
    ("beta_cases = 0 (no case backfill)", dict(bc_v=0.0)),
    ("beta_cases = 0.035 (rule applied)", dict(bc_v=0.035)),
]
for label, kw in SENS:
    fc, fd = point(**kw)
    print(f"  {label:<50} case factor {fc:.2f}   death factor {fd:.2f}")

w1A, w1B, w1pA, w1pB, _ = brackets({k: BURIAL_W1.get(k, []) for k in POOL}, BLEND)
w2A, w2B, w2pA, w2pB, _ = brackets({k: BURIAL_W2.get(k, []) for k in POOL}, BLEND,
                                   BACKLOG_ADD)
print(f"  rolling-pool transparency: window 1 (13-18 Dec) s_raw "
      f"{(w1A+w1B+w1pA+w1pB)/4:.4f} | window 2 (19-25 Dec) s_raw "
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
assert prev_hdr == HEADER, "header differs from the 2026-12-22 file"
print("header byte-identical to forecasts/underreporting/2026-12-22_full.csv")

max_r, max_f = 0.0, 0.0
for m in ("cases", "deaths"):
    rr = by[(m, "reporting_rate")]
    ur = by[(m, "underreporting_rate")]
    uf = by[(m, "underreporting_factor")]
    assert all(0.0 < v <= 1.0 for v in rr), f"{m}: reporting_rate outside (0,1]"
    assert all(0.0 <= v < 1.0 for v in ur), f"{m}: underreporting_rate outside [0,1)"
    assert all(v >= 1.0 for v in uf), f"{m}: underreporting_factor below 1"
    for v in (rr, ur, uf):
        assert all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)), f"{m}: order"
    n = len(rr)
    for i in range(n):
        max_r = max(max_r, abs(ur[i] - (1.0 - rr[n - 1 - i])))
        max_f = max(max_f, abs(uf[i] - 1.0 / rr[n - 1 - i]))
    print(f"  {m}: reporting_rate median {rr[9]:.3f}  90% [{rr[0]:.3f}, {rr[18]:.3f}]  "
          f"| factor median {uf[9]:.2f}  90% [{uf[0]:.2f}, {uf[18]:.2f}]")
print(f"transform coherence: max |ur - (1-rr_mirror)| = {max_r:.2e}; "
      f"max |uf - 1/rr_mirror| = {max_f:.2e} (2-dp rounding)")
assert max_r < 5e-4 and max_f < 6e-3
print("ordering, ranges, transform coherence, row count, header, precision: ALL PASS")
