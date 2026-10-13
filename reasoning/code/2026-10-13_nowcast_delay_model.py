#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease (BDBV) outbreak in the Democratic Republic of the
Congo.

forecast_date        2026-10-13  (Tuesday; pipeline runtime contract)
information cutoff   2026-10-13 00:00 UTC
anchor_date          2026-10-10  (latest DRC series date on/before the cutoff that
                                  reports cumulative confirmed cases or deaths)
anchor               8 978 confirmed cases / 4 336 confirmed deaths
current_week_ending  2026-10-11  (latest Sunday on/before forecast_date; epi week 41,
                                  Mon 5 Oct - Sun 11 Oct 2026)
cohort               cases with symptom onset (deaths with date of death) in
                     2026-10-05 .. 2026-10-11 that will EVENTUALLY be reported as
                     confirmed.  Never-reported cases / deaths are NOT the target of
                     this task (separate underreporting task) and are EXCLUDED from
                     the denominator; `p_perm_diag` below reproduces the
                     pre-2026-09-29 ("true cohort") parameterisation as a
                     reconciliation diagnostic only.

OUTPUT
    forecasts/future_underreporting/2026-10-13_full.csv          (18 rows, DRC only)

METHOD (occurrence-date nowcasting with a parametric delay PMF)
    DRC publishes a *report-date cumulative* series and there is no public reporting
    triangle for this outbreak, so the delay distribution cannot be estimated from a
    triangle.  It is SPECIFIED parametrically from (a) in-repo pipeline evidence for
    epi week 41 and (b) published EVD / nowcasting delay benchmarks, then propagated
    by Monte Carlo over parameter uncertainty.  Each conditional probability is
    evaluated analytically, so the only Monte Carlo noise is over parameters.

    For one cohort member with occurrence day j (0 = Mon 5 Oct ... 6 = Sun 11 Oct,
    uniform within the week):

        with prob q        -> lumpy database-harmonisation / batch channel,
                              D ~ Uniform(a_h, b_h) days
        with prob (1 - q)  -> routine pipeline,
                              cases : D ~ Lognormal(median m, sigma s)
                              deaths: w_com * Lognormal(m_com, s_com)
                                    + (1 - w_com) * Lognormal(m_cte, s_cte)

    Present in EW41's own report iff j + D <= 6 (the report covering through
    Sun 11 Oct); present by the end of horizon week +k iff j + D <= 6 + 7k.  Hence,
    INSIDE EVERY DRAW

        u0  = 1 - P(j + D <= 6)
        l_k =     P(j + D <= 6 + 7k) - P(j + D <= 6 + 7(k-1))
        s_k = u0 - sum_{i<=k} l_i = 1 - P(j + D <= 6 + 7k)

    so  u0 = sum_k l_k + s_4  and  s_k = u0 - sum_{j<=k} l_j  hold EXACTLY, and
    because s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise they also hold at every
    quantile level.

DATA DISCIPLINE
    * Every current-outbreak figure traces to a file under data/ in this repository.
    * Web sources are used ONLY for methodology and for external delay benchmarks;
      no current-outbreak count is taken from the web.  They are listed in
      reasoning/2026-10-13_future-underreporting-full.md section 8.
    * Public-health safety boundary: only population-level surveillance quantities
      (counts, coverage shares, turnaround proxies) are used.  No laboratory,
      clinical, sample-handling or other operational protocol detail is used,
      stored or reproduced anywhere in this script.

Deterministic: numpy seed 20261013.
"""

import csv
import datetime as dt
import os

import numpy as np
from scipy.stats import norm

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-10-13_full.csv")

FORECAST_DATE = dt.date(2026, 10, 13)
CUTOFF = dt.date(2026, 10, 13)
CURRENT_WEEK_ENDING = dt.date(2026, 10, 11)      # latest Sunday on/before forecast_date
COHORT_START = CURRENT_WEEK_ENDING - dt.timedelta(days=6)   # Mon 5 Oct 2026
COUNTRY = "DRC"
SEED = 20261013
NDRAW = 200_000
NDRAW_SENS = 60_000

HORIZON_WEEK_ENDING = [CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k) for k in range(1, 5)]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

rule = lambda c="-": c * 86


def head(t):
    print()
    print(rule("="))
    print(t)
    print(rule("="))


# =============================================================================
# 0.  REFERENCE SERIES
# =============================================================================
head("0.  REFERENCE SERIES  data/processed/DRC_numerical_data_daily.csv")

rows = list(csv.DictReader(open(SERIES)))
series = {}      # date -> (cases, deaths)
iso = {}         # date -> suspected cases in isolation
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    c = r["national_cumulative_confirmed_cases"].strip()
    k = r["national_cumulative_confirmed_deaths"].strip()
    series[d] = (int(c) if c else None, int(k) if k else None)
    v = r["national_suspected_cases_in_isolation"].strip()
    iso[d] = int(v) if v else None

dates_with_counts = sorted(d for d, v in series.items() if v[0] is not None or v[1] is not None)
ANCHOR_DATE = max(d for d in dates_with_counts if d <= CUTOFF)
ANCHOR_CASES, ANCHOR_DEATHS = series[ANCHOR_DATE]
print(f"rows                  {len(rows)}   span {min(series)} .. {max(series)}")
print(f"anchor_date           {ANCHOR_DATE}  ({ANCHOR_DATE.strftime('%A')})")
print(f"anchor                {ANCHOR_CASES} confirmed cases / {ANCHOR_DEATHS} confirmed deaths")
print(f"current_week_ending   {CURRENT_WEEK_ENDING}  (epi week 41, {COHORT_START} .. {CURRENT_WEEK_ENDING})")
print(f"days of EW41 present in the series: "
      f"{sum(1 for i in range(7) if series.get(COHORT_START + dt.timedelta(days=i), (None,))[0] is not None)} of 7")

MISSING_IN_WEEK = [COHORT_START + dt.timedelta(days=i) for i in range(7)
                   if series.get(COHORT_START + dt.timedelta(days=i), (None, None))[0] is None]
print(f"EW41 dates with NO cumulative case value in the file: "
      f"{', '.join(str(d) for d in MISSING_IN_WEEK)}")
print("  -> 2026-10-07 / 2026-10-08: the INSP parser returned the spurious values 4 and 2 and the")
print("     GitHub mirror (INRB-UMIE/BDBV2026-Data) was NOT downloaded this run")
print("     (metadata github.files[*].downloaded_this_run = false, latest_date = 2026-10-06),")
print("     so both cells are blank.   2026-10-11 (Sunday): not yet reported at the cutoff.")


# =============================================================================
# 1.  DAILY SITREP TABLE FOR EW40 AND EW41 (transcribed from the in-repo summaries)
# =============================================================================
head("1.  DAILY SITREP TABLE, EW40 AND EW41  (in-repo qualitative summaries)")

# Provenance of every column below (all paths relative to the repository root):
#   samples, positives            data/npi-summaries/npi_summary.json entry 5
#                                 (national, daily samples received+analysed and positives)
#                                 corroborated by data/context-summaries/context_summary.json entry 265
#   community / intra-CTE deaths  data/spread-summaries/spread_summary.json entry 0
#                                 (daily INSP SitRep narrative, N 137 .. N 149)
#   cum_cases / cum_deaths        same entry 0 (narrative cumulative totals)
# 2026-10-03 (Saturday): NO SitRep for that reporting day exists anywhere in the repo;
#   its increment is recovered below from the 2026-10-04 cumulative.
DAILY = {
    # date            sitrep  samples  positives  community  intraCTE  cum_cases  cum_deaths
    dt.date(2026, 9, 28): (137, 380, 55, 17, 13, 8171, 3954),
    dt.date(2026, 9, 29): (138, 328, 53, 22, 6, 8224, 3982),
    dt.date(2026, 9, 30): (139, 474, 76, 28, 8, 8300, 4018),
    dt.date(2026, 10, 1): (140, 452, 76, 19, 5, 8376, 4042),
    dt.date(2026, 10, 2): (141, 323, 66, 22, 16, 8442, 4080),
    # 2026-10-03  N 142 : not published / not in the repository
    dt.date(2026, 10, 4): (143, 331, 59, 23, 11, 8603, 4148),
    dt.date(2026, 10, 5): (144, 311, 62, 20, 10, 8665, 4178),
    dt.date(2026, 10, 6): (145, 523, 63, 17, 10, 8728, 4205),
    dt.date(2026, 10, 7): (146, 393, 59, 26, 11, 8787, 4242),
    dt.date(2026, 10, 8): (147, 390, 58, 14, 19, 8845, 4275),
    dt.date(2026, 10, 9): (148, 431, 69, 30, 10, 8914, 4315),
    dt.date(2026, 10, 10): (149, 445, 64, 13, 8, 8978, 4336),
}

EW40 = [COHORT_START - dt.timedelta(days=7 - i) for i in range(7)]      # 28 Sep .. 4 Oct
EW41 = [COHORT_START + dt.timedelta(days=i) for i in range(7)]          # 5 Oct .. 11 Oct
EW40_OBS = [d for d in EW40 if d in DAILY]
EW41_OBS = [d for d in EW41 if d in DAILY]

print(f"{'date':12} {'N':>4} {'samp':>5} {'pos':>4} {'com':>4} {'cte':>4} "
      f"{'cumC':>6} {'cumD':>6} {'dC':>4} {'dD':>4} {'pos=dC':>7} {'com+cte=dD':>11}")
_okA = _okB = True
for d in EW40_OBS + EW41_OBS:
    n, sa, po, co, ct, cc, cd = DAILY[d]
    prev = d - dt.timedelta(days=1)
    if prev in DAILY:
        dC, dD = cc - DAILY[prev][5], cd - DAILY[prev][6]
        a, b = (po == dC), (co + ct == dD)
        _okA &= a
        _okB &= b
        print(f"{str(d):12} {n:4d} {sa:5d} {po:4d} {co:4d} {ct:4d} {cc:6d} {cd:6d} "
              f"{dC:4d} {dD:4d} {'YES' if a else 'no':>7} {'YES' if b else 'no':>11}")
    else:
        print(f"{str(d):12} {n:4d} {sa:5d} {po:4d} {co:4d} {ct:4d} {cc:6d} {cd:6d} "
              f"{'-':>4} {'-':>4} {'(no prev day)':>7}")
print(f"\nselfcheck_axis1  day's case increment == day's national laboratory positives : "
      f"{'YES' if _okA else 'NO'}")
print(f"selfcheck_axis2  community + intra-CTE deaths == day's death increment       : "
      f"{'YES' if _okB else 'NO'}")
assert _okA and _okB

# --- the narrative cumulatives must agree with the reference series wherever the
#     series carries a value, and must FILL the two blank cells -------------------
_okC = True
for d in EW40_OBS + EW41_OBS:
    sc, sd = series.get(d, (None, None))
    if sc is not None:
        _okC &= (sc == DAILY[d][5]) and (sd == DAILY[d][6])
print(f"selfcheck_axis3  narrative cumulative == reference-series cumulative wherever "
      f"the series has one : {'YES' if _okC else 'NO'}")
assert _okC
BLANK_FILLED = {d: (DAILY[d][5], DAILY[d][6]) for d in MISSING_IN_WEEK if d in DAILY}
print(f"blank cells recovered from the in-repo narrative: "
      + "; ".join(f"{d} -> {v[0]} / {v[1]}" for d, v in BLANK_FILLED.items()))

# --- 2026-10-03: recover the unpublished Saturday from the 4 Oct cumulative ------
OCT3_CASES = DAILY[dt.date(2026, 10, 4)][5] - DAILY[dt.date(2026, 10, 2)][5] - DAILY[dt.date(2026, 10, 4)][2]
_d4 = DAILY[dt.date(2026, 10, 4)]
OCT3_DEATHS = _d4[6] - DAILY[dt.date(2026, 10, 2)][6] - (_d4[3] + _d4[4])
print(f"\n2026-10-03 (Sat, no SitRep in the repo) recovered by difference: "
      f"{OCT3_CASES} confirmed cases, {OCT3_DEATHS} confirmed deaths")
print(f"  -> {OCT3_CASES} is the largest single-day case count since the 2026-07-22 batch dump; "
      f"it is a report-gap catch-up, not a measured day.")

DAY_CASES = {d: DAILY[d][2] for d in DAILY}
DAY_DEATHS = {d: DAILY[d][3] + DAILY[d][4] for d in DAILY}
DAY_CASES[dt.date(2026, 10, 3)] = OCT3_CASES
DAY_DEATHS[dt.date(2026, 10, 3)] = OCT3_DEATHS


# =============================================================================
# 2.  WEEKLY REPORT-DATE INCREMENTS AND THE SUNDAY-COMPLETION RULE
# =============================================================================
head("2.  WEEKLY REPORT-DATE INCREMENTS, SUNDAY SHARE, COMPLETION OF EW41")


def cum_on_or_before(day, idx):
    best = None
    for d in sorted(series):
        if d <= day and series[d][idx] is not None:
            best = series[d][idx]
    return best


WEEK_ENDS = [dt.date(2026, 8, 2) + dt.timedelta(days=7 * i) for i in range(10)]   # EW31..EW40
LBL = {w: f"EW{31 + i}" for i, w in enumerate(WEEK_ENDS)}
print(f"{'week':6} {'ending':12} {'dCases':>7} {'dDeaths':>8} {'SunC':>5} {'SunD':>5} "
      f"{'shareC':>7} {'shareD':>7}")
shareC, shareD = [], []
for w in WEEK_ENDS:
    p = w - dt.timedelta(days=7)
    dC = cum_on_or_before(w, 0) - cum_on_or_before(p, 0)
    dD = cum_on_or_before(w, 1) - cum_on_or_before(p, 1)
    if w == dt.date(2026, 10, 4):
        # EW40's Saturday row (2026-10-03) is absent from the series, so the Sunday
        # increment is taken from SitRep N 143 (in-repo narrative) rather than from a
        # series difference.  Everything else is a pure series difference.
        sC, sD = DAY_CASES[w], DAY_DEATHS[w]
        tag = "*"
    else:
        sC = cum_on_or_before(w, 0) - cum_on_or_before(w - dt.timedelta(days=1), 0)
        sD = cum_on_or_before(w, 1) - cum_on_or_before(w - dt.timedelta(days=1), 1)
        tag = " "
    shareC.append(sC / dC)
    shareD.append(sD / dD)
    print(f"{LBL[w]:6} {str(w):12} {dC:7d} {dD:8d} {sC:5d} {sD:5d} "
          f"{sC/dC:7.4f} {sD/dD:7.4f} {tag}")

SUN_C = float(np.mean(shareC))
SUN_D = float(np.mean(shareD))
print(f"\nmean Sunday share, EW31-EW40 :  cases {SUN_C:.4f}   deaths {SUN_D:.4f}")
print("(* EW40's Sunday increment comes from SitRep N 143 because the 2026-10-03 row is absent)")

EW41_C_OBS = DAILY[dt.date(2026, 10, 10)][5] - DAILY[dt.date(2026, 10, 4)][5]
EW41_D_OBS = DAILY[dt.date(2026, 10, 10)][6] - DAILY[dt.date(2026, 10, 4)][6]
EW41_C_FULL = EW41_C_OBS / (1 - SUN_C)
EW41_D_FULL = EW41_D_OBS / (1 - SUN_D)
print(f"\nEW41 Mon-Sat observed (series + recovered blanks): "
      f"{EW41_C_OBS} cases, {EW41_D_OBS} deaths")
print(f"EW41 completed with the mean Sunday share       : "
      f"{EW41_C_FULL:.1f} cases, {EW41_D_FULL:.1f} deaths")

# --- leave-one-out backtest of the Sunday-completion rule -----------------------
print("\nleave-one-out backtest of the Sunday rule (predict week w with the mean share of the others):")
errC, errD = [], []
for i, w in enumerate(WEEK_ENDS):
    mC = float(np.mean([s for j, s in enumerate(shareC) if j != i]))
    mD = float(np.mean([s for j, s in enumerate(shareD) if j != i]))
    p = w - dt.timedelta(days=7)
    tC = cum_on_or_before(w, 0) - cum_on_or_before(p, 0)
    tD = cum_on_or_before(w, 1) - cum_on_or_before(p, 1)
    oC = tC - (DAY_CASES[w] if w == dt.date(2026, 10, 4)
               else cum_on_or_before(w, 0) - cum_on_or_before(w - dt.timedelta(days=1), 0))
    oD = tD - (DAY_DEATHS[w] if w == dt.date(2026, 10, 4)
               else cum_on_or_before(w, 1) - cum_on_or_before(w - dt.timedelta(days=1), 1))
    eC, eD = oC / (1 - mC) / tC - 1, oD / (1 - mD) / tD - 1
    errC.append(eC)
    errD.append(eD)
    print(f"   {LBL[w]:6} cases {eC:+7.2%}   deaths {eD:+7.2%}")
print(f"   mean |error|   cases {np.mean(np.abs(errC)):.2%}   deaths {np.mean(np.abs(errD)):.2%}")
print("   The completion feeds the implied-count arithmetic (section 8) ONLY; the published")
print("   fractions do not depend on it, horizon 0 being defined as the report through Sun 11 Oct.")

# --- score the previous run's completion of EW40 --------------------------------
PREV_EW40_PRED_C, PREV_EW40_PRED_D = 448.1, 223.2       # reasoning/2026-10-06_...md section 3.1
REAL_EW40_C = cum_on_or_before(dt.date(2026, 10, 4), 0) - cum_on_or_before(dt.date(2026, 9, 27), 0)
REAL_EW40_D = cum_on_or_before(dt.date(2026, 10, 4), 1) - cum_on_or_before(dt.date(2026, 9, 27), 1)
print(f"\nSCORING the 2026-10-06 run's Sat+Sun completion of EW40:")
print(f"   predicted {PREV_EW40_PRED_C:.1f} cases / {PREV_EW40_PRED_D:.1f} deaths   ->   "
      f"realised {REAL_EW40_C} / {REAL_EW40_D}   "
      f"error {PREV_EW40_PRED_C/REAL_EW40_C-1:+.1%} / {PREV_EW40_PRED_D/REAL_EW40_D-1:+.1%}")
print(f"   The case miss is entirely the unpublished Saturday 3 Oct ({OCT3_CASES} confirmations).")
print(f"   External coherence (in-repo, spread_summary entry 0): WHO AFRO external situation")
print(f"   report 21, data as of 4 Oct 2026, publishes '487 confirmed cases and 224 confirmed")
print(f"   deaths ... in the week ending 4 October' - exactly the series increments above.")


# =============================================================================
# 3.  LABORATORY SIGNAL, ALERT CASCADE, DEATH CHANNELS  (delay-shape evidence)
# =============================================================================
head("3.  DELAY-SHAPE EVIDENCE, EW40 vs EW41")

def lab(days):
    s = sum(DAILY[d][1] for d in days)
    p = sum(DAILY[d][2] for d in days)
    return s, p, p / s, s / p, s / len(days)

s40, p40, pos40, tpc40, spd40 = lab(EW40_OBS)
s41, p41, pos41, tpc41, spd41 = lab(EW41_OBS)
print("3.1  Laboratory throughput and positivity (national, published reporting days)")
print(f"     {'week':6} {'days':>4} {'samples':>8} {'per day':>8} {'positives':>10} "
      f"{'positivity':>11} {'tests/case':>11}")
print(f"     {'EW40':6} {len(EW40_OBS):4d} {s40:8d} {spd40:8.1f} {p40:10d} {pos40:10.2%} {tpc40:11.2f}")
print(f"     {'EW41':6} {len(EW41_OBS):4d} {s41:8d} {spd41:8.1f} {p41:10d} {pos41:10.2%} {tpc41:11.2f}")
print(f"     move:  throughput {spd41/spd40-1:+.1%},  positivity {100*(pos41-pos40):+.2f} pp,  "
      f"tests per confirmed case {tpc41/tpc40-1:+.1%}")
print("     -> RISING throughput at FALLING positivity with MORE tests per confirmed case:")
print("        the 'expansion' signature, a SHORTENING signal for m_cases.")
print("        It is the FOURTH consecutive weekly flip of this indicator (EW38 long, EW39 short,")
print("        EW40 long, EW41 short), so it is treated as noisy and only partly acted on.")

# alert cascade, national daily lines (context_summary.json entry 209; referral entry 215)
CASCADE = {   # date: (alerts, verified, validated, investigated, transferred, note)
    dt.date(2026, 9, 30): (2688, 1556, 425, 407, 213, "lowest verification of the series"),
    dt.date(2026, 10, 1): (2402, 2393, 514, 514, 255, ""),
    dt.date(2026, 10, 2): (2493, 2492, 405, 405, 207, ""),
    dt.date(2026, 10, 6): (3035, 3035, 494, 494, 256, ""),
    dt.date(2026, 10, 7): (3197, 3197, 506, 506, 267, ""),
    dt.date(2026, 10, 8): (1722, 1722, 270, 270, 114, "Ituri + Sud-Ubangi absent"),
    dt.date(2026, 10, 9): (3149, 3059, 473, 473, 219, ""),
    dt.date(2026, 10, 10): (1713, 1672, 310, 310, 143, "Ituri + Sud-Ubangi absent"),
}
print("\n3.2  National alert cascade (INSP daily lines; context_summary entries 209 / 215)")
print(f"     {'date':12} {'alerts':>7} {'verified':>9} {'validated':>10} {'investig.':>10} "
      f"{'transfer':>9} {'ver%':>7} {'ref%':>7}  note")
for d in sorted(CASCADE):
    a, v, va, iv, tr, nt = CASCADE[d]
    print(f"     {str(d):12} {a:7d} {v:9d} {va:10d} {iv:10d} {tr:9d} "
          f"{v/a:7.1%} {tr/iv:7.1%}  {nt}")
_e40 = [d for d in CASCADE if d <= dt.date(2026, 10, 4)]
_e41 = [d for d in CASCADE if d >= dt.date(2026, 10, 5)]
VER40 = sum(CASCADE[d][1] for d in _e40) / sum(CASCADE[d][0] for d in _e40)
VER41 = sum(CASCADE[d][1] for d in _e41) / sum(CASCADE[d][0] for d in _e41)
REF40 = sum(CASCADE[d][4] for d in _e40) / sum(CASCADE[d][3] for d in _e40)
REF41 = sum(CASCADE[d][4] for d in _e41) / sum(CASCADE[d][3] for d in _e41)
print(f"     EW40 published days: verification {VER40:.1%}, referral of investigated {REF40:.1%}")
print(f"     EW41 published days: verification {VER41:.1%}, referral of investigated {REF41:.1%}")
print(f"     -> verification {100*(VER41-VER40):+.1f} pp (front end much better, investigation 100% every day)")
print(f"        referral     {100*(REF41-REF40):+.1f} pp (back end worse; WHO puts 28 Sep-4 Oct at 52.4%)")
print("        BUT the epicentre transmitted no alert data at all on 8 and 10 Oct, so the")
print("        national alert series is not comparable day to day (context_summary entry 194).")

# contact follow-up (context_summary entry 18)
CFU40 = [0.820, 0.787, 0.806, 0.813, 0.731, 0.797]        # 28,29,30 Sep, 1,2,4 Oct
CFU41 = [0.804, 0.820, 0.800, 0.835, 0.831, 0.810]        # 5..10 Oct
print(f"\n3.3  Contact follow-up seen in previous 24 h: EW40 mean {np.mean(CFU40):.1%}  ->  "
      f"EW41 mean {np.mean(CFU41):.1%}  ({100*(np.mean(CFU41)-np.mean(CFU40)):+.1f} pp)")
print("     (Ituri and Sud-Ubangi transmitted no follow-up data on 10 Oct, so that day's")
print("      national indicator excludes the epicentre.)")

# death channels
com40 = sum(DAILY[d][3] for d in EW40_OBS); cte40 = sum(DAILY[d][4] for d in EW40_OBS)
com41 = sum(DAILY[d][3] for d in EW41_OBS); cte41 = sum(DAILY[d][4] for d in EW41_OBS)
W40 = com40 / (com40 + cte40); W41 = com41 / (com41 + cte41)
print(f"\n3.4  Death channels (community post-mortem swab vs intra-treatment-centre), "
      f"{len(EW40_OBS)} published days each")
print(f"     EW40: community {com40:4d}   intra-CTE {cte40:4d}   community share {W40:.1%}")
print(f"     EW41: community {com41:4d}   intra-CTE {cte41:4d}   community share {W41:.1%}")
print(f"     move: community {com41/com40-1:+.1%}, intra-CTE {cte41/cte40-1:+.1%}, "
      f"share {100*(W41-W40):+.1f} pp  -> weight shifts BACK to the faster channel")

# Ituri safe-burial / swab coverage (context_summary entries 70 and 63)
ITURI = {   # date: (alerts, burials carried out, bodies swabbed)
    dt.date(2026, 9, 28): (82, None, 58),
    dt.date(2026, 9, 30): (76, None, 55),
    dt.date(2026, 10, 1): (92, None, 63),
    dt.date(2026, 10, 2): (69, 49, 38),
    dt.date(2026, 10, 4): (94, 83, 68),
    dt.date(2026, 10, 5): (96, 59, 65),
    dt.date(2026, 10, 6): (100, 78, 69),
    dt.date(2026, 10, 7): (106, 78, 106 - 22),
    dt.date(2026, 10, 8): (99, 57, 99 - 32),
    dt.date(2026, 10, 9): (91, 57, 91 - 26),
    dt.date(2026, 10, 10): (108, 70, 108 - 23),
}
i40 = [d for d in ITURI if d <= dt.date(2026, 10, 4)]
i41 = [d for d in ITURI if d >= dt.date(2026, 10, 5)]
SW40 = sum(ITURI[d][2] for d in i40) / sum(ITURI[d][0] for d in i40)
SW41 = sum(ITURI[d][2] for d in i41) / sum(ITURI[d][0] for d in i41)
BU41 = sum(ITURI[d][1] for d in i41) / sum(ITURI[d][0] for d in i41)
DEN40 = sum(ITURI[d][0] for d in i40) / len(i40)
DEN41 = sum(ITURI[d][0] for d in i41) / len(i41)
print(f"\n3.5  Ituri post-mortem ascertainment (context_summary entries 70 / 63)")
print(f"     swab coverage of the burial-alert denominator: EW40 {SW40:.1%}  ->  EW41 {SW41:.1%} "
      f"({100*(SW41-SW40):+.1f} pp)")
print(f"     burial-alert denominator per day            : EW40 {DEN40:.1f}  ->  EW41 {DEN41:.1f} "
      f"({DEN41/DEN40-1:+.1%})")
print(f"     safe burials actually carried out, EW41     : {BU41:.1%} of alerts")
print("     NEW this week and the decisive death-side signal: NORTH KIVU, until now the strong")
print("     performer (100% of alerts acted on, 95.6-100% swabbed), now carries an explicit")
print("     BACKLOG OF BODIES CARRIED OVER to the following day - 44 (4 Oct), 42 (5 Oct),")
print("     51 (8 Oct), 37 (9 Oct), 48 (10 Oct) - with only 50 of 87 expected burials done on")
print("     9 Oct (64.9%) and 53 of 101 on 10 Oct (52.5%), although its swabbing records no")
print("     failure at all (context_summary entry 70).")

# intra-CTE capacity
ISO40 = [iso[d] for d in EW40 if iso.get(d) is not None]
ISO41 = [iso[d] for d in EW41 if iso.get(d) is not None]
NK_OUT40 = [0.289, 0.292, 0.283, 0.312]      # 30 Sep, 1, 2, 4 Oct  (context_summary 157)
NK_OUT41 = [0.331, 0.314, 0.312, 0.312]      # 7, 8, 9, 10 Oct
print(f"\n3.6  Intra-CTE channel capacity")
print(f"     national suspected cases in isolation (series): EW40 mean {np.mean(ISO40):.1f}  ->  "
      f"EW41 mean {np.mean(ISO41):.1f} ({np.mean(ISO41)/np.mean(ISO40)-1:+.1%}), "
      f"record {max(ISO41)} on 2026-10-06")
print(f"     North Kivu patients outside standards-compliant structures: "
      f"{np.mean(NK_OUT40):.1%} -> {np.mean(NK_OUT41):.1%}")
print("     First explicit BED REFUSALS at the epicentre: validated point-of-entry alerts were")
print("     refused admission at the Mambasa treatment centre for lack of places on 9 and 10 Oct")
print("     (context_summary entry 19); Bas-Uele's non-compliant transit census rose 16 -> 26 and")
print("     two confirmed Ganga cases were still not isolated on 9 Oct (entries 196 / 215).")

# --- Nowcast-It running-median lumpiness bound ----------------------------------
def rm_bound(days, vals, lead):
    hist = list(lead)
    exc = []
    for d in days:
        exc.append(max(0, vals[d] - float(np.median(hist[-3:]))))
        hist.append(vals[d])
    return exc, sum(exc), sum(vals[d] for d in days)


# the 25/26/27 Sep lead-in comes straight from the series (consecutive rows all present)
LEAD_DAYS = [dt.date(2026, 9, 25), dt.date(2026, 9, 26), dt.date(2026, 9, 27)]
LEAD_C = [series[d][0] - series[d - dt.timedelta(days=1)][0] for d in LEAD_DAYS]
LEAD_D = [series[d][1] - series[d - dt.timedelta(days=1)][1] for d in LEAD_DAYS]
EW40_ALL = [d for d in EW40]          # includes the recovered 3 Oct
EW41_ALL = EW41_OBS

eC40, bC40, tC40 = rm_bound(EW40_ALL, DAY_CASES, LEAD_C)
eC41, bC41, tC41 = rm_bound(EW41_ALL, DAY_CASES, list(DAY_CASES[d] for d in EW40_ALL[-3:]))
eD40, bD40, tD40 = rm_bound(EW40_ALL, DAY_DEATHS, LEAD_D)
eD41, bD41, tD41 = rm_bound(EW41_ALL, DAY_DEATHS, list(DAY_DEATHS[d] for d in EW40_ALL[-3:]))
print(f"\n3.7  Nowcast-It running-median lumpiness bound "
      f"(excess over the running median of the previous three days; an UPPER bound on batch content)")
print(f"     cases  EW40 excesses {[int(x) for x in eC40]} -> {bC40:.0f}/{tC40} = {bC40/tC40:.3f}")
print(f"     cases  EW41 excesses {[int(x) for x in eC41]} -> {bC41:.0f}/{tC41} = {bC41/tC41:.3f}")
print(f"     deaths EW40 excesses {[int(x) for x in eD40]} -> {bD40:.0f}/{tD40} = {bD40/tD40:.3f}")
print(f"     deaths EW41 excesses {[int(x) for x in eD41]} -> {bD41:.0f}/{tD41} = {bD41/tD41:.3f}")
print("     -> the case bound COLLAPSES (EW41's daily counts 62,63,59,58,69,64 are the smoothest")
print("        run of the series); the death bound eases only slightly.")

# --- the lumpy / harmonisation channel is still open ----------------------------
LAST_FULL_HARMONISATION = dt.date(2026, 7, 22)
OVERDUE = (ANCHOR_DATE - LAST_FULL_HARMONISATION).days
print(f"\n3.8  The lumpy harmonisation channel")
print(f"     last full provincial harmonisation 2026-07-22; {OVERDUE} days before the anchor, "
      f"against an observed 17-19 day cadence")
print(f"     Ituri's 'confirmed deaths still to be allocated by health zone' block stood at 493 on")
print(f"     2 Oct (spread_summary entry 1) and has NOT been republished since - silent again for")
print(f"     {(ANCHOR_DATE - dt.date(2026,10,2)).days} days, so the attribution backlog is unresolved.")
print(f"     data/processed/outdated_INSP_reports.csv records five in-place supersessions of already")
print(f"     published reports, the most recent on 2026-10-05 (N 140 -> N 141); no new one this week.")
print(f"     The reference series itself backfills: 2026-10-07 / 2026-10-08 are blank in the file and")
print(f"     were recovered above from the narrative, exactly as the blank 2026-09-16 death cell was")
print(f"     at the 2026-09-29 cutoff and arrived in the file during the following week.")
print(f"     NOTE the published series is a REPORT-DATE cumulative that is never revised backwards:")
print(f"     a late report for an EW41 occurrence appears inside a LATER week's report-date increment,")
print(f"     never as a visible revision to EW41.  q captures only the additional lumpy route; the")
print(f"     routine delay carrying ~90% of the mass is invisible in this series by construction.")


# =============================================================================
# 4.  PRIORS - every judgement call is a named parameter
# =============================================================================
head("4.  PRIORS  (uniform over the stated range; one draw per replicate)")

# --------------------------------------------------------------------------- cases
M_CASES = (4.70, 7.90)
#   2026-10-06 run: (4.90, 8.20), midpoint 6.55 d.  SHORTENED ~3.8% to midpoint 6.30 d.
#   for shortening : laboratory throughput +9.0% per day at positivity -1.79 pp with
#     +11.9% tests per confirmed case (the 'expansion' signature, section 3.1);
#     alert verification 85.8% -> 98.9% with investigation at 100% on every published
#     day; contact follow-up +2.4 pp; and the dynamical-bias correction (Charniga
#     et al. 2024) now points the SAME way, EW41 completing ~12% BELOW EW40 so naive
#     recent-delay reads are biased LONG.
#   against : referral of investigated suspects fell 51.5% -> 48.7%; the epicentre
#     transmitted no alert data at all on 8 and 10 Oct; the GitHub mirror went STALE
#     again (two blank cells in the reference series this week) after catching up
#     completely last week; two Ituri points of control are non-functional for
#     insecurity; bed refusals began at the Mambasa treatment centre.
#   -> moved by about half of what the laboratory indicator alone implies, because
#      that indicator has now flipped four weeks running.  Lands between the
#      2026-09-29 midpoint (6.20 d) and the 2026-10-06 midpoint (6.55 d).
S_CASES = (0.74, 1.17)
#   2026-10-06: (0.76, 1.20).  Narrowed slightly: EW41's daily case counts
#   (62,63,59,58,69,64) are the smoothest run of the series and the running-median
#   lumpiness bound collapses 0.156 -> 0.043.  Not narrowed further because the
#   immediate lead-in contains the unpublished Saturday 3 Oct with 102 confirmations
#   and because the epicentre went dark in the national tables on two of six days.
Q_CASES = (0.035, 0.135)
#   2026-10-06: (0.045, 0.160).  Lowered: the running-median bound fell by ~72%.
#   Floor kept well above zero because the data pipeline demonstrably backfills (two
#   blank cells this week), because the harmonisation is 80 days overdue, and because
#   ECDC states publicly that DRC's confirmed case and death data are 'under
#   continuous review and harmonisation'.
# -------------------------------------------------------------------------- deaths
M_COM = (8.30, 12.90)
#   2026-10-06: (8.10, 12.70), midpoint 10.40 d -> 10.60 d (+1.9%).
#   for lengthening : North Kivu's NEW, quantified and persistent backlog of bodies
#     carried over to the following day (44/42/51/37/48) with burial coverage falling
#     from 100% to 52.5-64.9%; Ituri's burial-alert denominator +21% per day with only
#     66.5% of alerts acted on; refusals defeating 20.8-32.3% of Ituri's sampling
#     attempts; burial and decontamination teams able to work only under escort in
#     North Kivu throughout 7-10 Oct after assaults on 7 and 8-9 Oct.
#   against : Ituri's swab coverage IMPROVED 68.3% -> 72.5%, and North Kivu records no
#     swab failure at all, so bodies that are reached are still sampled.
#   -> lengthened only slightly; the queue is in the burial/collection step, not in
#      the laboratory step, and the two partly offset.
S_COM = (0.94, 1.32)        # unchanged - no new evidence on community-channel dispersion
M_CTE = (6.60, 9.30)
#   2026-10-06: (6.20, 8.80), midpoint 7.50 d -> 7.95 d (+6.0%).  The intra-treatment-
#   centre return path is now visibly capacity-constrained: the national isolation
#   census rose +14.1% to a record 1 066 on 6 Oct; North Kivu's share of patients
#   outside standards-compliant structures reached its worst level yet (33.1% on
#   7 Oct); validated alerts were REFUSED ADMISSION at the Mambasa treatment centre for
#   lack of places on 9 and 10 Oct; Bas-Uele's non-compliant transit census rose from
#   16 to 26 and two confirmed cases there were still not isolated on 9 Oct.
S_CTE = (0.56, 0.90)        # unchanged
W_COM = (0.57, 0.72)
#   2026-10-06: (0.60, 0.76), midpoint 0.680 -> 0.645.  Observed community share of
#   confirmed deaths, like-for-like six published days: 68.9% (EW40) -> 63.8% (EW41),
#   community -8.4% against intra-CTE +15.3%.  Series of weekly shares: 76.0, 68.3,
#   60.3, 62.1, 68.9, 63.8 - it oscillates in a 60-70% band and the centre follows it.
Q_DEATHS = (0.060, 0.185)
#   2026-10-06: (0.065, 0.200).  Running-median death bound 0.112 -> 0.090, so eased
#   slightly.  Stays well above q_cases because the Ituri 'to be allocated' block of
#   493 confirmed deaths has gone silent again without being resolved, and because the
#   one observed full harmonisation (22 Jul) moved deaths +22.8% against cases +14.5%.
# ------------------------------------------------------------------ shared / tail
A_H = 6.0
#   shortest observed lag from a provincial reconciliation to its appearance nationally
B_H = (52.0, 80.0)
#   2026-10-06: (48, 72).  Upper end = the elapsed interval since the last full
#   provincial harmonisation (22 Jul -> 10 Oct = 80 days) against a 17-19 day cadence;
#   lower end stays above van de Kassteele et al.'s D ~ 42 d (~99% complete in six
#   weeks in a STRONG European system).  Under the eventually-reported denominator the
#   residual beyond +4 weeks is driven entirely by this tail, so b_h is DRAWN, not fixed.
# ------------------------------------------------------- diagnostic only, not published
P_PERM_CASES = (0.13, 0.36)
P_PERM_DEATHS = (0.13, 0.34)
#   The share of the occurrence cohort that is NEVER reported.  It belongs to the
#   separate underreporting task and is EXCLUDED from this task's denominator; it is
#   drawn only to reproduce the pre-2026-09-29 'true cohort' parameterisation as a
#   reconciliation diagnostic.

for nm, v in [("m_cases", M_CASES), ("s_cases", S_CASES), ("q_cases", Q_CASES),
              ("m_com", M_COM), ("s_com", S_COM), ("m_cte", M_CTE), ("s_cte", S_CTE),
              ("w_com", W_COM), ("q_deaths", Q_DEATHS), ("b_h", B_H),
              ("p_perm_cases (diag)", P_PERM_CASES), ("p_perm_deaths (diag)", P_PERM_DEATHS)]:
    print(f"     {nm:22} U({v[0]:.3f}, {v[1]:.3f})     midpoint {np.mean(v):.3f}")
print(f"     {'a_h':22} {A_H:.1f} days (fixed)")


# =============================================================================
# 5.  THE DELAY MODEL
# =============================================================================
head("5.  DELAY MODEL AND MONTE CARLO")

rng = np.random.default_rng(SEED)
U = lambda ab, n: rng.uniform(ab[0], ab[1], n)


def F_lognorm(t, med, sig):
    """P(D <= t) for a lognormal with the given median and sigma; t may be <= 0."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(t)
    pos = t > 0
    if np.any(pos):
        out[pos] = norm.cdf(np.log(t[pos] / med[pos]) / sig[pos])
    return out


def F_unif(t, a, b):
    return np.clip((np.asarray(t, dtype=float) - a) / (b - a), 0.0, 1.0)


def reported_by(T, metric, P):
    """P(j + D <= T), averaged over the 7 uniform occurrence days j = 0..6."""
    tot = np.zeros(P["q"].shape)
    for j in range(7):
        t = np.full(P["q"].shape, float(T - j))
        if metric == "cases":
            routine = F_lognorm(t, P["m"], P["s"])
        else:
            routine = (P["w"] * F_lognorm(t, P["m_com"], P["s_com"])
                       + (1 - P["w"]) * F_lognorm(t, P["m_cte"], P["s_cte"]))
        tot += (1 - P["q"]) * routine + P["q"] * F_unif(t, A_H, P["b_h"])
    return tot / 7.0


def draw_params(metric, n, gen):
    u = lambda ab: gen.uniform(ab[0], ab[1], n)
    if metric == "cases":
        return {"q": u(Q_CASES), "b_h": u(B_H), "m": u(M_CASES), "s": u(S_CASES),
                "p_perm": u(P_PERM_CASES)}
    return {"q": u(Q_DEATHS), "b_h": u(B_H), "m_com": u(M_COM), "s_com": u(S_COM),
            "m_cte": u(M_CTE), "s_cte": u(S_CTE), "w": u(W_COM),
            "p_perm": u(P_PERM_DEATHS)}


def profile(P, metric):
    """Return u0, [l_1..l_4], [s_1..s_4] per draw, on the eventually-reported denominator."""
    cdf = {k: reported_by(6 + 7 * k, metric, P) for k in range(5)}
    u0 = 1.0 - cdf[0]
    l = [cdf[k] - cdf[k - 1] for k in range(1, 5)]
    s = [1.0 - cdf[k] for k in range(1, 5)]
    return u0, l, s


params = {m: draw_params(m, NDRAW, rng) for m in ("cases", "deaths")}
result = {}
for m in ("cases", "deaths"):
    u0, l, s = profile(params[m], m)
    result[m] = {"u0": u0, "l": l, "s": s}
    # exact pointwise identities
    assert np.allclose(u0, sum(l) + s[3], atol=1e-12)
    for k in range(4):
        assert np.allclose(s[k], u0 - sum(l[:k + 1]), atol=1e-12)
    assert np.all(np.diff(np.vstack([u0] + s), axis=0) <= 1e-12)
    print(f"   {m:7}: pointwise identities u0 = sum(l_k) + s_4 and s_k = u0 - sum_{{j<=k}} l_j : OK")
    print(f"            pointwise monotonicity u0 >= s_1 >= s_2 >= s_3 >= s_4              : OK")

# routine and mixture mean delays, for the benchmark level check
print("\n5.1  Level check of the delay distribution against the external benchmarks")
for m in ("cases", "deaths"):
    P = params[m]
    if m == "cases":
        routine_mean = np.mean(P["m"] * np.exp(P["s"] ** 2 / 2))
    else:
        routine_mean = np.mean(P["w"] * P["m_com"] * np.exp(P["s_com"] ** 2 / 2)
                               + (1 - P["w"]) * P["m_cte"] * np.exp(P["s_cte"] ** 2 / 2))
    mix_mean = np.mean((1 - P["q"]) * (
        P["m"] * np.exp(P["s"] ** 2 / 2) if m == "cases" else
        P["w"] * P["m_com"] * np.exp(P["s_com"] ** 2 / 2)
        + (1 - P["w"]) * P["m_cte"] * np.exp(P["s_cte"] ** 2 / 2)
    ) + P["q"] * (A_H + P["b_h"]) / 2)
    print(f"   DRC {m:7}: routine mean delay {routine_mean:6.2f} d    full mixture mean {mix_mean:6.2f} d")
print("   benchmark: Chowell et al. (North Kivu 2018-19) mean reporting delay 11.6 d (95% CI 11.3-11.9).")
print("   The excess of the case MIXTURE mean over that CI is entirely the lumpy channel, which is")
print("   pinned to a harmonisation 80 days overdue and a 493-deep unallocated death block, in an")
print("   outbreak more than twice the size of the 2018-19 one.")


# =============================================================================
# 6.  QUANTILES, MEDIAN COHERENCE, SELF-CHECKS
# =============================================================================
head("6.  PUBLISHED QUANTILES")

def qs(x):
    return np.percentile(x, QLEVELS)


table = {}
for m in ("cases", "deaths"):
    R = result[m]
    u0q = qs(R["u0"])
    lq = [qs(x) for x in R["l"]]
    sq_raw = [qs(x) for x in R["s"]]
    # The median of a difference is not the difference of medians.  Shift each
    # still_unreported row bodily so that the medians satisfy the identity exactly at
    # the published 3-dp precision, preserving the Monte Carlo interval widths.  The
    # target is built from the ROUNDED published medians, so the identity is exact in
    # the written file and not merely before rounding.
    med_i = QLEVELS.index(50)
    r3 = lambda x: round(float(x), 3)
    shifts = []
    sq = []
    for k in range(4):
        target = r3(u0q[med_i]) - sum(r3(lq[j][med_i]) for j in range(k + 1))
        sh = target - sq_raw[k][med_i]
        shifts.append(sh)
        sq.append(np.clip(sq_raw[k] + sh, 0.0, 1.0))
    table[m] = {"u0": u0q, "l": lq, "s": sq, "shifts": shifts, "s_raw": sq_raw}
    print(f"\n   --- {m} ---")
    print(f"   {'quantity':26} {'lo90':>6} {'lo50':>6} {'median':>7} {'hi50':>6} {'hi90':>6}")
    print(f"   {'unreported_this_week':26} {u0q[0]:6.3f} {u0q[4]:6.3f} {u0q[9]:7.3f} "
          f"{u0q[14]:6.3f} {u0q[18]:6.3f}")
    for k in range(4):
        print(f"   {'late_report_fraction +'+str(k+1):26} {lq[k][0]:6.3f} {lq[k][4]:6.3f} "
              f"{lq[k][9]:7.3f} {lq[k][14]:6.3f} {lq[k][18]:6.3f}")
    for k in range(4):
        print(f"   {'still_unreported +'+str(k+1):26} {sq[k][0]:6.3f} {sq[k][4]:6.3f} "
              f"{sq[k][9]:7.3f} {sq[k][14]:6.3f} {sq[k][18]:6.3f}")
    print(f"   median-coherence shifts k=1..4: "
          + ", ".join(f"{s:+.4f}" for s in shifts)
          + f"   (raw MC median of s_4 = {sq_raw[3][med_i]:.3f})")

# --- diagnostic: the pre-2026-09-29 'true cohort' parameterisation ---------------
print("\n6.1  Reconciliation diagnostic - the pre-2026-09-29 ('true cohort') basis, NOT published")
for m in ("cases", "deaths"):
    P = params[m]
    pp = P["p_perm"]
    u0_old = 1.0 - (1.0 - pp) * (1.0 - result[m]["u0"])
    s4_old = pp + (1.0 - pp) * result[m]["s"][3]
    print(f"   {m:7}: u0 {np.median(u0_old):.3f}   s4 {np.median(s4_old):.3f}   "
          f"(published basis u0 {table[m]['u0'][9]:.3f}, s4 {table[m]['s'][3][9]:.3f})")

# --- self-checks ----------------------------------------------------------------
print("\n6.2  SELF-CHECKS")
ok = True
for m in ("cases", "deaths"):
    T = table[m]
    allrows = [T["u0"]] + T["l"] + T["s"]
    a = all(np.all((r >= 0) & (r <= 1)) for r in allrows)
    b = all(np.all(np.diff(r) >= -1e-12) for r in allrows)
    c = all(np.all(T["s"][k] <= T["s"][k - 1] + 1e-12) for k in range(1, 4)) and \
        np.all(T["s"][0] <= T["u0"] + 1e-12)
    # the identity is checked on the ROUNDED values that are actually published
    _r = lambda x: round(float(x), 3)
    idm = abs(_r(T["u0"][9]) - (sum(_r(T["l"][k][9]) for k in range(4)) + _r(T["s"][3][9])))
    d = idm < 5e-4
    print(f"   {m:7}: all in [0,1] {a} | lo90<=...<=hi90 ascending {b} | "
          f"still_unreported non-increasing and <= u0 at every level {c} | "
          f"median identity |diff| {idm:.5f} {d}")
    ok &= a and b and c and d
assert ok


# =============================================================================
# 7.  SENSITIVITY  (one block at a time, paired random stream)
# =============================================================================
head("7.  SENSITIVITY  (median u0 and s4; one parameter block varied at a time)")

def run_variant(metric, overrides):
    g = np.random.default_rng(SEED + 1)
    P = draw_params(metric, NDRAW_SENS, g)
    g2 = np.random.default_rng(SEED + 2)
    for k, ab in overrides.items():
        P[k] = g2.uniform(ab[0], ab[1], NDRAW_SENS)
    u0, l, s = profile(P, metric)
    return float(np.median(u0)), float(np.median(s[3]))


VARIANTS = {
    "cases": [("baseline", {}),
              ("m_cases held at 2026-10-06 U(4.90,8.20)", {"m": (4.90, 8.20)}),
              ("m_cases at 2026-09-29 U(4.60,7.80)", {"m": (4.60, 7.80)}),
              ("s_cases held at U(0.76,1.20)", {"s": (0.76, 1.20)}),
              ("q_cases held at U(0.045,0.160)", {"q": (0.045, 0.160)}),
              ("b_h at U(42,46) (van de Kassteele-like)", {"b_h": (42.0, 46.0)}),
              ("b_h held at U(48,72)", {"b_h": (48.0, 72.0)})],
    "deaths": [("baseline", {}),
               ("m_com held at U(8.10,12.70)", {"m_com": (8.10, 12.70)}),
               ("m_cte held at U(6.20,8.80)", {"m_cte": (6.20, 8.80)}),
               ("w_com held at U(0.60,0.76)", {"w": (0.60, 0.76)}),
               ("q_deaths held at U(0.065,0.200)", {"q": (0.065, 0.200)}),
               ("b_h held at U(48,72)", {"b_h": (48.0, 72.0)})],
}
for m, vs in VARIANTS.items():
    base = run_variant(m, {})
    print(f"\n   --- {m} ---   (paired {NDRAW_SENS}-draw stream; baselines differ from the published")
    print(f"                   medians by Monte Carlo noise plus the median-coherence shift)")
    for name, ov in vs:
        u, s4 = run_variant(m, ov)
        tag = "" if name == "baseline" else f"   ({u-base[0]:+.3f} / {s4-base[1]:+.3f})"
        print(f"   {name:44} u0 {u:.3f}   s4 {s4:.3f}{tag}")


# =============================================================================
# 8.  IMPLIED COUNTS  (context only - NOT a count forecast)
# =============================================================================
head("8.  IMPLIED LATE COUNTS FOR EW41  (context only)")

# The published series is by REPORT DATE, so a reporting week mixes occurrence weeks:
#     R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s_4 / G^5.5 ]
# with R_W the Sunday-completed EW41 report-date total and G the week-on-week growth
# of the eventually-reported occurrence cohort.
G_LO, G_MID, G_HI = 0.80, 0.95, 1.18
#   references: realised EW40 -> EW41 completed ratios 427.4/487 = 0.878 (cases) and
#   221.1/224 = 0.987 (deaths); the two-week EW39 -> EW41 ratios 1.116 and 1.151.
#   EW40 was inflated by the unpublished Saturday 3 Oct (102 confirmations), so the
#   one-week ratio understates and the two-week ratio overstates; G is centred between.
print(f"   growth of the eventually-reported occurrence cohort G in "
      f"[{G_LO}, {G_HI}], central {G_MID}")
print(f"   Sunday-completed EW41 report-date totals: {EW41_C_FULL:.1f} cases, {EW41_D_FULL:.1f} deaths")
print(f"\n   {'':44} {'G='+str(G_LO):>10} {'G='+str(G_MID):>10} {'G='+str(G_HI):>10}")
cohorts = {}
for m, RW in (("cases", EW41_C_FULL), ("deaths", EW41_D_FULL)):
    T = table[m]
    u0 = T["u0"][9]
    lk = [T["l"][k][9] for k in range(4)]
    s4 = T["s"][3][9]
    row = {}
    for G in (G_LO, G_MID, G_HI):
        f = (1 - u0) + sum(lk[k] / G ** (k + 1) for k in range(4)) + s4 / G ** 5.5
        I = RW / f
        row[G] = (I, I * (1 - u0), I * sum(lk), I * s4)
    cohorts[m] = row
    print(f"   {m+': eventually-reported EW41 cohort':44} "
          + " ".join(f"{row[G][0]:10.0f}" for G in (G_LO, G_MID, G_HI)))
    print(f"   {'  - in EW41 own report (horizon 0)':44} "
          + " ".join(f"{row[G][1]:10.0f}" for G in (G_LO, G_MID, G_HI)))
    print(f"   {'  - arriving late, +1..+4':44} "
          + " ".join(f"{row[G][2]:10.0f}" for G in (G_LO, G_MID, G_HI)))
    print(f"   {'  - arriving later than +4':44} "
          + " ".join(f"{row[G][3]:10.0f}" for G in (G_LO, G_MID, G_HI)))
print(f"   {'implied cohort CFR':44} "
      + " ".join(f"{cohorts['deaths'][G][0]/cohorts['cases'][G][0]:10.1%}"
                 for G in (G_LO, G_MID, G_HI)))
print(f"   series crude cumulative CFR at the anchor: {ANCHOR_DEATHS/ANCHOR_CASES:.1%} "
      f"({ANCHOR_DEATHS}/{ANCHOR_CASES})")

print("\n   backfill speed (share OF THE MISSING FRACTION recovered):")
for m in ("cases", "deaths"):
    T = table[m]
    u0 = T["u0"][9]
    lk = [T["l"][k][9] for k in range(4)]
    print(f"   {m:7}: in +1 {lk[0]/u0:6.1%}   within +2 {(lk[0]+lk[1])/u0:6.1%}   "
          f"within +4 {sum(lk)/u0:6.1%}   residual after +4 {T['s'][3][9]:.3f}")


# =============================================================================
# 9.  WRITE THE CSV
# =============================================================================
head("9.  CSV")

HEADER = (["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending"] + QNAMES)
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
nrows = 0
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    for m in ("cases", "deaths"):
        T = table[m]
        base = [FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                CURRENT_WEEK_ENDING.isoformat(), COUNTRY, m]
        w.writerow(base + ["unreported_this_week", "0", CURRENT_WEEK_ENDING.isoformat()]
                   + [f"{v:.3f}" for v in T["u0"]])
        nrows += 1
        for k in range(4):
            w.writerow(base + ["late_report_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in T["l"][k]])
            nrows += 1
        for k in range(4):
            w.writerow(base + ["still_unreported_fraction", f"+{k+1}",
                               HORIZON_WEEK_ENDING[k].isoformat()]
                       + [f"{v:.3f}" for v in T["s"][k]])
            nrows += 1
print(f"   wrote {OUT_CSV}")
print(f"   {nrows} data rows (expected 18)")
assert nrows == 18

# --- final check on the written file --------------------------------------------
rd = list(csv.DictReader(open(OUT_CSV)))
assert list(rd[0].keys()) == HEADER, "header mismatch"
bad = 0
for r in rd:
    vals = [float(r[q]) for q in QNAMES]
    if not all(0.0 <= v <= 1.0 for v in vals):
        bad += 1
    if any(vals[i] > vals[i + 1] + 1e-9 for i in range(len(vals) - 1)):
        bad += 1
for m in ("cases", "deaths"):
    rs = {(r["quantity"], r["horizon"]): r for r in rd if r["metric"] == m}
    u0 = float(rs[("unreported_this_week", "0")]["median"])
    lk = [float(rs[("late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    sk = [float(rs[("still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
    if abs(u0 - (sum(lk) + sk[3])) > 5e-4:
        bad += 1
    for k in range(4):
        if abs(sk[k] - (u0 - sum(lk[:k + 1]))) > 5e-4:
            bad += 1
    for q in QNAMES:
        col_u0 = float(rs[("unreported_this_week", "0")][q])
        col_s = [float(rs[("still_unreported_fraction", f"+{k}")][q]) for k in range(1, 5)]
        if col_s[0] > col_u0 + 1e-9 or any(col_s[k] > col_s[k - 1] + 1e-9 for k in range(1, 4)):
            bad += 1
print(f"   file-level self-check failures: {bad}  (expected 0)")
assert bad == 0
print("\n   DONE.")
