# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**forecast_date:** 2026-09-01 (Tuesday, from the run context)
**Output CSV:** `forecasts/turning_points/2026-09-01_full.csv` — 40 rows = **1 country** × 2 metrics × 5 events × 4 horizons
**Analysis script:** `forecasts/turning_points/2026-09-01_turning_point_model.py` (data reconciliation; weekly / growth-rate / Cori-Rt / Chow change-point diagnostics; provincial decomposition; effort-against-yield artifact test; four-component Monte-Carlo regime classifier with band sensitivity; CSV emission + programmatic self-check)
**Priors used, not copied:** `forecasts/turning_points/2026-07-28_full.csv`, `2026-08-04`, `2026-08-11`, `2026-08-18`, `2026-08-25_full.csv` and `reasoning/2026-08-25_turning-point-forecast-full.md`. §9 records how they are tracking; §10 records what changed and why.
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes — a regime classification — **not** case/death counts, spillover, or under-ascertainment.

> **Headline.** The decline that the 2026-08-25 round called provisionally, and flagged as one-third artifact, has **held for a second week and is now corroborated by every independent indicator available.** Confirmed cases fell **639 → 561 → 516** per Sunday week and deaths **367 → 302 → 270**. For the first time in the outbreak, **Cori instantaneous Rt is below 1 on both metrics** — cases 0.83–0.90, deaths 0.81–0.86 over 25–30 August, against 1.12 / 1.18 a week ago. The 24-day Chow scan puts a break at **17 August for cases (F = 44.6)** and **16 August for deaths (F = 79.4)**, reversing the sign of r (cases +0.0210 → −0.0238/day; deaths +0.0259 → −0.0268/day).
>
> **The artifact test now points the other way, and that is the finding of the round.** Last week's fall was suspect because reporting effort collapsed with it. This week effort *rose*: national alerts went **1 630/day (18–22 Aug) → 1 986/day (25–30 Aug), +21.8 %**, while Ituri laboratory positivity fell **19.8 % → 17.8 %** on 294 → 281 samples/day and — the new fact of the round — **North Kivu positivity fell 13.5 % → 9.3 % on 38 % *more* testing** (132 → 182 samples/day). Rising effort with falling yield is the signature of a real transmission decline, not of a reporting artifact.
>
> **What keeps `continued_trend` below two-thirds.** The decline is decelerating (−12.0 % then −8.3 % on cases) and the last six days of the trailing sum are flat (549 → 516 with a 96-case spike on 29 August). North Kivu's bed occupancy hit a record **128.2 % on 30 August** while its ring opening ran at **4.5 %**; Haut-Uélé is flat at 41 cases/week with contact follow-up at **57–64 %** and points of control shut by an unpaid-provider strike; Tshopo and Bas-Uélé re-ignited from zero. And this curve has already produced one false turn — the 26 July – 8 August plateau reversed into an all-time record within a week.

---

## 1. Sources

### 1.1 In-repo — every outbreak figure below traces here. No web figures for the current outbreak, no remembered numbers.

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recovered / suspected, daily | 2026-05-14 → 2026-08-30 as shipped; **eleven defective, mis-dated or column-transposed tail rows repaired** (§1.2) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every fallback row — post URL, PDF URL, SitRep number, `grid_indicators_found` | GitHub mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, `latest_date = 2026-08-28` (cases 5 945 / deaths 2 862 / recovered 1 327); `insp_fallback` for **2026-08-30** → `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf`, report N°108, only two indicators extracted; `insp_gap_fallbacks` for 2026-08-29 (N°107), 08-27 (N°105), 08-23 (N°101), 08-21 (N°099), 08-18 (N°096), 08-16 (N°094), 08-12/13/14, 08-05/06 |
| `data/spread-summaries/spread_summary.json` | 76 entries; the DRC country record quotes **each INSP SitRep by number and reporting day** with its 24-h notified cases, community/CTE death split, provincial allocation, cumulative totals and newly affected health zones; per-health-zone status and last-confirmed-case dates | to **2026-08-30** (INSP N°108); Africa CDC brief to 2026-08-28; WHO external situation report 14 (data as of 2026-08-16) |
| `data/context-summaries/context_summary.json` | 209 entries; laboratory volume and positivity by province and day, national alert volume, contact follow-up, points of entry, internal inconsistencies, security | to reporting day 2026-08-30 |
| `data/npi-summaries/npi_summary.json` | 160 entries; IPC ring opening and household decontamination, safe and dignified burials, swab failures, points of control, risk communication | to reporting day 2026-08-30 |
| `data/pharma-summaries/pharma_summary.json` | 82 entries; bed stock and occupancy by province, CTE construction, **Ervebo "compassionate vaccination" roll-out** | to reporting day 2026-08-30 |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | daily new + cumulative confirmed cases (**0 new on every day since 2026-06-21**); snapshot 20 confirmed cases, 2 deaths, 18 recoveries, **0 active contacts**, 821/831 contacts having completed 21-day follow-up | dashboard as-of **2026-07-28**, self-labelled "Updated 35 days ago" — five weeks stale |
| `data/*/screened_reports.json` | source inventory and screening dates | newest INSP `2026-08-30_INSP_report.pdf` (screened 2026-09-01); newest Africa CDC `2026-08-28_bundibugyo_sitrep.pdf` (screened 2026-09-01); **newest AfroWHO weekly `2026-08-16_afro_who_reports.pdf`** (screened 2026-08-19) — WHO's weekly is two weeks stale and predates the turn |

**Reporting week-ending = Sunday**, verified against every AfroWHO weekly-bulletin date in `screened_reports.json` (2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, 08-02, 08-16 — all Sundays; the single Monday, 2026-05-18, is the outbreak's first bulletin). The script asserts programmatically that all four horizon dates are Sundays. **This round the anchor 2026-08-30 is itself a Sunday**, so the anchor week is complete and the headline weekly arithmetic needs no day-of-week correction — an improvement on the last four rounds, whose anchors fell mid-week.

### 1.2 Reconciliation of the tail of the numeric CSV — a defect now in its fifth consecutive round

The shipped `DRC_numerical_data_daily.csv` is wrong or missing on **eleven of its last twenty-three rows**. The failure mode is diagnosable from the metadata: whenever the scraper's grid extraction finds fewer than the full indicator set (`grid_indicators_found`), it assigns the values it did find to the *first* columns in order, so a page yielding only cases + deaths writes deaths into the "recovered" slot, and a page yielding only deaths + cases writes deaths into the "cases" slot. Every repair below is the value **INSP itself publishes**, quoted by SitRep number and reporting day in `spread_summary.json`. INSP is the national MoH institute and outranks the GitHub mirror on both value and date; where both exist they agree.

| CSV row as shipped | Defect | Repaired value and source |
|---|---|---|
| `2026-08-05` blank; `08-06` = `5,53,3,4,2`; `08-07` absent; `08-08` holds N°085's figures | parser artifacts / mis-dating (unchanged from prior rounds) | 4 053 / **1 850** (N°083 — its provincial table says 1 851, key indicators 1 850); 4 120 / 1 887 (N°084); 4 209 / 1 916 (N°085, re-dated to 08-07); 4 294 / 1 960 (N°086) |
| `08-12`, `08-13`, `08-14` — deaths column holds `634`, `749`, `777` | column mis-assignment (cumulative deaths cannot fall from 2 128) | deaths **2 184 / 2 214 / 2 272** (N°090 / N°091 / N°092) |
| `08-16` deaths blank; `08-18` deaths in the "recovered" slot; `08-21` cases/deaths transposed | as above | 5 021 / **2 378** (N°094); 5 208 / **2 476** (N°096); **5 458** / **2 606** (N°099) |
| `08-23` cases column holds `2680` | cases column holds the death series; case series absent | **5 584** / 2 680 — N°101 (70 new confirmations; 16 community + 22 CTE deaths) |
| `08-25` mirror carries deaths **2 755** | disagreement between the mirror and INSP | deaths **2 744** — N°103 summary and provincial tables. The SitRep's key-messages box repeats the previous day (5 656 / 2 715), which `context_summary.json` flags explicitly. The arithmetic closes only on 2 744: **2 715 + 29 = 2 744** and **2 744 + 42 = 2 786** (N°104). |
| `08-27` cases column holds `2824` | as 08-23 | **5 863** / 2 824 — N°105 (69 new; 23 + 15 deaths) |
| `08-29` cases column holds `2911` | as 08-23 | **6 041** / 2 911 — N°107 (96 new; 41 + 8 deaths) |
| `08-30` cases `39`, recovered `6100` | **cases column holds the day's *death count***: N°108 reports 19 community + 20 CTE = **39** deaths of the day, and 6 100 is the cumulative case total | cases **6 100**, deaths **2 950** — N°108 (59 new confirmations) |

**Independent validation of the whole repair.** The reconstructed daily death increments derived from the community + CTE split published in each SitRep reproduce the repaired cumulative series **exactly on every one of the nineteen days 12–30 August** (53, 30, 58, 53, 53, 42, 56, 40, 41, 49, 36, 38, 35, 29, 42, 38, 38, 49, 39). The same is true of the case series against the daily "new confirmations" figures. Two arithmetically independent routes through the SitRep text agree, which is why the anchor can be stated with confidence despite the shipped file being unusable at its tail.

**Consequence.** Read naively, the shipped file shows cumulative confirmed cases *collapsing* from 5 945 on 28 August to 39 on 30 August. **Flagged** — this is the fifth consecutive round in which the automated extraction has broken at the tail, and the failure mode has changed each time.

### 1.3 Web sources — methods and parameters only, no current-outbreak figures. All accessed 2026-09-01.

* **Cori et al., *Am J Epidemiol* 2013 — instantaneous-Rt framework / EpiEstim.** Used for the sliding-window instantaneous Rt in §4.4. [rdrr.io/cran/EpiEstim/man/estimate_R.html](https://rdrr.io/cran/EpiEstim/man/estimate_R.html)
* **WHO Ebola Response Team, *NEJM* 2014;371:1481–1495 — generation interval and onset-to-death.** Verified verbatim this round: *"The estimated mean (±SD) serial interval was 15.3±9.3 days … which is the same as the estimated mean generation time"*; incubation *"11.4 days"*; onset-to-death mean **7.5 ± 6.8 days**. [pmc.ncbi.nlm.nih.gov/articles/PMC4235004/](https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/) The task's ~14-day generation-time instruction is honoured; the gamma form (mean 15.3, SD 9.3) is used for the primary numbers, and the **7.5-day** onset-to-death mean is what sets the case-to-death lag at roughly *one* week, not two to three (§3.5).
* **Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604 — r → R for a gamma generation interval**, `R = (1 + r/b)^a` with `a = (15.3/9.3)² = 2.707`, `b = a/15.3 = 0.1770`. [pubmed.ncbi.nlm.nih.gov/17476782/](https://pubmed.ncbi.nlm.nih.gov/17476782/)
* **Right-truncation / reporting-delay bias — Bizzotto, Guzzetta et al., *Front Public Health* 2024;12:1430920.** Nowcasting reduced the median lag in R estimation from **13 to 8 days** and detected growth periods **6–23 days** earlier. The formal basis for treating the newest days of the curve as provisional (§3.2). [frontiersin.org/…/fpubh.2024.1430920/full](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full)
* **Forecast base rate for EVD resurgence — Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 2020;17:20200447.** Verified: *"each model failed to predict the case resurgence observed in February 2019, resulting in forecasts that drastically underestimated the true cumulative case count"*, the resurgence *"coinciding with deteriorating security, targeted attacks on response teams, and decreasing trust in the Ebola response"*. Used as a prior that forecast error in this setting is **asymmetric to the upside**, and as the mechanism linking §4.8's violence bullet to `reacceleration`. [royalsocietypublishing.org/rsif/article/17/169/20200447](https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/Multi-model-forecasts-of-the-ongoing-Ebola)
* **Turning-point taxonomy — Richards-model literature (Hsieh et al.).** *"The turning point … is defined as the time when the rate of case accumulation changes from increasing to decreasing (or vice versa)"*, and when more than one wave occurs the model *"distinguishes two types of turning points: one signifying the end of exponential growth, and a second type where the growth rate begins to increase again, signifying the beginning of the next wave."* This is the formal justification for treating `reacceleration` as a *turning point in its own right* rather than as the absence of one. [pmc.ncbi.nlm.nih.gov/articles/PMC4641704/](https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/)
* **EVD multi-wave base rate — 2018–20 Kivu epidemic, three successively larger waves.** [pmc.ncbi.nlm.nih.gov/articles/PMC8972744/](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/)

**Validation before use.** The discretised gamma GI pmf built by the script reproduces **mean 15.25 d / SD 9.16 d** against the target 15.3 / 9.3 (discretisation bias only) — printed by `diagnostics()`.

---

## 2. Framing

### 2.1 Countries included

* **DR Congo** — `status = active`; last confirmed case **2026-08-30**; **60 of 151 health zones (39.7 %)** and 246 of 3 104 health areas affected across **six** provinces (Ituri 28/36, North Kivu 15/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11). Three health zones were added inside the anchor week: **Ganga** (Bas-Uélé, N°102, 24 Aug) and **Biena** and **Manguredjipa** (both North Kivu, N°104, 26 Aug). Cumulative 6 100 confirmed cases / 2 950 confirmed deaths, crude CFR **48.4 %**.

### 2.2 Countries excluded, and why

* **Uganda — EXCLUDED, outbreak formally closed.** `spread_summary.json` carries the Uganda country record at `status = ended`, last confirmed case **2026-06-21**. `context_summary.json` records that the last confirmed patient tested negative twice and was discharged on **16 July 2026**, that all 836 contacts identified since the start completed 21-day follow-up with **none remaining under active monitoring from 13 July**, that the 42-day countdown began on 16 July, and that **Uganda's Ministry of Health declared the outbreak over on 28 July 2026**; Africa CDC's briefs thereafter retain Uganda's 20 cases / 2 deaths *only as historical continental totals*. The task's inclusion rule requires active or ongoing transmission and explicitly excludes formally closed outbreaks — a *contained-but-not-closed* chain would still count, but Uganda is closed, not merely contained. WHO nonetheless assesses Uganda at **high risk of re-introduction** from the DRC along the Mahagi–Aru–Ariwara corridors; a re-introduction is a **spillover event**, which this forecast explicitly does not cover (the repo's `forecasts/spread/` series does). The repo's Uganda dashboard is in any case stale at 2026-07-28 and shows 0 new cases on every day since 2026-06-21 and 0 active contacts. *(Consistent with the 2026-08-04 through 2026-08-25 rounds; the 2026-07-28 round, made before the declaration propagated, did carry Uganda.)*
* **France** — one imported case (an ALIMA intensive-care physician returning from Bunia, notified 2026-06-24, self-reported at Charles de Gaulle and isolated on arrival), no local transmission; `status = ended`. **Excluded as a single imported case.**
* **Germany** — one medevac case (a US humanitarian logistics worker infected in Bunia, evacuated to the high-level isolation unit at Frankfurt University Hospital), no local transmission, no onset or confirmation date recorded. Carried as `active` in `spread_summary.json` only because the case was reported in the week before the 12 July report. **Excluded as a single imported/medevac case with no local transmission.**
* **Inside the DRC**, South Kivu remains `ended` (Miti-Murhesa, last case 2026-05-29) and Adja, Rungu, Lubunga and Mangobo are `silent`; none of this changes country inclusion.

**Net: one country assessed, 40 rows.**

### 2.3 Anchor

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | crude CFR | source |
|---|---|---|---|---|---|
| DRC | **2026-08-30** (Sunday) | **6 100** | **2 950** | **48.4 %** | INSP SitRep **N°108**, reporting day 30 Aug 2026, via `spread_summary.json`; `DRC_numerical_data_daily_metadata.json.insp_fallback` confirms post/PDF URL and report number; see §1.2 for the column repair |

### 2.4 Horizons

Next four Sunday week-endings on/after 2026-09-01, all asserted to be Sundays in `self_check()`:

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-09-06 | 7 |
| +2 | 2026-09-13 | 14 |
| +3 | 2026-09-20 | 21 |
| +4 | 2026-09-27 | 28 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the current (anchor) trajectory — **not** a cumulative "emerged by +k". Probabilities are therefore *not* forced monotone across +1…+4; a transient change may revert.

### 2.5 The reference regime, and the operational bands

**`continued_trend` means the current decline of roughly −9 %/week persists.** Estimates of the current weekly log-growth `g0`:

| estimator | cases | deaths |
|---|---|---|
| last non-overlapping week-over-week ratio | `ln(516/561) = −0.0836` | `ln(270/302) = −0.1120` |
| two-week ratio, halved | `ln(516/639)/2 = −0.1071` | `ln(270/367)/2 = −0.1536` |
| 10-day log-linear slope of the 7-day trailing sum | `−0.1332` | `−0.1774` |
| 14-day log-linear slope of the 7-day trailing sum | `−0.1667` | `−0.1880` |
| last 6 days only (24 → 30 Aug) | `ln(516/549)·7/6 = −0.0729` | `ln(270/295)·7/6 = −0.1017` |

The 14-day slope is steepest because it starts at the 15–17 August peak; the 6-day slope is shallowest because the decline is flattening. The script uses **`g0_cases = −0.095/week`** and **`g0_deaths = −0.112/week`**, near the centre of each bracket. The read does not depend on which is chosen: every estimator has the same sign and the same order of magnitude.

Operational bands, applied to each simulated path at the horizon **endpoint**, with `N_h = log(L_h / L_anchor-week)` the net level change versus now, `target = h·g0` the counterfactual "the current regime persists", `g_h` the local weekly log-growth in the horizon week, and `d(h) = 0.16·√h`:

| regime | criterion at the endpoint |
|---|---|
| `continued_trend` | `|N_h − target| ≤ d(h)` — the current mild decline persists within noise |
| `reacceleration` | `N_h > target + d(h)` **and** `N_h > +0.10` **and** `g_h > +0.03` — above the declining reference path, materially above today's level (≳ 570 cases/week) **and** still rising |
| `peak_decline` | `N_h < target − d(h)` **and** `L_h ≤ 0.95 × max(path)` **and** `g_h ≤ 0` — falling substantially faster than the current path, a peak passed and the decline still in place |
| `plateau` | everything else that leaves the band — the decline has stalled and incidence has levelled off relative to now (or a path fell hard and rebounded) |

The classifier is **unchanged from the 2026-08-25 round**, deliberately, so the two rounds are comparable. `d(h) = 0.16·√h` gives ±17 %, ±25 %, ±32 %, ±38 % on the level at +1…+4. At h = 1 the band corresponds to a reported week of **400–550 confirmed cases**; below 400 is a substantially steeper decline, above 570 and rising is `reacceleration`, and the 550–570 sliver is `plateau`.

**Convention dependence, stated plainly.** The script prints a sensitivity scan: with `d(h) = 0.12·√h` the raw `any_substantial_change` for cases reads 0.42 / 0.52 / 0.61 / 0.69; at 0.16 it reads 0.28 / 0.39 / 0.50 / 0.59; at 0.20 it reads 0.19 / 0.28 / 0.40 / 0.49. The **ranking** of the three change regimes is nearly convention-free; the headline aggregate is not. Readers comparing rounds must compare rankings.

**One classification note that matters.** The 7-day trailing sum peaked at **655 on 17 August**, thirteen days before the anchor. On the strict reading of the task's taxonomy, "a clear peak followed by sustained decline" has *already happened* and is now the incumbent regime. `peak_decline` at a horizon therefore means the decline **consolidating and steepening materially beyond** the current −9 %/week — not the peak itself, which is behind us. This is the same convention the 2026-08-25 round adopted and it is restated here because it is the single most misreadable number in the CSV.

---

## 3. Confounder assessment — is the turn real, or a reporting artifact?

**Verdict: real, and better evidenced than at any previous round. The residual artifact risk this week runs in the direction of *understating* incidence, not overstating the decline.**

### 3.1 The decisive test: surveillance effort *against* yield

If a falling case count were a contraction of ascertainment, effort would fall with it and positivity would rise. Both moved the other way.

| indicator | 17–22 Aug | 25–30 Aug | direction |
|---|---|---|---|
| national alerts recorded per day | **1 630** | **1 986** (+21.8 %) | effort **up** |
| Ituri laboratory samples per day | 294.2 | 281.0 (−4.5 %) | held |
| **Ituri positivity** | **19.8 %** (350/1 765) | **17.8 %** (300/1 686) | yield **down** |
| North Kivu samples per day | 131.8 | **181.5 (+37.7 %)** | effort **up sharply** |
| **North Kivu positivity** | **13.5 %** (107/791) | **9.3 %** (101/1 089) | yield **down sharply** |
| travellers screened at points of entry per day | ~246 k on the bad day of 22 Aug | 261 k – 324 k every day | recovered |
| suspected cases validated from alerts per day | 323 | 366 | up |

**North Kivu is the new fact.** Last round North Kivu was the province that had *not* turned, and the reason the national fall was read as Ituri's alone. This week its positivity fell by nearly a third *while it tested 38 % more samples*, and its weekly confirmations turned down for the first time (121 → 108). Positivity falling on materially increased volume is about as close to a clean transmission signal as routine outbreak surveillance produces.

### 3.2 What residual artifact there is, and which way it points

* **Ituri's laboratory had one bad day inside the anchor week**: 152 samples on 26 August against ~290 on either side, at an anomalous 34.2 % positivity. Whether the missing ~140 samples would have been low- or high-yield is unknowable; if they ran at the week's 17.8 % they would have added ~15–25 confirmations. **This biases the anchor week *down*, so the true weekly fall is nearer −5 % to −6 % than −8.3 %.**
* **Provincial non-reporting persisted.** Haut-Uélé transmitted **no surveillance data at all for 25 August** — marked "not available" on every indicator of the national alert table — and the alert table covered only five of six provinces on 25, 29 and 30 August (South Kivu absent on 30 August). Six of Haut-Uélé's points of control transmitted nothing on 30 August. Same direction: downward bias.
* **Right-truncation.** 30 August is the newest day in the file. Per Bizzotto/Guzzetta, the most recent days of an epidemic curve are systematically incomplete; INSP itself repeats in every report that *"the fluctuations of an epidemic curve showing sustained transmission … must be interpreted with caution because of notification delays and the progressive consolidation of the data"*. Downward bias again.
* **Change-point detection lag.** A break dated 16–17 August is being adjudicated 13–14 days later, which is inside the interval over which such breaks are normally still provisional.

Taken together, the artifact budget this round is **one-sided**: every identifiable defect suppresses the anchor week's count. That argues the decline is real but somewhat **shallower** than measured — which is why `continued_trend` is set against a −9.5 %/week reference rather than the −13 % to −19 % that the steepest estimators give, and why a modest rebound at +1 is modelled as partly catch-up (40 % of simulated paths carry a one-off `×exp(|N(0.035, 0.030)|)` at +1).

### 3.3 What is *not* artifact

* **Cori Rt below 1 on both metrics** — the first sub-1 prints of the outbreak (§4.4). Rt is a ratio of incidence to its own recent history; a uniform change in ascertainment largely cancels out of it.
* **Positivity falling on rising volume in both major provinces** (§3.1).
* **The Chow break is dated 16–17 August on both metrics independently**, with F = 44.6 and 79.4 on the 24-day window (§4.5).
* **Ituri's IPC ring opening improved step-change** from ~25 % in mid-August to 39.0 %, 20.8 %, 62.0 %, 51.9 %, **87.9 %**, 73.3 %, 47.0 % on 24–30 August, with household decontamination at 67–95 %. This is a *cause* the decline could plausibly have, not a measurement of it.

### 3.4 Deaths are co-measured with cases, not lagged behind them

The **community-death share rose from 56.6 % (171/302) in the week to 23 August to 63.3 % (171/270) in the week to 30 August.** Nearly two-thirds of confirmed deaths are detected by post-mortem swab in the community, i.e. the same event *is* the case confirmation. Deaths therefore move on the same timetable as cases rather than one to three weeks behind, and the WHO Ebola Response Team's onset-to-death mean of **7.5 days** means even the ~37 % of deaths occurring inside treatment centres echo the case curve at roughly *one* week. The simulator accordingly ties death log-growth to case log-growth at lags of 0 / 1 / 2 weeks with weights **0.40 / 0.40 / 0.20**.

Two death-specific upward risks are live and pull the other way:
* **329 confirmed deaths that occurred in Ituri treatment centres are still carried as "to be allocated" by health zone** — 280 on 25 August, 314 on 29 August, 329 on 30 August, i.e. a backlog growing by ~10/day. A bulk allocation would produce a death-only step that would *look like* a death re-acceleration and would not be one.
* The **crude CFR is still creeping** (47.9 % on 22 August → 48.4 % on 30 August), consistent with continuing late detection.

The rising community-death share is itself an adverse *transmission* signal — chains are being found at death rather than in life — and is one of the main reasons `plateau` is not pushed lower.

### 3.5 Countermeasures: a vaccine has arrived and it is still the wrong vaccine

**Ervebo "compassionate vaccination" began inside the anchor week**: 20 frontline workers in Buta (Bas-Uélé) on 26 August, and an official launch by the Minister of Health at HGR Makiso-Kisangani on 27 August with **122** people vaccinated, from a national stock of **2 000 doses** prioritised to Makiso-Kisangani, Kabondo and Mangobo (Tshopo) and Buta (Bas-Uélé). Ervebo is a Zaire-ebolavirus vaccine; this is a Bundibugyo outbreak. Roughly 142 frontline workers in the **two smallest foci** (6 of 516 cases in the anchor week) cannot move a national curve inside four weeks. It is modelled as **epidemiologically null over the horizon**, and watched only for community-acceptance side-effects.

---

## 4. DRC — growth read

Harmonisations subtracted from the week in which they landed, so that weekly totals measure notification and not bookkeeping: 2026-07-22 −272 cases / −174 deaths (WHO report 11, retrospective data reconciliation); 2026-08-15 −1 case (Makiso-Kisangani case of 14 Aug omitted from N°092); 2026-08-19 −1 case (Tshopo harmonisation 14 → 15, N°097); 2026-08-22 −1 case (Haut-Uélé reconciliation case, N°0100). No harmonisation was reported in the anchor week itself.

### 4.1 Sunday-ending weekly totals

| week ending | cases (adj) | WoW ratio | deaths (adj) | WoW ratio |
|---|---|---|---|---|
| 2026-06-21 | 240 | — | 75 | — |
| 2026-06-28 | 256 | 1.065 | 112 | 1.500 |
| 2026-07-05 | 320 | 1.254 | 142 | 1.258 |
| 2026-07-12 | 339 | 1.058 | 198 | 1.399 |
| 2026-07-19 | 460 | 1.357 | 248 | 1.253 |
| 2026-07-26 | 567 | 1.233 | 296 | 1.194 |
| 2026-08-02 | 540 | **0.952** | 270 | **0.912** |
| 2026-08-09 | 579 | 1.072 | 304 | 1.126 |
| 2026-08-16 | **639 (case peak)** | 1.104 | **367 (death peak)** | 1.207 |
| 2026-08-23 | 561 | **0.878** | 302 | **0.823** |
| **2026-08-30 (anchor)** | **516** | **0.920** | **270** | **0.894** |

Two consecutive declining weeks on both metrics, the second shallower than the first. The 26 July – 2 August dip that reversed into a record is the cautionary precedent: it was a *single* week (0.952 / 0.912) and it was not accompanied by any positivity or Rt confirmation. This one is two weeks old and is confirmed by four independent instruments.

### 4.2 7-day trailing sums — the decisive series

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-08-15 (round-4 anchor) | 650 | 365 |
| **2026-08-17** | **655 (all-time peak)** | 359 |
| 2026-08-20 | 646 | 343 |
| **2026-08-22 (round-5 anchor)** | 567 | 317 |
| 2026-08-24 | 549 | 295 |
| 2026-08-25 | 503 | 268 |
| 2026-08-27 | 487 | 267 |
| 2026-08-28 | **486 (trough)** | **256 (trough)** |
| 2026-08-29 | 527 | 269 |
| **2026-08-30 (anchor)** | **516** | **270** |

**The last six days are flat, not falling.** 549 → 516 is −6.0 % over six days, and the trough on 28 August was undone by a 96-case day on 29 August (the highest daily count since 11 August, driven by North Kivu's 28 — its own highest since 17 August). This is the single most important reason `plateau` carries the largest share of the change mass at every horizon.

### 4.3 Growth rate r, R, halving time

Log-linear slopes of the 7-day trailing sum, with `R = (1 + r/b)^a` (Wallinga & Lipsitch, gamma GI 15.3/9.3 d):

| window | cases r (/day) | R | halving | deaths r (/day) | R | halving |
|---|---|---|---|---|---|---|
| 7-day | −0.0045 | 0.932 | 153 d | −0.0111 | 0.839 | 62 d |
| 10-day | −0.0190 | 0.735 | 36 d | −0.0253 | 0.658 | 27 d |
| **14-day** | **−0.0238** | **0.676** | **29 d** | **−0.0269** | **0.640** | **26 d** |
| 21-day | −0.0124 | 0.822 | 56 d | −0.0149 | 0.788 | 47 d |
| 28-day | −0.0019 | 0.971 | 358 d | −0.0031 | 0.953 | 223 d |

**Every window is now negative, on both metrics.** Last round the 14-, 21- and 28-day windows were still positive; the sign change has propagated all the way out to 28 days. The 7-day window is nearly flat only because of the 29 August spike; the 28-day window is nearly flat because it still contains the mid-August peak. The 10-, 14- and 21-day windows — the ones that see the post-break period cleanly — agree on r ≈ −0.012 to −0.027/day.

### 4.4 Cori instantaneous Rt (7-day sliding window, discretised gamma GI mean 15.25 d / SD 9.16 d)

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-08-25 | 0.86 | 0.85 |
| 2026-08-26 | 0.85 | 0.85 |
| 2026-08-27 | 0.83 | 0.84 |
| 2026-08-28 | 0.83 | **0.81** |
| 2026-08-29 | 0.90 | 0.85 |
| **2026-08-30** | **0.89** | **0.86** |

**Rt is below 1 on both metrics for the first time in the outbreak**, against 1.12 (cases) and 1.18 (deaths) at the 2026-08-25 anchor. It is not *far* below 1 — 0.85–0.90 implies roughly a 10–15 % weekly fall, exactly what the weekly ratios show — and it ticked back up on 29–30 August. This is the strongest single confirmation the turn is real, and simultaneously a warning that the margin is thin: a 15 % deterioration in transmission puts Rt back above 1.

### 4.5 Chow-type structural-break scan

| metric | window | break date | F | r before → after (/day) |
|---|---|---|---|---|
| cases | 18-day | 2026-08-22 | 8.58 | +0.0002 → −0.0140 |
| **cases** | **24-day** | **2026-08-17** | **44.56** | **+0.0210 → −0.0238** |
| deaths | 18-day | 2026-08-18 | 7.42 | +0.0217 → −0.0267 |
| **deaths** | **24-day** | **2026-08-16** | **79.36** | **+0.0259 → −0.0268** |

The 24-day scan — long enough to contain both regimes — dates the break to **16–17 August on both metrics independently** and gives it very large F. The 18-day scan finds a weaker, later break simply because its pre-period is already mostly post-break. The window-length dependence is the expected signature of a break being detected close to real time.

### 4.6 Provincial decomposition — the turn is no longer Ituri's alone

| province | wk to 08-16 | wk to 08-23 | wk to 08-30 | last WoW |
|---|---|---|---|---|
| Ituri | 496 | 398 | **361** | **0.907** |
| North Kivu | 112 | 121 | **108** | **0.893** |
| Haut-Uélé | 28 | 41 | **41** | **1.000** |
| Tshopo | 4 | 0 | **4** | — |
| Bas-Uélé | 1 | 1 | **2** | 2.000 |
| **national** | **641** | **561** | **516** | **0.920** |

*(Provincial daily allocations from INSP's per-SitRep breakdown; the columns reconcile to the national cumulative differences to within the ±1–2 of harmonisation bookkeeping.)*

Ituri's decline is **decelerating** (0.802 → 0.907). North Kivu has **turned for the first time**. Haut-Uélé is exactly **flat**. Tshopo has **re-ignited** after a silent week. The two-province structure that made last round's read fragile has resolved in the decline's favour — but the *newest* foci, where control is weakest, are the ones not falling.

### 4.7 Reads

**Cases: decelerating decline, two weeks old, now corroborated on every instrument, but flattening in its last six days.** R7 516 against a peak of 655 (−21 %); r negative on all five windows; Cori Rt 0.83–0.90, below 1 for the first time; the 24-day Chow break at 17 August with F = 44.6; Ituri positivity 19.8 % → 17.8 % and North Kivu 13.5 % → 9.3 % on 38 % more testing; alert volume up 21.8 %. Against that: the last six days of R7 are flat, Haut-Uélé is flat, three health zones were newly affected inside the anchor week, and the artifact budget says the true fall is shallower than measured.

**Deaths: the same regime on the same timetable, marginally better evidenced.** R7 270 against a peak of 367 (−26 %); r more negative than cases on every window; Rt 0.81–0.86; the 24-day Chow break at 16 August with **F = 79.4, the strongest break in the whole scan**. The 63.3 % community-death share explains the simultaneity — deaths and cases are largely the same measurement. The 329 unallocated Ituri CTE deaths and the still-creeping CFR are the standing upward-revision risk.

### 4.8 Balance of forces

**Pushing toward a consolidated, steepening decline (downward → `peak_decline`)**

* **Cori Rt below 1 on both metrics for the first time** (0.83–0.90 / 0.81–0.86). Sustained at 0.85, the weekly fall would *steepen* to ~15 %, which is the `peak_decline` band at +3/+4.
* **Positivity falling in both major provinces on maintained or increased volume** — Ituri 19.8 → 17.8 % at 281 samples/day, North Kivu 13.5 → 9.3 % at 182 samples/day (+38 % volume). The lowest-artifact evidence available, and this round it covers 91 % of national cases, not just Ituri.
* **Surveillance effort rose 21.8 %** while confirmations fell 8.3 %.
* **North Kivu turned** (121 → 108) — the province that broke last round's read.
* **Ituri IPC ring opening step-changed** from ~25 % to 39–88 % over 24–30 August, with household decontamination 67–95 % and all identified health facilities decontaminated on six of seven days. With a 15.3-day generation interval this feeds through to incidence at roughly **+3 to +4 weeks** — precisely the horizons at which `peak_decline` is raised.
* **Ituri treatment capacity is comfortable**: 49.9–56.4 % occupancy of 978 beds all week, so no capacity-driven suppression of ascertainment.
* **Susceptible depletion and response saturation**: Mongbwalu has burned since April and Bunia/Rwampara since May — 18–21 weeks. The Kivu 2018–20 waves peaked at ~14, ~26 and ~19 weeks.
* **Geographic expansion is slowing at the margin**: three new health zones in the anchor week, none at all on 27–30 August.

**Pushing toward a stall or a second upswing (upward → `plateau` / `reacceleration`)**

* **This curve has already produced one false turn.** The 26 July – 8 August plateau reversed into an all-time record within a week. Two of the last four rounds' direction calls were wrong, in opposite directions. This remains the single most important prior, and the Roosa/Chowell result — *every* model failed to predict the February-2019 DRC resurgence — is the formal version of it.
* **The last six days of the trailing sum are flat** (549 → 516, with a 96-case day on 29 August). The decline may already have found its floor.
* **North Kivu's bed occupancy reached a record 128.2 % on 30 August** (282 patients for 220 beds), after 86.4 → 94.2 → 103.9 → 105.5 → 107.3 % on 24–28 August, with suspected-case beds also exceeded (175 for 142 on 26 August). Occupancy climbing *while* confirmations fall is a warning that the province is accumulating late-presenting burden.
* **North Kivu's IPC is the worst in the country**: **one ring opened of 22 identified (4.5 %) on 27 August**, household decontamination 9 % that day, 52.9 % on 29 August, 28 % on 30 August; INSP repeatedly lists the *complete absence* of decontamination of the places of stay of confirmed cases and the lack of decontamination teams in the newly affected health zones. Two new health zones (Biena, Manguredjipa) on 26 August take it to 15/34.
* **Haut-Uélé is flat and its control is degrading**: contact follow-up 64.3 % (24 Aug), no data at all (25 Aug), **61.0 %** (26 Aug), 84.0 %, 78.6 %, **57.4 %** (29 Aug); five to six points of control shut by an unpaid-provider strike through 26 August; three escapes of persons deprived of liberty at Isiro on 29 August still being searched for on 30 August; a body snatched from the Pawa treatment centre and intercepted by police at PK 8; **10 of 24 health areas mapped as areas of resistance**; a body released by security at the Magambe point of control before it could be swabbed (0 % of intercepted bodies swabbed that day).
* **Tshopo and Bas-Uélé are re-igniting from near zero** with the weakest fundamentals: Tshopo's contact follow-up collapsed to **44 % (200/455) on 29 August**, Bas-Uélé's ran 48.2–62.6 % all week and is the weakest in the country, and Bas-Uélé reported a **stockout of hydro-alcoholic gel, single-use gowns, handwashing devices and reusable aprons on 30 August**, with no standards-compliant treatment centre and no case-management partner.
* **Community resistance surged in Ituri at the very end of the week**: **20 refusals of isolation on 30 August**, nine bodies unswabbed for community resistance plus nine technical swab failures the same day, refusals of sampling at Nia-Nia and of swabbing at Alimasi persisting all week, burial-team members assaulted at Makabo (Rwampara).
* **The community-death share rose to 63.3 %** — nearly two-thirds of confirmed deaths are found in the community, i.e. outside any chain of care.
* **National contact follow-up is at or below threshold and Africa CDC says to distrust it**, heading its briefs on 25–28 August *"read the contact follow-up rate with caution"* (84.6 %, 18 574 of 21 959 on 25 August; 83.4 % on 23 August).
* **No BDBV countermeasure** (§3.5).
* **WHO's own standing assessment — "transmission has not entered a clear declining phase", risk of further geographic spread within the country very high** — is from external situation report 14 with data as of **16 August**, i.e. it predates the break and has not been refreshed in the repo. It cannot be used to confirm the turn, and its absence cannot be used to deny it.

---

## 5. Method: from the read to probabilities

Four-component Monte-Carlo (`simulate()` in `forecasts/turning_points/2026-09-01_turning_point_model.py`, 500 000 draws), because the national curve is a sum of provincial components moving at different speeds and with different reporting quality — and because the modal way this curve changes shape is "Ituri keeps falling while the newer foci do not", which a single national AR(1) cannot express.

```
                      L0    g0(/wk)   AR(1) target mu     kappa  innov sd  g cap
Ituri                 361   -0.120    N(-0.070, 0.120)    0.45   0.130     0.40
North Kivu            108   -0.050    N(-0.010, 0.160)    0.50   0.240     0.55
Haut-Uele              41   +0.030    N(+0.020, 0.200)    0.45   0.310     0.65
Tshopo + Bas-Uele       6   +0.100    N(+0.100, 0.300)    0.55   0.550     0.90
L_h = sum of components ;  L_0 = 516 ;  g0_national = -0.095/wk
deaths: L_0 = 270 ;  g0 = -0.112/wk
```

* Starting levels are **exactly** the §4.6 decomposition; nothing is invented.
* Each component's weekly log-growth follows an AR(1) toward a path-specific target. **Ituri's target (−0.070) is shallower than its observed −0.098** because a decline decelerating from −20 % to −9 % does not extrapolate. **North Kivu's target is set essentially at zero (−0.010)** rather than at its observed −0.113: its positivity collapse is real and downward, but its 128 % bed occupancy, 4.5 % ring opening and two new health zones are real and upward, and one week is not enough to adjudicate. **Haut-Uélé's is mildly positive** — flat this week with follow-up collapsing. **Tshopo + Bas-Uélé is +0.10 with SD 0.30** — six cases is noise, and their fundamentals are the worst in the country.
* **Reporting artifacts applied to the reported series**: a **10 %/week** backlog/harmonisation-dump hazard (`×exp(+|N(0.25,0.15)|)`), a **12 %/week** non-reporting hazard (`×exp(−|N(0.16,0.10)|)`), and a **one-off catch-up at +1 only** (40 % of paths, `×exp(+|N(0.035,0.030)|)`) for the 26 August Ituri laboratory shortfall and the missing provincial alert days. The catch-up is **smaller than last round's** (40 % of paths at ~3.5 % versus 55 % at ~4.5 %) because this week's shortfall is one bad laboratory day, not a whole-of-response reporting collapse.
* **Deaths** follow an AR(1) (persistence 0.55, innovation SD 0.135) pulled toward the case log-growth at a lag of **0 / 1 / 2 weeks with probabilities 0.40 / 0.40 / 0.20** — the lag-0 and lag-1 weights are justified in §3.4 by the 63.3 % community-death share and the 7.5-day onset-to-death mean. A decaying CFR-drift offset (+0.010, ×0.80/week) reflects the crude CFR climbing 47.9 → 48.4 %; a **10 %/week** death-backfill hazard reflects the 329 unallocated Ituri CTE deaths; an **8 %/week** burial/swab-throughput shortfall hazard reflects the nine unswabbed bodies and nine technical swab failures of 30 August.

Median simulated reported weekly confirmed cases **495 (+1), 478 (+2), 482 (+3), 498 (+4)**, 10–90 % band 415–599 at +1 widening to 283–869 at +4. Median deaths 248, 234, 227, 225.

Raw simulator output (continued / plateau / peak_decline / reacceleration):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | .715 / .062 / .065 / .159 | .609 / .122 / .073 / .195 | .500 / .172 / .068 / .259 | .414 / .217 / .061 / .307 |
| deaths | .679 / .073 / .115 / .134 | .545 / .138 / .142 / .175 | .463 / .192 / .141 / .204 | .402 / .235 / .129 / .234 |

### Judgement adjustments applied, and why

1. **`continued_trend` for cases lowered at every horizon (.715/.609/.500/.414 → 0.62/0.51/0.43/0.38).** The ±17 % band at h = 1 corresponds to a reported week of 400–550, which absorbs both "flat" and "moderate decline" and mechanically inflates `continued_trend`. Three documented one-off forces push out of that band: the 26 August laboratory shortfall and the missing provincial alert days (upward, §3.2), the flattening of the last six days (upward), and the possibility that Rt at 0.85 simply *keeps compounding* (downward). The haircut is **smaller than last round's** (0.715 → 0.62, versus 0.698 → 0.56) because the evidence for the incumbent regime is much stronger.
2. **`plateau` for cases raised at +1 and +2 (.062/.122 → 0.17/0.21).** At weekly resolution `plateau` at h = 1 is a razor-thin slice (550–570 cases) because the net change and the endpoint direction are the same quantity, so "a substantial change that nets out" cannot exist inside a single week. The daily series shows exactly such excursions (486 on 28 August, 527 on 29 August). Epidemiologically, "Ituri's decline stalls while North Kivu, Haut-Uélé and Tshopo hold flat or grow" is the single most likely *change*, and the simulator cannot express it at short horizon. **`plateau` remains the largest change component at +1, +2 and +3.**
3. **`peak_decline` for cases raised sharply at +3 and +4 (.068/.061 → 0.20/0.24), the largest single revision of the round.** The simulator's mean-reverting component targets are centred near zero, which by construction forbids a *sustained* steepening — it cannot represent susceptible depletion, response saturation, or an intervention feeding through. Three things now make steepening a live path: Rt is **below 1** and sustaining 0.85 alone produces a ~15 %/week fall, which is the `peak_decline` band; Ituri's ring opening step-changed on 24–30 August and with a 15.3-day generation interval bites at **+3/+4**; and Ituri's oldest foci are 18–21 weeks old. At +4 `peak_decline` (0.24) **ties `plateau` (0.24)** — a deliberate tie, because the case for consolidation (Rt < 1, positivity, IPC) and the case for a floor (North Kivu saturation, Haut-Uélé flat, Tshopo re-ignition) are genuinely balanced four weeks out.
4. **`reacceleration` for cases lowered at every horizon (.159/.195/.259/.307 → 0.12/0.13/0.14/0.14).** The simulator over-produces `reacceleration` at long horizons because sideways-drifting paths cross the +10 %/rising threshold on endpoint noise. A *sustained* return above ~570 cases/week and still rising, from an Rt of 0.85 with rising ascertainment and falling positivity in both major provinces, requires Rt back above ~1.1 — a real possibility given North Kivu's saturation, Haut-Uélé's collapsing follow-up and the security environment, but not a 30 % one. It is held near-flat and low (0.12 → 0.14) rather than pushed near zero because the `N_h > +0.10` floor makes `reacceleration` an absolute-level criterion that does not get easier as the reference path falls, **and because this curve reversed a flattening once already, and every model in the literature failed to see the analogous 2019 reversal coming.**
5. **Deaths' aggregate held 0.02 below cases' at every horizon, and every death component held at or below its case counterpart.** The coherence rule binds, and — as last round — it is a *real* suppression rather than a formality: the death series is arguably the better-measured turn (Chow F = 79.4 against 44.6; Rt 0.81 against 0.83 at the trough; r more negative on all five windows). **Flagged.**
6. **Deaths' change weight tilted toward `plateau` over `peak_decline` at +1/+2 (peak .115/.142 → 0.08/0.14).** The ~37 % of confirmed deaths occurring inside treatment centres still carry a ~7.5-day echo of the case level, and the 329 unallocated Ituri CTE deaths are a standing upward-revision risk pointing the same way, so the death curve should flatten before it falls further.

---

## 6. Final probabilities — DRC (anchor 6 100 cases / 2 950 deaths, 2026-08-30)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-06 | cases | **0.62** | 0.38 | 0.17 | 0.09 | 0.12 |
| +2 | 2026-09-13 | cases | **0.51** | 0.49 | 0.21 | 0.15 | 0.13 |
| +3 | 2026-09-20 | cases | 0.43 | **0.57** | 0.23 | 0.20 | 0.14 |
| +4 | 2026-09-27 | cases | 0.38 | **0.62** | 0.24 | 0.24 | 0.14 |
| +1 | 2026-09-06 | deaths | **0.64** | 0.36 | 0.17 | 0.08 | 0.11 |
| +2 | 2026-09-13 | deaths | **0.53** | 0.47 | 0.21 | 0.14 | 0.12 |
| +3 | 2026-09-20 | deaths | 0.45 | **0.55** | 0.23 | 0.19 | 0.13 |
| +4 | 2026-09-27 | deaths | 0.40 | **0.60** | 0.24 | 0.23 | 0.13 |

`continued_trend` here means **the current ≈ −9 %/week decline persists**. It is the single most likely outcome at every horizon for both metrics, and the only one above 0.30. It is above 0.5 out to +2 and falls to 0.38–0.40 at +4, where a substantial change becomes clearly more likely than not.

Among the three change regimes, **`plateau` leads at +1, +2 and +3** (0.17 → 0.23): the modal way this curve changes shape in the next three weeks is that the decline **stalls**, not that it deepens and not that it explodes. **`peak_decline` catches `plateau` at +4** (0.24 vs 0.24) — the first round in which a consolidating, steepening decline is as likely as a stall, driven by Rt crossing below 1 and by Ituri's IPC step-change feeding through at that lag. **`reacceleration` is the least likely change at every horizon** (0.11–0.14) and is at its lowest of any round so far, because Rt is below 1, positivity is falling in both major provinces on rising testing, and surveillance effort is up 22 % — but it is deliberately not pushed below ~0.11, because North Kivu is at 128 % occupancy with 4.5 % ring coverage, Haut-Uélé's follow-up is collapsing under a pay strike, Tshopo and Bas-Uélé are re-igniting with the worst fundamentals in the country, there is no BDBV countermeasure, and this curve has reversed a flattening once already.

---

## 7. Leading indicators to watch

1. **Cori Rt staying below 1 on a full reporting week.** 0.89 (cases) / 0.86 (deaths) on 30 August, after 0.83 / 0.81 on 28 August. Two more full weeks below ~0.85 would move `peak_decline` decisively above `plateau`; any print back above 1.0 forces `reacceleration` up hard. **The highest-information single number available.**
2. **North Kivu positivity on sustained volume.** 9.3 % on 182 samples/day (25–30 Aug) against 13.5 % on 132 (17–22 Aug). This is the newest and most surprising signal of the round and it needs one more week to be believed. A return above ~14 % would undo the national read.
3. **Whether North Kivu's bed occupancy comes down from 128.2 %.** Occupancy rising while confirmations fall is the round's clearest internal contradiction. If occupancy stays above 110 % while confirmations keep falling, the fall is being produced by a capacity ceiling, not by transmission.
4. **Ituri IPC ring opening holding above ~60 %.** 39.0 / 20.8 / 62.0 / 51.9 / **87.9** / 73.3 / 47.0 % on 24–30 August, against ~25 % in mid-August. A sustained ≥ 60 % is the strongest control-side signal available and is the mechanism behind the raised `peak_decline` at +3/+4; a relapse to ~25 % removes it.
5. **The 7-day trailing sum breaking out of the 486–549 range it has held since 24 August.** Below ~450 on restored reporting volume is the consolidation signal; above ~570 and rising is `reacceleration`; staying inside it is `plateau`.
6. **National alert volume.** 1 986/day (25–30 Aug) against 1 630 (18–22 Aug). If alert volume falls while confirmations fall, the decline becomes an ascertainment artifact; if it holds while confirmations fall, the decline is real. It held, decisively, this week.
7. **Haut-Uélé's weekly count and its contact follow-up.** Exactly flat at 41/week for two weeks with follow-up at 57.4–64.3 % on three of six days and points of control shut by a pay strike. A province testing 11–31 samples a day cannot see its own epidemic; this is where a national plateau would come from.
8. **Tshopo and Bas-Uélé.** 0 → 4 and 1 → 2 cases; Tshopo follow-up collapsed to 44 % on 29 August, Bas-Uélé ran 48–63 % all week and hit an IPC stockout on 30 August. Small numbers, worst fundamentals, newest introductions.
9. **Community-death share.** 56.6 % → **63.3 %**. Rising means chains are being found at death, outside care. Falling below ~50 % would be a genuine control signal.
10. **Unallocated Ituri treatment-centre deaths.** 280 (25 Aug) → 314 (29 Aug) → **329 (30 Aug)**. The most likely source of a death-only upward step that would look like a death re-acceleration and would not be one.
11. **Refusals and absconding.** 20 refusals of isolation in Ituri on 30 August; three escapes of persons deprived of liberty at Isiro; a body snatched from the Pawa CTE; nine bodies unswabbed for resistance on 30 August. Escapees and unswabbed bodies are uncontrolled transmission *and* missing confirmations at the same time.
12. **The provider-payment dispute.** Five to six Haut-Uélé points of control shut through 26 August; INSP stopped attributing the closures to the strike from 29 August without saying they had ended. This is the mechanism that produced the 2018–20 epidemic's second wave.
13. **Whether WHO's weekly external situation report refreshes its "transmission has not entered a clear declining phase" assessment.** The newest in the repo has data as of 16 August and predates the break.

---

## 8. Key uncertainties

* **The decline is two weeks old and its last six days are flat.** R7 went 549 → 503 → 487 → 486 → 527 → 516 over 24–30 August. Remove the 29 August spike and the week looks like a clean fall; keep it and the week looks like a floor. **This is the largest single uncertainty of the round, and it is why `plateau` carries the most change mass at three of four horizons.**
* **Rt is below 1, but only just.** 0.83–0.90 on cases. The margin is roughly one bad fortnight of contact tracing wide. Haut-Uélé at 57 % follow-up, Tshopo at 44 % and Bas-Uélé at 49–63 % are each individually capable of consuming it.
* **North Kivu sends two opposite signals at once.** Positivity halved on 38 % more testing (strongly downward) while bed occupancy hit a record 128 % and ring opening ran at 4.5 % (strongly upward). The simulator resolves this by setting its target growth to ~0, which is an admission of ignorance, not a finding.
* **The artifact budget is one-sided and small.** Every identifiable defect this week suppresses the count. The true weekly fall is probably −5 % to −6 % rather than −8.3 %, which makes `continued_trend` a shallower decline than the headline suggests — but nothing identified would reverse its sign.
* **`peak_decline` versus `continued_trend` is partly a definitional question.** With the peak already 13 days behind the anchor, the difference between them is whether the fall *steepens*, not whether it exists. A reader who defines `peak_decline` as "the peak is behind us and the curve is falling" would read this round as `peak_decline` already realised; the CSV follows the convention set out in §2.5, which is the one the previous rounds used.
* **The 2026-08-25 round's flag has been discharged.** It warned that a rebound to 590–620 cases in the week to 30 August should be read as artifact recovery, not transmission. No rebound occurred — the week came in at 516 — so the flag resolved in favour of the decline being real. The symmetric risk now is over-correcting: five weeks ago this same curve reversed a flattening within a week.
* **No WHO or Africa CDC assessment in the repo post-dates the break** (WHO 16 August, Africa CDC 28 August briefs but with cumulative framing). The turn is being called on INSP daily data alone, reconciled by hand from a file that has broken at the tail five rounds running.

---

## 9. How the previous rounds are tracking

| round | +1 horizon | modal call for cases at +1 | what happened | verdict |
|---|---|---|---|---|
| 2026-08-04 | 2026-08-09 | `continued_trend` (growth) | 579 cases, up 7.2 % | correct |
| 2026-08-11 | 2026-08-16 | `continued_trend` (growth) | 639 cases, up 10.4 % | correct |
| 2026-08-18 | 2026-08-23 | `continued_trend` (renewed growth ≈ +19 %/wk) | 561 cases, **down 12.2 %** | **wrong direction** |
| 2026-08-25 | 2026-08-30 | `continued_trend` (decline ≈ −10 %/wk), 0.56 | 516 cases, **down 8.3 %** — inside the 436–601 band | **correct**, and its artifact flag resolved correctly |

The 2026-08-25 round also predicted a specific falsifiable thing — that a rebound to 590–620 would be artifact recovery — and got the alternative: no rebound at all. Its `plateau`-leads-the-change-regimes ranking is retained this round; its near-flat `reacceleration` at 0.16–0.17 is lowered, because the evidence base has moved.

## 10. What changed since the 2026-08-25 round, and why

| | 2026-08-25 | 2026-09-01 |
|---|---|---|
| anchor | 5 514 / 2 642 (Sat 22 Aug, incomplete week) | **6 100 / 2 950 (Sun 30 Aug, complete week)** |
| reference regime | decline ≈ −10.3 %/wk, **one week old, one-third artifact** | decline ≈ −9.5 %/wk, **two weeks old, corroborated** |
| Cori Rt | 1.12 cases / 1.18 deaths — **above 1** | **0.89 / 0.86 — below 1 for the first time** |
| r on 14/21/28-day windows | still **positive** | **negative on all three** |
| artifact direction | effort collapsed with the count → decline overstated | **effort rose 21.8 % as the count fell → decline real, slightly understated** |
| provinces turning | Ituri only | **Ituri and North Kivu**; Haut-Uélé flat; Tshopo re-ignited |
| `continued_trend` cases +1 | 0.56 | **0.62** |
| `peak_decline` cases +4 | 0.22 | **0.24** (now tied with `plateau`) |
| `reacceleration` cases +4 | 0.16 | **0.14** (lowest of any round) |

The direction of travel is a **more confident incumbent regime and a lower resurgence probability**, but only modestly so: the aggregate `any_substantial_change` at +4 is essentially unchanged (0.62 both rounds), because confidence that the *current* decline is real does not translate into confidence that it will still be the same decline four weeks from now.

## 11. Self-check

Run by `self_check()` in the script; all pass.

* `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — ✔ (max deviation 0.00)
* `any_substantial_change = plateau + peak_decline + reacceleration` — ✔ (max deviation 0.00)
* all probabilities in [0, 1]; **no 0.00 and no 1.00** anywhere — ✔ (minimum 0.08, maximum 0.64)
* every regime read as the **net change at the endpoint versus now**; **no monotonicity imposed** across horizons — ✔ (`any_substantial_change` for cases runs 0.38 / 0.49 / 0.57 / 0.62, which rises here for substantive reasons, not by construction; the classifier permits non-monotone output and the sensitivity scan produces it at other band widths)
* death regime-change probability ≤ case at the same horizon, **component-wise as well as in aggregate** — ✔
* 40 rows for the one country assessed; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` — ✔
* all four horizon dates are Sundays on/after `forecast_date`; anchor is a Sunday — ✔
* every figure traces to an in-repo file (§1.1–1.2) or, for methods and parameters only, to a cited URL accessed 2026-09-01 (§1.3) — ✔
