#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-08-18
current_week_ending : 2026-08-16  (ISO/epi week 33, Mon 10 Aug - Sun 16 Aug 2026)
anchor (DRC)        : 2026-08-15  (last numeric row of
                      data/processed/DRC_numerical_data_daily.csv, 4 945 confirmed cases /
                      2 325 confirmed deaths, INSP SitRep N-093 for the reporting day of
                      15 Aug 2026 - published 16 Aug.  The row LABEL equals the data date
                      this run: the spread summary attaches SitRep numbers to reporting
                      days (N-090 = 12 Aug ... N-093 = 15 Aug) and the daily provincial
                      confirmations reconcile EXACTLY with the cumulative differences
                      (12 Aug Ituri 67 + NK 25 + Haut-Uele 6 + Tshopo 1 + Bas-Uele 1 = 100
                      vs +99 cumulative; 13 Aug 41+16+4+1 = 62 vs +62; 14 Aug 85+19+12 =
                      116 vs +116).  See reasoning/2026-08-18_future-underreporting-full.md
                      sec. 2.1 for the two repairs applied to the raw CSV.)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 21 days ago" - the dashboard has NOT
                      refreshed since the outbreak was declared over on 28 Jul 2026)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW33 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW33 cohort present in EW33's report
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

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW33,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (static for 21 days)

Present in EW33's report iff j + D <= 6 (the report of Sun 16 Aug).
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
import sys

import numpy as np

RNG = np.random.default_rng(20260818)
NDRAW = 200_000

FORECAST_DATE = "2026-08-18"
CURRENT_WEEK_ENDING = "2026-08-16"
HORIZON_WEEK_ENDING = {
    0: "2026-08-16",
    1: "2026-08-23",
    2: "2026-08-30",
    3: "2026-09-06",
    4: "2026-09-13",
}
ANCHOR = {"DRC": "2026-08-15", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-08-18_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC cases moved DOWN vs the 2026-08-11 run (5.0-8.5 -> 4.6-8.0): inside EW33 the
#          EPICENTRE pipeline recovered sharply.  Investigation of validated suspects ran
#          100% (8, 9 Aug), 99.7% (11 Aug), 87.2% (12), 94.5% (13), 82.9% (14) and 80.5%
#          (15) against EW32's 68.8% low and INSP's own 27.8% figure of 6 Aug; alert
#          verification 90.7-97.1%; national laboratory throughput rose to 376 (10 Aug),
#          516 (11 Aug) and ~515 (15 Aug) samples/day from 326-405 in EW32; contact
#          follow-up rose to 84.2 / 82.6 / 83.2 / 85.3% (12-15 Aug) on a denominator that
#          itself grew from 17 141 to 24 383; and the coordination pillar relaunched the
#          previously silent health zones of Damas and Kambala for regular data
#          transmission (14 Aug).  Ituri + North Kivu are ~93% of the cohort, so the
#          epicentre dominates m.
#          DRC deaths moved DOWN (7.0-11.5 -> 6.6-11.0): the community share of confirmed
#          deaths fell to 52.8% (12 Aug), 46.7% (13), 65.5% (14) and 62.3% (15) - mean
#          58.2% - from 67-71% in EW32, so a slightly larger share of deaths is ascertained
#          inside treatment centres, where reporting is next-day.  WHO ESR 12's median
#          onset-to-death of 8 days still floors the community component.
# s      : lognormal sigma.  WIDENED for both metrics: the system is now sharply BIMODAL -
#          a fast epicentre against a dark periphery (Tshopo transmitted no alert data at
#          all on 13, 14 and 15 Aug and "remains non-reporting"; Bas-Uele became the sixth
#          affected province on 12 Aug and has transmitted no surveillance data since;
#          Haut-Uele sent nothing on 10 Aug, its alerts collapsed to 26 -> 5 -> 31 -> 7 on
#          12-15 Aug, four of its health zones did not report on 15 Aug and a strike over
#          non-payment deprived six of its points of control of reporting).  Deaths wider
#          still: ETC deaths report next day, community deaths need onset->death->
#          post-mortem swab->laboratory->consolidation (cf. Carvalho et al. 2021: only
#          17.8% of COVID-19 deaths reported same/next day, 40.5% more than 30 days late).
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  Calibrated on WHO ESR 11's authoritative 272/839 cases and
#          174/470 deaths for EW30; EW31's documented +5 cases / +31 deaths (WHO ESR 12
#          confirms "the absence of the large retrospective data reconciliation"); EW32's
#          ~0 cases (a net -14 restatement) and ~36 deaths (+15 on 8 Aug, up to +21 on
#          6 Aug); and EW33's documented -1 net case with +3 deaths (the 12 Aug
#          harmonisation of Haut-Uele's cumulative with the provincial management team),
#          plus the 15 Aug backfill of a single Makiso-Kisangani case omitted from
#          SitRep 092 and an unexplained +1 at Mangobo.  Pooled EW30-33: 279/2 522 = 0.111
#          (cases) and 244/1 358 = 0.180 (deaths); EW31-33 alone 0.004 and 0.079.  Both cut
#          again: the lumpy channel has now been dry for FOUR consecutive weeks and the
#          mechanism has visibly shifted to continuous piecemeal reconciliation.
# a_h,b_h: support of the harmonisation-channel delay, days.  Shifted EARLIER again
#          (8-36 -> 7-34): the last full provincial harmonisation was 22 Jul, i.e. 24 days
#          before the anchor and 25 before the week-ending, against an observed cadence of
#          17-19 days (16 Jun -> ~5 Jul -> 22 Jul).  Kept WIDE because the alternative
#          reading - that the mechanism has permanently changed to small continuous
#          reconciliations - is also live.
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/ - the SAME-DAY 2026-08-18 run, same anchor 2026-08-15,
#          gives DRC cases 0.392 and deaths 0.202 as OUTBREAK-CUMULATIVE undercounts, which
#          are NOT current-week figures and must not be differenced against s4).  Narrowed
#          marginally: Ituri's laboratory positivity is still RISING on rising throughput
#          (20.8% on 6 Aug, 26.0% on 8 Aug, 30.9% on 15 Aug), Ituri opened only 19 of 143,
#          23 of 115 and 21 of 171 infection-prevention rings on 12, 14 and 15 Aug with
#          "addresses that could not be found" among the reasons, and Bas-Uele's index case
#          had an estimated onset of 1 Aug and was confirmed only post-mortem on 12 Aug.
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-10 -> 0-14 because
#          the dashboard's as-of date is still 2026-07-28, "Updated 21 days ago").
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.6, 8.0), s=(0.68, 1.02), q=(0.07, 0.22), a_h=7, b_h=34, p_perm=(0.14, 0.40)
    ),
    ("DRC", "deaths"): dict(
        m=(6.6, 11.0), s=(0.80, 1.12), q=(0.11, 0.28), a_h=7, b_h=34, p_perm=(0.09, 0.30)
    ),
    ("Uganda", "cases"): dict(
        m=(6.5, 16.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 14.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.5, 18.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 14.0)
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
    # Report-date weekly increments from the corrected daily series (sec. 3.1):
    #   EW30 (19->26 Jul) +839 cases / +470 deaths; WHO ESR 11 attributes 272 / 174 to
    #     retrospective reconciliation -> routine flow 567 / 296
    #   EW31 (26 Jul->2 Aug) +540 / +270; documented batch +5 / +31 -> 535 / 239
    #   EW32 (2->9 Aug)      +579 / +304; documented batch ~0 / ~36 -> 579 / 268
    #   EW33 (9->15 Aug, 6 of 7 days) +564 / +314 -> full week 658 / 366; documented
    #     batch -1 net case (Haut-Uele harmonisation) and +3 deaths -> 656 / 362
    # UNLIKE the 2026-08-11 run, R_W is taken as the OBSERVED full-week EW33 report-date
    # total (658 / 366) rather than a q-inflated steady state: the batch channel has been
    # dry for four consecutive weeks and inflating by 1/(1-q) over-predicted report volume
    # by 19-43% last run.  If a dump does fire inside +1..+2 it adds on top of this.
    print("\n--- implied counts (context only, NOT a count forecast) ---")
    for country, metric, R_W, p_perm_c in [
        ("DRC", "cases", 658.0, 0.27),
        ("DRC", "deaths", 366.0, 0.195),
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        for G in (0.98, 1.10, 1.22):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: R_W={R_W:.0f}/wk, G={G:.2f}, tail={tail:.3f}, "
                  f"sum w_k/G^k={denom:.3f} -> implied true EW33 cohort {I_W:.0f}; "
                  f"in-week reported {w[0]*I_W:.0f}; late +1..+4 {sum(w[1:])*I_W:.0f}; "
                  f"residual at +4 {b['s4']['median']*I_W:.0f}")

    # ---- sensitivity -------------------------------------------------------------
    print("\n--- sensitivity (medians; one parameter block changed at a time) ---")
    variants = {
        "chosen": {},
        "harm. delay U(6,42)": {"a_h": 6, "b_h": 42},
        "harm. delay U(8,36) [last run]": {"a_h": 8, "b_h": 36},
        "harm. delay U(12,45)": {"a_h": 12, "b_h": 45},
        "q at last run's values": {"q": {"cases": (0.10, 0.26), "deaths": (0.15, 0.32)}},
        "q lower (0.04-0.16 / 0.07-0.22)":
            {"q": {"cases": (0.04, 0.16), "deaths": (0.07, 0.22)}},
        "m at last run's values": {"m": {"cases": (5.0, 8.5), "deaths": (7.0, 11.5)}},
        "m faster (4.0-7.0 / 6.0-10.0)":
            {"m": {"cases": (4.0, 7.0), "deaths": (6.0, 10.0)}},
        "s narrower (0.65-0.95 / 0.75-1.05)":
            {"s": {"cases": (0.65, 0.95), "deaths": (0.75, 1.05)}},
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
        RNG.bit_generator.state = np.random.default_rng(20260818).bit_generator.state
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
    print("problems:", bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
