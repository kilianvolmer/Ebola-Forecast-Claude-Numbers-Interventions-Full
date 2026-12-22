# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-12-22  **Information cutoff:** 2026-12-22 (the repository as it stands)
**Output:** `forecasts/underreporting/2026-12-22_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-12-22_underreporting_model.py`. It reproduces every number below,
asserts every transcribed figure against the in-repo series before it is used, prints the sensitivities
and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261222, 600 000 draws; numpy only —
no scipy is available, so the regularised incomplete gamma function is implemented in the script). Three
consecutive runs produce a byte-identical CSV (md5 `8c082e5bfa2927469221bdf26b1a92ff`).

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that retrospective
reconciliation will still recover. Everything credited back is **pending** (that task); everything left
is the permanent, **never-reported** share estimated here.

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-12-15_full.csv` (anchor 2026-12-12) and
`reasoning/2026-12-15_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`. Where a figure is
a *previous run's own published parameter* it is stated as such (φ, the 17 November conditioning gap
used only as a comparator, strand 2's starting level, the κ deficit, `a`, the pooled community-death
numerator through 12 December, and the previous run's window-2 burial components, which become this
run's window 1 and are re-verified against `npi_summary.json` rather than carried on trust).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-12-18** | **13 566** | **6 800** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-12-18,13566,6800,3815,,,1036,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. **The file's last row is 2026-12-19, but its case and death cells
are blank** (it carries only `national_cumulative_recovered_cases` 3 849 and
`national_suspected_cases_in_isolation` 909), so the anchor is **2026-12-18** for both metrics. The
script asserts the blank cells, asserts that 2026-12-18 is the latest dated row on either metric, and
asserts the raw cells before any derivation — every row of the window (`RAW["2026-12-13"] …
RAW["2026-12-18"]`), the previous anchor `RAW["2026-12-12"] == ("13210","6598","3721","1082")`, the
2 August cell `RAW["2026-08-02"][1] == "1707"` used by ρ, the documented 6 November conflict
`RAW["2026-11-06"][0] == "10878"` and the 30 October cell `RAW["2026-10-30"][1] == "5058"` that fixes
the series on the **unharmonised** track — and asserts that **no row exists for 2026-11-02**.

*INSP's own sitrep n°219 (reporting day 19 December) publishes 13 637 / 6 843 in
`spread_summary.json`, but the processed series does not carry those cells. The series in
`data/processed/` is the reference for all counts, so the anchor stays at 2026-12-18; n°219 is used
only as a post-anchor consistency check (13 566 + 71 = 13 637, 6 800 + 43 = 6 843 — it continues the
series exactly).*

- crude confirmed CFR at the anchor **6 800 / 13 566 = 50.125 %** (49.947 % at the previous anchor —
  a sixth consecutive weekly rise, **+0.18 pt**, and the series now sits above 50 % on every day of the
  window);
- recovered 3 815 (+94 over six days = **15.67/day**, against 17.86/day last period, **−12 %**);
- **2 951 of 13 566 confirmed cases (21.75 %) have no recorded outcome** (21.88 % last run);
- resolved-outcome CFR 6 800 / 10 615 = **64.06 %** (63.94 % last run — essentially unchanged for a
  **tenth** week; this is the stable detection-conditioned severity measure and it anchors λ in §5);
- suspected cases in isolation **1 036** at the anchor against 1 082 a week earlier (the column runs
  1 102 → 1 104 → 1 135 → 1 135 → 1 143 → 1 036 across the window). It is
  reporting-completeness-driven and is used only qualitatively.

**The suspected-case columns still cannot support the "suspected cases never tested" signal.** The
script prints the last non-blank cell of each and asserts it: `national_cumulative_suspected_cases`
**282 on 2026-08-05**, `national_cumulative_suspected_deaths` **91 on 2026-07-11**, and
`national_suspected_cases_under_investigation` **14 673 on 2026-08-05**. All three have been blank for
more than four months, and no source in the repository publishes a suspected-case series. **This is the
one signal the task names that the permitted evidence does not let me quantify** (see §10.13); the
alert cascade of §6 is used as its proxy instead.

Corroborated to the unit by **INSP situation report n°218** for the reporting day of 18 December
(`spread_summary.json`, entry `DRC`): *"records 73 new confirmed cases nationally in the past
24 hours, an increase of 52.1% on the previous day (48 cases), together with 33 confirmed deaths
(22 community deaths confirmed by post-mortem swab and 11 deaths in treatment centres) … Cumulative
national totals reach 13,566 confirmed cases and 6,800 confirmed deaths (case fatality 50.1%)."*

**Geography at the anchor:** **69 of 178 health zones (38.8 %)** and **249 of 3 104 health areas
(8.0 %)** across eight provinces — **unchanged on every day of the window**, now nineteen consecutive
days with no newly affected health zone. INSP reports **19 health zones at ≥42 days without a new
confirmed case and 5 more between 22 and 42 days** on 13–16 December, and from 17 December names
Sud-Ubangi (87 days at the anchor) and Bas-Uélé (70 days) as past the 42-day threshold with
Nord-Ubangi on its 37th day. Ituri is down to **64.1 % of cumulative confirmed cases** (65.0 % on
12 December), again the lowest reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — **a 1-case / 1-death residual, both on 13 December**

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 698 | 4 159 | +108 | +70 | `spread_summary` entry 1, n°218 |
| Nord-Kivu | 4 104 | 2 341 | +241 | +129 | entry 8, n°218 |
| Haut-Uélé | 614 | 254 | +6 | +2 | entry 44, n°218 |
| Tshopo | 121 | 38 | 0 | 0 | entry 46, n°209 (last provincial line, 9 Dec) |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **13 565** | **6 799** | **+355** | **+201** | **one short of the national 13 566 / 6 800** |

The residual is traced exactly: **sitrep n°213 reports 67 new cases and 36 confirmed deaths for
13 December while its own cumulative advances 13 210 → 13 278 and 6 598 → 6 635**, i.e. by 68 and 37.
Every other day of the window closes to the unit, and each province's cumulative step equals the sum of
its own daily itemisation on both metrics (the script asserts all six steps for Ituri, Nord-Kivu and
Haut-Uélé). So one case and one death entered the national cumulative on 13 December without a
province, a date or a community/CTE attribution. **Recorded, not repaired** — the counts come from the
series. The effect is that §7's β_cases rule precondition ("a further exactly-reconciling window")
**fails** this week (§7).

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
* **2026-12-19 is present but blank on both metrics** — it is the reason the anchor is 18, not 19,
  December (§1).

### 1.3 External corroboration (web, cited) — **the counts are confirmed independently for a second run**

`data/context-summaries/screened_reports.json` shows the anchor window is covered **in the repository**
by INSP daily sitreps only; the newest non-INSP vintages in-repo are still **AfroWHO 2026-11-15**
(external situation report 27) and **Africa CDC 2026-11-17** (SitRep 177), and the script asserts both.
**There is still no WHO external situation report 26 or 28**, so the WHO leg of ρ is now **five weeks
stale**.

**A web check on 2026-12-22 found one new external vintage that covers the window:**

* **ECDC, Communicable disease threats report / Ebola outbreak event page, 17 December 2026** —
  *"has reported a total of 13 392 confirmed cases, including 6 710 related deaths (from data up until
  15 December)"*. That is the in-repo `2026-12-15` row (`13392,6710`) **to the unit**, and the script
  asserts the equality. The same page gives Ituri as *"8 647 cases, including 4 137 deaths, reported
  from 28 of 36 health zones"* — INSP's n°215 provincial line **to the unit** — and
  *"In total, 74.4% of identified case contacts were under follow-up in the affected provinces"*, which
  is INSP's own 15 December figure (23 713/31 873 = 74.4 %) to the decimal. It repeats that
  *"Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation"*
  and that *"Given the gaps in epidemiological information and limited follow-up of contacts, it is
  likely that the outbreak in DRC is larger than currently reported."*
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> (retrieved 2026-12-22).

This matters three ways: it confirms the national counts, it confirms the **provincial** counts for the
first time, and it independently corroborates both the open harmonisation (§4.5, §7) and the
contact-follow-up collapse that drives this week's case-side movement (§6).

Searches on 2026-12-22 for a December 2026 **ascertainment** estimate (share of cases detected) returned
nothing newer than the existing anchor set — the May 2026 Imperial/WHO work, the June 2026 ECDC
modelling overview, the August 2026 Africa CDC/INRB/Imperial 30–40 %, and the September 2026 CDC MMWR
contact-tracing figures. The US CDC CFA scenario assessment is still marked as of 30 October 2026. The
external ascertainment anchors are therefore **one week older again** (§6). Sources checked:
<https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>,
<https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (all retrieved 2026-12-22).

Earlier external corroboration of the series, both on the **unharmonised** track, is unchanged and
restated for traceability:

* **ECDC, data up to 28 October 2026**: *"a total of 10 274 confirmed cases, including 4 992 related
  deaths"* — the CSV's 2026-10-28 row (`10274,4992`) to the unit.
* **ECDC, data up to 8 December 2026**: 12 956 / 6 445 — the CSV's 2026-12-08 row to the unit.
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

## 2. Anchor period (13 – 18 December 2026, sitreps n°213 – 218) — all six days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 13 Dec | n°213 | 67 | 29 | 7 | 13 278 | 6 635 |
| 14 Dec | n°214 | 68 | 26 | 17 | 13 346 | 6 678 |
| 15 Dec | n°215 | 46 | 19 | 13 | 13 392 | 6 710 |
| 16 Dec | n°216 | 53 | 20 | 11 | 13 445 | 6 741 |
| 17 Dec | n°217 | 48 | 14 | 12 | 13 493 | 6 767 |
| 18 Dec | n°218 | 73 | 22 | 11 | 13 566 | 6 800 |
| **window (6 d)** | | **355** (cumulative step 356) | **130** | **71** | | **201** (cumulative step 202) |

* incidence **356/6 = 59.33 cases/day** (64.57 last period, **−8.1 %**); deaths **202/6 = 33.67/day**
  (38.00, **−11.4 %**);
* **incremental CFR 202/356 = 56.74 %** (58.85 % last period, **−2.1 pts**) while the crude cumulative
  CFR rose 49.947 → **50.125 %**;
* intra-CTE confirmed deaths **71/6 = 11.83/day** (15.57); community deaths **130/6 = 21.67/day**
  (22.43); **recoveries fell 17.86 → 15.67/day (−12 %)**;
* **community share of the window's itemised confirmed deaths 130/201 = 64.68 %** (59.02 % last run) —
  **+5.66 pt, the worst weekly reading since mid-November.** Daily values ranged 53.8 % (17 Dec) to
  80.6 % (13 Dec), a between-day sd of **0.091** against 0.093 last window;
* **36.52 % of the window's confirmations were community deaths confirmed only post mortem**
  (130/356, against 34.73 % last run) — **+1.79 pt, reversing last week's record improvement and the
  single most important case-side signal of the week**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **71/165 = 43.03 %**, against 109/234 = 46.58 % last period;
* provincial incremental CFRs: **Ituri 70/108 = 64.81 %** (55.88 % last run), **Nord-Kivu
  129/241 = 53.53 %** (62.96 %), Haut-Uélé 2/6 = 33.3 %;
* cumulative provincial CFRs: Ituri 47.82 %, Nord-Kivu 57.04 %, Haut-Uélé 41.37 %, Tshopo 31.40 %;
* window death weights: **Nord-Kivu 64.18 %, Ituri 34.83 %, Haut-Uélé 1.00 %, Tshopo 0 %**. Cumulative
  death weights remain very different — **Ituri 61.16 %, Nord-Kivu 34.43 %, Haut-Uélé 3.74 %, Tshopo
  0.56 %** — which is why §4.3 keeps the blended weighting introduced last run.

**The key joint reading of this window.** Two of the three case-finding observables moved *against* the
response — post-mortem-only confirmations +1.8 pt and the community share of deaths +5.7 pt — while the
*apparent* CFR fell (incremental CFR −2.1 pt, in-facility resolved lethality −3.6 pt). Worse
case-finding on its own would push the apparent CFR **up**; it fell instead, and the stable cumulative
version (resolved-outcome CFR) has not moved for ten weeks. The one-week severity signals are therefore
small and offsetting, and λ is held at the centre of its band (§5), while the case-finding
deterioration is carried on the funnel side (§6).

**No WHO 21-day comparison is available for this window** (still no external situation report 28).

### 2.1 Testing, measured over the window

The sitreps for n°213–218 do not publish a national "samples analysed / positives" line, so the
national throughput is **reconstructed by summing the provincial laboratory lines** in
`context_summary.json` (entry 29) and `npi_summary.json`: 507, 498, 451, 633, 545, 758 →
**3 392 samples analysed, 565.3/day** (528.6/day last window, **+6.9 %**), implying a pooled positivity
of **356/3 392 = 10.50 %** (12.22 % last window, **−1.72 pt**). Day by day: 13 Dec Nord-Kivu 300 of 306
analysed + Ituri 199 + Bas-Uélé 0 + Tshopo 8; 14 Dec NK 229 of 260 + Ituri 245 + Haut-Uélé 24 + Tshopo
0; 15 Dec Ituri 160 of 203 + NK 273 of 274 + HU 17 + Bas-Uélé 1; 16 Dec NK 376 of 384 + Ituri 228 + HU
27 + Bas-Uélé 2; 17 Dec NK 277 + Ituri 244 + Bas-Uélé 24 of 59; 18 Dec NK 435 of 462 + Ituri 266 + HU
25 + Bas-Uélé 32. This is a reconstruction, not a published national figure, and is treated as
approximate (§10.7).

### 2.2 The reconciliation is still open — and now **stalled**

`context_summary.json` entry 445 records, among INSP's daily highlights on **13, 14, 15, 16 and
17 December**, that *"a work of harmonisation and reconciliation of the data between the team of the
data-management pillar and the provinces of Ituri and Tshopo is being carried out and that a
harmonisation meeting with the stakeholders will be held for validation, 493 deaths remaining
unattributed to any health zone in Ituri, so the series published for the two provinces may still be
revised."* On **18 and 19 December** the entry narrows to *"the Ituri health-zone table again carries
493 confirmed deaths as 'to be allocated', with no health zone of attribution, so the province's zonal
series remains incomplete"* — the backlog is restated but the validation-meeting sentence is not. ECDC
of 17 December says the same in its own words (§1.3).

So the exercise that re-opened last week is **live but stalled**: the stakeholder validation meeting has
now been "pending" for **thirteen consecutive reporting days** (6–18 December), the 493 unattributed
deaths are unchanged, and nothing has been absorbed after **49 reporting days**. This is the state that
sets `P_HARM_REAL` (held, §4.5) and decays `r_g` at half rate (§7).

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

* Crude CFR 6 800/13 566 = 0.50125 → **delay-adjusted CFR = 0.50675** at `w0 = 0.6210, μ = 6 d`
  (0.50572 last run, **+0.10 pt**).
* Effective denominator **13 419.0 of 13 566 reported cases (98.92 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death, and it shrinks further as ρ rises.
* Sensitivity printed by the script: **0.50347** (`w0 = 0.78, μ = 4`) to **0.51258** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.50675, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  21.75 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.06 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (6 800+314)/13 566 = **52.44 %**. That
  is carried in `g`, not in CFR_adj's centre.

The *incremental* CFR fell 2.1 points while the *cumulative delay-adjusted* CFR rose 0.10 pt, because one
six-day window of 356 cases is 2.6 % of a 13 566-case denominator. That is correct behaviour: the
identity is a statement about the whole stock.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 13 Dec | 29/36 = 80.6 % | `spread_summary.json` entry `DRC` (n°213) |
| 14 Dec | 26/43 = 60.5 % | (n°214) |
| 15 Dec | 19/32 = 59.4 % | (n°215) |
| 16 Dec | 20/31 = 64.5 % | (n°216) |
| 17 Dec | 14/26 = 53.8 % | (n°217) |
| 18 Dec | 22/33 = 66.7 % | (n°218) |
| **Pooled flow 13 – 18 Dec** | **130/201 = 64.677 %** (59.023 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 18 Dec** | **3 106/4 861 = 63.896 %** (2 976/4 660 last run, + 130/201) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** — unchanged, now **five** weeks stale | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |
| CDC CFA scenario assessment, as of 10 Sep | 67 % of deaths in the community | CDC CFA, 2 Nov 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.638963 × (6 800 − 1 707)) / 6 800 = (945.68 + 3 254.24)/6 800 = 0.617635
```

ρ is the same documented, fixed blend the twelve previous runs used (the weights were chosen so the rule
reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not rule):

```
ρ = 0.65 × 0.617635 (cumulative-consistent) + 0.22 × 0.646766 (current flow) + 0.13 × 0.594142 (WHO week)
  = 0.401463 + 0.142289 + 0.077238 = 0.620990  →  0.621
```

→ **ρ ~ N(0.621, 0.060) truncated [0.46, 0.82]**, against 0.608 (sd 0.060) last run — **up 0.013**, the
largest one-week rise since early November. The sd is **held** at 0.060: the window's own daily spread
was 53.8–80.6 % with a between-day sd of **0.091**, essentially unchanged from 0.093 last window.
ρ remains the least influential of the five death-side inputs — holding it at last run's 0.608 leaves
both published factors unchanged to two decimals (§9) — but its direction matters, because a higher ρ
shifts weight onto the stream with the lower capture probability.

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

**The rolling two-window pool is kept and rolled forward**, as declared: the oldest window (30 Nov –
5 Dec) drops out, the newest (13–18 Dec) comes in, so the pool is **6 – 18 December, thirteen reporting
days**. Window 1's components are the previous run's window 2 and were re-extracted this run from
`npi_summary.json` (entries 4, 70, 119, 112) rather than carried on trust; they match the previous run's
published values to the unit. The **50/50 blend of pooled-window and cumulative-stock death weights**
introduced last run is kept unchanged (Ituri 0.48283, Nord-Kivu 0.49246, Haut-Uélé 0.02191, Tshopo
0.00280).

**Repair rule (i) — alert denominator — holds on every Ituri day of window 2 that prints a completion
percentage:** 63/75 = 84 % (printed 84 %), 38/43 = 88.4 % (88 %), 66/82 = 80.5 % (80.5 %), 64/80 = 80 %
(80 %), 66/82 = 80.5 % (printed 80 %), 56/75 = 74.7 % (74.7 %). The denominator is therefore **the
day's own alerts as INSP itself computes completion**.

**Repair rule (ii) — partial swab sub-counts** (a published swab count strictly between zero and **25 %**
of the same day's burial count is one pillar's contribution, not the day's total, and the day is
dropped; a published zero is kept). **No day of window 2 trips the rule.** Window 1 retains its single
dropped day (Nord-Kivu 8 December, 2 swabs against 69 burials = 2.9 %), which the previous run falsified
twice over.

**Unusable days (no published swab count):** Nord-Kivu **14 December** (narrative only — one body left
unsecured at Kalunguta, burial flows *"disturbed by the strike of the providers at Beni"*, no figures)
and **15 December** (63 alerts received plus 82 carried over, 45 burials, 99 postponed, *"failures of
post-mortem swabbing"* named but not counted); Tshopo 15, 16 and 17 December. So **20 of the 28
province-days in window 2 are usable**. **The two Nord-Kivu exclusions are not random — they are exactly
the strike-disrupted days** (§10.2), and this is the first window in which the dropped days are
systematically the worst ones.

#### NAMED CHANGE 1 — a backlog-growth correction to branch A

Uncertainty 10.3 of the 2026-12-15 run defended using the day's **received** alerts as branch A's
denominator on the explicit ground that Nord-Kivu's postponement pool was **stable**, so throughput ≈
inflow. **That precondition has failed.** The province's carried-over pool, as INSP publishes it at each
window edge, ran 78 alerts carried into 13 December → 99 → 96 → 110 → **108 carried out of 18 December**
(the 19 December sitrep states *"74 death alerts were received in addition to 108 carried over"*), a
net **+30** over the window, against **−9** over window 1. Alerts received inside a window and never
resolved inside it are now added to that province's branch-A **denominator** with no numerator, floored
at zero per window:

```
Ituri +2   (carried pool 12 → 8 in window 1, 8 → 10 in window 2)
Nord-Kivu +30   (87 → 78 in window 1 → floored at 0; 78 → 108 in window 2)
Haut-Uélé 0, Tshopo 0   (carried pools not published at both edges)
```

The **full** carried-over pools remain the pessimistic tail, as before; using the net growth in the
central estimate avoids double-counting alerts that are resolved the following day. The sensitivity is
printed: with no backlog correction `s` = 0.776 and the published factors are 1.84× / 1.26× against
1.85× / 1.27×.

Window-2 components, for traceability (`npi_summary.json`, as swabs / alerts / bodies):
**Ituri** 13 Dec 68/75/73; 14 Dec 38/43/38; 15 Dec 62/82/68; 16 Dec 69/80/73; 17 Dec 68/82/76;
18 Dec 63/75/71. **Nord-Kivu** 13 Dec 76/85/78 (*"76 bodies were swabbed (two sampling failures)"*,
70 burials, so bodies = max(70, 78)); 16 Dec 78/87/91; 17 Dec 75/83/77; 18 Dec 78/90/78 (*"90 death
alerts were received and 78 safe and dignified burials were carried out, no body being left
unswabbed"*). **Haut-Uélé** 13 Dec 5/5/5; 14 Dec 3/6/6; 15 Dec 5/4/5; 16 Dec 5/**no alert
published**/5; 17 Dec 5/5/5; 18 Dec 1/1/1. **Tshopo** 13 Dec 2/14; 14 Dec **0/11, a published zero,
kept**; 18 Dec 1/12.

*Haut-Uélé 16 December reads "no safe and dignified burial alert was recorded, three safe and dignified
burials were carried out and five bodies were swabbed". Zero published alerts with positive swabs cannot
form an A ratio, so the day enters branch B only — a declared handling. It is also direct evidence that
the burial-alert register is not the full universe of bodies the teams handle, which is the point §4.4
now measures.*

| Province | pooled swabs | alerts (A, backlog-corrected) | ratio A | bodies reached (B) | ratio B | blended death weight |
|---|---|---|---|---|---|---|
| **Ituri** | 349 + 368 = **717** | 470 + 437 + 2 = **909** | **78.878 %** | 419 + 399 = **818** | **87.653 %** | 0.48283 |
| **Nord-Kivu** | 412 + 307 = **719** | 481 + 345 + 30 = **856** | **83.995 %** | 427 + 324 = **751** | **95.739 %** | 0.49246 |
| **Haut-Uélé** | 26 + 19 = **45** (A) / 26 + 24 = **50** (B) | **50** | **90.000 %** | **53** | **94.340 %** | 0.02191 |
| **Tshopo** | 7 + 3 = **10** | 73 + 37 = **110** | **9.091 %** | — (B ≡ A) | **9.091 %** | 0.00280 |

```
blended death-wtd A = 0.48283×0.78878 + 0.49246×0.83995 + 0.02191×0.90000 + 0.00280×0.09091 = 0.81447
blended death-wtd B = 0.48283×0.87653 + 0.49246×0.95739 + 0.02191×0.94340 + 0.00280×0.09091 = 0.91562
pooled-weighted A   = (717+719+45+10)/(909+856+50+110)   = 1 491/1 925 = 0.77455
pooled-weighted B   = (717+719+50+10)/(818+751+53+110)   = 1 496/1 732 = 0.86374
s_raw = mean of the four                                                = 0.84209   (prev 0.81702)
```

**The measured capture given an alert rose by 2.5 points.** Ituri's branch A improved sharply (74.3 %
of alerts in window 1 to 84.2 % in window 2; branch B 83.3 % → 92.2 %), Nord-Kivu's usable days held
near 89 % of received alerts and 95 % of bodies reached, Haut-Uélé entered at 90 %. Window-only readings
printed by the script: window 1 `s_raw` 0.8235, window 2 `s_raw` 0.8627.

#### 4.4 Capture–recapture bound — **re-evaluable for the first time since 17 November, and it dominates the week**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The community-engagement pillar had not
published a **death sub-count** of its community alerts since 9 November; for three consecutive runs the
bound was carried rather than measured. **It published one on two days of this window**
(`context_summary.json` entry 28):

* **13 December** — *"the community-engagement teams notified 750 community alerts of which 326
  concerned deaths"*, against the burial pillar's **75** death alerts and **68** swabs;
* **14 December** — *"446 community alerts of which 201 concerned deaths"*, against **43** alerts and
  **38** swabs, *"with a reporting completeness of only eight of the province's 28 health zones
  (28.6 %)"*.

Chapman at maximal nesting gives `N̂ = min(B, demographic ceiling)`, with the ceiling Ituri ≈ 5.006 M in
2026 (4 392 200 in 2020 at ~2.2 %/yr) × DRC crude death rate 8.5/1 000/yr ÷ 365 = **116.6 all-cause
deaths/day**. `B` exceeds the ceiling on both days, so the estimator is in the regime it was designed
for (the 17 November measurement was in the same regime; the 9 November reading was not, which is why
that run declined it as an artefact).

```
13 Dec:  observed 68/75 = 0.90667   capped 68/116.6 = 0.58330   gap 0.32337
14 Dec:  observed 38/43 = 0.88372   capped 38/116.6 = 0.32596   gap 0.55776
POOLED:  observed 106/118 = 0.89831 capped 106/233.2 = 0.45463  gap 0.44367
         (the carried 17 November gap was 0.07814)

margin = φ × gap × Ituri BLENDED death weight = 0.3419 × 0.44367 × 0.48283 = 0.07324
s = 0.84209 − 0.07324 = 0.76885
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs. The pooled
measurement is used because it is the estimator's natural form and both days sit in regime; the two
single-day readings are printed as sensitivities (`s` = 0.789 on 13 December alone, 0.750 on
14 December alone, 0.829 on the carried 17 November gap).

**What this says, and why it is the week's headline.** Ituri's **swab counts held** (61.3/day in
window 2 against 69 on 17 November) while its **burial-alert volume fell** from ~103/day on 17 November
to **72.8/day**. Branch A therefore improved mostly through its *denominator*: fewer alerts were raised,
not more bodies swabbed. The bound prices that in — relative to a fixed plausible death universe, the
share of deaths that the alert register even sees has fallen. This is the direct measurement of the
structural optimism that §10.4 of every previous run flagged ("both branches condition on a burial alert
having been raised"), and the first time in six runs it has been possible to make it. Net of the raw
improvement, **`s` falls 0.804 → 0.769**.

**Lower tail — the pre-declared pessimistic rule, extended for the strike days.** The 5th percentile of
`s` is pinned to the alternative reading in which **(a)** every dropped partial sub-count day is a
genuine total (window 1's Nord-Kivu 8 December); **(b)** branch A's denominator is **fully**
backlog-inclusive wherever the sitrep states the carried-over pool separately (Nord-Kivu 7 Dec 84+87,
9 Dec 92+72, 10 Dec 75+98, 12 Dec 72+76, 13 Dec 85+83, 16 Dec 87+101, 17 Dec 83+96; Ituri's postponed
pools added day by day); **(c)** the two Nord-Kivu strike days are re-included as alert-only — 15
December with its 63 received + 82 carried = 145 alerts and **zero** swabs recorded (14 December
publishes no figure at all and stays out); and **(d)** the capture–recapture gap is taken at its
14 December reading (0.5578).

```
pessimistic blended A 0.59628 | blended B 0.85460 | pooled A 0.53821 | pooled B 0.80798
margin at the 14 Dec gap = 0.3419 × 0.55776 × 0.48283 = 0.09207
s_p05 (computed) = mean of the four − margin = 0.60720
computed absolute lower width = 0.76885 − 0.60720 = 0.162   (prev run's published width 0.146)
```

**The declared narrowing floor does not bind and is not needed: the width WIDENS.** Last week's rule
allowed the absolute lower width to narrow by at most 25 % per week absent an independent
burial-completion instrument; here the computed width is *wider* than the previous published one, so it
is published as computed (0.162). The reasons it should widen are concrete: the capture–recapture bound
is measurable again but its **two days disagree by a factor of 1.7** (gaps 0.323 and 0.558); the
stream that supplies `B` covered only 8 of Ituri's 28 health zones on 14 December; Nord-Kivu's
postponement pool is now **growing**, not stable; and two of the six Nord-Kivu days are missing because
of a strike.

→ **`s` ~ Beta(16.075, 4.833), mean 0.769, median 0.778 (90 % 0.607–0.902)**, against 0.804
(0.657–0.920) last run.

*This remains the single most influential judgement on the death side.* Script-printed alternatives:
**no capture–recapture margin** `s` = 0.842, death factor **1.20×**; **13 December gap only** 0.789,
**1.25×**; **carried 17 November gap** 0.829, **1.21×**; **no backlog correction** 0.776, **1.26×**;
**pooled-window weights only** 0.794, **1.24×**; **cumulative weights only** 0.744, **1.29×**;
**branch A alone** 0.814, **1.22×**; **branch B alone** 0.916, **1.14×**; **the computed pessimistic
reading** 0.607, **1.48×**; **held at last run's 0.804**, **1.23×**.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body) and
from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from
3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372)
remains the only measurement of it.

1. **Forty-nine reporting days (31 Oct – 18 Dec) have now passed with no re-absorption** (43 at the
   previous anchor). Ituri's published cumulative runs 4 104 → 4 123 → 4 137 → 4 144 → 4 151 →
   **4 159**, each step **exactly** the day's itemised deaths (15, 19, 14, 7, 7, 8) off the
   unharmonised base; the script asserts all six steps.
2. **The exercise is still named** in the highlights of 13–17 December, with the validation meeting
   still pending and 493 Ituri deaths unattributed on every day including 18 and 19 December (§2.2);
   ECDC of 17 December again reports the DRC data as *"under continuous review and harmonisation"*.

```
Ituri gap rate            = 314 / 3 750 = 0.083733
Ituri share of national confirmed deaths at the anchor = 4 159 / 6 800 = 0.611618   (0.619733 last run)
1 − g = harm_real × 0.083733 × (0.611618 + e × 0.388382)
```

* **`P_HARM_REAL` = 0.70 — HELD.** The decay rule's precondition (continued **silence**) is still
  falsified: the exercise is named on five of the window's six days. But it is not raised either,
  because nothing has been absorbed after 49 reporting days and the 18 December highlight carries only
  the unattributed-death backlog without the validation-meeting sentence. *Against the harmonisation
  being real:* INSP reverted the next day in October; WHO, ECDC and Africa CDC do not carry the figure;
  the originating report's own provincial table gave 3 769 where its highlights gave 3 750, a 19-death
  internal inconsistency. The remaining 0.30 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 38.84 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9373, 90 % [0.9216, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93262**. End-point sensitivities: `g` = 1.000 (harmonisation spurious) → case factor
**1.77×**, death factor **1.21×**; `g` = 0.9163 (Ituri's rate applied nationally) → **1.87×** and
**1.28×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>) independently supports a pre-detection deficit,
recording that this outbreak *"had more cases at detection than the comparison outbreaks did"*. This is a
**fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − 134.64 / 6 800 = 1 − 0.019800 = 0.980200
```

→ **κ ~ N(0.980, 0.028) truncated [0.86, 1.0]** (0.980 last run). Computed, not set.

### 4.7 Arithmetic (medians)

```
R        = ρ·a/((1−ρ)·s) = (0.620990 × 0.969935)/(0.379010 × 0.768850) = 0.602319/0.291386 = 2.067086
q_field  = κ · (a + s·R)/(1 + R) = 0.980200 × (0.969935 + 0.768850 × 2.067086)/3.067086
         = 0.980200 × 2.559042/3.067086 = 0.980200 × 0.834377 = 0.817856
q_gap    = g · q_field = 0.932620 × 0.817856 = 0.762754   (MC median 0.7730)
```

→ **q_gap (current death gap) = MC median 0.773 (90 % 0.644–0.875)**, i.e. a current-gap death factor of
**1.29×**, against 0.797 / 1.26× last run. Of the five inputs, `s` **−0.035** carries most of the
movement and ρ **+0.013** the rest; κ **+0.001**, `a` unchanged, and `g` is a touch higher at the median
draw because Ituri's death share fell.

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

**λ — severity uplift of this outbreak over the pooled benchmark: HELD at 1.11**, sampled as
**N(1.11, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 50.1 % CFR has
to be explained by missed mild cases, so a **higher λ pushes case underreporting down**.

*Downward pressure on the "severity" reading*
* **The incremental CFR fell 58.85 % → 56.74 %** (−2.1 pts);
* **in-facility resolved lethality fell 46.58 % → 43.03 %** (−3.6 pts).

*Upward pressure*
* **Post-mortem-only confirmations rose 34.73 % → 36.52 %** and the community share of deaths
  59.02 % → 64.68 % — worse case-finding, which on its own pushes the *apparent* CFR up.

**The reading.** The two movements point in opposite directions and are both small. Decisively, the
**cumulative resolved-outcome CFR — the stable version of the detection-conditioned severity measure —
is 64.06 % against 63.94 %, unmoved for a tenth week.** λ therefore stays at the centre of its band
rather than being nudged on offsetting one-week signals. λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 →
1.10 → 1.12 → 1.11 → 1.10 → 1.12 → 1.10 → 1.11 → 1.10 → 1.11 → **1.11**.

→ **CFR_true = 0.328 × 1.11 = 0.36408** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36408/0.50675 = 0.71846**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here. (0.71993 last run — essentially unchanged.)

→ **p_cfr = q_gap × p/q**, MC median **0.549** (90 % 0.398–0.733; 0.568 last run). The `p/q` ratio itself
has MC median **0.717** (90 % 0.544–0.925).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.372, 3.727), mean 0.475, median 0.473 (90 % 0.190–0.768)**, the net of four named movements off
last run's 0.493:

```
strand 2 = 0.493  +0.010 (testing)  −0.014 (cascade)  −0.006 (community)  −0.008 (periphery)
         = 0.475
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.190.

**(+0.010) Testing: both legs moved together in the favourable direction, the clearest coherent testing
move of the series.**

| Indicator | Anchor period 13–18 Dec (6 days) | Previous window 6–12 Dec | Direction |
|---|---|---|---|
| **National samples analysed per day** | **565.3** (3 392 over 6 d, reconstructed §2.1) | 528.6 | **+6.9 %** |
| **National test positivity** | **356/3 392 = 10.50 %** | 12.22 % | **−1.72 pt** |

The previous run's rule applies ±0.015 when both legs move together; this is the first week since
mid-November in which both moved materially and in the same direction. **Tempered to +0.010** for
quality caveats that are real and recurrent: **Haut-Uélé reported from only 3 of its 13 laboratories
(23.1 %) on every single day**; **Bas-Uélé declared 22 of the 32 samples it analysed invalid** on
18 December (18 whole blood, four swabs) and analysed 24 of 59 on 17 December; the laboratory pillar
names *"the increase of invalid results caused by exceeding the sample conservation delays"* and
insufficient RadiOne analysers; Tshopo sampled **8 of 31** suspected cases on 13 December and **6 of
24** on 16 December; Nord-Kivu carried 31 then 27 samples under analysis on its heaviest days; and the
national figure is a reconstruction, not a published line.

**(−0.014) The alert cascade: a sharp fall in contact follow-up and a widening investigation gap.**

| Indicator | Anchor period (6 d) | Previous window | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled)** | 30 240 = **5 040.0/day** | 4 825.3/day | better, **+4.4 %** |
| **Alert verification** | **100 % on all six days** | 100 % on 6 of 7 | better |
| **Validated as suspected cases** | 2 957/30 240 = **9.78 %** | 10.03 % | worse, −0.25 pt |
| **Investigated ÷ validated** | 2 454/2 957 = **82.99 %** | 90.11 % | **worse, −7.1 pt** |
| **Transferred ÷ validated** | 1 565/2 957 = **52.93 %** | 52.36 % | better, +0.57 pt |
| **Contact follow-up (INSP, pooled)** | 132 660/175 424 = **75.62 %** | 80.91 % | **worse, −5.29 pt** |

The **contact-follow-up collapse** is the dominant item and is ten times last week's movement. Daily:
79.0 % (13 Dec), 74.4 %, 74.4 %, 74.4 %, **73.5 %** (17 Dec), 77.8 % (18 Dec), against a 95 %
operational threshold. **North Kivu** fell to 70.2 → 66.0 → 65.6 → 67.6 → 72.9 %, *"in a context of
strike of the response providers"*, and **concentrated 84 % of the country's unseen contacts** on
16 December; **the Beni health zone saw only 32 % of its contacts (2 059 of 6 465) on 17 December**,
carrying **2 293 contacts lost to follow-up for more than 72 hours**, and 43 % (2 586 of 5 945) with
1 846 lost on 18 December — the provincial rate reaches 86.5–87.3 % once Beni is excluded. In
**Haut-Uélé**, *"the Rungu health zone saw only 12 of its 131 contacts (9.2 %) because 119 of them had
moved away following armed exactions."* **Nord-Ubangi, Sud-Ubangi and Bas-Uélé had no contact under
follow-up at all** on most days. The **investigation gap** that opened last week widened: 84.8 %, 75.7 %,
78.1 %, 97.2 %, 82.6 %, 80.4 % of validated suspects investigated — about one in six people the system
identified as suspect was never worked up. Credits: alert volume rose 4.4 %, verification was complete
on all six days, seven provinces transmitted on all six days, and transfers edged up. Net **−0.014**.

**(−0.006) The community stream deteriorated on the signal that is specifically about case-finding.**

* **Post-mortem-only confirmations rose 34.73 % → 36.52 %** (+1.79 pt) — more than one in three of the
  window's confirmations was of someone never found alive, reversing last week's record improvement.
* The INSP community share of confirmed deaths rose 59.02 % → **64.68 %** (+5.66 pt).
* Applying the previous run's own tempered rate (~0.0019 per point) to the post-mortem-only move gives
  −0.0034; the community-share move carries the rest.
* Partly offset: **19 health zones at ≥42 days without a confirmed case and 5 more at 22–42 days**;
  **no newly affected health zone for nineteen consecutive days**; Sud-Ubangi at 87 days and Bas-Uélé at
  70 days past their last case; the incremental CFR 2.1 pt lower.

**(−0.008) The periphery degraded sharply — a strike, armed exactions, refusals and absconding.**

*Debits:*
* **Industrial action spread across the response.** On 14 December INSP reports *"the triggering of a
  strike of the point-of-control staff in the Beni, Oicha and Mabalako health zones of North Kivu over
  more than three months of unpaid bonuses, disturbances of the burial flows at Beni caused by the
  strike of the providers, a strike of the health personnel in Tshopo and a delayed payment of the
  members of the community-engagement pillar there"*; the Masereka transit-centre strike continued;
  North Kivu's case-management completeness fell to **79 %** *"because of the strike at the Masereka
  transit centre"*; psychosocial teams in 11 of North Kivu's health zones were still awaiting bonuses.
* **Armed exactions at Rungu (Haut-Uélé) moved 119 of 131 contacts away** (9.2 % seen), still 97 of 131
  on 19 December.
* **Tshopo's burial pillar remains collapsed**: 2 of 14 post-mortem swabs (13 Dec) *"the refusal of
  families, the scarcity of trained morgue agents … and the absence of incinerators in the morgues"*;
  **no swab and no burial for 11 community alerts** (14 Dec); one burial carried out only after *"the
  removal of the body having been authorized after 13 days"* (17 Dec); **1 swab of 12 + 8 alerts with
  11 swab failures and no burial at all** (18 Dec); and the surveillance pillar names *"bodies buried
  without a safe and dignified burial"* in the province on 17 and 18 December.
* **Suspected cases left outside the system**: 12, 10 and 12 unisolated in Tshopo on successive days
  (*"38 over the last three days"*) for refusals of isolation and transfer; **eight suspected cases
  signalled at Bondo in Bas-Uélé were not isolated "and were therefore not counted among the province's
  admissions"**; four of ten at Ganga likewise; *"no health zone [in Bas-Uélé] reached 50 % of the
  expected alerts."*
* **Absconding and departures**: a suspected case escaped from St Luc (Kabondo, Tshopo) on 14 December;
  another at Umoja on 16 December; three escaped from CH Sotexki on 19 December; escapes from the Ebola
  treatment centre recorded at Beni, Katwa, Butembo, Mabalako and Biena; a discharge without medical
  advice at Bambu (Ituri) on 15 December, the case-management pillar naming *"exits without medical
  advice or escapes"* among its challenges.
* **Bodies escaping ascertainment in North Kivu**: two not swabbed at Musienene and Vuhovi and two not
  secured at Kalunguta (13 Dec); one not secured at Kalunguta after refusal of the mortuary bag (14 Dec).
* **Access and coverage**: North Kivu's point-of-entry report completeness **14 of 23 points (60.9 %)**
  on 16, 17, 18 and 19 December; Haut-Uélé 13 of 17 (76 %); community-engagement reports reaching the
  provincial level from only **11–12 of Ituri's 28 health zones**; Ituri's contact-follow-up data
  covering only **12 of 28 health zones, without Bunia or Rwampara**, on 18 December; threats against
  response teams at Mutwanga and a demonstration by pressure groups at Beni on 16 December.
* The coordination pillar names *"recurrent divergences between the tables and the narratives and gaps
  in the upward transmission of information"* on 17, 18 and 19 December.

*Credits that roughly halve the debit from ≈ −0.016:*
* **The strike was lifted in the evening of 17 December** and contact follow-up recovered the next day
  (73.5 → 77.8 %, Beni 32 → 43 %), so part of the damage is a transient shock rather than a standing
  loss.
* **Tshopo's points of control reached 26 of 26 activated with 100 % reporting completeness** (17 and
  18 December) and Ituri's 61 of 62 (98.4 %).
* **Nord-Kivu's and Haut-Uélé's burial swabbing stayed strong** (95.7 % and 94.3 % of bodies reached).
* **Nineteen health zones at ≥42 days** without a confirmed case; a cancellation of a *"ville morte"*
  day at Musienene obtained through dialogue; resistance to transfer lifted at Beni, Mabalako, Oicha,
  Butembo and Mutwanga on several days.

**External ascertainment anchors.** Web checks on 2026-12-22 again found **no newer outbreak-specific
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
* **ECDC, 17 December 2026** — qualitative only: *"it is likely that the outbreak in DRC is larger than
  currently reported"*, attributed to *"gaps in epidemiological information and limited follow-up of
  contacts"*. It is the newest statement of direction, it is consistent with this forecast, and its
  named cause — limited contact follow-up — is precisely what deteriorated this window.
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17>

All the quantitative anchors are older than the anchor date and all sit at or below this prior, so they
keep the **lower tail** wide rather than shifting the centre. Ascertainment improves as a response
matures and improves last at the periphery (Dalziel 2018), and between 22 May and 18 December the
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
* **IRC, June 2026** — *"four out of five contacts are not being traced"*, so the true scale is hard to
  establish. <https://www.rescue.org/eu/press-release/irc-warns-drc-ebola-outbreak-likely-far-larger-official-figures-suggest>

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

→ **p_gap (current case gap) = MC median 0.514 (90 % 0.356–0.673)**, a current-gap case factor of
**1.95×** (1.88× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — HELD at 0.040.** `β_cases ~ Beta(1.161, 27.857), mean 0.040, median 0.030
(90 % 0.003–0.111)`.

*Stock–flow calibration.* The declared rule is **−0.005 per further exactly-reconciling window, floored
at 0.025**. **Its precondition fails this week**: the window does *not* reconcile exactly — the itemised
daily flows are one case and one death short of the cumulative step (13 December, §1.1), and the
provincial cumulative sums are short by the same 1 / 1. Independently, the suspension declared last week
also still stands, because the Ituri/Tshopo reconciliation remains open and ECDC again describes the
data as under continuous review. β_cases is therefore held on both grounds. Sensitivity printed by the
script: at β = 0 the case factor is **1.92×**; at β = 0.035 (the rule applied anyway) it is **1.86×**
against the published 1.87×.

**Deaths — the structured credit is kept and its recovery rate decays at HALF rate.** The missing death
stock is split:

```
D_true             = D_pub / q_gap                          (6 800 / 0.7730 → ≈ 8 797 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                      (≈ 489 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket    (≈ 1 508 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.265, 5.804), mean 0.36, median 0.35 (90 % 0.13–0.63)` — DECAYED at half rate from
  0.39.** The original rules were: decay `r_g ← max(0.85^weeks × r_g_prev, 0.30)` under continued
  non-absorption **with no sign of the exercise**, and (declared last week) reversal at the same
  15 %/week rate when the exercise re-opens. Neither precondition fits: the exercise is **live but
  stalled** — named on five of six days, validation meeting pending for a thirteenth consecutive
  reporting day, 493 unattributed deaths unchanged, nothing absorbed after 49 reporting days, and the
  18 December highlight carrying only the backlog. **A stalled-but-live state is intermediate, so a
  half-rate decay is declared and applied: 7.5 %/week, floor 0.30** → `0.39 × 0.925 = 0.3608 → 0.36`.
  The rationale is a hazard reading: the probability that the pending stock is ever republished
  nationally falls the longer the validating meeting is deferred, but more slowly than if the exercise
  had gone silent. **This is the exact boundary with the late-reporting task**: everything `r_g` credits
  back is pending for that task, everything it leaves is permanent here.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the ordinary
  low rate.

This yields an **effective death backfill credit of median 0.087 (90 % 0.009–0.203)**, against 0.100 last
run. Script-printed end points: with **no credit at all** (`r_g` = 0) the death factor is **1.30×**; at
last run's `r_g` = 0.39 it is **1.26×**; with **full recovery** (`r_g` = 1) it is **1.21×**.

**Why the asymmetry is justified.** The 29 October harmonisation added **no cases** (Ituri's case count
moved 7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side
is therefore purely inferential — it raises the estimated true death total and hence, at a fixed true
CFR, the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.534      (p_gap 0.514 + β_cases credit)
q_DRC  MC median 0.796      (q_gap 0.773 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.534** (0.413–0.654) | 0.378–0.688 | **1.87×** (1.53–2.42 / 1.45–2.65) |
| **deaths** | **0.796** (0.700–0.870) | 0.669–0.887 | **1.26×** (1.15–1.43 / 1.13–1.49) |

Equivalently `underreporting_rate` medians **0.466** (cases, 80 % 0.346–0.587) and **0.204** (deaths,
80 % 0.130–0.300).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **25 416** (90 % 19 728–35 861) ⇒ ≈ **11 850 cases never captured**;
true deaths ≈ **8 546** (90 % 7 663–10 166) ⇒ ≈ **1 746 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **34.0 %** (MC median, 90 % 24.4–43.3 %), close
to the benchmark 32.8 % × 1.11 = 36.4 % by construction of the identity (the shortfall is the asymmetric
backfill credit, which adds relatively more to the death numerator than to the case one) — while the
*observed* confirmed CFR of 50.1 % is fully explained by ~47 % of cases and ~20 % of deaths never being
captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's INRB/Imperial
modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is more optimistic
than that model's *rate* but consistent with its *level* having grown with the confirmed count
(5 105 → 13 566 confirmed over seventeen weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.49× better than cases** (1.49× last run)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with
a post-mortem swab — that operates even when the person never sought care. Over the usable days of the
pooled thirteen-day window Nord-Kivu swabbed 719 of the 751 bodies its teams reached (**95.7 %**),
Haut-Uélé 50 of 53 (**94.3 %**) and Ituri 717 of 818 (**87.7 %**); Nord-Kivu swabbed **84.0 % of every
death ALERT it received** (after the backlog correction) and Haut-Uélé **90.0 %**. A corpse that a burial
team reaches in a monitored health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 9.8 % of alerts were validated as suspected cases, only 83.0 % of those were
investigated and only 52.9 % were transferred** to a transit or treatment centre; **contact follow-up
ran at 75.6 % against a 95 % operational threshold**, with North Kivu at 65.6–72.9 % and Beni seeing
32 % then 43 % of its contacts while carrying 2 293 then 1 846 contacts lost for more than 72 hours;
119 of Rungu's 131 contacts had moved away after armed exactions; national test positivity was
**10.5 % on ~565 samples/day**; eight suspected cases at Bondo were not isolated and were explicitly
*not counted among the province's admissions*; twelve were left unisolated in Tshopo on a single day for
refusals; a province's burial pillar took one swab of twenty alerts with eleven failures and buried
nobody; and — most directly — **36.5 % of the period's confirmations were of people confirmed only after
they had died.** Mild and moderate illness is invisible to that funnel. Independently, CDC's MMWR and
its CFA scenario assessment both record that only **15–20 % of newly confirmed cases had been previously
identified as contacts**, and WHO that **70–80 % of new cases come from outside contact lists**.

The ratio is unchanged at 1.49× because both sides moved by almost the same amount: the death side lost
to a lower `s` (the newly measured capture–recapture bound) and a higher ρ, partly offset by a lower
Ituri death share in `g`; the case side lost the same loss through the identity, plus the cascade,
community and periphery debits, partly offset by the testing credit.

---

## 9. What changed since the 2026-12-15 prior, and why

| Item | 2026-12-15 | 2026-12-22 | Why |
|---|---|---|---|
| Anchor | 2026-12-12, 13 210 / 6 598, crude CFR 49.947 % | **2026-12-18, 13 566 / 6 800, crude CFR 50.125 %** | the series advanced six days; **the 2026-12-19 row is blank on both metrics**, so the anchor is the 18th |
| Window quality | 7 days; cases, the national split and the daily provincial itemisation all reconciled exactly | **6 days; a 1-case / 1-death residual, traced to n°213's own internal step on 13 Dec** | the exact-reconciliation streak ends; β_cases' rule precondition fails |
| Data repairs | 10-07/10-08 blanks; 10-30 at 5 058; 11-02 absent | **unchanged — no new conflicts; conflict list still ends 11-06** | — |
| **External corroboration** | ECDC 10 Dec matched the 8 Dec row | **ECDC 17 Dec matches the 15 Dec row AND Ituri's provincial line to the unit; its 74.4 % contact follow-up equals INSP's** | a second consecutive independent check, now at provincial resolution |
| **The 29 Oct Ituri harmonisation** | 43 days' non-absorption; exercise re-opened on all 7 days | **49 days; exercise named on 5 of 6 days, validation meeting pending for a 13th day, 493 unattributed deaths unchanged, nothing absorbed; 18 Dec carries only the backlog** | **live but STALLED** → `P_HARM_REAL` **held at 0.70**, `r_g` **0.39 → 0.36** on a newly declared half-rate decay |
| Incidence | 452 over 7 d = 64.57/d; deaths 38.00/d | **356 over 6 d = 59.33/d (−8.1 %)**; deaths **33.67/d (−11.4 %)** | both easing |
| **Incremental CFR** | 58.8 % | **56.7 %** (Ituri 64.8, N Kivu 53.5) | **−2.1 pts** |
| **Post-mortem-only confirmations** | 34.73 % | **36.52 %** | **+1.79 pt — last week's record improvement reverses** |
| **Community share of deaths** | 59.02 % | **64.68 %** | **+5.66 pt** |
| In-facility resolved lethality | 46.6 % | **43.0 %** | −3.6 pt; the cumulative resolved-outcome CFR is flat at 64.1 % for a **tenth** week |
| Geography | 69 of 178 HZ, unchanged 13 days | **69 of 178 HZ, unchanged 19 days; 19 HZ at ≥42 days; Sud-Ubangi 87 d, Bas-Uélé 70 d** | transmission chains still closing |
| **ρ (non-CTE share of deaths)** | 0.608 (sd 0.060) | **0.621 (sd 0.060)** | window flow 59.02 → 64.68 %; sd held, the window's own daily sd is 0.091 against 0.093 |
| **`s` raw (capture given an alert)** | 0.817 | **0.842** | Ituri's branch A 74.3 → 84.2 % within-window, branch B 83.3 → 92.2 %; Haut-Uélé 90.0 % |
| **Backlog correction (NAMED CHANGE 1)** | none; the stable backlog justified using received alerts | **+30 alerts added to Nord-Kivu's branch-A denominator, +2 to Ituri's** | the prior's own precondition failed: N Kivu's carried pool grew 78 → 108 over the window (−9 in window 1) |
| **Capture–recapture margin** | not re-evaluable for a 3rd run; carried gap 0.0781, margin 0.0131 | **RE-EVALUABLE: community-engagement death sub-counts on 13 and 14 Dec (326 and 201 against 75 and 43 burial alerts); pooled gap 0.4437, margin 0.0732** | the single highest-value missing dataset arrived, and it says Ituri's branch-A improvement is mostly a **denominator** effect — alerts fell from ~103/day to 72.8/day while swabs held |
| **`s` published** | 0.804 (0.657–0.920) | **0.769 (0.607–0.902)**, pool rolled to 6–18 Dec | raw +0.025 more than offset by the measured bound −0.060 |
| **`s` lower width** | 0.146 (floor bound) | **0.162 — WIDENED, computed, floor not needed** | the bound's two days disagree by 1.7×; the B stream covered 8 of 28 HZ on 14 Dec; N Kivu's backlog is growing; two strike days are missing |
| Usable province-days | 25 of 28 | **20 of 28 in window 2** | N Kivu 14 and 15 Dec (strike) and Tshopo 15–17 Dec publish no swab count — **and the missing days are non-random** |
| **`g`** | median 0.9369, 90 % [0.9215, 1.000] | **median 0.9373, 90 % [0.9216, 1.000]** | `P_HARM_REAL` held; Ituri's death share 61.97 → 61.16 % |
| κ | 0.980 | **0.980** | computed: a fixed 134.6-death deficit diluted by D 6 598 → 6 800 |
| **λ (severity uplift)** | 1.11 | **1.11 — HELD** | the incremental CFR and in-facility lethality both fell while case-finding worsened; the two readings offset and the cumulative resolved-outcome CFR has not moved for ten weeks |
| Delay-adjusted CFR | 0.50572 | **0.50675** | crude CFR +0.18 pt; effective denominator 98.92 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.493 (0.208–0.781) | **0.475 (0.190–0.768)** | **+0.010** testing (throughput **+6.9 %**, positivity **−1.72 pt**, both legs together, tempered for Haut-Uélé's 23.1 % lab reporting and Bas-Uélé's 22-of-32 invalid samples); **−0.014** cascade (contact follow-up **80.91 → 75.62 %**, the investigation gap widening **90.11 → 82.99 %**, validation −0.25 pt — against alerts +4.4 %, verification 100 % on all six days, transfers +0.57 pt); **−0.006** community (post-mortem-only **34.7 → 36.5 %**, community share **59.0 → 64.7 %**); **−0.008** periphery (a provider strike across N Kivu and Tshopo, armed exactions moving 119 of 131 Rungu contacts, Tshopo burying bodies outside the response, 8 unisolated Bondo suspects excluded from admissions, four absconding episodes, N Kivu PoE completeness 60.9 % — halved by the strike's lifting on 17 Dec, Tshopo's 26/26 control points and 19 HZ at ≥42 days) |
| Backfill credit | β_cases 0.040 (rule met, suspended); death effective 0.100; `r_g` 0.39 | **β_cases HELD at 0.040 (rule precondition now FAILS); death effective 0.087; `r_g` 0.36** | the window no longer reconciles exactly; the stalled exercise decays at half rate |
| **cases factor** | 1.81 (90 % 1.42–2.51) | **1.87 (90 % 1.45–2.65)** | current-gap factor 1.88 → **1.95×**: a lower `s` and higher ρ push `q_gap` down and the identity carries that into `p`, compounded by the cascade, community and periphery debits |
| **deaths factor** | 1.22 (90 % 1.11–1.41) | **1.26 (90 % 1.13–1.49)** | current-gap factor 1.26 → **1.29×** on the measured capture–recapture bound and a higher ρ, with a smaller backfill credit; the interval widens on both sides because `s`'s width is computed, not floored |
| death:case ascertainment ratio | 1.49× | **1.49×** | both sides moved by the same amount |

**How the prior compared with what was observed, and what changed as a result.** The 2026-12-15 run is
not scoreable against a realised outcome — no ascertainment survey or capture–recapture line list exists
for this outbreak — so it can only be checked against the mechanisms it named. Six of its calls can be
assessed:

* Its **uncertainty #4** called the un-re-evaluable capture–recapture bound *"a structural optimism
  inherited from every previous run and the single highest-value missing dataset here."* **The dataset
  arrived** on 13 and 14 December, and it says the optimism was real and larger than the carried value:
  the measured gap is 0.444 against the carried 0.078, and the margin rises from 0.013 to 0.073. This is
  the largest single change of the run and it is a direct answer to the prior's own diagnosis.
* Its **uncertainty #3** said Nord-Kivu's burial backlog was *"structural"* but *"stable (non-growing)"*,
  and that a stable backlog implies throughput ≈ inflow — *"which is the reason the central choice is
  defensible"*. **The backlog grew from 78 to 108 over this window.** The stated precondition has failed,
  so the central specification is changed and the net growth enters branch A's denominator; the
  no-correction end point is printed and costs 0.01 on the death factor.
* Its **uncertainty #2** worried that `s`'s lower width had been narrowed by a declared floor rather than
  computed. **This week the computed width is wider (0.162) than the floor would have allowed**, so the
  floor is not needed and the published width is computed. The prior's concern resolves in the direction
  it feared.
* Its **§7 note** that *"if a future sitrep absorbs them, `g` and `r_g` resolve at once"* and that the
  live exercise justified reversing one decay step. **Nothing was absorbed and the validation meeting
  did not happen**, for a thirteenth reporting day. The intermediate "stalled" state is now named and
  given its own half-rate decay rule, so the next run has a declared rule to apply or refuse.
* Its **uncertainty #11** said λ's reversal might be the noise. **Both weekly severity signals reversed
  again this week** (incremental CFR −2.1 pt, in-facility lethality −3.6 pt) while case-finding worsened,
  which is the pattern of an ascertainment-driven indicator, not a severity-driven one. λ is held at the
  centre and the sensitivities at 1.00/1.10/1.25 are printed (case factor 1.97 / 1.86 / 1.72).
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true**, and still asserted in the script.

Net direction of travel: **both metrics' ascertainment estimates worsened, for different but related
reasons.** On the death side the first capture–recapture measurement in six weeks showed that Ituri's
apparent improvement in swabbing was largely a shrinking alert register, and Nord-Kivu's burial backlog
began to grow; on the case side a provider strike, armed exactions and a widening investigation gap took
contact follow-up down 5.3 points to 75.6 %, and more than one in three confirmations was again of
someone never found alive. Against that, testing throughput rose 6.9 % while positivity fell 1.7 points,
nineteen days passed with no newly affected health zone, and the strike was lifted on 17 December with
follow-up recovering the next day.

---

## 10. Main uncertainties

1. **The capture–recapture re-measurement is the dominant move and it rests on two days.** The pooled
   gap is 0.444; the 13 December reading alone gives 0.323 and the 14 December reading 0.558 — a factor
   of 1.7 between them. The 14 December day has an anomalously low burial-alert count (43 against a
   window mean of 72.8) and the community-engagement stream that supplies `B` covered only 8 of Ituri's
   28 health zones that day, so the gap is partly a reporting artefact of a thin day. Printed
   alternatives: `s` = 0.789 (13 Dec only, death factor 1.25×), 0.750 (14 Dec only), 0.829 (carried
   17 November gap, 1.21×), 0.842 (no margin at all, 1.20×). If the carried gap were right, the death
   factor would be 1.21× rather than the published 1.26×. The published value sits at the pessimistic
   end of that set, by design, because the bound is the only correction for alert-conditioning at all.
2. **The dropped days are non-random for the first time.** Nord-Kivu's 14 and 15 December are missing
   because a strike disrupted the response, i.e. exactly the days on which capture was worst. The
   backlog-growth correction absorbs part of that (the +30 is driven by those days' postponements) and
   the pessimistic tail re-includes 15 December with zero swabs on 145 alerts, but the central estimate
   still measures `s` on the four good days of six. This biases the central `s` **up**.
3. **The backlog-growth correction is a new, mid-series methodological choice.** Adding net unresolved
   alerts to branch A's denominator is defensible — they are alerted deaths the pathway did not close —
   but the alert accounting does not balance (Nord-Kivu received 345 alerts on its four usable days and
   carried out 324 burials while the pool grew by 30), so some alerts are resolved outside the burial
   pathway in ways the data do not describe. The no-correction end point is printed and moves the death
   factor by 0.01.
4. **The demographic ceiling is an all-cause ceiling.** `N̂ = 116.6 deaths/day` is every death in Ituri,
   not every death that needs an Ebola swab, so the raw conditioning gap is a maximal bound; φ = 0.3419
   tempers it, and φ itself was calibrated on a different week's data in October. The product
   φ × gap = 0.152 is the single least externally validated number in the death-side chain.
5. **The external instruments corroborate the counts, not the mechanisms.** ECDC's 17 December page
   confirms 13 392 / 6 710 and Ituri's 8 647 / 4 137 to the unit and reproduces INSP's contact-follow-up
   figure, which means it is reading the same national source rather than measuring independently. There
   is still no WHO external situation report 26 or 28, so there is no independent check on burial
   completion, community-death share or the alert cascade, and the WHO leg of ρ is five weeks stale.
6. **The 13 December residual is unexplained.** One case and one death entered the national cumulative
   without a province, a date or a community/CTE attribution. It is a single unit on each metric
   (0.3 % and 0.5 % of the window's flow) and changes nothing numerically, but it ends the
   exact-reconciliation streak and it is the kind of discrepancy the open harmonisation exists to fix.
7. **The national testing figures are a reconstruction.** Sitreps n°213–218 publish no national
   "samples analysed / positives" line, so §2.1 sums the provincial laboratory lines. Haut-Uélé's figure
   is missing on 13 and 17 December, Tshopo publishes almost nothing, and provinces that report
   "received" and "analysed" separately make the total approximate. The +6.9 % throughput move that
   earns this week's only positive credit is therefore the least robust of the four strand-2 components.
   Its direction is corroborated by the positivity fall, which uses the same denominator — so the two
   legs are not independent.
8. **The contact-follow-up collapse is partly transient.** The strike was lifted on the evening of
   17 December and follow-up recovered from 73.5 % to 77.8 % the next day. Contacts not seen during a
   four-day strike are not automatically cases never ascertained — some will be picked up later, some as
   community deaths. The periphery debit is halved for exactly this reason, but the split between
   transient and permanent loss is a judgement, not a measurement. The denominator also moves by
   thousands of contacts day to day (32 169 → 28 842 → 31 873 → 30 910 → 25 055 → 26 575), and Ituri's
   18 December figure covers only 12 of 28 health zones without Bunia or Rwampara, so the rate itself is
   measured on an unstable base.
9. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions. At
   λ = 1.00 the case factor is **1.97**, at 1.10 **1.86**, at 1.25 **1.72**.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV population-immunity survey exists for the present outbreak** and no
    BDBV-specific asymptomatic fraction exists in the literature, so it is not assessable and is
    deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2× *infection* multiplier is
    not comparable with the case multiplier here.
11. **λ is held through a week in which the signals disagreed.** The incremental CFR and the in-facility
    lethality both fell while case-finding worsened, which should have pushed the apparent CFR up. If the
    outbreak really did become less lethal, λ should be nearer 1.05 and the case factor nearer 1.92; if
    the apparent fall is a composition effect (Nord-Kivu's incremental CFR fell 63.0 → 53.5 % while
    Ituri's rose 55.9 → 64.8 %, and the provinces' death weights swung), λ should be unchanged, which is
    what is published. The one measure that would settle it — the cumulative resolved-outcome CFR — has
    not moved in ten weeks.
12. **Over a fifth of confirmed cases have no recorded outcome.** 2 951 of 13 566 (21.75 %) are neither
    dead nor recovered, and the resolved-outcome CFR is 64.06 %. The delay adjustment corrects only the
    right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded deaths.
    Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre.
13. **Signals the permitted evidence does not let me assess.** No population-immunity survey (mild/
    asymptomatic fraction); no line lists and therefore no true capture–recapture on cases (the
    §4.4 bound is on deaths in one province only); and **no suspected-case denominator** — the CSV's
    three suspected-case columns last carry a value on 2026-08-05, 2026-07-11 and 2026-08-05
    respectively, and no source in the repository publishes a suspected-case series, so "suspected cases
    never tested" **cannot be quantified at all**. The alert cascade (30 240 alerts, 9.8 % validated,
    83.0 % of those investigated, 52.9 % transferred) is used as a proxy and is not the same quantity.
    Also unassessable: age- or sex-specific ascertainment, and care-seeking behaviour beyond the refusal,
    absconding, strike and attack incidents INSP records.
14. **The external ascertainment anchors got older again.** Africa CDC / INRB / Imperial's 30–40 % is
    from August, WHO's "two to four times" from July, BlueDot and ECDC's quantitative work from May and
    June, and web checks on 22 December found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are
    used to keep the lower tail wide, not to set the level. ECDC's 17 December statement that the
    outbreak *"is likely larger than currently reported"* **because of limited contact follow-up** is the
    newest, and it is directionally consistent with this week's movement.
15. **A small external disagreement with the series.** CDC's CFA assessment gives 10 498 cases and 5 107
    deaths as of 31 October against the in-repo 10 467 / 5 103 (+31 / +4). ECDC's 28 October, 8 December
    and 15 December figures match the series exactly. The in-repo series is used throughout, as the task
    requires. Separately, INSP's own n°219 publishes 13 637 / 6 843 for 19 December while the processed
    series leaves those cells blank; the series governs and the anchor is 18 December.
16. **The stalled reconciliation could still resolve either way.** If the validation meeting absorbs the
    +314 into the national cumulative, `g` and `r_g` resolve at once and the death factor falls towards
    1.21×. If the exercise concludes that the harmonisation was spurious, `g` → 1 and the death factor
    falls to 1.21× by a different route. The published 1.26× sits between the two live possibilities
    precisely because neither has happened; the asymmetric risk is that the exercise concludes the
    discrepancy is real **and** that the deaths are never republished nationally, which is the
    `r_g` = 0 corner at 1.30×. The half-rate decay rule is a judgement about how fast that risk accrues,
    not a measurement.
17. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ from any
    third target. For `s` the fitted 95th percentile is 0.902, above the blended death-weighted branch-B
    reading of 0.916 only marginally — branch B being the *upward-biased* bracket — so the published
    death factor's **lower** bound (1.13) is a little more optimistic than the bracketing design on its
    own would support.
18. **The failure mode continues to be refusal, absconding, violence and labour action, not only
    under-resourcing.** Four absconding episodes in Tshopo alone; escapes from treatment centres at
    Beni, Butembo, Katwa, Mabalako and Biena; eight suspected cases at Bondo not isolated and explicitly
    not counted among admissions; bodies buried without a safe and dignified burial in Tshopo on two
    days; a body returned to the family by refusal at Watsa; 119 of Rungu's 131 contacts displaced by
    armed exactions; threats against teams at Mutwanga; and a strike over more than three months of
    unpaid bonuses that disturbed burials, contact tracing and case management across three provinces.
    People removed from ascertainment this way are never swabbed and never counted.
19. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from strong in
    Nord-Kivu on its reporting days (95.7 % of reached bodies swabbed) but with a growing burial backlog
    and contact follow-up at 65.6–72.9 %, to moderate in Ituri (87.7 % of reached bodies but a burial
    alert register that has shrunk 30 % since mid-November and contact data covering 12 of 28 health
    zones), to thin in Haut-Uélé (3 of 13 laboratories, point-of-entry completeness 76 %, Rungu at 9.2 %
    contact follow-up), to collapsed in Tshopo (one swab of twenty alerts with eleven failures on a day
    it buried nobody) and **near zero in Bas-Uélé** (no health zone reaching 50 % of expected alerts,
    22 of 32 samples invalid, eight unisolated suspects excluded from admissions) and unmeasured in the
    three small provinces.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.887, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, asserted byte-identical to `forecasts/underreporting/2026-12-15_full.csv`'s header); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-12-18`);
  rates to 3 dp and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.262 in reporting rate (0.534 vs 0.796), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel in which only 9.8 % of
  alerts are validated, only 83.0 % of those are investigated and only 52.9 % reach a treatment centre,
  contact follow-up ran at 75.6 % against a 95 % threshold, and 36.5 % of confirmations were of people
  already dead, while deaths have a dedicated physical capture route that swabbed 87.7 % (Ituri) to
  95.7 % (Nord-Kivu) of the bodies teams actually reached.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: three consecutive runs produce a byte-identical CSV (md5
  `8c082e5bfa2927469221bdf26b1a92ff`).
* `forecast_date` = 2026-12-22, the pipeline's current UTC date; only information published at or before
  the 2026-12-22 cutoff is used (the newest sources are INSP sitrep n°218 for the reporting day of
  18 December 2026 — with n°219 used only as a post-anchor consistency check — the ECDC event page of
  17 December 2026, Africa CDC SitRep 177 of 17 November, WHO external situation report 27 with data as
  of 15 November 2026, and the US CDC CFA scenario assessment of 2 November 2026).
