#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-08-25
current_week_ending : 2026-08-23  (ISO/epi week 34, Mon 17 Aug - Sun 23 Aug 2026)
anchor (DRC)        : 2026-08-22  (INSP SitRep N-0100 for the reporting day of 22 Aug 2026,
                      published 23 Aug; last row of
                      data/processed/DRC_numerical_data_daily.csv.  EW34 is therefore
                      6 of 7 days observed (17-22 Aug) - the same convention as the
                      2026-08-18 run.  See reasoning/2026-08-25_future-underreporting-full.md
                      sec. 2.1 for the three repairs applied to the raw CSV.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 28 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW34 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW34 cohort present in EW34's report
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
PLOS Comput Biol 19:e1011394).  DRC and Uganda publish report-date cumulative counts and
no public reporting triangle, so the delay PMF is specified parametrically from (a) in-repo
evidence on this outbreak's pipeline and its documented retrospective revisions and (b)
published EVD / nowcasting delay benchmarks, then propagated by Monte Carlo over parameter
uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW34,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static for 28 days)

Present in EW34's report iff j + D <= 6 (the report of Sun 23 Aug).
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

RNG = np.random.default_rng(20260825)
NDRAW = 200_000

FORECAST_DATE = "2026-08-25"
CURRENT_WEEK_ENDING = "2026-08-23"
HORIZON_WEEK_ENDING = {
    0: "2026-08-23",
    1: "2026-08-30",
    2: "2026-09-06",
    3: "2026-09-13",
    4: "2026-09-20",
}
ANCHOR = {"DRC": "2026-08-22", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# The corrected DRC national daily series (report date -> cumulative confirmed
# cases / confirmed deaths).  Every value traces to an in-repo file; the three
# repairs applied to data/processed/DRC_numerical_data_daily.csv are documented in
# reasoning/2026-08-25_future-underreporting-full.md sec. 2.1:
#   (1) the rows 2026-08-12/13/14/18/21 have deaths and "recovered" transposed by the
#       scraper (metadata insp_gap_fallbacks); the death series is read from the
#       "recovered" column for those dates (2 184 / 2 214 / 2 272 / 2 476 / 2 606),
#       which interpolates monotonically between 2 128 (11 Aug) and 2 642 (22 Aug);
#   (2) 2026-08-16 carries no death value; WHO's weekly External Situation Report 14
#       (data as of 16 Aug 2026, spread_summary.json) supplies 2 378 - the MORE
#       AUTHORITATIVE source on a matching date;
#   (3) 2026-08-22 carries no CASE value (the fallback scraped 2 642 = deaths into the
#       case column and 1 200 = recovered); the case cumulative is reconstructed as
#       5 458 (21 Aug) + 55 new confirmations announced by INSP SitRep N-0100
#       (spread_summary.json) = 5 513.
# Older-block repairs (05, 06, 07, 08 Aug) are carried over unchanged from the
# 2026-08-18 run.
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
    ("2026-08-20", 5375, 2557), ("2026-08-21", 5458, 2606), ("2026-08-22", 5513, 2642),
]

# Documented retrospective (batch / harmonisation) movement inside each epi week, from
# data/context-summaries/context_summary.json and data/spread-summaries/spread_summary.json.
# EW30 is WHO ESR 11's authoritative decomposition (272 cases / 174 deaths of the 839/470).
DOC_BATCH = {  # week label -> (cases, deaths)
    "EW30": (272, 174), "EW31": (5, 31), "EW32": (0, 36), "EW33": (1, 3), "EW34": (1, 0),
}


def weekly_table():
    """Report-date weekly increments and the Nowcast-It running-median batch bound."""
    d = {k: (c, dd) for k, c, dd in SERIES}
    weeks = [("EW30", "2026-07-19", "2026-07-26", 7), ("EW31", "2026-07-26", "2026-08-02", 7),
             ("EW32", "2026-08-02", "2026-08-09", 7), ("EW33", "2026-08-09", "2026-08-16", 7),
             ("EW34", "2026-08-16", "2026-08-22", 6)]
    rows = []
    for lbl, a, b, nd in weeks:
        dc, dd = d[b][0] - d[a][0], d[b][1] - d[a][1]
        bc, bd = DOC_BATCH[lbl]
        rows.append((lbl, nd, dc, dd, bc, bd, bc / dc, bd / dd))
    return rows


def running_median_excess(col):
    """Nowcast-It surge rule: replace a spike by the running median of the previous three
    data points; the excess is an UPPER BOUND on the batch share of the week."""
    daily = []
    prev = None
    for dt, c, dd in SERIES:
        if prev is not None and dt >= "2026-08-14":
            daily.append((dt, c - prev[0], dd - prev[1]))
        prev = (c, dd)
    exc = []
    for i in range(3, len(daily)):
        window = [daily[i - k][col] for k in (3, 2, 1)]
        exc.append(max(0, daily[i][col] - st.median(window)))
    return exc, sum(exc)


# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-08-25_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          HELD UNCHANGED for DRC on both metrics, for the first time in four runs.  The
#          epicentre indicators are FLAT for a third week: investigation of validated
#          suspected cases averaged 89.3% across EW34 (73.9% on 17 Aug - the weakest day of
#          the whole period - then 99.7%, 79.4%, 100%, 93.4%) against 89.0% across EW33;
#          contact follow-up averaged 84.1% (84.1 / 84.0 / 82.9 / 85.5 / 84.4 / 83.4 on
#          17-22 Aug) against 83.8% in EW33; national laboratory throughput ran ~420-490
#          samples/day (17 Aug Ituri 287 + North Kivu 192; 18 Aug 307 + 101 + 15 + 2;
#          19 Aug 265 + 127 + 30; 20 Aug 344 + 117 + 16) against 376-516 in EW33.  The
#          2026-08-18 run reversed its m call for the second consecutive week and concluded
#          that "the intervals, not the point, carry the information"; EW34 supplies no
#          directional signal strong enough to move it again.  Charniga et al. 2024 also
#          warn that in a DECREASING phase long delays are over-represented in recent data,
#          so the 22 Aug slowdown must NOT be read as a lengthening of the delay.
# s      : lognormal sigma.  NARROWED slightly for both metrics (cases 0.68-1.02 ->
#          0.66-1.00, deaths 0.80-1.12 -> 0.78-1.10) because the extreme province-level
#          bimodality of EW33 has PARTLY resolved: Tshopo, which transmitted no alert data
#          at all on 13-15 Aug, reported again on 17 Aug (49 alerts) and 18 Aug (111) and
#          held contact follow-up at 100% on 17, 19, 20 and 22 Aug; Bas-Uele, which had
#          never transmitted since becoming affected on 12 Aug, now files alerts daily and
#          lifted contact follow-up from 18.6% to 51-60%; South Kivu resumed on 17 Aug;
#          point-of-entry activation recovered from 76.7% (17 Aug) to 92.1 / 98.7 / ~100 /
#          98.1% (18-21 Aug).  Only slightly, because NEW partial reporting appeared inside
#          the epicentre on the anchor day (see p_perm) and Haut-Uele lost five points of
#          control to a pay strike on 22 Aug.
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  CUT AGAIN (cases 0.07-0.22 -> 0.05-0.18; deaths 0.11-0.28 ->
#          0.09-0.24).  EW34's ONLY documented retrospective movement is the 19 Aug
#          harmonisation with Tshopo province, which added ONE retrospective case (the
#          province 14 -> 15, Makiso-Kisangani 5 -> 6) - a batch share of 1/492 = 0.002 for
#          cases and 0/264 = 0.000 for deaths.  Pooled EW31-34: 7/2 251 = 0.003 (cases) and
#          70/1 205 = 0.058 (deaths).  The Nowcast-It running-median UPPER BOUND collapsed
#          from 0.113 / 0.096 in EW33 to 0.041 / 0.042 in EW34.  Upper limits kept well
#          above zero because the lumpy channel is now 31 days past the last full
#          harmonisation (22 Jul) against an observed 17-19-day cadence, and because Ituri's
#          "to be allocated" treatment-centre deaths grew 130 (15 Aug) -> 187 (19) -> 206
#          (20) -> 223 (21) -> 233 (22), a widening database divergence.
# a_h,b_h: support of the harmonisation-channel delay, days.  Shifted marginally earlier
#          again (7-34 -> 6-33): 31 days have now elapsed since the 22 Jul dump (cases
#          2 536 -> 2 905, deaths 1 033 -> 1 269).  Kept wide because the alternative
#          reading - the mechanism permanently replaced by small labelled reconciliations
#          (25 Jul Wamba +1, 26 Jul Katwa -2 deaths, 27 Jul North Kivu +11 deaths, 30 Jul
#          Haut-Uele +7 deaths, 2 Aug North Kivu +9 / Haut-Uele +4 deaths, 12 Aug Haut-Uele
#          -2 cases / +3 deaths, 15 Aug Makiso +1 case, 19 Aug Tshopo +1 case) - is live.
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/, which is an OUTBREAK-CUMULATIVE quantity and must not
#          be differenced against s4).  DRC cases narrowed 0.14-0.40 -> 0.13-0.38: Ituri's
#          test positivity FELL from 30.9% (15 Aug) to 18.1% (17), 26.7% (18), 21.1% (19)
#          and 18.3% (20) on stable-to-rising throughput - the first time in this outbreak
#          the epicentre denominator has visibly caught up with incidence - and three
#          previously dark provinces resumed transmission.  Against that, Ituri opened only
#          21 of 97 infection-prevention rings (21.6%) on 16 Aug with a stockout at Mandima
#          again limiting ring opening on 22 Aug; Africa CDC puts actual contact tracing at
#          17.7-26.5% of the expected level (~8 contacts listed per case against a target of
#          40-60); and positivity in the NEWEST foci is extreme (Haut-Uele 53.3% on 18 Aug,
#          Bas-Uele 50.0%).  DRC deaths narrowed only 0.09-0.30 -> 0.09-0.29: WHO's report
#          of 16 Aug puts community deaths at ~60% of all confirmed deaths over the previous
#          six weeks (~162 community against ~98 treatment-facility deaths per week), and
#          families are now formally refusing post-mortem swabs on bodies held in morgues.
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-14 -> 0-17 because the
#          dashboard's as-of date is still 2026-07-28, "Updated 28 days ago").  Uganda's m
#          is HELD: WHO's report of 16 Aug records 31 days since the last patient's
#          discharge with all contacts through follow-up, and detection capability is
#          documented as maintained (Ugandan team on the Kitatumba case-management
#          evaluation 16-18 Aug; the Bangui cross-border framework of 14-15 Aug).
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.6, 8.0), s=(0.66, 1.00), q=(0.05, 0.18), a_h=6, b_h=33, p_perm=(0.13, 0.38)
    ),
    ("DRC", "deaths"): dict(
        m=(6.6, 11.0), s=(0.78, 1.10), q=(0.09, 0.24), a_h=6, b_h=33, p_perm=(0.09, 0.29)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 16.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 17.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 18.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 17.0)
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
    print("--- report-date weekly increments (corrected series) ---")
    print(f"{'week':6s} {'days':>4s} {'dcases':>7s} {'ddeaths':>8s} "
          f"{'batch_c':>8s} {'batch_d':>8s} {'share_c':>8s} {'share_d':>8s}")
    for lbl, nd, dc, dd, bc, bd, sc, sd in weekly_table():
        print(f"{lbl:6s} {nd:4d} {dc:7d} {dd:8d} {bc:8d} {bd:8d} {sc:8.3f} {sd:8.3f}")
    exc_c, sum_c = running_median_excess(1)
    exc_d, sum_d = running_median_excess(2)
    print(f"\nNowcast-It running-median upper bound on EW34's batch share:")
    print(f"  cases  excesses {exc_c} sum {sum_c} share {sum_c/492:.3f}")
    print(f"  deaths excesses {exc_d} sum {sum_d} share {sum_d/264:.3f}")
    # Sunday (the unobserved 7th day of EW34) share of the three preceding full weeks
    d = {k: (c, dd) for k, c, dd in SERIES}
    sun = [((d[b][0] - d[a][0]) / (d[wb][0] - d[wa][0]),
            (d[b][1] - d[a][1]) / (d[wb][1] - d[wa][1]))
           for a, b, wa, wb in [("2026-08-01", "2026-08-02", "2026-07-26", "2026-08-02"),
                                ("2026-08-08", "2026-08-09", "2026-08-02", "2026-08-09"),
                                ("2026-08-15", "2026-08-16", "2026-08-09", "2026-08-16")]]
    mc, md = st.mean(x for x, _ in sun), st.mean(y for _, y in sun)
    print(f"\nSunday share of a full week: cases {mc:.3f}, deaths {md:.3f}")
    print(f"EW34 full-week estimate: cases {492*7/6:.0f} (x7/6) / {492/(1-mc):.0f} "
          f"(Sunday-adjusted) -> 565 used;  deaths {264*7/6:.0f} / {264/(1-md):.0f} "
          f"-> 312 used")
    print(f"EW33 -> EW34 report-date flow: cases 640 -> 565 ({565/640-1:+.1%}), "
          f"deaths 367 -> 312 ({312/367-1:+.1%})\n")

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
    # R_W is the OBSERVED full-week EW34 report-date total (565 cases / 312 deaths;
    # 492 / 264 over the six observed days, completed with the mean Sunday share of the
    # three preceding full weeks and cross-checked by x7/6).  G is the week-on-week
    # growth of the TRUE occurrence cohort: the de-batched report-date flow now runs
    # 535 -> 579 -> 639 -> 564 cases and 239 -> 268 -> 364 -> 312 deaths, i.e. EW34
    # turned DOWN by 12% (cases) and 15% (deaths), so G central falls 1.10 -> 0.88.
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", 565.0, 0.255),
        ("DRC", "deaths", 312.0, 0.19),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.78, 0.88, 1.02):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"sum w_k/G^k={denom:.3f} -> implied true EW34 cohort {I_W:.0f}; "
                  f"in-week reported {w[0]*I_W:.0f}; late +1..+4 {sum(w[1:])*I_W:.0f}; "
                  f"residual at +4 {b['s4']['median']*I_W:.0f}")

    # ---- sensitivity -------------------------------------------------------------
    print("\n--- sensitivity (medians; one parameter block changed at a time) ---")
    variants = {
        "chosen": {},
        "harm. delay U(5,42)": {"a_h": 5, "b_h": 42},
        "harm. delay U(7,34) [last run]": {"a_h": 7, "b_h": 34},
        "harm. delay U(12,45)": {"a_h": 12, "b_h": 45},
        "q at last run's values": {"q": {"cases": (0.07, 0.22), "deaths": (0.11, 0.28)}},
        "q lower (0.02-0.12 / 0.05-0.18)":
            {"q": {"cases": (0.02, 0.12), "deaths": (0.05, 0.18)}},
        "m slower (5.2-8.8 / 7.2-11.8)":
            {"m": {"cases": (5.2, 8.8), "deaths": (7.2, 11.8)}},
        "m faster (4.0-7.0 / 6.0-10.0)":
            {"m": {"cases": (4.0, 7.0), "deaths": (6.0, 10.0)}},
        "s at last run's values": {"s": {"cases": (0.68, 1.02), "deaths": (0.80, 1.12)}},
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
        RNG.bit_generator.state = np.random.default_rng(20260825).bit_generator.state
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
