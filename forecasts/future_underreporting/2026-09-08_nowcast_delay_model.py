#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-09-08
current_week_ending : 2026-09-06  (ISO/epi week 36, Mon 31 Aug - Sun 6 Sep 2026)
anchor (DRC)        : 2026-09-05  (INSP SitRep N-114 for the reporting day of 5 Sep 2026,
                      published 6 Sep; last row of
                      data/processed/DRC_numerical_data_daily.csv, last report_history
                      entry of data/spread-summaries/spread_summary.json, and
                      insp_fallback / github latest_date in
                      DRC_numerical_data_daily_metadata.json.
                      *** EW36 is 6 of 7 days observed *** - the anchor is Sat 5 Sep, so
                      the Sunday 6 Sep day is completed by the mean observed Sunday share
                      of the week for the implied-count arithmetic ONLY.  The horizon-0
                      reference remains the report covering through Sun 6 Sep, as in every
                      previous run of this series.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 42 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026.  The
                      newest Uganda-specific surveillance source in the repository is now
                      WHO External Situation Report 15, data as of 23 Aug 2026, which
                      records 38 consecutive days without a confirmed case and all contacts
                      discharged from follow-up.)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW36 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW36 cohort present in EW36's report
  late_report_fraction  +k  = INCREMENTAL share arriving as late reports in week +k
  still_unreported      +k  = CUMULATIVE share still missing at the end of week +k
This is NOT a four-week count forecast and is distinct from the separately estimated
permanent undercount (forecasts/underreporting/); still_unreported at +4 is the only
bridge between the two.

METHOD
------
Occurrence-date nowcasting: rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (Nowcast-It, medRxiv 2025.08.19.25333998 / PMC12737790;
baselinenowcast / chain ladder, epinowcast.org 2025-08-17, after Wolffram et al. 2023,
PLOS Comput Biol 19:e1011394; van de Kassteele et al. 2019, Epidemiology 30:737;
Hoehle & an der Heiden 2014, Biometrics 70:993, doi:10.1111/biom.12194).
DRC and Uganda publish report-date cumulative counts and no public reporting triangle, so
the delay PMF is specified parametrically from (a) in-repo evidence on this outbreak's
pipeline and its documented retrospective revisions and (b) published EVD / nowcasting
delay benchmarks, then propagated by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW36,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static 42 days)

Present in EW36's report iff j + D <= 6 (the report covering through Sun 6 Sep).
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

RNG = np.random.default_rng(20260908)
NDRAW = 200_000

FORECAST_DATE = "2026-09-08"
CURRENT_WEEK_ENDING = "2026-09-06"
HORIZON_WEEK_ENDING = {
    0: "2026-09-06",
    1: "2026-09-13",
    2: "2026-09-20",
    3: "2026-09-27",
    4: "2026-10-04",
}
ANCHOR = {"DRC": "2026-09-05", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# The corrected DRC national daily series (report date -> cumulative confirmed
# cases / confirmed deaths).  Every value traces to an in-repo file; the repairs applied
# to data/processed/DRC_numerical_data_daily.csv are documented in
# reasoning/2026-09-08_future-underreporting-full.md sec. 2.1.
#
# NEW THIS RUN: the six EW36 rows (2026-08-31 .. 2026-09-05) required NO repair.  All
# three columns are in their correct positions, monotone, and every day's cumulative
# difference equals the day's announced new confirmations / deaths in INSP SitReps
# N-109 ... N-114 as recorded in data/spread-summaries/spread_summary.json, and equals the
# day's national laboratory positive count as recorded in data/npi-summaries/npi_summary.json.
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
    ("2026-09-04", 6522, 3134), ("2026-09-05", 6604, 3175),
]

# Documented retrospective (batch / harmonisation) movement inside each epi week, from
# data/context-summaries/context_summary.json and data/spread-summaries/spread_summary.json.
# EW30 is WHO ESR 11's authoritative decomposition (272 cases / 174 deaths of the 839/470).
# EW34 = 19 Aug Tshopo +1 retrospective case AND 22 Aug Haut-Uele +1 case "added following
#        data correction and reconciliation ... not counted among the day's 55 new
#        confirmations".
# EW35 = NOTHING.
# EW36 = NOTHING.  SitReps N-109 ... N-114 record no retrospective case, no retrospective
#        death, no provincial harmonisation and no reclassification: a SEVENTH consecutive
#        dry week and the SECOND consecutive week that is literally empty on both metrics.
DOC_BATCH = {  # week label -> (cases, deaths)
    "EW30": (272, 174), "EW31": (5, 31), "EW32": (0, 36), "EW33": (1, 3),
    "EW34": (2, 0), "EW35": (0, 0), "EW36": (0, 0),
}

# (label, week-start Sunday anchor, week-end, observed days)
WEEKS = [("EW30", "2026-07-19", "2026-07-26", 7), ("EW31", "2026-07-26", "2026-08-02", 7),
         ("EW32", "2026-08-02", "2026-08-09", 7), ("EW33", "2026-08-09", "2026-08-16", 7),
         ("EW34", "2026-08-16", "2026-08-23", 7), ("EW35", "2026-08-23", "2026-08-30", 7),
         ("EW36", "2026-08-30", "2026-09-05", 6)]


def weekly_table():
    """Report-date weekly increments; EW36 is a 6-of-7-day partial week."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    rows = []
    for lbl, a, b, nd in WEEKS:
        dc, dd = d[b][0] - d[a][0], d[b][1] - d[a][1]
        bc, bd = DOC_BATCH[lbl]
        rows.append((lbl, nd, dc, dd, bc, bd, bc / dc, bd / dd))
    return rows


def sunday_shares():
    """Share of a full week's report-date increment that fell on its Sunday, for the five
    completed non-batch weeks EW31..EW35.  Used ONLY to complete EW36's Sunday 6 Sep for
    the implied-count arithmetic (the same convention as the 2026-08-04 / 08-11 / 08-18 /
    08-25 runs, whose realised errors on cases were -2.8%, 0.0% and +0.4%)."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    out = []
    for lbl, a, b, nd in WEEKS[1:-1]:          # EW31..EW35, all 7-day weeks
        sat = {"2026-08-02": "2026-08-01", "2026-08-09": "2026-08-08",
               "2026-08-16": "2026-08-15", "2026-08-23": "2026-08-22",
               "2026-08-30": "2026-08-29"}[b]
        wk_c, wk_d = d[b][0] - d[a][0], d[b][1] - d[a][1]
        su_c, su_d = d[b][0] - d[sat][0], d[b][1] - d[sat][1]
        out.append((lbl, su_c / wk_c, su_d / wk_d))
    return out


def running_median_excess(col, first_day, last_day):
    """Nowcast-It surge rule: replace a spike by the running median of the previous three
    data points; the excess is an UPPER BOUND on the batch share of the week."""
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
# reasoning/2026-09-08_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC CASES LENGTHENED BACK, 4.4-7.7 -> 4.6-7.9 (central 6.05 -> 6.25), a partial
#          reversal of last run's shortening.  Last run shortened m on four indicators at
#          once; two of the four have now turned:
#            * national laboratory throughput is FLAT to DOWN: 506 / 484 / 408 / 514 / 575
#              / 404 samples per day on 31 Aug - 5 Sep (2 891 over six days, ~482/day)
#              against EW35's ~2 936 over six days (~489/day);
#            * pooled national positivity ROSE from 444/2 936 = 15.1% in EW35 to
#              504/2 891 = 17.4% in EW36 (17.0 / 13.0 / 22.5 / 18.3 / 15.0 / 20.3% by day),
#              i.e. the testing denominator stopped catching up with incidence;
#            * against that, investigation of validated suspected cases stayed at 100% on
#              all six days (454/454, 348/348, 433/433, 345/345, 399/399, 286/286) and
#              national contact follow-up improved to a 87.3% mean (88.0 / 89.0 / 86.5 /
#              88.5 / 86.0 / 85.7%), above the 85% threshold on 6 of 6 days against 3 of 7
#              in EW35;
#            * and the report-date case flow TURNED UP (+10.3% on the Mon-Sat comparison,
#              457 -> 504), so Charniga et al. 2024's dynamical bias now runs the other
#              way: in an INCREASING phase short delays are over-represented in recent
#              data, which biases a data-driven delay estimate DOWNWARD.  That is the
#              decisive reason not to keep shortening m.
#          The move is again kept small (+0.20 d on the median, +3.3%).
#          DRC DEATHS NUDGED SLOWER AGAIN, 6.7-11.2 -> 6.9-11.6 (central 8.95 -> 9.25).
#          The community share of confirmed deaths rose from 63.3% in EW35 to 171/225 =
#          76.0% in EW36 (43/57, 25/32, 24/33, 17/23, 30/39, 32/41), because intra-CTE
#          deaths roughly HALVED (99 over EW35's seven days -> 54 over EW36's six), so the
#          death cohort is now overwhelmingly post-mortem-ascertained; Ituri's swab
#          coverage of death alerts fell to a pooled 338/577 = 58.6% (61/93, 65/126, 56/91,
#          48/83, 52/80, 56/104) against ~71% in EW35; and 109 bodies could not be swabbed
#          in Ituri for community resistance over the six days (10, 42, 11, 9, 7, 30).
# s      : lognormal sigma.  WIDENED FURTHER for both metrics (cases 0.68-1.03 -> 0.68-1.05,
#          deaths 0.80-1.12 -> 0.82-1.16) because the province-level bimodality sharpened
#          again: North Kivu swabbed 45/46 (97.8%), 44/44 (100%) and 43/43 (100%) of its
#          bodies on 3-5 Sep while Ituri managed 51.6-65.6% and lost 109 bodies to
#          resistance; Ituri ran ONE of its 11 strategic crossings (9.09%) on every day of
#          the week, with 3 then 8 points of control on strike for want of payment; South
#          Kivu transmitted no alert data on 1, 3 and 5 Sep and nothing at all on 3 Sep;
#          Bas-Uele investigated 0% of its suspected cases within 24 h on 5 Sep, published
#          no point-of-entry completeness on 2, 3 and 5 Sep and no point-of-entry report at
#          all on 4 Sep; Haut-Uele lost five points of entry to a lack of connection on
#          5 Sep and appears in none of the IPC / RCCE / logistics sections on 1-4 Sep;
#          Tshopo could open no ring around its 20th, 21st and 22nd confirmed cases, two of
#          them for want of an ADDRESS; and North Kivu's IPC reporting covered 7 of 15
#          health zones (46%) on 5 Sep.
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  DRC cases CUT, 0.05-0.18 -> 0.04-0.17; DRC deaths RAISED,
#          0.08-0.23 -> 0.09-0.25.
#          Cases: a seventh consecutive dry week and a second literally empty one; pooled
#          EW31-36 labelled batch share 8/3 342 = 0.0024.  The cut is small because the
#          Nowcast-It running-median upper bound HELD at 40/504 = 0.079 (excesses 4, 0, 28,
#          8, 0, 0 on 31 Aug - 5 Sep) and the harmonisation channel is now 45 days silent.
#          Deaths: the running-median bound nearly DOUBLED, from 0.081 in EW35 to 33/225 =
#          0.147 in EW36 (excesses 18, 0, 0, 0, 7, 8), and its largest single component is
#          the 31 Aug death spike (57 deaths, 43 of them community) on the very day INSP
#          itself reported a +50.2% surge in alerts (1 628 -> 2 445, validated suspects
#          258 -> 454) and stated that "this evolution requires a verification of the
#          completeness and of the TEMPORAL SCOPE of the reporting", with Africa CDC
#          repeating the caution as a call for urgent data-quality verification of
#          reporting completeness and reporting-period scope.  That is the first time in
#          this series that the national institute has itself questioned the reporting
#          period of a day inside the anchor week, and it is direct evidence for a larger
#          unlabelled retrospective component in the death channel.
# a_h,b_h: support of the harmonisation-channel delay, days.  WIDENED at the top again,
#          U(6, 38) -> U(6, 42).  FORTY-FIVE days have now elapsed since the last full
#          provincial harmonisation (22 Jul: cases 2 536 -> 2 905, deaths 1 033 -> 1 269)
#          against an observed cadence of 17-19 days.  The 42-day cap is not arbitrary: it
#          is van de Kassteele et al. 2019's maximum-delay benchmark (D = 42 days, "99% of
#          all cases being reported within 6 weeks") from a strong European system.  Live
#          signals that something still awaits reconciliation: Ituri's treatment-centre
#          deaths carried as "to be allocated" by health zone grew 329 (30 Aug) -> 339
#          (31 Aug) -> 345 (1 Sep) -> 354 (3 Sep) -> 361 (4 Sep) -> 366 (5 Sep), and
#          Africa CDC called in its briefs on the data of 29, 30 and 31 Aug for
#          unventilated or pending data to be reconciled quickly.  (Those deaths are INSIDE
#          the national totals - a geographic-attribution backlog, not a count backlog -
#          and are deliberately excluded from q.)
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/, which is an OUTBREAK-CUMULATIVE quantity and must not
#          be differenced against s4).  DRC cases widened upward 0.13-0.37 -> 0.14-0.38 on
#          the rising positivity (15.1% -> 17.4%) at flat throughput, Ituri's ring opening
#          collapsing to 12 of 41 expected (29.0%, "very incomplete") on 4 Sep, and
#          Tshopo notifying confirmed cases with no usable address.  DRC deaths widened
#          upward 0.10-0.30 -> 0.11-0.32 on Ituri's 58.6% swab coverage of death alerts and
#          the 109 bodies lost to community resistance in six days, partly offset by North
#          Kivu's 97.8-100% swab coverage.
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-21 -> 0-24 because
#          the dashboard's as-of date is still 2026-07-28, "Updated 42 days ago", and the
#          anchor is now 40 days older than the week-ending).  Uganda's m is HELD this run
#          rather than widened further: unlike last run, the repository now contains a
#          Uganda-specific surveillance source inside the last fortnight - WHO External
#          Situation Report 15, data as of 23 Aug 2026, recording 38 consecutive days
#          without a confirmed case since the last patient's discharge on 16 Jul, all
#          identified contacts having completed follow-up, and the outbreak status
#          "controlled" - so the evidence that detection capability is being MAINTAINED is
#          fresher than it was a week ago even though the dashboard is staler.
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.6, 7.9), s=(0.68, 1.05), q=(0.04, 0.17), a_h=6, b_h=42, p_perm=(0.14, 0.38)
    ),
    ("DRC", "deaths"): dict(
        m=(6.9, 11.6), s=(0.82, 1.16), q=(0.09, 0.25), a_h=6, b_h=42, p_perm=(0.11, 0.32)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 17.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 24.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 19.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 24.0)
    ),
}


def draw_delays(cfg, n):
    """Draw n occurrence-to-national-report delays (days) plus the p_perm of the draw."""
    m = RNG.uniform(*cfg["m"], size=n)
    s = RNG.uniform(*cfg["s"], size=n)
    q = RNG.uniform(*cfg["q"], size=n)
    p_perm = RNG.uniform(*cfg["p_perm"], size=n)

    is_harm = RNG.random(n) < q
    routine = np.exp(np.log(m) + s * RNG.standard_normal(n))
    harm = RNG.uniform(cfg["a_h"], cfg["b_h"], size=n)
    d = np.where(is_harm, harm, routine)
    if "pub" in cfg:  # publication-cadence lag on top of the epidemiological delay
        d = d + RNG.uniform(*cfg["pub"], size=n)
    j = RNG.integers(0, 7, size=n)  # occurrence day within the week, uniform Mon..Sun
    return j + d, p_perm


def quantities(cfg, n=NDRAW, nrep=400):
    """Monte Carlo over parameter uncertainty; each replicate = one parameter set."""
    out = {k: [] for k in ["u0", "l1", "l2", "l3", "l4", "s1", "s2", "s3", "s4"]}
    per = n // nrep
    for _ in range(nrep):
        # One parameter set per replicate -> parameter uncertainty drives the intervals.
        # "pub" is genuine within-replicate day-to-day publication timing: not collapsed.
        sub = {}
        for k, v in cfg.items():
            if k == "pub" or not isinstance(v, tuple):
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

    print("\n--- Mon-Sat (6-day) like-for-like comparison, EW35 vs EW36 ---")
    c35_6 = d["2026-08-29"][0] - d["2026-08-23"][0]
    d35_6 = d["2026-08-29"][1] - d["2026-08-23"][1]
    c36_6 = d["2026-09-05"][0] - d["2026-08-30"][0]
    d36_6 = d["2026-09-05"][1] - d["2026-08-30"][1]
    print(f"cases  {c35_6} -> {c36_6} ({c36_6/c35_6-1:+.1%})   "
          f"deaths {d35_6} -> {d36_6} ({d36_6/d35_6-1:+.1%})")

    print("\n--- Sunday share of the week (EW31..EW35, completed weeks) ---")
    sh = sunday_shares()
    for lbl, sc, sd in sh:
        print(f"  {lbl}: cases {sc:.3f}  deaths {sd:.3f}")
    mc = st.mean(x for _, x, _ in sh)
    md = st.mean(x for _, _, x in sh)
    print(f"  mean: cases {mc:.4f}  deaths {md:.4f}")
    RW_C = c36_6 / (1.0 - mc)
    RW_D = d36_6 / (1.0 - md)
    print(f"  EW36 completed full-week report-date total: cases {RW_C:.1f}  deaths {RW_D:.1f}")

    for lbl, a, b, tot_c, tot_d in (("EW35", "2026-08-24", "2026-08-30", c35_6 + 59, d35_6 + 39),
                                    ("EW36", "2026-08-31", "2026-09-05", c36_6, d36_6)):
        ec, sc = running_median_excess(1, a, b)
        ed, sd = running_median_excess(2, a, b)
        print(f"\nNowcast-It running-median upper bound on {lbl}'s batch share "
              f"({'7 days' if lbl == 'EW35' else '6 observed days'}):")
        print(f"  cases  excesses {ec} sum {sc} of {tot_c} -> share {sc/tot_c:.3f}")
        print(f"  deaths excesses {ed} sum {sd} of {tot_d} -> share {sd/tot_d:.3f}")

    c35 = d["2026-08-30"][0] - d["2026-08-23"][0]
    dd35 = d["2026-08-30"][1] - d["2026-08-23"][1]
    print(f"\nEW35 -> EW36 report-date flow (EW36 completed): cases {c35} -> {RW_C:.0f} "
          f"({RW_C/c35-1:+.1%}), deaths {dd35} -> {RW_D:.0f} ({RW_D/dd35-1:+.1%})")
    print("Retrospective check of the 2026-09-01 run: it set G in [0.80, 1.02] central "
          f"0.91; realised de-batched ratios {RW_C/c35:.3f} (cases, ABOVE the interval) "
          f"and {RW_D/dd35:.3f} (deaths, inside).\n")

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
    # R_W is EW36's report-date total, six days OBSERVED (504 cases / 225 deaths) and the
    # Sunday completed by the mean EW31-35 Sunday share (12.1% of cases, 15.3% of deaths).
    # G is the week-on-week growth of the TRUE occurrence cohort.  Last run set G in
    # [0.80, 1.02] central 0.91; the realised de-batched report-date ratios are ~1.11
    # (cases, ABOVE the interval - the fourth wrong direction call in five) and ~0.98
    # (deaths, inside).  G is therefore re-centred on 1.00 with support [0.88, 1.12], the
    # width kept because the metrics now disagree in sign and because WHO cautions that
    # the small recent decline "does not yet provide clear evidence of declining
    # transmission".
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", RW_C, 0.26),
        ("DRC", "deaths", RW_D, 0.215),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.88, 1.00, 1.12):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"true={I_W:.0f}, in-week={I_W*w[0]:.0f}, "
                  f"late+1..+4={I_W*sum(w[1:]):.0f}, residual@+4={I_W*b['s4']['median']:.0f}")


if __name__ == "__main__":
    main()
