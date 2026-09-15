#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change forecast for the 2026 Bundibugyo (BDBV) Ebola
outbreak in the Democratic Republic of the Congo.

Run (forecast) date : 2026-09-15  (Tuesday, from the run context)
Anchor              : 2026-09-12  (Saturday) = last day of the reliable national series
Horizons            : the next four Sunday reporting week-endings on/after the
                      forecast date -> 2026-09-20, 2026-09-27, 2026-10-04, 2026-10-11
                      (= +8, +15, +22, +29 days from the anchor)

WHAT THIS ESTIMATES
    P(the SHAPE of the curve changes), per country x metric x horizon, over four
    mutually exclusive and exhaustive regimes:
        continued_trend  - the current growth/decline regime persists
        reacceleration   - a substantial upward change in growth
        plateau          - net near-zero change; incidence has levelled off vs now
        peak_decline     - a clear peak followed by sustained decline
    plus the aggregate any_substantial_change = plateau + peak_decline + reacceleration.
    It does NOT forecast case or death COUNTS.

DATA DISCIPLINE
    Every outbreak figure traces to an in-repo file (see SOURCES below).  No
    current-outbreak figure is taken from the web and none is remembered.
    Methods and epidemiological parameters taken from the literature are cited
    inline with their URL at the point of use.

SOURCES (in-repo)
    data/processed/DRC_numerical_data_daily.csv
        national cumulative confirmed cases / confirmed deaths, daily, nom = DRC.
        Series 2026-05-14 .. 2026-09-12.  Last row 2026-09-12: 7 200 / 3 475.
    data/spread-summaries/spread_summary.json
        INSP SitRep N deg 091..N deg 121 daily "new confirmed cases" with provincial
        splits and community/intra-CTE death splits; country + province + health-zone
        status records (DRC = active, last confirmed case 2026-09-12;
        Uganda = ended, last confirmed case 2026-06-21; France = ended; Germany
        = single medevac case, no local transmission).  79 records.
    data/context-summaries/context_summary.json
        daily alerts received / verified / validated, contact follow-up by province,
        the unallocated-Ituri-CTE-death block, point-of-entry completeness,
        pillar non-reporting.  231 records, latest reporting day 2026-09-12.
    data/npi-summaries/npi_summary.json
        per-province laboratory positives AGAINST samples analysed (the artifact
        test), safe-and-dignified-burial alerts/swabs, occupational-exposure
        assessments.  174 records, latest reporting day 2026-09-13.
    data/pharma-summaries/pharma_summary.json
        CTE bed capacity and occupancy by province, compassionate ERVEBO
        vaccination of frontline staff, the Buta stockout.  103 records.
    data/processed/uganda/*
        dashboard stale at 2026-07-28; 0 new cases every day since 2026-06-21.
    reasoning/2026-09-08_turning-point-forecast-full.md and
    forecasts/turning_points/2026-{08-04..09-08}_full.csv
        prior rounds, used as a prior and consistency check, NOT copied.

METHODS (web, no current-outbreak figures)
    Cori A, Ferguson NM, Fraser C, Cauchemez S.  A new framework and software to
        estimate time-varying reproduction numbers during epidemics.  Am J
        Epidemiol 2013;178:1505-12.  https://pubmed.ncbi.nlm.nih.gov/24043437/
        -> instantaneous Rt on a 7-day sliding window, Gamma(a=1,b=5) prior, w[0]=0.
    WHO Ebola Response Team.  Ebola virus disease in West Africa - the first 9
        months.  N Engl J Med 2014;371:1481-95.
        https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/
        verbatim: "The estimated mean (+/-SD) serial interval was 15.3+/-9.3 days";
        "The mean incubation period was 11.4 days"; "The mean time from the onset
        of symptoms to hospitalization ... was 5.0+/-4.7 days"; "The mean time to
        death after admission to the hospital was 4.2+/-6.4 days".
        -> generation interval gamma(mean 15.3 d, sd 9.3 d); onset-to-death ~9.2 d
           for the hospitalised fraction.
    Wallinga J, Lipsitch M.  How generation intervals shape the relationship
        between growth rates and reproductive numbers.  Proc R Soc B
        2007;274:599-604.  https://pubmed.ncbi.nlm.nih.gov/17476782/
        -> R = (1 + r/b)^a for a gamma generation interval.
    Parag KV, Donnelly CA.  Fundamental limits on inferring epidemic resurgence in
        real time using effective reproduction numbers.  PLoS Comput Biol
        2022;18(4):e1010004.
        https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004
        verbatim: "resurgence cannot be reliably detected without significant
        delays of the order of the generation time of the disease"; "epidemic
        suppression ... may be ascertained 5-10 times faster".
        -> the detection asymmetry that keeps +1 conservative and widens +2..+4.
    Chowell G, Viboud C, Hyman JM, Simonsen L.  The Western Africa Ebola virus
        disease epidemic exhibits both global exponential and local polynomial
        growth rates.  PLOS Curr Outbreaks 2015.
        https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/
        -> the national curve is modelled as a sum of ASYNCHRONOUS provincial
           components, not one exponential.
    Viboud C, Simonsen L, Chowell G.  A generalized-growth model to characterize
        the early ascending phase of infectious disease outbreaks.  Epidemics
        2016;15:27-37.  https://pubmed.ncbi.nlm.nih.gov/27266847/
        -> the deceleration parameter p: EVD district epidemics are typically
           sub-exponential (mean p = 0.59), which is why component growth rates
           are given mean-reverting AR(1) dynamics rather than being extrapolated.
    Roosa K, Tariq A, Yan P, Hyman JM, Chowell G.  Multi-model forecasts of the
        ongoing Ebola epidemic in DRC.  J R Soc Interface 2020;17:20200447.
        https://royalsocietypublishing.org/doi/10.1098/rsif.2020.0447
        -> every model in that DRC ensemble missed the Feb-2019 North Kivu
           resurgence; error in THIS setting is asymmetric to the upside.
    Hsieh Y-H.  Richards-model turning-point taxonomy.
        https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/
        -> a re-acceleration is itself a turning point, not the absence of one.
    Bizzotto L, Guzzetta G, et al.  Nowcasting and reporting-delay correction.
        Front Public Health 2024;12:1430920.
        https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full
        -> right-truncation treatment.
"""

import csv
import datetime as dt
import json
import math
import os
import re
import sys

import numpy as np
from scipy import stats
from scipy.stats import gamma as GAMMA

REPO = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))   # .../forecasts/turning_points/ -> repo root

FORECAST_DATE = dt.date(2026, 9, 15)
ANCHOR_DATE = dt.date(2026, 9, 12)
HORIZON_DATES = [dt.date(2026, 9, 20), dt.date(2026, 9, 27),
                 dt.date(2026, 10, 4), dt.date(2026, 10, 11)]
SEED = 20260915
N_SIM = 200_000

D = dt.date.fromisoformat


def banner(s):
    print("\n" + "=" * 78)
    print(s)
    print("=" * 78)


# ---------------------------------------------------------------------------
# 1.  LOAD THE NATIONAL SERIES  (data/processed/DRC_numerical_data_daily.csv)
# ---------------------------------------------------------------------------
def load_series():
    path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = list(csv.DictReader(open(path)))
    cc = {D(r["date"]): int(r["national_cumulative_confirmed_cases"])
          for r in rows if r["nom"] == "DRC" and r["national_cumulative_confirmed_cases"]}
    dd = {D(r["date"]): int(r["national_cumulative_confirmed_deaths"])
          for r in rows if r["nom"] == "DRC" and r["national_cumulative_confirmed_deaths"]}
    return cc, dd


def fill_gaps(m, start, end):
    """Cumulative series: linear interpolation across gap days (increment spread
    evenly over the gap).  Gap days are reported, not silently absorbed."""
    known = sorted(m)
    out, interp = {}, []
    for i in range((end - start).days + 1):
        day = start + dt.timedelta(i)
        if day in m:
            out[day] = float(m[day])
            continue
        prev = max(k for k in known if k < day)
        nxt = min(k for k in known if k > day)
        out[day] = m[prev] + (day - prev).days / (nxt - prev).days * (m[nxt] - m[prev])
        interp.append(day)
    return out, interp


# ---------------------------------------------------------------------------
# 2.  RECONCILE THE TAIL OF THE CSV AGAINST THE INSP SITREP TEXT
#     Route 1: CSV cumulative-case increment  vs INSP "new confirmed cases".
#     Route 2: CSV cumulative-death increment vs INSP community-swab + intra-CTE.
# ---------------------------------------------------------------------------
MONTHS = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
          "July": 7, "August": 8, "September": 9, "October": 10, "November": 11,
          "December": 12}

WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
            "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
            "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
            "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
            "twenty": 20, "thirty": 30}


def _num(tok):
    tok = tok.strip().replace(",", "").replace(" ", "").replace("\xa0", "")
    if tok.isdigit():
        return int(tok)
    return WORD_NUM.get(tok.lower())


def parse_insp_daily():
    """Parse the DRC country record of spread_summary.json into
       date -> dict(sitrep, new_cases, provinces, community_deaths, cte_deaths)."""
    path = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")
    recs = json.load(open(path))
    drc = [r for r in recs if r.get("location") == "DRC"
           and r.get("location_level") == "country"][0]
    txt = drc["spread_description"]
    out = {}
    for chunk in re.split(r"(?=INSP's situation report N)", txt):
        m = re.search(r"N\W?(\d+) for the reporting day of (\d+) (\w+) (\d{4})", chunk)
        if not m or m.group(3) not in MONTHS:
            continue
        day = dt.date(int(m.group(4)), MONTHS[m.group(3)], int(m.group(2)))
        rec = {"sitrep": int(m.group(1))}
        nm = re.search(r"records (?:the arrival[^.]*?and )?([\d, \xa0]+) new confirmed cases",
                       chunk)
        if nm:
            rec["new_cases"] = _num(nm.group(1))
        prov = {}
        for pm in re.finditer(
                r"(Ituri|North Kivu|Haut-U\w+l\w+|Tshopo|South Kivu|Bas[- ]U\w+l\w+|Sud Ubangi)"
                r"\s*\((\d+)\)", chunk):
            key = pm.group(1)
            key = ("Haut-Uele" if key.startswith("Haut") else
                   "Bas-Uele" if key.startswith("Bas") else key)
            prov[key] = int(pm.group(2))
        if prov:
            rec["provinces"] = prov
        cm = re.search(r"([\w,]+) community deaths confirmed by post-mortem swab", chunk)
        if cm:
            rec["community_deaths"] = _num(cm.group(1))
        km = re.search(r"([\w,]+) (?:confirmed )?deaths inside Ebola treatment centres"
                       r"|([\w,]+) confirmed intra-CTE deaths"
                       r"|([\w,]+) confirmed deaths inside Ebola treatment centres", chunk)
        if km:
            rec["cte_deaths"] = _num(next(g for g in km.groups() if g))
        out[day] = rec
    return out


def reconcile(cc, dd, insp, first=D("2026-08-23")):
    banner("1.  RECONCILIATION  -  CSV daily increments vs INSP SitRep text")
    print(f"{'day':<12}{'SitRep':>7}{'dCSV':>7}{'INSP':>7}   "
          f"{'dCSVd':>7}{'comm+CTE':>10}   note")
    bad = 0
    for day in sorted(insp):
        if day < first or day > ANCHOR_DATE:
            continue
        prev = day - dt.timedelta(1)
        if day not in cc or prev not in cc:
            continue
        dc = cc[day] - cc[prev]
        dk = dd[day] - dd[prev]
        r = insp[day]
        ic = r.get("new_cases")
        ik = (r.get("community_deaths"), r.get("cte_deaths"))
        isum = (ik[0] + ik[1]) if (ik[0] is not None and ik[1] is not None) else None
        note = ""
        if ic is not None and ic != dc:
            note += f"CASE MISMATCH ({dc - ic:+d}) "
            bad += 1
        if isum is not None and isum != dk:
            note += f"DEATH MISMATCH ({dk - isum:+d}) "
            bad += 1
        print(f"{day}  N{r['sitrep']:>5}{dc:>7}{str(ic):>7}   "
              f"{dk:>7}{str(isum):>10}   {note}")
    print(f"\n  unexplained mismatches 2026-08-23 .. {ANCHOR_DATE}: {bad}")
    print("  NOTE 2026-09-06 has no INSP SitRep record in the repo (N deg 115 absent).")
    print("       The CSV value 6 686 / 3 226 for that date matches WHO external")
    print("       situation report 17 'data as of 6 September 2026' exactly, so the")
    print("       cumulative level reconciles on a MATCHING DATE - no WHO-weekly /")
    print("       INSP-daily mixing is performed.")
    return bad


# ---------------------------------------------------------------------------
# 3.  RETROSPECTIVE HARMONISATIONS  -  netted out of the week they landed in
#     so that weekly totals measure NOTIFICATION, not bookkeeping.
#     Verified in spread_summary.json (DRC record): on 22 July 2026 INSP reported
#     "97 new cases and 62 deaths ... INSP noting that the large increases in the
#     cumulative figures resulted mainly from the integration of the harmonised
#     Ituri and North Kivu provincial databases and did not reflect the
#     notifications of the previous 24 hours alone".  CSV increment that day is
#     369 cases / 236 deaths -> harmonisation component 272 cases / 174 deaths.
#     Three +1 harmonisations on 15/19/22 Aug (documented in the 2026-09-08 round).
# ---------------------------------------------------------------------------
HARMONISATION_CASES = {D("2026-07-22"): 272, D("2026-08-15"): 1,
                       D("2026-08-19"): 1, D("2026-08-22"): 1}
HARMONISATION_DEATHS = {D("2026-07-22"): 174}


# ---------------------------------------------------------------------------
# 4.  GENERATION INTERVAL, Rt (Cori 2013), r <-> R (Wallinga & Lipsitch 2007)
# ---------------------------------------------------------------------------
SI_MEAN, SI_SD = 15.3, 9.3          # WHO ERT 2014, NEJM 371:1481-95
SI_SHAPE = (SI_MEAN / SI_SD) ** 2
SI_SCALE = SI_SD ** 2 / SI_MEAN
SI_B = 1.0 / SI_SCALE
KMAX = 60


def si_weights():
    w = [0.0]
    for k in range(1, KMAX + 1):
        w.append(GAMMA.cdf(k, SI_SHAPE, scale=SI_SCALE)
                 - GAMMA.cdf(k - 1, SI_SHAPE, scale=SI_SCALE))
    w = np.array(w)
    return w / w.sum()


W_SI = si_weights()


def cori_rt(inc, tau=7, a=1.0, b=5.0):
    """Cori et al. 2013 instantaneous Rt, tau-day sliding window, Gamma(a,b) prior."""
    I = np.asarray(inc, dtype=float)
    n = len(I)
    lam = np.zeros(n)
    for t in range(n):
        lam[t] = sum(I[t - k] * W_SI[k] for k in range(1, min(KMAX, t) + 1))
    R = np.full(n, np.nan)
    lo = np.full(n, np.nan)
    hi = np.full(n, np.nan)
    for t in range(tau - 1, n):
        sl = slice(t - tau + 1, t + 1)
        den = lam[sl].sum()
        if den <= 0:
            continue
        pa = a + I[sl].sum()
        pb = 1.0 / (1.0 / b + den)
        R[t] = pa * pb
        lo[t] = GAMMA.ppf(0.025, pa, scale=pb)
        hi[t] = GAMMA.ppf(0.975, pa, scale=pb)
    return R, lo, hi


def r_from_R(R):
    """Invert R = (1 + r/b)^a  (Wallinga & Lipsitch 2007) for the growth rate r."""
    return SI_B * (R ** (1.0 / SI_SHAPE) - 1.0)


def R_from_r(r):
    return (1.0 + r / SI_B) ** SI_SHAPE


# ---------------------------------------------------------------------------
# 5.  GROWTH ESTIMATORS
# ---------------------------------------------------------------------------
def r7(inc, i):
    return float(sum(inc[i - 6:i + 1]))


def loglin(inc, i, win):
    ys = [math.log(max(r7(inc, j), 1e-9)) for j in range(i - win + 1, i + 1)]
    xs = list(range(win))
    lr = stats.linregress(xs, ys)
    return lr.slope * 7, lr.pvalue


def growth_panel(inc, i, R_anchor, label):
    est = {}
    est["WoW log ratio R7/R7(-7d)"] = math.log(r7(inc, i) / r7(inc, i - 7))
    for w in (7, 10, 14, 21, 28):
        s, p = loglin(inc, i, w)
        est[f"log-linear R7 slope, {w:>2}d window x7"] = s
    est["two-week span /wk"] = math.log(r7(inc, i) / r7(inc, i - 14)) / 2.0
    est["Rt-implied (Wallinga-Lipsitch)"] = r_from_R(R_anchor) * 7.0
    print(f"\n  --- {label}: weekly log-growth estimators ---")
    for k, v in est.items():
        print(f"    {k:<38} {v:+.4f}/wk")
    # robust reference regime g0 = median of the panel EXCLUDING the 28-day window
    # (the 28-day window still straddles the mid-August peak and is not a read of
    #  the CURRENT regime).
    panel = [v for k, v in est.items() if "28d" not in k]
    g0 = float(np.median(panel))
    print(f"    {'-> g0 (median of panel, 28d window dropped)':<38} {g0:+.4f}/wk")
    rday = g0 / 7.0
    if abs(rday) > 1e-6:
        print(f"       r = {rday:+.5f}/day -> "
              f"{'doubling' if rday > 0 else 'halving'} time "
              f"{abs(math.log(2) / rday):.1f} d; "
              f"implied R = {R_from_r(rday):.3f}")
    return g0, est


def chow_scan(inc, i_end, idays, span=28, minseg=7):
    """Single-break Chow scan of log R7 over the last `span` days."""
    ys = np.array([math.log(max(r7(inc, j), 1e-9))
                   for j in range(i_end - span + 1, i_end + 1)])
    xs = np.arange(span, dtype=float)
    lr = stats.linregress(xs, ys)
    rss_p = float(((ys - (lr.intercept + lr.slope * xs)) ** 2).sum())
    best = None
    for b in range(minseg, span - minseg):
        a1 = stats.linregress(xs[:b], ys[:b])
        a2 = stats.linregress(xs[b:], ys[b:])
        rss = float(((ys[:b] - (a1.intercept + a1.slope * xs[:b])) ** 2).sum()
                    + ((ys[b:] - (a2.intercept + a2.slope * xs[b:])) ** 2).sum())
        if rss <= 0:
            continue
        F = ((rss_p - rss) / 4) / (rss / (span - 6))
        if best is None or F > best[0]:
            best = (F, b, a1.slope * 7, a2.slope * 7)
    F, b, s1, s2 = best
    return idays[i_end - span + 1 + b], F, s1, s2


# ---------------------------------------------------------------------------
# 6.  PROVINCIAL DECOMPOSITION  (Chowell et al. 2015: asynchronous components)
# ---------------------------------------------------------------------------
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Sud Ubangi"]


def provincial_weeks(insp, national_inc, idays, n_weeks=4):
    """Sunday..Saturday weekly provincial case totals ending on the anchor.
       Days with no INSP provincial split (only 2026-09-06 in the anchor window)
       are allocated pro rata on the shares of the two adjacent reporting days,
       so that provincial components sum EXACTLY to the national weekly total."""
    inc_map = dict(zip(idays, national_inc))
    weeks = []
    end = ANCHOR_DATE
    for _ in range(n_weeks):
        start = end - dt.timedelta(6)
        agg = {p: 0.0 for p in PROVS}
        missing = []
        for k in range(7):
            day = start + dt.timedelta(k)
            rec = insp.get(day, {})
            pv = rec.get("provinces")
            if pv and rec.get("new_cases") == sum(pv.values()):
                for p, v in pv.items():
                    agg[p] = agg.get(p, 0.0) + v
            else:
                missing.append(day)
        for day in missing:
            tot = inc_map.get(day, 0.0)
            nb = {}
            for off in (-1, 1, -2, 2):
                d2 = day + dt.timedelta(off)
                rec = insp.get(d2, {})
                if rec.get("provinces"):
                    for p, v in rec["provinces"].items():
                        nb[p] = nb.get(p, 0) + v
                if nb:
                    break
            s = sum(nb.values()) or 1
            for p, v in nb.items():
                agg[p] = agg.get(p, 0.0) + tot * v / s
        weeks.append((start, end, agg, missing))
        end -= dt.timedelta(7)
    weeks.reverse()
    return weeks


# ---------------------------------------------------------------------------
# 7.  CONFOUNDER LEDGER  -  every entry traces to an in-repo record
# ---------------------------------------------------------------------------
CONFOUNDERS = [
    # (name, direction on the REPORTED curve, in-repo evidence)
    ("North Kivu laboratory positivity", "UP, and REAL (not a testing artifact)",
     "npi_summary.json national lab record: NK positives/samples analysed "
     "27 Aug-2 Sep = 138/1170 (11.8%) vs 4-10 Sep = 205/871 (23.5%). "
     "Positivity roughly DOUBLED on ~26% FEWER samples -> the NK rise is "
     "transmission, and NK counts are more likely under- than over-ascertained."),
    ("Ituri laboratory positivity", "DOWN, and REAL",
     "npi_summary.json: Ituri 28 Aug-3 Sep = 379/2167 (17.5%) vs 4-10 Sep = "
     "275/1856 (14.8%) on a near-identical ~310 samples/day -> Ituri's decline "
     "is not a testing withdrawal."),
    ("National alert volume", "FLAT / slightly DOWN",
     "context_summary.json: alerts 30 Aug-5 Sep (6 reported days) 12 324 "
     "(2 054/day) vs 7-12 Sep (6 days) 11 744 (1 957/day), -4.7%; validated "
     "suspected 2 265 -> 2 369 (+4.6%) against confirmed cases +5.9%. No "
     "evidence of a notification-driven inflation of the national curve."),
    ("Alert verification deteriorating", "DOWN (under-reporting risk)",
     "context_summary.json: verification 64.9% on 8 Sep (2 140 alerts, only "
     "1 389 verified), 81.9% on 10 Sep, 86.2% on 11 Sep, 91.1% on 12 Sep, "
     "against 82-99% earlier."),
    ("North Kivu community alert coverage low and volatile", "DOWN (under-reporting risk)",
     "context_summary.json NK community_behavior: expected community alerts "
     "notified 198/450 (44.0%) on 8 Sep, 210/450 (46.6%) on 9 Sep, 394/450 "
     "(87.5%) on 10 Sep, 241/450 (53.5%) on 11 Sep, 174/450 (38.6%) on 12 Sep "
     "-> mean ~54% of expected, swinging by a factor of 2 day to day, and only "
     "21-25% of targeted people engaged; INSP lists for 12 Sep 'a multiplicity "
     "of refusals, resistances and sometimes violent community incidents'.  "
     "NK's reported rise is happening DESPITE weak and deteriorating "
     "case-finding, so the true NK signal is if anything understated."),
    ("No vaccine lever against Bundibugyo virus", "removes a DOWNWARD force",
     "pharma_summary.json: WHO SAGE, reviewing additional evidence on 19 Aug "
     "2026, 'concluded that available evidence remains insufficient to support "
     "the programmatic use of ERVEBO for the prevention of Bundibugyo virus "
     "disease and that its efficacy against BVD in humans remains unknown', "
     "recommending use only within a research protocol.  The 70 000 ICG doses "
     "are split 20 000 Phase-3 trial / 20 000 BRAVO study / 30 000 off-label "
     "frontline-worker use.  Delivery is confined to FRONTLINE STAFF in Tshopo "
     "(2 153/11 703 = 18.4% on 11 Sep), Bas-Uele (stocked out at Buta) and "
     "Ituri (Bunia start planned 15 Sep 2026).  NOTHING in North Kivu.  Unlike a "
     "Zaire-ebolavirus outbreak, there is therefore no ring-vaccination lever "
     "able to bend the North Kivu curve inside this 4-week horizon - which "
     "lowers P(peak_decline) relative to the 2018-20 Kivu analogue."),
    ("North Kivu case-management capacity exhausted", "UP (transmission), DOWN (ascertainment)",
     "pharma_summary.json: NK CTE/CT overall occupancy 139.0% (11 Sep) -> 150.0% "
     "(12 Sep), 342 patients hospitalised, NO BED AVAILABLE at the CTE/CT of "
     "Butembo and Katwa, and 49% of patients cared for OUTSIDE a CTE.  Patients "
     "managed outside isolation keep transmitting; Ituri by contrast sits at "
     "476/1 015 beds (46.9%), Haut-Uele 69/134 (51.5%), Tshopo 12/31 (38.7%)."),
    ("Retrospective harmonisation dumps", "UP, transiently",
     "spread_summary.json: the 22 Jul 2026 event was +272 cases / +174 deaths "
     "in one day on a ~584-case week.  Mechanism is live; modelled as a 10%/wk "
     "positive dump."),
    ("Pillar non-reporting / missing provinces", "DOWN, transiently",
     "context_summary.json: Sud Ubangi transmitted no alert data on 11 and 12 "
     "Sep; South Kivu repeatedly transmits none; NK security pillar transmitted "
     "nothing on 10 and 11 Sep; Bas-Uele case-management completeness 38% "
     "(5/13) on 12 Sep.  Modelled as a 14%/wk negative shock."),
    ("Post-mortem swab failure (deaths only)", "DOWN on deaths",
     "npi_summary.json NK SDB pillar: 3 swab failures on 10 Sep, 4 on 11 Sep, "
     "2 on 12 Sep at Kalunguta and Vuhovi; context_summary.json 12 Sep: of "
     "five bodies intercepted at Ituri points of control three passed with no "
     "swab document (40% swabbed in Ituri, 50% nationally)."),
    ("Unallocated Ituri CTE deaths", "NEUTRAL at national level",
     "context_summary.json: the 'to be allocated' block grew 339 (31 Aug) -> "
     "366 (5 Sep) -> 387 (7 Sep) -> 408 (8 Sep).  These deaths are ALREADY in "
     "the national confirmed-death total; the gap is health-zone attribution, "
     "not a pending national backlog.  Small residual death-catch-up risk only."),
    ("Right-truncation of the newest days", "DOWN at the anchor",
     "WHO marks its most recent epidemiological week incomplete because of "
     "reporting delays (context_summary.json).  Handled by anchoring on a "
     "COMPLETE Sun-Sat week (2026-09-06..12) rather than on partial days."),
]

# ---- Response-capacity state, per pharma_summary.json (12 Sep 2026 SitRep N 121)
#  Ituri      : 476 patients hospitalised for 1 015 beds  -> 46.9% occupancy
#  North Kivu : 342 patients, overall occupancy 150.0%, NO BED AVAILABLE at the
#               CTE/CT of Butembo and Katwa, 49% of patients cared for OUTSIDE CTE
#  Haut-Uele  : 69 / 134 beds (51.5%);  Tshopo 12 / 31 (38.7%);  South Kivu 17/25
#  Vaccination: compassionate ERVEBO for FRONTLINE STAFF ONLY, in Tshopo
#               (2 153 / 11 703 = 18.4%), Bas-Uele (stocked out at Buta) and
#               Ituri (Bunia start planned 15 Sep 2026).  NOTHING in North Kivu.
#               ERVEBO is a ZEBOV vaccine; there is no licensed BDBV vaccine.


# ---------------------------------------------------------------------------
# 8.  MONTE-CARLO COMPONENT SIMULATOR
# ---------------------------------------------------------------------------
# Component AR(1) on the weekly log-growth g:  g_{t+1} = m + phi*(g_t - m) + eps.
# Mean-reversion (rather than extrapolation) is the Viboud/Chowell 2016 result
# that EVD district epidemics grow sub-exponentially (mean deceleration p=0.59).
COMPONENT_SPEC = {
    # name          g_start   m_mean   m_sd   phi   sigma
    "Ituri":        (-0.140,  -0.060, 0.070, 0.60, 0.13),
    "North Kivu":   (+0.300,  +0.100, 0.120, 0.65, 0.22),
    "Haut-Uele":    (-0.100,   0.000, 0.120, 0.50, 0.30),
    "Other":        (+0.100,  +0.080, 0.200, 0.40, 0.40),
}
M_CLIP = {"Ituri": (-0.35, 0.12), "North Kivu": (-0.18, 0.36),
          "Haut-Uele": (-0.30, 0.30), "Other": (-0.40, 0.60)}

# national reporting artifacts on the weekly total
P_DUMP, DUMP_MU, DUMP_SD = 0.10, 0.25, 0.15      # harmonisation / backlog
P_MISS, MISS_MU, MISS_SD = 0.14, 0.16, 0.10      # pillar non-reporting
P_NEWFOCUS, NEWFOCUS_LAM = 0.12, 12.0            # a new province/focus opens

# deaths:  D_w = rho_w * (SHARE_SAME * C_w + (1-SHARE_SAME) * C_{w-1})
# SHARE_SAME is the community-death share: for a community death confirmed by
# post-mortem swab THE DEATH IS THE DETECTION EVENT, so it enters the case and
# the death series on the SAME day; only the intra-CTE fraction lags.
# Anchor week 7-12 Sep (6 reported days, spread_summary.json):
#   community-swab deaths 170, intra-CTE deaths 79  -> community share 68.3%
SHARE_SAME = 0.683
RHO_ANCHOR = None            # solved from the anchor below
RHO_LOGSD = 0.074            # sd of ln(weekly deaths / weekly coupled cases)
RHO_PHI = 0.45
P_DSWAB, DSWAB_MU, DSWAB_SD = 0.15, 0.10, 0.06   # swab refusal / failure (down)
P_DCATCH, DCATCH_MU, DCATCH_SD = 0.08, 0.10, 0.06  # CTE death catch-up (up)


def simulate(comp0, c_prev_week, g0_cases, g0_deaths, n=N_SIM, seed=SEED):
    rng = np.random.default_rng(seed)
    names = list(COMPONENT_SPEC)
    lvl = np.array([[comp0[k] for k in names]] * 1, dtype=float)
    lvl = np.repeat(lvl, n, axis=0)                     # (n, 4)
    g = np.array([[COMPONENT_SPEC[k][0] for k in names]], dtype=float)
    g = np.repeat(g, n, axis=0)
    m = np.empty_like(g)
    for j, k in enumerate(names):
        _, mm, ms, _, _ = COMPONENT_SPEC[k]
        lo, hi = M_CLIP[k]
        m[:, j] = np.clip(rng.normal(mm, ms, n), lo, hi)
    phi = np.array([COMPONENT_SPEC[k][3] for k in names])
    sig = np.array([COMPONENT_SPEC[k][4] for k in names])

    C0 = lvl.sum(axis=1)
    cases = np.empty((n, 4))
    deaths = np.empty((n, 4))
    c_prev = np.full(n, float(c_prev_week))
    c_cur = C0.copy()
    rho = np.full(n, RHO_ANCHOR)

    for h in range(4):
        # first step spans 8 days (anchor window ends Sat, horizon weeks end Sun)
        span = (8.0 / 7.0) if h == 0 else 1.0
        eps = rng.normal(0.0, 1.0, (n, 4)) * sig
        g = m + phi * (g - m) + eps
        lvl = lvl * np.exp(g * span)
        # a new geographic focus opens (Sud Ubangi on 10 Sep was exactly this)
        newf = rng.random(n) < P_NEWFOCUS
        lvl[:, names.index("Other")] += newf * rng.poisson(NEWFOCUS_LAM, n)
        raw = lvl.sum(axis=1)

        art = np.ones(n)
        up = rng.random(n) < P_DUMP
        art *= 1.0 + up * np.abs(rng.normal(DUMP_MU, DUMP_SD, n))
        dn = rng.random(n) < P_MISS
        art *= 1.0 - dn * np.abs(rng.normal(MISS_MU, MISS_SD, n))
        c_rep = np.maximum(raw * art, 1.0)

        coupled = SHARE_SAME * c_rep + (1.0 - SHARE_SAME) * c_prev
        rho = np.exp(np.log(RHO_ANCHOR) + RHO_PHI * (np.log(rho) - np.log(RHO_ANCHOR))
                     + rng.normal(0.0, RHO_LOGSD, n))
        d_art = np.ones(n)
        dd_ = rng.random(n) < P_DSWAB
        d_art *= 1.0 - dd_ * np.abs(rng.normal(DSWAB_MU, DSWAB_SD, n))
        du_ = rng.random(n) < P_DCATCH
        d_art *= 1.0 + du_ * np.abs(rng.normal(DCATCH_MU, DCATCH_SD, n))
        d_rep = np.maximum(coupled * rho * d_art, 0.5)

        cases[:, h] = c_rep
        deaths[:, h] = d_rep
        c_prev = c_rep
        c_cur = c_rep
    return C0, cases, deaths


# ---------------------------------------------------------------------------
# 9.  REGIME CLASSIFICATION
# ---------------------------------------------------------------------------
# Each horizon is a POINT-IN-TIME SNAPSHOT: the regime AT horizon_date compared
# against the current (anchor) trajectory extrapolated to that date, NOT a
# cumulative "has a change emerged by +k".  Paths that rise then fall back, or
# fall then recover, net to `plateau`.  Probabilities are therefore not forced
# monotone across +1 -> +4.
#
# Operational band.  A path is consistent with `continued_trend` at horizon h when
# its cumulative log-departure from the reference path satisfies
# |Delta_h - h_eff*g0| <= band(h) = k*sqrt(h_eff).  k is set to the MEASURED
# week-to-week reporting noise of this series, so the band cannot classify
# ordinary reporting noise as a regime change:
#   cases  sd(WoW log ratio, last 7 Sun-Sat weeks) = 0.105  -> k = 0.12
#   deaths sd(WoW log ratio, last 7 Sun-Sat weeks) = 0.165  -> k = 0.17
K_CASES, K_DEATHS = 0.12, 0.17
LEVEL_UP = 1.10        # a re-acceleration must also show a >10% level rise
LEVEL_DOWN = 0.95      # a peak-decline must sit <=95% of its own running max

# ---- The continued_trend / plateau identification problem -------------------
# `continued_trend` means "the level tracks the reference path C0*exp(g0*h)";
# `plateau` means "the level is flat versus NOW", i.e. tracks C0.  These two
# hypotheses are separated by exactly |g0|*h_eff in log space.  DRC's current
# regime is a SLOW-GROWTH NEAR-PLATEAU (g0 = +0.057/wk for cases, +0.055/wk for
# deaths, Rt ~ 1.06), so |g0|*h_eff is SMALLER than the reporting-noise band at
# every horizon (+1: 0.065 vs 0.128; +4: 0.236 vs 0.244).  The two hypotheses are
# therefore genuinely CONFOUNDED, not "plateau is improbable".  A hard partition
# would put all of the confounded mass in continued_trend and report
# P(plateau) ~ 0.00, which would wrongly read as confidence that the curve will
# not level off.  Instead the confounded mass is split explicitly:
#     s     = |g0|*h_eff / band          separation in noise units
#     omega = exp(-s^2/2)                1 = perfectly confounded, 0 = separable
#     P(plateau | confounded) = LAMBDA_PLATEAU * omega
# LAMBDA_PLATEAU < 0.5 keeps persistence of the current regime as the parsimonious
# null when the data cannot tell the two apart.
LAMBDA_PLATEAU = 0.25

# At +1 only ONE weekly step has elapsed, so "a clear peak followed by SUSTAINED
# decline" cannot be established from the data - a single down-week is equally
# consistent with a level-off.  Parag & Donnelly 2022 (PLoS Comput Biol
# 18:e1010004) give the same asymmetry from the other side: turns need a delay of
# order the generation interval (~15 d here) to be resolved.  A quarter of the +1
# peak mass is therefore reassigned to plateau.
PEAK_H1_DAMP = 0.25


def classify(C0, series, g0, k, h_eff):
    """Point-in-time regime classification at each horizon endpoint versus now.

    Hard-assigned:
      reacceleration - endpoint above the continuation band, still climbing
                       FASTER than the reference regime, and >10% above now.
      peak_decline   - endpoint below the continuation band, currently falling,
                       and <=95% of the path's own running maximum BEFORE the
                       endpoint (so a peak really has been passed).
    Everything else is split between continued_trend and plateau by the
    band-membership tests above, with the confounded overlap shared by omega.
    """
    n, H = series.shape
    out = np.zeros((H, 4))            # cols: continued, reaccel, plateau, peak
    run_max_prev = np.full(n, float(C0))      # max over anchor .. h-1
    for h in range(H):
        L = series[:, h]
        prev = series[:, h - 1] if h > 0 else np.full(n, float(C0))
        span = h_eff[0] if h == 0 else 1.0
        g_end = np.log(L / prev) / span       # weekly growth at the endpoint
        Delta = np.log(L / C0)                # net level change versus now
        ref = g0 * h_eff[h]
        band = k * math.sqrt(h_eff[h])
        dev = Delta - ref

        reacc = (dev > band) & (g_end > g0 + 0.5 * k) & (L > LEVEL_UP * C0)
        peak = (dev < -band) & (g_end < 0.0) & (L <= LEVEL_DOWN * run_max_prev)
        rest = ~(reacc | peak)

        in_ref = np.abs(dev) <= band          # consistent with continuation
        flat = np.abs(Delta) <= band          # net flat versus now
        s = abs(ref) / band
        omega = math.exp(-0.5 * s * s)
        p_plat = LAMBDA_PLATEAU * omega

        both = rest & in_ref & flat           # confounded region
        cont_only = rest & in_ref & ~flat     # on the reference, clearly above now
        plat_only = rest & ~in_ref            # off the reference, incl. rise-then-
        #                                       fall-back and fall-then-recover paths
        out[h, 0] = cont_only.mean() + (1.0 - p_plat) * both.mean()
        out[h, 1] = reacc.mean()
        out[h, 2] = plat_only.mean() + p_plat * both.mean()
        out[h, 3] = peak.mean()
        print(f"    h=+{h+1}  ref {ref:+.3f}  band {band:.3f}  s {s:.3f}  "
              f"omega {omega:.3f}  P(plat|confounded) {p_plat:.3f}  "
              f"confounded mass {both.mean():.3f}")
        run_max_prev = np.maximum(run_max_prev, L)

    # +1 peak damping (see PEAK_H1_DAMP above)
    move = PEAK_H1_DAMP * out[0, 3]
    out[0, 3] -= move
    out[0, 2] += move
    return out


# ---------------------------------------------------------------------------
# 10.  MAIN
# ---------------------------------------------------------------------------
def country_scope():
    """Affected countries = those with ACTIVE / ONGOING transmission and not
    formally closed.  Single imported / recovered cases are excluded and the
    exclusion is stated.  Status is read from spread_summary.json, which is the
    INSP / WHO / Africa CDC-derived record in this repository."""
    banner("0.  COUNTRY SCOPE")
    recs = json.load(open(os.path.join(REPO, "data", "spread-summaries",
                                       "spread_summary.json")))
    ug = list(csv.DictReader(open(os.path.join(
        REPO, "data", "processed", "uganda", "numerical_data_uganda_cases.csv"))))
    ug_last_case = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
    ug_end = max(r["date"] for r in ug)
    included = []
    for r in recs:
        if r.get("location_level") != "country":
            continue
        c, st = r["location"], r["status"]
        last = r.get("last_confirmed_case_date")
        if c == "DRC":
            note = "INCLUDED - active, seven affected provinces, 62/167 health zones"
            included.append(c)
        elif c == "Uganda":
            note = ("EXCLUDED - chain FORMALLY CLOSED.  spread_summary.json "
                    "(Africa CDC executive situation briefs No. 75 and No. 76): "
                    "'Uganda's Ministry of Health declared its outbreak over on "
                    "28 July 2026 so that Uganda's figures are retained only as "
                    "historical cumulative totals'.  The country record carries "
                    f"status 'ended', last confirmed case {last}; the in-repo dashboard "
                    f"(data/processed/uganda/) shows 0 new confirmed cases on every "
                    f"day from {ug_last_case} to its last update {ug_end}, "
                    "cumulative frozen at 20 confirmed cases / 2 deaths, 18 "
                    "recoveries, 0 current admissions, 0 active contacts under "
                    "follow-up and 821/831 contacts having completed 21-day "
                    "follow-up.  Two full 42-day EVD periods have elapsed since "
                    f"{ug_last_case}.  No series is available to anchor on and "
                    "there is no ongoing transmission to forecast a turn in.")
        elif c == "France":
            note = (f"EXCLUDED - single imported case ({last}), status 'ended', "
                    "no local transmission.")
        elif c == "Germany":
            note = ("EXCLUDED - single imported medevac case (US humanitarian "
                    "worker evacuated from Bunia to Frankfurt University "
                    "Hospital), no local transmission, no case dates recorded, "
                    "and Germany does not appear in WHO's country summary table.")
        else:
            note = f"status {st}"
        print(f"  {c:<10} status={st:<8} last confirmed case={str(last):<12}\n"
              f"      {note}\n")
    print(f"  -> countries carried into the forecast: {included}  "
          f"({len(included)} x 40 = {40 * len(included)} rows)")
    return included


def main():
    country_scope()
    cc, dd = load_series()
    start, end = min(cc), max(cc)
    assert end == ANCHOR_DATE, f"series ends {end}, expected {ANCHOR_DATE}"
    CC, interp_c = fill_gaps(cc, start, end)
    DD, interp_d = fill_gaps(dd, start, end)
    days = sorted(CC)

    insp = parse_insp_daily()
    n_bad = reconcile(cc, dd, insp)

    inc_c = [CC[days[i]] - CC[days[i - 1]] for i in range(1, len(days))]
    inc_d = [DD[days[i]] - DD[days[i - 1]] for i in range(1, len(days))]
    idays = days[1:]
    for day, v in HARMONISATION_CASES.items():
        inc_c[idays.index(day)] -= v
    for day, v in HARMONISATION_DEATHS.items():
        inc_d[idays.index(day)] -= v
    ai = idays.index(ANCHOR_DATE)

    banner("2.  ANCHOR AND WEEKLY SERIES  (Sunday..Saturday, harmonisations netted)")
    print(f"  anchor_date  {ANCHOR_DATE} (Saturday)")
    print(f"  cumulative   {cc[ANCHOR_DATE]:,} confirmed cases / "
          f"{dd[ANCHOR_DATE]:,} confirmed deaths  "
          f"(crude CFR {100 * dd[ANCHOR_DATE] / cc[ANCHOR_DATE]:.1f}%)")
    print(f"  interpolated gap days in the whole series: "
          f"{[str(d) for d in interp_c]}")
    print("  the anchor window 2026-09-06..2026-09-12 is a FULL 7-day Sun-Sat week "
          "(no 6-of-7 problem, unlike the 2026-09-08 round)\n")
    print(f"  {'week':<26}{'cases':>8}{'WoW':>8}{'deaths':>9}{'WoW':>8}"
          f"{'D/C':>7}")
    wk, e = [], ANCHOR_DATE
    while e - dt.timedelta(6) >= D("2026-07-19"):
        s = e - dt.timedelta(6)
        i = idays.index(e)
        wk.append((s, e, r7(inc_c, i), r7(inc_d, i)))
        e -= dt.timedelta(7)
    wk.reverse()
    wow_c, wow_d = [], []
    for j, (s, e, c, k) in enumerate(wk):
        rc = c / wk[j - 1][2] if j else None
        rk = k / wk[j - 1][3] if j else None
        if rc:
            wow_c.append(math.log(rc))
            wow_d.append(math.log(rk))
        print(f"  {str(s)+' .. '+str(e):<26}{c:>8.0f}"
              f"{(f'{rc:.3f}' if rc else '   -  '):>8}{k:>9.0f}"
              f"{(f'{rk:.3f}' if rk else '   -  '):>8}{k / c:>7.3f}")
    print(f"\n  measured week-to-week log noise over these weeks: "
          f"cases sd={np.std(wow_c, ddof=1):.3f}, deaths sd={np.std(wow_d, ddof=1):.3f}"
          f"  -> bands k_cases={K_CASES}, k_deaths={K_DEATHS}")

    banner("3.  Rt (Cori et al. 2013), gamma SI mean 15.3 sd 9.3 (WHO ERT 2014)")
    Rc, Rcl, Rch = cori_rt(inc_c)
    Rd, Rdl, Rdh = cori_rt(inc_d)
    print(f"  {'date':<12}{'Rt cases':>10}{'  95% CI':>18}{'Rt deaths':>11}{'  95% CI':>18}")
    for i in range(ai - 20, ai + 1):
        print(f"  {str(idays[i]):<12}{Rc[i]:>10.3f}"
              f"   [{Rcl[i]:.3f}, {Rch[i]:.3f}]"
              f"{Rd[i]:>11.3f}   [{Rdl[i]:.3f}, {Rdh[i]:.3f}]")

    banner("4.  REFERENCE REGIME g0")
    g0_c, _ = growth_panel(inc_c, ai, Rc[ai], "CASES")
    g0_d, _ = growth_panel(inc_d, ai, Rd[ai], "DEATHS")

    banner("5.  CHANGE-POINT (Chow) SCAN of log R7")
    for nm, inc in (("cases", inc_c), ("deaths", inc_d)):
        for span in (28, 35, 42):
            bd, F, s1, s2 = chow_scan(inc, ai, idays, span=span)
            print(f"  {nm:<7} span {span}d: break {bd}  F={F:6.1f}  "
                  f"slope before {s1:+.4f}/wk -> after {s2:+.4f}/wk")
    i0 = idays.index(D("2026-08-29"))
    for nm, inc in (("cases", inc_c), ("deaths", inc_d)):
        ys = [math.log(r7(inc, j)) for j in range(i0, ai + 1)]
        xs = list(range(len(ys)))
        lr = stats.linregress(xs, ys)
        half = len(ys) // 2
        a1 = stats.linregress(xs[:half + 1], ys[:half + 1])
        a2 = stats.linregress(xs[half:], ys[half:])
        print(f"  {nm:<7} 29 Aug -> anchor: {lr.slope * 7:+.4f}/wk (p={lr.pvalue:.4f}); "
              f"first half {a1.slope * 7:+.4f} | second half {a2.slope * 7:+.4f}")

    banner("6.  PROVINCIAL DECOMPOSITION (Chowell et al. 2015: asynchronous components)")
    weeks = provincial_weeks(insp, inc_c, idays, n_weeks=4)
    print(f"  {'week':<26}" + "".join(f"{p:>13}" for p in PROVS) + f"{'total':>9}")
    for s, e, agg, missing in weeks:
        tot = sum(agg.values())
        print(f"  {str(s)+' .. '+str(e):<26}"
              + "".join(f"{agg[p]:>13.0f}" for p in PROVS) + f"{tot:>9.0f}"
              + (f"   [pro-rata: {', '.join(str(m) for m in missing)}]" if missing else ""))
    print("\n  provincial weekly log-growth (last week vs previous):")
    a_last, a_prev = weeks[-1][2], weeks[-2][2]
    for p in PROVS:
        if a_prev[p] > 0 and a_last[p] > 0:
            print(f"    {p:<13} {a_prev[p]:7.0f} -> {a_last[p]:7.0f}   "
                  f"{math.log(a_last[p] / a_prev[p]):+.3f}/wk")
    a_3 = weeks[-3][2]
    print("\n  two-week trend:")
    for p in ("Ituri", "North Kivu"):
        print(f"    {p:<13} {a_3[p]:7.0f} -> {a_prev[p]:7.0f} -> {a_last[p]:7.0f}   "
              f"{math.log(a_last[p] / a_3[p]) / 2:+.3f}/wk")

    comp0 = {
        "Ituri": a_last["Ituri"],
        "North Kivu": a_last["North Kivu"],
        "Haut-Uele": a_last["Haut-Uele"],
        "Other": a_last["Tshopo"] + a_last["Bas-Uele"] + a_last["Sud Ubangi"],
    }
    anchor_cases = r7(inc_c, ai)
    anchor_deaths = r7(inc_d, ai)
    assert abs(sum(comp0.values()) - anchor_cases) < 1.0, \
        (sum(comp0.values()), anchor_cases)
    print(f"\n  components sum to {sum(comp0.values()):.0f} = anchor R7 "
          f"{anchor_cases:.0f}  OK")

    banner("7.  CONFOUNDER LEDGER")
    for name, direction, ev in CONFOUNDERS:
        print(f"  * {name}\n      direction: {direction}\n      {ev}")

    banner("8.  MONTE CARLO")
    global RHO_ANCHOR
    prev_cases = r7(inc_c, ai - 7)
    RHO_ANCHOR = anchor_deaths / (SHARE_SAME * anchor_cases
                                  + (1 - SHARE_SAME) * prev_cases)
    print(f"  community-death share (7-12 Sep, INSP) = {SHARE_SAME:.3f}")
    print(f"  rho solved from the anchor = {RHO_ANCHOR:.4f}  "
          f"(deaths {anchor_deaths:.0f} / coupled cases "
          f"{SHARE_SAME * anchor_cases + (1 - SHARE_SAME) * prev_cases:.0f})")
    print(f"  N_SIM = {N_SIM:,}   seed = {SEED}")
    for k, (gs, mm, ms, phi, sg) in COMPONENT_SPEC.items():
        print(f"    {k:<12} level {comp0[k]:7.0f}  g_start {gs:+.3f}  "
              f"m~N({mm:+.3f},{ms:.3f}) clip{M_CLIP[k]}  phi {phi:.2f}  sigma {sg:.2f}")

    C0, cases, deaths = simulate(comp0, prev_cases, g0_c, g0_d)
    h_eff = [8 / 7, 15 / 7, 22 / 7, 29 / 7]
    print("\n  simulated weekly totals (median and 80% interval):")
    for h, hd in enumerate(HORIZON_DATES):
        qc = np.percentile(cases[:, h], [10, 50, 90])
        qd = np.percentile(deaths[:, h], [10, 50, 90])
        print(f"    +{h+1} {hd}  cases {qc[1]:6.0f} [{qc[0]:5.0f}, {qc[2]:5.0f}]"
              f"   deaths {qd[1]:6.0f} [{qd[0]:5.0f}, {qd[2]:5.0f}]")

    pc = classify(anchor_cases, cases, g0_c, K_CASES, h_eff)
    pd_ = classify(anchor_deaths, deaths, g0_d, K_DEATHS, h_eff)

    banner("9.  RAW REGIME PROBABILITIES FROM THE SIMULATOR")
    for lbl, P in (("cases", pc), ("deaths", pd_)):
        print(f"  {lbl}")
        print(f"    {'h':<4}{'continued':>11}{'reaccel':>10}{'plateau':>10}"
              f"{'peak_dec':>10}{'any_change':>12}")
        for h in range(4):
            print(f"    +{h+1:<3}{P[h,0]:>11.3f}{P[h,1]:>10.3f}{P[h,2]:>10.3f}"
                  f"{P[h,3]:>10.3f}{1 - P[h,0]:>12.3f}")

    # -----------------------------------------------------------------------
    # 10.  JUDGEMENT ADJUSTMENTS  (documented, small, and signed)
    # -----------------------------------------------------------------------
    # (a) Parag & Donnelly 2022: "resurgence cannot be reliably detected without
    #     significant delays of the order of the generation time of the disease"
    #     (~15 d here).  At +1 (8 d < one generation interval) the REPORTED series
    #     is unlikely to have moved far enough for a change to be visible, so
    #     shrink the +1 change mass toward continued_trend.
    # (b) Roosa et al. 2020: every model in a published DRC ensemble missed the
    #     Feb-2019 North Kivu resurgence -> error here is asymmetric to the
    #     UPSIDE; shift a little mass from plateau/peak_decline into
    #     reacceleration at +2..+4.
    SHRINK_H1 = 0.90      # multiply +1 change mass by this, return it to continued
    UPSIDE_TILT = 0.02    # absolute mass moved into reacceleration at +2..+4

    def adjust(P):
        Q = P.copy()
        for h in range(4):
            if h == 0:
                chg = Q[h, 1:].sum()
                Q[h, 1:] *= SHRINK_H1
                Q[h, 0] += chg * (1 - SHRINK_H1)
            else:
                take = min(UPSIDE_TILT, 0.5 * (Q[h, 2] + Q[h, 3]))
                share = Q[h, 2] + Q[h, 3]
                if share > 0:
                    Q[h, 2] -= take * Q[h, 2] / share
                    Q[h, 3] -= take * Q[h, 3] / share
                    Q[h, 1] += take
        return Q

    pc, pd_ = adjust(pc), adjust(pd_)

    # (c) Case-to-death lag constraint: a death regime change is no more probable
    #     than the corresponding case change at the same horizon.  Because 68.3%
    #     of confirmed deaths are community deaths confirmed by post-mortem swab -
    #     where the death IS the detection event and enters both series the same
    #     day - the effective lag is short and the discount is small, but the
    #     constraint is enforced exactly.
    for h in range(4):
        chg_c = 1 - pc[h, 0]
        chg_d = 1 - pd_[h, 0]
        if chg_d > chg_c:
            sc = chg_c / chg_d if chg_d > 0 else 0.0
            pd_[h, 1:] *= sc
            pd_[h, 0] = 1 - pd_[h, 1:].sum()

    # (d) Calibration floor/ceiling: never 0.00 or 1.00 on a reported outbreak
    #     series with this many live confounders.
    def clip_interior(P, lo=0.02, hi=0.97):
        Q = P.copy()
        for h in range(4):
            Q[h] = np.clip(Q[h], lo, None)
            Q[h] /= Q[h].sum()
            Q[h] = np.clip(Q[h], None, hi)
            Q[h] /= Q[h].sum()
        return Q

    pc, pd_ = clip_interior(pc), clip_interior(pd_)

    # round to 2 dp, restoring coherence exactly on the largest change component
    def finalise(P):
        rows = []
        for h in range(4):
            cont = round(float(P[h, 0]), 2)
            comp = [round(float(P[h, 1]), 2), round(float(P[h, 2]), 2),
                    round(float(P[h, 3]), 2)]
            want = round(1.0 - cont, 2)
            diff = round(want - sum(comp), 2)
            if abs(diff) >= 0.005:
                j = int(np.argmax(comp))
                comp[j] = round(comp[j] + diff, 2)
            rows.append({"continued_trend": cont,
                         "any_substantial_change": want,
                         "reacceleration": comp[0],
                         "plateau": comp[1],
                         "peak_decline": comp[2]})
        return rows

    final = {"cases": finalise(pc), "deaths": finalise(pd_)}

    banner("10.  FINAL PROBABILITIES")
    for metric in ("cases", "deaths"):
        print(f"  DRC / {metric}")
        print(f"    {'h':<4}{'date':<13}{'cont':>7}{'any':>7}{'plat':>7}"
              f"{'peak':>7}{'reacc':>7}")
        for h, row in enumerate(final[metric]):
            print(f"    +{h+1:<3}{str(HORIZON_DATES[h]):<13}"
                  f"{row['continued_trend']:>7.2f}{row['any_substantial_change']:>7.2f}"
                  f"{row['plateau']:>7.2f}{row['peak_decline']:>7.2f}"
                  f"{row['reacceleration']:>7.2f}")

    # -----------------------------------------------------------------------
    # 11.  EMIT THE CSV
    # -----------------------------------------------------------------------
    out_dir = os.path.join(REPO, "forecasts", "turning_points")
    out_path = os.path.join(out_dir, f"{FORECAST_DATE}_full.csv")
    n = 1
    while os.path.exists(out_path):
        n += 1
        out_path = os.path.join(out_dir, f"{FORECAST_DATE}_full_v{n}.csv")
    EVENTS = ["continued_trend", "any_substantial_change", "plateau",
              "peak_decline", "reacceleration"]
    with open(out_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                    "metric", "event", "horizon", "horizon_date", "probability"])
        for metric in ("cases", "deaths"):
            for h, hd in enumerate(HORIZON_DATES):
                dfa = (hd - ANCHOR_DATE).days
                for ev in EVENTS:
                    w.writerow([FORECAST_DATE, ANCHOR_DATE, dfa, "DRC", metric,
                                ev, f"+{h+1}", hd,
                                f"{final[metric][h][ev]:.2f}"])
    print(f"\n  wrote {out_path}")

    # -----------------------------------------------------------------------
    # 12.  SELF-CHECK
    # -----------------------------------------------------------------------
    banner("11.  SELF-CHECK")
    rows = list(csv.DictReader(open(out_path)))
    ok = True
    hdr = open(out_path).readline().strip()
    exp = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,"
           "horizon,horizon_date,probability")
    print(f"  header matches        : {hdr == exp}")
    ok &= hdr == exp
    print(f"  row count == 40       : {len(rows) == 40}  ({len(rows)})")
    ok &= len(rows) == 40
    for metric in ("cases", "deaths"):
        for h in range(4):
            hz = f"+{h+1}"
            sub = {r["event"]: float(r["probability"]) for r in rows
                   if r["metric"] == metric and r["horizon"] == hz}
            c, a = sub["continued_trend"], sub["any_substantial_change"]
            parts = sub["plateau"] + sub["peak_decline"] + sub["reacceleration"]
            t1 = abs(c + a - 1.0) <= 0.011
            t2 = abs(a - parts) <= 0.011
            t3 = all(0.0 <= v <= 1.0 for v in sub.values())
            ok &= t1 and t2 and t3
            print(f"  {metric:<6} {hz}: cont+any=1 {t1}  any=p+pd+re {t2}  "
                  f"in [0,1] {t3}")
    for h in range(4):
        hz = f"+{h+1}"
        ac = float(next(r["probability"] for r in rows if r["metric"] == "cases"
                        and r["horizon"] == hz
                        and r["event"] == "any_substantial_change"))
        ad = float(next(r["probability"] for r in rows if r["metric"] == "deaths"
                        and r["horizon"] == hz
                        and r["event"] == "any_substantial_change"))
        good = ad <= ac + 1e-9
        ok &= good
        print(f"  lag constraint {hz}: deaths {ad:.2f} <= cases {ac:.2f}  {good}")
    print(f"  reconciliation mismatches: {n_bad}")
    print(f"\n  ALL CHECKS PASS: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
