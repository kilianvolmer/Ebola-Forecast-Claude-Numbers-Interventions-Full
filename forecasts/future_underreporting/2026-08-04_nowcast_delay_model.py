#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo (and cross-border Uganda).

forecast_date       : 2026-08-04
current_week_ending : 2026-08-02  (ISO/epi week 31, Mon 27 Jul - Sun 2 Aug 2026)
anchor (DRC)        : 2026-08-02  (INSP SitRep n.80, last numeric point of
                      data/processed/DRC_numerical_data_daily.csv)
anchor (Uganda)     : 2026-07-28  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date)

WHAT IS ESTIMATED
-----------------
Recoverable reporting delay (backfill) for the EW31 occurrence cohort:
  unreported_this_week      = 1 - share of the true EW31 cohort present in EW31's report
  late_report_fraction  +k  = INCREMENTAL share arriving as late reports in week +k
  still_unreported      +k  = CUMULATIVE share still missing at the end of week +k
This is NOT a four-week count forecast and is distinct from the separately estimated
permanent undercount; still_unreported at +4 is the only bridge between the two.

METHOD
------
Occurrence-date nowcasting: rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (Nowcast-It, medRxiv 2025.08.19.25333998 / PMC12737790;
baselinenowcast, epinowcast.org 2025-08-17).  DRC/Uganda publish report-date cumulative
counts and no public reporting triangle, so the delay PMF is specified parametrically
from (a) in-repo evidence on this outbreak's pipeline and its retrospective revisions and
(b) published EVD reporting-delay benchmarks, then propagated by Monte Carlo over
parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of EW31,
uniform within the week):

    with prob p_perm            -> never reported (permanent undercount; NOT the target,
                                   enters only through the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q)  -> routine pipeline, D ~ Lognormal(median m, sigma s) days
    with prob (1-p_perm)*q      -> "database-harmonisation / batch channel": the event
                                   enters national totals only when a provincial database
                                   is consolidated, D ~ Uniform(a_h, b_h) days
    Uganda only: D += Uniform(*pub)  -> dashboard publication cadence (now weekly)

Present in EW31's report iff j + D <= 6 (the report of Sun 2 Aug).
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

RNG = np.random.default_rng(20260804)
NDRAW = 200_000

FORECAST_DATE = "2026-08-04"
CURRENT_WEEK_ENDING = "2026-08-02"
HORIZON_WEEK_ENDING = {
    0: "2026-08-02",
    1: "2026-08-09",
    2: "2026-08-16",
    3: "2026-08-23",
    4: "2026-08-30",
}
ANCHOR = {"DRC": "2026-08-02", "Uganda": "2026-07-28"}

# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in
# reasoning/2026-08-04_future-underreporting-full.md (section 4).
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days
# s      : lognormal sigma of that delay
# q      : share of the cohort reaching national totals only via database harmonisation
#          (batch reporting), calibrated on WHO ESR 11's authoritative statement that
#          272 of the 839 EW30 cases and 174 of the 470 EW30 deaths were identified
#          through retrospective data reconciliation, plus the EW31 retrospective
#          death attachments (+11 27 Jul, +7 30 Jul, +9 NK and +4 HU 2 Aug)
# a_h,b_h: support of the harmonisation-channel delay, days
# p_perm : share never reported (permanent undercount; separately estimated elsewhere)
# pub    : extra publication-cadence lag (Uganda dashboard, now weekly)
PARAMS = {
    ("DRC", "cases"): dict(
        m=(4.5, 8.0), s=(0.65, 0.95), q=(0.12, 0.26), a_h=10, b_h=38, p_perm=(0.15, 0.42)
    ),
    ("DRC", "deaths"): dict(
        m=(6.5, 11.0), s=(0.75, 1.05), q=(0.16, 0.32), a_h=10, b_h=38, p_perm=(0.09, 0.30)
    ),
    ("Uganda", "cases"): dict(
        m=(5.0, 13.0), s=(0.60, 1.00), q=(0.01, 0.05), a_h=10, b_h=30,
        p_perm=(0.05, 0.22), pub=(0.0, 7.0)
    ),
    ("Uganda", "deaths"): dict(
        m=(7.0, 15.5), s=(0.65, 1.05), q=(0.02, 0.06), a_h=10, b_h=30,
        p_perm=(0.03, 0.15), pub=(0.0, 7.0)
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
    # EW30 report-date increment 19->26 Jul = +839 cases / +470 deaths (INSP daily
    # series; identical to WHO ESR 11).  WHO attributes 272 cases / 174 deaths of that
    # to retrospective data reconciliation -> routine-channel weekly flow 567 / 296.
    # EW31 (26 Jul -> 2 Aug) = +540 cases / +270 deaths with essentially NO batch
    # component for cases (documented retrospective additions +5) and ~24-31
    # retrospective deaths -> routine-channel weekly flow ~535 cases / ~241 deaths.
    # Steady-state weekly reports R = routine_flow / (1-q_central).
    # The sum must run over ALL delays, so the >+4-week tail
    # (1-p_perm) - sum_{k<=4} w_k is added at an effective lag of 5.5 weeks.
    print("\n--- implied counts (context only) ---")
    for country, metric, routine_flow, q_c, p_perm_c in [
        ("DRC", "cases", 551.0, 0.19, 0.285),    # mean of 567 (EW30) and 535 (EW31)
        ("DRC", "deaths", 268.0, 0.24, 0.195),   # mean of 296 (EW30) and 241 (EW31)
    ]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        tail = max(0.0, (1.0 - p_perm_c) - sum(w))
        R_W = routine_flow / (1.0 - q_c)
        for G in (0.90, 1.00, 1.15):
            denom = sum(wk / G ** k for k, wk in enumerate(w)) + tail / G ** 5.5
            I_W = R_W / denom
            print(f"{country} {metric}: routine flow {routine_flow:.0f}/wk, "
                  f"steady-state weekly reports {R_W:.0f}, G={G:.2f}, tail={tail:.3f}, "
                  f"sum w_k/G^k={denom:.3f} -> implied true EW31 cohort {I_W:.0f}; "
                  f"in-week reported {w[0]*I_W:.0f}; late +1..+4 {sum(w[1:])*I_W:.0f}; "
                  f"residual at +4 {b['s4']['median']*I_W:.0f}")


if __name__ == "__main__":
    main()
