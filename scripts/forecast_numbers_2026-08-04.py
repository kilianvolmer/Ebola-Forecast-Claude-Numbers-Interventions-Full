#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED CONFIRMED cases and deaths
for the 2026 Bundibugyo virus disease (BDBV) outbreak.

forecast_date : 2026-08-04
Countries     : DRC (ongoing transmission)  +  Uganda (outbreak declared over
                2026-07-28 -> re-introduction forecast only)

Outbreak figures: exclusively in-repo
  data/processed/DRC_numerical_data_daily.csv          (INSP sitreps, via INRB-UMIE/BDBV2026-Data)
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{spread,context,npi,pharma}-summaries/*.json    (WHO / Africa CDC / INSP narrative)

Method / parameters taken from the literature (see reasoning md for URLs):
  * Nash RK et al., Lancet Infect Dis 2024;24(12):e762-e773, doi:10.1016/S1473-3099(24)00374-8
      serial interval 15.4 d (95% CI 13.2-17.5); incubation 8.5 d (7.7-9.2);
      symptom-onset-to-death 9.3 d (8.5-10.1); onset-to-recovery 13.0 d (10.4-15.7)
  * Funk S et al., PLOS Comput Biol 2019;15(2):e1006785, doi:10.1371/journal.pcbi.1006785
      negative-binomial observation model; random-walk on the transmission term;
      calibration good at 1-2 weeks, degrading with horizon -> intervals must widen
  * Nouvellet P et al. / projections-style log-linear weekly growth extrapolation
      (Epicurves / short-term projection framework, f1000research.com/articles/8-139)

Everything numeric that describes the outbreak is read from the CSVs above or is
derived arithmetically from them in this file; no remembered figures.
"""

import csv
import datetime as dt
import os
import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
FORECAST_DATE = dt.date(2026, 8, 4)
RNG = np.random.default_rng(20260804)
NSIM = 400_000

# --------------------------------------------------------------------------- #
# 1. Load the in-repo DRC daily cumulative series
# --------------------------------------------------------------------------- #
drc_path = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
rows = list(csv.DictReader(open(drc_path)))
series = {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    series[d] = (
        int(r["national_cumulative_confirmed_cases"]),
        int(r["national_cumulative_confirmed_deaths"]),
    )
drc_dates = sorted(series)
ANCHOR_DRC = drc_dates[-1]                      # 2026-08-02 (a Sunday)
A_CASES, A_DEATHS = series[ANCHOR_DRC]

# --------------------------------------------------------------------------- #
# 2. Weekly (Sunday week-ending) reported new confirmed cases / deaths
#    Sundays absent from the sitrep series are linearly interpolated from the
#    two neighbouring reported days (only 2026-06-28 is affected in the window
#    used for the trend fit; WHO's weekly sitrep value for that date agrees).
# --------------------------------------------------------------------------- #
def cum_on(d):
    if d in series:
        return series[d]
    before = max((x for x in drc_dates if x < d), default=None)
    after = min((x for x in drc_dates if x > d), default=None)
    if before is None or after is None:
        raise ValueError(d)
    w = (d - before).days / (after - before).days
    return tuple(
        int(round(series[before][i] + w * (series[after][i] - series[before][i])))
        for i in (0, 1)
    )

sundays = []
d = ANCHOR_DRC
while d >= drc_dates[0] + dt.timedelta(days=7):
    sundays.append(d)
    d -= dt.timedelta(days=7)
sundays = sorted(sundays)

weekly = []  # (week_ending, new_cases, new_deaths)
for i in range(1, len(sundays)):
    c1, d1 = cum_on(sundays[i])
    c0, d0 = cum_on(sundays[i - 1])
    weekly.append((sundays[i], c1 - c0, d1 - d0))

# --- the 2026-07-22 harmonisation backlog -------------------------------- #
# INSP reported 97 new confirmed cases and 62 confirmed deaths for the
# reporting day of 22 July 2026, while the cumulative rose by 369 cases and
# 236 deaths, noting the increase "resulted mainly from the integration of the
# harmonised Ituri and North Kivu provincial databases" (spread_summary.json,
# DRC record).  WHO external sitrep 11 (data as of 2026-07-26) quantifies the
# retrospective component of that reporting week exactly: of 839 additional
# confirmed cases and 470 additional confirmed deaths since 19 July,
# 272 cases and 174 deaths were "identified through retrospective data
# reconciliation".  Those 272/174 are removed from the week ending 2026-07-26
# to obtain the current-notification ("epidemiological") weekly series used
# for the growth read.  They are NOT redistributed backwards, and no
# completeness uplift is applied to the ongoing level (see reasoning md).
BACKLOG_CASES, BACKLOG_DEATHS = 272, 174
BACKLOG_WEEK = dt.date(2026, 7, 26)

weekly_adj = [
    (
        w,
        c - (BACKLOG_CASES if w == BACKLOG_WEEK else 0),
        dd - (BACKLOG_DEATHS if w == BACKLOG_WEEK else 0),
    )
    for (w, c, dd) in weekly
]

print("=" * 78)
print("DRC weekly reported new confirmed cases / deaths (Sunday week-endings)")
print("=" * 78)
print(f"{'week ending':<12}{'cases':>8}{'deaths':>8}{'cases*':>9}{'deaths*':>9}"
      f"{'ratio*':>8}{'d/c*':>7}")
prev = None
for (w, c, dd), (_, ca, da) in zip(weekly, weekly_adj):
    ratio = f"{ca/prev:.3f}" if prev else "     -"
    print(f"{w.isoformat():<12}{c:>8}{dd:>8}{ca:>9}{da:>9}{ratio:>8}{da/ca:>7.3f}")
    prev = ca
print("* = backlog-adjusted (week ending 2026-07-26 only)")

adj_cases = np.array([c for _, c, _ in weekly_adj], float)
adj_deaths = np.array([d for _, _, d in weekly_adj], float)

# empirical week-to-week log-growth volatility over the last 6 transitions
logr = np.diff(np.log(adj_cases[-7:]))
SD_LOGR = float(np.std(logr, ddof=1))
print(f"\nlast 6 weekly log-growth rates: {np.round(logr, 3)}")
print(f"  mean {logr.mean():+.4f}   sd {SD_LOGR:.4f}   "
      f"=> geometric weekly ratio {np.exp(logr.mean()):.3f}")
print(f"last-3-week ratio  {(adj_cases[-1]/adj_cases[-3])**0.5:.3f}"
      f"   last-1-week ratio {adj_cases[-1]/adj_cases[-2]:.3f}")

# incident death-to-case ratio (same reporting week), backlog-adjusted
psi = adj_deaths / adj_cases
print(f"\nincident deaths/cases (same week), last 6: {np.round(psi[-6:], 3)}"
      f"   sd(log) {np.std(np.log(psi[-6:]), ddof=1):.3f}")
print(f"cumulative CFR at anchor: {A_DEATHS/A_CASES:.4f}"
      f"   ({A_DEATHS}/{A_CASES})")
print(f"resolved-outcome CFR: {A_DEATHS}/({A_DEATHS}+727) = "
      f"{A_DEATHS/(A_DEATHS+727):.3f}   (727 = cumulative recoveries, 2026-08-02)")

LAST_WEEK_CASES = adj_cases[-1]          # 540, week ending 2026-08-02


# --- R_eff diagnostic (Wallinga-Lipsitch with a gamma generation interval) --- #
# gamma shape a = mu^2/sigma^2, rate b = mu/sigma^2  =>  R = (1 + r*sigma^2/mu)^(mu^2/sigma^2)
# mu = 15.4 d, sigma = 9.3 d  (Nash et al. 2024, serial interval used as generation time)
GI_MU, GI_SD = 15.4, 9.3


def r_eff(weekly_ratio, mu=GI_MU, sd=GI_SD):
    r = np.log(weekly_ratio) / 7.0
    return (1.0 + r * sd * sd / mu) ** (mu * mu / (sd * sd))


print("\nR_eff diagnostic (gamma GI mean 15.4 d, sd 9.3 d; Nash et al. 2024):")
for label, ratio in (("6-week geometric mean", float(np.exp(logr.mean()))),
                     ("last 3 weeks", float((adj_cases[-1] / adj_cases[-3]) ** 0.5)),
                     ("last week", float(adj_cases[-1] / adj_cases[-2])),
                     ("central path used (0.960)", 0.960)):
    print(f"  weekly ratio {ratio:.3f}  ->  R_eff = {r_eff(ratio):.3f}   [{label}]")

# --- provincial recomposition of the week ending 2026-08-02 ---------------- #
# from spread_summary.json (INSP sitreps N°073/N°074/N°080, Africa CDC briefs 74-76)
ITURI_0726 = round(0.889 * 3262)   # INSP N°073: Ituri = 88.9% of the 3 262 national
PROV = {                            # (cumulative 2026-07-26 basis, cumulative 2026-08-02)
    "Ituri":      (ITURI_0726, 3317),
    "North Kivu": (3262 - ITURI_0726 - 39 - 7 - 3, 414),   # residual; HU 39 at 27 Jul
    "Haut-Uele":  (39, 61),
    "Tshopo":     (7, 7),
    "South Kivu": (3, 3),
}
print("\nProvincial recomposition of the week ending 2026-08-02:")
tot = 0
for p, (c0, c1) in PROV.items():
    tot += c1 - c0
    print(f"  {p:<11} {c0:>5} -> {c1:>5}   weekly new {c1-c0:>4}")
print(f"  {'total':<11} {'':>5}    {'':>5}   weekly new {tot:>4}"
      f"   (national weekly new {int(adj_cases[-1])})")

# --------------------------------------------------------------------------- #
# 3. Horizons — next four Sunday reporting week-endings on/after forecast_date
# --------------------------------------------------------------------------- #
h = FORECAST_DATE
while h.weekday() != 6:                  # 6 = Sunday
    h += dt.timedelta(days=1)
HORIZONS = [h + dt.timedelta(days=7 * i) for i in range(4)]
print("\nhorizons:", [x.isoformat() for x in HORIZONS])

# --------------------------------------------------------------------------- #
# 4. DRC Monte-Carlo
# --------------------------------------------------------------------------- #
# Central weekly-new case path.  Set from three reconciled reads of the level
# and of the very recent trend (all arithmetic on the in-repo series):
#   (a) last full reported week (w/e 2026-08-02)                    = 540
#   (b) backlog-adjusted previous week (w/e 2026-08-02 vs 07-26)     = 567 -> ratio 0.952
#   (c) last four reported days 30 Jul-2 Aug: 73+69+74+58 = 274/4 d  = 68.5/d = 480/wk
#   (d) bottom-up provincial recomposition (Ituri 388-312 declining,
#       North Kivu 113-140 growing, Haut-Uele ~22, Tshopo ~1)        = 524, 508, 492, 475
# -> level for +1 midway between (a)/(b) and (c)/(d), then a gentle 0.96 weekly
#    ratio: no turning point imposed, a mild plateau-to-slow-decline central path.
CENTRAL = np.array([520.0, 499.0, 479.0, 460.0])

SIG1 = 0.150      # step-1 log-level uncertainty  (~ empirical SD_LOGR 0.132, inflated)
SIGW = 0.135      # per-step random-walk innovation -> intervals widen with horizon
NB_K_CASES = 100.0     # negative-binomial size: CV ~= 11% at mean 520
NB_K_DEATHS = 80.0

P_DUMP = 0.15               # per-week probability of a further harmonisation dump
DUMP_MED, DUMP_SDLOG = 140.0, 0.65      # cf. the observed 272-case reconciliation
DUMP_CFR = 0.60             # backlog is community-death heavy (174/272 = 0.64)

# minority "control takes hold" regime: fattens the lower tail so a genuine
# turning point inside the window is not excluded by construction; chosen with
# p < 0.25 so that it does not move the median.
P_CONTROL, CONTROL_G = 0.15, -0.11

PSI0 = 0.505                # incident deaths/cases, same week (observed 0.500-0.539)
PSI_SD1 = 0.100             # cf. sd(log psi) over the last 6 weeks
PSI_SDW = 0.050
PSI_DRIFT = 1.004           # North Kivu (CFR 68.8%) gaining share of the caseload
CFR_LO, CFR_HI = 0.40, 0.56  # cumulative-CFR guard rail (data-supported band)

W_NOW, W_LAG = 0.60, 0.40   # deaths in week t against cases in weeks t and t-1


def nbinom(mean, size, rng):
    """Negative binomial with given mean and size (gamma-Poisson mixture)."""
    mean = np.maximum(mean, 1e-9)
    lam = rng.gamma(shape=size, scale=mean / size)
    return rng.poisson(lam)


u = np.zeros(NSIM)
control = RNG.random(NSIM) < P_CONTROL
log_psi = np.log(PSI0) + PSI_SD1 * RNG.standard_normal(NSIM)
prev_cases = np.full(NSIM, LAST_WEEK_CASES)

cum_c = np.full(NSIM, float(A_CASES))
cum_d = np.full(NSIM, float(A_DEATHS))

new_c_paths, new_d_paths, cum_c_paths, cum_d_paths = [], [], [], []

for t in range(4):
    u = u + (SIG1 if t == 0 else SIGW) * RNG.standard_normal(NSIM)
    if t >= 1:
        u = u + control * CONTROL_G          # extra decline from +2 in that regime
    lam = CENTRAL[t] * np.exp(u)
    inc_c = nbinom(lam, NB_K_CASES, RNG).astype(float)

    dump = (RNG.random(NSIM) < P_DUMP) * np.round(
        np.exp(np.log(DUMP_MED) + DUMP_SDLOG * RNG.standard_normal(NSIM))
    )
    new_c = inc_c + dump

    log_psi = log_psi + np.log(PSI_DRIFT) + PSI_SDW * RNG.standard_normal(NSIM)
    psi_t = np.exp(log_psi)
    exp_d = psi_t * (W_NOW * inc_c + W_LAG * prev_cases)
    inc_d = nbinom(exp_d, NB_K_DEATHS, RNG).astype(float)
    dump_d = RNG.binomial(dump.astype(int), DUMP_CFR).astype(float)
    new_d = inc_d + dump_d

    cum_c = cum_c + new_c
    cum_d = cum_d + new_d
    # guard rail: keep the implied cumulative CFR inside the data-supported band
    cum_d = np.clip(cum_d, CFR_LO * cum_c, CFR_HI * cum_c)
    cum_d = np.maximum(cum_d, A_DEATHS)
    if cum_d_paths:
        cum_d = np.maximum(cum_d, cum_d_paths[-1])   # deaths never decrease
    new_d = cum_d - (cum_d_paths[-1] if cum_d_paths else float(A_DEATHS))

    new_c_paths.append(new_c)
    new_d_paths.append(new_d)
    cum_c_paths.append(cum_c.copy())
    cum_d_paths.append(cum_d.copy())
    prev_cases = inc_c

Q = [5, 25, 50, 75, 95]


def qs(x):
    return np.percentile(x, Q)


print("\n" + "=" * 78)
print("DRC Monte-Carlo summary")
print("=" * 78)
drc_rows = []
med_new_c, med_new_d = [], []
for t in range(4):
    med_new_c.append(int(round(np.median(new_c_paths[t]))))
    med_new_d.append(int(round(np.median(new_d_paths[t]))))

for t in range(4):
    hd = HORIZONS[t]
    dfa = (hd - ANCHOR_DRC).days
    # weekly-new bands straight from the MC
    for metric, paths, meds in (("cases", new_c_paths, med_new_c),
                                ("deaths", new_d_paths, med_new_d)):
        p = qs(paths[t])
        drc_rows.append(dict(country="DRC", metric=metric, type="new",
                             horizon=f"+{t+1}", horizon_date=hd,
                             days_from_anchor=dfa,
                             lo90=p[0], lo50=p[1], median=meds[t],
                             hi50=p[3], hi90=p[4]))
    # cumulative: median forced to anchor + running sum of the weekly-new medians
    for metric, paths, meds, anchor in (("cases", cum_c_paths, med_new_c, A_CASES),
                                        ("deaths", cum_d_paths, med_new_d, A_DEATHS)):
        p = qs(paths[t])
        add = sum(meds[: t + 1])
        drc_rows.append(dict(country="DRC", metric=metric, type="cumulative",
                             horizon=f"+{t+1}", horizon_date=hd,
                             days_from_anchor=dfa,
                             lo90=p[0], lo50=p[1], median=anchor + add,
                             hi50=p[3], hi90=p[4]))

for t in range(4):
    print(f"+{t+1} {HORIZONS[t]}  new cases   "
          f"{np.round(qs(new_c_paths[t])).astype(int)}")
    print(f"          new deaths  {np.round(qs(new_d_paths[t])).astype(int)}")
    print(f"          cum  cases  {np.round(qs(cum_c_paths[t])).astype(int)}")
    print(f"          cum  deaths {np.round(qs(cum_d_paths[t])).astype(int)}"
          f"   implied cum CFR "
          f"{np.percentile(cum_d_paths[t]/cum_c_paths[t],[5,50,95]).round(3)}")

# --------------------------------------------------------------------------- #
# 5. Uganda — re-introduction forecast (MoH declared the outbreak over 28 Jul)
# --------------------------------------------------------------------------- #
ug_cases_path = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
ug_rows_in = list(csv.DictReader(open(ug_cases_path)))
UG_ANCHOR = dt.date.fromisoformat(ug_rows_in[-1]["date"])          # 2026-07-28
UG_CASES = int(ug_rows_in[-1]["cumulative_confirmed_cases"])       # 20
ug_snap = list(csv.DictReader(
    open(os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))
UG_DEATHS = int(ug_snap[-1]["cumulative_deaths"])                  # 2
UG_CFR = UG_DEATHS / UG_CASES                                      # 0.10

# zero confirmed cases in the 6 reporting weeks 2026-06-22 .. 2026-07-28
zero_weeks = sum(1 for r in ug_rows_in
                 if dt.date.fromisoformat(r["date"]) > dt.date(2026, 6, 21)
                 and int(r["new_confirmed_cases"]) == 0)
print(f"\nUganda anchor {UG_ANCHOR}: {UG_CASES} cases, {UG_DEATHS} deaths, "
      f"CFR {UG_CFR:.2f}; {zero_weeks} consecutive reported days with 0 new cases "
      f"since 2026-06-21")

LAM_INTRO = 0.08            # median weekly hazard of >=1 newly confirmed case (md)
LAM_SDLOG = 0.50            # the hazard itself is poorly identified: 0 events in
                            # 6 weeks, ~5-8 importation events in the 6 weeks before
CLUSTER_N = np.array([1, 2, 3, 4, 5, 6, 8, 12])
CLUSTER_P = np.array([0.50, 0.20, 0.13, 0.07, 0.04, 0.03, 0.02, 0.01])
CLUSTER_P = CLUSTER_P / CLUSTER_P.sum()
SPLIT_NOW = 0.6             # share of a cluster confirmed in the intro week

lam_i = np.minimum(
    np.exp(np.log(LAM_INTRO) + LAM_SDLOG * RNG.standard_normal(NSIM)), 0.9)
ug_new_c = np.zeros((4, NSIM))
for t in range(4):
    intro = RNG.random(NSIM) < lam_i
    size = RNG.choice(CLUSTER_N, size=NSIM, p=CLUSTER_P) * intro
    now = np.floor(size * SPLIT_NOW + 0.5)
    ug_new_c[t] += now
    if t + 1 < 4:
        ug_new_c[t + 1] += size - now
ug_new_d = RNG.binomial(ug_new_c.astype(int), UG_CFR).astype(float)

ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=0)
ug_cum_d = UG_DEATHS + np.cumsum(ug_new_d, axis=0)

ug_rows = []
for t in range(4):
    hd = HORIZONS[t]
    dfa = (hd - UG_ANCHOR).days
    for metric, arr, floor_new in (("cases", ug_new_c, 1), ("deaths", ug_new_d, 1)):
        p = qs(arr[t])
        ug_rows.append(dict(country="Uganda", metric=metric, type="new",
                            horizon=f"+{t+1}", horizon_date=hd, days_from_anchor=dfa,
                            lo90=p[0], lo50=p[1], median=p[2],
                            hi50=p[3], hi90=max(p[4], floor_new)))
    for metric, arr, anchor in (("cases", ug_cum_c, UG_CASES),
                                ("deaths", ug_cum_d, UG_DEATHS)):
        p = qs(arr[t])
        ug_rows.append(dict(country="Uganda", metric=metric, type="cumulative",
                            horizon=f"+{t+1}", horizon_date=hd, days_from_anchor=dfa,
                            lo90=p[0], lo50=p[1], median=p[2],
                            hi50=p[3], hi90=max(p[4], anchor + 1)))

print("\nUganda MC (new cases 5/25/50/75/95):")
for t in range(4):
    print(f"  +{t+1} new {np.round(qs(ug_new_c[t])).astype(int)}"
          f"   cum {np.round(qs(ug_cum_c[t])).astype(int)}"
          f"   cum deaths {np.round(qs(ug_cum_d[t])).astype(int)}")

# --------------------------------------------------------------------------- #
# 6. Assemble, enforce ordering / integrality, write CSV
# --------------------------------------------------------------------------- #
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

ANCHORS = {"DRC": ANCHOR_DRC, "Uganda": UG_ANCHOR}
FLOORS = {("DRC", "cases", "cumulative"): A_CASES,
          ("DRC", "deaths", "cumulative"): A_DEATHS,
          ("Uganda", "cases", "cumulative"): UG_CASES,
          ("Uganda", "deaths", "cumulative"): UG_DEATHS}

out = []
for r in drc_rows + ug_rows:
    v = {k: int(round(r[k])) for k in ("lo90", "lo50", "median", "hi50", "hi90")}
    floor = FLOORS.get((r["country"], r["metric"], r["type"]), 0)
    for k in v:
        v[k] = max(v[k], floor)
    # enforce ascending order
    v["lo90"] = min(v["lo90"], v["lo50"], v["median"])
    v["lo50"] = min(max(v["lo50"], v["lo90"]), v["median"])
    v["hi50"] = max(min(v["hi50"], v["hi90"]), v["median"])
    v["hi90"] = max(v["hi90"], v["hi50"])
    out.append([FORECAST_DATE.isoformat(), ANCHORS[r["country"]].isoformat(),
                r["days_from_anchor"], r["country"], r["metric"], r["type"],
                r["horizon"], r["horizon_date"].isoformat(),
                v["median"], v["lo50"], v["hi50"], v["lo90"], v["hi90"]])

order = {"cases": 0, "deaths": 1}
out.sort(key=lambda x: (x[3] != "DRC", order[x[4]], x[5] != "new", x[6]))

os.makedirs(os.path.join(REPO, "forecasts/numbers"), exist_ok=True)
csv_path = os.path.join(REPO, f"forecasts/numbers/{FORECAST_DATE.isoformat()}_full.csv")
with open(csv_path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(out)
print(f"\nwrote {csv_path}  ({len(out)} rows)")

# --------------------------------------------------------------------------- #
# 7. Self-check
# --------------------------------------------------------------------------- #
print("\n" + "=" * 78)
print("SELF-CHECK")
print("=" * 78)
fails = []
recs = [dict(zip(HEADER, r)) for r in out]
for r in recs:
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        r[k] = int(r[k])
    r["days_from_anchor"] = int(r["days_from_anchor"])

# a) header
if [c for c in HEADER] != open(csv_path).readline().strip().split(","):
    fails.append("header mismatch")

# b) ordering and non-negativity
for r in recs:
    if not (r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"]):
        fails.append(f"ordering {r}")
    if min(r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]) < 0:
        fails.append(f"negative {r}")

# c) 16 rows per country, one per country x metric x type x horizon
for c in ("DRC", "Uganda"):
    sub = [r for r in recs if r["country"] == c]
    if len(sub) != 16:
        fails.append(f"{c} has {len(sub)} rows")
    keys = {(r["metric"], r["type"], r["horizon"]) for r in sub}
    if len(keys) != 16:
        fails.append(f"{c} duplicate keys")

# d) intervals widen with horizon
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for ty in ("new", "cumulative"):
            sub = sorted((r for r in recs if r["country"] == c and r["metric"] == m
                          and r["type"] == ty), key=lambda r: r["horizon"])
            w90 = [r["hi90"] - r["lo90"] for r in sub]
            w50 = [r["hi50"] - r["lo50"] for r in sub]
            if any(b < a for a, b in zip(w90, w90[1:])):
                fails.append(f"90% not widening {c}/{m}/{ty}: {w90}")
            if any(b < a for a, b in zip(w50, w50[1:])):
                fails.append(f"50% not widening {c}/{m}/{ty}: {w50}")

# e) cumulative >= anchor, and cumulative median == anchor + summed new medians
for c, (ac, ad) in (("DRC", (A_CASES, A_DEATHS)), ("Uganda", (UG_CASES, UG_DEATHS))):
    for m, a in (("cases", ac), ("deaths", ad)):
        new = {r["horizon"]: r["median"] for r in recs
               if r["country"] == c and r["metric"] == m and r["type"] == "new"}
        cum = {r["horizon"]: r for r in recs
               if r["country"] == c and r["metric"] == m and r["type"] == "cumulative"}
        run = a
        for i in range(1, 5):
            run += new[f"+{i}"]
            row = cum[f"+{i}"]
            if row["median"] != run:
                fails.append(f"additivity {c}/{m}/+{i}: {row['median']} != {run}")
            if row["lo90"] < a:
                fails.append(f"cumulative below anchor {c}/{m}/+{i}")
            if i > 1 and row["median"] < cum[f"+{i-1}"]["median"]:
                fails.append(f"cumulative decreasing {c}/{m}/+{i}")

# f) implied cumulative CFR in a data-supported band
print(f"\nimplied cumulative CFR (median path)   anchor {A_DEATHS/A_CASES:.4f}")
for c, (ac, ad) in (("DRC", (A_CASES, A_DEATHS)), ("Uganda", (UG_CASES, UG_DEATHS))):
    lo, hi = (0.40, 0.52) if c == "DRC" else (0.05, 0.20)
    for i in range(1, 5):
        cc = next(r["median"] for r in recs if r["country"] == c and r["metric"] == "cases"
                  and r["type"] == "cumulative" and r["horizon"] == f"+{i}")
        dd = next(r["median"] for r in recs if r["country"] == c and r["metric"] == "deaths"
                  and r["type"] == "cumulative" and r["horizon"] == f"+{i}")
        cfr = dd / cc
        print(f"  {c} +{i}: {dd}/{cc} = {cfr:.4f}")
        if not (lo <= cfr <= hi):
            fails.append(f"CFR out of band {c}/+{i}: {cfr:.3f}")

# g) horizons are the four Sunday week-endings on/after forecast_date
for r in recs:
    hd = dt.date.fromisoformat(r["horizon_date"])
    if hd.weekday() != 6 or hd < FORECAST_DATE:
        fails.append(f"bad horizon_date {r['horizon_date']}")
    exp = (hd - dt.date.fromisoformat(r["anchor_date"])).days
    if r["days_from_anchor"] != exp:
        fails.append(f"days_from_anchor {r}")

print("\n" + ("SELF-CHECK PASS" if not fails else "SELF-CHECK FAIL"))
for f_ in fails:
    print("  !", f_)
