# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**forecast_date 2026-09-22 (Tuesday) · anchor 2026-09-19 (Saturday) · horizons +1…+4 = 2026-09-27, 2026-10-04, 2026-10-11, 2026-10-18**

| output | path |
|---|---|
| probabilities | `forecasts/turning_points/2026-09-22_full.csv` (40 rows, DRC only) |
| model / arithmetic | `forecasts/turning_points/2026-09-22_turning_point_model.py` |
| this file | sources, arithmetic, confounders, balance of forces, leading indicators, uncertainties |

**What this estimates.** The probability that the *shape* of the reported curve changes — a regime classification, **not** a case or death count, not spillover, not under-ascertainment. Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` versus the current (anchor) trajectory extrapolated to that date, not a cumulative "has a change emerged by +k". Probabilities are therefore not forced monotone across +1→+4.

---

## Headline

The direction of the forecast has **reversed** since the 2026-09-15 round. The newest complete reporting week, **2026-09-13…19, records 472 confirmed cases and 224 confirmed deaths against 596 and 300 the week before — −20.8 % and −25.3 %**, the sharpest one-week fall since the July harmonisation artifact. Cori Rt has gone **1.063 [0.978, 1.148] on 12 Sep → 0.833 [0.758, 0.908] on 19 Sep**, with the 95 % interval now entirely below 1; a Chow scan dates the break at **2 September** (slope −0.067/wk → −0.148/wk, F = 4.9).

**But this outbreak has done exactly this before, twice, and both times it reverted.** Rt fell to **0.811 [0.739, 0.883] on 27 August** — deeper and with a tighter interval than today's reading — and was back above 1 (1.063) within sixteen days; it also sat at 0.885 [0.809, 0.962] on 6 August before recovering. A sub-critical week is therefore *not* a novel event in this series and has twice failed to persist, which is the single most important piece of evidence against reading the anchor week as a confirmed peak.

Underneath, the composition has flipped again. **North Kivu — last week's engine — collapsed from 267 to 133 cases (−50 %)**, and that fall passes the effort-against-yield test: NK laboratory positivity **halved, 24.4 % → 12.1 %, on slightly *more* sampling per day (146 → 156)**. But **Ituri did not fall: 290 → 298 (+2.8 %) — on 39 % fewer swabs per day (306 → 187) at positivity that *rose* 14.1 % → 22.7 %.** That is the signature of detection narrowing, not of transmission falling, and it happens while WHO reports national capacity *expanding* to 26 laboratories and >4 700 samples/day. So roughly two thirds of the national curve is being held flat by a shrinking denominator.

The response state gives no lever able to *sustain* a steep decline for four more weeks: SAGE still rules out programmatic ERVEBO against Bundibugyo (efficacy "unknown"), North Kivu's standardised beds sit at **95.6 % occupancy**, its IPC scorecard returned **17.6 % on 18 Sep — the lowest ever recorded for the province**, its community alerts run at **35–67 % of expected**, and geographic expansion has not stopped (Dungu became the **63rd** affected health zone on 18 Sep; Sud Ubangi samples still awaiting INRB results on 19 Sep). WHO's own 13 September assessment is that the outbreak "remains uncontrolled, with transmission continuing to outpace response capacity".

The forecast therefore does **not** read the anchor week as a confirmed peak. The single most likely regime at +1 is still `continued_trend` (0.43 for cases), but the mass migrates over four weeks to **`plateau` (0.25 → 0.31)** and **`reacceleration` (0.20 → 0.34)**: i.e. the most likely way this curve changes shape is that the new decline *stops*, not that it deepens. `peak_decline` — a decline materially steeper than the one already in train — is the least likely change mode (0.12 → 0.08).

---

## 1. Sources

### 1.1 In-repo — every outbreak figure in this document traces here. No web figures for the current outbreak; no remembered numbers.

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths, daily, 2026-05-14 … **2026-09-18** (tail **7 614 / 3 676**). |
| `data/spread-summaries/spread_summary.json` (80 records) | INSP SitRep N°122–N°128 daily new confirmed cases with **provincial splits** and **community-swab / intra-CTE death splits**; provincial and health-zone cumulative records; WHO weekly external situation reports 17 (data as of 6 Sep) and **18 (data as of 13 Sep)**; country status records; the 22 Jul harmonisation statement. Supplies the anchor row **2026-09-19: 7 672 / 3 699**. |
| `data/npi-summaries/npi_summary.json` (178 records) | **per-province laboratory positives against samples analysed**, daily — the decisive effort-against-yield test. |
| `data/context-summaries/context_summary.json` (247 records) | alerts received / verified / validated; contact follow-up and its denominators; ring opening and IPC scorecards; point-of-entry completeness; post-mortem swab failures; WHO risk assessment; health-worker infections. |
| `data/pharma-summaries/pharma_summary.json` (105 records) | CTE/CT bed capacity and occupancy by province (19 Sep); ERVEBO allocation, SAGE position, frontline-vaccination roll-out. |
| `data/processed/uganda/*` | dashboard frozen at 2026-07-28; 0 new confirmed cases every day since 2026-06-21. |
| `reasoning/2026-09-15_turning-point-forecast-full.md`, `forecasts/turning_points/2026-{07-28…09-15}_full.csv` | prior rounds — used as a **prior and consistency check, not copied**. |

### 1.2 Reconciliation of the numeric CSV against the INSP SitRep text

Route 1: CSV cumulative-case increment vs INSP "new confirmed cases". Route 2: CSV cumulative-death increment vs INSP community-swab + intra-CTE deaths. Run by the model script:

| window | SitReps | reporting days checked | case mismatches | death mismatches |
|---|---|---|---|---|
| 2026-08-23 … 2026-09-18 | N°101 … N°127 | **25** | **0** | **0** |

Worked check on the anchor week (13–19 Sep). INSP daily new cases 58 + 87 + 59 + 71 + 66 + 73 + 58 = **472**; CSV increments 13–18 Sep sum to 414 and SitRep N°128 adds 58 → **472**. Deaths: community-swab 23 + 26 + 16 + 18 + 16 + 25 + 13 = **137**, intra-CTE 12 + 9 + 16 + 10 + 18 + 12 + 10 = **87**, total **224**, exactly the weekly cumulative difference 3 699 − 3 475.

**Extending the anchor past the CSV tail.** The CSV stops at 2026-09-18 (Friday), one day short of the Sunday–Saturday week. `spread_summary.json` carries INSP SitRep **N°128 for the reporting day of 19 September 2026: 58 new confirmed cases … taking the cumulative national total to 7 672 confirmed cases and 3 699 confirmed deaths (case fatality 48.2 %)**. That is the **same source** as the CSV (INSP daily SitRep), one day later — not a WHO-weekly figure spliced onto a daily series — so the anchor closes a complete week without mixing reporting systems. Provincial cumulative records on the same date: Ituri 5 913 / 2 703, North Kivu 1 402 / 850, Haut-Uélé 302 / 126, Tshopo 38 / 13, Bas-Uélé 7 / 4.

**Cross-check against the more authoritative source on a matching date.** WHO's weekly external situation report 18 carries "data as of 13 September 2026"; the CSV/SitRep level on 13 Sep is 7 258 / 3 510, and WHO's report-18 narrative for that date (Ituri's share "78 %", Nord-Kivu "highest incidence since the start of the outbreak", 13 of 62 affected health zones silent for 21 days) is consistent with the INSP provincial split for the same day. No date was reconciled across reporting systems.

**Retrospective harmonisations** remain netted out where they occur (22 Jul: +272 cases / +174 deaths in one day; single-case corrections on 15, 19 and 22 Aug), all verified verbatim in `spread_summary.json`. **No harmonisation event falls inside 2026-08-23…2026-09-19**, which is why the reconciliation shows zero mismatches.

### 1.3 Web sources — **methods and parameters only**, no current-outbreak figures (all accessed 2026-09-22)

| source | what is used |
|---|---|
| Cori A, Ferguson NM, Fraser C, Cauchemez S. *A new framework and software to estimate time-varying reproduction numbers during epidemics.* Am J Epidemiol 2013;178:1505–12. <https://pubmed.ncbi.nlm.nih.gov/24043437/> | instantaneous Rt, 7-day sliding window, Gamma(a = 1, b = 5) prior, w₀ = 0 |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months of the epidemic and forward projections.* NEJM 2014;371:1481–95. <https://pubmed.ncbi.nlm.nih.gov/25244186/> | serial interval **15.3 ± 9.3 d** → generation interval Γ(mean 15.3, sd 9.3), shape 2.707, scale 5.653 |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a, used in both directions (r → R and R → r) |
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | "resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease"; suppression "may be ascertained 5–10 times faster" → the detection **asymmetry** that lets a *down*-turn already visible in the data be treated as more resolvable at +1 than an up-turn would be |
| Viboud C, Simonsen L, Chowell G. *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* Epidemics 2016;15:27–37. <https://pubmed.ncbi.nlm.nih.gov/27266847/> | district-level EVD epidemics are **sub-exponential** (mean deceleration p = 0.59, range 0.14–0.97) → component growth rates get **mean-reverting AR(1)** dynamics, not extrapolation |
| Chowell G, Viboud C, Hyman JM, Simonsen L. *The Western Africa EVD epidemic exhibits both global exponential and local polynomial growth rates.* PLOS Curr Outbreaks 2015. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/> | licence to model the national curve as a sum of **asynchronous provincial components** |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/rsif/article/17/169/20200447/> | seven growth models fitted in real time to the **North Kivu** epidemic in a conflict setting; forecast error in exactly this setting is asymmetric to the **upside** |

---

## 2. Framing

### 2.1 Countries included

**DR Congo — INCLUDED.** `spread_summary.json` country record: `status = active`, most recent confirmed case **2026-09-19**, **63 of 167 health zones (37.7 %)** and 246 of 3 104 health areas (7.9 %) across **seven** provinces (Ituri 28/36, North Kivu 16/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16). INSP's key message for 19 Sep: Ituri, North Kivu, Haut-Uélé, Tshopo and Bas-Uélé each notified at least one confirmed case in the preceding seven days — "active and persistent community transmission".

### 2.2 Countries excluded, and why

* **Uganda — EXCLUDED, chain formally closed.** `spread_summary.json`: country record `status = ended`, last confirmed case **2026-06-21**; Africa CDC executive situation briefs record that *Uganda's Ministry of Health declared its outbreak over on 28 July 2026*, and WHO's external situation report 17 (data as of 6 Sep) lists Uganda's status as **ended**, cumulative unchanged at 20 confirmed cases / 2 deaths (+1 probable). The in-repo dashboard (`data/processed/uganda/`) shows **0 new confirmed cases on every one of the 38 days from 2026-06-21 to its last update 2026-07-28**, cumulative frozen at 20, 18 recoveries, **0 current admissions, 0 active contacts under follow-up**, 821 of 831 listed contacts having completed 21-day follow-up; `dashboard_updated_relative` reads "Updated 56 days ago". More than two full 42-day EVD periods have elapsed since the last case. There is no live series to anchor on and no ongoing transmission whose curve could change shape, so Uganda contributes no rows. *(This is the eighth consecutive round in which Uganda is out; it was last carried on 2026-07-28. Were it re-opened by a new confirmation, the salient regime for it would be `reacceleration` from a quiescent baseline — see §7 leading indicators.)*
* **France — EXCLUDED.** `status = ended`, a single imported case (2026-06-24), no local transmission; WHO report 17 lists status ended, one imported case, no death.
* **Germany — EXCLUDED.** A single imported **medevac** case (a humanitarian worker infected in Bunia, evacuated to a high-level isolation unit), no local transmission, no recorded onset/confirmation date. The record is carried `active` only because the evacuation fell in a reporting period; this is exactly the "single imported case" the brief instructs to exclude.

**→ 1 country × 2 metrics × 5 events × 4 horizons = 40 rows.**

### 2.3 Anchor

`anchor_date = 2026-09-19` (Saturday), closing the complete Sunday–Saturday week 2026-09-13…19: **7 672 cumulative confirmed cases, 3 699 cumulative confirmed deaths**, crude CFR **48.2 %**, cumulative recoveries **1 879** (pharma record, 19 Sep). Anchor-week incidence: **472 confirmed cases, 224 confirmed deaths**.

### 2.4 Horizons

The outbreak's weekly reporting week-ending is **Sunday**: WHO's external situation reports carry "data as of" 12 Jul, 9 Aug, 23 Aug, **6 Sep and 13 Sep 2026** — all Sundays — and WHO states its weekly alert aggregate for "7–13 September 2026". The four weekly week-endings on/after `forecast_date` 2026-09-22 are therefore:

| horizon | horizon_date | weekday | days_from_anchor | h_eff (weeks) |
|---|---|---|---|---|
| +1 | 2026-09-27 | Sunday | 8 | 1.143 |
| +2 | 2026-10-04 | Sunday | 15 | 2.143 |
| +3 | 2026-10-11 | Sunday | 22 | 3.143 |
| +4 | 2026-10-18 | Sunday | 29 | 4.143 |

The anchor window closes on a Saturday and the horizon weeks close on Sundays, so the first simulated step spans 8 days (handled explicitly as `span = 8/7` in the simulator).

### 2.5 The reference regime and the operational bands

`continued_trend` means the level tracks the reference path C₀·exp(g₀·h). The band is the **measured week-to-week reporting noise of this series**, so ordinary noise cannot be classified as a regime change. It is estimated on **clean weeks strictly before the anchor week** — so the band cannot be inflated by the very move it must classify — excluding the 22 Jul harmonisation dump week and its mechanical rebound:

* cases: sd of the WoW log ratio over the last 6 clean pre-anchor weeks = **0.1108** → k = **0.13**
* deaths: sd = **0.1594** → k = **0.17**
* band(h) = k·√h_eff → cases 0.139 / 0.190 / 0.230 / 0.265; deaths 0.182 / 0.249 / 0.301 / 0.346.

(The extra ~0.01–0.02 over the point estimate is a deliberate conservatism margin given only six clean weeks; it makes a regime change *harder*, not easier, to declare.)

---

## 3. Reading the dynamics

### 3.1 National weekly series (Sunday–Saturday), from cumulative endpoints

| week | cases | WoW | deaths | WoW |
|---|---|---|---|---|
| 19–25 Jul | 856 | — | 475 | — |
| 26 Jul–1 Aug | 548 | 0.640 | 252 | 0.531 |
| 2–8 Aug | 546 | 0.996 | 303 | 1.202 |
| 9–15 Aug | 651 | 1.192 | 365 | 1.205 |
| 16–22 Aug | 569 | 0.874 | 317 | 0.868 |
| 23–29 Aug | 527 | 0.926 | 269 | 0.849 |
| 30 Aug–5 Sep | 563 | 1.068 | 264 | 0.981 |
| 6–12 Sep | 596 | 1.059 | 300 | 1.136 |
| **13–19 Sep (anchor)** | **472** | **0.792** | **224** | **0.747** |

The anchor drop is **ln(472/596) = −0.233**, about **1.8 noise bands** for cases, and **ln(224/300) = −0.292**, about **1.7 bands** for deaths. Substantial for a single week — but a *single* week.

### 3.2 Growth-rate arithmetic (all computed in the model script)

| window ending 2026-09-19 | cases r | per week | doubling/halving | R (Wallinga–Lipsitch) | deaths r | per week |
|---|---|---|---|---|---|---|
| 10 d | −0.03394/d | −0.238 | −20.4 d | 0.562 | −0.05146/d | −0.360 |
| 14 d | −0.02411/d | −0.169 | −28.8 d | 0.673 | −0.04055/d | −0.284 |
| 21 d | −0.00875/d | −0.061 | −79.3 d | 0.872 | −0.01283/d | −0.090 |
| 28 d | −0.00177/d | −0.012 | −390.7 d | 0.973 | −0.00622/d | −0.044 |

Weekly-resolution log-linear slope (insensitive to within-week lumpiness): **cases −0.027/wk over the last 4 weeks, −0.025/wk over 5**; deaths −0.042/wk and −0.059/wk.

**Cori Rt (cases, 7-day window, Γ(15.3, 9.3) generation interval):**
0.885 [0.809, 0.960] on 29 Aug → 0.994 [0.912, 1.076] on 5 Sep → **1.063 [0.978, 1.148] on 12 Sep** → 0.942 [0.862, 1.022] on 16 Sep → **0.833 [0.758, 0.908] on 19 Sep.** The deaths Rt-proxy (same kernel; a lagging indicator, not a true renewal process) runs 0.869 → 1.038 → **0.792 [0.688, 0.895]**.

**Sub-critical excursions that reverted.** Scanning the whole series, the days on which the 95 % interval for Rt lies entirely below 1 are 5–7 Aug (minimum 0.885 [0.809, 0.962]), **24–31 Aug (minimum 0.811 [0.739, 0.883] on 27 Aug)** and **17–19 Sep (0.833 [0.758, 0.908])**. The late-August excursion was deeper and tighter than the present one and was followed by a return to 1.063 within sixteen days. Two sub-critical episodes in seven weeks, both reverting, is the empirical base rate this forecast is working against, and it is the main reason `peak_decline` carries less mass than `plateau` or `reacceleration` at every horizon.

**Chow break scan** on log daily incidence over the last 35 days: cases break **2026-09-02**, slope −0.067/wk → **−0.148/wk**, F = 4.9; deaths break **2026-09-05**, −0.119/wk → **−0.250/wk**, F = 5.0. Both F values are modest — the break is real but not sharp, consistent with a curve that is bending rather than snapping.

**Verdict on the state.** Cases: **decelerating, with one week of clear decline on top of a four-week near-plateau**. Deaths: **the same, one notch stronger and one notch noisier**, which is what a ~61 %-community-detected death series does when case detection moves. The honest characterisation is a *mildly declining* regime whose slope is not yet identified: the four defensible estimates of g₀ span −0.027 to −0.169/wk.

`g₀` is taken as the **Rt-implied weekly rate**, `g₀(cases) = −0.081/wk` (Rt 0.833) and `g₀(deaths) = −0.102/wk` (Rt-proxy 0.792). Rationale: Rt with a 7-day window on a ~15-day generation interval is the standard current-regime estimator and sits between the two extremes; neither the 14-day daily fit (which is essentially the one down-week) nor the 4-week weekly slope (which averages the down-week away) is defensible alone. §6 reports the sensitivity.

### 3.3 Provincial decomposition — the national number is a sum of three unsynchronised curves

Weekly provincial splits, from INSP daily SitRep splits, with days lacking a split filled from the same-day per-province laboratory positives (identical source, and the filled days reproduce the national daily totals exactly) and any residual allocated pro rata:

| week ending | Ituri | North Kivu | Haut-Uélé | Other | total |
|---|---|---|---|---|---|
| 29 Aug | 357 | 121 | 43 | 6 | 527 |
| 5 Sep | 354 | 172 | 33 | 4 | 563 |
| 12 Sep | 290 | 267 | 30 | 8 | 596 |
| **19 Sep** | **298** | **133** | **28** | **13** | **472** |

Week-over-week: Ituri 0.99 → 0.82 → **1.03**; North Kivu 1.43 → 1.55 → **0.50**; Haut-Uélé 0.76 → 0.92 → 0.93; Other (Tshopo, Bas-Uélé, Sud Ubangi) 4 → 8 → **13**.

**The entire national decline is North Kivu.** Ituri is flat, Haut-Uélé is drifting down, "Other" is rising (INSP describes Tshopo as *rebounding*: 7 → 11). The national −21 % is one province's −50 %, in the province whose weekly counts are the most volatile in the outbreak (121 → 172 → 267 → 133; sd of the log ratio ≈ 0.63, roughly five times the national noise band).

---

## 4. Confounder assessment — is the turn real, or a reporting artifact?

### 4.1 The decisive test: surveillance effort **against** yield

`npi_summary.json` publishes, per province per day, positives **and** samples analysed. Comparing the anchor week with the previous week's reported days:

| province | 6–12 Sep (reported days) | positives / samples | positivity | samples/day | 13–19 Sep | positives / samples | positivity | samples/day |
|---|---|---|---|---|---|---|---|---|
| **Ituri** | 4 d | 173 / 1 223 | **14.1 %** | 305.8 | 7 d | 298 / 1 311 | **22.7 %** | **187.3** |
| **North Kivu** | 4 d | 143 / 586 | **24.4 %** | 146.5 | 7 d | 133 / 1 095 | **12.1 %** | **156.4** |
| **Haut-Uélé** | 4 d | 17 / 279 | 6.1 % | 69.8 | 6 d | 28 / 144 | 19.4 % | 24.0 |

Three different signatures, three different readings:

* **North Kivu — the decline is largely REAL.** Positivity halved on *more* sampling per day. Falling yield on undiminished effort is the one pattern that cannot be produced by testing withdrawal.
* **Ituri — the flat line is an ASCERTAINMENT FLOOR, not a transmission reading.** Swabs per day fell **39 %** while positivity rose **8.6 points**. Fewer tests at higher yield is the classic signature of detection narrowing. It cannot be a capacity ceiling: WHO reports on 13 Sep that the network reached **26 active laboratories with combined capacity >4 700 samples/day**, up from 19 laboratories a month earlier, with a Ugandan mobile laboratory newly activated at Butembo. Ituri's 298 is therefore more likely a floor under the true number than a measurement of it.
* **Haut-Uélé — read with caution.** The earlier window is distorted by a single 236-sample day (10 Sep) against 8–45 on neighbouring days; the qualitative direction (fewer samples, higher positivity) matches Ituri but the arithmetic is too thin to lean on.

### 4.2 Artifacts that could *manufacture* the observed down-turn

* **Alert cascade degrading.** WHO for 7–13 Sep: **13 709 alerts (1 958/day), essentially unchanged** from 13 730 (1 961/day) the week before — so raw alerting has *not* fallen — but **verification fell 89.4 % → 82.9 %** and investigation of validated suspects **100 % → 95.6 %**, WHO concluding that "the decline across verification, investigation and isolation indicates gaps along the alert-management cascade". INSP's own daily validated-suspect counts swing 1 329 (17 Sep) → 360 (18 Sep) → 427 (19 Sep), with Ituri's validated suspects moving 1 058 → 232 in one day. The alert series cannot be read as a stable measure of detection effort, and on 19 Sep investigation coverage fell below 100 % (97.7 %) for the first time in this stretch.
* **North Kivu community case-finding is a third to two thirds of expected.** Community alerts notified 214/450 (47.6 %) on 14 Sep, 201/450 (44.6 %) on 15 Sep, **157/450 (34.9 %) on 16 Sep**, recovering only to 272/450 (60.4 %) and 300/450 (67 %) on 17–18 Sep; 19–31 % of targeted people engaged; persistent refusals of contact listing and decontamination at Butembo and Biena, threats against an IPC actor, denial of the disease. **So part of NK's −50 % may be detection failure** — which is why the NK positivity evidence is treated as *strong but not decisive*.
* **Contact-tracing denominators are unstable.** Contacts under follow-up 35 158 (14 Sep) → 32 094 → 29 873 → 31 902 → 30 541 → **32 958 (19 Sep)**, Ituri's own base moving 14 861 → 17 365 in a day; the published national follow-up rate fell **87.8 % → 79.9 %** on 19 Sep, INSP explicitly attributing the retreat to reporting completeness rather than field performance.
* **Pillar non-reporting.** Sud Ubangi's alert indicators "not available" on 14, 16 and 19 Sep; South Kivu absent from the provincial alert table for 18 Sep (six of seven provinces contributing); North Kivu's security pillar silent for 18 Sep; Ituri's community-engagement reporting covering **8/28 health zones on 17 Sep, 11/28 on 18 Sep, 13/28 on 19 Sep**; Haut-Uélé transmitting no continuity-of-care data on 19 Sep.
* **Post-mortem swab failure — deaths specifically.** 10 bodies left unswabbed at Fataki and Mandima on 15 Sep for want of inputs and teams and through family refusals; a body at the Uguro control point (Mahagi) validated but not swabbed on 14 Sep, only half the province's intercepted bodies swabbed that day; a body at CM Horizon (Makiso-Kisangani) unswabbed on 15 Sep for lack of a sampling team; a body at the PK10 control point (Isiro) forcibly recovered by the family before swabbing on 17 Sep. With **61.2 % of the anchor week's confirmed deaths detected *by* post-mortem swab (137 of 224)**, a swab failure removes a case *and* a death together.

### 4.3 Artifacts that could *manufacture* a re-acceleration

* **Retrospective harmonisation dumps.** The 22 Jul event added **+272 cases / +174 deaths in one day** onto a ~580-case week ("the large increases in the cumulative figures resulted mainly from the integration of the harmonised Ituri and North Kivu provincial databases"), with single-case corrections on 15, 19 and 22 Aug. The mechanism is live; modelled as a 10 %/wk positive shock of mean +25 %.
* **An Ituri swabbing recovery.** If Ituri sampling returns toward its early-September level at unchanged transmission, **reported** Ituri cases rise mechanically. Modelled explicitly as an Ituri-component ascertainment shock: +14 % with probability 0.22, −11 % with probability 0.12.
* **A new focus opening.** Dungu (Haut-Uélé) became the 63rd affected health zone on 18 Sep; Sud Ubangi became the seventh province on 10 Sep and samples around two further community deaths there were still awaiting INRB results on 18–19 Sep. Modelled as a 13 %/wk Poisson(12) addition to the "Other" component.

### 4.4 Response capacity — what could and could not bend the curve in four weeks

* **No pharmaceutical lever.** WHO SAGE, reviewing additional evidence on 19 Aug 2026, concluded that evidence remains insufficient to support programmatic ERVEBO use for Bundibugyo virus disease and that **its efficacy against BVD in humans remains unknown**, recommending use only within a research protocol. Delivery is confined to **frontline staff**: Tshopo 3 576/11 703 (30.6 %) on 19 Sep with adherence as low as 11 % at Lubunga, Bas-Uélé 987 doses given, and an Ituri launch at the Grand Laboratoire of Bunia on **19 Sep** with MSF support. Nothing ring-based; nothing in North Kivu's hot zones. Unlike a Zaire-ebolavirus outbreak, there is no vaccine able to bend this curve inside the horizon.
* **Beds: Ituri relieved, North Kivu saturated.** 19 Sep: Ituri **439 patients for 1 015 beds (43.3 %)** — a genuine, material improvement on the August squeeze; North Kivu **376 patients of whom 218 in standardised structures for 228 beds (95.6 %), "close to saturation"**; Haut-Uélé 60/138 (43.5 %); Tshopo 11/31 (35.5 %). Patients managed outside a treatment centre keep transmitting, so NK retains the mechanism that produced its September surge.
* **IPC diverging.** Ituri ring opening improved from 24/77 (31.2 %) on 9 Sep and 25/61 (41.0 %) on 13 Sep to **29/41 (70.7 %) on 17 Sep, 61.3 % on 18 Sep and 62.0 % on 19 Sep**, with decontamination around the rings actually opened at 88–99 % — a real downward force. North Kivu ran the other way: 11/49 identified households decontaminated (22.4 %) on 17 Sep, 5/15 (33.3 %) on 18 Sep, and **12 scorecard assessments on 18 Sep returning a mean of 17.6 %, the lowest yet reported for the province**, with Biena, Masereka, Kyondo, Mabalako and Vuhovi still uncovered by decontamination teams for want of training and motivation.
* **Health-care-associated transmission persists.** WHO for 13 Sep: **167 confirmed infections and 47 deaths among health-care workers**, unchanged from the previous week, "a major concern"; INSP confirmed the 7th and 8th frontline providers in Tshopo on 18 Sep.
* **WHO's own verdict (13 Sep).** The outbreak "remains uncontrolled, with transmission continuing to outpace response capacity … persistent community deaths, geographic expansion and gaps in contact follow-up indicate continued undetected community transmission". This is the single most important qualitative input against reading the anchor week as a confirmed peak.

**Net.** The down-forces are real but narrow (one province's genuine decline, Ituri beds and rings); the up-forces are structural and broad (no vaccine, NK saturated and under-covered, expansion continuing, Ituri detection narrowing, harmonisation risk). The reported curve is also being pushed *down* by measurement in Ituri at the same time as it is pushed down by transmission in North Kivu — so the observed −21 % overstates the true fall.

---

## 5. How the probabilities are formed

**Simulator.** The national weekly total is the sum of four asynchronous components (Ituri, North Kivu, Haut-Uélé, Other), each with a mean-reverting AR(1) on its weekly log-growth — mean reversion rather than extrapolation because district-level EVD growth is sub-exponential (Viboud 2016, mean deceleration p = 0.59), and asynchronous components because the national curve is demonstrably a sum of unsynchronised provincial curves (Chowell 2015, and §3.3 above). 200 000 paths, seed 20260922; the simulated anchor level reproduces the observed 472 exactly.

Component settings and their evidence:

| component | start level | g₀ | AR(1) mean m | m sd | φ | σ | why |
|---|---|---|---|---|---|---|---|
| Ituri | 298 | −0.040 | −0.050 | 0.105 | 0.55 | 0.14 | 3-week slope −0.086/wk but last step +0.03; testing narrowed 39 % at rising positivity, so the reported level is ascertainment-capped; beds and rings genuinely improving, so a real decline must remain reachable |
| North Kivu | 133 | −0.250 | 0.000 | 0.180 | 0.45 | 0.38 | positivity halved (real decline) against WHO's 13 Sep "sharp and sustained increase", CTE 95.6 %, alerts 35–67 % of expected, IPC scorecard 17.6 % — centred on zero with a wide spread and the largest shock variance in the model |
| Haut-Uélé | 28 | −0.060 | 0.000 | 0.150 | 0.50 | 0.32 | 43 → 33 → 30 → 28, but Pawa +375 % over 21 days and Dungu newly affected on 18 Sep |
| Other | 13 | +0.250 | +0.100 | 0.200 | 0.40 | 0.45 | Tshopo "rebound" 7 → 11, Bas-Uélé sporadic, Sud Ubangi results awaited |

Reporting artifacts on the weekly total: harmonisation dump (p = 0.10, +25 % ± 15 %), pillar non-reporting (p = 0.13, −15 % ± 10 %), new focus (p = 0.13, Poisson 12), Ituri ascertainment recovery/narrowing (p = 0.22 / 0.12). Deaths are coupled as D_w = ρ_w·(0.612·C_w + 0.388·C_{w−1}) — the **0.612 same-week share is the anchor week's community-swab share of confirmed deaths (137/224)**, because for a community death confirmed by post-mortem swab the death *is* the detection event; ρ at the anchor is 0.431 with sd(log ρ) = 0.109 over the last six weeks, AR(1) φ = 0.45, plus swab-failure (p = 0.16, −10 %) and CTE death catch-up (p = 0.08, +10 %) shocks.

**Classifier.** At each horizon endpoint, with Δ = ln(L/C₀), ref = g₀·h_eff and band = k·√h_eff:

* `reacceleration` ⇔ **Δ > band** and endpoint growth > g₀ + 0.5k — i.e. a **net rise above now larger than the reporting noise**, not merely a level above a declining reference. *This is a change from last round's fixed "+10 % above now" rule, and it matters: with g₀ now negative, a fixed 10 % threshold would have labelled an essentially flat curve a re-acceleration. Under the brief's definitions a curve that merely levels off is a `plateau`.*
* `peak_decline` ⇔ Δ − ref < −band, endpoint falling, and the level ≤ 95 % of the path's own running maximum before the endpoint (so a peak really has been passed).
* Everything else splits between `continued_trend` and `plateau` by band membership, with the genuinely **confounded** overlap shared explicitly: the two hypotheses are separated by exactly |g₀|·h_eff in log space, so s = |ref|/band, ω = exp(−s²/2), P(plateau | confounded) = 0.25·ω. A hard partition would dump all confounded mass into `continued_trend` and report P(plateau) ≈ 0, which would wrongly read as confidence that the curve will not level off.

Diagnostics actually produced (cases): s = 0.66 / 0.91 / 1.10 / 1.26, ω = 0.80 / 0.66 / 0.55 / 0.45, confounded mass 0.37 / 0.26 / 0.18 / 0.13. Deaths: s = 0.64 / 0.88 / 1.07 / 1.22, confounded mass 0.54 / 0.38 / 0.28 / 0.20 — the death series is much more confounded at short horizons, which is why its `continued_trend` mass stays higher.

**+1 peak damping.** Last round a quarter of the +1 `peak_decline` mass was reassigned to `plateau`, because a single down-week cannot establish "a clear peak followed by sustained decline". That damping is **reduced to 0.15 this round**: the candidate peak week (6–12 Sep, 596 cases) is now *already in the observed data* and the anchor week is *already* a 21 % down-week, so a second down-week at +1 would confirm rather than propose a turn — and Parag & Donnelly find suppression is ascertainable "5–10 times faster" than resurgence.

**Lag constraint.** Deaths lag cases by ~1–3 weeks and ~61 % of confirmed deaths *are* the detection event for their own case, so the death curve cannot change regime before the case curve. P(any_substantial_change | deaths, h) ≤ P(any_substantial_change | cases, h) is enforced at every horizon; it did not bind this round (0.45 ≤ 0.57, 0.47 ≤ 0.62, 0.56 ≤ 0.68, 0.64 ≤ 0.73).

---

## 6. The numbers, and the balance of forces behind each

| metric | h | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-09-27) | 0.43 | **0.57** | 0.25 | 0.12 | 0.20 |
| cases | +2 (2026-10-04) | 0.38 | **0.62** | 0.27 | 0.11 | 0.24 |
| cases | +3 (2026-10-11) | 0.32 | **0.68** | 0.29 | 0.09 | 0.30 |
| cases | +4 (2026-10-18) | 0.27 | **0.73** | 0.31 | 0.08 | 0.34 |
| deaths | +1 | 0.55 | **0.45** | 0.31 | 0.03 | 0.11 |
| deaths | +2 | 0.53 | **0.47** | 0.27 | 0.10 | 0.10 |
| deaths | +3 | 0.44 | **0.56** | 0.32 | 0.07 | 0.17 |
| deaths | +4 | 0.36 | **0.64** | 0.35 | 0.06 | 0.23 |

**Cases +1 (0.43 continued / 0.57 change).** Only eight days from the anchor and one weekly step. The mild decline persisting is the single most likely outcome, and `continued_trend` is the modal regime. Against it: the decline rests on one province whose weekly log-ratio sd is ~0.64, and Ituri's reported flatness is held down by a 39 % fall in swabs. `plateau` (0.25) already exceeds `reacceleration` (0.20) because the shortest path to a shape change is simply that NK's drop does not repeat.

**Cases +2 to +4 (change 0.62 → 0.73).** The probability that the *current* slope is still the operative one decays because nothing in the response state can hold a −8 %/wk decline for a month: no vaccine lever, NK beds at 95.6 % and IPC at 17.6 %, community alerting at a third to two thirds of expected, and expansion continuing into Dungu and (pending) Sud Ubangi. `reacceleration` overtakes `plateau` at +3 (0.30 vs 0.29) and leads at +4 (0.34 vs 0.31), driven by three concrete mechanisms rather than by drift: an Ituri swabbing recovery that raises *reported* cases with no change in transmission; NK's demonstrated capacity to go 121 → 267 in three weeks with the same saturated CTEs still in place; and the live harmonisation-dump mechanism.

**Cases `peak_decline` (0.12 → 0.08), the least likely change mode and deliberately so.** The reference regime *already* declines at −8 %/wk, so `peak_decline` here means a decline **materially steeper than the one in train** — the kind seen when control genuinely takes hold (20–40 %/wk). Four weeks is enough time for that, and Ituri's improving rings and relieved beds plus NK's halved positivity make it possible, which is why it is not near zero. But WHO's own 13 September verdict is that transmission "continues to outpace response capacity", there is no vaccine, and the largest single driver of the observed fall is a province whose case-finding is simultaneously deteriorating. The probability declines slightly with horizon because a steeper-than-reference decline is progressively harder to sustain against the reference's own compounding.

**Deaths.** Lower change probabilities at every horizon than cases, as required, and for a substantive reason as well as a formal one: the death band is wider (k = 0.17 vs 0.13) and the confounded mass is much larger (0.54 at +1 vs 0.37), so the death series simply cannot discriminate `continued_trend` from `plateau` at short lead. `peak_decline` is very low at +1 (0.03): with 61 % of deaths detected by post-mortem swab, a *steeper* death decline within eight days would mostly mean swabbing had stopped, not that mortality had. The +2 value (0.10) exceeds +1 and +3 — a legitimate non-monotonicity, reflecting the ~1–3-week case-to-death lag placing the echo of the anchor week's case drop squarely in the +2 window, after which case-driven reversion pulls deaths back up. `plateau` is the largest change mode at every horizon (0.27–0.35): the most likely thing the death curve does is stop falling.

**Sensitivity to g₀ — the one judgement that could move these numbers.** Re-running the classifier over the four defensible reference slopes:

| g₀ (cases) | source | any_substantial_change +1…+4 | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| −0.027/wk | 4-week weekly slope | 0.58 0.63 0.68 0.71 | 0.20→0.25 | 0.19→0.15 | 0.20→0.32 |
| −0.061/wk | 21-day daily fit | 0.57 0.62 0.67 0.71 | 0.23→0.28 | 0.14→0.10 | 0.20→0.33 |
| **−0.081/wk** | **Rt-implied (used)** | **0.57 0.62 0.68 0.73** | **0.25→0.31** | **0.12→0.08** | **0.20→0.34** |
| −0.169/wk | 14-day daily fit | 0.63 0.74 0.82 0.87 | 0.38→0.49 | 0.05→0.02 | 0.20→0.36 |

The **headline is robust**: P(any substantial change) is 0.57–0.63 at +1 and 0.71–0.87 at +4 across the whole range, and `reacceleration` barely moves at all. What the choice of g₀ trades is only the split between `plateau` and `peak_decline` — steeper reference ⇒ less room for a steeper-still decline. The chosen middle value is the least committal of the four.

---

## 7. Leading indicators to watch (they would move this forecast fastest)

1. **Ituri samples analysed per day.** The single most informative number in the outbreak right now. A return toward ~300/day with positivity falling back below ~15 % would mean the Ituri plateau was real and detection has recovered → shift mass from `reacceleration` to `continued_trend`/`peak_decline`. A return toward ~300/day with positivity *staying* above 20 % would mean the plateau was an ascertainment floor and the true Ituri curve is higher than reported → shift hard to `reacceleration`.
2. **A second and third North Kivu down-week** (13–19 Sep was the first). Two more weeks below ~140 with positivity at or below 12 % would convert the anchor week from a candidate peak into an established one; a bounce back above ~220 would be the clearest single `reacceleration` trigger, and NK has done exactly that twice in four weeks.
3. **North Kivu community-alert coverage and the IPC scorecard.** 35–67 % of expected alerts and a 17.6 % mean scorecard are incompatible with a durable NK decline. Sustained recovery above ~80 % of expected alerts would make the NK fall credible; further deterioration would mean the fall is partly invisibility.
4. **Alert verification and investigation rates.** 82.9 % verification and 95.6 % investigation for 7–13 Sep, and investigation dropping below 100 % on 19 Sep, are the mechanical route to an artifactual decline. Recovery toward ≥95 %/100 % would firm up whatever the counts then show.
5. **Sud Ubangi's pending INRB results and Dungu's follow-on cases.** Two community deaths in Sud Ubangi were awaiting results on 18–19 Sep; Dungu entered the list on 18 Sep. Confirmed onward transmission in either — especially in a province bordering CAR and the Republic of the Congo — adds a new component and directly raises `reacceleration`.
6. **Post-mortem swab coverage.** With 61 % of confirmed deaths detected by swab, the death series tracks swab coverage as much as mortality. Continued unswabbed bodies at Fataki/Mandima would depress the death curve independently of transmission.
7. **North Kivu bed availability.** 218 patients in 228 standardised beds leaves no headroom; any new NK cluster is managed outside isolation by construction. New CTE/CT capacity at Butembo/Katwa would be the first genuine downward structural change in that province.
8. **Uganda (excluded).** A single confirmed case in Uganda would re-open a formally closed chain; the salient regime there would be `reacceleration` from zero, and Uganda would re-enter this forecast with its own 40 rows.

## 8. Key uncertainties

* **One week is one week.** The entire regime re-read rests on a single Sunday–Saturday observation, itself dominated by one volatile province. Parag & Donnelly's asymmetry argues a down-turn is resolvable faster than an up-turn, but not from n = 1.
* **Ituri's flat line is not a measurement.** With swabs down 39 % at rising positivity, the true Ituri incidence is not identified by these data. If Ituri is in fact still growing slowly, the national curve is already understated and the +3/+4 `reacceleration` probabilities are too low.
* **North Kivu's positivity signal could be sample-mix.** NK carries ~13 000 contacts under follow-up; a shift in the swab mix toward low-yield contact testing would lower positivity without lowering transmission. The positivity test is the best available evidence but it is not clean.
* **g₀ is unidentified within a factor of six** (−0.027 to −0.169/wk). §6 bounds the consequence; the headline survives, the plateau/peak split does not.
* **The harmonisation mechanism has not been retired.** One 22 July-scale dump inside the horizon would register as a `reacceleration` with no epidemiological content whatever.
* **Right-truncation is handled but not eliminated.** The anchor closes a complete week of final SitReps, but INSP has previously added retrospective cases to *cumulative* totals; if the 13–19 Sep week is later revised upward, part of the observed −21 % disappears.
* **A regime change is not a count.** A high P(plateau) says the curve stops falling, not that incidence is low; at 472 confirmed cases and 224 confirmed deaths a week, a plateau is a bad outcome, not a good one.

---

*Reproduce with:* `python3 forecasts/turning_points/2026-09-22_turning_point_model.py` — prints the country scope, the source reconciliation, the weekly table, the growth/Rt panel, the Chow scan, the provincial decomposition, the effort-against-yield test, the death coupling, the confounder ledger, the simulation quantiles, the classification diagnostics, the g₀ sensitivity, the coherence self-check, and writes the CSV.
