# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**forecast_date:** 2026-08-25 (Tuesday, from the run context)
**Output CSV:** `forecasts/turning_points/2026-08-25_full.csv` — 40 rows = **1 country** × 2 metrics × 5 events × 4 horizons
**Analysis script:** `forecasts/turning_points/2026-08-25_turning_point_model.py` (data reconciliation, weekly / growth-rate / Rt / change-point analysis, four-component Monte-Carlo regime classifier, tolerance-band sensitivity, CSV emission + programmatic self-check)
**Prior rounds used as priors, not copied:** `forecasts/turning_points/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`, `2026-08-18_full.csv` and `reasoning/2026-08-18_turning-point-forecast-full.md`. §9 records how they are tracking, §10 what changed.
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes — a regime classification — **not** case/death counts, spillover risk, or under-ascertainment.

> **Headline.** The re-acceleration that the 2026-08-18 round made its reference regime **has itself broken — downward.** The 7-day trailing sum of confirmed cases peaked at **655 on 17 August**, the highest of the outbreak, and has fallen to **567 on 22 August**; deaths peaked at **364 on 16 August** and stand at **317**. The 18-day Chow scan puts a break at **2026-08-15 for both metrics**, reversing the sign of r (cases +0.0212 → −0.0147/day, F = 28.4; deaths +0.0241 → −0.0180/day, F = 48.9). Ituri's laboratory positivity fell from **27.6 % to 20.5 % on identical sample volume** (289 vs 288 samples/day). The reference regime for `continued_trend` is therefore **a mild decline of ≈ −10 %/week**, and the salient changes to forecast are the decline *stalling* (plateau), the decline *consolidating* (peak_decline), and a *second* upward reversal like the one of 5 August.
>
> **The artifact flag of the round.** The single lowest day, **22 August (55 new confirmations)**, is demonstrably a reporting-completeness dip, not a transmission collapse: Ituri analysed **173 samples against 389 the day before and 300/day over 12–21 August**, national alert volume fell to **1 164 from 1 656**, point-of-entry traveller counts fell to **246 466 from 318 703**, and **eight of Ituri's health zones failed to transmit contact-follow-up data**. The anchor week is short by roughly **20–26 cases (~4 %)**, so the true weekly fall is nearer **−9 %** than **−13 %**, and a rebound in the week to 30 August will be **partly artifact recovery, not renewed transmission**.

---

## 1. Sources

### 1.1 In-repo (every outbreak figure below traces here — no web figures for the current outbreak, no remembered numbers)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries / suspected, daily | 2026-05-14 → 2026-08-22 as shipped; **nine defective, mis-dated or column-transposed tail rows repaired** (§1.2) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every fallback row | `github.files[*].latest_date = 2026-08-20` (mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, cases 5 375 / deaths 2 557 / recovered 1 167); `insp_fallback` for **2026-08-22** → `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/100.pdf`, report number 100, only two indicators extracted (`cases 2642`, `recovered 1200`); `insp_gap_fallbacks` for 2026-08-21 (N°099, `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/`), 2026-08-18 (N°096), 2026-08-16 (N°094), and the earlier 08-12/13/14, 08-05/06 rows |
| `data/spread-summaries/spread_summary.json` | 73 entries; national and **provincial** records quoting **each INSP SitRep by number and reporting day** with its 24-h notified counts and cumulative totals; health-zone status and last-confirmed-case dates | to **2026-08-22** (INSP N°0100); WHO external situation report 14 (data as of 16 Aug); Africa CDC brief No. 91 (16 Aug) |
| `data/context-summaries/context_summary.json` | 204 entries; surveillance / data quality, laboratory positivity and volume, alert management, contact tracing, points of entry, security, funding | to 2026-08-22 (reporting day) |
| `data/npi-summaries/npi_summary.json` | 151 entries; laboratory, IPC / ring decontamination, safe burial, points of entry, risk communication, logistics, bed occupancy | to 2026-08-22 (reporting day) |
| `data/pharma-summaries/pharma_summary.json` | 78 entries; bed capacity and occupancy, CTE saturation, PARTNERS / EBO-PEP / MEURI trials, BDBV vaccine status, **Ervebo consignment and "compassionate vaccination"** | to 2026-08-22 (reporting day) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | daily new + cumulative confirmed cases (**0 new on every day since 2026-06-21**); snapshot 20 confirmed cases, 2 deaths, 18 recoveries, **0 contacts under follow-up**, 821/831 contacts having completed 21-day follow-up | dashboard as-of **2026-07-28** — now four weeks stale |
| `data/*/screened_reports.json` | source inventory and screening dates | newest INSP `2026-08-22_INSP_report.pdf` (screened 2026-08-24); newest AfroWHO `2026-08-16_afro_who_reports.pdf` (screened 2026-08-19); newest AfricaCDC `2026-08-16_bundibugyo_sitrep.pdf` (screened 2026-08-20) |

**Reporting week-ending = Sunday**, verified programmatically against **every** AfroWHO weekly-bulletin date in `screened_reports.json` (2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, 08-02, **08-16** — all Sundays; the single Monday, 2026-05-18, is the first bulletin of the outbreak). The anchor 2026-08-22 is a **Saturday**, one day short of the week ending Sunday 2026-08-23, so all headline arithmetic is done on **7-day trailing sums**, which are day-of-week free and complete at every date.

### 1.2 Reconciliation of the tail of the numeric CSV — a data defect that has now recurred four rounds running

The shipped `DRC_numerical_data_daily.csv` is **wrong or missing on nine of its last twenty rows**. Every repair is taken from the INSP situation report quoted by number and reporting day in `spread_summary.json`. INSP is the national MoH institute and outranks the GitHub mirror on both value and date; where both exist they agree exactly (the mirror's `latest_date = 2026-08-20` carries 5 375 / 2 557 / 1 167, identical to INSP N°098).

| CSV row as shipped | Defect | Repaired value and source |
|---|---|---|
| `2026-08-05` blank; `2026-08-06` = `5, 53, 3, 4, 2`; `2026-08-07` absent; `2026-08-08` holds N°085's figures | parser artifacts / mis-dating, carried over from the 2026-08-18 round | 4 053 / 1 851 (N°083); 4 120 / 1 887 (N°084); 4 209 / 1 916 (N°085, re-dated to 08-07); 4 294 / 1 960 (N°086) |
| `2026-08-12`, `08-13`, `08-14` — deaths column holds `634`, `749`, `777` | **column mis-assignment** (cumulative deaths cannot fall from 2 128) | deaths **2 184 / 2 214 / 2 272** — INSP N°090 / N°091 / N°092 |
| `2026-08-16` — deaths blank, recovered `1061` | extraction found only two indicators (metadata `grid_indicators_found`) | deaths **2 378** — INSP **N°094**, reporting day 16 Aug (76 new confirmations; 30 community + 23 CTE deaths); WHO external sitrep 14 gives the same 5 021 / 2 378 |
| `2026-08-18` — `5 208` cases, deaths blank, recovered `2476` | **the value in the *recovered* column is the death series** (recovered was 1 091 on 08-17 and 1 152 on 08-19) | deaths **2 476** — INSP **N°096**, reporting day 18 Aug (103 new confirmations; 35 community + 21 CTE deaths) |
| `2026-08-21` — cases `2606`, recovered `5458` | **columns transposed**: cases cannot fall from 5 375 to 2 606 | cases **5 458**, deaths **2 606** — INSP **N°099** (83 new confirmations; 27 community + 22 CTE deaths; Mutwanga newly affected) |
| `2026-08-22` — cases `2642`, recovered `1200`, deaths blank | **cases column holds the death series**; the case series is absent | deaths **2 642**, recovered 1 200, cases **5 514** — INSP **N°0100** (55 new confirmations + 1 Haut-Uélé reconciliation case; 23 community + 13 CTE deaths) |

**Consequence, and why it matters this round.** Taken at face value the CSV shows cumulative confirmed cases *collapsing* from 5 375 (20 Aug) to 2 606 (21 Aug) and 2 642 (22 Aug) — a fall of more than half — in the exact week in which the first genuine turning point of the outbreak appears. Anyone reading the shipped file naively would report an impossible 52 % drop and would have no death series at all for 16 and 18 August. **Flagged.** This is the fourth consecutive round in which the automated extraction has broken at the tail, and the failure mode has changed each time.

### 1.3 Web sources — **methods and parameters only**, no current-outbreak figures. All accessed 2026-08-25.

* **Cori et al., *Am J Epidemiol* 2013 — instantaneous-Rt framework / EpiEstim**: [academic.oup.com/aje/article/178/9/1505/89262](https://academic.oup.com/aje/article/178/9/1505/89262), package docs [mrc-ide.github.io/EpiEstim](http://mrc-ide.github.io/EpiEstim/). Used for the sliding-window instantaneous Rt in §4.4.
* **Ebola generation interval, gamma, mean 15.3 d, SD 9.3 d** — WHO Ebola Response Team, *NEJM* 2014;371:1481–1495, [nejm.org/doi/full/10.1056/NEJMoa1411100](https://www.nejm.org/doi/full/10.1056/NEJMoa1411100). The task's ~14-day generation-time instruction is honoured; the gamma form is used for the primary numbers. The same source is the basis for the short **onset-to-death interval** (median ~8–9 days) that governs the case-to-death lag.
* **Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604 — r → R for a gamma generation interval**, `R = (1 + r/b)^a` with `a = (15.3/9.3)² = 2.707`, `b = a/15.3 = 0.1770`: [royalsocietypublishing.org/doi/10.1098/rspb.2006.3754](https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754).
* **Right-truncation / reporting-delay bias — Bizzotto, Guzzetta et al., *Front Public Health* 2024;12:1430920**: [frontiersin.org/…/fpubh.2024.1430920/full](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full). "*delays result in an underestimation (right-truncation) of epidemic curves for symptom onset dates close to the date of reporting*"; the paper frames the two operational questions as "*until what date in the past can the epidemic curve (and therefore R estimates) be trusted*" and "*how the incompleteness in recent data affects the accuracy of R estimates*", reporting median absolute R error rising from 0.042 at 90 % completeness to 0.116 at 70 %. **This is the single most load-bearing methodological citation of the round**: it is the formal basis for treating the 22 August dip as suspect rather than as signal (§3.2).
* **Change-point detection lag** — growth-rate change points are detected **3–5 weeks after they occurred** under both iterative sequential regression and GAM second-derivative methods: [PMC7616874](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/). This is why the 15 August downward break is treated as real-but-provisional, and why the Chow scan's answer depends on the window length (§4.5).
* **Forecast base rate for EVD resurgence** — Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 2020: 29 weekly 1-to-4-week-ahead forecasts of the 2018–20 DRC epidemic with seven models. "*This approach would also have failed to predict the February 2019 resurgence, like the other early projections*"; the sub-epidemic framework "*can only predict constant or decreasing sub-epidemic wave sizes*": [PMC7482568](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/). Used as a prior that forecast errors in this setting are **asymmetric to the upside**.
* **EVD wave base rate** — the 2018–20 Kivu epidemic ran in **three successively larger waves** (907 → 1 104 → 1 477 cases): [PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/). West Africa 2014–16 likewise showed multiple waves per country and a "*second type of turning point … where the growth rate of the cumulative case number begins to increase again, signifying the beginning of the next wave*" ([arXiv:1503.06908](https://arxiv.org/abs/1503.06908)). Used as a prior on how often an EVD curve that has turned down resumes growth.

**Validation before use.** The discretised gamma GI pmf built by the script reproduces mean **15.25 d / SD 9.15 d** against the target 15.3 / 9.3 (discretisation bias only).

---

## 2. Framing

### 2.1 Countries included

* **DR Congo** — status `active`; last confirmed case **2026-08-22**; **57 of 151 health zones** and 246 of 3 104 health areas affected across **six** provinces (Ituri 28/36, North Kivu 13/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 2/11). Two new health zones were added inside the anchor week: **Viadana** (Bas-Uélé, INSP N°096, 18 Aug) and **Mutwanga** (North Kivu, INSP N°099, 21 Aug).

### 2.2 Countries excluded (and why)

* **Uganda — EXCLUDED, outbreak formally closed.** `spread_summary.json` carries Uganda at `status = ended`, last confirmed case 2026-06-21. Uganda's Ministry of Health declared the outbreak over on **2026-07-28**; WHO's external situation report 12 (data as of 2 August) records the **full 42 days elapsed**, the last confirmed patient discharged on 16 July, all identified contacts having completed 21-day follow-up and **none under active monitoring**; Africa CDC briefs No. 71–83 repeat that Uganda's 20 confirmed cases / 2 deaths / 18 recoveries are retained *only* as historical continental totals and are **not included in DRC operational indicators**. The inclusion rule requires active/ongoing transmission and explicitly excludes formally closed outbreaks, so Uganda does not qualify. WHO nonetheless assesses Uganda at **high risk of re-introduction** from the DRC along the Mahagi–Aru–Ariwara corridors — but a re-introduction is a spillover event, which this forecast explicitly does not cover. The repo's Uganda dashboard is in any case stale at 2026-07-28 and shows 0 new cases on every day since 2026-06-21, 0 contacts under follow-up and 821 of 831 listed contacts having completed 21-day follow-up. *(Consistent with the 2026-08-04, 2026-08-11 and 2026-08-18 rounds.)*
* **France** — one imported case (ALIMA intensive-care physician returning from Bunia, notified 2026-06-24, isolated on arrival at Charles de Gaulle), no local transmission; `status = ended`. **Excluded as a single imported case.**
* **Germany** — one medevac case (a US humanitarian logistics worker infected in Bunia, evacuated to the high-level isolation unit at Frankfurt University Hospital), no local transmission, no onset/confirmation date given (`last_confirmed_case_date = None`), and Germany does not appear in WHO's country summary table. Carried as `active` in `spread_summary.json` only because the case was reported in the week preceding the 12 July report. **Excluded as a single imported/medevac case with no local transmission.**
* **Inside the DRC**, South Kivu remains `ended` (Miti-Murhesa, last case 2026-05-29; **68 days without a new confirmed case on 17 August**, no active contacts), and Boga, Adja, Rungu, Lubunga and Mangobo are `silent` — none of this changes country inclusion.

### 2.3 Anchor

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | crude CFR | source |
|---|---|---|---|---|---|
| DRC | **2026-08-22** | **5 514** | **2 642** | **47.9 %** | INSP SitRep **N°0100**, reporting day 22 Aug 2026, via `spread_summary.json`; `DRC_numerical_data_daily_metadata.json.insp_fallback` confirms the post/PDF URLs and report number; see §1.2 for the column repair |

### 2.4 Horizons

Next four Sunday week-endings on/after 2026-08-25 (all verified Sundays programmatically in `self_check()`):

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-08-30 | 8 |
| +2 | 2026-09-06 | 15 |
| +3 | 2026-09-13 | 22 |
| +4 | 2026-09-20 | 29 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the current (anchor) trajectory — **not** a cumulative "emerged by +k". Probabilities are therefore *not* forced monotone across +1…+4.

### 2.5 The reference regime, and the operational bands

**This is the judgement call that drives the whole forecast, so it is stated explicitly — and it has now reversed sign twice in three rounds.**

The 2026-08-18 round set the reference regime to **renewed growth at ≈ +19 %/week**. That growth lasted about a week and has ended. Four independent things say so:

1. the 7-day trailing sum of confirmed cases went 650 (15 Aug) → 639 → **655 (17 Aug, all-time peak)** → 641 → 623 → 646 → 613 → **567 (22 Aug)**, a fall of **13 %** from the peak; deaths peaked at **364 (16 Aug)** and stand at **317**;
2. the **18-day Chow scan puts a break at 2026-08-15 for both metrics**, reversing the sign of r — cases **+0.0212 → −0.0147/day (F = 28.4)**, deaths **+0.0241 → −0.0180/day (F = 48.9)**;
3. **Ituri's laboratory positivity fell from 27.6 % (12–15 Aug) to 20.5 % (16–22 Aug) on identical volume — 289 vs 288 samples/day.** This is the lowest-artifact indicator available and it is unambiguous;
4. WHO's own 21-day-over-21-day comparison decelerated hard: **+7.4 % cases and +2.7 % deaths** for 27 Jul – 16 Aug against the preceding 21 days, down from **+16.6 % and +18.8 %** in the previous comparison (external situation report 14, data as of 16 Aug).

The reference regime for `continued_trend` is therefore **a mild decline of ≈ −10 %/week**. The script sets `g0` from the 8-day log-linear slope of the 7-day trailing sum: `g0_cases = −0.1028/week` (r = −0.0147/day), `g0_deaths = −0.1258/week` (r = −0.0180/day). The raw non-overlapping week-over-week ratios are steeper (`ln(567/650) = −0.1366`, `ln(317/362) = −0.1327`), and correcting the anchor week for the 22 August reporting shortfall (§3.2) gives a shallower `ln(593/650) = −0.092`. The three estimates bracket **−9 % to −14 %/week** and the chosen −10.3 % sits in the middle; the read does not depend on which is used.

Operational bands, applied to each simulated path at the horizon **endpoint**, with `N_h = log(L_h / L_anchor-week)` the net level change versus now, `target = h·g0` the counterfactual "current regime persists", `g_h` the local weekly log-growth in the horizon week, and `d(h) = 0.16·√h`:

| regime | criterion at the endpoint |
|---|---|
| `continued_trend` | `|N_h − target| ≤ d(h)` — the current mild decline persists within noise |
| `reacceleration` | `N_h > target + d(h)` **and** `N_h > +0.10` **and** `g_h > +0.03` — above the declining reference path, materially above today's level (≳ 625 cases/week, i.e. back at the mid-August peak) **and** still rising |
| `peak_decline` | `N_h < target − d(h)` **and** `L_h ≤ 0.95 × max(path)` **and** `g_h ≤ 0` — falling faster than the current path, with a peak passed and the decline still in place |
| `plateau` | everything else that leaves the band — the decline has stalled and incidence has levelled off relative to now (or a path fell hard and rebounded) |

**The classifier changed this round, deliberately, and the change is the point.** With a *growing* reference (last round) everything above the path was `reacceleration`. With a *declining* reference that is wrong: a curve that goes sideways is *above* a declining path but has not re-accelerated — it has **levelled off**, which is exactly the task's definition of `plateau`. The extra `N_h > +0.10` and `g_h > +0.03` conditions reserve `reacceleration` for a genuine second upswing. Without them the simulator assigns 0.28 to `reacceleration` at +4 purely for sideways drift.

`d(h) = 0.16·√h` gives ±17 %, ±25 %, ±32 %, ±38 % on the level at +1…+4 — unchanged from the last two rounds for comparability. At h = 1 the band `[target − d, target + d]` corresponds to a reported week of **436–601 confirmed cases**; below that is a substantially steeper decline, above 629 is re-acceleration.

**Convention dependence, stated plainly.** The script prints a sensitivity scan: with `d(h) = 0.12·√h` the raw `any_substantial_change` for cases reads 0.43 / 0.52 / 0.62 / 0.68; at 0.16 it reads 0.30 / 0.40 / 0.50 / 0.59; at 0.20 it reads 0.21 / 0.29 / 0.40 / 0.50. The **ranking** of the regimes is nearly convention-free; the headline aggregate is not. Readers comparing rounds must compare rankings.

---

## 3. Confounder assessment — is the turn real, or a reporting artifact?

**Verdict: the turn is real, but its measured size is exaggerated by roughly a third by a single bad reporting day.**

### 3.1 The test that separates transmission from testing: positivity **against** volume

If the fall were pure testing contraction, positivity would rise as volume fell. It did the opposite.

| period | Ituri samples/day | Ituri positives/day | Ituri positivity |
|---|---|---|---|
| 12–15 Aug (last round's anchor week) | 289 | 80 | **27.6 %** |
| 16–22 Aug (this round's anchor week) | 288 | 59 | **20.5 %** |

Daily detail for 16–22 August: 25.4 % (248 samples), 18.1 % (287), 26.7 % (307), 21.1 % (265), 18.3 % (344), 15.9 % (389), 20.2 % (173). **Volume flat and positivity down 26 % in relative terms is a genuine incidence decrease.** North Kivu's positivity is low and stable (7.6 %, 13.5 %, 11.9 %, 15.0 %, 14.5 %, 15.8 %, 11.4 %). National positivity on 16 August was **18.8 %** (76 of 404 samples, WHO).

### 3.2 What *is* artifact: 22 August is a reporting-completeness dip

Four independent volume indicators collapsed on the single day that drives most of the measured decline:

| indicator | 21 Aug | 22 Aug | change |
|---|---|---|---|
| Ituri new samples analysed | 389 | **173** | −55 % |
| national alerts recorded | 1 656 | **1 164** | −30 % |
| travellers through points of entry / control | 318 703 | **246 466** | −23 % |
| North Kivu CTE admissions | 66 | **19** | −71 % |

INSP additionally records for 22 August that **eight of Ituri's health zones did not transmit their contact-follow-up data**, the province's contacts to follow falling from 13 629 to 6 940 and the national denominator from 23 492 to 17 127; that Haut-Uélé's point-of-entry reporting completeness stood at 45 % (five of 11 reports) with five of its points of control on strike; that North Kivu's IPC reporting covered only 7 of 12 health zones; and that no traveller count was available for Bas-Uélé.

At Ituri's own 20.2 % positivity that day, a normal throughput of ~300 samples would have produced **~61 confirmations against the 35 reported** — a shortfall of ~26 cases, ≈ 4.6 % of the anchor week. Adjusted, the anchor week is ~593 rather than 567 and the weekly fall is **−9 % rather than −13 %**. The right-truncation literature ([Front Public Health 2024;12:1430920](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1430920/full)) is explicit that incompleteness near the present manufactures apparent declines; INSP repeats that curve fluctuations "must be interpreted with caution because of notification delays and the progressive consolidation of the data".

**Consequence for the forecast: a rebound in the reported week to 30 August is expected and will be substantially artifact recovery.** The simulator carries an explicit one-off catch-up term at +1 (55 % of paths, ×exp(+|N(0.045, 0.035)|)) for exactly this.

### 3.3 What is *not* artifact: ascertainment effort held up while confirmations fell

* **National alert volume was essentially flat week-over-week**: mean **1 553/day** over 16–22 August against **1 602/day** over 9–15 August (−3 %), while confirmations fell 13 %. Daily: 1 067, 1 654, 1 840, 1 904, 1 588, 1 656, 1 164.
* **Alert investigation of validated suspects stayed high**: 99.3 %, 73.9 %, 99.7 %, 89.3 %, 79.4 %, 100 %, 93.4 % on 16–22 August — comparable to 80–100 % the week before, and far above the 49–69 % trough of 4–7 August that inflated the previous round's step.
* **Provincial reporting coverage improved, not worsened, on the week as a whole**: South Kivu resumed reporting on 17–18 August after a silence, Bas-Uélé began transmitting alert data (three on 17 Aug, five on 18, six on 19, five on 20, two on 21, six on 22) having previously transmitted none at all, and Tshopo transmitted alerts again (49 on 17 Aug, 111 on 18). A count that falls while coverage widens is not a coverage artifact.
* **Contact follow-up held around the threshold**: 84.1 %, 84.0 %, 82.9 %, 85.5 %, 84.4 %, 83.4 % on 17–22 August, with Ituri 85.8–93.0 %.
* **Community-death share of confirmed deaths eased**: 185 of 317 confirmed deaths in the anchor week (**58.4 %**) were community deaths ascertained by post-mortem swab, against 62–75 % on individual days the week before. Detection is losing slightly less ground to transmission.

### 3.4 What is still suppressing the count (so the true fall may be smaller)

* **Haut-Uélé transmitted no alert data at all for 19 August** and no point-of-entry data on 17, 19 and 20 August; only 11 of its 38 priority points of entry are activated (28.9 %) with 45 % reporting completeness; five to six of its points of control have been on strike for want of provider remuneration since 17 August; the province has **no standardised treatment centre** across its six affected health zones and no means of transport for supervision.
* **Bas-Uélé's contact follow-up ran 18.6–59.5 %** across the week and its point-of-entry reporting completeness stood at 42.1 % (8 of 19) on 22 August; it still has **no ambulance** and pre-stockouts of IPC inputs in the six health zones of its west and north.
* **IPC ring opening in Ituri remains largely blocked**: 4.6 % (7 of 152 rings) on 17 August, then 25.7 %, 27.1 %, 32.7 %, **26.0 % (21 of 80 confirmed cases)** and **24.6 % (14 of 57)** on 21–22 August, with household decontamination at 47.1–81.7 %. Three-quarters of confirmed cases still get no ring.
* **Contact identification, not follow-up, remains the binding gap** (Africa CDC's 10 August assessment: ~8 contacts listed per case against a 40–60 target, i.e. **12–18 % of expected**). The denominator moved 24 332 → 22 043 → 19 720 → 23 001 → 23 492 → 17 127 across the week — a population that is not being measured stably.

### 3.5 Deaths remain partly a detection process — and are *co-measured* with cases, not lagged

**58.4 % of the anchor week's confirmed deaths were community deaths confirmed by post-mortem swab**, i.e. the case and the death enter the database on the same day through the same pipeline. That is why the death R7 peaked on **16 August** and the case R7 on **17 August** — essentially simultaneously, which is *not* what a 1–3-week case-to-death lag would produce. The two series are substantially co-measured. This round's simulator therefore admits a **lag of 0 weeks with 35 % weight** (1 week 40 %, 2 weeks 25 %), a documented departure from earlier rounds. The residual ~40 % of confirmed deaths that occur inside treatment centres do lag genuinely (median onset-to-death ~8–9 days), so the mid-August case peak still has an echo to deliver — which is why `plateau` rather than `peak_decline` carries the death-side change weight at +1/+2.

Swab and burial throughput continues to move the confirmed-death curve independently of transmission, and it is being obstructed: **16 swab failures on 21 August and 12 on 22 August** in Ituri (Bambu, Mambasa, Nia-Nia, Fataki, Mandima, Nyakunde, Rwampara, Aru), a burial refused at Kilo, a response team **chased with machetes during an attempted burial at Kilo (22 Aug)** and another during a household decontamination at Rwampara (21 Aug), a burial vehicle **stoned at Mungamba (Komanda, 19 Aug)** forcing operation under FARDC escort, the road to the Bundji cemetery (Beni) impassable, a body carried off by relatives at Likati (Bas-Uélé) with neither swab nor safe burial. Against that, INSP carries **223 (21 Aug) and 233 (22 Aug) confirmed Ituri treatment-centre deaths still "to be allocated" by health zone**, up from 130 on 15 August — a growing allocation backlog and a standing upward revision risk. The crude CFR is still creeping: **47.0 % (15 Aug) → 47.4 % (16–18 Aug) → 47.9 % (22 Aug)**, with North Kivu at **68.6 %**.

### 3.6 Countermeasures: a vaccine arrived, and it is the wrong vaccine

**16 520 of an expected 50 120 Gavi-financed doses of Ervebo arrived at N'djili airport on 21 August**, and a "compassionate vaccination" process was launched on 19 August with 2 000 doses deployed as a priority to Makiso-Kisangani, Kabondo, Mangobo (Tshopo) and Buta (Bas-Uélé), with preparation continuing in North Kivu. **Ervebo is rVSV-ZEBOV and does not cover Bundibugyo virus.** WHO's guidance, recorded in `pharma_summary.json`, "continues to state that the licensed ERVEBO vaccine should not be used programmatically for Bundibugyo virus disease, as available evidence is insufficient to establish meaningful cross-protection", and that evaluating cross-protection "remains a research question rather than an established response intervention". **This forecast therefore assigns essentially no curve-bending effect to the Ervebo consignment**, and notes two second-order risks in *both* directions: a small chance of real cross-protection, and a real chance of harm through the rumour channel — INSP already reports for 22 August that a rumour "that Ebola virus disease was being injected into children" is slowing the measles–rubella–polio campaign at Ngeleza (North Kivu).

The genuine BDBV pipeline remains pre-deployment: the Oxford **ChAdOx1 BDBV Phase I** trial (50 healthy adults, first participant vaccinated 24 July, ~620 000 doses stockpiled at the Serum Institute of India including 4 000 investigational doses); **Moderna mRNA-1469** Phase 1 began in Canada on 4 August; **PARTNERS** (MBP134 + remdesivir) enrolling across five sites; **EBO-PEP** (obeldesivir post-exposure prophylaxis) expanding; a **MEURI** trial started in Bas-Uélé on 17 August. None of these can bend a national curve within four weeks. Any turn must come from case finding, isolation, IPC and safe burial alone — slower and more reversal-prone than the vaccine-assisted 2019–20 decline.

---

## 4. DRC — growth read (harmonisation-adjusted)

Harmonisations subtracted from the week in which they landed: 2026-07-22 −272 cases / −174 deaths (WHO report 11: "272 cases and 174 deaths … identified through retrospective data reconciliation"); 2026-07-27 −11 deaths; 2026-08-02 +4 cases / −13 deaths; 2026-08-12 −3 deaths; 2026-08-15 −1 case (Makiso-Kisangani case of 14 Aug omitted from N°092); **2026-08-19 −1 case (Tshopo harmonisation, cumulative 14 → 15, INSP N°097); 2026-08-22 −1 case (Haut-Uélé reconciliation case appearing in Gombari, INSP N°0100)**.

### 4.1 Sunday-ending weekly totals

| week ending | cases (adj) | WoW ratio | deaths (adj) | WoW ratio |
|---|---|---|---|---|
| 2026-06-21 | 240 | 0.930 | 75 | 0.824 |
| 2026-06-28 | 256 | 1.065 | 113 | 1.500 |
| 2026-07-05 | 321 | 1.254 | 142 | 1.258 |
| 2026-07-12 | 339 | 1.058 | 198 | 1.399 |
| 2026-07-19 | 460 | 1.357 | 248 | 1.253 |
| 2026-07-26 | 567 | 1.233 | 296 | 1.194 |
| 2026-08-02 | 544 | **0.959** | 246 | **0.831** |
| 2026-08-09 | 579 | 1.064 | 304 | 1.236 |
| 2026-08-16 | **639 (case peak)** | 1.104 | **364 (death peak)** | 1.197 |
| *(7 d to 08-22)* | **567** | **0.887** | **317** | **0.871** |

Non-overlapping 7-day windows: cases **550 (2–8 Aug) → 650 (9–15 Aug) → 567 (16–22 Aug)**; deaths **290 → 362 → 317**. An inverted V with its apex in the week to 16 August.

### 4.2 7-day trailing sums — the decisive series

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-07-28 | 634 | 302 |
| 2026-08-02 | 544 | 246 |
| 2026-08-07 (round-3 anchor) | 539 | 282 |
| 2026-08-11 | 593 | 327 |
| **2026-08-15 (round-4 anchor)** | 650 | 362 |
| 2026-08-16 | 639 | **364 (all-time peak)** |
| **2026-08-17** | **655 (all-time peak)** | 356 |
| 2026-08-18 | 641 | 345 |
| 2026-08-19 | 623 | 332 |
| 2026-08-20 | 646 | 343 |
| 2026-08-21 | 613 | 334 |
| **2026-08-22 (anchor)** | **567** | **317** |

**Cases: −13.4 % from the 17 August peak. Deaths: −12.9 % from the 16 August peak.** Note the shape: the series was still 646 on 20 August and only broke down on 21–22 August, and 22 August is the compromised day (§3.2). **The turn is five to seven days old and rests heavily on two data points.**

### 4.3 Growth rate, doubling/halving time, R

Log-linear fits on the 7-day trailing sum (day-of-week free), windows ending 2026-08-22; `R` from Wallinga & Lipsitch with gamma GI(15.3, 9.3):

| window | r_cases /day | se | halving | R | r_deaths /day | se | R |
|---|---|---|---|---|---|---|---|
| 7 d | **−0.0173** | 0.0065 | 40 d | **0.76** | **−0.0196** | 0.0038 | **0.73** |
| 8 d | **−0.0147** | 0.0051 | 47 d | **0.79** | **−0.0180** | 0.0030 | **0.75** |
| 10 d | −0.0059 | 0.0046 | 117 d | 0.91 | −0.0070 | 0.0049 | 0.90 |
| 14 d | +0.0037 | 0.0031 | — | 1.06 | +0.0048 | 0.0036 | 1.08 |
| 21 d | +0.0103 | 0.0018 | — | 1.17 | +0.0157 | 0.0024 | 1.26 |
| 28 d | +0.0033 | 0.0017 | — | 1.05 | +0.0111 | 0.0019 | 1.18 |

*(Standard errors ignore the autocorrelation induced by the trailing sum and are indicative only.)* The pattern — **short windows clearly negative, the 14- and 21-day windows still positive** — is the signature of an inverted V whose apex is ~6 days old. It is the exact mirror image of the V that the 2026-08-18 round reported. **R has crossed below 1 on the 7–8-day windows for the first time in this outbreak**, but only on the shortest windows.

### 4.4 Cori-style instantaneous Rt (7-day sliding window, discretised gamma GI mean 15.3 d / SD 9.3 d)

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-07-29 | 1.60 (peak) | 1.53 |
| 2026-08-07 | 1.13 | 1.11 |
| 2026-08-11 | 1.10 (trough) | 1.19 |
| 2026-08-15 | 1.16 | 1.26 |
| **2026-08-18** | **1.18 (local peak)** | **1.28 (local peak)** |
| 2026-08-20 | 1.17 | 1.25 |
| **2026-08-22** | **1.12** | **1.18** |

Rt has turned down from its 18 August local peak — but **it has not gone below 1 on either metric.** Because the 15.3-day GI heavily smooths, Cori Rt lags the r-based estimate (0.76–0.79) by roughly a generation interval, so the discrepancy is expected; it is nonetheless the single most important caution against calling this a confirmed peak-and-decline. **A curve whose Rt is still 1.12 has not finished.**

### 4.5 Chow-type change-point scan — and why the window length matters

| scan window | series | break | F | r before → after (per day) |
|---|---|---|---|---|
| 35 d | cases | 2026-08-01 | 28.0 | +0.0297 → +0.0098 |
| 35 d | deaths | 2026-07-29 | 15.0 | +0.0289 → +0.0152 |
| 24 d | cases | 2026-08-08 | 9.2 | −0.0189 → +0.0058 |
| 24 d | deaths | 2026-08-15 | 24.4 | +0.0227 → −0.0180 |
| **18 d** | **cases** | **2026-08-15** | **28.4** | **+0.0212 → −0.0147** |
| **18 d** | **deaths** | **2026-08-15** | **48.9** | **+0.0241 → −0.0180** |

The 18-day scan finds the **same break date, 15 August, on both metrics**, with a clean sign reversal and a strong F on deaths. The 35-day scan still prefers the late-July deceleration; the 24-day scan on cases finds the early-August *upward* break instead. That is exactly what the detection-lag literature predicts — formal methods need **3–5 weeks** ([PMC7616874](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/)) — and it means the downturn is established enough to be the reference regime but **not** established enough to be extrapolated with confidence. **This is the third consecutive round in which I am forecasting inside the window where the statistics cannot yet adjudicate, and the previous two both got the direction wrong.**

### 4.6 Provincial decomposition — the turn is Ituri's, and Ituri's alone

Cumulative confirmed cases (deaths) per province on 8 / 15 / 22 August, from the INSP SitRep figures quoted in `spread_summary.json` (N°086, N°093, N°0100):

| province | wk to 08-15 cases | wk to 08-22 cases | ratio | weekly log-growth | wk deaths 08-15 → 08-22 |
|---|---|---|---|---|---|
| **Ituri** (83.6 % of cumulative) | 490 | **413** | **×0.843** | **−0.171** | 254 → 227 (×0.894) |
| **North Kivu** | 116 | **118** | **×1.017** | **+0.017** | 91 → 73 (×0.802) |
| **Haut-Uélé** | 40 | **35** | ×0.875 | −0.134 | 18 → 15 (×0.833) |
| Tshopo + Bas-Uélé | 5 | 3 | ×0.600 | −0.511 | 2 → 1 |
| **national** | **651** | **569** | **×0.874** | **−0.135** | 365 → 317 (×0.868) |

*(Ituri 3 704 → 4 194 → 4 607 cases and 1 584 → 1 838 → 2 065 deaths; North Kivu 480 → 596 → 714 and 326 → 417 → 490; Haut-Uélé 98 → 138 → 173 and 44 → 62 → 77; Tshopo 9 → 13 → 15; Bas-Uélé 0 → 1 → 2. Raw, before the −2 harmonisation adjustment of §4.)*

**The whole of the national decline is Ituri.** Strip Ituri out and the rest of the country went 161 → 156 cases/week, ×0.97 — flat. **North Kivu did not turn at all**: 116 → 118, with Katwa contributing 7–11 cases a day (Katwa 8, Beni 6, Butembo 1, Mabalako 1 on 22 Aug; Katwa 11, Butembo 4 on 21 Aug), a **newly affected health zone (Mutwanga, 21 Aug)**, occupancy at 81–99.5 % of only 206 beds, suspected cases from Butembo/Masereka/Vuhovi/Kalunguta still isolated in facilities that are **not** transit centres, CFR **68.6 %**, community resistances at Katwa, Butembo, Kalunguta and Beni on 22 August, access to a confirmed case's household blocked at Butsili so the laboratory result could not be announced, and **2 820 travellers (3 %) refusing screening**. And on 22 August, **11 of North Kivu's 16 confirmations were community deaths** — the province is increasingly finding its cases only at death, which is worse news, not better.

**Ituri's own indicators corroborate its −16 %.** Positivity 20.5 % over the week on unchanged volume (§3.1); isolation load 470 (17 Aug) → 447 → 551 → 536 → 521 → **528 (22 Aug)** on 965 beds, i.e. **54.7 % occupancy** against 55.3 % a week earlier and 69.2 % on 7 August; admissions 138, 89, 98, 94 on 19–22 August; the province's own CFR steady at 44.5–44.8 %. **The counter-signal is that the decline is not yet reflected in the hardest indicators**: Nizi and Bambu were still saturated for confirmed cases on 22 August, Kilo, Logo and Kigonze for suspected cases, 25 patients were receiving no food support and **14 patients absconded on 21 August (10 at Sota for want of food)**.

### 4.7 Reads

**Cases: decelerating, with the peak apparently passed on 17 August, but the decline is one week old and one-third of its measured size is a single bad reporting day.** R7 567 against a peak of 655; r = −0.015 to −0.017/day on the 7–8-day windows (R 0.76–0.79) but still *positive* on the 14- and 21-day windows; Cori Rt down from 1.18 to 1.12 but **still above 1**; the 18-day Chow break at 15 August reverses the sign of r; Ituri positivity down 26 % relative on identical volume. Against that: the fall is entirely Ituri's, North Kivu is flat, two new health zones were added inside the anchor week, and 22 August is a documented reporting dip.

**Deaths: decelerating on the same timetable as cases, not lagging them.** R7 317 against a peak of 364; r = −0.018 to −0.020/day (R 0.73–0.75); Rt 1.28 → 1.18; the 18-day Chow break is at 15 August with F = 48.9, the strongest single break in the whole scan. The simultaneity with cases is explained by the **58.4 % community-death share** — deaths and cases are largely the same measurement. The ~40 % CTE-death component still carries a genuine 8–9-day echo of the mid-August case peak, which argues the death curve should flatten rather than fall through the next fortnight. The crude CFR is still creeping up (47.0 → 47.9 %) and **233 Ituri CTE deaths remain unallocated**, so a death-only upward revision is a live risk.

### 4.8 Balance of forces

**Pushing toward a consolidated decline (downward)**

* **Ituri positivity 27.6 % → 20.5 % on identical volume** — the strongest, lowest-artifact evidence available, in the province holding 83.6 % of cumulative cases.
* **Ituri weekly cases 490 → 413**, occupancy down to 54.7 % of 965 beds, national bed stock 33 facilities / 1 184 active beds (WHO's 12 August capacity assessment).
* **Alert effort held while confirmations fell** — 1 553 vs 1 602 alerts/day, investigation 79–100 %.
* **Coverage widened, not narrowed**: South Kivu, Tshopo and Bas-Uélé all resumed or began transmitting alert data during the anchor week.
* **Contact follow-up held at 83–85.5 %**, Ituri 86–93 %, Tshopo 99–100 %.
* **Community-death share eased** from 62–75 % to 58.4 %.
* **Capacity relief in the newest foci**: Haut-Uélé's beds rose from 78 to 130 on 18 August (52 beds of the Wamba and Isiro referral hospitals assigned to treatment centres); Bas-Uélé received FHI 360 IPC inputs and 13 WHO Starlink kits; the Buta referral hospital's IPC score rose from 32 % to 61.6 %; construction of the Madula and Kabondo isolation units and a high-capacity CTE continues in Tshopo.
* **Susceptible depletion and response saturation**: Ituri's oldest foci (Mongbwalu since April, Bunia/Rwampara since May) have burned ~16 weeks; the Kivu 2018–20 waves peaked at ~14, ~26 and ~19 weeks.
* **Eight health zones reported no confirmed case for 21+ days** as of WHO's 16 August cut (Adja, Ariwara, Boga, Kambala, Goma, Rungu, Lubunga, Miti-Murhesa); South Kivu is at 68 days.
* **WHO's 21-day comparison decelerated to +7.4 % cases / +2.7 % deaths** from +16.6 % / +18.8 %.

**Pushing toward a stall or a second upswing (upward)**

* **This curve has already produced one false turn.** The 26 July – 8 August plateau reversed into an all-time record within a week. Two of the last three rounds' direction calls were wrong, in opposite directions. This is the single most important prior.
* **Rt never went below 1** on either metric (1.12 cases, 1.18 deaths), and the 14-, 21- and 28-day growth-rate windows are all still **positive**.
* **North Kivu has not turned** (116 → 118/week), has the worst fundamentals in the country (CFR 68.6 %, beds 81–99.5 % full, suspects held outside transit centres, no ambulance in several zones), added a health zone on 21 August, and is finding 11 of 16 cases at death.
* **IPC ring opening at 24.6–32.7 %** in Ituri (and 4.6 % on 17 August during the decontamination-workers' strike) — three-quarters of confirmed cases generate no ring.
* **Industrial action is entrenched and widening**: five to six points of control in Ituri/Haut-Uélé on strike throughout 17–22 August; the decontamination teams of Butembo, Beni, Katwa and Musienene claiming June–July pay; only 5 of 18 North Kivu point-of-entry providers paid; the June logistics bonus unpaid; CREC teams, head nurses, CODESA committees and community relays claiming pay at Nyankunde; Nia-Nia relays demotivated.
* **Absconding driven by hunger**: 14 patients escaped Ituri CTEs on 21 August, 10 of them from Sota for want of food; 19–77 patients a day receiving no food support; 14 refusals of isolation at Rwampara, Bunia, Kilo, Damas and Mongbwalu on 21 August. Escapees are uncontrolled transmission.
* **Violence against the response escalated sharply this week**: teams chased with machetes at Rwampara (21 Aug) and Kilo (22 Aug); a burial vehicle stoned at Mungamba, Komanda (19 Aug), forcing FARDC escort; two Red Cross vehicles vandalised near Isiro and volunteers manhandled, a Pawa ambulance attacked and a surveillance team threatened in Isiro city (20 Aug); teams assaulted at Isiro and Pawa (22 Aug); IPC blocked at Bafwasende for security (22 Aug). **The 2018–20 precedent is that conflict-driven degradation of contact tracing produced that epidemic's second wave.**
* **Geographic expansion has not stopped**: Viadana (18 Aug) and Mutwanga (21 Aug), 55 → **57 of 151** health zones inside the anchor week.
* **Positivity in the newest foci is very high on tiny denominators**: Haut-Uélé 53.3 % (18 Aug), 23.3 %, 31.2 %, 25.0 %, 36.4 % (22 Aug); Bas-Uélé 50.0 % (18 Aug). Isiro supplied all of Haut-Uélé's cases on 21 and 22 August. These foci are under-tested relative to their true incidence.
* **Two provinces remain epidemiologically thin**: Bas-Uélé's contact follow-up 18.6–59.5 % with no ambulance; Haut-Uélé dark on alerts on 19 August and 56.6–77.9 % on contacts.
* **No BDBV countermeasure** (§3.6) — the Ervebo consignment is the wrong vaccine and WHO says so.
* **The forecast base rate is asymmetric to the upside**: all seven models in [PMC7482568](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/) failed to predict the February-2019 DRC resurgence; the Kivu epidemic's three waves grew successively larger ([PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/)); West Africa showed a "second type of turning point … where the growth rate … begins to increase again" ([arXiv:1503.06908](https://arxiv.org/abs/1503.06908)).
* **WHO's own assessment as of 16 August: "transmission has not entered a clear declining phase"**, with the risk of further geographic spread within the country **very high**.

---

## 5. Method: from the read to probabilities

Four-component Monte-Carlo (`simulate()` in `forecasts/turning_points/2026-08-25_turning_point_model.py`, 500 000 draws), because the national curve is a sum of components moving at different speeds and with different reporting quality.

```
                      L0    g0(/wk)   AR(1) target mu     kappa  innov sd  g cap
Ituri                 413   -0.171    N(-0.075, 0.130)    0.45   0.130     0.40
North Kivu            118   +0.017    N(+0.030, 0.160)    0.50   0.250     0.55
Haut-Uele              35   -0.134    N(+0.020, 0.200)    0.45   0.320     0.65
Tshopo + Bas-Uele       3   -0.511    N(+0.100, 0.300)    0.55   0.550     0.90
L_h = sum of components ;  L_0 = 569 ;  g0_national = -0.1028/wk (8-day log-linear)
deaths: L_0 = 317 ;  g0 = -0.1258/wk
```

* Starting levels and starting weekly log-growths are **exactly** the §4.6 decomposition; nothing is invented.
* Each component's log-growth follows an AR(1) toward a path-specific target `mu`. Ituri's target is mildly negative (−0.075/week) because its positivity fall is the best-evidenced fact of the round, but far shallower than its observed −0.171 because one week of decline in a 16-week focus with 25 % ring coverage does not extrapolate. North Kivu's and Haut-Uélé's targets are mildly *positive* — neither has turned, and both have deteriorating security and payment conditions.
* **Reporting artifacts applied to the reported series**: a **10 %/week** backlog/harmonisation-dump hazard (`×exp(+|N(0.25,0.15)|)`), a **12 %/week** non-reporting hazard (`×exp(−|N(0.16,0.10)|)`), and — new this round — a **one-off catch-up at +1 only** (55 % of paths, `×exp(+|N(0.045,0.035)|)`) representing recovery of the ~26-case shortfall of 22 August (§3.2).
* **Deaths** follow an AR(1) (persistence 0.55, innovation SD 0.135) pulled toward the case log-growth at a lag of **0 / 1 / 2 weeks with probabilities 0.35 / 0.40 / 0.25** — the lag-0 weight is new and is justified in §3.5 by the 58.4 % community-death share. A decaying CFR-drift offset (+0.012, ×0.80/week) reflects the crude CFR still climbing 47.0 → 47.9 %; a **9 %/week** death-backfill hazard reflects the 233 unallocated Ituri CTE deaths; an **8 %/week** swab/burial-throughput shortfall hazard reflects the 12–16 daily swab failures and the burial obstruction of §3.5.

Median simulated reported weekly confirmed cases **540 (+1), 508 (+2), 508 (+3), 520 (+4)**, 10–90 % band 448–658 at +1 widening to 285–936 at +4. Median deaths 287, 265, 251, 243.

Raw simulator output (continued / plateau / peak_decline / reacceleration):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | .698 / .072 / .077 / .153 | .605 / .130 / .098 / .167 | .496 / .179 / .091 / .234 | .413 / .227 / .081 / .279 |
| deaths | .674 / .092 / .122 / .112 | .549 / .154 / .150 / .147 | .470 / .209 / .152 / .170 | .411 / .252 / .141 / .195 |

### Judgement adjustments applied, and why

1. **`continued_trend` for cases lowered at every horizon (.698/.605/.496/.413 → 0.56/0.46/0.41/0.38).** The simulator's ±17 % band at h = 1 corresponds to a reported week of 436–601, which absorbs both "flat" and "moderate decline" and mechanically inflates `continued_trend`. Two documented one-off forces push out of that band: the 22 August shortfall (upward, §3.2) and the fact that a genuine break dated 15 August is most likely to consolidate or fail in the very next week (either direction). Mass moved to `plateau` and `reacceleration` at +1/+2 and to `peak_decline` at +3/+4.
2. **`plateau` for cases raised at +1 and +2 (.072/.130 → 0.18/0.22).** At weekly resolution `plateau` at h = 1 is a razor-thin slice (601–629 cases) because the net change and the endpoint direction are the same quantity, so "a substantial change that nets out" cannot exist inside the week. The daily series shows exactly such excursions (62 confirmations on 13 August between 118 and 116; 55 on 22 August between 83 and whatever follows). Epidemiologically, "the Ituri decline stalls while North Kivu holds flat" is the single most likely *change* and the simulator cannot express it at short horizon.
3. **`peak_decline` for cases raised substantially at +3 and +4 (.091/.081 → 0.19/0.22).** The simulator's mean-reverting component targets are centred near zero, which by construction forbids a sustained decline — it cannot represent susceptible depletion, response saturation, or the fact that EVD waves do end. Four weeks is long enough for Ituri's 965-bed capacity, its 86–93 % contact follow-up and its 16-week-old foci to bite, and the positivity fall is the best-evidenced signal in the data.
4. **`reacceleration` for cases lowered at +3 and +4 (.234/.279 → 0.16/0.16) and raised slightly at +1 (.153 → 0.17).** The simulator over-produces `reacceleration` at long horizons because sideways-drifting paths cross the +10 %/rising threshold on endpoint noise; a *sustained* return above ~625 cases/week a month out, after a documented 26 % relative positivity fall in the province holding 84 % of cases, is less likely than 0.28. At +1 it is nudged up because the 22 August catch-up alone recovers ~26 cases and the 5 August precedent shows this curve can reverse a flattening inside a week. It is held near-flat across horizons (0.17/0.17/0.16/0.16) rather than rising, because the `N_h > +0.10` floor makes `reacceleration` an absolute-level criterion that does not get easier as the reference path falls.
5. **Deaths' aggregate held 0.02 below cases' at every horizon, and every death component held at or below its case counterpart.** The coherence rule binds. It is a *real* constraint this round rather than a formality, because the death series is arguably the better-measured turn — the 18-day Chow break on deaths has F = 48.9 against 28.4 for cases, and the death R7 peaked a day earlier. **This is a genuine suppression of a real signal and is flagged.**
6. **Deaths' change weight placed on `plateau` rather than `peak_decline` at +1/+2 (peak .122/.150 → 0.08/0.14).** The ~40 % of confirmed deaths occurring inside treatment centres genuinely lag cases by ~8–9 days, so the mid-August case peak still has an echo to deliver; the death curve should flatten before it falls. The 233 unallocated Ituri CTE deaths are a standing upward revision risk pointing the same way.

---

## 6. Final probabilities — DRC (anchor 5 514 cases / 2 642 deaths, 2026-08-22)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-30 | cases | **0.56** | 0.44 | 0.18 | 0.09 | 0.17 |
| +2 | 2026-09-06 | cases | 0.46 | **0.54** | 0.22 | 0.15 | 0.17 |
| +3 | 2026-09-13 | cases | 0.41 | **0.59** | 0.24 | 0.19 | 0.16 |
| +4 | 2026-09-20 | cases | 0.38 | **0.62** | 0.24 | 0.22 | 0.16 |
| +1 | 2026-08-30 | deaths | **0.58** | 0.42 | 0.18 | 0.08 | 0.16 |
| +2 | 2026-09-06 | deaths | 0.48 | **0.52** | 0.22 | 0.14 | 0.16 |
| +3 | 2026-09-13 | deaths | 0.43 | **0.57** | 0.24 | 0.18 | 0.15 |
| +4 | 2026-09-20 | deaths | 0.40 | **0.60** | 0.24 | 0.21 | 0.15 |

`continued_trend` here means **the current ≈ −10 %/week decline persists** — it is the single most likely outcome at every horizon for both metrics, and the only one above 0.30. Beyond one week a substantial change becomes more likely than not. Among the three change regimes **`plateau` is the most likely at every horizon for both metrics** (0.18 → 0.24): the modal way this curve changes shape in the next month is that the decline **stalls**, not that it deepens and not that it explodes. `peak_decline` — the decline consolidating into a sustained, substantially steeper fall — overtakes `reacceleration` only from +3 (0.19 vs 0.16) and reaches 0.22 at +4, which is where it very nearly ties `plateau`. `reacceleration` is held near 0.16–0.17 throughout because Rt is still above 1, North Kivu has not turned, ring coverage is 25 %, the strikes and the violence are getting worse, there is no BDBV vaccine, and this curve reversed a flattening once already three weeks ago.

---

## 7. Leading indicators to watch

1. **Ituri apparent positivity on stable or larger sample volumes** — 20.5 % over 16–22 August against 27.6 % over 12–15 August on identical volume (288 vs 289 samples/day). Two more weeks below ~18 % on ≥280 samples/day would move `peak_decline` decisively above `plateau`; a return above ~28 % forces `reacceleration` up. Still the highest-signal, lowest-artifact indicator available.
2. **Whether Ituri's laboratory throughput recovers from the 22 August collapse** — 173 samples against 389 the day before and 300/day over 12–21 August. **If the week to 30 August rebounds to ~590–620 cases, treat most of that as artifact recovery, not transmission.** This is the flag of the round.
3. **The 7-day trailing sum of confirmed cases** — 567 on 22 August against a peak of 655 on 17 August. A fall below ~500 on restored reporting volume is the peak-and-decline signal; a return above ~625 is `reacceleration`; anything in between is `plateau`.
4. **North Kivu's weekly count and Katwa's share** — 116 → 118/week, with Katwa contributing 8–11 cases/day and Mutwanga newly affected on 21 August. This province is the whole of the difference between a national decline and a national plateau. Above ~150/week is the largest single upside contributor; below ~85/week would let the national decline consolidate.
5. **Share of North Kivu confirmations that are already deceased** — 11 of 16 on 22 August, 9 of 18 on 21 August. A province finding two-thirds of its cases at death is not controlling transmission whatever its case count does.
6. **Cori Rt crossing 1** — 1.12 (cases) and 1.18 (deaths) on 22 August, down from 1.18 / 1.28 on 18 August but never yet below 1. The first Rt print below 1 on a full reporting week is the strongest single confirmation the turn is real.
7. **IPC ring opening in Ituri** — 26.0 % and 24.6 % on 21–22 August, after 4.6 % on 17 August during the strike. A sustained move above ~60 % would be the strongest control-side signal available; continuation near 25 % keeps three-quarters of transmission chains around confirmed cases open.
8. **Absconding and food support** — 14 escapes on 21 August (10 at Sota for want of food), 25 patients without food support on 22 August. Hunger-driven absconding converts a treatment-capacity problem directly into transmission.
9. **The provider-payment dispute and violence against the response** — five to six points of control on strike, decontamination teams of four North Kivu zones claiming June–July pay, teams chased with machetes at Rwampara and Kilo, a burial vehicle stoned at Mungamba, Red Cross vehicles vandalised near Isiro, teams assaulted at Isiro and Pawa. This is the most plausible single route to a genuine second acceleration, and it is the mechanism that produced the 2018–20 epidemic's second wave.
10. **Haut-Uélé/Isiro** — all of the province's cases on 21 and 22 August came from Isiro, at 25.0 % and 36.4 % positivity on 12 and 11 samples, with Isiro at 120 % occupancy for confirmed cases and Wamba at 140 % for suspected. A small province testing eleven samples a day cannot see its own epidemic.
11. **Unallocated Ituri treatment-centre deaths** — 130 (15 Aug) → 223 (21 Aug) → **233 (22 Aug)**. A growing allocation backlog is the most likely source of a death-only upward step that would look like a death re-acceleration and would not be one.
12. **The Ervebo "compassionate vaccination"** — 16 520 of 50 120 doses received 21 August, 2 000 deployed to Tshopo/Bas-Uélé. Watch it for *community-acceptance* effects, not for protection: WHO says Ervebo should not be used programmatically for BDBV, and the rumour that "Ebola is being injected into children" is already slowing the measles campaign at Ngeleza.
13. **National alert volume and investigation rate** — 1 553/day this week against 1 602/day last week, investigation 79–100 %. If alert volume falls while confirmations fall, the decline is an ascertainment artifact; if it holds while confirmations fall, the decline is real. It held.

---

## 8. Key uncertainties

* **The turn is five to seven days old and rests on two data points, one of which is compromised.** The R7 was still 646 on 20 August. Remove 22 August and the weekly fall is −5.5 %, not −13 %; adjust it for the documented reporting shortfall and it is −9 %. **This is the largest single uncertainty of the round and it is why `continued_trend` rather than `peak_decline` carries the modal weight at every horizon.**
* **Rt has not crossed 1 on either metric.** 1.12 and 1.18 with a 15.3-day generation interval. The r-based estimate says R ≈ 0.76–0.79 on the shortest windows, but the 14-, 21- and 28-day windows are all still positive. The two estimators disagree because the epidemic is exactly one generation interval from its inflection, which is the worst possible moment to adjudicate.
* **North Kivu could flip the national sign on its own.** It is flat at ~118 cases/week — a fifth of the national total in a rising share — with the country's worst CFR, its most saturated beds, the most community obstruction, a new health zone and two-thirds of its cases found at death. Ituri falling 16 %/week while North Kivu grows 15 %/week produces a national plateau within a fortnight.
* **The 5 August precedent.** Three weeks ago this curve had plateaued for ten days and then broke upward to an all-time record. I am now forecasting the mirror image of that situation with the same amount of evidence. The base rate says forecast errors here are asymmetric to the upside ([PMC7482568](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/)), which is why `reacceleration` is held at 0.16–0.17 rather than the 0.10 the simulator's central tendency would support after judgement.
* **The deaths read is the strongest statistical signal and the weakest causal one.** The 18-day Chow break on deaths has F = 48.9 — the strongest in the entire scan — but 58.4 % of confirmed deaths are community post-mortem swabs, so the death series measures burial-team throughput as much as mortality, and 233 Ituri CTE deaths await allocation. The coherence rule additionally forces death regime-change probabilities below the case ones, which understates a real death-only revision risk in **both** directions.
* **Whether the strikes and the violence escalate.** Unpaid points of control, decontamination teams, logistics providers, CREC teams, head nurses and community relays now span Ituri, North Kivu and Haut-Uélé; teams were chased with machetes twice, a burial vehicle stoned, Red Cross vehicles vandalised and staff assaulted at Isiro and Pawa in the anchor week alone. A general stoppage would degrade control and ascertainment simultaneously, and the reported curve would move in a direction that has nothing to do with transmission.
* **Ervebo is the wrong vaccine, and the "compassionate vaccination" is a research question, not an intervention.** If cross-protection turns out to be real the four-week outlook improves materially; if the injection rumour spreads it worsens. Neither is modelled beyond a small widening of the component innovation variances.
* **The 28–29 July gap.** Two days remain absent from the daily CSV and are reconstructed from the three-day cumulative increment. This affects the intra-week shape of the late-July comparison weeks, not their totals or any of the August arithmetic.
* **Convention dependence.** §2.5 changes the reference regime from "+19 %/week growth" to "≈ −10 %/week decline" and §2.5 changes the classifier so that sideways drift above a declining path reads as `plateau` rather than `reacceleration`. Under the previous round's classifier, `reacceleration` at +4 would read 0.28 instead of 0.16. The tolerance-band sensitivity is printed by the script.

---

## 9. How the previous rounds are tracking

| round | what it said | outcome |
|---|---|---|
| **2026-07-28** (anchor 3 200 @ 07-25) | cases `any_substantial_change` 0.38/0.53/0.61/0.66; `peak_decline` capped ≤ 0.22; flagged that an apparent decline for the week to 2026-08-02 should be presumed a harmonisation rebound | **Well calibrated.** The week to 2 August did report an apparent collapse that was ~50 % harmonisation artifact, and its refusal to push `peak_decline` above 0.22 was right at the time — the curve went on to make a new record before turning. |
| **2026-08-04** (anchor 3 802 @ 08-02) | modal call `plateau` at +1 (0.39) shifting to `peak_decline` 0.37–0.38 at +2…+4 | **The +1 call was right, the +2…+4 lean was premature but is now partly vindicated.** Its +4 horizon (week ending 2026-08-30) is the very week in which a decline may finally be visible — but it reached that call for the wrong reason and via a fortnight of growth it did not predict. |
| **2026-08-11** (anchor 4 209 @ 08-07) | reference = the high plateau; `continued_trend` modal at +1/+2; `peak_decline` narrowly ahead of `reacceleration`; flagged the artifact risk as "under-reporting deflating the current week" | **Confounder call vindicated, direction call wrong.** Its +1 horizon resolved as a ~21 % rise, squarely in the `reacceleration` bucket to which it gave 0.16. |
| **2026-08-18** (anchor 4 945 @ 08-15) | reference = renewed growth ≈ +19 %/week; cases `continued_trend` 0.60/0.48/0.42/0.39 modal at +1/+2; `plateau` largest change regime (0.17–0.28); `peak_decline` 0.08 at +1 | **The composition call is right, the reference regime was wrong within days.** Its +1 horizon (week ending 2026-08-23) is resolving at ~567–590 against an anchor week of 650 — a *fall* of ~10 %, well outside its `continued_trend` band of [+1.4 %, +38.9 %] and in its `plateau`/`peak_decline` buckets, to which it gave 0.17 and 0.08 respectively. It set the reference regime from a one-week upswing that turned out to be the peak itself: **the 17 August all-time high was reached two days before that round was written, and the round's own §4.5 warned that an 18-day Chow window was the only one that could see the break.** Its ranking of `plateau` as the most likely change regime was correct and is retained. **Lesson carried into this round: a reference regime set from a single week of movement whose statistical break is not yet confirmable will be wrong roughly as often as it is right — which is why `continued_trend` this round is 0.56 at +1 rather than the 0.70 the simulator produces, and why `reacceleration` is held at 0.17 despite an unambiguous downturn.** Its provincial attribution was again mis-aimed: it named North Kivu as the accelerating component at +45 %/week; North Kivu went flat, and Ituri — which it read as growing +14 %/week — supplied the entire national turn. |

**Standing record on direction:** four rounds, two direction calls wrong (08-04 and 08-11 leaned decline into growth; 08-18 leaned growth into decline), two composition calls right (`plateau` ranked first among change regimes in the last two rounds, correctly). **The composition of the change has been forecastable; its sign has not.** That asymmetry is the main reason this round keeps `continued_trend` below 0.60 at every horizon and keeps `plateau` ahead of both directional regimes throughout.

---

## 10. What changed since the 2026-08-18 round, and why

| | 2026-08-18 round | 2026-08-25 round | reason |
|---|---|---|---|
| countries assessed | DRC only (40 rows) | **DRC only (40 rows)** | Uganda closed 28 July, `status = ended`, dashboard stale and empty; France/Germany single imported cases |
| anchor | 4 945 / 2 325 @ 2026-08-15 (Sat) | **5 514 / 2 642 @ 2026-08-22 (Sat)** | seven further reporting days; nine defective CSV tail rows reconciled against INSP N°083–N°0100 (§1.2) |
| data defect | six bad tail rows | **nine**: adds 08-16 deaths blank, 08-18 deaths in the recovered column, **08-21 and 08-22 with the case and death columns transposed** | new defect class; the naive series shows cases crashing 5 375 → 2 606 |
| reference regime | renewed growth ≈ **+19 %/week** | **mild decline ≈ −10 %/week** | R7 peaked 655 on 17 Aug and fell to 567; 18-day Chow break at 15 Aug on **both** metrics; Ituri positivity 27.6 % → 20.5 % on identical volume |
| classifier | above the path = `reacceleration` | **above a *declining* path with the level at or below today = `plateau`**; `reacceleration` needs `N > +0.10` and `g_h > +0.03` | with a declining reference, sideways drift is a levelling-off, not a re-acceleration; without the change the simulator reads 0.28 `reacceleration` at +4 |
| case read | re-accelerating, R 1.34–1.40, Rt 1.10 → 1.16 | **decelerating past a 17 Aug peak**: r −0.015 to −0.017/day, R 0.76–0.79 on 7–8-day windows but still +ve at 14–28 d; **Rt 1.18 → 1.12, still > 1** | §4.2–4.5 |
| death read | re-accelerating faster than cases | **decelerating on the same timetable as cases, not lagging** (R7 peak 364 on 16 Aug); 18-day Chow F = 48.9 | §3.5: 58.4 % community-death share means the two series are co-measured |
| death lag in the model | uniform 1–3 weeks | **0 / 1 / 2 weeks at 0.35 / 0.40 / 0.25** | the two curves peaked one day apart, which a 1–3-week lag cannot produce |
| decomposition | Ituri +14 %/wk, NK **+45 %/wk**, Haut-Uélé +5 % | **Ituri −16 %/wk, NK +2 %/wk (flat), Haut-Uélé −13 %** | the turn is Ituri's alone; strip it out and the rest of the country is flat at 161 → 156/week |
| geography | 55/151 zones, six provinces | **57/151 zones, six provinces** — Viadana (18 Aug), Mutwanga (21 Aug) | expansion has not stopped |
| dominant artifact risk | ascertainment **recovery inflating** the step | **a single-day reporting-completeness dip (22 Aug) exaggerating the fall** — Ituri samples 389 → 173, alerts 1 656 → 1 164, travellers 318 703 → 246 466, 8 Ituri zones dark on contacts | §3.2; the anchor week is short by ~26 cases (~4.6 %) |
| pharma | no BDBV countermeasure | **16 520 Ervebo doses landed 21 Aug + "compassionate vaccination" launched** — but WHO says Ervebo must not be used programmatically for BDBV | §3.6: treated as ~null for transmission, with rumour risk in both directions |
| cases `any_substantial_change` | 0.40 / 0.52 / 0.58 / 0.61 | **0.44 / 0.54 / 0.59 / 0.62** | marginally higher: the reference regime is younger and less certain than last round's |
| composition of the change | `plateau` largest (0.17–0.28); `reacc` ahead of `peak` at +1/+2 | **`plateau` largest at every horizon (0.18–0.24)**; `reacceleration` (0.17) ahead of `peak_decline` (0.09/0.15) at +1/+2, `peak_decline` (0.19/0.22) ahead at +3/+4 | the ranking is unchanged and was the part the last two rounds got right |
| flagged artifact | "the record is real, but the step size is inflated by the reporting system coming back online" | **"the turn is real, but a third of its measured size is one bad reporting day — and next week's rebound will be artifact recovery, not renewed transmission"** | §3.2 |

---

## 11. Self-check

* At every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✔ and `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) ✔ — verified programmatically in `self_check()` (**SELF-CHECK PASS**).
* All probabilities strictly interior to (0, 1) ✔ — minimum 0.08, maximum 0.58. No 0.00 and no 1.00 anywhere.
* Death `any_substantial_change` ≤ case value at the same horizon ✔ (0.42/0.52/0.57/0.60 vs 0.44/0.54/0.59/0.62), and additionally `plateau`, `peak_decline` and `reacceleration` for deaths ≤ their case counterparts at every horizon ✔ — all four inequalities enforced in the script's self-check.
* Each regime is an **endpoint** comparison against the current trajectory; **no monotonicity imposed** across +1…+4 ✔. `reacceleration` for both metrics is deliberately non-monotone/flat (cases 0.17/0.17/0.16/0.16; deaths 0.16/0.16/0.15/0.15) and `plateau` for cases is flat at +3/+4 (0.24/0.24) while `peak_decline` keeps rising.
* 40 rows for the one assessed country ✔; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, identical to `2026-08-18_full.csv` ✔.
* Horizon dates verified programmatically to be Sundays on/after the forecast date (2026-08-30, 09-06, 09-13, 09-20) ✔; `days_from_anchor` = 8/15/22/29 from anchor 2026-08-22 ✔; reporting week-ending = Sunday verified against all twelve AfroWHO weekly bulletin dates in `screened_reports.json` ✔.
* Every outbreak figure quoted traces to `data/processed/*` or `data/*-summaries/*` in this repository ✔; every method parameter cites a web source with a URL and the access date 2026-08-25 ✔; the discretised GI pmf validates at 15.25 d / 9.15 d against the 15.3 / 9.3 target ✔.
* Nothing committed to git ✔ — only `forecasts/turning_points/2026-08-25_full.csv`, `forecasts/turning_points/2026-08-25_turning_point_model.py` and this file were written.
