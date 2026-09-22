#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change model  --  2026 Bundibugyo (BDBV) Ebola outbreak
=============================================================================

forecast_date 2026-09-22 (Tuesday)
anchor_date   2026-09-19 (Saturday)  -- last COMPLETE Sunday..Saturday reporting week
horizons      +1..+4 = 2026-09-27, 2026-10-04, 2026-10-11, 2026-10-18 (Sundays)

WHAT THIS ESTIMATES
-------------------
The probability that the SHAPE of the reported curve changes -- a regime
classification -- NOT a case or death count, not spillover, not
under-ascertainment.  Each horizon is a POINT-IN-TIME SNAPSHOT: the regime AT
horizon_date versus the current (anchor) trajectory extrapolated to that date,
NOT a cumulative "has a change emerged by +k".  Probabilities are therefore not
forced monotone across +1 -> +4: a transient change may revert.

Regimes (mutually exclusive, exhaustive), classified by the NET change at the
horizon endpoint versus now:
    continued_trend  -- the current growth / decline regime persists
    reacceleration   -- a substantial upward change
    plateau          -- net near-zero change; levelled off relative to now
    peak_decline     -- a clear peak followed by sustained decline
and the aggregate  any_substantial_change = plateau + peak_decline + reacceleration.

DATA DISCIPLINE
---------------
Every outbreak figure used here is read at run time out of this repository:

    data/processed/DRC_numerical_data_daily.csv       national cumulative series
    data/spread-summaries/spread_summary.json         INSP SitRep daily numbers,
                                                      provincial splits, country status
    data/npi-summaries/npi_summary.json               per-province laboratory
                                                      positives vs samples analysed
    data/context-summaries/context_summary.json       alerts / contact follow-up
    data/pharma-summaries/pharma_summary.json         CTE beds, ERVEBO / SAGE
    data/processed/uganda/*                           Uganda dashboard (frozen)

No outbreak figure is hard-coded from memory and no current-outbreak figure is
taken from the web.  Web sources supply METHOD and PARAMETERS only, and each is
cited at the point of use (all accessed 2026-09-22):

  Cori A, Ferguson NM, Fraser C, Cauchemez S.  A new framework and software to
    estimate time-varying reproduction numbers during epidemics.  Am J Epidemiol
    2013;178:1505-12.   https://pubmed.ncbi.nlm.nih.gov/24043437/
    -> instantaneous Rt, 7-day sliding window, Gamma(a=1, b=5) prior, w_0 = 0.
  WHO Ebola Response Team.  Ebola virus disease in West Africa -- the first 9
    months of the epidemic and forward projections.  N Engl J Med
    2014;371:1481-95.   https://pubmed.ncbi.nlm.nih.gov/25244186/
    -> "The estimated mean (+/-SD) serial interval was 15.3+/-9.3 days"
       => generation-interval Gamma(mean 15.3 d, sd 9.3 d).
  Wallinga J, Lipsitch M.  How generation intervals shape the relationship
    between growth rates and reproductive numbers.  Proc R Soc B 2007;274:599-604.
    https://pubmed.ncbi.nlm.nih.gov/17476782/
    -> R = (1 + r/b)^a  for a gamma generation interval; used in both directions.
  Parag KV, Donnelly CA.  Fundamental limits on inferring epidemic resurgence in
    real time using effective reproduction numbers.  PLoS Comput Biol
    2022;18(4):e1010004.
    https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004
    -> "resurgence cannot be reliably detected without significant delays of the
       order of the generation time of the disease", whereas suppression "may be
       ascertained 5-10 times faster".  This detection ASYMMETRY is why a
       down-turn already visible in the data is treated as more resolvable at +1
       than an up-turn would be.
  Viboud C, Simonsen L, Chowell G.  A generalized-growth model to characterize
    the early ascending phase of infectious disease outbreaks.  Epidemics
    2016;15:27-37.   https://pubmed.ncbi.nlm.nih.gov/27266847/
    -> district-level EVD epidemics are SUB-exponential (mean deceleration
       p = 0.59, range 0.14-0.97) => component growth rates are given
       MEAN-REVERTING AR(1) dynamics rather than extrapolated.
  Chowell G, Viboud C, Hyman JM, Simonsen L.  The Western Africa EVD epidemic
    exhibits both global exponential and local polynomial growth rates.  PLOS
    Curr Outbreaks 2015.   https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/
    -> licence to model the national curve as a sum of ASYNCHRONOUS provincial
       components rather than one homogeneous epidemic.
  Roosa K, Tariq A, Yan P, Hyman JM, Chowell G.  Multi-model forecasts of the
    ongoing Ebola epidemic in the Democratic Republic of Congo, March-October
    2019.  J R Soc Interface 2020;17:20200447.
    https://royalsocietypublishing.org/rsif/article/17/169/20200447/
    -> seven growth models fitted in real time to the 2018-20 North Kivu
       epidemic; forecast error in exactly this setting (conflict-affected
       Kivu, disrupted surveillance) is asymmetric to the UPSIDE.

Run:   python3 forecasts/turning_points/2026-09-22_turning_point_model.py
Writes forecasts/turning_points/2026-09-22_full.csv  (40 rows, DRC only).
"""

import csv
import datetime as dt
import json
import math
import os
import re
import sys

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORECAST_DATE = dt.date(2026, 9, 22)
N_SIM = 200_000
SEED = 20260922

D = dt.date.fromisoformat
MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5,
          "June": 6, "July": 7, "August": 8, "September": 9, "October": 10,
          "November": 11, "December": 12}


def banner(s):
    print()
    print("=" * 78)
    print(s)
    print("=" * 78)


def path(*p):
    return os.path.join(REPO, *p)


def load_json(rel):
    with open(path(*rel.split("/")), encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# 1.  NATIONAL SERIES  --  data/processed/DRC_numerical_data_daily.csv
# ---------------------------------------------------------------------------
def load_csv_series():
    cc, dd = {}, {}
    with open(path("data", "processed", "DRC_numerical_data_daily.csv"),
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            d = D(row["date"])
            if row["national_cumulative_confirmed_cases"]:
                cc[d] = int(row["national_cumulative_confirmed_cases"])
            if row["national_cumulative_confirmed_deaths"]:
                dd[d] = int(row["national_cumulative_confirmed_deaths"])
    return cc, dd


# ---------------------------------------------------------------------------
# 2.  INSP SITREP DAILY NUMBERS  --  data/spread-summaries/spread_summary.json
# ---------------------------------------------------------------------------
# The national country record narrates every SitRep: reporting day, new confirmed
# cases, the community-swab / intra-CTE death split, the cumulative totals and
# the provincial split of the day's new cases.  Parsing it gives (a) an
# independent check on the CSV and (b) one extra reporting day beyond the CSV
# tail, which is what completes the anchor week.
def parse_insp_daily():
    recs = load_json("data/spread-summaries/spread_summary.json")
    nat = next(r for r in recs
               if r.get("location_level") == "country" and r.get("country") == "DRC")
    txt = nat["spread_description"]
    out = {}
    for part in re.split(r"(?=INSP(?:'s)? situation report N°)", txt):
        m = re.search(r"reporting day of (\d{1,2}) (\w+) 2026", part)
        if not m:
            continue
        day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1)))
        rec = {}
        g = re.search(r"records ([\d,]+) new confirmed cases", part)
        if g:
            rec["new_cases"] = int(g.group(1).replace(",", ""))
        g = re.search(r"cumulative(?: national)? total (?:to|of) ([\d,]+) confirmed "
                      r"cases and ([\d,]+) confirmed deaths", part)
        if g:
            rec["cum_cases"] = int(g.group(1).replace(",", ""))
            rec["cum_deaths"] = int(g.group(2).replace(",", ""))
        g = re.search(r"including ([\d,]+) community deaths", part)
        if g:
            rec["community_deaths"] = int(g.group(1).replace(",", ""))
        g = re.search(r"([\d,]+) confirmed intra-CTE deaths", part)
        if g:
            rec["cte_deaths"] = int(g.group(1).replace(",", ""))
        g = re.search(r"notified in ([^;.]{0,280})", part)
        if g:
            prov = {}
            for pn, val in re.findall(
                    r"(Ituri|North Kivu|Nord-Kivu|Haut-Uélé|Haut-Uele|"
                    r"Tshopo|Bas-Uélé|Bas Uélé|Bas-Uele|"
                    r"South Kivu|Sud Ubangi|Sud-Ubangi)\s*\((\d+)\)", g.group(1)):
                pn = (pn.replace("Nord-Kivu", "North Kivu")
                        .replace("Haut-Uele", "Haut-Uélé")
                        .replace("Bas Uélé", "Bas-Uélé")
                        .replace("Bas-Uele", "Bas-Uélé")
                        .replace("Sud-Ubangi", "Sud Ubangi"))
                prov[pn] = int(val)
            if prov:
                rec["prov"] = prov
        out[day] = rec
    return out


# ---------------------------------------------------------------------------
# 3.  PER-PROVINCE LABORATORY POSITIVES vs SAMPLES  --  npi_summary.json
# ---------------------------------------------------------------------------
# The decisive confounder test: surveillance EFFORT against YIELD.  A fall in
# reported cases driven by fewer samples at rising positivity is an
# ascertainment artifact; a fall at falling positivity on undiminished sampling
# is transmission.
def parse_lab():
    recs = load_json("data/npi-summaries/npi_summary.json")
    best, nhits = None, 0
    for r in recs:
        t = r.get("npi_description", "")
        h = len(re.findall(r"samples (?:received and )?analysed|samples were analysed", t))
        if h > nhits:
            best, nhits = t, h
    lab = {}
    for sent in re.split(r"(?<=\.)\s+(?=INSP reported|Africa CDC reported|WHO reported)",
                         best):
        m = re.search(r"on (\d{1,2}) (\w+) 2026", sent)
        if not m:
            continue
        day = dt.date(2026, MONTHS[m.group(2)], int(m.group(1)))
        # everything AFTER the date, so the year cannot be read as a count
        body = sent[m.end():]
        rows = {}
        # "<n> [new] samples ... in|for <Prov> (<k> positive ...)"
        for mm in re.finditer(r"(%s)\s+(?:new\s+)?(?:[^,;.()]{0,60}?\s)?(?:in|for)\s+"
                              r"(?:the\s+)?(%s)\s*\((%s)\s+positive" % (NUM, PRE, NUM),
                              body):
            rows.setdefault(_prov(mm.group(2)), (_num(mm.group(3)), _num(mm.group(1))))
        # Africa CDC: "<Prov> <k> of <n> samples"
        for mm in re.finditer(r"(%s)\s+(%s)\s+of\s+(%s)" % (PRE, NUM, NUM), body):
            rows.setdefault(_prov(mm.group(1)), (_num(mm.group(2)), _num(mm.group(3))))
        # "<Prov> recorded <k> new positive results ... among <n> samples"
        for mm in re.finditer(r"(%s)\s+(?:recorded\s+)?(%s)[^.;]{0,80}?among\s+(%s)\s+"
                              r"(?:new\s+)?samples" % (PRE, NUM, NUM), body):
            rows.setdefault(_prov(mm.group(1)), (_num(mm.group(2)), _num(mm.group(3))))
        if rows:
            lab.setdefault(day, {}).update(rows)
    return lab


NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
                "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
                "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
                "twenty": 20}
PROV_NAMES = ["Ituri", "North Kivu", "Nord-Kivu", "Haut-Uele", "Haut-U\u00e9l\u00e9",
              "Tshopo", "Bas-Uele", "Bas-U\u00e9l\u00e9", "South Kivu",
              "Sud Ubangi", "Sud-Ubangi"]
PRE = "(?:%s)" % "|".join(re.escape(p) for p in PROV_NAMES)
NUM = r"(?:\d[\d\s,]*|%s)" % "|".join(NUMBER_WORDS)


def _prov(p):
    return (p.replace("Nord-Kivu", "North Kivu")
             .replace("Haut-Uele", "Haut-U\u00e9l\u00e9")
             .replace("Bas-Uele", "Bas-U\u00e9l\u00e9")
             .replace("Sud-Ubangi", "Sud Ubangi"))


def _num(s):
    t = s.strip().lower()
    if t in NUMBER_WORDS:
        return NUMBER_WORDS[t]
    return int(re.sub(r"[^\d]", "", t))




# ---------------------------------------------------------------------------
# 4.  GENERATION INTERVAL, Rt, GROWTH RATES
# ---------------------------------------------------------------------------
# WHO Ebola Response Team, NEJM 2014: serial interval mean 15.3 d, sd 9.3 d.
GI_MEAN, GI_SD = 15.3, 9.3
GI_SHAPE = (GI_MEAN / GI_SD) ** 2          # a
GI_SCALE = GI_SD ** 2 / GI_MEAN            # b


def _gammainc(x, k, th):
    """Regularised lower incomplete gamma P(k, x/th) -- no scipy dependency."""
    if x <= 0:
        return 0.0
    a, xx = k, x / th
    if xx < a + 1.0:
        ap, s, term = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1.0
            term *= xx / ap
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
    b, c, d = xx + 1.0 - a, 1e300, 1.0 / (xx + 1.0 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return 1.0 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h


def si_weights(nmax=70):
    """Discretised generation interval, w_0 = 0 (Cori et al. 2013)."""
    w = [0.0]
    for s in range(1, nmax + 1):
        w.append(_gammainc(s + 0.5, GI_SHAPE, GI_SCALE)
                 - _gammainc(s - 0.5, GI_SHAPE, GI_SCALE))
    w = np.array(w)
    return w / w.sum()


W = si_weights()


def cori_rt(inc, tau=7, a=1.0, b=5.0):
    """Instantaneous Rt, Cori et al. 2013, Gamma(a=1, b=5) prior, tau-day window."""
    n = len(inc)
    R = np.full(n, np.nan)
    lo = np.full(n, np.nan)
    hi = np.full(n, np.nan)
    for t in range(n):
        if t < tau:
            continue
        I = inc[t - tau + 1:t + 1].sum()
        L = 0.0
        for u in range(t - tau + 1, t + 1):
            kmax = min(len(W) - 1, u)
            L += float(np.dot(W[1:kmax + 1], inc[u - 1::-1][:kmax]))
        if L <= 0:
            continue
        pa, pb = a + I, 1.0 / (1.0 / b + L)
        R[t] = pa * pb
        sd = math.sqrt(pa) * pb
        lo[t], hi[t] = R[t] - 1.96 * sd, R[t] + 1.96 * sd
    return R, lo, hi


def R_from_r(r_daily):
    """Wallinga & Lipsitch 2007, gamma generation interval."""
    return (1.0 + r_daily * GI_SCALE) ** GI_SHAPE


def r_from_R(R):
    """Inverse of the above: daily growth rate implied by R."""
    return (R ** (1.0 / GI_SHAPE) - 1.0) / GI_SCALE


def loglin(series, end, win):
    """Log-linear growth rate (per day) over the `win` days ending at `end`."""
    xs, ys = [], []
    for j in range(win):
        d = end - dt.timedelta(j)
        v = series.get(d)
        if v and v > 0:
            xs.append(-j)
            ys.append(math.log(v))
    xs, ys = np.array(xs, float), np.array(ys, float)
    A = np.vstack([xs, np.ones_like(xs)]).T
    coef, *_ = np.linalg.lstsq(A, ys, rcond=None)
    resid = ys - A @ coef
    s2 = resid @ resid / max(len(xs) - 2, 1)
    cov = s2 * np.linalg.inv(A.T @ A)
    return coef[0], math.sqrt(cov[0, 0])


def chow_scan(inc_by_day, end, span=35, minseg=7):
    """Chow break scan on log daily incidence: the break date maximising F."""
    days = [end - dt.timedelta(j) for j in range(span - 1, -1, -1)]
    xy = [(i, math.log(inc_by_day[d])) for i, d in enumerate(days)
          if inc_by_day.get(d, 0) > 0]
    if len(xy) < 2 * minseg + 2:
        return None
    x = np.array([p[0] for p in xy], float)
    y = np.array([p[1] for p in xy], float)

    def ssr(xx, yy):
        A = np.vstack([xx, np.ones_like(xx)]).T
        c, *_ = np.linalg.lstsq(A, yy, rcond=None)
        r = yy - A @ c
        return float(r @ r), c

    s_all, _ = ssr(x, y)
    best = None
    for k in range(minseg, len(x) - minseg):
        s1, c1 = ssr(x[:k], y[:k])
        s2, c2 = ssr(x[k:], y[k:])
        dof = len(x) - 4
        if dof <= 0 or (s1 + s2) <= 0:
            continue
        F = ((s_all - (s1 + s2)) / 2.0) / ((s1 + s2) / dof)
        if best is None or F > best[0]:
            best = (F, days[int(x[k])], c1[0] * 7.0, c2[0] * 7.0)
    return best


# ---------------------------------------------------------------------------
# 5.  MAIN ANALYSIS
# ---------------------------------------------------------------------------
def main():
    banner("0.  COUNTRY SCOPE  (spread_summary.json country records)")
    spread = load_json("data/spread-summaries/spread_summary.json")
    with open(path("data", "processed", "uganda",
                   "numerical_data_uganda_cases.csv"), encoding="utf-8") as fh:
        ug = list(csv.DictReader(fh))
    ug_last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
    ug_end = max(r["date"] for r in ug)
    ug_cum = max(int(r["cumulative_confirmed_cases"]) for r in ug)

    included = []
    for r in spread:
        if r.get("location_level") != "country":
            continue
        c, st, last = r["location"], r.get("status"), r.get("last_confirmed_case_date")
        if c == "DRC":
            included.append(c)
            print(f"  DRC       INCLUDED   status={st}  last confirmed case {last}")
        elif c == "Uganda":
            print(f"  Uganda    EXCLUDED   status={st}  last confirmed case {last}")
            print("            Ministry of Health declared the outbreak OVER on "
                  "2026-07-28 (Africa CDC briefs, spread_summary.json).")
            print(f"            In-repo dashboard: 0 new confirmed cases every day "
                  f"from {ug_last_case} to its last update {ug_end}; cumulative "
                  f"frozen at {ug_cum}; 0 current admissions, 0 active contacts.")
            print("            Formally CLOSED -> not an affected country; there is "
                  "no live curve whose shape could change.")
        elif c == "France":
            print(f"  France    EXCLUDED   status={st}  single imported case "
                  f"({last}), no local transmission.")
        elif c == "Germany":
            print(f"  Germany   EXCLUDED   status={st}  single imported MEDEVAC "
                  "case, no local transmission, no onset/confirmation date.")
    print(f"\n  -> countries forecast: {included}  "
          f"({len(included)} x 2 metrics x 5 events x 4 horizons = "
          f"{len(included) * 40} rows)")

    # ---- series ----------------------------------------------------------
    banner("1.  NATIONAL SERIES AND SOURCE RECONCILIATION")
    cc, dd = load_csv_series()
    insp = parse_insp_daily()
    csv_last = max(cc)
    print(f"  CSV tail            : {csv_last}  {cc[csv_last]} cases / "
          f"{dd[csv_last]} deaths")

    # Route 1: CSV cumulative increments vs INSP "new confirmed cases".
    # Route 2: CSV death increments vs INSP community-swab + intra-CTE deaths.
    days = sorted(cc)
    mm_c = mm_d = checked = 0
    for a, b in zip(days, days[1:]):
        if (b - a).days != 1 or b < D("2026-08-23"):
            continue
        rec = insp.get(b, {})
        if "new_cases" in rec:
            checked += 1
            if cc[b] - cc[a] != rec["new_cases"]:
                mm_c += 1
                print(f"    case mismatch {b}: CSV +{cc[b]-cc[a]} vs INSP "
                      f"{rec['new_cases']}")
        if "community_deaths" in rec and "cte_deaths" in rec and b in dd and a in dd:
            tot = rec["community_deaths"] + rec["cte_deaths"]
            if dd[b] - dd[a] != tot:
                mm_d += 1
                print(f"    death mismatch {b}: CSV +{dd[b]-dd[a]} vs INSP "
                      f"{rec['community_deaths']}+{rec['cte_deaths']}={tot}")
    print(f"  reconciliation 2026-08-23..{csv_last}: {checked} reporting days "
          f"checked, {mm_c} case mismatches, {mm_d} death mismatches")

    # Extend by the one SitRep day published beyond the CSV tail.  Same source
    # (INSP daily SitRep) as the CSV itself -- no WHO-weekly / daily mixing.
    for day in sorted(insp):
        rec = insp[day]
        if day > csv_last and "cum_cases" in rec:
            cc[day], dd[day] = rec["cum_cases"], rec["cum_deaths"]
            print(f"  extended with INSP SitRep {day}: {rec['cum_cases']} / "
                  f"{rec['cum_deaths']}  (spread_summary.json)")

    anchor_date = max(cc)
    assert anchor_date.weekday() == 5, "anchor must close a Sun..Sat week"
    anchor_cum_c, anchor_cum_d = cc[anchor_date], dd[anchor_date]

    # daily incidence (gaps spread evenly across the missing days)
    def daily(m):
        ds = sorted(m)
        out = {}
        for a, b in zip(ds, ds[1:]):
            n = (b - a).days
            v = (m[b] - m[a]) / n
            for j in range(n):
                out[a + dt.timedelta(j + 1)] = v
        return out

    inc_c, inc_d = daily(cc), daily(dd)

    # ---- weekly Sunday..Saturday ----------------------------------------
    banner("2.  WEEKLY (SUNDAY..SATURDAY) TOTALS AND WEEK-OVER-WEEK RATIOS")

    def weekly(m, end, n=9):
        out, e = [], end
        for _ in range(n):
            s = e - dt.timedelta(7)
            out.append((s + dt.timedelta(1), e,
                        (m[e] - m[s]) if (s in m and e in m) else None))
            e = s
        out.reverse()
        return out

    wc = weekly(cc, anchor_date)
    wd = weekly(dd, anchor_date)
    print("   week                    cases  WoW    deaths  WoW")
    lrc, lrd = [], []
    for i in range(len(wc)):
        c, d_ = wc[i][2], wd[i][2]
        rc = c / wc[i - 1][2] if i and c and wc[i - 1][2] else None
        rd = d_ / wd[i - 1][2] if i and d_ and wd[i - 1][2] else None
        if rc:
            lrc.append((wc[i][1], math.log(rc)))
        if rd:
            lrd.append((wd[i][1], math.log(rd)))
        print(f"   {wc[i][0]}..{wc[i][1]}  {str(c).rjust(5)}  "
              f"{(f'{rc:.3f}' if rc else '  -  ')}   {str(d_).rjust(5)}  "
              f"{(f'{rd:.3f}' if rd else '  -  ')}")

    # Reporting-noise band k.  Estimated on CLEAN weeks strictly BEFORE the
    # anchor week, so the band cannot be inflated by the very move it must
    # classify, and excluding the 2026-07-22 harmonisation dump week and its
    # mechanical rebound (both verified verbatim in spread_summary.json).
    dump_weeks = {D("2026-07-25"), D("2026-08-01")}
    clean_c = [v for (e, v) in lrc if e < anchor_date and e not in dump_weeks]
    clean_d = [v for (e, v) in lrd if e < anchor_date and e not in dump_weeks]
    sd_c = float(np.std(clean_c[-7:], ddof=1))
    sd_d = float(np.std(clean_d[-7:], ddof=1))
    K_CASES = round(math.ceil(sd_c * 100) / 100 + 0.01, 2)
    K_DEATHS = round(math.ceil(sd_d * 100) / 100 + 0.01, 2)
    print(f"\n   clean pre-anchor WoW log-ratio sd: cases {sd_c:.4f} "
          f"({len(clean_c[-7:])} weeks), deaths {sd_d:.4f} ({len(clean_d[-7:])})")
    print(f"   -> operational noise bands  k_cases={K_CASES}  k_deaths={K_DEATHS}")

    wk_c = [w[2] for w in wc if w[2]]
    wk_d = [w[2] for w in wd if w[2]]

    # ---- growth panel ----------------------------------------------------
    banner("3.  GROWTH / Rt PANEL AT THE ANCHOR")
    inc_arr_c = np.array([inc_c[d] for d in sorted(inc_c)])
    inc_arr_d = np.array([inc_d[d] for d in sorted(inc_d)])
    dc = sorted(inc_c)
    Rc, Rc_lo, Rc_hi = cori_rt(inc_arr_c)
    Rd, Rd_lo, Rd_hi = cori_rt(inc_arr_d)
    print(f"   Cori Rt (cases,  7-day window, GI Gamma(mean {GI_MEAN}, sd {GI_SD}))")
    for off in (21, 14, 7, 3, 0):
        i = len(dc) - 1 - off
        print(f"     {dc[i]}   Rt = {Rc[i]:.3f}  [{Rc_lo[i]:.3f}, {Rc_hi[i]:.3f}]")
    print(f"   Cori Rt (deaths, same kernel -- a LAGGING proxy, not a true "
          f"renewal process)")
    for off in (14, 7, 0):
        i = len(dc) - 1 - off
        print(f"     {dc[i]}   Rt = {Rd[i]:.3f}  [{Rd_lo[i]:.3f}, {Rd_hi[i]:.3f}]")

    # Sub-critical EXCURSIONS: days whose 95% Rt interval lies entirely below 1.
    # The empirical base rate this forecast works against -- this outbreak has
    # gone sub-critical before and reverted.
    runs, cur = [], None
    for i, day in enumerate(dc):
        sub = (not math.isnan(Rc_hi[i])) and Rc_hi[i] < 1.0
        if sub and cur is None:
            cur = [day, day, Rc[i], day]
        elif sub:
            cur[1] = day
            if Rc[i] < cur[2]:
                cur[2], cur[3] = Rc[i], day
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    print("\n   sub-critical Rt excursions (95% interval entirely below 1)")
    for a, b, rmin, dmin in runs:
        print(f"     {a} .. {b}   minimum Rt {rmin:.3f} on {dmin}")

    print("\n   log-linear growth r on daily incidence ending at the anchor")
    fits = {}
    for win in (10, 14, 21, 28):
        rc, sc = loglin(inc_c, anchor_date, win)
        rd, sdd = loglin(inc_d, anchor_date, win)
        fits[win] = (rc, rd)
        td_c = math.log(2) / rc if abs(rc) > 1e-8 else float("inf")
        td_d = math.log(2) / rd if abs(rd) > 1e-8 else float("inf")
        print(f"     {win:2d} d  cases r={rc:+.5f}/d ({rc*7:+.4f}/wk, se "
              f"{sc*7:.4f})  T2={td_c:+7.1f} d  R={R_from_r(rc):.3f}   |   "
              f"deaths r={rd:+.5f}/d ({rd*7:+.4f}/wk)  T2={td_d:+7.1f} d")

    # weekly-resolution slope (insensitive to within-week reporting lumpiness)
    def wk_slope(vals, n=4):
        v = vals[-n:]
        x = np.arange(len(v), dtype=float)
        y = np.log(np.array(v, float))
        return float(np.polyfit(x, y, 1)[0])

    print(f"\n   weekly-resolution log-linear slope (last 4 weeks): "
          f"cases {wk_slope(wk_c):+.4f}/wk, deaths {wk_slope(wk_d):+.4f}/wk")
    print(f"   weekly-resolution log-linear slope (last 5 weeks): "
          f"cases {wk_slope(wk_c,5):+.4f}/wk, deaths {wk_slope(wk_d,5):+.4f}/wk")

    br = chow_scan(inc_c, anchor_date, span=35)
    if br:
        print(f"\n   Chow break scan on log daily cases (35 d window): break "
              f"{br[1]}, slope {br[2]:+.4f}/wk -> {br[3]:+.4f}/wk, F = {br[0]:.1f}")
    brd = chow_scan(inc_d, anchor_date, span=35)
    if brd:
        print(f"   Chow break scan on log daily deaths: break {brd[1]}, slope "
              f"{brd[2]:+.4f}/wk -> {brd[3]:+.4f}/wk, F = {brd[0]:.1f}")

    # g0 -- the CURRENT regime that `continued_trend` extrapolates.
    # The Rt-implied weekly rate is used: it is the standard current-regime
    # estimator, uses a 7-day window on a ~15-day generation interval, and sits
    # between the (very short-window) 14-day daily fit and the weekly-resolution
    # slope, neither of which alone is defensible here.
    g0_c = r_from_R(float(Rc[-1])) * 7.0
    g0_d = r_from_R(float(Rd[-1])) * 7.0
    print(f"\n   g0 (reference regime, weekly log growth):  cases {g0_c:+.4f}/wk "
          f"(Rt {Rc[-1]:.3f}),  deaths {g0_d:+.4f}/wk (Rt-proxy {Rd[-1]:.3f})")

    # ---- provincial decomposition ---------------------------------------
    banner("4.  PROVINCIAL DECOMPOSITION OF THE LAST WEEKS")
    lab = parse_lab()

    def prov_week(end):
        """Provincial split of a Sun..Sat week.  Days whose SitRep gives no
        split are filled from the per-province laboratory positives (same INSP
        source, identical national totals); any residual is allocated pro rata."""
        agg, covered, miss = {}, 0, []
        for j in range(7):
            day = end - dt.timedelta(j)
            rec = insp.get(day, {})
            split = rec.get("prov")
            if not split and day in lab:
                split = {p: v[0] for p, v in lab[day].items() if v[0] > 0}
            if split:
                for k, v in split.items():
                    agg[k] = agg.get(k, 0) + v
                covered += sum(split.values())
            else:
                miss.append(day)
        total = cc[end] - cc[end - dt.timedelta(7)]
        resid = total - covered
        if resid > 0 and agg:
            s = sum(agg.values())
            for k in agg:
                agg[k] += resid * agg[k] / s
        return agg, total, resid, miss

    prov_weeks = []
    for back in (3, 2, 1, 0):
        end = anchor_date - dt.timedelta(7 * back)
        agg, total, resid, miss = prov_week(end)
        prov_weeks.append((end, agg, total))
        shown = ", ".join(f"{k} {v:.0f}" for k, v in
                          sorted(agg.items(), key=lambda kv: -kv[1]))
        print(f"   week ending {end}  total {total}  [{shown}]"
              + (f"   (unsplit {resid:.0f} allocated pro rata; "
                 f"{len(miss)} day(s) without a split)" if resid else ""))

    print("\n   province-level week-over-week ratios")
    provs = ["Ituri", "North Kivu", "Haut-Uélé"]
    for p in provs:
        vals = [w[1].get(p, 0.0) for w in prov_weeks]
        rs = " ".join(f"{vals[i]/vals[i-1]:.2f}" if i and vals[i - 1] else "  - "
                      for i in range(len(vals)))
        print(f"     {p:<12} {' '.join(f'{v:6.0f}' for v in vals)}   WoW {rs}")
    other = [sum(v for k, v in w[1].items() if k not in provs) for w in prov_weeks]
    print(f"     {'Other':<12} {' '.join(f'{v:6.0f}' for v in other)}")

    # ---- confounder test: effort vs yield --------------------------------
    banner("5.  CONFOUNDER TEST  --  SURVEILLANCE EFFORT AGAINST YIELD")
    print("   per-province laboratory positives / samples analysed "
          "(npi_summary.json)")

    def lab_window(p, start, end):
        pos = smp = nd = 0
        d = start
        while d <= end:
            if d in lab and p in lab[d]:
                pos += lab[d][p][0]
                smp += lab[d][p][1]
                nd += 1
            d += dt.timedelta(1)
        return pos, smp, nd

    windows = [(anchor_date - dt.timedelta(13), anchor_date - dt.timedelta(7)),
               (anchor_date - dt.timedelta(6), anchor_date)]
    effort = {}
    for p in provs:
        line = []
        for (s, e) in windows:
            pos, smp, nd = lab_window(p, s, e)
            pct = 100.0 * pos / smp if smp else float("nan")
            perday = smp / nd if nd else float("nan")
            line.append((s, e, pos, smp, pct, perday, nd))
            effort.setdefault(p, []).append((pct, perday))
        print(f"     {p}")
        for (s, e, pos, smp, pct, perday, nd) in line:
            print(f"        {s}..{e}  {pos:4d} / {smp:5d} = {pct:5.1f}% "
                  f"positivity, {perday:6.1f} samples/day over {nd} reported day(s)")

    # ---- deaths coupling --------------------------------------------------
    banner("6.  CASE-TO-DEATH COUPLING")
    # For a community death confirmed by post-mortem swab the DEATH IS THE
    # DETECTION EVENT, so it enters the case and the death series on the same
    # day; only the intra-CTE fraction lags.  Share read from the anchor week.
    com = cte = 0
    for j in range(7):
        rec = insp.get(anchor_date - dt.timedelta(j), {})
        com += rec.get("community_deaths", 0)
        cte += rec.get("cte_deaths", 0)
    share_same = com / (com + cte)
    print(f"   anchor week community-swab deaths {com}, intra-CTE deaths {cte} "
          f"(total {com+cte}, CSV week {wk_d[-1]})")
    print(f"   -> same-week (community) share {share_same:.3f}; the remaining "
          f"{1-share_same:.3f} is lagged one week")

    rho_hist = []
    for i in range(1, len(wk_c)):
        coupled = share_same * wk_c[i] + (1 - share_same) * wk_c[i - 1]
        rho_hist.append(wk_d[i] / coupled)
    rho_anchor = rho_hist[-1]
    rho_logsd = float(np.std(np.log(rho_hist[-6:]), ddof=1))
    print(f"   weekly rho = deaths / coupled cases: "
          + ", ".join(f"{v:.3f}" for v in rho_hist))
    print(f"   -> rho at the anchor {rho_anchor:.3f}, sd(log rho) over the last "
          f"6 weeks {rho_logsd:.4f}")

    # -----------------------------------------------------------------------
    # 7.  CONFOUNDER LEDGER  (each entry traces to an in-repo record)
    # -----------------------------------------------------------------------
    banner("7.  CONFOUNDER LEDGER")
    for name, direction, ev in CONFOUNDERS:
        print(f"   * {name}\n       direction on the REPORTED curve: {direction}"
              f"\n       {ev}")

    # -----------------------------------------------------------------------
    # 8.  MONTE-CARLO COMPONENT SIMULATION
    # -----------------------------------------------------------------------
    banner("8.  MONTE-CARLO SIMULATION")
    comp0 = {"Ituri": prov_weeks[-1][1].get("Ituri", 0.0),
             "North Kivu": prov_weeks[-1][1].get("North Kivu", 0.0),
             "Haut-Uele": prov_weeks[-1][1].get("Haut-Uélé", 0.0),
             "Other": other[-1]}
    print("   component starting levels (anchor week): "
          + ", ".join(f"{k} {v:.0f}" for k, v in comp0.items()))
    print(f"   n = {N_SIM:,} paths, seed {SEED}")

    C0, cases, deaths = simulate(comp0, wk_c[-2], rho_anchor, rho_logsd,
                                 share_same)
    print(f"   simulated anchor-week level C0 = {C0.mean():.1f} "
          f"(observed {wk_c[-1]})")
    for h in range(4):
        q = np.percentile(cases[:, h], [10, 25, 50, 75, 90])
        qd = np.percentile(deaths[:, h], [10, 50, 90])
        print(f"     +{h+1} cases  p10 {q[0]:6.0f}  p25 {q[1]:6.0f}  med "
              f"{q[2]:6.0f}  p75 {q[3]:6.0f}  p90 {q[4]:6.0f}   |  deaths "
              f"p10 {qd[0]:5.0f}  med {qd[1]:5.0f}  p90 {qd[2]:5.0f}")

    # -----------------------------------------------------------------------
    # 9.  REGIME CLASSIFICATION
    # -----------------------------------------------------------------------
    banner("9.  REGIME CLASSIFICATION")
    horizons = []
    d = FORECAST_DATE
    while len(horizons) < 4:
        if d.weekday() == 6:                     # Sunday week-ending
            horizons.append(d)
        d += dt.timedelta(1)
    h_eff = [(hd - anchor_date).days / 7.0 for hd in horizons]
    print("   horizon_date  weekday  days_from_anchor  h_eff(weeks)")
    for i, hd in enumerate(horizons):
        print(f"     +{i+1}  {hd}  {hd.strftime('%A'):<9} "
              f"{(hd-anchor_date).days:>3}  {h_eff[i]:.3f}")

    print("\n   cases")
    Pc = classify(wk_c[-1], cases, g0_c, K_CASES, h_eff)
    print("   deaths")
    Pd = classify(wk_d[-1], deaths, g0_d, K_DEATHS, h_eff)

    # ---- sensitivity of the headline to the choice of g0 ------------------
    # g0 is the single most consequential judgement this round, because the
    # anchor week is one sharp down-week against a four-week near-plateau.
    # Bound it by the two defensible extremes: the weekly-resolution slope
    # (barely declining) and the 14-day daily fit (steeply declining).
    banner("9b.  SENSITIVITY OF THE HEADLINE TO g0")
    for label, gc in (("weekly-resolution 4-week slope", wk_slope(wk_c)),
                      ("21-day daily log-linear fit", fits[21][0] * 7.0),
                      ("Rt-implied (USED)", g0_c),
                      ("14-day daily log-linear fit", fits[14][0] * 7.0)):
        Q = classify_quiet(wk_c[-1], cases, gc, K_CASES, h_eff)
        anyc = [1.0 - Q[h, 0] for h in range(4)]
        print(f"   cases g0={gc:+.4f}/wk  ({label:<30}) "
              f"any_substantial_change +1..+4 = "
              + " ".join(f"{v:.2f}" for v in anyc)
              + "   | plateau " + " ".join(f"{Q[h,2]:.2f}" for h in range(4))
              + " | peak " + " ".join(f"{Q[h,3]:.2f}" for h in range(4))
              + " | reacc " + " ".join(f"{Q[h,1]:.2f}" for h in range(4)))

    # ---- lag constraint ---------------------------------------------------
    # Deaths lag cases by ~1-3 weeks and ~61% of confirmed deaths ARE the
    # detection event for their own case, so the death curve cannot change
    # regime before the case curve does.  Enforce
    # P(any_substantial_change | deaths, h) <= P(... | cases, h).
    banner("10.  COHERENCE, LAG CONSTRAINT, ROUNDING")
    out = {}
    for metric, P in (("cases", Pc), ("deaths", Pd)):
        rows = []
        for h in range(4):
            cont, reacc, plat, peak = P[h]
            rows.append([cont, reacc, plat, peak])
        out[metric] = np.array(rows)

    for h in range(4):
        cc_any = 1.0 - out["cases"][h, 0]
        dd_any = 1.0 - out["deaths"][h, 0]
        if dd_any > cc_any:
            scale = cc_any / dd_any
            print(f"   +{h+1}: death any_change {dd_any:.3f} > case "
                  f"{cc_any:.3f} -> scaled by {scale:.3f}")
            out["deaths"][h, 1:] *= scale
            out["deaths"][h, 0] = 1.0 - out["deaths"][h, 1:].sum()

    def finalise(P):
        """Clip to a calibrated interior, renormalise, round to 2 dp and make
        the four regimes sum to exactly 1.00 at every horizon."""
        Q = np.empty_like(P)
        for h in range(4):
            v = np.clip(P[h], 0.02, 0.97)
            v = v / v.sum()
            r = np.round(v, 2)
            drift = round(1.0 - r.sum(), 2)
            if abs(drift) >= 0.005:
                r[int(np.argmax(v))] += drift
            Q[h] = r
        return Q

    Pc_f, Pd_f = finalise(out["cases"]), finalise(out["deaths"])

    # -----------------------------------------------------------------------
    # 11.  WRITE THE CSV
    # -----------------------------------------------------------------------
    banner("11.  OUTPUT")
    stem = FORECAST_DATE.isoformat() + "_full"
    outdir = path("forecasts", "turning_points")
    fn = os.path.join(outdir, stem + ".csv")
    v = 2
    while os.path.exists(fn):
        fn = os.path.join(outdir, f"{stem}_v{v}.csv")
        v += 1

    order = ["continued_trend", "any_substantial_change", "plateau",
             "peak_decline", "reacceleration"]
    rows = []
    for metric, P in (("cases", Pc_f), ("deaths", Pd_f)):
        for h in range(4):
            cont, reacc, plat, peak = P[h]
            vals = {"continued_trend": cont,
                    "any_substantial_change": round(plat + peak + reacc, 2),
                    "plateau": plat, "peak_decline": peak,
                    "reacceleration": reacc}
            for ev in order:
                rows.append({
                    "forecast_date": FORECAST_DATE.isoformat(),
                    "anchor_date": anchor_date.isoformat(),
                    "days_from_anchor": (horizons[h] - anchor_date).days,
                    "country": "DRC", "metric": metric, "event": ev,
                    "horizon": f"+{h+1}",
                    "horizon_date": horizons[h].isoformat(),
                    "probability": f"{vals[ev]:.2f}"})

    with open(fn, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "forecast_date", "anchor_date", "days_from_anchor", "country",
            "metric", "event", "horizon", "horizon_date", "probability"])
        w.writeheader()
        w.writerows(rows)
    print(f"   wrote {fn}  ({len(rows)} rows)")

    # ---- self-check -------------------------------------------------------
    banner("12.  SELF-CHECK")
    ok = True
    for metric, P in (("cases", Pc_f), ("deaths", Pd_f)):
        for h in range(4):
            cont, reacc, plat, peak = P[h]
            anyc = round(plat + peak + reacc, 2)
            c1 = abs(cont + anyc - 1.0) < 0.011
            c2 = abs(anyc - (plat + peak + reacc)) < 0.011
            c3 = all(0.0 <= x <= 1.0 for x in P[h])
            ok &= c1 and c2 and c3
            print(f"   {metric:<6} +{h+1}  cont {cont:.2f} + any {anyc:.2f} = "
                  f"{cont+anyc:.2f} [{'OK' if c1 else 'FAIL'}]   "
                  f"plat {plat:.2f} + peak {peak:.2f} + reacc {reacc:.2f} = "
                  f"{plat+peak+reacc:.2f} [{'OK' if c2 else 'FAIL'}]   "
                  f"range [{'OK' if c3 else 'FAIL'}]")
    for h in range(4):
        a_c = round(Pc_f[h, 1] + Pc_f[h, 2] + Pc_f[h, 3], 2)
        a_d = round(Pd_f[h, 1] + Pd_f[h, 2] + Pd_f[h, 3], 2)
        good = a_d <= a_c + 0.001
        ok &= good
        print(f"   lag +{h+1}: deaths any {a_d:.2f} <= cases any {a_c:.2f} "
              f"[{'OK' if good else 'FAIL'}]")
    print(f"   rows written {len(rows)} (expected 40) "
          f"[{'OK' if len(rows) == 40 else 'FAIL'}]")
    print(f"\n   OVERALL: {'PASS' if ok and len(rows) == 40 else 'FAIL'}")

    banner("13.  SUMMARY TABLE")
    print("   metric  h   cont  any   plat  peak  reacc")
    for metric, P in (("cases", Pc_f), ("deaths", Pd_f)):
        for h in range(4):
            cont, reacc, plat, peak = P[h]
            print(f"   {metric:<6} +{h+1}  {cont:.2f}  "
                  f"{plat+peak+reacc:.2f}  {plat:.2f}  {peak:.2f}  {reacc:.2f}")
    return 0


# ---------------------------------------------------------------------------
# CONFOUNDER LEDGER
# ---------------------------------------------------------------------------
CONFOUNDERS = [
    ("Ituri testing throughput collapsed while positivity ROSE",
     "DOWN on the reported curve -- an ASCERTAINMENT artifact, not a real fall",
     "npi_summary.json national laboratory record: Ituri samples analysed fell "
     "from ~306/day (7-10 Sep, 1 223 samples, 173 positives, 14.1%) to ~187/day "
     "(13-19 Sep, 1 311 samples over 7 days, 298 positives, 22.7%).  Sample "
     "throughput down ~39%/day while positivity ROSE by ~8.6 points.  Reported "
     "Ituri cases were flat (about 290 -> 298).  Fewer swabs at higher yield is "
     "the signature of detection NARROWING, not of transmission falling -- and "
     "it is happening while WHO reports national capacity EXPANDING to 26 "
     "laboratories and >4 700 samples/day (13 Sep).  Ituri's flat line is "
     "therefore more likely a floor than a ceiling."),
    ("North Kivu positivity HALVED on undiminished sampling",
     "DOWN, and largely REAL",
     "npi_summary.json: North Kivu 7-10 Sep 143 positives / 586 samples "
     "(24.4%, ~146 samples/day) vs 13-19 Sep 133 / 1 095 (12.1%, ~156 "
     "samples/day).  Positivity halved on slightly MORE sampling per day -- the "
     "opposite signature to Ituri, and the strongest available evidence that "
     "North Kivu's 267 -> 133 fall is transmission rather than withdrawal of "
     "testing."),
    ("North Kivu weekly counts are violently unstable",
     "BOTH ways -- the dominant source of horizon uncertainty",
     "Provincial weekly totals (spread_summary.json INSP daily splits): North "
     "Kivu 121 -> 172 -> 267 -> 133 over the four weeks to 2026-09-19.  "
     "Week-over-week ratios 1.43, 1.55, 0.50; sd of the log ratio ~0.63, about "
     "five times the national reporting-noise band.  A single NK week decides "
     "the national direction, so neither the September surge nor its collapse "
     "can be read as an established regime."),
    ("This outbreak has gone sub-critical before and reverted",
     "UP -- the empirical base rate against reading the anchor week as a peak",
     "Cori Rt on the in-repo daily series: the 95% interval lies entirely below "
     "1 on 5-7 Aug (minimum 0.885), on 24-31 Aug (minimum 0.811 [0.739, 0.883] "
     "on 27 Aug -- DEEPER and TIGHTER than the anchor reading) and again on "
     "17-19 Sep (0.833 [0.758, 0.908]).  The late-August excursion was followed "
     "by a return to Rt 1.063 within sixteen days.  Two reverting sub-critical "
     "episodes in seven weeks is why `peak_decline` carries less mass than "
     "`plateau` or `reacceleration` at every horizon."),
    ("WHO's own 21-day read still says North Kivu is INTENSIFYING",
     "UP -- and it predates the newest week",
     "spread_summary.json, WHO weekly external situation report 18, data as of "
     "13 September 2026: Nord-Kivu shows 'a sharp and sustained increase, "
     "reaching its highest incidence since the start of the outbreak and "
     "increasingly driving the national trajectory', with Beni +109%, Butembo "
     "+98% and Musienene +70% between consecutive 21-day periods.  The "
     "authoritative weekly assessment on the anchor's doorstep is of "
     "acceleration; only the 13-19 Sep week contradicts it."),
    ("North Kivu community-alert coverage is a third to two thirds of expected",
     "DOWN (under-detection risk)",
     "context_summary.json North Kivu community_behavior: community alerts "
     "notified 214/450 (47.6%) on 14 Sep, 201/450 (44.6%) on 15 Sep, 157/450 "
     "(34.9%) on 16 Sep, 272/450 (60.4%) on 17 Sep, 300/450 (67%) on 18 Sep; "
     "only 19-31% of targeted people engaged; refusals of contact listing and "
     "of decontamination at Butembo and Biena, threats against an "
     "infection-prevention actor and denial of the disease listed as persistent "
     "challenges through 19 Sep.  Part of NK's fall may be detection failure."),
    ("Alert-management cascade deteriorating",
     "DOWN (under-reporting risk)",
     "context_summary.json: WHO for 7-13 Sep reports 13 709 alerts (1 958/day, "
     "essentially unchanged from 13 730 the week before) but verification "
     "falling 89.4% -> 82.9% and investigation of validated suspects 100% -> "
     "95.6%, concluding that 'the decline across verification, investigation and "
     "isolation indicates gaps along the alert-management cascade'.  INSP's own "
     "daily validated-suspect counts swing from 1 329 (17 Sep) to 360 (18 Sep) "
     "to 427 (19 Sep), so the alert series cannot be read as a stable measure of "
     "detection effort."),
    ("Post-mortem swab failures and body refusals",
     "DOWN on deaths specifically",
     "context_summary.json: 10 bodies left unswabbed at Fataki and Mandima on "
     "15 Sep for want of inputs and teams and through family refusals; a body "
     "intercepted at the Uguro control point (Mahagi) on 14 Sep validated but "
     "not swabbed, only half the province's intercepted bodies swabbed that "
     "day; a body at CM Horizon (Makiso-Kisangani) on 15 Sep not swabbed for "
     "lack of a sampling team; a body at the PK10 control point (Isiro) "
     "forcibly recovered by the family before swabbing on 17 Sep.  With ~61% of "
     "confirmed deaths detected BY post-mortem swab, swab failure removes cases "
     "AND deaths together."),
    ("Retrospective harmonisation dumps",
     "UP, transiently",
     "spread_summary.json: the 2026-07-22 event added +272 cases / +174 deaths "
     "in one day onto a ~580-case week ('the large increases in the cumulative "
     "figures resulted mainly from the integration of the harmonised Ituri and "
     "North Kivu provincial databases'), with smaller single-case corrections "
     "on 15, 19 and 22 August.  The mechanism is live and would mimic a "
     "re-acceleration."),
    ("Pillar non-reporting / provinces missing from the daily tables",
     "DOWN, transiently",
     "context_summary.json: Sud Ubangi's alert indicators carried as 'not "
     "available' on 14, 16 and 19 Sep; South Kivu absent from the provincial "
     "alert table for 18 Sep so only six of seven provinces contribute; North "
     "Kivu's security pillar transmitted nothing for 18 Sep; Ituri's "
     "community-engagement reporting covered 8/28 health zones on 17 Sep, 11/28 "
     "on 18 Sep and 13/28 on 19 Sep; Haut-Uele transmitted no continuity-of-care "
     "data on 19 Sep."),
    ("Contact-tracing denominator instability",
     "NEUTRAL on counts, but it degrades every derived indicator",
     "context_summary.json: contacts under follow-up 35 158 (14 Sep) -> 32 094 "
     "(15 Sep) -> 29 873 (16 Sep) -> 31 902 (17 Sep) -> 30 541 (18 Sep) -> "
     "32 958 (19 Sep), with Ituri's own denominator moving 14 861 -> 17 365 in a "
     "day; the published national follow-up rate fell 87.8% -> 79.9% on 19 Sep, "
     "INSP attributing the retreat to reporting completeness rather than field "
     "performance."),
    ("Treatment capacity: Ituri relieved, North Kivu still saturated",
     "MIXED -- a genuine DOWNWARD force in Ituri, none in North Kivu",
     "pharma_summary.json for 19 Sep 2026: Ituri 439 patients for 1 015 beds "
     "(43.3% occupancy) -- materially relieved; North Kivu 376 patients of whom "
     "218 in standardised structures for 228 beds (95.6%), described as 'close "
     "to saturation'; Haut-Uele 60/138 (43.5%); Tshopo 11/31 (35.5%).  Patients "
     "outside a treatment centre keep transmitting, so NK retains the mechanism "
     "that produced its September surge."),
    ("No vaccine lever against Bundibugyo virus",
     "removes a DOWNWARD force",
     "pharma_summary.json: WHO SAGE, reviewing additional evidence on 19 Aug "
     "2026, concluded that available evidence remains insufficient to support "
     "programmatic use of ERVEBO for Bundibugyo virus disease and that 'its "
     "efficacy against BVD in humans remains unknown', recommending use only "
     "within a research protocol.  Deployment is confined to FRONTLINE staff: "
     "Tshopo 3 576/11 703 (30.6%) on 19 Sep, Bas-Uele 987, and an Ituri launch "
     "at the Grand Laboratoire of Bunia on 19 Sep with MSF support -- nothing "
     "ring-based, nothing in North Kivu's hot zones.  Unlike a Zaire-ebolavirus "
     "outbreak there is no pharmaceutical lever able to bend this curve inside "
     "four weeks."),
    ("Infection prevention improving in Ituri, worsening in North Kivu",
     "DOWN in Ituri, UP in North Kivu",
     "context_summary.json: Ituri ring opening rose from 24/77 (31.2%) on 9 Sep "
     "and 25/61 (41.0%) on 13 Sep to 29/41 (70.7%) on 17 Sep, 27 rings (61.3%) "
     "on 18 Sep and 23 rings (62.0%) on 19 Sep, with decontamination around the "
     "rings opened at 88-99%.  North Kivu ran the other way: 11/49 identified "
     "households decontaminated (22.4%) on 17 Sep, 5/15 (33.3%) on 18 Sep, and "
     "12 scorecard assessments on 18 Sep returning a mean of 17.6% -- the lowest "
     "yet reported for the province -- with Biena, Masereka, Kyondo, Mabalako "
     "and Vuhovi still uncovered by decontamination teams."),
    ("Geographic expansion has not stopped",
     "UP",
     "spread_summary.json: Dungu (Haut-Uele) became the 63rd affected health "
     "zone on 18 Sep (63/167, 37.7%); Sud Ubangi became the seventh affected "
     "province on 10 Sep and on 18-19 Sep samples around two further community "
     "deaths there were still awaiting INRB results; INSP's key message for "
     "19 Sep is that Ituri, North Kivu, Haut-Uele, Tshopo and Bas-Uele all "
     "notified confirmed cases in the preceding seven days, 'active and "
     "persistent community transmission'.  Tshopo is described as rebounding "
     "(7 -> 11 cases week on week)."),
    ("Right-truncation at the anchor",
     "DOWN at the anchor",
     "Handled by anchoring on a COMPLETE Sunday..Saturday week "
     "(2026-09-13..2026-09-19) taken from final daily SitReps N 122-128 rather "
     "than on partial days; the CSV tail (2026-09-18) reconciles day for day "
     "with those SitReps."),
]

# ---------------------------------------------------------------------------
# COMPONENT SPECIFICATION
# ---------------------------------------------------------------------------
# Component AR(1) on the weekly log-growth g:  g_{t+1} = m + phi*(g_t - m) + eps.
# Mean reversion rather than extrapolation follows Viboud/Simonsen/Chowell 2016
# (district-level EVD growth is sub-exponential, mean deceleration p = 0.59);
# asynchronous provincial components follow Chowell et al. 2015.
#
#                  g_start   m_mean   m_sd   phi   sigma
#   Ituri        : weekly 354 -> 290 -> 298; 3-week slope -0.086/wk but the last
#                  step is +0.03.  Testing throughput down 39% at rising
#                  positivity => the reported level is ascertainment-capped, so
#                  m is centred just below zero with an upward skew supplied by
#                  the separate ascertainment-recovery shock.
#   North Kivu   : 121 -> 172 -> 267 -> 133.  4-week slope +0.077/wk; last step
#                  -0.69.  Positivity halved (real decline) but WHO's 13 Sep
#                  read is "sharp and sustained increase", CTE 95.6% occupancy,
#                  community alerts 35-67% of expected, IPC scorecard 17.6%.
#                  m centred on zero with a wide spread and a large sigma.
#   Haut-Uele    : 33 -> 30 -> 28, but Pawa +375% over 21 days and Dungu newly
#                  affected on 18 Sep.
#   Other        : Tshopo 7 -> 11 ("rebound"), Bas-Uele sporadic, Sud Ubangi
#                  results awaited.  Small, volatile, upward-skewed.
COMPONENT_SPEC = {
    "Ituri":      (-0.040, -0.050, 0.105, 0.55, 0.14),
    "North Kivu": (-0.250,  0.000, 0.180, 0.45, 0.38),
    "Haut-Uele":  (-0.060,  0.000, 0.150, 0.50, 0.32),
    "Other":      (+0.250, +0.100, 0.200, 0.40, 0.45),
}
M_CLIP = {"Ituri": (-0.32, 0.15), "North Kivu": (-0.30, 0.34),
          "Haut-Uele": (-0.32, 0.32), "Other": (-0.40, 0.60)}

# National reporting artifacts applied to the weekly total
P_DUMP, DUMP_MU, DUMP_SD = 0.10, 0.25, 0.15      # harmonisation / backlog (up)
P_MISS, MISS_MU, MISS_SD = 0.13, 0.15, 0.10      # pillar non-reporting (down)
P_NEWFOCUS, NEWFOCUS_LAM = 0.13, 12.0            # a new province / focus opens

# Ituri ascertainment shock: sampling fell 39% at rising positivity, so a
# recovery of swabbing would raise REPORTED Ituri cases with no change in
# transmission, and a further narrowing would lower them.
P_TESTUP, TESTUP_MU, TESTUP_SD = 0.22, 0.14, 0.08
P_TESTDN, TESTDN_MU, TESTDN_SD = 0.12, 0.11, 0.07

# Deaths: D_w = rho_w * (share_same * C_w + (1 - share_same) * C_{w-1})
RHO_PHI = 0.45
P_DSWAB, DSWAB_MU, DSWAB_SD = 0.16, 0.10, 0.06   # swab refusal / failure (down)
P_DCATCH, DCATCH_MU, DCATCH_SD = 0.08, 0.10, 0.06  # CTE death catch-up (up)


def simulate(comp0, c_prev_week, rho_anchor, rho_logsd, share_same,
             n=N_SIM, seed=SEED):
    rng = np.random.default_rng(seed)
    names = list(COMPONENT_SPEC)
    lvl = np.repeat(np.array([[comp0[k] for k in names]], float), n, axis=0)
    g = np.repeat(np.array([[COMPONENT_SPEC[k][0] for k in names]], float), n, axis=0)
    m = np.empty_like(g)
    for j, k in enumerate(names):
        _, mm, ms, _, _ = COMPONENT_SPEC[k]
        lo, hi = M_CLIP[k]
        m[:, j] = np.clip(rng.normal(mm, ms, n), lo, hi)
    phi = np.array([COMPONENT_SPEC[k][3] for k in names])
    sig = np.array([COMPONENT_SPEC[k][4] for k in names])
    i_it, i_ot = names.index("Ituri"), names.index("Other")

    C0 = lvl.sum(axis=1)
    cases = np.empty((n, 4))
    deaths = np.empty((n, 4))
    c_prev = np.full(n, float(c_prev_week))
    rho = np.full(n, float(rho_anchor))

    for h in range(4):
        # the first step spans 8 days: the anchor window closes on a Saturday
        # and the horizon weeks close on Sundays
        span = 8.0 / 7.0 if h == 0 else 1.0
        g = m + phi * (g - m) + rng.normal(0.0, 1.0, (n, 4)) * sig
        lvl = lvl * np.exp(g * span)

        # Ituri reported-ascertainment shock (see P_TESTUP / P_TESTDN)
        af = np.ones(n)
        up = rng.random(n) < P_TESTUP
        af *= 1.0 + up * np.abs(rng.normal(TESTUP_MU, TESTUP_SD, n))
        dn = rng.random(n) < P_TESTDN
        af *= 1.0 - dn * np.abs(rng.normal(TESTDN_MU, TESTDN_SD, n))
        it_rep = lvl[:, i_it] * af

        # a new geographic focus opens (Sud Ubangi on 10 Sep, Dungu on 18 Sep)
        newf = rng.random(n) < P_NEWFOCUS
        other = lvl[:, i_ot] + newf * rng.poisson(NEWFOCUS_LAM, n)

        raw = it_rep + lvl[:, names.index("North Kivu")] \
            + lvl[:, names.index("Haut-Uele")] + other

        art = np.ones(n)
        u = rng.random(n) < P_DUMP
        art *= 1.0 + u * np.abs(rng.normal(DUMP_MU, DUMP_SD, n))
        v = rng.random(n) < P_MISS
        art *= 1.0 - v * np.abs(rng.normal(MISS_MU, MISS_SD, n))
        c_rep = np.maximum(raw * art, 1.0)

        coupled = share_same * c_rep + (1.0 - share_same) * c_prev
        rho = np.exp(np.log(rho_anchor) + RHO_PHI * (np.log(rho) - np.log(rho_anchor))
                     + rng.normal(0.0, rho_logsd, n))
        da = np.ones(n)
        u = rng.random(n) < P_DSWAB
        da *= 1.0 - u * np.abs(rng.normal(DSWAB_MU, DSWAB_SD, n))
        v = rng.random(n) < P_DCATCH
        da *= 1.0 + v * np.abs(rng.normal(DCATCH_MU, DCATCH_SD, n))
        d_rep = np.maximum(coupled * rho * da, 0.5)

        cases[:, h] = c_rep
        deaths[:, h] = d_rep
        c_prev = c_rep
    return C0, cases, deaths


# ---------------------------------------------------------------------------
# CLASSIFIER
# ---------------------------------------------------------------------------
# A path is consistent with `continued_trend` at horizon h when its cumulative
# log-departure from the reference path C0*exp(g0*h) satisfies
#     |Delta_h - h_eff*g0| <= band(h) = k*sqrt(h_eff),
# with k the MEASURED week-to-week reporting noise of this series, so ordinary
# reporting noise cannot be classified as a regime change.
#
# `continued_trend` vs `plateau` are partly CONFOUNDED: continued_trend means
# the level tracks C0*exp(g0*h), plateau means it tracks C0, and the two are
# separated by exactly |g0|*h_eff in log space.  When that separation is small
# against the band the data cannot tell them apart, so the confounded mass is
# shared explicitly rather than swept into continued_trend:
#     s = |g0|*h_eff / band ;  omega = exp(-s^2/2) ;
#     P(plateau | confounded) = LAMBDA_PLATEAU * omega.
# A re-acceleration must be a NET RISE ABOVE NOW that is itself larger than the
# reporting-noise band -- not merely "above a declining reference".  With the
# reference regime now negative (g0 < 0) a fixed 10%-above-now threshold would
# label an essentially flat curve as a re-acceleration; requiring
# Delta > band(h) keeps `plateau` as the label for a curve that merely levels
# off, which is what the brief means by "net near-zero change".
LEVEL_DOWN = 0.95      # a peak-decline must sit <=95% of its own running max
LAMBDA_PLATEAU = 0.25  # persistence stays the parsimonious null when confounded

# At +1 only one weekly step has elapsed.  Last round this justified damping the
# +1 peak mass hard.  It is damped LESS this round because the candidate peak
# week (2026-09-06..12, 596 cases) is ALREADY in the observed data and the
# anchor week is already a 21% down-week, so a second down-week at +1 would
# confirm rather than propose a turn -- and Parag & Donnelly 2022 find
# suppression is ascertainable "5-10 times faster" than resurgence.
PEAK_H1_DAMP = 0.15


def classify_quiet(C0, series, g0, k, h_eff):
    """classify() with the per-horizon diagnostics suppressed."""
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return classify(C0, series, g0, k, h_eff)


def classify(C0, series, g0, k, h_eff):
    n, H = series.shape
    out = np.zeros((H, 4))                       # continued, reaccel, plateau, peak
    run_max_prev = np.full(n, float(C0))
    for h in range(H):
        L = series[:, h]
        prev = series[:, h - 1] if h > 0 else np.full(n, float(C0))
        span = h_eff[0] if h == 0 else 1.0
        g_end = np.log(L / prev) / span          # weekly growth AT the endpoint
        Delta = np.log(L / C0)                   # net level change versus now
        ref = g0 * h_eff[h]
        band = k * math.sqrt(h_eff[h])
        dev = Delta - ref

        reacc = (Delta > band) & (g_end > g0 + 0.5 * k)
        peak = (dev < -band) & (g_end < 0.0) & (L <= LEVEL_DOWN * run_max_prev)
        rest = ~(reacc | peak)

        in_ref = np.abs(dev) <= band
        flat = np.abs(Delta) <= band
        s = abs(ref) / band
        omega = math.exp(-0.5 * s * s)
        p_plat = LAMBDA_PLATEAU * omega

        both = rest & in_ref & flat
        cont_only = rest & in_ref & ~flat
        plat_only = rest & ~in_ref

        out[h, 0] = cont_only.mean() + (1.0 - p_plat) * both.mean()
        out[h, 1] = reacc.mean()
        out[h, 2] = plat_only.mean() + p_plat * both.mean()
        out[h, 3] = peak.mean()
        print(f"     h=+{h+1}  ref {ref:+.3f}  band {band:.3f}  s {s:.3f}  "
              f"omega {omega:.3f}  P(plat|conf) {p_plat:.3f}  "
              f"confounded mass {both.mean():.3f}  -> "
              f"cont {out[h,0]:.3f} reacc {out[h,1]:.3f} plat {out[h,2]:.3f} "
              f"peak {out[h,3]:.3f}")
        run_max_prev = np.maximum(run_max_prev, L)

    move = PEAK_H1_DAMP * out[0, 3]
    out[0, 3] -= move
    out[0, 2] += move
    return out


if __name__ == "__main__":
    sys.exit(main())
