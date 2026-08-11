#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-08-11
current_week_ending : 2026-08-09  (ISO/epi week 32, Mon 3 Aug - Sun 9 Aug 2026)
anchor (DRC)        : 2026-08-07  (last numeric row of
                      data/processed/DRC_numerical_data_daily.csv is LABELLED 2026-08-08 and
                      carries 4 209 confirmed cases / 1 916 confirmed deaths, but the data
                      are those of 7 Aug published on 8 Aug: 3 973 (4 Aug) + 80 + 67 + 89
                      = 4 209 from the published daily confirmations of 5, 6 and 7 Aug, and
                      report_history pairs date_report 2026-08-08 with the file
                      2026-08-07_INSP_report.pdf.  Same anchor as the same-day companion
                      permanent-undercount run forecasts/underreporting/2026-08-11_full.csv.
                      See reasoning/2026-08-11_future-underreporting-full.md sec. 2.1)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date; "Updated 10 days ago" - the dashboard has NOT
                      been refreshed since the outbreak was declared over on 28 Jul 2026)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW32 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW32 cohort present in EW32's report
  late_report_fraction  +k  = INCREMENTAL share arriving as late reports in week +k
  still_unreported      +k  = CUMULATIVE share still missing at the end of week +k
This is NOT a four-week count forecast and is distinct from the separately estimated
permanent undercount; still_unreported at +4 is the only bridge between the two.

METHOD
------
Occurrence-date nowcasting: rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (Nowcast-It, medRxiv 2025.08.19.25333998 / PMC12737790;
baselinenowcast / chain ladder, epinowcast.org 2025-08-17 after Wolffram et al. 2023,
PLOS Comput Biol 19:e1011394).  DRC/Uganda publish report-date cumulative counts and no
public reporting triangle, so the delay PMF is specified parametrically from (a) in-repo
evidence on this outbreak's pipeline and its retrospective revisions and (b) published
EVD reporting-delay benchmarks, then propagated by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW32,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (now >= weekly and
                                   demonstrably stale for a closed outbreak)

Present in EW32's report iff j + D <= 6 (the report of Sun 9 Aug).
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
import math
import os
import numpy as np

RNG = np.random.default_rng(20260811)
NDRAW = 200_000

FORECAST_DATE = "2026-08-11"
CURRENT_WEEK_ENDING = "2026-08-09"
HORIZON_WEEK_ENDING = {
    0: "2026-08-09",
    1: "2026-08-16",
    2: "2026-08-23",
    3: "2026-08-30",
    4: "2026-09-06",
}
ANCHOR = {"DRC": "2026-08-07", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-08-11_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days.
#          DRC cases nudged UP vs the 2026-08-04 run (4.5-8.0 -> 5.0-8.5): the epicentre's
#          24-h alert investigation collapsed inside EW32 (Ituri 61.9% on 3 Aug, 49.0% on
#          4 Aug, 76.9% on 5 Aug; nationally only 305 of 443 validated suspects, 68.8%,
#          investigated on 7 Aug), Ituri's burial pillar reported from 10 of 29 health
#          zones (34%) on 7 Aug and North Kivu from 5 of 11, and Tshopo transmitted
#          nothing at all on 4 and 7 Aug - against continuing laboratory improvement
#          (Ituri 251-297 samples/day, national 360 on 6 Aug and 326 on 7 Aug, only 1-16
#          examinations pending anywhere).
#          DRC deaths nudged UP (6.5-11.0 -> 7.0-11.5): WHO ESR 12 (data 2 Aug) puts the
#          median symptom-onset-to-death interval at 8 days and 55.4% of confirmed deaths
#          outside treatment facilities; community deaths were 71.2% of 4 Aug's and 67.3%
#          of 5 Aug's confirmed deaths, so most death ascertainment waits on a post-mortem
#          swab that cannot precede the death itself.
# s      : lognormal sigma of that delay (deaths wider: ETC deaths report within a day,
#          community deaths take onset->death->swab->laboratory->consolidation).
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting).  Calibrated on WHO ESR 11's authoritative 272/839 cases and
#          174/470 deaths for EW30, on EW31's documented +5 cases / +31 deaths, and on
#          EW32's near-zero case batch (a NET -14 restatement of 4 Aug) with a
#          running-median death excess of ~14.  Pooled EW30-32: 277/1 786 = 0.155 (cases)
#          and 219/949 = 0.231 (deaths).  Slightly DOWN from the 2026-08-04 run because
#          the channel has now been dry for three consecutive weeks.
# a_h,b_h: support of the harmonisation-channel delay, days.  Shifted EARLIER
#          (10-38 -> 8-36): the last full provincial harmonisation was 22 Jul, the
#          observed cadence is ~2-2.5 weeks (16 Jun -> ~5 Jul -> 22 Jul), so the next one
#          is overdue and most likely lands inside the +1..+2 window.
# p_perm : share never reported (permanent undercount; separately estimated in
#          forecasts/underreporting/ - the same-day 2026-08-11 run, same 2026-08-07 anchor,
#          gives DRC cases 0.354 and deaths 0.186 as OUTBREAK-CUMULATIVE undercounts).
# pub    : extra publication-cadence lag (Uganda dashboard; widened 0-7 -> 0-10 because
#          the dashboard's as-of date is still 2026-07-28, "Updated 10 days ago").
PARAMS = {
    ("DRC", "cases"): dict(
        m=(5.0, 8.5), s=(0.65, 0.98), q=(0.10, 0.26), a_h=8, b_h=36, p_perm=(0.15, 0.42)
    ),
    ("DRC", "deaths"): dict(
        m=(7.0, 11.5), s=(0.78, 1.08), q=(0.15, 0.32), a_h=8, b_h=36, p_perm=(0.09, 0.31)
    ),
    ("Uganda", "cases"): dict(
        m=(6.0, 15.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 10.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(8.0, 17.0), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 10.0)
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


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    rows, summary = [], {}
    for (country, metric), cfg in PARAMS.items():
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
        for key, b in blk.items():
            for kk in ("median", "lo50", "hi50", "lo90", "hi90"):
                b[kk] = min(max(b[kk], 0.002), 0.998)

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
        summary[f"{country}|{metric}"] = {k: {kk: round(vv, 4) for kk, vv in v.items()}
                                          for k, v in blk.items()}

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
    print(json.dumps(summary, indent=1))

    # ---- context: implied late counts -------------------------------------------
    # The published series is by REPORT date, so a week's reported total mixes onset
    # weeks.  Under exponential growth G of the true occurrence cohort,
    #   R_W = I_W * sum_k w_k / G^k ,  w_0 = 1-u0, w_k = l_k.
    # Report-date weekly increments from data/processed/DRC_numerical_data_daily.csv:
    #   EW30 (19->26 Jul) +839 cases / +470 deaths; WHO ESR 11 attributes 272 / 174 to
    #     retrospective reconciliation -> routine flow 567 / 296
    #   EW31 (26 Jul->2 Aug) +540 / +270; documented batch +5 cases / +31 deaths
    #     (WHO ESR 12 confirms "the absence of the large retrospective data
    #     reconciliation") -> routine flow 535 / 239
    #   EW32 (2 Aug -> anchor) +407 / +209 over 5 of 7 days (3-7 Aug) -> full week 570
    #     cases / 293 deaths, or 475 / 244 if the anchor row's 2026-08-08 label is taken
    #     at face value; central 520 / 268.  Batch ~0 cases (a net -14 restatement of
    #     4 Aug) and ~14 deaths -> routine flow ~520 / ~254
    # Steady-state weekly reports R = mean routine flow / (1 - q_central); cross-checked
    # against the observed EW30-32 mean report-date totals (633 cases, 336 deaths).
    # The sum must run over ALL delays, so the >+4-week tail
    # (1-p_perm) - sum_{k<=4} w_k is added at an effective lag of 5.5 weeks.
    print("\n--- implied counts (context only) ---")
    for country, metric, routine_flow, q_c, p_perm_c in [
        ("DRC", "cases", 541.0, 0.18, 0.285),    # mean of 567, 535, 520
        ("DRC", "deaths", 263.0, 0.235, 0.200),  # mean of 296, 239, 254
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        R_W = routine_flow / (1.0 - q_c)
        for G in (0.85, 0.95, 1.10):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: routine flow {routine_flow:.0f}/wk, "
                  f"steady-state weekly reports {R_W:.0f}, G={G:.2f}, tail={tail:.3f}, "
                  f"sum w_k/G^k={denom:.3f} -> implied true EW32 cohort {I_W:.0f}; "
                  f"in-week reported {w[0]*I_W:.0f}; late +1..+4 {sum(w[1:])*I_W:.0f}; "
                  f"residual at +4 {b['s4']['median']*I_W:.0f}")

    # ---- self-check --------------------------------------------------------------
    print("\n--- self-check ---")
    bad = 0
    with open(out_csv) as fh:
        got = list(csv.DictReader(fh))
    assert len(got) == 36, len(got)
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            sub = [r for r in got if r["country"] == country and r["metric"] == metric]
            assert len(sub) == 9
            u0 = float([r for r in sub if r["quantity"] == "unreported_this_week"][0]["median"])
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
        if not all(v[i] <= v[i + 1] + 1e-12 for i in range(4)) or min(v) <= 0 or max(v) >= 1:
            print("ORDER/RANGE PROBLEM:", r); bad += 1
    print("problems:", bad)


if __name__ == "__main__":
    main()
