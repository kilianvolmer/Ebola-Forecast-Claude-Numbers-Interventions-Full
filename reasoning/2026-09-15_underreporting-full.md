# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-09-15
**Output:** `forecasts/underreporting/2026-09-15_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `forecasts/underreporting/2026-09-15_underreporting_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will
never be captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate,
**not** a four-week forecast of counts, regime or spillover, and there are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv` … `2026-09-08_full.csv` and
`reasoning/2026-09-08_underreporting-full.md` — used as a prior and explicitly compared against
in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-09-12** | **7 200** | **3 475** | `data/spread-summaries/spread_summary.json`: "**INSP's situation report N°121 for the reporting day of 12 September 2026** records 87 new confirmed cases nationally, including 28 community deaths confirmed by post-mortem swab, together with 10 confirmed intra-CTE deaths, bringing the national cumulative total to **7,200 confirmed cases and 3,475 confirmed deaths (case fatality 48.3%)**". `data/processed/DRC_numerical_data_daily.csv` carries exactly `7200 / 3475` in the correct columns on that date, and `DRC_numerical_data_daily_metadata.json` → `insp_fallback` gives the provenance (report_number **121**, `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`, PDF `SitRep_MVEBDB_121_12_09_2026.pdf`) with `national_cumulative_confirmed_cases` and `..._deaths` among `grid_indicators_found` |
| Uganda | **2026-09-06** (advanced from 2026-08-23) | **20** | **2** | **WHO external situation report 17, data as of 6 September 2026** (`spread_summary.json`) "lists Uganda's outbreak status as **ended**, with no new confirmed case and no new confirmed death in the last seven days and cumulative totals unchanged at **20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death (21 cases, 3 deaths, case fatality 14.3%)**". Identical confirmed counts in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date` 2026-07-28). Because WHO **restates** the totals with data as of 6 September, the Uganda anchor advances by two weeks |

**Crude confirmed CFR, DRC, at the anchor:** 3 475 / 7 200 = **48.26 %** (INSP states 48.3 %).

**Supporting DRC figures at the anchor** (INSP SitRep N°121 via `spread_summary.json`): 87 new
confirmed cases and 38 confirmed deaths in 24 h (**28 community deaths confirmed by post-mortem
swab, 10 inside treatment centres**); **seven** affected provinces after Sud Ubangi entered the
outbreak on 10 September, **62 of 167 health zones (37.1 %)** and 246 of 3 104 health areas
(7.9 %); provincial split **Ituri 5 615 / 2 559 (CFR 45.6 %, 78.0 % of the national caseload)**,
**North Kivu 1 269 / 786 (61.9 %)**, Haut-Uélé 279 / 115 (41.2 %), Tshopo 28 / 10 (35.7 %),
Bas-Uélé 5 / 3, South Kivu 3 / 1, Sud Ubangi 1 / 1. The provincial sums reconcile **exactly** to
the national 7 200 / 3 475 (5 615+1 269+279+28+5+3+1 = 7 200; 2 559+786+115+10+3+1+1 = 3 475).

**Supporting Uganda figures** (`numerical_data_uganda_numerical_values.csv`): 18 recoveries,
15 imported / 5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of
which 821 completed 21 days, 604 alerts of which 594 verified, 3 525 persons tested,
5 465 travellers screened.

### 1.1 In-repo data corrections applied — **the anchor week needs none**

* The rows for 6–12 September carry `6686/3226, 6757/3267, 6843/3310, 6942/3349, 7022/3398,
  7113/3437, 7200/3475`, matching **WHO external situation report 17 (data as of 6 September)**
  and **INSP sitreps n°116–121** to the unit, and the whole series is monotone in both
  cumulatives.
* `parser_preferred_dates` in `DRC_numerical_data_daily_metadata.json` still resolves the two
  known GitHub/INSP same-date conflicts (2026-08-08 and 2026-08-25) in favour of the INSP PDF
  parser (`insp_parser_preferred_overrides`).
* **One override remains:** 2026-08-05 has blank case/death cells; SitRep n°083 for that
  reporting day gives **4 053 / 1 850 (CFR 45.7 %)** and is substituted (`OVERRIDES` in the model
  script). Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the
  incidence reconstruction linearly interpolates the cumulative across those gaps.

### 1.2 Source reconciliation on matching dates

**WHO's vintage advanced two reports this week**, from external situation report 15 (data as of
16 August at the previous anchor, then 23 August) to **report 17 (data as of 6 September 2026)**,
so WHO-derived quantities are now only **6 days** behind the anchor rather than 13. On the
matching date the two authorities agree exactly: WHO's report 17 gives **6 686 confirmed cases
and 3 226 confirmed deaths (CFR 48.3 %)** for 6 September, which is the in-repo CSV row for that
date to the unit. (A *backfilled* WHO report 13, data as of 9 August, also appears in
`spread_summary.json`; it is historical and changes nothing.)

Two residual divergences are carried as uncertainties rather than reconciled away:

1. **Affected-health-zone denominators changed mid-week.** INSP's denominator moved from 151 to
   **167** health zones when Sud Ubangi was added, so "62 of 167 (37.1 %)" is not comparable with
   last week's "61 of 151 (40.4 %)". Neither figure enters the estimate.
2. **The 12 September report is internally inconsistent on contact follow-up** — its cover page
   and key messages give 88.0 % while its surveillance section reports 91.3 % (24 476 of 26 816).
   The surveillance-section value is used and the discrepancy is carried in §7.

**The WHO/INSP disagreement on the community-death share — last week's largest single
uncertainty — has closed and reversed sign** (§3.3): WHO's week to 6 September implies a 75.0 %
community share against INSP's 68.3 % daily itemisation over 7–12 September, where last week WHO
ran 5–7 points *below* INSP.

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
re-verify the published methods and benchmarks cited in §3 (both re-read off source this run,
inline links).

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active` with last confirmed case 2026-09-12.
  Daily confirmations over the anchor week were 82, 71, 86, 99, 80, 91, **87** (596 in seven
  reporting days) with 300 confirmed deaths. The outbreak reached a **seventh province, Sud
  Ubangi** (Bulu health zone, 10 September) — more than 1 000 km west of the epicentre, the index
  case a 23-year-old man who had left South Kivu on 10 July and who was himself **a community
  death confirmed by post-mortem swab**. WHO's report 17 records 1 665 confirmed cases in the
  most recent 21 days against 1 759 in the preceding 21 (−5.3 %), a modest national decline that
  masks redistribution away from Ituri (1 356 → 1 108) towards **North Kivu (293 → 432, +47.4 %,
  its highest incidence since the start of the outbreak, passing 1 000 cumulative cases)** and
  Haut-Uélé (100 → 114). WHO assesses the risk of further spread as very high nationally and the
  outbreak remains a PHEIC.
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries
  Uganda as `status: ended`; the **MoH declared the outbreak over on 28 July 2026**, with no
  confirmed case since 21/22 June. WHO's report 17 (data as of 6 September) records no new case
  or death in the last seven days.
  *Judgement call (unchanged since 2026-08-04):* under a strict reading of "active/ongoing
  transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired**, in two
  districts, with health-worker infections — and (b) the completeness of its now-frozen
  cumulative totals remains a meaningful, estimable quantity. Its six rows must be read as a
  **retrospective ascertainment estimate for a closed episode**, not as an active-transmission
  nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician
  returning from Bunia, notified 24 June 2026), recovered 4 July, no secondary transmission;
  WHO's report 17 lists France's status as **ended** with a single imported case and no death.
* **Germany** — one medically evacuated responder treated at Frankfurt University Hospital;
  medevac only, no local transmission, and absent from WHO's country summary table.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so
  no underreporting estimate is meaningful for them.
* **South Kivu** remains inside the DRC estimate but contributes essentially nothing: 3
  cumulative cases, last confirmed case 29 May, `status: ended` in `spread_summary.json`, and it
  transmitted no alert data at all on 10 September. **Sud Ubangi** is inside the DRC estimate but
  transmits *nothing*: all of its alert indicators — alerts received, verified, validated,
  investigated, transferred — are carried as "not available" on both 11 and 12 September, and it
  appears in none of the report's point-of-entry, infection-prevention, case-management,
  risk-communication or logistics sections.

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
recover (§3.6). Everything is propagated by Monte Carlo (600 000 draws, seed 20260915).

WHO restates the mechanism on 6 September: confirmed deaths occurring **inside** treatment
facilities fell 99 → 69 (−30.3 %) "alongside a sharp rise in community deaths", and WHO notes
that "increasing bed capacity alone may be insufficient" without early case detection, rapid
referral and community-level pathways to timely care — i.e. the death stream is migrating into
the channel that only post-mortem swabbing can capture, while the case stream is not being
reached at all.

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

* Crude CFR 0.4826 → **delay-adjusted CFR = 0.4970** at `w0 = 0.625, μ = 6 d`.
  Effective denominator **6 991 of 7 200 reported cases (97.1 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and marginally smaller than last
  week (96.9 %).
* Sensitivity: 0.4890 (`w0 = 0.76, μ = 4 d`) to 0.5130 (`w0 = 0.47, μ = 9 d`).
* Sampled as **N(0.4970, 0.025) truncated [0.42, 0.60]**.

**The crude confirmed CFR has plateaued.** On the reconciled in-repo series: 44.9 % (2 Aug) →
47.4 % (16 Aug) → 48.0 % (24 Aug) → 48.6 % (31 Aug, peak) → 48.1 % (3–5 Sep) → **48.3 % (6 Sep)
→ 48.35 % (7 Sep) → 48.37 % (8 Sep) → 48.24 % (9 Sep) → 48.39 % (10 Sep) → 48.32 % (11 Sep) →
48.26 % (12 Sep)**. Last week's "first sustained decline" is better read now as a **plateau at
~48.3 %**: the week's incremental ratio (300 deaths per 596 cases = **50.3 %**) rose against
44.6 % the week before. Within it the two dominant provinces swapped places — **Ituri's
incremental case fatality was 161/289 = 55.7 % against North Kivu's 127/269 = 47.2 %** — so the
composition shift that drove the CFR up in August is no longer the whole story; the epicentre's
own relative case ascertainment weakened. Net, `p/q` is essentially unchanged (0.751 → 0.749).

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species
60.6 % [51.6–69.4]; Zaire 66.6 % [55.9–76.8]; Sudan 48.5 % [38.6–58.4]; Taï Forest 0 % [0–97.5]).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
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
uplift λ ~ N(1.14, 0.12) truncated [0.85, 1.60]** — **held at 1.14** for the fourth week, because
this week's large capacity gain and its equally large compositional loss cancel:

*Upward (why λ > 1)*
* **No licensed BDBV vaccine and no proven therapeutic** (`pharma_summary.json`). Oxford's
  ChAdOx1 and Moderna's mRNA candidates are still Phase 1 (initial Oxford results expected end
  of September 2026); the PARTNERS platform trial and EBO-PEP are enrolling. None is available
  treatment at the anchor. ERVEBO frontline vaccination continues, but WHO states it should
  **not** be used programmatically against Bundibugyo virus.
* **North Kivu's over-saturation deepened every single day of the anchor week**: 115.5 % (254
  patients / 220 beds, 7 Sep) → 130.5 % → 132.2 % → 141.4 % → 139.0 % → **150.0 % (342 patients
  for 220 beds, 12 Sep)**, with **no bed at all free at Butembo and Katwa** and three ambulance
  calls unhonoured on 12 September, and **49 % of its patients cared for outside Ebola treatment
  centres** on 11–12 September (40 % on 7 September).
* **Incidence shifted decisively into the worst-outcome province.** North Kivu took **269 of the
  week's 596 confirmations (45.1 %)** against Ituri's 289 (48.5 %) — against 32.5 % / 61.5 % the
  week before — and North Kivu's cumulative CFR is **61.9 %** against Ituri's 45.6 %.
* **Structural gaps unchanged at the frontier**: Haut-Uélé's Pawa CTE still lacks hygiene
  installations and Isiro still lacks space, a permanent water supply and electricity; Bas-Uélé
  still has neither a CTE/CT nor an ambulance (a confirmed case was being cared for at the Ganga
  general referral hospital); Tshopo still lacks safe blood and has a limited technical platform;
  **30 patients were in critical condition** on 8–9 September; infection-prevention inputs were
  out of stock at Mandima and Nizi and safe-burial inputs short across Ituri.

*Downward (why λ is not larger)*
* **National case-management capacity is no longer the binding constraint.** WHO reports
  **49 treatment centres/units providing 1 366 active beds of which 819 were occupied — 62.0 %
  occupancy** on 6 September, rising to 1 898 beds by mid-September and a target of 3 000 by
  end-October. **Ituri ran at 43.3–48.4 % occupancy every day of the week** (978 → 1 015 beds),
  against a saturated CME the week before.
* **WHO records confirmed deaths *inside* treatment facilities falling 99 → 69 (−30.3 %)**.
* Cumulative recoveries reached **1 563** (WHO, 6 Sep), 1 590 (INSP, 7 Sep) and **1 671**
  (in-repo CSV, 10 Sep); 27 patients were declared cured on 7 September and 22 discharged from
  Isiro alone.
* **North Kivu's cumulative CFR eased 65.9 → 61.9 %**; hot meals reached 433 of 457 Ituri
  inpatients (95 %) on 7 September, and 14/14 children at the CTE received therapeutic milk.

→ **CFR_true = 0.372 (50 % 0.335–0.412; 90 % 0.286–0.473)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.749 (90 % 0.568–0.965)** (0.751 last week), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

Laboratory cross-checks are **mixed** this week. New-sample positivity over 7–10 September:
Ituri **173/1 223 = 14.1 %** (17.3 % last week — better), **North Kivu 143/586 = 24.4 %** (18.1 %
— worse again, and the second consecutive large rise), Haut-Uélé 17/279 = 6.1 % (18.4 % — sharply
better, driven by 236 samples analysed in a single day on 10 September). Three-province pooled
positivity fell **17.6 % → 15.9 %**, but because North Kivu now carries 45.1 % of confirmations
the **case-weighted** positivity across the burden provinces actually rose **17.6 % → 18.2 %**.
Testing capacity is not the constraint: WHO reports **25 active laboratories** (9 open RT-PCR,
16 RadiOne near-point-of-care) with combined capacity above **3 180 samples/day** against demand
of ~400–500/day, new capacity at Lita, and the first BDBV-specific molecular diagnostic under
Emergency Use Listing. The positivity pattern therefore reflects *whom* the system reaches.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths.**

| Measurement | Value | Source |
|---|---|---|
| INSP daily community vs intra-CTE split, 7 Sep | 31/41 = 75.6 % | `spread_summary.json` (SitRep n°116) |
| 8 Sep | 19/43 = **44.2 %** | n°117 |
| 9 Sep | 29/39 = 74.4 % | n°118 |
| 10 Sep | 31/49 = 63.3 % | n°119 |
| 11 Sep | 32/39 = 82.1 % | n°120 |
| 12 Sep | 28/38 = 73.7 % | n°121 |
| **Pooled anchor week 7–12 Sep** | **170/249 = 68.3 %** (against 171/225 = 76.0 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug–12 Sep** | **1 041/1 606 = 64.8 %** | arithmetic |
| **WHO, week 31 Aug–6 Sep** | deaths in treatment facilities **69 of 276** new confirmed deaths ⇒ implied community share **(276−69)/276 = 75.0 %**; WHO describes "a sharp rise in community deaths" | `pharma_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths occur outside designated treatment facilities | `context_summary.json` |

Every one of the six daily splits reconciles to the cumulative death increment (31+10 = 41 =
3 267−3 226; 19+24 = 43; 29+10 = 39; 31+18 = 49; 32+7 = 39; 28+10 = 38), so the split is not an
artefact of partial reporting. (6 September / sitrep n°115 is not itemised in the repository;
only its cumulative 6 686 / 3 226 is carried, corroborated by WHO report 17.)

WHO's operational definition matters: a "community death" is any death occurring outside a
*designated* Ebola treatment facility, "including at home, in the community or in another
(non-Ebola) health facility", and **approximately 30 % of them occur in non-designated health
facilities**.

Cumulative-consistent arithmetic:
`(0.554 × 1 707 + 0.648 × (3 475 − 1 707)) / 3 475 = (945.7 + 1 145.7)/3 475 =` **0.602**
(0.595 last week), where 0.648 = 1 041/1 606 is the pooled community share of every death INSP
itemised between 3 August and 12 September.
→ **ρ ~ N(0.625, 0.05) truncated [0.47, 0.80]** (up from 0.620, sd **narrowed** from 0.055).
Nudged up because the cumulative composition keeps drifting into the community channel as the
stock grows, and **narrowed because last week's WHO/INSP divergence has closed and reversed
sign**: WHO's implied 75.0 % now sits *above* INSP's 68.3 % flow instead of 5–7 points below it,
so the two authorities now bracket 0.625 rather than contradicting each other. INSP's *flow*
fell 76.0 → 68.3 %, which on its own would pull ρ down; the cumulative-consistent value and
WHO's corroboration hold it where it is.

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested). **This recovered strongly in the epicentre.**

*Upward evidence — the week's dominant favourable movement*
* **Ituri's swab/alert ratio rose 58.6 % → 356/577… → 356/532 = 66.9 %** and its **burial/alert
  ratio 71.4 % → 429/532 = 80.6 %**. Daily (death alerts / safe-and-dignified burials / bodies
  swabbed): 92/79/67 (7 Sep), 75/62/51, 96/77/65, 95/71/54, 82/66/56, 92/74/63 (12 Sep).
* **North Kivu still swabs nearly every body it is alerted to**: 40/40/40 (9 Sep), 54/46/51
  (10 Sep), 48/47/44 (11 Sep), 61/56/59 (12 Sep) — pooled **194/203 = 95.6 %**, the failures at
  Kalunguta and Vuhovi.
* Across the four days on which **both** dominant provinces reported alert denominators
  (9–12 Sep), the combined ratio is **432/568 = 76.1 %** (72.0 % at the previous anchor).
* Haut-Uélé swabbed **every** body it was alerted to on 7, 10, 11 and 12 September (100 % on each
  day, 5/5, 9/9, 4/4, 2/2); Bas-Uélé swabbed its single 11 September alert.

*Downward evidence — permanent losses that persist*
* **The cause of failure has shifted from resistance to logistics, but the loss is identical**:
  **14 bodies left unswabbed at Fataki and Mandima on 10 September "for want of inputs and of
  teams"**, and **nine safe and dignified burials failed on 12 September**, notably at Fataki and
  Mandima, with INSP listing a **lack of safe-burial inputs** together with resistance at Bambu,
  Komanda, Nizi, Mambasa and Rwampara. A body buried unswabbed is never confirmed, whichever the
  cause.
* **Resistance persists**: safe-burial resistance in four Ituri health zones on each of 7–10
  September (Bunia, Nizi, Nia-Nia, Aru; then Nyankunde, Nia-Nia, Mambasa, Rwampara) and repeated
  resistance at Nizi on 12 September; **two of Haut-Uélé's five planned burials blocked by
  community resistance at Isiro on 8 September**; **Tshopo carried out no burial at all on
  9 September and could not swab two bodies**, and recorded neither alert nor burial on
  10 September.
* **Post-mortem ascertainment failed at the crossings on 12 September**: of five bodies
  intercepted at Ituri points of control, **three passed without any swab document** — 40 % of
  Ituri's intercepted bodies and **50 % nationally** swabbed or secured.
* **Reporting completeness stays thin at the periphery**: North Kivu's security pillar
  transmitted nothing at all for 10 September and still has no permanent vehicle and unpaid
  agents; South Kivu transmitted nothing for 10 September; **Sud Ubangi transmits nothing at
  all**; Bas-Uélé sent no logistics data on 9, 11 or 12 September and only 38 % of its
  case-management data on 12 September.
* INSP's standing surveillance challenge remains community resistance to safe burials and
  post-mortem sampling, with the stated impact "delayed confirmation, **under-estimation of
  cases** and the continuation of transmission chains around deaths".

→ **`s` ~ Beta, mean 0.75 (90 % 0.57–0.89)** (2026-09-08 prior 0.72, 90 % 0.53–0.88); raised and
slightly narrowed because the two dominant provinces' disagreement has closed from 40 points to
29 and the burden-weighted combined ratio improved 72.0 → 76.1 %. `s` sits above Ituri's same-day
swab/alert ratio because postponed swabs are largely performed on following days (Ituri carried
7 then 13 files over; North Kivu carried 24 then 21 over and cleared them), but below North
Kivu's because the input/team-shortage and resistance failures are irrecoverable and the
partially-reporting provinces are not measured at all.

**`κ` — residual loss ~ N(0.964, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period
(the cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically linked but
never laboratory-confirmed and therefore excluded from the confirmed count. Nudged from 0.963
because that fixed pre-detection deficit is now diluted by a cumulative death count 9.4 % larger
than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths
`= a·T_c`, the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.625 × 0.97) / (0.375 × 0.75) = 0.6063 / 0.2813 = 2.156
q_gap = κ · (a + s·R)/(1 + R) = 0.964 × (0.97 + 0.75×2.156)/3.156
      = 0.964 × 2.5870/3.156 = 0.964 × 0.8197 = 0.7902
```

→ **q_gap (current death gap) = 0.791 (50 % 0.737–0.838; 90 % 0.646–0.891)**, i.e. a current-gap
death factor of **1.26×**, against 0.770 / 1.30× last week. The improvement is `s` alone; ρ moved
marginally the other way.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.791 × 0.749 ≈ 0.592` → MC median **0.586
(90 % 0.417–0.797)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: WHO records deaths
inside treatment facilities falling 30.3 % "alongside a sharp rise in community deaths" and warns
that bed capacity alone is insufficient without early detection and rapid referral; INSP reads
North Kivu's excess case fatality throughout as very late detection.

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.57 (90 % 0.30–0.81)** — **trimmed from 0.58**. The funnel's *front end* improved
again; its *back end* — the part that actually converts a signal into a confirmed case —
deteriorated on every measured indicator, and a seventh province entered the outbreak
transmitting nothing.

*This outbreak's funnel metrics over the anchor week (7–12 September 2026, six itemised days)*

| Indicator | Value | Direction |
|---|---|---|
| **National alert verification** | 1 240/1 508, 1 389/2 140, 1 666/1 941, 1 846/2 254, 1 658/1 923, 1 801/1 978 → pooled **9 600/12 324… = 9 600/11 744 = 81.7 %** against 90.1 % the week before, with only **64.9 % on 8 September** (more than a third of the day's alerts never verified) | **much worse** |
| **Investigation of validated suspected cases** | 329, 408, 386, 429, 372, 445 → **2 369/2 369 = 100 %** on every one of the six days | at ceiling |
| **Transfer of validated suspects to a CT/CTE** | 154, 229, 205, 192, 204, 197 = **1 181 of 2 369 = 49.9 %** — **below half for the first time** (53.9 % before). WHO independently reports 1 319/2 480 = **53.2 %** for 31 Aug–6 Sep and calls the gap "substantial", noting that "nearly half of the investigated suspected cases were not transferred to treatment centres" | **worse** |
| **National contact follow-up (threshold 85 %)** | 88.3 % (7 Sep), 86.5 %, **84.4 % (9 Sep, below threshold)**, 87.6 %, 87.5 %, 91.3 % (12 Sep, surveillance section; the cover page says 88.0 %) → mean ≈ 87.6 % against 87.3 % the week before. WHO: **21 120 of 24 312 = 86.9 %** seen over 31 Aug–6 Sep against **84.6 %** over 25–30 Aug. Provincial floors persist: Haut-Uélé 67.7–86.3 % (70.7 % on 12 Sep, "important setback … caused by low completeness"), Tshopo 69.5–83.5 % (72.9 % on 10 Sep, "marked decline"), Bas-Uélé 70.4–83.4 % | slightly better nationally, floors unchanged |
| **Contact elicitation (the binding gap)** | 26 816 contacts under follow-up (12 Sep) for the **1 686** cases notified in the previous 21 days = **15.9 per case** (14.4 last week), i.e. **27–40 % of the 40–60 per case Africa CDC targets** | improving, still ~a third of target |
| **IPC rings opened around confirmed cases, Ituri** | 24/77 (9 Sep), 25/83, 26/71, 28/66 → pooled **103/297 = 34.7 %** against 39.9 %; named causes an insufficiency of decontamination teams at Mangala, Komanda and Mambasa, a lack of mobility at Bambu, Mandima, Mangala and Mambasa, and IPC-input stockouts at Mandima and Nizi | **worse** |
| **Apparent test positivity** | Ituri **173/1 223 = 14.1 %** (17.3 %); **North Kivu 143/586 = 24.4 %, up from 18.1 %**; Haut-Uélé 17/279 = 6.1 %; three-province pooled 15.9 % but **case-weighted 18.2 % against 17.6 %** | mixed, net slightly worse |
| **Community-alert notification, North Kivu** | 198/450 (44.0 %, 8 Sep), 210/450 (46.6 %), 394/450 (87.5 %), 241/450 (53.5 %), **174/450 (38.6 %, 12 Sep)** — most of the province's expected community signals are never raised; only 21–25 % of the 4 750 people targeted were engaged on each of 10–12 September | **worse** |
| Geographic extension into unmonitored ground | **Sud Ubangi**, a seventh province >1 000 km west, entered on 10 September through Bulu health zone — the index case itself a community death confirmed by post-mortem swab — and carries **every alert indicator as "not available"** on 11 and 12 September | **worse** |
| **Points of entry / control** | reporting completeness climbed 71.1 % (7 Sep) → 84.6 % → 88.0 % → 86.3 % → 88.9 % → **90.6 % (12 Sep)**, but detection yield is near zero: **7 alerts from 253 549 travellers (7 Sep), 7 from 253 819, 4 from 270 138, 1 from 180 107 (10 Sep), 4 from 269 580, 6 from 260 928** — and on 12 September *all six* alerts were dead bodies, none a validated live alert. Avakubi remains closed for insecurity throughout; strikes over non-payment continued at Nzebi, Galay, Base Yedi, Pluto, Bey and Marabo; 18 of Tshopo's 30 planned points activated; Haut-Uélé 54.5 % and South Kivu 55.5 % completeness on both 11 and 12 September | completeness better, **yield still ~zero** |
| **Absconding / refusal of care** | WHO records **19 refusals of isolation in Ituri** as of 6 September; a confirmed case absconded after confirmation at **Masereka (North Kivu)** and was still listed as a challenge on 7–9 September; a confirmed case who had escaped from the **Tshopo** treatment centre **remained at home** on 10 September; a further patient escaped on 12 September; a patient at **Isiro** refused to return to the treatment centre | worse |
| **Community-engagement funding failure** | INSP records on 12 September that North Kivu's **community-engagement actors have been unpaid for more than three months** and that "refusals, resistance and sometimes violent community incidents" are **multiplying**; visibility and communication materials were completely out of stock across all Haut-Uélé health zones with providers unpaid for more than two months | **worse** |
| Laboratory capacity | **25 active laboratories**, >3 180 samples/day, new capacity at Lita, first BDBV-specific molecular diagnostic under WHO Emergency Use Listing, >400 BDBV sequences shared | better |

*External benchmarks used to centre and widen the prior*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an
  Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis
  2021;27(12):3063–72 — contact tracing identified **792/(792+8) = 99 % of case-patients with
  any contacts but only 207/(207+227) = 48–49 % of case-patients with infected contacts**
  (<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). That is exactly the split seen
  here, and the 15.9-contacts-per-case figure says the *listing* side is failing here too.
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
  markedly as a response matures, and improves last at the periphery.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.586 + 0.35·ln 0.575)` → **p_gap (current case gap) = 0.574
(50 % 0.513–0.637; 90 % 0.427–0.727)**, i.e. a current-gap case factor of **1.74×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for seven consecutive weeks.** WHO quantified it once (week
to 26 July: 272 of 839 case additions = 32.4 % and 174 of 470 death additions = 37.0 % from
retrospective reconciliation) and then stated (data as of 2 August) that the following week's
much smaller rises were due precisely to "the absence of the large retrospective data
reconciliation". Over the six itemised days of the anchor week the daily cumulative increments
track the reported daily new counts **exactly**:

| Reporting day | cumulative cases | Δ | reported new | cumulative deaths | Δ | reported deaths (community + CTE) |
|---|---|---|---|---|---|---|
| 6 Sep (WHO rpt 17) | 6 686 | +82 | — (n°115 not itemised in repo) | 3 226 | +51 | — |
| 7 Sep (n°116) | 6 757 | +71 | 71 | 3 267 | +41 | 41 (31 + 10) |
| 8 Sep (n°117) | 6 843 | +86 | 86 | 3 310 | +43 | 43 (19 + 24) |
| 9 Sep (n°118) | 6 942 | +99 | 99 | 3 349 | +39 | 39 (29 + 10) |
| 10 Sep (n°119) | 7 022 | +80 | 80 | 3 398 | +49 | 49 (31 + 18) |
| 11 Sep (n°120) | 7 113 | +91 | 91 | 3 437 | +39 | 39 (32 + 7) |
| 12 Sep (n°121) | 7 200 | +87 | 87 | 3 475 | +38 | 38 (28 + 10) |
| **6 itemised days** | **+514** | | **514** | **+249** | | **249** |

**Not one retrospective addition is visible.** WHO's 6 September report still cautions that the
national trend should be read "cautiously given reporting delays and retrospective data
reconciliation", but quantifies no batch.

*Stock–flow calibration.* Averaging the batch flow over eight weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0,
≈0, ≈0 cases) gives ≈ 35 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 70–105, against a missing stock of `7 200/0.574 − 7 200 ≈ 5 340` cases ⇒ a mechanical
β ≈ **0.013–0.020**.

→ **β ~ Beta, mean 0.075 (median 0.059; 90 % 0.019–0.21)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical
0.013–0.020 because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day, and INSP's own
harmonisations have added retrospective cases in Tshopo (14 → 15, 19 Aug) and Haut-Uélé (+1,
22 Aug) — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed 0.08 → 0.075
because a seventh consecutive absent week is seven independent weeks of evidence.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.574 + 0.059 × 0.426 = 0.599   (MC median 0.607)
q_DRC = 0.790 + 0.059 × 0.210 = 0.803   (MC median 0.808)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.607** (0.547–0.668) | 0.461–0.752 | **1.65×** (1.33–2.17) |
| deaths | **0.808** (0.756–0.851) | 0.669–0.901 | **1.24×** (1.11–1.49) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **11 850** (90 % 9 580–15 620) ⇒ ≈ **4 650 cases never captured**;
true deaths ≈ **4 300** (90 % 3 860–5 190) ⇒ ≈ **830 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 4 300/11 850 = **36.3 %** (MC median
36.8 %, 90 % 28.5–44.8 %), reproducing the benchmark 32.8 % × 1.14 = 37.4 % by construction of
the identity — while the *observed* confirmed CFR of 48.3 % is fully explained by ~39 % of cases
and ~19 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.33× better than cases** because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it recovered this
week (Ituri swab/alert 58.6 → 66.9 %, burial/alert 71.4 → 80.6 %; North Kivu 194 of 203 alerted
bodies swabbed; Haut-Uélé 100 % on all four of its reporting days). A case is captured only if
someone raises an alert, the alert is *verified* and validated, an investigation happens, the
person is transferred and a sample is collected and tested — and over the anchor week alert
verification fell to **81.7 %** (64.9 % on 8 September), only **49.9 %** of validated suspected
cases were transferred to a CT/CTE, IPC rings were opened around only **34.7 %** of Ituri's
confirmed cases, contact listing ran at **15.9 per case against a 40–60 target**, North Kivu
raised fewer than half its expected community alerts on four of five days, screening at the
crossings produced **1 alert from 180 107 travellers** on 10 September, confirmed cases absconded
in North Kivu and Tshopo and remained at large, and a whole new province joined the outbreak
transmitting no surveillance data at all. Mild and moderate illness is invisible to that funnel;
a corpse in a monitored health zone usually is not.

**Why the death gap narrowed this week.** The death factor moved back *with* the response
(1.27× → 1.24×) for one coherent reason: the epicentre's post-mortem capture recovered sharply
(Ituri swab/alert 58.6 → 66.9 %, the count of bodies buried unswabbed for community resistance
falling from 108 to a handful, though replaced in part by 14 + 9 bodies lost to **input and team
shortages**), while ρ barely moved. The case factor is essentially flat (1.66× → 1.65×) because
the death-side improvement dragged strand 1 up while the funnel's back-end deterioration dragged
strand 2 down.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it
is the same person), `z_c ~ Gamma(mean 1.28, 90 % up to 3.55)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.245, 90 % up to 0.73)` further never-ascertained deaths, truncated at
`z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 17 (data as of 6 September 2026) reports
Uganda as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable),
CFR 14.3 %**, status **ended**, while the MoH dashboard and Africa CDC report the confirmed 20 / 2
(CFR 10.0 %). Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for
the death reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of
three dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of
2 242 samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 14.1 %; **594 of 604
alerts verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under
active monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected
cases reclassified after investigation; four laboratories plus two mobile laboratories; **3 525
persons tested** and 5 465 travellers screened; a 7-1-7 Early Action Review completed; the
outbreak **declared over on 28 July 2026**; and **77 days elapsed at the anchor (86 at
`forecast_date`)** since the last confirmed case of 21/22 June with no reintroduction signal.
`z_c` is trimmed 1.30 → 1.28 and `z_d` 0.25 → 0.245 for that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from
DRC** through cross-border care-seeking and trucking, the last a truck driver symptomatic from
15 June who entered on 19 June and was isolated only on 20 June; informal cross-border movement
plus a documented DRC-side belief that "a cure is available in Uganda"; case 2 treated for
suspected malaria before recognition; contact-follow-up completeness reported inconsistently in
late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing presentation;
and WHO's continued assessment that the risk of cross-border reintroduction remains **high** given
sustained transmission in eastern DRC, Uganda being among the countries at particularly high risk
of importation — an assessment reinforced this week by North Kivu's 47.4 % surge.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.918** (0.885–0.940) | 0.820–0.958 | **1.09×** (1.04–1.22) | ≈ 21.8 (20.9–24.4) |
| deaths | **0.661** (0.630–0.694) | 0.571–0.778 | **1.51×** (1.29–1.75) | ≈ 3.03 (2.6–3.5) |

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

## 6. What changed since the 2026-09-08 prior, and why

| Item | 2026-09-08 | 2026-09-15 | Why |
|---|---|---|---|
| DRC anchor | 2026-09-05, 6 604 / 3 175, CFR 48.1 % | **2026-09-12, 7 200 / 3 475, CFR 48.3 %** | INSP SitRep N°121 (via `spread_summary.json`, `insp_fallback`); no column-shift corrections needed |
| Uganda anchor | 2026-08-23 | **2026-09-06** | WHO external situation report 17 (data as of 6 Sep) **restates** 20 / 2 confirmed + 1 probable / 1 probable and lists the status as ended |
| WHO vintage | ext. sitrep 15, data as of 23 Aug (13 d behind) | **ext. sitrep 17, data as of 6 Sep (6 d behind)** | WHO advanced two reports; WHO and INSP agree exactly on 6 Sep (6 686 / 3 226) |
| Geography | 61 of 151 health zones, six provinces | **62 of 167, SEVEN provinces** (Sud Ubangi, Bulu HZ, 10 Sep) | first extension >1 000 km west; the province transmits no surveillance data at all |
| Weekly incidence | 504 cases / 225 deaths (6 reporting days) | **596 cases / 300 deaths (7 days)** | 85 cases/day vs 84; deaths 42.9/day vs 37.5 |
| Crude CFR trajectory | peaked 48.6 %, fell to 48.1 % | **plateau 48.2–48.4 %**; weekly incremental ratio **50.3 %** vs 44.6 % | the incremental ratio rose again; Ituri's incremental CFR (55.7 %) now exceeds North Kivu's (47.2 %) |
| Delay-adjusted CFR | 0.4960 | **0.4970** | marginally higher crude CFR; censoring correction similar (effective denominator 97.1 % vs 96.9 %) |
| λ (severity uplift) | 1.14 | **1.14 (held)** | national beds 1 366 at **62.0 %** occupancy, Ituri 43–48 % all week, CTE deaths −30.3 %, recoveries 1 671, North Kivu CFR 65.9 → 61.9 % — offset by North Kivu at **150.0 %** occupancy on 12 Sep with 49 % of patients outside CTEs, 45.1 % of the week's cases in the 61.9 %-CFR province, and unchanged structural gaps in Haut-Uélé, Bas-Uélé and Tshopo |
| **ρ (non-CTE share of reported deaths)** | 0.62 (sd 0.055) | **0.625 (sd 0.05)** | INSP flow **76.0 → 68.3 %** but cumulative-consistent **0.595 → 0.602**; **WHO's implied share is now 75.0 %, above INSP's flow instead of 5–7 points below it**, so the source divergence that justified widening has closed |
| **`s` (non-CTE death capture)** | 0.72 (0.53–0.88) | **0.75 (0.57–0.89)** | Ituri swab/alert **58.6 → 66.9 %**, burial/alert **71.4 → 80.6 %**; North Kivu 194/203 = 95.6 %; combined on comparable days **72.0 → 76.1 %**; residual losses now driven by input/team shortages (14 bodies on 10 Sep, 9 failed burials on 12 Sep) rather than mass resistance |
| Case-funnel prior (strand 2) | 0.58 (0.31–0.82) | **0.57 (0.30–0.81)** | verification **90.1 → 81.7 %** (64.9 % on 8 Sep), transfer **53.9 → 49.9 %** (below half), Ituri IPC rings **39.9 → 34.7 %**, North Kivu positivity **18.1 → 24.4 %** while taking 45.1 % of cases, North Kivu community alerts 38.6–53.5 % of expected, Sud Ubangi silent — against Ituri positivity 17.3 → 14.1 %, contact follow-up 86.9 % (WHO), contacts/case 14.4 → 15.9, PoE completeness to 90.6 %, 25 laboratories |
| κ | 0.963 | 0.964 | fixed pre-detection deficit diluted by a 9.4 % larger cumulative |
| **Backfill credit β** | 0.08 (0.021–0.22) | **0.075 (0.019–0.21)** | batch reconciliation now absent **seven** weeks running; zero retrospective additions over 7–12 Sep |
| **DRC cases factor** | 1.66 (1.34–2.19) | **1.65 (1.33–2.17)** | current-gap factor 1.76 → **1.74**: the death-side gain lifted strand 1, the funnel's back end pulled strand 2 down — near-cancellation |
| **DRC deaths factor** | 1.27 (1.12–1.57) | **1.24 (1.11–1.49)** | current-gap factor 1.30 → **1.26**: `s` recovered while ρ barely moved |
| **Uganda cases factor** | 1.09 (1.04–1.22) | **1.09 (1.04–1.22)** | counts unchanged; the lengthening closure (77 days past the last case at the anchor, 86 at `forecast_date`) trims `z_c` |
| **Uganda deaths factor** | 1.52 (1.29–1.76) | **1.51 (1.29–1.75)** | unchanged mechanism: WHO's probable death against a denominator of three, restated in report 17 |

Direction of travel for DRC: **last week's deterioration was reversed on the death side and only
partly offset on the case side.** The current-gap factors moved 1.76 → **1.74** (cases) and
1.30 → **1.26** (deaths). The proximate causes are in-repo and mutually consistent: post-mortem
capture in the epicentre recovered sharply (Ituri swab/alert 58.6 → 66.9 %), WHO's own community
death share now corroborates INSP's rather than contradicting it, and national bed capacity
finally exceeds demand — while alert verification collapsed to 81.7 %, transfer to a treatment
centre fell below half, ring opening fell to 35 %, North Kivu simultaneously took 45 % of cases,
doubled-back to 24.4 % test positivity and hit 150 % bed occupancy with half its patients outside
CTEs, and a seventh province joined the outbreak transmitting nothing at all. The published
(permanent) factors move a little less than the current-gap factors because the smaller backfill
credit works in the opposite direction. Both views are stated so a reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this
   setting truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of
   54.8 %), then `p/q → 1` and case underreporting collapses toward the death figure (~1.24×). If
   the true CFR is at or below the pooled 32.8 %, case underreporting rises above 1.9×. This
   drives the 90 % interval of 1.33–2.17.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set
   β = 0 and the DRC factors are **1.74 (cases) and 1.26 (deaths)**; set β at its 95th percentile
   (0.21) and they are **1.50 and 1.19**. It is calibrated from eight WHO/INSP weeks — one with a
   large reconciliation, seven with none — and an assumed 2–3-week lag the repository does not
   measure. WHO's own 6 September caution that trends be read "cautiously given reporting delays
   and retrospective data reconciliation" is a standing warning that a batch could still arrive.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment).
5. **The ρ signal is now pulled in two directions by its own sources.** INSP's daily flow fell
   76.0 → 68.3 % while WHO's weekly implied share rose to 75.0 %; the 8 September day alone was
   44.2 % community against 82.1 % on 11 September. The published ρ = 0.625 is pinned by the
   cumulative-consistent 0.602 rather than by either flow. If the true cumulative share is nearer
   WHO's 75 %, `q` is overstated and the death factor belongs nearer 1.33×; at 0.55 it belongs
   nearer 1.18×.
6. **`s` is not directly measured**, and its two provincial inputs still disagree by 29 points
   (Ituri 66.9 % vs North Kivu 95.6 %). Both are computed over reporting health zones only, and
   Bas-Uélé, Haut-Uélé, Tshopo, South Kivu and Sud Ubangi contribute single-figure denominators or
   nothing. A true capture–recapture estimate would need two overlapping line lists — safe-burial
   records versus the DHIS2 confirmed list — which the repository does not contain and which
   remains the single highest-value missing dataset here.
7. **The failure mode on the burial side has changed, and may not be stable.** Last week's losses
   were community resistance (108 bodies unswabbed); this week's are **input and team shortages**
   (14 bodies at Fataki and Mandima on 10 September, nine failed burials on 12 September) against
   a background of continuing resistance at Bunia, Nizi, Nia-Nia, Aru, Nyankunde, Mambasa,
   Rwampara, Bambu and Komanda. Logistics failures are in principle fixable and resistance is not,
   so `s` could improve faster than assumed — or collapse again if the unpaid-provider strikes
   spread from the crossings to the burial teams.
8. **Alert verification fell 8 points and the alert flow remains volatile** (1 508 → 2 140 →
   1 941 → 2 254 → 1 923 → 1 978, with 64.9 % verified on 8 September). Every ratio computed on
   alert denominators (swab/alert, burial/alert, verification, transfer) inherits that
   instability, and the 12 September report is internally inconsistent on contact follow-up
   (88.0 % cover page vs 91.3 % surveillance section).
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al. *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. No BDBV serosurvey exists for the present outbreak.
10. **Geographic heterogeneity is averaged away, and the geography changed this week.**
    Ascertainment plausibly ranges from moderate in Ituri (CFR 45.6 %, 78.0 % of the caseload,
    positivity 14.1 %, swab/alert 66.9 %); to a mirror image in North Kivu (CFR 61.9 %,
    positivity 24.4 %, beds at 150 %, community alerts <50 % of expected, but swab/alert 95.6 %);
    to essentially unmeasured in Haut-Uélé (follow-up 70.7 % on 12 Sep with "low completeness"),
    Tshopo (follow-up to 72.9 %, 18 of 30 control points, no burial at all on 9 Sep), Bas-Uélé
    (no CTE, no ambulance, no logistics data on three days) and **Sud Ubangi, which reports
    nothing whatever**. The single national number is a burden-weighted average dominated by
    Ituri, and it now silently includes a province with zero surveillance output.
11. **The funding/strike cluster is visibly degrading indicators and is widening.** North Kivu's
    community-engagement actors have been unpaid for more than three months with incidents
    "multiplying"; Haut-Uélé's providers unpaid for more than two months with all communication
    materials out of stock; point-of-control providers on strike at Nzebi, Galay, Base Yedi,
    Pluto, Bey and Marabo; Ituri's risk-communication pillar lacks transport. If it persists it
    will degrade both funnels; the parameters price in only its observed effect to date.
12. **The WHO/INSP community-death divergence has closed but only on one week of overlap.** WHO's
    implied 75.0 % for 31 August–6 September is derived from its treatment-facility death count
    (69 of 276), not stated directly as a share, and one week is thin evidence on which to narrow
    ρ's sd.
13. **Compassionate ERVEBO remains an unquantified wildcard.** ERVEBO is licensed against *Zaire*
    ebolavirus and WHO states it should not be used programmatically for Bundibugyo virus. It is
    being given to frontline workers in the newest, smallest foci and cannot affect the cumulative
    counts at this anchor; λ is not moved for it.
14. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read
    as "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained
    percentages. The episode has been formally closed since 28 July, and its anchor now rests on
    WHO's 6 September restatement rather than on an absence of new counts.
15. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `forecasts/underreporting/2026-09-15_underreporting_model.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.958, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped,
to within rounding (tolerances 0.0015 and 0.006), for all four (country, metric) pairs;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; 6 rows per country; one consistent
`anchor_date` per country (DRC 2026-09-12, Uganda 2026-09-06); case and death reporting rates
differ materially in both countries and in **opposite directions** (DRC 0.607 vs 0.808; Uganda
0.918 vs 0.661); DRC and Uganda differ materially on both metrics; header matches the
specification exactly and carries no `horizon` / `days_from_anchor` column; every figure traces to
an in-repo file or to a cited published source.
