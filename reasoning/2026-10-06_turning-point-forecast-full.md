# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak, DR Congo

**forecast_date 2026-10-06 (Tuesday) · information cutoff 2026-10-06T00:00Z · anchor 2026-10-02 (Friday) · horizons +1…+4 = 2026-10-11, 2026-10-18, 2026-10-25, 2026-11-01**

| output | path |
|---|---|
| probabilities | `forecasts/turning_points/2026-10-06_full.csv` (40 rows, DRC only) |
| model / arithmetic | `reasoning/code/2026-10-06_turning_point_model.py` (closed form, `math.erf`; no Monte Carlo, no seed — exactly reproducible) |
| this file | sources, anchor, growth read, confounder assessment, the balance of forces behind each probability, prior-round verification, leading indicators, uncertainties |

**What this estimates.** The probability that the *shape* of the reported curve of **new** confirmed cases / **new** confirmed deaths changes — a regime classification, **not** a count, not spillover, not under-ascertainment. Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` versus the current (anchor) trajectory, not a cumulative "has a change emerged by +k". Probabilities are therefore not forced monotone across +1→+4.

---

## Headline

**The decline is over.** The anchor week 2026-09-26…10-02 records **453 confirmed cases and 228 confirmed deaths** against 375 and 176 the week before — **+20.8 %** and **+29.6 %**. Two consecutive down-weeks became three weeks and a reversal.

**And the reversal is real, not a testing artifact.** This is the round's decisive finding, and it is the mirror image of last round's. National samples analysed fell from **395.9/day to 378.4/day (−4.4 %)** while positivity rose **13.5 % → 17.1 %** and confirmations rose 21 %. Falling effort with rising yield and rising counts is the one pattern that **cannot** be manufactured by testing expansion; it means the true rise is at least as large as reported and probably larger. Both epicentre provinces carry it: **Ituri** +22.0 % positives on essentially unchanged swabbing (200.4 → 199.3/day, positivity 15.9 % → 19.5 %) and **North Kivu** +28.0 % positives on **11.1 % fewer** swabs (167.1 → 148.6/day, positivity 10.1 % → 14.5 %, and **28.4 % on 2 October** on only 116 samples). North Kivu also added **Alimbongo**, the first newly affected health zone in two weeks, on 2 October.

**Response delivery is degrading exactly where the cases are.** North Kivu contact follow-up fell to **60.2 %** on 2 October (8 793 of 14 595 — almost two contacts in five unseen, in the province with a 59.1 % case fatality); ring opening 60.0 %, household decontamination 23.3 %, no infection-prevention kit to any case household, mean IPC scorecard 42 %. Ituri ring opening ran **53.8–62.1 %** with team shortages at Komanda, Mangala and Mandima, 27 bodies unswabbed on 1 October, and a **strike of the Bunia teams on 2 October**. Community post-mortem-swab deaths rose to **70.4 %** of confirmed deaths (126 of 179 over 27 Sep–2 Oct, against 62.9 % the week before) — detection is happening later. National alert verification collapsed to **57.9 %** on 30 September. ERVEBO stock-outs halted vaccination in **Ituri** (30 Sep–1 Oct) and persist in **Tshopo**; there is still no vaccine lever against BDBV.

**But the series' own statistics say single-week moves revert.** The lag-1 autocorrelation of the weekly log ratios is **−0.217**, and a backtest over 34 one-step pairs on all seven weekly phase grids finds the **driftless random walk** — "next week equals this week" — is the best of every simple predictor (RMSE 0.164), beating 4-week-slope extrapolation (0.189) and last-week persistence (0.222, the worst). The level is also still well below mid-September: 64.7 cases/day now against 84.4/day in the week to 11 September.

**The forecast therefore reads the current regime as a near-critical, roughly flat curve with an upward tilt** — R proxy 1.47 on the last week-over-week ratio, 0.89 on the 3-week slope, 0.78 on the 4-week slope, i.e. **not distinguishable from 1** — and makes `continued_trend` the modal regime at every horizon for both metrics (cases 0.72 → 0.56, deaths 0.72 → 0.58). **`reacceleration` is now the leading change mode** (cases 0.16 → 0.24, deaths 0.14 → 0.22), up sharply from last round's 0.03 → 0.10. `plateau` collapses to 0.06 → 0.09 — not because levelling off is unlikely, but because **the curve has already levelled off, so a plateau is no longer a change** (§5.4). Read `continued_trend` this round as *"the curve stays near its present, near-plateau level"*, which is a different statement from the same word last round.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this document traces here

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths / recoveries / isolation census, daily, 2026-05-14 … **2026-10-02** (tail **8 442 / 4 080**). The **only** source of the counts the model runs on. |
| `data/npi-summaries/npi_summary.json` (182 records; record 5, national laboratory testing, latest report 2026-10-03) | **samples analysed and samples positive, per province per day, 19 Sep – 2 Oct** — the effort-against-yield test of §4.1. These 14 days are transcribed into the `LAB` table in the model script, so the test is reproducible line by line. |
| `data/spread-summaries/spread_summary.json` (81 records) | INSP SitRep N°136–N°141 (reporting days 27 Sep – 2 Oct): daily new confirmed cases with provincial splits, community-post-mortem-swab vs intra-CTE death splits, samples/positivity, affected-health-zone counts, the new Alimbongo health zone, location status (**58 active / 16 ended / 7 silent**). |
| `data/context-summaries/context_summary.json` (271 records) | contact-follow-up rates and their reporting inconsistencies (records 18, 242); national positivity narrative (265); alert volume and verification (209); pillar and point-of-entry reporting completeness (19, 194, 270); Ituri ring opening, unswabbed bodies, Bunia strike (237); North Kivu IPC coverage and alert notification (89, 134); ERVEBO stock-outs (268, 269); insecurity (126, 182, 262, 263); Dungu/South Sudan and Fluvial Corridor (224, 245); INSP's daily assessment (118). |
| `data/pharma-summaries/pharma_summary.json` (116 records; record 3) | CTE/CT admissions, exits, occupancy and recoveries by province, 27 Sep – 2 Oct; record 69 for the compassionate-vaccination state. |
| `data/processed/uganda/*` | Uganda dashboard: cumulative 20 confirmed cases, 2 deaths, case series ending 2026-07-28, "updated 70 days ago" — the basis for excluding Uganda (§2.1). |
| `forecasts/turning_points/2026-09-29_full.csv`, `reasoning/2026-09-29_turning-point-forecast-full.md` | the prior round — used for **verification and as a prior, not copied** (§7). No `prior_forecasts/` mount exists in this repository; the prior round was read from these paths. |

### 1.2 Reconciliation of the numeric CSV against the INSP SitRep text

*Route 1 — cumulative-case increments vs INSP "new confirmed cases".* CSV daily increments 26 Sep – 2 Oct: 78, 49, 55, 53, 76, 76, 66 → **453**, and 8 442 − 7 989 = **453**. INSP SitReps N°135–N°141 report exactly 78, 49, 55, 53, 76, 76, 66. **0 mismatches on 7 reporting days.**

*Route 2 — cumulative-death increments vs the INSP community-swab + intra-CTE split.* Community post-mortem swab 34, 18, 17, 22, 28, 19, 22 = **160**; intra-CTE 15, 5, 13, 6, 8, 5, 16 = **68**; total **228** = 4 080 − 3 852. **0 mismatches.**

*Route 3 — provincial case splits against the independent per-province laboratory table.* INSP's SitRep case splits and its laboratory-positives table agree every day of the anchor week: Ituri 57+27+36+32+43+49+28 = **272**, North Kivu 17+18+12+17+31+23+33 = **151**, Haut-Uélé **24**, Tshopo **5**, Bas-Uélé **1** — sum **453**. Two separate tables in the same SitRep reconcile to the cumulative series.

*Two small published inconsistencies, carried as published and flagged, not patched.* On **22 September** one national positive could not be allocated to a province (provincial sum 46 against a national 47 — INSP itself notes the unallocated result); on **24 September** the provincial sample totals come to 445 against a published national 446. Both are one-unit effects on 14 days of data and neither changes the direction of the effort-against-yield test.

*Cross-check against the more authoritative source on a matching date.* WHO's Disease Outbreak News of **25 September 2026** (<https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>, accessed 2026-10-06) carries "as of 23 September 2026: 7 890 confirmed cases, 3 799 deaths, CFR 48.1 %", identical to the CSV row for 2026-09-23, and 63 affected health zones in seven provinces. **No date was spliced across reporting systems**: the weekly series is built from INSP daily cumulative totals throughout and the WHO figure is used only as validation.

*Right-truncation / harmonisation.* No retrospective-harmonisation event falls inside 2026-08-07 … 2026-10-02. The 2026-07-22 dump (+369 confirmed cases, +236 confirmed deaths in one day) remains the only large one and is excluded from every noise-band estimate and from the backtest. The anchor week could still be revised upward later; §5.6 prices that.

### 1.3 A data-quality defect from the previous round that has since been repaired

The 09-29 round flagged `national_suspected_cases_in_isolation` as mis-mapped on 23/24/25 September (453 / 446 / 474 — the national samples-analysed figures for those days). The current file reads **893 / 848 / 828**, matching the SitRep narrative. The column is now usable and §4.4 uses it.

### 1.4 Web sources — methods, parameters and public qualitative context only (accessed 2026-10-06)

No web source supplied a current-outbreak count used in the model.

| source | what is used |
|---|---|
| WHO, *Ebola disease caused by Bundibugyo virus — Democratic Republic of the Congo*, Disease Outbreak News, 25 Sep 2026. <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> | public qualitative assessment, and a cross-check of the in-repo cumulative totals at 23 Sep. WHO's read at that date: the seven-day moving average showed "a resurgence in early September followed by a decline over" the most recent days, with Ituri declining gradually from a mid-August peak, North Kivu peaking mid-September, Haut-Uélé in sustained transmission and **Tshopo showing "renewed transmission activity following a period of low incidence"**; risk **very high** in DRC, **high** for bordering countries. This is the most recent independent assessment at or before the cutoff and it predates the uptick measured here. |
| WHO, *Ebola outbreak — DRC 2026* situation page, last updated 28 Sep 2026. <https://www.who.int/emergencies/situations/ebola-outbreak---drc-2026> | public context: "a challenging context: humanitarian crisis and a remote and densely populated area, combined with insecurity and high population and trade movements"; no vaccine or specific treatment for the Bundibugyo species; community engagement framed as the decisive control lever. |
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLOS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | resurgence "cannot be reliably detected without significant delays of the order of the generation time", while suppression "may be ascertained 5–10 times faster". **This round the asymmetry cuts against the up-move**: one observed up-week is formally weaker evidence of resurgence than one down-week was of suppression, which is why `reacceleration` is 0.16 at +1 rather than 0.3+, and why it rises with horizon. |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/rsif/article/17/169/20200447/> ; PMC mirror <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7482568/> | in a conflict-affected DRC Ebola epidemic the incidence path was oscillating/multimodal and the models "failed to predict the case resurgence observed in February 2019". Forecast error in this exact setting is asymmetric to the upside — the explicit justification for S4's weight. |
| Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/> ; Chowell G *et al.* *An ensemble n-sub-epidemic modeling framework…* PLOS Comput Biol 2022;18(10):e1010602. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010602> | licence to treat the national curve as an aggregate of asynchronous sub-epidemics producing "plateaus, epidemic resurgences and … multiple peaks of different sizes" — the structural basis for the four-scenario mixture and for S2. |
| Al Dallal A, Cuadros D *et al.* *Relationship of Test Positivity Rates with COVID-19 Epidemic Dynamics.* Int J Environ Res Public Health 2021;18:4655. <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8125747/> | positivity read **jointly with testing volume** measures the adequacy of surveillance. Last round the safe inference was "falling cases + falling positivity on rising testing ⇒ real decline". This round the mirror applies: **rising cases + rising positivity on falling testing ⇒ real rise, and an under-stated one**. Formal basis of §4.1. |
| Cuadros DF *et al.* / Rader B *et al.*, surveillance-bias literature summarised via <https://www.sciencedirect.com/science/article/pii/S0033350624002476> | change estimates are most unstable precisely at epidemic inflection points — the reason the reference slope is treated as uncertain (§5.3) rather than pinned to one number. |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371:1481–95. <https://pubmed.ncbi.nlm.nih.gov/25244186/> | serial interval **15.3 ± 9.3 days** → Gamma generation interval, shape 2.7066, rate 0.17690. Used **only** for the R proxy diagnostic. |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a for a Gamma generation interval. |

---

## 2. Framing

### 2.1 Country

**DR Congo only** (`country = DRC`). The `spread_summary.json` country record gives status **active**, most recent confirmed case **2026-10-02**, and — after Alimbongo was added on 2 October — **64 of 167 health zones (38.3 %)** and 246 of 3 104 health areas (7.9 %) in **seven** provinces (Ituri 28/36, North Kivu 17/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16). Of the 81 location records, **58 are active**, 16 ended, 7 silent.

Excluded, as in every round since 2026-08-04, because they carry no live series whose curve could change shape: **Uganda** (status `ended`, last confirmed case 2026-06-21, outbreak declared over 2026-07-28; the in-repo dashboard snapshot is itself stale — "updated 70 days ago"), **France** (`ended`) and **Germany** (single imported/medevac case, no local transmission, no confirmed-case date). Other countries enter only through the separate spillover forecast.

**→ 1 country × 2 metrics × 5 events × 4 horizons = 40 rows.**

### 2.2 Anchor

`anchor_date = **2026-10-02**` — the latest date on or before the 2026-10-06T00:00Z cutoff on which the DRC series reports cumulative confirmed cases or deaths (it reports both).

* **anchor (cases) = 8 442 cumulative confirmed cases**
* **anchor (deaths) = 4 080 cumulative confirmed deaths**
* crude CFR 48.3 %; cumulative recoveries 2 213; 846 patients in isolation
* **anchor-week incidence (7 days ending 2026-10-02): 453 confirmed cases, 228 confirmed deaths**

The anchor is a Friday, so the weekly grid used throughout is **Saturday–Friday**, anchored on `anchor_date`. The Sunday–Saturday grid that WHO's weekly reports use and that the previous rounds used is carried as a cross-check in §3.1; it tells the same story.

### 2.3 Horizons

The first four Sundays strictly after `forecast_date` 2026-10-06:

| horizon | horizon_date | weekday | days_from_anchor | h_eff (weeks) | √h_eff |
|---|---|---|---|---|---|
| +1 | 2026-10-11 | Sunday | **9** | 1.285714 | 1.133893 |
| +2 | 2026-10-18 | Sunday | **16** | 2.285714 | 1.511858 |
| +3 | 2026-10-25 | Sunday | **23** | 3.285714 | 1.812655 |
| +4 | 2026-11-01 | Sunday | **30** | 4.285714 | 2.070197 |

The anchor window closes on a Friday and the horizon weeks close on Sundays, so the first step spans 9 days; `h_eff = days_from_anchor / 7` carries this exactly.

---

## 3. Reading the dynamics

### 3.1 National weekly series, from cumulative endpoints only

Saturday–Friday weeks ending on the anchor-date grid (all nine are free of the 22 July dump):

| week ending | cum. cases | new cases | WoW | ln WoW | cum. deaths | new deaths | WoW | ln WoW |
|---|---|---|---|---|---|---|---|---|
| 2026-08-07 | 4 209 | 535 | — | — | 1 916 | 295 | — | — |
| 2026-08-14 | 4 843 | 634 | 1.185 | +0.1698 | 2 272 | 356 | 1.207 | +0.1880 |
| 2026-08-21 | 5 458 | 615 | 0.970 | −0.0304 | 2 606 | 334 | 0.938 | −0.0638 |
| 2026-08-28 | 5 945 | 487 | 0.792 | −0.2334 | 2 862 | 256 | 0.767 | −0.2660 |
| 2026-09-04 | 6 522 | 577 | 1.185 | +0.1696 | 3 134 | 272 | 1.063 | +0.0606 |
| 2026-09-11 | 7 113 | 591 | 1.024 | +0.0240 | 3 437 | 303 | 1.114 | +0.1079 |
| 2026-09-18 | 7 614 | 501 | 0.848 | −0.1652 | 3 676 | 239 | 0.789 | −0.2373 |
| 2026-09-25 | 7 989 | 375 | 0.749 | −0.2897 | 3 852 | 176 | 0.736 | −0.3060 |
| **2026-10-02 (anchor)** | **8 442** | **453** | **1.208** | **+0.1890** | **4 080** | **228** | **1.296** | **+0.2589** |

*Sunday–Saturday cross-check.* On the previous rounds' grid the case weeks were 563, 596, 472, 395, and the six complete days 27 Sep – 2 Oct give 375 cases at **62.5/day** against the 09-20…26 week's **56.4/day**, i.e. **+10.8 %** in daily terms. The direction is identical on both grids; the Saturday–Friday grid shows a larger rise because the 26 September spike (78 cases, 49 deaths) falls inside the anchor week on that grid and inside the previous week on the Sunday grid. **The reversal is not a grid artifact** — the trailing 7-day mean rose on six of the seven days of the anchor week, running **53.6 → 56.4 → 54.7 → 56.9 → 57.7 → 58.6 → 61.4 → 64.7 cases/day** from 25 September to 2 October, with a single dip on 27 September. Whichever day the week is cut on, the trailing week is higher at the end of the anchor week than at the start.

### 3.2 Growth-rate arithmetic (all produced by the model script)

| quantity | cases | deaths |
|---|---|---|
| last week-over-week log ratio | ln(453/375) = **+0.188966** /wk | ln(228/176) = **+0.258862** /wk |
| 3-week log-linear weekly slope (501, 375, 453 / 239, 176, 228) | **−0.050357** /wk | **−0.023559** /wk |
| 4-week log-linear weekly slope | **−0.108745** /wk | **−0.115914** /wk |
| 5-week log-linear weekly slope | **−0.093879** /wk | **−0.089616** /wk |
| 14-day daily growth rate r = ln(453/501)/14 | **−0.007194** /day | **−0.003366** /day |
| halving time (ln 2 / \|r\|) | **96.4 days** | **206.0 days** |
| **R proxy**, Γ(mean 15.3, sd 9.3), Wallinga–Lipsitch — last WoW | **1.469** | **1.672** |
| **R proxy** — 14-day | **0.894** | **0.949** |
| **R proxy** — 4-week slope | **0.780** | **0.766** |

**Verdict on the state.** Cases: **the decline has stopped and reversed for one week**. Across the defensible estimation windows the R proxy spans **0.78 to 1.47** and **straddles 1**; the 14-day halving time has gone from 23.6 days a week ago to 96.4 days, which is another way of saying the curve is flat. Deaths: the same, one notch steeper on the last ratio (+25.9 % vs +18.9 %) and one notch flatter over 14 days — which is what a series 70 % of whose events are community post-mortem-swab confirmations does when ascertainment is slipping.

### 3.3 Provincial decomposition — the rise is carried by both epicentre provinces

From the INSP per-province laboratory-positives table (the `LAB` block of the model script), Saturday–Friday weeks:

| province | 19–25 Sep positives | 26 Sep – 2 Oct positives | change |
|---|---|---|---|
| **Ituri** | 223 | **272** | **+22.0 %** |
| **North Kivu** | 118 | **151** | **+28.0 %** |
| Haut-Uélé | 26 | 24 | −7.7 % |
| Tshopo | 5 | 5 | 0 % |
| Bas-Uélé | 2 | 1 | −50 % |
| **total (provincial table)** | **374** | **453** | **+21.1 %** |

(374 against the cumulative series' 375 is the single unallocated positive of 22 September, §1.2.)

Last round every component fell together. **This round the two provinces that carry 93 % of the caseload both rise**, and North Kivu — whose September surge WHO had described as peaking mid-month — is rising fastest. On **2 October North Kivu notified 33 confirmed cases against Ituri's 28**, the first time in this stretch that North Kivu led the national count, and it opened a new health zone (Alimbongo, 4 confirmed cases including 2 deaths).

### 3.4 The decision band — measured, not assumed

`continued_trend` must not be declared or denied by ordinary reporting noise, so the band is the **measured week-over-week log-ratio sd of this series**, estimated on the clean weeks **strictly before the anchor week** (so the band cannot be inflated by the move it has to classify), excluding the 22 July dump week and its rebound.

* cases, the 7 ratios for the weeks ending 14 Aug … 25 Sep: +0.16978, −0.03043, −0.23336, +0.16958, +0.02397, −0.16521, −0.28968 → **sd = 0.185614**
* deaths, same weeks: +0.18796, −0.06379, −0.26596, +0.06062, +0.10793, −0.23727, −0.30598 → **sd = 0.198862**
* conservatism margin **+0.010**, then rounded **up** to the 0.01 grid: **k(cases) = 0.20**, **k(deaths) = 0.21**

Both are wider than last round (0.17 / 0.20) because the 19–25 September down-week is now inside the estimation window. That is a mechanical update of the same estimator, and it works **against** declaring any change: a wider band makes `continued_trend` easier and every change regime harder, including the `reacceleration` this round argues for. §6.3 shows the full k-sensitivity.

`band(h) = k · √h_eff` (random-walk scaling).

### 3.5 Which simple predictor actually works here — the backtest that sets the reference

Because the readings disagree so sharply (last week +18.9 %/wk, 4-week slope −10.9 %/wk), the choice of "the current regime" is the round's largest single judgement. It is therefore **backtested rather than asserted**. One-step-ahead prediction of the next week's log ratio, evaluated on **every one of the 7 weekly phase grids** over every contiguous dump-free stretch (34 pairs spanning weeks ending 20 Aug – 25 Sep):

| predictor | cases RMSE | deaths RMSE |
|---|---|---|
| **zero** (driftless random walk: next week = this week) | **0.1642** | **0.1712** |
| 0.5 × 4-week slope | 0.1750 | 0.1828 |
| 4-week log-linear slope | 0.1885 | 0.2003 |
| last week-over-week ratio (persistence) | **0.2218** | **0.2384** |

Two consequences, both of which change the method from last round:

1. **Persistence is the worst predictor in this series.** The 09-29 round put **0.75** weight on the last week-over-week ratio. That is exactly the estimator the backtest ranks last, and it is the proximate reason that round's modal call missed (§7).
2. **The flat reading wins.** Consistent with a lag-1 autocorrelation of **−0.217** on the weekly log ratios, which says big weekly moves tend to be followed by a move in the opposite direction.

The reference slope is therefore built around zero, but not pinned to it — §5.3.

---

## 4. Confounder assessment — is the rise real, or a reporting artifact?

### 4.1 The decisive test: surveillance **effort** against **yield**

`npi_summary.json` publishes, per province per day, positives **and** samples analysed. All 14 days of both weeks are reported. Computed by `effort_yield()` in the model script:

| province | 19–25 Sep samples/day | positivity | 26 Sep – 2 Oct samples/day | positivity | Δ samples/day | Δ positives | reading |
|---|---|---|---|---|---|---|---|
| **Ituri** | 200.4 | **15.9 %** | 199.3 | **19.5 %** | **−0.6 %** | **+22.0 %** | **rise REAL** |
| **North Kivu** | 167.1 | **10.1 %** | 148.6 | **14.5 %** | **−11.1 %** | **+28.0 %** | **rise REAL, under-stated** |
| Haut-Uélé | 15.6 | 23.9 % | 16.7 | 20.5 % | +7.3 % | −7.7 % | genuine small decline |
| Tshopo | 6.3 | 11.4 % | 7.7 | 9.3 % | +22.7 % | 0 % | flat, tiny n |
| Bas-Uélé | 6.4 | 4.4 % | 6.1 | 2.3 % | −4.4 % | −50 % | negligible |
| **NATIONAL** | **395.9** | **13.5 %** | **378.4** | **17.1 %** | **−4.4 %** | **+21.1 %** | **rise REAL** |

Rising cases **and** rising positivity on **falling** testing is the one pattern that cannot be manufactured by testing expansion (Al Dallal/Cuadros *et al.* 2021). It holds nationally and in the two provinces that carry 93 % of the week's cases. **This is the single most important input to this round, and it is the exact mirror of last round's finding**, which was falling cases and falling positivity on rising testing.

The within-week detail is sharper still. On **2 October** national positivity jumped to **20.4 %** on only **323** samples, with North Kivu at **28.4 % (33 of 116)** — the province halved its swabbing from 230 on 30 September to 116 and found more cases anyway. That is the signature of detection falling behind transmission, not of detection driving the count.

### 4.2 Mechanisms that could *manufacture* the observed up-turn (i.e. arguments against taking it at face value)

* **Week-boundary placement.** The 26 September spike (78 cases, 49 deaths — Ituri +83.9 % day-on-day, driven by Mandima) sits inside the anchor week on this grid. Dropping it, the six remaining days average **62.5/day** against **53.6/day** for 19–25 September (**+16.7 %**) and **56.4/day** for the Sunday-grid week to 26 September (**+10.8 %**) — still up either way, but by 11–17 % rather than 21 %. §3.1 shows the trailing-7 mean rising on six of the seven days of the week, so the *direction* does not depend on that one day; its *magnitude* does.
* **Mean reversion.** The series' lag-1 autocorrelation is −0.217 and both previous single up-weeks (ending 14 Aug, 4 Sep) were followed by a flat-or-down week. This is S1's core and is why the mixture's implied week-1 drift is only **+0.021/wk**, far below the observed +0.189.
* **A retrospective harmonisation dump would look exactly like this.** None is recorded inside the window, but the mechanism is live and priced (§5.6).

### 4.3 Mechanisms that could *drive* a continued or stronger rise

* **North Kivu's response is thinning while its curve climbs.** Contact follow-up **60.2 %** on 2 October (8 793 of 14 595) — the weakest province by a wide margin, in the province with the highest case fatality (59.1 % against 48.3 % nationally). Ring opening 60.0 % (15 of 25), household decontamination **23.3 %** (7 of 30), **no** infection-prevention kit to any decontaminated case household (INSP lists this as a challenge on 23, 25, 29 Sep and 1, 2 Oct), mean IPC scorecard **42 %** at Butembo. Community-alert notification ran at **39–43 %** of expectation on 29 Sep – 1 Oct.
* **Ituri's delivery is faltering too.** Ring opening 55.9 %, 56.1 %, 62.1 %, **53.8 %** on 29 Sep – 2 Oct; 15 bodies unswabbed on 29 Sep, **27 on 1 October**, 38 swabbed of 69 safe-burial alerts on 2 Oct; INSP attributes the shortfalls to "want of teams" at Komanda, Mangala and Mandima and to a **strike of the Bunia teams** on 2 October.
* **Detection is happening later.** Community post-mortem-swab deaths were **126 of 179 confirmed deaths (70.4 %)** over 27 Sep – 2 Oct, against **127 of 202 (62.9 %)** in the previous week. A case first detected at death was never detected alive.
* **Alert handling is unstable.** Verification collapsed to **57.9 %** on 30 September (1 556 of 2 688 — more than a thousand alerts left unverified) before swinging to 99.6 % and 99.9 %. The contact denominator moved 30 751 → 32 363 → 31 092 → 32 654 in four days and the published follow-up comparators repeatedly fail to reconcile with the surveillance section of the same report (record 242).
* **No pharmaceutical lever, and supply is fragile.** WHO SAGE (19 Aug 2026) holds the evidence insufficient for programmatic ERVEBO against Bundibugyo virus disease and human efficacy unknown. On top of that, a **temporary ERVEBO stock-out halted vaccination and the cross-immunity research in Ituri on 30 September**, with no vaccination activity at all reported for the province on 1 October, and the **Tshopo stock-out persists** (47 thawed doses, no frozen stock at the provincial hub; two front-line providers confirmed on 28 September were neither vaccinated nor on post-exposure prophylaxis). Nothing here can bend a national curve inside four weeks in either direction.
* **Insecurity against the response.** A screening provider was shot dead at the Vulemba point of control (Kalunguta, North Kivu) on 26 September; a family tried to take a confirmed case's body by force from the Beni morgue on 1 October; a body arriving from Uganda intercepted at Dele was not swabbed for want of security-team cooperation on 26 September.
* **Continued geographic pressure.** INSP repeats every day through 2 October the need to reinforce preparedness in the **Fluvial Corridor** and Sud Ubangi and cross-border surveillance with **South Sudan** (Dungu); Africa CDC reported two confirmed cases having left the Mangobo CTE without authorisation (29 Sep); a vaccination rumour at Titule (Bas-Uélé) pulled children out of school on 28 September.

### 4.4 Response capacity — what could bend the curve inside four weeks

* **Beds are no longer the binding constraint.** North Kivu occupancy held at **63.0 %** through 27 Sep – 2 Oct (against 95.6 % on 19 September), Ituri at **37–39 %**, Haut-Uélé 53.6 %, Tshopo 38.7–45.2 %. This is the one structural gain of the past fortnight and it is intact. INSP nonetheless still asks every day for North Kivu's CTE/CT reception capacity to be increased.
* **Throughput is holding.** **180 recoveries** in the anchor week against 169 and 172 in the two before (cumulative 2 213). The isolation census bottomed at **759 on 28 September** and rose to **869 on 1 October / 846 on 2 October**, averaging 822/day against 857 and 920 in the two preceding weeks — i.e. the census is rising again from its low, consistent with more cases, not with more capacity.
* **Investigation holding, follow-up slipping.** All validated suspects were investigated within 24 h on 1 and 2 October (100 %), but national contact follow-up swung 75.9 → 82.0 → 78.7 → 80.6 → 81.3 → **73.1 %** and has never reached the 95 % threshold INSP sets.
* **Quiescence is accumulating in the periphery.** Africa CDC reports that as of 29 September **12 health zones had reached ≥42 days** without a new confirmed case and **13 more were between 22 and 42 days**; INSP's active-health-zone count (≥1 confirmed case in 42 days) was **56 in six provinces** (SitRep N°138, 29 Sep) against 64 ever affected. Haut-Uélé is flat, Tshopo is in a declared "lull".

**Net.** The up-forces are now the **better-evidenced** side: a rise that passes effort-against-yield in 93 % of the caseload, carried by both epicentre provinces, with North Kivu adding a health zone, detection slipping to the post-mortem channel, and response coverage in both epicentre provinces running at 50–65 % of its own targets with a strike and stock-outs on the anchor week's last days. The down-forces are **real but statistical and peripheral**: a strongly mean-reverting weekly series, a level still well below mid-September, accumulating quiescence in 25 health zones, and a bed position that is no longer saturated. That balance is what produces a modal `continued_trend` (meaning *stays near the present flat level*) with the change mass concentrated in `reacceleration`.

---

## 5. How the probabilities are formed

Everything below is a named parameter in `reasoning/code/2026-10-06_turning_point_model.py` with the evidence in its comment. The model is **closed form** (Gaussian mixture via `math.erf`), so there is no simulation seed and the numbers are exactly reproducible.

### 5.1 The quantity classified

**Δ(h) = ln( weekly new count in the 7 days ending `horizon_date` / weekly new count in the anchor week )** — the **net** change at the endpoint versus now. Because it is an endpoint comparison, a path that rises then falls, or falls then rises, nets out automatically, exactly as the brief requires, and nothing is forced monotone in h.

Anchor windows: **453** cases, **228** deaths.

### 5.2 The four scenarios (identical set for both metrics; deaths are coupled, §5.5)

Each scenario is a piecewise-constant weekly log growth rate for weeks 1–4 after the anchor (week 5 repeats week 4, needed because h_eff runs to 4.286).

| scenario | weekly rates (wk 1→4) | weight | `s` per √week | the evidence it encodes |
|---|---|---|---|---|
| **S1 renewed decline** | −0.09, −0.13, −0.16, −0.16 | **0.20** | 0.09 | lag-1 autocorrelation of the weekly log ratios **−0.217**, and both previous single up-weeks were followed by a flat-or-down week; level still 64.7/day against 84.4/day in the week to 11 Sep; **12 health zones ≥42 days and 13 at 22–42 days** without a case; NK occupancy relieved to 63.0 % and Ituri to 37–39 %; 180 recoveries; Haut-Uélé down 7.7 %, Tshopo in a declared lull |
| **S2 near-critical plateau** | −0.02, −0.02, −0.01, −0.01 | **0.34** | 0.10 | the R proxy spans **0.78–1.47** across windows and straddles 1; the driftless random walk is the best one-step predictor in the backtest (§3.5); a national curve that is an aggregate of asynchronous sub-epidemics across **58 active location records** in seven provinces (Chowell 2019/2022); every response-coverage indicator stuck in the 55–85 % range rather than moving |
| **S3 moderate re-acceleration** | +0.07, +0.08, +0.07, +0.06 | **0.29** | 0.11 | **+20.8 % on 4.4 % less testing with positivity 13.5 → 17.1 %**; Ituri +22.0 % on flat swabbing, North Kivu +28.0 % on 11.1 % fewer swabs and 28.4 % positivity on 2 Oct; **Alimbongo**, the first new health zone in two weeks; community deaths at 70.4 % of confirmations; NK contact follow-up 60.2 % |
| **S4 strong re-acceleration** | +0.15, +0.18, +0.17, +0.15 | **0.17** | 0.13 | response delivery degrading where the cases are — Ituri ring opening 53.8–62.1 %, 27 bodies unswabbed on 1 Oct, **Bunia team strike 2 Oct**; NK ring opening 60 %, household decontamination 23.3 %, no IPC kits, IPC scorecard 42 %; alert verification 57.9 % on 30 Sep; ERVEBO stock-outs in Ituri and Tshopo; no vaccine lever (SAGE, 19 Aug); expansion pressure toward South Sudan and the Fluvial Corridor; **Roosa *et al.* 2020** — models in exactly this setting failed to predict the Feb-2019 DRC resurgence |

**The weights are the round's principal judgement call.** S1+S2 = **0.54** ("flat or back down"), S3+S4 = **0.46** ("the rise has legs"). Last round the equivalent split was 0.60/0.40 the other way. What moved it: the effort-against-yield reversal, the breadth across both epicentre provinces, the new health zone, and the coverage collapse in North Kivu. What held it back from going further: Parag & Donnelly's asymmetry (one up-week is weak evidence of resurgence), the −0.217 autocorrelation, and the accumulating quiescence in 25 health zones. The implied **mean week-1 drift is +0.021/wk** — i.e. the mixture expects the next week to be essentially where this week was, not 21 % higher again. §6.3 shows the whole sensitivity range.

`s` is the per-√week sd of accumulated rate uncertainty **within** a scenario (random walk: variance linear in h). S4 is widest because a re-opening focus is intrinsically more variable.

### 5.3 The reference slope g₀ — treated as uncertain, not asserted

`g₀` is the weekly log growth rate that `continued_trend` *means*. The readings genuinely disagree, which is itself the signal that the curve is at an inflection (and the surveillance-bias literature says change estimates are most unstable exactly there). The classifier is therefore **integrated over four weighted readings** rather than one number:

| node | g₀ (cases) | g₀ (deaths) | weight | what it says |
|---|---|---|---|---|
| A | −0.10875 | −0.11233 | 0.25 | 4-week log-linear slope: "the multi-week decline is the regime and the last week was noise" |
| B | −0.05036 | −0.03696 | 0.25 | 3-week log-linear slope: "the decline has decelerated to near zero" |
| C | **0.00000** | **0.00000** | **0.35** | **backtest winner** (§3.5): the driftless random walk has the lowest one-step RMSE of every simple predictor. Largest weight for that reason |
| D | +0.09448 | +0.11196 | 0.15 | half the last week-over-week ratio: "a renewed rise has begun". Halved because persistence is the *worst* backtested predictor, so +0.189 is not credible as a regime — but §4.1 says it cannot be dismissed either |

Weighted mean **g₀ = −0.0256/wk (cases), −0.0205/wk (deaths)** — a decline of about 2 %/week, i.e. flat within the measured noise.

Deaths nodes are a **50/50 blend** of the deaths-own reading and the cases reading at each node, because the weekly deaths/cases ratio has been 0.4714, 0.5127, 0.4770, 0.4693, 0.5033 over the last five weeks — **sd(log) = 0.0405** — so the death series is mechanically about half the case series with a short lag.

**Deaths lag echo.** In the anchor week deaths rose *more* than cases (+0.2589 vs +0.1890 in log). Only **29.8 %** of the week's confirmed deaths (68 of 228) arose inside treatment centres — the channel that lags case detection — while 70.2 % were same-event community post-mortem swabs. That lagging share still reflects the **lower** case week before, so part of the deaths over-shoot is owed back: echo = 0.298 × (0.1890 − 0.2589) = **−0.0208**, added to every deaths scenario mean. It is the reason deaths' `peak_decline` is relatively higher at +1 (0.08) than cases' (0.06).

### 5.4 The classifier, and why `plateau` collapses this round

With `ref(h) = g₀ · h_eff` and `band(h) = k·√h_eff`, two hypotheses sit on the Δ line: **"the current regime persists"** (centre `ref`) and **"incidence has levelled off relative to now"** (centre 0).

* **`reacceleration`** ⇔ **Δ > max(ref, 0) + band**
* **`peak_decline`** ⇔ **Δ < min(ref, 0) − band** — a decline materially steeper than any already in train
* in between, assign to the **nearer centre**, so the boundary is **Δ = ref/2**

This is a **generalisation of the 09-29 classifier**, which hard-coded `reacceleration ⇔ Δ > band` and `continued_trend ⇔ ref − band ≤ Δ < ref/2`. That form assumed `ref < 0`; with a flat or rising reference it degenerates (at `ref > band` the `continued_trend` region would be empty). The `max`/`min` form reduces to the old one whenever ref < 0, so nothing is lost.

**The degeneracy correction.** When `ref` cannot be told apart from 0 at the resolution of the band, "it levelled off" and "nothing changed" are *the same statement*, and a plateau is then **not a change**. The model computes the overlapping coefficient of two N(·, band²) densities centred at `ref` and 0,

> **λ = 2·Φ( −|ref| / (2·band) )**  — λ = 1 when ref = 0, λ → 0 when the two are well separated —

and reassigns that share of the plateau region to `continued_trend`. At node C (ref = 0) λ = 1 and `plateau` is exactly 0; at node A, +4, ref = −0.466 and band = 0.414, so λ = 0.574 and 57 % of the plateau mass moves.

**This is why `plateau` falls from 0.32–0.41 last round to 0.06–0.09 now, and it is a statement about the reference, not about the epidemic.** The curve has *already* levelled off; levelling off can no longer be the change. The corollary is equally important for reading the CSV: **`continued_trend` this round means "the curve stays near its present, near-plateau level"**, which is substantively what the word `plateau` meant last round. The two labels have swapped content because the reference moved, and a reader comparing the two rounds row by row must hold that in mind.

The classification is exhaustive and mutually exclusive by construction, so `continued_trend + plateau + peak_decline + reacceleration = 1` identically at every node, and the node-weighted average preserves it.

### 5.5 Observation noise

The anchor week is **observed**, so only the horizon week's own noise is forecast uncertainty: `SIGMA_OBS` = **0.09** (cases), **0.12** (deaths). Deaths are noisier because 70.2 % of them are community post-mortem-swab events and swab coverage is itself unstable (27 bodies unswabbed in Ituri on 1 October; bodies repeatedly passing out of the response's control at Beni).

### 5.6 Reporting-artifact shocks

Priced as Bernoulli events whose hazard accumulates over the window — in this series a reporting artifact can itself change the regime, so they are priced rather than discounted.

| shock | per-week hazard | log effect | evidence |
|---|---|---|---|
| retrospective harmonisation dump | 0.05 | **+0.22** | 2026-07-22 added +369 cases / +236 deaths in one day onto a ~600-case week; the mechanism has never been retired |
| surveillance / reporting interruption | 0.08 | **−0.14** | Bunia team strike 2 Oct; team and supply shortages at Komanda, Mangala, Mandima; alert verification 57.9 % on 30 Sep; the security pillar's section of the 2 Oct SitRep carried its heading with no activity at all |
| ascertainment / testing recovery | 0.08 | **+0.12** | ~378 samples/day are being analysed against a reported national capacity of **more than 4 700/day** (WHO, 20 Sep, via `npi_summary.json`) at 17–20 % positivity; a swabbing push would raise *reported* counts with no change in transmission |

Accumulated moments added to every scenario: mean **+0.0120 / +0.0209 / +0.0293 / +0.0374** and variance **+0.0060 / +0.0096 / +0.0125 / +0.0148** (sd contribution 0.077 → 0.122). The three nearly cancel in the mean, so the artifacts act mostly by **widening** the distribution — the honest effect of mechanisms that can push the reported curve either way.

So for scenario k at horizon h:

> **μ_k(h) = ∫₀^h_eff rate_k + artifact mean (+ deaths lag echo)**, **σ_k(h) = √( SIGMA_OBS² + s_k²·h_eff + artifact variance )**

### 5.7 Spread check against the series' own history

| | model marginal sd of Δ(h) | empirical RMSE of ln(N_{t+h}/N_t), zero forecast |
|---|---|---|
| cases +1 / +2 / +3 / +4 | 0.202 / 0.299 / 0.398 / 0.495 | 0.154 / 0.215 / 0.196 / 0.186 |
| deaths +1 / +2 / +3 / +4 | 0.217 / 0.309 / 0.406 / 0.501 | 0.163 / 0.232 / 0.232 / 0.250 |

At +1 the model is ~20–30 % wider than the measured one-step error and close to the 0.186/0.199 week-over-week sd used for the band — acceptable. At +3/+4 it is **much** wider, and deliberately so: the empirical multi-step figures come from five heavily overlapping windows inside a single ~8-week stretch in which the weekly count happened to return to a similar level, which cannot bound four-week change in an outbreak that has reversed direction twice in six weeks. **This is the model's main conservatism, and it is stated rather than hidden**: a reader who believes the recent 4-week stability is informative should read the `k = 0.23` row of §6.3, which is the closest variant.

### 5.8 Resulting boundaries, in weekly counts

Cases, showing the extreme reference nodes (A = −0.109/wk, D = +0.094/wk):

| h | band | node A: peak< / mid / reac> | node C (ref 0): peak< / reac> | node D: peak< / mid / reac> |
|---|---|---|---|---|
| +1 | 0.2268 | 314 / 422 / 568 | 361 / 568 | 361 / 481 / 642 |
| +2 | 0.3024 | 261 / 400 / 613 | 335 / 613 | 335 / 505 / 761 |
| +3 | 0.3625 | 221 / 379 / 651 | 315 / 651 | 315 / 529 / 888 |
| +4 | 0.4140 | 188 / 359 / 685 | 299 / 685 | 299 / 555 / 1027 |

Deaths, node C: `peak_decline` below 180 / 166 / 156 / 148 per week; `reacceleration` above 289 / 313 / 334 / 352 per week, against 228 now.

### 5.9 Worked example — cases, +1, so every CSV value can be traced

h_eff = 1.285714, band = 0.226779, artifact mean +0.012007, artifact variance 0.005997. Scenario moments (identical across nodes):

| scenario | w | μ = ∫rate + artifact | σ |
|---|---|---|---|
| S1 | 0.20 | −0.09 − 0.2857(0.13) + 0.0120 = **−0.11514** | 0.15656 |
| S2 | 0.34 | −0.02 − 0.2857(0.02) + 0.0120 = **−0.01371** | 0.16418 |
| S3 | 0.29 | +0.07 + 0.2857(0.08) + 0.0120 = **+0.10486** | 0.17220 |
| S4 | 0.17 | +0.15 + 0.2857(0.18) + 0.0120 = **+0.21344** | 0.18928 |

Per reference node (ref = g₀·h_eff; λ = 2Φ(−|ref|/(2·band))), the node rows are the scenario-weighted sums of the per-scenario classifications the script prints:

| node (weight) | ref | λ | continued | plateau | peak_decline | reacceleration | `continued` region in weekly cases | `plateau` region |
|---|---|---|---|---|---|---|---|---|
| A (0.25) | −0.13982 | 0.7579 | 0.6800 | 0.1258 | 0.0173 | 0.1769 | 314–422 | 422–568 |
| B (0.25) | −0.06474 | 0.8865 | 0.7269 | 0.0511 | 0.0451 | 0.1769 | 338–439 | 439–568 |
| C (0.35) | 0.00000 | 1.0000 | 0.7330 | 0.0000 | 0.0902 | 0.1769 | 361–568 | — (empty, λ = 1) |
| D (0.15) | +0.12148 | 0.7888 | 0.7434 | 0.0981 | 0.0902 | 0.0683 | 481–642 | 361–481 |

Worked in full for node A: continued = 0.20(0.8414) + 0.34(0.7765) + 0.29(0.6108) + 0.17(0.4154) = 0.16828 + 0.26401 + 0.17713 + 0.07062 = **0.68004**; plateau = 0.20(0.0900) + 0.34(0.1362) + 0.29(0.1466) + 0.17(0.1116) = **0.12579**; peak_decline = 0.20(0.0541) + 0.34(0.0158) + 0.29(0.0031) + 0.17(0.0011) = **0.01728**; reacceleration = 0.20(0.0145) + 0.34(0.0715) + 0.29(0.2395) + 0.17(0.4719) = **0.17689**; the four sum to 1.000000. Nodes A, B and C share the same `reacceleration` because for any ref ≤ 0 the threshold is the same +band (568 cases); node D's is lower only because its threshold is higher (642 cases). Nodes C and D share the same `peak_decline` because for any ref ≥ 0 the threshold is −band (361 cases).

Node-weighted mixture: continued = 0.25(0.68004) + 0.25(0.72691) + 0.35(0.73295) + 0.15(0.74344) = **0.7198**; plateau = 0.25(0.12579) + 0.25(0.05108) + 0.35(0) + 0.15(0.09808) = **0.0589**; peak_decline = 0.25(0.01728) + 0.25(0.04513) + 0.35(0.09019) + 0.15(0.09019) = **0.0607**; reacceleration = 0.25(0.17689) + 0.25(0.17689) + 0.35(0.17689) + 0.15(0.06829) = **0.1606** (sum 1.000000) → rounded **0.72 / 0.06 / 0.06 / 0.16**, `any_substantial_change` **0.28**.

**Coherence repair.** Each set is rounded to 2 dp; if the four no longer sum to 1.00, the residual is taken off the **largest** of the three change regimes, and `continued_trend` is then set to exactly `1 − (plateau + peak_decline + reacceleration)`. This guarantees both identities hold exactly at every (metric, horizon), which the script asserts before writing.

---

## 6. The numbers, and the balance of forces behind each

| metric | h (date) | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-10-11) | **0.72** | 0.28 | 0.06 | 0.06 | **0.16** |
| cases | +2 (2026-10-18) | **0.66** | 0.34 | 0.08 | 0.07 | **0.19** |
| cases | +3 (2026-10-25) | **0.60** | 0.40 | 0.09 | 0.09 | **0.22** |
| cases | +4 (2026-11-01) | **0.56** | 0.44 | 0.09 | 0.11 | **0.24** |
| deaths | +1 (2026-10-11) | **0.72** | 0.28 | 0.06 | 0.08 | **0.14** |
| deaths | +2 (2026-10-18) | **0.67** | 0.33 | 0.07 | 0.08 | **0.18** |
| deaths | +3 (2026-10-25) | **0.62** | 0.38 | 0.08 | 0.10 | **0.20** |
| deaths | +4 (2026-11-01) | **0.58** | 0.42 | 0.09 | 0.11 | **0.22** |

### 6.1 Cases

**+1 (0.72 / 0.28).** Nine days, one weekly step. `continued_trend` here means the week ending 11 October lands near today's 453 — **361–568** confirmed cases under the backtest-central reference node C that carries 35 % of the weight, 314–422 under node A, 481–642 under node D (§5.9). That is the modal outcome for two independent reasons: the mixture's implied one-week drift is only +0.021, and the band is wide (the measured week-over-week sd of this series is 0.186, and 6 of the last 8 weekly moves were inside ±0.227). `reacceleration` (0.16) requires **more than 568** cases, +25 % on top of a week that was already +21 % — reachable, but Parag & Donnelly's asymmetry is the formal reason an up-turn cannot be resolved this fast even if it has begun, so it is not priced as the modal path. `peak_decline` (0.06) requires fewer than ~315–361, which needs the mean-reversion of S1 to arrive immediately and hard.

**+2 to +4 (change 0.28 → 0.44).** The mass leaving `continued_trend` goes predominantly to **`reacceleration` (0.16 → 0.24)**. This is the forecast's central claim and it rests on named mechanisms, not on decay: **positivity rising on falling testing in both epicentre provinces, North Kivu contact follow-up at 60.2 % and ring/decontamination coverage at 60 %/23 %, Ituri ring opening near 55 % with team shortages and a strike, detection shifting to the post-mortem channel (70.4 %), no vaccine able to close chains, and a new health zone opened on the anchor week's last day.** An aggregate of sub-epidemics whose control is uneven re-accelerates through whichever focus is least covered (Chowell 2019/2022); on this week's evidence that focus is North Kivu.

**`peak_decline` (0.06 → 0.11), the smallest change mode.** With the reference essentially flat, this regime now means a *new* clear peak followed by a sustained fall to below ~300 cases a week by +4 — a 34 % drop from today. Ituri's relieved bed position, 25 quiescent health zones and the strong mean-reversion statistic make it genuinely reachable, which is why it is not near zero and why it grows with horizon, but nothing in the response state can deliver it quickly without a vaccine.

**`plateau` (0.06 → 0.09).** Small for a structural reason, not an epidemiological one: see §5.4. It is non-zero only because the reference is uncertain — nodes A and B say a real multi-week decline is still the regime, and under those readings a stall at today's level *would* be a change.

### 6.2 Deaths

Change probabilities are at or below the cases values at every horizon (0.28 = 0.28, 0.33 ≤ 0.34, 0.38 ≤ 0.40, 0.42 ≤ 0.44) — the constraint that deaths should not change regime before cases was checked and did not have to be imposed. The substantive reasons: the deaths band is wider (k = 0.21 vs 0.20) because the series is genuinely noisier, and the lag echo pulls the deaths mean down by 0.021.

**`reacceleration` (0.14 → 0.22)** is lower than for cases at every horizon because the deaths band is wider: at +4 it would take **more than 352 confirmed deaths in a week** (228 × e^0.4347) against 228 now and a maximum of 356 in any non-dump week.

**`peak_decline` is relatively higher than cases' at +1 (0.08 vs 0.06)** — the deliberate non-monotonicity produced by the lag echo. The anchor week's deaths rose 7.0 log points more than its cases, and 29.8 % of confirmed deaths arrive through the lagging treatment-centre channel, so part of that over-shoot is owed back in the very next week.

**`plateau` (0.06 → 0.09)** is small for the same structural reason as for cases. The substantive caution on this metric is in the other direction: with **70.2 %** of confirmed deaths detected *by* post-mortem swab, the death curve tracks swab coverage as much as mortality. 27 unswabbed bodies in Ituri on 1 October and families removing bodies at Beni are a direct mechanism for the death curve to fall for the wrong reason — which is why `SIGMA_OBS(deaths)` is 0.12 rather than 0.09.

### 6.3 Sensitivity — the three judgements that could move these numbers

Reference-node weights (cases; `continued / plateau / peak_decline / reacceleration` at +1…+4):

| node weights A/B/C/D | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **0.25/0.25/0.35/0.15 USED** | **0.72/0.06/0.06/0.16** | **0.66/0.08/0.07/0.19** | **0.60/0.09/0.09/0.22** | **0.56/0.09/0.11/0.24** |
| 0.45/0.30/0.20/0.05 "the decline is still the regime" | 0.71/0.08/0.04/0.17 | 0.64/0.10/0.05/0.21 | 0.59/0.11/0.06/0.24 | 0.54/0.12/0.07/0.27 |
| 0.00/0.00/1.00/0.00 "flat reading only" | 0.73/0.00/0.09/0.18 | 0.67/0.00/0.11/0.22 | 0.61/0.00/0.14/0.25 | 0.56/0.00/0.17/0.27 |
| 0.05/0.15/0.35/0.45 "the rise is the regime" | 0.73/0.06/0.08/0.13 | 0.68/0.08/0.09/0.15 | 0.62/0.08/0.12/0.18 | 0.58/0.09/0.14/0.19 |

Scenario weights (cases):

| weights S1/S2/S3/S4 | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| **0.20/0.34/0.29/0.17 USED** | **0.72/0.06/0.06/0.16** | **0.66/0.08/0.07/0.19** | **0.60/0.09/0.09/0.22** | **0.56/0.09/0.11/0.24** |
| 0.34/0.34/0.22/0.10 "turn-down still credible" | 0.74/0.06/0.08/0.12 | 0.69/0.07/0.10/0.14 | 0.63/0.08/0.14/0.15 | 0.58/0.09/0.17/0.16 |
| 0.15/0.55/0.20/0.10 "pure plateau" | 0.75/0.06/0.06/0.13 | 0.71/0.08/0.07/0.14 | 0.67/0.10/0.08/0.15 | 0.63/0.11/0.09/0.17 |
| 0.10/0.26/0.36/0.28 "rebound credible" | 0.68/0.06/0.04/0.22 | 0.61/0.07/0.04/0.28 | 0.55/0.08/0.05/0.32 | 0.51/0.09/0.06/0.34 |

Decision band k (cases):

| k | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| 0.15 | 0.60/0.07/0.10/0.23 | 0.54/0.08/0.11/0.27 | 0.48/0.09/0.13/0.30 | 0.44/0.10/0.15/0.31 |
| 0.17 (last round's value) | 0.65/0.06/0.09/0.20 | 0.59/0.08/0.09/0.24 | 0.53/0.09/0.11/0.27 | 0.49/0.10/0.13/0.28 |
| **0.20 USED (measured)** | **0.72/0.06/0.06/0.16** | **0.66/0.08/0.07/0.19** | **0.60/0.09/0.09/0.22** | **0.56/0.09/0.11/0.24** |
| 0.23 | 0.78/0.06/0.04/0.12 | 0.72/0.07/0.05/0.16 | 0.67/0.08/0.07/0.18 | 0.62/0.09/0.09/0.20 |

Three robust findings. First, **`reacceleration` exceeds `peak_decline` at every horizon in every variant except the two most down-tilted rows**, and it is the leading change mode in the used specification throughout — this is the round's conclusion and it does not depend on fine weight choices. Second, **`continued_trend` is modal everywhere in every variant**, which is a consequence of a flat reference plus a measured band, not of confidence about the epidemic. Third, **the band `k` is by far the most influential single parameter**: moving it across its defensible range swings `continued_trend` at +4 from 0.44 to 0.62. It was set by a mechanical estimator fixed before the anchor week was looked at, which is the only protection available against tuning it.

---

## 7. Verification of the previous round

The 09-29 round (`forecasts/turning_points/2026-09-29_full.csv`, anchor 2026-09-26, anchor week 395 cases / 202 deaths) set its +1 horizon at **2026-10-04**. The series ends 2026-10-02, so the closest complete weekly window is 2026-09-26…10-02 (two days short of that round's window) — stated explicitly because the comparison is slightly inexact.

| metric | prior ref = g₀·h_eff | prior band | observed Δ = ln(obs/anchor) | prior boundaries | **classified as** | probability that round assigned |
|---|---|---|---|---|---|---|
| cases | −0.1897 | 0.1817 | ln(453/395) = **+0.1370** | peak < −0.3714, mid −0.0948, reac > +0.1817 | **`plateau`** | **0.32** (its modal call was `continued_trend` 0.54) |
| deaths | −0.1548 | 0.2138 | ln(228/202) = **+0.1211** | peak < −0.3686, mid −0.0774, reac > +0.2138 | **`plateau`** | **0.26** (its modal call was `continued_trend` 0.54) |

**The prior round's modal call was wrong for both metrics.** It forecast the −15 %/week decline continuing; what happened was a stall and then a reversal, which its classifier scores as `plateau` — the regime it ranked second at 0.32 / 0.26. Both metrics came within 0.045 / 0.093 in log of its `reacceleration` threshold, which it had priced at **0.03 / 0.02**. Two rounds back, the 09-22 round's +2 horizon was also 2026-10-04; from its anchor week of 472 cases the realised Δ = ln(453/472) = −0.041 against ref −0.139 and band 0.198 falls in **`plateau`**, to which it gave 0.27 — also not its modal call (0.38 `continued_trend`). So the last two rounds both missed in the same way: **each extrapolated the most recent weekly move and each was corrected by mean reversion.**

**What I changed as a result.**

1. **The estimator that caused the miss was identified and replaced.** The 09-29 round set `g₀ = 0.75·(last WoW) + 0.25·(4-week slope)`. A backtest over 34 one-step pairs on all seven weekly phase grids (§3.5) ranks last-WoW persistence **last** of every simple predictor (RMSE 0.222) and the driftless random walk **first** (0.164). The reference is now built around zero, with the backtest winner carrying the largest node weight. Had this round repeated the old formula it would have reported g₀ = +0.115/wk and declared the outbreak to be growing at 12 %/week — the same over-fit, in the opposite direction.
2. **g₀ is no longer a point estimate.** Because the readings disagree by 0.30/wk and surveillance-bias work says change estimates are least stable at inflection points, the classifier is integrated over four weighted reference nodes (§5.3). This is what keeps `plateau` non-zero and `peak_decline` honest.
3. **The classifier was generalised.** The old form assumed ref < 0 and would have produced an empty `continued_trend` region had the reference turned positive. It now uses max/min anchors and reduces to the old form whenever ref < 0.
4. **A degeneracy correction was added** (§5.4), so that a "plateau" is not scored as a *change* when the curve is already flat. This is the direct cause of `plateau` falling from 0.32–0.41 to 0.06–0.09, and it is a correction to the *definition*, not a claim that levelling off became unlikely.
5. **The upside is no longer suppressed.** The 09-29 round cut `reacceleration` to 0.03 → 0.10 on the strength of two down-weeks and a clean effort-against-yield reading. That reading has now reversed, and the same test that justified the cut now justifies the restoration: `reacceleration` is 0.16 → 0.24 and is the leading change mode. The lesson I take from both misses is **symmetric**: do not let one week of evidence, in either direction, set the regime.
6. **The band was re-estimated, not carried.** k rose 0.17 → 0.20 (cases) and 0.20 → 0.21 (deaths) because the 19–25 September down-week is now inside the clean-week window. This works **against** the direction of this round's update: it makes every change regime harder to declare, including the `reacceleration` being argued for.
7. **The effort-against-yield test was made reproducible.** Last round it was asserted in prose. The 14 days of per-province samples and positives are now transcribed into the model script (`LAB`) and the comparison is computed by code, with the two published internal inconsistencies flagged rather than patched.

---

## 8. Leading indicators to watch (they would move this forecast fastest)

1. **National samples analysed per day against positivity.** 378/day at 17.1 % is what makes this round's read possible. Positivity holding above ~18 % on **fewer** than ~380 samples/day would mean detection is losing ground and would move mass from `continued_trend` to `reacceleration`; positivity falling below ~12 % on ≥450 samples/day would be the strongest available evidence that the uptick was noise.
2. **North Kivu — the province to watch now.** Positives 118 → 151, positivity 10.1 % → 14.5 % and 28.4 % on 2 October on 116 samples, contact follow-up 60.2 %, new health zone Alimbongo, case fatality 59.1 %. Three more days above ~30 confirmations, or any second new North Kivu health zone, would make `reacceleration` the modal change mode at +2 as well as +4. A recovery of NK contact follow-up above ~80 % sustained would do the opposite.
3. **Contact follow-up and ring opening in the epicentre.** NK ring opening 60.0 % and household decontamination 23.3 %; Ituri ring opening 53.8 % with a Bunia strike on 2 October. Resolution of the strike and a return of Ituri ring opening above ~80 % would be the clearest sign the response can still close chains inside the window.
4. **A second consecutive up-week.** 501 → 375 → 453. A week ending 10–11 October above ~470 would make two, which under Parag & Donnelly's asymmetry is about the earliest point at which resurgence becomes statistically resolvable for a pathogen with a ~15-day generation interval. Below ~400 and the mean-reversion reading (S1) is vindicated.
5. **The community post-mortem-swab share of confirmed deaths.** 70.4 % over 27 Sep – 2 Oct against 62.9 % the week before. A continued rise means detection is moving further behind transmission and argues for `reacceleration` in cases even if the death count itself stalls; a fall back below ~60 % would be a genuine ascertainment gain.
6. **Health zones crossing 42 days.** 12 at ≥42 days and 13 at 22–42 days on 29 September, against 64 ever affected. If most of the 13 cross 42 days through October without new zones opening, the national curve has a floor falling out from under it regardless of the epicentre.
7. **Any retrospective harmonisation.** One 22 July-scale dump inside the window registers as `reacceleration` with no epidemiological content at all; conversely, the Bunia strike or a pillar-wide reporting failure registers as `peak_decline` with none either.
8. **ERVEBO supply.** Stock-outs halted vaccination in Ituri (30 Sep–1 Oct) and persist in Tshopo. This cannot bend the national curve inside four weeks (SAGE: evidence insufficient, human efficacy unknown against BDBV), but a widening supply failure is a leading indicator of the logistics strain that *can*.
9. **Uganda (excluded).** The in-repo dashboard is 70 days stale with the outbreak declared over on 2026-07-28. A single confirmed case would re-open a formally closed chain; the salient regime there would be `reacceleration` from zero and Uganda would re-enter this forecast with its own 40 rows.

---

## 9. Key uncertainties

* **One up-week is one up-week.** The regime read rests on a single Saturday–Friday observation plus the effort-against-yield test. The test is strong and independent of the count series, but Parag & Donnelly's asymmetry says resurgence takes of the order of a generation time (~15 days) to confirm, and this series' lag-1 autocorrelation of −0.217 says single-week moves revert. That tension is exactly what the 0.54/0.46 scenario split and the four-node reference encode, and it is the largest irreducible uncertainty in the round.
* **The week-boundary is doing some of the work.** The 26 September spike (78 cases, 49 deaths) sits inside the anchor week on this grid. Excluding it, the rise is +16.7 % against the Saturday–Friday week before and +10.8 % against the Sunday-grid week to 26 September, rather than +21 %. The trailing-7 mean rose on six of the week's seven days, so the *direction* is robust; the *magnitude* is not.
* **The long-horizon spread is wide relative to the observed history.** §5.7: the model's +4 sd is 0.495 against an empirical 4-week RMSE of 0.186. The empirical figure comes from five overlapping windows in one regime and cannot bound four-week change in an outbreak that has reversed twice in six weeks, but a reader who disagrees should read the `k = 0.23` sensitivity row.
* **Two labels have swapped content since last round.** `continued_trend` now means "stays near the present flat level" and `plateau` has nearly vanished as a *change* category because the curve is already flat (§5.4). Comparing the two CSVs row by row without this in mind will mislead.
* **Contact-follow-up reporting is internally inconsistent.** INSP's key messages and surveillance sections disagreed on the rate — and on 28 and 29 September even on its *direction* — and the contact denominator moves by up to 9 % a day. The qualitative direction (far below the 95 % threshold, worst in North Kivu) is unambiguous; the exact level is not, so it informs scenario weights and is not used as a quantitative input.
* **Haut-Uélé and the small provinces are near the limits of the test.** Haut-Uélé analysed 16.7 samples/day and Bas-Uélé 6.1; their contribution to the national read is within noise either way. Sud Ubangi and South Kivu reported nothing new in the anchor week, so a silent chain there would be invisible until it is large.
