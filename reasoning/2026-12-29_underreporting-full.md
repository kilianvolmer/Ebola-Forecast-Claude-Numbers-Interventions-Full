# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-12-29  **Information cutoff:** 2026-12-29T01:14Z (pipeline runtime contract)
**Output:** `forecasts/underreporting/2026-12-29_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-12-29_underreporting_model.py`. It reproduces every number below,
asserts every transcribed figure against the in-repo series before it is used, prints the sensitivities
and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261229, 600 000 draws; numpy only —
no scipy is available, so the regularised incomplete gamma function is implemented in the script). Three
consecutive runs produce a byte-identical CSV (md5 `1ab0c4ebe14e0c02d54d5c04df0fcbbe`).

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

**Prior used.** No `prior_forecasts/` directory is mounted (checked). The in-repo previous run —
`forecasts/underreporting/2026-12-22_full.csv` (anchor 2026-12-18) and
`reasoning/2026-12-22_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`. Where a figure is
a *previous run's own published parameter* it is stated as such (φ, strand 2's starting level, the κ
base deficit, `a`, the pooled community-death numerator through 18 December, and the previous run's
window-2 burial components, which become this run's window 1 and are re-asserted in the script).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-12-25** | **14 001** | **7 066** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-12-25,14001,7066,3945,,,846,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. **The file's last two rows are 2026-12-26 and 2026-12-27 and both
are blank on the case and death cells** (12-26 carries only `national_suspected_cases_in_isolation`
229; 12-27 carries `national_cumulative_recovered_cases` 3 963 and isolation 900), so the anchor is
**2026-12-25** for both metrics. The script asserts the blank cells, asserts that 2026-12-25 is the
latest dated row on either metric, and asserts the raw cells before any derivation — every row of the
window (`RAW["2026-12-19"] … RAW["2026-12-25"]`), the previous anchor
`RAW["2026-12-18"] == ("13566","6800","3815","1036")`, the 2 August cell `RAW["2026-08-02"][1] == "1707"`
used by ρ, the documented 6 November conflict `RAW["2026-11-06"][0] == "10878"` and the 30 October cell
`RAW["2026-10-30"][1] == "5058"` that fixes the series on the **unharmonised** track — and asserts that
**no row exists for 2026-11-02**.

*INSP's own sitreps n°226 and n°227 (reporting days 26 and 27 December) publish 14 082 / 7 114 and
14 141 / 7 139 in `spread_summary.json`, but the processed series does not carry those cells. The series
in `data/processed/` is the reference for all counts, so the anchor stays at 2026-12-25; n°226–227 are
used only as post-anchor consistency checks (14 001 + 81 = 14 082, 7 066 + 48 = 7 114, then +59 / +25 —
they continue the series exactly) and, in the case of n°227's Kisanga-island paragraph, as evidence
about deaths that occurred **before** the anchor (§4.6).*

- crude confirmed CFR at the anchor **7 066 / 14 001 = 50.468 %** (50.125 % at the previous anchor —
  a **seventh** consecutive weekly rise, **+0.34 pt**, the largest weekly rise since late October);
- recovered 3 945 (+130 over seven days = **18.57/day**, against 15.67/day last period, **+18 %**);
- **2 990 of 14 001 confirmed cases (21.36 %) have no recorded outcome** (21.75 % last run);
- resolved-outcome CFR 7 066 / 11 011 = **64.172 %** (64.064 % last run — essentially unchanged for an
  **eleventh** week; this is the stable detection-conditioned severity measure and it anchors λ in §5);
- suspected cases in isolation **846** at the anchor against 1 036 a week earlier (the column runs
  909 → 946 → 890 → 929 → 909 → 874 → 846 across the window). It is reporting-completeness-driven and is
  used only qualitatively.

**The suspected-case columns still cannot support the "suspected cases never tested" signal.** The
script prints the last non-blank cell of each and asserts it: `national_cumulative_suspected_cases`
**282 on 2026-08-05**, `national_cumulative_suspected_deaths` **91 on 2026-07-11**, and
`national_suspected_cases_under_investigation` **14 673 on 2026-08-05**. All three have been blank for
more than four months, and no source in the repository publishes a suspected-case series. **This is the
one signal the task names that the permitted evidence does not let me quantify** (see §10.13); the
alert cascade of §6 is used as its proxy instead.

Corroborated to the unit by **INSP situation report n°225** for the reporting day of 25 December
(`spread_summary.json`, entry `DRC`): *"records 55 new confirmed cases nationally in the past 24 hours
(down 22.5% from 71 the previous day), notified in only two provinces, Ituri (14) and North Kivu (41)
… together with 45 confirmed deaths (25 community and 20 in treatment centres). Cumulatively the country
has recorded 14,001 confirmed cases and 7,066 confirmed deaths (case fatality 50.5%)."*

**Geography at the anchor:** **69 of 178 health zones (38.8 %)** and **249 of 3 104 health areas
(8.0 %)** across eight provinces — **unchanged on every day of the window**, now **twenty-six
consecutive days** with no newly affected health zone. Sud-Ubangi is at **94 days** and Bas-Uélé at
**77 days** since their last confirmed case, and **Nord-Ubangi passed the 42-day threshold on
23 December** (a third cleared province). Ituri is down to **63.1 % of cumulative cases** (64.1 % on
18 December), again the lowest reading of the outbreak; North Kivu now carries 31.4 %.

### 1.1 Provincial reconciliation at the anchor — **the window reconciles; only the legacy 13 December residual remains**

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 830 | 4 235 | +132 | +76 | `spread_summary` entry 1, n°225 |
| Nord-Kivu | 4 399 | 2 526 | +295 | +185 | entry 8, n°225 |
| Haut-Uélé | 618 | 256 | +4 | +2 | entry 44, n°223 (last provincial line ≤ anchor) |
| Tshopo | 125 | 41 | +4 | +3 | entry 46, n°224 |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **14 000** | **7 065** | **+435** | **+266** | **one short of the national 14 001 / 7 066 on each metric** |

The −1 / −1 is the **unresolved 13 December residual carried unchanged from the previous anchor** (it
was −1 / −1 last week too); nothing new was lost this week. **The window's own provincial steps sum
exactly to the national cumulative steps on both metrics** (132 + 295 + 4 + 4 = 435 cases;
76 + 185 + 2 + 3 = 266 deaths), and the script asserts every province's step against its own daily
itemisation.

**Two internal residuals inside the window, both traced exactly:**

1. **Cases reconcile perfectly.** The seven daily itemisations sum to 435 = the cumulative step
   14 001 − 13 566 = 435. The metadata's independent parser read of the daily increments
   (`github_parser_conflicts`) gives +71/+72/+50/+69/+47/+71/+55 — the same seven numbers, asserted in
   the script.
2. **Deaths carry a +4 residual, isolated to Ituri on 24 December.** The seven daily national
   itemisations sum to 262 while the cumulative stepped 266. Every province's step equals its own
   itemisation except Ituri's on 24 December, whose cumulative advanced **4 224 − 4 206 = 18** against
   the **14** deaths (9 community + 5 CTE) the sitrep itemised for the province that day. The metadata
   parser read for 24 December is +43 deaths nationally — the itemised figure, not the cumulative step —
   so the discrepancy is in the published cumulative, not in my transcription. **Recorded, not
   repaired** (the series governs). At 4 deaths per week the 493-death Ituri backlog of §4.5 would take
   roughly two and a half years to absorb; this is why §7's `r_g` decays rather than reverses.
3. A third small item is resolved rather than residual: **Haut-Uélé's deaths move 254 → 255 → 256**
   across the window, and the +1 on 21 December appears in no provincial sitrep line. **ECDC's event
   page of 23 December independently gives Haut-Uélé 255 deaths as of 21 December**, confirming the
   attribution (§1.3).

### 1.2 In-repo data corrections and source conflicts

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
* **The metadata's conflict list now runs daily to 2026-12-25, but these are not rival cumulatives.**
  From late November the `parser_value` is the day's **increment** (e.g. 2026-12-25: cases
  `github_value "14001"`, `parser_value "55"`). They are therefore an *independent read of the daily
  flows*, and on every day of this window they equal the sitrep's own itemised new cases. The script
  prints and asserts all seven.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02. Nine days,
  unchanged; the incidence reconstruction of §3 interpolates the cumulative linearly across them and
  the script asserts the exact list. **No day of the anchor window is missing.**

### 1.3 External corroboration (web, cited) — **the counts are confirmed independently for a third run, now with provincial resolution**

`data/context-summaries/screened_reports.json` shows the anchor window is covered **in the repository**
by INSP daily sitreps only; the newest non-INSP vintages in-repo are still **AfroWHO 2026-11-15**
(external situation report 27) and **Africa CDC 2026-11-17** (SitRep 177), and the script asserts both.
**There is still no WHO external situation report 26 or 28**, so the WHO leg of ρ is now **six weeks
stale**.

**A web check on 2026-12-29 found one new external vintage covering the window:**

* **ECDC, Ebola multi-country outbreak event page, published 23 December 2026** (page states *"This page
  was last updated on 23 December at 16.00"*; next update planned 7 January 2027) — DRC *"has reported a
  total of 13 759 confirmed cases, including 6 917 related deaths"*, with cases as of 22 December and
  deaths as of 21 December. That is the in-repo `2026-12-21` row (`13759,6917`) **to the unit**, and the
  script asserts the equality. Its provincial table gives **Ituri 8 761 / 4 193, Nord-Kivu
  4 233 / 2 423, Haut-Uélé 615 / 255, Tshopo 121 / 38** — INSP's n°221 provincial lines **to the unit**
  — and *"In total, 78.6% of identified case contacts were under follow-up in the affected provinces"*,
  which is INSP's own 21 December figure (24 137/30 712 = 78.59 %) to the decimal. It repeats that
  *"Data reported by DRC on confirmed cases and deaths are under continuous review and harmonisation"*
  and that *"Given the gaps in epidemiological information and limited follow-up of contacts, it is
  likely that the outbreak in DRC is larger than currently reported in terms of the number of affected
  cases/areas."*
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23> and
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (both retrieved
  2026-12-29).

This matters three ways: it confirms the national counts for a third consecutive run, it confirms the
**provincial** counts (including the Haut-Uélé death that no provincial sitrep line carried, §1.1), and
it is the one piece of **counter-evidence** to this run's reading that the Ituri/Tshopo harmonisation
has gone silent (§4.5, §7).

Searches on 2026-12-29 for a December 2026 **ascertainment** estimate (share of cases detected) returned
nothing newer than the existing anchor set — the May 2026 Imperial/WHO work, the June 2026 ECDC
modelling overview, the August 2026 Africa CDC/INRB/Imperial 30–40 %, the July 2026 WHO "two to four
times", and the September 2026 CDC MMWR contact-tracing figures. The external ascertainment anchors are
therefore **one week older again** (§6). Sources checked:
<https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>,
<https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html>
(all retrieved 2026-12-29).

Earlier external corroboration of the series, both on the **unharmonised** track, is unchanged and
restated for traceability: ECDC's data to 28 October (10 274 / 4 992), to 8 December (12 956 / 6 445)
and to 15 December (13 392 / 6 710) each match the CSV row to the unit; **US CDC CFA's scenario
assessment of 2 November 2026** gives 10 498 / 5 107 as of 31 October against the in-repo 10 467 / 5 103
(**+31 / +4** — a minor disagreement with the series, recorded and not reconciled; the DRC series in
`data/processed/` remains the reference for all counts).

---

## 2. Anchor period (19 – 25 December 2026, sitreps n°219 – 225) — all seven days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 19 Dec | n°219 | 71 | 28 | 15 | 13 637 | 6 843 |
| 20 Dec | n°220 | 72 | 26 | 10 | 13 709 | 6 879 |
| 21 Dec | n°221 | 50 | 24 | 14 | 13 759 | 6 917 |
| 22 Dec | n°222 | 69 | 26 | 12 | 13 828 | 6 955 |
| 23 Dec | n°223 | 47 | 12 | 7 | 13 875 | 6 974 |
| 24 Dec | n°224 | 71 | 28 | 15 | 13 946 | 7 021 |
| 25 Dec | n°225 | 55 | 25 | 20 | 14 001 | 7 066 |
| **window (7 d)** | | **435** (= cumulative step) | **169** | **93** | | **262** (cumulative step 266) |

* incidence **435/7 = 62.14 cases/day** (59.33 last period, **+4.7 %**); deaths **266/7 = 38.00/day**
  (33.67, **+12.9 %**);
* **incremental CFR 266/435 = 61.15 %** (56.74 % last period, **+4.4 pts**) while the crude cumulative
  CFR rose 50.125 → **50.468 %**;
* intra-CTE confirmed deaths **93/7 = 13.29/day** (11.83); community deaths **169/7 = 24.14/day**
  (21.67); **recoveries rose 15.67 → 18.57/day (+18 %)**;
* **community share of the window's itemised confirmed deaths 169/262 = 64.50 %** (64.68 % last run) —
  **flat**. Daily values ranged 55.6 % (25 Dec) to 72.2 % (20 Dec), a between-day sd of **0.052**
  against 0.091 last window;
* **38.85 % of the window's confirmations were community deaths confirmed only post mortem**
  (169/435, against 36.52 % last run) — **+2.33 pt, the highest reading of the outbreak and the single
  most important case-side signal of the week**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **93/223 = 41.70 %**, against 71/165 = 43.03 % last period;
* provincial incremental CFRs: **Nord-Kivu 185/295 = 62.71 %** (53.53 % last run), **Ituri
  76/132 = 57.58 %** (64.81 %), Haut-Uélé 2/4, Tshopo 3/4;
* cumulative provincial CFRs: Ituri 47.96 %, Nord-Kivu 57.42 %, Haut-Uélé 41.42 %, Tshopo 32.80 %;
* window death weights: **Nord-Kivu 69.55 %, Ituri 28.57 %, Tshopo 1.13 %, Haut-Uélé 0.75 %**.
  Cumulative death weights remain very different — **Ituri 59.93 %, Nord-Kivu 35.75 %, Haut-Uélé
  3.62 %, Tshopo 0.58 %** — which is why §4.3 keeps the blended weighting.

**The key joint reading of this window.** The *apparent* CFR rose sharply (incremental CFR +4.4 pt)
**at the same time** as case-finding worsened (post-mortem-only confirmations at an outbreak record
38.9 %) and **in-facility** resolved lethality *fell* (−1.3 pt). Worse case-finding pushes the apparent
CFR up; rising severity would push the in-facility measure up too, and it did the opposite. The stable
cumulative version — the resolved-outcome CFR — is 64.17 % against 64.06 %, unmoved for eleven weeks.
The week's severity signals are therefore **coherently ascertainment-driven**, λ is held at the centre
of its band (§5), and the case-finding deterioration is carried on the funnel side (§6).

**No WHO 21-day comparison is available for this window** (still no external situation report 28).

### 2.1 Testing, measured over the window

The sitreps for n°219–225 do not publish a national "samples analysed / positives" line, so the
national throughput is **reconstructed by summing the provincial laboratory lines** in
`context_summary.json` (entry 29): 19 Dec North Kivu 292 of 311 + Ituri 231 + Bas-Uélé 22 +
Nord-Ubangi 4 = **549**; **20 and 21 December publish no provincial analysed counts at all** and are
omitted; 22 Dec NK 321 + Ituri 183 + Tshopo 10 = **514**; 23 Dec NK 309 of 335 + Ituri 216 = **525**;
24 Dec NK 315 of 372 + Ituri 192 + Bas-Uélé 10 = **517**; 25 Dec NK 287 of 289 + Ituri 186 +
Bas-Uélé 15 + Haut-Uélé 9 = **497**. Over the **five usable days** that is **2 602 samples,
520.4/day** (565.3/day last window, **−7.9 %**), implying a pooled positivity of
**313/2 602 = 12.03 %** (10.50 % last window, **+1.53 pt**). Province-level positivities INSP does
publish corroborate the direction: North Kivu 16 % (22 Dec) then 19.2 % (24 Dec), Ituri 16.9 %
(22 Dec). This is a reconstruction, not a published national figure, it is missing two of seven days,
and it spans Christmas; it is treated as approximate (§10.7).

### 2.2 The reconciliation has gone **silent**

`context_summary.json` entry 445 records INSP's daily highlight — *"a work of harmonisation and
reconciliation of the data between the team of the data-management pillar and the provinces of Ituri and
Tshopo … a harmonisation meeting with the stakeholders will be held for validation … 493 deaths
remaining unattributed to any health zone in Ituri"* — on **every reporting day from 6 to 19 December**.
**The entry stops at 19 December.** A systematic search of all three summary files for any sentence
dated 20–27 December containing *harmonis\**, *reconcil\**, *unattributed*, *to be allocated* or *493*
returns **no mention of the Ituri/Tshopo exercise or of the 493 unattributed deaths on any day of the
window**. The coordination and data-quality narratives **are** summarised for those days (entries 194
and 464 carry the pillar's challenges for 20, 21 and 25 December, naming *"a strong heterogeneity of
the completeness, of the promptness and of the reconciliation of the data, with tables frozen at 10 or
at 19 December"*), so the silence is in the source, not in the extraction. The only harmonisation named
after 19 December is a different and minor one: n°226 (26 Dec) states that *"the data of the Kayna and
Alimbongo health zones (North Kivu Province) have been harmonised."*

So the exercise that was **"live but stalled"** last week has **gone silent** after **56 reporting days**
(31 October – 25 December) with nothing absorbed. Against that reading stands ECDC's 23 December
boilerplate that the DRC data are *"under continuous review and harmonisation"* (§1.3), and the
unexplained **+4** Ituri death step of 24 December, which is activity of some kind. This sets
`P_HARM_REAL` (held, §4.5) and decays `r_g` at the **full** declared rate (§7), with the half-rate
alternative printed as a sensitivity.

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

* Crude CFR 7 066/14 001 = 0.50468 → **delay-adjusted CFR = 0.51013** at `w0 = 0.6213, μ = 6 d`
  (0.50675 last run, **+0.34 pt**).
* Effective denominator **13 851.3 of 14 001 reported cases (98.93 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.50686** (`w0 = 0.78, μ = 4`) to **0.51578** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.51013, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  21.36 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.17 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (7 066+314)/14 001 = **52.71 %**. That
  is carried in `g`, not in CFR_adj's centre.

The *incremental* CFR rose 4.4 points while the *cumulative delay-adjusted* CFR rose 0.34 pt, because one
seven-day window of 435 cases is 3.1 % of a 14 001-case denominator. That is correct behaviour: the
identity is a statement about the whole stock.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 19 Dec | 28/43 = 65.1 % | `spread_summary.json` entry `DRC` (n°219) |
| 20 Dec | 26/36 = 72.2 % | (n°220) |
| 21 Dec | 24/38 = 63.2 % | (n°221) |
| 22 Dec | 26/38 = 68.4 % | (n°222) |
| 23 Dec | 12/19 = 63.2 % | (n°223) |
| 24 Dec | 28/43 = 65.1 % | (n°224) |
| 25 Dec | 25/45 = 55.6 % | (n°225) |
| **Pooled flow 19 – 25 Dec** | **169/262 = 64.504 %** (64.677 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 25 Dec** | **3 275/5 123 = 63.927 %** (3 106/4 861 last run, + 169/262) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** — unchanged, now **six** weeks stale | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |
| CDC CFA scenario assessment, as of 10 Sep | 67 % of deaths in the community | CDC CFA, 2 Nov 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.639274 × (7 066 − 1 707)) / 7 066 = (945.68 + 3 426.87)/7 066 = 0.618673
```

ρ is the same documented, fixed blend the thirteen previous runs used (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.618673 (cumulative-consistent) + 0.22 × 0.645038 (current flow) + 0.13 × 0.594142 (WHO week)
  = 0.402137 + 0.141908 + 0.077238 = 0.621285  →  0.621
```

→ **ρ ~ N(0.621, 0.060) truncated [0.46, 0.82]**, identical to last run's 0.621 to three decimals. The
sd is **held** at 0.060 even though the window's own between-day sd fell to **0.052** from 0.091: a
single quiet week is not enough to narrow a parameter whose cross-source spread (WHO 59.4 %, CDC MMWR
59 %, CDC CFA 67 %, INSP flow 64.5 %) is itself about 4 points wide. Holding ρ at last run's value
leaves both published factors unchanged to two decimals (sensitivity printed).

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
* **branch B — swabs ÷ bodies actually REACHED.** Biased **up**: it conditions on reaching the body.

**The rolling two-window pool is kept and rolled forward**, as declared: the oldest window (6–12 Dec)
drops out, the newest (19–25 Dec) comes in, so the pool is **13 – 25 December, thirteen reporting
days**. Window 1's components are the previous run's window 2 and are asserted in the script against
that run's published values.

**Repair rule (i) — alert denominator — holds on every Ituri day of window 2:** INSP publishes a
completion percentage against the day's own alert total (including those postponed from the previous
day), and 57/73 = 78 % (printed 78 %), 56/76 = 73.7 % (74 %), 34/53 = 64.2 % (64 %), 59/81 = 72.8 %
(73 %), 49/62 = 79.0 % (79.0 %), 46/66 = 69.7 % (70 %), 36/51 = 70.6 % (71 %) reproduce it exactly.
For North Kivu, which publishes "received" and "carried over" separately, the denominator is the day's
**received** alerts, with the backlog correction below.

**Repair rule (ii) — partial swab sub-counts** (a published swab count strictly between zero and **25 %**
of the same day's burial count is one pillar's contribution, not the day's total, and the day is
dropped; a published zero is kept). **No day of window 2 trips the rule**; Tshopo's published zeros
(19, 20 and 23 December) are kept as genuine zeros.

**Unusable days (no published burial figures):** North Kivu **24 December** (the province's burial line
is absent from the sitrep entirely) and Tshopo **21 and 25 December** (25 December records only that
*"the pillar continued the follow-up of the safe and dignified burials and of the post-mortem swabs,
persistent family refusals being reported"*). So **25 of the 28 province-days in window 2 are usable**,
against 20 of 28 last week — and, unlike last week, **the missing days are not systematically the worst
ones** (North Kivu's 24 December sits between two ordinary days).

#### NAMED CHANGE 1 — a backlog-clearance cap on branch B

North Kivu swabbed **95 bodies on 22 December while postponing 98 alerts**, then carried out **140
burials on 23 December** against 96 alerts received. Counting all 140 as "bodies reached and available
for swabbing on 23 December" double-counts bodies that were swabbed on an earlier day and whose
*burial* was postponed — it puts them in the denominator twice with one numerator. Branch B's
denominator is therefore, where INSP does not publish a body count:

```
bodies = max( swabs + named failures , min( burials carried out , alerts received ) )
```

Where INSP **does** publish a body count — Ituri, on every day of this window (*"62 of 68 bodies were
swabbed"*) — that published count is used unchanged. The uncapped reading is printed as a sensitivity:
it gives `s` = 0.770 and published factors 1.89× / 1.27× against 1.90× / 1.25×.

**The backlog-growth correction to branch A (last run's NAMED CHANGE 1) is kept and recomputed.** Alerts
received inside a window and never resolved inside it are added to that province's branch-A denominator
with no numerator, floored at zero per window. This week:

```
Ituri      carried pool 10 (into 19 Dec) → 9 (out of 25 Dec)   → net −1, floored at 0
Nord-Kivu  carried pool 108 → 77                               → net −31, floored at 0
Haut-Uélé  not published at both edges                         → 0
Tshopo     carried pool 8 (62 to process of 54 received, 19 Dec) → 69 (out of 24 Dec) → +61
```

**Nord-Kivu's postponement pool, which grew +30 last week, shrank by 31 this week** — the correction
that cost 0.01 on the death factor last run costs nothing now. Tshopo's grew by 61, on a tiny death
weight but a tenth of the pooled denominator.

Window-2 components, for traceability (`npi_summary.json`, as swabs / alerts / bodies):
**Ituri** 19 Dec 62/73/68; 20 Dec 61/76/66; 21 Dec 42/53/50; 22 Dec 58/81/73; 23 Dec 43/62/52;
24 Dec 49/66/58; 25 Dec 42/51/47. **Nord-Kivu** 19 Dec 65/74/74 (77 burials, 2 failures); 20 Dec
63/76/74; 21 Dec 88/109/94; 22 Dec 95/100/100 (*"93 of 100 … alerts were received"* — the larger, more
conservative denominator is used); 23 Dec 88/96/96 (140 burials, capped); 25 Dec 73/78/77.
**Haut-Uélé** 19 Dec 1/1/1; 20 Dec 2/3/3; 21 Dec 3/3/4; 22 Dec 4/8/7; 23 Dec 1/1/2; 24 Dec 4/5/5;
25 Dec 4/5/5. **Tshopo** 19 Dec **0/54, a published zero, kept**; 20 Dec **0/3**; 22 Dec 4/17 (*"between
three and 17 alerts"* — the larger denominator is used); 23 Dec **0/16**; 24 Dec 2/16.

| Province | pooled swabs | alerts (A, backlog-corrected) | ratio A | bodies reached (B) | ratio B | blended death weight |
|---|---|---|---|---|---|---|
| **Ituri** | 368 + 357 = **725** | 437 + 2 + 462 = **901** | **80.466 %** | 399 + 414 = **813** | **89.176 %** | 0.45633 |
| **Nord-Kivu** | 307 + 472 = **779** | 345 + 30 + 533 = **908** | **85.793 %** | 324 + 515 = **839** | **92.849 %** | 0.51513 |
| **Haut-Uélé** | 19 + 19 = **38** (A) / 24 + 19 = **43** (B) | **47** | **80.851 %** | **54** | **79.630 %** | 0.02242 |
| **Tshopo** | 3 + 6 = **9** | 37 + 106 + 61 = **204** | **4.412 %** | — (B ≡ A) | **4.412 %** | 0.00612 |

```
blended death-wtd A = 0.45633×0.80466 + 0.51513×0.85793 + 0.02242×0.80851 + 0.00612×0.04412 = 0.82754
blended death-wtd B = 0.45633×0.89176 + 0.51513×0.92849 + 0.02242×0.79630 + 0.00612×0.04412 = 0.90335
pooled-weighted A   = (725+779+38+9)/(901+908+47+204)   = 1 551/2 060 = 0.75291
pooled-weighted B   = (725+779+43+9)/(813+839+54+204)   = 1 556/1 910 = 0.81466
s_raw = mean of the four                                                = 0.82462   (prev 0.84209)
```

**Measured capture given an alert fell 1.7 points.** Three things pull it down and one pushes it up:
Ituri's branch A fell within-window from 84.2 % (13–18 Dec) to **77.3 %** (19–25 Dec) and its branch B
from 92.2 % to 86.2 %; **Haut-Uélé collapsed from 90.0 %/94.3 % to 80.9 %/79.6 %** on community
resistance at Watsa and Durba (22 December: 8 alerts, 4 burials, 4 swabs, *"four burial failures and
three swab failures"*); and Tshopo's denominator tripled. Against that, **Nord-Kivu's usable days held
at 85.8 % of received alerts and 92.8 % of bodies reached** with its backlog shrinking. Window-only
readings printed by the script: window 1 `s_raw` 0.8787, window 2 `s_raw` 0.7854.

#### 4.4 Capture–recapture bound — **measurable on three days, and the gap HALVES**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The community-engagement pillar published a
**death sub-count** of its community alerts on **four** days of this window
(`npi_summary.json` entry 24, `context_summary.json` entries 475 and 304):

* **20 December** — *"698 community alerts being notified including 285 deaths"*, against the burial
  pillar's **76** alerts and **61** swabs;
* **22 December** — *"722 community alerts being notified (including 185 deaths)"*, against **81** and **58**;
* **23 December** — *"746 community alerts being notified (including 370 deaths)"*, against **62** and **43**;
* **25 December** — *"318 community alerts being notified (including 49 deaths)"*, against **51** and **42**,
  on a reporting completeness of **six of Ituri's 28 health zones (21.4 %)**.

Chapman at maximal nesting gives `N̂ = min(B, demographic ceiling)`, with the ceiling Ituri ≈ 5.006 M in
2026 (4 392 200 in 2020 at ~2.2 %/yr) × DRC crude death rate 8.5/1 000/yr ÷ 365 = **116.6 all-cause
deaths/day**. `B` exceeds the ceiling on 20, 22 and 23 December, so those days are in the regime the
estimator was designed for. **25 December is not**: its `B` (49) is below the ceiling *and below the
burial pillar's own alert count* (51), which would make the capture ratio exceed 1 and the gap negative
(−0.034). That is an artefact of a day on which the community-engagement stream reported from 21 % of
the province's health zones, and it is **declined** under the same rule that declined 9 November in an
earlier run.

```
20 Dec:  observed 61/76 = 0.80263   capped 61/116.6 = 0.52325   gap 0.27938
22 Dec:  observed 58/81 = 0.71605   capped 58/116.6 = 0.49752   gap 0.21853
23 Dec:  observed 43/62 = 0.69355   capped 43/116.6 = 0.36885   gap 0.32470
POOLED:  observed 162/219 = 0.73973 capped 162/349.7 = 0.46321  gap 0.27652
         (last run's measured two-day gap was 0.44367)

margin = φ × gap × Ituri BLENDED death weight = 0.3419 × 0.27652 × 0.45633 = 0.04314
s = 0.82462 − 0.04314 = 0.78147
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs. The pooled
measurement is used because it is the estimator's natural form and all three kept days sit in regime.

**What this says.** Last week's bound rested on two days that disagreed by a factor of 1.7 and produced
a gap of 0.444; this week three days give 0.279, 0.219 and 0.325 — a **tight** set — and the pooled gap
is 0.277, **38 % smaller**. The reason is visible in the inputs: Ituri's community-engagement stream
notified 285, 185 and 370 deaths against burial-alert counts of 76, 81 and 62, i.e. the *ratio* of the
two registers is less extreme than on 14 December (201 against 43). Net of the raw decline in `s_raw`,
**`s` rises 0.769 → 0.781** — the first improvement in the death-side capture parameter in three runs,
and it is driven by a better-measured bound rather than by better field performance.

**Lower tail — the pre-declared pessimistic rule.** The 5th percentile of `s` is pinned to the
alternative reading in which **(a)** every dropped partial sub-count day is a genuine total (none this
window); **(b)** branch A's denominator is **fully** backlog-inclusive wherever the sitrep states the
carried-over pool separately (Ituri's end-of-day postponed pools added day by day, Nord-Kivu's received
+ carried on 19, 21, 23 and 25 December, Tshopo's 54+8 and 16+72), with window 1's strike days
re-included as alert-only; **(c)** branch B reverts to the **uncapped** rule; and **(d)** the
capture–recapture gap is taken at its largest single-day reading (23 December, 0.3247).

```
pessimistic blended A 0.58480 | blended B 0.85605 | pooled A 0.52363 | pooled B 0.76537
margin at the 23 Dec gap = 0.3419 × 0.32470 × 0.45633 = 0.05066
s_p05 (computed) = mean of the four − margin = 0.63181
computed absolute lower width = 0.78147 − 0.63181 = 0.150   (prev published width 0.162)
```

The declared narrowing floor (at most 25 % narrower per week absent an independent burial-completion
instrument) would allow 0.121; the computed width is 0.150, so the width is published **as computed**
and the floor does not bind. The width narrows only slightly, which is right: the bound is better
measured than last week (three concordant days instead of two discordant ones) but Nord-Kivu still
loses a day, Tshopo publishes almost nothing, and Ituri's community-engagement register covered 6–11 of
28 health zones.

→ **`s` ~ Beta(18.430, 5.154), mean 0.781, median 0.789 (90 % 0.631–0.904)**, against 0.769
(0.607–0.902) last run.

*This remains the single most influential judgement on the death side.* Script-printed alternatives:
**no capture–recapture margin** `s` = 0.825, death factor **1.22×**; **last run's measured gap 0.444**
0.755, **1.29×**; **branch B uncapped** 0.770, **1.27×**; **no backlog correction** 0.801, **1.24×**;
**pooled-window weights only** 0.799, **1.24×**; **cumulative weights only** 0.764, **1.28×**;
**excluding Tshopo altogether** 0.826, **1.22×**; **branch A alone** 0.828, **1.22×**; **branch B
alone** 0.903, **1.15×**; **the computed pessimistic reading** 0.632, **1.45×**; **held at last run's
0.769**, **1.27×**.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body) and
from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from
3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372)
remains the only measurement of it.

1. **Fifty-six reporting days (31 Oct – 25 Dec) have now passed with no re-absorption** (49 at the
   previous anchor). Ituri's published cumulative runs 4 159 → 4 170 → 4 182 → 4 193 → 4 203 → 4 206 →
   4 224 → **4 235**, every step equal to the day's itemised deaths off the unharmonised base **except
   24 December's +18 against 14 itemised** (§1.1).
2. **The exercise is no longer named** (§2.2), the 493 unattributed Ituri deaths were last reported on
   19 December, and ECDC of 23 December still describes the data generically as *"under continuous
   review and harmonisation"*.

```
Ituri gap rate            = 314 / 3 750 = 0.083733
Ituri share of national confirmed deaths at the anchor = 4 235 / 7 066 = 0.599349   (0.611618 last run)
1 − g = harm_real × 0.083733 × (0.599349 + e × 0.400651)
```

* **`P_HARM_REAL` = 0.70 — HELD.** Silence is evidence about whether the +314 deaths will ever be
  **published**, not about whether they **exist**; that distinction is why the silence is routed into
  `r_g` (§7) and not into `P_HARM_REAL`. *Against the harmonisation being real:* INSP reverted the next
  day in October; WHO, ECDC and Africa CDC do not carry the figure; the originating report's own
  provincial table gave 3 769 where its highlights gave 3 750, a 19-death internal inconsistency. The
  remaining 0.30 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 40.07 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9380, 90 % [0.9217, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93304**. End-point sensitivities: `g` = 1.000 (harmonisation spurious) → case factor
**1.80×**, death factor **1.20×**; `g` = 0.9163 (Ituri's rate applied nationally) → **1.90×** and
**1.28×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>) independently supports a pre-detection deficit,
recording that this outbreak *"had more cases at detection than the comparison outbreaks did"*. The base
deficit is **fixed**, so it is diluted arithmetically by the growth of the cumulative:
`1 − 134.64/7 066 = 0.98095`.

#### NAMED CHANGE 2 — the Kisanga island cluster

INSP's sitrep **n°227** (reporting day 27 December, published 28 December, inside the cutoff) records in
its points-of-entry section that *"the confirmation of Ebola on Kisanga island in Kisangani, after more
than 30 community deaths, was announced on 26 December by the provincial Minister of Health, without any
number of cases being communicated"*, and situates Kisanga 1 / Saint-Pierre in the Makiso-Kisangani
health zone; **Tshopo's provincial table records no new confirmed case**, leaving the province at
125 / 41. The same report gives **46 of Tshopo's 64 community deaths (71.9 %)** as having had a safe and
dignified burial. The cluster's deaths occurred **before** the anchor and are **not** in the confirmed
count, so they belong in this estimand.

They are routed through **κ**, not through `s`, deliberately: Tshopo carries 0.58 % of the national
confirmed-death stock, so the death-weighted branches of §4.3 are structurally blind to a province whose
ascertainment has collapsed — weighting by *confirmed* deaths under-weights exactly the places where
confirmation fails. The named parameters are:

```
KISANGA_DEATHS      = 36     ("more than 30"; 64 is the province-wide community-death stock on 27 Dec)
KISANGA_NEVER_CONF  = 0.60   share never laboratory-confirmed
κ deficit = 134.64 + 36 × 0.60 = 156.24
κ = 1 − 156.24/7 066 = 0.97789
```

`KISANGA_NEVER_CONF = 0.60` rests on Tshopo's own measured performance in this window: **6 post-mortem
swabs on 106 burial alerts**, *"only five of 14 post-mortem swabs carried out … because of family
refusals"* (22 Dec), a documented **forced burial without a safe and dignified burial** for case 125 at
Kabondo, and the fact that the bodies were buried before the cluster was recognised. The remaining 0.40
is the share an active investigation may still confirm retrospectively — which is **late reporting**, the
other task.

→ **κ ~ N(0.978, 0.028) truncated [0.86, 1.0]** (0.980 last run). The sd of 0.028 (≈ ±198 deaths at this
stock) comfortably spans the 30–64 × 0.25–0.90 range of the cluster parameters. Sensitivities printed:
**without the Kisanga term** the death factor is 1.26× and the case factor 1.87×; **at 64 deaths × 0.75**
they are 1.26× and 1.88× — the term is directionally right but numerically small, and its main value is
that it is now on the record (§10.3).

### 4.7 Arithmetic (medians)

```
R        = ρ·a/((1−ρ)·s) = (0.621285 × 0.969935)/(0.378715 × 0.781470) = 0.602608/0.295940 = 2.036145
q_field  = κ · (a + s·R)/(1 + R) = 0.977889 × (0.969935 + 0.781470 × 2.036145)/3.036145
         = 0.977889 × 2.561167/3.036145 = 0.977889 × 0.843591 = 0.824892
q_gap    = g · q_field = 0.933041 × 0.824892 = 0.769657   (MC median 0.7800)
```

→ **q_gap (current death gap) = MC median 0.780 (90 % 0.660–0.877)**, i.e. a current-gap death factor of
**1.28×**, against 0.773 / 1.29× last run. Of the five inputs, `s` **+0.012** carries most of the
movement, κ **−0.002** and `g` a touch higher at the median draw because Ituri's death share fell;
ρ and `a` are unchanged.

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
**N(1.11, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 50.5 % CFR has
to be explained by missed mild cases, so a **higher λ pushes case underreporting down**.

*This week the signals are coherent rather than offsetting, and they point at ascertainment:*
* the **incremental CFR rose 56.74 → 61.15 %** (+4.4 pts) — the apparent severity signal;
* **post-mortem-only confirmations rose 36.52 → 38.85 %**, an outbreak record — worse case-finding,
  which on its own pushes the apparent CFR **up**, and is sufficient to explain the move;
* **in-facility resolved lethality fell 43.03 → 41.70 %** — the measure that would rise if the *disease*
  had become more lethal moved the other way;
* the **cumulative resolved-outcome CFR is 64.17 % against 64.06 %**, unmoved for an **eleventh** week.

λ therefore stays at the centre of its band. λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 →
1.11 → 1.10 → 1.12 → 1.10 → 1.11 → 1.10 → 1.11 → 1.11 → **1.11**.

→ **CFR_true = 0.328 × 1.11 = 0.36408** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36408/0.51013 = 0.71370**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here. (0.71846 last run — the apparent CFR's rise costs the case side 0.005 on
the ratio.)

→ **p_cfr = q_gap × p/q**, MC median **0.551** (90 % 0.402–0.733; 0.549 last run). The `p/q` ratio itself
has MC median **0.712** (90 % 0.541–0.918).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.069, 3.706), mean 0.453, median 0.448 (90 % 0.168–0.756)**, the net of four named movements off
last run's 0.475:

```
strand 2 = 0.475  −0.010 (testing)  −0.002 (cascade)  −0.004 (community)  −0.006 (periphery)
         = 0.453
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.168.

Movement rates are the previous run's own implied rates, applied symmetrically: contact follow-up
≈ 0.0019 per point, investigation ≈ 0.0007/pt, transfer ≈ 0.0007/pt, validation ≈ 0.0008/pt, alert
volume ≈ 0.0002 per % change.

**(−0.010) Testing: both legs moved together in the UNFAVOURABLE direction — the mirror image of last week.**

| Indicator | Anchor period 19–25 Dec | Previous window 13–18 Dec | Direction |
|---|---|---|---|
| **National samples analysed per day** | **520.4** (2 602 over 5 usable days, reconstructed §2.1) | 565.3 | **−7.9 %** |
| **National test positivity** | **313/2 602 = 12.03 %** | 10.50 % | **+1.53 pt** |

The rule applies ±0.015 when both legs move together; **tempered to −0.010** because **20 and
21 December publish no provincial analysed counts at all**, the window spans Christmas, Haut-Uélé
reported from only **3 of its 13 laboratories (23.1 %) on every single day**, Bas-Uélé declared **13 of
26 samples non-conforming** on 21 December (*"seven haemolysed and six of insufficient volume"*) and
6 of 20 haemolysed on 25 December, Tshopo sampled **10 of 35 suspects (29 %)** on 22 December, and North
Kivu carried **26 then 38 samples unanalysed** on 23 and 24 December. The pillar names *"an insufficiency
of RadiOne analysers, the warming of the laboratory rooms and the absence of freezers and
refrigerators"* and *"the increase of invalid results caused by exceeding the sample conservation
delays"* among its major challenges.

**(−0.002) The alert cascade: contact follow-up recovers, but the investigation and transfer gaps widen again.**

| Indicator | Anchor period (7 d) | Previous window | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled)** | 36 500 = **5 214.3/day** | 5 040.0/day | better, **+3.5 %** |
| **Alert verification** | **100 % on all seven days** | 100 % on all six | unchanged |
| **Validated as suspected cases** | 3 086/36 500 = **8.45 %** | 9.78 % | worse, −1.33 pt |
| **Investigated ÷ validated** | 2 384/3 086 = **77.25 %** | 82.99 % | **worse, −5.74 pt** |
| **Transferred ÷ validated** | 1 461/3 086 = **47.34 %** | 52.93 % | **worse, −5.59 pt** |
| **Contact follow-up (INSP, pooled)** | 139 327/175 588 = **79.35 %** | 75.62 % | **better, +3.73 pt** |

The **contact-follow-up recovery** is the dominant credit and it is real: the daily rates run 78.9 %
(19 Dec), 77.4 %, 78.6 %, 80.9 %, 78.9 %, 80.2 %, 84.5 % (25 Dec), against 73.5–77.8 % at the end of
last week, and **Beni rose from 32–43 % to 55 %, 53 %, 56 %, 61 %, 62 %, 63 %**. It is credited at the
**perimeter-consistent +3.49 pt** (79.11 % excluding 25 December) rather than +3.73, because
**25 December's national figure excludes North Kivu entirely** — INSP itself presents it as covering
*"the three provinces having transmitted their data"* and gives 83.4 % at constant perimeter. The
denominator also swung from 25 986 to 31 038 and back to 7 698 across seven days, Ituri's 22 December
data dropped **six health zones carrying 2 485 contacts** (and Bunia, which notified six new cases that
day), and zones such as **Vuhovi (9–15 %), Mutwanga (47–67 %), Kayna (0 of 12) and Kibirizi (0 of 25)**
remain near zero. The **investigation gap widened for a second week** (84.8 % → 82.99 % → 77.25 %) and
the transfer ratio fell 5.6 points: on 24 December only **403 of 585** validated suspects were
investigated (68.9 %) and 238 transferred, with **87 % of Tshopo's validated alerts not isolated**.
Arithmetic: +0.0066 (follow-up) − 0.0040 (investigation) − 0.0039 (transfer) − 0.0011 (validation)
+ 0.0007 (alert volume) = **−0.0017 → −0.002**.

**(−0.004) The community stream deteriorated on the signal that is specifically about case-finding.**

* **Post-mortem-only confirmations rose 36.52 → 38.85 %** (+2.33 pt) — the highest reading of the
  outbreak. Nearly two in five of the window's confirmations were of someone never found alive. At the
  previous run's tempered rate (~0.0019/pt) that alone is −0.0044.
* The INSP community share of confirmed deaths is **flat** (64.68 → 64.50 %), so it contributes nothing.
* **Tshopo's transmission resumed through three confirmed COMMUNITY deaths** at Kabondo (Gloria health
  area) on 22 December — a focus detected only at death — and Haut-Uélé's 27 December re-importation
  from Beni was likewise *"a patient who had died"*.
* Partly offset: **26 consecutive days with no newly affected health zone**; **Nord-Ubangi passed the
  42-day threshold** on 23 December, joining Sud-Ubangi (94 days) and Bas-Uélé (77 days); six of eight
  provinces notified no case on 25 December.

**(−0.006) The periphery: an entire uncounted cluster, a collapsed burial pillar and continuing strikes.**

*Debits:*
* **Kisanga island, Kisangani (Tshopo)** — Ebola confirmed *"after more than 30 community deaths"*,
  announced 26 December, *"without any number of cases being communicated"*, and **no new confirmed case
  in the province's table**. INSP had already flagged *"community resistance (island of Kisanga)"* on
  21 December and held a community dialogue there on 23 December and a meeting with the Enya notables on
  24 December. This is the clearest direct evidence in the whole series of a cluster that was never
  ascertained while it was happening.
* **Tshopo's burial pillar is now fully collapsed**: 54 alerts and **no swab at all** on 19 December
  (*"the inaccessibility of the bodies and the refusal of the families"*); no burial and no swab on
  20 December; 16 alerts, no burial, no swab and 15 postponements on 23 December; 16 received plus
  72 carried over, **one burial, two swabs, 18 failures and 69 postponements** on 24 December; and —
  just past the anchor — 10 alerts plus 80 carried over with **no burial, no swab, 17 failures and
  73 postponements** on 26 December. A **forced burial without a safe and dignified burial** is
  documented for case 125 at Kabondo.
* **INSP itself names the mechanism.** Among the surveillance pillar's major challenges on 24 December:
  *"the low reporting of community alerts and of deaths linked to community resistance … the low
  performance of post-mortem swabs on bodies (requiring a decision of authority on systematic swabbing
  within 24 hours)"*; and on 25 December *"the insufficiency of detection and of exhaustive contact
  follow-up — contacts never seen or not followed in North Kivu, Ituri and Bas-Uele"*.
* **Haut-Uélé deteriorated**: burial capture fell to 19 swabs on 26 alerts, with *"four burial failures
  and three swab failures (two swabs and three burials failing at Watsa because of community
  resistance…)"* on 22 December and a failure *"because of community resistance at Durba"* on
  25 December; **Watsa's never-seen contacts rose from 34 to 98**; **96 of Rungu's 131 contacts remain
  displaced** by armed exactions; point-of-entry completeness fell to **5 of 17 (29 %)** on
  25 December; and the province's vaccine stock was exhausted.
* **Reporting completeness at the epicentre fell**: Ituri's community-engagement reporting covered
  **9 of 28 health zones (32 %)** on 21 December, 11 of 28 on 22–23 December and **6 of 28 (21.4 %)** on
  25 December; on 21 December *"none of the 66 infodemic items and none of the 22 incidents"* were
  resolved within 48 hours.
* **Bas-Uélé**: *"no health zone reaching 50 %"* of expected alerts, repeatedly; only 3 of 13 health
  zones transmitting community-engagement reports.
* **North Kivu**: **four bodies left unsecured at Musienene** (22 December); deficits in body bags, PPE
  and waterproof clothing *"flagged as major alerts"*; the Beni general referral hospital morgue
  decongested with **36 bodies carried over**; point-of-entry completeness 69.6 %; the strike of the
  points of control named again on 20–21 December; **high-risk exposures among staff at Kalunguta and
  Beni** (27 December).
* **Tshopo again**: *"aggressions against response actors, the staff strike, delays in payment and the
  low reporting of community feedback"* weighing on acceptance (24 December).

*Credits that roughly halve the debit:*
* **North Kivu's burial backlog SHRANK 108 → 77** over the window after growing +30 last week, and the
  province cleared 140 burials on 23 December.
* **Beni's contact follow-up recovered from 32–43 % to 55–63 %** and the province's rate reaches
  94–95 % once Beni, Mutwanga and Vuhovi are excluded.
* **Vaccination intensified at the epicentre**: North Kivu vaccinated 188 → 186 → 549 → 612 → 704 →
  243 people a day, reaching 12 937 cumulative of 14 500 doses received, with high-risk contacts
  99.6 % concentrated at Beni — though **no vaccination activity at all on 25 December**, the pillar
  citing *"a rupture of financing and of supply"*.
* **Tshopo's points of control at 26 of 26 (100 %)** and Ituri's near-complete.
* **Three provinces now past 42 days** without a confirmed case.

**Tempered to −0.006** (rather than ≈ −0.012 on the debit list alone) because the Kisanga cluster is
**also** carried on the death side through κ (§4.6) and reaches `p` through the identity — a declared
partial overlap, counted once and a half rather than twice.

**External ascertainment anchors.** Web checks on 2026-12-29 again found **no newer outbreak-specific
ascertainment estimate**; the anchor set is unchanged and one week older.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day.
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
  confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516 reported
  suspected cases; the method is explicitly a back-calculation from reported deaths *"assumed to be more
  completely captured than cases"* — the same asymmetry this forecast estimates directly.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×** reported
  cases (90 % CrI), on a different estimand (§10.10).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>
* **ECDC, 23 December 2026** — qualitative only: *"it is likely that the outbreak in DRC is larger than
  currently reported"*, attributed to *"gaps in epidemiological information and limited follow-up of
  contacts"*. The newest statement of direction; consistent with this forecast.
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23>

All the quantitative anchors are older than the anchor date and all sit at or below this prior, so they
keep the **lower tail** wide rather than shifting the centre. Ascertainment improves as a response
matures and improves last at the periphery (Dalziel 2018), and between 22 May and 25 December the
confirmed count rose roughly hundredfold and the laboratory network reached 30 sites.

*Other external anchors for the LEVEL (all population-level, background only):* CDC MMWR 75(35),
10 September 2026 (*"an average of 10.6 contacts were identified per confirmed case"* against a target
≥ 20; only **15–20 %** of newly confirmed cases previously identified as known contacts,
<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>); CDC MMWR 75(37), 24 September 2026 (more cases
at detection than the comparator outbreaks, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>);
Nishiura H, et al., New Microbes and New Infections, 7 July 2026, for **this** outbreak (*"the actual
incidence is substantially greater than reported count"*,
<https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>); Polonsky JA, et al., EID 2021;27(12):3063–72
(contact tracing identified 99 % of case-patients with any contacts but only **48–49 %** of those with
infected contacts); Gignoux E, et al., EID 2015;21(12):2265–7 (Montserrado 2014 capture–recapture
reporting ≈ **0.26**, <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>); Dalziel BD, et al., PLoS
Negl Trop Dis 2018;12(1):e0006161 (0.27–0.68 in October 2014 rising to **≥ 0.83** by 30 March 2015);
Meltzer MI, et al., MMWR Suppl 2014;63(3):1–14 (bed-occupancy correction factor **2.5**); IRC, June 2026
(*"four out of five contacts are not being traced"*,
<https://www.rescue.org/eu/press-release/irc-warns-drc-ebola-outbreak-likely-far-larger-official-figures-suggest>).

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

→ **p_gap (current case gap) = MC median 0.506 (90 % 0.344–0.667)**, a current-gap case factor of
**1.98×** (1.95× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — HELD at 0.040.** `β_cases ~ Beta(1.158, 27.793), mean 0.040, median 0.030
(90 % 0.003–0.111)`.

*Stock–flow calibration.* The declared rule is **−0.005 per further exactly-reconciling window, floored
at 0.025**, suspended while the Ituri/Tshopo reconciliation is open. **The case side DOES reconcile
exactly this week** (435 = 435 = 132 + 295 + 4 + 4, §1.1), so the rule's own precondition is met for the
first time since 12 December. The **suspension nevertheless stands**, on four grounds that are recorded
rather than asserted: the reconciliation has not been declared **closed** — it has gone **quiet** (§2.2),
which is not the same thing; the **death** side carries a new **+4** residual in Ituri on 24 December;
the provincial cumulative sums are still one short of the national on each metric from 13 December; and
ECDC of 23 December again describes the data as *"under continuous review and harmonisation"*. The
Kisanga island cluster is independent evidence that stock exists outside the national database.
Sensitivity printed by the script: at β = 0 the case factor is **1.95×**; at β = 0.035 (the rule applied
anyway) it is **1.89×** against the published 1.90×.

**Deaths — the structured credit is kept and its recovery rate decays at the FULL declared rate.** The
missing death stock is split:

```
D_true             = D_pub / q_gap                          (7 066 / 0.7800 → ≈ 9 058 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                      (≈ 507 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket    (≈ 1 485 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.390, 7.689), mean 0.306, median 0.294 (90 % 0.11–0.54)` — DECAYED at the FULL rate
  from 0.36.** The declared rules are: decay `r_g ← max(0.85 × r_g_prev, 0.30)` under continued
  non-absorption **with no sign of the exercise**; half-rate decay when the exercise is **stalled but
  live**; reversal at the same rate when it re-opens. This week the exercise is named on **none** of the
  seven days (§2.2) after being named on thirteen of the previous fourteen, and the 493 unattributed
  deaths were last reported on 19 December, so the **silence** branch applies:
  `0.36 × 0.85 = 0.306` (above the 0.30 floor). The rationale is a hazard reading: the probability that
  the pending stock is ever republished nationally falls the longer the validating meeting is deferred,
  and faster once the exercise stops being mentioned at all. **This is the exact boundary with the
  late-reporting task**: everything `r_g` credits back is pending for that task, everything it leaves is
  permanent here. The counter-evidence (ECDC's generic "under continuous review" line, and the
  unexplained +4 Ituri step) is carried as a printed sensitivity: at the **half rate** (`r_g` = 0.333)
  the death factor is unchanged at **1.26×** to two decimals, so this judgement does not move the
  published number.
* **`r_other = β_cases`** — the rest of the death gap (field capture, κ including the Kisanga cluster)
  recovers only at the ordinary low rate.

This yields an **effective death backfill credit of median 0.079 (90 % 0.009–0.184)**, against 0.087 last
run. Script-printed end points: with **no credit at all** (`r_g` = 0) the death factor is **1.29×**; at
last run's `r_g` = 0.36 it is **1.26×**; with **full recovery** (`r_g` = 1) it is **1.20×**.

**Why the asymmetry is justified.** The 29 October harmonisation added **no cases** (Ituri's case count
moved 7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side
is therefore purely inferential — it raises the estimated true death total and hence, at a fixed true
CFR, the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.526      (p_gap 0.506 + β_cases credit)
q_DRC  MC median 0.800      (q_gap 0.780 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.526** (0.402–0.648) | 0.366–0.682 | **1.90×** (1.54–2.49 / 1.47–2.73) |
| **deaths** | **0.800** (0.712–0.870) | 0.683–0.888 | **1.25×** (1.15–1.40 / 1.13–1.46) |

Equivalently `underreporting_rate` medians **0.474** (cases, 80 % 0.352–0.598) and **0.200** (deaths,
80 % 0.130–0.288).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **26 631** (90 % 20 525–38 247) ⇒ ≈ **12 630 cases never captured**;
true deaths ≈ **8 829** (90 % 7 960–10 340) ⇒ ≈ **1 763 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **33.5 %** (MC median, 90 % 23.6–42.9 %), close
to the benchmark 32.8 % × 1.11 = 36.4 % by construction of the identity (the shortfall is the asymmetric
backfill credit, which adds relatively more to the death numerator than to the case one) — while the
*observed* confirmed CFR of 50.5 % is fully explained by ~47 % of cases and ~20 % of deaths never being
captured.

**Why cases and deaths differ.** Deaths are ascertained **1.52× better than cases** (1.49× last run)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with
a post-mortem swab — that operates even when the person never sought care. Over the usable days of the
pooled thirteen-day window Nord-Kivu swabbed 779 of the 839 bodies its teams reached (**92.8 %**) and
Ituri 725 of 813 (**89.2 %**); Nord-Kivu swabbed **85.8 % of every death ALERT it received** and Ituri
**80.5 %**. A corpse that a burial team reaches in a monitored health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 8.5 % of alerts were validated as suspected cases, only 77.3 % of those were
investigated and only 47.3 % were transferred** to a transit or treatment centre; **contact follow-up
ran at 79.1–79.4 % against a 95 % operational threshold**, with Vuhovi at 9–15 %, Mutwanga at 47–67 %
and Kayna and Kibirizi seeing none of their contacts at all; **87 % of Tshopo's validated alerts were
not isolated**; national test positivity was **12.0 % on ~520 samples/day**, up 1.5 points on a
throughput 8 % lower; an **entire cluster of more than 30 community deaths on Kisanga island was
confirmed as Ebola only after the fact, with no case count communicated**; and — most directly —
**38.9 % of the period's confirmations were of people confirmed only after they had died**, the highest
share of the outbreak. Mild and moderate illness is invisible to that funnel. Independently, CDC's MMWR
and its CFA scenario assessment both record that only **15–20 % of newly confirmed cases had been
previously identified as contacts**, and WHO that **70–80 % of new cases come from outside contact
lists**.

The ratio widened from 1.49× to 1.52× because the two sides moved in opposite directions: the death side
**gained** from a better-measured capture–recapture bound (gap 0.444 → 0.277) and a shrinking North Kivu
burial backlog, while the case side **lost** on testing, the investigation and transfer gaps, a record
post-mortem-only share and the periphery.

---

## 9. What changed since the 2026-12-22 prior, and why

| Item | 2026-12-22 | 2026-12-29 | Why |
|---|---|---|---|
| Anchor | 2026-12-18, 13 566 / 6 800, crude CFR 50.125 % | **2026-12-25, 14 001 / 7 066, crude CFR 50.468 %** | the series advanced seven days; **2026-12-26 and -27 are blank on both metrics**, so the anchor is the 25th |
| Window quality | 6 days; a 1-case / 1-death residual traced to 13 Dec | **7 days; the CASE side reconciles exactly; a +4 DEATH residual isolated to Ituri on 24 Dec** | β_cases' rule precondition is met on cases but the suspension still stands (§7) |
| **External corroboration** | ECDC 17 Dec matched the 15 Dec row and Ituri's line | **ECDC 23 Dec matches the 21 Dec row AND all four provincial lines to the unit; its 78.6 % contact follow-up equals INSP's 21 Dec figure** | a third consecutive independent check; it also resolves the unexplained Haut-Uélé +1 death |
| **The 29 Oct Ituri harmonisation** | 49 days; exercise named on 5 of 6 days; "live but STALLED" | **56 days; named on NONE of the 7 days; 493 unattributed deaths last reported 19 Dec → SILENT** | `P_HARM_REAL` **held at 0.70**, `r_g` **0.36 → 0.306** on the FULL 15 %/week decay |
| Incidence | 356 over 6 d = 59.33/d; deaths 33.67/d | **435 over 7 d = 62.14/d (+4.7 %)**; deaths **38.00/d (+12.9 %)** | both up |
| **Incremental CFR** | 56.7 % | **61.1 %** (N Kivu 62.7, Ituri 57.6) | **+4.4 pts** |
| **Post-mortem-only confirmations** | 36.52 % | **38.85 %** | **+2.33 pt — the highest of the outbreak** |
| **Community share of deaths** | 64.68 % | **64.50 %** | flat; daily sd 0.091 → 0.052 |
| In-facility resolved lethality | 43.0 % | **41.7 %** | −1.3 pt; the cumulative resolved-outcome CFR is flat at 64.2 % for an **eleventh** week |
| Geography | 69 of 178 HZ, unchanged 19 days | **69 of 178 HZ, unchanged 26 days; Nord-Ubangi passes 42 days (3rd cleared province)** | transmission chains still closing |
| **ρ** | 0.621 (sd 0.060) | **0.621 (sd 0.060)** | window flow 64.68 → 64.50 %; sd held despite the window's own sd falling to 0.052 |
| **`s` raw** | 0.842 | **0.825** | Ituri's branch A 84.2 → 77.3 % within-window; Haut-Uélé 90.0 → 80.9 %; Tshopo's denominator tripled; Nord-Kivu held |
| **Backlog correction** | +30 Nord-Kivu, +2 Ituri | **0 Nord-Kivu (108 → 77), 0 Ituri (10 → 9), +61 Tshopo (8 → 69)** | the precondition that failed last week has reversed in Nord-Kivu |
| **NAMED CHANGE 1** | backlog growth added to branch A | **backlog-clearance CAP on branch B** | North Kivu buried 140 bodies on 23 Dec against 96 alerts received, after swabbing 95 and postponing 98 on the 22nd — the uncapped rule double-counts them |
| **NAMED CHANGE 2** | — | **the Kisanga island cluster enters κ**: 36 deaths × 0.60 never confirmed | >30 community deaths confirmed as Ebola only on 26 Dec, with no case count and no new confirmed case in Tshopo's table |
| **Capture–recapture margin** | 2 days, gaps 0.323 and 0.558 (disagreeing by 1.7×), pooled gap 0.4437, margin 0.0732 | **3 in-regime days (20, 22, 23 Dec), gaps 0.279 / 0.219 / 0.325 — concordant; pooled gap 0.2765, margin 0.0431**; 25 Dec declined (B below both the ceiling and the alert count, on 21.4 % zonal reporting) | the stream published four days instead of two, and the Ituri alert register is no longer shrinking against it |
| **`s` published** | 0.769 (0.607–0.902) | **0.781 (0.631–0.904)**, pool rolled to 13–25 Dec | raw −0.017 more than offset by the halved bound +0.029 |
| **`s` lower width** | 0.162 (computed, widened) | **0.150 — computed, narrows 7 %; the 25 % floor does not bind** | three concordant bound days instead of two discordant ones |
| Usable province-days | 20 of 28 | **25 of 28, and the missing days are NOT the worst ones** | the strike that removed Nord-Kivu's two worst days has lifted |
| **`g`** | median 0.9373, 90 % [0.9216, 1.000] | **median 0.9380, 90 % [0.9217, 1.000]** | `P_HARM_REAL` held; Ituri's death share 61.16 → 59.93 % |
| κ | 0.980 | **0.978** | a fixed 134.6-death deficit diluted by D 6 800 → 7 066, **plus 21.6 Kisanga deaths** |
| **λ** | 1.11 — held on offsetting signals | **1.11 — HELD, and this week the signals are COHERENT** | the apparent CFR rose while in-facility lethality fell and case-finding worsened: an ascertainment signature, not a severity one |
| Delay-adjusted CFR | 0.50675 | **0.51013** | crude CFR +0.34 pt; effective denominator 98.93 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.475 (0.190–0.768) | **0.453 (0.168–0.756)** | **−0.010** testing (throughput **−7.9 %**, positivity **+1.53 pt**, both legs adverse, tempered for two missing days and Christmas); **−0.002** cascade (contact follow-up **75.62 → 79.35 %**, credited at the perimeter-consistent +3.49 pt, against the investigation ratio **82.99 → 77.25 %**, transfers **52.93 → 47.34 %** and validation −1.33 pt); **−0.004** community (post-mortem-only **36.5 → 38.9 %**, an outbreak record; Tshopo's resumption detected through three community deaths); **−0.006** periphery (Kisanga island, Tshopo's collapsed burial pillar, Haut-Uélé's resistance-driven failures, Ituri's 21.4 % community-engagement reporting — halved against Nord-Kivu's shrinking backlog, Beni's recovering follow-up and the vaccination scale-up) |
| Backfill credit | β_cases 0.040; death effective 0.100 → 0.087; `r_g` 0.36 | **β_cases HELD at 0.040; death effective 0.079; `r_g` 0.306** | the exercise went silent; the full decay applies |
| **cases factor** | 1.87 (90 % 1.45–2.65) | **1.90 (90 % 1.47–2.73)** | current-gap factor 1.95 → **1.98×**: strand 2 −0.022 and a 0.005 worse `p/q` from the higher apparent CFR, partly offset by a better `q_gap` |
| **deaths factor** | 1.26 (90 % 1.13–1.49) | **1.25 (90 % 1.13–1.46)** | current-gap factor 1.29 → **1.28×** on the halved capture–recapture bound, partly given back by the smaller backfill credit and the Kisanga κ term; the interval narrows on the upper side as `s`'s width narrows |
| death:case ascertainment ratio | 1.49× | **1.52×** | the two sides moved in opposite directions |

**How the prior compared with what was observed, and what changed as a result.** The 2026-12-22 run is
not scoreable against a realised outcome — no ascertainment survey or capture–recapture line list exists
for this outbreak — so it can only be checked against the mechanisms it named. Six of its calls can be
assessed:

* Its **uncertainty #1** said the capture–recapture re-measurement *"rests on two days"* whose gaps
  *"disagree by a factor of 1.7"*, that 14 December was *"partly a reporting artefact of a thin day"*,
  and that *"if the carried gap were right, the death factor would be 1.21× rather than the published
  1.26×"*. **The stream published four days this week and the three in-regime ones are concordant
  (0.279, 0.219, 0.325)**, giving a pooled gap of 0.277 — between the carried 0.078 and last week's
  0.444, and closer to the middle of the range the prior flagged. The prior's own diagnosis was right
  and its published value was, as it said by design, at the pessimistic end.
* Its **uncertainty #2** said *"the dropped days are non-random for the first time"* — Nord-Kivu's two
  strike days — and that this biased `s` **up**. **The strike lifted, 25 of 28 province-days are usable
  and the missing day (Nord-Kivu 24 December) sits between two ordinary days**, so the bias it named has
  gone, and `s_raw` fell anyway (0.842 → 0.825), which is consistent with the prior's reading that the
  strike-day exclusion had been flattering.
* Its **uncertainty #3** called the backlog-growth correction *"a new, mid-series methodological
  choice"* resting on a pool that *"does not balance"*. **Nord-Kivu's pool reversed from +30 to −31**,
  so the correction costs nothing this week; the choice is retained unchanged and now has a week in
  which it is inert, which is the right test of it.
* Its **§7 note** that *"if a future sitrep absorbs them, `g` and `r_g` resolve at once"*. **Nothing was
  absorbed; the exercise stopped being mentioned entirely.** The declared silence branch was therefore
  applied for the first time since the rule was written, and the counter-evidence (ECDC's boilerplate,
  the +4 Ituri step) is carried as a printed sensitivity that moves nothing.
* Its **uncertainty #11** said λ was *"held through a week in which the signals disagreed"* and that the
  decisive test was whether the apparent CFR moved with or against case-finding. **This week they moved
  together** (apparent CFR +4.4 pt with post-mortem-only confirmations at an outbreak record and
  in-facility lethality falling), which is the ascertainment signature, so λ is held again — this time
  on agreeing rather than offsetting evidence.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true**, and still asserted in the script.

Net direction of travel: **the death side improved slightly and the case side worsened.** The first
well-measured capture–recapture bound of the series and a shrinking Nord-Kivu burial backlog lifted `s`,
while the Ituri/Tshopo harmonisation went silent and a previously invisible cluster of community deaths
surfaced at Kisanga island. On the case side, testing throughput fell while positivity rose, the
investigation and transfer gaps widened for a second week, and nearly two in five confirmations were of
people found only after death — against a genuine recovery in contact follow-up from the strike shock.

---

## 10. Main uncertainties

1. **The capture–recapture bound now rests on three concordant days, but the estimator's ceiling is
   unchanged and unvalidated.** `N̂ = 116.6 deaths/day` is **every** death in Ituri, not every death that
   needs an Ebola swab, so the raw conditioning gap is a maximal bound; φ = 0.3419 tempers it, and φ
   itself was calibrated on a different week's data in October. The product φ × gap = 0.095 is the single
   least externally validated number in the death-side chain. Printed alternatives: `s` = 0.825 with no
   margin (death factor 1.22×), 0.755 at last week's gap (1.29×).
2. **The 25 December capture–recapture day is declined, and declining it raises `s`.** Its `B` (49
   community-notified deaths) is below both the ceiling and the burial pillar's own alert count (51),
   which is arithmetically impossible for a nesting estimator and reflects a day on which Ituri's
   community-engagement stream reported from **6 of 28 health zones**. Including it (as a zero gap)
   would lower the pooled gap further and raise `s` again, so the declared handling is the conservative
   one — but it is a judgement about which days are artefacts, made after seeing them.
3. **NAMED CHANGE 1 (the branch-B cap) raises `s`, and it was introduced in a week in which it helps.**
   The mechanism is real and specific — North Kivu swabbed 95 bodies while postponing 98 burials on
   22 December and then buried 140 on the 23rd — but a reader should know the uncapped reading is
   printed and gives `s` = 0.770 and a death factor of 1.27× against the published 1.25×. The rule is
   declared for future runs and will be applied whether it helps or hurts.
4. **NAMED CHANGE 2 (Kisanga) is quantitatively small and judgementally large.** ">more than 30 community
   deaths" is the only number INSP gives; 36 × 0.60 ≈ 22 deaths is 0.3 % of the stock, and the printed
   sensitivities (no term; 64 × 0.75) move the published factors by at most 0.01. Its importance is as a
   **named instance of the structural blind spot** the death-weighted brackets have: Tshopo carries
   0.58 % of confirmed deaths and therefore almost no weight in `s`, yet it is where ascertainment has
   collapsed. If several such pockets exist in provinces with small confirmed counts, the death factor is
   understated and no instrument in this forecast would detect it.
5. **The external instruments corroborate the counts, not the mechanisms.** ECDC's 23 December page
   confirms 13 759 / 6 917 and all four provincial lines to the unit and reproduces INSP's
   contact-follow-up figure, which means it is reading the same national source rather than measuring
   independently. There is still no WHO external situation report 26 or 28, so there is no independent
   check on burial completion, community-death share or the alert cascade, and the WHO leg of ρ is six
   weeks stale.
6. **The +4 Ituri death residual of 24 December is unexplained.** Four deaths entered Ituri's cumulative
   without a date, a health zone or a community/CTE attribution. It is 1.5 % of the window's deaths and
   changes nothing numerically, but it is the only sign of life from a reconciliation that otherwise went
   silent, and it cuts both ways: it is either slow backfill (which would argue for a *higher* `r_g`) or
   a data error (which would argue for nothing).
7. **The national testing figures are a reconstruction, and this week a thin one.** Sitreps n°219–225
   publish no national "samples analysed / positives" line, and **two of the seven days publish no
   provincial analysed counts at all**, so the −7.9 % throughput move rests on five days spanning
   Christmas. The positivity leg uses the same denominator, so the two legs are **not independent**, and
   this is the weakest of the four strand-2 components even though it carries the largest single debit.
8. **The contact-follow-up recovery is measured on a moving perimeter.** The national denominator ran
   25 986 → 27 561 → 30 712 → 26 443 → 31 038 → 26 150 → **7 698**, the last because North Kivu
   transmitted nothing; Ituri's 22 December data dropped six health zones carrying 2 485 contacts and
   Bunia on a day Bunia notified six new cases. The credit is therefore taken at the perimeter-consistent
   +3.49 pt rather than +3.73, but the split between a real recovery and a composition effect is a
   judgement, not a measurement.
9. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions. At
   λ = 1.00 the case factor is **2.00**, at 1.10 **1.89**, at 1.25 **1.75**.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV population-immunity survey exists for the present outbreak** and no
    BDBV-specific asymptomatic fraction exists in the literature, so it is not assessable and is
    deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2× *infection* multiplier is
    not comparable with the case multiplier here.
11. **λ is held for a third week, now on agreeing signals — but the agreement could be coincidence.**
    The incremental CFR rose 4.4 points in a window whose provincial composition also swung sharply
    (Nord-Kivu's incremental CFR 53.5 → 62.7 % while Ituri's fell 64.8 → 57.6 %, and Nord-Kivu's share of
    the window's deaths rose to 69.6 %). A composition effect of that size can produce the same national
    movement with no change in either ascertainment or severity. The one measure that would settle it —
    the cumulative resolved-outcome CFR — has not moved in eleven weeks, which is the reason λ is held
    rather than raised.
12. **Over a fifth of confirmed cases have no recorded outcome.** 2 990 of 14 001 (21.36 %) are neither
    dead nor recovered, and the resolved-outcome CFR is 64.17 %. The delay adjustment corrects only the
    right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded deaths.
    Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre.
13. **Signals the permitted evidence does not let me assess.** No population-immunity survey (mild/
    asymptomatic fraction); no line lists and therefore no true capture–recapture on cases (the §4.4
    bound is on deaths in one province only); and **no suspected-case denominator** — the CSV's three
    suspected-case columns last carry a value on 2026-08-05, 2026-07-11 and 2026-08-05 respectively, and
    no source in the repository publishes a suspected-case series, so "suspected cases never tested"
    **cannot be quantified at all**. The alert cascade (36 500 alerts, 8.5 % validated, 77.3 % of those
    investigated, 47.3 % transferred) is used as a proxy and is not the same quantity. Also unassessable:
    age- or sex-specific ascertainment, and care-seeking behaviour beyond the refusal, absconding, strike
    and attack incidents INSP records.
14. **The external ascertainment anchors got older again.** Africa CDC / INRB / Imperial's 30–40 % is
    from August, WHO's "two to four times" from July, BlueDot and ECDC's quantitative work from May and
    June, and web checks on 29 December found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are
    used to keep the lower tail wide, not to set the level.
15. **A small external disagreement with the series.** CDC's CFA assessment gives 10 498 cases and 5 107
    deaths as of 31 October against the in-repo 10 467 / 5 103 (+31 / +4). ECDC's 28 October,
    8 December, 15 December and 21 December figures match the series exactly. The in-repo series is used
    throughout, as the task requires. Separately, INSP's n°226 and n°227 publish 14 082 / 7 114 and
    14 141 / 7 139 for 26 and 27 December while the processed series leaves those cells blank; the series
    governs and the anchor is 25 December.
16. **The silent reconciliation could still resolve either way.** If a sitrep absorbs the +314 into the
    national cumulative, `g` and `r_g` resolve at once and the death factor falls towards 1.20×. If the
    exercise concludes that the harmonisation was spurious, `g` → 1 and the death factor falls to 1.20×
    by a different route. The published 1.25× sits between the two live possibilities precisely because
    neither has happened; the asymmetric risk is that the discrepancy is real **and** never republished,
    which is the `r_g` = 0 corner at 1.29×.
17. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ from any
    third target. For `s` the fitted 95th percentile is 0.904, marginally **above** the blended
    death-weighted branch-B reading of 0.903 — branch B being the *upward-biased* bracket — so the
    published death factor's **lower** bound (1.13) is, if anything, a shade more optimistic than the
    bracketing design on its own would support.
18. **The failure mode continues to be refusal, violence and labour action, not only under-resourcing.**
    Community resistance at Kisanga island, Watsa and Durba; family refusals blocking post-mortem swabs
    in Tshopo on every day of the window; a forced burial without a safe and dignified burial at Kabondo;
    four bodies left unsecured at Musienene; aggressions against response actors and a staff strike in
    Tshopo; the strike of North Kivu's points of control; 96 of Rungu's 131 contacts still displaced by
    armed exactions; 87 % of Tshopo's validated alerts not isolated. People removed from ascertainment
    this way are never swabbed and never counted.
19. **Geographic heterogeneity is averaged away — and this week there is a concrete instance.**
    Ascertainment plausibly ranges from strong in Nord-Kivu (92.8 % of reached bodies swabbed, backlog
    shrinking) but with Vuhovi at 9–15 % contact follow-up, to moderate in Ituri (89.2 % of reached
    bodies but community-engagement reporting from 6–11 of 28 health zones), to weakening in Haut-Uélé
    (80.9 % of alerts, 3 of 13 laboratories, 29 % point-of-entry completeness, 98 never-seen contacts at
    Watsa), to **collapsed in Tshopo** (6 swabs on 106 alerts, and an entire island cluster of >30
    community deaths confirmed only after the fact) and **near zero in Bas-Uélé** (no health zone
    reaching 50 % of expected alerts) and unmeasured in the three small provinces.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.888, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, asserted byte-identical to `forecasts/underreporting/2026-12-22_full.csv`'s header); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-12-25`);
  rates to 3 dp and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.274 in reporting rate (0.526 vs 0.800), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel in which only 8.5 % of
  alerts are validated, only 77.3 % of those are investigated and only 47.3 % reach a treatment centre,
  contact follow-up ran at 79 % against a 95 % threshold, and 38.9 % of confirmations were of people
  already dead, while deaths have a dedicated physical capture route that swabbed 89.2 % (Ituri) to
  92.8 % (Nord-Kivu) of the bodies teams actually reached.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: three consecutive runs produce a byte-identical CSV (md5
  `1ab0c4ebe14e0c02d54d5c04df0fcbbe`).
* `forecast_date` = 2026-12-29, the pipeline's current UTC date; only information published at or before
  the 2026-12-29T01:14Z cutoff is used (the newest sources are INSP sitrep n°225 for the reporting day of
  25 December 2026 — with n°226 and n°227 used only as post-anchor consistency checks and, for the
  Kisanga-island paragraph, as evidence about pre-anchor deaths — the ECDC event page of 23 December
  2026, Africa CDC SitRep 177 of 17 November, WHO external situation report 27 with data as of
  15 November 2026, and the US CDC CFA scenario assessment of 2 November 2026).
