#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Numbers forecast - 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo.

forecast_date      2026-11-17
anchor_date        2026-11-14  (11 376 confirmed cases / 5 568 confirmed deaths)
horizons +1..+4    2026-11-22, 11-29, 12-06, 12-13  (days_from_anchor 8, 15, 22, 29)

Target: REPORTED, laboratory-CONFIRMED national cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`
in data/processed/DRC_numerical_data_daily.csv) and the increments between the
horizons, as they will appear in that series.

Scope note: this forecasts reported COUNTS only - not the true epidemic size,
not the timing of a curve-shape change, not spillover to other countries, and
not under-ascertainment.  No operational biological, laboratory, diagnostic or
clinical-protocol material is used anywhere in this model; only population-level
surveillance aggregates (daily counts, provincial case splits, the
community-versus-treatment-centre death split, and national sample throughput
totals).

Everything in forecasts/numbers/2026-11-17_full.csv is produced by this script.
No forecast value is typed in by hand.  Every judgement call is a named
parameter in section P below, with the evidence it rests on in its comment.
Deterministic: fixed seed, pure standard library, no network.

    python3 reasoning/code/2026-11-17_numbers_model.py
"""

import csv
import datetime as dt
import glob
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")
OUTDIR = os.path.join(ROOT, "forecasts", "numbers")

FORECAST_DATE = dt.date(2026, 11, 17)
ANCHOR_DATE   = dt.date(2026, 11, 14)
ANCHOR_CASES  = 11376
ANCHOR_DEATHS = 5568
HORIZONS      = [dt.date(2026, 11, 22), dt.date(2026, 11, 29),
                 dt.date(2026, 12,  6), dt.date(2026, 12, 13)]

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QNAMES = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QLEV   = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

FAIL = []
N_CHECKS = [0]
def check(cond, msg):
    N_CHECKS[0] += 1
    if not cond:
        FAIL.append(msg)
        print("  !! SELF-CHECK FAILED: " + msg)
    return cond

def hr(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)

# ==========================================================================
# P.  PARAMETERS - every judgement call in this forecast, with its evidence
# ==========================================================================
SEED    = 20261117
N_PATHS = 120000

# ---- growth blend (section D) -------------------------------------------
# W_BASE sits on a zero-growth ("next week looks like this week") read.  The
# outbreak-specific rolling-origin evaluation (Verheyden et al., medRxiv
# 2026.07.28.26359159, preprint, re-checked 2026-11-17) found a recent-increment
# baseline the most accurate point forecaster for confirmed cases at 7/14/21 d,
# with optimal ensemble weight ~0.8-0.9 on the baseline.  Raised 0.40 -> 0.45
# this run because the structural read that moved the previous central path
# most (the provincial bottom-up, G_BU) missed by -5.4 % at one week
# (projected 431.6 against a realised 456; scored in section S).
W_BASE  = 0.45
W_TOP   = 0.28   # series' own window ensemble: 9 OLS + 8 GLM windows
W_BU    = 0.08   # provincial bottom-up - cut 0.15 -> 0.08, see above
W_LAB   = 0.09   # throughput x positivity - denominator contaminated by
                 # re-samples and post-mortem samples, so kept small
W_D21   = 0.10   # the series' own 21-day aggregate (the lagging read)
PHARMA_EFFECT_PER_WEEK = 0.0   # section I: no measurable effect inside 29 days

OLS_MIN_WEEKS, OLS_MAX_WEEKS = 4, 12   # 12 wk reaches back to w/e 2026-08-29,
GLM_MIN_DAYS,  GLM_MAX_DAYS  = 28, 77  # clear of the 2026-07-22 backlog dump
PROV_CAP = 0.15        # cap on a province's own weekly log-slope (small bases)
MR       = 0.35        # mean-reversion coefficient inside G_LAB
LAB_TREND_BLEND = 0.50 # 50/50 own-trend vs mean reversion for each lab factor

# ---- level and shape ----------------------------------------------------
LEVEL_BLEND_EWMA     = 0.28  # guard: 28 % of L0 is a 6-week EWMA, 72 % the
LEVEL_EWMA_WEEKS     = 6     # anchor week itself.  Symmetric in both
LEVEL_EWMA_HALFLIFE  = 2.0   # directions; stops one week moving the whole path
PHI                  = 0.85  # weekly damping of the trend with horizon
DOW_WEEKS            = 8     # weeks used to estimate day-of-week factors
DOW_DAMP             = 0.50  # raw weekday factors are only ~1 se from 1 (n=8)

# ---- deaths (section E) -------------------------------------------------
CTE_SAME_WINDOW        = 0.35   # share of treatment-centre deaths falling in
                                # the same 7-day window as their confirmation
PSI_WEEKS              = 10     # weeks in the exponentially weighted mean
PSI_HALFLIFE_W         = 3.0
PSI_LEVEL_BLEND_TREND  = 0.50   # 50/50 EW mean vs level+trend fit
PSI_TREND_WEEKS        = 6
PSI_TREND_DAMP         = 0.30
PSI_TREND_CAP          = 0.015
PSI_MIX_DAMP           = 0.50   # damping on the provincial-mix drift
PSI_TOTAL_DRIFT_CAP    = 0.030
PSI_FLOOR, PSI_CEIL    = 0.38, 0.64

# ---- uncertainty --------------------------------------------------------
SD_OFFSET   = 0.045   # persistent per-path error in the weekly rate
SD_RW       = 0.055   # fresh random-walk step per window
SD_REPORT   = 0.055   # per-window publication-calendar shock
NB_SIZE_CASES  = 120  # gamma-Poisson reporting noise (~10 % weekly CV)
NB_SIZE_DEATHS = 160
PSI_SPREAD  = 0.050   # persistent per-path psi' error
PSI_WALK    = 0.040   # fresh psi' step per window
P_CONTROL,   G_CONTROL   = 0.30, -0.095   # regime mixture, active from +2
P_EXPANSION, G_EXPANSION = 0.27, +0.095   # magnitudes symmetric -> widens only

# ---- discrete events ----------------------------------------------------
P_BACKLOG_PER_WEEK = 0.09   # only precedent 2026-07-22 (+369/+236), 17 weeks
BACKLOG_MEDIAN     = 115    # ago and none since
BACKLOG_LOGSD      = 0.55
BACKLOG_DEATH_FRAC = 0.60
P_HARMONISATION    = 0.08   # the 29-Oct Ituri death harmonisation (national
HARM_DEATHS_MEDIAN = 314    # 5 372, CFR 51.6 %) has now been reverted in
HARM_LOGSD         = 0.50   # fifteen consecutive sitreps (N 170-184) and the
HARM_CASE_FRAC     = 0.0    # processed series records github_retained 5058

# ---- empirical recalibration (section S) --------------------------------
CAL_SAMPLE_FROM = dt.date(2026, 9, 29)   # first run on the 19-quantile schema
CAL_APPLY       = 0.30
CAL_LO, CAL_HI  = 0.85, 1.35

# ---- command-line overrides, used only for the sensitivity table ---------
# Usage:  python3 ... [--no-write] [NAME=VALUE ...]
# A run with no arguments is the published run.
NO_WRITE = "--no-write" in sys.argv
_OVERRIDES = {}
for _a in sys.argv[1:]:
    if _a == "--no-write":
        continue
    _k, _, _v = _a.partition("=")
    if _k not in globals():
        raise SystemExit("unknown parameter override: %s" % _k)
    _OVERRIDES[_k] = float(_v)
    globals()[_k] = float(_v)

# ==========================================================================
# A.  The reference series
# ==========================================================================
hr("A.  REFERENCE SERIES  data/processed/DRC_numerical_data_daily.csv")

cum, iso = {}, {}
with open(SERIES) as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        c, k = r["national_cumulative_confirmed_cases"], r["national_cumulative_confirmed_deaths"]
        if c and k:
            cum[d] = (int(c), int(k))
        if r["national_suspected_cases_in_isolation"]:
            iso[d] = int(r["national_suspected_cases_in_isolation"])

reported = sorted(cum)
last = max(d for d in reported if d <= FORECAST_DATE)
check(last == ANCHOR_DATE, "anchor_date is the latest reported date")
check(cum[ANCHOR_DATE] == (ANCHOR_CASES, ANCHOR_DEATHS), "anchor values match the series")
print("  anchor_date  %s (%s)" % (ANCHOR_DATE, ANCHOR_DATE.strftime("%A")))
print("  anchor       %d confirmed cases / %d confirmed deaths   cum CFR %.4f %%"
      % (ANCHOR_CASES, ANCHOR_DEATHS, 100.0 * ANCHOR_DEATHS / ANCHOR_CASES))

# -- three cells that need explicit handling; none disturbs a weekly total --
# 2026-10-07 / 10-08 are blank in both columns.  INSP N 146 / N 147, quoted in
# spread_summary.json, publish the cumulative totals 8787/4242 and 8845/4275.
# 2026-11-02 has no row at all (INSP N 172 is absent).  The 2026-11-03 jump of
# +136/+72 is split with N 173's own published daily counts for 3 November
# (62 cases / 34 deaths), leaving 74/38 on 2 November - an ordinary daily value
# for this series, i.e. a missing publication day and not a backlog dump.
FILL = {dt.date(2026, 10, 7): (8787, 4242),
        dt.date(2026, 10, 8): (8845, 4275),
        dt.date(2026, 11, 2): (10668 - 62, 5198 - 34)}
full = dict(cum)
full.update(FILL)
check(full[dt.date(2026, 10, 8)][0] + 69 == full[dt.date(2026, 10, 9)][0], "10-08 fill closes on 10-09")
check(full[dt.date(2026, 11, 2)][0] + 62 == full[dt.date(2026, 11, 3)][0], "11-02 split closes on 11-03")
check(full[dt.date(2026, 11, 2)][1] + 34 == full[dt.date(2026, 11, 3)][1], "11-02 death split closes")

fdates = sorted(full)
daily = {}
for i in range(1, len(fdates)):
    a, b = fdates[i - 1], fdates[i]
    if (b - a).days == 1:
        daily[b] = (full[b][0] - full[a][0], full[b][1] - full[a][1])
# 2026-10-03 has no sitrep: its +102/+34 is a residual of the series, not a
# published daily count.  Exact inside every weekly total; excluded from the
# day-of-week and daily-dispersion estimates only.
EXCLUDE_FROM_DAILY = {dt.date(2026, 10, 3)}

def C(d, i):
    return full[d][i]

def week(end, i):
    return C(end, i) - C(end - dt.timedelta(days=7), i)

WEEKS = []
k = 0
while True:
    e = ANCHOR_DATE - dt.timedelta(days=7 * k)
    if e - dt.timedelta(days=7) < fdates[0]:
        break
    WEEKS.append(e)
    k += 1
WEEKS.reverse()

print("\n  Anchor-aligned (Saturday-ending) weeks, straight from the series:")
print("    week ending   cases    d%%    deaths    d%%   isolation(mean)")
for i, e in enumerate(WEEKS[-14:]):
    j = WEEKS.index(e)
    nc, nd = week(e, 0), week(e, 1)
    pc = "%+6.1f" % (100.0 * (nc / week(WEEKS[j - 1], 0) - 1)) if j else "      "
    pk = "%+6.1f" % (100.0 * (nd / week(WEEKS[j - 1], 1) - 1)) if j else "      "
    days = [e - dt.timedelta(days=x) for x in range(7)]
    ivals = [iso[d] for d in days if d in iso]
    print("    %s   %5d  %s   %5d  %s        %s"
          % (e, nc, pc, nd, pk, ("%6.0f" % (sum(ivals) / len(ivals))) if ivals else "     -"))

L_ANCHOR_C = week(ANCHOR_DATE, 0)
L_ANCHOR_D = week(ANCHOR_DATE, 1)
check(L_ANCHOR_C == 456 and L_ANCHOR_D == 245, "anchor week is 456 cases / 245 deaths")

# ---- reporting-artifact checks ------------------------------------------
print("\n  Reporting-artifact checks")
big = max((v[0], d) for d, v in daily.items() if d >= dt.date(2026, 9, 1))
print("    largest single-day case increment since 2026-09-01: +%d on %s" % big)
print("    anchor-week daily confirmations: %s  (sum %d)"
      % ([daily[ANCHOR_DATE - dt.timedelta(days=x)][0] for x in range(6, -1, -1)], L_ANCHOR_C))
print("    anchor-week daily confirmed deaths: %s  (sum %d)"
      % ([daily[ANCHOR_DATE - dt.timedelta(days=x)][1] for x in range(6, -1, -1)], L_ANCHOR_D))
awd = sorted(daily[ANCHOR_DATE - dt.timedelta(days=x)][0] for x in range(7))
print("    leave-one-out on the anchor week: drop max -> %.0f, drop min -> %.0f (rescaled to 7 d)"
      % (sum(awd[:-1]) * 7 / 6.0, sum(awd[1:]) * 7 / 6.0))
print("    every day 2026-11-08 .. 2026-11-14 is present in the series: %s"
      % all((ANCHOR_DATE - dt.timedelta(days=x)) in cum for x in range(7)))
print("    right-truncation: not a risk for this target - INSP publishes a cumulative")
print("    total every day and the target is the cumulative value AS REPORTED on the date.")

# ==========================================================================
# B.  Laboratory denominator and provincial splits (population-level only)
# ==========================================================================
hr("B.  THROUGHPUT x POSITIVITY, AND THE PROVINCIAL SPLITS")

# National samples analysed per day: parsed from the INSP daily laboratory lines
# quoted verbatim in data/npi-summaries/npi_summary.json.  These are
# population-level counts of tests performed; no methodological detail is used.
import json as _json

def parse_samples():
    out = {}
    with open(os.path.join(ROOT, "data", "npi-summaries", "npi_summary.json")) as fh:
        recs = _json.load(fh)
    pat = re.compile(r"on (\d+) (September|October|November) 2026, ([\d\s]+?) new samples")
    for r in recs:
        for m in pat.finditer(r.get("npi_description", "") or ""):
            d = dt.date(2026, MONTHS[m.group(2)], int(m.group(1)))
            v = int(m.group(3).replace(" ", ""))
            if d in out and out[d] != v:
                raise SystemExit("sample-count conflict on %s: %d vs %d" % (d, out[d], v))
            out[d] = v
    return out

MONTHS = {"September": 9, "October": 10, "November": 11}
W2N = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
       "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
       "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
       "nineteen": 19, "twenty": 20, "no": 0}
PNAMES = {"Ituri": "Ituri", "Nord-Kivu": "NK", "North Kivu": "NK",
          "Haut-U\u00e9l\u00e9": "HU", "Haut-Uele": "HU", "Tshopo": "Tshopo",
          "Nord-Ubangi": "NU"}
PKEYS = ["Ituri", "NK", "HU", "Tshopo", "NU"]

def _n(tok):
    tok = tok.strip().lower()
    return int(tok) if tok.isdigit() else W2N.get(tok)

def parse_sitreps():
    """Daily national case/death totals, provincial case splits and the
    community-vs-treatment-centre death split, parsed from INSP situation
    reports N 128-184 as quoted verbatim in spread_summary.json (DRC record).
    Population-level surveillance aggregates only."""
    with open(SPREAD) as fh:
        drc = _json.load(fh)[0]
    assert drc["country"] == "DRC" and drc["location_level"] == "country"
    txt = drc["spread_description"]
    out = {}
    for blk in re.split(r"(?=INSP..?s situation report N)", txt):
        m = re.match(r"INSP.?.?s situation report N.(\d+) for the reporting day of "
                     r"(\d+) (\w+) 2026", blk)
        if not m or m.group(3) not in MONTHS:
            continue
        d = dt.date(2026, MONTHS[m.group(3)], int(m.group(2)))
        if d < PARSE_FROM or d > ANCHOR_DATE:
            continue        # only the window actually used; older sitreps are
        head = blk[:1000]   # worded differently and are not needed here
        rec = {}
        mc = re.search(r"(?:records|reports) (\d+) new confirmed cases", head)
        if mc:
            rec["cases"] = int(mc.group(1))
        prov = {}
        for nm, key in PNAMES.items():
            for mm in re.finditer(re.escape(nm) + r"\s*\((\d+)[,)]", head):
                prov[key] = int(mm.group(1))
        if prov:
            rec["prov"] = prov
        mcm = re.search(r"([\w]+) community deaths", head)
        mct = re.search(r"([\w]+) (?:confirmed )?deaths (?:of confirmed cases )?"
                        r"in (?:a )?treatment centres?", head)
        if mcm and mct and _n(mcm.group(1)) is not None and _n(mct.group(1)) is not None:
            rec["split"] = (_n(mcm.group(1)), _n(mct.group(1)))
        out[d] = rec
    return out

PARSE_FROM = dt.date(2026, 10, 10)   # five weeks before the anchor
SITREP = parse_sitreps()
SAMPLES = parse_samples()
print("  parsed %d INSP situation-report days from spread_summary.json" % len(SITREP))
print("  parsed %d national daily sample totals from npi_summary.json" % len(SAMPLES))

# -- reconcile the parse against the reference series ---------------------
# The daily narrative totals of the situation reports do NOT always reconcile
# exactly with the cumulative series (the metadata conflict log records one such
# case itself: 2026-11-06, github 10 878 against parser 10 879).  The parse is
# therefore used only through SHARES, rescaled so each week closes on the
# series.  The reconciliation is reported, and the rescale factors are checked.
okc = badc = oks = bads = 0
mism = []
for d, rec in sorted(SITREP.items()):
    if d not in daily or d in EXCLUDE_FROM_DAILY:
        continue
    if "cases" in rec:
        if rec["cases"] == daily[d][0]:
            okc += 1
        else:
            badc += 1
            mism.append("%s cases narrative %d vs series %d" % (d, rec["cases"], daily[d][0]))
    if "split" in rec:
        if abs(sum(rec["split"]) - daily[d][1]) <= 1:
            oks += 1
        else:
            bads += 1
            mism.append("%s deaths split %d vs series %d" % (d, sum(rec["split"]), daily[d][1]))
print("  reconciliation with the series: daily case totals %d exact / %d differing;"
      % (okc, badc))
print("  community+treatment-centre sums %d within 1 of the series / %d differing."
      % (oks, bads))
for t in mism:
    print("      note: " + t)
check(okc >= 0.85 * (okc + badc), "at least 85 %% of parsed daily case totals reconcile exactly")
check(oks >= 0.85 * (oks + bads), "at least 85 %% of parsed death splits reconcile within 1")

PROV_DAILY = {d: r["prov"] for d, r in SITREP.items() if "prov" in r}
DSPLIT = {d: r["split"] for d, r in SITREP.items() if "split" in r}


LAB_WEEKS = WEEKS[-5:]
thru, posv = [], []
print("  week ending   samples(7-d basis)  obs days   cases   positivity")
for e in LAB_WEEKS:
    days = [e - dt.timedelta(days=x) for x in range(7)]
    got = [SAMPLES[d] for d in days if d in SAMPLES]
    t = sum(got) * 7.0 / len(got)
    p = week(e, 0) / t
    thru.append(t); posv.append(p)
    print("    %s        %7.1f        %d     %5d      %6.2f %%" % (e, t, len(got), week(e, 0), 100 * p))
print("  Throughput rose and positivity fell on the week while confirmed cases were flat.")
print("  CAVEAT, and the reason W_LAB is small: INSP's sample totals include")
print("  control re-samples and post-mortem samples (Nord-Kivu 2026-11-09: 131 of 250 new),")
print("  so the denominator is not a clean case-finding denominator, and the latest week")
print("  rests on five of seven days - the two missing days being the week's highest-case days.")
print("    -> throughput %+.1f %%, positivity %+.1f %%"
      % (100 * (thru[-1] / thru[-2] - 1), 100 * (posv[-1] / posv[-2] - 1)))

# Only SHARES of the provincial splits are used: each week is rescaled so the
# provincial total equals the series' own weekly figure.
# Provincial CUMULATIVE case-fatality ratios at the anchor, from INSP N 184
# (Ituri 7 858/3 715, Nord-Kivu 2 860/1 590, Haut-Uele 523/223, Tshopo 107/33);
# the residual 28 cases / 7 deaths of the four smallest provinces carry 0.25.
PCFR = {"Ituri": 0.473, "NK": 0.556, "HU": 0.426, "Tshopo": 0.308, "NU": 0.250}

PW, MIX = {}, {}
print("\n  Provincial weekly confirmations, rescaled so each week closes on the series:")
print("    week ending   Ituri      NK      HU  Tshopo      NU   (obs days)  mixCFR")
for e in LAB_WEEKS:
    days = [e - dt.timedelta(days=x) for x in range(7)]
    raw = {k: 0 for k in PKEYS}
    nd = 0
    for d in days:
        if d in PROV_DAILY:
            nd += 1
            for k in PKEYS:
                raw[k] += PROV_DAILY[d].get(k, 0)
    tot = sum(raw.values())
    f = week(e, 0) / tot
    PW[e] = {k: raw[k] * f for k in PKEYS}
    MIX[e] = sum(PW[e][k] * PCFR[k] for k in PKEYS) / week(e, 0)
    print("    %s  %7.1f %7.1f %7.1f %7.1f %7.1f      (%d)    %.4f"
          % (e, PW[e]["Ituri"], PW[e]["NK"], PW[e]["HU"], PW[e]["Tshopo"], PW[e]["NU"], nd, MIX[e]))
    check(abs(sum(PW[e].values()) - week(e, 0)) < 1e-6, "provincial week %s closes on the series" % e)
    check(0.80 <= f * nd / 7.0 <= 1.25, "provincial rescale factor for %s is sane (%.3f on %d days)" % (e, f, nd))

print("\n  Community vs treatment-centre confirmed deaths (observed days only):")
tc = tt = 0
for e in WEEKS[-4:]:
    days = [e - dt.timedelta(days=x) for x in range(7)]
    c = sum(DSPLIT[d][0] for d in days if d in DSPLIT)
    t = sum(DSPLIT[d][1] for d in days if d in DSPLIT)
    n = sum(1 for d in days if d in DSPLIT)
    tc += c; tt += t
    print("    %s   community %3d   treatment centre %3d   (%d days, series week %d)"
          % (e, c, t, n, week(e, 1)))
S_COMM = tc / float(tc + tt)
PSI_LAG_W = S_COMM + (1.0 - S_COMM) * CTE_SAME_WINDOW
print("    S_COMM = %d / %d = %.4f    PSI_LAG_W = %.4f + %.4f x %.2f = %.4f"
      % (tc, tc + tt, S_COMM, S_COMM, 1 - S_COMM, CTE_SAME_WINDOW, PSI_LAG_W))

# ==========================================================================
# D.  Growth reads
# ==========================================================================
hr("D.  GROWTH READS")

def ols(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    b = sxy / sxx; a = my - b * mx
    if n > 2:
        res = [bb - (a + b * aa) for aa, bb in zip(x, y)]
        s2 = sum(r * r for r in res) / (n - 2)
        se = math.sqrt(s2 / sxx) if s2 > 0 else 1e-9
    else:
        se = float("inf")
    return b, se, a

def glm_pois_dow(days):
    """Poisson GLM, log link, intercept + time(weeks) + 6 weekday dummies;
    quasi-Poisson standard error.  Returns (slope, se, dispersion, n)."""
    y, X = [], []
    for d in days:
        if d not in daily or d in EXCLUDE_FROM_DAILY or daily[d][0] <= 0:
            continue
        w = (d - ANCHOR_DATE).days / 7.0
        X.append([1.0, w] + [1.0 if d.weekday() == j else 0.0 for j in range(6)])
        y.append(daily[d][0])
    p = len(X[0]); beta = [0.0] * p
    beta[0] = math.log(sum(y) / float(len(y)))
    for _ in range(80):
        mu = [math.exp(sum(b * x for b, x in zip(beta, xi))) for xi in X]
        A = [[0.0] * p for _ in range(p)]; rhs = [0.0] * p
        for yi, xi, m in zip(y, X, mu):
            eta = sum(b * x for b, x in zip(beta, xi)); z = eta + (yi - m) / m
            for a in range(p):
                rhs[a] += m * xi[a] * z
                for b2 in range(p):
                    A[a][b2] += m * xi[a] * xi[b2]
        M = [A[i][:] + [rhs[i]] for i in range(p)]
        for i in range(p):
            piv = max(range(i, p), key=lambda r: abs(M[r][i])); M[i], M[piv] = M[piv], M[i]
            for r in range(p):
                if r != i:
                    f = M[r][i] / M[i][i]
                    for c in range(i, p + 1):
                        M[r][c] -= f * M[i][c]
        nb = [M[i][p] / M[i][i] for i in range(p)]
        done = max(abs(a - b) for a, b in zip(nb, beta)) < 1e-11
        beta = nb
        if done:
            break
    mu = [math.exp(sum(b * x for b, x in zip(beta, xi))) for xi in X]
    disp = sum((yi - m) ** 2 / m for yi, m in zip(y, mu)) / (len(y) - p)
    A = [[0.0] * p for _ in range(p)]
    for xi, m in zip(X, mu):
        for a in range(p):
            for b2 in range(p):
                A[a][b2] += m * xi[a] * xi[b2]
    M = [A[i][:] + [1.0 if j == i else 0.0 for j in range(p)] for i in range(p)]
    for i in range(p):
        piv = max(range(i, p), key=lambda r: abs(M[r][i])); M[i], M[piv] = M[piv], M[i]
        for r in range(p):
            if r != i:
                f = M[r][i] / M[i][i]
                for c in range(i, 2 * p):
                    M[r][c] -= f * M[i][c]
    var = disp * (M[1][p + 1] / M[1][1])
    return beta[1], math.sqrt(var), disp, len(y)

print("  D.1  G_TOP - the series' own window ensemble (inverse-variance pooled)")
print("        window            slope/wk        se      weight")
num = den = 0.0
for W in range(OLS_MIN_WEEKS, OLS_MAX_WEEKS + 1):
    sub = WEEKS[-W:]
    b, se, _ = ols(list(range(W)), [math.log(week(e, 0)) for e in sub])
    w = 1.0 / se ** 2
    num += w * b; den += w
    print("        OLS last %2d wk    %+.5f   %.5f   %9.0f" % (W, b, se, w))
for D in range(GLM_MIN_DAYS, GLM_MAX_DAYS + 1, 7):
    days = [ANCHOR_DATE - dt.timedelta(days=x) for x in range(D - 1, -1, -1)]
    b, se, disp, n = glm_pois_dow(days)
    w = 1.0 / se ** 2
    num += w * b; den += w
    print("        GLM last %2d d    %+.5f   %.5f   %9.0f   (n=%d, disp %.2f)" % (D, b, se, w, n, disp))
G_TOP = num / den
print("        -> G_TOP = %+.5f /week  (%+.2f %%/week)" % (G_TOP, 100 * (math.exp(G_TOP) - 1)))

print("\n  D.2  G_BU - provincial bottom-up (3-week and 4-week OLS averaged, capped +-%.0f %%)" % (100 * PROV_CAP))
es = sorted(PW)
proj = cur = 0.0
for k in PKEYS:
    sl = []
    for W in (3, 4):
        sub = es[-W:]
        b, _, _ = ols(list(range(W)), [math.log(max(PW[e][k], 0.5)) for e in sub])
        sl.append(b)
    b = max(-PROV_CAP, min(PROV_CAP, sum(sl) / len(sl)))
    proj += PW[es[-1]][k] * math.exp(b); cur += PW[es[-1]][k]
    print("        %-7s %s  slope %+.4f%s"
          % (k, ["%.1f" % PW[e][k] for e in es], b,
             "  (capped)" if abs(sum(sl) / len(sl)) > PROV_CAP else ""))
G_BU = math.log(proj / cur)
print("        %.1f -> %.1f   -> G_BU = %+.5f /week  (%+.2f %%/week)"
      % (cur, proj, G_BU, 100 * (math.exp(G_BU) - 1)))

print("\n  D.3  G_LAB - weekly cases = throughput x positivity, exactly")
lt, _, _ = ols([0, 1, 2, 3], [math.log(t) for t in thru[-4:]])
lp, _, _ = ols([0, 1, 2, 3], [math.log(p) for p in posv[-4:]])
gt = math.exp(sum(math.log(t) for t in thru[-4:]) / 4.0)
gp = math.exp(sum(math.log(p) for p in posv[-4:]) / 4.0)
rt = MR * math.log(gt / thru[-1])
rp = MR * math.log(gp / posv[-1])
pt = LAB_TREND_BLEND * lt + (1 - LAB_TREND_BLEND) * rt
pp = LAB_TREND_BLEND * lp + (1 - LAB_TREND_BLEND) * rp
G_LAB = pt + pp
b4, _, _ = ols([0, 1, 2, 3], [math.log(week(e, 0)) for e in LAB_WEEKS[-4:]])
print("        factor       4-wk OLS slope   mean reversion   projected")
print("        throughput      %+.5f        %+.5f       %+.5f" % (lt, rt, pt))
print("        positivity      %+.5f        %+.5f       %+.5f" % (lp, rp, pp))
print("        identity check: %+.5f + %+.5f = %+.5f  vs the 4-wk case OLS slope %+.5f"
      % (lt, lp, lt + lp, b4))
check(abs((lt + lp) - b4) < 2e-3, "throughput and positivity log slopes sum to the case slope")
print("        -> G_LAB = %+.5f /week  (%+.2f %%/week)" % (G_LAB, 100 * (math.exp(G_LAB) - 1)))

print("\n  D.4  G_D21 - the series' own 21-day aggregate (the lagging read)")
a21 = C(ANCHOR_DATE, 0) - C(ANCHOR_DATE - dt.timedelta(days=21), 0)
b21 = (C(ANCHOR_DATE - dt.timedelta(days=21), 0)
       - C(ANCHOR_DATE - dt.timedelta(days=42), 0))
d21 = C(ANCHOR_DATE, 1) - C(ANCHOR_DATE - dt.timedelta(days=21), 1)
e21 = (C(ANCHOR_DATE - dt.timedelta(days=21), 1)
       - C(ANCHOR_DATE - dt.timedelta(days=42), 1))
G_D21 = math.log(a21 / float(b21)) / 3.0
print("        cases  last 21 d %d  vs previous 21 d %d  ratio %.4f" % (a21, b21, a21 / b21))
print("        deaths last 21 d %d  vs previous 21 d %d  ratio %.4f" % (d21, e21, d21 / e21))
print("        -> G_D21 = %+.5f /week  (%+.2f %%/week)" % (G_D21, 100 * (math.exp(G_D21) - 1)))

G_CEN = (W_BASE * 0.0 + W_TOP * G_TOP + W_BU * G_BU + W_LAB * G_LAB
         + W_D21 * G_D21 + PHARMA_EFFECT_PER_WEEK)
print("\n  D.5  Blend")
print("        read      value      weight     contribution")
for nm, v, w in (("G_BASE", 0.0, W_BASE), ("G_TOP", G_TOP, W_TOP), ("G_BU", G_BU, W_BU),
                 ("G_LAB", G_LAB, W_LAB), ("G_D21", G_D21, W_D21)):
    print("        %-7s %+.5f      %.2f      %+.6f" % (nm, v, w, w * v))
check(abs(W_BASE + W_TOP + W_BU + W_LAB + W_D21 - 1.0) < 1e-12, "growth weights sum to 1")
print("        -> G_CEN = %+.5f /week  (%+.2f %%/week)" % (G_CEN, 100 * (math.exp(G_CEN) - 1)))

# ==========================================================================
# E.  Level, day-of-week factors, daily intensity
# ==========================================================================
hr("E.  LEVEL, DAY-OF-WEEK, DAILY INTENSITY")

num = den = 0.0
for k in range(LEVEL_EWMA_WEEKS):
    w = 2.0 ** (-k / LEVEL_EWMA_HALFLIFE)
    num += w * week(WEEKS[-1 - k], 0); den += w
EW = num / den
L0 = (1 - LEVEL_BLEND_EWMA) * L_ANCHOR_C + LEVEL_BLEND_EWMA * EW
print("  %d-week EWMA (half-life %.0f wk) = %.1f ;  anchor week = %d" % (LEVEL_EWMA_WEEKS, LEVEL_EWMA_HALFLIFE, EW, L_ANCHOR_C))
print("  L0 = %.2f x %d + %.2f x %.1f = %.2f cases/week"
      % (1 - LEVEL_BLEND_EWMA, L_ANCHOR_C, LEVEL_BLEND_EWMA, EW, L0))

raw = [[] for _ in range(7)]
for k in range(7 * DOW_WEEKS):
    d = ANCHOR_DATE - dt.timedelta(days=k)
    if d in daily and d not in EXCLUDE_FROM_DAILY:
        raw[d.weekday()].append(daily[d][0])
m = [sum(v) / len(v) for v in raw]
g = sum(m) / 7.0
DOW = [1.0 + DOW_DAMP * (x / g - 1.0) for x in m]
s = sum(DOW) / 7.0
DOW = [x / s for x in DOW]
print("  damped day-of-week factors (Mon..Sun, n=%d each): %s"
      % (len(raw[0]), " ".join("%.3f" % x for x in DOW)))

SPANS = [(1, 8), (9, 15), (16, 22), (23, 29)]
def dayfac(d):
    return DOW[(ANCHOR_DATE + dt.timedelta(days=d)).weekday()]
def trend(d):
    return math.exp(G_CEN * (PHI ** (d / 7.0) - 1.0) / math.log(PHI))

back = sum(dayfac(-x) * trend(-x) for x in range(0, 7))
A0 = L0 / back
LAM = [0.0] + [A0 * dayfac(d) * trend(d) for d in range(1, 30)]
print("  A0 fixed so the back-cast over days -6..0 reproduces L0 exactly: A0 = %.3f cases/day" % A0)
print("  instantaneous weekly rate: %+.2f %%/wk at day 1 -> %+.2f %%/wk at day 29"
      % (100 * (math.exp(G_CEN * PHI ** (1 / 7.0)) - 1), 100 * (math.exp(G_CEN * PHI ** (29 / 7.0)) - 1)))
print("\n      window  days    day-factor sum   central cases   weekly-equivalent")
for i, (a, b) in enumerate(SPANS):
    dfs = sum(dayfac(d) for d in range(a, b + 1))
    tot = sum(LAM[a:b + 1])
    print("      +%d      %2d-%2d        %.4f          %8.1f        %8.1f"
          % (i + 1, a, b, dfs, tot, tot * 7.0 / (b - a + 1)))

# ==========================================================================
# F.  psi' - confirmed deaths per lag-weighted confirmed case
# ==========================================================================
hr("F.  DEATHS:  psi' = deaths per lag-weighted case")

def lagbase(e):
    s = 0.0
    for x in range(7):
        d = e - dt.timedelta(days=x)
        s += PSI_LAG_W * daily[d][0] + (1 - PSI_LAG_W) * daily[d - dt.timedelta(days=7)][0]
    return s

PSIW = WEEKS[-PSI_WEEKS:]
psis = []
print("  week ending   deaths   lag-weighted case base    psi'")
for e in PSIW:
    lb = lagbase(e); p = week(e, 1) / lb
    psis.append(p)
    print("    %s     %4d            %8.1f        %.4f" % (e, week(e, 1), lb, p))
num = den = 0.0
for k, p in enumerate(reversed(psis)):
    w = 2.0 ** (-k / PSI_HALFLIFE_W)
    num += w * p; den += w
PSI_EW = num / den
bt, _, at = ols(list(range(PSI_TREND_WEEKS)), psis[-PSI_TREND_WEEKS:])
PSI_LT = at + bt * (PSI_TREND_WEEKS - 1)
PSI0 = (1 - PSI_LEVEL_BLEND_TREND) * PSI_EW + PSI_LEVEL_BLEND_TREND * PSI_LT
mean = sum(psis) / len(psis)
sd = math.sqrt(sum((p - mean) ** 2 for p in psis) / (len(psis) - 1))
print("  EW mean (half-life %.0f wk) = %.4f ; %d-week level+trend at the anchor = %.4f (trend %+.5f/wk)"
      % (PSI_HALFLIFE_W, PSI_EW, PSI_TREND_WEEKS, PSI_LT, bt))
print("  PSI0 = %.2f x %.4f + %.2f x %.4f = %.4f"
      % (1 - PSI_LEVEL_BLEND_TREND, PSI_EW, PSI_LEVEL_BLEND_TREND, PSI_LT, PSI0))
print("  %d-week mean %.4f sd %.4f ; the anchor week's own psi' %.4f is %+.2f sd from that mean"
      % (len(psis), mean, sd, psis[-1], (psis[-1] - mean) / sd))

dr_t = max(-PSI_TREND_CAP, min(PSI_TREND_CAP, bt)) * PSI_TREND_DAMP
mx = [MIX[e] for e in es]
bm, _, _ = ols(list(range(3)), mx[-3:])
dr_m = bm * PSI_MIX_DAMP
drift = max(-PSI_TOTAL_DRIFT_CAP, min(PSI_TOTAL_DRIFT_CAP, dr_t + dr_m))
print("  drift: trend %+.5f x %.2f = %+.5f ; provincial mix %s -> raw %+.5f x %.2f = %+.5f"
      % (bt, PSI_TREND_DAMP, dr_t, ["%.4f" % v for v in mx[-3:]], bm, PSI_MIX_DAMP, dr_m))
print("  -> total psi' drift = %+.5f /week (capped at %.3f), clamped to [%.2f, %.2f] on every path"
      % (drift, PSI_TOTAL_DRIFT_CAP, PSI_FLOOR, PSI_CEIL))

def lam_lag(d, lam):
    return lam[d - 7] if d - 7 >= 1 else daily[ANCHOR_DATE + dt.timedelta(days=d - 7)][0]

psi_d = [0.0] + [PSI0 * math.exp(drift * d / 7.0) for d in range(1, 30)]
print("\n      window   central cases   lag-weighted base    psi'    central deaths")
for i, (a, b) in enumerate(SPANS):
    cc = sum(LAM[a:b + 1])
    lb = sum(PSI_LAG_W * LAM[d] + (1 - PSI_LAG_W) * lam_lag(d, LAM) for d in range(a, b + 1))
    dd = sum(psi_d[d] * (PSI_LAG_W * LAM[d] + (1 - PSI_LAG_W) * lam_lag(d, LAM)) for d in range(a, b + 1))
    print("      +%d        %8.1f         %8.1f      %.4f      %8.1f"
          % (i + 1, cc, lb, psi_d[(a + b) // 2], dd))

# ==========================================================================
# S.  Scoring the prior runs, and the empirical recalibration
# ==========================================================================
hr("S.  SCORING THE PRIOR RUNS")

def obs_new(a, b, i):
    if b not in cum or a not in cum:
        return None
    return cum[b][i] - cum[a][i]

rowspct = []
for f in sorted(glob.glob(os.path.join(OUTDIR, "2026-*_full.csv"))):
    fd = dt.date.fromisoformat(os.path.basename(f)[:10])
    if fd < CAL_SAMPLE_FROM or fd >= FORECAST_DATE:
        continue
    with open(f) as fh:
        rr = list(csv.DictReader(fh))
    scored = []
    for r in rr:
        if r["type"] != "new":
            continue
        hd = dt.date.fromisoformat(r["horizon_date"])
        if hd > ANCHOR_DATE:
            continue
        ad = dt.date.fromisoformat(r["anchor_date"])
        start = ad if r["horizon"] == "+1" else hd - dt.timedelta(days=7)
        i = 0 if r["metric"] == "cases" else 1
        o = obs_new(start, hd, i)
        if o is None:
            continue
        q = [int(r[n]) for n in QNAMES]
        pct = 97.5
        for v, lev in zip(q, QLEV):
            if o <= v:
                pct = lev - 2.5
                break
        scored.append((r["metric"], r["horizon"], o, q, pct))
        rowspct.append((fd, r["metric"], r["horizon"], o, q, pct))
    if scored:
        print("  %s : %d scorable `new` rows, mean percentile %.1f"
              % (fd, len(scored), sum(s[4] for s in scored) / len(scored)))
        for s in scored:
            print("        %-6s %s  observed %4d   median %4d   pct ~%.0f"
                  % (s[0], s[1], s[2], s[3][9], s[4]))

# The 2026-11-10 run's +1 horizon (2026-11-15) is one day past the series.
# Seven of its eight days are observable, so it is scored pro rata (x 7/8).
prev = os.path.join(OUTDIR, "2026-11-10_full.csv")
print("\n  Partial score of the 2026-11-10 run's +1 row (8-day window 11-08..11-15,")
print("  seven days observed; published quantiles scaled by 7/8):")
with open(prev) as fh:
    for r in csv.DictReader(fh):
        if r["type"] != "new" or r["horizon"] != "+1":
            continue
        i = 0 if r["metric"] == "cases" else 1
        o = obs_new(dt.date(2026, 11, 7), ANCHOR_DATE, i)
        q = [int(r[n]) * 7.0 / 8.0 for n in QNAMES]
        pct = 97.5
        for v, lev in zip(q, QLEV):
            if o <= v:
                pct = lev - 2.5
                break
        print("        %-6s observed(7 d) %4d   pro-rata median %6.1f   pct ~%.0f"
              % (r["metric"], o, q[9], pct))

n = len(rowspct)
print("\n  Coverage across %d fully scorable `new` rows from runs %s onward:" % (n, CAL_SAMPLE_FROM))
print("        band   covered/n   empirical   implied width factor")
facs = []
import statistics
# A band whose empirical coverage is E instead of its nominal N implies, under a
# Gaussian predictive shape, that the published half-width should be multiplied by
# z(N) / z(E).  100 % coverage is clipped to (n - 0.5)/n so the inversion is finite.
ND_ = statistics.NormalDist()
for band in (10, 20, 30, 40, 50, 60, 70, 80, 90):
    lo = QNAMES.index("lo%d" % band); hi = QNAMES.index("hi%d" % band)
    cov = sum(1 for r in rowspct if r[4][lo] <= r[3] <= r[4][hi])
    emp = cov / float(n)
    emp_c = min(max(emp, 0.5 / n), (n - 0.5) / n)
    fac = ND_.inv_cdf(0.5 + band / 200.0) / ND_.inv_cdf(0.5 + emp_c / 2.0)
    print("        %2d %%   %3d / %-3d     %6.1f %%        %.3f" % (band, cov, n, 100 * emp, fac))
    if band in (50, 90):
        facs.append(fac)
RAW_CAL = sum(facs) / len(facs)
CAL = max(CAL_LO, min(CAL_HI, 1.0 + CAL_APPLY * (RAW_CAL - 1.0)))
print("  raw width factor from the 50 %% and 90 %% bands = %.4f ; CAL_APPLY = %.2f"
      % (RAW_CAL, CAL_APPLY))
print("  -> CAL = 1 + %.2f x (%.4f - 1) = %.4f   (clamped to [%.2f, %.2f])"
      % (CAL_APPLY, RAW_CAL, CAL, CAL_LO, CAL_HI))

# ==========================================================================
# G.  Monte-Carlo - one joint predictive distribution over the four windows
# ==========================================================================
hr("G.  MONTE-CARLO  (%d paths, seed %d)" % (N_PATHS, SEED))

rng = random.Random(SEED)
gauss, uni, gam = rng.gauss, rng.random, rng.gammavariate

NC = [[0.0] * 4 for _ in range(N_PATHS)]
ND = [[0.0] * 4 for _ in range(N_PATHS)]
WIN = [0] * 30
for i, (a, b) in enumerate(SPANS):
    for d in range(a, b + 1):
        WIN[d] = i
SPAN_LEN = [b - a + 1 for a, b in SPANS]
REAL_PREV = [daily[ANCHOR_DATE + dt.timedelta(days=d - 7)][0] for d in range(0, 8)]

for p in range(N_PATHS):
    off = gauss(0.0, SD_OFFSET)
    u = math.exp(off / 7.0)
    r = uni()
    greg = G_CONTROL if r < P_CONTROL else (G_EXPANSION if r < P_CONTROL + P_EXPANSION else 0.0)
    v = math.exp(greg / 7.0)
    rw = 0.0
    lev = []
    for w in range(4):
        rw += gauss(0.0, SD_RW)
        lev.append(math.exp(rw + gauss(0.0, SD_REPORT)))
    psi_p = PSI0 * math.exp(gauss(0.0, PSI_SPREAD))
    pw = 0.0
    psil = []
    for w in range(4):
        pw += gauss(0.0, PSI_WALK)
        psil.append(math.exp(pw))
    lam = [0.0] * 30
    cs = [0.0, 0.0, 0.0, 0.0]
    ds = [0.0, 0.0, 0.0, 0.0]
    ud = u
    vd = 1.0
    for d in range(1, 30):
        if d > 8:
            vd *= v
        w = WIN[d]
        l = LAM[d] * ud * vd * lev[w]
        lam[d] = l
        cs[w] += l
        lg = lam[d - 7] if d - 7 >= 1 else REAL_PREV[d]
        psi = psi_p * math.exp(drift * d / 7.0) * psil[w]
        if psi < PSI_FLOOR:
            psi = PSI_FLOOR
        elif psi > PSI_CEIL:
            psi = PSI_CEIL
        ds[w] += psi * (PSI_LAG_W * l + (1 - PSI_LAG_W) * lg)
        ud *= u
    harm_w = -1
    harm_v = 0.0
    if uni() < P_HARMONISATION:
        harm_w = WIN[1 + int(uni() * 29)]
        harm_v = HARM_DEATHS_MEDIAN * math.exp(gauss(0.0, HARM_LOGSD))
    for w in range(4):
        mc = cs[w]
        md = ds[w]
        if uni() < P_BACKLOG_PER_WEEK * SPAN_LEN[w] / 7.0:
            bl = BACKLOG_MEDIAN * math.exp(gauss(0.0, BACKLOG_LOGSD))
            mc += bl
            md += bl * BACKLOG_DEATH_FRAC
        if w == harm_w:
            md += harm_v
        lc = mc * gam(NB_SIZE_CASES, 1.0 / NB_SIZE_CASES)
        ld = md * gam(NB_SIZE_DEATHS, 1.0 / NB_SIZE_DEATHS)
        NC[p][w] = max(0.0, lc + gauss(0.0, math.sqrt(lc)))
        ND[p][w] = max(0.0, ld + gauss(0.0, math.sqrt(ld)))

print("  paths drawn.  Dependence between horizons:")
print("    - a persistent per-path rate offset (SD_OFFSET %.3f) entering as offset x d/7" % SD_OFFSET)
print("    - an undamped random walk on the log level, one fresh step per window (SD_RW %.3f)" % SD_RW)
print("    - a regime shift drawn once per path and switched on from +2 (P %.2f / %.2f at +-%.3f)"
      % (P_CONTROL, P_EXPANSION, G_CONTROL))
print("    - a per-window publication shock (SD_REPORT %.3f) and gamma-Poisson noise" % SD_REPORT)
print("    - psi' shocks: one persistent per path (%.3f) plus a fresh step per window (%.3f)"
      % (PSI_SPREAD, PSI_WALK))
print("    - the backlog event, drawn independently per window; the harmonisation event,")
print("      drawn once per path and landing in exactly one window")

# ==========================================================================
# H.  Quantiles, recalibration, CSV
# ==========================================================================
hr("H.  QUANTILES AND OUTPUT")

def quant(sv, q):
    n = len(sv)
    x = q * (n - 1)
    lo = int(math.floor(x)); hi = min(lo + 1, n - 1)
    return sv[lo] + (x - lo) * (sv[hi] - sv[lo])

def qrow(vals):
    sv = sorted(vals)
    med = quant(sv, 0.5)
    out = []
    for lev in QLEV:
        v = quant(sv, lev / 100.0)
        out.append(med + CAL * (v - med))
    out[9] = med
    return out

CUMC = [[0.0] * 4 for _ in range(N_PATHS)]
CUMD = [[0.0] * 4 for _ in range(N_PATHS)]
for p in range(N_PATHS):
    tc = td = 0.0
    for w in range(4):
        tc += NC[p][w]; td += ND[p][w]
        CUMC[p][w] = ANCHOR_CASES + tc
        CUMD[p][w] = ANCHOR_DEATHS + td

RES = {}
for metric, NEW, CUMA, anchor in (("cases", NC, CUMC, ANCHOR_CASES),
                                  ("deaths", ND, CUMD, ANCHOR_DEATHS)):
    for w in range(4):
        RES[(metric, "new", w)] = qrow([NEW[p][w] for p in range(N_PATHS)])
        RES[(metric, "cumulative", w)] = qrow([CUMA[p][w] for p in range(N_PATHS)])
    # +1 identity: cumulative = anchor + new at EVERY quantile
    RES[(metric, "cumulative", 0)] = [anchor + v for v in RES[(metric, "new", 0)]]

def finish(vals, floor=0):
    out = [int(round(v)) for v in vals]
    for i in range(1, len(out)):
        if out[i] < out[i - 1]:
            out[i] = out[i - 1]
    return [max(floor, v) for v in out]

FINAL = {}
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    for w in range(4):
        FINAL[(metric, "new", w)] = finish(RES[(metric, "new", w)], 0)
    for w in range(4):
        FINAL[(metric, "cumulative", w)] = finish(RES[(metric, "cumulative", w)], anchor)
    # restore the +1 identity exactly after rounding
    FINAL[(metric, "cumulative", 0)] = [anchor + v for v in FINAL[(metric, "new", 0)]]
    # non-decreasing across horizons at every quantile
    for w in range(1, 4):
        prevq = FINAL[(metric, "cumulative", w - 1)]
        cq = FINAL[(metric, "cumulative", w)]
        FINAL[(metric, "cumulative", w)] = [max(a, b) for a, b in zip(prevq, cq)]

base = os.path.join(OUTDIR, "%s_full.csv" % FORECAST_DATE)
path = base
k = 2
while (not NO_WRITE) and os.path.exists(path):
    path = base[:-4] + "_v%d.csv" % k
    k += 1

lines = [HEADER]
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for w in range(4):
            q = FINAL[(metric, typ, w)]
            lines.append(",".join([str(FORECAST_DATE), str(ANCHOR_DATE),
                                   str((HORIZONS[w] - ANCHOR_DATE).days), "DRC",
                                   metric, typ, "+%d" % (w + 1), str(HORIZONS[w])]
                                  + [str(v) for v in q]))
if NO_WRITE:
    print("  --no-write: CSV not written" + (("  overrides: " + ", ".join(
        "%s=%g" % kv for kv in sorted(_OVERRIDES.items()))) if _OVERRIDES else ""))
else:
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("  written: %s" % path)
print("\n  Median trajectory")
print("    horizon  date         days   new cases   cum cases   new deaths   cum deaths")
for w in range(4):
    print("    +%d       %s     %2d     %7d     %7d      %7d      %7d"
          % (w + 1, HORIZONS[w], (HORIZONS[w] - ANCHOR_DATE).days,
             FINAL[("cases", "new", w)][9], FINAL[("cases", "cumulative", w)][9],
             FINAL[("deaths", "new", w)][9], FINAL[("deaths", "cumulative", w)][9]))
print("\n  90 % intervals")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        print("    %-6s %-10s " % (metric, typ) + "   ".join(
            "+%d %d-%d" % (w + 1, FINAL[(metric, typ, w)][0], FINAL[(metric, typ, w)][18])
            for w in range(4)))
cfr = FINAL[("deaths", "cumulative", 3)][9] / float(FINAL[("cases", "cumulative", 3)][9])
print("\n  implied cumulative reported CFR at +4: %.2f %% (anchor %.2f %%)"
      % (100 * cfr, 100.0 * ANCHOR_DEATHS / ANCHOR_CASES))
print("  VARIANT | newC+1 %d | newC+2 %d | newC+4 %d | cumC+4 %d | newD+1 %d (hi90 %d) "
      "| newD+4 %d | cumD+4 %d (hi90 %d) | G_CEN %+.5f | L0 %.1f | PSI0 %.4f | CAL %.4f"
      % (FINAL[("cases", "new", 0)][9], FINAL[("cases", "new", 1)][9],
         FINAL[("cases", "new", 3)][9], FINAL[("cases", "cumulative", 3)][9],
         FINAL[("deaths", "new", 0)][9], FINAL[("deaths", "new", 0)][18],
         FINAL[("deaths", "new", 3)][9], FINAL[("deaths", "cumulative", 3)][9],
         FINAL[("deaths", "cumulative", 3)][18], G_CEN, L0, PSI0, CAL))

# ==========================================================================
# I.  Self-checks
# ==========================================================================
hr("I.  SELF-CHECKS")

rr = [l.split(",") for l in lines]
check(rr[0] == HEADER.split(","), "header matches exactly")
if not NO_WRITE:
    with open(path) as fh:
        disk = list(csv.reader(fh))
    check(disk == rr, "file on disk matches the rows just built")
check(len(rr) == 17, "16 data rows (got %d)" % (len(rr) - 1))
seen = set()
for r in rr[1:]:
    q = [int(x) for x in r[8:]]
    check(all(a <= b for a, b in zip(q, q[1:])), "ordering holds in %s %s %s" % (r[4], r[5], r[6]))
    check(all(v >= 0 for v in q), "all non-negative in %s %s %s" % (r[4], r[5], r[6]))
    seen.add((r[4], r[5], r[6]))
    w = int(r[6][1:]) - 1
    check(int(r[2]) == (HORIZONS[w] - ANCHOR_DATE).days, "days_from_anchor on %s" % r[6])
    check(r[3] == "DRC", "country is DRC")
check(len(seen) == 16, "16 distinct metric x type x horizon combinations")
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATHS)):
    n1 = FINAL[(metric, "new", 0)]
    c1 = FINAL[(metric, "cumulative", 0)]
    check(all(a + x == y for x, y in zip(n1, c1) for a in [anchor]),
          "+1 cumulative = anchor + +1 new at every quantile (%s)" % metric)
    for w in range(4):
        check(all(v >= anchor for v in FINAL[(metric, "cumulative", w)]),
              "cumulative >= anchor at +%d (%s)" % (w + 1, metric))
        if w:
            check(all(a <= b for a, b in zip(FINAL[(metric, "cumulative", w - 1)],
                                             FINAL[(metric, "cumulative", w)])),
                  "cumulative non-decreasing %d->%d (%s)" % (w, w + 1, metric))
check(SPAN_LEN == [8, 7, 7, 7], "new covers 8 days at +1 and 7 days at +2..+4")
check((HORIZONS[0] - ANCHOR_DATE).days == 8, "+1 bridging interval is 8 days")
for i in range(1, 4):
    check((HORIZONS[i] - HORIZONS[i - 1]).days == 7, "horizon spacing is 7 days")
    check(HORIZONS[i].weekday() == 6, "horizon %s is a Sunday" % HORIZONS[i])
check(HORIZONS[0].weekday() == 6 and HORIZONS[0] > FORECAST_DATE, "+1 is the first Sunday after forecast_date")

print("\n  %d checks run, %d failed." % (N_CHECKS[0], len(FAIL)))
if FAIL:
    for m in FAIL:
        print("   FAILED: " + m)
    sys.exit(1)
print("  ALL SELF-CHECKS PASSED")
print("\nCSV: %s" % path)
