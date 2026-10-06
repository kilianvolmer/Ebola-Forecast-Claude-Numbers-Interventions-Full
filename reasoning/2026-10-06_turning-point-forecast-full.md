# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak, DR Congo

**forecast_date 2026-10-06 (Tuesday) · information cutoff 2026-10-06 00:00 UTC · anchor 2026-10-02 (Friday) · horizons +1…+4 = 2026-10-11, 2026-10-18, 2026-10-25, 2026-11-01**

| output | path |
|---|---|
| probabilities | `forecasts/turning_points/2026-10-06_full.csv` (40 rows, DRC only) |
| model / arithmetic | `reasoning/code/2026-10-06_turning_point_model.py` (copy at `forecasts/turning_points/2026-10-06_turning_point_model.py`) — closed form, no Monte Carlo, no seed: exactly reproducible |
| this file | sources, anchor, growth read, confounders, the balance of forces behind each probability, prior-round verification, leading indicators, uncertainties |

**What this estimates.** The probability that the *shape* of the reported curve of **new** confirmed cases / **new** confirmed deaths changes — a regime classification, **not** a count, not spillover, not under-ascertainment. Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` versus the current (anchor) trajectory, not a cumulative "has a change emerged by +k". Probabilities are therefore not forced monotone across +1→+4.

---

## Headline — the sign of the trend has flipped, and so has the meaning of every label

**The decline the last two rounds were tracking has ended.** Since the trough of **2026-09-25** the trailing-7-day count of new confirmed cases has risen on **seven consecutive days** — 375, 383, 398, 404, 410, 430, **453** (53.6 → 64.7 per day, **+20.8 %**) — and the deaths window with it, 176 → **228** (+29.5 %). This is not one spike: it is a monotone seven-day climb in a smoother that contains every weekday exactly once.

**It survives the effort-against-yield test in the direction that matters.** National positivity rose **13.5 % → 17.1 %** while samples analysed per day **fell** 396.0 → 378.4 (−4.4 %). Cases rising *and* positivity rising on *fewer* tests cannot be manufactured by testing expansion; if anything it means the rise is under-measured. It is broad: **Ituri** positives +22.0 % on essentially unchanged sampling (1 403 → 1 395 samples), **North Kivu** positives +28.0 % on sampling **down 11.1 %** (1 170 → 1 040). Those two provinces are 93.4 % of the anchor window.

**The control indicators are deteriorating exactly where the curve is rising.** National contact follow-up fell to **73.1 %** on 2 October, with **North Kivu at 60.2 %** — almost two in five contacts unseen in the province with the fastest rise and a 59.1 % case fatality. On the same day only **23.3 %** of North Kivu's identified case households were decontaminated (7 of 30) and only **53.8 %** of Ituri's rings were opened (21 of 39, a strike at Bunia). WHO's 20 September report already had timely isolation within 24 h collapsing **50.4 % → 35.0 %**. Geographic expansion resumed on 2 October with **Alimbongo** (North Kivu), the first newly affected health zone since 18 September (63 → **64 of 167**).

**Consequence for the labels, which the reader must not skip.** The current regime is now **growth**, so:

* **`continued_trend` means the renewed growth simply continues** at roughly its current pace (reference **+11.5 %/week**, R proxy **1.47** on the 7-day read). It is not a benign outcome — at +4 it means a week of **579–1 097** confirmed cases.
* **`reacceleration` means growth becomes markedly *faster still*** than it is now. The epidemic re-accelerating is the *current state*, not the event.
* **`plateau` means the rise levels off** near today's level.
* **`peak_decline` means the curve peaks inside the window and ends clearly below today's level** — a genuine turn-down, which under a positive reference is a real and interpretable event (last round the same label could only mean "steepen a decline already in train").

**The forecast makes `continued_trend` the modal regime for cases at every horizon (0.48 → 0.43) but only narrowly**, with `plateau` the leading change mode (0.38 → 0.35), because the dominant mode of this series for two months has been a **high plateau around ~530 cases/week with ±20 % oscillation**, not a trend. `any_substantial_change` runs **0.52 → 0.57** for cases and **0.54 → 0.54** for deaths. `reacceleration` is 0.08 → 0.10 and `peak_decline` 0.06 → 0.12 for cases.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this document traces here

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths, daily, 2026-05-14 … **2026-10-02** (tail **8 442 / 4 080**). The **only** source of the counts the model runs on. |
| `data/spread-summaries/spread_summary.json` (81 records; report history to INSP SitRep N°141 of 2026-10-02, published 2026-10-03) | INSP daily new confirmed cases with **provincial splits** and **community-post-mortem-swab / intra-CTE death splits** for SitReps N°129–N°141; national daily samples analysed and positivity; affected-health-zone counts; the newly affected **Alimbongo** health zone; province records for Ituri and North Kivu. |
| `data/npi-summaries/npi_summary.json` (182 records) | the **per-province laboratory record** — samples analysed and positives, every day, 19 September – 2 October (the decisive effort-against-yield test); the alert cascade (alerts, verified, validated, investigated, transferred); safe-burial and swab coverage in Ituri. |
| `data/context-summaries/context_summary.json` (271 records) | national and provincial **contact-follow-up rates** 27 September – 2 October; point-of-entry performance and traveller volumes; insecurity and strikes (Nizi suspension 28 Sep, Bunia IPC strike 2 Oct); community resistance in North Kivu; the Africa CDC data-quality caveats; the ERVEBO stock-out in Ituri. |
| `data/pharma-summaries/pharma_summary.json` (116 records) | CTE/CT bed capacity and occupancy by province, 27 September – 2 October; vaccination coverage and gaps; the Mabalako (Mangina) CTE validation. |
| `forecasts/turning_points/2026-09-29_full.csv`, `reasoning/2026-09-29_turning-point-forecast-full.md` | the prior round — used for **verification and as a prior, not copied** (§7). |

**No `prior_forecasts/` mount exists in this repository**; the prior round was read from `forecasts/turning_points/` and `reasoning/` as above.

### 1.2 Reconciliation of the numeric CSV against the INSP SitRep text

Three independent routes, all run against the anchor window (2026-09-26 … 2026-10-02).

*Route 1 — cumulative-case increments vs INSP "new confirmed cases".* CSV daily increments 26 Sep – 2 Oct: 78, 49, 55, 53, 76, 76, 66 → **453**, and 8 442 − 7 989 = **453**. INSP SitReps N°135–N°141 report exactly 78, 49, 55, 53, 76, 76, 66. **0 mismatches on 7 reporting days.**

*Route 2 — cumulative-death increments vs the INSP community-swab + intra-CTE split.* Community post-mortem swab 34, 18, 17, 22, 28, 19, 22 = **160**; intra-CTE 15, 5, 13, 6, 8, 5, 16 = **68**; total **228** = 4 080 − 3 852. **0 mismatches.**

*Route 3 — provincial case splits against the independent per-province laboratory table.* INSP's case splits and INSP's per-province laboratory **positives** agree exactly on every day of the anchor window: Ituri 57+27+36+32+43+49+28 = **272**, North Kivu 17+18+12+17+31+23+33 = **151**, Haut-Uélé **24**, Tshopo **5**, Bas-Uélé **1** — sum **453**. Two separate tables in the same SitRep reconcile to the cumulative series.

*Right-truncation / harmonisation.* No retrospective-harmonisation event falls inside 2026-08-07 … 2026-10-02. The 2026-07-22 dump (**+369 confirmed cases and +236 confirmed deaths in one day**, "integration of the harmonised Ituri and North Kivu provincial databases") remains the only large one. Because INSP has previously added cases retrospectively, the anchor window could still be revised upward; §5.3 prices this.

*A caution flagged, not used.* Africa CDC states that it must **carry values forward** because national components are missing or irreconcilable: the active-health-zone count was absent from SitRep N°136 (27 Sep) and N°140 (1 Oct); the cumulative infected-health-worker total was absent from N°141 (2 Oct); the provincial traveller components did not reconcile with the global total on 27 Sep. None of this touches the two cumulative columns the model uses, but it is direct evidence that the pillar-non-reporting shock in §5.3 is live. The `national_suspected_cases_in_isolation` mis-mapping flagged in the 2026-09-29 round (23–25 Sep carrying samples-analysed values) is also **not used** by any figure here.

### 1.3 Web sources — methods, parameters and public forecast context only; no current-outbreak counts (accessed 2026-10-06)

| source | what is used |
|---|---|
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLOS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | resurgence "cannot be reliably detected without significant delays of the order of the generation time", while suppression "may be ascertained 5–10 times faster". **This round the asymmetry works against the data**: one week of rise off a trough is exactly the regime that generates false resurgence alarms, which is the formal reason S1 and S2 together still carry 0.50 and why `reacceleration` is not pushed higher. |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/rsif/article/17/169/20200447/> | in a conflict-affected DRC Ebola epidemic the incidence path was oscillating/multimodal and models "failed to predict the case resurgence observed in February 2019", under-shooting badly; the resurgence coincided with deteriorating security and attacks on the response. Forecast error in this setting is **asymmetric to the upside** — the direct justification for S4's weight of 0.20. |
| Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/> ; Chowell G *et al.* *An ensemble n-sub-epidemic modeling framework…* PLOS Comput Biol 2022;18(10):e1010602. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010602> | licence to treat the national curve as an aggregate of asynchronous sub-epidemics producing "plateaus, epidemic resurgences and … multiple peaks of different sizes" — the structural basis for S2 (the high-plateau attractor) and for the four-scenario mixture generally. |
| Cuadros D *et al.* / Al Dallal A *et al.* *Relationship of Test Positivity Rates with COVID-19 Epidemic Dynamics.* Int J Environ Res Public Health 2021;18:4655. <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8125747/> ; Johns Hopkins CRC, *Track Testing Trends* <https://coronavirus.jhu.edu/testing/tracker/overview> | positivity read **jointly with testing volume** measures the adequacy of surveillance: when tests scale with true incidence, positivity is flat, so a **rise in positivity on flat-or-falling test volume** indicates genuine transmission growth and not an artifact of testing. The formal basis of §4.1. |
| CDC. *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026.* MMWR 2026;75(22). <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> | **public, population-level forecast context**: a branching-process projection for this pathogen with calibrated median **R₀ = 2.51 (IQI 2.27–2.82)**, in which the effective reproduction number declines in proportion to the share of patients isolated (scenarios at 20 %, 50 %, 70 %, 95 %). Used qualitatively: a slide in **timely isolation coverage is a direct mechanism for R > 1**, which is the mechanism S4 rests on. No figure from it enters the arithmetic. |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371:1481–95. <https://pubmed.ncbi.nlm.nih.gov/25244186/> | serial interval **15.3 ± 9.3 days** → Gamma generation interval, shape 2.7066, rate 0.1769. Used **only** for the R proxy diagnostic. |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a for a Gamma generation interval. |

No web source supplied a current-outbreak number. Nothing operational, clinical or laboratory-procedural was sought, opened or used; the MMWR source was read only for its population-level scenario projections and R₀, and the Lancet study found in the same search was not used.

---

## 2. Framing

### 2.1 Country

**DR Congo only** (`country = DRC`). The country record in `spread_summary.json` is **active**, most recent confirmed case **2026-10-02**, **64 of 167 health zones (38.3 %)** and 246 of 3 104 health areas (7.9 %) across **seven** provinces (Ituri 28/36, North Kivu **17**/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16). Excluded, as in every round since 2026-08-04: **Uganda** (status `ended`, last confirmed case 2026-06-21, outbreak declared over 2026-07-28), **France** and **Germany** (single imported/medevac cases, no local transmission). Other countries enter only through the separate spillover forecast.

**→ 1 country × 2 metrics × 5 events × 4 horizons = 40 rows.**

### 2.2 Anchor

`anchor_date = **2026-10-02**` — the latest date on or before the 2026-10-06 00:00 UTC cutoff on which the DRC series reports cumulative confirmed cases or deaths (it reports both). Verified in the model script as `max(d ≤ cutoff)` over the union of the two columns. It is a **Friday**.

* **anchor (cases) = 8 442 cumulative confirmed cases**
* **anchor (deaths) = 4 080 cumulative confirmed deaths**
* crude CFR 48.3 %; cumulative recoveries 2 213; 846 patients in isolation (SitRep N°141)
* **anchor-window incidence (7 days ending 2026-10-02): 453 confirmed cases, 228 confirmed deaths**

### 2.3 Horizons

The first four Sundays strictly after `forecast_date` 2026-10-06 (a Tuesday), computed in the script:

| horizon | horizon_date | weekday | days_from_anchor | h_eff (weeks) | √h_eff |
|---|---|---|---|---|---|
| +1 | 2026-10-11 | Sunday | **9** | 1.285714 | 1.133893 |
| +2 | 2026-10-18 | Sunday | **16** | 2.285714 | 1.511858 |
| +3 | 2026-10-25 | Sunday | **23** | 3.285714 | 1.812654 |
| +4 | 2026-11-01 | Sunday | **30** | 4.285714 | 2.070197 |

### 2.4 The weekly window convention, and why it changed

The anchor date is a **Friday**, so no complete Sunday–Saturday week ends at the anchor. This round therefore uses **trailing 7-day windows**: the anchor window is the 7 days ending 2026-10-02 and each horizon window is the 7 days ending on that Sunday. A 7-day window contains each weekday exactly once, so both ends of every comparison are weekday-balanced and nothing has to be imputed. Weekly totals are computed from cumulative endpoints, `cum(end) − cum(end−7)`.

**The read does not depend on the convention.** All three defensible ways of asking "did the curve turn up?" agree in sign for both metrics:

| convention | cases | deaths |
|---|---|---|
| A trailing-7 ending the anchor (**used**) | 453 vs 375, ratio 1.2080, log **+0.1890** | 228 vs 176, ratio 1.2955, log **+0.2589** |
| B Sunday–Friday, like-for-like weekdays | 375 vs 317, ratio 1.1830, log **+0.1680** | 179 vs 153, ratio 1.1699, log **+0.1569** |
| C Sunday–Saturday with the Saturday imputed (Sun–Fri share 0.8446 / 0.8427, from the three prior complete weeks) | 444 vs 395, ratio 1.1241, log **+0.1170** | 212 vs 202, ratio 1.0516, log **+0.0503** |

The reference slope actually used for cases (**+0.1145/wk**, §3.2) sits essentially *at* the most conservative of the three.

---

## 3. Reading the dynamics

### 3.1 National weekly series (trailing 7-day windows, from cumulative endpoints)

| window ending | cases | WoW | deaths | WoW | deaths/cases |
|---|---|---|---|---|---|
| 2026-07-17 | 394 | — | 221 | — | 0.561 |
| 2026-07-24 | 808 | 2.051 | 461 | 2.086 | 0.571 |
| 2026-07-31 | 599 | 0.741 | 267 | 0.579 | 0.446 |
| 2026-08-07 | 535 | 0.893 | 295 | 1.105 | 0.551 |
| 2026-08-14 | 634 | 1.185 | 356 | 1.207 | 0.562 |
| 2026-08-21 | 615 | 0.970 | 334 | 0.938 | 0.543 |
| 2026-08-28 | 487 | 0.792 | 256 | 0.766 | 0.526 |
| 2026-09-04 | 577 | 1.185 | 272 | 1.062 | 0.471 |
| 2026-09-11 | 591 | 1.024 | 303 | 1.114 | 0.513 |
| 2026-09-18 | 501 | 0.848 | 239 | 0.789 | 0.477 |
| 2026-09-25 | 375 | 0.749 | 176 | 0.736 | 0.469 |
| **2026-10-02 (anchor)** | **453** | **1.208** | **228** | **1.295** | 0.503 |

The 2026-07-24 window contains the 2026-07-22 retrospective-harmonisation dump and 2026-07-31 is its mechanical rebound; both are excluded from the noise-band estimate (§3.4).

**The daily smoother is the single most important object this round.** The trailing-7 count by end date:

| end | 09-19 | 09-20 | 09-21 | 09-22 | 09-23 | 09-24 | **09-25** | 09-26 | 09-27 | 09-28 | 09-29 | 09-30 | 10-01 | **10-02** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cases | 472 | 475 | 428 | 416 | 415 | 405 | **375** | 395 | 383 | 398 | 404 | 410 | 430 | **453** |
| deaths | 224 | 222 | 214 | 202 | 194 | 194 | **176** | 202 | 192 | 195 | 203 | 219 | 209 | **228** |

The case smoother bottoms on **2026-09-25** and then rises on **seven consecutive days**. (The 09-26 dip-and-jump in the table is the 78-case Mandima day entering the window; the monotone climb from 09-27 onward does not depend on it.)

### 3.2 Growth-rate arithmetic (all produced by the model script)

| quantity | cases | deaths |
|---|---|---|
| last week-over-week log ratio | ln(453/375) = **+0.188966** /wk | ln(228/176) = **+0.258862** /wk |
| 3-week log-linear weekly slope | −0.050357 /wk | −0.023559 /wk |
| 4-week log-linear weekly slope | −0.108745 /wk | −0.115914 /wk |
| 5-week log-linear weekly slope | −0.093879 /wk | −0.089616 /wk |
| **9-week log-linear weekly slope** (the "high plateau" read) | **−0.040956** /wk | **−0.060744** /wk |
| 7-day daily growth rate r | **+0.026995** /day | **+0.036980** /day |
| doubling time (ln 2 / r) | **25.7 days** | **18.7 days** |
| **R proxy (7-day)**, Γ(15.3, 9.3), Wallinga–Lipsitch | **1.469** | **1.672** |
| 14-day daily growth rate r | −0.007194 /day | −0.003366 /day |
| **R proxy (14-day)** | **0.894** | **0.949** |

**Verdict on the state.** The short window says clear growth (R ≈ 1.47 for cases); the two-week window says essentially flat (R ≈ 0.89); the nine-week window says a **high plateau** drifting down about 4 %/week. The honest reading is that the curve **has turned up from a trough within a two-month plateau**, with the strength of the turn genuinely uncertain. That tension is exactly what the scenario mixture encodes, and it is why the reference slope is shrunk rather than taken from the last ratio.

### 3.3 Provincial decomposition — the rise is broad, and North Kivu is expanding

Weekly provincial splits from the INSP daily SitRep case table, each independently reproduced by the per-province laboratory-positives table (§1.2, route 3):

| window | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | total |
|---|---|---|---|---|---|---|
| 2026-09-19 … 09-25 | 223 | 118 | 26 | 4 | 4 | 375 |
| **2026-09-26 … 10-02 (anchor)** | **272** | **151** | **24** | **5** | **1** | **453** |
| change | **+22.0 %** | **+28.0 %** | −7.7 % | — | — | **+20.8 %** |

North Kivu is the fastest-rising component and the one expanding geographically: on 2 October it notified **Alimbongo** as newly affected (4 confirmed cases including 2 deaths), taking the province to **17 of 34** health zones and the country to **64 of 167** — the first new health zone since Dungu on 18 September. Its live zones now run down the Lubero axis (Beni, Butembo, Katwa, Mabalako, Kalunguta, Kayna, Lubero, Musienene, Mutwanga, Oicha, Kyondo, Biena, Masereka). Its case fatality, **59.1 %**, is far above the national 48.3 % — the signature of late detection, not of different virulence.

### 3.4 The decision band — measured, not assumed

`continued_trend` must not be declared or denied by ordinary reporting noise, so the band is the **measured week-over-week log-ratio sd of this series**, estimated on the six most recent **clean** weekly windows **strictly before the anchor window** (so the band cannot be inflated by the move it has to classify), excluding the 22 July dump window and its rebound.

* cases, the six ratios (windows ending 2026-08-21 … 2026-09-25): −0.03043, −0.23336, +0.16958, +0.02397, −0.16521, −0.28968 → **sd = 0.173184**
* deaths, same windows: −0.06379, −0.26596, +0.06062, +0.10793, −0.23727, −0.30598 → **sd = 0.177394**
* conservatism margin **+0.010** (only six clean windows are available), then rounded **up** to the 0.01 grid: **k(cases) = 0.19**, **k(deaths) = 0.19**

Against last round these move 0.17 → **0.19** for cases (wider, because the sharp 13–19 and 20–26 September down-weeks are now inside the clean-window) and 0.20 → **0.19** for deaths (marginally narrower). The widening on the cases side works **against** the direction of this round's update, since a wider band makes `continued_trend` easier and every change regime harder. `band(h) = k·√h_eff` (random-walk scaling).

---

## 4. Confounder assessment — is the turn-up real, or a reporting artifact?

### 4.1 The decisive test: surveillance **effort** against **yield**

`npi_summary.json` publishes, per province per day, positives **and** samples analysed. Anchor window against the previous window (all seven days reported in both):

| province | 09-19 … 09-25 pos/samples | positivity | samples/day | 09-26 … 10-02 pos/samples | positivity | samples/day | reading |
|---|---|---|---|---|---|---|---|
| **Ituri** | 223 / 1 403 | 15.9 % | 200.4 | 272 / 1 395 | **19.5 %** | 199.3 (−0.6 %) | **rise REAL** |
| **North Kivu** | 118 / 1 170 | 10.1 % | 167.1 | 151 / 1 040 | **14.5 %** | 148.6 (**−11.1 %**) | **rise REAL, likely understated** |
| Haut-Uélé | 26 / 109 | 23.9 % | 15.6 | 24 / 117 | 20.5 % | 16.7 (+7.3 %) | genuinely flat-to-down, tiny n |
| **NATIONAL** | **375 / 2 772** | **13.5 %** | **396.0** | **453 / 2 649** | **17.1 %** | **378.4 (−4.4 %)** | **rise REAL** |

Rising cases **and** rising positivity on **falling** testing volume is the one pattern that cannot be produced by testing expansion (Cuadros *et al.* 2021; JHU CRC). It holds nationally and in the two provinces that carry 93.4 % of the anchor window. **This is the single most important input to this round.** Note the direction of the bias: because sampling fell while yield rose, the reported +20.8 % is more likely an **under-statement** than an over-statement of the increase in infections detected.

Daily positivity through the window — 18.5, 18.1, 14.5, 16.2, 16.0, 16.8, **20.4 %** (26 Sep → 2 Oct) — against 9.1 % on 25 September and 12.6 % on 24 September. Africa CDC lists high positivity among its operational risks, i.e. it reads the same number the same way: "testing is reaching only a fraction of the infections occurring".

### 4.2 Artifacts and mechanisms that could *manufacture* the observed up-turn

* **More suspects validated, hence more confirmations.** Validated suspected cases rose from ~300–355/day in the previous window to **514 (1 Oct)** and **405 (2 Oct)**, with investigation at 100 % and verification 99.6 %/99.9 %. A widening case-finding funnel mechanically raises reported confirmations. **But** a wider funnel reaches more marginal suspects and should *lower* positivity; positivity **rose**. The two facts together say the funnel widened *and* the pool got more infected, so this cannot be the whole story — though it may contribute a few points of the +20.8 %.
* **The 26 September Mandima/Ituri spike sits inside the anchor window.** 78 cases and 49 deaths on one day, Ituri notifications +83.9 % day-on-day. Under the trailing-7 convention it is in the numerator and not in the denominator, which inflates the WoW ratio. This is precisely why the growth read was checked against the Sunday–Friday and Sunday–Saturday conventions in §2.4, which exclude it and still give +16.8 % / +11.7 %, and why `g0` is shrunk to +11.5 %.
* **A possible death-side over-shoot.** The anchor window's deaths/cases ratio is 0.503 against 0.469, 0.477, 0.513, 0.471 in the four previous windows — the top of its range but inside it. The lag echo (§5.2) prices a partial reversion.
* **Right-truncation.** INSP publishes same-day cumulative totals, so the anchor window is not materially truncated; but it can still be revised **upward** by harmonisation (§5.3).

### 4.3 Mechanisms that could *manufacture*, or deliver, a further acceleration

* **Contact follow-up collapsing in the accelerating province.** National 73.1 % on 2 October (23 876 of 32 654 contacts), **North Kivu 60.2 % (8 793 of 14 595)**. The series over the preceding week: 75.9 % (27 Sep), 82.0 %, 78.7 %, 80.6 %, 81.3 %, **73.1 %** — volatile and far below the 95 % threshold INSP itself states. The contact pool is simultaneously **growing** (30 159 → 32 654), so the absolute number of unseen contacts is rising fastest of all.
* **Ring and household IPC failing.** 2 October: Ituri rings opened **53.8 %** (21 of 39) — INSP attributes it to missing teams at Komanda, Mangala and Mandima and to **a strike of the teams at Bunia**; North Kivu case households decontaminated **23.3 %** (7 of 30), attributed to community resistance plus want of teams and transport (41.7 % the day before).
* **Isolation coverage, the lever the published scenario projections turn on.** WHO (20 Sep): of validated suspects investigated, only **35.0 % were isolated and transferred within 24 h, down from 50.4 %**, "the widening gap between investigation and timely isolation and referral remaining a critical weakness". The CDC MMWR branching-process projections for this pathogen (R₀ median 2.51) make R scale with isolation coverage — so this slide is a *named, published* mechanism for R > 1. On 2 October ~**103 of North Kivu's 364 hospitalised patients (28 %)** were still managed outside standardised structures, and INSP and Africa CDC both repeat the call to raise North Kivu reception capacity "rapidly". Two confirmed cases reportedly left the Mangobo CTE without authorisation and remained at home (29 Sep).
* **Geographic expansion has resumed.** Alimbongo (2 Oct, first new health zone since 18 Sep); Dungu on the South Sudan border still active; INSP's key messages on every day of the window repeat the calls for cross-border surveillance with South Sudan and for preparedness in the **Fluvial Corridor** provinces, "notably Sud Ubangi".
* **Insecurity and industrial action against the response.** IPC and safe-burial activities **suspended at Nizi (Ituri) on 28 September** for insecurity; strike action at Bunia (2 Oct) and earlier at Nia-Nia points of control; North Kivu's security pillar escorting burial and IPC teams daily; refusals of decontamination and contact listing at Butembo, Katwa, Biena and Lubero.
* **Mobility.** 251 000 – 275 000 travellers/day through the monitored crossings, with documented inter-provincial movement of suspected cases (Musienene → Mambasa on 29 Sep, Beni → Mambasa on 30 Sep) and of **corpses** (Mandima → Foner Mambasa 30 Sep; a body intercepted at Dele 1 Oct). Point-of-entry transfers failed on both 1 and 2 October because validated suspects refused or chose care elsewhere.
* **Community deaths are a rising share of detections.** 160 of 453 confirmations in the anchor window (**35.3 %**) were community deaths confirmed by post-mortem swab, against roughly 107 of 375 (~28.5 %) in the previous window (the 19 Sep split is not published). A case first detected at death was never detected alive; a rising share means detection is happening later.
* **The harmonisation mechanism is live.** Ituri's own table on 2 October still carries **493 confirmed deaths unallocated by health zone**; Africa CDC's health-worker indicator stepped **+26 in one reporting day** (24 Sep) and **+12 over two** (1 Oct). One 22 July-scale dump inside the window would register as `reacceleration` with no epidemiological content.

### 4.4 Mechanisms pointing the other way — why `continued_trend` is only narrowly modal

* **The two-month plateau.** The nine windows ending 2026-08-07 … 2026-10-02 are 535, 634, 615, 487, 577, 591, 501, 375, **453** — mean **529.8**, range 375–634, log-linear slope **−0.041/wk**. Both the 375 and the 453 sit comfortably inside that envelope. On this view nothing has happened except an oscillation, and the natural next move is back toward ~530 — which the classifier reads as `plateau`, not as sustained growth.
* **Response capacity is expanding, not collapsing.** 26 active laboratories with stated capacity above 4 700 samples/day (WHO, 20 Sep); bed occupancy comfortable on 2 October (Ituri 37.2 %, North Kivu 63.0 %, Haut-Uélé 53.6 %, Tshopo 45.2 %); construction continuing at Buta (Bas-Uélé) and Gwaka (Sud Ubangi), and the Mabalako CTE at Mangina validated by the local security council on 2 October.
* **Throughput is strong.** Cumulative recoveries reached **2 213**, with 31 declared cured on 2 October alone and 20 on 1 October; the isolation census is roughly stable (817 → 851 → 842 → 869 → 846).
* **The alert cascade's front end is working.** Verification 99.6 % and 99.9 % and **100 % of validated suspects investigated within 24 h** on 1 and 2 October. The failure is downstream, at isolation and contact follow-up — which is what the scenarios discriminate on.
* **Two components are quiescent.** Haut-Uélé 26 → 24 weekly on slightly *more* sampling; Tshopo described by INSP on both 1 and 2 October as in "a lull" relative to the previous 72 hours; Sud Ubangi notified nothing in the window; Bas-Uélé one case.
* **Detection asymmetry.** Parag & Donnelly 2022: resurgence cannot be reliably resolved inside roughly one generation time (~15 days here), so a single week of rise off a trough is precisely the regime that produces false alarms. This is the formal reason S1 and S2 retain 0.50 of the weight despite the corroborating positivity signal.

### 4.5 Intervention effects the evidence supports inside the four-week window

* **No pharmaceutical lever, unchanged.** WHO SAGE (19 Aug 2026 review) holds the evidence insufficient for programmatic ERVEBO against Bundibugyo virus disease and human efficacy unknown; doses are committed to a trial, an observational study and frontline-worker vaccination. Coverage is tiny and fragile — Bas-Uélé at **1 147 people, 8.7 % of a 13 202 target**, with non-operational ultra-cold-chain units, no validated micro-plan and no vaccination funds; Ituri's frontline target still "to be redefined" and a **temporary ERVEBO stock-out halting vaccination there on 30 September**, with no vaccination figure published for 1 or 2 October. **Nothing here can bend a national curve inside four weeks**, in either direction.
* **The levers that could bend it are non-pharmaceutical and are currently slipping**: timely isolation (35 %), contact follow-up (73 %, NK 60 %), ring IPC (Ituri 54 %), household decontamination (NK 23 %), safe-burial swabbing (10–27 Ituri bodies unswabbed per day). Bed capacity is the one input that has improved and is not currently binding.
* **The realistic upside intervention inside the window** is the North Kivu reception-capacity expansion that INSP and Africa CDC have requested every day of the window, plus the Mangina CTE. If it lands quickly it removes the mechanism driving North Kivu; that possibility is carried in S1/S2.

**Net.** The up-forces are now **both corroborated and mechanistically specific**: a seven-day rise confirmed by rising positivity on falling test volume, concentrated in the two provinces that are 93 % of the caseload, with contact follow-up, timely isolation, ring IPC and household decontamination all failing in those same provinces, and geographic expansion resumed. The down-forces are **structural rather than immediate**: a two-month plateau that has swallowed every excursion so far, expanding laboratory and bed capacity, strong recovery throughput, two quiescent provinces, and a formal statistical reason not to trust one week of rise. That balance is what produces a narrowly modal `continued_trend` with the change mass concentrated in `plateau`.

---

## 5. How the probabilities are formed

All of this is in `reasoning/code/2026-10-06_turning_point_model.py`; every constant below is a named parameter there with its evidence in the comment. The model is **closed form** (Gaussian mixture, `math.erf`), so there is no simulation seed and the numbers are exactly reproducible.

### 5.1 The quantity classified, and the classifier

**Δ(h) = ln( weekly new count in the 7 days ending `horizon_date` / weekly new count in the 7 days ending `anchor_date` )** — the **net** change at the endpoint versus now. A path that rises then falls back, or falls then rises, nets out automatically, and nothing is forced to be monotone in h. Anchor windows: **453** cases, **228** deaths.

With `ref(h) = g₀·h_eff` ("the current regime persists") and `band(h) = k·√h_eff`:

* **`peak_decline`** ⇔ Δ < **min(ref, 0) − band**
* **`reacceleration`** ⇔ Δ > **max(ref, 0) + band**
* the interval between lies between two hypotheses — "tracking ref" and "levelled off at zero" — and is assigned to the **nearer centre**, i.e. split at **Δ = ref/2**: the side nearer `ref` is **`continued_trend`**, the side nearer 0 is **`plateau`**.

This is exhaustive and mutually exclusive by construction, so the four sum to 1 identically and `any_substantial_change` is the sum of the last three.

**Why the classifier had to be generalised.** The 2026-09-29 round used `peak_decline ⇔ Δ < ref − band`, `reacceleration ⇔ Δ > band`, which is the **g₀ < 0 case** of the rule above. With g₀ now **positive**, that rule would have made `plateau` run from ref/2 (> 0) up to +band — i.e. it would have described *growth* rather than levelling off — and would have required `peak_decline` to beat a *rising* reference. The `min`/`max` form keeps the epidemiological meaning of every label at either sign and **reduces exactly to the prior round's rule when g₀ < 0**. This is the only structural change to the model, and it is forced by the data, not chosen.

### 5.2 Reference slopes g₀, and the deaths coupling

**Judgement call 1 — the shrinkage rule is carried unchanged from the prior round and deliberately *not* re-tuned now that it points the other way.** `g₀` is the most recent week-over-week log ratio shrunk 25 % toward the 4-week log-linear weekly slope: the last ratio alone over-fits one observation, the 4-week slope straddles the turning point. This round the two disagree in *sign*, so the rule acts as a genuine prior-versus-data compromise:

* **cases:** g₀ = 0.75·(+0.188966) + 0.25·(−0.108745) = **+0.114538/wk** → weekly ratio **1.1214** (+12.1 %/week)

**Judgement call 2 — the deaths reference is a 50/50 blend** of its own estimate and the cases estimate, because the two series are mechanically coupled: the weekly deaths/cases ratio over the last five windows is 0.471, 0.513, 0.477, 0.469, 0.503, with **sd of its log = 0.0405**. The deaths own-series ratio is the noisier of the two and is distorted by single large days (49 deaths on 26 Sep, 38 on 2 Oct).

* deaths, own: 0.75·(+0.258862) + 0.25·(−0.115914) = +0.165168/wk
* **deaths:** g₀ = 0.5·(+0.165168) + 0.5·(+0.114538) = **+0.139853/wk** → weekly ratio **1.1501**

**Judgement call 3 — the deaths lag echo**, same formula as the prior round with the inputs updated and the **sign reversed by the data**: `echo = lag_share × (Δ_cases − Δ_deaths)` over the anchor window. Confirmed deaths arrive through two channels: community post-mortem-swab confirmations (case and death in the same event, no lag) and intra-CTE deaths (the lagging channel). In the anchor window 160 of 228 confirmed deaths (70.2 %) were community swabs and **68 (29.8 %) intra-CTE**, so

> echo = 0.298 × (+0.188966 − 0.258862) = **−0.020829**

added to every deaths scenario mean. Deaths rose *more* than cases this week, so the lagging channel owes a partial reversion back toward the case trajectory. (Last round the echo was also negative, for the opposite reason: cases had fallen faster than deaths.)

**Judgement call 3b — the deaths scenario rate offset.** The scenario rate paths in §5.3 are written in absolute weekly log-rates calibrated to the **case** series. For deaths they are shifted by `g₀(deaths) − g₀(cases) = +0.025315/wk` so that each scenario sits the same distance from its own metric's reference. Without the shift, the deaths distribution would sit systematically below a steeper deaths reference and lose `continued_trend` mass for a bookkeeping reason rather than a substantive one. Given the tight coupling, the regime *shape* is shared; what legitimately differs between the metrics is the reference level, the observation noise, the measured band and the lag echo. (This is a change from the prior round, which used identical absolute rates for both metrics; without it, deaths' `plateau` at +1 would read 0.44 against `continued_trend` 0.42, an artefact of the mismatch rather than of the epidemiology.)

### 5.3 The four scenarios

Each is a piecewise-constant weekly log growth rate for weeks 1–4 after the anchor (week 5 repeats week 4, needed because h_eff runs to 4.286).

| scenario | weekly rates (wk 1→4) | weight | `s` per √week | the evidence it encodes |
|---|---|---|---|---|
| **S1 rebound transient, decline resumes** | −0.05, −0.12, −0.15, −0.15 | **0.17** | 0.11 | the curve is still net **down** over two weekly steps (453 vs 501, −9.6 %) and the 4-week slope is −0.109/wk; 26 laboratories with >4 700 samples/day capacity; bed occupancy comfortable in every province; recoveries 2 213 with 31 on 2 Oct; verification 99.9 % and 100 % of validated suspects investigated within 24 h; Haut-Uélé and Tshopo quiescent; **Parag & Donnelly 2022** — one week of rise off a trough is the classic false alarm |
| **S2 growth decelerates to the high plateau** | +0.08, +0.03, 0.00, −0.02 | **0.33** | 0.10 | the nine windows ending 2026-08-07 … 10-02 (535, 634, 615, 487, 577, 591, 501, 375, 453) are a **high plateau**, mean 529.8, 9-week slope only −0.041/wk; both the 375 and the 453 sit inside it; **Chowell 2019/2022** — an aggregate of asynchronous sub-epidemics with uneven control flattens rather than resolving to a clean trend, which is exactly the current split (Ituri and NK rising, Haut-Uélé and Tshopo flat) |
| **S3 current growth persists** | +0.11 constant | **0.30** | 0.09 | seven consecutive rising days in the trailing-7 smoother; national positivity 13.5 → 17.1 % on samples/day **down** 4.4 %; Ituri positives +22.0 % on flat sampling, North Kivu positives +28.0 % on sampling down 11.1 %; those two provinces are 93.4 % of the window |
| **S4 sustained re-acceleration** | +0.14, +0.20, +0.22, +0.22 | **0.20** | 0.13 | contact follow-up 73.1 % national and **60.2 % in North Kivu** on a *growing* contact pool; NK household decontamination 23.3 %; Ituri rings 53.8 % with a Bunia strike; timely isolation 50.4 → 35.0 % against **CDC MMWR** projections in which R scales with isolation coverage at R₀ 2.51; Alimbongo newly affected and the Lubero axis live; 28 % of NK inpatients outside standardised structures; Nizi IPC/burial suspended for insecurity; ~268 000 travellers/day and documented inter-provincial movement of cases and corpses; **Roosa *et al.* 2020** — models in this exact setting under-predicted resurgence |

**The weights are the round's principal judgement.** S1+S2 = **0.50** ("the renewed growth does not persist"), S3+S4 = **0.50** ("it persists or strengthens"). `s` is the per-√week sd of accumulated rate uncertainty *within* a scenario (random walk: variance linear in h); S4 is widest because an accelerating multifocal epidemic is intrinsically more variable, S1 next because a reversal path is uncertain.

**Observation noise.** The anchor window is **observed**, so only the horizon window's noise is forecast uncertainty: `SIGMA_OBS` = **0.10** (cases), **0.13** (deaths). Deaths are noisier because 70.2 % of confirmed deaths are community post-mortem-swab events and swab coverage is itself unstable — 10 to 27 Ituri bodies unswabbed per day at the turn of the month, a swab defeated by community resistance at Katwa.

**Reporting-artifact shocks**, priced as Bernoulli events whose hazard accumulates over the window:

| shock | per-week hazard | log effect | evidence |
|---|---|---|---|
| retrospective harmonisation dump | 0.05 | **+0.22** | the 2026-07-22 dump (+369 cases / +236 deaths in one day); 493 Ituri confirmed deaths still unallocated by health zone on 2 Oct; Africa CDC's health-worker indicator stepping +26 in one day and +12 over two |
| pillar non-reporting / surveillance interruption | **0.08** (raised from 0.07) | **−0.13** | Africa CDC carrying values forward for indicators missing from SitReps N°136, N°140, N°141; traveller components irreconcilable 27 Sep; four provinces transmitting no point-of-entry report; PoE reporting completeness 93.9 % (North Kivu 81.0 %) on 2 Oct; samples analysed falling to 323 on 2 Oct; the Bunia IPC strike and the Nizi suspension |

Accumulated moments: mean +0.00083 / +0.00178 / +0.00297 / +0.00435 and variance 0.00444 / 0.00719 / 0.00942 / 0.01122 at +1…+4 (sd contribution 0.067 → 0.106). The two effects nearly cancel in the mean, so the artifacts act almost entirely by **widening** the distribution — the honest effect of a mechanism that can push the reported curve either way.

So for scenario k at horizon h:

> **μ_k(h) = ∫₀^h rate_k (+ deaths offset) + artifact mean (+ deaths lag echo)**, **σ_k(h) = √( SIGMA_OBS² + s_k²·h_eff + artifact variance )**

### 5.4 Resulting boundaries, in log and in counts

| metric | h | ref | band | b_peak | b_mid (=ref/2) | b_reac | `peak_decline` | `plateau` | `continued_trend` | `reacceleration` |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | +1 | 0.1473 | 0.2154 | −0.2154 | 0.0736 | 0.3627 | < 365 | 365–488 | 488–651 | > 651 |
| cases | +2 | 0.2618 | 0.2873 | −0.2873 | 0.1309 | 0.5491 | < 340 | 340–516 | 516–784 | > 784 |
| cases | +3 | 0.3763 | 0.3444 | −0.3444 | 0.1882 | 0.7207 | < 321 | 321–547 | 547–931 | > 931 |
| cases | +4 | 0.4909 | 0.3933 | −0.3933 | 0.2454 | 0.8842 | < 306 | 306–579 | 579–1 097 | > 1 097 |
| deaths | +1 | 0.1798 | 0.2154 | −0.2154 | 0.0899 | 0.3953 | < 184 | 184–249 | 249–339 | > 339 |
| deaths | +2 | 0.3197 | 0.2873 | −0.2873 | 0.1598 | 0.6069 | < 171 | 171–268 | 268–418 | > 418 |
| deaths | +3 | 0.4595 | 0.3444 | −0.3444 | 0.2298 | 0.8039 | < 162 | 162–287 | 287–509 | > 509 |
| deaths | +4 | 0.5994 | 0.3933 | −0.3933 | 0.2997 | 0.9927 | < 154 | 154–308 | 308–615 | > 615 |

*(Counts are the weekly windows implied by the log boundaries applied to the anchor windows of 453 and 228.)*

**Read these count bands before reading the probabilities.** At +4 `continued_trend` means **579–1 097 confirmed cases in the week ending 2026-11-01** — against a 2026 peak of **656** in any trailing week not inflated by the 22 July harmonisation dump (the 7 days ending 2026-08-17: 5 105 − 4 449), and 887 in the worst trailing week that contains it (7 days ending 2026-07-27: 3 360 − 2 473). `continued_trend` is therefore the *most severe* of the four labels at the long horizons, not a reassuring one. Conversely `plateau` at +4 spans 306–579, i.e. anything from a 32 % fall to a 28 % rise: it should be read as **"the current climb has substantially stalled relative to its current pace"**, not as "the curve is exactly flat". That width is the price of a classifier that has to share confounded mass honestly rather than dumping it into `continued_trend`.

### 5.5 Worked example — cases, +1, so every CSV value can be traced

Boundaries −0.2154 / +0.0736 / +0.3627. Artifact mean +0.00083, artifact variance 0.00444.

| scenario | μ = ∫rate + artifact | σ = √(0.10² + s²·1.285714 + 0.00444) | P(peak) | P(trend) | P(plateau) | P(reac) |
|---|---|---|---|---|---|---|
| S1 (w 0.17) | −0.05 − 0.12(0.2857) + 0.0008 = **−0.0835** | 0.1732 | 0.2230 | 0.1772 | 0.5948 | 0.0050 |
| S2 (w 0.33) | +0.08 + 0.03(0.2857) + 0.0008 = **+0.0894** | 0.1652 | 0.0325 | 0.4890 | 0.4295 | 0.0490 |
| S3 (w 0.30) | +0.11(1.2857) + 0.0008 = **+0.1423** | 0.1576 | 0.0116 | 0.5873 | 0.3200 | 0.0810 |
| S4 (w 0.20) | +0.14 + 0.20(0.2857) + 0.0008 = **+0.1980** | 0.1902 | 0.0149 | 0.5502 | 0.2418 | 0.1932 |

P(peak_decline) = 0.17(0.2230) + 0.33(0.0325) + 0.30(0.0116) + 0.20(0.0149) = 0.03791 + 0.01073 + 0.00348 + 0.00298 = **0.0551**
P(continued_trend) = 0.17(0.1772) + 0.33(0.4890) + 0.30(0.5873) + 0.20(0.5502) = 0.03012 + 0.16137 + 0.17619 + 0.11004 = **0.4777**
P(plateau) = 0.17(0.5948) + 0.33(0.4295) + 0.30(0.3200) + 0.20(0.2418) = 0.10112 + 0.14174 + 0.09600 + 0.04836 = **0.3872**
P(reacceleration) = 0.17(0.0050) + 0.33(0.0490) + 0.30(0.0810) + 0.20(0.1932) = 0.00085 + 0.01617 + 0.02430 + 0.03864 = **0.0800**

**Coherence repair.** Rounding to 2 dp gives 0.48 / 0.39 / 0.06 / 0.08, which sums to 1.01. The residual −0.01 is taken off the **largest** of the three change regimes (plateau 0.39 → **0.38**), and `continued_trend` is then set to exactly `1 − (0.38 + 0.06 + 0.08) = **0.48**`. Both identities then hold exactly, which the script asserts before writing.

---

## 6. The numbers, and the balance of forces behind each

| metric | h (date) | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-10-11) | **0.48** | 0.52 | 0.38 | 0.06 | 0.08 |
| cases | +2 (2026-10-18) | **0.48** | 0.52 | 0.37 | 0.07 | 0.08 |
| cases | +3 (2026-10-25) | **0.46** | 0.54 | 0.35 | 0.10 | 0.09 |
| cases | +4 (2026-11-01) | **0.43** | 0.57 | 0.35 | 0.12 | 0.10 |
| deaths | +1 (2026-10-11) | **0.46** | 0.54 | 0.40 | 0.06 | 0.08 |
| deaths | +2 (2026-10-18) | **0.49** | 0.51 | 0.37 | 0.06 | 0.08 |
| deaths | +3 (2026-10-25) | **0.48** | 0.52 | 0.35 | 0.08 | 0.09 |
| deaths | +4 (2026-11-01) | **0.46** | 0.54 | 0.34 | 0.10 | 0.10 |

### 6.1 Cases

**+1 (0.48 / 0.52).** Nine days, a bit over one weekly step. The renewed growth simply persisting is the single most likely outcome, and it is the one supported by the effort-against-yield reading. But it is only barely modal, because `plateau` (0.38) captures the series' two-month habit: a week ending 2026-10-11 anywhere between **365 and 488** cases is a stall, and 453 — exactly today — is inside that interval. `peak_decline` (0.06) needs fewer than 365 cases in nine days, which only S1 delivers with any probability. `reacceleration` (0.08) needs more than **651** cases — above every week of this outbreak except the 22 July dump week — within nine days; Parag & Donnelly's asymmetry is the formal reason an acceleration beyond the current one cannot be resolved that fast.

**+2 to +4 (change 0.52 → 0.57).** The mass leaving `continued_trend` splits between `plateau`, which stays close to 0.35, and `peak_decline`, which doubles from 0.06 to 0.12. That shape is deliberate and it is the forecast's central claim: **the most likely way this curve changes shape is that the climb stalls back into the plateau it has occupied since early August**, and the second most likely is that the response's requested North Kivu capacity expansion plus Ituri's comfortable bed position turn it over. `continued_trend` falls only slowly (0.48 → 0.43) because an epidemic that is expanding geographically with contact follow-up at 73 % and timely isolation at 35 % has a straightforward mechanism to keep growing.

**`peak_decline` 0.06 → 0.12.** Under a positive reference this is now a genuine turn-down, and it is reachable: at +4 it needs fewer than **306** cases a week, and the series was at **375** only two weeks ago. It is held down by the absence of any pharmaceutical lever, by 64 affected health zones across seven provinces, and by the fact that the deteriorating indicators are all in the two provinces that dominate the count.

**`reacceleration` 0.08 → 0.10, up from 0.03 → 0.10 last round but measuring a *harder* event.** Note the subtlety: because `ref` is now positive, the reacceleration threshold has moved far to the right (>651 cases at +1, >1 097 at +4), so the *same* probability now describes a much more extreme outcome. The mechanisms are named in S4 and are live every day of the anchor window; Roosa *et al.* 2020 is the explicit reminder that models in exactly this setting have under-predicted resurgence before.

### 6.2 Deaths

Change probabilities are 0.54, 0.51, 0.52, 0.54 against the cases' 0.52, 0.52, 0.54, 0.57 — at or **below** the cases values at +2, +3 and +4, and marginally **above** at +1. The +1 inversion is not an error: the deaths series carries more observation noise (`SIGMA_OBS` 0.13 vs 0.10) on the same measured band, so at the shortest horizon — where observation noise dominates and the signal has had least time to accumulate — it is genuinely more likely to land outside the continuation corridor. The brief is explicit that regimes are defined on the *reported* series, and a noisier reported series really is more likely to change apparent regime. The constraint "deaths cannot change regime before cases" was checked, not imposed, and it holds at every horizon from +2 onward.

**`plateau` 0.40 → 0.34** is the leading change mode throughout, for a specific mechanism as well as for the shared plateau argument: with **70.2 %** of confirmed deaths detected *by* post-mortem swab, the death curve tracks swab coverage as much as mortality, and swab coverage is failing daily — 10 to 27 Ituri bodies unswabbed per day at the turn of the month for want of inputs, teams and transport at Mandima, Kilo, Nia-Nia, Damas and Fataki, with resistance at Bambu, Rwampara, Mangala and Fataki and a swab defeated at Katwa. That is a direct mechanism for the death curve to stop rising without mortality having changed.

**`peak_decline` 0.06 → 0.10** is slightly below the cases values at +3 and +4, pulled up at the short end by the lag echo (−0.0208): the anchor window's deaths rose 7.0 log points more than its cases, and 29.8 % of deaths arrive through the lagging treatment-centre channel, so a partial reversion is owed. **`reacceleration` 0.08 → 0.10** tracks cases; at +4 it would take more than **615** confirmed deaths in a week, against 228 now and a peak of **367** in any trailing week not inflated by the 22 July dump (the 7 days ending 2026-08-16: 2 378 − 2 011).

### 6.3 Sensitivity — what could move these numbers, and what cannot

**Reference slope g₀ (cases), the classifier re-run across the whole defensible range:**

| g₀ /wk | source | continued_trend +1…+4 | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| −0.1087 | 4-week log-linear slope | 0.18 0.15 0.15 0.16 | 0.54→0.41 | 0.01→0.02 | 0.27→0.41 |
| −0.0504 | 3-week log-linear slope | 0.22 0.18 0.18 0.17 | 0.48→0.35 | 0.03→0.06 | 0.27→0.42 |
| −0.0410 | 9-week slope ("this is a plateau") | 0.22 0.19 0.18 0.17 | 0.48→0.34 | 0.03→0.07 | 0.27→0.42 |
| **+0.1145** | **USED (0.75·WoW + 0.25·4wk)** | **0.48 0.48 0.46 0.43** | **0.38→0.35** | **0.06→0.12** | **0.08→0.10** |
| +0.1890 | last week-over-week ratio only | 0.43 0.41 0.39 0.38 | 0.48→0.48 | 0.06→0.12 | 0.03→0.02 |

**This is the round's single largest source of sensitivity and it must be stated plainly.** The sign of g₀ is a *regime call*, not a parameter tweak: if one insists the series is still in the declining or plateau regime it was in before 25 September, then `reacceleration` jumps to 0.27–0.42, because the observed +20.8 % would then be a substantial upward change rather than the status quo. The forecast asserts that the turn-up has already happened and is therefore the *current trend* — on the strength of seven consecutive rising days, rising positivity on falling test volume in both dominant provinces, and agreement across all three weekly conventions (§2.4). A reader who rejects that assertion should read the top three rows. Note that `peak_decline` is also informative here: it is 0.01–0.07 under a declining reference (where it would mean steepening an existing decline) and 0.06–0.12 under the used reference (where it means a genuine turn-down) — the label is doing different work in the two readings.

**Scenario weights (cases):**

| weights S1/S2/S3/S4 | continued_trend +1…+4 | plateau | peak_decline | reacceleration |
|---|---|---|---|---|
| 0.30/0.35/0.22/0.13 "the uptick is noise" | 0.43 0.40 0.37 0.34 | 0.43→0.38 | 0.08→0.21 | 0.06→0.07 |
| 0.22/0.34/0.26/0.18 "uptick less credible" | 0.46 0.45 0.42 0.39 | 0.40→0.36 | 0.07→0.16 | 0.07→0.09 |
| **0.17/0.33/0.30/0.20 USED** | **0.48 0.48 0.46 0.43** | **0.38→0.35** | **0.06→0.12** | **0.08→0.10** |
| 0.12/0.28/0.34/0.26 "uptick more credible" | 0.50 0.52 0.51 0.48 | 0.37→0.30 | 0.04→0.09 | 0.09→0.13 |
| 0.08/0.22/0.36/0.34 "resurgence tilt" | 0.52 0.55 0.55 0.52 | 0.34→0.25 | 0.03→0.06 | 0.11→0.17 |

**Band width k (cases):** k = 0.15 → 0.23 moves `continued_trend` only from 0.44→0.40 to 0.51→0.46 and `reacceleration` from 0.12→0.14 to 0.05→0.08. The measured value 0.19 sits in the middle; the conclusion is not an artifact of the band.

**Three robust findings.** First, `continued_trend` is the modal regime at every horizon in every weight variant, and `plateau` is the leading change mode in all but the most resurgence-tilted. Second, `plateau` is remarkably stable across the weight range (0.25–0.43) — the two-month attractor asserts itself whatever one believes about this week. Third, the plateau/peak_decline split is what the scenario weights actually trade: more weight on "the uptick is noise" converts `plateau` into `peak_decline`, not into `reacceleration`.

---

## 7. Verification of the previous round — the prior round's modal call missed

The prior round (`forecasts/turning_points/2026-09-29_full.csv`, anchor 2026-09-26, Sunday–Saturday anchor week 395 cases / 202 deaths) set its **+1 horizon at 2026-10-04**, i.e. the week 2026-09-28 … 2026-10-04. The series ends 2026-10-02, so **five of its seven days are observed** and the comparison is completed, explicitly and conservatively, by scaling with the Monday–Friday share of a full week measured on the three complete weeks before the prior anchor.

| metric | observed 09-28 … 10-02 | same 5 weekdays a week earlier | Mon–Fri share | projected +1 window | Δ = ln(obs/anchor) | prior ref ± band | classified | prior probability |
|---|---|---|---|---|---|---|---|---|
| cases | **326** | 256 (ratio **1.273**) | 0.7215 | **452** | **+0.1345** | −0.1897 ± 0.1817 | **`plateau`** | **0.32** |
| deaths | **156** | 120 (ratio **1.300**) | 0.7052 | **221** | **+0.0908** | −0.1548 ± 0.2138 | **`plateau`** | **0.26** |

**The prior round's modal call (`continued_trend`, 0.54 for both metrics) did not verify for either metric; the realised regime was `plateau` for both**, to which it had assigned 0.32 and 0.26. The realised Δ was *positive* in both cases, against a reference of −0.19 and −0.15 — the decline did not merely stall, it reversed, and the reversal was already five days old at the prior round's own anchor-plus-two. Going further back, the 2026-09-22 round's upside tilt (`reacceleration` 0.24 at its +2, which was also 2026-10-04) was directionally closer to what happened than the 09-29 round's correction of it, although its own modal call also landed on `plateau` rather than `continued_trend`.

**What I changed as a result.**

1. **The prior round's central mechanism was over-extended.** It read two consecutive down-weeks plus a clean effort-against-yield test as a genuine moderate decline and gave `continued_trend` 0.54 falling to 0.42. The same effort-against-yield test, run one week later, **reverses**: positivity up 3.6 points on fewer samples. The test was right to be trusted; what was wrong was projecting a two-point trend forward. **I have therefore cut the weight on "the current direction persists" from 0.60 to 0.50** and moved it into the plateau attractor.
2. **The high-plateau attractor is now the largest single scenario (S2, 0.33).** Over three consecutive rounds the *realised* regime has been `plateau` more often than the modal call, in both directions — which is itself evidence that the series' dominant mode is oscillation around ~530 cases/week, not a trend. §3.1 and §5.3 make that explicit with the nine-week slope of −0.041/wk.
3. **The classifier was generalised to a positive reference** (§5.1). This was forced, not chosen, and it reduces exactly to the prior rule when g₀ < 0.
4. **The deaths scenario offset was added** (§5.2, judgement call 3b) so that the two metrics' probabilities differ only through features that are genuinely metric-specific. Without it the deaths numbers would have carried a bookkeeping artefact.
5. **The shrinkage rule for g₀ was deliberately NOT re-tuned** even though it now pulls against the data. Re-tuning a rule in the round where it becomes inconvenient is how a forecast drifts; instead the whole range is shown in §6.3 and the reader can see exactly what the choice buys.
6. **The band was re-estimated, not carried**: k went 0.17 → **0.19** for cases and 0.20 → **0.19** for deaths, because the sharp 13–19 and 20–26 September down-weeks are now inside the clean-window. The widening on the cases side again works **against** the direction of this round's update, since a wider band makes every change regime harder to declare.
7. **The pillar-non-reporting hazard was raised 0.07 → 0.08** on the explicit Africa CDC statements that it is carrying values forward for missing national indicators on three separate days of the window.

---

## 8. Leading indicators to watch (they would move this forecast fastest)

1. **The trailing-7 case count on 3–11 October.** It bottomed at 375 on 25 September and reached 453 on 2 October. Above ~490 by 11 October confirms `continued_trend`; back below ~400 makes `plateau` or `peak_decline` modal and would retire most of S3 and S4.
2. **National positivity against samples analysed per day.** 17.1 % on 378/day is what makes this round's read possible. Positivity back below ~12 % on ≥400 samples/day would strongly favour `plateau`/`peak_decline`; positivity above ~22 % on *fewer* samples would mean the reported curve is understating a faster rise and would push toward `reacceleration`.
3. **North Kivu contact follow-up.** 60.2 % on 2 October on a pool of 14 595 contacts is the worst single indicator in the dataset and sits in the fastest-rising province. Recovery above ~85 % would make a stall credible within the window; a further slide below ~50 % would make `reacceleration` the leading change mode.
4. **Timely isolation within 24 hours.** 50.4 % → 35.0 % in WHO's last published cascade. This is the variable the published CDC scenario projections turn on; a recovery toward 70 % is the only lever in the dataset capable of producing `peak_decline` inside four weeks.
5. **New health zones, especially in North Kivu.** Alimbongo on 2 October ended a two-week pause at 63 zones. Two or three more down the Lubero/Butembo axis, or onward transmission at Dungu or a third Sud Ubangi case, would add components and directly raise `reacceleration`.
6. **North Kivu reception capacity and the Mangina CTE.** INSP and Africa CDC have asked daily for NK capacity to be raised "rapidly"; 28 % of its inpatients are still outside standardised structures. Delivery would be the clearest single argument for S1/S2.
7. **Ituri ring opening and the Bunia strike.** 53.8 % on 2 October, attributed partly to industrial action in the provincial capital. Payment disputes have repeatedly disabled points of control and decontamination teams since August; a widening strike would be a fast route to S4.
8. **Post-mortem swab coverage — deaths specifically.** 70.2 % of confirmed deaths are swab events and 10–27 Ituri bodies go unswabbed daily. Continued failures would flatten the death curve independently of mortality and push deaths toward `plateau` for the wrong reason.
9. **Any retrospective harmonisation.** One 22 July-scale dump inside the window registers as `reacceleration` with no epidemiological content at all; 493 Ituri confirmed deaths are still unallocated by health zone.
10. **Uganda (excluded).** A single confirmed case would re-open a formally closed chain and Uganda would re-enter this forecast with its own 40 rows.

---

## 9. Key uncertainties

* **One week is one week.** The entire regime call rests on a seven-day climb in a smoother plus one weekly ratio. Parag & Donnelly's result is that this is precisely the horizon at which resurgence cannot be reliably distinguished from noise. The corroborating positivity signal is strong but is not an independent epidemic; it is a second reading of the same surveillance system.
* **The sign of g₀ is the whole forecast.** §6.3 shows that if the series is judged to still be in its previous regime, `reacceleration` goes from 0.08–0.10 to 0.27–0.42. Nothing else in the model moves the answer as much.
* **The anchor window straddles the 26 September Mandima spike.** 78 cases and 49 deaths on one day sit in the numerator of the headline ratio and not in the denominator. The three-convention check in §2.4 is the defence, and it leaves the sign untouched, but it does mean the +20.8 % is the most favourable of the three framings for the growth reading.
* **A widening case-finding funnel contributes something.** Validated suspects rose from ~320/day to ~400–510/day. Positivity rising at the same time argues the contribution is small, but it is not zero, and the model has no way to separate the two.
* **`plateau` is a wide label at long horizons.** At +4 it spans 306–579 cases a week. It means "the climb has substantially stalled", not "flat".
* **Deaths are measured through a failing channel.** 70 % of confirmed deaths are community post-mortem swabs and swab coverage is visibly constrained by inputs, teams, transport and refusals. The death series can change apparent regime through swab coverage alone, which is why its observation noise is set 30 % higher than the cases' and why `plateau` leads its change mass at every horizon.
* **Haut-Uélé and Tshopo are small and could flip.** Together 29 of 453 cases. They are quiescent now; a Dungu or Isiro cluster would not change the national sign by itself but would add a component and widen the distribution.
