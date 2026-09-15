# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**forecast_date 2026-09-15 (Tuesday) · anchor 2026-09-12 (Saturday) · horizons +1…+4 = 2026-09-20, -09-27, -10-04, -10-11**

| output | path |
|---|---|
| probabilities | `forecasts/turning_points/2026-09-15_full.csv` (40 rows, DRC only) |
| model / arithmetic | `forecasts/turning_points/2026-09-15_turning_point_model.py` |
| this file | sources, arithmetic, confounders, balance of forces, leading indicators, uncertainties |

**What this estimates.** The probability that the *shape* of the reported curve changes — a regime classification, **not** a case or death count, not spillover, not under-ascertainment. Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` versus the current (anchor) trajectory, not a cumulative "has a change emerged by +k". Probabilities are therefore not forced monotone across +1→+4.

---

**Headline.** The mid-August decline is over and the national curve has turned **slowly but unambiguously upward**: weekly confirmed cases 527 → 563 → **596** (6–12 Sep), Cori Rt **1.068** [0.984, 1.155] at the anchor, a Chow break dated **29 Aug** flipping the log-linear slope from −0.198/wk to **+0.072/wk** (F = 52.1). Underneath the near-flat aggregate the composition has changed decisively: **Ituri is falling** (354 → 299, −16.9 %/wk) while **North Kivu is compounding** (114 → 172 → **261**, +41.7 %/wk sustained over two weeks), lifting NK's share from 20.8 % to **43.8 %** in four weeks. The NK rise is **not** a testing artifact — its laboratory positivity roughly **doubled (11.8 % → 23.5 %) on 25.6 % *fewer* samples** — and it is happening *despite* NK community-alert coverage running at ~54 % of expected. With NK's CTE/CT at **150 % occupancy, no bed at Butembo or Katwa, 49 % of patients cared for outside a CTE**, and SAGE having ruled out programmatic ERVEBO use against Bundibugyo, there is no lever able to bend the epicentre-in-waiting inside four weeks. The salient regime change remains **re-acceleration**, and it is now the single most likely change mode at every horizon.

---

## 1. Sources

### 1.1 In-repo — every outbreak figure in this document traces here. No web figures for the current outbreak; no remembered numbers.

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths, daily, 2026-05-14 … **2026-09-12**. Anchor row: **7 200 / 3 475**. |
| `data/spread-summaries/spread_summary.json` (79 records) | INSP SitRep N°091–N°121 daily new confirmed cases with **provincial splits** and **community-swab / intra-CTE death splits**; country, province and health-zone status records; the 22 Jul harmonisation statement; WHO external situation report 17. |
| `data/context-summaries/context_summary.json` (231 records) | daily alerts received / verified / validated; contact follow-up by province; NK community-alert coverage; pillar non-reporting; point-of-entry completeness and post-mortem swab failure. |
| `data/npi-summaries/npi_summary.json` (174 records) | **per-province laboratory positives against samples analysed**, daily — the decisive surveillance-effort-against-yield test. |
| `data/pharma-summaries/pharma_summary.json` (103 records) | CTE/CT bed capacity and occupancy by province; ERVEBO allocation, SAGE position, and the Buta stockout. |
| `data/processed/uganda/*` | dashboard frozen at 2026-07-28; 0 new confirmed cases every day since 2026-06-21. |
| `reasoning/2026-09-08_turning-point-forecast-full.md`, `forecasts/turning_points/2026-{07-28…09-08}_full.csv` | prior rounds — used as a **prior and consistency check, not copied**. |

### 1.2 Reconciliation of the numeric CSV tail against the INSP SitRep text

Route 1: CSV cumulative-case increment vs INSP "new confirmed cases". Route 2: CSV cumulative-death increment vs INSP community-swab + intra-CTE deaths.

| window | SitReps | case mismatches | death mismatches |
|---|---|---|---|
| 2026-08-23 … 2026-09-12 (20 reporting days) | N°101 … N°121 | **0** | **0** (7–12 Sep, where the split is published) |

Worked check on the anchor week: INSP daily new cases 7–12 Sep = 71 + 86 + 99 + 80 + 91 + 87 = **514**; CSV increments over the same six days = **514**. Deaths: community-swab 31 + 19 + 29 + 31 + 32 + 28 = **170**, intra-CTE 10 + 24 + 10 + 18 + 7 + 10 = **79**, total **249**; CSV death increments = 41 + 43 + 39 + 49 + 39 + 38 = **249**.

**2026-09-06 has no INSP SitRep in the repo (N°115 absent).** The CSV carries 6 686 / 3 226 for that date, and `spread_summary.json` records *"WHO's weekly external situation report 17, with data as of 6 September 2026, records 6 686 cumulative confirmed cases and 3 226 confirmed deaths (case fatality 48.3 %)"* — an exact match **on a matching date**, so the level reconciles against the more authoritative WHO source without any WHO-weekly / INSP-daily mixing.

**Retrospective harmonisations netted out of the week they landed in** (so weekly totals measure *notification*, not bookkeeping) — all four verified verbatim in `spread_summary.json`:

| date | CSV Δ | INSP "new" | harmonisation netted | INSP wording |
|---|---|---|---|---|
| 2026-07-22 | +369 / +236 | 97 / 62 | **−272 cases / −174 deaths** | "the large increases in the cumulative figures resulted mainly from the integration of the harmonised Ituri and North Kivu provincial databases and did not reflect the notifications of the previous 24 hours alone" |
| 2026-08-15 | +102 | 101 | −1 case | footnote: one Makiso-Kisangani case of 14 Aug omitted from N°092 |
| 2026-08-19 | +82 | 81 | −1 case | Tshopo harmonisation 14 → 15 (one retrospective case) |
| 2026-08-22 | +56 | 55 | −1 case | "one additional confirmed case was added to the Haut-Uélé cumulative following data correction and reconciliation and is not counted among the day's 55 new confirmations" |

### 1.3 Web sources — **methods and parameters only**, no current-outbreak figures

| source | what is used |
|---|---|
| Cori A, Ferguson NM, Fraser C, Cauchemez S. *A new framework and software to estimate time-varying reproduction numbers during epidemics.* Am J Epidemiol 2013;178:1505–12. <https://pubmed.ncbi.nlm.nih.gov/24043437/> | instantaneous Rt, 7-day sliding window, Gamma(a = 1, b = 5) prior, w₀ = 0 |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371:1481–95. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | verbatim: *"The estimated mean (±SD) serial interval was 15.3±9.3 days"* → generation interval Γ(mean 15.3 d, sd 9.3 d); *"The mean time to death after admission to the hospital was 4.2±6.4 days"* |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a for a gamma generation interval |
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | verbatim: *"resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease"*; *"epidemic suppression … may be ascertained 5–10 times faster"* → the detection asymmetry that keeps +1 conservative |
| Chowell G, Viboud C, Hyman JM, Simonsen L. *The Western Africa EVD epidemic exhibits both global exponential and local polynomial growth rates.* PLOS Curr Outbreaks 2015. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/> | licence to model the national curve as a sum of **asynchronous provincial components** |
| Viboud C, Simonsen L, Chowell G. *A generalized-growth model to characterize the early ascending phase of infectious disease outbreaks.* Epidemics 2016;15:27–37. <https://pubmed.ncbi.nlm.nih.gov/27266847/> | EVD district epidemics are sub-exponential (mean deceleration p = 0.59) → components get **mean-reverting AR(1)** growth, not extrapolation |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in DRC.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/doi/10.1098/rsif.2020.0447> | every model in that DRC ensemble missed the Feb-2019 **North Kivu** resurgence → error in this exact setting is asymmetric to the **upside** |
| Hsieh Y-H. Richards-model turning-point taxonomy. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/> | a re-acceleration is itself a turning point, not the absence of one |

All web sources accessed 2026-09-15; none supplies an outbreak figure.

---

## 2. Framing

### 2.1 Countries included

**DR Congo — INCLUDED.** `spread_summary.json` country record: `status = active`, most recent confirmed case **2026-09-12**, **62 of 167 health zones (37.1 %)** across **seven** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé and — newly, 10 Sep — Sud Ubangi). Sustained and still geographically expanding transmission.

### 2.2 Countries excluded, and why

* **Uganda — EXCLUDED, chain formally closed.** `spread_summary.json` (Africa CDC executive situation briefs No. 75 and No. 76): *"Uganda's Ministry of Health declared its outbreak over on 28 July 2026 so that Uganda's figures are retained only as historical cumulative totals."* The country record carries `status = ended` with last confirmed case **2026-06-21**; both province records (Kampala, Wakiso) are `ended`. The in-repo dashboard (`data/processed/uganda/`) shows **0 new confirmed cases on every one of the 38 days from 2026-06-21 to its last update 2026-07-28**, with cumulative frozen at 20 confirmed cases / 2 deaths, 18 recoveries, **0 current admissions, 0 active contacts under follow-up**, and 821 of 831 listed contacts having completed 21-day follow-up. Two full 42-day EVD periods have elapsed since the last case. There is no live series to anchor on and no ongoing transmission whose curve could change shape. This is the seventh consecutive round in which Uganda is out (it was last carried on 2026-07-28).
* **France — EXCLUDED.** `status = ended`, a single imported case (2026-06-24), no local transmission.
* **Germany — EXCLUDED.** A single imported **medevac** case — a US humanitarian worker infected in Bunia and evacuated to the high-level isolation unit at Frankfurt University Hospital — with no local transmission, no recorded onset/confirmation date, and Germany absent from WHO's country summary table. The record is carried `active` only because the evacuation fell in the reporting period; it is exactly the "single imported case" the brief instructs to exclude.

**→ 1 country × 2 metrics × 5 events × 4 horizons = 40 rows.**

### 2.3 Anchor

`anchor_date = 2026-09-12` (Saturday), the last day of the reliable national series and the reporting day of INSP SitRep N°121: **7 200 cumulative confirmed cases, 3 475 cumulative confirmed deaths**, crude CFR **48.3 %**. Cumulative recoveries 1 712 (pharma record, 12 Sep).

### 2.4 Horizons

The outbreak's weekly reporting week-ending is **Sunday**: WHO's external situation reports carry "data as of" 12 Jul, 9 Aug, 23 Aug and 6 Sep 2026 — all Sundays — and WHO's own weekly alert aggregate is stated for "31 August – 6 September 2026". So the four weekly week-endings on/after `forecast_date` 2026-09-15 are:

| horizon | horizon_date | weekday | days_from_anchor |
|---|---|---|---|
| +1 | 2026-09-20 | Sunday | 8 |
| +2 | 2026-09-27 | Sunday | 15 |
| +3 | 2026-10-04 | Sunday | 22 |
| +4 | 2026-10-11 | Sunday | 29 |

The anchor window **2026-09-06 … 2026-09-12 is a complete 7-day Sunday–Saturday week** — unlike the 2026-09-08 round, which had to work from a 6-of-7 week. That removes one source of right-truncation bias present last round.

### 2.5 The reference regime and the operational bands

`continued_trend` is defined as the level tracking the reference path C₀·exp(g₀·h). The band is set to the **measured week-to-week reporting noise of this series**, so ordinary noise cannot be classified as a regime change:

* cases: sd of the WoW log ratio over the last 7 Sunday–Saturday weeks = **0.105** → k = **0.12**
* deaths: sd = **0.165** → k = **0.17**
* band(h) = k·√h_eff, with h_eff = 8/7, 15/7, 22/7, 29/7 weeks.

---

## 3. Confounder assessment — is the turn real, or a reporting artifact?

### 3.1 The decisive test: surveillance effort **against** yield

`npi_summary.json` publishes, per province per day, positives **and** samples analysed. Summing the two comparable seven-day windows:

| province | earlier window | positives / samples | positivity | recent window (4–10 Sep) | positives / samples | positivity |
|---|---|---|---|---|---|---|
| **North Kivu** | 27 Aug – 2 Sep | 138 / 1 170 | **11.8 %** | 4–10 Sep | 205 / **871** | **23.5 %** |
| **Ituri** | 28 Aug – 3 Sep | 379 / 2 167 | **17.5 %** | 4–10 Sep | 275 / 1 856 | **14.8 %** |

**North Kivu's positivity roughly doubled on 25.6 % *fewer* samples.** That is the precise opposite of a testing-scale-up artifact — it is an epidemic outrunning its own case-finding, and it means NK confirmed cases are more likely **under**- than over-ascertained. **Ituri's decline is likewise real**: its positivity fell on a near-identical ~310 samples/day, so the decline is not a testing withdrawal. Both legs of the compositional story survive the artifact test.

### 3.2 National notification effort is flat-to-down while confirmations rise

`context_summary.json`, six reported days each side:

| | 30 Aug – 5 Sep | 7–12 Sep | change |
|---|---|---|---|
| alerts received | 12 324 (2 054/day) | 11 744 (1 957/day) | **−4.7 %** |
| validated suspected cases | 2 265 | 2 369 | +4.6 % |
| confirmed cases (weekly) | 563 | 596 | **+5.9 %** |

A **falling** alert volume cannot manufacture a rise in confirmations. Verification is, however, deteriorating and erratic: 64.9 % on 8 Sep (only 1 389 of 2 140 alerts verified), then 85.8 %, 81.9 %, 86.2 %, 91.1 % on 9–12 Sep, against 82–99 % earlier — which points to **under**-reporting, i.e. the reported rise understates the true one.

### 3.3 What residual artifact there is, and which way it points

| confounder | direction on the reported curve | evidence |
|---|---|---|
| Retrospective harmonisation dumps | **UP**, transiently | 22 Jul was +272 cases / +174 deaths in a single day on a ~584-case week. Mechanism live → modelled as a 10 %/wk positive shock, lognormal-ish magnitude ~+25 %. |
| Pillar non-reporting / provinces missing | **DOWN**, transiently | Sud Ubangi transmitted no alert data on 11 or 12 Sep; South Kivu repeatedly transmits none; NK's security pillar transmitted nothing on 10 and 11 Sep; Bas-Uélé case-management completeness **38 % (5/13)** on 12 Sep and no logistics data at all. → 14 %/wk negative shock. |
| NK community-alert coverage low and volatile | **DOWN** (under-reporting) | expected community alerts notified: 198/450 (44.0 %) 8 Sep, 210/450 (46.6 %) 9 Sep, 394/450 (87.5 %) 10 Sep, 241/450 (53.5 %) 11 Sep, 174/450 (38.6 %) 12 Sep — mean ~54 %, swinging by a factor of two day to day; only 21–25 % of the 4 750 targeted people engaged; **CREC actors unpaid for more than three months and demotivated** (12 Sep). |
| Post-mortem swab failure (deaths only) | **DOWN** on deaths | 12 Sep: of five bodies intercepted at Ituri points of control, **three passed with no swab document** — 40 % (2/5) swabbed in Ituri, 50 % (3/6) nationally; NK SDB pillar logged swab failures at Kalunguta and Vuhovi on 10–12 Sep. |
| Unallocated Ituri CTE deaths | **NEUTRAL** nationally | the "to be allocated" block grew 339 (31 Aug) → 366 (5 Sep) → 387 (7 Sep) → 408 (8 Sep). These deaths are **already inside** the national confirmed-death total; the gap is health-zone attribution, not a pending national backlog. Small residual death-catch-up risk only → 8 %/wk positive shock on deaths. |
| Right-truncation of the newest days | **DOWN** at the anchor | handled structurally by anchoring on a complete Sun–Sat week rather than on partial days. |
| Internally inconsistent reporting | noise both ways | the 12 Sep report carries **two different national contact-follow-up figures** — 88.0 % on the cover and in key messages against 91.3 % in the surveillance section. |

**Net:** the identifiable artifacts on the *case* series point mildly **downward** (under-ascertainment), so the observed re-acceleration is if anything conservative. On the *death* series the swab-failure and catch-up shocks roughly offset.

### 3.4 Deaths are partly co-measured with cases, not purely lagged behind them

Over the anchor week (7–12 Sep, INSP), **170 of 249 confirmed deaths (68.3 %) were community deaths confirmed by post-mortem swab**. For those, the death **is** the detection event: the case and the death enter both series on the same day. Only the intra-CTE fraction (31.7 %) lags. The model therefore couples deaths as

> D_w = ρ_w · [0.683·C_w + 0.317·C_{w−1}],  ρ solved at the anchor = **0.5123** (300 deaths / 586 coupled cases)

This is why the death-regime probabilities sit **below** the case ones (as the lag constraint requires) but not by a full week's discount.

### 3.5 Countermeasures: the vaccine is still the wrong vaccine, and NK has none of it

`pharma_summary.json`: WHO SAGE, reviewing additional evidence on **19 August 2026**, *"concluded that available evidence remains insufficient to support the programmatic use of ERVEBO for the prevention of Bundibugyo virus disease and that its efficacy against BVD in humans remains unknown"*, recommending use **only within a research protocol**. The 70 000 ICG-allocated doses (17 Aug) are split 20 000 Phase-3 trial / 20 000 BRAVO observational study / 30 000 off-label frontline-worker use under informed consent. Delivery is confined to **frontline staff**: Tshopo **2 153 of 11 703 targeted (18.4 %)** at 11 Sep, Bas-Uélé **stocked out at Buta** with PPL/TPL vaccination suspended, Ituri with vaccinators trained and the Bunia start planned for **15 September 2026**. **Nothing in North Kivu.**

Meanwhile NK's case-management capacity has failed outright: CTE/CT overall occupancy **139.0 % (11 Sep) → 150.0 % (12 Sep)**, 342 patients hospitalised, **no bed available at the CTE/CT of Butembo and Katwa**, and **49 % of patients cared for outside a CTE**. Ituri by contrast sits at 476/1 015 beds (46.9 %), Haut-Uélé 69/134 (51.5 %), Tshopo 12/31 (38.7 %), South Kivu 17/25 (68.0 %); Bas-Uélé has no CTE/CT or ambulance at all.

Patients managed outside isolation keep transmitting. There is no ring-vaccination force capable of bending the North Kivu curve inside four weeks — which **raises** `reacceleration` and **lowers** `peak_decline` relative to what a Zaire-ebolavirus outbreak would warrant.

---

## 4. DRC — growth read

### 4.1 Sunday–Saturday weekly totals (net of retrospective harmonisation)

| week | cases | WoW | deaths | WoW | D/C |
|---|---|---|---|---|---|
| 19–25 Jul | 584 | — | 301 | — | 0.515 |
| 26 Jul – 1 Aug | 548 | 0.938 | 252 | 0.837 | 0.460 |
| 2–8 Aug | 546 | 0.996 | 303 | 1.202 | 0.555 |
| 9–15 Aug | 650 | 1.190 | 365 | 1.205 | 0.562 |
| 16–22 Aug | 567 | 0.872 | 317 | 0.868 | 0.559 |
| 23–29 Aug | 527 | 0.929 | 269 | 0.849 | 0.510 |
| 30 Aug – 5 Sep | 563 | 1.068 | 264 | 0.981 | 0.469 |
| **6–12 Sep (anchor)** | **596** | **1.059** | **300** | **1.136** | 0.503 |

Two consecutive up-weeks on cases (+6.8 %, +5.9 %) after the 23–29 Aug trough of 527, and deaths rebounding +13.6 % after two flat-to-down weeks.

### 4.2 Growth rate r, Wallinga–Lipsitch R, doubling time

Panel of weekly log-growth estimators at the anchor (28-day window dropped — it still straddles the mid-August peak and is not a read of the *current* regime):

| estimator | cases | deaths |
|---|---|---|
| WoW log ratio R7 / R7(−7 d) | +0.0570 | +0.1278 |
| log-linear R7 slope, 7-day window ×7 | +0.0269 | +0.1670 |
| log-linear R7 slope, 10-day window ×7 | +0.0352 | +0.1023 |
| log-linear R7 slope, 14-day window ×7 | +0.0719 | +0.0262 |
| log-linear R7 slope, 21-day window ×7 | +0.0603 | +0.0119 |
| two-week span /wk | +0.0615 | +0.0545 |
| Rt-implied (Wallinga–Lipsitch) | +0.0303 | +0.0176 |
| *(28-day window, excluded)* | *−0.0125* | *−0.0550* |
| **→ g₀ = median of panel** | **+0.0570/wk** | **+0.0545/wk** |

Cases: r = +0.0570/7 = **+0.00814/day** → doubling time ln2/r = **85.2 days** → R = (1 + r/b)^a with a = (15.3/9.3)² = 2.707, b = 1/(9.3²/15.3) = 0.1769 → **R = 1.129**.
Deaths: r = **+0.00779/day** → doubling **89.0 days** → **R = 1.124**.

Every estimator except the (excluded) 28-day window is now **positive on both metrics**. The growth is *slow* — a doubling time near three months, not the ×1.35/week of mid-July — but its sign is no longer in doubt.

### 4.3 Cori instantaneous Rt (7-day sliding window, Γ(15.3, 9.3) generation interval)

| date | Rt cases [95 % CI] | Rt deaths [95 % CI] |
|---|---|---|
| 2026-08-28 | 0.827 [0.755, 0.902] | 0.808 [0.712, 0.910] |
| 2026-09-05 | 1.001 [0.920, 1.085] | 0.873 [0.771, 0.981] |
| 2026-09-09 | 1.077 [0.993, 1.165] | 0.942 [0.834, 1.056] |
| **2026-09-12 (anchor)** | **1.068 [0.984, 1.155]** | **1.039 [0.925, 1.159]** |

Cases: Rt climbed from 0.827 (28 Aug) through 1.00 (5 Sep) and has held **above 1 for ten consecutive days**. Deaths crossed 1 on 10 Sep and have stayed there — the ~1–3-week case-to-death lag playing out as expected. Both CIs still straddle 1, which is why `continued_trend` remains the single largest cell at +1.

### 4.4 Chow-type structural-break scan of log R7

| metric | span | break date | F | slope before → after |
|---|---|---|---|---|
| cases | 28 d | **2026-08-29** | **52.1** | −0.198/wk → **+0.072/wk** |
| cases | 35 d | 2026-08-25 | 18.1 | −0.014 → +0.084 |
| cases | 42 d | 2026-08-22 | 23.9 | +0.092 → +0.050 |
| deaths | 28 d | 2026-08-25 | 20.3 | −0.184 → +0.034 |
| deaths | 35 d | 2026-08-23 | 9.3 | +0.030 → +0.012 |
| deaths | 42 d | 2026-08-22 | 19.6 | +0.103 → −0.000 |

Post-break regression, 29 Aug → anchor: cases **+0.0717/wk (p < 0.0001)**; deaths +0.0290/wk (p = 0.19, not yet significant — consistent with the lag). The 29-Aug break found last round at F = 76.7 is confirmed at F = 52.1 with one more week of data and a longer post-break segment; it is a real structural feature, not a short-window artifact.

### 4.5 Provincial decomposition — the national shape is being reset by North Kivu

Sunday–Saturday provincial weekly cases (from the INSP daily provincial splits; 2026-09-06 has no SitRep and is allocated pro rata on the adjacent reporting day's shares, so the components sum **exactly** to the national weekly total):

| week | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | total |
|---|---|---|---|---|---|---|---|
| 16–22 Aug | 413 | 118 | 34 | 1 | 1 | 0 | 567 |
| 23–29 Aug | 365 | 114 | 43 | 4 | 1 | 0 | 527 |
| 30 Aug – 5 Sep | 354 | 172 | 33 | 3 | 1 | 0 | 563 |
| **6–12 Sep** | **299** | **261** | 28 | 6 | 1 | 1 | **596** |

| province | one-week log-growth | two-week log-growth |
|---|---|---|
| Ituri | **−0.169/wk** | −0.100/wk |
| North Kivu | **+0.417/wk** | **+0.414/wk** |
| Haut-Uélé | −0.164/wk | — |
| Tshopo | +0.693/wk (3 → 6) | — |

North Kivu's growth is not a one-week spike: it is **+41 %/wk sustained over two consecutive weeks**, and its share of national cases has gone 20.8 % → 21.6 % → 30.6 % → **43.8 %** in four weeks. Ituri, still the larger component at 50.2 %, is falling at −17 %/wk. The national aggregate is therefore a **crossover in progress**: a large declining component plus a smaller compounding one. Chowell et al. 2015 is the licence for reading it this way — the national curve is a sum of asynchronous provincial epidemics, and its shape is being reset by the newest of them.

**Sensitivity to the 6 Sep pro-rata allocation.** Reallocating that day on the *week-average* provincial shares instead of the adjacent day's gives Ituri 290 (−0.199/wk) and NK 267 (+0.440/wk) — the qualitative read strengthens rather than weakens. The conclusion is robust to the allocation choice.

### 4.6 The arithmetic of each change mode at +4

Reference at +4 (h_eff = 29/7 = 4.143 wk): 596·exp(0.0570 × 4.143) = **755**; band = 0.12·√4.143 = 0.244, so the continuation corridor is **591 … 963**.

* **For `reacceleration` at +4** (level > 963 and still climbing): with Ituri continuing at −15 %/wk → 164, Haut-Uélé flat at 28 and Other at ~11, North Kivu must reach ≈ 760, i.e. sustain **+26.7 %/wk for four straight weeks** — about **64 % of its observed +41.7 %/wk**. That is a demanding but far from heroic requirement for a province with doubling positivity, no isolation headroom and no vaccine.
* **For `peak_decline` at +4** (level < 591, falling, and below its own running max): with Ituri at −15 %/wk → 164, North Kivu must stall to roughly **≤ +5 %/wk** — an almost complete arrest of a component now growing at +42 %/wk, with nothing in the response ledger capable of delivering it inside four weeks.
* **`plateau`** is the arithmetically natural middle: a declining large component plus an accelerating small one sums most often to a **flat** aggregate — which is exactly what the last five weeks (567, 527, 563, 596) already show.

### 4.7 Reads

* **Cases — a slow-growth near-plateau that has been tilting upward for two weeks, driven entirely by one province.** Trough 527 (23–29 Aug), +13.1 % since; Rt above 1 for ten days; structural break at 29 Aug confirmed; doubling time 85 d. **Not** a reporting artifact (positivity up on fewer samples; alert volume down). Salient change: **re-acceleration**.
* **Deaths — the same turn, one to two weeks behind.** Trough 264 (30 Aug – 5 Sep), +13.6 % in the anchor week; Rt crossed 1 on 10 Sep; the post-break slope is positive but not yet significant (p = 0.19). D/C has oscillated 0.46–0.56 with no trend, so the death series is tracking cases rather than diverging.

### 4.8 Balance of forces

**Upward** — North Kivu compounding at +42 %/wk on doubling positivity; NK CTE/CT at **150 %** with 49 % of patients outside a CTE (nosocomial and community amplification with zero isolation headroom); NK community-alert coverage at ~54 % of expected and CREC actors unpaid >3 months; **no vaccine lever** against BDBV (SAGE, 19 Aug); geographic expansion still live — **Sud Ubangi became the seventh province on 10 Sep** via Bulu health zone (a 23-year-old who had left South Kivu on 10 July, confirmed by post-mortem swab), with transit through **Kisangani** forcing decontamination of a REKAPI polyclinic room in Tshopo, and INSP calling on both 11 and 12 Sep for preparedness to be strengthened in the **Fluvial Corridor** provinces; response teams attacked at Bethsaida (Mangobo, Tshopo) and a community health worker threatened on 12 Sep; Roosa et al. 2020 base rate (every model missed the Feb-2019 NK resurgence).

**Downward** — Ituri, still half the burden, declining at −17 %/wk on stable testing volume, with ample bed headroom (46.9 %); Haut-Uélé declining (−16 %/wk); national alert volume falling; contact follow-up broadly at or near target in the two big provinces (Ituri 88.7 %, NK 87.6 % on 12 Sep); laboratory network expanded to 25 active laboratories with >3 180 samples/day capacity and a BDBV-specific molecular assay now under WHO Emergency Use Listing; Viboud/Chowell sub-exponential base rate (provincial bursts mean-revert on a two-to-three-week timescale, so NK is more likely to decelerate than to compound for four straight weeks).

The two force-sets act on **different provinces** and are of comparable size — which is precisely why `continued_trend` (a persisting near-plateau) and `plateau` together still hold roughly half the mass at short horizons, while the upside dominates the *change* mass at long ones.

---

## 5. Method: from the read to probabilities

Script: `forecasts/turning_points/2026-09-15_turning_point_model.py` (seed 20260915, N = 200 000).

**Component simulator.** Four asynchronous components (Ituri, North Kivu, Haut-Uélé, Other = Tshopo + Bas-Uélé + Sud Ubangi) whose levels sum exactly to the anchor week's 596. Each carries an AR(1) on its weekly log-growth, g_{t+1} = m + φ(g_t − m) + ε — **mean-reverting rather than extrapolating**, per Viboud et al. 2016:

| component | level | g_start | m ~ N(μ, σ), clipped | φ | σ_ε |
|---|---|---|---|---|---|
| Ituri | 299 | −0.140 | N(−0.060, 0.070), [−0.35, +0.12] | 0.60 | 0.13 |
| North Kivu | 261 | **+0.300** | N(**+0.100**, 0.120), [−0.18, +0.36] | 0.65 | 0.22 |
| Haut-Uélé | 28 | −0.100 | N(0.000, 0.120), [−0.30, +0.30] | 0.50 | 0.30 |
| Other | 8 | +0.100 | N(+0.080, 0.200), [−0.40, +0.60] | 0.40 | 0.40 |

North Kivu's g_start is set to **+0.300 against its observed +0.417**, and its AR(1) target to only **+0.100/wk** — i.e. the simulator assumes strong mean reversion of the NK burst rather than extrapolating it. A new geographic focus opens with p = 0.12/wk (Poisson λ = 12) — Sud Ubangi on 10 Sep was exactly this event. National reporting artifacts are applied on top: a harmonisation/backlog dump (p = 0.10/wk, ~+25 %) and pillar non-reporting (p = 0.14/wk, ~−16 %); on deaths additionally swab failure (p = 0.15, ~−10 %) and CTE death catch-up (p = 0.08, ~+10 %), with ρ following a lognormal AR(1) (φ = 0.45, sd 0.074).

Resulting simulated weekly totals (median [80 % interval]):

| horizon | cases | deaths |
|---|---|---|
| +1 2026-09-20 | 645 [517, 814] | 315 [259, 387] |
| +2 2026-09-27 | 708 [488, 1 072] | 351 [251, 507] |
| +3 2026-10-04 | 784 [462, 1 463] | 388 [239, 684] |
| +4 2026-10-11 | 873 [440, 2 026] | 431 [228, 943] |

**Classification (point-in-time, endpoint versus now).** For each simulated path at each horizon, with Δ = log(L_h/C₀), ref = g₀·h_eff, band = k·√h_eff and g_end the endpoint weekly growth:

* `reacceleration` — Δ − ref > band **and** g_end > g₀ + 0.5k **and** L_h > 1.10·C₀ (above the extrapolated path, *still climbing faster than before*, and materially above now).
* `peak_decline` — Δ − ref < −band **and** g_end < 0 **and** L_h ≤ 0.95 × the path's own running maximum *before* the endpoint (a peak really has been passed and the curve is falling).
* everything else splits between `continued_trend` and `plateau` (below).

Paths that rise then fall back, or fall then recover, land back inside the flat band and **net to `plateau`**, as the brief specifies.

**The `continued_trend` / `plateau` identification problem, and how it is handled.** `continued_trend` means the level tracks C₀·exp(g₀·h); `plateau` means the level is flat versus *now*, i.e. tracks C₀. The two hypotheses are separated in log space by exactly |g₀|·h_eff. **DRC's current regime is itself a slow-growth near-plateau** (g₀ = +0.057/wk, Rt ≈ 1.07), so that separation is **smaller than the reporting-noise band at every horizon** (+1: 0.065 vs 0.128; +4: 0.236 vs 0.244). The two are genuinely *confounded*, not "plateau is improbable". A hard partition would dump all the confounded mass into `continued_trend` and report P(plateau) ≈ 0.00 — which would read as confidence that the curve will not level off, the opposite of what the data support. The confounded mass is therefore split explicitly:

> s = |g₀|·h_eff / band; ω = exp(−s²/2); P(plateau | confounded) = λ·ω, with **λ = 0.25**

ω = 1 when perfectly confounded and → 0 when separable; λ < 0.5 keeps persistence of the current regime as the parsimonious null when the data cannot tell them apart. Realised values: ω = 0.879 / 0.786 / 0.702 / 0.627 (cases) over confounded masses of 0.415 / 0.284 / 0.211 / 0.165.

### Judgement adjustments applied, and why

1. **+1 shrink toward continuation (×0.90 on the change mass).** Parag & Donnelly 2022: *"resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease"* (~15 d here). +1 is 8 days from the anchor — barely half a generation interval — so the reported series at 20 Sep will most often still look like the anchor.
2. **+1 peak damping (25 % of the peak mass → plateau).** With only one weekly step elapsed, "a clear peak followed by **sustained** decline" cannot be established; a single down-week is equally consistent with a level-off.
3. **Upside tilt at +2…+4 (+0.02 absolute into `reacceleration`, taken pro rata from plateau/peak).** Roosa et al. 2020: every model in a published DRC ensemble missed the Feb-2019 North Kivu resurgence; error in this exact setting is asymmetric to the upside.
4. **Case-to-death lag constraint, enforced exactly.** The death regime-change probability is capped at the case one at each horizon. Because 68.3 % of confirmed deaths are community post-mortem swabs — where death *is* the detection event — the effective lag is short and the realised discount is 0.11–0.15, not a full week.
5. **Interior clipping [0.02, 0.97].** Never 0.00 or 1.00 on a reported outbreak series with this many live confounders.

---

## 6. Final probabilities — DRC (anchor 7 200 cases / 3 475 deaths, 2026-09-12)

### Cases

| horizon | date | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| +1 | 2026-09-20 | **0.51** | 0.49 | 0.13 | 0.13 | 0.23 |
| +2 | 2026-09-27 | 0.38 | **0.62** | 0.12 | 0.17 | **0.33** |
| +3 | 2026-10-04 | 0.33 | **0.67** | 0.15 | 0.17 | **0.35** |
| +4 | 2026-10-11 | 0.30 | **0.70** | 0.18 | 0.16 | **0.36** |

### Deaths

| horizon | date | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| +1 | 2026-09-20 | **0.64** | 0.36 | 0.17 | 0.09 | 0.10 |
| +2 | 2026-09-27 | **0.53** | 0.47 | 0.14 | 0.11 | 0.22 |
| +3 | 2026-10-04 | 0.46 | **0.54** | 0.15 | 0.12 | 0.27 |
| +4 | 2026-10-11 | 0.41 | **0.59** | 0.16 | 0.12 | 0.31 |

**Reading these.** At **+1** the single most likely outcome for both metrics is that the current slow-growth near-plateau **persists** (0.51 / 0.64): eight days is barely half a generation interval, and Parag & Donnelly is explicit that a turn cannot be resolved that fast. From **+2** onward a substantial change is more likely than not on cases (0.62 → 0.70) and from **+3** on deaths (0.54 → 0.59), and **`reacceleration` is the single most likely change mode at every horizon** (cases 0.23 → 0.36) — because the change has demonstrably *already begun* (Chow break 29 Aug, Rt > 1 for ten days) and because North Kivu need sustain only ~64 % of its observed growth to carry the national curve out of the corridor on the upside. `peak_decline` (0.13 → 0.16 on cases) is the minority mode: it requires Ituri's decline to swamp a province with no isolation headroom, no vaccine and doubling positivity — possible, since Ituri is still half the burden, but it needs North Kivu to stall almost completely. `plateau` (0.12 → 0.18) stays material throughout because a declining large component plus an accelerating small one sums arithmetically to flat, which is what the last five weeks already look like. Deaths sit 0.11–0.15 below cases at each horizon, respecting the lag without over-discounting a series that is 68 % co-measured with cases.

---

## 7. Leading indicators to watch (in order of diagnostic value)

1. **North Kivu weekly cases and laboratory positivity together.** NK at ≥ 330 in the week to 20 Sep with positivity holding above ~20 % would essentially settle `reacceleration` for +2…+4; NK falling back below ~220 with positivity easing would move mass sharply to `plateau`/`peak_decline`. This is the single most informative number in the forecast.
2. **NK CTE/CT occupancy and the Butembo/Katwa bed count.** 150 % with zero beds at two CTEs and 49 % of patients outside isolation is the mechanism of amplification. Any credible bed expansion at Butembo, Katwa, Matanda or Musienene is the first thing that could bend the curve.
3. **Ituri's decline rate.** Ituri is 50.2 % of the anchor week. If its −17 %/wk holds it is the only force large enough to offset NK; if it flattens (as it did between 23–29 Aug and 30 Aug–5 Sep, 365 → 354), the national curve breaks upward sooner.
4. **The Sud Ubangi / Fluvial Corridor axis.** One case in Bulu (10 Sep) with confirmed transit through Kisangani, contact listing "under way", and INSP calling for corridor preparedness on two consecutive days. A second-generation case there converts a seeding event into a new component.
5. **Cori Rt on deaths.** It crossed 1 on 10 Sep. Sustained Rt_deaths > 1 for a full week would confirm the case turn independently, since 68 % of deaths are community-swab detections.
6. **Alert verification and NK community-alert coverage.** Verification at 64.9 % (8 Sep) and NK community alerts at 38.6 % of expected (12 Sep) with CREC actors unpaid >3 months. Further deterioration would make the reported curve *understate* the true one — a down-move in reported cases driven by this would be an artifact, not a turn.
7. **Harmonisation announcements.** Any INSP statement of a provincial database integration (the 22 Jul mechanism, +272/+174 in one day) would produce an apparent up-turn that is bookkeeping, not transmission.

---

## 8. Key uncertainties

* **The single-province dependence.** Essentially the whole forecast rests on whether North Kivu's +42 %/wk mean-reverts. Historical EVD provincial bursts mean-revert on a two-to-three-week timescale (Viboud et al. 2016), but the 2018–20 North Kivu experience is of oscillating multi-wave plateaus with repeated stall-and-rebound cycles — and the province currently has none of the levers (beds, vaccine, paid community actors) that ended those waves.
* **The `continued_trend` / `plateau` confound.** Because the current regime is itself near-flat, these two regimes are only partly distinguishable at any horizon inside four weeks. The λ·ω split is a documented modelling choice, not a measurement; a different λ would move roughly 0.03–0.06 between those two cells (it does **not** affect `reacceleration` or `peak_decline`).
* **Under-ascertainment moving, not just being large.** If NK community-alert coverage continues to fall from the 38.6 % recorded on 12 Sep, the reported NK curve could flatten while true transmission accelerates — an apparent `plateau` that is a surveillance failure. Conversely a verification recovery would produce an apparent `reacceleration` with no change in transmission.
* **Death-series artifacts.** 40 % post-mortem swabbing at Ituri points of control (12 Sep) and the 408-strong unallocated Ituri CTE-death block mean the death series can move on ascertainment alone. It is the weaker of the two signals and is treated as such.
* **The 6 Sep gap.** No INSP SitRep exists for that reporting day (N°115 absent); the CSV level is corroborated by WHO external situation report 17 on a matching date, and the day's provincial split is allocated pro rata. The sensitivity check in §4.5 shows the provincial read is robust to that choice.
* **Right-truncation.** Mitigated by anchoring on a complete Sun–Sat week, but the final reporting days of any week are still subject to backfill.

---

## 9. What changed since the 2026-09-08 round, and why

| | 2026-09-08 (anchor 6 604 / 3 175, 09-05) | 2026-09-15 (anchor 7 200 / 3 475, 09-12) |
|---|---|---|
| weekly cases | 563 | **596** (+5.9 %) |
| Rt cases | ≈ 1.00 | **1.068**, above 1 for ten days |
| North Kivu weekly | 172 | **261** (+51.7 %) |
| NK share of national | 30.6 % | **43.8 %** |
| NK positivity | 18.1 % | **23.5 %** on 25.6 % fewer samples |
| NK CTE occupancy | 115.0 % | **150.0 %**, no bed at Butembo/Katwa |
| Ituri weekly | 354 | **299** (−15.5 %) |
| provinces / health zones | 6 / 61 of 151 | **7 / 62 of 167** (Sud Ubangi, 10 Sep) |
| cases `reacceleration` +1…+4 | 0.20 / 0.25 / 0.28 / 0.30 | **0.23 / 0.33 / 0.35 / 0.36** |
| cases `any_substantial_change` +4 | 0.63 | **0.70** |
| deaths `any_substantial_change` +4 | 0.61 | **0.59** |

**Why.** Three things moved, all in the same direction. (i) North Kivu's burst is no longer a single week — it is **two consecutive weeks at +41 %/wk**, which converts it from noise into a component with momentum, and its share has crossed 40 %. (ii) The **artifact test got stronger, not weaker**: positivity doubled on a quarter fewer samples while national alert volume *fell* 4.7 %. (iii) The countermeasure ledger got **worse**: NK occupancy 115 % → 150 % with two CTEs at zero beds, and SAGE's 19-Aug position confirms there is no BDBV vaccine lever at all. `reacceleration` is therefore raised at every horizon and `continued_trend` cut correspondingly.

Deaths move slightly the other way at +4 (0.61 → 0.59) despite the case rise, because this round's death band is re-measured at k = 0.17 on a series whose own WoW noise (sd 0.165) is high, and because the anchor's community-death share fell from 76 % to 68.3 %, lengthening the effective coupling lag a little.

**Methodological change this round** (documented so it is not read as an evidence change): the classifier now handles the `continued_trend`/`plateau` confound explicitly (§5) rather than by hard partition, and requires `reacceleration` to be *still accelerating* at the endpoint and `peak_decline` to sit below a *prior* running maximum. Under the previous round's rule the same simulation would have reported plateau ≈ 0.02 at +1, which would have been an artifact of the rule rather than a statement about the epidemic.

---

## 10. Self-check

* `forecasts/turning_points/2026-09-15_full.csv` — header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` ✓
* **40 rows** (1 country × 2 metrics × 5 events × 4 horizons); 41 lines with header ✓
* at every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✓ and `any_substantial_change = plateau + peak_decline + reacceleration` ✓ (both ±0.01)
* all probabilities ∈ [0, 1], none at 0.00 or 1.00 ✓ (range 0.09 … 0.70)
* death regime-change probability ≤ case regime-change probability at every horizon ✓ (0.36 ≤ 0.49, 0.47 ≤ 0.62, 0.54 ≤ 0.67, 0.59 ≤ 0.70)
* each regime read as the **net change at the endpoint versus now**; no monotonicity forced across horizons ✓
* horizons are the four Sunday reporting week-endings on/after 2026-09-15, verified against WHO "data as of" Sundays ✓; `days_from_anchor` = 8 / 15 / 22 / 29 from 2026-09-12 ✓
* every outbreak figure traces to an in-repo file; reconciliation of CSV increments against INSP SitRep text over 2026-08-23 … 2026-09-12: **0 mismatches** ✓
* countries: DRC included; Uganda, France, Germany excluded with stated reasons ✓
