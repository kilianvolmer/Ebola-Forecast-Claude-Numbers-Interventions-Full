# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-09-29 **Information cutoff:** 2026-09-29 00:00 UTC
**Output:** `forecasts/underreporting/2026-09-29_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-09-29_underreporting_model.py` — reproduces every number
below, asserts every transcribed figure against the in-repo cumulative series, and runs the
self-check.
**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC
up to `anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a
confirmed case / confirmed death — **including reports that arrive after the anchor**. Reports
still pending are *not* underreporting here. This is a present-state nowcast keyed to
`anchor_date`; it is **not** the late-reporting/backfill estimate, **not** a four-week forecast of
counts, regime or spillover, and it has no `+1..+4` horizons.
**Prior:** `forecasts/underreporting/2026-09-22_full.csv` and
`reasoning/2026-09-22_underreporting-full.md` (used as a prior and compared against in §7, not
copied). No `prior_forecasts/` mount exists in this container; the in-repo prior run is the
comparison. Note two format changes this run: the CSV now carries the **full 19-quantile**
header (the prior carried median/lo50/hi50/lo90/hi90 only) and is **DRC-only** (the prior also
carried Uganda, whose episode is closed; other countries enter only through the spillover
forecast).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-09-26** | **8 067** | **3 901** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-09-26,8067,3901` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The series runs to 2026-09-26 and both cumulatives are
present on that row, so the anchor is 2026-09-26 for both metrics.

**Crude confirmed CFR at the anchor:** 3 901 / 8 067 = **48.36 %** (INSP states 48.4 %).

Corroborated to the unit by INSP situation report **N°135** for the reporting day of 26 September
2026 (`data/spread-summaries/spread_summary.json`): *"78 new confirmed cases … including 34
community deaths confirmed by post-mortem swab … 15 further confirmed deaths occurred in
treatment centres (13 in Ituri, 1 in North Kivu and 1 in Haut-Uélé), giving 49 confirmed deaths
for the day … Cumulative totals reach 8,067 confirmed cases and 3,901 confirmed deaths (case
fatality 48.4%), with 2,070 recoveries and 773 patients in isolation."*

**Unlike last week, the anchor day is in the numeric CSV itself**, so the 2026-09-19 override
carried in the 2026-09-22 run is retired.

**Supporting figures at the anchor** (INSP n°135, `spread_summary.json`): **63 of 167 health zones
(37.7 %)** and 246 of 3 104 health areas (7.9 %) across **seven** provinces; **Ituri 76.3 % of
cumulative confirmed cases and 73.1 % of the day's new confirmations**, the rise "most marked in
Mandima health zone" (25 confirmed cases against 9, +177.8 %); 422 samples analysed nationally
with 78 positive (18.5 %).

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 6 155 | 2 834 | 46.0 % |
| North Kivu | 1 523 | 906 | 59.5 % |
| Haut-Uélé | 331 | 139 | 42.0 % |
| Tshopo | 43 | 16 | 37.2 % |
| Bas-Uélé | 10 | 4 | 40.0 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud Ubangi | 2 | 1 | 50.0 % |
| **total** | **8 067** | **3 901** | **48.4 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted in the model script).
Tshopo's 16th death is the single intra-CTE death attributed to the province on 24 September
(sitrep n°133); with 15 it would not reconcile.

### 1.1 In-repo data corrections applied

Two blank-cell repairs, both from the same INSP sitrep series, are carried as explicit
`OVERRIDES` in the script:

* **2026-08-05** — both case and death cells blank in the CSV; SitRep n°083 gives **4 053 / 1 850**
  (CFR 45.7 %). Unchanged from previous runs.
* **2026-09-16** — cases 7 475 present, deaths blank; SitRep n°125 gives **3 605** (= 3 639 on
  17 September minus the 34 deaths reported for 17 September). New this run; without it the
  loader would drop the row entirely and interpolate the case cumulative across it.

Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the incidence
reconstruction linearly interpolates the cumulative across those gaps.
`parser_preferred_dates` in `DRC_numerical_data_daily_metadata.json` continues to resolve the two
known GitHub/INSP same-date conflicts (2026-08-08, 2026-08-25) in favour of the INSP PDF parser.
`data/processed/outdated_INSP_reports.csv` records one supersession inside the anchor week
(2026-09-22_n131 → 2026-09-22_INSP_report.pdf); the superseding file is the one carried, and its
counts reconcile.

### 1.2 Source reconciliation

**WHO, INSP and — new this run — CDC all agree with the in-repo series, on counts and on the
composition of mortality.**

1. **Counts.** WHO external situation report **19** (data as of 20 September 2026,
   `spread_summary.json`) gives **7 733 confirmed cases and 3 732 confirmed deaths (CFR 48.3 %)**
   and states **"a further 475 confirmed cases and 222 confirmed deaths since external situation
   report 18"**. The in-repo series gives 7 733 − 7 258 = **475** and 3 732 − 3 510 = **222**, to
   the unit (asserted in the script).
2. **Composition of mortality.** WHO reports for 14–20 September that community deaths fell
   **193 → 136 (−29.5 %)** while treatment-facility deaths fell **91 → 86 (−5.5 %)**, i.e. a
   community share of 136/222 = **61.3 %**. INSP's own daily itemisation over exactly those seven
   reporting days sums to **136 community and 86 intra-CTE** deaths — the same two numbers
   (asserted in the script). WHO and INSP remain identical rather than merely bracketing.
3. **External, independent: CDC MMWR 75(35), published 10 September 2026**
   (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>) reports **5 458 confirmed cases and
   2 606 confirmed deaths (48 % CFR) as of 21 August 2026** and **Ituri at 84 % of reported
   cases**. The in-repo CSV row for 2026-08-21 is **5 458 / 2 606** and INSP's Ituri cumulative
   that day is 4 572 = **83.8 %** of 5 458. A third authority, outside the INSP/WHO chain,
   reproduces the series exactly. MMWR's *"more than one half (59 %) of confirmed Ebola deaths are
   occurring outside an Ebola treatment unit"* also lands within 0.6 pp of the ρ construction used
   in §4 evaluated at that date (0.554 × 1 707 + 0.642 × (2 606 − 1 707)) / 2 606 = **58.4 %**.

Residual divergences carried as uncertainties rather than reconciled away:

1. **Alert verification is measured differently by the two authorities.** INSP's daily national
   figures give 14 265/14 782 = **96.5 %** over 20–26 September; WHO gives 13 285/15 668 =
   **84.8 %** for 14–20 September. INSP's denominator covers "the six reporting provinces" and
   WHO's is national and weekly. Only the *direction* (both improving) is used.
2. **Transfer to care is measured differently.** INSP counts transfers to a transit/treatment
   centre on the day (1 216/2 455 = **49.5 %**); WHO counts isolation and transfer **within
   24 hours** (1 284/3 667 = **35.0 %**, down sharply from 50.4 %). Both are reported in §6.
3. **The epicentre stopped transmitting its burial pillar.** INSP carries **no safe-burial or
   infection-prevention data for Ituri on 25 or 26 September** (and none for Haut-Uélé on 26
   September) — `context_summary.json`, entries 70 and 194. The Ituri post-mortem-capture ratio
   is therefore measured on 5 of the 7 reporting days and, critically, **excludes 26 September,
   the day on which 27 of Ituri's 40 confirmed deaths were community deaths**. This is the single
   largest new blind spot this week and is priced into `s` (§4.2).

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak count in this document comes from the web**; web sources were used only for
(a) the published methods and CFR benchmark of §3–§4, re-read off source this run, and (b) the
external corroborations and level anchors listed with their URLs in §6 and §8.

## 2. Anchor week (INSP reporting days 20–26 September 2026)

Every daily pair is asserted in the script against the cumulative series, so the whole table
reconciles to 8 067 / 3 901 by construction.

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 20 Sep | n°129 | 61 | 22 | 11 | 7 733 | 3 732 |
| 21 Sep | n°130 | 40 | 14 | 13 | 7 773 | 3 759 |
| 22 Sep | n°131 | 47 | 13 | 7 | 7 820 | 3 779 |
| 23 Sep | n°132 | 70 | 11 | 9 | 7 890 | 3 799 |
| 24 Sep | n°133 | 56 | 23 | 11 | 7 946 | 3 833 |
| 25 Sep | n°134 | 43 | 10 | 9 | 7 989 | 3 852 |
| 26 Sep | n°135 | 78 | 34 | 15 | 8 067 | 3 901 |
| **7 days** | | **395** | **127** | **75** | | **+202** |

* weekly incidence **472 → 395 cases (−16.3 %)** and **224 → 202 deaths (−9.8 %)**;
* **incremental CFR 202/395 = 51.1 %**, up from 47.5 %;
* **community share of the week's confirmed deaths 127/202 = 62.9 %** (61.2 % last week);
* **32.2 % of the week's new confirmations were community deaths confirmed only post mortem**
  (29.0 % last week) — these people were never detected alive;
* provincial weekly increments: **Ituri +242 cases / +131 deaths (incremental CFR 54.1 %)**,
  North Kivu +121 / +56 (46.3 %), Haut-Uélé +24 / +13, Tshopo +4 / +2, Bas-Uélé +3 / 0,
  Sud Ubangi +1 / 0. **The two burden provinces swapped severity profiles again**: Ituri's
  incremental CFR rose 48.3 → 54.1 % while North Kivu's fell 48.1 → 46.3 %.
* WHO's 21-day view (31 August – 20 September): **1 633 confirmed cases, −5.0 %**, with
  Ituri −25.8 %, Haut-Uélé −18.3 %, **North Kivu +72.7 %**, Tshopo 10 → 20, Bas-Uélé 3, Sud
  Ubangi 1; 49 of the 63 affected health zones (77.8 %) reported at least one case in the period.
  WHO assesses the risk of further spread as **very high** nationally and **high** for land-border
  neighbours.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is
than death ascertainment — the "missed milder cases" signal. It yields only the **ratio**, so `q`
is built bottom-up from where deaths occur and how they are captured (§4), `p` is recovered from
the ratio and blended with an independent surveillance-funnel prior (§5–§6), and a final step
credits back the share of the currently-missing stock that retrospective reconciliation will still
recover (§6.1). Everything is propagated by Monte Carlo (600 000 draws, seed 20260929).

### 3.1 Delay-adjusted observed CFR

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative linearly interpolated onto a daily grid across sitrep gaps) and
`F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed
deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and death
notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d), `w0` set to ρ, the non-CTE share of confirmed deaths (§4.1). **This is what stops
deaths that have not yet occurred, or not yet been reported, among recent cases from being read as
underreporting.**

*Method source (re-read off source 2026-09-29):* Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, *Early epidemiological assessment of the virulence of emerging infectious
diseases: a case study of an influenza pandemic*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>; formula and
citation both re-read this run).

* Crude CFR 0.4836 → **delay-adjusted CFR = 0.4928** at `w0 = 0.612, μ = 6 d`.
* Effective denominator **7 916 of 8 067 reported cases (98.1 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and smaller than last week (97.7 %)
  because incidence fell again.
* Sensitivity: 0.4877 (`w0 = 0.75, μ = 4`) to 0.5030 (`w0 = 0.46, μ = 9`).
* Sampled as **N(0.4928, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR is still on its plateau: 48.21 % (19 Sep) → 48.26 → 48.36 → 48.32 →
48.15 → 48.24 → 48.22 → **48.36 % (26 Sep)**. The delay-adjusted value falls 0.4936 → **0.4928**
despite the crude rising, because `w0` was trimmed with ρ and because the falling incidence
shrinks the censored tail.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 20 Sep | 22/33 = 66.7 % | `spread_summary.json` (n°129) |
| 21 Sep | 14/27 = 51.9 % | n°130 |
| 22 Sep | 13/20 = 65.0 % | n°131 |
| 23 Sep | 11/20 = 55.0 % | n°132 |
| 24 Sep | 23/34 = 67.6 % | n°133 |
| 25 Sep | 10/19 = 52.6 % | n°134 |
| 26 Sep | 34/49 = 69.4 % | n°135 |
| **Pooled anchor week 20–26 Sep** | **127/202 = 62.9 %** (61.2 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug – 26 Sep** | **1 305/2 032 = 64.2 %** | arithmetic |
| **WHO, week 14–20 Sep** | community 193 → **136** (−29.5 %), facility 91 → **86** (−5.5 %) ⇒ **61.3 %**; peak was **75.0 %** in 31 Aug – 6 Sep | `context_summary.json` (entry 141) |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| **CDC MMWR, as of 21 Aug** | **59 %** outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

Cumulative-consistent arithmetic at the anchor:

```
(0.554 × 1 707 + 0.642 × (3 901 − 1 707)) / 3 901 = (945.7 + 1 408.5)/3 901 = 0.604
```

where 0.642 = 1 305/2 032 is the pooled community share of every death INSP itemised between
3 August and 26 September.

→ **ρ ~ N(0.612, 0.05) truncated [0.46, 0.80]** (0.615 last week). **The three-week decline has
stalled**: the flow ran 76.0 → 68.3 → 61.2 → **62.9 %**, and WHO's last full week is 61.3 %. ρ is
therefore trimmed only marginally, towards the cumulative-consistent 0.604 and away from the
"deaths are migrating into treatment facilities" reading that drove last week's larger cut. The
WHO definition matters: a "community death" is any death outside a *designated* Ebola treatment
facility, "including at home, in the community or in another (non-Ebola) health facility", and
approximately 30 % of them occur in non-designated health facilities.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**, unchanged.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

| Province | swab/alert, anchor week | previous week | note |
|---|---|---|---|
| **Ituri** (20–24 Sep only) | **309/443 = 69.8 %** | 70.4 % | burial/alert fell **81.5 % → 322/443 = 72.7 %**; ≥66 explicit swab failures over five days (13, —, 19, 25, 9), at Fataki/Mandima for lack of inputs and teams and elsewhere for family refusal; **no pillar data at all for 25 or 26 September** |
| **North Kivu** (6 days) | **300/305 = 98.4 %** | 97.4 % | but a burial team **attacked at the Paida cemetery (Beni) on 24 September** — warning shots, vehicle stoned, one death among the population; four swab failures at Beni on 25 September after the Katula incident; one refusal at Katwa on 26 September; a body claimed from the Beni HGR morgue on 22 September |
| **Haut-Uélé** (24–25 Sep only) | **7/7 = 100 %** | 48.5 % | last week's periphery drag closed *on the days measured*; only 3 of its 7 health zones transmit regularly |
| **Bas-Uélé** | 6/8 = 75 % | — | one failure at Poko; 6 bodies swabbed on 26 Sep with no safe burial carried out |
| points of entry | **Ituri 0 of 4** intercepted bodies swabbed (23, 24, 26 Sep); North Kivu 2/2 | — | a body from Uganda at the Dele control point could not be swabbed "for lack of collaboration with the security team" |
| **WHO, week to 20 Sep** | 1 176 safe burials after **1 359 death alerts = 86.5 %**; 176 alerts produced no safe burial; **Fataki failure rate 53.7 %**, Mandima 4.3 % | — | insecurity constraining safe burial in Mandima; six community burial teams trained and deployed at Fataki |
| **death-weighted across provinces** | **78.9 %** | 76.6 % | weights = the week's provincial death increments (Ituri 64.9 %, NK 27.7 %, HU 6.4 %) |
| **pooled Ituri + North Kivu** | **609/748 = 81.4 %** | 79.8 % | |

→ **`s` ~ Beta, mean 0.775 (90 % 0.605–0.900)** (0.77 last week). A small credit for the measured
improvement (death-weighted 76.6 → 78.9 %, pooled 79.8 → 81.4 %, Haut-Uélé's collapse reversed),
deliberately held **below both** observed aggregates because (i) every ratio is conditioned on an
alert having been raised at all (§4.3) and (ii) **the epicentre did not report the pillar on the
two days that carried the week's largest community-death count**.

#### 4.3 Capture–recapture bound on the burial-alert denominator

Ituri offers two partially overlapping capture streams for deaths on the four days for which both
are published (20, 21, 23, 24 September):

* **stream A** — safe-burial pillar death alerts: **339** (78 + 98 + 91 + 72);
* **stream B** — community-engagement pillar death alerts: **202** (48 + 53 + 35 + 66), reported
  from only **9–10 of the province's 28 health zones (32–36 % completeness)**.

The overlap `m` is not published, so a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be
evaluated as a **bound** (technique: Polonsky JA, Böhning D, Keita M, et al., *Novel use of
capture-recapture methods to estimate completeness of contact tracing during an Ebola outbreak,
DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 238/N̂ |
|---|---|---|
| 202 (B fully nested in A) | 339 | **70.2 %** |
| 180 | 380 | 62.6 % |
| 150 | 456 | 52.2 % |
| 120 | 569 | 41.8 % |

Only the fully-nested case reproduces the observed swab/alert ratio; any genuine non-overlap —
and 32–36 % zone coverage guarantees some — pushes true capture **below** it. This is a
sensitivity, not an estimate, and it is why `s` sits at 0.775 rather than at the 0.81+ the pooled
provincial ratios would support, and why its 5th percentile is held at 0.605. A proper
capture–recapture estimate needs the two line lists with their overlap, which the repository does
not contain and which remains the single highest-value missing dataset here.

**`κ` — residual permanent loss ~ N(0.966, 0.028) truncated [0.86, 1.0]**, for (i) the
pre-detection period (the cluster dates to 1 April 2026, notification 8 May, laboratory
confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously unnotified
community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and so
excluded from the confirmed count. Nudged 0.965 → 0.966 because that fixed deficit is now diluted
by a cumulative death count 5.5 % larger than at the previous anchor.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ
implies a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.612 × 0.97) / (0.388 × 0.775) = 0.59364 / 0.30070 = 1.974
q_gap  = κ · (a + s·R)/(1 + R)     = 0.966 × (0.97 + 0.775 × 1.974)/2.974
       = 0.966 × 2.5001/2.974      = 0.966 × 0.8406 = 0.812
```

→ **q_gap (current death gap) = 0.812 (90 % 0.681–0.902)**, i.e. a current-gap death factor of
**1.23×**, against 0.808 / 1.24× last week.

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus =
32.8 % (95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all
species pooled 60.6 % [51.6–69.4]; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source
(re-verified off source 2026-09-29):* Izudi J, Bajunirwe F, *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data*, J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as
**N(0.328, 0.0367)** from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, **CFR 54.8 %**; but
  **ETC-treated confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and
  community-detected *confirmed* 22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE
  2015;10(6):e0129333. The cleanest illustration of the mechanism modelled here: *how* a case is
  detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.12 → 1.11**, sampled as
**N(1.11, 0.12) truncated [0.85, 1.60]**.

*Downward (why λ fell again)*
* **Case-management capacity expanded materially.** WHO (20 Sep): **49 treatment centres/units with
  1 535 active beds** (1 390 a week earlier), 821 patients, **national occupancy 66.3 % → 59.1 %**.
* **North Kivu's bottleneck eased.** The **Matanda CTE opened at Katwa** and the **ITAV CTE and
  laboratory were handed over at Butembo on 21 September**, raising the province's
  standards-compliant capacity **228 → 308 beds**; the share of its patients managed *outside*
  compliant structures fell **42.0 % → 34.2 % (20 Sep) → 18.9 % (21 Sep)** (32.0 % by 26 Sep), and
  its cumulative CFR eased **60.6 % → 59.5 %** with an incremental CFR of 46.3 %.
* **Ituri's beds were never the constraint**: 43.5 % occupancy on 20 September and **37.4 %
  (380 patients for 1 015 beds) on 26 September**.
* **Therapeutics at scale.** WHO (20 Sep): the **PARTNERS** treatment trial had enrolled **515
  participants across five treatment centres** with preliminary results expected in 4–6 weeks, and
  **EBO-PEP** had enrolled **299** across two sites. Tshopo reports 29 confirmed cases under
  experimental treatment and 185 people having received post-exposure prophylaxis.
* **Vaccination of frontline workers launched in the epicentre** — official launch at Bunia on
  19 September, 30 vaccinated on 20 September, 135 on 24 September; WHO counts **4 944 vaccinated
  across 12 health zones in 5 provinces**.
* **26 active laboratories, > 4 700 samples/day**; WHO's deployment reached **339 experts** (234 in
  July, 92 in June) covering 54 health zones.

*Upward (why λ is still above 1)*
* No licensed BDBV vaccine and no proven therapeutic at scale; **SAGE concluded on 19 August that
  the evidence is insufficient for programmatic ERVEBO use against BVD** — all use stays inside
  research protocols.
* **WHO's IPC scorecard is poor and not improving**: 509 assessments across 202 health facilities
  in the week to 20 September, **mean score 39.5 %**, 144 facilities below 50 %, only **seven at or
  above 80 %**; **six health workers newly infected** in the week.
* **Tshopo**: complete **ERVEBO stockout** from 25 September (zero frozen doses) exactly as demand
  surged after **a doctor died on 24 September**; five of its seven confirmed inpatients are
  frontline providers; no safe blood, limited technical platform.
* **Bas-Uélé** still has **no treatment or transit centre and no ambulance**; five patients sit in
  non-compliant transit centres; provincial logistics stock down to 25 kg of chlorine and 170 l of
  fuel.
* **North Kivu**: frontline-provider vaccination **had still not started** at the anchor; **86.6 %
  of its IPC/WASH pillar remain off the payment list**; decontamination teams still not activated
  at Biena, Masereka, Kyondo, Mabalako and Vuhovi; IPC kits to case households 0/15, 0/14, 0/7.
* **Violence and unpaid staff**: burial team attacked at Paida (Beni, 24 Sep); a protest by
  community-engagement agents unpaid for more than four months (21 Sep); Ituri actors demotivated
  by unpaid arrears; the Avakubi control point closed for insecurity every day of the week.
* **WHO finds under-fives over-represented among recent community deaths** — **146 of 482
  (30.3 %)** in the most recent 21 days against 554 of 2 241 (24.7 %) overall — which WHO reads as
  "increasing vulnerability to death before reaching appropriate care". That is a *care-seeking*
  failure, i.e. deaths among people the case-detection funnel never saw.

Note that the rise in the **incremental** CFR (47.5 → 51.1 %) is deliberately **not** read as a
rise in λ: it is driven by a rising post-mortem-only share of confirmations (29.0 → 32.2 %), which
is the missed-cases signal and belongs in `CFR_obs_adj`, not in the disease's true severity.

→ **CFR_true = 0.363 (90 % 0.279–0.461)**, i.e. the CFR expected if *every* symptomatic BDBV case
in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.737 (90 % 0.559–0.951)** (0.742 last week), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q = 0.812 × 0.737 ≈ 0.598** → MC median **0.598 (90 % 0.427–0.802)**.

## 6. Case ascertainment, strand 2 — surveillance funnel + literature prior

**Beta, mean 0.580 (90 % 0.31–0.81)** — nudged up from 0.575. The testing net **widened
markedly**, which is the most direct available measure of how far the case-detection net reaches;
almost everything downstream of detection got worse.

| Indicator | Anchor week 20–26 Sep | Previous week | Direction |
|---|---|---|---|
| **Test positivity, Ituri** | **242/1 464 = 16.5 %** | 22.7 % on 1 311 samples | **much better** — same confirmations from **12 % more** samples |
| **Test positivity, North Kivu** | **121/1 233 = 9.8 %** | 12.2 % on 1 095 | better |
| Test positivity, Haut-Uélé | 24/99 = **24.2 %** | 17.8 % on 157 | worse, on 37 % fewer samples |
| **Three-province pooled** | **387/2 796 = 13.8 %** | 17.9 % on 2 563 | **much better** |
| **Case-weighted across burden provinces** | **14.6 %** | 18.8 % | **much better** |
| **Alert verification (INSP, 6 provinces)** | 14 265/14 782 = **96.5 %** | 83.8 % | better (definition caveat §1.2) |
| Alert verification (WHO, 14–20 Sep) | 13 285/15 668 = 84.8 % | 82.9 % | better |
| Investigation of validated suspects (INSP) | 2 380/2 455 = **96.9 %** | 99.4 % | slightly worse |
| Investigation of validated suspects (WHO) | 3 667/3 687 = **99.5 %** | 95.6 % | better |
| **Transfer of validated suspects to CT/CTE (INSP)** | 1 216/2 455 = **49.5 %** | 47.9 % | marginally better, still below half |
| **Isolation/transfer within 24 h (WHO)** | **1 284/3 667 = 35.0 %** | 50.4 % | **much worse — WHO calls the widening gap "a critical weakness in the alert-management cascade"** |
| **National contact follow-up** | 176 563/220 813 = **80.0 %**, falling monotonically 83.4 → 79.2 → 77.8 → **74.7 %** | 85.5 % | **much worse**; WHO 85.8 % for 14–20 Sep against its ≥95 % target |
| **Contacts under follow-up per case notified in the previous 21 days** | 31 034/1 463 = **21.2** | 20.2 | better, but **largely mechanical** — the 21-day case count fell 1 631 → 1 463 while the contact base was roughly flat; still a third to a half of the 40–60 Africa CDC targets. WHO independently: contact-tracing workload **+22.4 %**, average 32 292 contacts requiring daily follow-up |
| Contact-denominator instability | base moved 33 520 → 31 612 → 32 745 → 32 342 → 29 542 → 30 018 → 31 034 in seven days while INSP's key messages call the rate "fluctuating" | same caveat | caveat on every ratio above |
| **IPC rings opened around confirmed cases, Ituri** | 81/183 = **44.3 %** (31.7, 51.2, 36.4, 50.0, 59.3 %), decontamination around rings actually opened 95–100 % | 64.8 % | **much worse**; INSP lists "weak opening of the rings" first among the province's IPC challenges, with named gaps at Komanda, Mangala and Mandima |
| IPC rings, North Kivu | 209/274 = 76.3 % | 72.2 % (partial) | better |
| **Community-alert notification, North Kivu** | 1 509/3 550 = **42.5 %** (17.6, 30.9, 50.4, 47.6, 42.0, 81.1, 20.6 %) | 54.2 % | **worse**; 19–36 % of the 4 750 people targeted engaged on any day |
| **Post-mortem-only confirmations** | **127/395 = 32.2 %** | 29.0 % | **worse** — a third of confirmations are of people never detected alive |
| Points of entry / control | 245 000–270 000 travellers/day, 97 %+ screened; **3–9 alerts per day**; reporting completeness 82.7–99.0 %; Avakubi closed for insecurity all week; screening refusals 46 % at Nzebi and 32 % at Pluto | same | completeness fine, **yield still ~zero** |
| **Absconding / refusal of care** | two confirmed cases still absconded in **Tshopo** (20–22 Sep) with 10 contacts of one refusing follow-up; a confirmed case **released from CH Soccer at Nyankunde with the complicity of the nursing staff** (24 Sep), recovered only with security support; a validated live alert **escaped before transfer at Poipo** (24 Sep); repeated transfer refusals at Foner Mambasa, Mabakese, Butembo and Biena | worse | **worse** |
| **Reporting completeness of the pillars** | **Ituri transmitted no IPC/safe-burial data on 25 and 26 Sep and no community-engagement data on 25 Sep**; Haut-Uélé none on 26 Sep and only 3 of 7 health zones report regularly; Tshopo none on 24–25 Sep; Ituri's community-engagement pillar covered **9–10 of 28 health zones (32–36 %)** every day; Bas-Uélé converted **76 alerts → 11 validated → 0 transferred** on 24 Sep | worse | **worse** |
| Laboratory capacity | 26 active laboratories, > 4 700 samples/day; national throughput ~400/day | same | capacity is not the constraint; whom the system reaches is |
| Vaccine supply | **Tshopo ERVEBO stockout** from 25 Sep; **Bas-Uélé at zero doses** from 24 Sep; North Kivu frontline vaccination not started | worse | worse |

*External anchors for the LEVEL of this prior (all population-level, cited as background):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per
  confirmed case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been
  previously identified as known contacts**, so *"most cases are occurring outside known
  transmission chains"*. That is the most direct external statement of a wide detection gap
  available for this outbreak, and it is fully consistent with a reporting rate near 0.6.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Polonsky JA, et al.**, Emerg Infect Dis 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing
  identified **792/(792+8) = 99 %** of case-patients with any contacts but only
  **207/(207+227) = 48–49 %** of case-patients with infected contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
* **Gignoux E, Idowu R, Bawo L, et al.**, *Use of capture–recapture to estimate underreporting of
  Ebola virus disease*, Emerg Infect Dis 2015;21(12):2265–7 — Montserrado 2014: MOHSW 227 and ETU
  99 with 25 in both ⇒ **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.**, *Unreported cases in the 2014–2016 Ebola
  epidemic*, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from **6 491
  community burials**: 0.68 Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali in
  October 2014, rising to **≥ 0.83 in all districts by 30 March 2015**. Reporting improves as a
  response matures, and improves **last at the periphery** — exactly this week's gradient
  (Ituri/North Kivu testing improved; Haut-Uélé, Tshopo, Bas-Uélé and Sud Ubangi did not).
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor
  **2.5** (reporting 0.40) for Liberia/Sierra Leone.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific,
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.598 + 0.35 · ln 0.580) = 0.583
```

→ **p_gap (current case gap) = 0.583 (90 % 0.439–0.733)**, a current-gap case factor of **1.72×**
(1.72× last week).

### 6.1 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss, so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`.

**The batch flow has now been absent for nine consecutive weeks.** Over the seven reporting days
of the anchor week the daily cumulative increments track the reported daily new counts exactly
(the §2 table; asserted in the script), and WHO's report 19 independently states "475 confirmed
cases and 222 confirmed deaths" added since report 18 — exactly 7 733 − 7 258 and 3 732 − 3 510.
The last quantified batch remains the week to 26 July (272 of 839 case additions = 32.4 %, 174 of
470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over ten weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0, ≈0,
≈0, ≈0, ≈0 cases) gives ≈ 28 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 55–83, against a missing stock of `8 067/0.583 − 8 067 ≈ 5 770` cases ⇒ a mechanical
β ≈ **0.010–0.015**.

→ **β ~ Beta, mean 0.066 (median 0.051; 90 % 0.006–0.178)** (0.070 last week). β is held well
**above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/North Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a
single day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed for a ninth
independent week of evidence.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered
undercount (uncertainty §8.4).

## 7. Results

```
p_DRC = 0.583 + 0.051 × 0.417 = 0.604   (MC median 0.611)
q_DRC = 0.812 + 0.051 × 0.188 = 0.822   (MC median 0.825)
```

| Metric | reporting_rate median (50 % interval) | 90 % interval | underreporting_factor median (90 %) |
|---|---|---|---|
| **cases** | **0.611** (0.552–0.670) | 0.469–0.754 | **1.64×** (1.33–2.13) |
| **deaths** | **0.825** (0.779–0.864) | 0.699–0.909 | **1.21×** (1.10–1.43) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **13 200** (90 % 10 690–17 210) ⇒ ≈ **5 140 cases never captured**;
true deaths ≈ **4 730** (90 % 4 290–5 580) ⇒ ≈ **830 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 4 730/13 200 = **35.8 %** (MC median
36.2 %, 90 % 28.3–44.2 %), reproducing the benchmark 32.8 % × 1.11 = 36.4 % by construction of the
identity — while the *observed* confirmed CFR of 48.4 % is fully explained by ~39 % of cases and
~18 % of deaths never being captured.

**Why cases and deaths differ.** Deaths are ascertained **1.35× better than cases** because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. In the anchor week
North Kivu swabbed 300 of 305 alerted bodies, Haut-Uélé 7 of 7 on the days it reported, and WHO
recorded 1 176 safe burials after 1 359 death alerts nationally. A *case* is captured only if
someone raises an alert, the alert is verified and validated, an investigation happens, the person
is transferred and a sample is collected and tested — and over the anchor week only **49.5 %** of
validated suspects were transferred to a CT/CTE at all (**35.0 %** within 24 hours on WHO's
measure), contact follow-up fell to **74.7 %** on a denominator INSP itself calls fluctuating,
North Kivu raised only **42.5 %** of its
expected community alerts, Ituri opened only **44.3 %** of the IPC rings it expected, screening at
the crossings produced **four alerts from 245 383 travellers** on 26 September, two confirmed cases
remained absconded in Tshopo, a confirmed case was released from a Nyankunde hospital by its own
staff, and — most directly — **32.2 % of the week's confirmations were of people confirmed only
after they had died**. Mild and moderate illness is invisible to that funnel; a corpse in a
monitored health zone usually is not. Independently, CDC's MMWR records that only **15–20 % of
newly confirmed cases had been previously identified as contacts**, i.e. most cases arise outside
the chains the response can see.

## 8. What changed since the 2026-09-22 prior, and why

| Item | 2026-09-22 | 2026-09-29 | Why |
|---|---|---|---|
| CSV format | median/lo50/hi50/lo90/hi90, 12 rows (DRC + Uganda) | **full 19-quantile header, 6 rows, DRC only** | task specification for this run |
| Anchor | 2026-09-19, 7 672 / 3 699, CFR 48.2 % (from `spread_summary.json`; the CSV ended a day earlier) | **2026-09-26, 8 067 / 3 901, CFR 48.4 %, present in the numeric CSV itself** | the series caught up; the 19 Sep override is retired, a new blank-cell repair added for 16 Sep deaths |
| WHO vintage | ext. sitrep 18, data as of 13 Sep | **ext. sitrep 19, data as of 20 Sep** | +475 cases / +222 deaths reconcile to the unit; community/facility split 136/86 reproduced exactly by INSP |
| External corroboration | none outside INSP/WHO | **CDC MMWR 75(35), 10 Sep 2026** reproduces 5 458 / 2 606 at 21 Aug and Ituri at 84 % | a third authority validates the series and the 59 % community-death share |
| Weekly incidence | 472 cases / 224 deaths | **395 cases / 202 deaths** | −16.3 % / −9.8 %; WHO 21-day −5.0 % nationally, Ituri −25.8 %, **North Kivu +72.7 %** |
| Incremental CFR | 47.5 % | **51.1 %** (Ituri **54.1 %**, North Kivu 46.3 %) | the burden provinces swapped severity profiles again; read as a detection signal, not a severity signal |
| Post-mortem-only confirmations | 29.0 % | **32.2 %** | a third of confirmations are of people never detected alive |
| Delay-adjusted CFR | 0.4936 | **0.4928** | lower `w0` and a smaller censored tail; effective denominator 98.1 % vs 97.7 % |
| λ (severity uplift) | 1.12 | **1.11** | 1 390 → 1 535 beds at 59.1 % occupancy, Matanda CTE + ITAV handover (North Kivu 228 → 308 compliant beds, out-of-network share 42 → 19–32 %), North Kivu CFR 60.6 → 59.5 %, PARTNERS at 515 and EBO-PEP at 299 participants, ERVEBO frontline vaccination launched at Bunia — against an IPC scorecard mean of 39.5 %, six new health-worker infections, Tshopo and Bas-Uélé vaccine stockouts, Bas-Uélé still without a CTE or ambulance, and under-fives over-represented among recent community deaths |
| ρ (non-CTE share of deaths) | 0.615 | **0.612** | the three-week decline **stalled**: flow 61.2 → **62.9 %**, WHO 61.3 %, cumulative-consistent 0.604, MMWR 59 % at 21 Aug |
| `s` (non-CTE death capture) | 0.77 (0.60–0.90) | **0.775 (0.605–0.900)** | death-weighted 76.6 → **78.9 %**, two-province pooled 79.8 → **81.4 %**, Haut-Uélé 48.5 → 100 % on the days reported, North Kivu 300/305 — held below the observed because Ituri reported **no** burial data on 25–26 Sep (the week's biggest community-death day) and because of the Paida burial-team attack and the Chapman bound |
| κ | 0.965 | **0.966** | fixed pre-detection deficit diluted by a 5.5 % larger cumulative |
| Case-funnel prior (strand 2) | 0.575 (0.31–0.81) | **0.580 (0.31–0.81)** | testing net widened (case-weighted positivity 18.8 → **14.6 %** on 9 % more samples; Ituri 22.7 → 16.5 %), verification and transfer up, contacts/case 20.2 → 21.2 (largely mechanical) — against rings 64.8 → **44.3 %**, follow-up 85.5 → **80.0 %**, North Kivu community alerts 54.2 → **42.5 %**, WHO 24-hour transfer 50.4 → **35.0 %**, absconding and pillar non-reporting |
| Backfill credit β | 0.070 (0.018–0.20) | **0.066 (0.006–0.178)** | a **ninth** consecutive absent week, corroborated by WHO report 19's deltas |
| **cases factor** | 1.63 (1.32–2.14) | **1.64 (1.33–2.13)** | current-gap factor unchanged at 1.72×; the published factor rises a hair only because β was trimmed |
| **deaths factor** | 1.22 (1.10–1.44) | **1.21 (1.10–1.43)** | current-gap factor 1.24 → **1.23×**: `s` and κ up, ρ down slightly |

**How the prior compared with what was observed, and what changed as a result.** The 2026-09-22
run is not scoreable against a realised outcome — no ascertainment survey, serosurvey or
capture–recapture line-list exists for this outbreak — so it can only be checked against the
mechanisms it named. Three of its calls held and one did not:

* It predicted the backfill channel would stay shut, and it did: a ninth absent week, now
  corroborated by WHO report 19's exact deltas. β trimmed accordingly.
* It read the falling community-death share as the death stream migrating into the best-captured
  channel. **That trend stalled this week** (61.2 → 62.9 %), so ρ was trimmed by 0.003 instead of
  the 0.010 the previous run took.
* It flagged "Ituri's testing net narrowed by 39 % while its positivity doubled" as the single most
  adverse movement. **That reversed**: Ituri tested 12 % more samples at 16.5 % positivity, and the
  three-province pooled positivity fell 17.9 → 13.8 %. The case-funnel prior was nudged up for it,
  though the gain is almost entirely cancelled by ring opening, contact follow-up, community-alert
  notification and timely transfer, all of which deteriorated.
* It did **not** anticipate the epicentre ceasing to transmit its burial pillar on the two most
  lethal days of the following week. That is now the largest measurement gap in the death estimate
  and is why `s` is held below every observed aggregate rather than tracking them.

Net direction of travel: **the death side improved for a third consecutive week and the case side
did not move.** The case gap is now held up by post-detection failures (transfer, follow-up, ring
opening, absconding), not by testing capacity or testing width.

## 9. Main uncertainties

1. **λ remains the single most influential assumption.** If BDBV in this setting truly kills
   ~50–55 % of *all* symptomatic cases (near Kratz's 2012 Isiro 54.8 %), `p/q → 1` and case
   underreporting collapses towards the death figure (~1.21×). If the true CFR is at or below the
   pooled 32.8 %, case underreporting rises above 1.9×. This drives the 90 % interval of
   1.33–2.14.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and sits well below. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **β remains the weakest link and moves the headline directly.** Set β = 0 and the factors are
   **1.72 (cases) and 1.23 (deaths)**; set β at its 95th percentile (0.178) and they are
   **1.52 and 1.18**. It is calibrated from ten WHO/INSP weeks — one with a large reconciliation,
   nine with none — and an assumed 2–3-week lag the repository does not measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment, not recovered undercount).
5. **The epicentre's burial pillar went dark on the two days that mattered most.** Ituri
   transmitted no safe-burial data for 25 or 26 September, and 26 September carried 27 of the
   province's 40 confirmed deaths as community deaths. Ituri's 69.8 % swab/alert ratio therefore
   describes 5 of 7 days and omits the surge. If the surge days were as bad as Fataki's 53.7 %
   burial-failure rate, the true weekly ratio would be nearer 0.62 and the death factor nearer
   1.28×; if they were as good as the five measured days, 0.70 and 1.21× stands.
6. **`s` is not directly measured**, and §4.3 shows the observed ratios are conditioned on an alert
   having been raised at all. Ituri's community pillar reported from 32–36 % of its health zones;
   bodies in unreported zones appear in no denominator. The Chapman bound puts true swab coverage
   anywhere from 70.2 % (full nesting) down to ~42 % (large non-overlap), which is why the 5th
   percentile of `s` is held at 0.605 despite provincial ratios of 70–100 %.
7. **The failure mode on the burial side is now violence as much as logistics.** A burial team was
   attacked at the Paida cemetery with a death among the population; a body was claimed from the
   Beni hospital morgue; four swabs failed at Beni the following day and one at Katwa for "strong
   community resistance"; Ituri swabbed none of the four bodies intercepted at its crossings.
   Logistical failures are fixable; violent refusal is not, and it is concentrated exactly where
   ascertainment had been best.
8. **Every contact and alert denominator is explicitly unreliable.** The national contact base
   moved 33 520 → 31 612 → 32 745 → 32 342 → 29 542 → 30 018 → 31 034 in seven days while INSP's
   key messages describe the follow-up rate as "fluctuating", and the daily alert total swung
   +47.8 %, −22.6 %, −13.6 %, +2.5 %, +21.6 % across the week.
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al., *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey*,
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this
   is not assessable from the permitted evidence and is deliberately excluded from the estimand.
10. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (76.3 % of the caseload; positivity improved to 16.5 %, swab/alert 69.8 %, rings 44.3 %,
    community pillar reporting from a third of its zones); to good and improving in North Kivu
    (positivity 9.8 %, swab/alert 98.4 %, new compliant beds — but community alerts at 42.5 % and
    an unpaid IPC/WASH workforce); to thin in Haut-Uélé (only 3 of 7 health zones reporting
    regularly, positivity up to 24.2 % on 37 % fewer samples); to essentially unmeasured in
    Bas-Uélé (76 alerts → 0 transfers), Tshopo (two absconded confirmed cases, vaccine stockout)
    and Sud Ubangi (present in none of the point-of-entry, IPC, case-management or
    risk-communication sections). The single national number is a burden-weighted average
    dominated by Ituri.
11. **The funding/strike cluster continues to interrupt operations, not merely degrade them.**
    86.6 % of North Kivu's IPC/WASH pillar off the payment list; community-engagement agents unpaid
    for more than four months staging a protest that required public order to be restored;
    decontamination teams still not activated in five health zones; WHO's supply pipeline grew to
    $17.53 m but its delivered-or-in-transit share fell from 92 % to 77 %. The parameters price in
    only the observed effect to date.
12. **Signals the permitted evidence does not let me assess.** No serosurvey or seroprevalence
    study (mild/asymptomatic fraction); no line lists and therefore no true capture–recapture, only
    the bound of §4.3; no suspected-case denominator since June (WHO stopped updating suspected
    cases and Africa CDC revised the cumulative downwards), so "suspected cases never tested"
    cannot be quantified — the CSV's `national_cumulative_suspected_cases` column is blank from
    2026-08-09 (its last value is 1 282 on 2026-08-08); no age-specific case ascertainment; and no direct measurement of care-seeking
    behaviour beyond the refusal and absconding incidents INSP happens to record.

## 10. Self-check (reproduced by the model script)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all
  6 rows — **pass** (maximum published reporting rate 0.909, so no row is at 1.0).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels to within
  rounding (5e-4 for rates, 5e-3 for the factor) — **pass**. The reporting-rate quantiles are
  rounded to 3 dp *first* and the other two quantities derived from those rounded values, so the
  published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor
  (`2026-09-26`) — **pass**.
* Cases and deaths differ by 0.214 in reporting rate (0.611 vs 0.825), justified in §7 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel, deaths have
  a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §6) and is asserted against
  the cumulative series inside the script; every web input is a published method, benchmark or
  external corroboration cited with its URL (§3.1, §5, §6, §1.2).
