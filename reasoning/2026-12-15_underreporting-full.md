# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-12-15  **Information cutoff:** 2026-12-15 (the repository as it stands)
**Output:** `forecasts/underreporting/2026-12-15_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-12-15_underreporting_model.py`. It reproduces every number below,
asserts every transcribed figure against the in-repo series before it is used, prints the sensitivities
and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261215, 600 000 draws; numpy only —
no scipy is available, so the regularised incomplete gamma function is implemented in the script). Three
consecutive runs produce a byte-identical CSV (md5 `88584eefb137fd134d60c87d6bd7a0e3`).

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that retrospective
reconciliation will still recover. Everything credited back is **pending** (that task); everything left
is the permanent, **never-reported** share estimated here. **This run the boundary moves back towards
"pending" for the first time in six weeks**, because INSP's own daily highlights now report a live
data harmonisation and reconciliation between the national data-management pillar and the provinces of
Ituri and Tshopo, with a stakeholder validation meeting pending (§2.2, §7).

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-12-08_full.csv` (anchor 2026-12-05) and
`reasoning/2026-12-08_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`. Where a figure is
a *previous run's own published parameter* it is stated as such (φ, the carried conditioning gap,
strand 2's starting level, the κ deficit, `a`, the pooled community-death numerator through 5 December,
and the previous run's window-2 burial components — the last of which are **re-verified against
`npi_summary.json` this run rather than carried on trust**, see §4.3).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-12-12** | **13 210** | **6 598** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-12-12,13210,6598,3721,,,1082,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The file's last row is 2026-12-12 and it carries **both**, so the
anchor is 2026-12-12 for both metrics. The script asserts the raw cells before any derivation — every
row of the window (`RAW["2026-12-06"] … RAW["2026-12-12"]`), the previous anchor
`RAW["2026-12-05"] == ("12758","6332","3596","1019")`, the 2 August cell `RAW["2026-08-02"][1] ==
"1707"` used by ρ, the documented 6 November conflict `RAW["2026-11-06"][0] == "10878"` and the
30 October cell `RAW["2026-10-30"][1] == "5058"` that fixes the series on the **unharmonised** track —
and asserts that no later row exists and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **6 598 / 13 210 = 49.947 %** (49.632 % at the previous anchor —
  a fifth consecutive weekly rise, this time **+0.31 pt**, and the series has now crossed 50 % once,
  on the 11 December reporting day);
- recovered 3 721 (+125 over seven days = **17.86/day**, against 29.17/day last period, **−39 %**);
- **2 891 of 13 210 confirmed cases (21.88 %) have no recorded outcome** (22.18 % last run);
- resolved-outcome CFR 6 598 / 10 319 = **63.94 %** (63.78 % last run — essentially unchanged for a
  ninth week);
- suspected cases in isolation **1 082** at the anchor against 1 019 a week earlier (the column runs
  970 → 1 013 → 1 073 → 1 082 → 1 053 → 1 083 → 1 082 across the window, a recovery from the early-
  December decline). It is reporting-completeness-driven and is used only qualitatively.

**The suspected-case columns still cannot support the "suspected cases never tested" signal.** The
script prints the last non-blank cell of each and asserts it: `national_cumulative_suspected_cases`
**282 on 2026-08-05**, `national_cumulative_suspected_deaths` **91 on 2026-07-11**, and
`national_suspected_cases_under_investigation` **14 673 on 2026-08-05**. All three have been blank for
more than four months, and no source in the repository publishes a suspected-case series. **This is the
one signal the task names that the permitted evidence does not let me quantify** (see §10.13); the
alert cascade of §6 is used as its proxy instead.

Corroborated to the unit by **INSP situation report n°212** for the reporting day of 12 December
(`spread_summary.json`, entry `DRC`): *"records 52 new confirmed cases and 23 confirmed deaths
(14 community deaths and 9 deaths in treatment centres) nationally in the past 24 hours, notified in
three provinces: Ituri (14), North Kivu (35) and Haut-Uélé (3) … Cumulative national totals reach
13,210 confirmed cases and 6,598 confirmed deaths (case fatality 49.9%)."*

**Geography at the anchor:** **69 of 178 health zones (38.8 %)** and **249 of 3 104 health areas
(8.0 %)** across eight provinces — **unchanged on every day of the window**, now thirteen consecutive
days with no newly affected health zone. INSP reports on each of 7–12 December that **19 health zones
have reached at least 42 days without a new confirmed case and 5 more are between 22 and 42 days**.
Ituri is down to **65.0 % of cumulative confirmed cases** (65.8 % on 6 December), again the lowest
reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — **exact on both the cumulative and the daily flow**

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 590 | 4 089 | +170 | +95 | `spread_summary` entry 1, n°212 |
| Nord-Kivu | 3 863 | 2 212 | +270 | +170 | entry 8, n°212 |
| Haut-Uélé | 608 | 252 | +11 | +1 | entry 44, n°212 |
| Tshopo | 121 | 38 | +1 | 0 | entry 46, n°209 (last provincial line, 9 Dec) |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **13 210** | **6 598** | **+452** | **+266** | **matches the national cumulative exactly** |

The script asserts both cumulative sums against the anchor cells. It also asserts the **daily**
provincial itemisation: Ituri 20+9+9+20+18+15+4 = 95, Nord-Kivu 31+23+20+30+32+15+19 = 170, Haut-Uélé
1+0+0+0+0+0+0 = 1, Tshopo 0 → **266 = the national flow, exactly**. Last week the itemisation was three
deaths short (the unattributed Tshopo reconciliation); **this week it closes to the unit**. The
community/CTE split also reconciles exactly: Ituri 53 community + 42 CTE, Nord-Kivu 103 + 67,
Haut-Uélé 1 + 0 → 157 + 109 = 266.

### 1.2 In-repo data corrections and source conflicts — unchanged

* **2026-10-07 and 2026-10-08** — both case/death cells still blank in the CSV. Repaired from the
  itemised sitrep flows (n°146: 59 new confirmations / 37 confirmed deaths; n°147: 58 / 33) off the
  published 2026-10-06 cell, giving **8 787 / 4 242** then **8 845 / 4 275**; the script asserts that
  this lands exactly on the published 2026-10-09 cell (8 845 + 69 = 8 914, 4 275 + 40 = 4 315).
* **2026-10-30 — the series is on the UNHARMONISED track by construction, not by my choice.**
  `DRC_numerical_data_daily_metadata.json` (`github_parser_conflicts`, date 2026-10-30) records
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372", resolution
  "github_retained"`. The script asserts the retained cell and re-reads the metadata.
* **2026-11-06, a documented 1-case source conflict** (`github_value "10878"`, `parser_value "10879"`),
  `github_retained`. Asserted.
* **No new conflicts in the window** — the metadata conflict list still ends at 2026-11-06.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02. Nine days; the
  incidence reconstruction of §3 interpolates the cumulative linearly across them and the script asserts
  the exact list. **No day of the anchor window is missing.**
* One internal inconsistency in INSP's own text: sitrep n°208 describes 68 cases as *"a 17.2% increase
  on the previous day (58 cases)"* while n°207 published 48 for that day. Recorded, not repaired — the
  cumulative cells are unaffected.

### 1.3 External corroboration (web, cited) — **the streak of blind runs is broken**

`data/context-summaries/screened_reports.json` shows that the anchor window is covered **in the
repository** by INSP daily sitreps only; the newest non-INSP vintages in-repo are still **AfroWHO
2026-11-15** (external situation report 27) and **Africa CDC 2026-11-17** (SitRep 177), and the script
asserts that no non-INSP file dated after 17 November exists. **There is still no WHO external
situation report 26 or 28**, so the WHO leg of ρ is now **four weeks stale**.

**A web check on 2026-12-15 found one new external vintage that does cover the window:**

* **ECDC, Communicable disease threats report / Ebola outbreak event page, updated 10 December 2026
  16:00** — *"As of 9 December 2026, DRC has reported a total of 12 956 confirmed cases, including
  6 445 related deaths"* (data up until 8 December). That is the in-repo `2026-12-08` row
  (`12956,6445`) **to the unit**, and the script asserts the equality. The same page states
  *"Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation"*,
  that *"it is likely that the outbreak in DRC is larger than currently reported"* because of
  *"gaps in epidemiological information and limited follow-up of contacts"*, and gives
  *"81.6% of identified case contacts were under follow-up in the affected provinces"* — which is
  INSP's own 8 December figure (24 647/30 215 = 81.6 %) to the decimal.
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10> and
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (both retrieved
  2026-12-15).

This matters twice over: it is the **first independent confirmation of the counts since 17 November**,
and its harmonisation sentence **independently corroborates** the live reconciliation INSP reports in
its own highlights (§2.2), which is the single most consequential new fact of this run.

Searches on 2026-12-15 for a December 2026 **ascertainment** estimate (share of cases detected) returned
nothing newer than the existing anchor set — the May 2026 Imperial/WHO work, the June 2026 ECDC
modelling overview, the August 2026 Africa CDC/INRB/Imperial 30–40 %, and the September 2026 CDC MMWR
contact-tracing figures. The external ascertainment anchors are therefore **one week older again**
(§6). Sources checked: <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>,
<https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (all retrieved 2026-12-15).

Earlier external corroboration of the series, both on the **unharmonised** track, is unchanged and
restated for traceability:

* **ECDC, data up to 28 October 2026**: *"a total of 10 274 confirmed cases, including 4 992 related
  deaths"* — the CSV's 2026-10-28 row (`10274,4992`) to the unit.
* **US CDC, Center for Forecasting and Outbreak Analytics, scenario assessment, 2 November 2026, counts
  as of 31 October 2026**: 10 498 confirmed cases and 5 107 deaths, against the in-repo 10 467 / 5 103
  (**+31 / +4** — a minor disagreement with the series, recorded and not reconciled; the DRC series in
  `data/processed/` remains the reference for all counts).
  <https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
  It remains the newest outbreak-specific **ascertainment** statement anywhere: *"the proportion of
  cases detected is not known"*, repeating Africa CDC's **30–40 %** of 20 August 2026 as the only
  quantitative figure, **67 %** community deaths as of 10 September, and **15–20 %** of cases arising
  from known contacts as of 12 July against a 90 % target.

---

## 2. Anchor period (6 – 12 December 2026, sitreps n°206 – 212) — all seven days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 6 Dec | n°206 | 82 | 36 | 16 | 12 840 | 6 384 |
| 7 Dec | n°207 | 48 | 15 | 17 | 12 888 | 6 416 |
| 8 Dec | n°208 | 68 | 15 | 14 | 12 956 | 6 445 |
| 9 Dec | n°209 | 81 | 35 | 15 | 13 037 | 6 495 |
| 10 Dec | n°210 | 68 | 27 | 23 | 13 105 | 6 545 |
| 11 Dec | n°211 | 53 | 15 | 15 | 13 158 | 6 575 |
| 12 Dec | n°212 | 52 | 14 | 9 | 13 210 | 6 598 |
| **window (7 d)** | | **452** | **157** | **109** | | **266** |

Cases reconcile exactly (452 = 13 210 − 12 758); the **national itemised death split reconciles
exactly** (157 + 109 = 266 = 6 598 − 6 332); and, as §1.1 shows, the **provincial daily itemisation
also reconciles exactly** for the first time in two weeks.

* incidence **452/7 = 64.57 cases/day** (65.33 last period, **−1.2 %**); deaths **266/7 = 38.00/day**
  (41.67, **−8.8 %**);
* **incremental CFR 266/452 = 58.85 %** (63.78 % last period, **−4.9 pts**) while the crude cumulative
  CFR rose 49.632 → **49.947 %**;
* intra-CTE confirmed deaths **109/7 = 15.57/day** (15.33); community deaths **157/7 = 22.43/day**
  (26.33); **recoveries fell 29.17 → 17.86/day (−39 %)**;
* **community share of the window's itemised confirmed deaths 157/266 = 59.02 %** (63.20 % last run) —
  the lowest weekly reading since early November. Daily values ranged 46.9 % (7 Dec) to 70.0 % (9 Dec),
  a between-day sd of **0.093** against 0.041 last window;
* **34.73 % of the window's confirmations were community deaths confirmed only post mortem**
  (157/452, against 40.31 % last run) — **a 5.58-point improvement, the sharpest one-week improvement
  this indicator has shown, and the single most important case-side signal of the week**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **109/234 = 46.58 %**, against 92/267 = 34.46 % last period — a 12.1-point rise, but see the reading
  below;
* provincial incremental CFRs: **Ituri 95/170 = 55.88 %** (58.06 % last run), **Nord-Kivu
  170/270 = 62.96 %** (68.02 %), Haut-Uélé 1/11 = 9.09 %;
* cumulative provincial CFRs: Ituri 47.60 %, Nord-Kivu 57.26 %, Haut-Uélé 41.45 %, Tshopo 31.40 %;
* window death weights: **Nord-Kivu 63.91 %, Ituri 35.71 %, Haut-Uélé 0.38 %, Tshopo 0 %**. Cumulative
  death weights are very different — **Ituri 62.04 %, Nord-Kivu 33.56 %, Haut-Uélé 3.82 %, Tshopo
  0.58 %** — and §4.3 now acts on that mismatch rather than only recording it.

**The key joint reading of this window.** Three case-finding observables moved together in the
favourable direction — post-mortem-only confirmations −5.6 pt, community share of deaths −4.2 pt,
incremental CFR −4.9 pt — while the one detection-conditioned lethality measure rose 12.1 points. The
rise is almost entirely a *denominator* move: recoveries fell 39 % on daily values of 16, 25, 21, 13,
12, 32 and 6, with the 12 December value of 6 looking like an incomplete discharge day, while intra-CTE
deaths were flat (15.33 → 15.57/day). The **cumulative** version of the same measure — the
resolved-outcome CFR — is unchanged at 63.9 % for a ninth week. So the detection-conditioned signal is
noise this week and the case-finding signals are the informative ones: **case ascertainment improved
modestly**. λ is therefore returned to the centre of its band rather than raised with the in-facility
number (§5).

**No WHO 21-day comparison is available for this window** (still no external situation report 28).

### 2.1 Testing, measured over the window

The sitreps for n°206–212 do not publish a national "samples analysed / positives" line, so the
national throughput is **reconstructed by summing the provincial laboratory lines** in
`npi_summary.json` (entry 5): 527, 421, 607, 578, 461, 531, 575 → **3 700 samples analysed, 528.6/day**
(531.5/day last window, **−0.6 %**), implying a pooled positivity of **452/3 700 = 12.22 %**
(12.29 % last window). Both legs are flat. This is a reconstruction, not a published national figure,
and is treated as approximate (§10.9).

### 2.2 **The new fact of this run: a live data reconciliation naming Ituri and Tshopo**

`context_summary.json` entry 445 records, among INSP's **daily highlights on every one of the seven
days** 6–12 December, that *"a work of harmonisation and reconciliation of the data is under way
between the team of the Data Management pillar and the provinces of Ituri and Tshopo, and that a
harmonisation meeting with the stakeholders will be held for validation"*, and on 8, 10, 11 and
12 December that **"493 deaths remain unattributed to any health zone in Ituri"**, so that *"the series
published for the two provinces may still be revised"*. ECDC's page of 10 December says the same in its
own words (§1.3).

This is the direct evidence the previous five runs did not have. It does not move a *count*; it moves
the **boundary between permanent loss and pending backfill**, and it is the reason `P_HARM_REAL` and
`r_g` are raised in §4.5 and §7 rather than decayed again. 493 unattributed deaths is 12.1 % of Ituri's
cumulative 4 089 — an attribution gap inside the published provincial total, not a shortfall of it, so
it is used as corroboration that Ituri's death database carries exactly the kind of unreconciled
structure the 29 October harmonisation addressed, not as a separate arithmetic term.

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

* Crude CFR 6 598/13 210 = 0.49947 → **delay-adjusted CFR = 0.50572** at `w0 = 0.6080, μ = 6 d`
  (0.50278 last run, **+0.29 pt**).
* Effective denominator **13 046.7 of 13 210 reported cases (98.76 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.50183** (`w0 = 0.78, μ = 4`) to **0.51194** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.50572, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  21.88 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 63.94 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (6 598+314)/13 210 = **52.32 %**. That
  is carried in `g`, not in CFR_adj's centre.

The *incremental* CFR fell 4.9 points while the *cumulative delay-adjusted* CFR rose 0.29 pt, because one
seven-day window of 452 cases is 3.4 % of a 13 210-case denominator. That is correct behaviour: the
identity is a statement about the whole stock.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 6 Dec | 36/52 = 69.2 % | `spread_summary.json` entry `DRC` (n°206) |
| 7 Dec | 15/32 = 46.9 % | (n°207) |
| 8 Dec | 15/29 = 51.7 % | (n°208) |
| 9 Dec | 35/50 = 70.0 % | (n°209) |
| 10 Dec | 27/50 = 54.0 % | (n°210) |
| 11 Dec | 15/30 = 50.0 % | (n°211) |
| 12 Dec | 14/23 = 60.9 % | (n°212) |
| **Pooled flow 6 – 12 Dec** | **157/266 = 59.023 %** (63.200 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 12 Dec** | **2 976/4 660 = 63.863 %** (2 819/4 394 last run, + 157/266) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** — unchanged, now **four** weeks stale | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |
| CDC CFA scenario assessment, as of 10 Sep | 67 % of deaths in the community | CDC CFA, 2 Nov 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.638627 × (6 598 − 1 707)) / 6 598 = (945.68 + 3 123.52)/6 598 = 0.616732
```

ρ is the same documented, fixed blend the eleven previous runs used (the weights were chosen so the rule
reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not rule):

```
ρ = 0.65 × 0.616732 (cumulative-consistent) + 0.22 × 0.590226 (current flow) + 0.13 × 0.594142 (WHO week)
  = 0.400876 + 0.129850 + 0.077238 = 0.607964  →  0.608
```

→ **ρ ~ N(0.608, 0.060) truncated [0.46, 0.82]**, against 0.618 (sd 0.058) last run — **down 0.010**.
The sd is **widened** from 0.058 to 0.060, because the window's own daily spread was 46.9–70.0 % with a
between-day sd of **0.093** (against 0.041 last window) and the WHO leg is now four weeks stale. ρ
remains the least influential of the five death-side inputs (§10.8).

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
  the day's completed burials, taking the larger of the completed burials and swabs + named failures).
  Biased **up**: it conditions on reaching the body.

**The rolling two-window pool is kept and rolled forward**, as declared: the oldest window (21–29 Nov)
drops out, the newest (6–12 Dec) comes in, so the pool is **30 November – 12 December, thirteen
reporting days**. Window 1's components were re-extracted this run from `npi_summary.json` (entries 4,
70, 119, 112) rather than carried on trust and match the previous run's published values to the unit.

**NAMED CHANGE, and the only methodological change this run: the death weights.** Previous runs
weighted the two death-weighted brackets by the *pooled window's* deaths. `s` is measured on the current
window but applied to the **whole stock** of deaths up to the anchor, and the two weightings have
diverged sharply: Nord-Kivu is **62.2 %** of the pooled window's deaths but only **33.6 %** of the
cumulative stock, while Ituri — the **worse**-capturing province — is **35.9 %** of the window and
**62.0 %** of the stock. Uncertainty §10.7 of the 2026-12-08 run called this *"the largest structural
caveat on the death side after §10.1"*. This run acts on it: the death-weighted brackets use a **50/50
blend of the pooled-window and the cumulative-stock death weights** (Ituri 0.48946, Nord-Kivu 0.47885,
Haut-Uélé 0.02590, Tshopo 0.00579). Both end points are printed as sensitivities and the effect is
small: window-only `s` = 0.817 (case 1.78 ×, death 1.21 ×), cumulative-only `s` = 0.790 (1.80 ×,
1.24 ×), published blend `s` = 0.804 (1.79 ×, 1.23 ×). The blend is the midpoint by construction, so
this change costs almost nothing in the published numbers and removes a structural bias.

**Repair rule (i) — alert denominator — holds on every day of window 2 that prints a completion
percentage.** Ituri 54/77 = 70.1 % (printed 70 %), 39/54 = 72.2 % (72.2 %), 62/84 = 73.8 % (74 %),
62/108 = 57.4 % (57.4 %), 67/80 = 83.75 % (83.8 %), 50/67 = 74.6 % (74.6 %); Nord-Kivu 57/80 = 71.3 %
(71.3 %). The denominator is therefore **the day's own alerts as INSP itself computes completion** —
which also settles Nord-Kivu's large carried-over pools (below).

**Repair rule (ii) — partial swab sub-counts.** A published swab count strictly between zero and **25 %**
of the same day's burial count is treated as one pillar's contribution rather than the day's total, and
the day is dropped; **a published zero is kept**. The rule drops **one province-day in the whole
window**:

| Dropped day | alerts | burials | swabs | swabs ÷ burials |
|---|---|---|---|---|
| Nord-Kivu 8 Dec | 62 | 69 | 2 | 2.9 % |

**It is independently falsified twice over.** Nord-Kivu confirmed **12 community deaths by post-mortem
swab on 8 December** against a published swab count of 2 (an implied post-mortem positivity of 600 %),
and the province's own laboratory line for the same day records *"290 samples received and all analysed
… 73 from deaths with 10 positives, 14 %"*. The "2" cannot be the day's total.

**Unusable days (no burial/swab record published at all):** Ituri 10 December; Tshopo 6 December.
So **25 of the 28 province-days in the window are usable**, against 10 of 12 last window and 6 of 18 the
window before. Haut-Uélé now publishes an **alert** count on all seven days, so it enters branch A for
the first time; the branch-B refinement introduced last run is therefore no longer load-bearing.

Window-2 components, for traceability (`npi_summary.json`, as swabs / alerts / bodies):
**Ituri** 6 Dec 63/77/79 (*"77 alerts received, 54 burials (70 %) and 63 bodies swabbed, with 16 swab
failures"*); 7 Dec 35/54/42; 8 Dec 59/84/70; 9 Dec 79/108/91; 11 Dec 61/80/79; 12 Dec 52/67/58.
**Nord-Kivu** 6 Dec 69/78/71; 7 Dec 77/84/77; 9 Dec 83/92/87; 10 Dec 57/75/62; 11 Dec 68/80/68;
12 Dec 58/72/62. **Haut-Uélé** 6 Dec 5/5/5; 7 Dec 2/3/2; 8 Dec 2/2/2; 9 Dec 6/7/6; 10 Dec 3/3/3;
11 Dec 3/4/3 (*"one body having been taken away before the arrival of the burial team"*); 12 Dec 5/5/5.
**Tshopo** 7 Dec 1/11; 8 Dec 1/12; 9 Dec 1/8; 10 Dec **0/13, a published zero, kept**; 11 Dec 1/17;
12 Dec 3/12.

| Province | pooled swabs | alerts (A) | ratio A | bodies reached (B) | ratio B | blended death weight |
|---|---|---|---|---|---|---|
| **Ituri** | 245 + 349 = **594** | 370 + 470 = **840** | **70.714 %** | 310 + 419 = **729** | **81.481 %** | 0.48946 |
| **Nord-Kivu** | 356 + 412 = **768** | 401 + 481 = **882** | **87.075 %** | 376 + 427 = **803** | **95.641 %** | 0.47885 |
| **Haut-Uélé** | 21 + 26 = **47** (A: 26, w2 only) | **29** (w2 only) | **89.655 %** | 24 + 26 = **50** | **94.000 %** | 0.02590 |
| **Tshopo** | 2 + 7 = **9** | 25 + 73 = **98** | **9.184 %** | — (B ≡ A) | **9.184 %** | 0.00579 |

```
blended death-wtd A = 0.48946×0.70714 + 0.47885×0.87075 + 0.02590×0.89655 + 0.00579×0.09184 = 0.78683
blended death-wtd B = 0.48946×0.81481 + 0.47885×0.95641 + 0.02590×0.94000 + 0.00579×0.09184 = 0.88168
pooled-weighted A   = (594+768+26+9)/(840+882+29+98)   = 1 397/1 849 = 0.75554
pooled-weighted B   = (594+768+47+9)/(729+803+50+98)   = 1 418/1 680 = 0.84405
s_raw = mean of the four                                              = 0.81702   (prev 0.81704)
```

**`s_raw` is flat to the fourth decimal place, and that stability is informative.** Ituri's branch A
improved sharply (64.9 → 70.7 % pooled; its window-2 reading alone is 349/470 = 74.3 % against 66.2 %
last window), Haut-Uélé entered branch A at 89.7 %, and Nord-Kivu eased slightly (87.4 → 87.1 %) — while
Tshopo collapsed from 16.7 % to 9.2 %. Moving the weights towards the stock (which shifts weight from
Nord-Kivu to Ituri) exactly offsets Ituri's own improvement. The instrument is no longer oscillating.

#### 4.4 Capture–recapture margin — **still not re-evaluable; the 17 November gap is carried**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The community-engagement pillar last
published a **death sub-count** of its community alerts on **9 November**; a text search of all four
summary files finds no such sub-count anywhere in 30 November – 12 December. The bound is therefore
**not re-evaluable for a third run**, and the 17 November conditioning gap is carried forward:

```
conditioning gap (17 Nov) = 69/103 − 69/116.6 = 0.66990 − 0.59176 = 0.07814   (carried)
margin = φ × gap × Ituri BLENDED death weight = 0.3419 × 0.07814 × 0.48946 = 0.01308
s = 0.81702 − 0.01308 = 0.80395
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs. The margin is larger
than last run's 0.00974 only because the blended weights give Ituri a larger share. The script prints
`s` with no margin at all: death factor 1.21 against the published 1.23.

**This margin is the only term that corrects for the fact that both branches condition on a burial alert
having been raised.** Neither denominator contains deaths for which no alert was ever raised. The design
therefore treats `s` as "capture given an alert" and corrects for alert coverage only through this small
φ·gap term. That is an inherited structural optimism, recorded in §10.5. One partial cross-check is
available this week: INSP's national surveillance tables record **1 194 alerts "among the dead"** over
the seven days (151, 138, 179, 180, 143, 198, 205) against **1 115 burial-pillar alerts** summed across
the four provinces — the two instruments cover substantially the same universe, which is weak evidence
that burial alerts are not a small subset of notified deaths.

**Lower tail — the pre-declared pessimistic rule.** The 5th percentile of `s` is pinned to the
alternative reading in which **(a) every dropped partial sub-count day is taken as a genuine total**
(Nord-Kivu 8 Dec, plus window 1's Ituri 3 Dec) **and (b) branch A's denominator is backlog-inclusive
wherever the sitrep states the carried-over pool separately** — Nord-Kivu 5 Dec 88+86 = 174, 7 Dec
84+87 = 171, 9 Dec 92+72 = 164, 10 Dec 75+98 = 173, 12 Dec 72+76 = 148; Ituri 11 Dec 83 alerts handled
rather than the 80 on which INSP computes its own completion.

```
pessimistic blended A 0.61440 | blended B 0.82932 | pooled A 0.58385 | pooled B 0.79677
s_p05 (computed) = mean of the four − margin = 0.69301
computed absolute lower width = 0.80395 − 0.69301 = 0.111     (prev run's published width 0.195)
```

**A DECLARED NARROWING FLOOR is applied, and it binds.** Absent an independent external instrument
covering **burial completion**, the absolute lower width of `s` may narrow by at most **25 % in one
week**: `width = max(computed, 0.75 × previous) = max(0.111, 0.146) = 0.146`, so the published
5th percentile is **0.658** rather than 0.693. The ECDC vintage of 10 December corroborates the
**counts**, not burial completion, so the floor applies. The reasons for not accepting the full
arithmetic narrowing are concrete: (i) both branches still condition on an alert and the
capture–recapture correction is un-re-evaluable for a third run; (ii) Nord-Kivu's postponement pool is
now **structural**, 90, 99, 89, 76, 89 and 78 alerts carried to the following day on the six usable days,
roughly one full day of inflow permanently in arrears; (iii) branch B is by construction insensitive to
that backlog, and two of the four bracketing components are branch B, which is why the computed
pessimistic reading narrows faster than the underlying uncertainty does.

→ **`s` ~ Beta(18.741, 4.570), mean 0.804, median 0.813 (90 % 0.657–0.920)**, against 0.807
(0.613–0.949) last run.

*This remains the single most influential judgement on the death side.* Script-printed alternatives:
**no margin** `s` = 0.817, death factor **1.21×**; **pooled-window weights only** 0.817, **1.21×**;
**cumulative weights only** 0.790, **1.24×**; **branch A alone** 0.787, **1.24×**; **branch B alone**
0.882, **1.16×**; **the computed pessimistic reading** 0.693, **1.35×**; **the published 5th
percentile** 0.658, **1.39×**; **held at last run's 0.807**, **1.22×**; **Nord-Kivu 8 Dec kept (rule
off)** 0.775, **1.25×**.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body) and
from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from
3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372)
remains the only measurement of it.

**What the new window adds — and it reverses the direction of travel.**

1. **Forty-three reporting days (31 Oct – 12 Dec) have now passed with no re-absorption** (36 at the
   previous anchor). Ituri's published cumulative runs 4 014 → 4 023 → 4 032 → 4 052 → 4 070 → 4 085 →
   **4 089**, each step **exactly** the day's itemised deaths (20, 9, 9, 20, 18, 15, 4) off the
   unharmonised base; the script asserts all seven steps.
2. **INSP's five-week silence has ENDED.** The exercise is named in the highlights of **all seven days**
   of the window, explicitly between the data-management pillar and **Ituri and Tshopo**, with a
   stakeholder validation meeting pending and 493 Ituri deaths unattributed to any health zone (§2.2);
   ECDC independently reports the DRC data as *"under continuous review and harmonisation"* (§1.3).

```
Ituri gap rate            = 314 / 3 750 = 0.083733
Ituri share of national confirmed deaths at the anchor = 4 089 / 6 598 = 0.619733   (0.630764 last run)
1 − g = harm_real × 0.083733 × (0.619733 + e × 0.380267)
```

* **`P_HARM_REAL` = 0.70 — RAISED from 0.65.** The decay rule (−0.03 per further week of continued
  **silence**, floor 0.60) has its precondition **falsified**: the silence ended. A formal exercise being
  re-opened for the same province is positive evidence that the discrepancy it corrected is real, and
  the 493 unattributed deaths quantify a live zone-level discrepancy inside Ituri's own total. The value
  is set one step above the 0.68 at which the decay began, not higher, because the +314 still has not
  been absorbed. *Against:* INSP reverted the next day in October; WHO, ECDC and Africa CDC do not carry
  the figure; the originating report's own provincial table gave 3 769 where its highlights gave 3 750,
  a 19-death internal inconsistency. The remaining 0.30 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 38.03 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9369, 90 % [0.9215, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93219**. End-point sensitivities: `g` = 1.000 (harmonisation spurious) → case factor
**1.72×**, death factor **1.18×**; `g` = 0.9163 (Ituri's rate applied nationally) → **1.81×** and
**1.24×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>) independently supports a pre-detection deficit,
recording that this outbreak *"had more cases at detection than the comparison outbreaks did"*. This is a
**fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − 134.64 / 6 598 = 1 − 0.020406 = 0.979594
```

→ **κ ~ N(0.980, 0.028) truncated [0.86, 1.0]** (0.979 last run). Computed, not set.

### 4.7 Arithmetic (medians)

```
R        = ρ·a/((1−ρ)·s) = (0.607964 × 0.969935)/(0.392036 × 0.803950) = 0.589685/0.315194 = 1.870862
q_field  = κ · (a + s·R)/(1 + R) = 0.979594 × (0.969935 + 0.803950 × 1.870862)/2.870862
         = 0.979594 × 2.473960/2.870862 = 0.979594 × 0.861752 = 0.844167
q_gap    = g · q_field = 0.932188 × 0.844167 = 0.786922   (MC median 0.7967)
```

→ **q_gap (current death gap) = MC median 0.797 (90 % 0.683–0.891)**, i.e. a current-gap death factor of
**1.26×**, against 0.804 / 1.24× last run. Of the five inputs, `s` **−0.003** and ρ **−0.010** carry
essentially all of the movement; κ **+0.001**, `a` unchanged, and `g` is a touch lower at the median draw
because `P_HARM_REAL` rose.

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
**N(1.11, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 49.9 % CFR has
to be explained by missed mild cases, so a **higher λ pushes case underreporting down**.

*The movement that drove last week's downward nudge has reversed.*

*Downward pressure on the "severity" reading*
* **The incremental CFR fell 63.8 % → 58.8 %**, with **Ituri 58.1 → 55.9 %** and **Nord-Kivu
  68.0 → 63.0 %**;
* **post-mortem-only confirmations fell 40.3 % → 34.7 %** and the community share of deaths
  63.2 % → 59.0 %.

*Upward, but noise*
* **In-facility resolved lethality rose 34.5 % → 46.6 %** — entirely because recoveries fell 39 % on
  lumpy daily values (16, 25, 21, 13, 12, 32, 6) while intra-CTE deaths were flat. The **cumulative**
  resolved-outcome CFR, the stable version of the same measure, is **63.9 %** against 63.8 %.

**The reading.** Last week λ was nudged to 1.10 because the incremental CFR rose while the
detection-conditioned measure fell. Both have now reversed, and the stable cumulative version of the
detection-conditioned measure has not moved at all for nine weeks. λ therefore returns to **1.11**, the
centre of its band, rather than being pushed up with a one-week in-facility number whose denominator is
visibly incomplete. λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 → 1.10 → 1.12 →
1.10 → 1.11 → 1.10 → **1.11**.

→ **CFR_true = 0.328 × 1.11 = 0.36408** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36408/0.50572 = 0.71993**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here. (0.71762 last run — essentially unchanged: λ's rise and the observed CFR's
rise almost exactly cancel.)

→ **p_cfr = q_gap × p/q**, MC median **0.568** (90 % 0.417–0.753; 0.568 last run). The `p/q` ratio itself
has MC median **0.718** (90 % 0.546–0.927).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.587, 3.689), mean 0.493, median 0.493 (90 % 0.208–0.781)**, the net of four named movements off
last run's 0.496:

```
strand 2 = 0.496  +0.000 (testing)  −0.006 (cascade)  +0.010 (community)  −0.007 (periphery)
         = 0.493
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.208.

**(0.000) Testing: flat on both legs, with offsetting caveats.**

| Indicator | Anchor period 6–12 Dec (7 days) | Previous window 30 Nov–5 Dec | Direction |
|---|---|---|---|
| **National samples analysed per day** | **528.6** (3 700 over 7 d, reconstructed §2.1) | 531.5 | −0.6 % |
| **National test positivity** | **452/3 700 = 12.22 %** | 12.29 % | −0.07 pt |

The previous run's rule applies ±0.015 when both legs move together; movements of −0.6 % and −0.07 pt
are an order of magnitude below last week's already-small ones, so the credit rounds to **0.000**.
Caveats recorded and not debited, because they roughly offset the flat headline: **only 3 of Haut-Uélé's
13 laboratories (23 %) functioned on 8, 9, 10, 11 and 12 December**; **Nord-Kivu's analysis backlog
persisted** (259 of 293 samples analysed on 11 December, 300 of 306 on 12 December); **Tshopo took only
2 of 13 post-mortem swabs and sampled 10 of 28 suspected cases on 9 December** for family refusals;
**Bas-Uélé received 6 samples on 11 December and analysed none**; the laboratory pillar named sample
conservation (heat, no refrigerators) and non-conforming samples as structural constraints on
10 December; and **no sampling or analysis at all was recorded in Sud-Ubangi**. Against that, positivity
on Nord-Kivu's samples *from deaths* ran 14–37 % all window against 6.7–15 % on living suspects, further
evidence that the living-case stream is the leaky one.

**(−0.006) The alert cascade: a new investigation gap, falling volume, and documented incoherence.**

| Indicator | Anchor period (7 d) | Previous window | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled)** | 33 777 = **4 825.3/day** | 5 193.5/day | **worse, −7.1 %** |
| **Alert verification** | 100 % on 6 of 7 days (98.5 % on 8 Dec) | 100 % | ~flat |
| **Validated as suspected cases** | 3 388/33 777 = **10.03 %** | 9.87 % | better, +0.16 pt |
| **Investigated ÷ validated** | 3 053/3 388 = **90.11 %** | **100 %** | **worse — a NEW gap** |
| **Transferred ÷ validated** | 1 774/3 388 = **52.36 %** | 49.43 % | better, +2.93 pt |
| **Contact follow-up (INSP, pooled)** | 175 447/216 833 = **80.91 %** | 81.45 % | worse, −0.54 pt |

The **new investigation gap** is the most important item: for the first time in the series, validated
suspected cases are not all investigated — 78.4 % on 9 December, 84.3 % on 10 December, 86.1 % on
11 December, 83.7 % on 12 December. Those are people the system identified as suspect and then did not
work up. Two further debits: INSP's own published alert figures are documented as **not moving
coherently** (*"the stated components not summing to the stated total"* on 8 December; the validation
figure of 566 *"appears to have been carried forward unchanged"* on 9 December while the alert
denominator fell 17 %), and Ituri's contact-follow-up figures were published **unchanged on 8 and
9 December** before being refreshed. Daily contact follow-up ran 75.0, 81.2, 81.6, 83.8, 80.0, 82.8,
82.0 % — below the 95 % operational threshold on every day, with **Nord-Kivu (66.4–80.5 %) and
Haut-Uélé (63.9–79.7 %) the weakest**. Credits: seven provinces transmitted alert data on **all seven**
days, the validation rate and the transfer rate both improved, and the contact denominator stabilised
around 31 000 and is being refreshed daily again after the early-December collapse. Net **−0.006**.

**(+0.010) The community stream improved on the one signal that is specifically about case-finding.**

* **Post-mortem-only confirmations fell 40.31 % → 34.73 %** (−5.58 pt) — the sharpest one-week
  improvement this indicator has shown. One in three of the window's confirmations was of someone never
  found alive, against two in five last week.
* The INSP community share of confirmed deaths fell 63.20 % → **59.02 %**.
* Supporting: **19 health zones at ≥42 days without a confirmed case and 5 more at 22–42 days**, reported
  on every day from 7 December; no newly affected health zone for thirteen consecutive days.
* The previous run debited **−0.014** for a +7.53 pt deterioration, i.e. ~0.0019 per point after its own
  tempering. Symmetric application to −5.58 pt gives **+0.010**.

**(−0.007) The periphery degraded again — refusals, absconding, strikes and access.**

*Debits:*
* **Tshopo's burial pillar has effectively collapsed**: 13 alerts and **no swab and no burial** on
  10 December; 17 alerts (all community) and **one swab, no complete burial** on 11 December; 12 alerts
  and 3 swabs on 12 December. INSP names *"the absence of incinerators in the morgues and the low
  mobilization of the trained morgue agents"*.
* **Tshopo's refusals widened**: *"family refusals limited the province's post-mortem swabbing to two of
  13 bodies and its sampling to 10 of 28 suspected cases"* (9 December); **eight refusals of isolation**
  preventing the transfer of all validated alerts (11 December); **18 suspected cases left unisolated**
  (12 December), with two followed only by community relays at Kibibi and Zawadi.
* **A confirmed case absconded from Viadana (Bas-Uélé)**, status still to be clarified on 8 December;
  **14 unauthorised exits at Dakwa** on 6 December, *"without laboratory results, after clinical
  improvement"*; 51 suspected cases in isolation in the province with none receiving nutritional care.
* **Ten discharges without medical advice in Ituri** over the window (2 on 7 Dec, 1 on 8 Dec, 1 on 9 Dec,
  a **confirmed case** on 11 Dec, 5 suspected cases at CT Jina on 12 Dec), and **two living alerts
  validated at Ituri's points of control refused transfer** (Mambasa, Nizi) on 8 December.
* **Two bodies linked to a presumed ADF attack at Mandima (Belabela) were not swabbed** (7 December);
  **three bodies were not secured at Musienene and Kalunguta** after refusal of the body bag
  (12 December); **two at Musienene** on 8 December; **a dead body at the PK15 Banalia crossing was not
  intercepted** because the taxi drivers refused to cooperate (12 December).
* **Access and coverage**: Haut-Uélé's point-of-entry reporting completeness fell to **23.5 %** (9 Dec)
  and **29.4 %** (12 Dec), a febrile traveller refused investigation and transfer at Mangwene
  (11 December); Bas-Uélé has only **22 of 61 control points activated (36 %)** with no strategic point
  at all; Nord-Kivu's Kyaghala and Butuhe crossings remain non-functional, Butuhe closed since a
  provider was killed on 26 September; Nord-Ubangi registered **no activity at all** on 11 December.
* **The surveillance pillar itself names** *"insecurity, population displacement and refusals and
  community resistance — producing contacts lost to follow-up and zones not covered or only partly
  covered"* among the obstacles to contact follow-up and active case finding (10 December), and
  *"refusals of transfer to the treatment and transit centres and suspected cases not transported"*.
* **Strikes and pay arrears were given explicit operational effect**: INSP names *"the impact of the
  health professionals' strike movements on the functioning of the health areas and of the health
  facilities"* among the coordination pillar's major challenges on 12 December; the Masereka transit
  centre strike continued; community-engagement members in Tshopo remained unpaid, with a duplication of
  names on the payment lists.

*Credits that roughly halve the debit from ≈ −0.015:*
* **Tshopo's points of control reached 30 of 30 activated with 100 % reporting completeness** (10 and
  12 December), a real improvement in one of the two weakest provinces.
* **Security escorts** accompanied burial teams at the Bundji cemetery (Beni) and IPC teams at Kasanga
  on 10 December; Bas-Uélé's response remained secured with a permanent police presence.
* **Nord-Kivu's and Haut-Uélé's burial swabbing stayed strong** (95.6 % and 94.0 % of bodies reached).
* **Nineteen health zones at ≥42 days without a confirmed case**, reported daily from 7 December.

**External ascertainment anchors.** Web checks on 2026-12-15 again found **no newer outbreak-specific
ascertainment estimate**; the anchor set is unchanged and one week older.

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
* **ECDC, 10 December 2026** — qualitative only: *"it is likely that the outbreak in DRC is larger than
  currently reported"*, attributed to *"gaps in epidemiological information and limited follow-up of
  contacts"*. It is the newest statement of direction and it is consistent with this forecast; it
  quantifies nothing. <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10>

All the quantitative anchors are older than the anchor date and all sit at or below this prior, so they
keep the **lower tail** wide rather than shifting the centre. Ascertainment improves as a response
matures and improves last at the periphery (Dalziel 2018), and between 22 May and 12 December the
confirmed count rose roughly hundredfold and the laboratory network reached 30 sites.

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

→ **p_gap (current case gap) = MC median 0.533 (90 % 0.376–0.692)**, a current-gap case factor of
**1.88×** (1.87× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — HELD at 0.040.** `β_cases ~ Beta(1.162, 27.894), mean 0.040, median 0.030
(90 % 0.003–0.111)`.

*Stock–flow calibration.* The declared rule is **−0.005 per further exactly-reconciling window, floored
at 0.025**, and **its precondition is met this week** — the daily provincial itemisation closes to the
unit (§1.1). The rule is nonetheless **suspended, not applied**, and the reason is new and documented:
INSP's highlights on **all seven days** report an open harmonisation and reconciliation between the
national data-management pillar and Ituri and Tshopo, with a validation meeting pending and 493 Ituri
deaths unattributed to any health zone, and INSP itself says the two provinces' published series *"may
still be revised"*; ECDC independently describes the DRC data as *"under continuous review and
harmonisation"*. Cutting the backfill credit in the week the response announces a live reconciliation
would be perverse. The suspension is declared to last while the exercise is open. Sensitivity printed by
the script: at β = 0 the case factor is **1.85×**; at β = 0.035 (the rule applied anyway) it is
**1.80×** against the published 1.81×.

**Deaths — the structured credit is kept and its recovery rate is RAISED for the first time.** The
missing death stock is split:

```
D_true             = D_pub / q_gap                          (6 598 / 0.7967 → ≈ 8 282 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                      (≈ 480 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket    (≈ 1 204 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.130, 4.896), mean 0.39, median 0.38 (90 % 0.14–0.67)` — RAISED from mean 0.33.** The
  decay rule `r_g ← max(0.85^(weeks) × r_g_prev, 0.30)` is a hazard-style discount for continued
  non-absorption **with no sign of the exercise**. The second half of that precondition has failed: the
  exercise is explicitly live, naming Ituri, on every day of the window, with a validation meeting
  pending. One decay step is therefore **reversed at the same 15 %-per-week rate** —
  `0.33 / 0.85 = 0.388 → 0.39` — capped at 0.45 because the +314 still has not actually been absorbed
  after 43 reporting days. **This is the exact boundary with the late-reporting task**: everything
  `r_g` credits back is pending for that task, everything it leaves is permanent here.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the ordinary
  low rate.

This yields an **effective death backfill credit of median 0.100 (90 % 0.009–0.234)**, against 0.084 last
run. Script-printed end points: with **no credit at all** (`r_g` = 0) the death factor is **1.26×**; at
last run's `r_g` = 0.33 it is **1.23×**; with **full recovery** (`r_g` = 1) it is **1.18×**.

**Why the asymmetry is justified.** The 29 October harmonisation added **no cases** (Ituri's case count
moved 7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side
is therefore purely inferential — it raises the estimated true death total and hence, at a fixed true
CFR, the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.553      (p_gap 0.533 + β_cases credit)
q_DRC  MC median 0.821      (q_gap 0.797 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.553** (0.432–0.672) | 0.398–0.705 | **1.81×** (1.49–2.31 / 1.42–2.51) |
| **deaths** | **0.821** (0.737–0.886) | 0.709–0.902 | **1.22×** (1.13–1.36 / 1.11–1.41) |

Equivalently `underreporting_rate` medians **0.447** (cases, 80 % 0.328–0.568) and **0.179** (deaths,
80 % 0.114–0.263).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **23 909** (90 % 18 726–33 167) ⇒ ≈ **10 699 cases never captured**;
true deaths ≈ **8 041** (90 % 7 315–9 300) ⇒ ≈ **1 443 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **34.0 %** (MC median, 90 % 24.7–42.9 %), close
to the benchmark 32.8 % × 1.11 = 36.4 % by construction of the identity (the shortfall is the asymmetric
backfill credit, which adds relatively more to the death numerator than to the case one) — while the
*observed* confirmed CFR of 49.9 % is fully explained by ~45 % of cases and ~18 % of deaths never being
captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's INRB/Imperial
modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is more optimistic
than that model's *rate* but consistent with its *level* having grown with the confirmed count
(5 105 → 13 210 confirmed over sixteen weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.49× better than cases** (1.49× last run)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with
a post-mortem swab — that operates even when the person never sought care. Over the usable days of the
pooled thirteen-day window Nord-Kivu swabbed 768 of the 803 bodies its teams reached (**95.6 %**),
Haut-Uélé 47 of 50 (**94.0 %**) and Ituri 594 of 729 (**81.5 %**); Nord-Kivu swabbed **87.1 % of every
death ALERT it received** and Haut-Uélé **89.7 %**. A corpse that a burial team reaches in a monitored
health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 10.0 % of alerts were validated as suspected cases, only 90.1 % of those were
investigated and only 52.4 % were transferred** to a transit or treatment centre; contact follow-up ran
at **80.9 % against a 95 % operational threshold**, with Nord-Kivu at 66.4–80.5 % and Haut-Uélé down to
63.9 %; national test positivity was **12.2 % on ~529 samples/day** against a laboratory network WHO put
at over 5 000 samples/day; a confirmed case absconded from Viadana; fourteen patients left isolation at
Dakwa without laboratory results in a single day; eighteen suspected cases were left unisolated in
Tshopo on one day for refusals; a whole province's burial pillar took zero swabs on a day it received
thirteen death alerts; and — most directly — **34.7 % of the period's confirmations were of people
confirmed only after they had died**. Mild and moderate illness is invisible to that funnel.
Independently, CDC's MMWR and its CFA scenario assessment both record that only **15–20 % of newly
confirmed cases had been previously identified as contacts**, and WHO that **70–80 % of new cases come
from outside contact lists**.

The ratio is unchanged at 1.49× because the two sides moved by almost the same amount: the death side
lost a little to a lower ρ and a slightly lower `s` and gained it back from the raised `r_g`, while the
case side gained from λ and the community credit and lost it to the cascade and periphery debits.

---

## 9. What changed since the 2026-12-08 prior, and why

| Item | 2026-12-08 | 2026-12-15 | Why |
|---|---|---|---|
| Anchor | 2026-12-05, 12 758 / 6 332, crude CFR 49.632 % | **2026-12-12, 13 210 / 6 598, crude CFR 49.947 %** | the series advanced seven days |
| Window quality | 6 days; provincial itemisation 3 deaths short | **7 days; cases, the national community/CTE split AND the daily provincial itemisation all reconcile exactly** | the Tshopo gap closed |
| Data repairs | 10-07/10-08 blanks; 10-30 at 5 058; 11-02 absent | **unchanged — no new conflicts; conflict list still ends 11-06** | — |
| **External corroboration** | none, for a second run | **ECDC event page of 10 Dec: 12 956 / 6 445 for data to 8 Dec, matching the in-repo row to the unit; contact follow-up 81.6 % matching INSP** | the first independent check in three runs |
| **The 29 Oct Ituri harmonisation** | 36 days' non-absorption, INSP silent five weeks | **43 days — but INSP reports the harmonisation/reconciliation with ITURI AND TSHOPO as live in the highlights of all SEVEN days, with a validation meeting pending and 493 Ituri deaths unattributed to any health zone; ECDC says the data are "under continuous review and harmonisation"** | `P_HARM_REAL` **0.65 → 0.70** and `r_g` **0.33 → 0.39**: the decay rules' precondition (silence) is falsified and one step is reversed |
| Incidence | 392 over 6 d = 65.33/d; deaths 41.67/d | **452 over 7 d = 64.57/d (−1.2 %)**; deaths **38.00/d (−8.8 %)** | both easing |
| **Incremental CFR** | 63.8 % | **58.8 %** (Ituri 55.9, N Kivu 63.0) | **−4.9 pts, reversing last week's record rise** |
| **Post-mortem-only confirmations** | 40.31 % | **34.73 %** | **−5.58 pts, the sharpest improvement of the series** |
| **In-facility resolved lethality** | 34.5 % | **46.6 %** | up 12.1 pts, but entirely on a 39 % fall in recoveries; the cumulative resolved-outcome CFR is flat at 63.9 % for a ninth week |
| Geography | 69 of 178 HZ, unchanged 6 days | **69 of 178 HZ, unchanged 13 days; 19 HZ at ≥42 days without a case** | transmission chains closing |
| **Death weights** | window-only: N Kivu 60.0 %, Ituri 36.4 % | **BLENDED 50/50 window+cumulative: Ituri 48.9 %, N Kivu 47.9 %, Haut-Uélé 2.6 %, Tshopo 0.6 %** | **the one method change**: `s` is measured on the window but applied to the stock; this answers the prior's own §10.7 |
| **ρ (non-CTE share of deaths)** | 0.618 (sd 0.058) | **0.608 (sd 0.060)** | window flow 63.20 → 59.02 %; sd widened because the window's own daily sd rose 0.041 → **0.093** and the WHO leg is four weeks stale |
| **`s` (non-CTE death capture)** | 0.807 (0.613–0.949), pool 21 Nov – 5 Dec | **0.804 (0.657–0.920), the declared pool ROLLED FORWARD to 30 Nov – 12 Dec** | `s_raw` flat to 4 dp (0.81704 → 0.81702): Ituri's branch A rose 64.9 → 70.7 % and Haut-Uélé entered branch A at 89.7 %, exactly offset by moving weight from Nord-Kivu to Ituri |
| Usable province-days | 10 of 12 in the burden provinces | **25 of 28 across all four provinces**; one dropped day, one missing Ituri day, one missing Tshopo day | the instrument widened again |
| Dropped-day falsification | 1 dropped day, falsified | **1 dropped day (N Kivu 8 Dec), falsified TWICE**: 12 same-day post-mortem confirmations against 2 published swabs, and a laboratory line of 73 samples from deaths | the rule's evidential support is now strong |
| **`s` lower tail** | 0.612 (width 0.195) | **0.658 (width 0.146)** | the computed pessimistic reading gives 0.693 (width 0.111); a **declared narrowing floor** (max 25 %/week without an independent burial-completion instrument) binds and holds the width at 0.146 |
| Capture–recapture margin | not re-evaluable; carried | **still not re-evaluable; carried** (margin 0.0131 on the blended Ituri weight) | Ituri's community pillar last published a death sub-count on 9 November |
| **`g`** | median 0.9375, 90 % [0.9215, 1.000] | **median 0.9369, 90 % [0.9215, 1.000]** | `P_HARM_REAL` 0.65 → 0.70 offset by Ituri's death share 63.08 → 61.97 % |
| κ | 0.979 | **0.980** | computed: a fixed 134.6-death deficit diluted by D 6 332 → 6 598 |
| **λ (severity uplift)** | 1.10 | **1.11** | the incremental CFR FELL 4.9 pts and post-mortem-only confirmations fell 5.6 pts, reversing last week's movement, while the only contrary signal is a one-week in-facility number whose recovery denominator fell 39 % and whose cumulative version is flat |
| Delay-adjusted CFR | 0.50278 | **0.50572** | crude CFR +0.31 pt; effective denominator 98.76 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.496 (0.211–0.781) | **0.493 (0.208–0.781)** | **0.000** testing (both legs flat); **−0.006** cascade (alerts −7.1 %, a **new** 10 % investigation gap, follow-up −0.54 pt, documented carry-forward artefacts — against +0.16 pt validation, +2.93 pt transfers, seven provinces on all seven days); **+0.010** community (post-mortem-only **40.3 → 34.7 %**); **−0.007** periphery (Tshopo's burial pillar at 0/13 then 1/17, 18 unisolated suspects, a confirmed case absconded at Viadana, 14 unauthorised exits at Dakwa, 10 Ituri discharges without medical advice, ADF-linked bodies unswabbed, Haut-Uélé PoE completeness 23.5 %, strikes with explicit operational effect — halved by Tshopo's 30/30 control points, security escorts and 19 HZ at ≥42 days) |
| Backfill credit | β_cases held 0.040; death effective 0.089 → 0.084; `r_g` 0.33 | **β_cases HELD at 0.040 (rule precondition MET but SUSPENDED); death effective 0.100; `r_g` 0.39** | the live Ituri/Tshopo reconciliation moves stock from "never" to "pending" |
| **cases factor** | 1.81 (90 % 1.41–2.52) | **1.81 (90 % 1.42–2.51)** | current-gap factor 1.87 → **1.88×**: a lower ρ and `s` push `q_gap` down and the identity carries that into `p`, almost exactly offset by λ +0.01 and the community credit |
| **deaths factor** | 1.21 (90 % 1.09–1.48) | **1.22 (90 % 1.11–1.41)** | current-gap factor 1.24 → **1.26×** on the lower ρ and `s`, partly given back by the larger `r_g`; the interval tightens on both sides because `s`'s tail is computed on roughly twice the evidence and floored |
| death:case ascertainment ratio | 1.49× | **1.49×** | the two sides moved by the same amount |

**How the prior compared with what was observed, and what changed as a result.** The 2026-12-08 run is
not scoreable against a realised outcome — no ascertainment survey or capture–recapture line list exists
for this outbreak — so it can only be checked against the mechanisms it named. Seven of its calls can be
assessed:

* Its **uncertainty #7** called the window-versus-cumulative death-weight mismatch *"the largest
  structural caveat on the death side after §10.1"* and noted that cumulative weighting *"would give a
  lower `s` and a higher death factor"*. **That is exactly what the arithmetic shows this week**
  (cumulative-only `s` = 0.790 against window-only 0.817), and the mismatch widened. The weights are
  therefore moved half-way to the stock. The prior's own diagnosis is what licensed the change, and both
  end points are printed so the reader can see it costs 0.01 on the published death factor.
* Its **uncertainty #1** warned that `s`'s rise was *"almost all one province"* (Nord-Kivu, 60 % of the
  window weight) and asked whether it was real. **Nord-Kivu held at 87.1 % of alerts and 95.6 % of bodies
  reached** with a plausible implied post-mortem positivity of 22.1 %, so the rise was real; the
  re-weighting now limits how much of the answer any one province can carry.
* Its **uncertainty #2** flagged that the lower tail of `s` had narrowed from 0.266 to 0.195 *"in a week
  when the only independent observer is the reporting agency itself"*. The computed tail narrowed again,
  to 0.111. **A narrowing floor is therefore declared and applied**, holding the width at 0.146, with the
  three structural reasons (alert-conditioning, Nord-Kivu's permanent ~85-alert backlog, branch B's
  insensitivity to it) stated. This is the direct answer to the prior's own concern.
* Its **uncertainty #10** said the λ call was *"the key case-side call of this run and it is a
  judgement"*, resting on reading a 12.9-point incremental-CFR jump as ascertainment rather than
  severity. **The jump reversed within one week** (−4.9 pts), which supports that reading, and λ returns
  to 1.11. Had the jump been severity, the incremental CFR would not have fallen back while
  post-mortem-only confirmations fell with it.
* It declared the rule **"−0.005 per further exactly-reconciling window, floored at 0.025"** for
  β_cases and applied the held value when the precondition failed. **This week the precondition is
  met** — and the rule is nonetheless suspended, for a documented reason that did not exist last week
  (the live Ituri/Tshopo reconciliation). Pre-declaring the rule is what makes it possible to decline to
  apply it transparently; the sensitivity at β = 0.035 is printed and moves the case factor by 0.01.
* It applied the decay rules to `P_HARM_REAL` and `r_g` on the strength of INSP's silence and wrote
  *"if a future sitrep absorbs them, `g` and `r_g` resolve at once."* **No sitrep absorbed them, but the
  exercise re-opened**, which is the intermediate case the rule did not cover. Both parameters are moved
  back one step and the reversal rule is now declared explicitly.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true**, and still asserted in the script.

Net direction of travel: **the case-finding funnel sent its clearest improvement signal of the series
while the alert cascade developed a new leak, and the death side's permanent-loss estimate eased slightly
because a live reconciliation moved stock from "never reported" to "pending".** One in three
confirmations this window was of someone never found alive, against two in five last week; the
incremental CFR fell back 4.9 points; thirteen days passed with no newly affected health zone and
nineteen health zones reached 42 days without a case. Against that, one in ten validated suspects was
never investigated, a province's burial pillar took no swab at all on a day it received thirteen death
alerts, a confirmed case absconded, eighteen suspected cases were left unisolated for refusals, and the
health workers' strike was given explicit operational effect in INSP's own challenge list.

---

## 10. Main uncertainties

1. **The death-weight change is a methodological judgement made mid-series.** Blending window and
   cumulative weights is the right direction for an estimand defined on the stock, but it assumes the
   *current* province-specific capture rates are informative about the *historical* ones. Ascertainment
   almost certainly used to be worse everywhere, so applying today's `s_p` to the whole stock is already
   generous; the blend makes it less so, not more. The two end points differ by 0.027 in `s` and 0.03 in
   the death factor, so the choice is not load-bearing — but it is a choice.
2. **The lower tail of `s` is floored, not computed.** The arithmetic gives 0.111; 0.146 is published.
   The floor is a declared judgement about instrument independence, not a measurement. If the
   pessimistic arithmetic is right, the published 90 % death interval is too wide at the top; if the
   structural concerns are right, it is still too narrow. The computed pessimistic reading gives a death
   factor of 1.35× and the published 5th percentile 1.39×, both inside the published 90 % interval's
   upper reach of 1.41×.
3. **Nord-Kivu's burial backlog is now structural.** 90, 99, 89, 76, 89 and 78 alerts were carried to the
   following day on the six usable days, roughly one full day of inflow permanently in arrears, and the
   pool is not shrinking. The central specification uses the day's **received** alerts, as repair rule
   (i) and INSP's own completion arithmetic require; the backlog-inclusive denominators enter only the
   pessimistic tail. If backlogged bodies are not reached the next day, the central `s` is too high. A
   stable (non-growing) backlog implies throughput ≈ inflow, which is the reason the central choice is
   defensible — but the alert accounting does not close (543 alerts received against 474 burials over the
   window with a flat backlog), so some alerts are resolved outside the burial pathway in ways the data
   do not describe.
4. **Both branches of `s` condition on a burial alert having been raised.** Neither denominator contains
   a death for which no alert was ever raised. The only correction is the capture–recapture margin
   (φ × gap = 0.0131), and it is **not re-evaluable for a third run** — Ituri's community-engagement
   pillar last published a death sub-count of its community alerts on 9 November. This is a structural
   optimism inherited from every previous run and the single highest-value missing dataset here. The one
   partial check available (1 194 national alerts "among the dead" against 1 115 burial-pillar alerts) is
   consistent with the two instruments covering the same universe, but it is not a coverage estimate.
5. **The ECDC vintage corroborates the counts, not the mechanisms.** It confirms 12 956 / 6 445 to the
   unit and reproduces INSP's contact-follow-up figure, which means it is reading the same national
   source rather than measuring independently. There is still no WHO external situation report 26 or 28,
   so there is no independent check on burial completion, community-death share or the alert cascade, and
   the WHO leg of ρ is four weeks stale.
6. **INSP's own alert figures are documented as incoherent in early December.** The validation count of
   566 was carried forward unchanged on 8 and 9 December while the alert denominator fell 17 %, the
   8 December components do not sum to the stated total, and Ituri's contact-follow-up figures were
   published unchanged on two consecutive days. The cascade credit (−0.006) rests partly on those
   numbers. The new investigation gap (90.1 %) is the item most likely to be a reporting artefact rather
   than a real failure, and it is the largest single component of the cascade debit.
7. **The national testing figures are a reconstruction.** Sitreps n°206–212 publish no national
   "samples analysed / positives" line, so §2.1 sums the provincial laboratory lines. Provinces that
   publish "received" and "analysed" separately, or publish nothing (Sud-Ubangi, Nord-Ubangi on several
   days), make this approximate. It is used only for a ±0.015-scale credit that this week rounds to zero.
8. **ρ's sd is widened to 0.060 although the published value moved only 0.010.** The window's daily
   spread doubled (0.041 → 0.093) on a seven-day window of 266 deaths. ρ remains the least influential of
   the five death-side inputs: holding it at 0.618 moves the death factor by under 0.01.
9. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions. At
   λ = 1.00 the case factor is **1.91**, at 1.10 **1.80**, at 1.25 **1.67**.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV population-immunity survey exists for the present outbreak** and no
    BDBV-specific asymptomatic fraction exists in the literature, so it is not assessable and is
    deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2× *infection* multiplier is
    not comparable with the case multiplier here.
11. **The λ reversal could be the noise and last week's jump the signal.** λ returns to 1.11 because the
    incremental CFR fell back within a week and the post-mortem-only share fell with it. If instead the
    outbreak really did become more lethal in late November and has not reverted, λ should be nearer
    1.20–1.25 and the case factor nearer 1.67–1.73. The one measure that would settle it — the cumulative
    resolved-outcome CFR — has not moved in nine weeks, which is the main reason for reading both weekly
    swings as ascertainment rather than severity.
12. **Over a fifth of confirmed cases have no recorded outcome.** 2 891 of 13 210 (21.88 %) are neither
    dead nor recovered, and the resolved-outcome CFR is 63.94 %. The delay adjustment corrects only the
    right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded deaths.
    Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre. The
    39 % fall in weekly recoveries, with the 12 December figure at 6, suggests the outcome-recording
    pipeline itself is lumpy.
13. **Signals the permitted evidence does not let me assess.** No population-immunity survey (mild/
    asymptomatic fraction); no line lists and therefore no true capture–recapture; and **no
    suspected-case denominator** — the CSV's three suspected-case columns last carry a value on
    2026-08-05, 2026-07-11 and 2026-08-05 respectively, and no source in the repository publishes a
    suspected-case series, so "suspected cases never tested" **cannot be quantified at all**. The alert
    cascade (33 777 alerts, 10.0 % validated, 90.1 % of those investigated, 52.4 % transferred) is used
    as a proxy and is not the same quantity. Also unassessable: age- or sex-specific ascertainment, and
    care-seeking behaviour beyond the refusal, absconding, strike and attack incidents INSP records.
14. **The external ascertainment anchors got older again.** Africa CDC / INRB / Imperial's 30–40 % is
    from August, WHO's "two to four times" from July, BlueDot and ECDC's quantitative work from May and
    June, and web checks on 15 December found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are
    used to keep the lower tail wide, not to set the level. ECDC's 10 December statement that the
    outbreak *"is likely larger than currently reported"* is the newest, and it is directional only.
15. **A small external disagreement with the series.** CDC's CFA assessment gives 10 498 cases and 5 107
    deaths as of 31 October against the in-repo 10 467 / 5 103 (+31 / +4). ECDC's 28 October and
    8 December figures match the series exactly. The in-repo series is used throughout, as the task
    requires.
16. **The live reconciliation could resolve either way.** If the validation meeting absorbs the +314 into
    the national cumulative, `g` and `r_g` resolve at once and the death factor falls towards 1.18×. If
    the exercise concludes that the harmonisation was spurious, `g` → 1 and the death factor falls to
    1.18× by a different route. The published 1.22× sits between the two live possibilities precisely
    because neither has happened yet; the asymmetric risk is that the exercise concludes the discrepancy
    is real **and** that the deaths are never republished nationally, which is the `r_g` = 0 corner at
    1.26×.
17. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ from any
    third target. For `s` the fitted 95th percentile is 0.920, above the blended death-weighted branch-B
    reading of 0.882 — and branch B is the *upward-biased* bracket. The effect is to make the published
    death factor's **lower** bound (1.11) a little more optimistic than the bracketing design on its own
    would support.
18. **The failure mode continues to be refusal, absconding, violence and labour action, not only
    under-resourcing.** A confirmed case escaped from Viadana; fourteen patients left isolation at Dakwa
    without results in a day; eighteen suspected cases were left unisolated in Tshopo for refusals; three
    bodies were not secured because the body bag was refused; two ADF-linked bodies went unswabbed at
    Mandima; a dead body at the PK15 Banalia crossing was not intercepted because taxi drivers refused;
    a febrile traveller refused investigation at Mangwene; and INSP named the strike movements' effect on
    the functioning of health areas and facilities. People removed from ascertainment this way are never
    swabbed and never counted.
19. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from strong in
    Nord-Kivu (95.6 % of reached bodies swabbed, 87.1 % of all death alerts, but contact follow-up
    66.4–80.5 % and a permanent burial backlog) to moderate in Ituri (81.5 % of reached bodies, burial
    completion 57–84 %, ten discharges without medical advice) to thin in Haut-Uélé (3 of 13 laboratories,
    point-of-entry completeness 23.5 %, contact follow-up 63.9 %) to collapsing in Tshopo (13 death
    alerts and zero swabs on one day, 18 unisolated suspects on another) and **near zero in Bas-Uélé**
    (22 of 61 control points, 14 unauthorised exits in a day, a confirmed case absconded) and unmeasured
    in the three small provinces.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.902, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, asserted byte-identical to `forecasts/underreporting/2026-12-08_full.csv`'s header); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-12-12`);
  rates to 3 dp and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.268 in reporting rate (0.553 vs 0.821), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel in which only 10.0 % of
  alerts are validated, only 90.1 % of those are investigated and only 52.4 % reach a treatment centre,
  contact follow-up ran at 80.9 % against a 95 % threshold, and 34.7 % of confirmations were of people
  already dead, while deaths have a dedicated physical capture route that swabbed 81.5 % (Ituri) to
  95.6 % (Nord-Kivu) of the bodies teams actually reached.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: three consecutive runs produce a byte-identical CSV (md5
  `88584eefb137fd134d60c87d6bd7a0e3`).
* `forecast_date` = 2026-12-15, the pipeline's current UTC date; only information published at or before
  the 2026-12-15 cutoff is used (the newest sources are INSP sitrep n°212 for the reporting day of
  12 December 2026, the ECDC event page of 10 December 2026, Africa CDC SitRep 177 of 17 November, WHO
  external situation report 27 with data as of 15 November 2026, and the US CDC CFA scenario assessment
  of 2 November 2026).
