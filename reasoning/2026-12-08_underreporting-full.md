# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-12-08  **Information cutoff:** 2026-12-08 (the repository as it stands)
**Output:** `forecasts/underreporting/2026-12-08_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-12-08_underreporting_model.py` (byte-identical copy at
`forecasts/underreporting/2026-12-08_underreporting_model.py`; either location resolves the repo root
and both write the same file). It reproduces every number below, asserts every transcribed figure
against the in-repo cumulative series before it is used, prints the sensitivities and runs the
self-check. Deterministic (`numpy` `default_rng` seed 20261208, 600 000 draws; numpy only — no scipy is
available, so the regularised incomplete gamma function is implemented in the script). Three runs, from
both script locations, produce a byte-identical CSV (md5 `55f8cf193d8c9528c30ab09777ff6b59`).

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that retrospective
reconciliation will still recover. Everything credited back is **pending** (that task); everything left
is the permanent, **never-reported** share estimated here. **This run the boundary moves further towards
"permanent" for the fifth week running** — thirty-six reporting days (31 Oct – 5 Dec) have now passed
since the 29 October Ituri harmonisation (+314 deaths) without it being absorbed, and INSP has not
mentioned the exercise in any sitrep since n°173 (3 November) — **but for the first time in four weeks
the window itself produced a live backfill event** (§2, §7), which is why `β_cases` is held rather than
cut again.

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-12-01_full.csv` (anchor 2026-11-29) and
`reasoning/2026-12-01_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`. Where a figure is a
*previous run's own published parameter* it is stated as such (φ, the carried conditioning gap, strand
2's starting level, the κ deficit, `a`, the pooled community-death numerator through 29 November, and
the previous run's window-2 clean-day burial totals — the last of which are **re-verified against
`npi_summary.json` this run rather than carried on trust**, see §4.3).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-12-05** | **12 758** | **6 332** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-12-05,12758,6332,3596,,,1019,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The file's last row is 2026-12-05 and it carries **both**, so the
anchor is 2026-12-05 for both metrics. The script asserts the raw cells before any derivation — every
row of the window (`RAW["2026-11-30"] … RAW["2026-12-05"]`), the previous anchor
`RAW["2026-11-29"] == ("12366","6082","3421","1194")`, the 2 August cell `RAW["2026-08-02"][1] ==
"1707"` used by ρ, the documented 6 November conflict `RAW["2026-11-06"][0] == "10878"` and the
30 October cell `RAW["2026-10-30"][1] == "5058"` that fixes the series on the **unharmonised** track —
and asserts that no later row exists and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **6 332 / 12 758 = 49.632 %** (49.183 % at the previous anchor — it
  rose for a fourth week, and this time by **0.45 pt**, five times last week's movement);
- recovered 3 596 (+175 over six days = **29.17/day**, against 20.11/day last period, **+45 %**);
- **2 830 of 12 758 confirmed cases (22.18 %) have no recorded outcome** (23.15 % last run);
- resolved-outcome CFR 6 332 / 9 928 = **63.78 %** (64.00 % last run — essentially unchanged for an
  eighth week);
- suspected cases in isolation **1 019** at the anchor against 1 194 a week earlier (the column runs
  1 197 → 1 244 → 1 194 → 1 117 → 1 074 → 1 019 across the window, a steady decline). It is
  reporting-completeness-driven and is used only qualitatively.

**The suspected-case columns cannot support the "suspected cases never tested" signal.** The script
prints the last non-blank cell of each and asserts it: `national_cumulative_suspected_cases` **282 on
2026-08-05**, `national_cumulative_suspected_deaths` **91 on 2026-07-11**, and
`national_suspected_cases_under_investigation` **14 673 on 2026-08-05**. All three have been blank for
four months, and no external source in the repository publishes a suspected-case series. The isolation
column (`national_suspected_cases_in_isolation`) is the only one still populated and it measures a
*stock in isolation*, not a tested/untested split. **This is the one signal the task names that the
permitted evidence does not let me quantify** (see §10.13); the alert cascade of §6 is used as its proxy
instead.

Corroborated to the unit by **INSP situation report n°205** for the reporting day of 5 December
(`spread_summary.json`, entry `DRC`): *"records 90 new confirmed cases and 43 confirmed deaths
(30 community deaths and 13 in treatment centres) in four provinces — Ituri (43), Nord-Kivu (42),
Haut-Uélé (4) and Tshopo (1) — a 76.5 % increase on the previous day, for cumulative national totals of
12,758 confirmed cases and 6,332 confirmed deaths (case fatality 49.6 %); of 443 samples analysed,
90 (20.3 %) were positive for Bundibugyo virus."*

**Geography at the anchor:** **69 of 178 health zones (38.8 %)** and **249 of 3 104 health areas
(8.0 %)** across eight provinces — **unchanged on every day of the window**; no new health zone was
affected for six consecutive days, the first such run since the Kibirizi entry of 22 November. Ituri is
down to **66.0 % of cumulative confirmed cases** (66.8 % at the previous anchor), again the lowest
reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — exact on the cumulative, three deaths short on the daily flow

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 420 | 3 994 | +155 | +90 | `spread_summary` entry 1, n°205 |
| Nord-Kivu | 3 593 | 2 042 | +222 | +151 | entry 8, n°205 |
| Haut-Uélé | 597 | 251 | +14 | +6 | entry 44, n°205 |
| Tshopo | 120 | 38 | +1 | **+3 (never itemised)** | entry 46, n°205 (last seen 29 Nov at 119/35) |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **12 758** | **6 332** | **+392** | **+250** | **matches the national cumulative exactly** |

The script asserts both cumulative sums against the anchor cells.

**The one reconciliation item of the window, and it matters for §7.** Tshopo is absent from sitreps
n°200–n°204 and reappears on 5 December with 38 cumulative confirmed deaths, having stood at 35 on
29 November — while **every daily provincial line of the window reports zero Tshopo deaths**. The daily
provincial itemisation therefore totals 90 + 151 + 6 + 0 = **247**, three short of the national 250. The
national cumulative and the national community/CTE split both reconcile exactly; the gap is purely in
the provincial attribution. Three confirmed deaths entered the national count through **provincial
reconciliation rather than a same-day flow**. The script asserts the shortfall is exactly 3. This is
small, but it is the first direct observation of the backfill channel operating since 22 July, and it is
why §7 holds `β_cases` instead of cutting it a fourth time.

### 1.2 In-repo data corrections and source conflicts — unchanged

* **2026-10-07 and 2026-10-08** — both case/death cells still blank in the CSV. Repaired from the
  itemised sitrep flows (n°146: 59 new confirmations / 37 confirmed deaths; n°147: 58 / 33) off the
  published 2026-10-06 cell, giving **8 787 / 4 242** then **8 845 / 4 275**; the script asserts that
  this lands exactly on the published 2026-10-09 cell (8 845 + 69 = 8 914, 4 275 + 40 = 4 315).
* **2026-10-30 — the series is on the UNHARMONISED track by construction, not by my choice.**
  `DRC_numerical_data_daily_metadata.json` (`github_parser_conflicts`, date 2026-10-30) records
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372", resolution
  "github_retained"`. The script asserts the retained cell and re-reads the metadata to confirm both
  entries are intact.
* **2026-11-06, a documented 1-case source conflict** (`github_value "10878"`, `parser_value "10879"`),
  `github_retained`. Asserted.
* **No new conflicts in the window** — the metadata conflict list still ends at 2026-11-06.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02. Nine days; the
  incidence reconstruction of §3 interpolates the cumulative linearly across them and the script asserts
  the exact list. **No day of the anchor window is missing.**
* **The published positivity percentages reproduce k/N on five of the six days.** The exception is
  **30 November**, where 60/514 = 11.67 % against a printed 12.4 %; the other five agree to the printed
  decimal (10.68/10.7, 11.64/11.6, 13.65/13.6, 8.08/8.1, 20.32/20.3). The pooled ratio 392/3 189 is used
  throughout and the printed percentages are not; the one discrepancy is recorded, not repaired.

### 1.3 External corroboration (web, cited) — **none covers this window, for the second run running**

`data/context-summaries/screened_reports.json` shows that the anchor window is covered by **INSP daily
sitreps only**. The newest non-INSP vintages in the repository are still **AfroWHO 2026-11-15**
(external situation report 27, data as of 15 November) and **Africa CDC 2026-11-17** (SitRep 177); the
script asserts that no non-INSP file dated after 17 November exists. **There is still no WHO external
situation report 26 or 28**, so the weekly WHO series has a hole on both sides of report 27 and its
week-46 readings are **three weeks stale** at the anchor. Independent cross-checking has now been absent
for two consecutive runs; this is one reason the published intervals are not narrowed as far as §4.3's
mechanical arithmetic alone would allow.

Web checks on 2026-12-08 found **nothing newer than the existing anchor set**. A search for a December
2026 estimate of the share of cases detected returned only the May 2026 Imperial/WHO work and the
September 2026 CDC MMWR contact-tracing figures
(<https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>, retrieved 2026-12-08); a search for a week-48 WHO
external situation report found nothing later than report 15 (23 August) and the Disease Outbreak News
item with data as of 7 September (<https://www.afro.who.int/countries/democratic-republic-congo/publication/ebola-bundibugyo-virus-disease-outbreak-democratic>,
retrieved 2026-12-08). So **the external ascertainment anchor set is unchanged and one week older**
(§6).

The two web sources that corroborate the series at *earlier* dates, both on the **unharmonised** track,
are unchanged from last run and are restated for traceability:

* **ECDC, Ebola outbreak event page, data up to 28 October 2026**: *"a total of 10 274 confirmed cases,
  including 4 992 related deaths"* — the CSV's 2026-10-28 row (`10274,4992`) **to the unit**.
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
* **US CDC, Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease
  outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", 2 November 2026, counts as
  of 31 October 2026**: 10 498 confirmed cases and 5 107 deaths, against the in-repo 10 467 / 5 103
  (**+31 / +4** — a minor disagreement with the series, recorded and not reconciled; the DRC series in
  `data/processed/` remains the reference for all counts).
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
  It remains the newest **ascertainment** statement available anywhere: *"the proportion of cases
  detected is not known"*, repeating Africa CDC's **30–40 %** of 20 August 2026 as the only quantitative
  figure, **67 %** community deaths as of 10 September, **15–20 %** of cases arising from known contacts
  as of 12 July against a 90 % target.

---

## 2. Anchor period (30 November – 5 December 2026, sitreps n°200 – 205) — all six days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | positives | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|---|
| 30 Nov | n°200 | 60 | 26 | 14 | 514 | 60 | 12 426 | 6 122 |
| 1 Dec | n°201 | 58 | 25 | 15 | 543 | 58 | 12 484 | 6 162 |
| 2 Dec | n°202 | 66 | 27 | 20 | 567 | 66 | 12 550 | 6 209 |
| 3 Dec | n°203 | 67 | 30 | 19 | 491 | 67 | 12 617 | 6 258 |
| 4 Dec | n°204 | 51 | 20 | 11 | 631 | 51 | 12 668 | 6 289 |
| 5 Dec | n°205 | 90 | 30 | 13 | 443 | 90 | 12 758 | 6 332 |
| **window (6 d)** | | **392** | **158** | **92** | **3 189** | **392** | | **250** |

Cases reconcile exactly (392 = 12 758 − 12 366); the laboratory positives equal the confirmations to the
unit (392 = 392) for the fourth week running; the **national itemised death split reconciles exactly**
(158 + 92 = 250 = 6 332 − 6 082). The only item is the three provincially-unattributed Tshopo deaths of
§1.1.

* incidence **392/6 = 65.33 cases/day** (67.11 last period, **−2.7 %**); deaths **250/6 = 41.67/day**
  (34.11, **+22.2 %**);
* **incremental CFR 250/392 = 63.78 %** (50.83 % last period, **+12.9 pts** — the largest one-week
  movement of the series) while the crude cumulative CFR rose 49.183 → **49.632 %**;
* intra-CTE confirmed deaths **92/6 = 15.33/day** (12.11); community deaths **158/6 = 26.33/day**
  (22.00); **recoveries rose 20.11 → 29.17/day (+45 %)**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **92/267 = 34.46 %**, against 109/290 = 37.59 % last period. It conditions on detection, so it is not
  contaminated by case ascertainment — and it **fell**, entirely because recoveries rose while
  intra-CTE deaths rose less. See λ in §5;
* **community share of the window's itemised confirmed deaths 158/250 = 63.20 %** (64.50 % last run) —
  slightly better. Daily values ranged 57.4 % (2 Dec) to 69.8 % (5 Dec), a between-day sd of **0.041**
  against 0.096 last window;
* **40.31 % of the window's confirmations were community deaths confirmed only post mortem**
  (158/392, against 32.78 % last run) — **the sharpest deterioration this indicator has shown, and the
  single most important case-side signal of the week**. Two of every five people confirmed in the window
  were never detected alive;
* provincial incremental CFRs: **Ituri 90/155 = 58.06 %** (47.68 % last run), **Nord-Kivu
  151/222 = 68.02 %** (57.91 %), Haut-Uélé 6/14 = 42.86 %, Tshopo 3/1 (unattributable);
* cumulative provincial CFRs: Ituri 47.43 %, Nord-Kivu 56.83 %, Haut-Uélé 42.04 %, Tshopo 31.67 %;
* window death weights, used in §4: **Nord-Kivu 60.40 %, Ituri 36.00 %, Haut-Uélé 2.40 %, Tshopo
  1.20 %**. Cumulative death weights are very different — **Ituri 63.08 %, Nord-Kivu 32.25 %,
  Haut-Uélé 3.96 %, Tshopo 0.60 %** — and that mismatch is carried as uncertainty §10.3.

**The key joint reading of this window.** The incremental CFR rose 12.9 points *while* the one lethality
measure that conditions on detection **fell** 3.1 points, recoveries rose 45 %, and post-mortem-only
confirmations rose 7.5 points. That combination is the signature of **worse case ascertainment, not
higher severity**: the system is finding more of the deaths and fewer of the people who will become
them. The model is built to read it that way — λ is *not* raised with the incremental CFR (§5), and the
deterioration is carried into `p` through the CFR identity and through strand 2's community debit.

**No WHO 21-day comparison is available for this window** (still no external situation report 28).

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
much *worse* case ascertainment is than death ascertainment — the "missed milder cases" signal. It
yields only the **ratio**, so `q` is built bottom-up from where deaths occur and how they are captured
(§4), `p` is recovered from the ratio (§5) and blended with an independent surveillance-funnel +
external-anchor prior (§6), and a final step credits back the share of the currently-missing stock that
retrospective reconciliation will still recover (§7). Everything is propagated by Monte Carlo.

*Note on the direction of `g`.* Because `p = q_gap × CFR_true/CFR_adj` and `CFR_adj` is computed from
the **published** death count, a national aggregation loss on deaths lowers `p` as well as `q`, by the
same factor. That is correct, not a double count: if the published death count misses 7 % of the deaths
the system already knows about, then for a fixed true-CFR benchmark the implied true case total is 7 %
larger, so the published case count captures 7 % less of it.

**Delay adjustment.** `CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed
cases from the repaired in-repo INSP series (cumulative linearly interpolated across the nine absent
reporting days listed in §1.2) and `F` the CDF of the delay from *case report* to *death report*.
Because a majority of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem
swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a
Gamma with mean 6 d (sd 4 d), with `w0` set to ρ (§4.1). **This is the step that stops deaths that have
not yet occurred, or not yet been reported, among recent cases from being read as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological assessment
of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434; implemented
as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the denominator correction
`u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>).

* Crude CFR 6 332/12 758 = 0.49632 → **delay-adjusted CFR = 0.50278** at `w0 = 0.6179, μ = 6 d`
  (0.49842 last run, **+0.44 pt**).
* Effective denominator **12 593.9 of 12 758 reported cases (98.71 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.49894** (`w0 = 0.78, μ = 4`) to **0.50925** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.50278, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  22.18 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 63.78 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (6 332+314)/12 758 = **52.09 %**. That
  is carried in `g`, not in CFR_adj's centre.

Note that although the *incremental* CFR moved 12.9 points, the *cumulative delay-adjusted* CFR — which
is what the identity uses — moved only 0.44 pt, because one six-day window of 392 cases is 3 % of a
12 758-case denominator. That is correct behaviour: the identity is a statement about the whole stock,
and a single window moves it slowly.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 30 Nov | 26/40 = 65.0 % | `spread_summary.json` entry `DRC` (n°200) |
| 1 Dec | 25/40 = 62.5 % | (n°201) |
| 2 Dec | 27/47 = 57.4 % | (n°202) |
| 3 Dec | 30/49 = 61.2 % | (n°203) |
| 4 Dec | 20/31 = 64.5 % | (n°204) |
| 5 Dec | 30/43 = 69.8 % | (n°205) |
| **Pooled flow 30 Nov – 5 Dec** | **158/250 = 63.200 %** (64.495 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 5 Dec** | **2 819/4 394 = 64.156 %** (2 661/4 144 = 64.213 % last run, + 158/250) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** — unchanged, now **three** weeks stale | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |
| CDC CFA scenario assessment, as of 10 Sep | 67 % of deaths in the community | CDC CFA, 2 Nov 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.641557 × (6 332 − 1 707)) / 6 332 = (945.68 + 2 967.20)/6 332 = 0.617953
```

**ρ is the same documented, fixed blend the ten previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.617953 (cumulative-consistent) + 0.22 × 0.632000 (current flow) + 0.13 × 0.594142 (WHO week)
  = 0.401669 + 0.139040 + 0.077238 = 0.617948  →  0.618
```

→ **ρ ~ N(0.618, 0.058) truncated [0.46, 0.82]**, against 0.620 (sd 0.058) last run — **down 0.002**.
The sd is **held**, and this week that is a *conservative* choice in the widening direction: the window's
own daily spread is 57.4–69.8 % with a between-day sd of **0.041** (against 0.096 last window), so the
within-window evidence would support a tighter ρ. It is not tightened, because the WHO leg is three
weeks stale and ρ is the least influential of the five death-side inputs (§10.8).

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

**The rolling two-window pool is KEPT and ROLLED FORWARD — this is not a new estimator.** The previous
run introduced a rolling two-window pool because the weekly instrument was noisy and thin. This run
applies it as declared: the oldest window (15–20 November) drops out, the newest (30 November –
5 December) comes in, so the pool is **21 November – 5 December, fifteen reporting days**. No definition
changes. The single-window read is printed as a sensitivity and this week it is almost identical
(`s` = 0.810 against the published 0.807), which is itself evidence that the instrument has stopped
oscillating.

**Window 1 (21–29 Nov) is re-verified against primary data, not carried on trust.** The previous run
published its clean-day components; this run re-extracted every one of them from `npi_summary.json`
(entries 4, 70, 119, 112) and they match to the unit: Ituri 21 Nov *"78 safe and dignified burial alerts
were reported and 56 burials were carried out (72 %), 51 of 73 swabs being taken on bodies"* → 51/78/73;
23 Nov 42/83/51; 28 Nov 56/76/62. Nord-Kivu 22 Nov 57/67/58; 24 Nov 77/89/82; 27 Nov 79/94/89.
Haut-Uélé 21 Nov 4/5/5; 22 Nov 3/4/3; 23 Nov 2/3/3. Tshopo 27 Nov 4/11/11.

**Repair rule (i) — alert denominator — holds on every day of window 2 that prints a completion
percentage.** Ituri 60/85 = 70.6 % (printed 71 %), 43/60 = 71.7 % (72 %), 74/92 = 80.4 % (80 %),
54/63 = 85.7 % (86 %), 45/70 = 64.3 % (64 %); Nord-Kivu 74/80 = 92.5 % (92.5 %). The denominator is
therefore **the day's own alerts**, as INSP itself computes completion — which also settles the
treatment of Nord-Kivu's 5 December backlog (below).

**Repair rule (ii) — partial swab sub-counts — remains the dominant judgement, but it binds on only one
day this window.** A published swab count strictly between zero and **25 %** of the same day's burial
count is treated as one pillar's contribution rather than the day's total, and the day is dropped; **a
published zero is kept** as a genuine failure. The rule drops **one province-day in the whole window**:

| Dropped day | alerts | burials | swabs | swabs ÷ burials |
|---|---|---|---|---|
| Ituri 3 Dec | 82 | 47 | 11 | 23.4 % |

**And it is independently falsified**, in the same way previous runs tested their dropped days: Ituri
confirmed **10 community deaths by post-mortem swab on 3 December** against a published swab count of
11, i.e. an implied post-mortem positivity of **90.9 %**, far above any plausible ceiling (~35 %). On the
kept days the same ratio is plausible throughout — pooled **Ituri 45/245 = 18.4 %** and **Nord-Kivu
80/356 = 22.5 %**, both printed by the script.

**Unusable days (no published swab count at all):** Nord-Kivu 3 Dec; Tshopo 1 and 3 Dec. **Haut-Uélé
publishes no ALERT count on any day of window 2** (it publishes burials and swabs every day).

**NAMED REFINEMENT, and the only methodological change this run.** Branch B is computed on **every
province-day that publishes a swab count and a body/burial count, whether or not an alert count is
published**; branch A on those that also publish an alert count. Without it Haut-Uélé would drop out of
*both* branches in window 2 despite publishing a complete, clean burial/swab record on all six days.
It changes nothing for Ituri or Nord-Kivu (their unusable days publish no swab count at all) and it is
the same accommodation previous runs already made for Tshopo (branch B set equal to branch A because
Tshopo's failures occur *at the body*). The script prints the alternative with **Haut-Uélé excluded
entirely**: `s` = 0.807, case factor 1.79, death factor 1.23 — i.e. identical to the published answer at
two decimal places. The refinement is for completeness, not for leverage.

Window 2's clean-day components, for traceability (`npi_summary.json`): **Ituri** 30 Nov *"85 safe and
dignified burial alerts were recorded and 60 of the 85 burials were carried out (71 %), 65 of 75 swabs
were taken"* → 65/85/75; 1 Dec 14/60/43; 2 Dec *"71 of 77 bodies were swabbed"* → 71/92/77; 4 Dec
47/63/54; 5 Dec *"48 bodies were swabbed (13 failures)"* → 48/70/61 (bodies handled = 48 + 13).
**Nord-Kivu** 30 Nov 69/77/74; 1 Dec 58/68/66; 2 Dec 75/80/78; 4 Dec *"88 death alerts … 67 burials …
76 bodies swabbed, two bodies at Kyondo and Mabalako being neither secured nor swabbed"* → 76/88/78;
5 Dec *"80 burials carried out with two swab failures"* → 78/88/80. **Haut-Uélé** 30 Nov 2/–/3;
1 Dec 8/–/9; 2 Dec 1/–/2; 3 Dec 5/–/5; 4 Dec 3/–/3; 5 Dec 2/–/2. **Tshopo** 4 Dec *"12 safe and dignified
burial alerts were recorded but no intervention or swabbing could be carried out"* → **0/12/0, a
published zero, kept**; 5 Dec 2/13/2.

| Province | pooled swabs | alerts (A) | ratio A | bodies reached (B) | ratio B | pooled death weight |
|---|---|---|---|---|---|---|
| **Ituri** | 149 + 245 = **394** | 237 + 370 = **607** | **64.909 %** | 186 + 310 = **496** | **79.435 %** | 0.36445 |
| **Nord-Kivu** | 213 + 356 = **569** | 250 + 401 = **651** | **87.404 %** | 229 + 376 = **605** | **94.050 %** | 0.59964 |
| **Haut-Uélé** | A: 9 (w1 only) / B: 24 + 21 = **45** | **12** (w1 only) | **75.000 %** | 27 + 24 = **51** | **88.235 %** | 0.03052 |
| **Tshopo** | 4 + 2 = **6** | 11 + 25 = **36** | **16.667 %** | — (B ≡ A) | **16.667 %** | 0.00539 |

Pooled death weights are measured over the same 21 November – 5 December span: Ituri 113 + 90 = 203,
Nord-Kivu 183 + 151 = 334, Haut-Uélé 11 + 6 = 17, Tshopo 0 + 3 = 3, total 557.

```
death-weighted A = 0.36445×0.64909 + 0.59964×0.87404 + 0.03052×0.75000 + 0.00539×0.16667 = 0.78446
death-weighted B = 0.36445×0.79435 + 0.59964×0.94050 + 0.03052×0.88235 + 0.00539×0.16667 = 0.88129
pooled-weighted A = (394+569+9+6)/(607+651+12+36)   =  978/1 306 = 0.74885
pooled-weighted B = (394+569+45+6)/(496+605+51+36)  = 1 014/1 188 = 0.85354
s_raw = mean of the four                                                  = 0.81704   (prev 0.78335)
```

**Where the rise comes from, and why it is data and not method.** Nord-Kivu — now 60 % of the death
weight — has improved its post-mortem capture for three consecutive windows: branch A 73.8 %
(15–20 Nov) → 85.2 % (21–29 Nov) → **88.8 %** (30 Nov – 5 Dec). Ituri is flat (69.6 → 62.9 → 66.2 %).
The pooled rise from 0.783 to 0.817 is almost entirely Nord-Kivu's trend, and it is corroborated
independently: Nord-Kivu's implied post-mortem positivity on the kept days is 22.5 %, squarely plausible,
so its high swab counts are not an artefact.

**Nord-Kivu's 5 December backlog, and how it is handled.** On 5 December INSP reports *"88 death alerts
received in addition to 86 postponed from the previous day, 80 safe and dignified burials carried out
with two swab failures and 87 alerts postponed to the following day"*. The central specification uses
the day's **received** alerts (88) as branch A's denominator, because repair rule (i) requires the
denominator that reproduces INSP's own printed completion percentages, and because on 3 December INSP's
own 92.5 % is computed on the day's 80 alerts while 65 had been postponed into that day. The
backlog-inclusive denominator (174) is **not ignored**: it is one of the two components of the
pessimistic lower tail below.

#### 4.4 Capture–recapture margin — **still not re-evaluable; the 17 November gap is carried**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The community-engagement pillar last
published a **death sub-count** of its community alerts on **9 November** (*"335 community alerts were
notified, including 43 deaths"*); a text search of all four summary files finds no such sub-count
anywhere in 21 November – 5 December. The bound is therefore **not re-evaluable for a second run**, and
the 17 November conditioning gap is carried forward, as previous runs did whenever the bound was
unavailable:

```
conditioning gap (17 Nov) = 69/103 − 69/116.6 = 0.66990 − 0.59176 = 0.07814   (carried, recomputed from its formula)
margin = φ × gap × Ituri pooled death weight = 0.3419 × 0.07814 × 0.36445 = 0.00974
s = 0.81704 − 0.00974 = 0.80730
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs. The margin is worth
0.01 on `s` and nothing at two decimal places on the death factor (the script prints `s` with no margin
at all: death factor 1.22 against the published 1.23).

**This margin is the only term that corrects for the fact that both branches condition on a burial alert
having been raised.** `A` is swabs ÷ alerts and `B` is swabs ÷ bodies reached; neither denominator
contains deaths for which no alert was ever raised. The design therefore treats `s` as "capture given an
alert" and corrects for the alert-coverage gap only through this small φ·gap term. That is an inherited
structural optimism, recorded in §10.4.

**Lower tail — the pre-declared pessimistic rule, extended by one documented component.** The 5th
percentile of `s` is pinned to the alternative reading in which **(a) every dropped partial sub-count day
is taken as a genuine total** (the rule previous runs used) **and (b) branch A's denominator is
backlog-inclusive wherever the sitrep states the carried-over pool separately** — Nord-Kivu 27 November
94 + 28 = 122 and Nord-Kivu 5 December 88 + 86 = 174. Component (b) is new and is the honest place to
put the backlog concern raised above: it is a coherent "everything goes wrong" reading rather than a
hand-set widening.

```
pessimistic death-weighted A 0.54746 | death-weighted B 0.70943 | pooled A 0.51936 | pooled B 0.67106
S_P05 = mean of the four = 0.61183
absolute lower width = 0.80730 − 0.61183 = 0.195     (prev run's width 0.266)
```

**The width narrows, and the narrowing is earned, not assumed.** Last run's 0.266 was set because only
10 of 36 province-days were usable and two of six dropped days were not independently falsified. This
window: **10 of 12 province-days are fully usable in the two provinces that carry 96.4 % of the window's
death weight** (against 6 of 18 last window), **exactly one day is dropped in the whole window**, and
**that day is independently falsified** (90.9 % implied post-mortem positivity). Haut-Uélé publishes a
clean burial/swab record on all six days. The evidence base roughly doubled, and the pessimistic reading
is computed from it rather than chosen. The countervailing concerns — no external vintage for a second
run, Haut-Uélé with no branch-A denominator, Tshopo's outright failure, and Ituri's 1 December implied
positivity of 64.3 % (9 community confirmations against 14 published swabs) which hints that 14 may
itself be a partial count — are recorded in §10 and are the reason the width is not narrowed further by
judgement on top of the arithmetic.

→ **`s` ~ Beta(10.751, 2.566), mean 0.807, median 0.823 (90 % 0.613–0.949)**, against 0.774
(0.509–0.958) last run.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: **no margin at all** `s` = 0.817, death factor **1.22×**; **this window only (not pooled)**
`s` = 0.810, **1.23×**; **branch A alone, pooled death-weighted** `s` = 0.784, **1.25×**; **branch B
alone** `s` = 0.881, **1.17×**; **the pessimistic reading** `s` = 0.612, **1.48×**; **held at last run's
0.774**, **1.27×**; **Haut-Uélé excluded entirely** `s` = 0.807, **1.23×**.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body) and
from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from
3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372)
remains the only measurement of it.

**What the new window adds — the same two facts, one week further on.**

1. **Thirty-six reporting days (31 Oct – 5 Dec) have now passed with no re-absorption** (30 at the
   previous anchor). Ituri's published cumulative runs 3 904 → 3 919 → 3 932 → 3 946 → 3 963 → 3 974 →
   **3 994**, each step **exactly** the day's itemised deaths (15, 13, 14, 17, 11, 20) off the
   unharmonised base; the script asserts all six steps.
2. **INSP has still not mentioned the exercise since n°173 (3 November)**, and no external agency
   published anything covering the window, so the "other aggregators decline it" evidence is one further
   week older rather than stronger. The decay rule is applied *pro rata* for elapsed time only, not
   accelerated.

```
Ituri gap rate            = 314 / 3 750 = 0.083733
Ituri share of national confirmed deaths at the anchor = 3 994 / 6 332 = 0.630764   (0.641894 last run)
1 − g = harm_real × 0.083733 × (0.630764 + e × 0.369236)
```

* **`P_HARM_REAL` = 0.65 — CUT from 0.68 by the documented rule**: −0.03 per further week of continued
  silence, floored at 0.60, applied pro rata over the six extra reporting days
  (0.68 − 0.03 × 6/7 = 0.6543 → **0.65**). *For:* the exercise was formal and province-wide. *Against:*
  INSP reverted the next day and has now been silent for five weeks; WHO, ECDC and Africa CDC do not
  carry it; the originating report's own provincial table gave 3 769 where its highlights gave 3 750, a
  19-death internal inconsistency. The remaining 0.35 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 36.92 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9375, 90 % [0.9215, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93173**. End-point sensitivities printed by the script: `g` = 1.000 (harmonisation spurious)
→ case factor **1.72×**, death factor **1.18×**; `g` = 0.9163 (Ituri's rate applied nationally) →
**1.81×** and **1.25×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026, *Notes from the Field: The
First 100 Days of Five Ebola Outbreaks*, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>)
independently supports a pre-detection deficit, recording that this outbreak *"had more cases at
detection than the comparison outbreaks did"*; CDC's CFA scenario assessment of 2 November 2026 says the
same in its own words. This is a **fixed** deficit, so it is diluted arithmetically by the growth of the
cumulative:

```
κ = 1 − 134.64 / 6 332 = 1 − 0.021263 = 0.978737
```

→ **κ ~ N(0.979, 0.028) truncated [0.86, 1.0]** (0.978 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies a
**true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.617948 × 0.969935) / (0.382052 × 0.807300) = 0.599337/0.308441 = 1.94329
q_field  = κ · (a + s·R)/(1 + R) = 0.978737 × (0.969935 + 0.807300 × 1.94329)/2.94329
         = 0.978737 × 2.538751/2.94329 = 0.978737 × 0.862556 = 0.844216
q_gap    = g · q_field = 0.931725 × 0.844216 = 0.786577   (MC median 0.8036)
```

→ **q_gap (current death gap) = MC median 0.804 (90 % 0.651–0.910)**, i.e. a current-gap death factor of
**1.24×**, against 0.785 / 1.27× last run. Of the five inputs, `s` **+0.034** carries essentially all of
the movement; κ **+0.001**, ρ **−0.002**, `a` unchanged, and `g` is a touch higher (**+0.001** at the
median draw) because Ituri's share of national deaths fell, partly offset by the lower `P_HARM_REAL`.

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

**λ — severity uplift of this outbreak over the pooled benchmark: 1.11 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 49.6 % CFR has
to be explained by missed mild cases, so a **lower λ pushes case underreporting up**.

*This week the two lethality signals point in opposite directions in a very specific, diagnostic way.*

*Apparently upward*
* **The incremental CFR rose 50.8 % → 63.8 %**, the largest one-week movement of the series, with
  **Ituri 47.7 → 58.1 %** and **Nord-Kivu 57.9 → 68.0 %**; the crude cumulative CFR rose
  49.183 → 49.632 %.

*Downward, and this is the signal that conditions on detection*
* **In-facility resolved lethality FELL 37.6 % → 34.5 %** (92 of 267 resolved in-facility outcomes).
  Intra-CTE deaths rose (12.11 → 15.33/day) but **recoveries rose faster (20.11 → 29.17/day, +45 %)**.
* The resolved-outcome CFR is flat at **63.8 %** (64.0 %) for an eighth week.
* Bed pressure remains eased in the epicentre (Ituri 33 % occupancy on 30 November, 303 patients on
  3 December against 363 on 30 November).

**The reading.** An incremental CFR that jumps 12.9 points while detection-conditioned lethality *falls*
and **post-mortem-only confirmations jump 32.8 → 40.3 %** is not evidence that the virus became more
lethal; it is evidence that the system found proportionally more dead people and proportionally fewer
living ones. Raising λ on the incremental CFR would be exactly backwards — it would convert a
case-ascertainment failure into a severity signal and thereby *reduce* the estimated case undercount.
λ is therefore nudged **down** 0.01, to the low end of its stable band, on the one lethality measure
that is immune to case ascertainment. λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 →
1.10 → 1.12 → 1.10 → 1.11 → **1.10**.

→ **CFR_true = 0.328 × 1.10 = 0.36080** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36080/0.50278 = 0.71762**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here. (0.73047 last run — the ratio deteriorates, as it should, because the
observed CFR rose and λ fell.)

→ **p_cfr = q_gap × p/q**, MC median **0.568** (90 % 0.406–0.762; 0.560 last run). The `p/q` ratio itself
has MC median **0.716** (90 % 0.544–0.925).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.645, 3.704), mean 0.496, median 0.496 (90 % 0.212–0.781)**, the net of four named movements off
last run's 0.505:

```
strand 2 = 0.505  +0.005 (testing)  +0.008 (cascade)  −0.014 (community)  −0.008 (periphery)
         = 0.496
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.211.

**(+0.005) Testing: both legs favourable, but only marginally.**

| Indicator | Anchor period 30 Nov – 5 Dec (6 days) | Previous window 21–29 Nov | Direction |
|---|---|---|---|
| **National samples analysed per day** | **531.5** (3 189 over 6 d) | 525.7 | better, **+1.1 %** |
| **National test positivity** | **392/3 189 = 12.29 %** | 12.77 % | better, **−0.48 pt** |
| Daily samples | 514, 543, 567, 491, 631, 443 | 310–752 | much less volatile |

The previous run's rule applies **±0.015** when both legs move together; last week's debit of −0.012
answered movements of −12.7 % and +2.08 pts. This week's movements are an order of magnitude smaller
(+1.1 % and −0.48 pt), so the credit is scaled to roughly a third: **+0.005**. The absolute level still
matters more than the direction: ~532 samples/day against a laboratory network WHO put at over 5 000
samples/day across 30 laboratories means the testing net is nowhere near saturating the infection
stream. Caveats recorded and not credited: **Nord-Kivu's analysis backlog widened** (274 samples received
but 188 analysed on 2 December, 291 received but 189 analysed on 3 December); **only 3 of Haut-Uélé's
13 laboratories (23 %) functioned on 3 December**; **Tshopo sampled only 2 of its 19 validated suspected
cases on 4 December (11 %) and took no swab at all from its reported death alerts that day**;
Nord-Ubangi was down to a single device until a GeneXpert instrument was installed on 4 December.
Against that, positivity on Nord-Kivu's samples *from deaths* ran 28–42 % all window, far above the
10–20 % on living suspects — further evidence that the living-case stream is the leaky one.

**(+0.008) The alert cascade improved on three of five measured legs, and reporting coverage recovered.**

| Indicator | Anchor period (6 d) | Previous window | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled)** | 31 161 = **5 193.5/day** | 3 942.0/day | **better, +31.7 %** |
| **Alert verification (INSP)** | **100 % on every day** | 100 % | flat |
| **Validated as suspected cases** | 3 077/31 161 = **9.87 %** | 11.11 % | lower |
| **Transfer of validated suspects to a CT/CTE** | 1 521/3 077 = **49.43 %** | 48.38 % | better, +1.05 pt |
| **Contact follow-up (INSP, pooled)** | 174 132/213 797 = **81.45 %** | 78.87 % | **better, +2.58 pt** |

**Seven provinces transmitted alert data on five of the six days** (Bas-Uélé, Nord-Ubangi, Ituri,
Haut-Uélé, Nord-Kivu, Sud-Ubangi and Tshopo), against six provinces last window — and last window
Nord-Kivu missed a day of alert reporting entirely. Daily contact follow-up: 81.3, 81.2, 80.3, 82.6,
82.4, 81.0 % — still below the 95 % operational threshold on every day, with **Nord-Kivu the lowest
province on five of the six days** (72.5–78.1 %).

Two things temper the credit to +0.008 rather than the +0.015 the headline movements would support.
First, **the validation rate fell** 11.11 → 9.87 %, so part of the alert-volume gain is lower-yield
alerts. Second, **the contact pool shrank 26 % in six days** (38 367 → 28 319), with **Ituri down 59 %**
(16 445 → 6 756), so the follow-up *rate* improved partly because the denominator was cleaned up rather
than because more contacts were seen; Ituri's post-cleanup pool of ~6 800 is about what ~26 cases/day ×
10.6 contacts/case × 21 days implies, so the earlier figure looks to have been carrying stale listings.

**(−0.014) The community stream deteriorated sharply on the one signal that is specifically about
case-finding.**

* **Post-mortem-only confirmations rose 32.78 % → 40.31 %** (+7.53 pt) — the sharpest one-week
  deterioration this indicator has shown, and the most direct observable of case-finding failing.
  **Two in five of the window's confirmations were of people never detected alive.**
* The INSP community share of confirmed deaths eased slightly, 64.50 % → **63.20 %**.
* Qualitative credits that do not offset the headline: Nord-Kivu's burial teams were given law-enforcement
  escort at Bundji (Beni) on 4 and 5 December and seven ECUMR community burial teams began training at
  Beni on 5 December with WHO support; Tshopo's community pillar continued to negotiate individual
  resistances at Kabondo, Mangobo and Lubunga.
* The previous run credited **+0.006** for a −2.19 pt improvement, i.e. ~0.0027 per point. Symmetric
  application to +7.53 pt gives −0.020; it is tempered to **−0.014** for exactly the reasons that run
  tempered its own credit — it rests on one indicator and the window is six days rather than nine.

**(−0.008) The periphery degraded again, and again through violence, detention and labour action.**

*Debits:*
* **Tshopo's burial pillar failed outright on 4 December**: *"12 safe and dignified burial alerts were
  recorded but no intervention or swabbing could be carried out and all the cases were postponed"*,
  attributed to the scarcity of morgue agents trained for sampling, the absence of incinerators and
  unmotivated teams. The province managed 2 swabs of 13 alerts the next day.
* **Two treating physicians were arbitrarily arrested in the Lubunga health zone (Tshopo)**, reported on
  3, 4 and 5 December alongside population resistance, threats and assaults against response actors.
* **A response team was refused access to the military camp at the Aero Matari point of control (Isiro,
  Haut-Uélé) on 5 December**, where a lifeless body had been notified, so that alert could be neither
  investigated nor sampled; INSP lists access being *"restricted or refused to the investigation teams
  by certain security services"* among the day's main security challenges.
* **Seven bodies were intercepted at Ituri's control points on 3 December** (notably at Ariwara/Ombayi
  and Mandima/Bela), some linked to presumed ADF/NALU attacks, and were *"moved or transferred without
  immediate swabbing"*.
* **Unauthorised departures from isolation worsened in Bas-Uélé**: 17 exits without authorisation after
  clinical improvement at Bondo on 30 November; **18 of the day's 23 exits on 3 December** at Bondo and
  Dakwa, against only five laboratory-cleared discharges, with 47 suspected cases still isolated in
  ordinary health structures. Those people leave the system with their status unknown.
* **An armed incursion emptied two Haut-Uélé health areas**: the population of Mambunga and Vube (Rungu
  health zone) fled on 1 December and INSP was searching for the destination of the community health
  relays and of the listed contacts — an affected population and its contact list moved out of reach.
* **Attempted sabotage of the Ngongolio health centre (Beni, Nord-Kivu) by armed individuals** on
  1 December; **persistent security threats targeting health providers on the Butembo axes** on 4 and
  5 December; an **armed incursion in the Sasa chiefdom (Ango, Bas-Uélé)** on 1–2 December.
* **Avakubi (Nia-Nia, Ituri) and Iga-Barrière (Nizi, Ituri) remained non-functional for insecurity**, and
  **Butuhe (Nord-Kivu) has now been closed for over two months** since a provider was killed on
  26 September.
* **Labour action and unpaid allowances**: a providers' strike at the **Masereka transit centre
  (Nord-Kivu)** left the province's ambulance data **63 % complete on 5 December** (five health zones also
  missing); INSP records delays in paying frontline providers' September and October bonuses causing
  *"overall demotivation"*, and lists unpaid-staff disputes first among the point-of-entry pillar's
  bottlenecks on 30 November.
* **Community incidents are not being resolved**: Nord-Kivu resolved 16 of 22 infodemic items within
  48 hours on 2 December but **only 5 of 15 community incidents (33.3 %)**. One body was neither swabbed
  nor secured in Nord-Kivu on 1 December after community resistance; two more at Kyondo and Mabalako on
  4 December. Persistent false beliefs in Nord-Ubangi and Sud-Ubangi (*"the water contains the virus"*,
  fear of internment, the perception that teams seek money). Ituri needed **high-level consultations with
  the FARDC hierarchy on 5 December** to lift reluctance inside military households.

*Credits that roughly halve the debit from ≈ −0.018:*
* **Nord-Kivu's burial pillar is the best-performing instrument in the response**: 88.8 % of alerted
  deaths swabbed over the window, with law-enforcement escort and ECUMR team training under way.
* **Seven provinces transmitted alert data** and verification ran at 100 % on every day.
* **Contact follow-up improved 2.58 points** and Ituri's own rate ran 84.4–93.3 %, reaching 93.3 % at the anchor.
* **Bas-Uélé's response and payment process were secured** with a permanent police presence, and the
  province resumed swabbing (11 swabs on 1 December, 2 on 2 December, 2 on 3 December) after weeks of
  zeros.
* **Bafwasende is no longer reported as suspended** — the zone's last suspension entry is 22 November and
  its Bafwambako control point was notifying alerts on 28 November — though no sitrep in the window
  explicitly states resumption, so this is a *weak* credit.

**External ascertainment anchors.** Web checks on 2026-12-08 again found **no newer outbreak-specific
ascertainment estimate** or completeness study (§1.3). The anchor set is unchanged and one week older.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
* **US CDC CFA scenario assessment, 2 November 2026** (data to 31 Oct): detection fraction *"not
  known"*; carries the Africa CDC 30–40 %; 15–20 % of cases from known contacts (12 Jul); 67 % of deaths
  in the community (10 Sep).
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
* **WHO (Chikwe Ihekweazu), 12 July 2026** — *"anywhere between two to four times the number of cases
  that we're finding is probably the true scale of the outbreak"*, i.e. 0.25–0.50; same report,
  *"between 70 and 80 per cent of new cases today are still coming from outside of contact lists in the
  Bunia area"*. <https://www.arabnews.com/node/2650427/world>
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×" the
  confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516 reported
  suspected cases. The method is explicitly a back-calculation from reported deaths *"assumed to be more
  completely captured than cases"* — the same asymmetry this forecast estimates directly.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×** reported
  cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally symptomatic
  ones this forecast excludes, §10.10).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 5 December the confirmed count rose roughly
hundredfold and the laboratory network reached 30 sites.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **CDC MMWR 75(37), 24 September 2026** — first-100-day comparison across five Ebola outbreaks; this
  outbreak had **more cases at detection** than the comparators.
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

→ **p_gap (current case gap) = MC median 0.534 (90 % 0.375–0.696)**, a current-gap case factor of
**1.87×** (1.88× last run — essentially unchanged).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — HELD at 0.040, not cut.** `β_cases ~ Beta(1.168, 28.036), mean 0.040, median 0.030
(90 % 0.003–0.111)`.

*Stock–flow calibration.* The declared rule is **−0.005 per further exactly-reconciling window, floored
at 0.025**, and the previous three runs applied it twice. **Its precondition is not met this window.**
The national cumulative, the laboratory positives and the national community/CTE death split all
reconcile to the unit — but the **daily provincial itemisation is three deaths short of the national
flow**, because Tshopo's cumulative confirmed deaths moved 35 → 38 between 29 November and 5 December
with no daily attribution on any of the six days (§1.1). That is a small but *direct* observation of the
backfill channel operating: three confirmed deaths entered the national count through provincial
reconciliation rather than a same-day flow. Cutting β_cases a fourth time on a window that actually
produced a backfill event would be perverse, so it is **held**, and the rule stands unchanged for future
runs. Sensitivity printed by the script: at β = 0 the case factor is **1.85×**; at β = 0.035 (the rule
applied anyway) it is **1.80×** against the published 1.81×.

**Deaths — the structured credit is kept and its recovery rate decays again under the stated rule.** The
missing death stock is split:

```
D_true          = D_pub / q_gap                        (6 332 / 0.8036 → ≈ 7 880 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                 (≈ 422 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 126 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.410, 6.923), mean 0.33, median 0.32 (90 % 0.12–0.58)` — LOWERED from mean 0.38 by the
  documented decay rule** `r_g ← max(0.85^(weeks) × r_g_prev, 0.30)`, a 15 %-per-week hazard-style
  discount for continued non-absorption, applied pro rata over the six extra reporting days
  (0.38 × 0.85^(6/7) = 0.331 → **0.33**), floored at 0.30 because end-of-outbreak retrospective
  reconciliation is a real channel in DRC Ebola responses and the exercise covered 97 % of Ituri's health
  zones. **This is the exact boundary with the late-reporting task.** Since the previous run: six
  further reporting days passed with no re-absorption, **thirty-six in all**, and INSP's silence reached
  five weeks. No new external vintage covers the window, so the rule is applied for elapsed time only
  and not accelerated. `r_g` is now one week from its floor.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the ordinary
  low rate.

This yields an **effective death backfill credit of median 0.084 (90 % 0.008–0.215)**, against 0.089 last
run. The script prints the end points: with **no credit at all** for the harmonised deaths (`r_g` = 0)
the death factor is **1.26×**; at last run's `r_g` = 0.38 it is **1.23×**; with **full recovery**
(`r_g` = 1) it is **1.18×**.

**Why the asymmetry is justified.** The harmonisation added **no cases** (Ituri's case count moved
7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side is
therefore purely inferential — it raises the estimated true death total and hence, at a fixed true CFR,
the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.553      (p_gap 0.534 + β_cases credit)
q_DRC  MC median 0.824      (q_gap 0.804 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.553** (0.431–0.675) | 0.397–0.710 | **1.81×** (1.48–2.32 / 1.41–2.52) |
| **deaths** | **0.824** (0.714–0.900) | 0.675–0.917 | **1.21×** (1.11–1.40 / 1.09–1.48) |

Equivalently `underreporting_rate` medians **0.447** (cases, 80 % 0.325–0.569) and **0.176** (deaths,
80 % 0.100–0.286).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **23 069** (90 % 17 971–32 157) ⇒ ≈ **10 311 cases never captured**;
true deaths ≈ **7 686** (90 % 6 902–9 377) ⇒ ≈ **1 354 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **33.9 %** (MC median, 90 % 24.7–42.9 %), close
to the benchmark 32.8 % × 1.10 = 36.1 % by construction of the identity (the shortfall is the asymmetric
backfill credit, which adds relatively more to the death numerator than to the case one) — while the
*observed* confirmed CFR of 49.6 % is fully explained by ~45 % of cases and ~18 % of deaths never being
captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's INRB/Imperial
modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is more optimistic
than that model's *rate* but consistent with its *level* having grown with the confirmed count
(5 105 → 12 758 confirmed over fifteen weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.49× better than cases** (was 1.47×) because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the usable days of the
pooled fifteen-day window Nord-Kivu swabbed 569 of the 605 bodies its teams reached (**94.0 %**), Ituri
394 of 496 (**79.4 %**) and Haut-Uélé 45 of 51 (**88.2 %**). A corpse that a burial team reaches in a
monitored health zone is usually swabbed, and Nord-Kivu — which now carries 60 % of the death weight —
swabbed **87.4 % of every death ALERT it received**, backlog days included.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 9.87 % of alerts were validated as suspected cases and only 49.4 % of those were
transferred** to a transit or treatment centre; contact follow-up ran at **81.5 % against a 95 %
operational threshold**, with Nord-Kivu at 72.5–78.1 %; national test positivity was **12.3 % on ~532
samples/day** against a capacity of >5 000; Bas-Uélé let **18 of 23 isolation exits leave unauthorised
and untested in a single day**; a whole province's burial pillar (Tshopo) took zero swabs on a day it
received twelve death alerts; a response team was refused access to a military camp where a body lay;
seven bodies moved through Ituri's control points without immediate swabbing; and — most directly —
**40.3 % of the period's confirmations were of people confirmed only after they had died**, up from
32.8 %. Mild and moderate illness is invisible to that funnel. Independently, CDC's MMWR and its CFA
scenario assessment both record that only **15–20 % of newly confirmed cases had been previously
identified as contacts**, and WHO that **70–80 % of new cases come from outside contact lists**.

The ratio widened from 1.47× to 1.49× because this week's death-side movement (`s` up 0.034) helps deaths
directly while the case side was pulled the other way by a rising observed CFR, a falling λ and the
community debit — they very nearly, but not quite, cancel.

---

## 9. What changed since the 2026-12-01 prior, and why

| Item | 2026-12-01 | 2026-12-08 | Why |
|---|---|---|---|
| Anchor | 2026-11-29, 12 366 / 6 082, crude CFR 49.183 % | **2026-12-05, 12 758 / 6 332, crude CFR 49.632 %** | the series advanced six days |
| Window quality | 9 days; everything reconciled exactly | **6 days; cases, lab positives and the national death split reconcile exactly, but the daily PROVINCIAL itemisation is 3 deaths short** (Tshopo 35 → 38, never itemised) | the first live backfill observation since 22 July; it holds β_cases |
| Data repairs | 10-07/10-08 blanks; 10-30 at 5 058; 11-02 absent | **unchanged — no new conflicts; conflict list still ends 11-06** | — |
| **External corroboration** | none covered the window | **none again** — newest vintages still AfroWHO 15 Nov and Africa CDC 17 Nov; no WHO sitrep 28 | two consecutive runs on INSP alone; WHO leg of ρ now three weeks stale |
| New external source | US CDC CFA assessment, 2 Nov | **none** — web checks on 8 Dec found nothing newer than the existing set | the external anchors are one week older |
| **The 29 Oct Ituri harmonisation** | 30 days' non-absorption, INSP silent four weeks | **36 days; INSP silent five weeks** | `P_HARM_REAL` **0.68 → 0.65** and `r_g` **0.38 → 0.33** (both pro rata over six days) |
| Incidence | 604 over 9 d = 67.11/d; deaths 34.11/d | **392 over 6 d = 65.33/d (−2.7 %)**; deaths **41.67/d (+22.2 %)** | cases flat, deaths up sharply |
| **Incremental CFR** | 50.8 % (Ituri 47.7, N Kivu 57.9) | **63.8 %** (Ituri **58.1**, N Kivu **68.0**) | **+12.9 pts, the largest movement of the series** |
| **In-facility resolved lethality** | 37.6 % | **34.5 %** (recoveries +45 %) | the detection-conditioned signal moved the OTHER way |
| **Post-mortem-only confirmations** | 32.78 % | **40.31 %** | **+7.53 pts, the sharpest deterioration of the series** |
| Geography | 69 of 178 HZ; Kibirizi entered 22 Nov | **69 of 178 HZ, 249 health areas — unchanged on all six days** | first six-day run with no new health zone |
| **Death weights** (pooled 21 Nov – 5 Dec) | N Kivu 59.6 %, Ituri 36.8 % (9-day) | **N Kivu 59.96 %, Ituri 36.45 %, Haut-Uélé 3.05 %, Tshopo 0.54 %** | Tshopo re-enters the death weight |
| **ρ (non-CTE share of deaths)** | 0.620 (sd 0.058) | **0.618 (sd 0.058)** | window flow 64.50 → 63.20 %; the sd is held even though the window's own daily sd fell 0.096 → **0.041**, because the WHO leg is three weeks stale |
| **`s` (non-CTE death capture)** | 0.774 (0.509–0.958), two-window pool 15–29 Nov | **0.807 (0.613–0.949), the SAME pool ROLLED FORWARD to 21 Nov – 5 Dec** | **no estimator change — the declared rolling pool applied as declared.** Nord-Kivu's branch A has risen 73.8 → 85.2 → **88.8 %** over three windows and now carries 60 % of the weight |
| Usable province-days | 10 of 36 (27.8 %) | **10 of 12 fully usable in the two burden provinces (96.4 % of death weight)**, +6 Haut-Uélé B-only, +2 Tshopo; **one dropped day in the whole window** | the instrument roughly doubled |
| Dropped-day falsification | 3 of 6 impossible, 1 implausible, **2 not falsified** | **1 dropped day, independently falsified** (Ituri 3 Dec: 11 swabs vs 10 same-day post-mortem confirmations ⇒ 90.9 % implied positivity) | the rule's evidential support recovered |
| **`s` lower tail** | 0.508 (width 0.266) | **0.612 (width 0.195)** | computed, not chosen: the pessimistic reading now also uses **backlog-inclusive alert denominators** (N Kivu 27 Nov 122, 5 Dec 174) as a new named component |
| Method change | rolling two-window pool introduced | **branch B extended to province-days that publish swabs + bodies but no alert count** (Haut-Uélé) | without it Haut-Uélé leaves both branches; the no-Haut-Uélé sensitivity gives an identical published answer |
| Capture–recapture margin | not re-evaluable; 17 Nov gap carried | **still not re-evaluable; carried** | Ituri's community pillar last published a death sub-count on 9 November |
| **`g`** | median 0.9361, 90 % [0.9212, 1.000] | **median 0.9375, 90 % [0.9215, 1.000]** | `P_HARM_REAL` 0.68 → 0.65 and Ituri's death share 64.19 → 63.08 % |
| κ | 0.978 | **0.979** | computed: a fixed 134.6-death deficit diluted by D 6 082 → 6 332 |
| **λ (severity uplift)** | 1.11 | **1.10** | the incremental CFR rose 12.9 pts while the ONLY detection-conditioned lethality signal **fell** 3.1 pts and post-mortem-only confirmations rose 7.5 pts — that is an ascertainment signature, not a severity one, so λ is nudged down rather than up |
| Delay-adjusted CFR | 0.49842 | **0.50278** | crude CFR rose 0.45 pt; effective denominator 98.71 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.505 (0.221–0.787) | **0.496 (0.211–0.781)** | **+0.005** testing (throughput +1.1 % AND positivity 12.77 → **12.29 %**, both small); **+0.008** cascade (alerts **+31.7 %**, seven provinces transmitting, transfers 48.4 → **49.4 %**, follow-up 78.9 → **81.5 %** — tempered because validation fell 11.11 → **9.87 %** and the contact pool shrank 26 %); **−0.014** community (post-mortem-only **32.8 → 40.3 %**); **−0.008** periphery (Tshopo's burial pillar at 0 of 12, two physicians arrested at Lubunga, a military camp refusing a body alert, 7 bodies unswabbed at Ituri's crossings, 18 of 23 Bas-Uélé exits unauthorised, two Haut-Uélé health areas emptied by an armed incursion — **halved** by Nord-Kivu's burial performance, seven-province reporting and the follow-up gain) |
| Backfill credit | β_cases cut to 0.040; death effective 0.089 | **β_cases HELD at 0.040 (rule precondition not met); death effective 0.084** | three Tshopo deaths backfilled without a daily itemisation; `r_g` decays to 0.33 |
| **cases factor** | 1.82 (90 % 1.40–2.59) | **1.81 (90 % 1.41–2.52)** | current-gap factor 1.88 → **1.87×**: `s` lifts `q_gap` and the identity carries that into `p`, while a higher observed CFR, λ −0.01 and strand 2 −0.009 push the other way — they almost exactly cancel |
| **deaths factor** | 1.24 (90 % 1.09–1.68) | **1.21 (90 % 1.09–1.48)** | current-gap factor 1.27 → **1.24×** on `s`, partly given back by the smaller `r_g`; the upper bound tightens because `s`'s lower tail is computed on roughly twice the evidence |
| death:case ascertainment ratio | 1.47× | **1.49×** | `s` helps deaths directly; the case side was pulled down by the CFR identity |

**How the prior compared with what was observed, and what changed as a result.** The 2026-12-01 run is
not scoreable against a realised outcome — no ascertainment survey or capture–recapture line list exists
for this outbreak — so it can only be checked against the mechanisms it named. Eight of its calls can be
assessed:

* Its **uncertainty #2 warned that the rolling two-window pool is an estimator change mid-series** and
  that *"if the usable-day count recovers, the pool should be reconsidered; if it keeps falling, the pool
  should probably lengthen."* **The usable-day count recovered sharply** (10 of 12 in the burden
  provinces against 6 of 18). The pool is nonetheless **kept and simply rolled forward**, because
  reverting to a single window in the week the pooled and single-window readings agree to 0.003
  (0.807 vs 0.810) would be churn with no information content. Both are printed. This is the direct
  answer to the prior's own question.
* It wrote that the partial-sub-count rule was the dominant judgement and that **two of six dropped days
  were not independently falsified**. This window there is **one dropped day and it is falsified**, so
  the rule's evidential support recovered, and the lower tail of `s` narrows accordingly — from an
  absolute 0.266 to 0.195, *computed* from the pessimistic reading rather than chosen.
* It flagged `s`'s **oscillation** (1.32 → 1.28 → 1.34 → 1.26 → 1.27 as a death factor). It moved again,
  to 1.24, but this time the movement decomposes cleanly: Nord-Kivu's branch A has risen monotonically
  across three windows (73.8 → 85.2 → 88.8 %) and Nord-Kivu now carries 60 % of the death weight. That
  is a trend, not noise, and it is corroborated by a plausible implied post-mortem positivity (22.5 %).
* It cut `r_g` to 0.38 under the decay rule and said *"if a future sitrep absorbs them, `g` and `r_g`
  resolve at once."* **No sitrep absorbed them**; INSP's silence reached five weeks; the rule is applied
  again pro rata and **not** accelerated, for the same reason as last week (no new external vintage).
  `r_g` is now one week above its 0.30 floor.
* It introduced the rule **"−0.005 per further exactly-reconciling window, floored at 0.025"** for
  β_cases. **The precondition failed this week** and the rule was therefore *not* applied — three
  Tshopo deaths entered the national cumulative through provincial reconciliation with no daily
  itemisation. Pre-declaring the rule is what made it possible to decline to apply it without that
  looking like a convenient exception; the sensitivity at β = 0.035 is printed.
* It said **λ oscillates within ±0.02 of 1.11 and should be read as stable**, and identified that
  in-facility lethality moves mainly on its recovery denominator. **Both held.** Recoveries moved 45 %
  this week and in-facility lethality moved with them — in the *opposite* direction to the incremental
  CFR. That is precisely the discrimination the prior set up, and it is why λ goes to 1.10 rather than
  up with the headline CFR.
* It applied the **symmetric testing rule** at −0.012 when both legs moved unfavourably. Both legs moved
  favourably this week, but by an order of magnitude less, so the credit is scaled rather than mirrored
  at full size: **+0.005**.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true**, and still asserted in the script (282 on 2026-08-05; 91 on 2026-07-11; 14 673 on
  2026-08-05).

Net direction of travel: **the death-capture machinery improved materially, led by Nord-Kivu, while the
case-finding funnel sent its clearest deterioration signal yet — and the published case answer barely
moved because the two offset through the CFR identity.** Two in five confirmations this window were of
people never found alive; the incremental CFR jumped 12.9 points on an unchanged virus; a province's
burial pillar took zero swabs on a day it received twelve death alerts; two clinicians were arrested;
and a body lay unsampled inside a military camp that refused the response access. Against that,
Nord-Kivu swabbed 88 % of every death alert it received, seven provinces reported alerts, contact
follow-up rose 2.6 points, testing stabilised, and the window produced the first direct sight of the
backfill channel since July.

---

## 10. Main uncertainties

1. **`s` rose 0.034 in one week and almost all of it is one province.** Nord-Kivu is 60 % of the pooled
   death weight and its branch A went 73.8 → 85.2 → 88.8 % over three windows. If that is a reporting
   artefact rather than a real improvement — for instance if the swab counts include bodies the pillar
   handled but the alert counts exclude some it did not — the death factor is materially understated.
   The check available is the implied post-mortem positivity, 22.5 % on Nord-Kivu's kept days, which is
   plausible; the check *not* available is any external verification, because no agency published
   anything covering the window (§10.6).
2. **The lower tail of `s` narrowed from 0.266 to 0.195.** It is computed, not chosen, and the evidence
   base roughly doubled — but a narrowing interval in a week when the only independent observer is the
   reporting agency itself deserves to be flagged rather than celebrated. The pessimistic reading gives
   `s` = 0.612 (death factor **1.48×**, case factor **2.01×**), at this run's 90 % upper bound.
3. **One kept day looks like a partial sub-count and the rule does not catch it.** Ituri published 14
   swabs on 1 December against 43 burials (32.6 %, above the 25 % threshold, so kept) while confirming 9
   Ituri community deaths by post-mortem swab that same day — an implied positivity of 64.3 %, well above
   any plausible ceiling. Dropping it would *raise* `s`, so the bias runs against this run's direction of
   travel; it is recorded for symmetry with the days that are dropped.
4. **Nord-Kivu's 5 December backlog.** 88 alerts arrived on top of 86 postponed, 80 burials were done and
   **87 alerts were postponed again**. The central specification uses the day's own alerts (88), as
   repair rule (i) and INSP's own completion arithmetic require; the backlog-inclusive denominator (174)
   enters only the pessimistic tail. If backlogged bodies are *not* reached the next day, the central
   `s` is too high.
5. **Both branches of `s` condition on a burial alert having been raised.** Neither denominator contains
   a death for which no alert was ever raised. The only correction is the capture–recapture margin
   (φ × gap = 0.0097), and it is **not re-evaluable for a second run** — Ituri's community-engagement
   pillar last published a death sub-count of its community alerts on 9 November. This is a structural
   optimism inherited from every previous run and the single highest-value missing dataset here: Ituri's
   two pillars' line lists with their overlap.
6. **No external agency published anything covering this window, for the second run running.** There is
   no WHO external situation report 26 or 28, no ECDC update and no Africa CDC brief after 17 November,
   so the anchor rests on INSP alone, the WHO leg of ρ is three weeks stale, and there is no independent
   check on burial completion, contact follow-up or the community-death share — in the very week when
   the burial-completion numbers moved the published answer most.
7. **Window death weights versus cumulative death weights, still sharply divergent.** `s` is measured on
   the pooled window's deaths but applied to the cumulative stock: Ituri is 36.4 % of the pooled window
   against 63.1 % of the cumulative, Nord-Kivu 60.0 % against 32.3 %, and Ituri is the *worse*-capturing
   of the two (79.4 % of reached bodies against Nord-Kivu's 94.0 %). Cumulative weighting would give a
   lower `s` and a higher death factor. The mismatch is real and is the largest structural caveat on the
   death side after §10.1.
8. **ρ's sd is held at 0.058 although the window's own daily spread collapsed to 0.041.** Holding it is
   the conservative choice (wider than the data), justified by the three-week-stale WHO leg. ρ remains
   the least influential of the five death-side inputs.
9. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions. At
   λ = 1.00 the case factor is **1.90**, at 1.11 **1.78**, at 1.25 **1.66**.
10. **The λ judgement is the key case-side call of this run and it is a judgement.** Reading a 12.9-point
    incremental-CFR jump as ascertainment rather than severity is supported by the detection-conditioned
    lethality falling at the same time and by post-mortem-only confirmations rising 7.5 points — but if
    the outbreak genuinely became more lethal (a new chain in a worse-served area, say), λ should have
    risen and the case factor would be nearer 1.66–1.78 rather than 1.81.
11. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV population-immunity survey exists for the present outbreak** and no
    BDBV-specific asymptomatic fraction exists in the literature, so it is not assessable and is
    deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2× *infection* multiplier is
    not comparable with the case multiplier here.
12. **Over a fifth of confirmed cases have no recorded outcome.** 2 830 of 12 758 (22.18 %) are neither
    dead nor recovered, and the resolved-outcome CFR is 63.78 %. The delay adjustment corrects only the
    right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded deaths.
    Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre.
13. **Signals the permitted evidence does not let me assess.** No population-immunity survey (mild/
    asymptomatic fraction); no line lists and therefore no true capture–recapture; and **no
    suspected-case denominator** — the CSV's three suspected-case columns last carry a value on
    2026-08-05, 2026-07-11 and 2026-08-05 respectively, and no source in the repository publishes a
    suspected-case series, so "suspected cases never tested" **cannot be quantified at all**. The alert
    cascade (31 161 alerts, 9.87 % validated, 49.4 % of those transferred) is used as a proxy and is not
    the same quantity. Also unassessable: age- or sex-specific ascertainment, and care-seeking behaviour
    beyond the refusal, absconding, strike, arrest and attack incidents INSP records.
14. **The external anchors are the weakest-dated input and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from May and
    June, and web checks on 8 December found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are
    used to keep the lower tail wide, not to set the level.
15. **A small external disagreement with the series.** CDC's CFA assessment gives 10 498 cases and 5 107
    deaths as of 31 October against the in-repo 10 467 / 5 103 (+31 / +4). ECDC's 28 October figures match
    the series exactly. The in-repo series is used throughout, as the task requires.
16. **The contact-pool collapse is ambiguous.** Contacts under follow-up fell 26 % nationally and 59 % in
    Ituri in six days while incidence was flat. A steady-state calculation (~26 Ituri cases/day × 10.6
    contacts/case × 21 days ≈ 5 800) suggests the new figure is the realistic one and the old one carried
    stale listings — in which case the follow-up-rate improvement is partly compositional, which is why
    the cascade credit is +0.008 rather than +0.015. But a de-listing of genuinely-at-risk contacts would
    look identical in the data, and the repository contains no way to tell.
17. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ from any
    third target. For `s` the fitted 95th percentile is 0.949, just above the pooled death-weighted
    branch-B reading of 0.881 — and branch B is the *upward-biased* bracket. The effect is to make the
    published death factor's **lower** bound (1.09) a little more optimistic than the bracketing design
    on its own would support. Truncating `s` at branch B was considered and rejected for the reason
    §10.5 gives: because both branches condition on an alert, branch B is not a bound on `s` as modelled.
18. **The failure mode continues to be violence, detention and labour action, not only under-resourcing.**
    Two treating physicians arbitrarily arrested; a response team refused entry to a military camp where
    a body lay; an armed incursion emptying two health areas and scattering listed contacts and community
    relays; attempted sabotage of a health centre; three strategic control points closed for insecurity,
    one for over two months; a transit-centre strike leaving a province's ambulance data 63 % complete;
    September and October bonuses unpaid. People removed from ascertainment this way are never swabbed and
    never counted.
19. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from strong-but-contested
    in Nord-Kivu (94 % of reached bodies swabbed, 88 % of all death alerts, but contact follow-up the
    lowest in the country on five of six days and only 5 of 15 community incidents resolved within 48 h)
    to moderate in Ituri (79 % of reached bodies swabbed, burial completion 64–86 %, three control points
    inactive, bodies moved from crossings unswabbed) to thin in Haut-Uélé (3 of 13 laboratories on
    3 December, a body unsampled inside a military camp, two health areas emptied by armed men) to
    collapsing in Tshopo (12 death alerts and zero swabs on 4 December, two clinicians arrested) and
    **near zero in Bas-Uélé** (18 of 23 isolation exits unauthorised and untested in a day) and unmeasured
    in the three small provinces.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.917, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **5.6e-17** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, asserted byte-identical to `forecasts/underreporting/2026-12-01_full.csv`'s header); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-12-05`);
  rates to 3 dp and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.271 in reporting rate (0.553 vs 0.824), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel in which only 9.87 % of
  alerts are validated and only 49.4 % of those reach a treatment centre, contact follow-up ran at 81.5 %
  against a 95 % threshold, and 40.3 % of confirmations were of people already dead, while deaths have a
  dedicated physical capture route that swabbed 79.4 % (Ituri) to 94.0 % (Nord-Kivu) of the bodies teams
  actually reached — and the gap widened this week for the reason given in §8.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: three consecutive runs produce a byte-identical CSV (md5
  `55f8cf193d8c9528c30ab09777ff6b59`), from either script location.
* `forecast_date` = 2026-12-08, the pipeline's current UTC date; only information published at or before
  the 2026-12-08 cutoff is used (the newest sources are INSP sitrep n°205 for the reporting day of
  5 December 2026, Africa CDC SitRep 177 of 17 November, WHO external situation report 27 with data as
  of 15 November 2026, and the US CDC CFA scenario assessment of 2 November 2026).
