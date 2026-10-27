#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the 2026 Bundibugyo virus disease outbreak, DR Congo.

forecast_date        2026-10-27
anchor_date          2026-10-24   (anchors 9 964 confirmed cases / 4 841 confirmed deaths)
current_week_ending  2026-10-25   (epi week 43, Mon 19 Oct - Sun 25 Oct 2026)
country              DRC only

Estimates, among the DRC cases (symptom onset) and deaths (date of death) of epi week 43 that
will EVENTUALLY be reported as confirmed:

    unreported_this_week      (horizon 0)      fraction not reported by Sun 25 Oct 2026
    late_report_fraction      (horizons +1..+4) INCREMENTAL fraction arriving in week +k
    still_unreported_fraction (horizons +1..+4) CUMULATIVE fraction not yet reported by week +k

This is NOT a four-week count forecast and it EXCLUDES cases and deaths that are never reported
at all (that is the separate underreporting task).

Structural fact of this run: anchor_date (Sat 24 Oct) is ONE DAY BEFORE current_week_ending
(Sun 25 Oct).  The cohort week is observed 6 of 7 days, so every week-on-week comparison below
is made on a like-for-like Mon-Sat (6-day) basis, and the implied-count arithmetic of Section 8
completes the week with an explicit, drawn Sunday share.

Standard library only (no numpy/scipy in this environment).  Run:

    python3 reasoning/code/2026-10-27_nowcast_delay_model.py

It prints the whole derivation and writes
    forecasts/future_underreporting/2026-10-27_full.csv

SAFETY BOUNDARY.  Everything below is population-level surveillance arithmetic: counts,
coverage shares, completeness percentages, queue lengths and delay proxies.  No laboratory,
clinical, sample-handling, treatment or other operational protocol detail is used, reproduced
or relied on anywhere in this model, and none was sought from any source.
"""

import csv
import datetime as dt
import math
import os
import random

# --------------------------------------------------------------------------------------
# Runtime contract
# --------------------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 10, 27)
ANCHOR_DATE = dt.date(2026, 10, 24)
CURRENT_WEEK_ENDING = dt.date(2026, 10, 25)
ANCHOR_CASES = 9964
ANCHOR_DEATHS = 4841
COUNTRY = "DRC"

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-27_full.csv")

N_DRAWS = 120000
SEED = 20261027

# last FULL provincial harmonisation observed in the in-repo record
LAST_HARM = dt.date(2026, 7, 22)

QLEVELS = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
           ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
           ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
           ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]


def rule(title=""):
    print("\n" + "=" * 94)
    if title:
        print(title)
        print("=" * 94)


# --------------------------------------------------------------------------------------
# SECTION 1 -- the numerical series, the derived anchor and the cohort week
# --------------------------------------------------------------------------------------
rule("SECTION 1  in-repo numerical series, derived anchor, cohort week")

rows = list(csv.DictReader(open(SERIES)))
S = {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    S[d] = r


def val(d, col):
    r = S.get(d)
    if r is None:
        return None
    v = r[col]
    return int(v) if v not in ("", None) else None


CC = "national_cumulative_confirmed_cases"
CD = "national_cumulative_confirmed_deaths"
ISO = "national_suspected_cases_in_isolation"

dates = sorted(S)
print("  file               : data/processed/DRC_numerical_data_daily.csv")
print("  rows               : %d   span %s -> %s" % (len(dates), dates[0], dates[-1]))

# anchor_date derived, not assumed
derived_anchor = max(d for d in dates
                     if d <= FORECAST_DATE and (val(d, CC) is not None or val(d, CD) is not None))
assert derived_anchor == ANCHOR_DATE, (derived_anchor, ANCHOR_DATE)
assert val(ANCHOR_DATE, CC) == ANCHOR_CASES and val(ANCHOR_DATE, CD) == ANCHOR_DEATHS
print("  derived anchor_date: %s  (latest date <= forecast_date carrying either cumulative)"
      % ANCHOR_DATE)
print("  anchor             : %d confirmed cases / %d confirmed deaths  [runtime contract OK]"
      % (ANCHOR_CASES, ANCHOR_DEATHS))

# current_week_ending = latest Sunday on or before forecast_date
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe == CURRENT_WEEK_ENDING, (cwe, CURRENT_WEEK_ENDING)
COHORT_START = CURRENT_WEEK_ENDING - dt.timedelta(days=6)        # Mon 19 Oct
print("  current_week_ending: %s  (epi week 43, %s - %s)"
      % (CURRENT_WEEK_ENDING, COHORT_START, CURRENT_WEEK_ENDING))

missing = [d for d in (COHORT_START + dt.timedelta(days=i) for i in range(7))
           if val(d, CC) is None]
print("  cohort-week days missing from the series: %s"
      % (", ".join(str(m) for m in missing) if missing else "none"))
print("  => the cohort week is observed %d of 7 days; ALL week-on-week comparisons below are"
      % (7 - len(missing)))
print("     made Mon-Sat against Mon-Sat (6 days vs 6 days).")

# the two durable blank cells
blanks = [d for d in dates if val(d, CC) is None]
print("  blank cumulative cells anywhere in the series: %s"
      % ", ".join(str(b) for b in blanks))

MON, SAT, SUN = 0, 5, 6


def wk(end_sunday, col, days=7):
    """increment of `col` over the `days` days ending `days-1` after the week's Monday"""
    start = end_sunday - dt.timedelta(days=7)
    stop = end_sunday - dt.timedelta(days=7 - days)
    a, b = val(start, col), val(stop, col)
    if a is None or b is None:
        return None
    return b - a


EW = {n: dt.date(2026, 10, 4) + dt.timedelta(days=7 * (n - 40)) for n in range(37, 44)}

print("\n  Report-date weekly increments from the series (7-day where available, and Mon-Sat):")
print("    week  ending       d(cases) 7d  d(deaths) 7d | d(cases) M-S  d(deaths) M-S")
for n in range(37, 44):
    e = EW[n]
    c7, d7 = wk(e, CC, 7), wk(e, CD, 7)
    c6, d6 = wk(e, CC, 6), wk(e, CD, 6)
    print("    EW%-3d %s %12s %12s | %12s %14s"
          % (n, e,
             "-" if c7 is None else c7, "-" if d7 is None else d7,
             "-" if c6 is None else c6, "-" if d6 is None else d6))

EW42_C6, EW42_D6 = wk(EW[42], CC, 6), wk(EW[42], CD, 6)
EW43_C6, EW43_D6 = wk(EW[43], CC, 6), wk(EW[43], CD, 6)
EW42_C7, EW42_D7 = wk(EW[42], CC, 7), wk(EW[42], CD, 7)
EW41_C7, EW41_D7 = wk(EW[41], CC, 7), wk(EW[41], CD, 7)

print("\n  Like-for-like Mon-Sat: cases %d -> %d (%+.1f%%), deaths %d -> %d (%+.1f%%)"
      % (EW42_C6, EW43_C6, 100 * (EW43_C6 / float(EW42_C6) - 1),
         EW42_D6, EW43_D6, 100 * (EW43_D6 / float(EW42_D6) - 1)))
print("  The CASE flow is a plateau with a slight rise; the DEATH flow jumps by a third.")


# --------------------------------------------------------------------------------------
# SECTION 2 -- the cohort week reconciled against the qualitative summaries
# --------------------------------------------------------------------------------------
rule("SECTION 2  four-axis reconciliation of the cohort week against the in-repo summaries")

# INSP SitReps N 158-163 (reporting days 19-24 Oct 2026), read from
#   data/spread-summaries/spread_summary.json entry 0  (daily national narrative)
#   data/npi-summaries/npi_summary.json       entry 5  (samples analysed / positives)
#   data/context-summaries/context_summary.json entries 209, 215 (alert cascade)
# columns: date, sitrep, narrative new cases, community post-mortem deaths, intra-CTE deaths,
#          samples analysed, laboratory positives, cumulative cases printed in that SitRep
NARR43 = [
    (dt.date(2026, 10, 19), "158", 85, 29, 15, 514, 85, 9637),
    (dt.date(2026, 10, 20), "159", 67, 23, 18, 462, 67, 9704),
    (dt.date(2026, 10, 21), "160", 71, 23, 18, 580, 71, 9765),
    (dt.date(2026, 10, 22), "161", 51, 12, 18, 545, 51, 9816),
    (dt.date(2026, 10, 23), "162", 60, 31, 15, 450, 60, 9876),
    (dt.date(2026, 10, 24), "163", 88, 26, 12, 512, 88, 9964),
]
# the same six columns for EW42's Mon-Sat, for the like-for-like comparison
NARR42 = [
    (dt.date(2026, 10, 12), "151", 79, 18, 11, 419, 79, 9144 + 0),
    (dt.date(2026, 10, 13), "152", 68, 20, 11, 394, 68, 0),
    (dt.date(2026, 10, 14), "153", 65, 22, 15, 506, 65, 0),
    (dt.date(2026, 10, 15), "154", 71, 18, 14, 462, 71, 0),
    (dt.date(2026, 10, 16), "155", 65, 18, 8, 455, 65, 0),
    (dt.date(2026, 10, 17), "156", 40, 9, 16, 411, 40, 0),
]

print("  date        SitRep  cases  community  intra-CTE  deaths  samples  lab+   series d")
for (d, sr, c, com, cte, smp, pos, cum) in NARR43:
    sd = val(d, CC) - val(d - dt.timedelta(days=1), CC)
    print("  %s   N%-4s %5d %10d %10d %7d %8d %5d %9d"
          % (d, sr, c, com, cte, com + cte, smp, pos, sd))

COM43 = sum(x[3] for x in NARR43)
CTE43 = sum(x[4] for x in NARR43)
SMP43 = sum(x[5] for x in NARR43)
POS43 = sum(x[6] for x in NARR43)
NARRC43 = sum(x[2] for x in NARR43)
COM42 = sum(x[3] for x in NARR42)
CTE42 = sum(x[4] for x in NARR42)
SMP42 = sum(x[5] for x in NARR42)
POS42 = sum(x[6] for x in NARR42)
NARRC42 = sum(x[2] for x in NARR42)

print("\n  EW43 Mon-Sat totals: cases(narrative) %d, community %d, intra-CTE %d, deaths %d,"
      % (NARRC43, COM43, CTE43, COM43 + CTE43))
print("                       samples %d, laboratory positives %d" % (SMP43, POS43))

print("\n  Axis 1  community + intra-CTE deaths vs the series' death increment")
print("          %d + %d = %d   against the series' %d  -> difference %+d"
      % (COM43, CTE43, COM43 + CTE43, EW43_D6, (COM43 + CTE43) - EW43_D6))
print("          EW42 Mon-Sat: %d + %d = %d against %d -> difference %+d (exact)"
      % (COM42, CTE42, COM42 + CTE42, EW42_D6, (COM42 + CTE42) - EW42_D6))
assert (COM42 + CTE42) == EW42_D6

print("\n  Axis 2  the narrative cumulative chain against the series -- A BACKWARD REVISION")
prev_cum = val(dt.date(2026, 10, 18), CC)
rev_cases = 0
for (d, sr, c, com, cte, smp, pos, cum) in NARR43:
    implied = prev_cum + c
    delta = cum - implied
    rev_cases += delta
    flag = "" if delta == 0 else "   <-- %+d correction applied by INSP" % delta
    print("          %s N%-4s  %d + %d = %d ; SitRep prints %d%s"
          % (d, sr, prev_cum, c, implied, cum, flag))
    prev_cum = cum
print("          net correction over the cohort week: %+d confirmed cases" % rev_cases)
print("          narrative daily new cases sum to %d; the series increment is %d; the gap is the"
      % (NARRC43, EW43_C6))
print("          %+d de-duplication INSP itself applied to its cumulative on 21 October."
      % rev_cases)
print("          The matching death side: narrative deaths %d vs series %d (%+d)."
      % (COM43 + CTE43, EW43_D6, (COM43 + CTE43) - EW43_D6))
print("          This is the FIRST directly observed backward revision inside a cohort week in")
print("          this run series -- the published cumulative is not purely additive.")
assert rev_cases == EW43_C6 - NARRC43

print("\n  Axis 3  each day's confirmations vs that day's laboratory positives")
n_match = 0
for (d, sr, c, com, cte, smp, pos, cum) in NARR43:
    if c == pos:
        n_match += 1
print("          narrative new cases == laboratory positives on %d of %d days" % (n_match, 6))
print("          (the national confirmation counter and the laboratory table agree every day of")
print("           EW43; the only divergence of the week is the cumulative correction of Axis 2)")

print("\n  Axis 4  provincial composition -- the epicentre of REPORTING is shifting")
# provincial new confirmations, same sources (spread_summary entry 0 daily narrative)
PROV43 = {"Ituri": [43, 37, 40, 27, 28, 44], "NordKivu": [33, 29, 27, 20, 29, 39]}
PROV42 = {"Ituri": [40, 41, 31, 41, 44, 27], "NordKivu": [27, 25, 28, 22, 14, 9]}
i42, n42 = sum(PROV42["Ituri"]), sum(PROV42["NordKivu"])
i43, n43 = sum(PROV43["Ituri"]), sum(PROV43["NordKivu"])
print("          EW42 Mon-Sat: Ituri %d (%.1f%%), Nord-Kivu %d (%.1f%%) of %d confirmations"
      % (i42, 100.0 * i42 / NARRC42, n42, 100.0 * n42 / NARRC42, NARRC42))
print("          EW43 Mon-Sat: Ituri %d (%.1f%%), Nord-Kivu %d (%.1f%%) of %d confirmations"
      % (i43, 100.0 * i43 / NARRC43, n43, 100.0 * n43 / NARRC43, NARRC43))
NK_SHIFT = 100.0 * n43 / NARRC43 - 100.0 * n42 / NARRC42
print("          Nord-Kivu's share of new confirmations rises %+.1f pp in one week." % NK_SHIFT)
print("          Nord-Kivu is the province that this week carried the alert-verification")
print("          backlog, the investigation backlog, the burial carry-over and the weakest")
print("          pillar reporting (Section 3) -- a COMPOSITIONAL lengthening of the pipeline")
print("          that works against the Ituri-led improvements.")


# --------------------------------------------------------------------------------------
# SECTION 3 -- truncation and delay-shape evidence
# --------------------------------------------------------------------------------------
rule("SECTION 3  truncation and delay-shape evidence, with arithmetic")

print("\n3.1  The cohort week is observed 6 of 7 days (anchor Sat 24 Oct, week ends Sun 25 Oct).")
print("     Horizon 0 is DEFINED as 'reported by Sun 25 Oct' either way, so the missing Sunday")
print("     changes the EVIDENCE QUALITY and the implied-count arithmetic (Section 8), not the")
print("     definition.  Every comparison below is 6 days against 6 days.")

print("\n3.2  Laboratory throughput -- the 'expansion' signature, a THIRD consecutive week")
pos42 = 100.0 * POS42 / SMP42
pos43 = 100.0 * POS43 / SMP43
tpc42 = SMP42 / float(EW42_C6)
tpc43 = SMP43 / float(EW43_C6)
print("     %-18s %9s %10s %11s %12s %s"
      % ("", "samples", "per day", "positives", "positivity", "tests/confirmed case"))
print("     EW42 (12-17 Oct)  %9d %10.1f %11d %11.2f%% %18.3f"
      % (SMP42, SMP42 / 6.0, POS42, pos42, tpc42))
print("     EW43 (19-24 Oct)  %9d %10.1f %11d %11.2f%% %18.3f"
      % (SMP43, SMP43 / 6.0, POS43, pos43, tpc43))
LAB_THRU = 100.0 * (SMP43 / float(SMP42) - 1)
LAB_POSPP = pos43 - pos42
LAB_TPC = 100.0 * (tpc43 / tpc42 - 1)
print("     move: throughput %+.1f%%/day, positivity %+.2f pp, tests per confirmed case %+.1f%%"
      % (LAB_THRU, LAB_POSPP, LAB_TPC))
print("     A rising testing denominator at FALLING positivity with MORE tests per confirmed")
print("     case is the expansion signature -> SHORTER delay.  Sequence of this indicator:")
print("     EW38 long, EW39 short, EW40 long, EW41 short, EW42 short, EW43 short -- the THIRD")
print("     consecutive confirmation, and the move is ~3x EW42's.  The half-weight damping rule")
print("     introduced on 2026-10-13 is therefore RAISED to 0.7 weight (Section 4, cases_m).")
print("     Capacity (WHO, in-repo npi_summary entry 5 / context entry 276, data of 19 Oct):")
print("     26 active laboratories, combined reported capacity now >5 000 samples a day against")
print("     >4 700 on 4 Oct, the newest established at Biakato in Mandima health zone -- i.e. IN")
print("     the Ituri epicentre axis.  Utilisation %.1f/5000 = %.1f%%: the binding constraint is"
      % (SMP43 / 6.0, 100.0 * (SMP43 / 6.0) / 5000.0))
print("     flow and result return, which is what the model parameter m represents.")

print("\n3.3  The alert cascade: referral UP, investigation and verification DOWN with a named")
print("     carry-over backlog  (context_summary entries 209, 215, 134)")
# validated / investigated / transferred, Mon-Sat of each week
CAS42 = [(522, 496, 262), (513, 506, 317), (612, 612, 242), (545, 528, 240),
         (530, 513, 271), (458, 450, 151)]
CAS43 = [(556, 533, 272), (663, 656, 293), (481, 469, 255), (451, 410, 261),
         (549, 449, 236), (424, 375, 237)]
v42, i42c, t42 = (sum(x[0] for x in CAS42), sum(x[1] for x in CAS42), sum(x[2] for x in CAS42))
v43, i43c, t43 = (sum(x[0] for x in CAS43), sum(x[1] for x in CAS43), sum(x[2] for x in CAS43))
INV42, INV43 = 100.0 * i42c / v42, 100.0 * i43c / v43
REF42, REF43 = 100.0 * t42 / i42c, 100.0 * t43 / i43c
print("     investigation of validated suspects : %.1f%% -> %.1f%%  (%+.1f pp)"
      % (INV42, INV43, INV43 - INV42))
print("     uninvestigated suspects in the week : %d -> %d  (x%.1f)"
      % (v42 - i42c, v43 - i43c, (v43 - i43c) / float(v42 - i42c)))
print("     referral of investigated suspects   : %.1f%% -> %.1f%%  (%+.1f pp)"
      % (REF42, REF43, REF43 - REF42))
# verification: EW42 all six days published; EW43 only three days published
VER42 = [(3098, 3047), (3140, 3080), (4048, 3988), (3779, 3421), (3320, 3289), (2659, 2651)]
VER43 = [(3184, 3184), (3856, 3643), (4068, 3427)]   # 19, 20, 23 Oct -- the only days published
ver42 = 100.0 * sum(x[1] for x in VER42) / sum(x[0] for x in VER42)
ver43 = 100.0 * sum(x[1] for x in VER43) / sum(x[0] for x in VER43)
print("     alert verification                  : %.1f%% (6 d) -> %.1f%% (3 d published)"
      % (ver42, ver43))
print("     On 23 October Nord-Kivu left 626 of its 2 074 alerts unverified INCLUDING 972 ALERTS")
print("     CARRIED OVER FROM THE PREVIOUS DAY, and 85 of the 100 suspects left uninvestigated")
print("     nationally were in that province; 34 of 49 again on 24 October.  This is the first")
print("     explicitly named day-scale backlog in the alert stream of this run series.")

print("\n3.4  Contact follow-up: the clearest front-end IMPROVEMENT of the series")
CF42 = [77.6, 81.8, 78.0, 79.2, 79.1, 80.0]
CF43 = [77.8, 79.7, 84.8, 89.1, 88.4, 87.1]
cf42, cf43 = sum(CF42) / 6.0, sum(CF43) / 6.0
print("     EW42 Mon-Sat %s  mean %.2f%%" % (CF42, cf42))
print("     EW43 Mon-Sat %s  mean %.2f%%" % (CF43, cf43))
print("     %+.2f pp -- the largest weekly gain recorded in this run series, Bunia recovering"
      % (cf43 - cf42))
print("     from 26.0% (18 Oct) to 38.8% (19 Oct) and then dropping out of the critical list.")
print("     CAVEAT (context_summary 242): the denominator is not comparable day to day --")
print("     30 130 -> 33 736 -> 28 067 -> 36 218 -> 37 552 contacts across six, five, five and")
print("     four reporting provinces, and the 23 Oct report gives two different numerators for")
print("     the same day (88.4% and 88.1%).  Precision beyond ~1 pp here is not real.")
print("     WHO's own weekly read for 12-18 Oct is the OPPOSITE sign (81.4% -> 79.0% with the")
print("     workload up 18.1%), because it covers the previous week; the two do not conflict.")

print("\n3.5  Ituri ring opening around confirmed cases  (context_summary 237)")
RINGS43 = [(None, 76.3), (21, 31), (29, 46), (25, 41), (24, 29), (35, 38)]
num = sum(a for a, b in RINGS43 if a is not None)
den = sum(b for a, b in RINGS43 if a is not None)
print("     EW42 weighted 52.6%; EW43 published ratios 21/31, 29/46, 25/41, 24/29, 35/38 =")
print("     %d/%d = %.1f%% (plus 76.3%% on 19 Oct) -- an improvement of roughly +20 pp."
      % (num, den, 100.0 * num / den))

print("\n3.6  Deaths: the collection queue worsened on BOTH channels")
print("     Ituri, on the common burial-alert denominator (context_summary 70, 63):")
IT42 = (686, 461, 488)          # alerts, burials performed, bodies swabbed  (EW42, 7 d)
IT43_alerts_sw = 115 + 86 + 87 + 78          # days publishing both alerts and swabs
IT43_swabs = 86 + 53 + 50 + 56
IT43_alerts_b = 115 + 86 + 87 + 76 + 78
IT43_burials = 85 + 54 + 51 + 47 + 56
print("       EW42 : %d alerts, %d burials performed (%.1f%%), %d bodies swabbed"
      % (IT42[0], IT42[1], 100.0 * IT42[1] / IT42[0], IT42[2]))
print("              swabs per published burial alert %.1f%%" % (100.0 * IT42[2] / IT42[0]))
print("       EW43 : burials %d/%d = %.1f%% ; swabs %d/%d = %.1f%% on the days publishing both"
      % (IT43_burials, IT43_alerts_b, 100.0 * IT43_burials / IT43_alerts_b,
         IT43_swabs, IT43_alerts_sw, 100.0 * IT43_swabs / IT43_alerts_sw))
SWAB_PP = 100.0 * IT43_swabs / IT43_alerts_sw - 100.0 * IT42[2] / IT42[0]
print("       swabs per alert %+.1f pp, burial completion %+.1f pp -- both worse."
      % (SWAB_PP, 100.0 * IT43_burials / IT43_alerts_b - 100.0 * IT42[1] / IT42[0]))
print("     Nord-Kivu (context_summary 182): 44 (19 Oct), 57 (20 Oct) and 50 (24 Oct) safe and")
print("     dignified burials carried over to the following day for want of the families'")
print("     agreement -- a standing queue slightly LONGER than EW42's 40-50 -- and, new this")
print("     week, bodies that could NOT be swabbed at Vuhovi (19 Oct) and Musienene (20 Oct)")
print("     for community/family resistance.  In EW42 Nord-Kivu recorded no sampling failure at")
print("     all; that was the explicit reason the 2026-10-20 run held m_com back.  It is gone.")
print("     DISAGREEMENT WITH THE SERIES, recorded and NOT used as a week-on-week move: WHO")
print("     reports national safe-burial completion rising from ~81% in early October to 95% by")
print("     19 October on a three-day moving average, which cannot be reconciled with INSP's own")
print("     daily provincial figures (Ituri 58.6-73.9% completion across EW43).  WHO's text")
print("     itself still lists unsuccessful burials and incomplete swabbing as persisting.")

print("\n3.7  Deaths: the back-end capacity squeeze RETURNED and set a record")
iso42 = [val(EW[42] - dt.timedelta(days=7 - i), ISO) for i in range(1, 7)]
iso43 = [val(EW[43] - dt.timedelta(days=7 - i), ISO) for i in range(1, 7)]
m42, m43 = sum(iso42) / 6.0, sum(iso43) / 6.0
print("     national isolation census (series column national_suspected_cases_in_isolation)")
print("       EW42 Mon-Sat %s  mean %.1f" % (iso42, m42))
print("       EW43 Mon-Sat %s  mean %.1f  (%+.1f%%, peak %d on 22 Oct = a new record,"
      % (iso43, m43, 100.0 * (m43 / m42 - 1), max(iso43)))
print("       against the previous record of 1 066 on 6 Oct)")
NKOUT42 = [25.2, 29.9, 29.9, 28.2, 26.0]      # 12,13,14,15,17 Oct (16 Oct not published)
NKOUT43 = [34.8, 30.3, 29.3, 28.9, 23.9, 29.7]
print("     Nord-Kivu patients cared for OUTSIDE treatment/transit centres (context 157):")
print("       EW42 %s mean %.1f%% ; EW43 %s mean %.1f%% (%+.1f pp)"
      % (NKOUT42, sum(NKOUT42) / len(NKOUT42), NKOUT43, sum(NKOUT43) / len(NKOUT43),
         sum(NKOUT43) / len(NKOUT43) - sum(NKOUT42) / len(NKOUT42)))
print("     Nord-Kivu beds for suspected cases 90.1%, 84.9%, 91.7% and 97.9% occupied over")
print("     21-24 Oct (context 62) -- effectively saturated; Bas-Uele's three confirmed-case")
print("     beds 100% occupied with 86 -> 106 -> 118 suspects held in ordinary establishments.")
print("     This is the same squeeze that drove the 2026-10-13 run's +6.0% on m_cte and that the")
print("     2026-10-20 run partly unwound as 'a one-week spike'.  It has returned, harder.")

print("\n3.8  Channel weights")
cs42, cs43 = 100.0 * COM42 / (COM42 + CTE42), 100.0 * COM43 / (COM43 + CTE43)
print("     community share of confirmed deaths, Mon-Sat: %.1f%% -> %.1f%%" % (cs42, cs43))
print("     7-day series: EW41 67.4%, EW42 61.1% -- the band has moved down to roughly 58-67%.")
print("     Community deaths %d -> %d (%+.1f%%), intra-CTE %d -> %d (%+.1f%%): BOTH channels"
      % (COM42, COM43, 100.0 * (COM43 / float(COM42) - 1),
         CTE42, CTE43, 100.0 * (CTE43 / float(CTE42) - 1)))
print("     surged, so the death jump is not a composition artefact.")

print("\n3.9  Batch channel: the running-median lumpiness bound  (Tariq et al. 2025 rule)")


def running_median_bound(daily, lead_in):
    """Tariq et al.: replace a spike by the running median of the previous three points; the
    excess is an UPPER BOUND on that day's batch content."""
    hist = list(lead_in)
    exc = []
    for v in daily:
        med = sorted(hist[-3:])[1]
        exc.append(max(0, v - med))
        hist.append(v)
    return exc


c_daily43 = [val(d, CC) - val(d - dt.timedelta(days=1), CC) for d, *_ in NARR43]
d_daily43 = [val(d, CD) - val(d - dt.timedelta(days=1), CD) for d, *_ in NARR43]
c_lead = [val(dt.date(2026, 10, x), CC) - val(dt.date(2026, 10, x - 1), CC) for x in (16, 17, 18)]
d_lead = [val(dt.date(2026, 10, x), CD) - val(dt.date(2026, 10, x - 1), CD) for x in (16, 17, 18)]
c_exc = running_median_bound(c_daily43, c_lead)
d_exc = running_median_bound(d_daily43, d_lead)
CBOUND = sum(c_exc) / float(EW43_C6)
DBOUND = sum(d_exc) / float(EW43_D6)
print("     cases  EW43 daily %s  lead-in %s" % (c_daily43, c_lead))
print("            excesses %s -> bound %d/%d = %.3f   (EW42: 0.088)"
      % (c_exc, sum(c_exc), EW43_C6, CBOUND))
print("     deaths EW43 daily %s  lead-in %s" % (d_daily43, d_lead))
print("            excesses %s -> bound %d/%d = %.3f   (EW42: 0.109)"
      % (d_exc, sum(d_exc), EW43_D6, DBOUND))
print("     The case bound rises again; the death bound eases slightly.")

print("\n3.10 The pipeline's own backfill  (DRC_numerical_data_daily_metadata.json)")
print("     * the GitHub mirror was NOT re-downloaded this run (downloaded_this_run false,")
print("       used_local_cache false) and its latest_date is 2026-10-21 -- three days behind the")
print("       anchor.  2026-10-22, -23 and -24 entered through insp_gap_fallbacks / insp_fallback")
print("       (SitReps N161, N162, N163), with values identical to the series.")
print("     * the mirror HAS advanced since last run (2026-10-16 -> 2026-10-21), yet 2026-10-07")
print("       and 2026-10-08 are STILL blank for both cumulative metrics, with the INSP parser")
print("       still returning the spurious 4 / 2.  Third consecutive week: a durable hole.")
print("     * no new in-place supersession: outdated_INSP_reports.csv still ends at 2026-10-05.")
print("     * last FULL provincial harmonisation 2026-07-22 -> %s = %d days, against an observed"
      % (ANCHOR_DATE, (ANCHOR_DATE - LAST_HARM).days))
print("       cadence of 17-19 days.")
print("     * the Ituri block of 493 confirmed deaths 'to be allocated' by health zone was NOT")
print("       republished during EW43 (context_summary 67 last covers 16 Oct): still parked,")
print("       neither growing nor clearing.")
print("     * AGAINST the batch channel, new this week: the %+d-case correction of 21 October"
      % rev_cases)
print("       (Axis 2) shows part of the harmonisation route runs in DAYS, not weeks.")

print("\n3.11 The Sunday rhythm -- needed for Section 8, and a live short-delay signal")
sun_rows = []
for n in range(31, 43):
    e = EW[n] if n in EW else dt.date(2026, 10, 4) + dt.timedelta(days=7 * (n - 40))
    c_w, d_w = wk(e, CC, 7), wk(e, CD, 7)
    c_s = val(e, CC) - val(e - dt.timedelta(days=1), CC) if val(e, CC) is not None else None
    d_s = val(e, CD) - val(e - dt.timedelta(days=1), CD) if val(e, CD) is not None else None
    if None not in (c_w, d_w, c_s, d_s):
        sun_rows.append((e, c_s / float(c_w), d_s / float(d_w)))
print("     week ending   Sunday share of the week (cases / deaths)")
for e, a, b in sun_rows:
    print("       %s      %5.1f%%   %5.1f%%" % (e, 100 * a, 100 * b))
SUN_C_ALL = sum(a for _, a, _ in sun_rows) / len(sun_rows)
SUN_D_ALL = sum(b for _, _, b in sun_rows) / len(sun_rows)
SUN_C_2 = sum(a for _, a, _ in sun_rows[-2:]) / 2.0
SUN_D_2 = sum(b for _, _, b in sun_rows[-2:]) / 2.0
print("     mean over the listed weeks: cases %.1f%%, deaths %.1f%%" % (100 * SUN_C_ALL,
                                                                       100 * SUN_D_ALL))
print("     mean of the LAST TWO weeks: cases %.1f%%, deaths %.1f%%" % (100 * SUN_C_2,
                                                                       100 * SUN_D_2))
print("     Sunday has turned from a dip into a CATCH-UP day; the 2026-10-20 run's scoring")
print("     showed a 12.3% rule undershooting EW41 by 7.7%.  Section 8 therefore draws the")
print("     Sunday share over a wide range spanning both regimes.")

print("\n3.12 What the permitted evidence does NOT let me assess")
print("     * NO REPORTING TRIANGLE.  There is no public onset-by-delay matrix and no published")
print("       onset-date curve for this outbreak, so the delay PMF is SPECIFIED, not ESTIMATED.")
print("       This remains the dominant uncertainty of the whole exercise.")
print("     * No turnaround-time series: WHO still names turnaround-time monitoring as a gap, so")
print("       the single most direct measurement of m is absent.  Section 3.2 is a PROXY.")
print("     * No onset-to-report gap published by INSP or WHO.")
print("     * The cohort week's Sunday is not observed at all.")
print("     * Alert verification is published on only 3 of the 6 cohort days.")
print("     * The alert and contact denominators are not comparable day to day: the provincial")
print("       alert table covered seven provinces on 20 Oct, five on 21-23 and FOUR on 24 Oct.")
print("     * Internal inconsistencies persist (two numerators for 23 Oct contact follow-up;")
print("       Bas-Uele publishing a 99.5% follow-up rate while transmitting no alert data).")
print("     * Security and access enter only as incident counts (an armed attack on a point of")
print("       control killing a response worker in Kalunguta; a burial team assaulted); their")
print("       contribution to the delay tail cannot be separated out.")
print("     * The NEVER-reported fraction is out of scope here (separate underreporting task).")


# --------------------------------------------------------------------------------------
# SECTION 4 -- priors
# --------------------------------------------------------------------------------------
rule("SECTION 4  priors -- every judgement call, its move and its basis")

PRIORS = {
    "cases_m": (4.72, 8.08, "U(4.85, 8.05)",
                "midpoint 6.45 -> 6.40 d (-0.8%%), range WIDENED from 3.20 to 3.36 days. "
                "FOR SHORTENING (about -5.0%% in total): contact follow-up %+.2f pp (%.1f -> "
                "%.1f%%), the largest weekly gain of the series, with Bunia off the critical "
                "list; Ituri ring opening ~52.6 -> ~72%% (+20 pp); referral of investigated "
                "suspects %+.1f pp; and a laboratory expansion signature for the THIRD "
                "consecutive week (throughput %+.1f%%/day, positivity %+.2f pp, tests per "
                "confirmed case %+.1f%%, national capacity 4 700 -> >5 000 a day, a new "
                "laboratory at Biakato INSIDE the Ituri epicentre axis) -- three confirmations "
                "in a row raise the damping weight on that indicator from 0.5 to 0.7. "
                "AGAINST (about -4.2%%, i.e. nearly offsetting): investigation of validated "
                "suspects %+.1f pp with %d uninvestigated in the week against %d, and an "
                "explicitly named Nord-Kivu backlog of 972 alerts carried over on 23 Oct; "
                "pillar reporting falling from seven to FOUR reporting provinces; the "
                "dynamical-bias correction (Section 4b) now pointing long; and a back-end "
                "isolation squeeze at a record census. DECISIVE, and why this is a near-wash "
                "rather than a clear shortening: Nord-Kivu's share of new confirmations rose "
                "%+.1f pp in one week, and Nord-Kivu is precisely the province carrying the "
                "verification, investigation, burial and reporting backlogs, while the "
                "improvements are concentrated in Ituri, whose share is falling. The widened "
                "range carries that provincial divergence."
                % (cf43 - cf42, cf42, cf43, REF43 - REF42, LAB_THRU, LAB_POSPP, LAB_TPC,
                   INV43 - INV42, v43 - i43c, v42 - i42c, NK_SHIFT)),
    "cases_s": (0.78, 1.22, "U(0.76, 1.20)",
                "widened a further 0.02 at both ends. EW43's daily counts (%s) swing less than "
                "EW42's 2.4x, but the delay distribution is now an explicit MIXTURE of two "
                "provincial regimes -- an Ituri pipeline improving on every front-end indicator "
                "and a Nord-Kivu pipeline running a multi-day alert backlog -- and that "
                "between-province heterogeneity belongs in the dispersion, not in the median. "
                "The unobserved Sunday of the cohort week adds to it."
                % (c_daily43,)),
    "cases_q": (0.046, 0.158, "U(0.042, 0.152)",
                "midpoint 0.097 -> 0.102 (+5%%). The running-median bound rose again, 0.088 -> "
                "%.3f; 2026-10-07/08 are still blank after the mirror advanced to 2026-10-21, a "
                "third consecutive week, so the pipeline hole is durable; the last full "
                "provincial harmonisation is now %d days overdue against a 17-19-day cadence; "
                "and INSP applied a visible %+d-case de-duplication to its own cumulative on "
                "21 October. HELD BACK from a larger rise by two facts pointing the other way: "
                "that correction took DAYS, not weeks, so part of the harmonisation route is "
                "fast and does not belong in a 6-to-94-day batch channel; and ECDC's public "
                "page has dropped the 'under continuous review and harmonisation' language it "
                "carried last week while closing its lag to the in-repo anchor from one day to "
                "zero."
                % (CBOUND, (ANCHOR_DATE - LAST_HARM).days, rev_cases)),
    "deaths_m_com": (8.55, 13.29, "U(8.38, 13.03)",
                     "midpoint 10.71 -> 10.92 d (+2.0%%). Ituri's swabs per published burial "
                     "alert fell %+.1f pp on the common denominator and its burial completion "
                     "slipped again; Nord-Kivu's standing queue of bodies held for family "
                     "agreement lengthened to 44-57 a day; and -- the reason this is a larger "
                     "move than last week's +1.0%% -- Nord-Kivu recorded ACTUAL SAMPLING "
                     "FAILURES this week (Vuhovi 19 Oct, Musienene 20 Oct) where in EW42 it "
                     "recorded none. The 2026-10-20 run's explicit hold-back ('the queue is in "
                     "collection, not in the laboratory step') no longer holds. The "
                     "dynamical-bias correction points the same way and harder here than for "
                     "cases, because community deaths rose %+.1f%% week on week."
                     % (SWAB_PP, 100.0 * (COM43 / float(COM42) - 1))),
    "deaths_s_com": (0.96, 1.37, "U(0.95, 1.35)",
                     "widened a touch again: a queue of 44-57 bodies held for family agreement, "
                     "now combined with outright swab refusals, lengthens the RIGHT TAIL of the "
                     "community channel without moving its median."),
    "deaths_m_cte": (6.64, 9.36, "U(6.38, 9.00)",
                     "midpoint 7.69 -> 8.00 d (+4.0%%): the 2026-10-20 run's partial unwind is "
                     "REVERSED, because the capacity constraint it judged a one-week spike came "
                     "straight back and harder. The national isolation census rose %+.1f%% to a "
                     "mean of %.0f with a new record of %d on 22 October; Nord-Kivu's share of "
                     "patients held outside treatment and transit centres widened %+.1f pp; its "
                     "beds for suspected cases ran at 90.1, 84.9, 91.7 and 97.9%% occupancy over "
                     "21-24 October; Bas-Uele's three confirmed-case beds stayed 100%% occupied "
                     "with 86 -> 106 -> 118 suspects in ordinary establishments. Capped at +4.0%% "
                     "(not the +6.0%% of 2026-10-13) by the lesson carried forward from that run "
                     "and because Ituri's own bed occupancy is only 38-40%%: the squeeze is "
                     "provincial, not national."
                     % (100.0 * (m43 / m42 - 1), m43, max(iso43),
                        sum(NKOUT43) / len(NKOUT43) - sum(NKOUT42) / len(NKOUT42))),
    "deaths_s_cte": (0.56, 0.90, "U(0.56, 0.90)",
                     "unchanged for a third run: the intra-treatment-centre return path remains "
                     "the tightest, least dispersed component of the model."),
    "deaths_w_com": (0.55, 0.68, "U(0.55, 0.70)",
                     "midpoint 0.625 -> 0.615. Observed community share of confirmed deaths: "
                     "EW41 67.4%%, EW42 61.1%% (7-day), EW42 %.1f%% -> EW43 %.1f%% on the "
                     "like-for-like Mon-Sat basis. The band has settled lower, around 58-67%%, "
                     "so the upper end comes down while the lower end holds."
                     % (cs42, cs43)),
    "deaths_q": (0.062, 0.192, "U(0.065, 0.200)",
                 "midpoint 0.1325 -> 0.127 (-4%%), essentially flat. The death lumpiness bound "
                 "eased 0.109 -> %.3f and the Ituri 493-deep unallocated-death block was not "
                 "republished at all during EW43, so no new information arrived on it. It stays "
                 "well ABOVE q_cases because that block is still parked, because the one "
                 "observed full harmonisation (22 Jul) moved deaths +22.8%% against cases "
                 "+14.5%%, and because a %+.1f%% one-week jump in reported deaths is itself the "
                 "signature of a collection queue clearing in lumps."
                 % (DBOUND, 100.0 * (EW43_D6 / float(EW42_D6) - 1))),
    "b_h": (56.0, 94.0, "U(56, 88)",
            "upper end tracks the elapsed interval since the last full provincial harmonisation "
            "(22 Jul -> %s = %d days); lower end unchanged, staying above van de Kassteele et "
            "al.'s D ~ 42 d (~99%% complete in six weeks in a STRONG European system). Under the "
            "eventually-reported denominator the >+4-week residual is driven almost entirely by "
            "this tail, so b_h is drawn rather than fixed."
            % (ANCHOR_DATE, (ANCHOR_DATE - LAST_HARM).days)),
}
A_H = 6.0   # shortest observed lag from a provincial reconciliation to its national appearance

ORDER = ["cases_m", "cases_s", "cases_q", "deaths_m_com", "deaths_s_com", "deaths_m_cte",
         "deaths_s_cte", "deaths_w_com", "deaths_q", "b_h"]
for k in ORDER:
    lo, hi, old, basis = PRIORS[k]
    print("\n  %-14s U(%.3f, %.3f)   [2026-10-20: %s]" % (k, lo, hi, old))
    words, line = basis.split(), "      "
    for w in words:
        if len(line) + len(w) + 1 > 96:
            print(line)
            line = "      "
        line += w + " "
    print(line)
print("\n  a_h = %.0f days (fixed)" % A_H)

rule("SECTION 4b  the dynamical-bias correction")
print("  Charniga et al. 2024 (re-verified 2026-10-27): right truncation 'biases the incubation")
print("  period and serial interval toward shorter intervals'; 'during the increasing phase of")
print("  an epidemic, patients with short delays are overrepresented in the recent data'; 'when")
print("  the epidemic is decreasing, patients with long delays are overrepresented'.")
print("  EW42 -> EW43 Mon-Sat report-date flow: cases %+.1f%%, deaths %+.1f%%."
      % (100 * (EW43_C6 / float(EW42_C6) - 1), 100 * (EW43_D6 / float(EW42_D6) - 1)))
print("  WHO's own 21-day comparison (in-repo context_summary 118, data of 19 Oct) reads a")
print("  'renewed intensification': +10.4% confirmed cases and +7.5% confirmed deaths against")
print("  the preceding 21 days, with Nord-Kivu +22.6% against Ituri +3.7%.")
print("  The epidemic is therefore in an INCREASING phase, so the naive read of the delay is")
print("  biased SHORT and the correction says LENGTHEN. It is used at low weight on cases")
print("  (+0.8% of the roughly +1% it would justify alone, a slight rise being a weak signal)")
print("  and at higher weight on deaths, where the one-week move is %+.1f%%."
      % (100 * (EW43_D6 / float(EW42_D6) - 1)))


# --------------------------------------------------------------------------------------
# SECTION 5 -- Monte Carlo over parameter uncertainty
# --------------------------------------------------------------------------------------
rule("SECTION 5  the delay model and the Monte Carlo")

print("""
  Occurrence-date nowcasting.  Rows of a reporting triangle are indexed by reference
  (symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
  applied to the right-truncated most recent row.  DRC publishes report-date cumulative counts
  and NO public reporting triangle, so the delay distribution is specified PARAMETRICALLY from
  (a) the in-repo pipeline evidence of Sections 2-3 and (b) published EVD / nowcasting
  benchmarks, then propagated by Monte Carlo over parameter uncertainty.

  For one cohort member with occurrence day j (0 = Mon 19 Oct ... 6 = Sun 25 Oct, uniform):

      with prob q        -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h)
      with prob (1-q)    -> routine pipeline,
                            cases  : D ~ Lognormal(median m, sigma s)
                            deaths : w_com * Lognormal(m_com, s_com)
                                   + (1 - w_com) * Lognormal(m_cte, s_cte)

  Present in EW43's own report iff j + D <= 6; present by the end of horizon week +k iff
  j + D <= 6 + 7k.  Hence INSIDE EVERY DRAW

      u0  = 1 - P(j+D <= 6)
      l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
      s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)

  so u0 = sum_k l_k + s_4 and s_k = u0 - sum_{j<=k} l_j hold EXACTLY, and because
  s_4 <= s_3 <= s_2 <= s_1 <= u0 pointwise they also hold at every quantile level.
  Each probability is evaluated ANALYTICALLY, so the only Monte Carlo noise is over parameters.
""")

SQRT2 = math.sqrt(2.0)
TMAX = 34  # 6 + 7*4


def lognorm_cdf(t, median, sigma):
    if t <= 0.0:
        return 0.0
    return 0.5 * (1.0 + math.erf((math.log(t) - math.log(median)) / (sigma * SQRT2)))


def unif_cdf(t, a, b):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    return (t - a) / (b - a)


def draw_profile(rng, metric, over=None):
    P = dict(PRIORS)
    if over:
        P.update(over)
    q = rng.uniform(*P["%s_q" % metric][:2])
    bh = rng.uniform(*P["b_h"][:2])
    if metric == "cases":
        m = rng.uniform(*P["cases_m"][:2])
        s = rng.uniform(*P["cases_s"][:2])
        F = [lognorm_cdf(t, m, s) for t in range(TMAX + 1)]
        routine_mean = m * math.exp(0.5 * s * s)
    else:
        mc = rng.uniform(*P["deaths_m_com"][:2])
        sc = rng.uniform(*P["deaths_s_com"][:2])
        mt = rng.uniform(*P["deaths_m_cte"][:2])
        st = rng.uniform(*P["deaths_s_cte"][:2])
        w = rng.uniform(*P["deaths_w_com"][:2])
        F = [w * lognorm_cdf(t, mc, sc) + (1.0 - w) * lognorm_cdf(t, mt, st)
             for t in range(TMAX + 1)]
        routine_mean = w * mc * math.exp(0.5 * sc * sc) + (1.0 - w) * mt * math.exp(0.5 * st * st)
    H = [unif_cdf(float(t), A_H, bh) for t in range(TMAX + 1)]
    FD = [(1.0 - q) * F[t] + q * H[t] for t in range(TMAX + 1)]
    mix_mean = (1.0 - q) * routine_mean + q * 0.5 * (A_H + bh)

    def Pr(T):
        return sum(FD[T - j] for j in range(7)) / 7.0

    cum = [Pr(6 + 7 * k) for k in range(5)]
    u0 = 1.0 - cum[0]
    l = [cum[k] - cum[k - 1] for k in range(1, 5)]
    s_ = [1.0 - cum[k] for k in range(1, 5)]
    return u0, l, s_, routine_mean, mix_mean


def run_mc(metric, n, seed, over=None):
    rng = random.Random(seed)
    U, L, Sv, RM, MM = [], [[] for _ in range(4)], [[] for _ in range(4)], [], []
    for _ in range(n):
        u0, l, s_, rmean, mmean = draw_profile(rng, metric, over)
        assert abs(u0 - (sum(l) + s_[3])) < 1e-12
        for k in range(4):
            assert abs(s_[k] - (u0 - sum(l[:k + 1]))) < 1e-12
        assert 1.0 >= u0 >= s_[0] >= s_[1] >= s_[2] >= s_[3] >= -1e-15
        U.append(u0)
        for k in range(4):
            L[k].append(l[k])
            Sv[k].append(s_[k])
        RM.append(rmean)
        MM.append(mmean)
    return U, L, Sv, RM, MM


def pct(sorted_vals, p):
    n = len(sorted_vals)
    idx = (p / 100.0) * (n - 1)
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (idx - lo) * (sorted_vals[hi] - sorted_vals[lo])


def qvec(vals):
    sv = sorted(vals)
    return [pct(sv, p) for _, p in QLEVELS]


print("  %d replicates, seed %d." % (N_DRAWS, SEED))
RESULT = {}
for metric in ("cases", "deaths"):
    U, L, Sv, RM, MM = run_mc(metric, N_DRAWS, SEED + (0 if metric == "cases" else 1))
    RESULT[metric] = dict(U=U, L=L, S=Sv,
                          routine_mean=sum(RM) / len(RM), mix_mean=sum(MM) / len(MM))
    print("    %-7s routine mean delay %.2f d   full-mixture mean delay %.2f d"
          % (metric, RESULT[metric]["routine_mean"], RESULT[metric]["mix_mean"]))

rule("SECTION 5b  level check against the external benchmarks")
print("  Chowell et al., North Kivu 2018-19: mean reporting delay 11.6 d (95% CI 11.3-11.9),")
print("  SD falling 8.5 -> 6.0 d.  The comparable quantity is the ROUTINE mean.")
print("    this run, DRC cases : routine %.2f d (%.1f%% vs 11.6 d), mixture %.2f d"
      % (RESULT["cases"]["routine_mean"],
         100 * (RESULT["cases"]["routine_mean"] / 11.6 - 1), RESULT["cases"]["mix_mean"]))
print("    2026-10-20 run      : routine 10.60 d, mixture 13.35 d")
print("    this run, DRC deaths: routine %.2f d, mixture %.2f d"
      % (RESULT["deaths"]["routine_mean"], RESULT["deaths"]["mix_mean"]))
print("    2026-10-20 run      : routine 16.96 d, mixture 19.88 d")
print("  epiforecasts.io BVD nowcast (page data to 6 Sep 2026, last updated 9 Sep 2026;")
print("  re-fetched 2026-10-27 and UNCHANGED): onset-to-report Gamma with implied mean ~4 d,")
print("  onset-to-death a convolution of two Gammas with implied mean ~13 d.  Report-AS-CONFIRMED")
print("  sits downstream of those, so a routine case mean near 10.5 d and a death mean near 17 d")
print("  are consistent.  NO current-outbreak count is taken from that page.")
print("  Wolffram et al. (Germany, re-verified 2026-10-27): same-day values covered 50-60% of")
print("  ultimately reported hospitalizations, 'around 85% were reached after 14 days', upward")
print("  corrections of more than 3% were still occurring 'even after 70 days', and the ~40-day")
print("  maximum delays chosen by most teams 'may have been too low'.  A ~12% (cases) / ~19%")
print("  (deaths) residual beyond four weeks in DRC is modest against that benchmark.")


# --------------------------------------------------------------------------------------
# SECTION 6 -- published quantiles, median coherence
# --------------------------------------------------------------------------------------
rule("SECTION 6  published quantiles and median coherence")

MEDI = [n for n, _ in QLEVELS].index("median")
ROWS = []
SUMM = {}
for metric in ("cases", "deaths"):
    U, L, Sv = RESULT[metric]["U"], RESULT[metric]["L"], RESULT[metric]["S"]
    qU = qvec(U)
    qL = [qvec(L[k]) for k in range(4)]
    qS_raw = [qvec(Sv[k]) for k in range(4)]

    u0_med = round(qU[MEDI], 3)
    l_med = [round(qL[k][MEDI], 3) for k in range(4)]

    # The median of a difference is not the difference of medians. Shift each still_unreported
    # row bodily so the WRITTEN medians satisfy the identity exactly at 3 dp, keeping the Monte
    # Carlo interval widths; then re-impose the cross-row ordering column by column.
    qS, shifts = [], []
    for k in range(4):
        target = round(u0_med - sum(l_med[:k + 1]), 3)
        shift = target - qS_raw[k][MEDI]
        shifts.append(shift)
        qS.append([min(1.0, max(0.0, v + shift)) for v in qS_raw[k]])
    for col in range(len(QLEVELS)):
        cap = qU[col]
        for k in range(4):
            qS[k][col] = min(qS[k][col], cap)
            cap = qS[k][col]

    print("\n  %s: median-coherence shifts on still_unreported k=1..4 : %s"
          % (metric, ", ".join("%+.4f" % s for s in shifts)))
    print("  %s: raw Monte Carlo median of still_unreported_+4 = %.4f, published %.3f"
          % (metric, qS_raw[3][MEDI], qS[3][MEDI]))

    SUMM[metric] = dict(u0=u0_med, l=l_med, s=[round(x[MEDI], 3) for x in qS],
                        u0_lo90=qU[0], u0_hi90=qU[-1], s4_lo90=qS[3][0], s4_hi90=qS[3][-1])

    ROWS.append((metric, "unreported_this_week", 0, CURRENT_WEEK_ENDING, qU))
    for k in range(4):
        ROWS.append((metric, "late_report_fraction", k + 1,
                     CURRENT_WEEK_ENDING + dt.timedelta(days=7 * (k + 1)), qL[k]))
    for k in range(4):
        ROWS.append((metric, "still_unreported_fraction", k + 1,
                     CURRENT_WEEK_ENDING + dt.timedelta(days=7 * (k + 1)), qS[k]))


# --------------------------------------------------------------------------------------
# SECTION 7 -- sensitivity
# --------------------------------------------------------------------------------------
rule("SECTION 7  sensitivity -- median u0 / s4, one block at a time (paired 40 000-draw stream)")

NS = 40000


def sens(metric, over, seed):
    U, L, Sv, _, _ = run_mc(metric, NS, seed, over)
    return pct(sorted(U), 50), pct(sorted(Sv[3]), 50)


for metric, variations in (
    ("cases", [("baseline", None),
               ("cases_m held at 2026-10-20's U(4.85, 8.05)", {"cases_m": (4.85, 8.05, "", "")}),
               ("cases_m lengthened to U(4.95, 8.31) (+3%)", {"cases_m": (4.95, 8.31, "", "")}),
               ("cases_s held at U(0.76, 1.20)", {"cases_s": (0.76, 1.20, "", "")}),
               ("cases_q held at U(0.042, 0.152)", {"cases_q": (0.042, 0.152, "", "")}),
               ("b_h held at U(56, 88)", {"b_h": (56.0, 88.0, "", "")}),
               ("b_h at U(42, 46) (van de Kassteele-like)", {"b_h": (42.0, 46.0, "", "")})]),
    ("deaths", [("baseline", None),
                ("deaths_m_com held at U(8.38, 13.03)",
                 {"deaths_m_com": (8.38, 13.03, "", "")}),
                ("deaths_m_cte held at U(6.38, 9.00) (no squeeze reversal)",
                 {"deaths_m_cte": (6.38, 9.00, "", "")}),
                ("deaths_w_com held at U(0.55, 0.70)",
                 {"deaths_w_com": (0.55, 0.70, "", "")}),
                ("deaths_q held at U(0.065, 0.200)", {"deaths_q": (0.065, 0.200, "", "")}),
                ("b_h held at U(56, 88)", {"b_h": (56.0, 88.0, "", "")})]),
):
    sd = 777000 + (0 if metric == "cases" else 1)
    base = None
    print("\n  %s" % metric)
    for label, over in variations:
        u, s4 = sens(metric, over, sd)
        if base is None:
            base = (u, s4)
            print("    %-56s u0 %.3f        s4 %.3f" % (label, u, s4))
        else:
            print("    %-56s u0 %.3f (%+.3f) s4 %.3f (%+.3f)"
                  % (label, u, u - base[0], s4, s4 - base[1]))
print("\n  (sensitivity baselines use a 40 000-draw paired stream and so differ from the")
print("   published medians by a few thousandths -- Monte Carlo noise plus the Section 6 shift)")


# --------------------------------------------------------------------------------------
# SECTION 8 -- implied counts (context only, NOT a count forecast)
# --------------------------------------------------------------------------------------
rule("SECTION 8  implied counts for context -- NOT a count forecast")

print("  The series is by REPORT DATE, so a reporting week's total mixes occurrence weeks.")
print("  Under week-on-week growth G of the eventually-reported occurrence cohort,")
print("      R_W = I_W * [ (1 - u0) + sum_k l_k / G^k + s_4 / G^5.5 ].")
print("  EW43 is observed 6 of 7 days, so R_W must first be COMPLETED with a Sunday share.")

SUN_SHARE = (0.12, 0.21)     # drawn; spans the 2026-08/09 regime (~12-13%) and the new one (~20%)
sun_mid = 0.5 * (SUN_SHARE[0] + SUN_SHARE[1])
print("\n  Sunday-share prior U(%.2f, %.2f), centre %.3f: it spans the long-run mean of the"
      % (SUN_SHARE[0], SUN_SHARE[1], sun_mid))
print("  listed weeks (cases %.1f%%, deaths %.1f%%) AND the inverted last-two-week regime"
      % (100 * SUN_C_ALL, 100 * SUN_D_ALL))
print("  (cases %.1f%%, deaths %.1f%%).  The 2026-10-20 run scored a 12.3%% rule as undershooting"
      % (100 * SUN_C_2, 100 * SUN_D_2))
print("  EW41 by 7.7%, which is why the centre sits well above the long-run mean.")

for metric, obs6 in (("cases", EW43_C6), ("deaths", EW43_D6)):
    lo = obs6 / (1 - SUN_SHARE[0])
    hi = obs6 / (1 - SUN_SHARE[1])
    mid = obs6 / (1 - sun_mid)
    print("  %-6s EW43 Mon-Sat %d -> completed week %.0f  [%.0f, %.0f]"
          % (metric, obs6, mid, lo, hi))

RW = {"cases": EW43_C6 / (1 - sun_mid), "deaths": EW43_D6 / (1 - sun_mid)}
print("\n  Growth G of the eventually-reported occurrence cohort: centred 1.05 on [0.88, 1.30].")
print("  References: the realised EW42 -> EW43 Mon-Sat report-date ratios %.3f (cases) and"
      % (EW43_C6 / float(EW42_C6)))
print("  %.3f (deaths), and WHO's 21-day read of a renewed intensification (+10.4%% cases,"
      % (EW43_D6 / float(EW42_D6)))
print("  +7.5% deaths).  The death ratio sits ABOVE the 2026-10-20 run's whole G interval, which")
print("  is why the interval is both re-centred up and widened on the high side.")

print("\n  %-46s %10s %10s %10s" % ("", "G = 0.88", "G = 1.05", "G = 1.30"))
for metric in ("cases", "deaths"):
    u0 = SUMM[metric]["u0"]
    l = SUMM[metric]["l"]
    s4 = SUMM[metric]["s"][3]
    line_I, line_now, line_late, line_v = [], [], [], []
    for G in (0.88, 1.05, 1.30):
        f = (1 - u0) + sum(l[k] / G ** (k + 1) for k in range(4)) + s4 / G ** 5.5
        I = RW[metric] / f
        line_I.append(I)
        line_now.append(I * (1 - u0))
        line_late.append(I * sum(l))
        line_v.append(I * s4)
    print("  %-46s %10.0f %10.0f %10.0f" % ("%s: eventually-reported EW43 cohort" % metric,
                                            *line_I))
    print("  %-46s %10.0f %10.0f %10.0f" % ("  - in EW43's own report", *line_now))
    print("  %-46s %10.0f %10.0f %10.0f" % ("  - arriving late, +1...+4", *line_late))
    print("  %-46s %10.0f %10.0f %10.0f" % ("  - arriving later than +4", *line_v))
    if metric == "cases":
        case_I = list(line_I)
    else:
        print("  %-46s %9.1f%% %9.1f%% %9.1f%%"
              % ("  implied cohort CFR", *[100 * a / b for a, b in zip(line_I, case_I)]))
crude = 100.0 * ANCHOR_DEATHS / ANCHOR_CASES
print("  (series crude cumulative CFR at the anchor: %d / %d = %.1f%%)"
      % (ANCHOR_DEATHS, ANCHOR_CASES, crude))
print("""
  READING THE IMPLIED CFR -- a diagnostic, and a limitation.  The implied cohort CFR of ~%.0f%%
  at the central G sits far above the series' crude cumulative %.1f%% and above EW42's own
  report-date ratio of 221/486 = 45.5%%.  It is NOT a model artefact: EW43's own report-date
  ratio is %d/%d = %.1f%%, because deaths rose %+.1f%% while cases rose %+.1f%%.  Two readings,
  both partly true and NOT separable with the permitted evidence:
    (i)  composition -- Nord-Kivu, whose published case fatality is 56.1%% against the national
         48.6%%, took %.1f%% of the week's confirmations against %.1f%% the week before; and
    (ii) backfill -- part of EW43's death increment is the collection queue clearing for deaths
         that OCCURRED in earlier weeks (Nord-Kivu's 44-57-body carry-over, Ituri's unswabbed
         bodies), which inflates R_W for deaths relative to the EW43 occurrence cohort.
  A constant-G identity cannot represent a one-off catch-up surge, so the death column of this
  table is the least reliable part of it.  Reading (ii) is itself evidence FOR the long death
  delay and the lumpy death channel the model already carries, and it is why deaths_q stays
  well above q_cases.  None of this feeds the published fractions; Section 8 is context only.
""" % (100 * (RW["deaths"] / (((1 - SUMM["deaths"]["u0"])
                               + sum(SUMM["deaths"]["l"][k] / 1.05 ** (k + 1) for k in range(4))
                               + SUMM["deaths"]["s"][3] / 1.05 ** 5.5)))
       / (RW["cases"] / (((1 - SUMM["cases"]["u0"])
                          + sum(SUMM["cases"]["l"][k] / 1.05 ** (k + 1) for k in range(4))
                          + SUMM["cases"]["s"][3] / 1.05 ** 5.5))),
       crude, EW43_D6, EW43_C6, 100.0 * EW43_D6 / EW43_C6,
       100 * (EW43_D6 / float(EW42_D6) - 1), 100 * (EW43_C6 / float(EW42_C6) - 1),
       100.0 * n43 / NARRC43, 100.0 * n42 / NARRC42))


# --------------------------------------------------------------------------------------
# SECTION 9 -- scoring the 2026-10-20 run
# --------------------------------------------------------------------------------------
rule("SECTION 9  the 2026-10-20 forecast against what has since been observed")

PRIOR = {"cases": dict(u0=0.800, s4=0.116), "deaths": dict(u0=0.878, s4=0.190)}
print("  No prior_forecasts/ mount exists in this working tree; the previous run is read from")
print("  forecasts/future_underreporting/2026-10-20_full.csv and its reasoning file.")
print("  Published then: cases u0 %.3f / s4 %.3f ; deaths u0 %.3f / s4 %.3f"
      % (PRIOR["cases"]["u0"], PRIOR["cases"]["s4"],
         PRIOR["deaths"]["u0"], PRIOR["deaths"]["s4"]))
print("""
  What CAN and CANNOT be scored.  The published series is a report-date cumulative, so
  occurrence-date backfill for EW42 is invisible in it by construction: a late EW42 report
  appears inside a LATER reporting week's increment, never as a revision to EW42.  What is
  scorable is (a) the growth interval, (b) the week's completion rule, (c) each judgement call
  against the next week's evidence, and (d) the pipeline diagnoses.

  1.  GROWTH INTERVAL -- the first clear miss in several runs.  It set G in [0.85, 1.18] centred
      1.00.  Realised EW42 -> EW43 Mon-Sat report-date ratios: cases %.3f (inside, above centre)
      and deaths %.3f -- OUTSIDE the interval on the high side.  G is re-centred to 1.05 and
      widened to [0.88, 1.30], asymmetrically on the death side.

  2.  COMPLETION RULE -- not exercised (that run's anchor fell on the cohort week's last day).
      Its scoring of the 2026-10-13 rule stands and is used: a 12.3%% Sunday share undershot by
      7.7%%, so this run's Sunday-share prior is centred at 16.5%%, not 12-13%% (Section 8).

  3.  cases_m LENGTHENED +2.4%% on front-end deterioration.  HALF RIGHT.  The specific
      deterioration it cited was largely a one-week dip: contact follow-up came back %+.2f pp
      and Ituri ring opening by about +20 pp.  But a DIFFERENT front-end failure opened in its
      place -- investigation %+.1f pp with %d uninvestigated suspects and a named 972-alert
      Nord-Kivu carry-over.  Lesson taken: judge the front end province by province, not
      nationally.  cases_m therefore moves only -0.8%%, with a WIDER range.

  4.  THE LABORATORY DAMPING RULE COST IT.  The 2026-10-13 run introduced a half-weight damping
      on the laboratory indicator after it flip-flopped for four weeks.  It has now pointed the
      same way for THREE consecutive weeks (EW41, EW42, EW43), with EW43's move about three
      times EW42's.  The damping weight is raised from 0.5 to 0.7.  This is the single
      methodological change of this run.

  5.  ITS m_cte PARTIAL UNWIND (-3.3%%) WAS WRONG-FOOTED.  It judged the 2026-10-13 capacity
      squeeze 'a one-week spike' on an isolation census falling 3.8%% off its record.  Within
      days the census set a NEW record (%d on 22 Oct, mean %+.1f%% on the week), Nord-Kivu's
      share of patients outside the dedicated network widened again and its suspect beds ran to
      97.9%% occupancy.  The unwind is reversed, +4.0%%.  The symmetric lesson now reads: do not
      unwind a capacity judgement on one week's easing either.

  6.  ITS m_com LENGTHENING (+1.0%%) WAS RIGHT AND IS EXTENDED.  It reversed its own first draft
      once the Ituri swab denominators were made like-for-like; on that same denominator Ituri
      fell a further %+.1f pp this week.  Its explicit hold-back -- 'North Kivu records no
      sampling failure on the bodies it reaches' -- has now been falsified (Vuhovi 19 Oct,
      Musienene 20 Oct), so the move is larger this run, +2.0%%.

  7.  ITS w_com CUT TO 0.625 WAS WELL AIMED.  EW43 came in at %.1f%% on the like-for-like basis
      against EW42's %.1f%%.  The band has settled lower; the prior's upper end comes down.

  8.  ITS q_cases INCREASE WAS WELL AIMED.  The running-median bound rose again (0.088 ->
      %.3f), and this week supplied the first DIRECTLY OBSERVED backward revision of the run
      series: INSP's own cumulative absorbed a %+d-case de-duplication on 21 October.

  9.  ITS DIAGNOSIS OF THE BLANK CELLS HOLDS.  The mirror advanced from 2026-10-16 to
      2026-10-21 and 2026-10-07/08 are still blank.  Durable, third week.

  10. ITS b_h UPPER BOUND OF 88 DAYS IS AGAIN OVERTAKEN (%d days now) and extends to 94.

  11. ITS ECDC COHERENCE CHECK HAS MOVED.  ECDC's page (last updated 26 Oct 16:30, fetched
      2026-10-27) now carries DRC 'as of 25 October 2026 (from data up until 24 October)' --
      exactly the in-repo anchor date, closing the one-day lag of last week -- and no longer
      carries the 'under continuous review and harmonisation' sentence the 2026-10-20 run used
      as a q argument.  That removal is one of the two reasons q_cases rises only modestly.
""" % (EW43_C6 / float(EW42_C6), EW43_D6 / float(EW42_D6), cf43 - cf42, INV43 - INV42,
       v43 - i43c, max(iso43), 100.0 * (m43 / m42 - 1), SWAB_PP, cs43, cs42, CBOUND,
       rev_cases, (ANCHOR_DATE - LAST_HARM).days))

print("  Change versus 2026-10-20:")
for metric in ("cases", "deaths"):
    print("    %-7s u0 %.3f -> %.3f (%+.3f)   s4 %.3f -> %.3f (%+.3f)"
          % (metric, PRIOR[metric]["u0"], SUMM[metric]["u0"],
             SUMM[metric]["u0"] - PRIOR[metric]["u0"],
             PRIOR[metric]["s4"], SUMM[metric]["s"][3],
             SUMM[metric]["s"][3] - PRIOR[metric]["s4"]))


# --------------------------------------------------------------------------------------
# SECTION 10 -- write and validate the CSV
# --------------------------------------------------------------------------------------
rule("SECTION 10  write and validate the CSV")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

lines = [HEADER]
for metric, quantity, horizon, hwe, q in ROWS:
    hz = "0" if horizon == 0 else "+%d" % horizon
    vals = ",".join("%.3f" % max(0.0, min(1.0, v)) for v in q)
    lines.append("%s,%s,%s,%s,%s,%s,%s,%s,%s"
                 % (FORECAST_DATE, ANCHOR_DATE, CURRENT_WEEK_ENDING, COUNTRY,
                    metric, quantity, hz, hwe, vals))

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "wb") as f:
    f.write(("\r\n".join(lines) + "\r\n").encode("ascii"))
print("  written: %s" % OUT_CSV)

# re-read and validate
raw = open(OUT_CSV, "rb").read().decode("ascii")
assert raw.count("\r\n") == 19, raw.count("\r\n")
got = raw.strip().split("\r\n")
assert got[0] == HEADER, "header mismatch"
body = got[1:]
assert len(body) == 18, len(body)

names = [n for n, _ in QLEVELS]
store = {}
for ln in body:
    p = ln.split(",")
    assert p[0] == str(FORECAST_DATE) and p[1] == str(ANCHOR_DATE)
    assert p[2] == str(CURRENT_WEEK_ENDING) and p[3] == COUNTRY
    nums = [float(x) for x in p[8:]]
    assert len(nums) == 19
    for x in nums:
        assert 0.0 <= x <= 1.0, x
    for a, b in zip(nums, nums[1:]):
        assert a <= b + 1e-12, (ln, a, b)
    hz = 0 if p[6] == "0" else int(p[6])
    exp = CURRENT_WEEK_ENDING + dt.timedelta(days=7 * hz)
    assert p[7] == str(exp), (p[7], exp)
    store[(p[4], p[5], hz)] = nums

for metric in ("cases", "deaths"):
    u0 = store[(metric, "unreported_this_week", 0)]
    prev = u0
    for k in range(1, 5):
        s = store[(metric, "still_unreported_fraction", k)]
        for col in range(19):
            assert s[col] <= prev[col] + 1e-12, (metric, k, col)
        prev = s
    med = names.index("median")
    lsum = sum(store[(metric, "late_report_fraction", k)][med] for k in range(1, 5))
    s4 = store[(metric, "still_unreported_fraction", 4)][med]
    assert abs(u0[med] - (lsum + s4)) < 5e-4, (metric, u0[med], lsum + s4)
    for k in range(1, 5):
        partial = sum(store[(metric, "late_report_fraction", j)][med] for j in range(1, k + 1))
        assert abs(store[(metric, "still_unreported_fraction", k)][med]
                   - (u0[med] - partial)) < 5e-4, (metric, k)

print("  OK  18 data rows; header exact; CRLF; all fractions in [0,1];")
print("  OK  lo90 <= ... <= median <= ... <= hi90 on every row;")
print("  OK  still_unreported non-increasing in k and <= unreported_this_week at EVERY quantile;")
print("  OK  identities exact on every sample path and to 3 dp on the published medians.")

rule("RESULTS")
for metric in ("cases", "deaths"):
    s = SUMM[metric]
    print("\n  %s" % metric.upper())
    print("    unreported_this_week      %.3f   (90%% PI %.3f - %.3f)"
          % (s["u0"], s["u0_lo90"], s["u0_hi90"]))
    print("    late_report_fraction      +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f" % tuple(s["l"]))
    print("    still_unreported_fraction +1 %.3f  +2 %.3f  +3 %.3f  +4 %.3f" % tuple(s["s"]))
    print("    still_unreported_+4 90%% PI %.3f - %.3f" % (s["s4_lo90"], s["s4_hi90"]))
    rec1 = s["l"][0] / s["u0"]
    rec4 = sum(s["l"]) / s["u0"]
    print("    backfill speed: %.1f%% of the missing fraction recovered in +1, %.1f%% within +4,"
          % (100 * rec1, 100 * rec4))
    print("                    residual after +4 = %.3f of the cohort" % s["s"][3])
print("\n  done.")
