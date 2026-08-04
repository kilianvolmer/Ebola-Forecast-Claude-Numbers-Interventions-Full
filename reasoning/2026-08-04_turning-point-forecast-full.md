# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) outbreak

**forecast_date:** 2026-08-04 (Tuesday, from run context)
**Output CSV:** `forecasts/turning_points/2026-08-04_full.csv` — 40 rows = **1 country** × 2 metrics × 5 events × 4 horizons
**Prior round:** `forecasts/turning_points/2026-07-28_full.csv`, `reasoning/2026-07-28_turning-point-forecast-full.md` (used as a prior, not copied; §10 records what changed and why)
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes (a regime classification), **not** case/death counts, spillover risk, or under-ascertainment.

---

## 1. Sources

### In-repo (every outbreak figure below traces here — no web figures for the current outbreak, no remembered numbers)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries / suspected, daily | 2026-05-14 → **2026-08-02** (73 rows; missing 05-15, 05-16, 06-12, 06-26, 06-28, 07-16, **07-28, 07-29**) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row | anchor 2026-08-02 = INSP SitRep **N°080**, `https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`; upstream mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | daily new + cumulative confirmed cases | 2026-05-15 → 2026-07-28 (66 rows; **0 new cases on every day since 2026-06-21**) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `_metadata.json` | snapshot: 20 confirmed cases, 2 deaths, 18 recoveries, 0 contacts under follow-up, 821/831 contacts completed 21-day follow-up, 2 482 persons tested | dashboard as-of **2026-07-28** |
| `data/context-summaries/context_summary.json` | 172 entries; the **63** with a report ≥ 2026-07-28 used (INSP daily SitReps to 2026-08-02, Africa CDC briefs to 2026-08-01, AfroWHO weekly external sitrep 11 with data as of 2026-07-26) | — |
| `data/spread-summaries/spread_summary.json` | 64 entries; country/province/health-zone status, last-confirmed-case dates, **per-day national and provincial 24-h notified counts** | to 2026-08-03 |
| `data/npi-summaries/npi_summary.json` | 136 entries; surveillance, IPC, safe burial, PoE/PoC, contact tracing, risk communication | to 2026-08-03 |
| `data/pharma-summaries/pharma_summary.json` | 52 entries; bed capacity, PARTNERS and EBO-PEP trials, free-care scheme, supply pipeline | to 2026-08-03 |
| `data/*/screened_reports.json` | source inventory and screening dates (newest: INSP `2026-08-02_INSP_report.pdf` screened 2026-08-04; AfricaCDC `2026-08-01_bundibugyo_sitrep.pdf` screened 2026-08-04; AfroWHO `2026-07-26_afro_who_reports.pdf`) | — |

**Reporting week-ending = Sunday**, verified against the AfroWHO weekly bulletin dates in `context-summaries`/`screened_reports.json` (2026-07-12, 2026-07-19, **2026-07-26** — all Sundays). The DRC anchor 2026-08-02 is itself a Sunday, so **the anchor week is complete and there is no right-truncation this round** (unlike the 2026-07-28 round, whose anchor fell mid-week).

### Web (methods and parameters only — no current-outbreak figures)

* **Cori et al. (2013) instantaneous-Rt framework / EpiEstim** — [mrc-ide.github.io/EpiEstim](http://mrc-ide.github.io/EpiEstim/); [Thompson et al., *Epidemics*, improved inference of time-varying reproduction numbers](https://www.sciencedirect.com/science/article/pii/S1755436519300350). Accessed 2026-08-04.
* **Ebola generation interval, mean 15.3 d, SD 9.3 d** (WHO Ebola Response Team, *NEJM* 2014 — the serial-interval estimate that is also used as the mean generation time) — [nejm.org/doi/full/10.1056/NEJMoa1411100](https://www.nejm.org/doi/full/10.1056/NEJMoa1411100). Used for the Rt proxy and the r→R conversion (the task's ~14-day generation-time instruction is respected by also reporting `R = exp(r·14)`).
* **Wallinga & Lipsitch (2007) r→R for a gamma generation interval**, `R = (1 + r/b)^a` with `a = (15.3/9.3)² = 2.707`, `b = a/15.3 = 0.1770` — [semanticscholar.org/paper/7e19baac…](https://www.semanticscholar.org/paper/How-generation-intervals-shape-the-relationship-and-Wallinga-Lipsitch/7e19baac5a52be2da6ac1bbbcd958e00136c0f4f).
* **Change-point detection lag** — iterative sequential regression and GAM second derivatives detect growth-rate change points *"3–5 weeks after they occurred"* (ISR fixed change points a median 24 days after the change; GAMs a median 21 days in large regions, 30 days in small ones): [PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/). This is the single most important calibration input this round — it says one week of sub-unity growth is *not yet* a confirmed break.
* **EVD epidemic-curve base rates** — the 2018–20 Kivu epidemic ran ~22 months with **three waves**, a secondary surge from 24 September 2018 attributed to armed conflict degrading contact tracing and vaccination, and a resurgence of three confirmed cases in mid-April 2020 **after 52 days with no case**: [Kivu Ebola epidemic](https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic), [individual-level analysis of the 2018–20 DRC outbreak](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/). Used only as a prior on how often an EVD curve that appears to turn subsequently rebounds.

### Analysis scripts (scratchpad, not committed)

`analyse.py` (weekly aggregation with harmonisation adjustment, 7-day trailing sums, log-linear r, doubling time, discretised-gamma Cori Rt, Chow-type change-point scan, noise test), `sim3.py` (two-component Monte-Carlo regime classifier, 500 000 draws), `tp_write_csv.py` (CSV emission + programmatic self-check). Scratchpad root:
`/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Interventions-Full/420c9e0f-865f-59c0-bbce-86cc0493acf2/scratchpad/`

The Rt implementation was validated before use: the discretised generation-interval pmf reproduces mean 15.26 d / SD 9.16 d, and on a synthetic pure-exponential series with weekly ratio 1.23 the Cori estimator returns **1.519** against the analytic Wallinga–Lipsitch value **1.520**.

---

## 2. Framing

### Countries included

* **DR Congo** — status `active`; last confirmed case **2026-08-02**; **51 of 140 health zones** affected across five provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu), a twelfth North Kivu zone (Lubero) newly affected on 2 August; INSP concludes in every report from 30 July to 2 August that the epidemic *remains in a phase of sustained transmission with a high level of viral circulation*.

### Countries excluded (and why)

* **Uganda — EXCLUDED this round: the outbreak is now formally closed.** Africa CDC's executive situation brief No. 71 (reporting date 2026-07-27, published 2026-07-28) records that **Uganda's Ministry of Health declared the outbreak over on 2026-07-28**, and briefs No. 74, No. 75 and No. 76 (reporting dates 30 and 31 July, 1 August) each repeat the declaration and state that Uganda's figures — 20 confirmed cases, 2 deaths (CFR 10.0 %), 18 recoveries, one affected district — are retained *only as historical cumulative totals for continental reporting*, with no patient in isolation and no contact under follow-up. Africa CDC states this leaves **the DRC as the only country with an ongoing outbreak**. The task's inclusion rule is "active/ongoing transmission (**not formally closed**)", so Uganda no longer qualifies; last confirmed case remains 2026-06-21 (WHO; Africa CDC says "no new confirmed case since 22 June"—WHO is the more authoritative date and is the one retained). Any future Ugandan case would be a **re-introduction**, i.e. a spillover event, which this forecast explicitly does not cover. *In the 2026-07-28 round Uganda was `silent`-but-not-closed and therefore was assessed; that is the substantive change in scope.*
* **France** — one imported case (ALIMA intensive-care physician returning from Bunia, notified 2026-06-24, isolated on arrival at Charles de Gaulle), no local transmission; recorded `silent`. Excluded as a single imported case.
* **Germany** — one medevac case (US humanitarian logistics worker infected in Bunia, evacuated to Frankfurt University Hospital, in WHO's report with data as of 2026-07-12), no local transmission, not in WHO's country summary table. Excluded as a single imported case.
* Inside the DRC, **South Kivu** (Miti-Murhesa at 52–53 days without a case) and **Tshopo** (no new confirmed case since 29 July) are quiescent but do not change country inclusion.

### Anchor

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | source |
|---|---|---|---|---|
| DRC | **2026-08-02** | **3 802** | **1 707** (crude CFR 44.9 %) | INSP SitRep N°080, 02-08-2026, via `DRC_numerical_data_daily.csv` |

### Horizons

Next four Sunday week-endings on/after 2026-08-04:

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-08-09 | 7 |
| +2 | 2026-08-16 | 14 |
| +3 | 2026-08-23 | 21 |
| +4 | 2026-08-30 | 28 |

Each horizon is a **point-in-time snapshot** — the regime in the week ending `horizon_date` versus the anchor trajectory — so probabilities are *not* forced monotone across +1…+4.

### Regime thresholds actually used

Bands on the horizon-week ratio `R_h` = (new in the week ending `h`) ÷ (new in the preceding week):

| regime | criterion |
|---|---|
| `peak_decline` | `R_h < 0.90` — a peak has been passed and a sustained decline is in place |
| `plateau` | `0.90 ≤ R_h < 1.06` — incidence has levelled off |
| `continued_trend` | `1.06 ≤ R_h ≤ 1.32` — the statistically established growth regime persists |
| `reacceleration` | `R_h > 1.32` — growth rises markedly above that regime |

**Why the reference regime is growth, not the plateau just observed** — this is the judgement call that drives the whole forecast, so it is stated explicitly. The last four weekly log-ratios average **+0.132/week for cases (×1.14) and +0.138/week for deaths (×1.15)**, and the 21- and 28-day log-linear fits still give r = +0.028 to +0.034/day (Rt 1.48–1.62). Against that, only the single most recent week is sub-unity and the 7-day trailing sum has been falling for five days. The change-point literature is unambiguous that a break of this age is not yet detectable (3–5 weeks; [PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/)), and my own Chow-type scan confirms it: the recent downturn is already the strongest break in the **death** series (2026-07-27, F = 46.3, r +0.031 → −0.041/day) but is **not yet** the best break in the case series. I therefore keep the established ×1.14/week growth regime as the `continued_trend` reference — which has the consequence, stated plainly, that **the anchor week itself (R = 0.96) already classifies as `plateau`**. The forecast is thus mostly answering *does the levelling hold, deepen into a sustained decline, or revert to growth?* — and `any_substantial_change` is correspondingly high at every horizon. This also keeps the band definitions comparable with the 2026-07-28 round, where `R_now ≈ 1.25`.

---

## 3. Confounder assessment

### 3.1 The 22 July harmonisation — now decomposed exactly

INSP integrated the harmonised Ituri and North Kivu provincial databases on **2026-07-22**, raising cumulative confirmed cases **2 536 → 2 905 (+369)** and confirmed deaths **1 033 → 1 269 (+236)** in one day, footnoting that *the large increases result mainly from the integration of the harmonised provincial databases and do not reflect the notifications of the previous 24 hours alone*.

This round the repo gives the **notified 24-h counts for the same day directly**: `spread_summary.json` (DRC country record) reports *"97 new cases and 62 deaths on 22 July (2,905 and 1,269 …)"*. So the harmonisation excess is exactly

* cases: 369 − 97 = **+272**
* deaths: 236 − 62 = **+174**

(The 2026-07-28 round had to *infer* the case figure from Ituri's 73 confirmations and assumed 85, giving 284 — a 4 % error, now corrected.) Health-zone reallocations behind it: Mongbwalu 364→482, Nizi 224→308→350, Mangala 61→86, Lita 79→101, Tchomia 23→39, Damas 7→13, while Bunia, Ariwara, Boga and Mambasa were revised *down*.

### 3.2 Two further retrospective adjustments inside the anchor week

* **2026-07-27** — a further harmonisation of North Kivu deaths by health zone added **+11 deaths** (the province's CFR jumped 65.0 % → 68.6 % on that revision alone).
* **2026-08-02** — North Kivu retained 414 cases / 285 deaths against a simple carry-forward of 418 / 271, from retrospective reclassifications at Katwa (+6 cases, +14 deaths) and Butembo (−1 case, +2 deaths); *"the cumulative death count advanced by 23 units although only 14 confirmed deaths were recorded in the 24 hours … the remaining nine being earlier deaths attached retrospectively."* Haut-Uélé's cumulative deaths were raised retrospectively 30 → 34. Net: **deaths +13 retrospective, cases −4** (narrative 58 new confirmations vs cumulative +54).

**Adjustment table applied to the daily/weekly series** (`analyse.py`):

| date | excess cases | excess deaths | flagged in |
|---|---|---|---|
| 2026-07-22 | +272 | +174 | INSP SitRep N°069 footnote |
| 2026-07-27 | 0 | +11 | INSP SitRep N°074 |
| 2026-08-02 | −4 | +13 | INSP SitRep N°080 |

### 3.3 Other confounders weighed

* **Harmonisation rebound (the dominant risk at +1).** A backlog dump both inflates its own week *and* can deflate the following week, because notifications that would have trickled through the normal pipeline are already counted. Some of the +272 cases swept in on 22 July plausibly belong to the week 27 July–2 August. This is modelled as a 35 % chance that the anchor week was depressed by ~6 %, with a compensating uplift at +1.
* **Reporting deterioration, which mimics a turn.** Ituri IPC reporting fell to **8–10 of 29 health zones (27–34 %)**; Kambala, Logo and Damas *"still had no contact listed at all although they count cumulative cases"*, and Mahagi and Boga were at 0 % follow-up; North Kivu's alert reporting covered only **25 of 34 zones (73.5 %)** and its IPC reporting 6 of 11; North Kivu's bed capacity had not been reported for **seven consecutive cycles**; Haut-Uélé presented **no alert-management slide at all on 1 and 2 August** and froze contact follow-up at 66.7 % for three days; **Tshopo transmitted no deck at all for 2 August**. Any of these returning to the table produces a step up.
* **Further harmonisation still pending.** Tshopo's fifth affected zone (Wanie-Rukula, case confirmed 29 July) is still excluded from the cumulative counts pending harmonisation; Tshopo's incident-management meeting of 1 August set a **3 August deadline** to reconcile divergent surveillance and laboratory data; INSP says the Ituri frontline-personnel regression (142 → 140) *"breaches the non-regression rule and calls for arbitration"*. I carry an **8 %/week** hazard of another material backlog dump.
* **Deaths are partly a detection process.** 56–61 % of Ituri's confirmed deaths are community deaths found by post-mortem swabbing, and swabbing is throughput-limited: Ituri did **42 swabs against 96 death alerts** (30–31 July), **34 against 71** (1 August) and **60 against 99** (2 August), with 9 burial refusals persisting on 2 August (Nia-Nia 5, Mandima 2, Bunia 1, Nyankunde 1) and 54 of 96, 48 of 71 and 81 of 99 alerts converted to safe burials. Death alerts are **not** falling — they rose to 99 on 2 August — so part of the confirmed-death dip is swab capacity, not transmission. This is the reason the death probabilities are shaded toward `continued_trend` at short horizons.
* **Testing / positivity — the one indicator largely immune to the cumulative-database pipeline, and it points the other way (see §4).**
* **No BDBV countermeasure.** There is still **no licensed vaccine or therapeutic for Bundibugyo virus**; rVSV-ZEBOV does not cover it. The only pharmaceutical levers are trials — WHO's **PARTNERS** (MBP134 + remdesivir, began 2 July) and ALIMA's **EBO-PEP** (obeldesivir post-exposure prophylaxis, began 14 July) — with a **cumulative 22 participants** followed as of 1 August (19 on product or placebo, 3 on remdesivir). Epidemiologically negligible. Any turn must come entirely from case finding, isolation, IPC and safe burial.

### 3.4 Raw vs adjusted — the size of the artifact

| week ending | cases raw | cases adjusted | deaths raw | deaths adjusted |
|---|---|---|---|---|
| 2026-07-19 | 460 | 460 | 248 | 248 |
| 2026-07-26 | **839** | **567** | **470** | **296** |
| 2026-08-02 | 540 | 544 | 270 | 246 |

Anyone reading the **raw** series sees 839 → 540 (**×0.64**, an apparent collapse) and 470 → 270 (×0.57). The **adjusted** series shows 567 → 544 (×0.96) and 296 → 246 (×0.83). **The raw series overstates the turn by roughly 50 %.** Flagged: a headline "cases halved" for the week ending 2026-08-02 is a harmonisation rebound, not a halving of transmission.

---

## 4. DRC — growth read (harmonisation-adjusted)

### 4.1 Weekly new confirmed cases and deaths, Sunday-ending

| week ending | cases (adj) | WoW ratio | log-ratio | deaths (adj) | WoW ratio | log-ratio |
|---|---|---|---|---|---|---|
| 2026-05-31 | 216 | — | — | 38 | — | — |
| 2026-06-07 | 229 | 1.060 | +0.058 | 53 | 1.395 | +0.333 |
| 2026-06-14 | 258 | 1.127 | +0.119 | 91 | 1.717 | +0.541 |
| 2026-06-21 | 240 | 0.930 | −0.072 | 75 | 0.824 | −0.193 |
| 2026-06-28 | 255.5 | 1.065 | +0.063 | 112.5 | 1.500 | +0.405 |
| 2026-07-05 | 320.5 | 1.254 | +0.227 | 141.5 | 1.258 | +0.229 |
| 2026-07-12 | 339 | 1.058 | +0.056 | 198 | 1.399 | +0.336 |
| 2026-07-19 | 460 | 1.357 | +0.305 | 248 | 1.253 | +0.225 |
| 2026-07-26 | 567 | 1.233 | +0.209 | 296 | 1.194 | +0.177 |
| **2026-08-02** | **544** | **0.959** | **−0.041** | **246** | **0.831** | **−0.185** |

**This is the first sub-unity weekly ratio for cases since the week ending 21 June, and only the second in the outbreak.** Trend of the weekly log-ratio itself: **−0.034/week (se 0.029) for cases** and **−0.118/week (se 0.052) for deaths** — i.e. the epidemic has been *decelerating*, the reverse of the +0.031/week acceleration read at the 2026-07-28 round.

### 4.2 Daily notified national confirmations — the turn is visible inside the week

50 (20 Jul), 63, **97** (22 Jul, dump day), 68, 102, 125, 62 (26 Jul) | **98** (27 Jul), ~86, ~86, 73 (30 Jul), 69, 74, **58** (2 Aug).
*(28–29 July are absent from the daily CSV; the 30 July cumulative row covers three days, +245, of which 73 is 30 July's own notification, leaving ~86/day.)*

7-day trailing sums (day-of-week free) — **cases peaked on 2026-07-28/30 and have fallen since**:

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-07-24 | 536 | 287 |
| 2026-07-26 | 567 | 296 |
| **2026-07-27** | 615 | **303 (death peak)** |
| **2026-07-28** | **634 (case peak)** | 302 |
| 2026-07-30 | 632 | 267 |
| 2026-07-31 | 599 | 256 |
| 2026-08-01 | 548 | 241 |
| 2026-08-02 | 544 | 246 |

Cases −14 % from peak in five days; deaths −19 % from peak in six days.

### 4.3 Growth rate, doubling time, Rt

Log-linear fits on the **7-day trailing sum** (day-of-week free), windows ending 2026-08-02:

| window | r_cases /day | se | doubling | R (gamma GI) | R (exp, T=14) | r_deaths /day | se | R (gamma GI) |
|---|---|---|---|---|---|---|---|---|
| 7 d | **−0.0247** | 0.0075 | −28 d (halving) | **0.67** | 0.71 | **−0.0409** | 0.0052 | **0.49** |
| 10 d | +0.0001 | 0.0074 | — | 1.00 | 1.00 | −0.0251 | 0.0051 | 0.66 |
| 14 d | +0.0177 | 0.0054 | 39 d | 1.29 | 1.28 | −0.0012 | 0.0061 | 0.98 |
| 21 d | +0.0344 | 0.0037 | 20 d | 1.62 | 1.62 | +0.0174 | 0.0040 | 1.29 |
| 28 d | +0.0276 | 0.0025 | 25 d | 1.48 | 1.47 | +0.0206 | 0.0024 | 1.35 |

*(The same fits on raw daily incidence are day-of-week contaminated — e.g. r_cases(7 d) = −0.069 — and are reported in `analyse.py` only for contrast. Standard errors ignore the autocorrelation induced by the trailing sum and are indicative only.)*

Cori-style instantaneous Rt (7-day sliding window, discretised gamma GI mean 15.3 d / SD 9.3 d), on the 7-day-smoothed adjusted series:

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-06-21 | 1.19 | 1.86 |
| 2026-07-05 | 1.20 | 1.82 |
| 2026-07-12 | 1.31 | 1.72 |
| 2026-07-19 | 1.25 | 1.55 |
| 2026-07-22 | 1.42 | 1.57 |
| 2026-07-26 | 1.55 | 1.58 |
| **2026-07-29** | **1.60 (peak)** | 1.54 |
| **2026-08-02** | **1.46** | **1.26** |

**Read — cases: plateaued at the peak, with an incipient turn that is not yet confirmed.** Weekly incidence is flat (×0.96); the 7-day trailing sum peaked on 28–30 July and is 14 % off that peak; Rt has turned down from 1.60 to 1.46 but is **still above 1**, and the 21–28-day windows still read r ≈ +0.028–0.034/day (Rt 1.48–1.62). Formally, the observed weekly log-ratio of −0.041 sits **z = −1.34 (one-sided p ≈ 0.09)** below the mean of the eight preceding post-establishment weeks (+0.121, sd 0.121) — suggestive of a break, short of proof.

**Read — deaths: plateaued and turning, but the turn is substantially a detection artifact.** Weekly ×0.83; R7 peaked 27 July and is 19 % off it; Rt 1.58 → 1.26; the Chow scan puts the strongest recent break at **2026-07-27 (F = 46.3, r +0.031 → −0.041/day)** and the weekly ratio is **z = −2.05 (p ≈ 0.02)** below the preceding eight-week mean. But (i) the comparison week contained a genuine 62-death notification spike on 22 July, so the outlier-robust daily comparison is 39.0/day → 35.1/day (**−10 %**, not −17 %); (ii) daily notified deaths *inside* the anchor week were flat-to-rising (39, ~33, ~33, ~33, 34, 36, 37), exactly as the 1–3-week case-to-death lag predicts given that cases were still growing until 28–30 July; and (iii) swab throughput fell in the 30 July–1 August window while death alerts rose to 99. So the death curve is best read as **plateaued, with genuine decline not yet established**.

### 4.4 The decisive decomposition: two sub-epidemics moving in opposite directions

The national plateau is a sum, not a single trend.

| component | week to 07-26 | week to 08-02 | ratio | direction |
|---|---|---|---|---|
| **Ituri** (74–80 % of confirmations) | ~460 | ~403 | **0.88** | decelerating |
| **rest** (North Kivu + Haut-Uélé + Tshopo) | ~107 | ~141 | **1.32** | accelerating |
| national | 567 | 544 | 0.96 | plateau |

*(Ituri derived from its published daily confirmations — 42, 46, 73, 51, 87, 115 on 20–25 July; 87 on 27 July; 52, 53, 49, 39 on 30 July–2 August — and its published share of each day's national confirmations: 73.0 %, 75.3 %, 75.0 %, 85.3 %, 92.0 % over 21–25 July; 88.8 % on 27 July; 71.2 %, 76.8 %, 66.2 %, 67.2 % over 30 July–2 August.)*

**Why I judge the Ituri deceleration real, not an ascertainment artifact.** Ituri's **apparent test positivity roughly halved** — 33.0 % (22 Jul) → 36.3 % (26 Jul), with 51.3 % on 25 Jul, down to **25.7 % (30 Jul), 27.1 % (31 Jul), 23.1 % (1 Aug), 25.2 % (2 Aug)** — while sample volumes in the collection network held up or rose (**221–224/day** on 22–25 July vs **241, 238, 290, 210** on 30 July–2 August). Falling positivity on stable-to-larger denominators is the classic signature of a genuine drop in transmission intensity; if the fall in confirmations were merely missed testing, positivity would have risen. Corroborating: Ituri bed occupancy **63.9 % (31 Jul) → 58.0 % → 57.0 %** on a constant 821 beds; the national contacts-under-follow-up base has stopped ballooning (11 739 → 15 440 in six days in mid-July; now 17 588 → 17 863 → 18 508 → 17 472 → **18 276**, essentially flat); Mongbwalu, the index focus, is generating almost no new confirmations after ~17 weeks of transmission.

**Why North Kivu is the main upside risk.** New confirmations 11 (27 Jul) → 15 → 12 → **22** → **18**, taking the province past 400 cumulative cases and to a **twelfth affected zone of 34** (Lubero, first case 2 August — a death; plus Vuhovi re-introduced 52 days after its previous episode closed); it supplied **31.0 % of the day's national confirmations** on 2 August against 11.2 % on 27 July; its alert flow **more than doubled in a day (571 → 731)**. Its fundamentals are the worst in the country: CFR **68.8 %** against Ituri's 41.7 % — a 27-point gap INSP reads as *"very late detection"* — with **209 of 285 cumulative confirmed deaths occurring in the community** and 48 % of the day's validated suspects being community deaths; occupancy **131.9 %** on 141 beds (capacity unreported for seven cycles), only **2 of 11 treatment centres and 0 of 36 transit centres built to standard**, **5 of 30 ambulances functional and none of 20 hearses**, no health zone free of IPC stockouts, and community actors raising only **278 of 450 expected alerts (61.7 %)**. A province detecting most of its cases at death has a large unseen denominator, so its measured incidence can keep rising for weeks.

### 4.5 Balance of forces

**Pushing toward plateau / sustained decline (downward)**

* Ituri positivity halved on stable-to-larger sample volumes (§4.4) — the strongest single signal.
* Ituri occupancy 63.9 % → 57.0 %; national isolation load 760 (31 Jul) → 690 (1 Aug) → 707 (2 Aug) against 1 050 beds; national occupancy 72.4 % → 65.7 %.
* Alert-investigation rate recovering: 80.1 % (27 Jul) → 84.1 % → 78.7 % → **87.2 %** → **92.0 %** (2 Aug), with North Kivu investigating 728 of 731 alerts (99.6 %) despite its surge.
* Contact follow-up off its trough: 75.3 % (30 Jul) → 78.0 % → **80.1 %** → 79.2 %, with Ituri reaching 83.4 % and then 82.1 %.
* IPC rings fully executed in Ituri: all 25, 27 and then **53 rings** opened around cases decontaminated with verified proof (100 %), all facilities that hosted a confirmed case decontaminated within 48 h.
* Ituri safe burials recovered to **81 of 99 alerts (82 %)** with 60 swabs on 2 August; three ECUMER teams started at Lita, two teams trained at Tchomia and two at Mangala.
* Recorded community resistance in Ituri collapsed from **14 unresolved instances** (30–31 July, all Bunia) to **1** (1 and 2 August).
* Capacity still being added: Isiro CTE started service (2 Aug), Rwankole CTE in finishing works with providers in training, Nia-Nia extension tents, six RadiOne machines received for Wamba/Boma Mangbetu/Rungu, a large-capacity CTE site prepared at Kisangani with MSF/IMA.
* Susceptible depletion and response saturation in the oldest foci (Mongbwalu, Bunia, Rwampara) after ~17 weeks.
* Two DRC provinces are now quiescent: Miti-Murhesa (South Kivu) at 52–53 days without a case, Tshopo with no confirmed case since 29 July.

**Pushing toward continued growth / re-acceleration (upward)**

* **North Kivu's acceleration and late detection** (§4.4) — the single largest upside force.
* **No licensed BDBV vaccine or therapeutic**; PARTNERS + EBO-PEP have 22 cumulative participants. The tool that bent the 2018–20 North Kivu curve is unavailable, which removes the mechanism most capable of producing a *rapid* peak-and-decline.
* Community-death share of validated suspects **rose sharply to 44.7 % on 2 August** (123 of 275) from 31–34 % the previous week — late detection worsening, not improving.
* **Ituri household decontamination within 48 h collapsed to 34.6–39.1 %** (27 of 69, 34 of 98, 53 of 136 households) from 97 % on 25 July, with IPC reporting covering only 8–10 of 29 zones.
* **The Bunia/Rwampara provider strike over non-payment is still INSP's second-ranked challenge on 2 August**, unresolved for more than two weeks; "insufficient financial resources" also remains ranked, with the Ituri free-care scheme costed at US$ 2.21–3.98 m/month and the directive prohibiting payment in targeted facilities still unrealised.
* **Insecurity is INSP's first-ranked challenge**: burial teams targeted (Muchanga bridge attack; activities paralysed at Nyankunde, where all 52 of Ituri's community alerts of 1 August were raised), a burial team set upon at Kasitu near Beni on 29 July requiring warning shots, an ambulance ransacked in Beni on 1 August, CODECO/ADF access limits.
* Contact follow-up still **far below the 95 % threshold** with structural holes: Mangala at 43.7 % (904 contacts not seen), Fataki 51.8 %, Bunia 61.8 %, Haut-Uélé frozen at 66.7 % for three days, Kambala/Logo/Damas with **no contacts listed at all** despite cumulative cases, 152 lost to follow-up and 915 never seen in North Kivu.
* **Absconding continues**: 5 (27 Jul), 2, 1, 4, 2 escapes from Ituri structures, one in North Kivu on 31 July, an escaped case recovered at Pawa (Haut-Uélé) on 2 August. Absconding already exported the outbreak to Tshopo.
* Nosocomial amplification: 140–142 confirmed frontline providers in Ituri with 41–43 deaths (CFR 28.9–30.7 %), 11 with 3 deaths in North Kivu, and only **181 of 1 170 facilities (15 %) with a functional triage unit**.
* Extension-province blind spots: Haut-Uélé with 1 of 13 planned laboratories operational, no alert slide on 1–2 August, patient movement not balancing (45 expected vs 31 reported), threats against staff at Boma Mangbetu; Tshopo transmitting no deck at all on 2 August, with a Kisangani religious leader broadcasting denial of the outbreak's existence and a body forcibly removed from the Makiso-Kisangani morgue.
* Traveller volumes of **195 000–266 000/day** through monitored points, with Haut-Uélé activating only 10 of 33 planned points (30.3 %) and Tshopo 4 of 19 (21.1 %).
* **Historical base rate:** the 2018–20 Kivu epidemic produced **three waves**, a secondary surge from 24 September 2018 attributed to conflict degrading contact tracing, and a resurgence **after 52 days with zero cases**. Apparent EVD turns rebound often enough to keep `reacceleration` well away from zero.

---

## 5. Method: from the read to probabilities

Two-component Monte-Carlo (`sim3.py`, 500 000 draws), because the national curve is now the **sum of two opposite trends** and a single random walk cannot represent that.

```
Ituri :  a ~ N(-0.132, 0.11);  drift  mu_I = N(+0.060, 0.06) w.p. 0.12  else N(-0.030, 0.05)
rest  :  a ~ N(+0.276, 0.18);  drift  mu_O = N(-0.070, 0.08),  a capped at +0.45
weekly innovation sd: Ituri 0.12, rest 0.20;  L_h = I_h + O_h
```

* Starting levels `I0 = 403`, `O0 = 141` and starting weekly log-growths −0.132 / +0.276 are the §4.4 decomposition.
* The 12 % branch with `mu_I > 0` is the **"Ituri turn reverses"** scenario — the unresolved strike, the collapse of household decontamination to ~37 %, Nyankunde's paralysis, or the dip having been partly ascertainment.
* `mu_O` mean-reverts because a +32 %/week burst in a small focus rarely holds, and the cap reflects the laboratory ceiling in the extension provinces (North Kivu analysed 132 samples on 2 August; Haut-Uélé four).
* **Reporting artifacts applied to the reported series:** 8 %/week backlog-dump hazard (`×exp(+|N(0.30,0.18)|)`), 7 %/week non-reporting hazard (`×exp(−|N(0.18,0.10)|)`), and a one-off 35 % chance of a `×exp(+|N(0.06,0.04)|)` rebound at +1 from the 22 July dump having pre-consumed notifications.
* **Deaths** follow an AR(1) pulled toward the case log-growth lagged **1–3 weeks (uniform)**: `g_d ← 0.55·g_d + 0.45·(g_case[h−lag] + cfr) + N(0, 0.17²)`, starting from `g_d = −0.08/week` (between the −0.185 weekly ratio and the outlier-robust −0.10, tempered by the lag argument that deaths should still be flat), with a decaying CFR-drift offset (+0.030, ×0.80/week — the crude CFR is still creeping up, 43.9 % on 25 July → 44.9 % on 2 August), a 7 %/week death-backfill hazard and an 8 %/week swab/burial-throughput shortfall hazard.

Median simulated reported weekly confirmed cases: **534 (+1), 511 (+2), 508 (+3), 506 (+4)**, 10–90 % band 434–663 at +1 widening to 167–1 144 at +4 — a plateau with a slight downward tilt and heavy two-sided tails.

Raw simulator output:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases: continued / plateau / peak_decline / reaccel | .259 / .398 / .290 / .052 | .231 / .297 / .409 / .064 | .290 / .224 / .385 / .101 | .252 / .187 / .396 / .165 |
| deaths: continued / plateau / peak_decline / reaccel | .381 / .307 / .183 / .128 | .359 / .243 / .179 / .219 | .327 / .235 / .220 / .218 | .294 / .243 / .288 / .175 |

### Judgement adjustments applied

1. **`reacceleration` for cases raised at +1** (0.05 → 0.08). The simulator under-weights pure reporting steps: Tshopo's 3 August data-harmonisation deadline, Wanie-Rukula still outside the cumulative counts, the Ituri non-regression arbitration, and North Kivu's doubled alert flow can each produce a step within one week.
2. **`peak_decline` for cases shaded down at +1** (0.290 → 0.27) because the anchor week may itself have been depressed by the dump rebound, so a further ≥10 % fall is slightly less likely than the simulator implies.
3. **`continued_trend` for cases smoothed at +2/+3** (0.231/0.290 → 0.23/0.26); the +3 spike was an artifact of the positive-`mu_I` branch compounding.
4. **Deaths' `reacceleration` capped at the corresponding case value** (0.08 / 0.09 / 0.13 / 0.17) even though the simulator wanted 0.13–0.22, driven by death-specific retrospective backfill (three separate death harmonisations landed inside the anchor week). The task's coherence rule — a death regime change no more probable than the corresponding case change at the same horizon — binds here, and the excess mass was moved to `continued_trend`. **This is a genuine suppression of a real risk and is flagged as such: watch for a death-only step from backfill.**
5. **Deaths shaded toward `continued_trend` at short horizons** and `peak_decline` built up gradually (0.21 → 0.35), respecting the 1–3-week lag: cases were still growing until 28–30 July, so death incidence should not yet be in established decline.

---

## 6. Final probabilities — DRC (anchor 3 802 cases / 1 707 deaths, 2026-08-02)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-09 | cases | 0.26 | **0.74** | 0.39 | 0.27 | 0.08 |
| +2 | 2026-08-16 | cases | 0.23 | **0.77** | 0.30 | 0.38 | 0.09 |
| +3 | 2026-08-23 | cases | 0.26 | **0.74** | 0.24 | 0.37 | 0.13 |
| +4 | 2026-08-30 | cases | 0.25 | **0.75** | 0.20 | 0.38 | 0.17 |
| +1 | 2026-08-09 | deaths | 0.42 | **0.58** | 0.29 | 0.21 | 0.08 |
| +2 | 2026-08-16 | deaths | 0.38 | **0.62** | 0.26 | 0.27 | 0.09 |
| +3 | 2026-08-23 | deaths | 0.34 | **0.66** | 0.22 | 0.31 | 0.13 |
| +4 | 2026-08-30 | deaths | 0.30 | **0.70** | 0.18 | 0.35 | 0.17 |

`continued_trend` here means *the established ×1.14/week growth regime reasserts itself*; it is the minority branch. The modal reading is **plateau at +1 shifting to sustained decline at +2…+4**, with a rising `reacceleration` tail driven mainly by North Kivu and by reporting steps.

---

## 7. Leading indicators to watch

1. **Ituri apparent positivity** — 33.0 % (22 Jul) → 51.3 % (25 Jul) → **23.1–27.1 % (30 Jul–2 Aug)**. Two further weeks below ~25 % on stable or larger sample volumes would confirm `peak_decline`; a return above ~35 % would kill it. This is the highest-signal, lowest-artifact indicator available.
2. **North Kivu's share of national confirmations** — 11.2 % (27 Jul) → **31.0 %** (2 Aug). Above ~40 % with rising absolute counts forces `reacceleration` upward; falling back below ~20 % strengthens `peak_decline`.
3. **North Kivu's CFR gap to Ituri** (68.8 % vs 41.7 %) and its community-death share (209 of 285 cumulative). Narrowing = detection catching up; persisting = a large unseen denominator still to surface.
4. **National community-death share of validated suspects** — 31–34 % (25–27 Jul) → **44.7 %** (2 Aug). A durable fall below ~30 % means detection is getting ahead of transmission.
5. **The 7-day trailing sum of confirmed cases** (peak 634 on 28 Jul, now 544). Three more consecutive falling weeks would make the change point detectable by formal methods.
6. **Contact follow-up rate and its denominator** (79.2 % of 18 276). Crossing 90 % on a stable base is the strongest control-side signal; a fall below 70 %, or Kambala/Logo/Damas still listing zero contacts, argues for `reacceleration`.
7. **Ituri household decontamination within 48 h** — 97 % (25 Jul) → **34.6–39.1 %**. Recovery above ~70 % supports a real turn.
8. **Bed occupancy** — Ituri 57.0 %, North Kivu 131.9 %. Ituri below ~45 % is a lagging confirmation; North Kivu staying above 125 % marks unresolved pressure.
9. **Resolution of the Bunia/Rwampara provider strike** (unresolved > 2 weeks) and burial-team security at Nyankunde/Beni.
10. **New INSP harmonisation footnotes** — Tshopo's 3 August reconciliation, Wanie-Rukula's integration into the cumulative counts, the Ituri non-regression arbitration. Any of these breaks the reported series again.
11. **Haut-Uélé and Tshopo reporting completeness.** Both went partly or wholly dark on 1–2 August; their return will look like growth.

---

## 8. Key uncertainties

* **Real turn or harmonisation rebound?** The largest single uncertainty. On the raw series the week ending 2026-08-02 fell 36 %; on the harmonisation-adjusted series it fell 4 %. My probabilities are built on the adjusted series. The positivity evidence (§4.4) is what tips me toward "real in Ituri" — it is computed from same-day samples and positives and is largely independent of the cumulative-database pipeline. If positivity rebounds above 35 % next week, the whole read flips toward `continued_trend`.
* **The deaths turn is the weakest part of the read.** With 56–61 % of confirmed deaths found by post-mortem swabbing and Ituri managing 34–60 swabs against 71–99 death alerts, the confirmed-death curve moves with burial-team throughput independently of transmission — and death alerts rose to 99 on 2 August while confirmed deaths fell. Three retrospective death harmonisations landed in the anchor week (+11, +9, +4). A death-only step from further backfill is more likely than the capped 0.08–0.17 `reacceleration` figures suggest (see §5, adjustment 4).
* **North Kivu could invert the national sign.** If North Kivu holds +30 %/week from 141 cases/week while Ituri declines at only −10 %/week, the national curve re-accelerates by +3 or +4 even with the epicentre improving. The province's late detection means the visible count could rise for reasons of ascertainment as well as transmission.
* **Reporting deterioration masquerading as improvement.** Ituri IPC reporting at 27–34 % of zones, North Kivu alerts at 73.5 % of zones and bed capacity unreported for seven cycles, Haut-Uélé with no alert slide, Tshopo with no deck at all. Under-reporting today mechanically produces "growth" tomorrow.
* **Detection lag on the turn itself.** Formal change-point methods need 3–5 weeks ([PMC7616874](https://pmc.ncbi.nlm.nih.gov/articles/PMC7616874/)); my Chow scan already flags the death break (27 July, F = 46.3) but not yet the case break. I am deliberately forecasting ahead of what the statistics can confirm, which is why `continued_trend` retains 0.23–0.26 rather than being written down to a token value.
* **No BDBV countermeasure.** Absent ring vaccination, the decline must come from case finding, isolation, IPC and safe burial alone. Historical EVD declines driven only by those levers are slower and more reversal-prone than vaccine-assisted ones — the main reason `peak_decline` is capped near 0.38 rather than pushed to 0.5+ even at +4.
* **The 28–29 July gap.** Two days are absent from the daily CSV and were reconstructed as ~86 cases and ~33 deaths per day from the three-day cumulative increment. If those days were in fact very uneven, the intra-week shape (though not the weekly total) changes.
* **Interpretive dependence on the band definition.** Because `continued_trend` is referenced to the established ×1.14/week regime, the anchor week itself reads as `plateau`. Under the alternative convention — taking the one-week-old plateau as the current trend — `continued_trend` would absorb most of the current `plateau` mass and `any_substantial_change` would fall to roughly 0.35–0.45 for cases. The *ordering* of the regimes and the direction of the signal are unaffected; the headline aggregate is not. §2 states the choice explicitly for this reason.

---

## 9. Self-check

* At every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✔ and `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) ✔ — verified programmatically in `tp_write_csv.py` (**SELF-CHECK PASS**).
* All probabilities strictly interior to (0, 1) — no 0.00 or 1.00 anywhere ✔.
* Death probability ≤ case probability at the same horizon for `any_substantial_change` **and** for each of `plateau`, `peak_decline`, `reacceleration` ✔ (deaths' aggregate 0.58/0.62/0.66/0.70 vs cases' 0.74/0.77/0.74/0.75).
* Each regime is an endpoint comparison versus the anchor trajectory; **no monotonicity imposed** across +1…+4 — the case `any_substantial_change` series 0.74 / 0.77 / 0.74 / 0.75 and the `peak_decline` series 0.27 / 0.38 / 0.37 / 0.38 are deliberately non-monotone ✔.
* 40 rows for the one assessed country; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` ✔.
* Every outbreak figure quoted traces to `data/processed/*` or `data/*-summaries/*` in this repository; every method parameter cites a web source with a URL ✔.

---

## 10. What changed since the 2026-07-28 round, and why

| | 2026-07-28 round | 2026-08-04 round | reason |
|---|---|---|---|
| countries assessed | DRC + Uganda (80 rows) | **DRC only (40 rows)** | Uganda's MoH **declared the outbreak over on 2026-07-28**; the inclusion rule requires "not formally closed" |
| anchor | 3 200 / 1 405 @ 2026-07-25 (mid-week, right-truncated) | **3 802 / 1 707 @ 2026-08-02** (a Sunday; no truncation) | refreshed data |
| 22 July dump excess | inferred: +284 cases / +174 deaths | **exact: +272 / +174** | the repo now carries INSP's notified 24-h counts for 22 July (97 cases, 62 deaths) |
| case read | **accelerating**; weekly ×1.25, Rt rising 1.1 → 1.6 | **plateaued at the peak**, incipient turn; weekly ×0.96, Rt 1.60 → 1.46, 7-day sum −14 % off its 28 Jul peak | the first sub-unity week since 21 June, plus Ituri positivity halving |
| death read | steady-to-accelerating, ×1.24–1.29 | **plateaued, turning, partly a swab-throughput artifact**; weekly ×0.83, Chow break 27 Jul F = 46.3 | new data |
| structure of the model | single random walk on national weekly growth | **two components** (Ituri −12 %/wk vs rest +32 %/wk) | the national plateau is now a sum of opposite trends; a single walk cannot represent it |
| cases `any_substantial_change` | 0.38 / 0.53 / 0.61 / 0.66 | **0.74 / 0.77 / 0.74 / 0.75** | the change the prior round was forecasting has begun to appear in the data |
| dominant regime | `plateau` early, `peak_decline` growing but capped ≤ 0.22 | **`plateau` at +1, `peak_decline` ≈ 0.37–0.38 at +2…+4** | Rt has turned down and the epicentre's positivity has halved |
| `reacceleration` at +4 | 0.24 (cases) | **0.17** (cases) | the epicentre is decelerating; but the North Kivu surge keeps this well above zero, and it still rises across horizons |
| flagged artifact | *"a plateau or apparent decline reported for the week ending 2026-08-02 should be presumed a harmonisation rebound until confirmed by a second week"* | **partly vindicated**: the raw fall (×0.64) is ~50 % artifact, but the adjusted fall (×0.96) plus halved positivity indicates a real turn in Ituri | the prior's warning was correct about magnitude, too pessimistic about existence |
