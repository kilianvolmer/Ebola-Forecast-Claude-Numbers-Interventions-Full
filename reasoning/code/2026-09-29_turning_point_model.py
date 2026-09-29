#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turning-point / regime-change model - 2026 Bundibugyo (BDBV) Ebola outbreak, DR Congo
forecast_date 2026-09-29 | information cutoff 2026-09-29 00:00 UTC

WHAT THIS PRODUCES
------------------
forecasts/turning_points/2026-09-29_full.csv : 40 rows
  (1 country) x (2 metrics: cases, deaths) x (5 events) x (4 horizons)

It estimates the probability that the SHAPE of the curve of *new* reported
confirmed cases / *new* confirmed deaths changes over the next four weeks.
It does not forecast counts.

METHOD (one sentence)
---------------------
A four-scenario Gaussian mixture on the *net* log change of the weekly reported
count between the anchor week and the horizon week, classified into four
mutually exclusive, exhaustive regimes by a nearest-centre rule around two
hypotheses ("the current decline continues" and "the curve has levelled off"),
with the decision band set by the measured week-over-week reporting noise of
this series and with explicit reporting-artifact shocks folded in.

Everything is closed form: no Monte Carlo, so the numbers are exactly
reproducible.  Every judgement call is a named constant in the PARAMETERS
block below, with the evidence for it in the comment.

DATA
----
Current-outbreak counts come ONLY from
    data/processed/DRC_numerical_data_daily.csv
(national cumulative confirmed cases / confirmed deaths, daily).
Provincial splits, laboratory samples-analysed / positives, bed occupancy and
the qualitative response state come from the in-repo summary JSONs and are used
to SET the scenario weights; they are recorded here as documented constants
(EVIDENCE block) rather than re-parsed, and every one of them is quoted with its
source and date in reasoning/2026-09-29_turning-point-forecast-full.md.

Web sources are used for METHOD AND PARAMETERS ONLY (generation interval,
growth-rate -> R inversion, sub-exponential growth, resurgence detectability).
No current-outbreak figure comes from the web.
"""

import csv
import datetime as dt
import math
import os

# --------------------------------------------------------------------------
# 0.  PATHS AND FRAME
# --------------------------------------------------------------------------

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts", "turning_points", "2026-09-29_full.csv")

FORECAST_DATE = dt.date(2026, 9, 29)          # pipeline runtime contract (Tuesday)
CUTOFF = dt.date(2026, 9, 29)                 # information cutoff 2026-09-29 00:00 UTC
COUNTRY = "DRC"

# The outbreak's weekly reporting week ends on Sunday (WHO external situation
# reports carry "data as of" 12 Jul / 9 Aug / 23 Aug / 6 Sep / 13 Sep / 20 Sep
# 2026, all Sundays).  The horizons are therefore the first four Sundays
# strictly after forecast_date.
HORIZON_DATES = [dt.date(2026, 10, 4), dt.date(2026, 10, 11),
                 dt.date(2026, 10, 18), dt.date(2026, 10, 25)]
HORIZON_LABELS = ["+1", "+2", "+3", "+4"]

EVENTS = ["continued_trend", "any_substantial_change",
          "plateau", "peak_decline", "reacceleration"]

# --------------------------------------------------------------------------
# 1.  PARAMETERS - every judgement call, named, with the evidence for it
# --------------------------------------------------------------------------

# --- 1.1  Generation interval (WEB, methods only) -------------------------
# WHO Ebola Response Team, NEJM 2014;371:1481-95: serial interval 15.3 +/- 9.3 d.
# Used only to convert a growth rate into an R proxy (Wallinga & Lipsitch,
# Proc R Soc B 2007;274:599-604,  R = (1 + r/b)^a for a Gamma generation
# interval with shape a and rate b).  The R proxy is reported as a diagnostic;
# it does not enter the probabilities.
GI_MEAN_DAYS = 15.3
GI_SD_DAYS = 9.3

# --- 1.2  Reference growth rate g0 (per week, natural log) ----------------
# g0 is "the regime that is running now", against which `continued_trend` is
# defined.  The curve turned recently (the prior round's Chow scan dated the
# break at 2026-09-02), so a long window understates the current decline and a
# two-week window over-fits two observations.  g0 is therefore the MOST RECENT
# week-over-week log ratio shrunk toward the 4-week log-linear weekly slope.
G0_SHRINK_TO_4WK = 0.25     # weight on the 4-week slope; 0.75 on the last WoW ratio

# Deaths are mechanically ~50% of cases with a short lag: the weekly
# deaths/cases ratio has been 0.469-0.511 for five consecutive weeks,
# sd(log ratio) = 0.042.  A deaths-only g0 is therefore dominated by the
# single-day death spike of 2026-09-26 (49 of the week's 202).  The deaths
# reference is a half-and-half blend of its own-series estimate and the cases
# estimate; the blend weight is the judgement call.
DEATHS_G0_COUPLING_TO_CASES = 0.50

# --- 1.3  Decision band k (sd of the week-over-week log ratio) ------------
# The band is the MEASURED week-to-week reporting noise of this series, so that
# ordinary noise cannot be classified as a regime change.  Estimated on the six
# most recent CLEAN weeks strictly before the anchor week (so the band cannot be
# inflated by the very move it must classify), excluding the 2026-07-22
# retrospective-harmonisation dump week and its mechanical rebound.
N_CLEAN_WEEKS_FOR_BAND = 6
EXCLUDED_WEEK_ENDS = [dt.date(2026, 7, 25), dt.date(2026, 8, 1)]  # dump + rebound
BAND_MARGIN = 0.010         # conservatism margin: only six clean weeks are available.
                            # It makes a regime change HARDER, not easier, to declare.
BAND_ROUND = 0.01           # k is rounded up to this grid after the margin

# --- 1.4  Scenario rate paths (weekly log growth, per week after anchor) ---
# Four exhaustive epidemiological scenarios for the *cases* curve.  Each is a
# piecewise-constant weekly log growth rate; weeks beyond the 4th repeat the 4th.
SCENARIOS = {
    # S1  CONTROL CONSOLIDATES.  The two-week decline is real and deepens.
    #     Evidence: national samples analysed/day 376 -> 414 (+10.1%) while
    #     positivity fell 17.9% -> 13.6% and confirmations fell 16.3%; Ituri
    #     (61% of the week's cases) 187 -> 209 swabs/day at positivity
    #     22.7% -> 16.5%; North Kivu 156 -> 176 swabs/day at 12.2% -> 9.8%;
    #     North Kivu standardised beds ~228 -> ~382 with occupancy
    #     95.6% -> 70.9%; Ituri bed occupancy 43.3% -> 37.9%; isolation census
    #     938 (14 Sep) -> 773 (26 Sep).
    "S1_control_consolidates": dict(rates=[-0.21, -0.21, -0.21, -0.21], weight=0.28, s=0.09),

    # S2  DECLINE CONTINUES BUT DECELERATES.  The aggregate keeps falling while
    #     residual foci close slowly.  Evidence: 57 locations still active and
    #     22 reporting a confirmed case on 26 Sep; contact follow-up sliding
    #     83.4% -> 79.2% -> 77.8% -> 74.7% (23-26 Sep); community deaths 32.2%
    #     of the week's confirmations.
    "S2_decline_decelerates": dict(rates=[-0.17, -0.10, -0.05, -0.02], weight=0.32, s=0.10),

    # S3  PLATEAU / STALL.  The decline stops within one to two weeks.
    #     Evidence: INSP 26 Sep records Ituri notifications +83.9% day-on-day,
    #     Mandima 25 vs 9 (+177.8%) holding 43.9% of the province's new
    #     confirmations and 74.1% of its community deaths; insecurity
    #     constraining safe burial in Mandima and 53.7% burial failure at
    #     Fataki; no vaccine lever (SAGE 19 Aug 2026: evidence insufficient for
    #     programmatic ERVEBO against BVD, efficacy unknown).
    "S3_plateau": dict(rates=[-0.12, -0.03, +0.01, +0.01], weight=0.25, s=0.11),

    # S4  RE-ACCELERATION.  A new focus takes the national curve back up, or a
    #     retrospective harmonisation dump does.  Evidence: 63 of 167 health
    #     zones in seven provinces and still expanding (Dungu, on the South
    #     Sudan border, 18 Sep; Sud Ubangi's second case 22 Sep); INSP 26 Sep
    #     calls for North Kivu reception capacity to be "rapidly increased" and
    #     for reinforcement in the Fluvial Corridor; a response worker shot dead
    #     at Vulemba (Kalunguta, North Kivu) on 26 Sep; a fire at Mambasa GRH
    #     drove six suspected cases out of isolation on 22 Sep; Bas-Uele at zero
    #     ERVEBO doses; WHO 20 Sep: risk of further spread "very high", the
    #     outbreak "far from controlled".
    "S4_reacceleration": dict(rates=[-0.05, +0.10, +0.16, +0.16], weight=0.15, s=0.14),
}
# `s` = per-sqrt(week) sd of the accumulated rate uncertainty WITHIN a scenario
# (random walk on the weekly rate: variance grows linearly in the horizon).
# S4 is the widest because a newly opened focus is intrinsically more variable.

# --- 1.5  Observation noise on the horizon week ---------------------------
# The anchor week is observed, so only the horizon week's reporting noise is
# forecast uncertainty.  Deaths are noisier: 62.9% of the anchor week's deaths
# were community deaths confirmed by post-mortem swab, so the death count tracks
# swab coverage as well as mortality, and unswabbed bodies were recorded at
# Fataki, Mandima, Mahagi, Makiso-Kisangani and Isiro.
SIGMA_OBS = {"cases": 0.10, "deaths": 0.13}

# --- 1.6  Reporting-artifact shocks ---------------------------------------
# Live mechanisms in THIS series, priced as Bernoulli events whose hazard
# accumulates over the horizon window.
P_DUMP_PER_WEEK = 0.05      # retrospective harmonisation dump.  Precedent:
                            # 2026-07-22 added +272 cases / +174 deaths in one
                            # day onto a ~580-case week ("integration of the
                            # harmonised Ituri and North Kivu provincial
                            # databases"), plus single-case corrections on
                            # 15, 19 and 22 Aug 2026.
DUMP_LOG_EFFECT = 0.22      # ~ +25% on the week it lands
P_GAP_PER_WEEK = 0.07       # pillar non-reporting / surveillance interruption.
                            # Precedent: provinces absent from the alert table,
                            # Ituri community-engagement reporting covering
                            # 8-13 of 28 health zones, Sud Ubangi indicators
                            # "not available", Haut-Uele transmitting no
                            # continuity-of-care data.
GAP_LOG_EFFECT = -0.13      # ~ -12% on the week it lands

# --- 1.7  Deaths lag echo -------------------------------------------------
# The anchor week's CASE fall (-17.8% in log) exceeded the anchor week's DEATH
# fall (-10.3%).  With 37% of confirmed deaths arising in treatment centres
# (the lagging channel; 62.9% are same-event community post-mortem swabs), part
# of that extra fall is still owed to the death series.  0.37 x (0.178-0.103).
DEATHS_LAG_ECHO = -0.028

# --- 1.8  Classifier ------------------------------------------------------
# Delta = ln(weekly count in the horizon week / weekly count in the anchor week)
#         i.e. the NET change at the endpoint versus now.  Paths that rise then
#         fall back, or vice versa, net out automatically.
# ref(h)  = g0 * h_eff            ("the current regime persists")
# band(h) = k * sqrt(h_eff)       (reporting noise, scaled as a random walk)
#
#   reacceleration  <=>  Delta >  band                (net rise above now,
#                                                      larger than the noise)
#   peak_decline    <=>  Delta <  ref - band          (a decline MATERIALLY
#                                                      STEEPER than the one
#                                                      already in train)
#   otherwise the outcome lies between the two hypotheses "tracking ref" and
#   "levelled off at zero"; it is assigned to the NEARER centre, i.e. the
#   boundary is Delta = ref/2:
#   continued_trend <=>  ref - band <= Delta <  ref/2
#   plateau         <=>  ref/2      <= Delta <= band
#
# The series has already passed its peak (weekly cases 596 in the week ending
# 2026-09-12, then 472, then 395), so `peak_decline` necessarily means a
# steepening of the decline in train, not the first turn.
MIDPOINT_SPLIT = 0.5        # nearest-centre boundary as a fraction of ref

# --------------------------------------------------------------------------
# 2.  DATA - national cumulative confirmed cases and deaths
# --------------------------------------------------------------------------

def load_series(path):
    """Return {date: (cum_cases, cum_deaths)} with blanks as None."""
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["nom"].strip() != COUNTRY:
                continue
            d = dt.date.fromisoformat(row["date"])
            c = row["national_cumulative_confirmed_cases"].strip()
            k = row["national_cumulative_confirmed_deaths"].strip()
            out[d] = (int(c) if c else None, int(k) if k else None)
    return out


def cum_on(series, day, idx):
    """Cumulative value on `day`; if that day is blank/absent, carry the last
    reported value forward (cumulative totals are monotone, so this is a
    conservative floor and never invents growth)."""
    d = day
    while d >= min(series):
        v = series.get(d)
        if v is not None and v[idx] is not None:
            return v[idx]
        d -= dt.timedelta(days=1)
    raise ValueError("no reported value on or before %s" % day)


def anchor_of(series, cutoff):
    """Latest date <= cutoff reporting EITHER cumulative confirmed cases or
    cumulative confirmed deaths."""
    days = [d for d in sorted(series) if d <= cutoff
            and (series[d][0] is not None or series[d][1] is not None)]
    return days[-1]


def weekly_new(series, week_end, idx, n_weeks):
    """New counts in the n_weeks 7-day blocks ending on week_end (most recent
    last).  Weeks run Sunday-Saturday when week_end is a Saturday."""
    out = []
    for i in range(n_weeks - 1, -1, -1):
        e = week_end - dt.timedelta(days=7 * i)
        s = e - dt.timedelta(days=7)
        out.append((e, cum_on(series, e, idx) - cum_on(series, s, idx)))
    return out


def ols_slope(ys):
    """Log-linear slope per step of a list of positive counts."""
    n = len(ys)
    xs = list(range(n))
    xb = sum(xs) / n
    ls = [math.log(y) for y in ys]
    yb = sum(ls) / n
    num = sum((x - xb) * (l - yb) for x, l in zip(xs, ls))
    den = sum((x - xb) ** 2 for x in xs)
    return num / den


def R_from_r(r):
    """Wallinga & Lipsitch (2007) for a Gamma generation interval."""
    a = (GI_MEAN_DAYS / GI_SD_DAYS) ** 2
    b = GI_MEAN_DAYS / (GI_SD_DAYS ** 2)
    base = 1.0 + r / b
    return base ** a if base > 0 else 0.0


def Phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


# --------------------------------------------------------------------------
# 3.  READ THE DYNAMICS
# --------------------------------------------------------------------------

series = load_series(SERIES)
anchor_date = anchor_of(series, CUTOFF)
anchor_cases = cum_on(series, anchor_date, 0)
anchor_deaths = cum_on(series, anchor_date, 1)

NW = 10
wk = {"cases": weekly_new(series, anchor_date, 0, NW),
      "deaths": weekly_new(series, anchor_date, 1, NW)}

diag = {}
for m in ("cases", "deaths"):
    counts = [v for _, v in wk[m]]
    last_wow = math.log(counts[-1] / counts[-2])
    slope4 = ols_slope(counts[-4:])
    slope3 = ols_slope(counts[-3:])
    slope5 = ols_slope(counts[-5:])
    own_g0 = (1 - G0_SHRINK_TO_4WK) * last_wow + G0_SHRINK_TO_4WK * slope4
    diag[m] = dict(counts=counts, last_wow=last_wow, slope3=slope3,
                   slope4=slope4, slope5=slope5, own_g0=own_g0,
                   r14=math.log(counts[-1] / counts[-3]) / 14.0)
    diag[m]["R14"] = R_from_r(diag[m]["r14"])

g0 = {"cases": diag["cases"]["own_g0"]}
g0["deaths"] = ((1 - DEATHS_G0_COUPLING_TO_CASES) * diag["deaths"]["own_g0"]
                + DEATHS_G0_COUPLING_TO_CASES * g0["cases"])

# Decision band k: sd of the WoW log ratio over the six most recent clean weeks
# strictly BEFORE the anchor week.
kband = {}
for m in ("cases", "deaths"):
    ratios = []
    for i in range(1, len(wk[m])):
        e_prev, v_prev = wk[m][i - 1]
        e_now, v_now = wk[m][i]
        if e_now == anchor_date:                 # strictly before the anchor week
            continue
        if e_now in EXCLUDED_WEEK_ENDS or e_prev in EXCLUDED_WEEK_ENDS:
            continue
        ratios.append(math.log(v_now / v_prev))
    ratios = ratios[-N_CLEAN_WEEKS_FOR_BAND:]
    mu = sum(ratios) / len(ratios)
    sd = math.sqrt(sum((x - mu) ** 2 for x in ratios) / (len(ratios) - 1))
    raw = sd + BAND_MARGIN
    kband[m] = math.ceil(raw / BAND_ROUND) * BAND_ROUND
    diag[m]["k_raw"] = sd
    diag[m]["k"] = kband[m]
    diag[m]["n_band_weeks"] = len(ratios)

# --------------------------------------------------------------------------
# 4.  SCENARIO MEANS, ARTIFACT SHOCKS, CLASSIFICATION
# --------------------------------------------------------------------------

def cum_rate(rates, h_eff):
    """Integral of the piecewise-constant weekly rate path out to h_eff weeks."""
    tot, t = 0.0, 0.0
    i = 0
    while t < h_eff - 1e-12:
        step = min(1.0, h_eff - t)
        tot += rates[min(i, len(rates) - 1)] * step
        t += step
        i += 1
    return tot


def artifact_moments(h_eff):
    """Mean shift and variance added by the two reporting-artifact shocks,
    whose hazards accumulate over the horizon window."""
    p_d = 1.0 - (1.0 - P_DUMP_PER_WEEK) ** h_eff
    p_g = 1.0 - (1.0 - P_GAP_PER_WEEK) ** h_eff
    mean = DUMP_LOG_EFFECT * p_d + GAP_LOG_EFFECT * p_g
    var = (DUMP_LOG_EFFECT ** 2) * p_d * (1 - p_d) + (GAP_LOG_EFFECT ** 2) * p_g * (1 - p_g)
    return mean, var, p_d, p_g


def classify(metric, g0_val, k_val, weights=None):
    """Return the list of per-horizon results for one metric under the given
    reference slope, band constant and scenario weights."""
    if weights is None:
        weights = {n: sc["weight"] for n, sc in SCENARIOS.items()}
    out = []
    for label, hdate in zip(HORIZON_LABELS, HORIZON_DATES):
        days = (hdate - anchor_date).days
        h_eff = days / 7.0
        ref = g0_val * h_eff
        band = k_val * math.sqrt(h_eff)
        a_mean, a_var, p_d, p_g = artifact_moments(h_eff)

        b_peak = ref - band
        b_mid = MIDPOINT_SPLIT * ref
        b_reac = band

        p = dict(peak_decline=0.0, continued_trend=0.0, plateau=0.0, reacceleration=0.0)
        for name, sc in SCENARIOS.items():
            mu = cum_rate(sc["rates"], h_eff) + a_mean
            if metric == "deaths":
                mu += DEATHS_LAG_ECHO
            sd = math.sqrt(SIGMA_OBS[metric] ** 2 + (sc["s"] ** 2) * h_eff + a_var)
            w = weights[name]
            z_peak = (b_peak - mu) / sd
            z_mid = (b_mid - mu) / sd
            z_reac = (b_reac - mu) / sd
            p["peak_decline"] += w * Phi(z_peak)
            p["continued_trend"] += w * (Phi(z_mid) - Phi(z_peak))
            p["plateau"] += w * (Phi(z_reac) - Phi(z_mid))
            p["reacceleration"] += w * (1.0 - Phi(z_reac))

        # round to 2 dp, then repair coherence exactly on the three sub-events
        r2 = {k: round(v, 2) for k, v in p.items()}
        subs = ["plateau", "peak_decline", "reacceleration"]
        drift = round(sum(r2[k] for k in subs) + r2["continued_trend"] - 1.0, 10)
        if abs(drift) >= 0.005:
            big = max(subs, key=lambda k: p[k])
            r2[big] = round(r2[big] - drift, 2)
        change = round(r2["plateau"] + r2["peak_decline"] + r2["reacceleration"], 2)
        r2["continued_trend"] = round(1.0 - change, 2)
        r2["any_substantial_change"] = change

        out.append((metric, label, hdate, days, h_eff, ref, band,
                    b_peak, b_mid, b_reac, p, r2, p_d, p_g))
    return out


rows = []
report = []
for metric in ("cases", "deaths"):
    res = classify(metric, g0[metric], kband[metric])
    report.extend(res)
    for (_, label, hdate, days, _, _, _, _, _, _, _, r2, _, _) in res:
        for ev in EVENTS:
            rows.append([FORECAST_DATE.isoformat(), anchor_date.isoformat(), days,
                         COUNTRY, metric, ev, label, hdate.isoformat(),
                         "%.2f" % r2[ev]])

# --------------------------------------------------------------------------
# 5.  WRITE AND SELF-CHECK
# --------------------------------------------------------------------------

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                "metric", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

assert len(rows) == 40, len(rows)
for metric, label, hdate, days, h_eff, ref, band, bp, bm, br, p, r2, p_d, p_g in report:
    assert abs(r2["continued_trend"] + r2["any_substantial_change"] - 1.0) < 0.011
    assert abs(r2["any_substantial_change"]
               - (r2["plateau"] + r2["peak_decline"] + r2["reacceleration"])) < 0.011
    assert all(0.0 <= r2[e] <= 1.0 for e in EVENTS)

# --------------------------------------------------------------------------
# 6.  DIAGNOSTICS (printed so the reasoning file can quote them)
# --------------------------------------------------------------------------

print("anchor_date %s   cases %d   deaths %d" % (anchor_date, anchor_cases, anchor_deaths))
for m in ("cases", "deaths"):
    d = diag[m]
    print("\n== %s ==" % m.upper())
    print("weekly new (week ending, count):",
          ", ".join("%s %d" % (e.isoformat(), v) for e, v in wk[m]))
    print("last WoW log ratio %.6f | slope3 %.6f | slope4 %.6f | slope5 %.6f"
          % (d["last_wow"], d["slope3"], d["slope4"], d["slope5"]))
    print("own g0 %.6f  -> g0 used %.6f  (weekly ratio %.4f)"
          % (d["own_g0"], g0[m], math.exp(g0[m])))
    print("r(14d) %.6f /day  -> R proxy %.4f" % (d["r14"], d["R14"]))
    print("k raw %.6f over %d clean pre-anchor weeks -> k used %.2f"
          % (d["k_raw"], d["n_band_weeks"], d["k"]))

print("\n%-7s %-3s %-12s %5s %8s %8s %9s %9s %9s" %
      ("metric", "h", "date", "days", "ref", "band", "b_peak", "b_mid", "b_reac"))
for metric, label, hdate, days, h_eff, ref, band, bp, bm, br, p, r2, p_d, p_g in report:
    print("%-7s %-3s %-12s %5d %8.4f %8.4f %9.4f %9.4f %9.4f"
          % (metric, label, hdate.isoformat(), days, ref, band, bp, bm, br))

print("\n%-7s %-3s | %-6s %-6s | %-6s %-6s %-6s %-6s" %
      ("metric", "h", "cont", "chg", "plat", "peak", "reac", "(raw cont)"))
for metric, label, hdate, days, h_eff, ref, band, bp, bm, br, p, r2, p_d, p_g in report:
    print("%-7s %-3s | %.2f   %.2f   | %.2f   %.2f   %.2f   (%.4f)"
          % (metric, label, r2["continued_trend"], r2["any_substantial_change"],
             r2["plateau"], r2["peak_decline"], r2["reacceleration"],
             p["continued_trend"]))

# --- sensitivity: the two judgement calls that could move these numbers ----
print("\n== SENSITIVITY (cases): reference slope g0 ==")
print("%-26s %-22s %-22s %-22s %-22s"
      % ("g0/wk (source)", "cont +1..+4", "plateau", "peak_decline", "reaccel"))
for g0v, src in [(diag["cases"]["slope5"], "5-week weekly slope"),
                 (diag["cases"]["slope4"], "4-week weekly slope"),
                 (g0["cases"], "USED (0.75 WoW + 0.25 4wk)"),
                 (diag["cases"]["slope3"], "3-week weekly slope"),
                 (7 * diag["cases"]["r14"], "14-day daily fit")]:
    r = classify("cases", g0v, kband["cases"])
    fmt = lambda key: " ".join("%.2f" % x[11][key] for x in r)
    print("%-8.4f %-17s %-22s %-22s %-22s %-22s"
          % (g0v, src, fmt("continued_trend"), fmt("plateau"),
             fmt("peak_decline"), fmt("reacceleration")))

print("\n== SENSITIVITY (cases): scenario weights S1/S2/S3/S4 ==")
for wv, lab in [((0.40, 0.32, 0.18, 0.10), "turn more credible"),
                ((0.28, 0.32, 0.25, 0.15), "USED"),
                ((0.18, 0.28, 0.30, 0.24), "turn less credible"),
                ((0.10, 0.22, 0.32, 0.36), "prior-round-style upside")]:
    wts = dict(zip(SCENARIOS.keys(), wv))
    r = classify("cases", g0["cases"], kband["cases"], wts)
    fmt = lambda key: " ".join("%.2f" % x[11][key] for x in r)
    print("%-26s cont %-22s plat %-22s peak %-22s reac %-22s"
          % (lab, fmt("continued_trend"), fmt("plateau"),
             fmt("peak_decline"), fmt("reacceleration")))

print("\nartifact hazards by horizon (dump, gap): " +
      ", ".join("%s %.3f/%.3f" % (l, artifact_moments((h - anchor_date).days / 7.0)[2],
                                  artifact_moments((h - anchor_date).days / 7.0)[3])
                for l, h in zip(HORIZON_LABELS, HORIZON_DATES)))
print("\nwrote %s (%d rows)" % (OUT_CSV, len(rows)))
