#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-09-01
current_week_ending : 2026-08-30  (ISO/epi week 35, Mon 24 Aug - Sun 30 Aug 2026)
anchor (DRC)        : 2026-08-30  (INSP SitRep N-108 for the reporting day of 30 Aug 2026,
                      published 31 Aug; last row of
                      data/processed/DRC_numerical_data_daily.csv and last
                      report_history entry of data/spread-summaries/spread_summary.json.
                      *** EW35 is 7 of 7 days observed *** - the first FULL anchor week of
                      this forecast series; the previous four runs all rested on a
                      6-of-7-day anchor completed by extrapolation.  See
                      reasoning/2026-09-01_future-underreporting-full.md sec. 2.1 for the
                      repairs applied to the raw CSV.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 35 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026, and no
                      Ugandan surveillance source newer than 8 Aug 2026 is in the repository)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW35 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW35 cohort present in EW35's report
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
PLOS Comput Biol 19:e1011394; van de Kassteele et al. 2019, Epidemiology 30:737).
DRC and Uganda publish report-date cumulative counts and no public reporting triangle, so
the delay PMF is specified parametrically from (a) in-repo evidence on this outbreak's
pipeline and its documented retrospective revisions and (b) published EVD / nowcasting
delay benchmarks, then propagated by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW35,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static 35 days)

Present in EW35's report iff j + D <= 6 (the report of Sun 30 Aug).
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
import sys

import numpy as np

RNG = np.random.default_rng(20260901)
NDRAW = 200_000

FORECAST_DATE = "2026-09-01"
CURRENT_WEEK_ENDING = "2026-08-30"
HORIZON_WEEK_ENDING = {
    0: "2026-08-30",
    1: "2026-09-06",
    2: "2026-09-13",
    3: "2026-09-20",
    4: "2026-09-27",
}
ANCHOR = {"DRC": "2026-08-30", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# The corrected DRC national daily series (report date -> cumulative confirmed
# cases / confirmed deaths).  Every value traces to an in-repo file; the repairs applied
# to data/processed/DRC_numerical_data_daily.csv are documented in
# reasoning/2026-09-01_future-underreporting-full.md sec. 2.1:
#   (1) NEW this run - 2026-08-27 and 2026-08-29 rows are column-transposed by the
#       scraper (2 824 and 2 911 = the DEATH cumulatives sit in the case column, the
#       recovered cumulatives in the death column) and carry NO case value; the case
#       cumulatives 5 863 and 6 041 come from spread_summary.json (INSP SitRep N-105 and
#       N-107).
#   (2) NEW this run - 2026-08-30 (the anchor row) was filled by the INSP fallback scraper
#       with "39" in the case column (that is the day's 39 CONFIRMED DEATHS) and "6 100"
#       in the recovered column (that is the cumulative CASE count); the death cumulative
#       2 950 comes from spread_summary.json (INSP SitRep N-108).  See
#       DRC_numerical_data_daily_metadata.json -> insp_fallback.
#   (3) NEW this run - 2026-08-25: the CSV carries 2 755 deaths, which reconciles with
#       NEITHER neighbour.  INSP SitRep N-103 (spread_summary.json / context_summary.json)
#       gives 2 744 in its summary and provincial tables (its key-messages box wrongly
#       repeats the previous day's 5 656 / 2 715).  2 715 + 29 announced = 2 744 and
#       2 786 - 42 announced = 2 744, so 2 744 is used.  This is a MID-week value and does
#       not affect the Sunday-to-Sunday weekly increments.
#   (4) carried over - 2026-08-12/13/14/18/21 have deaths and "recovered" transposed;
#       2026-08-16 carries no death value and 2 378 is used.  Last run took 2 378 from
#       WHO ESR 14 (data as of 16 Aug); this run it is INDEPENDENTLY CONFIRMED by INSP
#       SitRep N-094 in spread_summary.json ("5,021 confirmed cases and 2,378 confirmed
#       deaths"), which retrospectively validates the substitution.
#   (5) carried over - the 05/06/07/08 Aug block repairs from the 2026-08-18 run.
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
    ("2026-08-29", 6041, 2911), ("2026-08-30", 6100, 2950),
]

# Documented retrospective (batch / harmonisation) movement inside each epi week, from
# data/context-summaries/context_summary.json and data/spread-summaries/spread_summary.json.
# EW30 is WHO ESR 11's authoritative decomposition (272 cases / 174 deaths of the 839/470).
# EW34 = 19 Aug Tshopo +1 retrospective case AND 22 Aug Haut-Uele +1 case "added following
#        data correction and reconciliation ... not counted among the day's 55 new
#        confirmations" -> 2 cases (last run counted only the Tshopo one).
# EW35 = NOTHING.  SitReps N-102 ... N-108 record no retrospective case and no
#        retrospective death whatever: a SIXTH consecutive dry week and the first week of
#        the outbreak with a literally empty labelled batch on BOTH metrics.
DOC_BATCH = {  # week label -> (cases, deaths)
    "EW30": (272, 174), "EW31": (5, 31), "EW32": (0, 36), "EW33": (1, 3),
    "EW34": (2, 0), "EW35": (0, 0),
}

WEEKS = [("EW30", "2026-07-19", "2026-07-26"), ("EW31", "2026-07-26", "2026-08-02"),
         ("EW32", "2026-08-02", "2026-08-09"), ("EW33", "2026-08-09", "2026-08-16"),
         ("EW34", "2026-08-16", "2026-08-23"), ("EW35", "2026-08-23", "2026-08-30")]


def weekly_table():
    """Report-date weekly increments, Sunday to Sunday (all 7-day weeks this run)."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    rows = []
    for lbl, a, b in WEEKS:
        dc, dd = d[b][0] - d[a][0], d[b][1] - d[a][1]
        bc, bd = DOC_BATCH[lbl]
        rows.append((lbl, 7, dc, dd, bc, bd, bc / dc, bd / dd))
    return rows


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
# reasoning/2026-09-01_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC CASES SHORTENED, 4.6-8.0 -> 4.4-7.7 (central 6.3 -> 6.05).  Last run adopted
#          a policy of HOLDING m rather than chasing weekly indicator noise, after two of
#          three previous moves were reversed.  EW35 supplies the first step change in the
#          series that is not noise-shaped, and it is corroborated on four independent
#          indicators at once:
#            * investigation of validated suspected cases was 100% on EVERY DAY of EW35
#              (390/390 on 25 Aug, 431/431 on 26, 400/400 on 27, 395/395 on 28, 320/320 on
#              29, 258/258 on 30) against an EW34 mean of 89.3% with a 73.9% worst day;
#            * alert volume rose to 2 371 / 2 026 / 2 033 / 2 025 / 1 830 / 1 628 per day
#              against EW34's 1 164-1 840;
#            * national laboratory throughput rose to ~430 / 372 / 498 / 569 / 537 / 530
#              samples per day against EW34's ~420-490;
#            * national positivity FELL to ~13.3 / 21.8 / 13.9 / 14.4 / 17.9 / 11.1%
#              (mean ~15.4%) against EW34's 18-27%, with North Kivu down to 4.0-11.9%.
#          Falling positivity on rising throughput with 100% suspect investigation is the
#          signature of a testing denominator catching up with incidence, i.e. a shorter
#          occurrence->confirmation delay.  The move is kept SMALL (-0.25 d on the median,
#          -4%) because the periphery did not improve and because Charniga et al. 2024 warn
#          that in a DECREASING phase long delays are over-represented in recent data, so a
#          data-driven estimate would drift the other way.
#          DRC DEATHS NUDGED SLOWER, 6.6-11.0 -> 6.7-11.2.  The community share of
#          confirmed deaths ROSE from 56.6% in EW34 (171/302) to 63.3% in EW35 (171/270:
#          18/35, 11/29, 35/42, 23/38, 24/38, 41/49, 19/39), i.e. more of the death cohort
#          now needs a post-mortem swab before it can be counted; Ituri's swab coverage of
#          death alerts fell across the week (62/83 = 74.7% on 23 Aug, 71/86 = 82.6% on 25,
#          65/87 = 74.7% on 26, 66/98 = 67.3% on 27, 48/83 = 57.8% with nine failures on
#          30); and post-mortem confirmation at the crossings collapsed (only 1 of 3
#          intercepted bodies swabbed on 25 Aug, 0 of 1 on 26 Aug, the Magambe body
#          released by the security services before it could be swabbed).
# s      : lognormal sigma.  RE-WIDENED for both metrics (cases 0.66-1.00 -> 0.68-1.03,
#          deaths 0.78-1.10 -> 0.80-1.12) because EW35 is far MORE bimodal than EW34, not
#          less: the epicentre ran at 100% suspect investigation all week while 11 of
#          Ituri's health zones sent no contact-follow-up data on 24 Aug (against six on 23
#          Aug and eight on 22 Aug), Haut-Uele transmitted NO alert or contact data at all
#          on 25 Aug, South Kivu transmitted no alert data on 26 and 28 Aug, alerts came
#          from only five of six provinces on 29 and 30 Aug, Tshopo's contact follow-up
#          collapsed to 44% on 29 Aug from 100% on the other days, Bas-Uele held 48.2-63.3%
#          all week, and only ONE of Ituri's 11 strategic points of entry and control
#          (9.09%) functioned without interruption on 24, 25, 26, 27 and 29 Aug.
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  DRC cases HELD at 0.05-0.18; DRC deaths cut 0.09-0.24 ->
#          0.08-0.23.  EW35's labelled retrospective movement is ZERO on both metrics - the
#          first literally empty week of the outbreak, and the sixth consecutive dry week.
#          Pooled EW31-35: cases 8/2 838 = 0.003, deaths 70/1 513 = 0.046.  BUT the
#          Nowcast-It running-median upper bound roughly DOUBLED, from 0.036/0.036 in EW34
#          to 0.079/0.081 in EW35, so q is NOT cut further for cases: the daily series is
#          visibly lumpier again (+11 on 26 Aug, +13 on 28, +15 on 29 for cases; +7 on 26,
#          +11 on 29 for deaths).  Those spikes are read as post-mortem-swab surges inside
#          the ROUTINE channel rather than database dumps - on 26 Aug Ituri returned 52
#          positives from only 152 samples (34.2%), 21 of them deceased, with 35 of the
#          day's 42 deaths (83.3%) confirmed in the community, and on 29 Aug 61 positives
#          from 342 samples of which 28 were deceased, with 41 of 49 deaths (83.7%)
#          community - which is why they raise s rather than q.
# a_h,b_h: support of the harmonisation-channel delay, days.  WIDENED at the top,
#          U(6, 33) -> U(6, 38).  THIRTY-NINE days have now elapsed since the last full
#          provincial harmonisation (22 Jul: cases 2 536 -> 2 905, deaths 1 033 -> 1 269)
#          against an observed cadence of 17-19 days, so an EW35 event that is destined for
#          the batch channel has to wait longer than one destined for the July channel did.
#          Two live signals that something still has to be reconciled: Ituri's treatment-
#          centre deaths carried as "to be allocated" by health zone grew 233 (22 Aug) ->
#          280 (25 Aug) -> 314 (29 Aug) -> 329 (30 Aug), and Africa CDC explicitly calls in
#          its briefs on the data of 27 and 28 Aug for discordant or "unventilated" data to
#          be reconciled quickly.  (The "to be allocated" deaths are INSIDE the national
#          totals - a geographic-attribution backlog, not a count backlog - and are
#          deliberately excluded from q.)
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/, which is an OUTBREAK-CUMULATIVE quantity and must not
#          be differenced against s4).  DRC cases narrowed 0.13-0.38 -> 0.13-0.37 on the
#          falling-positivity / rising-throughput evidence above.  Against it: the newest
#          foci still test almost nobody who is not already very likely positive
#          (Haut-Uele returned ELEVEN positives from ELEVEN samples on 27 Aug - 100% -
#          then 17.4%, 22.6% and 35.2% on 28-30 Aug), the community share of deaths rose to
#          63.3% (cases detected only at death were never detected alive), and Ituri kept
#          only one of 11 strategic crossings running.  DRC deaths WIDENED UPWARD
#          0.09-0.29 -> 0.10-0.30 on the falling swab coverage, the 0-33% swabbing of
#          bodies intercepted at points of control, and persistent refusals (Nia-Nia,
#          Alimasi, Bambu, Fataki, Mandima) and assaults (two burial-team members assaulted
#          at Rwampara on 24 Aug; the Bundji cemetery road impassable 26-30 Aug).
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-17 -> 0-21 because the
#          dashboard's as-of date is still 2026-07-28, "Updated 35 days ago", and the anchor
#          is now 33 days older than the week-ending).  Uganda's m upper bounds are also
#          widened (cases 16.0 -> 17.0, deaths 18.0 -> 19.0) because the last Ugandan
#          surveillance source in the repository is Africa CDC brief No. 83 of 8 Aug 2026:
#          the documented evidence that detection capability is being maintained is itself
#          now three weeks old.
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.4, 7.7), s=(0.68, 1.03), q=(0.05, 0.18), a_h=6, b_h=38, p_perm=(0.13, 0.37)
    ),
    ("DRC", "deaths"): dict(
        m=(6.7, 11.2), s=(0.80, 1.12), q=(0.08, 0.23), a_h=6, b_h=38, p_perm=(0.10, 0.30)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 17.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 21.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 19.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 21.0)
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


def main():
    here = os.path.dirname(os.path.abspath(__file__))

    # ---- evidence recomputed from the corrected series --------------------------
    print("--- report-date weekly increments (corrected series, Sunday to Sunday) ---")
    print(f"{'week':6s} {'days':>4s} {'dcases':>7s} {'ddeaths':>8s} "
          f"{'batch_c':>8s} {'batch_d':>8s} {'share_c':>8s} {'share_d':>8s}")
    for lbl, nd, dc, dd, bc, bd, sc, sd in weekly_table():
        print(f"{lbl:6s} {nd:4d} {dc:7d} {dd:8d} {bc:8d} {bd:8d} {sc:8.3f} {sd:8.3f}")

    for lbl, a, b in (("EW34", "2026-08-17", "2026-08-23"),
                      ("EW35", "2026-08-24", "2026-08-30")):
        d = {k: (c, dd) for k, c, dd in SERIES}
        wa = "2026-08-16" if lbl == "EW34" else "2026-08-23"
        tot_c = d[b][0] - d[wa][0]
        tot_d = d[b][1] - d[wa][1]
        ec, sc = running_median_excess(1, a, b)
        ed, sd = running_median_excess(2, a, b)
        print(f"\nNowcast-It running-median upper bound on {lbl}'s batch share:")
        print(f"  cases  excesses {ec} sum {sc} of {tot_c} -> share {sc/tot_c:.3f}")
        print(f"  deaths excesses {ed} sum {sd} of {tot_d} -> share {sd/tot_d:.3f}")

    d = {k: (c, dd) for k, c, dd in SERIES}
    c34, d34 = d["2026-08-23"][0] - d["2026-08-16"][0], d["2026-08-23"][1] - d["2026-08-16"][1]
    c35, d35 = d["2026-08-30"][0] - d["2026-08-23"][0], d["2026-08-30"][1] - d["2026-08-23"][1]
    print(f"\nEW34 -> EW35 report-date flow: cases {c34} -> {c35} ({c35/c34-1:+.1%}), "
          f"deaths {d34} -> {d35} ({d35/d34-1:+.1%})")
    print("Retrospective check of the 2026-08-25 run: it extrapolated EW34 at 565 cases / "
          f"312 deaths from a 6-of-7-day anchor; realised {c34} / {d34} "
          f"(cases {565/c34-1:+.1%}, deaths {312/d34-1:+.1%}).")
    print("EW35 needs NO extrapolation: 7 of 7 days observed.\n")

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

    # ---- context: implied late counts -------------------------------------------
    # The published series is by REPORT date, so a week's reported total mixes onset
    # weeks.  Under exponential growth G of the true occurrence cohort,
    #   R_W = I_W * sum_k w_k / G^k ,  w_0 = 1-u0, w_k = l_k, plus a >+4wk tail.
    # R_W is the OBSERVED FULL-WEEK EW35 report-date total (516 cases / 270 deaths) -
    # for the first time in this series an observation, not an extrapolation.
    # G is the week-on-week growth of the TRUE occurrence cohort: the de-batched
    # report-date flow now runs 535 -> 579 -> 639 -> 561 -> 516 cases and
    # 239 -> 268 -> 364 -> 302 -> 270 deaths.  Last run set G in [0.78, 1.02] central
    # 0.88 and the realised ratios were 516/561 = 0.920 (cases) and 270/302 = 0.894
    # (deaths) - inside the interval and close to the centre, the first CORRECT
    # direction call of the series.  G central is therefore nudged to 0.91 with support
    # [0.80, 1.02], the top kept above 1 because the running-median bound doubled and
    # 30 Aug is a Sunday (Gunther et al. 2021's weekday effect).
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", 516.0, 0.25),
        ("DRC", "deaths", 270.0, 0.20),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.80, 0.91, 1.02):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"sum w_k/G^k={denom:.3f} -> implied true EW35 cohort {I_W:.0f}; "
                  f"in-week reported {w[0]*I_W:.0f}; late +1..+4 {sum(w[1:])*I_W:.0f}; "
                  f"residual at +4 {b['s4']['median']*I_W:.0f}")

    # ---- sensitivity -------------------------------------------------------------
    print("\n--- sensitivity (medians; one parameter block changed at a time) ---")
    variants = {
        "chosen": {},
        "harm. delay U(6,33) [last run]": {"a_h": 6, "b_h": 33},
        "harm. delay U(5,45)": {"a_h": 5, "b_h": 45},
        "harm. delay U(12,45)": {"a_h": 12, "b_h": 45},
        "q at last run's values": {"q": {"cases": (0.05, 0.18), "deaths": (0.09, 0.24)}},
        "q at the running-median bound":
            {"q": {"cases": (0.02, 0.16), "deaths": (0.02, 0.16)}},
        "m held at last run's values":
            {"m": {"cases": (4.6, 8.0), "deaths": (6.6, 11.0)}},
        "m slower (5.2-8.8 / 7.2-11.8)":
            {"m": {"cases": (5.2, 8.8), "deaths": (7.2, 11.8)}},
        "m faster (3.8-6.8 / 5.8-9.8)":
            {"m": {"cases": (3.8, 6.8), "deaths": (5.8, 9.8)}},
        "s at last run's values": {"s": {"cases": (0.66, 1.00), "deaths": (0.78, 1.10)}},
    }
    print(f"{'variant':34s} {'cases u0':>9s} {'cases s4':>9s} "
          f"{'deaths u0':>10s} {'deaths s4':>10s}")
    for name, mod in variants.items():
        p = {}
        for key, cfg in PARAMS.items():
            c = dict(cfg)
            for pk, pv in mod.items():
                if isinstance(pv, dict):
                    if key[1] in pv and key[0] == "DRC":
                        c[pk] = pv[key[1]]
                elif key[0] == "DRC":
                    c[pk] = pv
            p[key] = c
        RNG.bit_generator.state = np.random.default_rng(20260901).bit_generator.state
        sm = build(p)
        print(f"{name:34s} {sm['DRC|cases']['u0']['median']:9.3f} "
              f"{sm['DRC|cases']['s4']['median']:9.3f} "
              f"{sm['DRC|deaths']['u0']['median']:10.3f} "
              f"{sm['DRC|deaths']['s4']['median']:10.3f}")

    # ---- self-check --------------------------------------------------------------
    print("\n--- self-check ---")
    bad = 0
    with open(out_csv) as fh:
        got = list(csv.DictReader(fh))
    assert len(got) == 36, len(got)
    assert list(got[0].keys()) == hdr
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            sub = [r for r in got if r["country"] == country and r["metric"] == metric]
            assert len(sub) == 9, (country, metric, len(sub))
            u0 = float([r for r in sub
                        if r["quantity"] == "unreported_this_week"][0]["median"])
            lk = [float([r for r in sub if r["quantity"] == "late_report_fraction"
                         and r["horizon"] == f"+{k}"][0]["median"]) for k in range(1, 5)]
            sk = [float([r for r in sub if r["quantity"] == "still_unreported_fraction"
                         and r["horizon"] == f"+{k}"][0]["median"]) for k in range(1, 5)]
            r1 = abs(u0 - (sum(lk) + sk[-1]))
            r2 = max(abs(sk[k] - (u0 - sum(lk[:k + 1]))) for k in range(4))
            mono = all(sk[i] >= sk[i + 1] - 1e-9 for i in range(3))
            print(f"{country:7s} {metric:6s} u0={u0:.3f} sum(l)+s4={sum(lk)+sk[-1]:.3f} "
                  f"|res|={r1:.4f} recursion|res|={r2:.4f} nonincreasing={mono}")
            bad += (r1 > 5e-4) + (r2 > 5e-4) + (not mono)
    for r in got:
        v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
        if (not all(v[i] <= v[i + 1] + 1e-12 for i in range(4))
                or min(v) <= 0 or max(v) >= 1):
            print("ORDER/RANGE PROBLEM:", r)
            bad += 1
        if r["horizon"] == "0" and r["quantity"] != "unreported_this_week":
            print("HORIZON PROBLEM:", r); bad += 1
        if r["horizon"] != "0" and r["quantity"] == "unreported_this_week":
            print("HORIZON PROBLEM:", r); bad += 1
        if r["current_week_ending"] != CURRENT_WEEK_ENDING or \
                r["horizon_week_ending"] != HORIZON_WEEK_ENDING[abs(int(r["horizon"]))]:
            print("DATE PROBLEM:", r); bad += 1
    print("problems:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
