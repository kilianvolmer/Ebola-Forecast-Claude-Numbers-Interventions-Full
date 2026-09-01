# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-09-01
**Output:** `forecasts/underreporting/2026-09-01_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `forecasts/underreporting/2026-09-01_underreporting_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will
never be captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate,
**not** a four-week forecast of counts, regime or spillover, and there are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv`, `2026-08-04_full.csv`,
`2026-08-11_full.csv`, `2026-08-18_full.csv`, `2026-08-25_full.csv` and
`reasoning/2026-08-25_underreporting-full.md` — used as a prior and explicitly compared against
in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-08-30** | **6 100** | **2 950** | `data/spread-summaries/spread_summary.json` attributes 6 100 / 2 950 and case fatality **48.4 %** to **INSP situation report N°108 for the reporting day 30 August 2026**; `data/processed/DRC_numerical_data_daily.csv` carries the same reporting day with the columns shifted (6 100 sits in the *recovered* column, 39 — the day's 19 community + 20 intra-CTE deaths — in the *cases* column), and `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` gives the provenance (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, PDF `SitRep_MVEBDB_108_30_08_2026.pdf`, report number 108) and lists `national_cumulative_confirmed_deaths` among that row's `missing_columns` |
| Uganda | **2026-08-16** | **20** | **2** | Counts last explicitly restated by **Africa CDC executive situation brief No. 83** (reporting date 8 August 2026) in `spread_summary.json`, identical to `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date` 2026-07-28). **WHO's report of 16 August 2026** (`context_summary.json`) records Uganda at **31 consecutive days without a new confirmed case** since the last patient was discharged on 16 July, with all contacts through 21-day follow-up, so the counts are unchanged at that date. Africa CDC's continental indicator tables on the data of **26–28 August** still carry Uganda's four health-worker infections and zero health-worker deaths unchanged, corroborating that nothing has moved since; no source restates the national totals after 16 August, so the anchor is not advanced |

**Crude confirmed CFR, DRC, at the anchor:** 2 950 / 6 100 = **48.36 %** (INSP states 48.4 %).

**Supporting DRC figures at the anchor** (INSP SitRep N°108 via `spread_summary.json`): 59 new
confirmed cases and 39 confirmed deaths in 24 h (**19 community deaths confirmed by post-mortem
swab, 20 inside treatment centres**); six affected provinces, **60 of 151 health zones (39.7 %)**
and 246 of 3 104 health areas (7.9 %); provincial split **Ituri 5 016 / 2 274 (CFR 45.3 %,
82.2 % of the national caseload)**, **North Kivu 836 / 566 (67.7 %)**, Haut-Uélé 222 / 97 (43.7 %),
Tshopo 19 / 8 (42.1 %), South Kivu 3 / 1 (33.3 %), Bas-Uélé 4 / 3 (75.0 %). The provincial sums
give 6 100 cases and 2 949 deaths against the national 2 950 — a one-unit rounding-level
discrepancy typical of these reports and unchanged in character from previous weeks.

**Supporting Uganda figures** (`numerical_data_uganda_numerical_values.csv`): 18 recoveries,
15 imported / 5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of
which 821 completed 21 days, 604 alerts of which 594 verified, 3 525 persons tested,
5 465 travellers screened.

### 1.1 In-repo data corrections applied

The processed CSV is a PDF-grid scrape and carries recurrent column shifts and failed parses.
Every replacement value below is the value `spread_summary.json` attributes to the named INSP
situation report for that reporting day; all are implemented in `OVERRIDES` in the model script.

1. **2026-08-06** carries `cases=5, deaths=53, recovered=3, suspected=4` — not cumulative
   values; the metadata JSON's `insp_gap_fallbacks` block shows a failed grid parse. Replaced
   by SitRep n°084 = **4 120 / 1 887**.
2. **2026-08-08** carries 4 209 / 1 916, which SitRep n°085 and Africa CDC brief No. 82 both
   attribute to the reporting day **7 August**; re-dated, and 5 and 8 August filled from
   n°083 = 4 053 / 1 850 and n°086 = 4 294 / 1 960.
3. **2026-08-12, -13, -14** have deaths and recovered **transposed** (2 184 / 2 214 / 2 272 are
   the death series, per n°090–n°092).
4. **2026-08-16** carries no death value (2 378, n°094); **2026-08-18** carries the death value
   in the recovered column (2 476, n°096).
5. **2026-08-21 / -22 / -23** are column-shifted: n°099 = 5 458 / 2 606, n°0100 = 5 514 / 2 642,
   n°101 = 5 584 / 2 680.
6. **New this run.** **2026-08-27** carries the death value (2 824) in the cases column;
   n°105 = **5 863 / 2 824**. **2026-08-29** likewise; n°107 = **6 041 / 2 911**.
   **2026-08-30** carries 6 100 in the recovered column and 39 (the day's new deaths) in the
   cases column; n°108 = **6 100 / 2 950**. Without these three corrections the anchor week
   would appear to *halve*.
7. **New this run — a genuine source disagreement, not a parse error.** For **2026-08-25** the
   GitHub/INSP series carries **2 755** deaths while SitRep n°103's summary and provincial
   tables give **2 744**. The daily-flow chain settles it: 2 715 (24 Aug) + 29 (11 community +
   18 intra-CTE) = 2 744, and 2 744 + 42 = 2 786 = n°104 (26 Aug), whereas 2 755 breaks the
   chain in both directions. **2 744 is retained.** (The same report is separately flagged
   in-repo as internally inconsistent: its key-messages box repeats the previous day's
   5 656 / 2 715 against the 5 713 / 2 744 of its own tables.)

### 1.2 Source reconciliation on matching dates

INSP (the national authority), WHO and Africa CDC agree on the anchor-period cumulative
totals wherever their vintages overlap: for **16 August**, WHO external situation report 14,
Africa CDC brief No. 91 and INSP SitRep n°094 all give **5 021 / 2 378 (CFR 47.4 %)**.
**WHO's vintage has not advanced this week** — external situation report 14 (data as of
16 August) remains the newest in the repository, so it is now *fourteen* days behind the anchor
and the WHO-derived quantities used below (the cumulative community-death share, the six-week
community-death average, treatment capacity) are correspondingly stale; Africa CDC runs to
28 August and INSP to 30 August. Where a discrepancy remains, **INSP is retained** (§1.1 item 7).
`context_summary.json` also records that Africa CDC's own briefs on the data of 25–28 August
carry inconsistent report numbers and mis-cite their INSP source numbers, so their daily figures
"cannot be traced reliably" — a further reason to prefer INSP directly.

For **Uganda** the MoH dashboard and Africa CDC give the confirmed **20 / 2 (CFR 10.0 %)** while
**WHO carries 21 cases / 3 deaths (CFR 14.3 %)** because it additionally counts **1 probable
case = 1 probable death**. This is a case-definition difference, not a count disagreement, and
WHO — the more authoritative source on classification — is followed for the probable, which is
load-bearing for the Uganda death estimate (§5).

Qualitative evidence comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `health_system`, `security_access`,
`population_mobility`, `funding_resources`), `data/spread-summaries/spread_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json`
(underlying sources INSP, WHO AFRO, Africa CDC). **No current-outbreak figure in this document
comes from the web**; the web was used only to re-verify the published methods and benchmarks
cited in §3, all of which were read back off source this run (inline links).

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active` with last confirmed case 2026-08-30.
  Daily confirmations over the anchor week were 72, 57, 81, 69, 82, 96, **59** (516 in seven
  days) with 270 confirmed deaths. The outbreak reached its **58th, 59th and 60th health zones**
  (Ganga, Bas-Uélé, 24 August; Biena and Manguredjipa, both North Kivu, 26 August). WHO's most
  recent assessment (16 August) judges that transmission "has not yet entered a clear declining
  phase", that this is the largest Bundibugyo virus disease outbreak ever recorded and the
  second-largest Ebola disease outbreak on record, and that "current interventions are not yet
  achieving sufficient speed, coverage or intensity to interrupt transmission".
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries Uganda
  as `status: ended`; the **MoH declared the outbreak over on 28 July 2026** (Africa CDC brief
  No. 71), with no confirmed case since 21/22 June. WHO's report of 16 August records 31
  consecutive days without a case and all contacts through 21-day follow-up.
  *Judgement call (unchanged from 2026-08-04, -11, -18 and -25):* under a strict reading of
  "active/ongoing transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired**, in two
  districts, with health-worker infections — and (b) the completeness of its now-frozen
  cumulative totals remains a meaningful, estimable quantity. Its six rows must be read as a
  **retrospective ascertainment estimate for a closed episode**, not as an active-transmission
  nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician
  returning from Bunia, notified 24 June 2026), recovered 4 July, no secondary transmission
  among the five traced flight contacts; `status: ended` (WHO, 16 August: 43 consecutive
  case-free days).
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in
  Bunia, treated at Frankfurt University Hospital); medevac only, no local transmission.
  `spread_summary.json` carries it as `status: active` solely because the single medevac was
  reported in the week preceding the report that recorded it, with no case date attached;
  WHO's own country summary table lists only DRC, Uganda and France.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so
  no underreporting estimate is meaningful for them.
* **South Kivu** remains inside the DRC estimate but contributes nothing: `status: ended`,
  3 cumulative cases, last confirmed case 29 May, and it transmitted no alert data at all on
  26, 28 and 30 August.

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
recover (§3.6). Everything is propagated by Monte Carlo (600 000 draws, seed 20260901).

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
reconciled in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across
sitrep gaps) and `F` the CDF of the delay from *case report* to *death report*. Because a
majority of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem
swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus
`1 − w0` on a Gamma with mean 6 d (sd 4 d), `w0` set to the non-CTE share of confirmed deaths
(§3.3).

*Method source (re-verified this run):* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP,
*Early epidemiological assessment of the virulence of emerging infectious diseases*, PLoS ONE
2009;4(8):e6852, PMID 19718434; implemented as `cfr_static()` in the epiverse-trace **cfr**
package (<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, which
states the `u_t` denominator-correction formula
`u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009 as its reference — both
re-read off the page this run).

* Crude CFR 0.4836 → **delay-adjusted CFR = 0.4996** at `w0 = 0.60, μ = 6 d`.
  Effective denominator **5 904 of 6 100 reported cases (96.8 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and smaller than last week (96.0 %)
  because daily incidence continued to flatten.
* Sensitivity: 0.4904 (`w0 = 0.75, μ = 4 d`) to 0.5169 (`w0 = 0.45, μ = 9 d`).
* Sampled as **N(0.4996, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR continues its monotone climb on the reconciled in-repo series —
25.5 % (21 Jun) → 32.1 % (5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul) → 44.1 % (26 Jul) →
44.9 % (2 Aug) → 47.4 % (16 Aug) → 47.9 % (22 Aug) → 48.0 % (23–25 Aug) → 48.1 % (26, 28 Aug) →
48.2 % (27, 29 Aug) → **48.4 % (30 Aug)** — which WHO attributes to delayed case detection,
referral and access to treatment plus the continued predominance of community deaths, i.e. WHO
reads the rise as an **ascertainment artefact**, not increased virulence. The rise decelerated
again this week (+0.5 points against +0.9 the week before and +1.5 the week before that).

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species 60.6 %;
Zaire 66.6 %, Sudan 48.5 %, Taï Forest 0 %).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431 (<https://pubmed.ncbi.nlm.nih.gov/37992431/>;
full text <https://www.sciencedirect.com/science/article/pii/S1876034123003581>).

Supporting primary BDBV benchmarks (web, cited as background, both re-verified this run):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 36 confirmed + 21 probable + 5 suspect = 62
  cases, 34 deaths, **CFR 54.8 %**; **ETC-treated confirmed 9/18 = 50.0 %**, community cases
  19/34 = 55.9 % (community *probable* 93.8 %, community-detected *confirmed* 22.2 %).
  Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333,
  doi:10.1371/journal.pone.0129333 (<https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>, read
  back off the full text this run). The cleanest illustration of the mechanism modelled here:
  *how* a case is detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.

The pooled 32.8 % (sampled as N(0.328, 0.0367) from its 95 % CI) is multiplied by a **severity
uplift λ ~ N(1.14, 0.12) truncated [0.85, 1.60]** — **held at 1.14**, because this week's small
therapeutic gains and its capacity losses roughly cancel:

*Upward (why λ > 1)*
* **No licensed BDBV vaccine and no proven therapeutic** (`pharma_summary.json`). Oxford's
  Phase I ChAdOx1 BDBV trial (50 healthy adults, first vaccinated 24 July) and Moderna's
  mRNA-1469 Phase 1 are still trials; the PARTNERS platform trial (MBP134 / remdesivir) is
  enrolling. None is available treatment at the anchor.
* **North Kivu reached its highest recorded bed over-saturation, 128.2 % (282 patients for
  220 beds) on 30 August**, after 107.3 % on 28 August, with part of its suspected cases
  isolated in facilities that are not treatment centres.
* **Ituri's referral capacity collapsed on 30 August**: INSP reports **27 ambulances without
  fuel across six health zones** plus three out of order.
* **Bas-Uélé ran out of basics on 30 August** (hydro-alcoholic gel, single-use gowns,
  handwashing devices, reusable aprons) and still has neither a standards-compliant treatment
  centre nor a partner supporting case management; Haut-Uélé has no standards-compliant centre
  at Isiro or Wamba; Tshopo's centre has "low reception capacity" and Bafwasende none.
* **Provincial lethality remains extreme where detection is late**: North Kivu 67.7 % against
  Ituri 45.3 % — a 22.4-point gap INSP has read throughout as "the mark of very late detection".
  Butembo health zone alone stands at 76.3 %.
* Care-quality gaps continue to drive absconding and refusal (§3.5).

*Downward (why λ is not larger)*
* **ERVEBO vaccination of frontline workers began**: 20 personnel vaccinated at Buta (Bas-Uélé,
  26 August) and 122 at HGR Makiso-Kisangani (Tshopo, 27 August, official launch by the
  Minister of Health), with kits, gowns and mobility support following. ERVEBO is licensed
  against *Zaire* ebolavirus and has **no established BDBV cross-protection**, the numbers are
  tiny, and none of it can have affected the anchor's *cumulative* CFR.
* Capacity did expand: the Musienene treatment centre erection was completed (28 August),
  Tshopo's isolation base rose from 14 to 25 beds and received its first batch of Ebola
  medicines (Enabel), medicines and nutritional inputs were pushed to the newly affected
  Biena and Manguredjipa zones, and Ituri sits at 53.6 % occupancy (524 of 978 beds).
* Cumulative recoveries reached 1 366 (29 August), and Ituri's provincial CFR of 45.3 % is
  close to the Isiro ETC figure of 50 % and MacNeil's acute-phase 40 %.

→ **CFR_true = 0.372 (50 % 0.335–0.412; 90 % 0.286–0.473)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.746 (90 % 0.565–0.961)**, capped at 1 because a death
must first be a case and post-mortem swabbing is the principal death-capture route, so cases
cannot be better ascertained than deaths here.

Laboratory cross-checks of the same signal **improved** this week: pooled Ituri new-sample
positivity over 25–30 August was **300/1 686 = 17.8 %** (14.7 %, 34.2 %, 14.7 %, 18.4 %, 17.8 %,
14.1 %) against 20.5 % at the previous anchor and 30.9 % on 15 August; North Kivu ran
**101/1 089 = 9.3 %**. Positivity in the *newest* foci remains far higher and erratic —
Haut-Uélé 23.8 %, 100 % (11 of 11), 17.4 %, 22.6 %, **35.2 %** over 26–30 August — so
ascertainment is still worst exactly where the outbreak is newest.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths**

| Measurement | Value | Source |
|---|---|---|
| INSP daily community vs intra-CTE split, 24 Aug | 18/35 = 51.4 % | `spread_summary.json` (SitRep n°102) |
| 25 Aug | 11/29 = 37.9 % | n°103 |
| 26 Aug | **35/42 = 83.3 %** | n°104 |
| 27 Aug | 23/38 = 60.5 % | n°105 |
| 28 Aug | 24/38 = 63.2 % | n°106 |
| 29 Aug | **41/49 = 83.7 %** | n°107 |
| 30 Aug | 19/39 = 48.7 % | n°108 |
| **Pooled anchor week 24–30 Aug** | **171/270 = 63.3 %** (against 185/317 = 58.4 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3–30 Aug** | **700/1 132 = 61.8 %** | arithmetic |
| WHO six-week average (16 Aug, unchanged vintage) | ~162 community vs ~98 facility deaths/week = 62.3 %; WHO states "approximately 60 %" | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths occur outside designated treatment facilities | ″ |

WHO's operational definition matters: a "community death" is any death occurring outside a
*designated* Ebola treatment facility, "including at home, in the community or in another
(non-Ebola) health facility", and **approximately 30 % of them occur in non-designated health
facilities**.

Cumulative-consistent arithmetic:
`(0.554 × 1 707 + 0.618 × (2 950 − 1 707)) / 2 950 = (945.7 + 768.2)/2 950 =` **0.581**,
where 0.618 = 700/1 132 is the pooled community share of the deaths itemised on 3–5 and
9–30 August. The recent *flow* measures (63.3 % this week; WHO's 62.3 % six-week average)
bracket this from above, and the flow has **risen** — two of the seven anchor-week days ran above
83 %.
→ **ρ ~ N(0.60, 0.05) truncated [0.47, 0.76]** (nudged up from 0.59; 2026-08-11 prior 0.60).
This is the week's main *adverse* movement: a larger share of the death stream now flows through
the lower-capture channel.

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. (The **329** Ituri treatment-centre deaths "to be
allocated" by health zone on 30 August — up from 280 on 25 August and 233 on 22 August — are
*inside* the national total; only their geographic attribution is pending, so they are not an
undercount at all.) → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

*Upward evidence — the signal improved again this week*
* **Ituri's swab/alert ratio rose from 63.1 % to 250/354 = 70.6 %** (71/86, 65/87, 66/98, 48/83
  on 25, 26, 27 and 30 August) and its **burial/alert ratio from 81.8 % to 299/354 = 84.5 %**
  (82, 78, 77, 62 burials).
* **North Kivu still swabs nearly every body it is alerted to**: 44/44 (24 Aug), 36/37 (25 Aug),
  37/54 (26 Aug), **52/52 with no failure (27 Aug)** — pooled **169/187 = 90.4 %** — and swabbed
  56 bodies for 53 burials on 30 August; 36/36 without failure on 23 August.
* **Combining the two provinces that carry essentially the whole burden, 419/541 = 77.4 %** of
  alerted bodies were swabbed on the day (74.6 % the week before, 74.1 % the week before that).
* Haut-Uélé swabbed 7/7 for five burials (25 Aug) and 4/4 for four burials (30 Aug); Bas-Uélé
  swabbed 2/2 (25 Aug), 1/1 at the PK15 Bale point of control (28 Aug) and three bodies (30 Aug).

*Downward evidence*
* **Community resistance directly cost nine post-mortem swabs in Ituri on 30 August**, on top of
  nine technical swab failures — 18 of 83 alerted bodies unswabbed in a single day.
* **Insecurity is costing post-mortem ascertainment at the crossings**: two bodies intercepted at
  Zunguluka could not be swabbed for security reasons (23 Aug); the body intercepted at Mangina
  (Komanda) likewise on 24 and 25 August; the body intercepted at **Magambe (Haut-Uélé) was
  released by the security services before it could be swabbed on 26 August**, so 0 % of
  intercepted bodies were swabbed that day, an incident INSP repeated as a challenge on 27–30
  August; a body was snatched from the Pawa treatment centre and had to be intercepted by police
  at PK 8 (30 Aug); a body was carried off from the Isiro treatment centre and exposed in town.
* **Haut-Uélé has now mapped 10 of its 24 health areas as areas of resistance** (30 Aug).
* **Burial teams are being depleted and attacked**: a member of the Ituri decontamination and
  burial team was killed in a road accident at Bambu and two others assaulted at Makabo
  (24 Aug); a president of a community animation cell was murdered at Mangothe (Beni); the road
  to the Bundji cemetery (Beni) remained impassable every day of the week and the security
  pillar had to escort the burial team there.
* **Burial/IPC reporting completeness stays thin**: North Kivu's infection-prevention reporting
  covered only 7 of its 12 health zones on 22 and 23 August (Vuhovi, Kalunguta, Masereka, Lubero
  and Goma transmitting nothing) and its section carried no data at all on 28 August; the
  ratios above are measured on reporting zones only.
* INSP's standing surveillance challenge remains community resistance to safe burials and
  post-mortem sampling, with the stated impact "delayed confirmation, **under-estimation of
  cases** and the continuation of transmission chains around deaths".

→ **`s` ~ Beta, mean 0.75 (90 % 0.56–0.90)** (2026-08-25 prior 0.74, 90 % 0.55–0.89). `s` sits
above the same-day swab/alert ratio because postponed swabs and burials are largely performed on
following days (North Kivu carried 14–17 alerts over on several days and cleared them), but
below it in the provinces that report partially or not at all.

**`κ` — residual loss ~ N(0.962, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period
(the cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated on social media
before the 8 May notification, laboratory confirmation only 14–15 May; a retrospective review at
Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically
linked but never laboratory-confirmed and therefore excluded from the confirmed count. Nudged
from 0.961 because that fixed pre-detection deficit is now diluted by a cumulative death count
11.7 % larger than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths
`= a·T_c`, the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.60 × 0.97) / (0.40 × 0.75) = 0.5820 / 0.3000 = 1.940
q_gap = κ · (a + s·R)/(1 + R) = 0.962 × (0.97 + 0.75×1.940)/2.940
      = 0.962 × 2.4250/2.940 = 0.962 × 0.8248 = 0.7935
```

→ **q_gap (current death gap) = 0.795 (50 % 0.739–0.843; 90 % 0.642–0.896)**, i.e. a current-gap
death factor of **1.26×** — essentially flat on last week's 0.790 / 1.27×, because the ρ rise
(worse) cancels the `s` improvement (better).

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.795 × 0.746 ≈ 0.593` → MC median **0.585
(90 % 0.415–0.792)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: INSP reads North
Kivu's excess case fatality as very late detection and concluded on 3 August that "transmission
still largely escapes the early-detection system"; WHO (16 August) attributes the CFR rise to
detection, referral and access delays plus the predominance of community deaths, and concludes
that "the combination of very high mortality, substantial deaths outside designated treatment
facilities, increasing surveillance workload and uneven response capacity suggests that current
interventions are not yet achieving sufficient speed, coverage or intensity to interrupt
transmission".

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.58 (90 % 0.32–0.82)** — nudged up from 0.56. The operational funnel improved
materially on the *measured* case-finding indicators this week; the offsets are the alert
verification rate, the transfer of validated suspects, three more health zones and the
point-of-entry network.

*This outbreak's funnel metrics over the anchor week (24–30 August 2026)*

| Indicator | Value | Direction |
|---|---|---|
| **IPC rings opened around confirmed cases, Ituri** | 21/101 (25 Aug), 31/50, 27/52, 29/33, 33/45, 18/41 (30 Aug) → pooled **159/322 = 49.4 %** against 118/582 = 20.3 % the week before; household decontamination **686/828 = 82.9 %**. Named causes of the residual shortfall: insufficient decontamination teams (Fataki, Mangala, Nizi), lack of mobility (Komanda, Bambu, Mandima, Mangala), input stock-outs and family refusals | **much better** |
| **Investigation of validated suspected cases** | 390/390, 431/431, 400/400, 395/395, 320/320, 258/258 → **2 194/2 194 = 100 %** on INSP's surveillance tables, against 90.3 % the week before. *Caveat:* the 26 August key-messages box states a weak surveillance performance of **68.0 %** investigated against its own section's 100 % — an internal inconsistency INSP itself publishes | better, with a flagged inconsistency |
| **Contact elicitation (the binding gap)** | national contacts under follow-up per case notified in the previous 21 days: **24 330 / 1 719 = 14.2** (against ≈12.4 a week earlier — 22 015 contacts on 23 Aug for the 1 782 cases of 3–23 Aug) — i.e. **24–35 % of the 40–60 per case Africa CDC targets**, against Africa CDC's own published **17.7–26.5 % of the 78 000–118 000 contacts expected** (12–15 Aug, its most recent statement). But Ituri's *daily* listing around cases fell: 246, 335, 71, 189, 242, 202 = **1 285 for 309 Ituri cases = 4.2 per case** (6.5 last week) | stock better, daily flow worse |
| National contact follow-up (threshold 85 %) | 80.9 % (24 Aug), 84.6 %, 82.3 %, 87.3 %, 84.4 %, 82.4 %, 86.3 % — Ituri 86.8–89.9 %, Tshopo 44–100 % (44 % on 29 Aug), North Kivu 73.3–84.8 %, **Haut-Uélé 57.4–84.0 %**, **Bas-Uélé 48.2–63.3 %**. Africa CDC heads its 25–28 August briefs "read the contact follow-up rate with caution" | flat / below target |
| Alert verification / volume | 2 371 → 2 026 → 2 033 → 2 025 → 1 830 → 1 628 alerts; verification 91.7 %, 82.8 %, 86.3 %, 80.9 %, **77.4 % (29 Aug)**, 94.7 % → pooled **10 203/11 913 = 85.6 %** against ~88.6 % the week before. Alert *volume* is up ~25 % on the week | **worse** |
| **Transfer of validated suspects to a CT/CTE** | 204, 200, 213, 248, 181, 133 = **1 179 of 2 194 = 53.7 %** — nearly half of validated suspected cases never reach an isolation structure | **worse** |
| Geographic extension into unmonitored ground | **58th, 59th and 60th health zones** (Ganga 24 Aug; Biena and Manguredjipa 26 Aug); Haut-Uélé transmitted **no alert or contact-follow-up data at all on 25 Aug**; South Kivu transmitted none on 26, 28 and 30 Aug | **worse** |
| Apparent test positivity | Ituri **300/1 686 = 17.8 %** (20.5 % last week); North Kivu 9.3 %; but Haut-Uélé 100 % (11/11) on 27 Aug and 35.2 % on 30 Aug | better nationally, worse at the frontier |
| Points of entry / control | **only 1 of Ituri's 11 strategic crossings (9.09 %) functioned without interruption on every day of the week**, Avakubi non-functional for security reasons; national report completeness 81.9 %, 83.2 %, 89.5 %, 84.8 %, 80.8 %, 83.7 %, with Bas-Uélé 35–60 %, Haut-Uélé 36–72.7 % and South Kivu 55.5 %; only 7 of Tshopo's 20 control points activated (35 %); detection yield near zero (5 alerts from 323 949 travellers on 25 Aug; 10 from 254 483 on 30 Aug) | **worse** |
| Absconding / refusal of care | **20 refusals of isolation in Ituri on 30 August**; a suspected case refused isolation at Nia-Nia (28 Aug); **three escapes at Isiro and a refusal of sampling by three persons deprived of liberty in Haut-Uélé (29 Aug)**, still under active search on 30 Aug; a validated live suspected case at Magambe refused transfer (29 Aug) | worse |
| Record completeness | 329 Ituri treatment-centre deaths still "to be allocated" by health zone (30 Aug), up from 280 (25 Aug); Africa CDC calls on 27–28 Aug for "discordant or unventilated data to be reconciled quickly"; INSP's epidemic curve still rests on partial DHIS2 extracts | worse |
| Pillar reporting | eight Ituri health zones did not transmit contact-follow-up data on 22 Aug and **eleven on 24 Aug**; community-feedback reporting covers only 8 of Ituri's 28 affected health zones (19 %); psychosocial coverage limited to 5–6 of the 11 Ituri zones that notified, absent from Bambu, Nia-Nia, Mambasa and Lolwa; North Kivu transmitted nothing for the pillar on 30 Aug | worse |
| Insecurity / access | assaults on response teams at Isiro and Pawa (24–25 Aug), a Red Cross decontamination team assaulted at Avenue Nganzi (23 Aug), providers assaulted at Mudzibala (23 Aug), Wazalendo combatants sensitised to secure three North Kivu control points (29 Aug), Bafwasende insecurity. **No M23-related access gap is recorded in-repo for this outbreak** (`grep -ril M23 data/` returns nothing) | worse |
| Funding / strike cluster | five to six Haut-Uélé points of control were shut by a strike of unremunerated providers through 26 Aug (attribution dropped from 27 Aug, but 3–6 of them still transmit no data); demotivation for non-payment reported in South Kivu and Haut-Uélé | worse, partly resolving |

*External benchmarks used to centre and widen the prior (all re-verified this run)*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an
  Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis
  2021;27(12):3063–72 — contact tracing identified **792 (99 %) of case-patients with any
  contacts but only 207 (48 %) of case-patients with infected contacts**; the authors conclude
  that contact tracing "performed well at identifying contacts during the listing stage but
  performed poorly during the contact follow-up stage"
  (<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). That is exactly the split seen
  here, and Africa CDC's elicitation figure says the *listing* side is failing here too.
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease.* Emerg Infect Dis
  2015;21(12):2265–7, doi:10.3201/eid2112.150756 — MOHSW 227 cases and ETU 99 with 25 in both ⇒
  estimated **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**
  (<https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>).
* **Burial-stream back-calculation:** Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.
  *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation, and implications
  for estimating transmission.* PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates
  inferred from **6 491 community burials** across four Sierra Leone districts: 0.68 (0.45–0.73)
  Western Area Urban, 0.33 Bo, 0.27 Bombali in October 2014, rising to ≥0.83 in all districts by
  March 2015 — reporting improves markedly as a response matures
  (<https://journals.plos.org/plosntds/article?id=10.1371%2Fjournal.pntd.0006161>).
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.585 + 0.35·ln 0.586)` → **p_gap (current case gap) = 0.578
(50 % 0.517–0.640; 90 % 0.431–0.730)**, i.e. a current-gap case factor of **1.73×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for five consecutive weeks.** WHO quantified it once (week
to 26 July: 272 of 839 case additions = 32.4 % and 174 of 470 death additions = 37.0 % from
retrospective reconciliation) and then stated (data as of 2 August) that the following week's
much smaller proportional rises were due precisely to "the absence of the large retrospective
data reconciliation that had inflated the previous week's rise". Over 24–30 August the daily
cumulative increments track the reported daily new counts **exactly**:

| Reporting day | cumulative cases | Δ | reported new | cumulative deaths | Δ | reported deaths (community + CTE) |
|---|---|---|---|---|---|---|
| 24 Aug (n°102) | 5 656 | +72 | 72 | 2 715 | +35 | 35 (18 + 17) |
| 25 Aug (n°103) | 5 713 | +57 | 57 | 2 744 | +29 | 29 (11 + 18) |
| 26 Aug (n°104) | 5 794 | +81 | 81 | 2 786 | +42 | 42 (35 + 7) |
| 27 Aug (n°105) | 5 863 | +69 | 69 | 2 824 | +38 | 38 (23 + 15) |
| 28 Aug (n°106) | 5 945 | +82 | 82 | 2 862 | +38 | 38 (24 + 14) |
| 29 Aug (n°107) | 6 041 | +96 | 96 | 2 911 | +49 | 49 (41 + 8) |
| 30 Aug (n°108) | 6 100 | +59 | 59 | 2 950 | +39 | 39 (19 + 20) |
| **Week** | **+516** | | **516** | **+270** | | **270** |

**Not one retrospective addition is visible in the whole week** (against two single-unit
corrections the week before). The 329 Ituri treatment-centre deaths awaiting allocation *by
health zone* are already inside the national total, so they are not a backfill of undercount at
all.

*Stock–flow calibration.* Averaging the batch flow over six weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0
cases) gives ≈ 46 cases/week; with a 2–3-week reconciliation lag the pending stock is ≈ 92–138,
against a missing stock of `6 100/0.578 − 6 100 ≈ 4 450` cases ⇒ a mechanical β ≈ **0.021–0.031**.

→ **β ~ Beta, mean 0.085 (median 0.069; 90 % 0.023–0.23)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical
0.021–0.031 because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day, and INSP's own
harmonisations have added retrospective cases in Tshopo (14 → 15, 19 Aug) and Haut-Uélé (+1,
22 Aug) — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed 0.09 → 0.085
because a fifth consecutive absent week is five independent weeks of evidence that the large
reconciliations have stopped.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.578 + 0.069 × 0.422 = 0.607   (MC median 0.615)
q_DRC = 0.795 + 0.069 × 0.205 = 0.809   (MC median 0.813)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.615** (0.555–0.675) | 0.470–0.759 | **1.63×** (1.32–2.13) |
| deaths | **0.813** (0.761–0.857) | 0.669–0.907 | **1.23×** (1.10–1.49) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **9 920** (90 % 8 040–12 990) ⇒ ≈ **3 820 cases never captured**;
true deaths ≈ **3 630** (90 % 3 255–4 410) ⇒ ≈ **675 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 3 630/9 920 = **36.6 %** (MC median
37.1 %, 90 % 29.1–45.0 %), reproducing the benchmark 32.8 % × 1.14 = 37.4 % by construction of
the identity — while the *observed* confirmed CFR of 48.4 % is fully explained by ~38 % of cases
and ~19 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.32× better than cases** because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is running at
scale (North Kivu swabbed 169 of 187 alerted bodies over the anchor week, 52 of 52 without
failure on 27 August, and 56 bodies on 30 August; Ituri's swab/alert ratio reached 70.6 % and its
burial/alert ratio 84.5 %; Haut-Uélé and Bas-Uélé swabbed every body they were alerted to on
25 and 30 August). A case is captured only if someone raises an alert, the alert is verified and
validated, an investigation happens, the person is transferred and a sample is collected and
tested — and over the anchor week national alert verification fell to **85.6 %**, only **53.7 %**
of validated suspected cases were transferred to a CT/CTE, Ituri's daily listing ran at only
**~4.2 contacts per confirmed case** against a 40–60 target (14.2 nationally on the stock
measure — still only a quarter to a third of the target), only **1 of Ituri's 11 strategic
crossings** functioned,
**20 refusals of isolation** were recorded in a single day and the outbreak spread into three
further health zones. Mild and moderate illness is invisible to that funnel; a corpse in a
monitored health zone usually is not.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it
is the same person), `z_c ~ Gamma(mean 1.32, 90 % up to 3.65)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.255, 90 % up to 0.75)` further never-ascertained deaths, truncated at
`z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 12 (data as of 2 August 2026) reports
Uganda as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable),
CFR 14.3 %**, while the MoH dashboard and Africa CDC report the confirmed 20 / 2 (CFR 10.0 %).
Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for the death
reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of three
dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of
2 242 samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 17.8 %; **594 of 604
alerts verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under
active monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected
cases reclassified after investigation, so no residual suspect backlog; four laboratories plus two
mobile laboratories; **3 525 persons tested** and 5 465 travellers screened; a 7-1-7 Early Action
Review completed; the outbreak **declared over on 28 July 2026**; and **56 days elapsed at the
anchor (72 at `forecast_date`)** since the last confirmed case of 21 June with no reintroduction
signal — itself evidence that no substantial undetected chain was running when the episode
closed. `z_c` is trimmed 1.35 → 1.32 and `z_d` 0.26 → 0.255 for that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from
DRC** through cross-border care-seeking and trucking, the last a truck driver symptomatic from
15 June who entered on 19 June and was isolated only on 20 June; informal cross-border movement
plus a documented DRC-side belief that "a cure is available in Uganda"; case 2 treated for
suspected malaria before recognition; contact-follow-up completeness reported inconsistently in
late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing presentation;
and WHO's continued assessment (16 August) that Uganda remains at **particularly high risk of
importation** along the Ariwara–Aru–Mahagi and Beni–Kasindi corridors, with cross-border movement
still intense (Ugandan teams were embedded in the Kitatumba treatment-centre evaluation in
Butembo on 16–18 August).
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.917** (0.883–0.939) | 0.817–0.958 | **1.09×** (1.04–1.22) | ≈ 21.8 (20.9–24.5) |
| deaths | **0.659** (0.628–0.692) | 0.568–0.776 | **1.52×** (1.29–1.76) | ≈ 3.03 (2.6–3.5) |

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

## 6. What changed since the 2026-08-25 prior, and why

| Item | 2026-08-25 | 2026-09-01 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-22, 5 514 / 2 642, CFR 47.9 % | **2026-08-30, 6 100 / 2 950, CFR 48.4 %** | INSP SitRep N°108 (via `spread_summary.json`); the CSV needed three new column-shift corrections and one source reconciliation (§1.1) |
| Uganda anchor | 2026-08-16 | **2026-08-16 (unchanged)** | No source restates Uganda's national totals after WHO's 16 August statement; Africa CDC's 26–28 August continental tables carry its four HCW infections unchanged, corroborating but not restating |
| WHO vintage | ext. sitrep 14, data as of 16 Aug | **ext. sitrep 14, data as of 16 Aug (no new WHO report)** | WHO-derived quantities are now 14 days behind the anchor rather than six |
| Weekly incidence | 567 cases / 317 deaths | **516 cases / 270 deaths** | −9 % cases, −15 % deaths |
| Delay-adjusted CFR | 0.499 | **0.4996** | crude CFR 47.9 → 48.4 %; censoring correction smaller (effective denominator 96.8 % vs 96.0 %) as incidence flattened further |
| λ (severity uplift) | 1.14 | **1.14 (held)** | ERVEBO frontline-worker vaccination began (20 at Buta, 122 at Kisangani) and Musienene CTE completed — offset by North Kivu at **128.2 %** occupancy, Ituri's ambulance fleet immobilised for want of fuel and Bas-Uélé's IPC stockout |
| ρ (non-CTE share of reported deaths) | 0.59 | **0.60** | anchor-week flow rose 58.4 → **63.3 %** (two days above 83 %); 3–30 Aug pooled 61.8 %; cumulative-consistent 0.581 |
| `s` (non-CTE death capture) | 0.74 (0.55–0.89) | **0.75** (0.56–0.90) | Ituri swab/alert 63.1 → **70.6 %**, burial/alert 81.8 → **84.5 %**; North Kivu 169/187 = 90.4 % with 52/52 on 27 Aug; combined 74.6 → **77.4 %** — offset by 9 bodies unswabbed for resistance on 30 Aug and repeated security-driven losses at Magambe, Mangina and Zunguluka |
| Case-funnel prior (strand 2) | 0.56 (0.30–0.81) | **0.58** (0.32–0.82) | IPC ring opening 20.3 → **49.4 %**, validated-suspect investigation 90.3 → **100 %**, Ituri positivity 20.5 → **17.8 %**, contacts under follow-up per recent case 12.4 → **14.2** — against alert verification 88.6 → **85.6 %**, only **53.7 %** of validated suspects transferred, three more health zones and 9.09 % strategic-crossing functionality in Ituri |
| κ | 0.961 | 0.962 | fixed pre-detection deficit diluted by an 11.7 % larger cumulative |
| **Backfill credit β** | 0.09 (0.025–0.24) | **0.085 (0.023–0.23)** | batch reconciliation now absent **five** weeks running; **zero** retrospective additions over 24–30 Aug |
| **DRC cases factor** | 1.64 (1.33–2.17) | **1.63 (1.32–2.13)** | current-gap factor 1.76 → **1.73** on the stronger funnel, partly given back by the smaller β |
| **DRC deaths factor** | 1.24 (1.11–1.50) | **1.23 (1.10–1.49)** | current-gap factor 1.27 → **1.26**: the `s` gain offsets the ρ rise |
| **Uganda cases factor** | 1.09 (1.04–1.23) | **1.09 (1.04–1.22)** | no new Uganda counts; the lengthening closure (56 days past the last case at the anchor, 72 at `forecast_date`) trims `z_c` |
| **Uganda deaths factor** | 1.52 (1.29–1.77) | **1.52 (1.29–1.76)** | unchanged mechanism: WHO's probable death against a denominator of three |

Direction of travel for DRC: **ascertainment improved marginally for a second week**. The
current-gap factors moved from 1.76 → **1.73** (cases) and 1.27 → **1.26** (deaths). The
proximate causes are all in-repo and mutually consistent: IPC ring opening around confirmed cases
more than doubled, every validated suspected case was investigated, Ituri's swab/alert and
burial/alert ratios both rose, test positivity fell by three points and the contact stock per
recent case rose — while the community-death share jumped to 63.3 %, alert verification slipped,
barely half of validated suspects reached an isolation structure, the outbreak took three more
health zones and North Kivu's beds went into over-saturation. The published (permanent) factors
move less than the current-gap factors because the gains are partly given back by a smaller
backfill credit. Both views are stated so a reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this
   setting truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of
   54.8 %), then `p/q → 1` and case underreporting collapses toward the death figure (~1.24×). If
   the true CFR is at or below the pooled 32.8 %, case underreporting rises above 1.9×. This
   drives the 90 % interval of 1.32–2.13.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set
   β = 0 and the DRC factors are **1.73 (cases) and 1.26 (deaths)**; set β at its 95th percentile
   (0.23) and they are **1.48 and 1.19**. It is calibrated from six WHO/INSP weeks — one with a
   large reconciliation, five with none — and an assumed 2–3-week lag the repository does not
   measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment).
5. **The two contact-coverage measures disagree in direction this week.** The national stock of
   contacts under follow-up per recently notified case rose (12.4 → 14.2) while Ituri's *daily*
   listing around cases fell (6.5 → 4.2 per case). The daily counts are explicitly reported "with
   the support of the risk communication teams" and may capture only part of the listing effort;
   the stock measure includes contacts of older cases still inside their 21-day window. Neither is
   a case-ascertainment measurement — Polonsky 2021 shows that missing contacts is where cases are
   lost, but the translation from contact coverage to a reporting rate is not linear, and most
   cases in this outbreak are detected through community alerts and post-mortem swabs. The
   discordance is a reason the strand-2 prior was moved by only 0.02.
6. **`s` is not directly measured**, and its inputs remain thin: the 70.6 % Ituri swab/alert ratio
   is computed over the four anchor-week days INSP itemised and over the reporting health zones
   only, North Kivu's 90.4 % over 7 of 12 zones, and Bas-Uélé, Haut-Uélé and Tshopo contribute
   single-figure denominators. A true capture–recapture estimate would need two overlapping line
   lists — safe-burial records versus the DHIS2 confirmed list — which the repository does not
   contain and which remains the single highest-value missing dataset here.
7. **The 100 % suspect-investigation figure is contradicted inside INSP's own report.** The
   26 August report states 68.0 % of suspected cases investigated in its key messages and 100 % in
   its surveillance section. Strand 2 is centred nearer the pessimistic reading than the 100 %
   would justify on its own.
8. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al. *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. No BDBV serosurvey exists for the present outbreak.
9. **Geographic heterogeneity is averaged away**, and the extension to a 58th, 59th and 60th
   health zone makes this worse. Ascertainment plausibly ranges from relatively good in Ituri
   (CFR 45.3 %, 82.2 % of the caseload, positivity 17.8 %) to poor in North Kivu (67.7 %, beds at
   128.2 %) and essentially unmeasured in Haut-Uélé (no alert or contact data at all on 25 August,
   contact follow-up 57.4 % on 29 August, 10 of 24 health areas mapped as resistance areas),
   Tshopo (contact follow-up 44 % on 29 August, 35 % of control points activated) and **Bas-Uélé
   (contact follow-up 48.2–63.3 %, no ambulance, no standards-compliant treatment centre, basic
   IPC stockout)**. The single national number is a burden-weighted average dominated by Ituri.
10. **The strike/demotivation and fuel/food cluster is visibly degrading indicators** — it shut
    five to six Haut-Uélé points of control for most of the week, and on 30 August left 27 Ituri
    ambulances without fuel. If it persists it will degrade both funnels; the parameters above
    price in only its observed effect to date.
11. **Compassionate ERVEBO is an unquantified wildcard.** ERVEBO is licensed against *Zaire*
    ebolavirus; its cross-protection against Bundibugyo virus is not established. It is currently
    being given to frontline workers in the *newest*, smallest foci (Buta, Kisangani), not in the
    epicentre. It cannot affect the cumulative counts at this anchor, and λ is not moved for it.
12. **WHO's vintage did not advance.** The community-death share, the treatment-capacity totals
    and the risk assessment all still date from 16 August, so the ρ evidence base mixes a 14-day-old
    WHO cumulative with a fresh INSP flow. If WHO's next report revises the cumulative community
    share upward, `q` falls further.
13. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read
    as "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained
    percentages. Uganda's anchor also rests on an *absence* of new counts (WHO's 31-day statement)
    rather than a fresh restatement of 20 / 2, and the episode has been formally closed since
    28 July.
14. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `forecasts/underreporting/2026-09-01_underreporting_model.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.958, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped,
to within rounding (tolerances 0.0015 and 0.006), for all four (country, metric) pairs;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; 6 rows per country; one consistent
`anchor_date` per country (DRC 2026-08-30, Uganda 2026-08-16); case and death reporting rates
differ materially in both countries and in **opposite directions** (DRC 0.615 vs 0.813; Uganda
0.917 vs 0.659); DRC and Uganda differ materially on both metrics; header matches the
specification exactly and carries no `horizon` / `days_from_anchor` column; every figure traces to
an in-repo file or to a cited published source.
