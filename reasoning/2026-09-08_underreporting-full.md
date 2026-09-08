# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-09-08
**Output:** `forecasts/underreporting/2026-09-08_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `scripts/underreporting_2026-09-08_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will
never be captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate,
**not** a four-week forecast of counts, regime or spillover, and there are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv`, `2026-08-04_full.csv`,
`2026-08-11_full.csv`, `2026-08-18_full.csv`, `2026-08-25_full.csv`, `2026-09-01_full.csv` and
`reasoning/2026-09-01_underreporting-full.md` — used as a prior and explicitly compared against
in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-09-05** | **6 604** | **3 175** | `data/spread-summaries/spread_summary.json`: "**INSP's situation report N°114 for the reporting day of 5 September 2026** records 82 new confirmed cases (32 community deaths confirmed by post-mortem swab and 9 intra-CTE deaths, 41 deaths in the day) … the national cumulative reaches **6,604 confirmed cases and 3,175 confirmed deaths (case fatality 48.1%)**". `data/processed/DRC_numerical_data_daily.csv` carries exactly `6604 / 3175` in the correct columns on that date, and `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` gives the provenance (report_number **114**, `https://insp.cd/sitrep-n114-mvebdb-06-09-2026/`, PDF `SitRep_MVEBDB_114_05_09_2026.pdf`) with `national_cumulative_confirmed_cases` and `..._deaths` both among `grid_indicators_found` |
| Uganda | **2026-08-23** (advanced from 2026-08-16) | **20** | **2** | **WHO external situation report 15, data as of 23 August 2026** (`spread_summary.json`) restates the national totals: "Uganda has recorded **38 consecutive days without a new confirmed** Bundibugyo virus disease case since the last patient was discharged on 16 July 2026 … **20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death (21 cases, 3 deaths, case fatality 14.3%)** retained as historical totals". Identical confirmed counts in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date` 2026-07-28) and in Africa CDC brief No. 83. Because WHO *restates* the totals on 23 August (rather than merely corroborating them), the Uganda anchor advances by one week |

**Crude confirmed CFR, DRC, at the anchor:** 3 175 / 6 604 = **48.08 %** (INSP states 48.1 %).

**Supporting DRC figures at the anchor** (INSP SitRep N°114 via `spread_summary.json`): 82 new
confirmed cases and 41 confirmed deaths in 24 h (**32 community deaths confirmed by post-mortem
swab, 9 inside treatment centres**); six affected provinces, **61 of 151 health zones (40.4 %)**
and 246 of 3 104 health areas (7.9 %); provincial split **Ituri 5 326 / 2 398 (CFR 45.0 %,
80.6 % of the national caseload)**, **North Kivu 1 000 / 659 (65.9 %, the highest)**,
Haut-Uélé 249 / 105 (42.2 %), Tshopo 22 / 9 (40.9 %), Bas-Uélé 4 / 3 (75.0 %), South Kivu
3 / 1 (33.3 %). The provincial sums reconcile **exactly** to the national 6 604 / 3 175 this
week (they were one death short at the previous anchor).

**Supporting Uganda figures** (`numerical_data_uganda_numerical_values.csv`): 18 recoveries,
15 imported / 5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of
which 821 completed 21 days, 604 alerts of which 594 verified, 3 525 persons tested,
5 465 travellers screened.

### 1.1 In-repo data corrections applied — **almost all now unnecessary**

The upstream sync recorded in commit `68bbc95` **repaired every column shift that the
2026-08-25 and 2026-09-01 runs had to override by hand**, and it resolved last week's genuine
source disagreement in the direction this reasoning argued for:

* The rows for 2026-08-06, -07, -08, -12, -13, -14, -16, -18, -21, -22, -23, -25, -27, -29 and
  -30 now all carry the values `spread_summary.json` attributes to the corresponding INSP
  sitreps (n°084–n°108), in the correct columns.
* **The 25 August death conflict is resolved.** `DRC_numerical_data_daily_metadata.json` →
  `parser_preferred_dates` now lists `2026-08-25`, and `github_parser_conflicts` records
  `national_cumulative_confirmed_deaths: github 2755 vs parser 2744 → parser_preferred_override`
  ("parser preferred for known GitHub/INSP same-date conflict"). **2 744** — the value the
  2026-09-01 run retained on daily-flow grounds (2 715 + 29 = 2 744; 2 744 + 42 = 2 786 =
  n°104) — is now the repository value.
* **The anchor week needs no corrections at all.** The 31 Aug–5 Sep rows carry
  6 186/3 007, 6 250/3 039, 6 342/3 072, 6 436/3 095, 6 522/3 134 and 6 604/3 175, matching
  INSP n°109–n°114 exactly, and the whole series is monotone in both cumulatives.
* **One override remains:** 2026-08-05 has blank case/death cells; SitRep n°083 for that
  reporting day gives **4 053 / 1 850 (CFR 45.7 %)** and is substituted (`OVERRIDES` in the
  model script). Rows are absent entirely for 2026-06-12, -26, -28, 2026-07-16 and -29; the
  incidence reconstruction linearly interpolates the cumulative across those gaps.

### 1.2 Source reconciliation on matching dates

**WHO's vintage advanced this week** from external situation report 14 (data as of 16 August)
to **report 15 (data as of 23 August 2026)**, so WHO-derived quantities are now 13 days behind
the anchor rather than 14. On the matching date the three authorities agree exactly: WHO's
report 15 gives **5 584 confirmed cases and 2 680 confirmed deaths** for 23 August, which is
INSP SitRep n°101 to the unit (crude CFR 48.0 %).

Two residual, non-numerical divergences are carried as uncertainties rather than reconciled
away:

1. **Affected-health-zone counts differ by definition.** WHO's report 15 counts 57 affected
   health zones (47 with active transmission) where INSP counts 60 for the same period; WHO's
   count is restricted to zones meeting its own reporting criteria. Neither figure enters the
   estimate; both are cited only as expansion evidence.
2. **The community-death share differs between WHO and INSP on overlapping dates** — WHO's
   week to 23 August gives **56.6 %** while INSP's daily itemisation over 17–23 August pools to
   ≈61 %. INSP is the national authority and the source of the daily split used in §3.3;
   WHO's lower weekly figure is used to hold `ρ` down from the raw flow (§3.3).

`context_summary.json` also still records that Africa CDC's executive briefs on the data of
25–28 August carry inconsistent report numbers and mis-cite their INSP sources, so "the
provenance of the daily figures they publish cannot be traced reliably" — a standing reason to
prefer INSP directly, though Africa CDC's early-September briefs corroborate INSP's swab,
burial, occupancy and community-death numbers day by day and are used as cross-checks.

For **Uganda** the MoH dashboard and Africa CDC give the confirmed **20 / 2 (CFR 10.0 %)** while
**WHO carries 21 cases / 3 deaths (CFR 14.3 %)** because it additionally counts **1 probable
case = 1 probable death**. This is a case-definition difference, not a count disagreement, and
WHO — the more authoritative source on classification — is followed for the probable, which is
load-bearing for the Uganda death estimate (§5).

Qualitative evidence comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `health_system`, `security_access`,
`population_mobility`, `funding_resources`, `risk_assessment`),
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak figure in this document comes from the web**; the web was used only to
re-verify the published methods and benchmarks cited in §3, every one of which was read back
off source this run (inline links).

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active` with last confirmed case 2026-09-05.
  Daily confirmations over the anchor week were 86, 64, 92, 94, 86, **82** (504 in six
  reporting days) with 225 confirmed deaths. The outbreak reached its **61st health zone**
  (Kayna, North Kivu, 4 September). WHO's most recent assessment (23 August) judges that the
  outbreak "continues to evolve into a more complex and geographically dispersed phase, in
  which modest reductions in some established hotspots are being offset by intensification and
  emergence of transmission elsewhere", that this is the largest Bundibugyo virus disease
  outbreak ever recorded and the second-largest Ebola disease outbreak on record, and that
  "expansion of response capacity alone is not yet translating consistently into transmission
  control".
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries
  Uganda as `status: ended`; the **MoH declared the outbreak over on 28 July 2026**, with no
  confirmed case since 21/22 June. WHO's report of 23 August records 38 consecutive days
  without a case and all contacts through 21-day follow-up.
  *Judgement call (unchanged from 2026-08-04, -11, -18, -25 and 09-01):* under a strict reading
  of "active/ongoing transmission" Uganda would be dropped. It is retained because (a) it is
  not an imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired**,
  in two districts, with health-worker infections — and (b) the completeness of its now-frozen
  cumulative totals remains a meaningful, estimable quantity. Its six rows must be read as a
  **retrospective ascertainment estimate for a closed episode**, not as an active-transmission
  nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician
  returning from Bunia, notified 24 June 2026), recovered 4 July, no secondary transmission
  among the five traced flight contacts; `status: ended`.
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in
  Bunia, treated at Frankfurt University Hospital); medevac only, no local transmission.
  `spread_summary.json` carries it as `status: active` solely because the single medevac was
  reported in the week preceding the report that recorded it, with no case date attached;
  WHO's own country summary table lists only DRC, Uganda and France.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so
  no underreporting estimate is meaningful for them.
* **South Kivu** remains inside the DRC estimate but contributes essentially nothing:
  3 cumulative cases, last confirmed case 29 May, and it transmitted **no alert data at all**
  on 26, 28 and 30 August, 1 September, 3 September (INSP states explicitly that the province
  did not report) and 5 September.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment
is than death ascertainment — the "missed milder cases" signal. It yields only the *ratio*, so
`q` is built bottom-up from where deaths occur and how they are captured, `p` is recovered from
the ratio and blended with an independent surveillance-funnel prior, and a final step credits
back the share of the currently-missing stock that retrospective reconciliation will still
recover (§3.6). Everything is propagated by Monte Carlo (600 000 draws, seed 20260908).

WHO states the mechanism explicitly on 23 August, which is the clearest in-repo endorsement of
`q > p` this outbreak has produced: "**where fatal infections are more consistently ascertained
than non-fatal ones**, a reduction in reported cases without a corresponding reduction in
deaths — as in Bunia, where deaths rose 29.8 % while reported cases fell 6.6 % — may reflect
differences in case ascertainment, reporting delays or the lag between case detection and death
rather than a true decline in transmission."

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
reconciled in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across
sitrep gaps) and `F` the CDF of the delay from *case report* to *death report*. Because a
majority of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem
swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus
`1 − w0` on a Gamma with mean 6 d (sd 4 d), `w0` set to the non-CTE share of confirmed deaths
(§3.3).

*Method source (re-read off source this run):* Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, *Early epidemiological assessment of the virulence of emerging infectious
diseases: a case study of an influenza pandemic*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009 as its
reference (<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, both
formula and citation re-read this run).

* Crude CFR 0.4808 → **delay-adjusted CFR = 0.4960** at `w0 = 0.62, μ = 6 d`.
  Effective denominator **6 401 of 6 604 reported cases (96.9 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and marginally smaller than last
  week (96.8 %) as incidence continued to flatten.
* Sensitivity: 0.4874 (`w0 = 0.76, μ = 4 d`) to 0.5122 (`w0 = 0.47, μ = 9 d`).
* Sampled as **N(0.4960, 0.025) truncated [0.42, 0.60]**.

**The crude confirmed CFR has stopped rising and turned down for the first time.** On the
reconciled in-repo series: 25.5 % (21 Jun) → 32.1 % (5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul)
→ 44.1 % (26 Jul) → 44.9 % (2 Aug) → 47.4 % (16 Aug) → 48.0 % (24 Aug) → 48.4 % (30 Aug) →
**48.6 % (31 Aug, peak) → 48.6 % (1 Sep) → 48.4 % (2 Sep) → 48.1 % (3–5 Sep)**. The week's
incremental ratio (225 deaths per 504 cases = **44.6 %**) is well below the cumulative, against
52.3 % the week before. WHO reads the whole rise as an **ascertainment artefact** (delayed
detection, referral and access to treatment plus the predominance of community deaths), not
increased virulence; the reversal therefore reads as marginally *better* relative case
ascertainment, and it is the reason `p/q` ticks up this week even though `q` falls.

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species
60.6 % [51.6–69.4]; Zaire 66.6 %, Sudan 48.5 %, Taï Forest 0 %).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431 (<https://pubmed.ncbi.nlm.nih.gov/37992431/>;
full text <https://www.sciencedirect.com/science/article/pii/S1876034123003581>).

Supporting primary BDBV benchmarks (web, cited as background, re-read this run):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 36 confirmed + 21 probable + 5 suspect = 62
  cases, 34 deaths, **CFR 54.8 %**; **ETC-treated confirmed 9/18 = 50.0 %**, community cases
  55.9 % (community *probable* 93.8 %, community-detected *confirmed* 22.2 %).
  Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333,
  doi:10.1371/journal.pone.0129333 (<https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>, full
  text re-read this run). The cleanest illustration of the mechanism modelled here: *how* a
  case is detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.

The pooled 32.8 % (sampled as N(0.328, 0.0367) from its 95 % CI) is multiplied by a **severity
uplift λ ~ N(1.14, 0.12) truncated [0.85, 1.60]** — **held at 1.14** for the third week, because
this week's care-quality gains and its capacity/composition losses again roughly cancel:

*Upward (why λ > 1)*
* **No licensed BDBV vaccine and no proven therapeutic** (`pharma_summary.json`). Oxford's
  Phase I ChAdOx1 BDBV trial (50 healthy adults, first vaccinated 24 July) and Moderna's
  mRNA-1469 Phase 1 (Canada, from 4 August) are still trials; the PARTNERS platform trial
  (MBP134 / remdesivir / combination) is enrolling across five sites and EBO-PEP is evaluating
  obeldesivir. None is available treatment at the anchor.
* **North Kivu's treatment/transit capacity stayed over-saturated every day of the week**:
  118.6 % (261 patients for 220 beds, 2 Sep), 102.7 % (3 Sep), 107.7 % (4 Sep), **115.0 %
  (253 for 220, 5 Sep)** — with INSP reporting that on 3 September **more than half of the
  province's patients (51.7 %) were being cared for in facilities that are not
  standards-compliant**.
* **Incidence shifted further into the worst-outcome province.** North Kivu took **164 of the
  week's 504 confirmations (32.5 %)** against Ituri's 310 (61.5 %), and North Kivu's CFR is
  **65.9 %** against Ituri's 45.0 % — a 20.9-point gap INSP has read throughout as the mark of
  very late detection.
* **Structural gaps unchanged at the frontier**: Bas-Uélé still has neither a
  standards-compliant CTE/CT nor an ambulance (5 Sep), and its IPC assessments returned 7.5 %,
  14 %, 21 %, 30.2 %, 39.5 % scores; Haut-Uélé still has no standardised CTE across its six
  affected health zones (WHO, 23 Aug); Tshopo had **no safe blood for six consecutive days**
  plus an insufficient biochemistry/haematology platform; **39 patients were in critical
  condition** on 5 September; Ituri's CME was saturated for confirmed cases and Nizi, Lita,
  Mambasa, Mandima and Logo for suspected cases, with the Nizi and Bambu extensions delayed.
* Care-quality and trust gaps continue to drive absconding and refusal (§3.5), and in North
  Kivu the population **threatened to burn the CTE under construction at Katwa** (4 Sep) and
  the Ndindi morgue at Beni (5 Sep).

*Downward (why λ is not larger)*
* **Nutritional support, a documented driver of absconding, is now nearly complete in Ituri**:
  462/495 inpatients fed (93.3 %, 4 Sep) and **469/485 (96.7 %, 5 Sep)**, against 19–77
  patients receiving no food at all in mid-August, when 10 patients absconded from Sota "for
  want of food" on a single day.
* **Both dominant provinces' CFRs eased** (Ituri 45.3 → 45.0 %, North Kivu 67.7 → 65.9 %), and
  cumulative recoveries reached **1 548** with **32 patients declared cured on 5 September
  alone** (21 Ituri, 8 Haut-Uélé, 2 North Kivu, 1 Tshopo).
* ERVEBO frontline vaccination expanded — Africa CDC reports **1 834 people vaccinated by
  3 September** (1 375 Tshopo, 459 Bas-Uélé), 486 cumulative at Buta by 4 September, 500 by
  5 September with 104 minor AEFI and no serious event — but WHO's guidance is explicit that
  **ERVEBO should not be used programmatically for Bundibugyo virus disease** (no established
  cross-protection), the doses are concentrated in the newest and smallest foci, Buta went into
  **stockout with vaccination temporarily suspended** on 5 September, and none of it can have
  affected the anchor's *cumulative* CFR.
* Ituri's provincial CFR of 45.0 % remains close to the Isiro ETC figure of 50 % and above
  MacNeil's acute-phase 40 %.

→ **CFR_true = 0.372 (50 % 0.335–0.412; 90 % 0.286–0.473)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.751 (90 % 0.569–0.968)** (0.746 last week), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

Laboratory cross-checks of the same signal **worsened** this week. Pooled new-sample positivity
over 31 August–5 September: Ituri **310/1 789 = 17.3 %** (17.8 % last week) but **North Kivu
164/905 = 18.1 %, nearly double last week's 9.3 %**, and Haut-Uélé 27/147 = 18.4 %. Across the
three provinces that carry the burden, positivity rose **14.5 % → 17.6 %**. Because North Kivu
also took a third of the week's confirmations, testing is now becoming *less* extensive relative
to true burden exactly where lethality is highest. WHO reports (23 Aug) that laboratory capacity
itself is not the binding constraint — 22 active laboratories, 42 RadiOne point-of-care PCR and
nine RT-PCR platforms, capacity above **3 036 samples/day** against demand of ~400–500/day —
so the positivity rise reflects *whom* the system reaches, not how much it can test.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths.
This is the week's dominant adverse movement.**

| Measurement | Value | Source |
|---|---|---|
| INSP daily community vs intra-CTE split, 31 Aug | 43/57 = 75.4 % | `spread_summary.json` (SitRep n°109); Africa CDC corroborates 75.4 % |
| 1 Sep | 25/32 = **78.1 %** | n°110 |
| 2 Sep | 24/33 = 72.7 % | n°111; Africa CDC 72.7 % |
| 3 Sep | 17/23 = 73.9 % | n°112; Africa CDC 73.9 % |
| 4 Sep | 30/39 = 76.9 % | n°113; Africa CDC 76.9 % |
| 5 Sep | 32/41 = **78.0 %** | n°114 |
| **Pooled anchor week 31 Aug–5 Sep** | **171/225 = 76.0 %** (against 171/270 = 63.3 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug–5 Sep** | **871/1 357 = 64.2 %** | arithmetic |
| WHO week to 23 Aug | 56.6 % community vs 43.4 % in Ebola treatment facilities | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths occur outside designated treatment facilities | ″ |

Every one of the six daily splits also reconciles to the cumulative death increment
(43+14 = 57 = 3 007−2 950; 25+7 = 32; 24+9 = 33; 17+6 = 23; 30+9 = 39; 32+9 = 41), so the split
is not an artefact of partial reporting.

WHO's operational definition matters: a "community death" is any death occurring outside a
*designated* Ebola treatment facility, "including at home, in the community or in another
(non-Ebola) health facility", and **approximately 30 % of them occur in non-designated health
facilities**.

Cumulative-consistent arithmetic:
`(0.554 × 1 707 + 0.642 × (3 175 − 1 707)) / 3 175 = (945.7 + 942.3)/3 175 =` **0.595**
(0.581 last week), where 0.642 = 871/1 357 is the pooled community share of every death INSP
itemised between 3 August and 5 September.
→ **ρ ~ N(0.62, 0.055) truncated [0.47, 0.80]** (up from 0.60, sd widened from 0.05). Centred
between the cumulative-consistent 0.595 and the 76.0 % flow, and held well below the flow
because **WHO's weekly share now runs 5–7 points below INSP's daily itemisation on overlapping
dates** — a real, unreconciled divergence between two authoritative sources (§1.2, §7.12). A
larger share of the death stream now flows through the lower-capture channel.

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. (The **366** Ituri treatment-centre deaths "to be
allocated" by health zone on 5 September — 354 on 3 Sep, 361 on 4 Sep, 345 on 1 Sep — are
*inside* the national total; only their geographic attribution is pending, so they are not an
undercount at all. WHO's 23 August report puts the same block at 250 and notes it limits
health-zone mortality analysis.) → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested). **This deteriorated sharply in the epicentre.**

*Downward evidence — the week's second adverse movement*
* **Ituri's swab/alert ratio fell from 70.6 % to 338/577 = 58.6 %** (61/93, 65/126, 56/91,
  48/83, 52/80, 56/104 on 31 Aug–5 Sep) and its **burial/alert ratio from 84.5 % to
  412/577 = 71.4 %** (71, 77, 72, 62, 59, 71 safe and dignified burials).
* **The driver is explicit, and it is permanent loss, not delay: 108 of those 577 alerted
  bodies (18.7 %) could not be swabbed *because of community resistance*** — 9 (31 Aug),
  **42 (1 Sep)**, 11 (2 Sep), 9 (3 Sep), 7 (4 Sep) and **30 (5 Sep)**, at Bambu, Fataki,
  Mandima, Nyankunde, Rwampara, Nia-Nia, Tchomia, Lita, Mangala and Kilo. The 42 and the 30
  are the worst single days of the outbreak. A body buried unswabbed is never confirmed.
* **Tshopo's single burial alert of 5 September (Kabondo) could not be carried out at all**
  because of community resistance.
* **Communities are physically taking bodies out of the response's control**: the body of a
  confirmed case was removed from the **Ndindi morgue at Beni** and the population came into
  contact with a confirmed body at the **Rwahwa cemetery (Katwa)** on 5 September, INSP noting
  that in both cases security was alerted late; the population threatened to burn the Ndindi
  morgue.
* **Response teams are still being attacked**: the Kalunguta health-zone team was assaulted at
  Mataba on 3 September — the same health area where resistance blocked that day's only North
  Kivu swab.
* **Reporting completeness stays thin**: North Kivu's infection-prevention reporting covered
  only **7 of its 15 health zones (46 %)** on 5 September; Haut-Uélé appears in none of the
  report's IPC, risk-communication or logistics sections on 1–4 September; South Kivu
  transmitted nothing on 3 and 5 September. The ratios above are measured on reporting zones
  only.
* INSP's standing surveillance challenge remains community resistance to safe burials and
  post-mortem sampling, with the stated impact "delayed confirmation, **under-estimation of
  cases** and the continuation of transmission chains around deaths".

*Upward evidence*
* **North Kivu still swabs essentially every body it is alerted to**: 45/46 (3 Sep, the single
  failure community resistance at Mataba), **44/44 (4 Sep)** and **43/43 (5 Sep)** — pooled
  **132/133 = 99.2 %**, up from 90.4 % — and it swabbed 46, 51 and 64 bodies on 31 Aug, 1 Sep
  and 2 Sep. Its logistics pillar met every transport request on 3, 4 and 5 September.
* Haut-Uélé swabbed all five bodies from its five death alerts on 5 September and Bas-Uélé
  swabbed the body it was alerted to on 2 September.
* Across the three days on which **both** dominant provinces reported alert denominators
  (3–5 Sep), the combined ratio is **288/400 = 72.0 %** (77.4 % at the previous anchor) — a
  smaller fall than Ituri alone, because North Kivu offsets part of it.

→ **`s` ~ Beta, mean 0.72 (90 % 0.53–0.88)** (2026-09-01 prior 0.75, 90 % 0.56–0.90); lowered
and widened because the two provinces that carry the whole burden now disagree by **40
percentage points** on the same indicator. `s` sits above Ituri's same-day swab/alert ratio
because postponed swabs are largely performed on following days (North Kivu carried 21 then 16
files over and cleared them; Ituri carried 6–10 over each day), but below North Kivu's because
resistance-driven failures are irrecoverable and the partially-reporting provinces are not
measured at all.

**`κ` — residual loss ~ N(0.963, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period
(the cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically linked but
never laboratory-confirmed and therefore excluded from the confirmed count. Nudged from 0.962
because that fixed pre-detection deficit is now diluted by a cumulative death count 7.6 % larger
than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths
`= a·T_c`, the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.62 × 0.97) / (0.38 × 0.72) = 0.6014 / 0.2736 = 2.198
q_gap = κ · (a + s·R)/(1 + R) = 0.963 × (0.97 + 0.72×2.198)/3.198
      = 0.963 × 2.5526/3.198 = 0.963 × 0.7982 = 0.7687
```

→ **q_gap (current death gap) = 0.770 (50 % 0.710–0.822; 90 % 0.608–0.881)**, i.e. a current-gap
death factor of **1.30×**, against 0.795 / 1.26× last week. Both inputs moved the same way this
week — ρ up *and* `s` down — so nothing cancels.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.770 × 0.751 ≈ 0.578` → MC median **0.570
(90 % 0.404–0.783)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: WHO (23 August)
states outright that "fatal infections are more consistently ascertained than non-fatal ones"
and reads Bunia's divergence (deaths +29.8 %, reported cases −6.6 %) as a possible ascertainment
artefact; INSP reads North Kivu's excess case fatality as very late detection and concluded on
3 August that "transmission still largely escapes the early-detection system".

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.58 (90 % 0.31–0.82)** — **held at 0.58**, interval marginally widened. The
funnel's *front end* improved materially; its *back end* did not, and the geography moved
against it.

*This outbreak's funnel metrics over the anchor week (31 August–5 September 2026)*

| Indicator | Value | Direction |
|---|---|---|
| **National alert verification** | 2 056/2 445, 1 632/1 705, 2 585/2 610, 1 512/1 792, 1 955/2 144, 1 369/1 628 → pooled **11 109/12 324 = 90.1 %** against 85.6 % the week before | **better** |
| **Investigation of validated suspected cases** | 454, 348, 433, 345, 399, 286 → **2 265/2 265 = 100 %** on every one of the six days; INSP's key messages record "maintenance"/"consolidation of performance" on 2–5 Sep | better / at ceiling |
| **National contact follow-up (threshold 85 %)** | 88.0 % (31 Aug), 89.0 %, 86.5 %, 88.5 %, 86.0 %, **85.7 %** — above threshold **every day**, against 80.9–87.3 % the week before. But provincial floors persist: Bas-Uélé 61.7–70.4 %, Haut-Uélé 70.1–92.1 % (72.1 % on 4 Sep), Tshopo 59.8–100 % (59.8 % on 2 Sep), North Kivu 83.3–90.1 %; WHO's week to 23 Aug puts the averages at Tshopo 95 %, Ituri 88 %, North Kivu 81 %, Haut-Uélé 64 %, Bas-Uélé 46 %, **no data at all for South Kivu** | better nationally, floors unchanged |
| **Household decontamination, Ituri** | 132/142, 113/116, 133/143, 140/151, 69/71, 50/55 → **637/678 = 94.0 %** against 82.9 % | **better** |
| **IPC rings opened around confirmed cases, Ituri** | 16/30 (31 Aug), 19/45, 18/55, 20/27, 12/41, 18/60 → pooled **103/258 = 39.9 %** against 159/322 = 49.4 %; INSP calls 4 September's 29.0 % "very incomplete", named causes an insufficiency of decontamination teams at Fataki, Mangala, Nizi and now Komanda, and Mandima "deprived of infection-prevention activities altogether for want of inputs" (5 Sep) | **worse** |
| **IPC rings, North Kivu** | 20 (31 Aug), 10/30, 19/38, …, 10/30 (5 Sep, 33.3 %) with household decontamination only 28.6–40.0 % and facility-assessment mean scores of 29–49 % | worse |
| **Transfer of validated suspects to a CT/CTE** | 246, 186, 240, 190, 222, 136 = **1 220 of 2 265 = 53.9 %** — still barely half of validated suspected cases reach an isolation structure | **flat and bad** |
| **Contact elicitation (the binding gap)** | 23 880 contacts under follow-up (5 Sep) for the **1 659** cases notified in the previous 21 days = **14.4 per case**, i.e. **24–36 % of the 40–60 per case Africa CDC targets**. Africa CDC repeats the caution on 31 August: "contact listing and the contact-per-case ratio remain lower than expected even though the published follow-up rate improved to 88.0 %". WHO adds that the workload peaked at 24 332 contacts on 17 August while only 82–86 % were seen | stock flat, still ~a quarter of target |
| **Apparent test positivity** | Ituri **310/1 789 = 17.3 %**; **North Kivu 164/905 = 18.1 %, up from 9.3 %**; Haut-Uélé 27/147 = 18.4 %; three-province pooled **17.6 %** against 14.5 % | **worse** |
| Geographic extension into unmonitored ground | **61st health zone** (Kayna, North Kivu, 4 Sep); North Kivu's share of new cases rose to 32.5 % | **worse** |
| **Points of entry / control** | **only 1 of Ituri's 11 strategic crossings (9.1 %) functioned without interruption on every day**, Avakubi non-functional for security reasons and up to **eight more (Nzebi, Frigo, Galay, Pont Ituri, Makoko 2, Mabakese, Bey, Foner Mambasa) on strike for want of payment**; national report completeness 76.3–86.3 % (78.9 % on 4 Sep), Bas-Uélé "not available" or absent, Haut-Uélé 55.0–64.0 %, South Kivu 55.5 %; only 12–18 of Tshopo's 30 planned control points activated; on 5 Sep only **31.8 % of strategic points nationally** were functional; detection yield near zero (9–10 alerts from ~255 000–267 000 travellers per day) | **worse** |
| **Refusal at the crossings — new in scale** | **2 581 refusals of screening and 2 998 refusals of handwashing in Ituri on 5 September**, plus 228 refusals of screening in Haut-Uélé, which INSP attributes explicitly to **rumours that the water is poisoned and the thermoflash devices harmful** (against 3 % and 12–13 % at a single Haut-Uélé crossing earlier in the week) | **much worse** |
| **Absconding / refusal of care** | **17–21 refusals of isolation in Ituri every single day** (20, 17, 21, 21, 21, 19), which INSP lists among both community and security challenges; escapes at Rwampara and Nizi (31 Aug, one a detainee left without guard), two suspected cases at Mangala (1 Sep), a confirmed case in Haut-Uélé (3 Sep) who then **categorically refused to return** after being found at Nduka (5 Sep), a confirmed patient at Katwa plus a Lubero confirmed case refusing the transit centre (4 Sep); a validated live alert at the Dele point of control isolated but refusing transfer (2 Sep) | worse |
| **Cases that cannot be located at all** | **no ring could be opened around Tshopo's 20th, 21st and 22nd confirmed cases** — community resistance for the first and **the absence of any usable address** for the other two (3–4 Sep), so their households and contacts could not be reached | worse |
| **Alert-flow volatility** | 2 445 → 1 705 → 2 610 → 1 792 → 2 144 → 1 628 (swings of +50.2 %, −30.3 %, +53.1 %, −31.3 %, +19.6 %, −24.1 %). INSP itself states that the 31 August surge "requires a verification of the completeness and of the temporal scope of the reporting" and Africa CDC calls it a matter for "urgent data-quality verification" | **worse** |
| Record completeness | 366 Ituri treatment-centre deaths still "to be allocated" by health zone (5 Sep), up from 329; Africa CDC repeatedly calls for discordant/"unventilated" data to be reconciled; whole pillars missing for Haut-Uélé, South Kivu and Bas-Uélé on several days | worse |
| Funding / strike cluster | up to eight Ituri points of control on strike for want of payment through the week; no mobility for advanced-strategy vaccination teams in Haut-Uélé and Bas-Uélé; two Ituri ambulances out of order (Bambu, Nizi) | worse |
| Insecurity / access | Avakubi closed for security all week; officials themselves resisting the health protocol at North Kivu's control points (31 Aug–4 Sep); public order restored at the Beni health-zone office and general-hospital morgue after unrest (31 Aug). **No M23-related access gap is recorded in-repo for this outbreak** (`grep -ril M23 data/` returns nothing) | worse |

*External benchmarks used to centre and widen the prior (all re-read off source this run)*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an
  Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis
  2021;27(12):3063–72 — contact tracing identified **792/(792+8) = 99 % of case-patients with
  any contacts but only 207/(207+227) = 48–49 % of case-patients with infected contacts**; the
  authors conclude that contact tracing "performed well at identifying contacts during the
  listing stage but performed poorly during the contact follow-up stage"
  (<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). That is exactly the split seen
  here, and Africa CDC's elicitation figure says the *listing* side is failing here too.
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease.* Emerg Infect Dis
  2015;21(12):2265–7, doi:10.3201/eid2112.150756 — MOHSW 227 cases and ETU 99 with 25 in both ⇒
  estimated **876 (95 % CI 608–1 143)** for Montserrado, reporting ≈ **0.26 (0.20–0.37)**
  (<https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>).
* **Burial-stream back-calculation:** Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.
  *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation, and implications
  for estimating transmission.* PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates
  inferred from **6 491 community burials** across four Sierra Leone districts (4 020 tested,
  386 positive): 0.68 (0.45–0.73) Western Area Urban, 0.55 Western Area Rural, 0.33 Bo,
  0.27 Bombali in October 2014, rising to **≥0.83 in all districts by 30 March 2015** — reporting
  improves markedly as a response matures, and improves last at the periphery
  (<https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161>).
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.570 + 0.35·ln 0.587)` → **p_gap (current case gap) = 0.568
(50 % 0.506–0.631; 90 % 0.420–0.721)**, i.e. a current-gap case factor of **1.76×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for six consecutive weeks.** WHO quantified it once (week
to 26 July: 272 of 839 case additions = 32.4 % and 174 of 470 death additions = 37.0 % from
retrospective reconciliation) and then stated (data as of 2 August) that the following week's
much smaller proportional rises were due precisely to "the absence of the large retrospective
data reconciliation that had inflated the previous week's rise". Over 31 August–5 September the
daily cumulative increments track the reported daily new counts **exactly**:

| Reporting day | cumulative cases | Δ | reported new | cumulative deaths | Δ | reported deaths (community + CTE) |
|---|---|---|---|---|---|---|
| 31 Aug (n°109) | 6 186 | +86 | 86 | 3 007 | +57 | 57 (43 + 14) |
| 1 Sep (n°110) | 6 250 | +64 | 64 | 3 039 | +32 | 32 (25 + 7) |
| 2 Sep (n°111) | 6 342 | +92 | 92 | 3 072 | +33 | 33 (24 + 9) |
| 3 Sep (n°112) | 6 436 | +94 | 94 | 3 095 | +23 | 23 (17 + 6) |
| 4 Sep (n°113) | 6 522 | +86 | 86 | 3 134 | +39 | 39 (30 + 9) |
| 5 Sep (n°114) | 6 604 | +82 | 82 | 3 175 | +41 | 41 (32 + 9) |
| **Week** | **+504** | | **504** | **+225** | | **225** |

**Not one retrospective addition is visible in the whole week.** The 366 Ituri
treatment-centre deaths awaiting allocation *by health zone* are already inside the national
total, so they are not a backfill of undercount at all.

*Stock–flow calibration.* Averaging the batch flow over seven weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0,
≈0 cases) gives ≈ 39 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 78–117, against a missing stock of `6 604/0.568 − 6 604 ≈ 5 020` cases ⇒ a mechanical
β ≈ **0.016–0.023**.

→ **β ~ Beta, mean 0.08 (median 0.064; 90 % 0.021–0.22)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical
0.016–0.023 because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day, and INSP's own
harmonisations have added retrospective cases in Tshopo (14 → 15, 19 Aug) and Haut-Uélé (+1,
22 Aug) — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed 0.085 → 0.08
because a sixth consecutive absent week is six independent weeks of evidence that the large
reconciliations have stopped.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.568 + 0.064 × 0.432 = 0.596   (MC median 0.604)
q_DRC = 0.769 + 0.064 × 0.231 = 0.784   (MC median 0.789)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.604** (0.543–0.664) | 0.457–0.749 | **1.66×** (1.34–2.19) |
| deaths | **0.789** (0.733–0.837) | 0.636–0.892 | **1.27×** (1.12–1.57) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **10 940** (90 % 8 820–14 460) ⇒ ≈ **4 340 cases never captured**;
true deaths ≈ **4 020** (90 % 3 560–4 990) ⇒ ≈ **850 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 4 020/10 940 = **36.7 %** (MC median
37.4 %, 90 % 29.1–45.5 %), reproducing the benchmark 32.8 % × 1.14 = 37.4 % by construction of
the identity — while the *observed* confirmed CFR of 48.1 % is fully explained by ~40 % of cases
and ~21 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.31× better than cases** because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is still running
at scale (North Kivu swabbed 132 of 133 alerted bodies over 3–5 September, 44/44 and 43/43
without a single failure on 4 and 5 September, and 46, 51 and 64 bodies on the three preceding
days; Haut-Uélé swabbed all five bodies it was alerted to on 5 September). A case is captured
only if someone raises an alert, the alert is verified and validated, an investigation happens,
the person is transferred and a sample is collected and tested — and over the anchor week only
**53.9 %** of validated suspected cases were transferred to a CT/CTE, IPC rings were opened
around only **39.9 %** of Ituri's confirmed cases, contact listing ran at **14.4 per case
against a 40–60 target**, only **1 of Ituri's 11 strategic crossings** functioned,
**17–21 people refused isolation every single day**, **5 579 travellers refused screening or
handwashing in Ituri on 5 September alone**, three Tshopo cases could not even be located, and
North Kivu's test positivity doubled while the province took a third of the week's cases. Mild
and moderate illness is invisible to that funnel; a corpse in a monitored health zone usually is
not.

**Why the gap narrowed slightly on the death side this week.** The death factor moved *against*
the response (1.23× → 1.27×) for the first time since 28 July, and for a single coherent reason:
the death stream shifted into the low-capture channel (ρ 63.3 → 76.0 % on the flow, 0.581 → 0.595
cumulative-consistent) at the same moment as the epicentre's capture in that channel fell
(Ituri swab/alert 70.6 → 58.6 %, with **108 bodies buried unswabbed for community resistance**).

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it
is the same person), `z_c ~ Gamma(mean 1.30, 90 % up to 3.60)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.25, 90 % up to 0.74)` further never-ascertained deaths, truncated at
`z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 15 (data as of 23 August 2026) reports
Uganda as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable),
CFR 14.3 %**, while the MoH dashboard and Africa CDC report the confirmed 20 / 2 (CFR 10.0 %).
Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for the death
reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of three
dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of
2 242 samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 17.3 %; **594 of 604
alerts verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under
active monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected
cases reclassified after investigation, so no residual suspect backlog; four laboratories plus two
mobile laboratories; **3 525 persons tested** and 5 465 travellers screened; a 7-1-7 Early Action
Review completed; the outbreak **declared over on 28 July 2026**; and **63 days elapsed at the
anchor (79 at `forecast_date`)** since the last confirmed case of 21 June with no reintroduction
signal — WHO's report 15 records 38 consecutive days without a confirmed case since the last
patient was discharged on 16 July, with all contacts through follow-up and no further cases
detected. `z_c` is trimmed 1.32 → 1.30 and `z_d` 0.255 → 0.25 for that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from
DRC** through cross-border care-seeking and trucking, the last a truck driver symptomatic from
15 June who entered on 19 June and was isolated only on 20 June; informal cross-border movement
plus a documented DRC-side belief that "a cure is available in Uganda"; case 2 treated for
suspected malaria before recognition; contact-follow-up completeness reported inconsistently in
late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing presentation;
and WHO's continued assessment (23 August, rapid risk assessment of 20 August) that the risk of
cross-border reintroduction remains **high** given sustained transmission in eastern DRC, with
Uganda among the countries at particularly high risk of importation.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.917** (0.884–0.940) | 0.818–0.958 | **1.09×** (1.04–1.22) | ≈ 21.8 (20.9–24.5) |
| deaths | **0.660** (0.629–0.693) | 0.569–0.776 | **1.52×** (1.29–1.76) | ≈ 3.03 (2.6–3.5) |

**Why cases and deaths differ (Uganda) — and why the ordering is the *opposite* of DRC.** In DRC
the missing burden is mild cases that never presented, so cases are worse ascertained. In Uganda
the mild-case funnel was short and sensitive (urban Kampala metro, 0.89 % positivity, closed
contact lists, all suspects adjudicated), so only ~1–2 cases out of 22 are plausibly missing. The
death gap is not a surveillance gap at all but a **laboratory-confirmation gap on a single known
death**: WHO's probable death is a documented, epidemiologically linked fatality that never
obtained a positive laboratory result and is therefore excluded from the confirmed count of 2.
With a denominator of three, that one classification decision produces a 1.5× factor. The death
interval must be read as "the probable death counts, or it doesn't", not as a fine-grained
percentage.

## 6. What changed since the 2026-09-01 prior, and why

| Item | 2026-09-01 | 2026-09-08 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-30, 6 100 / 2 950, CFR 48.4 % | **2026-09-05, 6 604 / 3 175, CFR 48.1 %** | INSP SitRep N°114 (via `spread_summary.json`, `insp_fallback`); the CSV needed **no** column-shift corrections this week |
| In-repo corrections | 7 overrides, incl. 3 new column shifts and 1 source reconciliation | **1 override (2026-08-05 blank cells)** | the upstream sync (`68bbc95`) repaired every prior shift and adopted **2 744** for 25 August via `insp_parser_preferred_overrides`, confirming last week's judgement |
| Uganda anchor | 2026-08-16 | **2026-08-23** | WHO external situation report 15 (data as of 23 Aug) **restates** 20 / 2 confirmed + 1 probable / 1 probable, 38 case-free days |
| WHO vintage | ext. sitrep 14, data as of 16 Aug | **ext. sitrep 15, data as of 23 Aug** | WHO-derived quantities are 13 days behind the anchor; WHO and INSP agree exactly on 23 Aug (5 584 / 2 680) |
| Weekly incidence | 516 cases / 270 deaths (7 days) | **504 cases / 225 deaths (6 reporting days)** | 84 cases/day vs 74; deaths 37.5/day vs 38.6 |
| Crude CFR trajectory | monotone rise to 48.4 % | **peaked 48.6 % (31 Aug–1 Sep), fell to 48.1 %** | first sustained decline of the outbreak; weekly incremental ratio 44.6 % vs 52.3 % |
| Delay-adjusted CFR | 0.4996 | **0.4960** | lower crude CFR; censoring correction similar (effective denominator 96.9 % vs 96.8 %) |
| λ (severity uplift) | 1.14 | **1.14 (held)** | Ituri food support 93 → **96.7 %**, both dominant provinces' CFRs eased, 1 548 recoveries — offset by North Kivu over-saturated all week (115.0 % on 5 Sep, 51.7 % of patients in non-standard facilities), Bas-Uélé still without CTE or ambulance, Tshopo six days without safe blood, and 32.5 % of the week's cases in the 65.9 %-CFR province |
| **ρ (non-CTE share of reported deaths)** | 0.60 | **0.62** (sd 0.05 → 0.055) | anchor-week flow **63.3 → 76.0 %** (every day 72.7–78.1 %); 3 Aug–5 Sep pooled 61.8 → **64.2 %**; cumulative-consistent 0.581 → **0.595**; held below the flow because WHO's week to 23 Aug gives only 56.6 % |
| **`s` (non-CTE death capture)** | 0.75 (0.56–0.90) | **0.72** (0.53–0.88) | Ituri swab/alert **70.6 → 58.6 %**, burial/alert 84.5 → **71.4 %**, with **108 of 577 alerted bodies (18.7 %) unswabbed for community resistance** (42 on 1 Sep, 30 on 5 Sep) — partly offset by North Kivu at **132/133 = 99.2 %**; combined on comparable days 77.4 → 72.0 % |
| Case-funnel prior (strand 2) | 0.58 (0.32–0.82) | **0.58 (held)** (0.31–0.82) | alert verification 85.6 → **90.1 %**, 100 % investigation on all six days, contact follow-up above threshold every day, Ituri household decontamination 82.9 → **94.0 %** — against IPC ring opening 49.4 → **39.9 %**, transfer flat at 53.9 %, **North Kivu positivity 9.3 → 18.1 %**, a 61st health zone, 5 579 refusals of screening/handwashing in Ituri on 5 Sep, 17–21 daily refusals of isolation, and alert volume swinging ±50 % |
| κ | 0.962 | 0.963 | fixed pre-detection deficit diluted by a 7.6 % larger cumulative |
| **Backfill credit β** | 0.085 (0.023–0.23) | **0.08 (0.021–0.22)** | batch reconciliation now absent **six** weeks running; **zero** retrospective additions over 31 Aug–5 Sep |
| **DRC cases factor** | 1.63 (1.32–2.13) | **1.66 (1.34–2.19)** | current-gap factor 1.73 → **1.76**: the death gap widened and dragged strand 1 with it, only partly offset by the CFR reversal (p/q 0.746 → 0.751) |
| **DRC deaths factor** | 1.23 (1.10–1.49) | **1.27 (1.12–1.57)** | current-gap factor 1.26 → **1.30**: ρ up **and** `s` down, so nothing cancels — the first adverse move on deaths since 28 July |
| **Uganda cases factor** | 1.09 (1.04–1.22) | **1.09 (1.04–1.22)** | counts unchanged; the lengthening closure (63 days past the last case at the anchor, 79 at `forecast_date`) trims `z_c` |
| **Uganda deaths factor** | 1.52 (1.29–1.76) | **1.52 (1.29–1.76)** | unchanged mechanism: WHO's probable death against a denominator of three, restated in report 15 |

Direction of travel for DRC: **after two weeks of marginal improvement, ascertainment
deteriorated this week — and the deterioration is on the death side.** The current-gap factors
moved 1.73 → **1.76** (cases) and 1.26 → **1.30** (deaths). The proximate causes are all in-repo
and mutually consistent: community resistance to post-mortem swabbing exploded in the epicentre
(108 bodies buried unswabbed against 9 the week before), the community-death share jumped to
76 %, North Kivu's test positivity doubled while the province took a third of the week's cases,
ring opening around confirmed cases fell to 40 %, refusals of screening at Ituri's crossings ran
into the thousands on rumours of poisoning, and three Tshopo cases could not be located at all —
while alert verification, suspect investigation, contact follow-up and household decontamination
all improved, and the cumulative CFR turned down for the first time. The published (permanent)
factors move a little less than the current-gap factors because the smaller backfill credit works
in the opposite direction. Both views are stated so a reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this
   setting truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of
   54.8 %), then `p/q → 1` and case underreporting collapses toward the death figure (~1.27×). If
   the true CFR is at or below the pooled 32.8 %, case underreporting rises above 1.9×. This
   drives the 90 % interval of 1.34–2.19.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set
   β = 0 and the DRC factors are **1.76 (cases) and 1.30 (deaths)**; set β at its 95th percentile
   (0.22) and they are **1.50 and 1.21**. It is calibrated from seven WHO/INSP weeks — one with a
   large reconciliation, six with none — and an assumed 2–3-week lag the repository does not
   measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment).
5. **The ρ jump could be partly compositional rather than a real shift in where people die.**
   Three readings are consistent with the data: (i) genuine deterioration in early detection and
   referral; (ii) an artefact of intra-CTE death *reporting* lagging — the 366 unallocated Ituri
   CTE deaths show intra-CTE mortality is the part of the stream with an administrative backlog;
   (iii) the shift of incidence into North Kivu, where most death alerts historically arise in
   *health-care facilities* (75.5 % of alerts on 12 August) rather than at home, and which WHO
   classifies as community deaths. Reading (ii) would mean ρ is overstated and `q` understated.
   This is the main reason ρ is centred at 0.62 rather than at the 76 % flow.
6. **`s` is not directly measured**, and its two provincial inputs now disagree by 40 points
   (Ituri 58.6 % vs North Kivu 99.2 %). Both are computed over reporting health zones only, and
   Bas-Uélé, Haut-Uélé, Tshopo and South Kivu contribute single-figure denominators or nothing.
   A true capture–recapture estimate would need two overlapping line lists — safe-burial records
   versus the DHIS2 confirmed list — which the repository does not contain and which remains the
   single highest-value missing dataset here.
7. **Ituri's resistance spike may not persist.** The 42 unswabbed bodies of 1 September fell to
   11, 9 and 7 on the following three days before rebounding to 30 on 5 September. If the mean
   reverts to ~10/day, `s` belongs nearer 0.75 and the death factor nearer 1.24×. The week's
   average is used, not its worst day.
8. **The alert flow itself is of questionable reliability this week.** INSP demanded "a
   verification of the completeness and of the temporal scope of the reporting" after the 50.2 %
   alert surge of 31 August, and the volume then swung −30 %, +53 %, −31 %, +20 %, −24 %. Every
   ratio computed on alert denominators (swab/alert, burial/alert, verification, transfer)
   inherits that instability.
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al. *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. No BDBV serosurvey exists for the present outbreak.
10. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from relatively
    good in Ituri on the case side (CFR 45.0 %, 80.6 % of the caseload, positivity 17.3 %) but now
    poor on the death side (swab/alert 58.6 %); to the mirror image in North Kivu (CFR 65.9 %,
    positivity 18.1 %, beds >100 % all week, but swab/alert 99.2 %); to essentially unmeasured in
    Haut-Uélé (contact follow-up 70.1 % on 5 Sep, absent from four report pillars for four
    consecutive days, five crossings unable to transmit for want of a connection), Tshopo
    (follow-up 59.8–73.9 %, 12–18 of 30 control points activated, rings impossible around three
    cases) and **Bas-Uélé (follow-up 61.7–70.4 %, no treatment centre, no ambulance, IPC scores
    of 7.5–47 %, no suspected case investigated within 24 h on 5 Sep)**. The single national
    number is a burden-weighted average dominated by Ituri.
11. **The funding/strike and mobility cluster is visibly degrading indicators** — up to eight
    Ituri points of control were on strike for want of payment during the week, advanced-strategy
    vaccination teams in Haut-Uélé and Bas-Uélé have no transport, and two Ituri ambulances are
    out of order. If it persists it will degrade both funnels; the parameters price in only its
    observed effect to date.
12. **WHO and INSP now disagree on the community-death share.** WHO's 56.6 % for the week to
    23 August against INSP's ≈61 % daily itemisation over the same days, and 76 % on the anchor
    week, is an unreconciled divergence between two authoritative sources on the single most
    influential input to `q`. Following INSP's flow in full would put ρ near 0.72 and the death
    factor near 1.38×; following WHO would put it near 0.57 and the factor near 1.22×. The
    published 1.27× sits between them by construction.
13. **Compassionate ERVEBO is an unquantified wildcard.** ERVEBO is licensed against *Zaire*
    ebolavirus and WHO states it should not be used programmatically for Bundibugyo virus. It is
    being given to frontline workers in the newest, smallest foci (Buta, Kisangani), it went into
    stockout at Buta on 5 September, and it cannot affect the cumulative counts at this anchor;
    λ is not moved for it.
14. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read
    as "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained
    percentages. The episode has been formally closed since 28 July, and its anchor now rests on
    WHO's 23 August restatement rather than on an absence of new counts.
15. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `scripts/underreporting_2026-09-08_model.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.958, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped,
to within rounding (tolerances 0.0015 and 0.006), for all four (country, metric) pairs;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; 6 rows per country; one consistent
`anchor_date` per country (DRC 2026-09-05, Uganda 2026-08-23); case and death reporting rates
differ materially in both countries and in **opposite directions** (DRC 0.604 vs 0.789; Uganda
0.917 vs 0.660); DRC and Uganda differ materially on both metrics; header matches the
specification exactly and carries no `horizon` / `days_from_anchor` column; every figure traces to
an in-repo file or to a cited published source.
