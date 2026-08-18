#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model -- forecast date 2026-08-18.

Source (affected) country: DRC only.
  Uganda's Ministry of Health declared its outbreak over on 2026-07-28
  (Africa CDC ESB No. 71 for reporting date 2026-07-27; repeated in ESB
  No. 74-85; WHO external situation report 12, data as of 2026-08-02, records
  42 days elapsed since the last confirmed case of 2026-06-21).
  data/spread-summaries/spread_summary.json carries Uganda with status
  "ended", last_confirmed_case_date 2026-06-21.  Uganda is therefore a
  *forecast target* (re-introduction), not a source.  Same framing as the
  2026-08-04 and 2026-08-11 runs, so the three are directly comparable.

Structure (unchanged from the 2026-08-11 run so that the runs are comparable;
a sixth source province, Bas Uele, is added because INSP N deg 090 declared it
affected on the reporting day of 2026-08-12):

    province-resolved Poisson importation hazard
        Lambda_i(w) = sum_p c_ip * cases_p(w)
                      + c_i,SK * C(w)          (South Kivu residual cluster)
                      + c_i,BU * m_BU * cases_BU(w)   (Bas Uele, undetected-
                                                       chain multiplier)
        P(imported by +k)  = 1 - exp(-sum_{w<=k} Lambda_i(w))
    branching-process establishment term
        P(local by +k)     = P(imported by +k) * q_i * g_k

Every epidemiological input is traced to an in-repo file; every method
parameter brought from outside the repo carries its citation in the comment
above it.  Run:  python3 forecasts/spread/2026-08-18_spillover_model.py
"""

import csv
import datetime as dt
import math
import os

# --------------------------------------------------------------------------
# 0.  Frame
# --------------------------------------------------------------------------

FORECAST_DATE = "2026-08-18"          # run context (Tuesday)
ANCHOR_DATE = "2026-08-15"
SOURCE_COUNTRIES = "DRC"

# Anchor.  data/processed/DRC_numerical_data_daily.csv carries 4 945 cumulative
# confirmed cases / 2 325 confirmed deaths on the row labelled 2026-08-15, and
# INSP situation report N deg 093 gives exactly those figures for the
# *reporting day of 15 August 2026* (recorded verbatim in
# data/spread-summaries/spread_summary.json, DRC country record).  The series
# metadata (data/processed/DRC_numerical_data_daily_metadata.json) names the
# fallback source as https://insp.cd/sitrep-n093-mvebdb-15-08-2026/ with
# date 2026-08-15.  Row label and epidemiological as-of date coincide this
# week (unlike the 2026-08-11 run), so the anchor is 2026-08-15.
ANCHOR_CONFIRMED = 4945
ANCHOR_DEATHS = 2325

# Weekly reporting week-endings are Sundays: every AfroWHO report date in
# data/context-summaries/context_summary.json (2026-05-18 ... 2026-08-02) is a
# Sunday.  2026-08-18 is a Tuesday, so the next four week-endings are:
HORIZON_DATES = ["2026-08-23", "2026-08-30", "2026-09-06", "2026-09-13"]

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_CSV = os.path.join(REPO, "forecasts", "spread", f"{FORECAST_DATE}_full.csv")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

PROVINCES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele"]

# --------------------------------------------------------------------------
# 1.  Source pressure -- weekly new confirmed cases in DRC
#     Read from the in-repo cumulative series; non-monotone rows dropped.
# --------------------------------------------------------------------------


def sunday_weekly_new(path):
    """Sunday-ending weekly new confirmed cases from the cumulative series."""
    cum = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            v = row["national_cumulative_confirmed_cases"]
            if not v:
                continue
            cum[dt.date.fromisoformat(row["date"])] = int(v)
    # drop non-monotone rows (the 2026-08-06 row holds daily-new values
    # misparsed into the cumulative columns: 5 / 53 / 3)
    clean, last, dropped = {}, 0, []
    for d in sorted(cum):
        if cum[d] >= last:
            clean[d] = cum[d]
            last = cum[d]
        else:
            dropped.append((d.isoformat(), cum[d]))
    weeks, prev = [], 0
    w = dt.date(2026, 5, 17)
    end = dt.date(2026, 8, 16)
    while w <= end:
        at = [d for d in sorted(clean) if d <= w]
        if at:
            v = clean[at[-1]]
            weeks.append((w, v - prev, at[-1]))
            prev = v
        w += dt.timedelta(days=7)
    return weeks, dropped


WEEKS, DROPPED = sunday_weekly_new(DRC_CSV)

# The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the
# Ituri and North Kivu provincial databases (+369 confirmations in one day,
# footnoted by INSP as not reflecting 24-hour notifications only).  That day is
# replaced by the median of the week's other six days for the trend fit.
HARMONISATION_WEEK = dt.date(2026, 7, 26)
HARMONISATION_ADJUSTED = 535.5        # 839 - 369 + 65.5 (median of other 6 days)

# The week ending 2026-08-16 is incomplete at the anchor: the cumulative series
# runs to the reporting day of 2026-08-15, i.e. six of the week's seven days
# (2026-08-10 ... 2026-08-15 = 4 945 - 4 381 = 564 confirmations).  The seventh
# day is imputed at the six-day mean, the same convention the 2026-08-11 run
# used for its two unobserved days.
SIX_DAY_OBSERVED = 564
SIX_DAY_MEAN = SIX_DAY_OBSERVED / 6.0
WEEK_0816 = SIX_DAY_OBSERVED + SIX_DAY_MEAN     # ~ 658

FIT_WEEKS = [
    (dt.date(2026, 7, 19), None),
    (dt.date(2026, 7, 26), HARMONISATION_ADJUSTED),
    (dt.date(2026, 8, 2), None),
    (dt.date(2026, 8, 9), None),
    (dt.date(2026, 8, 16), WEEK_0816),
]

raw = {w: n for w, n, _ in WEEKS}
fit_series = [(w, (adj if adj is not None else raw[w])) for w, adj in FIT_WEEKS]

# log-linear weekly growth ratio
xs = list(range(len(fit_series)))
ys = [math.log(v) for _, v in fit_series]
xbar, ybar = sum(xs) / len(xs), sum(ys) / len(ys)
slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / sum(
    (x - xbar) ** 2 for x in xs
)
RAW_RATIO = math.exp(slope)

# Damping exponent.  The 2026-08-11 run used 0.45 and *under*-projected: it
# forecast 601 confirmations for the week ending 2026-08-16 against a
# realized/imputed ~658 (-8.7%).  The last four realized weekly ratios are
# 1.008, 1.072 and 1.136 -- accelerating, not decelerating; INSP recorded 118
# confirmations on 2026-08-11, the highest daily count of the outbreak, and a
# sixth province (Bas Uele, 2026-08-12) and a 55th health zone (Tshopo health
# zone, 2026-08-13) became affected.  WHO (2026-08-02) still describes the
# outbreak as in an expansion phase.  Against that, response capacity keeps
# scaling (the 80-bed Kasenyi Ebola treatment centre was inaugurated
# 2026-08-09) and a four-week compounding of the raw fit is aggressive.  The
# exponent is therefore raised 0.45 -> 0.70.  STRUCTURAL PRIOR.
DAMPING = 0.70
GROWTH = RAW_RATIO ** DAMPING

BASE = WEEK_0816
WEEKLY_PROJ = [BASE * GROWTH ** k for k in (1, 2, 3, 4)]

# Days already spent between the anchor (2026-08-15) and the start of the +1
# reporting week (2026-08-17): 2026-08-16 only.  Carried as a partial bucket
# feeding the +1 hazard at the six-day mean daily rate.
PARTIAL = SIX_DAY_MEAN

# --------------------------------------------------------------------------
# 2.  Province split of the source pressure
#     Realized daily provincial splits of new confirmations over the eight
#     reporting days 2026-08-08 ... 2026-08-15 (INSP N deg 086-093 and Africa
#     CDC ESB No. 83-85, all recorded in spread_summary.json):
#
#       day     Ituri  N.Kivu  H-Uele  Tshopo  Bas Uele  total
#       08-08     68      10       7       0        0       85
#       08-09     57      15      15       0        0       87
#       08-10     53      15   (n/d)       0        0       68
#       08-11     98      18       2       0        0      118
#       08-12     67      25       6       1        1      100
#       08-13     41      16       4       1        0       62
#       08-14     85      19      12       0        0      116
#       08-15     89       8       3       1        0      101
#       total    558     126      49       3        1      737
#       share  75.7%   17.1%    6.6%   0.41%    0.14%
#
#     Against the 2026-08-11 run's window (Ituri 78.5%, N.Kivu 12.8%,
#     Haut-Uele 8.1%, Tshopo 0.6%) North Kivu has taken share and Haut-Uele
#     has given a little back (although its absolute burden rose 91 -> 138
#     confirmed cases between 2026-08-07 and 2026-08-15, +51.6%).
#     Shares below continue North Kivu's rise mildly.  STRUCTURAL PRIOR.
# --------------------------------------------------------------------------

SHARES = {
    "Ituri":      [0.752, 0.748, 0.744, 0.740],
    "North Kivu": [0.176, 0.180, 0.184, 0.188],
    "Haut-Uele":  [0.065, 0.065, 0.065, 0.065],
    "Tshopo":     [0.005, 0.005, 0.005, 0.005],
    "Bas Uele":   [0.002, 0.002, 0.002, 0.002],
}

# South Kivu residual exposure, in confirmed-case-equivalents per week.
# The province has recorded no confirmed case since 2026-05-29 and INSP N deg
# 093 (2026-08-15) reports that it "no longer counts any active contact", with
# 7 suspected cases still under isolation at Katana and no positive result.
# The 2026-08-11 run carried [10, 4, 1, 0.5]; the cluster has now closed out,
# so it is reduced to a residue covering only the suspected cases still in the
# pipeline.  STRUCTURAL PRIOR (existence, size and all-negative record are
# in-repo facts; the conversion to case-equivalents is judgment).
SOUTH_KIVU_C = [2.0, 0.5, 0.2, 0.1]

# Bas Uele undetected-chain multiplier.  INSP N deg 090 (2026-08-12) declares
# Bas Uele affected with 1 confirmed case in Buta -- a male in his twenties,
# onset 2026-08-01, a community death confirmed by post-mortem swab -- and
# states explicitly that the report "does not state how the disease reached the
# province", giving no travel link and no transmission chain.  The province has
# no confirmatory laboratory of its own (Tshopo's laboratory received 12
# suspected-case samples from Bas Uele on 2026-08-03 and more on 2026-08-06)
# and the joint INSP/COUSP-WHO mission of 2026-07-26 found readiness being
# built "from a low base" (40 of a target 178 hospital staff briefed).  A
# post-mortem-only confirmation with no established chain implies undetected
# transmission, so Bas Uele's reported count is scaled up before it enters the
# hazard.  STRUCTURAL PRIOR.
BAS_UELE_MULTIPLIER = 4.0

# --------------------------------------------------------------------------
# 3.  Corridor coefficients c_ip
#     Detected importations into neighbour i per confirmed case in DRC
#     province p, expressed per 1 000 confirmed cases.  A single coefficient
#     bundling corridor movement intensity x P(travelling while infectious)
#     x (1 - point-of-entry interception) x P(the importation is
#     laboratory-confirmed and reported).
#
#     Calibration anchors (both in-repo):
#       upper  Uganda recorded 15 imported confirmed cases while DRC
#              accumulated ~1 040 confirmed cases between 2026-05-15 and
#              2026-06-21 -> 1.4e-2 per source case (pre-closure regime).
#       lower  Over the 3 897 DRC confirmed cases added between 2026-06-22 and
#              the anchor, Uganda recorded zero importations -> <= 7.7e-4 per
#              case by the rule of three (tighter than the 9.5e-4 of the
#              2026-08-11 run, because the zero window is a week longer).
# --------------------------------------------------------------------------

MILLI = 1e-3

# columns: Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele, South Kivu
COEF = {
    #                      Ituri   N.Kivu  H-Uele  Tshopo  BasUele  S.Kivu
    "Uganda":             [0.1540, 0.1580, 0.0170, 0.0064, 0.0020, 0.0159],
    "South Sudan":        [0.0500, 0.0033, 0.1850, 0.0065, 0.0150, 0.0000],
    "Rwanda":             [0.0079, 0.0640, 0.0000, 0.0026, 0.0000, 0.0922],
    "Central African Republic":
                          [0.0084, 0.0000, 0.0800, 0.0900, 0.7000, 0.0000],
    "Kenya":              [0.0130, 0.0100, 0.0040, 0.0033, 0.0010, 0.0067],
    "Republic of the Congo":
                          [0.0065, 0.0065, 0.0140, 0.1700, 0.1500, 0.0065],
    "Burundi":            [0.0045, 0.0200, 0.0000, 0.0045, 0.0000, 0.1356],
    "Tanzania":           [0.0038, 0.0095, 0.0000, 0.0040, 0.0000, 0.0504],
    "Zambia":             [0.0037, 0.0072, 0.0000, 0.0037, 0.0000, 0.0112],
    "Angola":             [0.0041, 0.0041, 0.0000, 0.0082, 0.0020, 0.0041],
}
NEIGHBOURS = list(COEF)
COL = {p: i for i, p in enumerate(PROVINCES)}
SK_COL = 5

# q_i = P(>=1 *detected* onward generation | importation).
# Branching process with negative-binomial offspring, P = 1 - (k/(k+R))^k,
# k = 0.18 (Althaus CL, Ebola superspreading, Lancet Infect Dis 2015;15:507-8,
# https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext,
# accessed 2026-08-18): 0.16 at R = 0.3, 0.28 at R = 0.95, 0.40 at R = 2.9.
# R values from Toth DJA et al., Estimates of Outbreak Risk from New
# Introductions of Ebola with Immediate and Delayed Transmission Control,
# Emerg Infect Dis 2015;21(8),
# https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article, accessed 2026-08-18
# (travellers R = 2.9; locally acquired under control R = 0.3).
# Empirical anchors: Uganda 2026 -- 15 importations produced one seeding event
# and 5 local cases (~7%); Uganda 2019 -- 4 importations, no onward generation;
# West Africa 2014 -- Nigeria and Mali seeded, Senegal did not.
# Assigned higher where first-case detection would be later.  Burundi is raised
# 0.25 -> 0.27 because the continental importation-risk framework (Fanelli et
# al., https://www.evmodelers.org/publication/26fanimp/, accessed 2026-08-18)
# names South Sudan, Burundi and the Central African Republic as the three
# largest readiness gaps, and -- unlike Rwanda, Kenya, Zambia, Angola, Tanzania
# and South Sudan -- Burundi has no repeat readiness assessment recorded in
# data/context-summaries/context_summary.json.  STRUCTURAL PRIORS.
Q = {
    "Uganda": 0.14,
    "South Sudan": 0.32,
    "Rwanda": 0.17,
    "Burundi": 0.27,
    "Central African Republic": 0.38,
    "Kenya": 0.17,
    "Republic of the Congo": 0.30,
    "Tanzania": 0.26,
    "Zambia": 0.25,
    "Angola": 0.26,
}

# g_k = fraction of accumulated importation probability old enough to have
# produced *and had detected* an onward generation by +k.  The EVD serial
# interval is ~15 days plus a detection lag, so an importation arriving in week
# +4 cannot show a detected second generation inside the window; the non-zero
# value at +1 allows for an importation that already occurred undetected before
# the anchor.  Guarantees local_transmission <= imported_case and monotonicity
# by construction.  STRUCTURAL PRIOR.
G = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01          # reporting floor: no cell reports 0.00 for a rare event

# --------------------------------------------------------------------------
# 4.  Hazard accumulation
# --------------------------------------------------------------------------

weekly_cases = [PARTIAL + WEEKLY_PROJ[0]] + WEEKLY_PROJ[1:]

prov_exposure = {p: [] for p in PROVINCES}
for k in range(4):
    for p in PROVINCES:
        prov_exposure[p].append(weekly_cases[k] * SHARES[p][k])

lam_week = {n: [] for n in NEIGHBOURS}
for n in NEIGHBOURS:
    c = COEF[n]
    for k in range(4):
        lam = 0.0
        for p in PROVINCES:
            e = prov_exposure[p][k]
            if p == "Bas Uele":
                e *= BAS_UELE_MULTIPLIER
            lam += c[COL[p]] * MILLI * e
        lam += c[SK_COL] * MILLI * SOUTH_KIVU_C[k]
        lam_week[n].append(lam)

p_imp, p_loc = {}, {}
for n in NEIGHBOURS:
    cum, run = [], 0.0
    for k in range(4):
        run += lam_week[n][k]
        cum.append(1.0 - math.exp(-run))
    p_imp[n] = cum
    p_loc[n] = [cum[k] * Q[n] * G[k] for k in range(4)]

# ANY_NEIGHBOUR = 1 - prod(1 - p_i), computed from the UNROUNDED per-neighbour
# probabilities under an explicit approximate-independence assumption.
# Unrounded rather than rounded values are used because many cells sit on the
# 0.01 reporting floor and aggregating ten floored values would badly overstate
# the aggregate.  Independence is wrong in a known direction: a regional surge
# raises every neighbour's hazard at once, so the true joint distribution is
# more dispersed than the product implies.
any_imp, any_loc = [], []
for k in range(4):
    pi = 1.0
    pl = 1.0
    for n in NEIGHBOURS:
        pi *= (1.0 - p_imp[n][k])
        pl *= (1.0 - p_loc[n][k])
    any_imp.append(1.0 - pi)
    any_loc.append(1.0 - pl)


def rep(x):
    return round(max(x, FLOOR), 2)


# --------------------------------------------------------------------------
# 5.  Write the CSV
# --------------------------------------------------------------------------

anchor = dt.date.fromisoformat(ANCHOR_DATE)
rows = []
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            hd = dt.date.fromisoformat(HORIZON_DATES[k])
            if n == "ANY_NEIGHBOUR":
                v = any_imp[k] if event == "imported_case" else any_loc[k]
            else:
                v = p_imp[n][k] if event == "imported_case" else p_loc[n][k]
            rows.append(
                [
                    FORECAST_DATE,
                    ANCHOR_DATE,
                    (hd - anchor).days,
                    SOURCE_COUNTRIES,
                    n,
                    event,
                    f"+{k + 1}",
                    HORIZON_DATES[k],
                    f"{rep(v):.2f}",
                ]
            )

with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(
        [
            "forecast_date",
            "anchor_date",
            "days_from_anchor",
            "source_countries",
            "neighbour_country",
            "event",
            "horizon",
            "horizon_date",
            "probability",
        ]
    )
    w.writerows(rows)

# --------------------------------------------------------------------------
# 6.  Diagnostics
# --------------------------------------------------------------------------

print(f"anchor {ANCHOR_DATE}: {ANCHOR_CONFIRMED} confirmed / {ANCHOR_DEATHS} deaths")
print("dropped non-monotone rows:", DROPPED)
print("\nSunday-ending weekly new confirmed cases (from the in-repo series):")
for w_, n_, src in WEEKS:
    tag = ""
    if w_ == HARMONISATION_WEEK:
        tag = f"  -> harmonisation-adjusted {HARMONISATION_ADJUSTED}"
    if w_ == dt.date(2026, 8, 16):
        tag = f"  -> 6 days observed ({SIX_DAY_OBSERVED}) + 1 imputed = {WEEK_0816:.0f}"
    print(f"  {w_}  {n_:6d}   (cum read at {src}){tag}")

print(f"\nlog-linear fit over {[str(w) for w, _ in fit_series]}")
print(f"  raw weekly ratio      {RAW_RATIO:.4f}")
print(f"  damping exponent      {DAMPING}")
print(f"  damped weekly ratio   {GROWTH:.4f}")
print(
    "  projection +1..+4     "
    + ", ".join(f"{v:.0f}" for v in WEEKLY_PROJ)
    + f"   (partial bucket {PARTIAL:.0f} added to +1)"
)
print(f"  four-week exposure    {sum(weekly_cases):.0f} confirmed cases")

print("\nprovince exposure by horizon (confirmed cases):")
for p in PROVINCES:
    print(f"  {p:12s} " + " ".join(f"{v:8.1f}" for v in prov_exposure[p]))
print(f"  {'South Kivu':12s} " + " ".join(f"{v:8.1f}" for v in SOUTH_KIVU_C))
print(
    f"  Bas Uele enters the hazard multiplied by {BAS_UELE_MULTIPLIER} "
    f"(undetected-chain multiplier)"
)

print("\nunrounded probabilities")
print(f"{'neighbour':26s} {'imp+1':>7s}{'imp+2':>7s}{'imp+3':>7s}{'imp+4':>7s}"
      f"{'loc+1':>7s}{'loc+2':>7s}{'loc+3':>7s}{'loc+4':>7s}")
for n in NEIGHBOURS:
    print(
        f"{n:26s} "
        + "".join(f"{v:7.4f}" for v in p_imp[n])
        + "".join(f"{v:7.4f}" for v in p_loc[n])
    )
print(
    f"{'ANY_NEIGHBOUR':26s} "
    + "".join(f"{v:7.4f}" for v in any_imp)
    + "".join(f"{v:7.4f}" for v in any_loc)
)

# ---- falsification against the observed zero-importation record -------------
# Cumulative confirmed cases by province at the anchor (INSP N deg 093,
# 2026-08-15, via spread_summary.json): Ituri 84.8% of 4 945 = 4 193,
# North Kivu 596, Haut-Uele 138, Tshopo 13, South Kivu 3, Bas Uele 1.
HIST = {
    "Ituri": 4193,
    "North Kivu": 596,
    "Haut-Uele": 138,
    "Tshopo": 13,
    "Bas Uele": 1,
}
HIST_SK = 3

print("\nfalsification checks")
tot = 0.0
for n in NEIGHBOURS:
    if n == "Uganda":
        continue
    c = COEF[n]
    e = sum(
        c[COL[p]] * MILLI * (HIST[p] * (BAS_UELE_MULTIPLIER if p == "Bas Uele" else 1))
        for p in PROVINCES
    ) + c[SK_COL] * MILLI * HIST_SK
    tot += e
    print(f"  E[importations to anchor] {n:26s} {e:.4f}")
print(f"  nine non-Uganda neighbours: total E = {tot:.4f}, "
      f"P(observe zero) = {math.exp(-tot):.4f}  (observed: zero)")

# Uganda post-closure window: DRC confirmed cases added 2026-06-22 .. anchor
# = 4 945 - 1 048 = 3 897, split at the anchor-period provincial mix
# (Ituri ~85%, North Kivu ~12%, Haut-Uele all 138 of its cases, Tshopo 13,
# Bas Uele 1 -- every Haut-Uele, Tshopo and Bas Uele case postdates 2026-06-22).
UG_WINDOW = {"Ituri": 3312, "North Kivu": 468, "Haut-Uele": 138,
             "Tshopo": 13, "Bas Uele": 1}
c = COEF["Uganda"]
e_ug = sum(c[COL[p]] * MILLI * UG_WINDOW[p] for p in PROVINCES)
print(f"  Uganda post-2026-06-21 window: E = {e_ug:.4f}, "
      f"P(observe zero) = {math.exp(-e_ug):.4f}  (observed: zero)")
print(f"  rule-of-three ceiling from that window: "
      f"{3.0 / 3897:.2e} importations per source case")

# ---- self-check ------------------------------------------------------------
print("\nself-check (re-reading the written CSV)")
with open(OUT_CSV, newline="") as fh:
    rd = list(csv.DictReader(fh))
assert len(rd) == 88, len(rd)
by = {}
for r in rd:
    by.setdefault((r["neighbour_country"], r["event"]), {})[r["horizon"]] = float(
        r["probability"]
    )
    assert 0.0 <= float(r["probability"]) <= 1.0
    assert r["source_countries"] == SOURCE_COUNTRIES
    assert r["neighbour_country"] != "DRC"
    assert (
        dt.date.fromisoformat(r["horizon_date"]) - anchor
    ).days == int(r["days_from_anchor"])
    assert dt.date.fromisoformat(r["horizon_date"]).weekday() == 6  # Sunday
    assert len(r["probability"].split(".")[1]) == 2
for key, h in by.items():
    seq = [h[f"+{k}"] for k in range(1, 5)]
    assert all(seq[i] <= seq[i + 1] for i in range(3)), (key, seq)
    assert all(0.0 < v < 1.0 for v in seq), (key, seq)
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    for k in range(1, 5):
        assert by[(n, "local_transmission")][f"+{k}"] <= by[(n, "imported_case")][
            f"+{k}"
        ], (n, k)
for event in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        vals = [by[(n, event)][f"+{k}"] for n in NEIGHBOURS]
        a = by[("ANY_NEIGHBOUR", event)][f"+{k}"]
        assert max(vals) <= a + 1e-9 <= sum(vals) + 1e-9, (event, k, max(vals), a,
                                                          sum(vals))
        print(f"  {event:18s} +{k}: max {max(vals):.2f} <= ANY {a:.2f} "
              f"<= sum {sum(vals):.2f}  OK")
print(f"  rows: {len(rd)} (8 per neighbour x 10 + 8 aggregate)  OK")
print(f"\nwrote {OUT_CSV}")
