# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-09-22
**Output:** `forecasts/underreporting/2026-09-22_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `forecasts/underreporting/2026-09-22_underreporting_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will
never be captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate,
**not** a four-week forecast of counts, regime or spillover, and there are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv` … `2026-09-15_full.csv` and
`reasoning/2026-09-15_underreporting-full.md` — used as a prior and explicitly compared against
in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-09-19** | **7 672** | **3 699** | `data/spread-summaries/spread_summary.json`: "**INSP's situation report N°128 for the reporting day of 19 September 2026** records 58 new confirmed cases nationally, including 13 community deaths confirmed by post-mortem swab, together with 10 confirmed intra-CTE deaths, taking the cumulative national total to **7,672 confirmed cases and 3,699 confirmed deaths (case fatality 48.2%)**" |
| Uganda | **2026-09-06** (unchanged) | **20** | **2** | **WHO external situation report 17, data as of 6 September 2026** (`spread_summary.json`), the most recent restatement: Uganda's status **ended**, cumulative totals unchanged at **20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death (21 cases, 3 deaths, CFR 14.3%)**. Identical confirmed counts in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date` 2026-07-28). **WHO's external situation report 18 (data as of 13 September) is in the repository but covers DRC only, so the Uganda anchor does not advance** |

**Crude confirmed CFR, DRC, at the anchor:** 3 699 / 7 672 = **48.21 %** (INSP states 48.2 %).

**Supporting DRC figures at the anchor** (INSP SitRep N°128 via `spread_summary.json`): 58 new
confirmed cases and 23 confirmed deaths in 24 h (**13 community deaths confirmed by post-mortem
swab, 10 inside treatment centres**); **63 of 167 health zones (37.7 %)** and 246 of 3 104 health
areas (7.9 %) across **seven** provinces after Dungu (Haut-Uélé) was added on 18 September;
provincial split **Ituri 5 913 / 2 703 (CFR 45.7 %, 77.1 % of the national caseload)**,
**North Kivu 1 402 / 850 (60.6 %)**, Haut-Uélé 307, Tshopo 39, Bas-Uélé 7, South Kivu 3,
Sud Ubangi 1. The provincial case cumulatives reconcile **exactly** to the national 7 672
(5 913+1 402+307+39+7+3+1 = 7 672; asserted in the model script).

**Supporting Uganda figures** (`numerical_data_uganda_numerical_values.csv`): 18 recoveries,
15 imported / 5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of
which 821 completed 21 days, 604 alerts of which 594 verified, 3 525 persons tested,
5 465 travellers screened.

### 1.1 In-repo data corrections applied

* **The anchor day is one day ahead of the numeric CSV.**
  `data/processed/DRC_numerical_data_daily.csv` ends at **2026-09-18 with 7 614 / 3 676**
  (`DRC_numerical_data_daily_metadata.json` → `insp_fallback`: report_number **127**,
  `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`). INSP SitRep **N°128** for 19 September,
  carried in `spread_summary.json`, gives 7 672 / 3 699. The two are the same source and
  reconcile to the unit: 7 614 + 58 = 7 672 and 3 676 + 23 = 3 699. The 2026-09-19 row is
  therefore added as an explicit `OVERRIDES` entry in the model script, exactly as the
  2026-08-05 blank row has been since August. Using the freshest INSP report is what
  "latest reliable reported counts" means here; nothing in the estimate depends on the choice
  (anchoring on 18 September changes the published factors by < 0.01).
* The CSV rows for **13–18 September** carry `7258/3510, 7345/3545, 7404/3577, 7475/3605,
  7541/3639, 7614/3676`, matching INSP sitreps n°122–127 and — on 13 September — **WHO external
  situation report 18** to the unit; the whole series is monotone in both cumulatives.
* **One older override remains:** 2026-08-05 has blank case/death cells; SitRep n°083 gives
  **4 053 / 1 850 (CFR 45.7 %)**. Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28,
  07-16, -28 and -29; the incidence reconstruction linearly interpolates the cumulative across
  those gaps.
* `parser_preferred_dates` still resolves the two known GitHub/INSP same-date conflicts
  (2026-08-08 and 2026-08-25) in favour of the INSP PDF parser.

### 1.2 Source reconciliation on matching dates

**WHO and INSP now agree exactly, on counts *and* on the composition of mortality.**

1. **Counts.** WHO external situation report 18 (data as of 13 September) gives **7 258 confirmed
   cases and 3 510 confirmed deaths (CFR 48.4 %)** and states that **572 confirmed cases and 284
   confirmed deaths** were added since report 17. The in-repo CSV row for 13 September is
   7 258 / 3 510 to the unit, and 7 258 − 6 686 = 572, 3 510 − 3 226 = 284.
2. **Community-death share — last week's second-largest uncertainty is now closed.** WHO reports
   for the week 7–13 September that community deaths fell **207 → 193 (−6.8 %)** while deaths
   **inside treatment facilities rose 69 → 91 (+31.9 %)**, i.e. a community share of
   193/284 = **68.0 %**. INSP's own daily itemisation over exactly those seven reporting days
   sums to **193 community and 91 intra-CTE deaths** — the same two numbers. The WHO/INSP
   divergence on ρ that has been carried as an uncertainty since 2026-08-25 is now resolved,
   not merely bracketed.

Two residual divergences are carried as uncertainties rather than reconciled away:

1. **A denominator change in North Kivu's bed occupancy.** Up to 14 September INSP reported all
   hospitalised patients against 220 beds (145.6 % on 13 September, 152.6 % on 14 September);
   from 15 September it reports only patients in **standards-compliant structures** against
   **228 beds** (94.7 %, 96.9 %, 95.2 %, 98.2 %, 95.6 % on 15–19 September). The province's
   *total* patient load did not fall (332, 348, 373, 376, 403, 392, 376). The apparent
   decompression is therefore partly a measurement change, which is why λ is trimmed by only
   0.02 (§3.2).
2. **The published transfer denominator for 17 September is an outlier.** INSP reports "1 329
   validated as suspected cases" that day against 351–427 on every other day of the week. The
   pooled transfer rate is computed excluding it and the inclusive figure is reported alongside
   (§3.5).

Qualitative evidence comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `health_system`, `security_access`,
`population_mobility`, `funding_resources`, `risk_assessment`),
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak figure in this document comes from the web**; the web was used only to
re-verify the published methods and benchmarks cited in §3 (both re-read off source this run —
the epiverse-trace `cfr` vignette for the Nishiura denominator correction and the Izudi &
Bajunirwe meta-analysis for the BDBV CFR benchmark; links inline).

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active` with last confirmed case 2026-09-19.
  Daily confirmations over the anchor week were 58, 87, 59, 71, 66, 73, **58** (**472 in seven
  reporting days**, against 596 the week before, −20.8 %) with **224 confirmed deaths** (300
  before). WHO's report 18 records **1 674 confirmed cases in the most recent 21 days against
  1 782 in the preceding 21 (−6.1 %)**, a national decline that masks a redistribution:
  **Ituri −25.0 % (1 338 → 1 004)**, Haut-Uélé −16.7 % (120 → 100), **North Kivu +76.1 %
  (314 → 553, its highest incidence since the start of the outbreak)**. An **eighth** health-zone
  front opened on 18 September with **Dungu (Haut-Uélé), which borders South Sudan**; INSP's key
  messages for 18 and 19 September now call for cross-border surveillance with South Sudan. The
  outbreak remains a PHEIC.
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries
  Uganda as `status: ended`; the **MoH declared the outbreak over on 28 July 2026**, with no
  confirmed case since 21/22 June. WHO's report 17 (data as of 6 September) records no new case
  or death; report 18 does not mention Uganda.
  *Judgement call (unchanged since 2026-08-04):* under a strict reading of "active/ongoing
  transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired**, in two
  districts, with health-worker infections — and (b) the completeness of its now-frozen
  cumulative totals remains a meaningful, estimable quantity. Its six rows must be read as a
  **retrospective ascertainment estimate for a closed episode**, not as an active-transmission
  nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician
  returning from Bunia, notified 24 June 2026), recovered, no secondary transmission; WHO lists
  France's status as **ended**.
* **Germany** — one medically evacuated responder treated at Frankfurt University Hospital;
  medevac only, no local transmission.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so
  no underreporting estimate is meaningful for them.
* **Maniema is *not* an affected province** and is excluded: a body intercepted at the Kindu
  point of entry on 5 September was initially reported positive "because of an error in the
  communication of the result", and the INRB has since refuted it — the final result is negative
  (`context_summary.json`, `surveillance_data_quality`, Maniema).
* **South Kivu** remains inside the DRC estimate but contributes essentially nothing: 3
  cumulative cases, last confirmed case 29 May, and WHO's report 18 names it the only one of the
  seven provinces **without active transmission**; it transmitted no alert data at all for
  18 September. **Sud Ubangi** is inside the DRC estimate and now transmits *intermittently*: it
  reported alert data on 13, 15, 17 and 18 September (3, 3, 15 and 50 alerts) but carried every
  alert indicator as "not available" again on 14, 16 and **19 September**, and it still appears
  in none of the report's point-of-entry sections.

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
recover (§3.6). Everything is propagated by Monte Carlo (600 000 draws, seed 20260922).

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
reference (<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>; the
formula and the citation were both re-read this run).

* Crude CFR 0.4821 → **delay-adjusted CFR = 0.4936** at `w0 = 0.615, μ = 6 d`.
  Effective denominator **7 494 of 7 672 reported cases (97.7 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and smaller than last week (97.1 %)
  because incidence fell.
* Sensitivity: 0.4872 (`w0 = 0.75, μ = 4 d`) to 0.5070 (`w0 = 0.46, μ = 9 d`).
* Sampled as **N(0.4936, 0.025) truncated [0.42, 0.60]**.

**The crude confirmed CFR is still on its plateau, and the incremental ratio fell.** On the
reconciled in-repo series: 48.26 % (12 Sep) → 48.36 % (13) → 48.26 % (14) → 48.31 % (15) →
48.23 % (16) → 48.26 % (17) → 48.28 % (18) → **48.21 % (19 Sep)**. The week's **incremental**
ratio is **224 deaths per 472 cases = 47.5 %**, down from 50.3 % the week before. The two
dominant provinces converged: **Ituri's incremental case fatality was 144/298 = 48.3 %** and
**North Kivu's 64/133 = 48.1 %** (against 55.7 % and 47.2 % the week before). Net, `p/q` moves
only from 0.749 to **0.742**, and the move is driven by λ, not by the observed CFR.

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species
60.6 % [51.6–69.4]; Zaire 66.6 % [55.9–76.8]; Sudan 48.5 % [38.6–58.4]; Taï Forest 0 % [0–97.5]).
*Source (re-verified off source this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola
disease, 1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>).

Supporting primary BDBV benchmarks (web, cited as background):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 36 confirmed + 21 probable + 5 suspect = 62
  cases, 34 deaths, **CFR 54.8 %**; **ETC-treated confirmed 9/18 = 50.0 %**, community cases
  55.9 % (community *probable* 93.8 %, community-detected *confirmed* 22.2 %).
  Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333,
  doi:10.1371/journal.pone.0129333. The cleanest illustration of the mechanism modelled here:
  *how* a case is detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.

The pooled 32.8 % (sampled as N(0.328, 0.0367) from its 95 % CI) is multiplied by a **severity
uplift λ ~ N(1.12, 0.12) truncated [0.85, 1.60]** — **trimmed 1.14 → 1.12** for the first time
in five weeks:

*Downward (why λ fell)*
* **Incidence swung back to the lower-fatality province.** Ituri took **298 of the week's 472
  confirmations (63.1 %)** against 48.5 % the week before, while North Kivu's share fell
  **45.1 % → 28.2 %** (133 cases, **−50.6 %** week on week). Ituri's cumulative CFR is 45.7 %,
  North Kivu's 60.6 %.
* **North Kivu's cumulative CFR continued to ease 61.9 % → 60.6 %**, and the share of its
  patients managed **outside** standards-compliant structures eased 49 % → 42.0 %.
* **Ituri's beds were never the constraint:** 46.5 %, 47.8 %, 45.4 %, 43.5 %, 42.4 %, 42.8 %,
  **43.3 %** occupancy on 13–19 September (439 patients for 1 015 beds on 19 September, after
  85 admissions against 74 exits). Haut-Uélé 43.5–55.9 % of 134–138 beds, Tshopo 19.4–38.7 % of
  31 beds. WHO records **49 treatment centres/units with 1 390 active beds** and national
  occupancy **66.3 %** on 13 September.
* **The first specific/prophylactic treatment was administered.** INSP records the start of
  prophylactic and specific treatment at the **Isiro CTE on 12 September 2026** by the INRB team,
  with informed consent being obtained from positive patients for the addition of a new molecule,
  and the ORACLE-BDBV trial protocol under analysis (`pharma_summary.json`).
* **Laboratory network 25 → 26 active laboratories**, capacity **>3 180 → >4 700 samples/day**,
  new capacity at Butembo via a Ugandan mobile laboratory.
* Cumulative recoveries reached **1 798** (in-repo CSV, 16 Sep) against 1 671 a week earlier.

*Upward (why λ is still above 1)*
* **No licensed BDBV vaccine and no proven therapeutic** at scale; WHO states ERVEBO should not
  be used programmatically against Bundibugyo virus. The Isiro treatment start is a single site.
* **North Kivu's "decompression" is partly a measurement change** (§1.2): the occupancy
  denominator switched on 15 September from all hospitalised patients / 220 beds to
  standards-compliant patients / 228 beds, while the province's total patient load rose from
  332 to 403 before easing to 376. **No bed at all was free at Butembo or Katwa on any day.**
* **Ituri's Nizi, Mambasa, Lolwa, Kilo, Mangala and Mandima sites were saturated on the
  suspected-case side** on 17–19 September; 33–40 Ituri inpatients were in a critical state.
* **Structural gaps unchanged or worse:** the **Isiro CTE construction is still suspended**;
  Bas-Uélé still has neither CTE/CT nor ambulance (a confirmed case cared for at the Ganga
  general referral hospital every day of the week); Tshopo has no safe blood, a limited technical
  platform, its Makiso-Kisangani incinerator out of order, IPC-kit coverage of health
  establishments down to **37.6 % (35/93)** and a provisional closure of the DHK establishment
  under consideration; Haut-Uélé's **Matali secondary hospital has lost >90 % of new antenatal
  cases, 80 % of caesareans and 40 % of chronic-patient follow-up**.
* **Payment failures are now interrupting operations:** 86.6 % of North Kivu's IPC/WASH pillar
  are off the payment list; its Biena, Masereka, Kyondo, Mabalako and Vuhovi health zones are
  uncovered by decontamination "for lack of training and motivation of the dedicated teams"; a
  **strike of Nizi's decontamination teams** over non-payment (14 Sep) and demotivation from
  unpaid arrears in Ituri (16 Sep).

→ **CFR_true = 0.366 (50 % 0.329–0.405; 90 % 0.281–0.465)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.742 (90 % 0.563–0.958)** (0.749 last week), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

**The laboratory cross-check moved sharply and in opposite directions in the two burden
provinces.** New samples analysed / positives, 13–19 September (`npi_summary.json`):

| Province | samples | positives | positivity | previous week |
|---|---|---|---|---|
| **Ituri** | 1 311 (187/day) | 298 | **22.7 %** | 14.1 % (306/day) |
| **North Kivu** | 1 095 | 133 | **12.2 %** | 24.4 % |
| Haut-Uélé | 157 | 28 | 17.8 % | 6.1 % |
| Tshopo | 48 | 11 | 22.9 % | — |
| Bas-Uélé | 23 | 2 | 8.7 % | — |

Three-province pooled positivity rose **15.9 % → 17.9 %**; the **case-weighted** figure across
the burden provinces rose **18.2 % → 18.8 %** (0.631 × 22.7 % + 0.282 × 12.2 % + 0.059 × 17.8 %).
**The epicentre's testing net narrowed:** Ituri confirmed essentially the same number of cases
(298 vs 289) from **39 % fewer samples**, i.e. it is testing only those already very likely to be
positive. National throughput was ~371 samples/day against **>4 700/day of capacity** — capacity
is not the constraint; whom the system reaches is.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths.**

| Measurement | Value | Source |
|---|---|---|
| INSP daily community vs intra-CTE split, 13 Sep | 23/35 = 65.7 % | `spread_summary.json` (SitRep n°122) |
| 14 Sep | 26/35 = 74.3 % | n°123 |
| 15 Sep | 16/32 = **50.0 %** | n°124 |
| 16 Sep | 18/28 = 64.3 % | n°125 |
| 17 Sep | 16/34 = **47.1 %** | n°126 |
| 18 Sep | 25/37 = 67.6 % | n°127 |
| 19 Sep | 13/23 = 56.5 % | n°128 |
| **Pooled anchor week 13–19 Sep** | **137/224 = 61.2 %** (68.3 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug–19 Sep** | **1 178/1 830 = 64.4 %** | arithmetic |
| **WHO, week 7–13 Sep** | community deaths **207 → 193 (−6.8 %)**, treatment-facility deaths **69 → 91 (+31.9 %)** ⇒ implied community share **193/284 = 68.0 %** | `pharma_summary.json`, `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths occur outside designated treatment facilities | `context_summary.json` |

Every one of the seven daily splits reconciles to the cumulative death increment
(23+12 = 35 = 3 510−3 475; 26+9 = 35; 16+16 = 32; 18+10 = 28; 16+18 = 34; 25+12 = 37;
13+10 = 23), so the split is not an artefact of partial reporting. **And INSP's itemisation over
7–13 September sums to exactly WHO's 193 community / 91 facility deaths**, so the two authorities
are now identical rather than merely bracketing (§1.2).

WHO's operational definition matters: a "community death" is any death occurring outside a
*designated* Ebola treatment facility, "including at home, in the community or in another
(non-Ebola) health facility", and **approximately 30 % of them occur in non-designated health
facilities**.

Cumulative-consistent arithmetic:
`(0.554 × 1 707 + 0.644 × (3 699 − 1 707)) / 3 699 = (945.7 + 1 282.3)/3 699 =` **0.602**
(0.602 last week), where 0.644 = 1 178/1 830 is the pooled community share of every death INSP
itemised between 3 August and 19 September.
→ **ρ ~ N(0.615, 0.05) truncated [0.46, 0.80]** (down from 0.625, sd held at 0.05). Trimmed
because the *flow* has now fallen for two consecutive weeks (76.0 → 68.3 → 61.2 %) and because
the mechanism is corroborated from the other side: **WHO records facility deaths rising 31.9 %
while community deaths fell 6.8 %** — the death stream is migrating *into* the well-captured
channel. It is not trimmed further because the cumulative-consistent value pins it at 0.602 and
the daily flow is volatile (50.0 % on 15 September against 74.3 % on 14 September).

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

*Upward evidence*
* **Ituri improved, with its alert base rising sharply at the end of the week.** Safe-burial alerts / burials carried out /
  bodies swabbed: 68/65/54 (13 Sep), 79/61/54, 83/66/61, **104/80/69** (18 Sep), 99/81/67
  (19 Sep) — 16–17 September are not itemised with denominators.
  → **swab/alert 305/433 = 70.4 %** (66.9 % at the previous anchor) and **burial/alert
  353/433 = 81.5 %** (80.6 %). The alert base averaged **86.6/day against 88.7/day** the week
  before, but rose sharply at the end of the week (**104 and 99 alerts on 18–19 September**).
* **North Kivu remains near-complete**: 56/53/51 (13 Sep), 58/61/58 (15 Sep, 100 %), 56/51/56
  (16 Sep, 100 %), 61/58/60 (17 Sep, 98.4 %, the one failure at Katwa for community resistance in
  the Vihole health area), and 53 burials with 42 of 44 bodies swabbed (18 Sep, 95.5 %).
  → on the four days with alert denominators, **225/231 = 97.4 %**.
* **Pooled across both dominant provinces on their reporting days: 530/664 = 79.8 %** (76.1 % on
  comparable days at the previous anchor). Death-weighted across provinces
  (0.643 × 70.4 % + 0.286 × 97.4 % + 0.071 × 48.5 %) = **76.6 %**.

*Downward evidence — permanent losses that persist, concentrated at the periphery*
* **Haut-Uélé is the drag**: 33 safe-burial alerts over 13–18 September but only **16 swabs
  (48.5 %)**, including **14 alerts and just 4 burials on 17 September** with two refusals at
  Tely (Isiro); a body intercepted at the **PK10 Poko-road control point was forcibly recovered
  by the family before swabbing** on 17 September (0 % of the province's intercepted bodies
  swabbed that day, against 100 % for the three intercepted in North Kivu); refusals of swabbing
  by families and threats against the response teams at Isiro on 18 September.
* **Ituri losses continue**: 9 bodies unswabbed at Mandima on 13 September for lack of inputs and
  teams and family refusal; **10 at Fataki and Mandima on 15 September** for the same reasons;
  **12 of 79 (15.2 %) unswabbed on 19 September**; resistance at Bambu, Komanda, Nia-Nia and
  Mangala.
* **Tshopo notified five resistances of which only two were broken** (17 and 19 September) and
  bodies continue to move between health zones outside the control of the response (a body
  intercepted at Uguro, Mahagi, could not be swabbed on 14 September).
* **Sud Ubangi** swabbed 1 of its 2 burial alerts (18 September) and transmitted **no alert data
  at all on 19 September**; **South Kivu** transmitted no alert data for 18 September.

→ **`s` ~ Beta, mean 0.77 (90 % 0.60–0.90)** (2026-09-15 prior 0.75, 90 % 0.57–0.89); raised
because the burden-weighted combined ratio improved 76.1 → 79.8 % on a comparable alert base, but
deliberately held **below** the death-weighted 76.6 %+ that the provincial ratios alone would
support, for the reason in §3.3.1.

#### 3.3.1 Capture–recapture bound on the burial-alert denominator (new this run)

Every ratio above is conditioned on a body having generated an alert. Ituri offers two partially
overlapping capture streams for deaths in the anchor week:

* **stream A** — the safe-burial pillar: **433 SDB alerts**;
* **stream B** — the community-engagement pillar: **269 death alerts** (42, 8, 45, 40, 21, 51, 62
  on 13–19 September), reported from only **8–15 of the province's 28 health zones (29–54 %
  completeness)**.

The overlap `m` is not published, so a Chapman estimator
`N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound**:

| assumed overlap `m` | N̂ deaths signalled | swab coverage 305/N̂ |
|---|---|---|
| 269 (B fully nested in A) | 433 | **70.4 %** |
| 240 | 485 | 62.9 % |
| 200 | 582 | 52.4 % |
| 150 | 775 | 39.4 % |

Only the fully-nested case reproduces the observed swab/alert ratio. Any genuine
non-overlap — and the community pillar's 29–54 % zone coverage guarantees some — pushes true
capture **below** the observed ratio. This is a sensitivity, not an estimate, and it is the
reason `s` is set at 0.77 rather than at the 0.80+ the provincial ratios would otherwise
support, and why its lower 5th percentile is held at 0.60. A proper capture–recapture estimate
would need the two line lists with their overlap, which the repository does not contain and
which remains the single highest-value missing dataset here.

**`κ` — residual loss ~ N(0.965, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period
(the cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically linked but
never laboratory-confirmed and therefore excluded from the confirmed count. Nudged from 0.964
because that fixed pre-detection deficit is now diluted by a cumulative death count 6.4 % larger
than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths
`= a·T_c`, the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.615 × 0.97) / (0.385 × 0.77) = 0.59655 / 0.29645 = 2.012
q_gap = κ · (a + s·R)/(1 + R) = 0.965 × (0.97 + 0.77×2.012)/3.012
      = 0.965 × 2.5194/3.012 = 0.965 × 0.8364 = 0.8071
```

→ **q_gap (current death gap) = 0.808 (50 % 0.758–0.850; 90 % 0.674–0.899)**, i.e. a current-gap
death factor of **1.24×**, against 0.791 / 1.26× last week. Both inputs moved the same way this
time: `s` rose *and* ρ fell.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.808 × 0.742 ≈ 0.599` → MC median **0.592
(90 % 0.421–0.798)**.

This is the outbreak's own signal. WHO's report 18 endorses the direction from the operational
side: it notes "gaps along the alert-management cascade in ensuring that investigated suspected
cases are promptly isolated and referred", with only **50.4 %** of investigated suspects
transferred within 24 h, and its contact-tracing performance **below the 95 % target** at 85.6 %.

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.575 (90 % 0.31–0.81)** — **nudged up from 0.570**. The funnel improved markedly at
the *ring* and *contact-elicitation* stages, but the epicentre's testing net narrowed sharply and
transfer to care fell further, so the net movement is small.

*This outbreak's funnel metrics over the anchor week (13–19 September 2026, seven reporting days)*

| Indicator | Value | Direction |
|---|---|---|
| **IPC rings opened around confirmed cases, Ituri** | 29/41 (70.7 %, 17 Sep), 27 rings at a 61.3 % opening rate (⇒ 44 expected, 18 Sep), 23 at 62.0 % (⇒ 37 expected, 19 Sep) → pooled **79/122 = 64.8 %** against 34.7 % the week before, with decontamination around the rings actually opened near-complete (152/154 = 98.7 %, 69/72 = 95.8 %, 42/48 = 87.5 %) | **much better** |
| **Contact elicitation** | **32 958** contacts under follow-up (19 Sep) for the **1 631** cases notified in the previous 21 days (7 672 − 6 041) = **20.2 per case** (15.9 last week), i.e. **34–50 % of the 40–60 per case Africa CDC targets** | **better**, still a third to a half of target |
| **National alert verification** | 1 766/1 965 (89.9 %), 1 568/2 022 (77.5 %), 1 963/2 590 (75.8 %), 1 922/2 222 (86.5 %), 2 507/2 819 (88.9 %), 1 447/1 852 (78.1 %), 2 132/2 399 (88.9 %) → pooled **13 305/15 869 = 83.8 %** against 81.7 %. WHO independently: 11 366/13 709 = **82.9 %** for 7–13 Sep, *down* from 89.4 % | **slightly better** |
| **Investigation of validated suspected cases** | 351, 408, 423, 417, —, 360, 417 of 351, 413, 423, 417, —, 360, 427 → **2 376/2 391 = 99.4 %** (100 % the week before). WHO: **2 720/2 845 = 95.6 %**, down from 100 % | **slightly worse** |
| **Transfer of validated suspects to a CT/CTE** | 189, 207, 185, 202, (201), 183, 179 → **1 145 of 2 391 = 47.9 %** excluding 17 September, whose published denominator of 1 329 validated is a three-fold outlier (36.2 % if included). WHO independently: **1 370/2 720 = 50.4 %**, down from 53.2 %, and calls out "gaps along the alert-management cascade" | **worse — below half for a second week** |
| **National contact follow-up (threshold 85 %)** | 78.6 % (13 Sep), 89.3 %, 87.4 %, 87.6 %, 87.2 %, 87.8 %, **79.9 % (19 Sep)** → pooled **188 534/220 431 = 85.5 %** against 87.6 %. WHO: weekly average **86.9 % → 85.6 %**, against its own target of ≥95 %. Provincial floors on 19 Sep: Haut-Uélé **73.6 %**, Ituri 79.2 %, North Kivu 81.4 % | **worse** |
| **Contact-denominator instability** | INSP's own `surveillance_data_quality` entry for 14 Sep: the national base moved 35 158 → 32 094 → 29 873 → 31 902 → 30 541 → 32 958 in six days while each report described the rate as "stable"; on 19 Sep the base rose 8 % and the published rate fell 87.8 → 79.9 % | **caveat on every ratio above** |
| **Apparent test positivity** | **Ituri 298/1 311 = 22.7 %, up from 14.1 %, on 39 % fewer samples**; North Kivu 133/1 095 = **12.2 %, down from 24.4 %**; Haut-Uélé 28/157 = 17.8 % (6.1 %); case-weighted **18.2 % → 18.8 %** | **net worse — the epicentre's net narrowed** |
| **Community-alert notification, North Kivu** | 320/450 (71.1 %, 13 Sep), 214/450 (47.6 %), 201/450 (44.6 %), **157/450 (34.9 %, 16 Sep)**, 272/450 (60.4 %), 300/450 (67 %) → pooled **1 464/2 700 = 54.2 %** (≈54 % before); only 14.7–30.6 % of the 4 750 people targeted engaged on any day | flat and low |
| **Points of entry / control** | volumes very high and yield ~zero: 4 alerts from 260 546 travellers (14 Sep), 3 from 262 535 (16 Sep), 5 from 291 557 (17 Sep), 3 from 265 594 (19 Sep); transfer refused at the Dele and Bey control points; reporting completeness nonetheless reached **96.2 % (101/105)** on 19 Sep; Avakubi still closed for insecurity; strikes and threats against providers on the Butembo axis with no security support | completeness better, **yield still ~zero** |
| **Absconding / refusal of care** | the confirmed case that escaped the Tshopo CTE **remained at home on every day of the week**; a Bas-Uélé patient escaped isolation on 12 Sep; refusals of contact listing and of investigation at the DHK establishment (Tshopo) and at Butembo and Biena (North Kivu); "insatisfaction with case management at the treatment centre" listed among North Kivu's persistent community challenges (16 Sep) | worse |
| **Geographic extension** | **Dungu (Haut-Uélé), affected 18 September, borders South Sudan**; INSP adds cross-border surveillance with South Sudan to its key messages. WHO's two-week invasion-risk forecast (13 Sep) names 20 unaffected health zones at elevated risk, concentrated in Ituri and Haut-Uélé | **worse** |
| **Reporting completeness** | Ituri's community-engagement pillar reported from only **8–15 of 28 health zones (29–54 %)** on every day; Haut-Uélé transmitted **no continuity-of-care data at all** on 19 Sep and resolved 39/160 feedbacks (24.4 %) and 2/98 incidents; Bas-Uélé's alerts convert into **no** referral (100 alerts → 15 validated → 0 transferred on 17 Sep; 76 → 9 → 0 on 18 Sep) and it is still searching for never-seen contacts at day 35 (Buta) and day 23 (Ganga, Poko, Viadana); Sud Ubangi silent again on 19 Sep | **worse** |
| Laboratory capacity | **26 active laboratories** (10 open RT-PCR, 16 RadiOne), **>4 700 samples/day**, new capacity at Butembo via a Ugandan mobile laboratory | better |

*External benchmarks used to centre and widen the prior*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an
  Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis
  2021;27(12):3063–72 — contact tracing identified **792/(792+8) = 99 % of case-patients with
  any contacts but only 207/(207+227) = 48–49 % of case-patients with infected contacts**
  (<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). That is exactly the split seen
  here; the 20.2-contacts-per-case figure says the *listing* side is improving but still short.
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease.* Emerg Infect Dis
  2015;21(12):2265–7 — MOHSW 227 cases and ETU 99 with 25 in both ⇒ estimated **876 (95 % CI
  608–1 143)** for Montserrado, reporting ≈ **0.26 (0.20–0.37)**
  (<https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>).
* **Burial-stream back-calculation:** Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.
  *Unreported cases in the 2014–2016 Ebola epidemic.* PLoS Negl Trop Dis 2018;12(1):e0006161 —
  reporting rates inferred from **6 491 community burials** across four Sierra Leone districts:
  0.68 (0.45–0.73) Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali in
  October 2014, rising to **≥0.83 in all districts by 30 March 2015** — reporting improves
  markedly as a response matures, and improves last at the periphery. That last clause is
  precisely the pattern in this week's data: Ituri and North Kivu improved, Haut-Uélé,
  Bas-Uélé, Tshopo and Sud Ubangi did not.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.592 + 0.35·ln 0.581)` → **p_gap (current case gap) = 0.581
(50 % 0.521–0.643; 90 % 0.437–0.732)**, i.e. a current-gap case factor of **1.72×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for eight consecutive weeks.** Over the seven reporting days
of the anchor week the daily cumulative increments track the reported daily new counts
**exactly**:

| Reporting day | cumulative cases | Δ | reported new | cumulative deaths | Δ | reported deaths (community + CTE) |
|---|---|---|---|---|---|---|
| 13 Sep (n°122) | 7 258 | +58 | 58 | 3 510 | +35 | 35 (23 + 12) |
| 14 Sep (n°123) | 7 345 | +87 | 87 | 3 545 | +35 | 35 (26 + 9) |
| 15 Sep (n°124) | 7 404 | +59 | 59 | 3 577 | +32 | 32 (16 + 16) |
| 16 Sep (n°125) | 7 475 | +71 | 71 | 3 605 | +28 | 28 (18 + 10) |
| 17 Sep (n°126) | 7 541 | +66 | 66 | 3 639 | +34 | 34 (16 + 18) |
| 18 Sep (n°127) | 7 614 | +73 | 73 | 3 676 | +37 | 37 (25 + 12) |
| 19 Sep (n°128) | 7 672 | +58 | 58 | 3 699 | +23 | 23 (13 + 10) |
| **7 days** | **+472** | | **472** | **+224** | | **224** |

**Not one retrospective addition is visible**, and WHO's report 18 independently states "572
confirmed cases and 284 confirmed deaths" added since report 17 — exactly 7 258 − 6 686 and
3 510 − 3 226. The last quantified batch remains the week to 26 July (272 of 839 case additions
= 32.4 %, 174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over nine weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0,
≈0, ≈0, ≈0 cases) gives ≈ 31 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 62–93, against a missing stock of `7 672/0.581 − 7 672 ≈ 5 530` cases ⇒ a mechanical
β ≈ **0.011–0.017**.

→ **β ~ Beta, mean 0.070 (median 0.054; 90 % 0.018–0.20)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical
0.011–0.017 because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day, and INSP's own
harmonisations have added retrospective cases in Tshopo and Haut-Uélé — and (ii) end-of-outbreak
retrospective review has recovered cases before in this very outbreak (45 previously unnotified
community deaths at Mongbwalu). It is trimmed 0.075 → 0.070 because an eighth consecutive absent
week is an eighth independent week of evidence.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.581 + 0.054 × 0.419 = 0.604   (MC median 0.612)
q_DRC = 0.808 + 0.054 × 0.192 = 0.818   (MC median 0.822)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.612** (0.552–0.671) | 0.468–0.755 | **1.63×** (1.32–2.14) |
| deaths | **0.822** (0.775–0.861) | 0.694–0.908 | **1.22×** (1.10–1.44) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **12 550** (90 % 10 160–16 380) ⇒ ≈ **4 870 cases never captured**;
true deaths ≈ **4 500** (90 % 4 080–5 330) ⇒ ≈ **800 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 4 500/12 550 = **35.9 %** (MC median
36.3 %, 90 % 28.3–44.2 %), reproducing the benchmark 32.8 % × 1.12 = 36.7 % by construction of
the identity — while the *observed* confirmed CFR of 48.2 % is fully explained by ~39 % of cases
and ~18 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.34× better than cases** because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and this week the stream
also migrated *into* the best-captured channel of all (WHO: treatment-facility deaths +31.9 %,
community deaths −6.8 %), while post-mortem capture itself improved (Ituri swab/alert
66.9 → 70.4 % on a comparable alert base; North Kivu 225 of 231 alerted bodies swabbed). A case
is captured only if someone raises an alert, the alert is *verified* and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over
the anchor week only **47.9 %** of validated suspected cases were transferred to a CT/CTE,
contact follow-up fell to **85.5 %** on a denominator INSP itself calls unreliable, North Kivu
raised only **54.2 %** of its expected community alerts, screening at the crossings produced
**3 alerts from 265 594 travellers** on 19 September, a confirmed case remained absconded at home
in Tshopo all week, Bas-Uélé converted 176 alerts into **zero** transfers over two days, and —
most directly — **Ituri confirmed the same number of cases from 39 % fewer tests, its positivity
doubling to 22.7 %**. Mild and moderate illness is invisible to that funnel; a corpse in a
monitored health zone usually is not.

**Why both gaps narrowed this week.** The death factor moved 1.26× → **1.24×** (current gap)
because `s` and ρ moved the *same* way for the first time: post-mortem capture improved and the
death stream shifted into treatment facilities. The case factor moved 1.74× → **1.72×** (current
gap) almost entirely because strand 1 inherited the death-side gain and λ fell with the
compositional swing back to Ituri; strand 2 barely moved, because the epicentre's testing
narrowed exactly as its ring opening improved. The published (permanent) factors move a little
further, 1.65 → **1.63** and 1.24 → **1.22**, with the smaller backfill credit working against
part of that.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it
is the same person), `z_c ~ Gamma(mean 1.26, 90 % up to 3.50)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.24, 90 % up to 0.72)` further never-ascertained deaths, truncated at
`z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 17 (data as of 6 September 2026) reports
Uganda as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable),
CFR 14.3 %**, status **ended**, while the MoH dashboard and Africa CDC report the confirmed 20 / 2
(CFR 10.0 %). Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for
the death reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of
three dominates the Uganda death estimate. **Report 18 does not mention Uganda, so nothing in the
repository updates these counts and the anchor stays at 2026-09-06.**

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of
2 242 samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 22.7 %; **594 of 604
alerts verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under
active monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected
cases reclassified after investigation; four laboratories plus two mobile laboratories; **3 525
persons tested** and 5 465 travellers screened; a 7-1-7 Early Action Review completed; the
outbreak **declared over on 28 July 2026**; and **90 days elapsed at the anchor (93 at
`forecast_date`)** since the last confirmed case of 21/22 June with no reintroduction signal.
`z_c` is trimmed 1.28 → 1.26 and `z_d` 0.245 → 0.24 for that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from
DRC** through cross-border care-seeking and trucking, the last a truck driver symptomatic from
15 June who entered on 19 June and was isolated only on 20 June; informal cross-border movement
plus a documented DRC-side belief that "a cure is available in Uganda"; case 2 treated for
suspected malaria before recognition; contact-follow-up completeness reported inconsistently in
late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing presentation;
and WHO's continued assessment that the risk of spread to DRC's land-border neighbours is **high**
given sustained transmission in eastern DRC — reinforced this week by North Kivu's +76.1 %
21-day rise and by the new **Dungu** front on the South Sudan border.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.918** (0.886–0.940) | 0.821–0.959 | **1.09×** (1.04–1.22) | ≈ 21.8 (20.9–24.4) |
| deaths | **0.661** (0.631–0.694) | 0.572–0.778 | **1.51×** (1.29–1.75) | ≈ 3.02 (2.6–3.5) |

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

## 6. What changed since the 2026-09-15 prior, and why

| Item | 2026-09-15 | 2026-09-22 | Why |
|---|---|---|---|
| DRC anchor | 2026-09-12, 7 200 / 3 475, CFR 48.3 % | **2026-09-19, 7 672 / 3 699, CFR 48.2 %** | INSP SitRep N°128 (`spread_summary.json`); numeric CSV ends at 18 Sep (7 614 / 3 676) and reconciles to the unit |
| Uganda anchor | 2026-09-06 | **2026-09-06 (held)** | WHO external situation report 18 (13 Sep) covers DRC only; nothing in the repository restates Uganda |
| WHO vintage | ext. sitrep 17, data as of 6 Sep (6 d behind) | **ext. sitrep 18, data as of 13 Sep (6 d behind)** | WHO and INSP agree exactly on 13 Sep (7 258 / 3 510) *and* on the 193/91 community-vs-facility death split for 7–13 Sep |
| Geography | 62 of 167 HZ, seven provinces | **63 of 167 (37.7 %)**, seven provinces; new zone **Dungu (Haut-Uélé), bordering South Sudan** | a new international exposure front at the northern edge |
| Weekly incidence | 596 cases / 300 deaths (7 days) | **472 cases / 224 deaths (7 days)** | −20.8 % cases, −25.3 % deaths; WHO 21-day: −6.1 % national, Ituri −25.0 %, **North Kivu +76.1 %** |
| Crude CFR trajectory | plateau 48.2–48.4 %; incremental 50.3 % | **plateau 48.2–48.4 %; incremental 47.5 %** | Ituri and North Kivu incremental CFRs converged (48.3 % vs 48.1 %) |
| Delay-adjusted CFR | 0.4970 | **0.4936** | lower `w0` and falling incidence; effective denominator 97.7 % vs 97.1 % |
| λ (severity uplift) | 1.14 | **1.12** | incidence swung back to the 45.7 %-CFR province (63.1 % of cases vs 48.5 %), North Kivu's CFR eased 61.9 → 60.6 %, Ituri beds at 42–47 %, 1 390 national beds at 66.3 %, first specific/prophylactic treatment started at Isiro, 26 labs / >4 700 samples-day — offset by the North Kivu occupancy **denominator change**, no free bed at Butembo/Katwa, suspended Isiro CTE, Tshopo's IPC coverage at 37.6 %, unpaid IPC/WASH workforce |
| **ρ (non-CTE share of reported deaths)** | 0.625 (sd 0.05) | **0.615 (sd 0.05)** | INSP flow **68.3 → 61.2 %**; WHO: facility deaths **+31.9 %**, community deaths **−6.8 %**; cumulative-consistent unchanged at 0.602; **WHO and INSP now identical on the overlapping week** |
| **`s` (non-CTE death capture)** | 0.75 (0.57–0.89) | **0.77 (0.60–0.90)** | Ituri swab/alert **66.9 → 70.4 %** (alert base 86.6/day vs 88.7/day, rising to 104 and 99 on 18–19 Sep), burial/alert 80.6 → 81.5 %; North Kivu 225/231 = 95–100 %; combined **76.1 → 79.8 %** — held below the provincial average by the new capture–recapture bound (§3.3.1) and by Haut-Uélé at 48.5 % |
| Case-funnel prior (strand 2) | 0.57 (0.30–0.81) | **0.575 (0.31–0.81)** | Ituri IPC rings **34.7 → 64.8 %**, contacts/case **15.9 → 20.2**, verification 81.7 → 83.8 %, 26 labs, North Kivu positivity 24.4 → 12.2 %, Sud Ubangi partly reporting — against **Ituri positivity 14.1 → 22.7 % on 39 % fewer samples**, transfer 49.9 → 47.9 %, investigation 100 → 99.4 %, follow-up 87.6 → 85.5 % on an unstable base, Bas-Uélé 176 alerts → 0 transfers, new Dungu front |
| κ | 0.964 | 0.965 | fixed pre-detection deficit diluted by a 6.4 % larger cumulative |
| **Backfill credit β** | 0.075 (0.019–0.21) | **0.070 (0.018–0.20)** | batch reconciliation now absent **eight** weeks running; zero retrospective additions over 13–19 Sep, corroborated by WHO's report-18 deltas |
| **DRC cases factor** | 1.65 (1.33–2.17) | **1.63 (1.32–2.14)** | current-gap factor 1.74 → **1.72**: strand 1 inherited the death-side gain and λ fell; strand 2 almost unchanged |
| **DRC deaths factor** | 1.24 (1.11–1.49) | **1.22 (1.10–1.44)** | current-gap factor 1.26 → **1.24**: `s` up *and* ρ down for the first time in the same week |
| **Uganda cases factor** | 1.09 (1.04–1.22) | **1.09 (1.04–1.22)** | counts unchanged; the lengthening closure (90 days past the last case at the anchor, 93 at `forecast_date`) trims `z_c` |
| **Uganda deaths factor** | 1.51 (1.29–1.75) | **1.51 (1.29–1.75)** | unchanged mechanism: WHO's probable death against a denominator of three |

Direction of travel for DRC: **a second consecutive week of improvement on the death side, and
the first clear improvement on the case side since the beginning of September.** The current-gap
factors moved 1.74 → **1.72** (cases) and 1.26 → **1.24** (deaths). The proximate causes are
in-repo and mutually consistent: the death stream is migrating into treatment facilities (WHO:
+31.9 % facility deaths, −6.8 % community deaths) while post-mortem capture in the epicentre
improved; IPC ring opening in Ituri nearly doubled; contact listing rose to
20.2 per case; and incidence swung back to the lower-fatality province. Against that, transfer to
a treatment centre fell below half for a second week, contact follow-up fell to 85.5 % on a
denominator INSP itself calls unreliable, Haut-Uélé swabbed fewer than half its burial alerts,
Bas-Uélé converted 176 alerts into zero transfers, a new front opened on the South Sudan border,
and — the single most adverse movement — **Ituri's testing net narrowed by 39 % while its
positivity doubled.** Both the current-gap and the published (permanent) factors are stated so a
reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this
   setting truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of
   54.8 %), then `p/q → 1` and case underreporting collapses toward the death figure (~1.22×). If
   the true CFR is at or below the pooled 32.8 %, case underreporting rises above 1.9×. This
   drives the 90 % interval of 1.32–2.14.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set
   β = 0 and the DRC factors are **1.72 (cases) and 1.24 (deaths)**; set β at its 95th percentile
   (0.20) and they are **1.50 and 1.18**. It is calibrated from nine WHO/INSP weeks — one with a
   large reconciliation, eight with none — and an assumed 2–3-week lag the repository does not
   measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment).
5. **ρ is falling fast and the reason matters.** The reported community share has fallen
   76.0 → 68.3 → **61.2 %** in three weeks. The benign reading — more patients are reaching
   treatment centres, so more deaths occur where they are certainly captured — is corroborated by
   WHO's +31.9 % facility deaths and by North Kivu's admissions rising from 332 to ~380–400. The
   adverse reading — community deaths are increasingly *not being swabbed*, so they never enter
   the confirmed count at all, mechanically lowering the observed share — is contradicted by the
   improving swab/alert ratios but *not* by Haut-Uélé (48.5 %) or by the 12 unswabbed Ituri
   bodies of 19 September. The published ρ = 0.615 sits between the flow (0.612) and the
   cumulative-consistent value (0.602); at 0.68 (WHO's last full week) the death factor belongs
   nearer 1.27×, at 0.55 nearer 1.17×.
6. **`s` is not directly measured**, and §3.3.1 shows the observed ratios are conditioned on an
   alert having been raised at all. Ituri's community pillar reported from 29–54 % of its health
   zones; bodies in unreported zones appear in no denominator. The Chapman bound puts true swab
   coverage anywhere from 70.4 % (full nesting) down to ~39 % (large non-overlap), which is why
   the 5th percentile of `s` is held at 0.60 despite provincial ratios of 70–97 %.
7. **The failure mode on the burial side has shifted to the periphery.** Ituri's and North Kivu's
   losses are now modest and mostly logistical; Haut-Uélé's are large and mostly refusal-driven
   (a body forcibly recovered by a family before swabbing at PK10; two refusals at Tely; refusals
   of swabbing listed as a standing IPC challenge). Logistics failures are fixable, refusals are
   not, so the periphery may not converge on the epicentre's performance.
8. **The contact-follow-up denominator is explicitly unreliable.** INSP's own
   `surveillance_data_quality` entry records the national base moving 35 158 → 32 094 → 29 873 →
   31 902 → 30 541 → 32 958 in six days while each report describes the rate as "stable", and on
   19 September the base rose 8 % while the published rate fell 87.8 → 79.9 %. Every ratio
   computed on contact or alert denominators inherits that instability, and the 17 September
   report's "1 329 validated suspected cases" is a three-fold outlier that changes the weekly
   transfer rate from 47.9 % to 36.2 % depending on inclusion.
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al. *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. No BDBV serosurvey exists for the present outbreak.
10. **Geographic heterogeneity is averaged away, and the two burden provinces swapped profiles
    this week.** Ascertainment plausibly ranges from moderate in Ituri (77.1 % of the caseload,
    but positivity up to 22.7 % on 39 % fewer samples, swab/alert 70.4 %, rings 64.8 %); to
    improving in North Kivu (positivity down to 12.2 %, swab/alert 97.4 %, CFR easing, but
    community alerts at 54.2 % of expected and an unpaid IPC/WASH workforce); to poor in
    Haut-Uélé (contact follow-up 73.6 %, swab/alert 48.5 %, no continuity-of-care data at all on
    19 September); to essentially unmeasured in Bas-Uélé (176 alerts → 0 transfers over two days,
    never-seen contacts at day 35), Tshopo (five resistances, two broken) and Sud Ubangi (alert
    indicators "not available" again on 19 September). The single national number is a
    burden-weighted average dominated by Ituri.
11. **The funding/strike cluster is now visibly interrupting operations, not merely degrading
    them.** 86.6 % of North Kivu's IPC/WASH pillar off the payment list; five of its health zones
    uncovered by decontamination; a strike of Nizi's decontamination teams; threats against
    point-of-control providers and community health workers on the Butembo axis with no security
    support; Ituri actors demotivated by unpaid arrears. The parameters price in only the observed
    effect to date.
12. **The anchor is one day ahead of the numeric series.** The 19 September row exists only in the
    narrative `spread_summary.json`, not in `DRC_numerical_data_daily.csv`. The two sources are the
    same INSP report series and reconcile exactly, and anchoring on 18 September instead changes
    the published factors by less than 0.01, but a reader reproducing from the CSV alone will land
    on 7 614 / 3 676.
13. **Uganda's estimate is now 16 days stale at `forecast_date`** and is dominated by a single
    classification decision (WHO's probable death). Nothing in the repository has updated it since
    WHO report 17; report 18 omits Uganda entirely. If Uganda's MoH or WHO ever reclassifies the
    probable, the death factor moves discontinuously to ~1.0–1.1 or stays at ~1.5.

## 8. Self-check (reproduced by the model script)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all
  12 rows — **pass**.
* Cross-quantity coherence per (country, metric): `underreporting_rate = 1 − reporting_rate` and
  `underreporting_factor = 1/reporting_rate` for the median and both bounds, with the tails
  flipped (the upper tail of the reporting rate is the lower tail of the other two) — **pass**.
  The reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived
  from those rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row — **pass**.
* 6 rows per country, 12 rows total; header exactly
  `forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90`; no `horizon`
  or `days_from_anchor` column; one anchor per country — **pass**.
* No `reporting_rate = 1.0` — **pass** (maximum published value 0.959, Uganda cases hi90).
* Cases and deaths differ by 0.210 (DRC) and 0.257 (Uganda) in reporting rate, in **opposite
  directions**, justified in §4 and §5 from the different capture mechanisms.
* Every figure traces to an in-repo file (§1, §3) or to a labelled external benchmark with its
  citation (§3.2, §3.5).
