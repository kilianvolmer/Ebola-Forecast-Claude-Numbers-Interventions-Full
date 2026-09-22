#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-09-22
current_week_ending : 2026-09-20  (ISO/epi week 38, Mon 14 Sep - Sun 20 Sep 2026)
anchor (DRC)        : 2026-09-19  (INSP SitRep N-128 for the reporting day of 19 Sep 2026.
                      data/processed/DRC_numerical_data_daily.csv ends one day earlier, at
                      2026-09-18 (SitRep N-127; the insp_fallback record of
                      DRC_numerical_data_daily_metadata.json, post
                      https://insp.cd/sitrep-n127-mvebdb-18-09-2026/, pdf
                      SitRep_MVEBDB_127_18_09_2026.pdf, cases 7614 / deaths 3676).  The
                      19 Sep point (7 672 cases / 3 699 deaths) comes from INSP N-128 as
                      recorded in data/spread-summaries/spread_summary.json (report_history
                      entry date_report 2026-09-20, file 2026-09-19_INSP_report.pdf) and
                      reconciles exactly with the CSV: 7 614 + 58 = 7 672 and
                      3 676 + (13 community + 10 intra-CTE) = 3 699.
                      *** EW38 is 6 of 7 days observed *** - the anchor is Sat 19 Sep, so
                      Sunday 20 Sep is completed by the mean observed Sunday share of the
                      week, FOR THE IMPLIED-COUNT ARITHMETIC ONLY.  The horizon-0 reference
                      remains the report covering through Sun 20 Sep, as in every previous
                      run of this series.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 56 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026.  The
                      newest Uganda-specific evidence in the repository is WHO External
                      Situation Report 18, data as of 13 Sep 2026, which recategorises
                      Uganda as a Priority 1B country and records that screening and public
                      health measures remain reinforced at its airports, high-risk border
                      crossings, major ports and internal transit routes, and that a
                      Ugandan mobile laboratory was activated in Butembo (DRC); ESR 17
                      (data of 6 Sep) lists Uganda's outbreak status as ENDED with totals
                      unchanged at 20 confirmed cases / 2 confirmed deaths.)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW38 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW38 cohort present in EW38's report
  late_report_fraction  +k  = INCREMENTAL share arriving as late reports in week +k
  still_unreported      +k  = CUMULATIVE share still missing at the end of week +k
This is NOT a four-week count forecast and is distinct from the separately estimated
permanent undercount (forecasts/underreporting/); still_unreported at +4 is the only
bridge between the two.

METHOD
------
Occurrence-date nowcasting: rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row.  References (all re-verified 2026-09-22 unless noted):
  * Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It", Viruses 2025;17(12):1598,
    doi:10.3390/v17121598 - reverse-time hazard, conditional delay probability, and the
    surge rule "replacing the last data point ... as the running median of the previous
    three data points" applied in running_median_excess() below.
  * Johnson K.E., Tang M.L., Tyszka E., Jones L., Nemcova B., Wolffram D., Ergas R.,
    Reich N.G., Funk S., Mellor J., Bracher J., Abbott S., "Baseline nowcasting methods for
    handling delays in epidemiological data", Wellcome Open Research 2026;10:614,
    doi:10.12688/wellcomeopenres.25027.2, PMID 41868477 (v2, 14 Feb 2026) - THE PREPRINT
    CITED BY PREVIOUS RUNS OF THIS SERIES IS NOW A PEER-REVIEWED ARTICLE; reporting
    triangle ("rows are reference times ... columns are reporting delays"), right
    truncation ("recent events are systematically under-represented").
  * Charniga K. et al., PLoS Comput Biol 2024;20(10):e1012520 - right truncation and
    DYNAMICAL BIAS.  Directly load-bearing this week: "When the epidemic is decreasing,
    patients with long delays are overrepresented in the recent data, leading to the
    overestimation of delay intervals."  EW38's report-date flow FELL, so part of the
    apparent pipeline slowdown is an artefact of the decline itself - the reason m is
    lengthened only moderately below.
  * Wolffram D. et al., PLOS Comput Biol 2023;19(8):e1011394 - "the remaining uncertainty
    was generally underestimated"; same-day values covered 50-60% of ultimately reported
    hospitalizations, ~85% after 14 days, >3% upward corrections even after 70 days.
  * Chowell G. et al., Epidemics 27:123-131 - North Kivu 2018-19 MEAN reporting delay
    11.6 days (95% CI 11.3-11.9), SD 8.5 -> 6.0 days.  The sole external anchor for m.
  * van de Kassteele J. et al., Epidemiology 2019;30:737-745 (b_h reference point);
    Hoehle M. & an der Heiden M., Biometrics 2014;70:993 (framework).

DRC and Uganda publish report-date cumulative counts and no public reporting triangle, so
the delay PMF is SPECIFIED parametrically from (a) in-repo evidence on this outbreak's
pipeline and its documented retrospective revisions and (b) the published benchmarks above,
then propagated by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW38,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
                                   [DRC deaths: two-component mixture, see below]
    with prob (1-p_perm)*q      -> database-harmonisation / batch channel,
                                   D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static 56 days)

DRC DEATHS keep the two-component routine pipeline introduced on 2026-09-15, because the
ascertainment mix moved again (community share 0.760 -> 0.683 -> 0.603):
    with prob w_com   -> community death confirmed by POST-MORTEM SWAB:
                         onset -> death at home -> death alert -> safe-and-dignified-burial
                         team -> swab -> laboratory -> national consolidation.
    with prob 1-w_com -> death INSIDE a treatment centre in a patient already in the
                         system: onset -> admission -> death -> same-/next-day CTE return.

Present in EW38's report iff j + D <= 6 (the report covering through Sun 20 Sep).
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

RNG = np.random.default_rng(20260922)
NDRAW = 200_000

FORECAST_DATE = "2026-09-22"
CURRENT_WEEK_ENDING = "2026-09-20"
HORIZON_WEEK_ENDING = {
    0: "2026-09-20",
    1: "2026-09-27",
    2: "2026-10-04",
    3: "2026-10-11",
    4: "2026-10-18",
}
ANCHOR = {"DRC": "2026-09-19", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# DRC national daily series (report date -> cumulative confirmed cases / confirmed deaths).
# Rows to 2026-09-18 are data/processed/DRC_numerical_data_daily.csv; the 2026-09-19 row is
# INSP SitRep N-128 via data/spread-summaries/spread_summary.json.
#
# THE SEVEN EW38 ROWS (2026-09-13 .. 2026-09-19) REQUIRED NO REPAIR.  Each day's cumulative
# difference equals (i) the day's announced new confirmations and the day's announced
# community + intra-CTE deaths in INSP SitReps N-122 ... N-128 (spread_summary.json) AND
# (ii) the day's national laboratory positive count summed over provinces
# (npi_summary.json entry 5) - on ALL SIX observed days, the tightest such agreement of the
# series so far (EW37 matched on only four of six).  WHO External Situation Report 18
# (data as of 13 Sep 2026) independently records 7 258 cumulative confirmed cases and
# 3 510 confirmed deaths, matching this series EXACTLY on the matching date, so the
# WHO/MoH-over-aggregator reconciliation rule needs no application this run either.
#
# Carried over from earlier runs and outside the EW38 cohort: 2026-08-27/29 column
# transpositions; 2026-08-30 scraper mis-parse; 2026-08-25 death value 2 744 (INSP N-103);
# 2026-08-12/13/14/18/21 transpositions; 2026-08-16 deaths 2 378; the 05-08 Aug block.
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
    ("2026-09-13", 7258, 3510), ("2026-09-14", 7345, 3545), ("2026-09-15", 7404, 3577),
    ("2026-09-16", 7475, 3605), ("2026-09-17", 7541, 3639), ("2026-09-18", 7614, 3676),
    ("2026-09-19", 7672, 3699),
]

# Documented retrospective (batch / harmonisation) movement inside each epi week, from
# data/context-summaries/context_summary.json and data/spread-summaries/spread_summary.json.
# EW30 is WHO ESR 11's authoritative decomposition (272 cases / 174 deaths of 839 / 470).
# EW34 = 19 Aug Tshopo +1 retrospective case AND 22 Aug Haut-Uele +1 after data correction.
# EW35 = EW36 = EW37 = EW38 = NOTHING.  A programmatic search of all four summary files for
# "retrospectiv|harmonis|reclassif|backlog" co-occurring with a 13-19 September 2026 date
# returns ZERO hits: a NINTH consecutive dry week and a FOURTH consecutive week literally
# empty on both metrics.  The last documented batch events anywhere are 19 Aug (Tshopo +1
# retrospective case) and 22 Aug (Haut-Uele +1).
DOC_BATCH = {  # week label -> (cases, deaths)
    "EW30": (272, 174), "EW31": (5, 31), "EW32": (0, 36), "EW33": (1, 3),
    "EW34": (2, 0), "EW35": (0, 0), "EW36": (0, 0), "EW37": (0, 0), "EW38": (0, 0),
}

# (label, week-start Sunday anchor, week-end, observed days)
WEEKS = [("EW30", "2026-07-19", "2026-07-26", 7), ("EW31", "2026-07-26", "2026-08-02", 7),
         ("EW32", "2026-08-02", "2026-08-09", 7), ("EW33", "2026-08-09", "2026-08-16", 7),
         ("EW34", "2026-08-16", "2026-08-23", 7), ("EW35", "2026-08-23", "2026-08-30", 7),
         ("EW36", "2026-08-30", "2026-09-06", 7), ("EW37", "2026-09-06", "2026-09-13", 7),
         ("EW38", "2026-09-13", "2026-09-19", 6)]

# Death composition, Mon-Sat, INSP SitReps via spread_summary.json:
# (community deaths confirmed by post-mortem swab, deaths inside Ebola treatment centres).
DEATH_SPLIT_EW38 = [(26, 9), (16, 16), (18, 10), (16, 18), (25, 12), (13, 10)]  # N-123..128
DEATH_SPLIT_EW37 = [(31, 10), (19, 24), (29, 10), (31, 18), (32, 7), (28, 10)]  # N-116..121

# National laboratory throughput, INSP per-province figures summed, from
# data/npi-summaries/npi_summary.json entry 5: {date: (samples analysed, positives)}.
# 11 and 12 Sep carry no per-province laboratory detail in the repository.
# NOTE: in EW38 the daily positive count equals the day's new confirmed cases on ALL SIX
# observed days (87, 59, 71, 66, 73, 58) - see selfcheck_lab() below.
LAB_EW38 = {"2026-09-14": (409, 87), "2026-09-15": (362, 59), "2026-09-16": (447, 71),
            "2026-09-17": (377, 66), "2026-09-18": (360, 73), "2026-09-19": (292, 58)}
LAB_EW37 = {"2026-09-07": (481, 71), "2026-09-08": (507, 86), "2026-09-09": (496, 99),
            "2026-09-10": (673, 80), "2026-09-13": (387, 58)}
# Same source, the two provinces that now define the divergence: (samples, positives).
LAB_ITURI_EW38 = [(203, 57), (177, 35), (204, 41), (165, 37), (200, 46), (151, 38)]
LAB_ITURI_EW37 = [(279, 41), (338, 55), (312, 47), (294, 30), (211, 44)]
LAB_NK_EW38 = [(151, 21), (160, 21), (217, 27), (171, 20), (116, 18), (116, 14)]
LAB_NK_EW37 = [(174, 27), (137, 27), (139, 46), (136, 43), (164, 12)]

# National alert flow, INSP via context_summary.json entry 209 (alerts, alerts verified),
# Mon 14 Sep - Sat 19 Sep.  EW37's comparator is WHO's own weekly figure for 7-13 Sep
# (13 709 alerts, 11 366 verified = 82.9%); EW36's was 13 730 / 12 268 = 89.4%.
ALERTS_EW38 = [(2022, 1568), (2590, 1963), (2222, 1922),
               (2819, 2507), (1852, 1447), (2399, 2132)]
ALERTS_EW37_WHO = (13709, 11366)
ALERTS_EW36_WHO = (13730, 12268)

# Validated suspected cases and the number referred to a transit/treatment centre, INSP via
# context_summary.json entries 209 and 215.  The 17 Sep value (1 329 validated, Ituri 1 058,
# falling to 232 the next day) is a ONE-DAY SUSPECT SURGE that produced NO case spike
# (66 confirmations that day) - i.e. a QUEUE, not a dump.  A de-spiked variant is reported.
VALID_EW38 = [(413, 207), (423, 185), (417, 202), (1329, 201), (360, 183), (427, 179)]
VALID_EW37 = [(329, 154), (408, 229), (386, 205), (429, 192), (372, 204), (445, 197)]

# Ituri death-alert ascertainment, INSP via npi_summary.json / context_summary.json
# (death alerts recorded, bodies swabbed).  The front end of the DRC-death pipeline: a
# community death enters the confirmed-death count only through a post-mortem swab.
# EW38 has published alert+swab pairs on four of six days (16 and 17 Sep carry only
# risk-communication support figures for Ituri).
SWAB_ITURI_EW38 = [(79, 54), (83, 61), (104, 69), (99, 67)]        # 14, 15, 18, 19 Sep
SWAB_ITURI_EW37 = [(92, 67), (75, 51), (96, 65), (95, 54), (82, 56), (92, 63)]  # 7-12 Sep

# National point-of-entry reporting completeness, %, INSP via context_summary.json entry 19.
POE_EW38 = [82.1, 83.1, 95.6, 93.9, 92.1, 96.2]     # 14 .. 19 Sep
POE_EW37 = [71.1, 84.6, 88.0, 86.3, 88.9, 90.6]     # 7 .. 12 Sep (national)


def weekly_table():
    """Report-date weekly increments; EW38 is a 6-of-7-day partial week."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    rows = []
    for lbl, a, b, nd in WEEKS:
        dc, dd = d[b][0] - d[a][0], d[b][1] - d[a][1]
        bc, bd = DOC_BATCH[lbl]
        rows.append((lbl, nd, dc, dd, bc, bd, bc / dc, bd / dd))
    return rows


def sunday_shares():
    """Share of a full week's report-date increment that fell on its Sunday, for the seven
    completed post-dump weeks EW31..EW37.  Used ONLY to complete EW38's Sunday 20 Sep for
    the implied-count arithmetic.  Realised errors of the convention on cases over its five
    previous uses: -2.8%, 0.0%, +0.4%, -2.0%, +2.6% (EW37 predicted 587, realised 572)."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    sat = {"2026-08-02": "2026-08-01", "2026-08-09": "2026-08-08",
           "2026-08-16": "2026-08-15", "2026-08-23": "2026-08-22",
           "2026-08-30": "2026-08-29", "2026-09-06": "2026-09-05",
           "2026-09-13": "2026-09-12"}
    out = []
    for lbl, a, b, nd in WEEKS[1:-1]:          # EW31..EW37, all 7-day weeks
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


def selfcheck_lab():
    """The day's national laboratory positive count must equal the day's case increment."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    order = [x for x, _, _ in SERIES]
    bad = []
    for dt, (_, pos) in LAB_EW38.items():
        i = order.index(dt)
        inc = d[dt][0] - d[order[i - 1]][0]
        if inc != pos:
            bad.append((dt, inc, pos))
    return bad


# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-09-22_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC CASES LENGTHENED, 4.5-7.8 -> 5.0-8.6 (central 6.15 -> 6.80, +10.6%).  The
#          structural news of this run is a LABORATORY THROUGHPUT CONTRACTION AT RISING
#          POSITIVITY - the signature of a pipeline falling behind:
#            * national samples analysed 2 544 over the five EW37 days with published
#              detail (508.8/day) -> 2 247 over all six EW38 days (374.5/day), -26.4%,
#              while pooled positivity ROSE from 394/2 544 = 15.5% to 414/2 247 = 18.4%;
#            * the epicentre is worse: ITURI 286.8/day -> 183.3/day (-36.1%) with
#              positivity 15.1% -> 23.1%, and Ituri took 56-66% of the day's new cases;
#            * this is NOT a capacity ceiling - WHO (data of 13 Sep) records 26 ACTIVE
#              LABORATORIES (up from 25) with combined capacity "more than 4 700 samples a
#              day", so utilisation fell to ~8%.  The constraint is sample flow, transport
#              and result return, i.e. a QUEUE;
#            * validated suspected cases rose 2 369 -> 3 369 (+42.2%; +3.4% after removing
#              the one-day 17 Sep surge of 1 329, Ituri 1 058 -> 232 the next day) while
#              the share referred to a transit/treatment centre fell 49.9% -> 34.3%
#              (46.9% de-spiked), and the 17 Sep suspect surge produced NO case spike
#              (66 confirmations) - suspects validated but not tested;
#            * investigation of validated suspects fell below 100% for the first time in
#              this stretch (97.7% on 19 Sep; WHO already had 95.6% for 7-13 Sep against
#              100% for 31 Aug - 6 Sep), and national contact follow-up fell 87.8% -> 79.9%
#              on 19 Sep, which INSP attributes explicitly to falling REPORTING
#              COMPLETENESS in several health zones.
#          THREE COUNTERWEIGHTS keep the move moderate rather than large:
#            * NORTH KIVU IS CATCHING UP - throughput 150.0 -> 155.2 samples/day (+3.4%)
#              with positivity FALLING 20.7% -> 13.0%, the opposite signature;
#            * point-of-entry reporting completeness improved to a mean 90.5% over the six
#              days (82.1, 83.1, 95.6, 93.9, 92.1, 96.2) with all strategic points of entry
#              and control reported functional (100%) on 17, 18 and 19 Sep;
#            * DYNAMICAL BIAS (Charniga et al. 2024): the report-date flow FELL this week
#              (-17.6% completed, -19.5% Mon-Sat), and "when the epidemic is decreasing,
#              patients with long delays are overrepresented in the recent data, leading to
#              the overestimation of delay intervals" - so a part of the apparent slowdown
#              is an artefact of the decline itself and must not be counted twice.
#          LEVEL CHECK against Chowell et al., Epidemics 27:123-131 (North Kivu 2018-19):
#          mean onset-to-report delay 11.6 d (95% CI 11.3-11.9).  This run's DRC-case full
#          mixture mean is printed by main(); it sits just ABOVE that benchmark, where last
#          run's 10.81 d sat just below - the intended direction for a week in which the
#          pipeline demonstrably slowed.
# s      : lognormal sigma.  DRC CASES WIDENED AGAIN, 0.70-1.10 -> 0.72-1.14, because the
#          provinces are diverging in OPPOSITE directions (Ituri -36% throughput at +8 pp
#          positivity against North Kivu +3% at -8 pp), because Sud Ubangi's alert
#          indicators are carried "not available" on 14, 16 and 19 Sep and it appears in
#          none of the point-of-entry or case-management sections, because Haut-Uele
#          recorded 14 safe-burial alerts on 17 Sep but carried out only four burials and
#          its contact follow-up was the weakest of all provinces (73.6%) on 19 Sep, and
#          because Bas-Uele had activated only 14 of 41 (34.1%) then 16 of 41 (39.0%) of
#          its points of control with no trained health personnel.
# q      : share of the cohort reaching national totals only via database harmonisation.
#          DRC cases TRIMMED 0.035-0.155 -> 0.030-0.150, DRC deaths 0.07-0.21 -> 0.06-0.19.
#          Cases: ninth consecutive dry week, fourth literally empty; the Nowcast-It
#          running-median upper bound fell again, 26/514 = 0.051 (EW37) -> 19/414 = 0.046
#          (EW38; excesses 0, 0, 12, 0, 7, 0).
#          Deaths: bound 10/249 = 0.040 -> 7/189 = 0.037 (excesses 0, 0, 0, 2, 5, 0).
#          The trims are SMALL, not proportional to the bounds, because the channel is
#          overdue rather than closed: the last full provincial harmonisation was 22 Jul,
#          FIFTY-NINE days before the anchor, against an observed 17-19-day cadence, and
#          the Ituri "to be allocated" treatment-centre death block - 345 (1 Sep), 366
#          (5 Sep), 387 (7 Sep), 408 (8 Sep) - has simply STOPPED BEING PUBLISHED since
#          8 Sep, which is opacity rather than resolution.  q_deaths stays above q_cases
#          because the one observed full harmonisation (22 Jul) moved deaths proportionally
#          far more than cases (+236 on 1 033 = +22.8% against +369 on 2 536 = +14.5%).
# a_h,b_h: support of the harmonisation-channel delay, days.  WIDENED at the top again,
#          U(6, 46) -> U(6, 50), tracking the 59-day gap since the last full harmonisation
#          against van de Kassteele et al. 2019's D = 42 reference point.
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/, which is an OUTBREAK-CUMULATIVE quantity and must NOT
#          be differenced against s4).  DRC cases 0.13-0.36 -> 0.14-0.38 on the testing
#          contraction, the referral share falling to 34.3% (46.9% de-spiked) so that
#          between a half and two thirds of investigated suspects stay in the community,
#          investigation coverage below 100%, Ituri's community-engagement reporting
#          covering only 8 of 28 health zones on 17 Sep, 11 of 28 on 18 Sep and 13 of 28
#          on 19 Sep, Bas-Uele's 34-39% point-of-control activation without trained staff,
#          and Sud Ubangi's continuing alert silence; partly offset by point-of-entry
#          completeness near 90.5% and the expanded 26-laboratory network.
#          DRC deaths 0.10-0.30 -> 0.11-0.31: Ituri left 10 bodies unswabbed at Fataki and
#          Mandima on 15 Sep (inputs, teams and family refusal) and 12 of 79 (15.2%) on
#          19 Sep, a body intercepted at Uguro on 14 Sep could not be swabbed (half of the
#          province's intercepted bodies that day), a body at the CM Horizon in Tshopo went
#          unswabbed on 15 Sep because the sampling team could not be mobilised, and
#          Haut-Uele performed only four of 14 alerted burials on 17 Sep; partly offset by
#          North Kivu's near-complete swab coverage (58/58, 56/56, 60/61, 42/44).
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-27 -> 0-31 because
#          the dashboard's as-of date is still 2026-07-28, "Updated 56 days ago", and the
#          anchor is now 54 days older than the week-ending).  Uganda's m is HELD: WHO ESR
#          18 (data of 13 Sep 2026) records screening and public health measures still
#          reinforced at Uganda's airports, border crossings, ports and internal transit
#          routes and a Ugandan mobile laboratory deployed into Butembo - detection
#          capability is being maintained; only the PUBLICATION cadence has degraded.
PARAMS = {
    ("DRC", "cases"): dict(
        m=(5.0, 8.6), s=(0.72, 1.14), q=(0.030, 0.150), a_h=6, b_h=50,
        p_perm=(0.14, 0.38)
    ),
    # Two-component routine pipeline (retained from 2026-09-15, re-parameterised).
    #   community deaths (post-mortem swab)  : m_com U(8.4, 13.0), s_com U(0.90, 1.26)
    #   intra-treatment-centre deaths        : m_cte U(6.2,  9.0), s_cte U(0.55, 0.88)
    #   w_com U(0.55, 0.72), bracketing EW38's observed 114/189 = 0.603 and EW37's 0.683
    # m_com is LENGTHENED 7.8-12.2 -> 8.4-13.0 (+6.5% central) because the OUTPUT of the
    # community channel collapsed while its FRONT END did not.  Ituri's safe-burial death
    # alerts ran at 88.7/day in EW37 (92, 75, 96, 95, 82, 92) and 91.2/day on EW38's four
    # published days (79, 83, 104, 99), +2.9%; its swab coverage of those alerts IMPROVED
    # slightly, 356/532 = 66.9% -> 251/365 = 68.8%; North Kivu swabbed 58/58, 56/56, 60/61
    # and 42/44.  Yet confirmed COMMUNITY deaths fell 170 -> 114 (-32.9%).  Flat alerts
    # plus slightly better swabbing plus a third fewer confirmations is a swab-RESULT
    # queue, not a fall in community mortality - and it sits behind the same laboratory
    # that lost 26% of its throughput.  m_cte is essentially held (6.2-8.8 -> 6.2-9.0):
    # intra-CTE deaths fell only 79 -> 75 (-5.1%) and report from inside the system, but
    # 42-46% of North Kivu's hospitalised patients are still cared for OUTSIDE
    # standards-compliant structures, from which the death return is slower.
    ("DRC", "deaths"): dict(
        mix=(("m_com", "s_com"), ("m_cte", "s_cte")),
        w_com=(0.55, 0.72),
        m_com=(8.4, 13.0), s_com=(0.90, 1.26),
        m_cte=(6.2, 9.0), s_cte=(0.55, 0.88),
        q=(0.06, 0.19), a_h=6, b_h=50, p_perm=(0.11, 0.31)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 17.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 31.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 19.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 31.0)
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


def mixture_mean(cfg):
    """Mean of the full (routine + harmonisation) delay distribution at prior midpoints."""
    qm = sum(cfg["q"]) / 2
    hm = (cfg["a_h"] + cfg["b_h"]) / 2
    if "mix" in cfg:
        wm = sum(cfg["w_com"]) / 2
        mc, sc = sum(cfg["m_com"]) / 2, sum(cfg["s_com"]) / 2
        mt, sT = sum(cfg["m_cte"]) / 2, sum(cfg["s_cte"]) / 2
        routine = wm * mc * np.exp(sc ** 2 / 2) + (1 - wm) * mt * np.exp(sT ** 2 / 2)
    else:
        mm, sm = sum(cfg["m"]) / 2, sum(cfg["s"]) / 2
        routine = mm * np.exp(sm ** 2 / 2)
    return routine, (1 - qm) * routine + qm * hm


SENSITIVITY = [
    # (label, country, metric, {overrides})  - one block at a time, same seed
    ("DRC cases m held at U(4.5, 7.8) [last run]", "DRC", "cases", dict(m=(4.5, 7.8))),
    ("DRC cases s held at U(0.70, 1.10) [last run]", "DRC", "cases", dict(s=(0.70, 1.10))),
    ("DRC cases q held at U(0.035, 0.155) [last run]", "DRC", "cases", dict(q=(0.035, 0.155))),
    ("DRC cases p_perm held at U(0.13, 0.36) [last run]", "DRC", "cases",
     dict(p_perm=(0.13, 0.36))),
    ("DRC cases b_h back to 46", "DRC", "cases", dict(b_h=46)),
    ("DRC deaths m_com held at U(7.8, 12.2) [last run]", "DRC", "deaths",
     dict(m_com=(7.8, 12.2))),
    ("DRC deaths w_com fixed at EW38's 0.603", "DRC", "deaths", dict(w_com=(0.603, 0.603))),
    ("DRC deaths w_com held at U(0.60, 0.76) [last run]", "DRC", "deaths",
     dict(w_com=(0.60, 0.76))),
    ("DRC deaths q held at U(0.07, 0.21) [last run]", "DRC", "deaths", dict(q=(0.07, 0.21))),
    ("Uganda cases pub held at U(0, 27) [last run]", "Uganda", "cases", dict(pub=(0.0, 27.0))),
]


def _paired(cfg):
    """Re-seed so every sensitivity run sees the SAME random stream as its baseline."""
    global RNG
    RNG = np.random.default_rng(20260922)
    return quantities(cfg)


def sensitivity():
    """Median u0 and s4 under one-block-at-a-time variations, on a PAIRED random stream.
    Baselines are recomputed on the same paired stream, so differences are not contaminated
    by Monte Carlo noise from differing RNG consumption."""
    print("\n--- sensitivity (median u0 / s4, one parameter block at a time, paired seed) ---")
    base = {}
    seen = set()
    for label, country, metric, over in SENSITIVITY:
        key = f"{country}|{metric}"
        if key not in seen:
            r = _paired(PARAMS[(country, metric)])
            u0b = float(np.quantile(r["u0"], 0.5))
            lkb = [float(np.quantile(r[f"l{k}"], 0.5)) for k in range(1, 5)]
            base[key] = dict(u0=round(u0b, 3),
                             s4=round(round(u0b, 3) - sum(round(x, 3) for x in lkb), 3))
            print(f"  BASELINE {key:14s}  u0 {base[key]['u0']:.3f}   "
                  f"s4 {base[key]['s4']:.3f}")
            seen.add(key)
        cfg = dict(PARAMS[(country, metric)]); cfg.update(over)
        res = _paired(cfg)
        u0 = float(np.quantile(res["u0"], 0.5))
        lk = [float(np.quantile(res[f"l{k}"], 0.5)) for k in range(1, 5)]
        s4 = round(round(u0, 3) - sum(round(x, 3) for x in lk), 3)
        b = base[key]
        print(f"    {label:49s} u0 {u0:.3f} ({u0-b['u0']:+.3f})   "
              f"s4 {s4:.3f} ({s4-b['s4']:+.3f})")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    d = {k: (c, dd) for k, c, dd in SERIES}

    bad = selfcheck_lab()
    print("laboratory cross-check (day's positives == day's case increment), EW38:",
          "ALL SIX DAYS AGREE" if not bad else f"MISMATCH {bad}")

    print("\n--- report-date weekly increments (Sunday to Sunday) ---")
    print(f"{'week':6s} {'days':>4s} {'dcases':>7s} {'ddeaths':>8s} "
          f"{'batch_c':>8s} {'batch_d':>8s} {'share_c':>8s} {'share_d':>8s}")
    for lbl, nd, dc, dd, bc, bd, sc, sd in weekly_table():
        print(f"{lbl:6s} {nd:4d} {dc:7d} {dd:8d} {bc:8d} {bd:8d} {sc:8.3f} {sd:8.3f}")

    print("\n--- Mon-Sat (6-day) like-for-like comparison, EW37 vs EW38 ---")
    c37_6 = d["2026-09-12"][0] - d["2026-09-06"][0]
    d37_6 = d["2026-09-12"][1] - d["2026-09-06"][1]
    c38_6 = d["2026-09-19"][0] - d["2026-09-13"][0]
    d38_6 = d["2026-09-19"][1] - d["2026-09-13"][1]
    print(f"cases  {c37_6} -> {c38_6} ({c38_6/c37_6-1:+.1%})   "
          f"deaths {d37_6} -> {d38_6} ({d38_6/d37_6-1:+.1%})")

    print("\n--- Sunday share of the week (EW31..EW37, completed weeks) ---")
    sh = sunday_shares()
    for lbl, sc, sd in sh:
        print(f"  {lbl}: cases {sc:.3f}  deaths {sd:.3f}")
    mc = st.mean(x for _, x, _ in sh)
    md = st.mean(x for _, _, x in sh)
    print(f"  mean: cases {mc:.4f}  deaths {md:.4f}")
    RW_C = c38_6 / (1.0 - mc)
    RW_D = d38_6 / (1.0 - md)
    print(f"  EW38 completed full-week report-date total: cases {RW_C:.1f}  deaths {RW_D:.1f}")
    print("  (retrospective: the same convention predicted 587 cases / 296 deaths for "
          "EW37; realised 572 / 284, errors +2.6% and +4.2%)")

    for lbl, a, b, tot_c, tot_d in (("EW37", "2026-09-07", "2026-09-13", 572, 284),
                                    ("EW38", "2026-09-14", "2026-09-19", c38_6, d38_6)):
        ec, sc = running_median_excess(1, a, b)
        ed, sd = running_median_excess(2, a, b)
        print(f"\nNowcast-It running-median upper bound on {lbl}'s batch share "
              f"({'7 days' if lbl == 'EW37' else '6 observed days'}):")
        print(f"  cases  excesses {ec} sum {sc} of {tot_c} -> share {sc/tot_c:.3f}")
        print(f"  deaths excesses {ed} sum {sd} of {tot_d} -> share {sd/tot_d:.3f}")

    c37 = d["2026-09-13"][0] - d["2026-09-06"][0]
    dd37 = d["2026-09-13"][1] - d["2026-09-06"][1]
    c36 = d["2026-09-06"][0] - d["2026-08-30"][0]
    dd36 = d["2026-09-06"][1] - d["2026-08-30"][1]
    print(f"\nEW37 -> EW38 report-date flow (EW38 completed): cases {c37} -> {RW_C:.0f} "
          f"({RW_C/c37-1:+.1%}), deaths {dd37} -> {RW_D:.0f} ({RW_D/dd37-1:+.1%})")
    print("Retrospective check of the 2026-09-15 run: it set G in [0.90, 1.16] central "
          f"1.02; the realised de-batched EW36->EW37 ratios are {c37/c36:.3f} (cases) and "
          f"{dd37/dd36:.3f} (deaths) - BOTH INSIDE the interval, the first fully covered "
          "run of this series.")

    # ---- the two shape inputs that moved this week -------------------------------
    com38 = sum(a for a, _ in DEATH_SPLIT_EW38); cte38 = sum(b for _, b in DEATH_SPLIT_EW38)
    com37 = sum(a for a, _ in DEATH_SPLIT_EW37); cte37 = sum(b for _, b in DEATH_SPLIT_EW37)
    print(f"\nDeath ascertainment channel, Mon-Sat: EW37 community {com37}/{com37+cte37} = "
          f"{com37/(com37+cte37):.3f}, intra-CTE {cte37};  EW38 community "
          f"{com38}/{com38+cte38} = {com38/(com38+cte38):.3f}, intra-CTE {cte38} "
          f"(community {com38/com37-1:+.1%}, intra-CTE {cte38/cte37-1:+.1%})")

    s38 = sum(v[0] for v in LAB_EW38.values()); p38 = sum(v[1] for v in LAB_EW38.values())
    s37 = sum(v[0] for v in LAB_EW37.values()); p37 = sum(v[1] for v in LAB_EW37.values())
    print(f"Laboratory (national): EW37 {s37} samples / {len(LAB_EW37)} d = "
          f"{s37/len(LAB_EW37):.1f}/d, positivity {p37/s37:.3f};  EW38 {s38} / "
          f"{len(LAB_EW38)} d = {s38/len(LAB_EW38):.1f}/d, positivity {p38/s38:.3f}  "
          f"-> throughput {(s38/len(LAB_EW38))/(s37/len(LAB_EW37))-1:+.1%}, positivity "
          f"{(p38/s38)-(p37/s37):+.3f}")
    for name, e37, e38 in (("Ituri", LAB_ITURI_EW37, LAB_ITURI_EW38),
                           ("North Kivu", LAB_NK_EW37, LAB_NK_EW38)):
        a7 = sum(x for x, _ in e37); b7 = sum(y for _, y in e37)
        a8 = sum(x for x, _ in e38); b8 = sum(y for _, y in e38)
        print(f"  {name:11s}: EW37 {a7/len(e37):6.1f}/d at {b7/a7:.3f};  "
              f"EW38 {a8/len(e38):6.1f}/d at {b8/a8:.3f}  "
              f"-> {(a8/len(e38))/(a7/len(e37))-1:+.1%} throughput, "
              f"{(b8/a8)-(b7/a7):+.3f} positivity")

    a38 = sum(a for a, _ in ALERTS_EW38); v38 = sum(v for _, v in ALERTS_EW38)
    print(f"Alert verification: EW36 (WHO week) {ALERTS_EW36_WHO[1]}/{ALERTS_EW36_WHO[0]} = "
          f"{ALERTS_EW36_WHO[1]/ALERTS_EW36_WHO[0]:.3f};  EW37 (WHO week) "
          f"{ALERTS_EW37_WHO[1]}/{ALERTS_EW37_WHO[0]} = "
          f"{ALERTS_EW37_WHO[1]/ALERTS_EW37_WHO[0]:.3f};  EW38 (6 observed days) "
          f"{v38}/{a38} = {v38/a38:.3f}")

    vv38 = sum(a for a, _ in VALID_EW38); rr38 = sum(b for _, b in VALID_EW38)
    vv37 = sum(a for a, _ in VALID_EW37); rr37 = sum(b for _, b in VALID_EW37)
    dsv = vv38 - VALID_EW38[3][0]; dsr = rr38 - VALID_EW38[3][1]
    print(f"Validated suspects / referred: EW37 {vv37} / {rr37} = {rr37/vv37:.3f};  "
          f"EW38 {vv38} / {rr38} = {rr38/vv38:.3f}  (de-spiked, dropping 17 Sep: "
          f"{dsv} / {dsr} = {dsr/dsv:.3f}; validated {dsv/ (vv37 - VALID_EW37[3][0]) - 1:+.1%} "
          "against EW37 on the same de-spiked basis)")

    sa38 = sum(a for a, _ in SWAB_ITURI_EW38); sw38 = sum(s for _, s in SWAB_ITURI_EW38)
    sa37 = sum(a for a, _ in SWAB_ITURI_EW37); sw37 = sum(s for _, s in SWAB_ITURI_EW37)
    print(f"Ituri death-alert front end: EW37 {sw37}/{sa37} bodies swabbed = "
          f"{sw37/sa37:.3f} over 6 days;  EW38 {sw38}/{sa38} = {sw38/sa38:.3f} over 4 "
          f"published days - alerts/day {sa37/6:.1f} -> {sa38/4:.1f} "
          f"({(sa38/4)/(sa37/6)-1:+.1%}), swab coverage {sw38/sa38-sw37/sa37:+.3f}, "
          f"yet confirmed community deaths {com38/com37-1:+.1%}")
    print(f"Point-of-entry reporting completeness: EW37 mean {st.mean(POE_EW37):.1f}% "
          f"(published days), EW38 mean {st.mean(POE_EW38):.1f}%")

    print("\n--- prior-midpoint delay means (days) ---")
    for k, cfg in PARAMS.items():
        r, f = mixture_mean(cfg)
        print(f"  {k[0]:7s} {k[1]:6s}: routine {r:6.2f}   full mixture {f:6.2f}")
    print("  benchmark: Chowell et al., Epidemics 27:123-131, North Kivu 2018-19 mean "
          "reporting delay 11.6 d (95% CI 11.3-11.9)")
    print("  previous run (2026-09-15): DRC cases routine 9.22 / mixture 10.81; "
          "DRC deaths routine 14.85\n")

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

    sensitivity()

    # ---- context: implied late counts -------------------------------------------
    # The published series is by REPORT date, so a week's reported total mixes onset weeks.
    # Under week-on-week growth G of the true occurrence cohort,
    #   R_W = I_W * [ sum_k w_k / G^k + tail / G^5.5 ],  w_0 = 1-u0, w_k = l_k.
    # R_W is EW38's report-date total with the Sunday completed.
    # G is re-centred DOWN to [0.82, 1.10], central 0.94 (last run [0.90, 1.16], 1.02).
    # Both of last run's realised ratios came in INSIDE its interval (cases 0.976, deaths
    # 1.029), so the case-side upward bias of previous runs has been corrected.  EW38's
    # report-date ratio is 0.824 on cases, but the testing contraction means the
    # report-date decline OVERSTATES the true decline; WHO's own 21-day comparison to
    # 13 Sep is -6.1% on cases and -14.7% on deaths, with North Kivu +76.1%.  G is
    # therefore set below one but well above the naive report-date ratio.
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", RW_C, 0.260),
        ("DRC", "deaths", RW_D, 0.210),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.82, 0.94, 1.10):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"true={I_W:.0f}, in-week={I_W*w[0]:.0f}, "
                  f"late+1..+4={I_W*sum(w[1:]):.0f}, residual@+4={I_W*b['s4']['median']:.0f}")


if __name__ == "__main__":
    main()
