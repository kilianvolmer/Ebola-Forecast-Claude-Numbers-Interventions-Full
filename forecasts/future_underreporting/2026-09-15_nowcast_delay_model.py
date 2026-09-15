#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-09-15
current_week_ending : 2026-09-13  (ISO/epi week 37, Mon 7 Sep - Sun 13 Sep 2026)
anchor (DRC)        : 2026-09-12  (INSP SitRep N-121 for the reporting day of 12 Sep 2026,
                      published 13 Sep; last row of
                      data/processed/DRC_numerical_data_daily.csv, last report_history
                      entry of data/spread-summaries/spread_summary.json, and the
                      insp_fallback record in DRC_numerical_data_daily_metadata.json
                      (post https://insp.cd/sitrep-n121-mvebdb-12-09-2026/, pdf
                      SitRep_MVEBDB_121_12_09_2026.pdf, cases 7200 / deaths 3475).
                      *** EW37 is 6 of 7 days observed *** - the anchor is Sat 12 Sep, so
                      the Sunday 13 Sep day is completed by the mean observed Sunday share
                      of the week for the implied-count arithmetic ONLY.  The horizon-0
                      reference remains the report covering through Sun 13 Sep, as in every
                      previous run of this series.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 49 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026.  The
                      newest Uganda-specific surveillance source in the repository is now
                      WHO External Situation Report 17, data as of 6 Sep 2026, which lists
                      Uganda's outbreak status as ENDED with no new confirmed case or death
                      in the last seven days.)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW37 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW37 cohort present in EW37's report
  late_report_fraction  +k  = INCREMENTAL share arriving as late reports in week +k
  still_unreported      +k  = CUMULATIVE share still missing at the end of week +k
This is NOT a four-week count forecast and is distinct from the separately estimated
permanent undercount (forecasts/underreporting/); still_unreported at +4 is the only
bridge between the two.

METHOD
------
Occurrence-date nowcasting: rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (Nowcast-It, Tariq/Yan/Bleichrodt/Chowell, Viruses
2025;17(12):1598, doi:10.3390/v17121598; baselinenowcast / chain ladder, epinowcast.org
2025-08-17; Wolffram et al. 2023, PLOS Comput Biol 19:e1011394; van de Kassteele et al.
2019, Epidemiology 30:737; Hoehle & an der Heiden 2014, Biometrics 70:993).
DRC and Uganda publish report-date cumulative counts and no public reporting triangle, so
the delay PMF is specified parametrically from (a) in-repo evidence on this outbreak's
pipeline and its documented retrospective revisions and (b) published EVD / nowcasting
delay benchmarks, then propagated by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW37,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static 49 days)

*** NEW THIS RUN - TWO-COMPONENT DRC DEATH MODEL ***
The 2026-09-08 run flagged an explicit two-component death model as "the single most
valuable model improvement available".  The routine pipeline for DRC DEATHS is therefore
split into the two ascertainment channels INSP itself reports separately every day:

    with prob w_com   -> community death, confirmed by POST-MORTEM SWAB:
                         onset -> death at home -> death alert -> safe-and-dignified-burial
                         team -> swab -> laboratory -> national consolidation.
                         D ~ Lognormal(median m_com, sigma s_com)
    with prob 1-w_com -> death INSIDE a treatment centre in a patient already in the
                         system: onset -> admission -> death -> same-/next-day CTE return.
                         D ~ Lognormal(median m_cte, sigma s_cte), faster and tighter.

w_com is itself drawn, U(0.60, 0.76), around EW37's observed 170/249 = 0.683 (INSP SitReps
N-116 .. N-121 via data/spread-summaries/spread_summary.json).  The component medians are
calibrated so that the MIXTURE MEAN delay stays anchored at ~14.9 days, against the
2026-09-08 run's single-component 15.1 days - i.e. the restructure is a shape change, not a
level shift.

Present in EW37's report iff j + D <= 6 (the report covering through Sun 13 Sep).
Present by the end of horizon week +k iff j + D <= 6 + 7k.

    u0  = 1 - (1-p_perm)*P(j+D <= 6)
    l_k = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
    s_k = u0 - sum_{i<=k} l_i                       (s_4 = residual after +4)

The coherence identities hold exactly within every Monte Carlo draw; the published
still_unreported medians are re-derived from the 3-dp-rounded medians of u0 and l_k so
that they also hold exactly at the published precision.
"""

import csv
import json
import os
import statistics as st

import numpy as np

RNG = np.random.default_rng(20260915)
NDRAW = 200_000

FORECAST_DATE = "2026-09-15"
CURRENT_WEEK_ENDING = "2026-09-13"
HORIZON_WEEK_ENDING = {
    0: "2026-09-13",
    1: "2026-09-20",
    2: "2026-09-27",
    3: "2026-10-04",
    4: "2026-10-11",
}
ANCHOR = {"DRC": "2026-09-12", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# The corrected DRC national daily series (report date -> cumulative confirmed
# cases / confirmed deaths).  Every value traces to an in-repo file; the repairs applied
# to data/processed/DRC_numerical_data_daily.csv are documented in
# reasoning/2026-09-15_future-underreporting-full.md sec. 2.1.
#
# THE SEVEN EW37 ROWS (2026-09-06 .. 2026-09-12) REQUIRED NO REPAIR.  All are in their
# correct columns and monotone, every day's cumulative difference equals the day's
# announced new confirmations / deaths in INSP SitReps N-115 ... N-121 as recorded in
# data/spread-summaries/spread_summary.json, and for 7-10 Sep equals the day's national
# laboratory positive count as recorded in data/npi-summaries/npi_summary.json.
# WHO External Situation Report 17 (data as of 6 Sep 2026) independently records 6 686
# cumulative confirmed cases and 3 226 confirmed deaths, "586 confirmed cases and 276
# confirmed deaths more than in report 16" - matching this series EXACTLY on the matching
# date and on the whole of EW36, so the WHO/MoH-over-aggregator rule needs no application.
#
# Carried over: 2026-08-27 / 2026-08-29 column transpositions (case cumulatives 5 863 and
# 6 041 from INSP N-105 / N-107 via spread_summary.json); 2026-08-30 scraper mis-parse
# (6 100 cases / 2 950 deaths from INSP N-108); 2026-08-25 death value 2 744 (INSP N-103,
# also the insp_parser_preferred_overrides entry in the metadata) rather than the CSV's
# 2 755; 2026-08-12/13/14/18/21 transpositions; 2026-08-16 deaths 2 378 (INSP N-094, WHO
# ESR 14 agreeing); the 05-08 Aug block repairs.
# ----------------------------------------------------------------------------------
SERIES = [
    ("2026-07-19", 2423, 967), ("2026-07-20", 2473, 999), ("2026-07-21", 2536, 1033),
    ("2026-07-22", 2905, 1269), ("2026-07-23", 2973, 1309), ("2026-07-24", 3075, 1354),
    ("2026-07-25", 3200, 1405), ("2026-07-26", 3262, 1437), ("2026-07-27", 3360, 1487),
    ("2026-07-30", 3605, 1587), ("2026-07-31", 3674, 1621), ("2026-08-01", 3748, 1657),
    ("2026-08-02", 3802, 1707), ("2026-08-03", 3874, 1751), ("2026-08-04", 3973, 1801),
    ("2026-08-05", 4053, 1851), ("2026-08-06", 4120, 1887), ("2026-08-07", 4209, 1916),
    ("2026-08-08", 4294, 1960), ("2026-08-09", 4381, 2011), ("2026-08-10", 4449, 2061),
    ("2026-08-11", 4566, 2128), ("2026-08-12", 4665, 2184), ("2026-08-13", 4727, 2214),
    ("2026-08-14", 4843, 2272), ("2026-08-15", 4945, 2325), ("2026-08-16", 5021, 2378),
    ("2026-08-17", 5105, 2420), ("2026-08-18", 5208, 2476), ("2026-08-19", 5290, 2516),
    ("2026-08-20", 5375, 2557), ("2026-08-21", 5458, 2606), ("2026-08-22", 5514, 2642),
    ("2026-08-23", 5584, 2680), ("2026-08-24", 5656, 2715), ("2026-08-25", 5713, 2744),
    ("2026-08-26", 5794, 2786), ("2026-08-27", 5863, 2824), ("2026-08-28", 5945, 2862),
    ("2026-08-29", 6041, 2911), ("2026-08-30", 6100, 2950), ("2026-08-31", 6186, 3007),
    ("2026-09-01", 6250, 3039), ("2026-09-02", 6342, 3072), ("2026-09-03", 6436, 3095),
    ("2026-09-04", 6522, 3134), ("2026-09-05", 6604, 3175), ("2026-09-06", 6686, 3226),
    ("2026-09-07", 6757, 3267), ("2026-09-08", 6843, 3310), ("2026-09-09", 6942, 3349),
    ("2026-09-10", 7022, 3398), ("2026-09-11", 7113, 3437), ("2026-09-12", 7200, 3475),
]

# Documented retrospective (batch / harmonisation) movement inside each epi week, from
# data/context-summaries/context_summary.json and data/spread-summaries/spread_summary.json.
# EW30 is WHO ESR 11's authoritative decomposition (272 cases / 174 deaths of the 839/470).
# EW34 = 19 Aug Tshopo +1 retrospective case AND 22 Aug Haut-Uele +1 case "added following
#        data correction and reconciliation".
# EW35 = NOTHING.  EW36 = NOTHING.
# EW37 = NOTHING.  SitReps N-116 ... N-121 record no retrospective case, no retrospective
#        death, no provincial harmonisation and no reclassification: an EIGHTH consecutive
#        dry week and the THIRD consecutive week literally empty on both metrics.
DOC_BATCH = {  # week label -> (cases, deaths)
    "EW30": (272, 174), "EW31": (5, 31), "EW32": (0, 36), "EW33": (1, 3),
    "EW34": (2, 0), "EW35": (0, 0), "EW36": (0, 0), "EW37": (0, 0),
}

# (label, week-start Sunday anchor, week-end, observed days)
WEEKS = [("EW30", "2026-07-19", "2026-07-26", 7), ("EW31", "2026-07-26", "2026-08-02", 7),
         ("EW32", "2026-08-02", "2026-08-09", 7), ("EW33", "2026-08-09", "2026-08-16", 7),
         ("EW34", "2026-08-16", "2026-08-23", 7), ("EW35", "2026-08-23", "2026-08-30", 7),
         ("EW36", "2026-08-30", "2026-09-06", 7), ("EW37", "2026-09-06", "2026-09-12", 6)]

# EW37 death composition, INSP SitReps N-116 .. N-121 (spread_summary.json):
# community deaths confirmed by post-mortem swab / deaths inside Ebola treatment centres.
DEATH_SPLIT_EW37 = [(31, 10), (19, 24), (29, 10), (31, 18), (32, 7), (28, 10)]
DEATH_SPLIT_EW36 = [(43, 14), (25, 7), (24, 9), (17, 6), (30, 9), (32, 9)]  # Mon-Sat

# EW37 national laboratory throughput, INSP via data/npi-summaries/npi_summary.json
# (samples analysed, positives).  11 and 12 Sep carry no laboratory detail in the repo.
LAB_EW37 = {"2026-09-07": (481, 71), "2026-09-08": (507, 86),
            "2026-09-09": (496, 99), "2026-09-10": (673, 80)}
LAB_EW36 = {"2026-08-31": (506, 86), "2026-09-01": (484, 63 + 1), "2026-09-02": (408, 92),
            "2026-09-03": (514, 94), "2026-09-04": (575, 86), "2026-09-05": (404, 82)}

# EW37 national alert flow, INSP via data/context-summaries/context_summary.json entry 209
# (alerts received, alerts verified), Mon 7 Sep - Sat 12 Sep.  EW36's comparator is WHO's
# own weekly figure for 31 Aug - 6 Sep: 13 730 alerts, 12 268 verified (89.4%).
ALERTS_EW37 = [(1508, 1240), (2140, 1389), (1941, 1666),
               (2254, 1846), (1923, 1658), (1978, 1801)]
ALERTS_EW36_WHO = (13730, 12268)

# Ituri death-alert ascertainment, INSP via data/npi-summaries/npi_summary.json
# (death alerts recorded, bodies swabbed).  This is the front end of the DRC-death
# pipeline: a community death enters the confirmed-death count only via a post-mortem swab.
SWAB_EW37 = [(92, 67), (75, 51), (96, 65), (95, 54), (82, 56), (92, 63)]   # 7-12 Sep
SWAB_EW36 = [(93, 61), (126, 65), (91, 56), (83, 48), (80, 52), (104, 56)]  # 31 Aug-5 Sep


def weekly_table():
    """Report-date weekly increments; EW37 is a 6-of-7-day partial week."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    rows = []
    for lbl, a, b, nd in WEEKS:
        dc, dd = d[b][0] - d[a][0], d[b][1] - d[a][1]
        bc, bd = DOC_BATCH[lbl]
        rows.append((lbl, nd, dc, dd, bc, bd, bc / dc, bd / dd))
    return rows


def sunday_shares():
    """Share of a full week's report-date increment that fell on its Sunday, for the six
    completed post-dump weeks EW31..EW36.  Used ONLY to complete EW37's Sunday 13 Sep for
    the implied-count arithmetic.  Realised errors of the convention on cases over its four
    previous uses: -2.8%, 0.0%, +0.4% and -2.0% (EW36 predicted 574, realised 586)."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    sat = {"2026-08-02": "2026-08-01", "2026-08-09": "2026-08-08",
           "2026-08-16": "2026-08-15", "2026-08-23": "2026-08-22",
           "2026-08-30": "2026-08-29", "2026-09-06": "2026-09-05"}
    out = []
    for lbl, a, b, nd in WEEKS[1:-1]:          # EW31..EW36, all 7-day weeks
        wk_c, wk_d = d[b][0] - d[a][0], d[b][1] - d[a][1]
        su_c, su_d = d[b][0] - d[sat[b]][0], d[b][1] - d[sat[b]][1]
        out.append((lbl, su_c / wk_c, su_d / wk_d))
    return out


def running_median_excess(col, first_day, last_day):
    """Nowcast-It surge rule (Tariq et al., Viruses 2025;17:1598): replace a spike by the
    running median of the previous three data points; the excess is an UPPER BOUND on the
    batch share of the week."""
    daily, prev = [], None
    for dt, c, dd in SERIES:
        if prev is not None:
            daily.append((dt, c - prev[0], dd - prev[1]))
        prev = (c, dd)
    idx = {dt: i for i, (dt, _, _) in enumerate(daily)}
    exc = []
    for i in range(idx[first_day], idx[last_day] + 1):
        window = [daily[i - k][col] for k in (3, 2, 1)]
        exc.append(max(0, daily[i][col] - st.median(window)))
    return exc, sum(exc)


# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-09-15_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC CASES SHORTENED MODESTLY, 4.6-7.9 -> 4.5-7.8 (central 6.25 -> 6.15, -1.6%).
#          BOTH laboratory indicators that forced last run's lengthening have reversed:
#            * national throughput is UP - 481 / 507 / 496 / 673 samples analysed on
#              7-10 Sep (2 157 over four days, ~539/day) against EW36's 2 891 over six days
#              (~482/day), +11.8%;
#            * pooled national positivity is DOWN from 504/2 891 = 17.4% in EW36 to
#              336/2 157 = 15.6% in EW37, i.e. the testing denominator is again growing
#              faster than incidence;
#            * WHO (data of 6 Sep) records the network at 25 ACTIVE LABORATORIES, up from
#              22, with combined capacity above 3 180 samples/day and new capacity at Lita;
#            * point-of-entry reporting completeness recovered to 88.9% (104/117) on 11 Sep
#              and 90.6% (106/117) on 12 Sep, against EW36's 86.3% (3 Sep), 78.9% (4 Sep)
#              and 84.6% (5 Sep) - mean 83.3% over the days INSP published - while the
#              indicator tables carried 100% of strategic points of entry and control as
#              functional on 9-10 Sep against only 31.8% on 5 Sep (9.1% in Ituri);
#            * investigation of validated suspected cases was 100% on all six days for a
#              THIRD consecutive week (329, 408, 386, 429, 372, 445).
#          The move is deliberately small (-0.10 d) because three things pull the other way:
#          alert VERIFICATION deteriorated (9 600 of 11 744 alerts over the six observed
#          days, 81.7%, against WHO's 12 268 of 13 730 = 89.4% for 31 Aug - 6 Sep, with only
#          64.9% verified on 8 Sep); North Kivu - the province now driving the epidemic
#          (+47.4% over the 21 days to 6 Sep, 54.9% of the day's cases on 11 Sep) - shows
#          positivity RISING to 33.1% and 31.6% on 9-10 Sep on flat throughput, notified
#          only 53.5% (11 Sep) then 38.6% (12 Sep) of its expected community alerts and has
#          not paid its CREC actors for more than three months; and a SEVENTH province, Sud
#          Ubangi (first case 10 Sep, Bulu health zone), transmits no alert data at all on
#          11 or 12 Sep.  With the case flow now FLAT (+2.0% Mon-to-Sat) the dynamical bias
#          of Charniga et al. 2024 is close to neutral, so it no longer argues either way.
#          The level itself stays anchored on the EVD benchmark of Chowell et al., Epidemics
#          27:123-131 (North Kivu 2018-19): MEAN onset-to-report delay 11.6 d (95% CI
#          11.3-11.9), SD falling 8.5 -> 6.0 d.  This run's DRC-case mixture mean is
#          6.15*exp(0.90^2/2)*(1-q) + q*26 = 9.21*0.905 + 0.095*26 = 10.81 d, inside it.
#          DRC DEATHS: see the two-component block below; the mixture is ~1.7% FASTER.
# s      : lognormal sigma.  DRC CASES WIDENED, 0.68-1.05 -> 0.70-1.10, because the
#          between-province divergence widened rather than narrowed: Ituri's pooled
#          positivity fell to 173/1 223 = 14.1% while North Kivu's rose to 33.1%/31.6%;
#          Sud Ubangi carries "not available" on EVERY alert indicator and appears in none
#          of the point-of-entry, IPC, case-management, RCCE or logistics sections;
#          Bas-Uele transmitted no logistics data at all on 11 or 12 Sep, its
#          case-management data were 38% complete (5/13) on 12 Sep, its roads are
#          impassable and its Rubi Lisanga reference health centre has been closed 23 days;
#          Haut-Uele's point-of-entry completeness was 54.5% (6/11) on both days with five
#          crossings offline for want of network, and its contact follow-up collapsed to
#          70.7% on 12 Sep, which INSP attributes explicitly to LOW COMPLETENESS; and
#          Haut-Uele analysed 236 samples on 10 Sep for 2.5% positivity against 3-21
#          samples on the other days of the week.
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  DRC cases CUT, 0.04-0.17 -> 0.035-0.155; DRC deaths CUT
#          HARDER, 0.09-0.25 -> 0.07-0.21.
#          Cases: an eighth consecutive dry week and a third literally empty one; the
#          Nowcast-It running-median upper bound fell from 40/586 = 0.068 (EW36, full week,
#          excesses 4, 0, 28, 8, 0, 0, 0) to 26/514 = 0.051 (EW37, six observed days,
#          excesses 0, 4, 17, 0, 5, 0).
#          Deaths: the bound COLLAPSED from 45/276 = 0.163 (EW36, full week, excesses
#          18, 0, 0, 0, 7, 8, 12) to 10/249 = 0.040 (EW37, six observed days, excesses
#          0, 2, 0, 8, 0, 0).  Last run's raise rested on the 31 Aug
#          alert surge that INSP itself said required "a verification of the completeness
#          and of the TEMPORAL SCOPE of the reporting"; no comparable flag appears anywhere
#          in EW37.  q_deaths stays above q_cases because the Ituri unallocated-death block
#          keeps growing (366 on 5 Sep -> 387 on 7 Sep -> 408 on 8 Sep) and because the one
#          observed full harmonisation (22 Jul) moved deaths proportionally far more than
#          cases (+236 deaths on 1 033, +369 cases on 2 536).
# a_h,b_h: support of the harmonisation-channel delay, days.  WIDENED at the top again,
#          U(6, 42) -> U(6, 46).  FIFTY-TWO days have now elapsed since the last full
#          provincial harmonisation (22 Jul) against an observed cadence of 17-19 days, so
#          van de Kassteele et al. 2019's D = 42 (99% of cases reported within six weeks in
#          a strong European system) can no longer be defended as a hard cap here; 46 keeps
#          the estimate anchored close to that benchmark while acknowledging the overdue
#          cadence.  (Ituri's "to be allocated" treatment-centre deaths are INSIDE the
#          national totals - a geographic-attribution backlog, not a count backlog - and are
#          deliberately excluded from q.)
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/, which is an OUTBREAK-CUMULATIVE quantity and must not
#          be differenced against s4).  DRC cases 0.14-0.38 -> 0.13-0.36 on falling
#          positivity at rising throughput, 25 laboratories, point-of-entry completeness
#          near 90% and the strategic points carried as functional; offset by Sud Ubangi's
#          silence, North Kivu's community-alert notification falling to 53.5% then 38.6%,
#          the weak DHIS2-Tracker encoding of alerts listed for Ituri on both 11 and 12 Sep,
#          and the fact that only 1 181 of 2 369 investigated suspected cases (49.9%) were
#          transferred to a treatment or transit centre - half the validated suspects were
#          left in the community, where a subsequent death is ascertained only by swab.  DRC deaths 0.11-0.32 -> 0.10-0.30 on Ituri's swab coverage of
#          death alerts recovering from 338/577 = 58.6% to 356/532 = 66.9% and North Kivu
#          swabbing 59 of 61 bodies on 12 Sep; offset by the 14 bodies left unswabbed at
#          Fataki and Mandima on 10 Sep for want of teams and inputs, nine failed swabs on
#          12 Sep, only two of five bodies intercepted at Ituri crossings swabbed on 12 Sep
#          (three of six, 50%, nationally), and North Kivu's treatment centres at 139-150%
#          occupancy with 49% of patients cared for OUTSIDE Ebola treatment centres.
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-24 -> 0-27 because
#          the dashboard's as-of date is still 2026-07-28, "Updated 49 days ago", and the
#          anchor is now 47 days older than the week-ending).  Uganda's m is HELD: the
#          newest Uganda-specific source in the repository, WHO External Situation Report
#          17 (data of 6 Sep 2026), is only seven days older than the current week-ending
#          and lists Uganda's status as ENDED with no new confirmed case or death in the
#          last seven days - the freshest maintained-status evidence of the series.
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.5, 7.8), s=(0.70, 1.10), q=(0.035, 0.155), a_h=6, b_h=46,
        p_perm=(0.13, 0.36)
    ),
    # Two-component routine pipeline; see the module docstring.
    #   community deaths (post-mortem swab)  : m_com U(7.8, 12.2), s_com U(0.88, 1.22)
    #   intra-treatment-centre deaths        : m_cte U(6.2,  8.8), s_cte U(0.55, 0.85)
    #   w_com U(0.60, 0.76), around EW37's observed 170/249 = 0.683
    # Implied mixture mean delay 0.68*10.0*exp(1.05^2/2) + 0.32*7.5*exp(0.70^2/2)
    #   = 0.68*17.33 + 0.32*9.59 = 14.85 days, against the 2026-09-08 run's
    #   single-component 9.25*exp(0.99^2/2) = 15.1 days: a 1.7% speed-up, consistent with
    #   the community share falling 76.0% -> 68.3% (intra-CTE deaths 54 -> 79, +46.3%) and
    #   Ituri's swab coverage of death alerts rising 58.6% -> 66.9%.
    ("DRC", "deaths"): dict(
        mix=(("m_com", "s_com"), ("m_cte", "s_cte")),
        w_com=(0.60, 0.76),
        m_com=(7.8, 12.2), s_com=(0.88, 1.22),
        m_cte=(6.2, 8.8), s_cte=(0.55, 0.85),
        q=(0.07, 0.21), a_h=6, b_h=46, p_perm=(0.10, 0.30)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 17.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 27.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 19.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 27.0)
    ),
}


def draw_delays(cfg, n):
    """Draw n occurrence-to-national-report delays (days) plus the p_perm of the draw."""
    q = RNG.uniform(*cfg["q"], size=n)
    p_perm = RNG.uniform(*cfg["p_perm"], size=n)

    if "mix" in cfg:
        # two-component routine pipeline (DRC deaths)
        (mk1, sk1), (mk2, sk2) = cfg["mix"]
        w = RNG.uniform(*cfg["w_com"], size=n)
        pick1 = RNG.random(n) < w
        m = np.where(pick1, RNG.uniform(*cfg[mk1], size=n), RNG.uniform(*cfg[mk2], size=n))
        s = np.where(pick1, RNG.uniform(*cfg[sk1], size=n), RNG.uniform(*cfg[sk2], size=n))
    else:
        m = RNG.uniform(*cfg["m"], size=n)
        s = RNG.uniform(*cfg["s"], size=n)

    is_harm = RNG.random(n) < q
    routine = np.exp(np.log(m) + s * RNG.standard_normal(n))
    harm = RNG.uniform(cfg["a_h"], cfg["b_h"], size=n)
    d = np.where(is_harm, harm, routine)
    if "pub" in cfg:  # publication-cadence lag on top of the epidemiological delay
        d = d + RNG.uniform(*cfg["pub"], size=n)
    j = RNG.integers(0, 7, size=n)  # occurrence day within the week, uniform Mon..Sun
    return j + d, p_perm


# Parameters collapsed to a point inside each replicate (parameter uncertainty -> intervals).
# "pub" is genuine within-replicate day-to-day publication timing and is NOT collapsed;
# neither is the component indicator of the two-component death model, whose MIXTURE
# WEIGHT w_com is collapsed but whose per-event channel assignment is not.
_NOT_COLLAPSED = {"pub", "mix"}


def quantities(cfg, n=NDRAW, nrep=400):
    """Monte Carlo over parameter uncertainty; each replicate = one parameter set."""
    out = {k: [] for k in ["u0", "l1", "l2", "l3", "l4", "s1", "s2", "s3", "s4"]}
    per = n // nrep
    for _ in range(nrep):
        sub = {}
        for k, v in cfg.items():
            if k in _NOT_COLLAPSED or not isinstance(v, tuple):
                sub[k] = v
            else:
                u = RNG.uniform(*v)
                sub[k] = (u, u)
        t, p_perm_v = draw_delays(sub, per)
        p_perm = p_perm_v[0]
        cum = [(t <= 6 + 7 * k).mean() for k in range(5)]
        u0 = 1.0 - (1.0 - p_perm) * cum[0]
        lk = [(1.0 - p_perm) * (cum[k] - cum[k - 1]) for k in range(1, 5)]
        sk, run = [], u0
        for k in range(4):
            run -= lk[k]
            sk.append(run)
        out["u0"].append(u0)
        for i in range(4):
            out[f"l{i+1}"].append(lk[i])
            out[f"s{i+1}"].append(sk[i])
    return {k: np.array(v) for k, v in out.items()}


def qs(a):
    return dict(zip(("lo90", "lo50", "median", "hi50", "hi90"),
                    np.quantile(a, [0.05, 0.25, 0.50, 0.75, 0.95])))


def build(params):
    """Return {country|metric: {quantity: quantiles}} with median coherence enforced."""
    summary = {}
    for (country, metric), cfg in params.items():
        res = quantities(cfg)
        blk = {k: qs(v) for k, v in res.items()}

        # --- exact median coherence AT THE PUBLISHED PRECISION -------------------
        blk["u0"]["median"] = u0m = round(blk["u0"]["median"], 3)
        lm = []
        for k in range(1, 5):
            blk[f"l{k}"]["median"] = round(blk[f"l{k}"]["median"], 3)
            lm.append(blk[f"l{k}"]["median"])
        run = u0m
        for k in range(4):
            run = round(run - lm[k], 3)
            blk[f"s{k+1}"]["median"] = run
            b = blk[f"s{k+1}"]
            b["lo50"] = min(b["lo50"], b["median"]); b["lo90"] = min(b["lo90"], b["lo50"])
            b["hi50"] = max(b["hi50"], b["median"]); b["hi90"] = max(b["hi90"], b["hi50"])

        # keep every published quantile strictly inside (0,1)
        for _key, b in blk.items():
            for kk in ("median", "lo50", "hi50", "lo90", "hi90"):
                b[kk] = min(max(b[kk], 0.002), 0.998)
        summary[f"{country}|{metric}"] = blk
    return summary


def selfcheck(rows):
    """Every constraint from the task specification, checked programmatically."""
    problems = []
    by = {}
    for r in rows:
        for k in ("median", "lo50", "hi50", "lo90", "hi90"):
            v = float(r[k])
            if not 0.0 <= v <= 1.0:
                problems.append(f"out of [0,1]: {r}")
        if not (float(r["lo90"]) <= float(r["lo50"]) <= float(r["median"])
                <= float(r["hi50"]) <= float(r["hi90"])):
            problems.append(f"quantile order: {r}")
        if (r["quantity"] == "unreported_this_week") != (r["horizon"] == "0"):
            problems.append(f"horizon/quantity mismatch: {r}")
        if r["horizon_week_ending"] != HORIZON_WEEK_ENDING[abs(int(r["horizon"]))]:
            problems.append(f"horizon week ending: {r}")
        if r["forecast_date"] != FORECAST_DATE or r["current_week_ending"] != CURRENT_WEEK_ENDING:
            problems.append(f"date columns: {r}")
        by.setdefault((r["country"], r["metric"]), {})[(r["quantity"], r["horizon"])] = r

    for key, blk in by.items():
        if len(blk) != 9:
            problems.append(f"{key}: {len(blk)} rows, expected 9")
        u0 = float(blk[("unreported_this_week", "0")]["median"])
        lk = [float(blk[("late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
        sk = [float(blk[("still_unreported_fraction", f"+{k}")]["median"]) for k in range(1, 5)]
        if abs(u0 - (sum(lk) + sk[3])) > 1e-9:
            problems.append(f"{key}: u0 != sum(l)+s4  ({u0} vs {sum(lk)+sk[3]})")
        for k in range(4):
            want = round(u0 - sum(lk[:k + 1]), 3)
            if abs(sk[k] - want) > 1e-9:
                problems.append(f"{key}: s{k+1} incoherent ({sk[k]} vs {want})")
        if any(sk[i] < sk[i + 1] - 1e-12 for i in range(3)):
            problems.append(f"{key}: still_unreported not non-increasing {sk}")
    return problems


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    d = {k: (c, dd) for k, c, dd in SERIES}

    # ---- evidence recomputed from the corrected series --------------------------
    print("--- report-date weekly increments (corrected series, Sunday to Sunday) ---")
    print(f"{'week':6s} {'days':>4s} {'dcases':>7s} {'ddeaths':>8s} "
          f"{'batch_c':>8s} {'batch_d':>8s} {'share_c':>8s} {'share_d':>8s}")
    for lbl, nd, dc, dd, bc, bd, sc, sd in weekly_table():
        print(f"{lbl:6s} {nd:4d} {dc:7d} {dd:8d} {bc:8d} {bd:8d} {sc:8.3f} {sd:8.3f}")

    print("\n--- Mon-Sat (6-day) like-for-like comparison, EW36 vs EW37 ---")
    c36_6 = d["2026-09-05"][0] - d["2026-08-30"][0]
    d36_6 = d["2026-09-05"][1] - d["2026-08-30"][1]
    c37_6 = d["2026-09-12"][0] - d["2026-09-06"][0]
    d37_6 = d["2026-09-12"][1] - d["2026-09-06"][1]
    print(f"cases  {c36_6} -> {c37_6} ({c37_6/c36_6-1:+.1%})   "
          f"deaths {d36_6} -> {d37_6} ({d37_6/d36_6-1:+.1%})")

    print("\n--- Sunday share of the week (EW31..EW36, completed weeks) ---")
    sh = sunday_shares()
    for lbl, sc, sd in sh:
        print(f"  {lbl}: cases {sc:.3f}  deaths {sd:.3f}")
    mc = st.mean(x for _, x, _ in sh)
    md = st.mean(x for _, _, x in sh)
    print(f"  mean: cases {mc:.4f}  deaths {md:.4f}")
    RW_C = c37_6 / (1.0 - mc)
    RW_D = d37_6 / (1.0 - md)
    print(f"  EW37 completed full-week report-date total: cases {RW_C:.1f}  deaths {RW_D:.1f}")
    print("  (retrospective: the same convention predicted 574 cases / 266 deaths for "
          "EW36; realised 586 / 276, errors -2.0% and -3.6%)")

    for lbl, a, b, tot_c, tot_d in (("EW36", "2026-08-31", "2026-09-06", 586, 276),
                                    ("EW37", "2026-09-07", "2026-09-12", c37_6, d37_6)):
        ec, sc = running_median_excess(1, a, b)
        ed, sd = running_median_excess(2, a, b)
        print(f"\nNowcast-It running-median upper bound on {lbl}'s batch share "
              f"({'7 days' if lbl == 'EW36' else '6 observed days'}):")
        print(f"  cases  excesses {ec} sum {sc} of {tot_c} -> share {sc/tot_c:.3f}")
        print(f"  deaths excesses {ed} sum {sd} of {tot_d} -> share {sd/tot_d:.3f}")

    c36 = d["2026-09-06"][0] - d["2026-08-30"][0]
    dd36 = d["2026-09-06"][1] - d["2026-08-30"][1]
    print(f"\nEW36 -> EW37 report-date flow (EW37 completed): cases {c36} -> {RW_C:.0f} "
          f"({RW_C/c36-1:+.1%}), deaths {dd36} -> {RW_D:.0f} ({RW_D/dd36-1:+.1%})")
    c35 = d["2026-08-30"][0] - d["2026-08-23"][0]
    dd35 = d["2026-08-30"][1] - d["2026-08-23"][1]
    print("Retrospective check of the 2026-09-08 run: it set G in [0.88, 1.12] central "
          f"1.00; realised de-batched EW35->EW36 ratios {c36/c35:.3f} (cases, ABOVE the "
          f"interval for the 5th time in 6) and {dd36/dd35:.3f} (deaths, inside).")

    # death composition and laboratory throughput (the two new shape inputs)
    com37 = sum(a for a, _ in DEATH_SPLIT_EW37); cte37 = sum(b for _, b in DEATH_SPLIT_EW37)
    com36 = sum(a for a, _ in DEATH_SPLIT_EW36); cte36 = sum(b for _, b in DEATH_SPLIT_EW36)
    print(f"\nDeath ascertainment channel, Mon-Sat: EW36 community {com36}/{com36+cte36} = "
          f"{com36/(com36+cte36):.3f}, intra-CTE {cte36};  EW37 community "
          f"{com37}/{com37+cte37} = {com37/(com37+cte37):.3f}, intra-CTE {cte37} "
          f"({cte37/cte36-1:+.1%})")
    s37 = sum(v[0] for v in LAB_EW37.values()); p37 = sum(v[1] for v in LAB_EW37.values())
    s36 = sum(v[0] for v in LAB_EW36.values()); p36 = sum(v[1] for v in LAB_EW36.values())
    print(f"Laboratory: EW36 {s36} samples / {len(LAB_EW36)} d = {s36/len(LAB_EW36):.0f}/d, "
          f"positivity {p36/s36:.3f};  EW37 {s37} / {len(LAB_EW37)} d = "
          f"{s37/len(LAB_EW37):.0f}/d, positivity {p37/s37:.3f}")

    a37 = sum(a for a, _ in ALERTS_EW37); v37 = sum(v for _, v in ALERTS_EW37)
    a36, v36 = ALERTS_EW36_WHO
    print(f"Alert verification: EW36 (WHO, full week) {v36}/{a36} = {v36/a36:.3f};  "
          f"EW37 (6 observed days) {v37}/{a37} = {v37/a37:.3f}")

    sa37 = sum(a for a, _ in SWAB_EW37); sw37 = sum(s for _, s in SWAB_EW37)
    sa36 = sum(a for a, _ in SWAB_EW36); sw36 = sum(s for _, s in SWAB_EW36)
    print(f"Ituri swab coverage of death alerts: EW36 {sw36}/{sa36} = {sw36/sa36:.3f};  "
          f"EW37 {sw37}/{sa37} = {sw37/sa37:.3f}  "
          f"(the front end of the DRC-death pipeline)\n")

    summary = build(PARAMS)

    rows = []
    for (country, metric) in PARAMS:
        blk = summary[f"{country}|{metric}"]

        def emit(quantity, horizon, b):
            rows.append(dict(
                forecast_date=FORECAST_DATE, anchor_date=ANCHOR[country],
                current_week_ending=CURRENT_WEEK_ENDING, country=country, metric=metric,
                quantity=quantity, horizon=horizon,
                horizon_week_ending=HORIZON_WEEK_ENDING[abs(int(horizon))],
                **{k: f"{b[k]:.3f}" for k in
                   ("median", "lo50", "hi50", "lo90", "hi90")}))

        emit("unreported_this_week", "0", blk["u0"])
        for k in range(1, 5):
            emit("late_report_fraction", f"+{k}", blk[f"l{k}"])
        for k in range(1, 5):
            emit("still_unreported_fraction", f"+{k}", blk[f"s{k}"])

    hdr = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
           "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
           "lo90", "hi90"]
    order = {"DRC": 0, "Uganda": 1}
    rows.sort(key=lambda r: (order[r["country"]], 0 if r["metric"] == "cases" else 1))
    out_csv = os.path.join(here, f"{FORECAST_DATE}_full.csv")
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=hdr)
        w.writeheader()
        w.writerows(rows)
    print("wrote", out_csv, len(rows), "rows")
    print(json.dumps({k: {q: {kk: round(vv, 4) for kk, vv in v.items()}
                          for q, v in blk.items()} for k, blk in summary.items()},
                     indent=1))

    problems = selfcheck(rows)
    print("problems:", len(problems))
    for p in problems:
        print("  !", p)

    # ---- backfill speed ---------------------------------------------------------
    print("\n--- backfill speed (share OF THE MISSING FRACTION recovered) ---")
    for key, blk in summary.items():
        u0 = blk["u0"]["median"]
        l = [blk[f"l{k}"]["median"] for k in range(1, 5)]
        print(f"  {key:16s} u0={u0:.3f}  in+1 {l[0]/u0:6.1%}  within+2 "
              f"{sum(l[:2])/u0:6.1%}  within+4 {sum(l)/u0:6.1%}  residual@+4 "
              f"{blk['s4']['median']:.3f}")

    # ---- context: implied late counts -------------------------------------------
    # The published series is by REPORT date, so a week's reported total mixes onset
    # weeks.  Under exponential growth G of the true occurrence cohort,
    #   R_W = I_W * sum_k w_k / G^k ,  w_0 = 1-u0, w_k = l_k, plus a >+4wk tail.
    # R_W is EW37's report-date total, six days OBSERVED (514 cases / 249 deaths) and the
    # Sunday completed by the mean EW31-36 Sunday share.
    # G is the week-on-week growth of the TRUE occurrence cohort.  Last run set G in
    # [0.88, 1.12] central 1.00; the realised de-batched EW35->EW36 case ratio is 1.136,
    # ABOVE the interval for the fifth time in six, while deaths came in at 1.022, inside.
    # G is therefore re-centred slightly above one, [0.90, 1.16] central 1.02: North Kivu
    # is in a +47.4% resurgence, the national report-date flow has now risen two weeks
    # running, and WHO's own 21-day comparison (-5.3% cases, -9.9% deaths to 6 Sep) is
    # explicitly qualified by "reporting delays and retrospective data reconciliation".
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", RW_C, 0.245),
        ("DRC", "deaths", RW_D, 0.200),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.90, 1.02, 1.16):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"true={I_W:.0f}, in-week={I_W*w[0]:.0f}, "
                  f"late+1..+4={I_W*sum(w[1:]):.0f}, residual@+4={I_W*b['s4']['median']:.0f}")


if __name__ == "__main__":
    main()
