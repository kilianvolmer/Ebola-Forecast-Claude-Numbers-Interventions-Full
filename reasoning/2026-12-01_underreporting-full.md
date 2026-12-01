# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-12-01  **Information cutoff:** the repository as it stands on 2026-12-01
**Output:** `forecasts/underreporting/2026-12-01_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-12-01_underreporting_model.py` (byte-identical copy at
`forecasts/underreporting/2026-12-01_underreporting_model.py`; either location resolves the repo root
correctly and both write the same file) — it reproduces every number below, asserts every transcribed
figure against the in-repo cumulative series before it is used, prints the sensitivities and runs the
self-check. Deterministic (`numpy` `default_rng` seed 20261201, 600 000 draws; run with `python3.13`,
numpy only — `python3` in this container has no numpy and no scipy is available anywhere, so the
regularised incomplete gamma function is implemented in the script). Re-running it rewrites a
byte-identical CSV (md5 `1fc9ef445b481f74a99d90c14b0e54cb`, verified three times, twice from each
script location).

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that retrospective
reconciliation will still recover. Everything credited back is **pending** (that task); everything left
is the permanent, **never-reported** share estimated here. **This run the boundary moves further towards
"permanent" for the fourth week running**: thirty reporting days (31 Oct – 29 Nov) have now passed since
the 29 October Ituri harmonisation (+314 deaths) without it being absorbed, and INSP has not mentioned
the exercise in any sitrep since n°173 (3 November).

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-11-24_full.csv` (anchor 2026-11-20) and
`reasoning/2026-11-24_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`; nothing is carried
from older reasoning files except where that is stated and the figure is a *previous run's own published
parameter* (the pooled community-death numerator through 20 November, the φ calibration and carried
conditioning gap, strand 2's starting level, the κ deficit, `a`, window 1's clean-day burial/swab
totals and its published pessimistic `s`).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-11-29** | **12 366** | **6 082** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-11-29,12366,6082,3421,,,1194,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The file's last row is 2026-11-29 and it carries **both**, so the
anchor is 2026-11-29 for both metrics. The script asserts the raw cells before any repair — every row of
the window (`RAW["2026-11-21"] … RAW["2026-11-29"]`), the previous anchor
`RAW["2026-11-20"] == ("11762","5775","3240","2036")`, the 2 August cell `RAW["2026-08-02"][1] == "1707"`
used by ρ, the documented 6 November conflict `RAW["2026-11-06"][0] == "10878"` and the 30 October cell
`RAW["2026-10-30"][1] == "5058"` that fixes the series on the **unharmonised** track — and asserts that
no later row exists and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **6 082 / 12 366 = 49.183 %** (49.099 % at the previous anchor — it
  rose for a third week, but by only 0.08 pt);
- recovered 3 421 (+181 over nine days = **20.11/day**, against 26.17/day last period, **−23 %**);
- **2 863 of 12 366 confirmed cases (23.15 %) have no recorded outcome** (23.35 % last run);
- resolved-outcome CFR 6 082 / 9 503 = **64.00 %** (64.06 % last run — essentially unchanged for a
  seventh week);
- suspected cases in isolation **1 194** at the anchor against 2 036 a week earlier (the column runs
  2 208 → 2 124 → 1 161 → 1 092 → 1 248 → 1 183 → 1 160 → 1 222 → 1 194 across the window, i.e. it
  roughly halves between 22 and 23 November). It is reporting-completeness-driven and is used only
  qualitatively.

**The suspected-case columns cannot support the "suspected cases never tested" signal.** The script
prints the last non-blank cell of each: `national_cumulative_suspected_cases` **282 on 2026-08-05**,
`national_cumulative_suspected_deaths` **91 on 2026-07-11**, and
`national_suspected_cases_under_investigation` **14 673 on 2026-08-05**. All three have been blank for
more than three months, and no external source in the repository publishes a suspected-case series. The
isolation column (`national_suspected_cases_in_isolation`) is the only one still populated and it
measures a *stock in isolation*, not a tested/untested split. **This is the one signal the task names
that the permitted evidence simply does not let me quantify** (see §10.13); the alert cascade of §6 is
used as its proxy instead.

Corroborated to the unit by **INSP situation report n°199** for the reporting day of 29 November
(`spread_summary.json`, entry `DRC`): *"records 48 new confirmed cases and 26 confirmed deaths
(14 community deaths and 12 deaths in treatment centres) in three provinces — Ituri (16), Nord-Kivu (31)
and Tshopo (1) — a 25 % decrease on the previous day, for cumulative national totals of 12,366 confirmed
cases and 6,082 confirmed deaths (case fatality 49.2 %); of 419 samples analysed, 48 (11.4 %) were
positive for Bundibugyo virus."*

**Geography at the anchor:** **69 of 178 health zones (38.8 %)** and **249 of 3 104 health areas
(8.0 %)** across eight provinces. One new health zone entered during the window — **Kibirizi
(Nord-Kivu) on 22 November** — ending the previous run's one-week pause; **Ariwara (Ituri) recorded its
first confirmed case since 17 August** on 23 November. Ituri is down to **66.8 % of cumulative confirmed
cases** (68.3 % at the previous anchor), again the lowest reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — exact

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 265 | 3 904 | +237 | +113 | `spread_summary` entry 1, n°199 |
| Nord-Kivu | 3 371 | 1 891 | +316 | +183 | entry 8, n°199 |
| Haut-Uélé | 583 | 245 | +41 | +11 | entry 44, n°198 (no case or death 29 Nov) |
| Tshopo | 119 | 35 | +10 | 0 | entry 46, n°199 |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **12 366** | **6 082** | **+604** | **+307** | **matches the national cumulative exactly** |

The script asserts both sums against the anchor cells and asserts that the provincial increments sum to
the national flow (604 and 307).

### 1.2 In-repo data corrections and source conflicts

* **2026-10-07 and 2026-10-08** — both case/death cells still blank in the CSV. Repaired from the
  itemised sitrep flows (n°146: 59 new confirmations / 37 confirmed deaths; n°147: 58 / 33) off the
  published 2026-10-06 cell, giving **8 787 / 4 242** then **8 845 / 4 275**; the script asserts that
  this lands exactly on the published 2026-10-09 cell (8 845 + 69 = 8 914, 4 275 + 40 = 4 315).
* **2026-10-30 — the series is on the UNHARMONISED track by construction, not by my choice.**
  `DRC_numerical_data_daily_metadata.json` (`github_parser_conflicts`, date 2026-10-30) records
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372", resolution
  "github_retained"`. The script asserts the retained cell.
* **2026-11-06, a documented 1-case source conflict** (`github_value "10878"`, `parser_value "10879"`),
  `github_retained`. Asserted and recorded.
* **No new conflicts in the window** — the metadata conflict list has eleven entries and still ends at
  2026-11-06.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02. Nine days; the
  incidence reconstruction of §3 interpolates the cumulative linearly across them and the script asserts
  the exact list. **No day of the anchor window is missing.**
* **A within-source inconsistency in the published positivity percentages.** On every day the sitrep
  prints "of N samples analysed, k (x %) were positive", but `k/N` reproduces `x` only on five of the
  nine days. It is clearly wrong on 22 November (65/310 = 21.0 % against a printed 17.1 %) and
  25 November (68/369 = 18.4 % against 13.5 %), and slightly off on 24, 26 and 27 November. The pooled
  ratio 604/4 731 is used throughout and the printed percentages are not; the discrepancy is recorded,
  not repaired.

### 1.3 External corroboration (web, cited) — **none covers this window**

`data/context-summaries/screened_reports.json` shows that the anchor window is covered by **INSP daily
sitreps only**. The newest non-INSP vintages in the repository are **AfroWHO 2026-11-15** (external
situation report 27, data as of 15 November) and **Africa CDC 2026-11-17** (SitRep 177). **There is no
WHO external situation report 26 and none 28**, so the weekly WHO series now has a hole on both sides of
report 27 and its week-46 readings are two weeks stale by the anchor. This is a real loss of
independent cross-checking relative to every previous run and is one reason the published intervals
widen (§8, §10.14).

Two web sources corroborate the series at *earlier* dates, both on the **unharmonised** track:

* **ECDC, Ebola outbreak event page, data up to 28 October 2026**: *"a total of 10 274 confirmed cases,
  including 4 992 related deaths"* — the CSV's 2026-10-28 row (`10274,4992`) **to the unit**.
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-12-01).
* **US CDC, Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease
  outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", dated 2 November 2026,
  counts as of 31 October 2026**: 10 498 confirmed cases and 5 107 deaths.
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
  (retrieved 2026-12-01). **This disagrees with the in-repo series**, which gives 10 467 / 5 103 on
  2026-10-31 — CDC is **+31 cases and +4 deaths**. The gap is far too small to be the +314 harmonisation
  and is most likely a different cut-off hour; it is recorded as a minor disagreement with the series
  and not reconciled. The DRC series in `data/processed/` remains the reference for all counts.

The same CDC assessment is the newest **ascertainment** statement available anywhere: it records that
*"the proportion of cases detected is not known"*, repeats Africa CDC's **30–40 %** detection estimate of
20 August 2026 as the only quantitative figure, puts community deaths at **67 %** as of 10 September,
puts cases arising from known contacts at **15–20 %** as of 12 July against a 90 % target, and warns that
*"under-detection and reporting lags or declines could mean that apparent stabilization in cases does not
reflect the true trajectory"*. Web searches on 2026-12-01 found **no outbreak-specific ascertainment
estimate, serosurvey or capture–recapture completeness study newer than the August 2026 set in §6**, and
no BDBV-specific asymptomatic fraction (§10.10).

---

## 2. Anchor period (21 – 29 November 2026, sitreps n°191 – 199) — all nine days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | positives | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|---|
| 21 Nov | n°191 | 59 | 23 | 12 | 752 | 59 | 11 821 | 5 810 |
| 22 Nov | n°192 | 65 | 18 | 4 | 310 | 65 | 11 886 | 5 832 |
| 23 Nov | n°193 | 69 | 22 | 13 | 505 | 69 | 11 955 | 5 867 |
| 24 Nov | n°194 | 66 | 18 | 19 | 514 | 66 | 12 021 | 5 904 |
| 25 Nov | n°195 | 68 | 25 | 14 | 369 | 68 | 12 089 | 5 943 |
| 26 Nov | n°196 | 87 | 25 | 10 | 750 | 87 | 12 176 | 5 978 |
| 27 Nov | n°197 | 78 | 32 | 15 | 566 | 78 | 12 254 | 6 025 |
| 28 Nov | n°198 | 64 | 21 | 10 | 546 | 64 | 12 318 | 6 056 |
| 29 Nov | n°199 | 48 | 14 | 12 | 419 | 48 | 12 366 | 6 082 |
| **window (9 d)** | | **604** | **198** | **109** | **4 731** | **604** | | **307** |

**This is the cleanest window of the series on the count side.** Every reporting day carries a sitrep;
cases reconcile exactly (604 = 12 366 − 11 762); the laboratory positives equal the confirmations to the
unit (604 = 604) for the third week running; the **itemised death split reconciles exactly with the
cumulative movement** (198 + 109 = 307 = 6 082 − 5 775), which it did **not** last week (an itemised
excess of +2); and the provincial increments reconcile exactly on both metrics. There is no reconciliation
item of any kind this window.

* incidence **604/9 = 67.11 cases/day** (64.33 last period, **+4.3 %**); deaths **307/9 = 34.11/day**
  (34.50, **−1.2 % — flat**);
* **incremental CFR 307/604 = 50.83 %** (53.63 % last period, **−2.8 pts**) while the crude cumulative
  CFR rose only 49.099 → **49.183 %**;
* **intra-CTE confirmed deaths flat at 109/9 = 12.11/day** (12.33); community deaths **198/9 = 22.00/day**
  (22.50); **recoveries fell 26.17 → 20.11/day (−23 %)**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **109/290 = 37.59 %**, against 74/231 = 32.0 % last period and 40.9 % the period before. It conditions
  on detection, so it is not contaminated by case ascertainment — but note that it rose **only because
  recoveries fell 23 %**, not because deaths in care rose; see λ in §5;
* **community share of the window's itemised confirmed deaths 198/307 = 64.50 %** (64.59 % last run) —
  **flat**. Daily values ranged 48.6 % (24 Nov) to 81.8 % (22 Nov);
* **32.78 % of the window's confirmations were community deaths confirmed only post mortem**
  (198/604, against 34.97 % last run) — **the first improvement in this indicator in four runs**, though
  still worse than the 32.02 % of two runs ago;
* provincial incremental CFRs: **Ituri 113/237 = 47.68 %** (44.71 % last run, worse), **Nord-Kivu
  183/316 = 57.91 %** (60.51 %, better), Haut-Uélé 11/41 = 26.83 %, Tshopo 0/10 = 0 %;
* cumulative provincial CFRs: Ituri 47.24 %, Nord-Kivu 56.10 %, Haut-Uélé 42.02 %, Tshopo 29.41 %;
* window death weights, used throughout §4: **Nord-Kivu 59.61 %, Ituri 36.81 %, Haut-Uélé 3.58 %,
  Tshopo 0 %** (Tshopo recorded no confirmed death in the window at all). Cumulative death weights are
  very different — **Ituri 64.19 %, Nord-Kivu 31.09 %, Haut-Uélé 4.03 %, Tshopo 0.58 %** — and that
  mismatch is carried as uncertainty §10.3 and printed as a sensitivity.

**No WHO 21-day comparison is available for this window** (no external situation report 28), so the
previous run's WHO framing cannot be refreshed.

---

## 3. Method and the delay-adjusted observed CFR

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate), both defined
against the **published** cumulative counts.

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

The identity is exact and assumption-free. An apparent CFR above the disease's expected CFR measures how
much *worse* case ascertainment is than death ascertainment — the "missed milder cases" signal. It yields
only the **ratio**, so `q` is built bottom-up from where deaths occur and how they are captured (§4), `p`
is recovered from the ratio (§5) and blended with an independent surveillance-funnel + external-anchor
prior (§6), and a final step credits back the share of the currently-missing stock that retrospective
reconciliation will still recover (§7). Everything is propagated by Monte Carlo.

*Note on the direction of `g`.* Because `p = q_gap × CFR_true/CFR_adj` and `CFR_adj` is computed from the
**published** death count, a national aggregation loss on deaths lowers `p` as well as `q`, by the same
factor. That is correct, not a double count: if the published death count misses 7 % of the deaths the
system already knows about, then for a fixed true-CFR benchmark the implied true case total is 7 %
larger, so the published case count captures 7 % less of it.

**Delay adjustment.** `CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed
cases from the repaired in-repo INSP series (cumulative linearly interpolated across the nine absent
reporting days listed in §1.2) and `F` the CDF of the delay from *case report* to *death report*. Because
a majority of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem swab** —
case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with
mean 6 d (sd 4 d), with `w0` set to ρ (§4.1). **This is the step that stops deaths that have not yet
occurred, or not yet been reported, among recent cases from being read as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological assessment
of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434; implemented
as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the denominator correction
`u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-12-01).

* Crude CFR 6 082/12 366 = 0.49183 → **delay-adjusted CFR = 0.49842** at `w0 = 0.6204, μ = 6 d`
  (0.49755 last run).
* Effective denominator **12 202.6 of 12 366 reported cases (98.68 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.49441** (`w0 = 0.78, μ = 4`) to **0.50516** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.49842, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  23.15 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.00 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (6 082+314)/12 366 = **51.72 %**. That
  is carried in `g`, not in CFR_adj's centre.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 21 Nov | 23/35 = 65.7 % | `spread_summary.json` entry `DRC` (n°191) |
| 22 Nov | 18/22 = 81.8 % | (n°192) |
| 23 Nov | 22/35 = 62.9 % | (n°193) |
| 24 Nov | 18/37 = 48.6 % | (n°194) |
| 25 Nov | 25/39 = 64.1 % | (n°195) |
| 26 Nov | 25/35 = 71.4 % | (n°196) |
| 27 Nov | 32/47 = 68.1 % | (n°197), corroborated in `context_summary.json` entry 141 |
| 28 Nov | 21/31 = 67.7 % | (n°198) |
| 29 Nov | 14/26 = 53.8 % | (n°199) |
| **Pooled flow 21 – 29 Nov** | **198/307 = 64.495 %** (64.593 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 29 Nov** | **2 661/4 144 = 64.213 %** (2 463/3 837 = 64.191 % last run, + 198/307) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** — unchanged, now two weeks stale | `context_summary.json` entry 141 |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |
| CDC CFA scenario assessment, as of 10 Sep | 67 % of deaths in the community | CDC CFA, 2 Nov 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.642133 × (6 082 − 1 707)) / 6 082 = (945.68 + 2 809.33)/6 082 = 0.617397
```

**ρ is the same documented, fixed blend the nine previous runs used** (the weights were chosen so the rule
reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not rule):

```
ρ = 0.65 × 0.617397 (cumulative-consistent) + 0.22 × 0.644951 (current flow) + 0.13 × 0.594142 (WHO week)
  = 0.401308 + 0.141889 + 0.077238 = 0.620436  →  0.620
```

→ **ρ ~ N(0.620, 0.058) truncated [0.46, 0.82]**, against 0.620 (sd 0.058) last run — **flat to three
decimals**. The sd is **held**. The justification the previous run arrived at — that the dispersion is
genuine period-to-period volatility rather than measurement conflict — is confirmed directly by this
window's own daily spread, 48.6 % to 81.8 % with a between-day sd of **0.096** on nine observations
(standard error of the window mean ≈ 0.032); adding cross-instrument uncertainty, 0.058 is if anything
slightly tight, and the WHO leg being two weeks stale argues the same way. It is not widened, because
widening ρ has only a second-order effect (the ρ sensitivity is the smallest of the five death-side
inputs), but §10.8 records it.

### 4.2 `a` — capture inside a CTE

Near-complete: those patients are already confirmed inpatients with recorded outcomes. →
**Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**, unchanged across all runs.

### 4.3 `s` — capture probability of a death in the non-CTE stream

(alert raised → burial team reaches the body → post-mortem swab taken → tested.)

The same 2 × 2 bracketing design as previous runs — one branch biased **down**, one **up**, each averaged
death-weighted and pooled-weighted:

* **branch A — swabs ÷ published burial ALERTS.** Biased **down**: an alert postponed and swabbed two
  days later counts once in the numerator and twice in the denominator, and not every alerted body is an
  Ebola-relevant death.
* **branch B — swabs ÷ bodies actually REACHED** (bodies explicitly counted where published, otherwise
  the day's completed burials). Biased **up**: it conditions on reaching the body, so refusals, seizures
  and non-interventions are excluded from the denominator.

**Repair rule (i) — alert denominator — was NOT needed this window.** Where a sitrep prints a completion
percentage, burials ÷ published alerts must reproduce it, and this window it does on every day that
prints one: Ituri 56/78 = 71.8 % (printed 72 %), 51/83 = 61.4 % (61 %), 48/74 = 64.9 % (64.9 %),
69/100 = 69 % (69 %), 59/81 = 72.8 % (72 %), 62/76 = 81.6 % (81.6 %); Haut-Uélé 3/4 = 75 % (75 %).

**Repair rule (ii) — partial swab sub-counts — remains the dominant judgement.** A published swab count
strictly between zero and **25 %** of the same day's burial count is treated as one pillar's contribution
rather than the day's total, and the day is dropped; **a published zero is kept** as a genuine failure.
On every clean day except Tshopo's, swabs run at 66.7–100 % of burials (Ituri 91.1 %, 82.4 %, 90.3 %; Nord-Kivu 98.3 %, 93.9 %, 88.8 %; Haut-Uélé 80 %, 100 %, 66.7 %); Tshopo's single clean day sits at 36.4 %, above the 25 % threshold, and is kept. The rule drops **six province-days**:

| Dropped day | alerts | burials | swabs | swabs ÷ burials |
|---|---|---|---|---|
| Ituri 25 Nov | 74 | 48 | 9 | 18.8 % |
| Ituri 26 Nov | 100 | 69 | 17 | 24.6 % |
| Ituri 27 Nov | 81 | 59 | 5 | 8.5 % |
| Nord-Kivu 21 Nov | 84 | 72 | 5 | 6.9 % |
| Nord-Kivu 25 Nov | 77 | 52 | 1 | 1.9 % |
| Haut-Uélé 27 Nov | 71 | 58 | 7 | 12.1 % |

A further **sixteen province-days publish no swab count at all** and are therefore unusable: Ituri 22, 24
and 29 Nov; Nord-Kivu 23, 26, 28 and 29 Nov; Haut-Uélé 24, 25, 26, 28 and 29 Nov; Tshopo 23, 25, 26, 28
and 29 Nov. **Only 10 of 36 province-days (27.8 %) are usable, against 16 of 24 (66.7 %) last window.**
Three of the unusable days (Haut-Uélé 25, 28 and 29 November: 5 swabs of 6 burials, 5 of 5, 5 of 5) would
have *raised* branch A had an alert count been printed, so the exclusion is not one-sided.

**The independent falsification check is weaker this window than last.** Comparing each dropped day's
published swab count with the same province's same-day community deaths confirmed by post-mortem swab:

| Dropped day | published swabs | community deaths confirmed by swab, same province, same day | implied post-mortem positivity |
|---|---|---|---|
| Nord-Kivu 25 Nov | 1 | **19** | **1 900 % — arithmetically impossible** |
| Nord-Kivu 21 Nov | 5 | **12** | **240 % — impossible** |
| Ituri 27 Nov | 5 | **11** | **220 % — impossible** |
| Ituri 25 Nov | 9 | 5 | 55.6 % — far above any plausible ceiling (~35 %) |
| Ituri 26 Nov | 17 | 4 | 23.5 % — **plausible; NOT falsified** |
| Haut-Uélé 27 Nov | 7 | 0 | 0 % — **plausible; NOT falsified** |

So **three of six dropped days are arithmetically impossible as totals, one is implausible, and two are
not falsified at all** — against five of five falsified last week. On the kept days the same ratio is
entirely plausible throughout: Ituri 10/51 = 19.6 %, 12/42 = 28.6 %, 12/56 = 21.4 %; Nord-Kivu
11/57 = 19.3 %, 11/77 = 14.3 %, 21/79 = 26.6 %. The weaker falsification is one of the two reasons the
lower tail of `s` is widened below.

**CHANGE THIS RUN, NAMED AND MOTIVATED: `s` is measured on a ROLLING TWO-WINDOW POOL of clean
province-days (15 – 29 November) rather than on the single window.** The previous run's own uncertainty
#2 recorded that *"the death factor series is now 1.32 → 1.28 → 1.34 → 1.26 over four runs; the
oscillation is wider than the underlying machinery plausibly moves, which is itself a warning that the
weekly instrument is noisy."* This window the instrument is thinner than it has ever been (10 usable
province-days of 36), and the single-window read would have moved `s` by a further **+0.047** in one
week. Pooling the last two windows' clean-day numerators and denominators is the standard response to a
noisy weekly instrument, it changes no definition, and it damps rather than amplifies. Window 1's
clean-day totals are the previous run's own published figures; window 2's are transcribed from
`npi_summary.json` and asserted in the script. The single-window value is printed as a sensitivity.

| Province | two-window swabs | alerts (A) | ratio A | bodies reached (B) | ratio B | two-window death weight |
|---|---|---|---|---|---|---|
| **Ituri** (15–17, 21, 23, 28 Nov) | 218+149 = **367** | 313+237 = **550** | **66.727 %** | 286+186 = **472** | **77.754 %** | 0.36770 |
| **Nord-Kivu** (15–17, 20, 22, 24, 27 Nov) | 234+213 = **447** | 317+250 = **567** | **78.836 %** | 253+229 = **482** | **92.739 %** | 0.58560 |
| **Haut-Uélé** (15–17, 19–23 Nov) | 22+9 = **31** | 32+12 = **44** | **70.455 %** | 26+11 = **37** | **83.784 %** | 0.04280 |
| **Tshopo** (15–17, 19, 27 Nov) | 8+4 = **12** | 40+11 = **51** | **23.529 %** | 51 | **23.529 %** | 0.00389 |

Window 2's clean-day components, for traceability: Ituri 21 Nov 51 swabs / 78 alerts / **73 bodies**
(the sitrep prints *"51 of 73 bodies swabbed"*, so 73 is an explicitly published body count), 23 Nov
42/83/51, 28 Nov 56/76/62; Nord-Kivu 22 Nov 57/67/58, 24 Nov 77/89/82, 27 Nov 79/94/89; Haut-Uélé 21 Nov
4/5/5, 22 Nov 3/4/3, 23 Nov 2/3/3; Tshopo 27 Nov 4/11/11. For Tshopo branch B is set equal to branch A
and documented, as in every previous run: its failures occur **at the body** (swab failures, mortuary
handling, absent families, community refusal), so conditioning on "body reached" does not help there.

```
death-weighted A = 0.36770×0.66727 + 0.58560×0.78836 + 0.04280×0.70455 + 0.00389×0.23529 = 0.73810
death-weighted B = 0.36770×0.77754 + 0.58560×0.92739 + 0.04280×0.83784 + 0.00389×0.23529 = 0.86576
pooled-weighted A = (367+447+31+12)/(550+567+44+51)  = 857/1 212 = 0.70710
pooled-weighted B = 857/(472+482+37+51)              = 857/1 042 = 0.82246
s_raw = mean of the four                                                    = 0.78335   (prev 0.76307)
```

#### 4.4 Capture–recapture margin — **not re-evaluable this window; the 17 November gap is carried**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The community-engagement pillar last
published a **death sub-count** of its community alerts on **9 November** (*"335 community alerts were
notified, including 43 deaths"*); in the 21–29 November window it publishes only a bare alert count
(61 on 25 November, Ituri). The bound is therefore **not re-evaluable**, and the 17 November
conditioning gap is carried forward, as previous runs did whenever the bound was unavailable:

```
conditioning gap (17 Nov) = 69/103 − 69/116.6 = 0.66990 − 0.59202 = 0.07788   (carried)
margin = φ × gap × Ituri two-window death weight = 0.3419 × 0.07788 × 0.36770 = 0.00979
s = 0.78335 − 0.00979 = 0.77356
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs so that the rule
reproduces that run's published flat margin from its own inputs. The margin is worth only 0.01 on `s`
and nothing at two decimal places on the death factor (the script prints `s` with no margin at all:
death factor 1.25 against the published 1.26).

**This margin is the only term that corrects for the fact that both branches condition on a burial alert
having been raised.** `A` is swabs ÷ alerts and `B` is swabs ÷ bodies reached; neither denominator
contains deaths for which no alert was ever raised. The design therefore treats `s` as "capture given an
alert" and corrects for the alert-coverage gap only through this small φ·gap term. That is an inherited
structural optimism, recorded in §10.4.

**Lower tail — the rule the previous run introduced is kept and extended to the pooled basis.** The 5th
percentile of `s` is pinned to the alternative reading in which **every dropped partial sub-count day is
taken as a genuine total**. Window 2's all-days-re-included reading is computed in the script
(Ituri 180/492/362, Nord-Kivu 219/411/353, Haut-Uélé 16/83/69, Tshopo 4/11/11 → **0.49191**); window 1's
is the previous run's own published **0.52332** (its dropped days' alert denominators are not in the
repository text, so the two windows' pessimistic readings are averaged rather than pooled):

```
S_P05 = mean(0.52332, 0.49191) = 0.50762
absolute lower width = 0.77356 − 0.50762 = 0.266     (prev run's width 0.230)
```

The width is **deliberately wider than last week's** for two named reasons: only 10 of 36 province-days
are usable, and two of the six dropped days are not independently falsified.

→ **`s` ~ Beta(6.187, 1.811), mean 0.774, median 0.797 (90 % 0.509–0.958)**, against 0.753
(0.523–0.929) last run.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: **no margin at all** `s` = 0.783, death factor **1.25×**; **this window only (not pooled)**
`s` = 0.800, **1.24×**; **branch A alone, two-window death-weighted** `s` = 0.728, **1.31×**; **branch B
alone** `s` = 0.856, **1.19×**; **the dropped sub-count days re-included on the pooled basis** `s` = 0.604,
**1.49×**; **re-included on this window alone** `s` = 0.492, **1.72×**; **cumulative rather than window
death weights** `s` = 0.754, **1.28×**; **held at last run's 0.753**, **1.28×**.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body) and
from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from 3 436
to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372) remains the
only measurement of it.

**What the new window adds — two facts, both pointing the same way, for the fourth week running.**

1. **Thirty reporting days (31 Oct – 29 Nov) have now passed with no re-absorption** (21 at the previous
   anchor). Ituri's published cumulative runs 3 791 → 3 804 → 3 815 → 3 832 → 3 843 → 3 854 → 3 863 →
   3 879 → 3 895 → **3 904**, each step **exactly** the day's itemised deaths off the unharmonised base;
   the script asserts all nine steps.
2. **INSP has not mentioned the exercise since n°173 (3 November).** A text search of all four summary
   files finds no reference to it in any sitrep n°174–199; the newest reference of any kind is Africa
   CDC's continental brief of 1 November.

What the window does **not** add is any new external vintage: there is no WHO sitrep 28, no ECDC update
and no Africa CDC brief covering 21–29 November, so the "other aggregators decline it" evidence is
simply one week older rather than stronger. The decay rule is therefore applied *pro rata* for elapsed
time only, not accelerated.

```
Ituri gap rate            = 314 / 3 750 = 0.083733
Ituri share of national confirmed deaths at the anchor = 3 904 / 6 082 = 0.641894   (0.656450 last run)
1 − g = harm_real × 0.083733 × (0.641894 + e × 0.358106)
```

* **`P_HARM_REAL` = 0.68 — CUT from 0.72 by the documented rule**: −0.03 per further week of continued
  silence, floored at 0.60, applied pro rata over the nine extra reporting days
  (0.72 − 0.03 × 9/7 = 0.6814 → **0.68**). *For:* the exercise was formal and province-wide. *Against:*
  INSP reverted the next day and has now been silent for four weeks; WHO, ECDC and Africa CDC do not
  carry it; the originating report's own provincial table gave 3 769 where its highlights gave 3 750, a
  19-death internal inconsistency. The remaining 0.32 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 35.81 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9361, 90 % [0.9212, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93126**. End-point sensitivities printed by the script: `g` = 1.000 (harmonisation spurious)
→ case factor **1.72×**, death factor **1.21×**; `g` = 0.9163 (Ituri's rate applied nationally) →
**1.81×** and **1.28×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026, *Notes from the Field: The
First 100 Days of Five Ebola Outbreaks*, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>, retrieved
2026-12-01) independently supports a pre-detection deficit, recording that this outbreak *"had more cases
at detection than the comparison outbreaks did"*; CDC's CFA scenario assessment of 2 November 2026 says
the same in its own words (*"transmission probably began several months before the outbreak was
detected"*). This is a **fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − 134.64 / 6 082 = 1 − 0.022137 = 0.977863
```

→ **κ ~ N(0.978, 0.028) truncated [0.86, 1.0]** (0.977 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies a
**true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.620436 × 0.969935) / (0.379564 × 0.773565) = 0.601782/0.293627 = 2.04948
q_field  = κ · (a + s·R)/(1 + R) = 0.977863 × (0.969935 + 0.773565 × 2.04948)/3.04948
         = 0.977863 × 2.555342/3.04948 = 0.977863 × 0.837959 = 0.81941
q_gap    = g · q_field = 0.931260 × 0.81941 = 0.76308     (MC median 0.7848)
```

→ **q_gap (current death gap) = MC median 0.785 (90 % 0.568–0.908)**, i.e. a current-gap death factor of
**1.27×**, against 0.764 / 1.31× last run. Of the five inputs, `s` **+0.020** carries most of the
movement; κ **+0.001**, ρ **+0.000**, `a` unchanged, and `g` is a touch higher (**+0.002** at the median
draw) because Ituri's share of national deaths fell, partly offset by the lower `P_HARM_REAL`.

---

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus = 32.8 %
(95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all species pooled
60.6 %; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source:* Izudi J, Bajunirwe F, *Case fatality rate
for Ebola disease, 1976–2022: a meta-analysis of global data*, J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as **N(0.328, 0.0367)**
from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, CFR 54.8 %; but **ETC-treated
  confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and community-detected *confirmed*
  22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples, ~25 %
  crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.10 → 1.11**, sampled as
**N(1.11, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 49.2 % CFR has
to be explained by missed mild cases, so a **lower λ pushes case underreporting up**.

*The two lethality signals point opposite ways this week, and the net is a return to the series centre.*

*Upward*
* **In-facility resolved lethality rose 32.0 % → 37.6 %** (109 of 290 resolved in-facility outcomes).
  This is the cleanest lethality signal available because it conditions on the patient having been
  detected and admitted — but it rose **entirely on the denominator**: intra-CTE deaths were flat
  (12.33 → 12.11/day) while **recoveries fell 23 %** (26.17 → 20.11/day). A fall in recorded recoveries
  is at least as likely to be a reporting artefact as a severity signal.
* **Ituri's incremental CFR rose 44.7 → 47.7 %** and the crude cumulative CFR rose 49.099 → 49.183 %.
* Care quality is still degraded at the periphery (weak reception capacity listed for Bambu, Fataki,
  Lolwa, Mandima, Kilo and Biakato; Bas-Uélé still isolating suspects in ordinary health facilities),
  which raises *observed* lethality without implying higher intrinsic severity.

*Downward*
* **The national incremental CFR fell 53.6 % → 50.8 %**, a 2.8-point fall on a 604-case denominator.
* **Nord-Kivu's incremental CFR fell 60.5 % → 57.9 %** even though the province now carries 59.6 % of the
  window's deaths.
* **Bed pressure eased in the epicentre**: Ituri's overall occupancy ran 31–36 % through the window
  (395, 386, 386, 369, 367 patients at beds on 25–29 November), so the central saturation reported in
  earlier runs has relaxed.
* The resolved-outcome CFR is flat at 64.0 % for a seventh week.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 → 1.10 → 1.12 → 1.10 → **1.11**. It
continues to oscillate within ±0.02 of 1.11 and is read as stable, not trending; this run simply returns
it to the centre of that band because the two signals cancel.

→ **CFR_true = 0.328 × 1.11 = 0.36408** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36408/0.49842 = 0.73047**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here.

→ **p_cfr = q_gap × p/q**, MC median **0.560** (90 % 0.374–0.764; 0.544 last run). The `p/q` ratio itself
has MC median **0.729** (90 % 0.553–0.940).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.761, 3.686), mean 0.505, median 0.506 (90 % 0.221–0.787)**, the net of four named movements off
last run's 0.533:

```
strand 2 = 0.533  −0.012 (testing)  −0.012 (cascade)  +0.006 (community)  −0.010 (periphery)
         = 0.505
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.220.

**(−0.012) Testing: both legs unfavourable — the mirror of the symmetric credit rule.**

| Indicator | Anchor period 21 – 29 Nov (9 days) | Previous week 15 – 20 Nov | Direction |
|---|---|---|---|
| **National samples analysed per day** | **525.7** (4 731 over 9 d) | 602.0 | **worse, −12.7 %** |
| **National test positivity** | **604/4 731 = 12.77 %** | 10.69 % | **worse, +2.08 pts** |
| Daily samples | 752, 310, 505, 514, 369, 750, 566, 546, 419 | 435–753 | far more volatile |

The previous run's rule applies **±0.015** when both legs move together; the debit is tempered to −0.012
because INSP states explicitly that the daily total covers *"only the laboratories that transmitted their
data"*, so part of the throughput fall is reporting completeness rather than testing. The absolute level
still matters more than the direction: ~526 samples/day against a laboratory network WHO put at over
5 000 samples/day across 30 laboratories means the testing net is nowhere near saturating the infection
stream. Caveats recorded and not credited: **only 3 of Haut-Uélé's 13 laboratories (23 %) functioned on
21, 22, 25 and 29 November**; **26 of the 50 samples received at the Buta laboratory (Bas-Uélé) on
26 November were declared non-conforming (52 %)** for want of accompanying forms and haemolysis; 65 of
Ituri's 231 samples of 27 November were still under analysis; Nord-Ubangi had 21 samples still in the
health zones on 26 November and a single functional device. Against that, **all 15 of Ituri's
laboratories were functional on 28 November (100 %)** after two had been suspended for insecurity on
25 November.

**(−0.012) The alert cascade worsened on four of five measured legs.**

| Indicator | Anchor period (9 d) | Previous week | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled)** | 35 478 = **3 942.0/day** | 4 151.5/day | **worse, −5.0 %** |
| **Alert verification (INSP)** | **100 % on every day** | 100 % | flat |
| **Validated as suspected cases** | 3 942/35 478 = **11.11 %** | 12.3 % (24 Nov reading) | lower |
| **Transfer of validated suspects to a CT/CTE** | 1 907/3 942 = **48.38 %** | 51.56 % | **worse, −3.2 pts** |
| **Contact follow-up (INSP, pooled)** | 268 428/340 344 = **78.87 %** | 82.46 % | **worse, −3.6 pts** |

Daily contact follow-up: 80.4, 75.7, 77.6, 85.1, 82.1, 79.2, 77.6, **74.4**, 77.8 % — below the 95 %
operational threshold on every single day, with **Nord-Kivu the lowest province on six of the nine days
and reaching 67.8 % on 25 November**. Daily alerts: 2 931, 3 580, 4 739, 3 629, 4 844, 5 004, 4 879,
**2 380**, 3 492. **On 28 November Nord-Kivu transmitted no alert data at all** — INSP's national table
covers only six provinces and carries blanks for the province that notified 26 of the day's 64 confirmed
cases — and the province resumed on 29 November with 1 666 alerts, a 47 % single-day jump in the national
total. Sud-Ubangi transmitted no contact-follow-up data on any day of the window.

**(+0.006) The community stream improved on the one signal that is specifically about case-finding.**

* **Post-mortem-only confirmations fell 34.97 % → 32.78 %** — the **first improvement in four runs** in
  the most direct observable of case-finding failing. Just under a third of the week's confirmations were
  still of people never detected alive.
* **The INSP community share of confirmed deaths is flat at 64.50 %** (64.59 %).
* Tshopo's community-engagement pillar is working: on 27 November **all 161 community alerts were
  notified and all 7 notified resistances were overcome**, including six sample collections at Lubunga, a
  swab at the Rekapi morgue and a mediation at Mangobo that obtained authorisation to swab a deceased
  woman; on 28 November resistance to investigating the Christ-Roi suspected case at Kabondo was broken.
* Partly offsetting: INSP continues to record late presentation (five of Ituri's 93 admissions of
  27 November arrived in an advanced phase), and WHO's week-46 reading cannot be refreshed.
* The credit is small because it rests on one indicator and because the window is nine days against six.

**(−0.010) The periphery degraded again, and this time through violence as much as resourcing.**

*Debits:*
* **All response activities in the Bafwasende health zone (Tshopo) remain suspended** for persistent
  insecurity and threats, following **the assassination of a community health relay (RECO)** — the zone
  is outside the reach of the response entirely.
* **The PK12 Isiro point of control (Viadana, Bas-Uélé) was destroyed on 26 November** by striking
  motorcycle-taxi drivers, which INSP itself qualifies as a critical security incident; a crossing is
  lost to screening.
* **Avakubi (Nia-Nia, Ituri), Iga-Barriere (Nizi, Ituri) and Butuhe (Nord-Kivu) remained non-functional
  for insecurity on every day of the window**, Butuhe for some ten weeks since a provider was killed.
* **Post-mortem ascertainment failed outright at the crossings**: on **21 November not one of the
  lifeless bodies intercepted at any province's points of control was swabbed or secured**, one of them
  at Pk25 Koteli (Bas-Uélé) because a *grève sèche* of the health-centre providers blocked swabbing; on
  **29 November the two bodies intercepted at Haut-Uélé's crossings were neither swabbed nor secured
  (0 of 2)**, a gap INSP flags in its own words as *"a critical health-security gap to be investigated"*.
* **Unauthorised departures from isolation surged in Bas-Uélé**: 9 of the day's 21 exits on 24 November
  were departures without authorisation **and without any laboratory result**, with further cases on 25
  and 27 November; Ituri recorded 2, 5 and 3 discharges without medical advice on 24, 25 and 27 November
  and Nord-Kivu 2 on 29 November. Those people leave the system with their status unknown.
* **Refusals and resistance continued to defeat the burial pillar**: four bodies neither swabbed nor
  secured in Nord-Kivu on 21 November after the body bag was refused at Kalunguta and Musienene; three
  unsecured and two neither secured nor swabbed on 23 November; three failures on 27 November at
  Musienene, Mutwanga and Kalunguta; family resistance blocked a swab at Wamba on 23 November; Haut-Uélé
  recorded refusals of swabbing **despite families' initial agreement**, and the stoning of a response
  vehicle, on 29 November; community resistance at Watsa broadened to ring opening and decontamination.
* **Strikes spread**: Bas-Uélé providers (21, 23 November), Tshopo health agents (21, 22 November),
  Tchomia (Ituri) infection-prevention work (24 November), and a providers' strike plus demotivated
  community relays for want of payment in Sud-Ubangi (24 November), where INSP lists *"weak upward
  reporting of community data"* among the province's challenges.
* **Point-of-entry reporting completeness** was 56 % in South Kivu (5 of 9), 57–71 % in Haut-Uélé and
  80 % in Sud-Ubangi (4 of 5) on 21–23 November.
* **One new health zone entered** (Kibirizi, Nord-Kivu, 22 November) and Ariwara reactivated after
  98 days.

*Credits that halve the debit from −0.020:*
* **Ituri's 15 laboratories were all functional on 28 November**; its point-of-entry pillar recorded its
  **75th positive case** (a living alert at Mudzi Bala notified 24 November, confirmed 25 November) and
  intercepted two further bodies at Mudzibala and Ombayi on 24 November.
* **Tshopo's community pillar resolved every resistance and every rumour it notified** (§ above) and its
  burial pillar handled 7 of 7 alerts on both 28 and 29 November.
* **Bed pressure eased** in the epicentre (Ituri 31–36 % occupancy), so central admission is no longer
  the binding constraint it was.
* Bas-Uélé completed a burial on 28 November (including a body in a state of putrefaction at PK 17) and
  took 22 swabs at Buta and Ganga on 26 November, after weeks of zeros.

**External ascertainment anchors.** Web checks on 2026-12-01 again found **no newer outbreak-specific
ascertainment estimate**, serosurvey or capture–recapture completeness study. The only addition is the
**US CDC CFA scenario assessment of 2 November 2026** (§1.3), which re-publishes Africa CDC's August
30–40 % figure as the only quantitative detection fraction and states the proportion detected *"is not
known"* — i.e. it confirms the set rather than extending it. Their level adjustment (−0.025 for the
Africa CDC / INRB / Imperial estimate) is already inside the 0.533 this run starts from.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already exceed
  10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection fraction of
  **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc> (21 Aug 2026).
* **US CDC CFA scenario assessment, 2 November 2026** (data to 31 Oct): detection fraction unknown;
  carries the Africa CDC 30–40 %; 15–20 % of cases from known contacts (12 Jul); 67 % of deaths in the
  community (10 Sep).
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
* **WHO (Chikwe Ihekweazu), 12 July 2026** — *"anywhere between two to four times the number of cases
  that we're finding is probably the true scale of the outbreak"*, i.e. 0.25–0.50; same report,
  *"between 70 and 80 per cent of new cases today are still coming from outside of contact lists in the
  Bunia area"*. <https://www.arabnews.com/node/2650427/world> (retrieved 2026-12-01).
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×" the
  confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516 reported
  suspected cases; >1 000 not excluded. The method is explicitly a back-calculation from reported deaths
  *"assumed to be more completely captured than cases"* — the same asymmetry this forecast estimates
  directly.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×** reported
  cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally symptomatic
  ones this forecast excludes, §10.10).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 29 November the confirmed count rose roughly
hundredfold and the laboratory network reached 30 sites.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **CDC MMWR 75(37), 24 September 2026** — first-100-day comparison across five Ebola outbreaks; notes
  this outbreak had **more cases at detection** than the comparators.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak, *"the
  actual incidence is substantially greater than reported count"*.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified 99 % of
  case-patients with any contacts but only **48–49 %** of case-patients with infected contacts.
* **Gignoux E, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014 capture–recapture: reporting
  ≈ **0.26 (0.20–0.37)**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  community burials: 0.27–0.68 in October 2014 rising to **≥ 0.83 by 30 March 2015**.
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

→ **p_gap (current case gap) = MC median 0.531 (90 % 0.364–0.699)**, a current-gap case factor of
**1.88×** (1.88× last run — unchanged).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — cut again, by a stated rule.** `β_cases ~ Beta(1.160, 27.837), mean 0.040, median 0.030
(90 % 0.003–0.112)`, **cut from mean 0.045**.

*Stock–flow calibration.* **This window has no reconciliation item at all, on either metric** — cases,
laboratory positives, the itemised death split *and* the provincial increments all reconcile to the unit
(§2) — against a missing stock of `12 366/0.531 − 12 366 ≈ 10 920` cases, so the mechanical β is **0** for
the third consecutive week, and for the first time the *death* side reconciles exactly too (last window
carried a +2 itemised excess). Rule applied and recorded for future runs: **−0.005 per further
exactly-reconciling window, floored at 0.025**. The floor exists because (i) the flow is demonstrably
lumpy — the 22 July Ituri/Nord-Kivu database integration moved cases 2 536 → 2 905 and deaths
1 033 → 1 269 in a single day — and (ii) end-of-outbreak retrospective review has recovered cases before
in this very outbreak (45 previously unnotified community deaths at Mongbwalu). Sensitivity printed by
the script: at last run's 0.045 the case factor is **1.79×**; at β = 0 it is **1.86×**.

**Deaths — the structured credit is kept and its recovery rate decays again under the stated rule.** The
missing death stock is split:

```
D_true          = D_pub / q_gap                        (6 082 / 0.7848 → ≈ 7 750 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                 (≈ 449 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 219 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.290, 5.368), mean 0.38, median 0.37 (90 % 0.14–0.65)` — LOWERED from mean 0.47 by the
  documented decay rule** `r_g ← max(0.85^(weeks) × r_g_prev, 0.30)`, i.e. a 15 %-per-week hazard-style
  discount for continued non-absorption, applied pro rata over the nine extra reporting days
  (0.47 × 0.85^(9/7) = 0.381 → **0.38**), floored at 0.30 because end-of-outbreak retrospective
  reconciliation is a real channel in DRC Ebola responses and the exercise covered 97 % of Ituri's health
  zones. **This is the exact boundary with the late-reporting task.** Since the previous run: **nine
  further reporting days passed with no re-absorption, thirty in all**, and INSP's silence reached four
  weeks. No new external vintage covers the window, so the rule is applied for elapsed time only and not
  accelerated.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the ordinary
  low rate.

This yields an **effective death backfill credit of median 0.089 (90 % 0.009–0.241)**, against 0.108 last
run. The script prints the end points: with **no credit at all** for the harmonised deaths (`r_g` = 0) the
death factor is **1.30×**; at last run's `r_g` = 0.47 it is **1.26×**; with **full recovery** (`r_g` = 1)
it is **1.21×**.

**Why the asymmetry is justified.** The harmonisation added **no cases** (Ituri's case count moved
7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side is
therefore purely inferential — it raises the estimated true death total and hence, at a fixed true CFR,
the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.550      (p_gap 0.531 + β_cases credit)
q_DRC  MC median 0.808      (q_gap 0.785 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.550** (0.422–0.677) | 0.386–0.712 | **1.82×** (1.48–2.37 / 1.40–2.59) |
| **deaths** | **0.808** (0.651–0.901) | 0.595–0.919 | **1.24×** (1.11–1.54 / 1.09–1.68) |

Equivalently `underreporting_rate` medians **0.450** (cases, 80 % 0.323–0.578) and **0.192** (deaths,
80 % 0.099–0.349).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **22 485** (90 % 17 359–32 015) ⇒ ≈ **10 119 cases never captured**;
true deaths ≈ **7 528** (90 % 6 617–10 217) ⇒ ≈ **1 446 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **34.5 %** (MC median, 90 % 25.2–43.9 %), close
to the benchmark 32.8 % × 1.11 = 36.4 % by construction of the identity (the shortfall is the asymmetric
backfill credit, which adds relatively more to the death numerator than to the case one) — while the
*observed* confirmed CFR of 49.2 % is fully explained by ~45 % of cases and ~19 % of deaths never being
captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's INRB/Imperial
modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is more optimistic
than that model's *rate* but consistent with its *level* having grown with the confirmed count
(5 105 → 12 366 confirmed over fourteen weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.47× better than cases** (was 1.43×) because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the usable days of the last
two windows Nord-Kivu swabbed 447 of the 482 bodies its teams reached (92.7 %), Ituri 367 of 472 (77.8 %)
and Haut-Uélé 31 of 37 (83.8 %). A corpse that a burial team reaches in a monitored health zone is
usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 48.4 % of validated suspected cases were transferred** to a transit or treatment
centre (down from 51.6 %); contact follow-up ran at **78.9 % against a 95 % operational threshold** (down
from 82.5 %), below 80 % on six of nine days and at 67.8 % in Nord-Kivu on 25 November; **Nord-Kivu
transmitted no alert data at all on 28 November**; national test positivity rose to **12.8 % on ~526
samples/day** against a capacity of >5 000; Bas-Uélé let 9 of 21 isolation exits leave unauthorised and
untested in a single day; a whole health zone (Bafwasende) is suspended after a community relay was
assassinated; a control point was destroyed by strikers; three strategic control points stayed closed for
insecurity; and — most directly — **32.8 % of the period's confirmations were of people confirmed only
after they had died**. Mild and moderate illness is invisible to that funnel. Independently, CDC's MMWR
and its CFA scenario assessment both record that only **15–20 % of newly confirmed cases had been
previously identified as contacts**, and WHO that **70–80 % of new cases come from outside contact
lists**.

The ratio widened from 1.43× to 1.47× because this week's death-side movement (`s` up) helps deaths
directly while the case-side funnel moved the other way (strand 2 down 0.028).

---

## 9. What changed since the 2026-11-24 prior, and why

| Item | 2026-11-24 | 2026-12-01 | Why |
|---|---|---|---|
| Anchor | 2026-11-20, 11 762 / 5 775, crude CFR 49.099 % | **2026-11-29, 12 366 / 6 082, crude CFR 49.183 %** | the series advanced nine days |
| Window quality | 6 days; cases and lab positives reconciled exactly; itemised death split exceeded the cumulative by 2 | **9 days; cases, lab positives, the itemised death split AND the provincial increments all reconcile EXACTLY** | the cleanest window of the series; **no reconciliation item of any kind** |
| Data repairs | 10-07/10-08 blanks; 10-30 at 5 058; 11-02 absent | **unchanged — no new conflicts; conflict list still ends 11-06** | — |
| **External corroboration** | WHO ext. sitrep 27; ECDC ×2; Africa CDC SitRep 177 | **NONE covers the window** — newest vintages are AfroWHO 15 Nov and Africa CDC 17 Nov; no WHO sitrep 28 | a real loss of independent cross-checking; intervals widen |
| New external source | — | **US CDC CFA scenario assessment, 2 Nov 2026**: detection fraction *"not known"*, carries Africa CDC's 30–40 %; counts as of 31 Oct 10 498/5 107 vs the CSV's 10 467/5 103 | confirms the anchor set rather than extending it; a +31/+4 disagreement with the series, recorded |
| **The 29 Oct Ituri harmonisation** | 21 days' non-absorption | **30 days; INSP silent four weeks; no new external vintage either way** | `P_HARM_REAL` **0.72 → 0.68** (−0.03/week, pro rata) and `r_g` **0.47 → 0.38** (×0.85/week, pro rata, floor 0.30) |
| Incidence | 386 over 6 d = 64.33/d; deaths 34.50/d | **604 over 9 d = 67.11/d (+4.3 %)**; deaths **34.11/d (−1.2 %)** | cases up, deaths flat |
| Incremental CFR | 53.6 % (Ituri 44.7, N Kivu 60.5) | **50.8 %** (Ituri **47.7**, N Kivu **57.9**) | national down 2.8 pts |
| Geography | 68 of 178 HZ, no new zone all window | **69 of 178 HZ, 249 health areas — Kibirizi (N Kivu) entered 22 Nov; Ariwara reactivated** | the pause ended |
| **Death weights** | N Kivu 57.0 %, Ituri 36.7 % | **N Kivu 59.6 %, Ituri 36.8 %, Tshopo 0 %** | Nord-Kivu's majority deepened |
| **ρ (non-CTE share of deaths)** | 0.620 (sd 0.058) | **0.620 (sd 0.058)** | flat to 3 dp; the sd is now justified directly by the window's own daily spread (48.6–81.8 %, sd 0.096) |
| **`s` (non-CTE death capture)** | 0.753 (0.523–0.929), single window | **0.774 (0.509–0.958), ROLLING TWO-WINDOW POOL** | **method change, named**: the single-window read would have given 0.800 (+0.047 in a week) on only 10 usable province-days of 36; pooling damps the noise the previous run itself flagged |
| Capture–recapture margin | re-evaluable (17 Nov), gap 0.0779, margin 0.0098 | **not re-evaluable; 17 Nov gap carried, margin 0.0098** | the Ituri community pillar last published a death sub-count on 9 November |
| **`s` lower tail** | 0.523 (width 0.230) | **0.508 (width 0.266)** | wider: only 27.8 % of province-days usable, and **2 of 6 dropped days are not independently falsified** (5 of 5 were last week) |
| **`g`** | median 0.9345, 90 % [0.9209, 1.000] | **median 0.9361, 90 % [0.9212, 1.000]** | `P_HARM_REAL` 0.72 → 0.68 and Ituri's death share 65.65 → 64.19 % |
| κ | 0.977 | **0.978** | computed: a fixed 134.6-death deficit diluted by D 5 775 → 6 082 |
| λ (severity uplift) | 1.10 | **1.11** | the two lethality signals cancel: in-facility resolved lethality 32.0 → **37.6 %** (but only because recoveries fell 23 % while intra-CTE deaths were flat) against the incremental CFR 53.6 → **50.8 %** and Nord-Kivu 60.5 → **57.9 %**; bed pressure eased |
| Delay-adjusted CFR | 0.49755 | **0.49842** | crude CFR rose; effective denominator 98.68 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.533 (0.247–0.807) | **0.505 (0.221–0.787)** | **−0.012** testing (throughput **−12.7 %** AND positivity 10.69 → **12.77 %**); **−0.012** cascade (alerts **−5.0 %**, transfers 51.6 → **48.4 %**, follow-up 82.5 → **78.9 %**, Nord-Kivu absent from the alert table on 28 Nov); **+0.006** community (post-mortem-only **35.0 → 32.8 %**, the first improvement in four runs); **−0.010** periphery (Bafwasende suspended after a RECO was assassinated, PK12 Isiro destroyed, 0 of 2 bodies swabbed at Haut-Uélé's crossings, 9 of 21 Bas-Uélé exits unauthorised and untested — **halved** by Ituri's 15/15 labs, eased bed pressure and Tshopo's 7/7 resistances broken) |
| External anchors | nothing newer at 24 Nov | **CDC CFA 2 Nov found; still nothing newer than Aug on the rate** | they keep the lower tail wide, not the level |
| Backfill credit | β_cases 0.045; death effective 0.115 → 0.108 | **β_cases 0.040 (rule: −0.005/window, floor 0.025); death effective 0.089** | third consecutive exactly-reconciling window, first with the death side exact too; `r_g` decay |
| **cases factor** | 1.81 (90 % 1.41–2.51) | **1.82 (90 % 1.40–2.59)** | current-gap factor **1.88× unchanged**: `s` lifts `q_gap` and the identity carries that into `p`, while strand 2 −0.028 and λ +0.01 push the other way — they very nearly cancel |
| **deaths factor** | 1.26 (90 % 1.11–1.64) | **1.24 (90 % 1.09–1.68)** | current-gap factor 1.31 → **1.27×** on `s`, partly given back by the smaller `r_g` |
| death:case ascertainment ratio | 1.43× | **1.47×** | `s` helps deaths directly; the case funnel worsened |

**How the prior compared with what was observed, and what changed as a result.** The 2026-11-24 run is
not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture line
list exists for this outbreak — so it can only be checked against the mechanisms it named. Seven of its
calls can be assessed:

* Its **uncertainty #2 said the weekly `s` instrument is noisier than the machinery it measures**. That
  was right and it bound this week: on the single-window basis `s` would have gone 0.753 → **0.800**, a
  third consecutive large rise, on a *thinner* sample than ever (10 usable province-days of 36 against 16
  of 24). **The response is the one methodological change of this run**: `s` is now measured on a rolling
  two-window pool, giving 0.774. The single-window alternative is printed (death factor 1.24 either way,
  case factor 1.77 against the published 1.82).
* It wrote that the partial-sub-count rule was *"independently falsified on every dropped day"*. **That
  no longer holds**: of six dropped days, three are arithmetically impossible, one implausible and **two
  (Ituri 26 November, Haut-Uélé 27 November) are perfectly plausible as genuine low-swab days**. The
  response is to widen `s`'s lower tail from an absolute 0.230 to 0.266 rather than to abandon the
  pre-declared rule mid-series.
* It cut `r_g` to 0.47 under a stated decay rule and wrote that *"if a future sitrep absorbs them, `g`
  and `r_g` resolve at once"*. **No sitrep absorbed them** and INSP's silence reached four weeks. The
  rule is applied again, pro rata for nine days rather than seven, and **not** accelerated — because this
  window produced no new external vintage, so the "other aggregators decline it" evidence is one week
  older, not stronger. That distinction is new and is recorded.
* It **pre-committed nothing explicit on β_cases** but had cut it once on a second exactly-reconciling
  window. A third such window occurred, and the death side reconciled exactly for the first time, so the
  cut is taken again — now under a stated rule (−0.005 per window, floor 0.025) so the pace is
  reproducible rather than re-argued.
* It said **λ oscillates within ±0.02 of 1.11 and should be read as stable**. It did, and this week the
  two lethality signals pointed in opposite directions, so λ returns to 1.11 — the centre. The run also
  identifies *why* in-facility lethality moves so much: it is driven by the recovery count, which fell
  23 % in a week while intra-CTE deaths were flat.
* It applied **half the testing credit** because only one leg had moved favourably. **This week both legs
  moved unfavourably**, so the mirror of the rule applies, tempered to −0.012 because INSP states the
  daily sample total covers only the laboratories that transmitted data.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true, and now documented precisely**: the script prints the last non-blank cell of each
  suspected-case column (282 on 2026-08-05; 91 on 2026-07-11; 14 673 on 2026-08-05).

Net direction of travel: **the death-capture machinery held its gains while the case-finding funnel
clearly worsened, and the published answer barely moved because the two offset.** Nord-Kivu, now 60 % of
the death weight, swabbed 93 % of the bodies its teams reached over two windows; the window reconciles
exactly on every metric; post-mortem-only confirmations improved for the first time in four runs; and bed
pressure eased in the epicentre. Against that, contact follow-up fell to 78.9 %, transfers to 48.4 %,
testing throughput by 13 % on rising positivity, Nord-Kivu missed a day of alert reporting entirely, a
whole health zone is suspended after a community relay was assassinated, a control point was destroyed,
intercepted bodies went unswabbed at two provinces' crossings, isolation exits without any laboratory
result surged in Bas-Uélé, and for the first time in the series **no external agency published anything
covering the window at all**.

---

## 10. Main uncertainties

1. **The partial-sub-count rule is still the dominant judgement and its evidential support weakened.**
   It drops six of 36 province-days, and a further sixteen are unusable for want of any published swab
   count, so **only 10 province-days (27.8 %) carry the whole of `s`**. If the dropped counts are genuine
   totals, `s` = 0.604 on the pooled basis (death factor **1.49×**, case factor **1.99×**) or 0.492 on
   this window alone (**1.72×** and **2.18×**) — far outside this run's 80 % interval. Three of the six
   dropped days are arithmetically impossible as totals (the published swab count is *below* the same
   province's same-day post-mortem-confirmed community deaths: 1 swab against 19 in Nord-Kivu on
   25 November, 5 against 12 on 21 November, 5 against 11 in Ituri on 27 November), but **two are not
   falsified at all**. The 5th percentile of `s` is pinned to the opposite reading for exactly this
   reason, and widened from 0.230 to 0.266.
2. **The rolling two-window pool is a change of estimator in the middle of a series.** It is motivated
   (the previous run's own uncertainty #2) and it damps rather than amplifies, but it means this week's
   `s` is not term-by-term comparable with earlier runs': 0.774 on the pooled basis against 0.800 on this
   window alone and 0.753 published last week. The script prints both. If the usable-day count recovers,
   the pool should be reconsidered; if it keeps falling, the pool should probably lengthen.
3. **Window death weights versus cumulative death weights, now sharply divergent.** `s` is measured on
   the window's deaths but applied to the cumulative stock, and Tshopo — the worst-capture province —
   carries **zero** window weight because it recorded no confirmed death at all in nine days, against
   0.58 % of the cumulative. Ituri is 36.8 % of the window against 64.2 % of the cumulative. The script
   prints the cumulative-weighted alternative (`s` = 0.754, death factor **1.28×**); the difference is
   small because the provinces' capture ratios are closer than their weights, but the mismatch is real.
4. **Both branches of `s` condition on a burial alert having been raised.** Branch A is swabs ÷ alerts
   and branch B is swabs ÷ bodies reached; neither denominator contains a death for which no alert was
   ever raised. The only correction for that is the capture–recapture margin (φ × gap = 0.0098), and it
   is **not re-evaluable this window** — Ituri's community-engagement pillar last published a death
   sub-count of its community alerts on 9 November, so the 17 November gap is carried. This is a
   structural optimism inherited from every previous run, and it is the single highest-value missing
   dataset here: Ituri's two pillars' line lists with their overlap.
5. **`r_g` is a judgement formalised as a rule, not a measurement**, and it is the exact boundary with
   the late-reporting task. 0.38 rests on thirty days of non-absorption and four weeks of INSP silence.
   With `r_g` = 0 the death factor is **1.30×**; with `r_g` = 1 it is **1.21×**. If the late-reporting
   task finds the 314 pending reconciliation, `r_g` should go back up; if a future sitrep absorbs them,
   `g` and `r_g` resolve at once.
6. **No external agency published anything covering this window.** There is no WHO external situation
   report 26 or 28, no ECDC update and no Africa CDC brief after 17 November in the repository, so for
   the first time in the series the anchor rests on INSP alone, the WHO leg of ρ is two weeks stale, and
   there is no independent check on burial completion, contact follow-up or the community-death share.
   The published intervals are widened partly for this reason, and the widening is a judgement, not a
   calculation.
7. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions. At
   λ = 1.00 the case factor is **1.91**, at 1.10 **1.81**, at 1.25 **1.67**.
8. **ρ's dispersion is real and may be understated.** The window's daily community share ranged 48.6 %
   to 81.8 % with a between-day sd of 0.096; the sd of 0.058 is held for comparability and because ρ is
   the least influential of the five death-side inputs, but with the WHO leg two weeks stale a wider ρ
   would be defensible.
9. **In-facility resolved lethality moved on its denominator.** It rose 32.0 → 37.6 % entirely because
   recorded recoveries fell 23 % while intra-CTE deaths were flat. A fall in recorded recoveries is at
   least as likely to be a reporting artefact as a clinical signal, and the repository contains no way to
   tell. λ is held near the series centre for that reason.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV serosurvey exists for the present outbreak**, and a web check on
    1 December found no BDBV-specific asymptomatic fraction in the literature at all, so it is not
    assessable and is deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2×
    *infection* multiplier is not comparable with the case multiplier here.
11. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 863 of 12 366 (23.15 %) are
    neither dead nor recovered, and the resolved-outcome CFR is 64.00 %. The delay adjustment corrects
    only the right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded
    deaths. Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's
    centre.
12. **The failure mode is increasingly violence and labour action, not only under-resourcing.** A
    community health relay assassinated and the whole Bafwasende health zone suspended; a point of
    control destroyed by striking motorcyclists; three strategic control points closed for insecurity;
    two laboratories suspended for insecurity on 25 November; a *grève sèche* blocking swabbing at Pk25
    Koteli; strikes in four provinces. People removed from ascertainment this way are never swabbed and
    never counted.
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture; and **no suspected-case
    denominator** — the CSV's three suspected-case columns last carry a value on 2026-08-05, 2026-07-11
    and 2026-08-05 respectively, and no source in the repository publishes a suspected-case series, so
    "suspected cases never tested" **cannot be quantified at all**. The alert cascade (35 478 alerts,
    11.1 % validated, 48.4 % of those transferred) is used as a proxy and is not the same quantity. Also
    unassessable: age- or sex-specific ascertainment, and care-seeking behaviour beyond the refusal,
    absconding, strike and attack incidents INSP records.
14. **The external anchors are the weakest-dated input and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August — and CDC's CFA assessment of 2 November still cites it as the only
    quantitative figure, which is itself evidence that nothing newer exists — WHO's "two to four times"
    is from July, BlueDot and ECDC from May and June. A reader who treated any of them as current would
    put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are used to
    keep the lower tail wide, not to set the level.
15. **A small external disagreement with the series.** CDC's CFA assessment gives 10 498 cases and 5 107
    deaths as of 31 October against the in-repo 10 467 / 5 103 (+31 / +4). ECDC's 28 October figures match
    the series exactly. The in-repo series is used throughout, as the task requires.
16. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ from any
    third target. For `s` this matters: the fitted Beta's 95th percentile is 0.958, which is above the
    two-window death-weighted branch-B reading of 0.866 — and branch B is the *upward-biased* bracket.
    The effect is to make the published death factor's **lower** bound (1.09) a little more optimistic
    than the bracketing design on its own would support. Truncating `s` at branch B was considered and
    rejected: because both branches condition on an alert (§10.4), branch B is not a bound on `s` as
    modelled, and imposing it would have narrowed the interval precisely in the week when the evidence
    base is thinnest.
17. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from good-but-contested
    in Nord-Kivu (93 % of reached bodies swabbed over two windows, but contact follow-up the lowest in
    the country on six of nine days, a whole day of alert reporting missing, repeated body-bag refusals
    at Musienene, Mutwanga and Kalunguta) to moderate in Ituri (78 % of reached bodies swabbed, burial
    completion 61–82 %, three control points inactive, Tchomia on strike) to thin in Haut-Uélé (3 of 13
    laboratories, 0 of 2 intercepted bodies swabbed on 29 November, resistance at Watsa) and to recovering
    but weak in Tshopo (Bafwasende suspended entirely) and **near zero in Bas-Uélé** (no burial on most
    days, 52 % sample non-conformity, unauthorised untested exits) and unmeasured in the three small
    provinces.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.919, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **4.8e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, asserted byte-identical to `forecasts/underreporting/2026-11-24_full.csv`'s header); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-11-29`);
  rates to 3 dp and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.258 in reporting rate (0.550 vs 0.808), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel of which only 48.4 % of
  validated suspects reach a treatment centre, in which contact follow-up ran at 78.9 % against a 95 %
  threshold and one burden province missed a reporting day entirely, while deaths have a dedicated
  physical capture route that swabbed 77.8 % (Ituri) to 92.7 % (Nord-Kivu) of the bodies teams actually
  reached — and the gap widened this week for the reason given in §8.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: three consecutive runs produce a byte-identical CSV (md5
  `1fc9ef445b481f74a99d90c14b0e54cb`), from either script location.
* `forecast_date` = 2026-12-01, the pipeline's current UTC date; only information published at or before
  the 2026-12-01 cutoff is used (the newest sources are INSP sitrep n°199 for the reporting day of
  29 November 2026, Africa CDC SitRep 177 of 17 November, WHO external situation report 27 with data as
  of 15 November 2026, and the US CDC CFA scenario assessment of 2 November 2026).
