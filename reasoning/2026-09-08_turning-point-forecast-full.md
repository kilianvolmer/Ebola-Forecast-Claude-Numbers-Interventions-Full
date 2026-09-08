# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**Run (forecast) date:** 2026-09-08 (Tuesday, from the run context)
**Countries assessed:** DR Congo (only). Uganda, France and Germany excluded — see §2.2.
**Anchor:** DRC, **2026-09-05** (Saturday) — INSP situation report **N°114**, national cumulative **6 604 confirmed cases / 3 175 confirmed deaths** (crude CFR 48.1 %).
**Horizons:** the next four Sunday reporting week-endings on/after the forecast date — **2026-09-13, 2026-09-20, 2026-09-27, 2026-10-04**, i.e. **+8, +15, +22, +29 days** from the anchor.

**Outputs**

| file | what |
|---|---|
| `forecasts/turning_points/2026-09-08_full.csv` | 40 rows = 1 country × 2 metrics × 5 events × 4 horizons |
| `scripts/forecast_turning_points_2026-09-08.py` | the whole analysis, reconciliation, Rt/Chow/Monte-Carlo model, CSV emission and programmatic self-check |
| this file | sources, arithmetic, confounders, balance of forces, leading indicators, uncertainties |

**Headline.** The mid-August decline in DRC has **stalled and begun to reverse**. The 7-day trailing case sum fell from an all-time peak of 655 (17 Aug) to 486 (28 Aug) and has since climbed back to **563** (5 Sep); Cori Rt has come back from **0.81** (28 Aug) to **≈1.00** (3–5 Sep); a Chow break at **29 Aug** flips the log-linear slope from −0.034/day to **+0.015/day** (F = 76.7). The reversal is **almost entirely North Kivu** (weekly 108 → 172, +59 %) while Ituri, still 63 % of the burden, is flat-to-slightly-down (361 → 354). Critically, it is **not** a testing artifact: North Kivu's laboratory positivity roughly doubled (9.3 % → 18.1 %; 32.3 % on 5 Sep alone) on **fewer** samples per day (182 → 151), and national alert/validation volume is essentially flat (+3.4 % / +3.1 %). So the reference regime has moved from "declining" to "flat with a slight upward tilt", and the salient regime change over the next four weeks is now **re-acceleration** rather than a further peak-and-decline.

---

## 1. Sources

### 1.1 In-repo — every outbreak figure in this document traces here. No web figures for the current outbreak; no remembered numbers.

| file | what was taken | as-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and confirmed deaths, daily, `nom = DRC`; last row **2026-09-05: 6 604 / 3 175** | series runs 2026-05-14 → 2026-09-05; one gap day at 2026-08-05 |
| `data/spread-summaries/spread_summary.json` | INSP SitRep N°095–N°114 daily *new confirmed cases*, community + intra-CTE death splits, per-province allocations; country/province/health-zone status records (`DRC = active`, last confirmed case 2026-09-05; **`Uganda = ended`**, last confirmed case 2026-06-21) | 77 records, latest reporting day 2026-09-05 |
| `data/context-summaries/context_summary.json` | daily alerts / verification / validation, contact follow-up rates by province, unallocated-death block, CTE occupancy, isolation refusals and escapes, point-of-entry functionality; WHO external situation report 15 (data as of 2026-08-23) | 215 records, latest reporting day 2026-09-05 |
| `data/npi-summaries/npi_summary.json` | per-province laboratory positives **against samples analysed** (the artifact test), decontamination/ring-opening coverage, screening-refusal counts | 167 records, latest reporting day 2026-09-05 |
| `data/pharma-summaries/pharma_summary.json` | CTE bed capacity and occupancy, PARTNERS / EBO-PEP / MEURI trials, ERVEBO campaigns (Bas-Uélé, Tshopo) and the Buta stockout | 90 records, latest reporting day 2026-09-05 |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | daily new + cumulative confirmed cases (**0 new on every day since 2026-06-21**); snapshot 20 confirmed cases, 2 deaths, 18 recoveries, **0 active contacts**, 821/831 contacts having completed 21-day follow-up | dashboard as-of **2026-07-28**, self-labelled "Updated 42 days ago" — six weeks stale |
| `reasoning/2026-09-01_turning-point-forecast-full.md`, `forecasts/turning_points/2026-{08-04,08-11,08-18,08-25,09-01}_full.csv` | prior rounds, used as a **prior and a consistency check, not copied** — see §9 and §10 |
| `forecasts/spread/2026-09-08_full.csv`, `forecasts/underreporting/2026-09-08_full.csv`, `forecasts/future_underreporting/2026-09-08_full.csv` | sibling deliverables for this run date, read for framing consistency only (same anchor 2026-09-05, same `days_from_anchor` convention 8/15/22/29). **Not modified.** | 2026-09-08 |

### 1.2 Reconciliation of the tail of the numeric CSV — clean for the first time in six rounds

The daily CSV was checked value-by-value against the INSP SitRep text by **two independent routes** (script §1):

* **Route 1** — CSV cumulative-case increment vs INSP's published *"new confirmed cases"* for that reporting day.
* **Route 2** — CSV cumulative-death increment vs INSP's published *community deaths confirmed by swab + intra-CTE deaths*.

| reporting day | SitRep | ΔCSV cases | INSP new | ΔCSV deaths | comm+CTE |
|---|---|---|---|---|---|
| 2026-08-23 | N°101 | 70 | 70 | 38 | 16+22 = 38 |
| 2026-08-28 | N°106 | 82 | 82 | 38 | 24+14 = 38 |
| 2026-08-29 | N°107 | 96 | 96 | 49 | 41+8 = 49 |
| 2026-08-31 | N°109 | 86 | 86 | 57 | 43+14 = 57 |
| 2026-09-02 | N°111 | 92 | 92 | 33 | 24+9 = 33 |
| 2026-09-03 | N°112 | 94 | 94 | 23 | 17+6 = 23 |
| 2026-09-04 | N°113 | 86 | 86 | 39 | 30+9 = 39 |
| 2026-09-05 | N°114 | 82 | 82 | 41 | 32+9 = 41 |

**Unexplained mismatches: 0** across 17 Aug – 5 Sep, once the two **+1 retrospective harmonisations** of 19 and 22 August are allowed for (CSV increment 82 vs INSP 81; 56 vs 55). This is the **first round of six** in which the tail needed no repair — the column mis-assignments flagged in the 2026-08-04 … 2026-09-01 rounds have been corrected upstream. One gap day remains at **2026-08-05** (blank since the 2026-08-11 round); increments across gaps are spread evenly.

Retrospective harmonisations netted out of the week in which they landed, so weekly totals measure *notification* rather than bookkeeping: cases **2026-07-22 −272**, 08-15/08-19/08-22 **−1** each; deaths **2026-07-22 −174** (the WHO external-SitRep-11 data reconciliation).

### 1.3 Web sources — **methods and parameters only**, no current-outbreak figures. All accessed 2026-09-08.

| source | what was used |
|---|---|
| Cori A, Ferguson NM, Fraser C, Cauchemez S. *A new framework and software to estimate time-varying reproduction numbers during epidemics.* Am J Epidemiol 2013;178:1505–12. <https://pubmed.ncbi.nlm.nih.gov/24043437/>; implementation reference <https://search.r-project.org/CRAN/refmans/EpiEstim/html/estimate_R.html> | instantaneous Rt on a 7-day sliding window, w[0] = 0 convention |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* N Engl J Med 2014;371:1481–95. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4235004/> | verbatim: *"The estimated mean (±SD) serial interval was 15.3±9.3 days"*; *"The mean incubation period was 11.4 days"*; *"The mean time from the onset of symptoms to hospitalization … was 5.0±4.7 days"*; *"The mean time to death after admission to the hospital was 4.2±6.4 days"* → generation interval **15.3 d / SD 9.3 d**, onset-to-death ≈ **9.2 d** for hospitalised patients |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a for a gamma generation interval (here a = 2.707, b = 0.1769/day) |
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLoS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | verbatim: *"epidemic suppression (where R falls from supercritical to subcritical values) may be ascertained 5–10 times faster"*; *"resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease"* → the asymmetry that shapes §5 |
| Parag KV, Obolski U. *Risk averse reproduction numbers improve resurgence detection.* PLoS Comput Biol 2023;19(7):e1011332. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10393178/> | verbatim: resurgence defined as *"a sustained R_j>1"*; *"the relative delay of R in signifying resurgence in the Israel study is 12 days"* |
| Chowell G, Viboud C, Hyman JM, Simonsen L. *The Western Africa Ebola virus disease epidemic exhibits both global exponential and local polynomial growth rates.* PLOS Curr Outbreaks 2015. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4322058/> | verbatim: *"The national cumulative curves of EVD cases in Guinea, Sierra Leone, and Liberia show periods of approximate exponential growth. In contrast, local epidemics are asynchronous and exhibit slow growth patterns."* → the formal justification for modelling the national curve as a **sum of asynchronous provincial components** rather than one exponential |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in DRC.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/rsif/article/17/169/20200447> | every model in that ensemble failed to anticipate the Feb-2019 North Kivu resurgence → **forecast error in this exact setting is asymmetric to the upside** |
| Hsieh Y-H et al., Richards-model turning-point taxonomy. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4641704/> | a re-acceleration is itself a turning point, not the absence of one |
| Bizzotto L, Guzzetta G, et al. *Nowcasting and reporting-delay correction.* Front Public Health 2024;12:1430920. <https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full> | right-truncation treatment |

---

## 2. Framing

### 2.1 Countries included

**DR Congo — INCLUDED.** `spread_summary.json` carries the DRC country record at `status = active` with **2026-09-05** as the most recent confirmed case date; 61 of 151 health zones in six provinces affected (Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11), and health zones were newly affected as recently as **4 September** (Kayna, North Kivu). Sustained, geographically expanding transmission.

### 2.2 Countries excluded, and why

* **Uganda — EXCLUDED, outbreak formally closed.** `spread_summary.json` carries the Uganda country record at `status = ended`, last confirmed case **2026-06-21**. `context_summary.json` records the last confirmed patient discharged after two negative tests on **16 July 2026**, all 836 contacts having completed 21-day follow-up with none under active monitoring from 13 July, and **Uganda's Ministry of Health declaring the outbreak over on 28 July 2026** — corroborated in Africa CDC executive brief No.105 (reporting date 31 Aug 2026), which reiterates that *DRC is the only active outbreak setting, Uganda's outbreak having been declared over on 28 July 2026*, and thereafter retains Uganda's 20 cases / 2 deaths only as historical continental totals. The inclusion rule requires active or ongoing transmission and explicitly excludes formally closed outbreaks; a *contained-but-not-closed* chain would still count, **but Uganda is closed, not merely contained**. WHO nonetheless assesses Uganda at high risk of **re-introduction** from DRC along the Mahagi–Aru–Ariwara corridors — but a re-introduction is a **spillover event**, which this forecast explicitly does not cover (`forecasts/spread/2026-09-08_full.csv`, the sibling deliverable, puts P(imported case in Uganda) at 0.10 at +1 rising to 0.18 at +2). The repo's Uganda dashboard is in any case stale at 2026-07-28 and shows 0 new cases on every day since 2026-06-21 and 0 active contacts. *Consistent with the 2026-08-04 through 2026-09-01 rounds.*
* **France — EXCLUDED, single imported case, recovered, chain closed.** `status = ended`; one laboratory-confirmed imported case notified 24 June 2026 (an ALIMA intensive-care physician returning from Bunia), recovered and discharged 4 July 2026 after two negative tests; five traced flight contacts, none symptomatic. No local transmission.
* **Germany — EXCLUDED, single imported medevac case, no local transmission.** The record shows `status = active` only because the case was reported in the week preceding WHO's external situation report with data as of 12 July 2026; there is **no first or last confirmed case date**, Germany does not appear in WHO's country summary table, and the case is a US humanitarian worker medically evacuated to the Frankfurt University Hospital high-level isolation unit. A single imported, contained case in a high-containment facility is exactly the exclusion the task specifies.

There is therefore **one country in this forecast, and 40 rows in the CSV** — the same row count and structure as `forecasts/turning_points/2026-09-01_full.csv`.

### 2.3 Anchor

`anchor_date = 2026-09-05`, the last day of the reliable national series and the reporting day of INSP SitRep N°114: **6 604 cumulative confirmed cases, 3 175 cumulative confirmed deaths** (crude CFR 48.1 %). Cumulative recoveries 1 548; 851 patients in isolation/CTE.

**Flagged:** 2026-09-05 is a **Saturday**, so the anchor "week" (31 Aug – 5 Sep) is **6 of 7 days**. Every week-over-week comparison in §4 is therefore computed on **matched 6-day windows** (31 Aug–5 Sep vs 24–29 Aug) alongside the 7-day trailing sums, so that the missing seventh day cannot manufacture a turn.

### 2.4 Horizons

The reporting week in this outbreak ends **Sunday** — verified against the newest situation-report dates in `data/context-summaries/` and the Sunday-ending WHO external situation reports. `forecast_date = 2026-09-08` is a Tuesday, so the next four Sunday week-endings on/after it are:

| horizon | horizon_date | weekday | days_from_anchor |
|---|---|---|---|
| +1 | 2026-09-13 | Sunday | 8 |
| +2 | 2026-09-20 | Sunday | 15 |
| +3 | 2026-09-27 | Sunday | 22 |
| +4 | 2026-10-04 | Sunday | 29 |

Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` compared against the current (anchor) trajectory extrapolated to that date — **not** a cumulative "has a change emerged by +k". Paths that rise then fall back, or fall then recover, net to `plateau`. Probabilities are therefore **not forced monotone** across +1 → +4, and are not in fact monotone in the plateau/peak_decline components.

### 2.5 The reference regime, and the operational bands

Six independent estimators of the current weekly log-growth (script §8):

| estimator | cases g₀ /week | deaths g₀ /week |
|---|---|---|
| matched 6-day WoW, log | **+0.0979** | −0.0263 |
| R7 change 30 Aug → 5 Sep (rescaled to /wk) | **+0.1017** | −0.0262 |
| R7 10-day log-linear slope × 7 | **+0.1323** | +0.0230 |
| R7 14-day log-linear slope × 7 | +0.0476 | −0.0191 |
| R7 21-day log-linear slope × 7 | −0.0625 | −0.1063 |
| two-week span 23 Aug → 5 Sep | +0.0019 | −0.0724 |

The estimators disagree in **sign** by window length, which is itself the diagnostic: the short windows (6–10 days) are firmly positive, the long windows (21 days) firmly negative, and the two-week span is flat. That is the signature of a **turn that has already happened inside the anchor fortnight** — which the Chow scan dates to **29 August** (§4.5).

Chosen reference: **g₀(cases) = +0.030/week, g₀(deaths) = −0.030/week**. This deliberately sits *below* the short-window estimators and *above* the long-window ones — the mid-August decline is treated as having **stalled with a slight upward tilt**, not as having reversed into growth, because a six-day rebound after a sharp fall is exactly the pattern that reporting oscillation also produces. Deaths are held mildly declining (302 → 270 → 264 on successive Sunday-ending weeks) with the decline decelerating.

**Operational band.** A path is `continued_trend` when its cumulative log-departure from h·g₀ satisfies |N − h·g₀| ≤ **d(h) = 0.12·√h** (i.e. ≈ ±12 % at +1, ±24 % at +4). ±12 %/week is the defensible "substantial" threshold on *this* series because the measured week-to-week reporting noise on matched 6-day windows is ≈ ±10 %; a wider ±16 % band would classify a genuine one-and-a-half-fold change in growth rate as "no change". Above the band with positive terminal growth and a level >10 % above the anchor → `reacceleration`; below the band with a level ≤95 % of the path's own running maximum and non-positive terminal growth → `peak_decline`; everything else off-band → `plateau`.

---

## 3. Confounder assessment — is the turn real, or a reporting artifact?

### 3.1 The decisive test: surveillance effort **against** yield

A rise in reported cases is an artifact if it comes from testing or alert-finding more, and real if the *yield per unit of effort* rises. For 31 Aug – 5 Sep against the prior week (script §7, from `npi_summary.json` laboratory tables):

| province | positives | samples | positivity | samples/day | prior week |
|---|---|---|---|---|---|
| Ituri | 310 | 1 789 | **17.3 %** | 298.2 | 17.8 % on 281/day |
| North Kivu | 164 | 905 | **18.1 %** | 150.8 | **9.3 % on 182/day** |
| Haut-Uélé | 27 | 147 | 18.4 % | 24.5 | n/a |

**North Kivu's positivity nearly doubled on ~17 % fewer samples per day.** That is the opposite of a testing-scale-up artifact: it is the signature of an epidemic outrunning its own case-finding. INSP's 5 September detail sharpens it further — North Kivu recorded **31 positives among 96 samples (32.3 %)**, of which **17 of 31 were deceased** (post-mortem swabs) against 14 living; Ituri that day was 49/292 (16.8 %). More than half of North Kivu's confirmations arriving as corpses means living cases are being missed there, not over-counted.

Effort at the national level is flat, ruling out an alert-driven artifact:

* national **alerts/day** 31 Aug – 5 Sep **2 054** vs 1 986 (25–30 Aug) — **+3.4 %**
* **validated suspected cases/day** **378** vs 366 — **+3.1 %**

A +3 % rise in surveillance effort cannot explain a +10.3 % rise in confirmed cases, still less a +64 % rise in North Kivu.

### 3.2 What residual artifact there is, and which way it points

| candidate artifact | direction | assessment |
|---|---|---|
| 6-day anchor week (31 Aug – 5 Sep) | would make the week look **smaller** | neutralised by matched 6-day comparison; the +10.3 % is measured 6d-vs-6d |
| Retrospective harmonisation dumps | up, transiently | two **+1** adjustments in the anchor fortnight — negligible now, but the 22 July event was **+272 cases / +174 deaths**, so the mechanism is live and is modelled (10 % of Monte-Carlo weeks get a positive dump) |
| **Unallocated Ituri CTE deaths** | **suppresses province-level, not national, mortality** | the "to be allocated" block grew **250 (23 Aug) → 339 (31 Aug) → 345 (1 Sep) → 354 (3 Sep) → 361 (4 Sep) → 366 (5 Sep)** — national deaths are complete, health-zone mortality in the epicentre is not |
| Post-mortem swab refusals / burial refusals | down, on deaths | 19–21 isolation refusals/day in Ituri, refusals of safe and dignified burial, escapes from Rwampara, Nizi, Katwa and Isiro — a persistent **downward** bias on confirmed community deaths |
| Right-truncation of the newest days | down | modest here: the series is a *cumulative* national count updated daily, not an onset-date curve |
| Non-reporting province-days | down | South Kivu transmitted nothing on 5 Sep (five of six provinces reported); Bas-Uélé published no PoE completeness; only 18 of 30 Tshopo points of control activated |
| **Testing scale-up** | **ruled out** | see §3.1 — positivity up on lower volume |

Net: the residual artifact balance in the anchor week is **mildly downward** on both metrics, so the observed rebound is more likely under- than over-stated.

### 3.3 What is *not* artifact

* **Geographic expansion.** Kayna (North Kivu) newly affected 4 September, raising DRC to 61/151 health zones; Biena and Manguredjipa first affected 26 August; Mabalako (re-)affected from 12 August; Mutwanga, Lubero, Vuhovi all active. WHO external situation report 15 (data as of 23 Aug) had already recorded the redistribution: Ituri's share of cases in the most recent 21 days fell from **84.0 % to 75.1 %** while Nord-Kivu rose to **17.6 %** and Haut-Uélé to 6.7 %. The provincial arithmetic in §4.6 shows that redistribution continuing and accelerating.
* **Capacity failure in North Kivu.** CTE/CT occupancy **115.0 %** on 5 Sep (253 patients for 220 beds), 107.7 % on 4 Sep, 118.6 % on 2 Sep, with INSP recording that **some patients continued to be cared for in non-standardised structures**. Nosocomial amplification is the classic mechanism by which a North Kivu EVD wave re-accelerates.
* **Community resistance hardening in North Kivu.** A confirmed patient escaped from Katwa; a confirmed case in Lubero refused the transit centre and **the population threatened to burn the Ebola treatment centre under construction**; a rumour that Ebola was being injected into children was hampering the measles-rubella-polio campaign at Ngeleza.
* **Response coverage gaps.** Ituri ring opening collapsed to **12 of 41 expected (29.0 %)** on 4 Sep and **18 of 60 (30.0 %)** on 5 Sep; North Kivu ring decontamination 10/30 (33.3 %) and household decontamination 6/21 (28.6 %) on 5 Sep; only **9.1 % of Ituri's strategic points of entry/control functional**; contact follow-up below the 85 % threshold in North Kivu (83.5 %), Bas-Uélé (70.4 %), Haut-Uélé (70.1 %) and Tshopo (69.6 %); **2 581 refusals of screening and 2 998 refusals of hand-washing in Ituri**, motivated by rumours of poisoned water and thermoflash thermometers.

### 3.4 Deaths are partly co-measured with cases, not purely lagged behind them

**76.0 % of confirmed deaths in the anchor window were community deaths confirmed by post-mortem swab** (171 of 225), up sharply from 63.3 % (171 of 270) the prior week; intra-CTE deaths fell to 54 over 6 days (9.0/day) from 99 over 7 days (14.1/day). For a community death, **the death is itself the detection event** — it appears in both the case and the death series on the same day. That compresses the effective case-to-death lag well below the ~9.2 d onset-to-death of WHO ERT 2014 for the *hospitalised* fraction, and is why deaths get regime-change probabilities only 0.01–0.02 below cases rather than a full-week discount. The lag constraint (deaths ≤ cases at every horizon) is still respected exactly.

The rising community share is also a **transmission** signal, not just a measurement one: deaths outside CTEs mean infectious bodies and unsafe burials in the community.

### 3.5 Countermeasures: a vaccine has arrived and it is still the wrong vaccine

The ERVEBO campaigns recorded in `pharma_summary.json` are in **Tshopo and Bas-Uélé** (cumulative 1 834 vaccinated across the two provinces; 500 frontline/incident-management staff at Buta on 5 Sep, of whom 484 encoded in DHIS2, 104 minor AEFI, no serious AEFI) — and ERVEBO is licensed against **Zaire** ebolavirus, not Bundibugyo. North Kivu's own effort is recorded only as *"preparation of the compassionate vaccination campaign"* (19 Aug), and Buta went into an **ERVEBO stockout on 5 Sep** with vaccination of frontline staff temporarily suspended and a complementary supply en route from Kisangani along the Isiro–Buta axis. There is **no ring-vaccination force capable of bending the epicentre curve down**. Therapeutics are progressing (WHO-sponsored **PARTNERS** platform trial of MBP134 / remdesivir / combination enrolling across five sites; **EBO-PEP** evaluating oral obeldesivir as post-exposure prophylaxis; **MEURI** started in Bas-Uélé 17 Aug; 16 high-risk contacts under post-exposure prophylaxis in Buta and Ganga) but these change *outcome* in a small treated fraction, not transmission at population scale within four weeks. This materially **raises** the re-acceleration weight and **lowers** the peak-decline weight relative to what a Zaire-ebolavirus outbreak with ring vaccination would warrant.

---

## 4. DRC — growth read

### 4.1 Sunday-ending weekly totals (net of retrospective harmonisation)

| week ending | cases | WoW | deaths | WoW |
|---|---|---|---|---|
| 2026-06-21 | 240 | — | 75 | — |
| 2026-06-28 | 256 | 1.065 | 112 | 1.500 |
| 2026-07-05 | 320 | 1.254 | 142 | 1.258 |
| 2026-07-12 | 339 | 1.058 | 198 | 1.399 |
| 2026-07-19 | 460 | 1.357 | 248 | 1.253 |
| 2026-07-26 | 567 | 1.233 | 296 | 1.194 |
| 2026-08-02 | 540 | 0.952 | 270 | 0.912 |
| 2026-08-09 | 579 | 1.072 | 304 | 1.126 |
| 2026-08-16 | **639** | 1.104 | **367** | 1.207 |
| 2026-08-23 | 561 | 0.878 | 302 | 0.823 |
| 2026-08-30 | 516 | 0.920 | 270 | 0.894 |

Matched 6-day windows for the incomplete anchor week:

* **cases** 31 Aug – 5 Sep **504** vs 24–29 Aug **457** → ratio **1.103 (+10.3 %)**
* **deaths** 31 Aug – 5 Sep **225** vs 24–29 Aug **231** → ratio **0.974 (−2.6 %)**

So the two consecutive down-weeks (0.878, 0.920) have been followed by an up-move of +10.3 % on cases while deaths are still marginally negative.

### 4.2 7-day trailing sums — the decisive series

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-08-17 | **655** (all-time peak) | 359 |
| 2026-08-16 | 639 | **367** (all-time peak) |
| 2026-08-23 | 561 | 302 |
| 2026-08-25 | 503 | 268 |
| 2026-08-28 | **486** (trough) | **256** (trough) |
| 2026-08-29 | 527 | 269 |
| 2026-08-30 | 516 | 270 |
| 2026-08-31 | 530 | 292 |
| 2026-09-01 | 537 | 295 |
| 2026-09-02 | 548 | 286 |
| 2026-09-03 | 573 | 271 |
| 2026-09-04 | 577 | 272 |
| **2026-09-05 (anchor)** | **563** | **264** |

Cases: **655 → 486 (−25.8 % in 11 days) → 563 (+15.8 % in 8 days)**, now **−14.0 %** below the all-time peak. Deaths: **367 → 256 (−30.2 %) → 264 (+3.1 %)**, now **−28.1 %** below peak. The case series has retraced roughly **46 %** of its decline; the death series roughly **7 %**.

### 4.3 Growth rate r, Wallinga–Lipsitch R, doubling/halving time

Discretised gamma GI: mean 15.25 d, SD 9.16 d (target 15.3 / 9.3; the difference is discretisation bias). WL gamma a = 2.707, b = 0.1769/day.

| window | cases r/day | R | T₂ (d) | deaths r/day | R | T₂ (d) |
|---|---|---|---|---|---|---|
| 7-day | **+0.0177** | **1.295** | 39 | −0.0105 | 0.847 | 66 |
| 10-day | **+0.0189** | **1.316** | 37 | +0.0033 | 1.051 | 211 |
| 14-day | +0.0068 | 1.107 | 102 | −0.0027 | 0.959 | 254 |
| 21-day | −0.0089 | 0.869 | 78 | −0.0152 | 0.784 | 46 |
| 28-day | −0.0066 | 0.902 | 105 | −0.0104 | 0.848 | 66 |

The sign flip between the 10-day and 21-day windows is the turn. Note that even the positive short-window r is *slow*: a doubling time of 37–39 days, i.e. the re-acceleration in progress is a gentle one, not the ×1.35/week of mid-July.

### 4.4 Cori instantaneous Rt (7-day sliding window)

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-08-23 | 0.94 | 0.93 |
| 2026-08-25 | 0.84 | 0.82 |
| 2026-08-28 | **0.81** | 0.79 |
| 2026-08-31 | 0.90 | 0.92 |
| 2026-09-02 | 0.95 | 0.92 |
| 2026-09-03 | **1.00** | 0.87 |
| 2026-09-04 | **1.01** | 0.88 |
| **2026-09-05** | **0.99** | 0.87 |

Case Rt has climbed **0.81 → 0.99–1.01** in eight days and is now sitting **exactly on the critical threshold**. Death Rt is holding at 0.87–0.88, consistent with mortality still working off the mid-August case cohort. Parag & Obolski 2023 define resurgence as *"a sustained R_j>1"* — three days at 0.99–1.01 is on the threshold, not yet sustained above it, which is precisely why `continued_trend` (a stall) retains the single largest probability mass at +1.

### 4.5 Chow-type structural-break scan (log R7)

| metric | window | break | F | r before | r after |
|---|---|---|---|---|---|
| cases | 14 | 2026-08-29 | 30.24 | −0.0308 | **+0.0152** |
| cases | **18** | **2026-08-29** | **76.66** | **−0.0338** | **+0.0152** |
| cases | 24 | 2026-08-25 | 34.03 | −0.0120 | +0.0150 |
| cases | 30 | 2026-08-22 | 25.38 | +0.0114 | +0.0039 |
| deaths | 14 | 2026-08-31 | 9.26 | −0.0166 | −0.0229 |
| deaths | 18 | 2026-08-29 | 19.49 | −0.0344 | −0.0042 |
| deaths | 24 | 2026-08-25 | 12.09 | −0.0149 | +0.0032 |
| deaths | 30 | 2026-08-22 | 21.29 | +0.0109 | −0.0056 |

The case break is **sharply localised at 29 August** and is the strongest signal in the whole analysis (F = 76.7 on the 18-day window), with a clean sign reversal −0.034 → +0.015/day. The death break at the same date is much weaker (F = 19.5) and reverses only to −0.004/day — deaths have flattened, not turned up. **A regime change in cases has already begun; the four-week question is whether it consolidates into a marked re-acceleration or subsides back into the stall.**

### 4.6 Provincial decomposition — the turn is North Kivu's

| province | wk to 08-23 | wk to 08-30 | R7 to 09-05 | matched 6-day WoW |
|---|---|---|---|---|
| Ituri | 398 | 361 | **354** | **0.978** |
| North Kivu | 121 | 108 | **172** | **1.640** |
| Haut-Uélé | 41 | 41 | 33 | 0.771 |
| Tshopo | 0 | 4 | 3 | 0.750 |
| Bas-Uélé | 1 | 2 | 1 | 0.000 |
| **NATIONAL** | **561** | **516** | **563** | **1.103** |

Ituri — **62.9 %** of national cases — is flat-to-slightly-declining (−11 % over two weeks). Haut-Uélé is declining. **North Kivu accounts for the entire national reversal**: +64 weekly cases against a national move of +47, i.e. more than all of it, and its share has risen from 21.6 % to **30.6 %** in two weeks. Chowell et al. 2015 is the licence for reading the national curve this way — *"local epidemics are asynchronous and exhibit slow growth patterns"*; the national aggregate is a sum of desynchronised provincial epidemics and its shape is being reset by the newest of them.

The arithmetic that drives the forecast: if Ituri holds at 354 and Haut-Uélé/Tshopo/Bas-Uélé at 37, then at +4 weeks the national total is 391 + 172·(1+g_NK)⁴.

| sustained North Kivu weekly growth | NK at +4 | national at +4 | vs anchor 563 |
|---|---|---|---|
| +25 % (half the observed +64 %) | 420 | 811 | **+44 %** → clear `reacceleration` |
| +12 % | 271 | 662 | +17.6 % (≈ +4.1 %/wk) → boundary of `continued_trend` |
| 0 % | 172 | 563 | 0 % → `plateau` |
| −15 % (NK mean-reverts) | 90 | 481 | −15 % → `peak_decline` |

North Kivu need sustain only **rather less than one-fifth** of its observed one-week growth for the national curve to leave the continued-trend band on the upside. That is the single most important number in this forecast.

### 4.7 Reads

* **Cases — decelerating decline that has crossed into a stall and is tilting up.** Peak 17 Aug, trough 28 Aug, +15.8 % since; Rt ≈ 1.00; structural break dated 29 Aug; short-window r positive at a slow doubling time (37–39 d); the reversal is provincially concentrated and is confirmed by positivity rising on falling test volume. Not a reporting artifact.
* **Deaths — plateauing after a genuine decline, one to two weeks behind cases.** Peak 16 Aug, trough 28 Aug, +3.1 % since; Rt 0.87; break at 29–31 Aug reversing only to ≈flat; matched 6-day WoW still −2.6 %. The mid-August case decline is still working through mortality, so the death series has not yet had to absorb the late-August case rebound. It will, at +1 to +3 — and because 76 % of confirmed deaths are community post-mortem swabs, that transmission will be fast.

### 4.8 Balance of forces

**Upward (toward `reacceleration`)**

1. North Kivu weekly cases +64 % on **falling** test volume with positivity 9.3 % → 18.1 % (32.3 % on 5 Sep) — a real, non-artifactual acceleration in a province that has been the site of two prior EVD resurgences.
2. Cori Rt back on 1.00 from 0.81, and the Chow break already dated 29 August with F = 76.7.
3. North Kivu CTE/CT **over-saturated at 115 %** with patients in non-standardised structures — nosocomial amplification with no spare isolation capacity; Matanda, Musienene and Katwa CTEs still under construction.
4. Community resistance hardening exactly where the epidemic is accelerating: Katwa CTE threatened with burning, escape from Katwa, Lubero refusal, Ngeleza injection rumour.
5. Response coverage collapsing in the epicentre: Ituri ring opening 29–30 %, 9.1 % of strategic PoE functional, 2 581 screening refusals; contact follow-up below threshold in four of six provinces.
6. **No effective vaccine.** ERVEBO does not protect against Bundibugyo, the North Kivu campaign is only in "preparation", and Bas-Uélé is in stockout. §3.5.
7. Continuing geographic expansion — Kayna newly affected 4 Sep (61/151 health zones); WHO's own 21-day redistribution away from Ituri.
8. **Roosa et al. 2020**: every model in a published DRC multi-model ensemble missed the Feb-2019 North Kivu resurgence. Error in this setting is asymmetric to the upside, and **Parag & Donnelly 2022** show why — *"resurgence cannot be reliably detected without significant delays of the order of the generation time of the disease"* (≈15 d here), so the data available at the anchor systematically **under**-signals a resurgence in progress.

**Downward (toward `peak_decline`)**

1. **Ituri, 63 % of the burden, is genuinely off its peak** — 398 → 361 → 354 weekly, matched 6-day WoW 0.978 — and its positivity is flat-to-down (17.8 % → 17.3 %) on *rising* volume, the clean signature of a real local decline.
2. Haut-Uélé declining (41 → 41 → 33, 6-day WoW 0.771) with all three expected rings decontaminated (100 %) and 16/16 households.
3. Deaths still **−28.1 %** below peak with Rt 0.87 and a negative matched 6-day WoW.
4. Response inputs are large and arriving: 78 274 hooded coveralls, >5.53 m examination gloves, 158 800 Level-3 gowns, 261 hospital beds, 10 076 infrared thermometers into the Ituri and Kivu hubs, with a further 174 200 coveralls and 4.19 m gloves in transit; PPE/IPC at US$5.05 m the largest procurement category.
5. Ituri CTE occupancy only 52.1 % (510 of 978 beds) — the epicentre still has isolation headroom, and 32 patients were declared cured on 5 Sep alone (cumulative recoveries 1 548).
6. National contact follow-up **85.7 %**, above the 85 % threshold, with Ituri at 90.9 %.
7. Therapeutics scaling (PARTNERS across five sites; EBO-PEP obeldesivir; MEURI in Bas-Uélé; 16 contacts on post-exposure prophylaxis) — small population effect within four weeks, but non-zero and one-directional.

**Toward `plateau`**

The two force-sets are of comparable size and act on **different provinces**: Ituri declining at 63 % weight against North Kivu accelerating at 31 % weight. A sum of a declining large component and an accelerating small component is, arithmetically, most often a **flat** aggregate — and the observed R7 path (639 → 561 → 516 → 563) is already an oscillation about a flat level rather than a trend. Historical EVD experience in North Kivu (2018–20) is of oscillating multi-wave plateaus with repeated stall-and-rebound cycles, not clean monotone paths.

---

## 5. Method: from the read to probabilities

**Step 1 — four-component Monte-Carlo simulator** (script §5, §9; 500 000 draws, seed 20260908). Each province is an AR(1) process on weekly log-growth, `g ← κ·g + (1−κ)·μ + σ·ε`, clipped at ±cap, initialised at its own observed growth and level:

| component | L₀ | g₀/wk | AR(1) target μ | κ | σ_innov | cap |
|---|---|---|---|---|---|---|
| Ituri | 354 | −0.040 | N(−0.020, 0.110) | 0.45 | 0.125 | 0.40 |
| North Kivu | 172 | **+0.250** | N(**+0.090**, 0.190) | 0.50 | 0.250 | 0.60 |
| Haut-Uélé | 33 | −0.130 | N(−0.030, 0.210) | 0.45 | 0.310 | 0.65 |
| Tshopo + Bas-Uélé | 4 | 0.000 | N(+0.120, 0.300) | 0.55 | 0.550 | 0.90 |

Component levels sum to **563 = the anchor R7 exactly**. North Kivu's g₀ is set to +0.250 — well below its observed +0.640 — and its AR(1) target to only +0.090/week, i.e. the simulator assumes strong mean reversion of the North Kivu burst rather than extrapolating it. Component-implied national first-week growth is **+0.0535/week**, above the g₀ reference of +0.030 and far below the observed +0.098.

**Step 2 — reporting artifacts on the reported series.** Each simulated week draws a multiplicative artifact: 10 % chance of a positive backlog/harmonisation dump (lognormal |N(0.25, 0.15)|), 12 % chance of a negative non-reporting shock (|N(0.16, 0.10)|), plus a one-off +3 % catch-up mass at +1 with probability 0.45 for the 6-day anchor week and the flagged 31 Aug alert spike. Deaths get an independent pair: 12 % positive (the 366 unallocated Ituri CTE deaths landing) and 14 % negative (post-mortem swab refusals).

**Step 3 — deaths.** An AR(1) pulled toward the *simulated case* growth at a lag drawn from {0, 1, 2} weeks with probabilities {0.45, 0.40, 0.15} — the heavy weight on lag 0 is the co-measurement of §3.4 — plus a small CFR drift (48.6 % → 48.1 % crude) decaying geometrically.

**Step 4 — endpoint classification** against the band d(h) = 0.12·√h, per §2.5. Median simulated reported weekly cases: **+1: 599, +2: 628, +3: 677, +4: 737** (10–90 % band at +4: 401–1 397). Median simulated weekly deaths: +1: 268, +2: 279, +3: 294, +4: 315.

**Step 5 — band sensitivity** (`any_substantial_change`, cases):

| band | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| 0.12·√h | 0.43 | 0.52 | 0.59 | 0.64 |
| 0.16·√h | 0.29 | 0.39 | 0.48 | 0.53 |
| 0.20·√h | 0.19 | 0.28 | 0.37 | 0.43 |

### Judgement adjustments applied, and why

Raw simulator output at band 0.16 (continued / plateau / peak_decline / reacceleration):

* cases: +1 0.709/0.000/0.097/0.194 | +2 0.610/0.023/0.132/0.235 | +3 0.529/0.047/0.136/0.288 | +4 0.471/0.074/0.131/0.325
* deaths: +1 0.616/0.000/0.125/0.259 | +2 0.479/0.037/0.147/0.338 | +3 0.409/0.082/0.143/0.367 | +4 0.360/0.117/0.131/0.393

Two documented departures:

1. **`plateau` restored at +1 (0.000 → 0.13).** `plateau` is the classifier's *residual* after the other three, and the gating on `reacceleration` and `peak_decline` is loose enough that at h = 1 the residual is structurally empty. That is a classifier artifact, not a substantive claim. With the reference regime a near-flat +0.030/week, an outcome that settles at exactly flat — distinguishably off the mild uptilt but with no clear peak-and-decline — is one of the most plausible single outcomes at every horizon, and §4.8 argues it is the *modal* outcome of a declining-Ituri-plus-accelerating-North-Kivu sum. `plateau` is set to **0.13 / 0.15 / 0.16 / 0.17**, taken out of `continued_trend`.
2. **The aggregate is independently corroborated by the band scan.** The resulting `any_substantial_change` for cases (0.43 / 0.53 / 0.59 / 0.63) reproduces the **band-0.12 sensitivity run** (0.43 / 0.52 / 0.59 / 0.64) almost exactly — i.e. the judgement layer is equivalent to adopting the ±12 %/week threshold argued for in §2.5 on noise grounds, reached by a second route.

`reacceleration` and `peak_decline` are carried across essentially unchanged (cases reacc 0.19/0.24/0.29/0.33 → **0.20/0.25/0.28/0.30**; peak_decline 0.10/0.13/0.14/0.13 → **0.10/0.13/0.15/0.16**). The +4 reacceleration is trimmed and the +3/+4 peak_decline lifted slightly because the AR(1) North Kivu target μ = +0.090/week keeps compounding for four straight weeks whereas historical EVD provincial bursts mean-revert on roughly a two-to-three-week timescale. Deaths sit **0.01–0.02 below cases** at each horizon: enough to respect the case-to-death lag constraint, but not a full week's discount, because 76 % of confirmed deaths are community post-mortem swabs and death is itself the detection event (§3.4).

**Note on the near-degeneracy of `continued_trend` and `plateau` this round.** With g₀(cases) = +0.030/week the reference regime is itself nearly flat, so "the current regime persists" and "incidence has levelled off" are close neighbours. The band resolves them operationally: `continued_trend` absorbs outcomes within ±12 %·√h of the mild uptilt, and `plateau` captures outcomes that flatten to *exactly* flat (or oscillate and net to flat) far enough off that tilt to be distinguishable, without a clear peak-and-decline. Readers comparing to the 2026-09-01 round should note that `plateau` was a much stronger *change* claim then, when the reference regime was a decline; the drop from 0.17–0.24 to 0.13–0.17 is largely this redefinition, not new evidence against flattening.

---

## 6. Final probabilities — DRC (anchor 6 604 cases / 3 175 deaths, 2026-09-05)

### Cases

| horizon | horizon_date | days | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-13 | 8 | **0.57** | 0.43 | 0.13 | 0.10 | 0.20 |
| +2 | 2026-09-20 | 15 | 0.47 | **0.53** | 0.15 | 0.13 | 0.25 |
| +3 | 2026-09-27 | 22 | 0.41 | **0.59** | 0.16 | 0.15 | 0.28 |
| +4 | 2026-10-04 | 29 | 0.37 | **0.63** | 0.17 | 0.16 | **0.30** |

### Deaths

| horizon | horizon_date | days | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-13 | 8 | **0.59** | 0.41 | 0.13 | 0.10 | 0.18 |
| +2 | 2026-09-20 | 15 | 0.49 | **0.51** | 0.15 | 0.13 | 0.23 |
| +3 | 2026-09-27 | 22 | 0.43 | **0.57** | 0.16 | 0.15 | 0.26 |
| +4 | 2026-10-04 | 29 | 0.39 | **0.61** | 0.17 | 0.16 | 0.28 |

Reading these: at **+1** the single most likely outcome for both metrics is that the current **stall persists** (0.57 / 0.59) — eight days is under one generation interval, and Parag & Donnelly 2022 is explicit that resurgence *"cannot be reliably detected without significant delays of the order of the generation time"*, so the reported series at 13 September will most likely still look like the anchor. By **+4** the balance has tipped: a substantial change is more likely than not (0.63 / 0.61), and **re-acceleration is the single most likely** of the three change modes at every horizon from +1 onward (0.20 → 0.30 for cases), reflecting that the change has demonstrably *already started* (Chow break 29 Aug, Rt 1.00) and that North Kivu need sustain under a fifth of its observed growth to carry the national curve out of the band on the upside. `peak_decline` (0.10 → 0.16) is the minority mode and requires Ituri's decline to steepen enough to swamp North Kivu — possible, since Ituri is 63 % of the burden and its decline is real, but it must overcome a province with no isolation headroom, no effective vaccine and hardening community resistance.

---

## 7. Leading indicators to watch (in order of diagnostic value)

1. **North Kivu positivity against samples analysed, daily.** The decisive test. Positivity holding ≥18 % (let alone the 32.3 % of 5 Sep) on flat or falling volume → re-acceleration consolidating. Positivity falling back toward 9–10 % while samples hold → the burst was a detection catch-up and the stall resumes.
2. **North Kivu's share of national confirmations.** 21.6 % (wk to 23 Aug) → 30.6 % (R7 to 5 Sep). Crossing ~35 % makes the national curve North Kivu's to set; falling back below 25 % restores Ituri's declining trend to control.
3. **The living/deceased split of North Kivu confirmations.** 14 living vs 17 deceased on 5 Sep. If the deceased share stays above half, living cases are being missed and the reported curve understates transmission; a shift back toward living-dominant means case-finding is catching up.
4. **North Kivu CTE/CT occupancy.** 115 % on 5 Sep with patients in non-standardised structures. Matanda, Musienene and Katwa coming online (all recorded as works ongoing) would relieve it; sustained >110 % is an active amplification mechanism.
5. **Ituri weekly confirmations and positivity.** 354/wk at 17.3 %. Ituri turning back up would remove the only large downward force in the system.
6. **Cori Rt for cases.** Three consecutive days at 0.99–1.01. Per Parag & Obolski 2023, resurgence is *"a sustained R_j>1"* — a week clearly above 1.05 would be the confirmation; a fall back below 0.90 would kill the re-acceleration branch.
7. **Deaths R7 relative to 264.** The late-August case rebound must show in deaths at +1 to +3. Deaths R7 climbing back through ~300 confirms; holding at 250–270 supports plateau; falling below 230 supports peak_decline.
8. **Community-death share.** 76.0 % and rising (from 63.3 %). A further rise means unsafe burials and missed living cases; a fall toward 60 % means case-finding is getting ahead of mortality again.
9. **Ituri ring opening.** 29–30 %, collapsing. Recovery toward 70 %+ (as on 3 Sep) would be the first real downward mechanical force in the epicentre.
10. **Retrospective harmonisation events.** The 22 July event was +272 cases / +174 deaths in one day. Any such dump inside a horizon week will mimic a re-acceleration; check the SitRep text before believing a jump.
11. **Newly affected health zones.** 61/151, with Kayna added 4 Sep. Two or more new zones per week is expansion; zero for two weeks is consolidation.
12. **ERVEBO logistics in Bas-Uélé/Tshopo** — informative about response capacity generally, but not about epicentre transmission, since the vaccine does not cover Bundibugyo.

---

## 8. Key uncertainties

1. **Is the North Kivu burst sustained transmission or a one-week detection level-shift?** The positivity-on-lower-volume test says transmission, but a single week of data with 17 of 31 confirmations arriving as corpses could also be a post-mortem-swab catch-up producing a step rather than a trend. This is the dominant uncertainty and it is why `reacceleration` sits at 0.20–0.30 rather than 0.40+.
2. **The 6-day anchor week.** Every WoW figure is matched 6d-vs-6d, but the 7-day trailing sum at the anchor still contains one day fewer of the newest reporting behaviour than a full week would.
3. **`continued_trend` vs `plateau` near-degeneracy.** With g₀ ≈ 0 the two events are operationally close (§5 note); the split between 0.57 and 0.13 at +1 is band-dependent, though the *aggregate* `any_substantial_change` is robust across the sensitivity scan and is the quantity to trust.
4. **Ituri's 366 unallocated CTE deaths.** National mortality is complete, but if this block is ever reallocated *and* revised, the death series could take a step that looks like a regime change.
5. **Right-truncation and the 2026-08-05 gap.** Small, but the increments across that gap are interpolated.
6. **Whether Ituri's decline is real or an ascertainment artifact.** WHO's caution of 23 August applies directly: *a reduction in reported cases without a corresponding reduction in deaths — as in Bunia, where deaths rose 29.8 % while reported cases fell 6.6 % — may reflect differences in case ascertainment, reporting delays or the lag between case detection and death rather than a true decline*. Ituri's flat positivity on rising volume argues the decline is real, but the 9.1 %-functional points of entry and 2 581 screening refusals argue its case-finding is degrading.
7. **Security and access.** Escapes, isolation refusals and the threat to burn the Katwa CTE can interrupt both transmission control and reporting, and the two move the reported curve in opposite directions.
8. **Model structure.** The AR(1)-per-province simulator has no explicit susceptible depletion, no explicit intervention response function and no cross-province coupling. Over four weeks in a country of this size depletion is negligible, but the absence of coupling probably understates the tail in which North Kivu seeds Ituri's northern zones or vice versa.
9. **Known upside asymmetry.** Roosa et al. 2020 — every model in a published DRC ensemble missed the Feb-2019 North Kivu resurgence. If this forecast is wrong, the base rate says it is most likely wrong by having under-weighted `reacceleration`.

---

## 9. How the previous rounds are tracking

| round | metric | any_substantial_change +1 → +4 | reacceleration +1 → +4 | what actually happened |
|---|---|---|---|---|
| 2026-08-04 | cases | 0.74 / 0.77 / 0.74 / 0.75 | — | R7 peaked 17 Aug then fell 26 % — a substantial change did occur within the window. Well called on the aggregate, though the round was over-confident at +1. |
| 2026-08-11 | cases | 0.43 / 0.55 / 0.62 / 0.66 | 0.15/0.15/0.14/0.13 | the 17 Aug peak-and-decline landed at ≈+1/+2. Aggregate good. |
| 2026-08-18 | cases | 0.40 / 0.52 / 0.58 / 0.61 | 0.15/0.15/0.14/0.13 | the decline through 28 Aug was the called `peak_decline`; the round's +3/+4 (06 Sep / 13 Sep) is now being resolved by the *re-acceleration*, which the round weighted at only 0.14/0.13. **Under-weighted the up-branch.** |
| 2026-08-25 | cases | 0.44 / 0.54 / 0.59 / 0.62 | 0.17/0.17/0.16/0.16 | +1 (30 Aug) fell inside continued decline — correct. +2 (06 Sep) is the rebound week: the round put 0.17 on it. **Under-weighted again.** |
| 2026-09-01 | cases | 0.38 / 0.49 / 0.57 / 0.62 | 0.12/0.13/0.14/0.14 | anchored 30 Aug, one day *after* the Chow break, and still read the regime as "decline decelerating" with `plateau` (0.17–0.24) as the leading change mode and `reacceleration` at 0.12–0.14. The rebound to 563 by 5 Sep and Rt to 1.00 says **this was the biggest miss of the series on the direction of the change.** |

**The lesson applied this round:** three consecutive rounds under-weighted the upside while the peak-and-decline reading dominated. The evidence has now changed decisively (Chow F = 76.7 at 29 Aug; Rt 0.81 → 1.00; North Kivu positivity doubling on lower volume), and the Roosa et al. 2020 base rate says the error in this setting runs upward. `reacceleration` is therefore roughly doubled to **0.20–0.30** and is the leading change mode for the first time in the series.

---

## 10. What changed since the 2026-09-01 round, and why

| | 2026-09-01 | 2026-09-08 |
|---|---|---|
| anchor | 6 100 / 2 950 (30 Aug) | **6 604 / 3 175 (5 Sep)** |
| cases R7 | 516 | **563** (+9.1 %) |
| deaths R7 | 270 | **264** (−2.2 %) |
| reference g₀ cases | declining | **+0.030/week (stall, slight uptilt)** |
| Cori Rt cases | ~0.87 | **0.99–1.01** |
| Chow break | not yet resolvable | **29 Aug, F = 76.7, −0.034 → +0.015/day** |
| North Kivu weekly | 108 | **172 (+59 %)**, share 21.6 % → 30.6 % |
| North Kivu positivity | 9.3 % on 182 samples/day | **18.1 % on 151/day** |
| CSV tail defects | fifth consecutive round of repairs | **zero — first clean round** |
| leading change mode, cases | `plateau` (0.17–0.24) | **`reacceleration` (0.20–0.30)** |
| cases any_change +1→+4 | 0.38 / 0.49 / 0.57 / 0.62 | **0.43 / 0.53 / 0.59 / 0.63** |
| deaths any_change +1→+4 | 0.36 / 0.47 / 0.55 / 0.60 | **0.41 / 0.51 / 0.57 / 0.61** |
| `peak_decline` +4, cases | 0.24 | **0.16** |

Four substantive changes: (i) the reference regime moved from *declining* to *flat*, which mechanically converts a large part of last round's `plateau` mass into `continued_trend`; (ii) `reacceleration` roughly doubled on the Chow/Rt/positivity evidence; (iii) `peak_decline` fell by a third at +4, because a *further* clear peak-and-decline now requires a **new** downward turn from a flat base rather than the continuation of an existing decline; (iv) the aggregate rose modestly at every horizon. The CSV tail also reconciled cleanly for the first time, removing a standing caveat.

---

## 11. Self-check

Run programmatically at the end of `scripts/forecast_turning_points_2026-09-08.py` — **ALL PASS**:

* header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` ✓
* **DRC: 40 rows** (1 country × 2 metrics × 5 events × 4 horizons) ✓
* `continued_trend + any_substantial_change = 1` at every (country, metric, horizon) — max deviation **0.0000** ✓
* `any_substantial_change = plateau + peak_decline + reacceleration` — max deviation **0.0000** ✓
* all probabilities ∈ [0, 1] ✓; **no 0.00 and no 1.00** (min 0.10, max 0.63) ✓
* **death regime-change probability ≤ case probability at every horizon**, both in aggregate and component-wise ✓
* all four horizon dates are **Sundays** (2026-09-13, 09-20, 09-27, 10-04) and all on/after `forecast_date` ✓
* anchor 2026-09-05 is a Saturday → 6-of-7-day anchor week explicitly flagged and handled by matched 6-day windows ✓
* **monotonicity not imposed**: each horizon is an endpoint comparison; cases `any_substantial_change` = [0.43, 0.53, 0.59, 0.63] rises here because the evidence rises, while `plateau` and `peak_decline` are non-monotone in the underlying simulator ✓
* every outbreak figure traces to an in-repo file (§1.1) and is reconciled by two independent routes (§1.2); every method parameter carries a URL and access date (§1.3) ✓

**Scope note.** This deliverable estimates the **probability that the shape of the reported curve changes** — a regime classification. It is *not* a forecast of case or death counts (`forecasts/numbers/`), of cross-border spillover (`forecasts/spread/`), or of under-ascertainment (`forecasts/underreporting/`, `forecasts/future_underreporting/`). The median simulated weekly counts in §5 are internal to the classifier and should not be read as a numeric forecast.

**Artifact flag.** The single most likely way this forecast is wrong in the *up* direction being spurious is if North Kivu's one-week burst is a post-mortem-swab detection catch-up (17 of 31 confirmations deceased on 5 Sep) rather than sustained transmission. The positivity-against-volume test (18.1 % on 151 samples/day vs 9.3 % on 182/day) argues against that and is the reason the re-acceleration branch is weighted as heavily as it is — but one week is one week, and indicator 1 in §7 is how to settle it.
