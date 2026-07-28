#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent epidemiological week of the
2026 Bundibugyo virus disease (BDBV) outbreak in DR Congo and Uganda.

forecast_date       : 2026-07-28
current_week_ending : 2026-07-26 (ISO/epi week Mon 20 Jul - Sun 26 Jul 2026)
anchor (DRC)        : 2026-07-25  (INSP SitRep n.72, last numeric point in
                      data/processed/DRC_numerical_data_daily.csv)
anchor (Uganda)     : 2026-07-21  (data/processed/uganda/numerical_data_uganda_metadata.json,
                      dashboard_as_of_date)

METHOD
------
Standard occurrence-date nowcasting: rows of the reporting triangle are indexed by the
reference (occurrence / onset) week, columns by reporting delay; the delay PMF is applied
to the right-truncated most recent row (Nowcast-It, medRxiv 2025.08.19.25333998 /
PMC12737790; baselinenowcast, epinowcast.org 2025-08-17).  Because DRC/Uganda publish
report-date cumulative counts rather than a public reporting triangle, the delay PMF is
specified parametrically from (a) in-repo evidence on this outbreak's pipeline and
retrospective revisions and (b) published EVD reporting-delay benchmarks, then propagated
by Monte Carlo over parameter uncertainty.

Delay model for one true case/death with occurrence day j (0=Mon .. 6=Sun of the
current week, uniform):

    with prob p_perm         -> never reported (permanent undercount; NOT the quantity
                                being estimated, only the >+4wk residual bridge)
    with prob (1-p_perm)*(1-q) -> routine pipeline delay D ~ Lognormal(median m, sigma s)
    with prob (1-p_perm)*q     -> "database-harmonisation channel": the case only enters
                                national totals when a provincial database is consolidated,
                                D ~ Uniform(a_h, b_h) days

Reported in the current week's report iff  j + D <= 6  (report of Sun 26 Jul).
Reported by the end of horizon week +k iff j + D <= 6 + 7k.

    unreported_this_week      u0    = 1 - (1-p_perm)*P(j+D <= 6)
    late_report_fraction +k   l_k   = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
    still_unreported     +k   s_k   = u0 - sum_{i<=k} l_i        (s_4 = residual)

All identities hold exactly within each Monte Carlo draw.
"""

import csv
import json
import math
import os
import numpy as np

RNG = np.random.default_rng(20260728)
NDRAW = 200_000

FORECAST_DATE = "2026-07-28"
CURRENT_WEEK_ENDING = "2026-07-26"
HORIZON_WEEK_ENDING = {
    0: "2026-07-26",
    1: "2026-08-02",
    2: "2026-08-09",
    3: "2026-08-16",
    4: "2026-08-23",
}
ANCHOR = {"DRC": "2026-07-25", "Uganda": "2026-07-21"}

# ----------------------------------------------------------------------------------
# Priors.  Every central value is justified in reasoning/2026-07-28_future-underreporting-full.md
# ----------------------------------------------------------------------------------
# m      : median of the routine-pipeline occurrence->national-report delay, days
# s      : lognormal sigma of that delay
# q      : share of the cohort that reaches national totals only via database
#          harmonisation (estimated from the 22 Jul 2026 INSP harmonisation dump)
# a_h,b_h: support of the harmonisation-channel delay, days
# p_perm : share never reported (permanent undercount; separately estimated elsewhere)
PARAMS = {
    ("DRC", "cases"): dict(
        m=(5.0, 9.0), s=(0.70, 1.00), q=(0.10, 0.22), a_h=14, b_h=42, p_perm=(0.08, 0.30)
    ),
    ("DRC", "deaths"): dict(
        m=(7.0, 11.5), s=(0.80, 1.10), q=(0.14, 0.28), a_h=14, b_h=42, p_perm=(0.10, 0.32)
    ),
    ("Uganda", "cases"): dict(
        m=(4.5, 12.0), s=(0.55, 0.95), q=(0.02, 0.07), a_h=12, b_h=35, p_perm=(0.03, 0.14),
        pub=(0.0, 3.0),
    ),
    ("Uganda", "deaths"): dict(
        m=(6.0, 13.5), s=(0.60, 1.00), q=(0.03, 0.09), a_h=12, b_h=35, p_perm=(0.04, 0.18),
        pub=(0.0, 3.0),
    ),
}


def draw_delays(cfg, n):
    """Draw n occurrence-to-national-report delays (days) and the p_perm for each draw."""
    m = RNG.uniform(*cfg["m"], size=n)
    s = RNG.uniform(*cfg["s"], size=n)
    q = RNG.uniform(*cfg["q"], size=n)
    p_perm = RNG.uniform(*cfg["p_perm"], size=n)

    is_harm = RNG.random(n) < q
    routine = np.exp(np.log(m) + s * RNG.standard_normal(n))
    harm = RNG.uniform(cfg["a_h"], cfg["b_h"], size=n)
    d = np.where(is_harm, harm, routine)
    if "pub" in cfg:  # additional publication-cadence lag (Uganda dashboard refresh)
        d = d + RNG.uniform(*cfg["pub"], size=n)
    j = RNG.integers(0, 7, size=n)  # occurrence day within the week, uniform Mon..Sun
    return j + d, p_perm


def quantities(cfg, n=NDRAW, nrep=400):
    """Monte Carlo over parameter uncertainty; each replicate = one parameter set."""
    out = {k: [] for k in ["u0", "l1", "l2", "l3", "l4", "s1", "s2", "s3", "s4"]}
    per = n // nrep
    for _ in range(nrep):
        # one parameter set per replicate -> parameter uncertainty drives the intervals.
        # "pub" is within-replicate day-to-day publication timing, so it is NOT collapsed.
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

        # --- enforce exact median coherence AT THE PUBLISHED PRECISION.  The identities
        #     hold per draw; componentwise medians drift by <1e-3 and 3-dp rounding adds
        #     up to 2.5e-3, so re-derive still_unreported from the ROUNDED medians of
        #     unreported_this_week and late_report_fraction. -------------------------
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

        def emit(quantity, horizon, b):
            rows.append(dict(
                forecast_date=FORECAST_DATE, anchor_date=ANCHOR[country],
                current_week_ending=CURRENT_WEEK_ENDING, country=country, metric=metric,
                quantity=quantity, horizon=horizon,
                horizon_week_ending=HORIZON_WEEK_ENDING[abs(int(horizon))],
                **{k: f"{max(0.0, min(1.0, b[k])):.3f}" for k in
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

    # ---- context: implied late counts under exponential growth -------------------
    # R_W (report-date weekly count) = I_W * sum_k w_k / G^k  with w_k the share of the
    # TRUE occurrence-week cohort reported in week k after occurrence.
    # EW30 report-date increments 19->25 Jul: +777 cases / +438 deaths over 6 days;
    # de-dumped (22 Jul excess 306 cases / 202 deaths removed) = 471 / 236 over 6 days
    # -> 7-day equivalents 550 cases / 275 deaths.
    for country, metric, R_W in [("DRC", "cases", 550.0), ("DRC", "deaths", 275.0)]:
        b = summary[f"{country}|{metric}"]
        w = [1 - b["u0"]["median"]] + [b[f"l{k}"]["median"] for k in range(1, 5)]
        for G in (1.10, 1.20, 1.30):
            denom = sum(wk / G ** k for k, wk in enumerate(w))
            I_W = R_W / denom
            print(f"{country} {metric}: de-dumped report-date wk total {R_W:.0f}/7d, "
                  f"G={G:.2f}, sum w_k/G^k={denom:.3f} -> implied true EW30 cohort "
                  f"{I_W:.0f}; in-week reported {w[0]*I_W:.0f}; late +1..+4 "
                  f"{sum(w[1:])*I_W:.0f}; residual at +4 {b['s4']['median']*I_W:.0f}")


if __name__ == "__main__":
    main()
