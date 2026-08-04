#!/usr/bin/env python3
"""
Cross-border BDBV spillover-risk model — forecast date 2026-08-04.

Estimates, for every land-border neighbour of the currently affected country
(DR Congo; Uganda's outbreak was declared over on 2026-07-28), the cumulative
probability of

  * imported_case      >=1 laboratory-confirmed BDBV case detected in the
                       country by the end of week +k
  * local_transmission sustained local transmission (>=1 onward generation
                       beyond an imported case) established by the end of +k

over the next four weekly (Sunday) reporting week-endings.

Structure
---------
(a) Source pressure   N(w): projected DRC weekly confirmed cases from
                      data/processed/DRC_numerical_data_daily.csv
                      (harmonisation-adjusted, damped log-linear fit), split
                      across the five affected provinces by their observed
                      share of new confirmations.
(b) Importation       Lambda_i(w) = sum_p c_ip * cases_p(w) + c_i,SK * C(w)
                      c_ip  = detected importations into neighbour i per
                              confirmed case in DRC province p (corridor
                              coefficient: movement intensity x P(travel while
                              infectious) x (1 - PoE interception) x P(detected,
                              laboratory-confirmed and reported))
                      C(w)  = case-equivalents of the live South Kivu (Bukavu)
                              cantonment cluster
                      P(imported by +k) = 1 - exp(-sum_{w<=k} Lambda_i(w))
(c) Establishment     P(local by +k) = P(imported by +k) * q_i * g_k
(d) Aggregate         ANY_NEIGHBOUR = 1 - prod_i (1 - p_i), computed on the
                      UNROUNDED values under approximate independence.

Every outbreak figure traces to a repository file; method parameters and the
evidence behind each corridor coefficient are documented in
reasoning/2026-08-04_spread-forecast-full.md.

Run:  python3 forecasts/spread/2026-08-04_spillover_model.py
"""

import csv
import datetime as dt
import math
import os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

FORECAST_DATE = "2026-08-04"
ANCHOR_DATE = "2026-08-02"          # INSP sitrep N°080, reporting day 2 Aug 2026
SOURCE_COUNTRIES = "DRC"            # Uganda declared over 2026-07-28 (AfricaCDC ESB 71)
HORIZON_DATES = ["2026-08-09", "2026-08-16", "2026-08-23", "2026-08-30"]

PROV = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "SouthKivu"]

# ---------------------------------------------------------------------------
# (a) SOURCE PRESSURE
# ---------------------------------------------------------------------------
# Sunday-ending weekly new confirmed cases, from cumulative differences in
# data/processed/DRC_numerical_data_daily.csv. The week ending 2026-07-26
# contains the 2026-07-22 INSP harmonisation of the Ituri/North Kivu provincial
# databases (+369 confirmed and +236 deaths in one day, footnoted by INSP as not
# reflecting 24-hour notifications only); that day is replaced by the week's
# median daily count (68) for the trend fit.
WEEKLY_RAW = {
    "2026-05-24": 92, "2026-05-31": 216, "2026-06-07": 229, "2026-06-14": 258,
    "2026-06-21": 240, "2026-06-28": 226, "2026-07-05": 350, "2026-07-12": 339,
    "2026-07-19": 460, "2026-07-26": 839, "2026-08-02": 540,
}
WEEKLY_ADJ = dict(WEEKLY_RAW)
WEEKLY_ADJ["2026-07-26"] = 839 - 369 + 68           # = 538

FIT_WEEKS = ["2026-07-05", "2026-07-12", "2026-07-19", "2026-07-26", "2026-08-02"]
DAMPING = 0.45          # damping on the fitted log-growth

# Province share of weekly new confirmations, +1..+4.
# Observed in INSP sitreps N°077-080 (reporting days 30 Jul - 2 Aug 2026):
#   Ituri  .712 / .768 / .662 / .672  (mean .703)
#   North Kivu .205 / .174 / .297 / .310 (mean .247)
#   Haut-Uele  .082 / .058 / .041 / .017 (mean .050)
#   Tshopo 0 (last confirmed case 2026-07-29), South Kivu 0 (2026-05-29)
# A mild drift continues North Kivu's rising share (31.0% of the day's new
# cases on 2 Aug, INSP's "salient fact of the day"): structural prior.
PROV_SHARES = {
    "Ituri":     [0.700, 0.687, 0.673, 0.660],
    "NorthKivu": [0.252, 0.268, 0.285, 0.300],
    "HautUele":  [0.046, 0.043, 0.040, 0.038],
    "Tshopo":    [0.002, 0.002, 0.002, 0.002],
    "SouthKivu": [0.000, 0.000, 0.000, 0.000],
}

# Live South Kivu exposure cluster, in confirmed-case-equivalents (NOT confirmed
# cases). INSP N°078-080 (31 Jul - 2 Aug 2026): 78 contacts listed in South Kivu,
# 55 under follow-up all seen, 41 held in cantonment, described as contacts of a
# confirmed death imported from Tshopo Province; 20 suspected cases isolated at
# Lwiro, the Bukavu University Clinics and Katana on 2 Aug; every sample negative
# so far (3 positives / 296 analysed cumulatively). Follow-up from ~31 Jul
# expires ~21 Aug, so the equivalent exposure tapers. Magnitude is a structural
# prior; it is what carries Rwanda's and Burundi's Bukavu-axis exposure, which a
# confirmed-case-only formulation would score as zero.
SK_CLUSTER = [25.0, 12.0, 4.0, 2.0]

# Cumulative province distribution of confirmed cases to the anchor
# (INSP N°080 health-zone tables): Ituri 3315 (87.2% of 3802), North Kivu 414,
# Haut-Uele 61, Tshopo 7, South Kivu 3. Used only for the zero-history check.
HIST_PROV = {"Ituri": 3315.0, "NorthKivu": 414.0, "HautUele": 61.0,
             "Tshopo": 7.0, "SouthKivu": 3.0}
HIST_SK_CLUSTER = 25.0
# Uganda's post-closure window 2026-06-22..2026-08-02: 2754 confirmed cases,
# province mix Ituri .877, North Kivu .106, Haut-Uele .020, Tshopo .002.
POSTCLOSE = {"Ituri": 2415.0, "NorthKivu": 292.0, "HautUele": 55.0,
             "Tshopo": 6.0, "SouthKivu": 0.0}

# ---------------------------------------------------------------------------
# (b) CORRIDOR COEFFICIENTS c_ip  (detected importations per confirmed case)
# ---------------------------------------------------------------------------
# Uganda's row is the empirical anchor: it is set so that (i) the model is not
# falsified by Uganda's realised ZERO importations over 2026-06-22..2026-08-02
# (expected 0.47, P(0) = 0.63) and (ii) Uganda's four-week cumulative
# re-importation probability lands at 0.33, between its early-outbreak corridor
# rate (15 importations while DRC accumulated ~1040 confirmed cases) and the
# post-border-closure bracket (0 importations over 2754 cases, <= 1.1e-3 per
# case by the rule of three). Every other row is set relative to Uganda's from
# the per-neighbour driver assessment in the reasoning file. Units: importations
# per confirmed case in that province (SouthKivu column applies to the cluster
# case-equivalents as well as to confirmed South Kivu cases).
C = {                          # Ituri     NKivu     HUele     Tshopo    SKivu
    "Uganda":                   (1.748e-4, 1.430e-4, 1.590e-5, 6.400e-6, 1.590e-5),
    "South Sudan":              (5.240e-5, 3.300e-6, 1.309e-4, 6.500e-6, 0.0),
    "Rwanda":                   (7.900e-6, 7.900e-5, 0.0,      2.600e-6, 9.220e-5),
    "Burundi":                  (4.500e-6, 3.160e-5, 0.0,      4.500e-6, 1.356e-4),
    "Central African Republic": (8.400e-6, 0.0,      1.009e-4, 8.410e-5, 0.0),
    "Kenya":                    (1.340e-5, 1.000e-5, 3.300e-6, 3.300e-6, 6.700e-6),
    "Republic of the Congo":    (6.500e-6, 6.500e-6, 1.310e-5, 1.632e-4, 6.500e-6),
    "Tanzania":                 (4.200e-6, 1.260e-5, 0.0,      4.200e-6, 5.040e-5),
    "Zambia":                   (3.700e-6, 7.500e-6, 0.0,      3.700e-6, 1.120e-5),
    "Angola":                   (4.100e-6, 4.100e-6, 0.0,      8.200e-6, 4.100e-6),
}

# ---------------------------------------------------------------------------
# (c) ESTABLISHMENT
# ---------------------------------------------------------------------------
# q_i = P(>=1 detected onward generation | importation). Branching process with
# negative-binomial offspring, P = 1 - (k/(k+R))^k, k = 0.18 (Althaus 2015):
# 0.16 at R = 0.3 (immediate isolation), 0.28 at R = 0.95, 0.36 at R = 2,
# 0.40 at R = 2.9 (Toth et al. 2015 traveller R). Empirical anchors: Uganda
# 2026 -- 15 importations produced 1 seeding event and 5 local cases (~7%);
# Uganda 2019 (Kivu) -- 4 importations, no onward generation; West Africa 2014 --
# Nigeria and Mali seeded onward transmission, Senegal did not. Higher where
# first-case detection would be later. Structural priors.
Q = {
    "Central African Republic": 0.38,
    "South Sudan":             0.32,
    "Republic of the Congo":   0.30,
    "Tanzania":                0.26,
    "Zambia":                  0.26,
    "Angola":                  0.26,
    "Burundi":                 0.25,
    "Rwanda":                  0.18,
    "Kenya":                   0.18,
    "Uganda":                  0.14,
}
# g_k = fraction of accumulated importation probability old enough to have
# produced AND had detected an onward generation by +k (EVD serial interval
# ~15 d plus detection lag). Guarantees local <= imported and monotonicity.
G_K = [0.15, 0.40, 0.65, 0.85]

FLOOR = 0.01           # reporting floor so no rare-event cell reports 0.00


# ---------------------------------------------------------------------------
def project_source_pressure():
    ys = [math.log(WEEKLY_ADJ[w]) for w in FIT_WEEKS]
    xs = list(range(len(ys)))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
             / sum((x - mx) ** 2 for x in xs))
    ratio_used = math.exp(slope * DAMPING)
    level = WEEKLY_ADJ["2026-08-02"]
    return [level * ratio_used ** k for k in range(1, 5)], math.exp(slope), ratio_used


SOURCE_N, RATIO_FIT, RATIO_USED = project_source_pressure()


def cases_by_province(week):
    return {p: PROV_SHARES[p][week] * SOURCE_N[week] for p in PROV}


def hazard(nb, week):
    cp = cases_by_province(week)
    c = C[nb]
    lam = sum(c[j] * cp[p] for j, p in enumerate(PROV))
    lam += c[PROV.index("SouthKivu")] * SK_CLUSTER[week]
    return lam


def expected(nb, counts, cluster=0.0):
    c = C[nb]
    return (sum(c[j] * counts[p] for j, p in enumerate(PROV))
            + c[PROV.index("SouthKivu")] * cluster)


# ---------------------------------------------------------------------------
imported, local, lam_w = {}, {}, {}
for nb in C:
    cum = 0.0
    imported[nb], local[nb], lam_w[nb] = [], [], []
    for k in range(4):
        lam = hazard(nb, k)
        lam_w[nb].append(lam)
        cum += lam
        p_imp = 1.0 - math.exp(-cum)
        imported[nb].append(p_imp)
        local[nb].append(p_imp * Q[nb] * G_K[k])

any_imp, any_loc = [], []
for k in range(4):
    pi = pl = 1.0
    for nb in C:
        pi *= (1.0 - imported[nb][k])
        pl *= (1.0 - local[nb][k])
    any_imp.append(1.0 - pi)
    any_loc.append(1.0 - pl)


def rep(p):
    return max(FLOOR, round(p, 2))


anchor = dt.date.fromisoformat(ANCHOR_DATE)
rows = []
for nb in list(C.keys()) + ["ANY_NEIGHBOUR"]:
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            if nb == "ANY_NEIGHBOUR":
                p = (any_imp if event == "imported_case" else any_loc)[k]
            else:
                p = (imported if event == "imported_case" else local)[nb][k]
            hd = dt.date.fromisoformat(HORIZON_DATES[k])
            rows.append([FORECAST_DATE, ANCHOR_DATE, (hd - anchor).days,
                         SOURCE_COUNTRIES, nb, event, f"+{k+1}",
                         HORIZON_DATES[k], f"{rep(p):.2f}"])

out = os.path.join(REPO, "forecasts", "spread", f"{FORECAST_DATE}_full.csv")
with open(out, "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                 "source_countries", "neighbour_country", "event", "horizon",
                 "horizon_date", "probability"])
    wr.writerows(rows)

# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------
print(f"weekly growth: fitted {RATIO_FIT:.4f} -> damped {RATIO_USED:.4f}")
print("projected DRC weekly confirmed cases +1..+4: "
      + ", ".join(f"{n:.0f}" for n in SOURCE_N) + f" (total {sum(SOURCE_N):.0f})")
print("province split of week +1: "
      + ", ".join(f"{p} {v:.0f}" for p, v in cases_by_province(0).items()))
print()
hdr = (f"{'neighbour':26s}{'lam+1':>8s}{'lam+4':>8s}{'E_hist':>8s}"
       + "".join(f"{'imp'+str(k+1):>8s}" for k in range(4))
       + "".join(f"{'loc'+str(k+1):>8s}" for k in range(4)))
print(hdr)
eh_nonug = 0.0
for nb in C:
    eh = expected(nb, HIST_PROV, HIST_SK_CLUSTER)
    if nb != "Uganda":
        eh_nonug += eh
    print(f"{nb:26s}{lam_w[nb][0]:8.4f}{lam_w[nb][3]:8.4f}{eh:8.3f}"
          + "".join(f"{imported[nb][k]:8.4f}" for k in range(4))
          + "".join(f"{local[nb][k]:8.4f}" for k in range(4)))
print(f"{'ANY_NEIGHBOUR':26s}{'':8s}{'':8s}{'':8s}"
      + "".join(f"{any_imp[k]:8.4f}" for k in range(4))
      + "".join(f"{any_loc[k]:8.4f}" for k in range(4)))
print()
print(f"zero-history check (nine neighbours other than Uganda): "
      f"E[importations to {ANCHOR_DATE}] = {eh_nonug:.3f}, "
      f"P(observe zero) = {math.exp(-eh_nonug):.3f}  [observed: zero]")
e_pc = expected("Uganda", POSTCLOSE)
print(f"Uganda post-closure window 2026-06-22..{ANCHOR_DATE}: "
      f"E = {e_pc:.3f}, P(0) = {math.exp(-e_pc):.3f}  [observed: zero]")
print(f"Uganda whole-outbreak expectation "
      f"{expected('Uganda', HIST_PROV, HIST_SK_CLUSTER):.3f} against 15 realised "
      f"importations, all in the first five weeks (early corridor, now closed)")
print()
print("coherence checks")
ok = True
for nb in list(C.keys()) + ["ANY_NEIGHBOUR"]:
    for event in ("imported_case", "local_transmission"):
        if nb == "ANY_NEIGHBOUR":
            vals = any_imp if event == "imported_case" else any_loc
        else:
            vals = (imported if event == "imported_case" else local)[nb]
        r = [rep(v) for v in vals]
        if any(r[k + 1] < r[k] for k in range(3)):
            print(f"  FAIL monotonic {nb} {event} {r}"); ok = False
        if any(v < 0.0 or v > 1.0 for v in r):
            print(f"  FAIL range {nb} {event} {r}"); ok = False
        if any(v in (0.0, 1.0) for v in r):
            print(f"  FAIL interior {nb} {event} {r}"); ok = False
    if nb != "ANY_NEIGHBOUR":
        for k in range(4):
            if rep(local[nb][k]) > rep(imported[nb][k]):
                print(f"  FAIL local>imported {nb} +{k+1}"); ok = False
for k in range(4):
    for event, per, agg in (("imported_case", imported, any_imp),
                            ("local_transmission", local, any_loc)):
        vals = [rep(per[nb][k]) for nb in C]
        a = rep(agg[k])
        if not (max(vals) - 1e-9 <= a <= sum(vals) + 1e-9):
            print(f"  FAIL bounds {event} +{k+1}: {max(vals)} <= {a} <= {sum(vals)}")
            ok = False
        else:
            print(f"  bounds {event} +{k+1}: {max(vals):.2f} <= {a:.2f} <= "
                  f"{sum(vals):.2f}  OK")
print("  all coherence checks passed" if ok else "  CHECKS FAILED")
print(f"\nwrote {out} ({len(rows)} rows)")
