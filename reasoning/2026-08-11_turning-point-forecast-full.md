# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) outbreak

**forecast_date:** 2026-08-11 (Tuesday, from run context)
**Output CSV:** `forecasts/turning_points/2026-08-11_full.csv` — 40 rows = **1 country** × 2 metrics × 5 events × 4 horizons
**Analysis script:** `scripts/forecast_turning_points_2026-08-11.py` (data reconciliation, weekly/Rt/change-point analysis, Monte-Carlo classifier, CSV emission + programmatic self-check)
**Prior rounds:** `forecasts/turning_points/2026-07-28_full.csv`, `forecasts/turning_points/2026-08-04_full.csv` and their reasoning files — used as priors, not copied; §10 records what changed, §9 how they are tracking.
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes (a regime classification), **not** case/death counts, spillover risk, or under-ascertainment.

---

## 1. Sources

### In-repo (every outbreak figure below traces here — no web figures for the current outbreak, no remembered numbers)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries / suspected, daily | 2026-05-14 → 2026-08-08 as shipped; **reconciled to 2026-08-07** (see §1.1). 78 usable reporting days after reconciliation |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every tail row, incl. the failed extractions | `insp_fallback` for 2026-08-07 → `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SITREP_MVEBDB_085_070826_TK-2.pdf`, `values: {}`; `insp_gap_fallbacks` for 2026-08-06 → SitRep N°084, and for 2026-08-05 → SitRep N°083. Upstream mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/spread-summaries/spread_summary.json` | 67 entries; country + provincial records quoting **each INSP SitRep by number and reporting day** with its 24-h notified counts and cumulative totals; health-zone status and last-confirmed-case dates | to **2026-08-08** (INSP N°085 for reporting day 7 Aug; Africa CDC brief No. 82 for 7 Aug) |
| `data/context-summaries/context_summary.json` | 180 entries; **68** with a report ≥ 2026-08-04 used — surveillance/data quality, laboratory positivity, alert management, contact tracing, security, funding | to 2026-08-08 |
| `data/npi-summaries/npi_summary.json` | 191 entries; laboratory, IPC/decontamination, safe burial, points of entry, risk communication, logistics | to 2026-08-08 |
| `data/pharma-summaries/pharma_summary.json` | 190 entries; bed capacity and occupancy, CTE saturation, PARTNERS and EBO-PEP trials, BDBV vaccine status, supply pipeline | to 2026-08-08 |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | daily new + cumulative confirmed cases (0 new every day since 2026-06-21); snapshot 20 confirmed cases, 2 deaths, 18 recoveries, 0 contacts under follow-up, 821/831 contacts completed 21-day follow-up | dashboard as-of **2026-07-28** (stale; "Updated 10 days ago") |
| `data/*/screened_reports.json` | source inventory and screening dates | newest: INSP `2026-08-07_INSP_report.pdf`, AfricaCDC `2026-08-07_bundibugyo_sitrep.pdf`, both screened 2026-08-11; AfroWHO `2026-08-02_afro_who_reports.pdf` screened 2026-08-07 |

**Reporting week-ending = Sunday**, verified against the AfroWHO weekly bulletin dates in `screened_reports.json` (2026-07-12, 2026-07-19, 2026-07-26, **2026-08-02** — all Sundays; WHO external situation report 12 has data as of 2 August). The anchor 2026-08-07 is a **Friday**, so the current week (3–9 August) is right-truncated by two days; §3.1 handles this.

### 1.1 Reconciliation of the tail of the numeric CSV — a data defect, resolved before any analysis

The shipped `DRC_numerical_data_daily.csv` has **four defective rows at its tail**. All four are repaired against the INSP situation-report values carried in `spread_summary.json`, which quotes each SitRep by number and reporting day. WHO/INSP (national MoH institute) outrank the GitHub mirror on the date question, so the sitrep reporting day is what is retained.

| CSV row as shipped | Defect | Repaired value and source |
|---|---|---|
| `2026-08-05` — cases/deaths blank, only `under_investigation = 14673` | extraction failed | **4 053 / 1 850** — INSP SitRep **N°083**, reporting day 5 Aug (80 new confirmations, 49 confirmed deaths, 33 of them community deaths) |
| `2026-08-06` — `5, 53, 3, 4, 2` | **parser artifact**: these are not cumulative values (cumulative cannot fall from 3 973 to 5). `metadata.json` shows the fallback grabbed five wrong grid cells | **4 120 / 1 887** — INSP SitRep **N°084**, reporting day 6 Aug (67 new confirmations) |
| `2026-08-07` — **row absent** | `insp_fallback.needed = true`, `values = {}` | **4 209 / 1 916** — INSP SitRep **N°085**, reporting day 7 Aug (89 new confirmations: Ituri 73, North Kivu 12, Haut-Uélé 4; 29 deaths) |
| `2026-08-08` — `4 209 / 1 916` | **mis-dated**: identical to N°085's figures for reporting day **7** August; the mirror stamped them with the publication date. There is no SitRep N°086 in `screened_reports.json` | row dropped; the value re-dated to 2026-08-07 |

Consequence: **the anchor is 2026-08-07, not 2026-08-08**, and the series contains no 8 August observation. Anyone taking the CSV at face value would place the anchor one day late and would carry a nonsensical 6 August row into the daily series. Flagged.

### Web (methods and parameters only — no current-outbreak figures)

* **Cori et al. (2013) instantaneous-Rt framework / EpiEstim** — [mrc-ide.github.io/EpiEstim](http://mrc-ide.github.io/EpiEstim/); [Thompson et al., *Epidemics* 2019, improved inference of time-varying reproduction numbers](https://www.sciencedirect.com/science/article/pii/S1755436519300350). Accessed 2026-08-11.
* **Ebola generation interval, gamma, mean 15.3 d, SD 9.3 d** — WHO Ebola Response Team, *NEJM* 2014;371:1481-1495, [nejm.org/doi/full/10.1056/NEJMoa1411100](https://www.nejm.org/doi/full/10.1056/NEJMoa1411100) (the serial-interval estimate that is also taken as the mean generation time); the same gamma(15.3, 9.3) is the GI used in [PMC8024054](https://pmc.ncbi.nlm.nih.gov/articles/PMC8024054/) for end-of-outbreak calculations. Accessed 2026-08-11. The task's ~14-day generation-time instruction is honoured by also reporting `R = exp(r·14)` in the script.
* **Wallinga & Lipsitch (2007) r→R for a gamma generation interval**, `R = (1 + r/b)^a` with `a = (15.3/9.3)² = 2.707`, `b = a/15.3 = 0.1770` — [royalsocietypublishing.org/doi/10.1098/rspb.2006.3754](https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754).
* **Change-point detection lag** — growth-rate change points are detected *"3–5 weeks after they occurred"* under both iterative sequential regression and GAM second-derivative methods: [PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/). Accessed 2026-08-11. This is why a two-week-old apparent break is still treated as provisional.
* **EVD epidemic-curve base rates** — the 2018–20 Kivu epidemic ran >24 months in **three distinct spatial/temporal waves**; a secondary surge from 24 September 2018 is attributed to armed conflict degrading contact tracing and vaccination; the epidemic *"approached a steady incidence pattern with an average of ~35 cases per week during the last two months"*; and a single **EVD relapse produced a transmission chain of 91 cases across six health zones over four months** late in the outbreak: [PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/) / [Sci Rep 2022](https://www.nature.com/articles/s41598-022-09564-4), [Kivu Ebola epidemic](https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic). Used only as a prior on (a) how long EVD curves sit on a plateau and (b) how often an apparently-turned EVD curve rebounds.

**Validation before use.** The discretised gamma GI pmf built by the script reproduces mean **15.46 d / SD 9.39 d** against the target 15.3/9.3 (discretisation bias only).

---

## 2. Framing

### Countries included

* **DR Congo** — status `active`; last confirmed case **2026-08-07**; **53 of 140 health zones** and 246 of 3 104 health areas affected across five provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 6/23, South Kivu 1/34). Two health zones were newly affected on 5 August — Gombari (Haut-Uélé) and Bafwasende (Tshopo) — which INSP describes as *"a geographic diffusion after several days of stability"*, both linked to the Nia-Nia axis.

### Countries excluded (and why)

* **Uganda — EXCLUDED, outbreak formally closed.** Uganda's Ministry of Health declared the outbreak over on **2026-07-28** (Africa CDC executive situation briefs No. 71, 74–77, 79–82, the last for reporting date 7 August, all repeat it). WHO's external situation report 12 (data as of 2 August) records the **full 42 days elapsed** since the last confirmed case of 21 June 2026, the last confirmed patient discharged on 16 July, and all identified contacts having completed 21-day follow-up with none under active monitoring. Africa CDC states Uganda's figures — 20 confirmed cases, 2 deaths, 18 recoveries, 4 health-worker infections, one affected district — are retained *only as historical continental totals and are not included in DRC operational indicators*. The inclusion rule requires "active/ongoing transmission (not formally closed)", so Uganda does not qualify. WHO nonetheless assesses Uganda at **high risk of re-introduction** from the DRC — but a re-introduction is a spillover event, which this forecast explicitly does not cover. *(The 2026-07-28 round assessed Uganda as `silent`-but-not-closed; the 2026-08-04 round dropped it. This round confirms the exclusion.)* The repo's Uganda dashboard is in any case stale at 2026-07-28 and shows 0 new cases on every day since 2026-06-21.
* **France** — one imported case (ALIMA physician returning from Bunia, notified 2026-06-24, isolated on arrival), no local transmission; `silent`. Excluded as a single imported case.
* **Germany** — one medevac case (humanitarian worker infected in Bunia, evacuated to Frankfurt), no local transmission. Excluded as a single imported case.
* **Bas-Uélé (DRC)** — not yet affected; an INSP/COUSP–WHO preparedness mission arrived in Buta on 26 July and its suspected-case samples are being sent to Tshopo. A province, not a country; noted as a watch item only.
* Inside the DRC, **South Kivu** is `ended` (Miti-Murhesa, last case 2026-05-29, >65 days) and does not change country inclusion.

### Anchor

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | source |
|---|---|---|---|---|
| DRC | **2026-08-07** | **4 209** | **1 916** (crude CFR 45.5 %) | INSP SitRep **N°085**, reporting day 7 Aug 2026, via `spread_summary.json`; see §1.1 |

### Horizons

Next four Sunday week-endings on/after 2026-08-11:

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-08-16 | 9 |
| +2 | 2026-08-23 | 16 |
| +3 | 2026-08-30 | 23 |
| +4 | 2026-09-06 | 30 |

Each horizon is a **point-in-time snapshot** — the regime in the week ending `horizon_date` versus the anchor trajectory — so probabilities are *not* forced monotone across +1…+4.

### 2.1 Regime thresholds actually used — and the convention change this round

**This is the judgement call that drives the whole forecast, so it is stated explicitly.**

In the 2026-07-28 and 2026-08-04 rounds the reference regime for `continued_trend` was the **established ×1.14–1.25/week growth**. That is no longer tenable: the growth regime has ended. The 7-day trailing sum of confirmed cases peaked at **634 on 2026-07-28**, fell to 544 by 2 August, and has been **flat between 518 and 539 for the ten days since** (§4.2). Three consecutive weekly readings — 567, 544, and a current 7-day sum of 539 — describe a plateau, not growth. The Chow scan now puts the strongest break in the *case* series at **2026-07-25 (F = 19.7, r +0.0255 → −0.0130/day)**, which it did not do last round, and Cori Rt has fallen from 1.61 (29 July) to **1.14**.

The reference regime for `continued_trend` is therefore **the current high plateau**: weekly reported incidence approximately unchanged, drifting within roughly ±2 %/week (the national 7-day sum moved 544 → 539 over five days, −1.3 %/week).

This creates a definitional collision the task's four categories do not resolve on their own: when the *current* regime is already flat, `plateau` ("net near-zero change; incidence has levelled off relative to now") overlaps `continued_trend` ("the current regime persists"). **I resolve it by reserving `plateau` for paths where a substantial change actually happened but the endpoint is level** — either it rose and fell back (or fell and rose back), which the task explicitly assigns to `plateau`, or the curve stepped to a distinctly different level and then flattened with no established new direction. Smooth persistence of the present plateau is `continued_trend`.

Operational bands, applied to each simulated path at the horizon endpoint, with `Δ_h = log(L_h / L_anchor-week)` and `g_h` the local weekly log-growth in the horizon week:

| regime | criterion |
|---|---|
| `peak_decline` | `Δ_h ≤ −d(h)` **and** `g_h ≤ −0.04` — a peak has been passed and a sustained decline is in place at the endpoint |
| `reacceleration` | `Δ_h ≥ +d(h)` **and** `g_h ≥ +0.04` — growth has resumed markedly |
| `plateau` | (`|Δ_h| ≤ d(h)` **and** path excursion ≥ 0.22 in log terms) **or** (`|Δ_h| > d(h)` **and** `|g_h| < 0.04`) — a substantial change occurred but the endpoint is level |
| `continued_trend` | otherwise — the present plateau simply persists |

`d(h) = 0.16·√h` (i.e. ±17 %, ±25 %, ±32 %, ±38 % on the level at +1…+4). The threshold widens with the horizon because "the regime is unchanged" must tolerate continued drift *plus* reporting noise, whose endpoint standard deviation grows as √h; a fixed ±16 % band mechanically drains `continued_trend` at +4 and would overstate `any_substantial_change`.

**Sensitivity, stated plainly.** Under the *previous* rounds' convention — keeping the pre-28-July ×1.14/week growth as the reference — the anchor week itself would classify as `plateau` and `any_substantial_change` for cases would be ≈0.85–0.90 at every horizon. Under this round's convention it is 0.43–0.66. The *ordering* of the regimes and the direction of the signal are unaffected; the headline aggregate is not. The convention change is made because the growth regime demonstrably ended around 25–28 July and it would be misleading to keep referencing a regime that no longer exists.

---

## 3. Confounder assessment

### 3.1 Right-truncation at the anchor

The anchor (Friday 7 August) sits two days short of the current reporting week. All headline arithmetic below is therefore done on **7-day trailing sums**, which are day-of-week free and complete at every date, rather than on the partial week. For cross-check, the like-for-like Monday–Friday comparison gives cases **412 → 407 (×0.99)** and deaths **173 → 209 (×1.21)** — the same conclusion the trailing sums give (cases flat, deaths up). INSP itself repeats that *"the fluctuations of an epidemic curve showing sustained transmission over weeks 26 to 31 must be interpreted with caution because of notification delays and the progressive consolidation of the data"*, and WHO shades its most recent epidemiological week as incomplete.

### 3.2 The harmonisation adjustments carried forward

Applied to the daily/weekly series (`HARMONISATION` in the script), unchanged from the 2026-08-04 round because they are documented INSP footnotes:

| date | excess cases | excess deaths | source |
|---|---|---|---|
| 2026-07-22 | +272 | +174 | integration of the harmonised Ituri and North Kivu provincial databases (97 cases / 62 deaths actually notified against cumulative advances of 369 / 236). WHO report 11 states the same: *"272 cases and 174 deaths … identified through retrospective data reconciliation"* |
| 2026-07-27 | 0 | +11 | upward harmonisation of North Kivu deaths by health zone |
| 2026-08-02 | −4 | +13 | Katwa (+6 cases, +14 deaths) and Butembo (−1, +2) reclassification, plus Haut-Uélé cumulative deaths raised retrospectively 30 → 34 |

**Crucially, no comparable dump landed in the current week.** The only retrospective moves 3–7 August are small and downward: on 4 August the national death cumulative advanced by only 50 against 52 notified because North Kivu's published provincial total had exceeded the sum of its health zones by two, *"an error corrected in this edition"*; on 5 August INSP's provincial table gives 1 851 deaths against 1 850 in its key indicators. The current week's counts are therefore comparatively clean, and the flat reading is **not** a dump artifact.

### 3.3 Reporting-completeness confounders — this round they point *upward*, not downward

The dominant artifact risk has flipped. Last round the worry was that a dump had inflated the comparison week; this round the worry is that the current week is **under-counted** and will step up when reporting recovers.

* **Alert investigation has deteriorated in the epicentre.** Ituri investigated only **344 of 556 alerts (61.9 %)** on 3 August and **279 of 569 (49.0 %)** on 4 August, recovering to 352 of 458 (76.9 %) on 5 August. Nationally, 1 318 alerts were recorded on 7 August in the four provinces that reported, 443 (33.6 %) validated as suspects but **only 305 (68.8 %) investigated**; INSP itself describes surveillance performance as *weak* on both 6 and 7 August, its own challenge box citing an alert-investigation rate of **27.8 %** on 6 August against a 93.8 % verification rate in the same deck.
* **Provincial blackouts.** Tshopo transmitted **no alert, laboratory or IPC data at all for 7 August** (and none for 2 or 4 August); Haut-Uélé presented **no alert table for 5 August** and no case-management data. Both provinces' indicators are excluded from national totals when missing, which mechanically depresses the national count and produces an apparent step up on their return.
* **North Kivu's reporting remains a weak link**: incomplete laboratory reporting on 6 and 7 August, IPC and burial reporting covering only 5 of its 11 health zones on 7 August, no traveller count for its points of entry on 5 August.
* **Internal inconsistencies persist and are documented by INSP itself**: 15 new confirmed deaths on N°084's cover against 42 in its key messages; 80 confirmed cases on 5 August compared against "85 the previous day" when 99 had been published; Africa CDC carried the contacts-under-follow-up denominator forward on 6 August *"because the situation report provided no updated denominator"* and left health-worker cases frozen at 154.

Net effect: a **backlog/recovery step is a live upside risk**, which is why `reacceleration` is not small at any horizon even though the underlying transmission read is flat.

### 3.4 Deaths remain partly a detection process

Confirmed deaths are dominated by post-mortem swabbing of community deaths — 66.7 % of the day's deaths on 3 August, **71.2 % on 4 August**, 33 of 49 on 5 August. Swab and burial-team throughput therefore moves the confirmed-death curve independently of transmission, and the security picture directly limits it: INSP's first-ranked challenge on 5 August cites *"assaults on teams in the burial zones of North Kivu and the non-accessibility of the Bundji cemetery"*, with the stated impact of *"delayed confirmation, under-estimation of cases and the continuation of transmission chains around deaths"*; Nyankunde's community resistance to safe burial was still unlifted on 3–4 August; a body was taken away by the family at Isiro on 7 August. **Three retrospective death harmonisations landed in the previous anchor week and one correction in this one**, so a death-only step from further backfill remains more likely than the death `reacceleration` figures alone suggest (see §5, adjustment 4).

### 3.5 Countermeasures remain epidemiologically negligible

There is still **no licensed vaccine or therapeutic for Bundibugyo virus**; rVSV-ZEBOV does not cover it, and WHO reports Phase I evaluation of BDBV vaccine candidates only *under way in the United Kingdom and Canada*, with studies "expected to begin in Africa". The trials are scaling but small: PARTNERS (MBP134 + remdesivir, began 2 July) reported **60 participants** on 5 August (40 at CTE CME, 20 at CTE Elikya) and EBO-PEP (obeldesivir post-exposure prophylaxis, began 14 July) **41 participants** (33 + 8), against ~540 confirmed cases a week. Any turn must come entirely from case finding, isolation, IPC and safe burial — the levers that historically bend EVD curves more slowly and more reversibly than ring vaccination did in 2018–20.

---

## 4. DRC — growth read (harmonisation-adjusted)

### 4.1 Weekly new confirmed cases and deaths, Sunday-ending

| week ending | cases (adj) | WoW ratio | log-ratio | deaths (adj) | WoW ratio | log-ratio |
|---|---|---|---|---|---|---|
| 2026-06-21 | 240 | 0.930 | −0.072 | 75 | 0.824 | −0.193 |
| 2026-06-28 | 256 | 1.065 | +0.063 | 112 | 1.500 | +0.405 |
| 2026-07-05 | 320 | 1.254 | +0.227 | 142 | 1.258 | +0.229 |
| 2026-07-12 | 339 | 1.058 | +0.056 | 198 | 1.399 | +0.336 |
| 2026-07-19 | 460 | 1.357 | +0.305 | 248 | 1.253 | +0.225 |
| 2026-07-26 | 567 | 1.233 | +0.209 | 296 | 1.194 | +0.177 |
| 2026-08-02 | 544 | 0.959 | −0.041 | 246 | 0.831 | −0.185 |
| *(7-day sum to 08-07)* | *539* | *0.991* | *−0.009* | *282* | *1.146* | *+0.136* |

### 4.2 7-day trailing sums — the decisive series

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-07-26 | 567 | 296 |
| **2026-07-27** | 615 | **303 (death peak)** |
| **2026-07-28** | **634 (case peak)** | 302 |
| 2026-07-30 | 632 | 267 |
| 2026-07-31 | 599 | 256 |
| 2026-08-01 | 548 | **241 (death trough)** |
| 2026-08-02 | 544 | 246 |
| 2026-08-03 | 518 | 251 |
| 2026-08-04 | 535 | 268 |
| 2026-08-05 | 534 | 283 |
| 2026-08-06 | 519 | **287** |
| **2026-08-07 (anchor)** | **539** | **282** |

**Cases: −14.9 % off the 28 July peak, but flat for ten days** — the R7 has oscillated in a 518–539 band since 2 August with no direction. **Deaths: −6.9 % off the 27 July peak, and back up 15 % from the 1 August trough.**

### 4.3 Growth rate, doubling time, Rt

Log-linear fits on the 7-day trailing sum (day-of-week free), windows ending 2026-08-07:

| window | r_cases /day | se | doubling/halving | R (gamma GI) | r_deaths /day | se | R (gamma GI) |
|---|---|---|---|---|---|---|---|
| 7 d | **−0.0041** | 0.0041 | −170 d | **0.94** | **+0.0322** | 0.0049 | **1.57** |
| 10 d | −0.0201 | 0.0047 | −35 d | 0.72 | +0.0098 | 0.0064 | 1.16 |
| 14 d | −0.0130 | 0.0034 | −54 d | 0.81 | −0.0074 | 0.0050 | 0.89 |
| 21 d | +0.0086 | 0.0037 | 80 d | 1.14 | +0.0040 | 0.0031 | 1.06 |
| 28 d | +0.0219 | 0.0032 | 32 d | 1.37 | +0.0138 | 0.0025 | 1.23 |

*(Standard errors ignore the autocorrelation induced by the trailing sum and are indicative only.)*

Cori-style instantaneous Rt (7-day sliding window, discretised gamma GI mean 15.3 d / SD 9.3 d, on the 7-day-smoothed adjusted series):

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-07-19 | 1.25 | 1.55 |
| 2026-07-26 | 1.55 | 1.60 |
| **2026-07-29** | **1.61 (peak)** | 1.54 |
| 2026-08-02 | 1.47 | 1.26 |
| 2026-08-05 | 1.25 | 1.13 |
| **2026-08-07** | **1.14** | **1.12** |

Chow-type change-point scan on the last 35 days of the trailing sums:

* **cases: break 2026-07-25, F = 19.7, r +0.0255 → −0.0130/day** — the recent downturn is now, for the first time, the strongest break in the case series.
* **deaths: break 2026-07-29, F = 56.0, r +0.0311 → +0.0098/day** — note the post-break slope is *positive*, i.e. the death series decelerated but did not turn down.

Both breaks are 10–14 days old. The literature says formal methods need **3–5 weeks** to confirm a change point ([PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/)), so the plateau is established enough to be the reference regime but *not* established enough to extrapolate into a decline.

**Read — cases: peaked around 25–28 July and has plateaued at a high level; a decline has *not* set in.** The R7 fell 15 % in five days to 2 August and has gone sideways since. Rt is down from 1.61 to 1.14 but is **still above 1**, and the 21- and 28-day windows still read r = +0.009 to +0.022/day. The regime is a plateau, not a descent.

**Read — deaths: plateaued at a high level with a re-rise that is mostly the lagged echo of the late-July case peak plus swab-throughput noise.** The R7 made a V (303 → 241 → 287) inside eleven days, an amplitude no plausible transmission change can generate; with cases still growing until 28–30 July and a 1–3-week case-to-death lag, deaths *should* be rising now. The 14-day fit is essentially zero (−0.0074/day) and Rt_deaths 1.12. Deaths are best read as **flat-to-mildly-rising within a plateau**.

### 4.4 Decomposition: the components have swapped direction since last round

Provincial 7-day trailing sums, from cumulative differences in `spread_summary.json`:

Provincial 7-day trailing sums, as **raw cumulative differences** (so the components sum exactly to the raw national R7):

| component | R7 @ 2026-08-02 | R7 @ 2026-08-07 | 5-day change | weekly equivalent |
|---|---|---|---|---|
| **Ituri** (86.4 % of cumulative cases) | 417 | 407 | −2.4 % | −0.034/wk |
| **North Kivu** | 101 | 92 | −8.9 % | −0.131/wk |
| **Haut-Uélé** | 22 | 34 | **+54.5 %** | — |
| **Tshopo** | 1 | 2 | — | — |
| Haut-Uélé + Tshopo | 23 | 36 | **+56.5 %** | **+0.627/wk** |
| national (raw) | 540 | 535 | −0.9 % | −0.013/wk |
| national (adjusted) | 544 | 539 | −0.9 % | −0.013/wk |

*(Ituri cumulative 2 900 → 3 317 → 3 636 and 3 229 on 31 Jul; North Kivu 313 → 414 → 470 and 378 on 31 Jul, INSP recording week S31 as the province's highest week of the outbreak at 101 cases after 82 in S30; Haut-Uélé 39 → 61 → 91 and 57 on 31 Jul; Tshopo 6 → 7 → 9. The 4-unit gap between the raw and adjusted national R7 is the 2 August retrospective downward reclassification, which falls in the comparison window.)*

Last round the national plateau was Ituri **falling** 12 %/week against a "rest" **rising** 32 %/week. **Both signs have flipped**: North Kivu — last round's dominant upside risk — has rolled over after peaking in week 31, while **Haut-Uélé has become the accelerating component**, taking two new health zones (Gombari 5 Aug, plus Bafwasende in Tshopo the same day) and lifting its weekly count by more than half (22 -> 34) while its cumulative more than doubled in twelve days (39 on 26 July -> 91 on 7 August). Ituri, the 86 % epicentre, is simply flat.

**Why the Ituri "turn" of last round did not continue.** Ituri's apparent test positivity **stopped falling**: 23.3 % (275 samples, 3 Aug), **36.8 %** (247 samples, 4 Aug), 23.6 % (297 samples, 5 Aug), 20.8 % (202 samples, 6 Aug); nationally 326 samples on 7 August returned 89 positives, **27.3 %**. Against the 23.1–27.1 % of 30 July–2 August, that is flat, not halving — the single strongest, lowest-artifact indicator available has gone sideways. Corroborating: **Ituri bed occupancy rose 56.2 % (468/833, 4 Aug) → 59 % (488/833, 6 Aug) → 69.2 % (595/860, 7 Aug)**, with the CTEs of Rwampara, ISTM and Nizi saturated and extensions of Bambu, Nizi and Logo formally requested. A decelerating epicentre does not fill beds.

**Why Haut-Uélé is now the main upside risk.** 39 → 91 confirmed cases in twelve days across six of 13 health zones, with **no standardised CTE in any of them** (INSP 7 Aug; Africa CDC 7 Aug), contact follow-up **collapsing to 49.9 % (4 Aug), 53.2 % (5 Aug), 50.1 % (6 and 7 Aug)** against a national average above 83 %, only **23.7–26.3 % of planned points of entry activated**, no alert ever notified at its points of entry since the outbreak began, nine point-of-entry alerts on 7 August of which **none** was validated, isolated or referred, stockouts of inputs/PPE/water, denial of the disease and opposition to safe burial at Isiro, and only 4 of its 14 radio stations broadcasting. The province is being seeded repeatedly along the Nia-Nia/PK-51 axis into an environment with almost no containment.

### 4.5 Balance of forces

**Pushing toward sustained decline (downward)**

* Rt down from 1.61 (29 July) to **1.14** for cases and 1.12 for deaths; the Chow break at 25 July is now the strongest in the case series.
* R7 already 14.9 % below its 28 July peak.
* **North Kivu has rolled over** after peaking in week 31 (101 cases); its confirmations ran 12, 10, 11, 11, 12 on 3–7 August.
* **National contact follow-up recovered strongly**: 75.3 % (4 Aug) → 77.7 % (5 Aug, 14 673 of 18 886) → **83.7 % (6 Aug)** → 83.4 % (7 Aug, 14 923 of 17 896), with Ituri at 88.8–88.9 %.
* **Ascertainment at death is improving**: community deaths as a share of validated suspects fell 44.7 % (2 Aug) → 35.3 % (3 Aug) → 28.0 % (5 Aug) → **20.1 % (7 Aug)**.
* Capacity still being added: Ituri installed beds 833 → 860; Nia-Nia CTE fit-out in its finishing phase; Isiro CTE functional; MSF France building the Musienene transit centre and MSF Holland that of Beni; MSF starting a large-capacity site in Kisangani; ULB rehabilitating the Vuhovi isolation unit; PECH kits delivered to Rwampara, Mongbwalu, Nia-Nia and Lita.
* Haut-Uélé's laboratory now solar-powered and commissioned (WHO), 36 security agents assigned to its CTEs and laboratories (5 Aug), police protection of its laboratory and treatment centres realised.
* Susceptible depletion and response saturation in the oldest foci (Mongbwalu, Bunia, Rwampara) after ~18 weeks.
* South Kivu closed (Miti-Murhesa >65 days).

**Pushing toward continued plateau or re-acceleration (upward)**

* **Rt is still above 1** and the 21–28-day fits are still positive; the epidemic is not yet shrinking.
* **Haut-Uélé's acceleration** into ungoverned space (§4.4) — the single largest upside force this round — plus Bafwasende (Tshopo) and continued seeding along the Nia-Nia/PK-51 axis; Bas-Uélé now sending suspect samples to Tshopo.
* **Ituri bed occupancy rising to 69.2 % with three CTEs saturated**; Ituri positivity flat at 21–37 %, not falling.
* **Alert investigation weak and deteriorating**: Ituri 49.0–76.9 %, national 68.8 % on 7 August, INSP's own challenge box citing 27.8 % on 6 August — under-detection now, apparent growth later.
* **Ituri household decontamination within 48 h collapsed**: 55 of 82 (67 %) on 4 Aug, 54 of 95 (41 %) on 5 Aug, **20 of 66 (30 %) on 7 Aug**; North Kivu decontaminated **none** of its 12 confirmed-case households on 4 August.
* **Contact-tracing structural holes persist**: Bambu, Damas, Kambala, Kilo and Lolwa list **no contacts at all** although they count cumulative cases; Mangala 846 contacts not seen (47.9 % followed) and Bunia 810 (41.6 %) account for ~67 % of Ituri's 2 475 unseen; North Kivu 318 lost to follow-up and 1 095 never seen; Tshopo reports no contact data.
* **The provider-payment dispute has now interrupted care**: hygienists at the CTE CME of Bunia struck with a demonstration on 5 August, *"interrupting or slowing admissions … with only a timid resumption of work"*; "insufficient financial resources" and non-payment of providers remain ranked INSP challenges through 5 August, now including *"non-respect of the commitments of certain partners in the health zones of North Kivu"*.
* **Security is degrading, including against the response itself**: providers and security personnel **assaulted by provincial deputies at the Mukulia point of control on 7 August**, equipment removed from the Vulindi point of control; recurrent attacks on response teams in North Kivu health areas and refusal of security agents to intervene at MSF-managed sites; 7 escorts needed on 6 August and 6 on 7 August; CODECO/ADF access limits; Nyankunde still paralysed.
* **Points of entry are thin where they matter**: 69.4 % of 144 planned points activated on 5 August (Haut-Uélé 23.7 %, Tshopo 21.1–31.6 %), and on 7 August **only 1 of Ituri's 18 strategic sites (5.6 %) operated without interruption**; 108 000–148 000 travellers checked daily with near-zero detection yield.
* **North Kivu's fundamentals remain the worst**: CFR **67.0 %** against Ituri's 42.7 %, intra-CTE mortality 39 %, 46.8 % of its suspects ascertained as deaths, IPC/burial reporting from 5 of 11 zones.
* **No BDBV countermeasure** (§3.5) — removes the mechanism most capable of producing a *rapid* peak-and-decline.
* **Historical base rate**: the 2018–20 Kivu epidemic ran three waves, held a ~35 cases/week steady state for its last two months, and produced a 91-case six-health-zone chain from a single relapse ([PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/)). Plateaus at Rt ≈ 1 in EVD are neither short nor safely one-directional.

---

## 5. Method: from the read to probabilities

Three-component Monte-Carlo (`simulate()` in the script, 500 000 draws), because the national curve is a sum of components moving at different speeds and one of them is growing at ~55 %/week off a small base.

```
Ituri            I0 = 407 ; g ~ N(-0.034, 0.075) ; drift  N(+0.045,0.055) w.p. 0.30 else N(-0.055,0.050) ; sd 0.115
North Kivu       N0 =  92 ; g ~ N(-0.131, 0.130) ; drift  N(-0.040,0.070)                                ; sd 0.230
Haut-Uele+Tshopo U0 =  36 ; g ~ N(+0.550, 0.300) ; drift  N(-0.140,0.100), g capped at +0.70             ; sd 0.330
L_h = I_h + N_h + U_h ,  L_0 = 535
```

* Starting levels and starting weekly log-growths are exactly the §4.4 decomposition. The one departure is Haut-Uélé+Tshopo, whose observed +0.627/week is shrunk to +0.55 because the week contains one lumpy 13-case day (6 August) that INSP did not break down by health zone.
* The **30 % branch with a positive Ituri drift** is the "the epicentre re-accelerates" scenario — occupancy already rising to 69.2 %, three saturated CTEs, household decontamination at 30 %, the CTE CME strike, alert investigation at 49–77 %.
* `mu_U` mean-reverts hard because a +55 %/week burst off 36 cases/week rarely holds once a laboratory, a CTE and police protection arrive (all three landed in Haut-Uélé during the anchor week), and the cap reflects the laboratory ceiling in the extension provinces.
* **Reporting artifacts applied to the reported series:** 8 %/week backlog-dump hazard (`×exp(+|N(0.30,0.18)|)`) and 7 %/week non-reporting hazard (`×exp(−|N(0.18,0.10)|)`) — both calibrated to what actually happened in the last three weeks (one dump on 22 July; Tshopo dark on 2, 4 and 7 August, Haut-Uélé's alert table missing on 5 August).
* **Deaths** follow an AR(1) pulled toward the case log-growth lagged **1–3 weeks (uniform)**: `g_d ← 0.55·g_d + 0.45·(g_case[h−lag] + cfr) + N(0, 0.175²)`, starting from `g_d = N(+0.05, 0.09)/week` (between the noisy +0.136 weekly reading and a flat plateau, tempered by the V-shape being partly throughput), with a decaying CFR-drift offset (+0.022, ×0.80/week — the crude CFR is still creeping up, 44.9 % on 2 August → 45.5 % on 7 August), a 7 %/week death-backfill hazard and an 8 %/week swab/burial-throughput shortfall hazard.

Median simulated reported weekly confirmed cases: **520 (+1), 509 (+2), 512 (+3), 539 (+4)**, 10–90 % band 433–634 at +1 widening to 191–1 410 at +4 — a plateau with heavy two-sided tails. Median deaths 292, 300, 304, 307.

Raw simulator output (continued / plateau / peak_decline / reacceleration):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | .716 / .000 / .176 / .109 | .495 / .063 / .268 / .175 | .291 / .173 / .293 / .243 | .171 / .217 / .299 / .312 |
| deaths | .572 / .000 / .161 / .267 | .429 / .082 / .194 / .295 | .284 / .227 / .205 / .284 | .207 / .303 / .216 / .273 |

### Judgement adjustments applied

1. **`plateau` at +1 is set by judgement (0.10 cases, 0.13 deaths), not by the simulator.** At a one-week horizon `Δ_h` and `g_h` are the same quantity, so a weekly-resolution model *structurally cannot* produce "a substantial change that nets out" — hence the .000. That is a resolution artifact, not a real zero: the daily series shows exactly such sub-weekly excursions (Tshopo dark on 2 and 4 August then reporting again on 3 and 5 August; the 3 August dip to 518 followed by 535 on 4 August). The mass is drawn from `continued_trend`.
2. **`reacceleration` for cases raised at +1 and +2** (.109/.175 → 0.16/0.19). The simulator under-weights pure reporting steps, and §3.3 makes them the dominant near-term artifact: Tshopo's and Haut-Uélé's blackouts ending, Ituri's alert investigation returning from 49 % toward its usual 80 %+, and a fresh harmonisation are each capable of a one-week step.
3. **`continued_trend` for cases raised at +3/+4** (.291/.171 → 0.38/0.34). The simulator's weekly innovation variance is calibrated on a period containing the 22 July dump and the 28 July–2 August drop, so it over-disperses a genuinely quiet plateau; and "the regime is unchanged" should tolerate a month of ±5 %/week drift, which the ±32–38 % endpoint bands only partly accommodate. Correspondingly `reacceleration` at +4 is shaded .312 → 0.23 because the Haut-Uélé branch compounds a 55 %/week burst that the province's newly-arrived laboratory, CTE fit-out and police protection make less likely to persist for four full weeks.
4. **Deaths capped by the case-to-death coherence rule.** The simulator wanted `any_substantial_change` of .428/.571/.716/.793 for deaths against .284/.505/.709/.829 for cases; the death figure exceeded the case figure at +1, +2 and (marginally) +3. The task's rule — a death regime change no more probable than the corresponding case change at the same horizon — binds, and `peak_decline` and `reacceleration` for deaths are additionally held at or below their case counterparts at every horizon (the lag argument: a death regime change should be *caused* by a case regime change, and death moves driven purely by swab throughput or backfill are noise, not regime changes). The excess mass was moved to `continued_trend`. **This is a genuine suppression of a real risk and is flagged as such: a death-only step from further retrospective backfill is more likely than the 0.15–0.19 `reacceleration` figures imply.**
5. **Deaths' `plateau` deliberately set *above* cases'** (0.13/0.15/0.17/0.17 vs 0.10/0.12/0.13/0.14). Deaths are the metric that should level off next: cases plateaued from ~28 July, and with a 1–3-week lag the death curve's own levelling is due between mid and late August. This is the one component where the death probability legitimately exceeds the case one, and it does not breach the aggregate rule.
6. **`peak_decline` for cases shaded down at +2** (.268 → 0.24). §3.3 argues the current week is more likely under- than over-counted, so a further ≥25 % fall by 23 August is slightly less likely than the simulator implies.

---

## 6. Final probabilities — DRC (anchor 4 209 cases / 1 916 deaths, 2026-08-07)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-16 | cases | **0.57** | 0.43 | 0.10 | 0.17 | 0.16 |
| +2 | 2026-08-23 | cases | **0.45** | 0.55 | 0.12 | 0.24 | 0.19 |
| +3 | 2026-08-30 | cases | 0.38 | **0.62** | 0.13 | 0.27 | 0.22 |
| +4 | 2026-09-06 | cases | 0.34 | **0.66** | 0.14 | 0.29 | 0.23 |
| +1 | 2026-08-16 | deaths | **0.62** | 0.38 | 0.13 | 0.10 | 0.15 |
| +2 | 2026-08-23 | deaths | **0.53** | 0.47 | 0.15 | 0.15 | 0.17 |
| +3 | 2026-08-30 | deaths | 0.46 | **0.54** | 0.17 | 0.19 | 0.18 |
| +4 | 2026-09-06 | deaths | 0.41 | **0.59** | 0.17 | 0.23 | 0.19 |

`continued_trend` here means *the current high plateau persists* — it is the single most likely outcome at +1 and +2 for both metrics. Beyond two weeks the plateau is more likely than not to break, and it breaks downward somewhat more often than upward (`peak_decline` 0.27–0.29 vs `reacceleration` 0.22–0.23 at +3/+4) because Rt has fallen from 1.61 to 1.14, contact follow-up has recovered to ~84 % and ascertainment at death has improved from 44.7 % to 20.1 % — but only somewhat, because Rt is still above 1, Haut-Uélé is growing at ~55 %/week, and there is no vaccine.

---

## 7. Leading indicators to watch

1. **Ituri apparent positivity** — 23.1–27.1 % (30 Jul–2 Aug) → 23.3 %, 36.8 %, 23.6 %, 20.8 % (3–6 Aug); national 27.3 % on 7 Aug. Two consecutive weeks below ~20 % on stable or larger sample volumes (200–300/day) would confirm `peak_decline`; a return above ~35 % kills it. Still the highest-signal, lowest-artifact indicator available.
2. **The 7-day trailing sum of confirmed cases** (peak 634 on 28 Jul, now 539, flat since 2 Aug). Three consecutive falling weeks would make the change point detectable by formal methods; a return above ~620 is `reacceleration`.
3. **Haut-Uélé's weekly count and health-zone count** — 22 → 34/week, 5 → 6 zones of 13. Above ~60/week or an eighth zone forces `reacceleration` upward; a fall back below ~15/week strengthens `peak_decline`. Watch whether a standardised CTE finally opens there.
4. **Ituri bed occupancy** — 56.2 % (4 Aug) → 69.2 % (7 Aug) on 860 beds, with Rwampara/ISTM/Nizi saturated. Sustained occupancy above ~75 % contradicts any decline read; below ~50 % is a lagging confirmation of one.
5. **National and Ituri alert-investigation rates** — Ituri 49.0 % (4 Aug) → 76.9 % (5 Aug); national 68.8 % (7 Aug). A recovery above ~85 % will *raise* reported counts without any transmission change; treat the resulting step as an artifact.
6. **Contact follow-up and its denominator** — 83.4 % of 17 896 (7 Aug), against INSP's threshold restated at 85 %. Crossing 90 % on a stable base is the strongest control-side signal; the five Ituri zones with cumulative cases and **zero** contacts listed (Bambu, Damas, Kambala, Kilo, Lolwa) are the standing counter-signal.
7. **Community-death share of validated suspects** — 44.7 % (2 Aug) → 20.1 % (7 Aug). Holding below ~25 % means detection is getting ahead of transmission; a rebound above ~40 % means it is not.
8. **North Kivu's weekly count and CFR gap** — week S31 was its peak (101); 96 in the week to 7 Aug; CFR 67.0 % vs Ituri's 42.7 %, intra-CTE mortality 39 %. Confirmation that its roll-over holds is the largest single downside contributor.
9. **Whether Tshopo and Haut-Uélé resume complete daily reporting.** Tshopo transmitted nothing for 7 August. Their return will look like growth.
10. **The provider-payment dispute** — the CTE CME hygienists' strike of 5 August already interrupted admissions. A wider or longer stoppage degrades both transmission control and ascertainment simultaneously.
11. **New INSP harmonisation footnotes** — Wanie-Rukula's integration, the Ituri non-regression arbitration, and any further North Kivu death reconciliation. Any of these breaks the reported series again.
12. **Security against the response** — the Mukulia assault (7 Aug), Vulindi equipment removal, refusal of security agents to intervene at MSF sites, Nyankunde's continued paralysis. The 2018–20 precedent is that conflict-driven degradation of contact tracing produced the epidemic's second wave.

---

## 8. Key uncertainties

* **Is the plateau a plateau, or a shallow decline masked by under-reporting?** The 10-day case fit is −0.020/day and the 7-day fit −0.004/day; the difference is entirely the 3–4 August wobble. If Ituri's alert investigation (49 % on 4 August) was suppressing counts, true incidence is above the reported plateau and the decline is weaker still. If it was not, the plateau is real. This is the largest single uncertainty and it is why `continued_trend` rather than `peak_decline` carries the modal weight.
* **The deaths read is the weakest part of the analysis.** A V of 303 → 241 → 287 in eleven days cannot be transmission. It is some mixture of the 1–3-week lag from the late-July case peak, swab/burial throughput (66–71 % of confirmed deaths are post-mortem community swabs, and burial teams are being assaulted), and retrospective backfill (four separate death reconciliations in two weeks). The coherence rule forces the death regime-change probabilities below the case ones; §5 adjustment 4 flags that this understates a genuine death-only backfill risk.
* **Haut-Uélé could invert the national sign.** At +55 %/week off 36 cases/week it reaches ~200/week within a month, and even under the simulator's hard mean reversion ~75/week, which alone would offset a 15 %/week decline in Ituri. Its containment infrastructure is the thinnest in the country and its detection is the poorest, so its measured incidence can keep rising for ascertainment reasons as well as transmission reasons.
* **Reporting deterioration masquerading as improvement, and recovery masquerading as growth.** Tshopo dark on 7 August, Haut-Uélé with no alert table on 5 August, North Kivu's laboratory reporting incomplete on 6–7 August. Under-reporting today mechanically produces "growth" tomorrow; this cuts both against `peak_decline` now and against reading a future step as real.
* **Detection lag on the turn itself.** The Chow break at 25 July is 13 days old; formal methods need 3–5 weeks ([PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/)). I am deliberately forecasting inside the window where the statistics cannot yet adjudicate.
* **No BDBV countermeasure.** With PARTNERS at 60 and EBO-PEP at 41 participants and vaccine candidates only in Phase I in the UK and Canada, the decline must come from case finding, isolation, IPC and safe burial alone — slower and more reversal-prone than the vaccine-assisted 2019–20 decline. This is the main reason `peak_decline` is capped near 0.29 rather than pushed above 0.4 even at +4.
* **The 28–29 July gap.** Two days remain absent from the daily CSV and were reconstructed from the three-day cumulative increment (~86 cases/day). This affects the intra-week shape of the comparison week, though not its total.
* **Convention dependence.** §2.1 changes the reference regime from "established growth" to "current plateau". Under the old convention `any_substantial_change` for cases would read ≈0.85–0.90 rather than 0.43–0.66. Readers comparing rounds must compare the *regime rankings*, which are convention-free, not the aggregate.

---

## 9. How the previous rounds are tracking

| round | what it said | outcome so far |
|---|---|---|
| **2026-07-28** (anchor 3 200 @ 07-25) | cases `any_substantial_change` 0.38/0.53/0.61/0.66; `peak_decline` capped ≤ 0.22; flagged *"a plateau or apparent decline reported for the week ending 2026-08-02 should be presumed a harmonisation rebound until confirmed by a second week"* | **Vindicated on both counts.** The week ending 2 August did report an apparent collapse (raw ×0.64) that was ~50 % harmonisation artifact; and the "second week" has now arrived and did **not** confirm a decline — the R7 has been flat at 518–539 since 2 August. Its refusal to push `peak_decline` above 0.22 looks well calibrated. |
| **2026-08-04** (anchor 3 802 @ 08-02) | modal call: `plateau` at +1 (0.39) shifting to `peak_decline` at +2…+4 (0.37–0.38); cases `any_substantial_change` 0.74–0.77 | **The +1 call is right, the +2…+4 lean is not yet supported.** Its +1 horizon (week ending 9 August) is right-truncated here, but through 7 August the weekly ratio is 539/544 = 0.99, squarely inside that round's `plateau` band (0.90–1.06) and its modal choice. Its expectation of a *sustained decline* from +2 onward is now looking optimistic: Ituri positivity stopped falling, Ituri occupancy rose to 69.2 %, deaths turned back up, and Rt is still 1.14. Its `reacceleration` attribution was also mis-aimed — it named North Kivu as the upside risk, and North Kivu has since rolled over while Haut-Uélé took its place. |

---

## 10. What changed since the 2026-08-04 round, and why

| | 2026-08-04 round | 2026-08-11 round | reason |
|---|---|---|---|
| countries assessed | DRC only (40 rows) | **DRC only (40 rows)** | Uganda closed 28 July; WHO now records the full 42 days elapsed |
| anchor | 3 802 / 1 707 @ 2026-08-02 (a Sunday) | **4 209 / 1 916 @ 2026-08-07** (a Friday) | refreshed data; four defective CSV rows reconciled against INSP N°083/084/085 (§1.1) |
| data defect | none material | **four bad tail rows**: 08-05 blank, 08-06 a parser artifact, 08-07 missing, 08-08 mis-dated | new; documented and repaired before analysis |
| reference regime | established ×1.14/week **growth** | **the current plateau** | the growth regime ended: Chow break 25 July, Rt 1.61 → 1.14, R7 flat for ten days |
| case read | plateaued at the peak, incipient turn not yet confirmed | **peaked ~25–28 July, now plateaued; the turn did *not* deepen** | R7 518–539 for ten days; Ituri positivity flat, not halving; occupancy rising |
| death read | plateaued and turning, partly a swab artifact | **plateaued, with a V-shaped rebound that is lag + throughput noise** | R7 303 → 241 → 287 in eleven days |
| decomposition | Ituri −12 %/wk vs rest +32 %/wk | **Ituri −3.4 %/wk, North Kivu −13.1 %/wk, Haut-Uélé+Tshopo +62.7 %/wk** | both signs flipped; North Kivu peaked in week S31, Haut-Uélé took over |
| model | two components | **three components** | the accelerating component is now small and separable |
| cases `any_substantial_change` | 0.74 / 0.77 / 0.74 / 0.75 | **0.43 / 0.55 / 0.62 / 0.66** | mostly the convention change (§2.1); the substantive message is that the modal outcome is now *persistence of the plateau*, not a change |
| dominant regime | `plateau` at +1, `peak_decline` ≈ 0.37–0.38 at +2…+4 | **`continued_trend` (= the plateau persists) at +1/+2; `peak_decline` narrowly ahead of `reacceleration` at +3/+4** | the decline the prior round extrapolated has not materialised |
| dominant upside risk | North Kivu | **Haut-Uélé (+ Bafwasende/Tshopo)** | North Kivu rolled over; Haut-Uélé doubled with no CTE, 50 % contact follow-up, 26 % PoE |
| dominant artifact risk | a backlog **dump inflating** the comparison week | **under-reporting deflating the current week** (Ituri alerts 49 %, Tshopo dark, Haut-Uélé no alert table) | reporting completeness deteriorated in the epicentre while no dump occurred |
| flagged artifact | *"a headline 'cases halved' for the week ending 2026-08-02 is a harmonisation rebound"* | **"a headline 'the DRC outbreak is declining' is premature: the curve is flat, Rt is still 1.14, and the current week is more likely under- than over-counted"** | — |

---

## 11. Self-check

* At every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✔ and `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) ✔ — verified programmatically in `write_csv()` (**SELF-CHECK PASS**).
* All probabilities strictly interior to (0, 1) — no 0.00 or 1.00 anywhere ✔ (minimum 0.10, maximum 0.66).
* Death `any_substantial_change` ≤ case value at the same horizon ✔ (0.38/0.47/0.54/0.59 vs 0.43/0.55/0.62/0.66), and additionally `peak_decline` and `reacceleration` for deaths ≤ their case counterparts at every horizon ✔ — enforced in the script's self-check.
* Each regime is an endpoint comparison versus the anchor trajectory; **no monotonicity imposed** across +1…+4 — the probabilities happen to trend in the same direction here because the plateau's survival probability genuinely decays with time, but nothing forces it, and `plateau` for deaths is deliberately non-monotone (0.13/0.15/0.17/0.17) ✔.
* 40 rows for the one assessed country; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, identical to `2026-08-04_full.csv` ✔.
* Every outbreak figure quoted traces to `data/processed/*` or `data/*-summaries/*` in this repository; every method parameter cites a web source with a URL and an access date ✔.
* Nothing committed to git; only `forecasts/turning_points/2026-08-11_full.csv`, `reasoning/2026-08-11_turning-point-forecast-full.md` and `scripts/forecast_turning_points_2026-08-11.py` written ✔.
