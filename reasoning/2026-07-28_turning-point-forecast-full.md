# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) outbreak, DR Congo & Uganda

**forecast_date:** 2026-07-28 (Tuesday, from run context)
**Output CSV:** `forecasts/turning_points/2026-07-28_full.csv` (80 rows = 2 countries × 2 metrics × 5 events × 4 horizons)
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes (regime classification), **not** case/death counts, spillover risk, or under-ascertainment.

---

## 1. Sources

### In-repo (all outbreak figures trace here — no remembered numbers, no web figures for the current outbreak)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths / recoveries / suspected, daily | 2026-05-14 → **2026-07-25** (67 rows; missing 05-15, 05-16, 06-12, 06-26, 06-28, 07-16) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each daily row | anchor row 2026-07-25 = INSP SitRep **N°72**, `https://insp.cd/sitrep-n072-mvb_25-07-2026/`; upstream mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/` |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | daily new + cumulative confirmed cases | 2026-05-15 → **2026-07-21** (59 rows) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | snapshot: cumulative cases 20, cumulative deaths 2, recoveries 18, contacts under follow-up 0, contacts completed 21-day 821/831, persons tested 2 482 | as-of **2026-07-21** |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of date, series end | 2026-07-21 |
| `data/context-summaries/context_summary.json` | 160 entries; used the 43 with a report ≥ 2026-07-25 (INSP daily SitReps to 2026-07-26, AfroWHO weekly 2026-07-19, Africa CDC 2026-07-21) | — |
| `data/spread-summaries/spread_summary.json` | 59 entries; country/province/health-zone status and last-confirmed-case dates | to 2026-07-26 |
| `data/npi-summaries/npi_summary.json` | 126 entries; surveillance, IPC, SDB, PoE, contact tracing | to 2026-07-26 |
| `data/pharma-summaries/pharma_summary.json` | 46 entries; treatment capacity, PARTNERS & EBO-PEP trials | to 2026-07-26 |

No prior `reasoning/<date>_turning-point-forecast-full.md` exists — this is the first run of this forecaster on this repository.

### Web (methods only — no current-outbreak figures taken from the web)

* **Cori et al. (2013) instantaneous-Rt / EpiEstim framework** and the **Ebola gamma generation interval, mean 15.3 d, SD 9.3 d (WHO Ebola Response Team, NEJM 2014)**, as summarised in [RECON *Real-time outbreak analysis: Ebola as a case study, part 2*](https://www.reconlearn.org/post/real-time-response-2.html) and [Improved inference of time-varying reproduction numbers (Thompson et al., *Epidemics*)](https://www.sciencedirect.com/science/article/pii/S1755436519300350). Used for the Rt proxy and for the r→R conversion. Accessed 2026-07-28.
* **r→R conversion for a gamma generation interval** (Wallinga–Lipsitch form) `R = (1 + r/b)^a` with `a=(15.3/9.3)²=2.707`, `b=a/15.3=0.1769`; cross-checked against the naive `R=exp(r·T)` with T=14 d as specified in the task. Method reference as above; see also [Rapid drop in the reproduction number during the Ebola outbreak in DRC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4655090/).
* **Historical EVD epidemic-curve shape / time-to-peak base rates** — [Kivu Ebola epidemic (2018-08-01 → 2020-06-25, ~22 months, three waves, ~235 days to exceed 1 000 cases)](https://en.wikipedia.org/wiki/Kivu_Ebola_epidemic) and [Analysis of individual-level data from the 2018–2020 DRC outbreak](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/). Used only as a prior on how quickly a large, geographically expanding EVD outbreak turns over.

### Analysis scripts (scratchpad, not committed)

`.../scratchpad/analyse.py` (weekly aggregation + harmonisation adjustment), `.../scratchpad/rt.py` (log-linear r, doubling time, gamma-GI Rt), `.../scratchpad/cp.py` (single-break Chow-type change-point scan + weekly log-ratio trend), `.../scratchpad/sim.py` (Monte-Carlo regime classification, 200 000 draws/scenario), `.../scratchpad/write_csv.py` (CSV emission + self-check). Scratchpad root:
`/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Interventions-Full/8defb3a4-76e3-520d-aa6f-2708d09ec81f/scratchpad/`

---

## 2. Framing

**Countries included**

* **DR Congo** — status `active`; last confirmed case 2026-07-25; 47 of 48 affected health zones still in active transmission; INSP states in every report 21–26 July that the epidemic remains in a *sustained transmission phase with a high level of viral circulation*.
* **Uganda** — status `silent` but **not formally closed**: last confirmed case 2026-06-21; the 42-day countdown began 2026-07-16 (Africa CDC) after the last case tested negative a second time and was discharged, so it would end **2026-08-27**, i.e. *after* horizon +4 (2026-08-23). A contained-but-not-closed chain counts, so Uganda is assessed for all four horizons.

**Countries excluded (single imported cases, no local transmission)**

* **France** — one imported case (ALIMA intensive-care physician returning from Bunia, notified 2026-06-24), isolated on arrival, no local transmission; recorded `silent`. Excluded.
* **Germany** — one medevac case (US humanitarian logistics worker infected in Bunia, evacuated to Frankfurt University Hospital, in WHO's report with data as of 2026-07-12), no local transmission and not in WHO's country summary table. Excluded.
* South Kivu province (DRC) is `ended` (Miti-Murhesa 60 days without a case on 25 July) but is inside DRC and does not change country inclusion.

**Anchors**

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | source |
|---|---|---|---|---|
| DRC | **2026-07-25** | **3 200** | **1 405** | INSP SitRep N°72, 25-07-2026 (via `DRC_numerical_data_daily.csv`) |
| Uganda | **2026-07-21** | **20** | **2** | Uganda MoH dashboard snapshot (via `uganda/numerical_data_uganda_*.csv`) |

Uganda's MoH figures (20 confirmed, 2 deaths) differ from WHO's subnational table (21 cases = 20 confirmed + 1 probable, 3 deaths). Both are authoritative; I use the repo's national-MoH series for the anchor and do not mix the two, and the discrepancy is immaterial to a regime read on a series that is flat at zero.

**Reporting week-ending = Sunday.** Verified against the AfroWHO weekly bulletin dates in `context-summaries` (2026-07-12, 2026-07-19, 2026-07-26 — all Sundays) and the INSP daily SitRep sequence. Horizons on/after 2026-07-28:

| horizon | horizon_date | days_from_anchor (DRC, 07-25) | days_from_anchor (Uganda, 07-21) |
|---|---|---|---|
| +1 | 2026-08-02 | 8 | 12 |
| +2 | 2026-08-09 | 15 | 19 |
| +3 | 2026-08-16 | 22 | 26 |
| +4 | 2026-08-23 | 29 | 33 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the current (anchor) trajectory — so probabilities are *not* forced monotone across +1…+4.

**Regime thresholds actually used** (on the weekly incidence ratio `R_h` = new in week ending `h` ÷ new in the preceding week; current `R_now ≈ 1.25`):

| regime | criterion |
|---|---|
| `peak_decline` | `R_h < 0.90` (incidence past its peak and falling) |
| `plateau` | `0.90 ≤ R_h < 1.10` (levelled off) |
| `continued_trend` | `1.10 ≤ R_h ≤ 1.50` (current growth regime persists) |
| `reacceleration` | `R_h > 1.50` (growth rises markedly) |

---

## 3. Confounder assessment — the 22 July data harmonisation

**This is the single most important artifact in the series and it must be removed before any growth read.**

INSP integrated the harmonised Ituri and North Kivu provincial databases on **2026-07-22**, raising cumulative confirmed cases **2 536 → 2 905 (+369)** and confirmed deaths **1 033 → 1 269 (+236)** in one day, and footnoted explicitly that *the large increases result mainly from the integration of the harmonised provincial databases and do not reflect only the notifications of the last 24 hours*. Health-zone reallocations: Mongbwalu 364→482, Nizi 224→308, Mangala 61→86, Lita 79→101, Tchomia 23→39, Nyankunde 99→114 (`context-summaries`, category `surveillance_data_quality`, DRC, last report 2026-07-26).

**Decomposition (arithmetic).** The same context file gives the *notified* 24-hour confirmed-death counts from the community-death table: 34 (to 21 Jul), **62 (to 22 Jul)**, 40 (to 23 Jul), 45 (to 24 Jul), 51 (to 25 Jul). The cumulative-series increments are 34, **236**, 40, 45, 51 — an exact match on every day except 22 July. So the harmonisation excess in deaths is **236 − 62 = 174**.
For cases, Ituri recorded **73** new confirmations on 22 July and **115** on 25 July (Nizi "24 of the province's 73" and "20 of 115"; the 115 is independently corroborated by Ituri positivity 51.3% = 115/224 samples). Ituri is 73–92 % of each day's national confirmations, so national true notifications on 22 July ≈ 79–100; taking **85** gives a harmonisation excess of **369 − 85 = 284** cases.

**Adjusted anchor cumulative:** cases **2 916**, deaths **1 231** on 2026-07-25 (vs reported 3 200 / 1 405).

Why this matters: a naive change-point scan on the **raw** series finds a strong upward break on 2026-07-08 (r 0.015 → 0.075/day, F = 5.18) — that break is essentially the harmonisation artifact. On the **adjusted** series the only detectable break is an *early-phase deceleration* around 2026-06-11 (r 0.075 → 0.0245/day, F = 3.69); there is no recent downward break.

**Other confounders weighed**

* *Right-truncation.* The 07-26 SitRep exists in the summaries but the numeric anchor is 07-25, so the week ending 2026-07-26 is 6/7 complete; weekly totals for that week are scaled ×7/6 and flagged `partial(6d)`.
* *Testing / lab scale-up.* Diagnostic laboratories rose 14 → 16 across Ituri and North Kivu (WHO, 12 and 19 July) with the North Kivu backlog fully cleared — this mechanically inflates confirmed-case growth. **But Ituri test positivity is rising, not falling** (33.0 % on 22 Jul → 51.3 % on 25 Jul; WHO puts it at 37.9–63.3 %), so ascertainment is *lagging* incidence, not creating it. The recent acceleration is therefore judged real, not a testing artifact.
* *Post-mortem-swab throughput.* 59–66 % of confirmed deaths are community deaths detected by burial-team swabbing (Ituri 38.5–82.9 %, North Kivu 50.0–83.3 %, 20–25 July). Deaths and cases are therefore partly the *same* detection process; swings in burial-team capacity (65–89 death alerts/day in Ituri, 80–91 % completion, plus resistance and attacks on teams) move the death series independently of transmission.
* *Missing reporters.* National contact-follow-up rates from 24 July are computed only over reporting health zones — 8 zones missing on 24 July, 10 on 25 July; Haut-Uele reported nothing 20–23 July; Tshopo reported no bed data on 20, 21, 24, 25 July. Any of these returning to the table can produce a step in the national counts.
* *Further harmonisation risk.* Haut-Uele's database was harmonised on 25 July (one case added in Wamba). Tshopo and Haut-Uele are still consolidating and INSP repeats in every report 21–26 July that *recent fluctuations must be interpreted with caution because of notification delays and the progressive consolidation of the data*. I carry a ~6 %/week hazard of another material backlog dump, which loads `reacceleration` in the *reported* series.
* *Artifact-driven false turn at +1.* Because the raw week ending 2026-07-26 contains the +284/+174 dump, the raw week-over-week ratio at +1 will look artificially low even if transmission is unchanged (raw 906 vs adjusted 575 for the anchor week). Part of the `plateau`/`peak_decline` mass at +1 is this artifact, not a transmission turn. **Flagged: a plateau or apparent decline reported for the week ending 2026-08-02 should be presumed a harmonisation rebound until confirmed by a second week.**

---

## 4. DRC — growth read (harmonisation-adjusted)

### Weekly new confirmed cases, Sunday-ending

| week ending | new cases (adj) | WoW ratio | log-ratio g | new deaths (adj) | WoW ratio | g |
|---|---|---|---|---|---|---|
| 2026-05-31 | 216.0 | — | — | 38.0 | — | — |
| 2026-06-07 | 229.0 | 1.060 | +0.058 | 53.0 | 1.395 | +0.333 |
| 2026-06-14 | 258.0 | 1.127 | +0.119 | 91.0 | 1.717 | +0.541 |
| 2026-06-21 | 240.0 | 0.930 | −0.072 | 75.0 | 0.824 | −0.193 |
| 2026-06-28 | 255.5 | 1.065 | +0.063 | 112.5 | 1.500 | +0.406 |
| 2026-07-05 | 320.5 | 1.254 | +0.227 | 141.5 | 1.258 | +0.229 |
| 2026-07-12 | 339.0 | 1.058 | +0.056 | 198.0 | 1.399 | +0.336 |
| 2026-07-19 | 460.0 | 1.357 | +0.305 | 248.0 | 1.253 | +0.225 |
| 2026-07-26 (6 d ×7/6) | 575.2 | 1.250 | +0.223 | 308.0 | 1.242 | +0.217 |

Raw (unadjusted) week ending 2026-07-26 would read 906.5 cases (×1.97) and 511 deaths (×2.06) — i.e. the raw series alone would suggest a *doubling*, which is spurious.

Cross-check against WHO's independent weekly line list (in `context-summaries`): WHO reports 205 additional confirmed deaths in the week to 12 July (INSP adjusted 198) and 673 confirmed deaths between 24 June and 19 July (INSP 967 − 291 = 676). Agreement to ~3 %, so the INSP daily series and WHO's weekly series are consistent and I do not mix them.

### Growth rate, doubling time, Rt

Log-linear regression of adjusted daily incidence (gaps distributed evenly), trailing windows ending 2026-07-25:

| window | r_cases (per day) | doubling | R(gamma GI 15.3/9.3) | R(exp, T=14) | r_deaths | doubling | R |
|---|---|---|---|---|---|---|---|
| 14 d | +0.0590 ± 0.0138 | 11.7 d | 2.18 | 2.28 | +0.0471 ± 0.0150 | 14.7 d | 1.89 |
| 21 d | +0.0338 ± 0.0100 | 20.5 d | 1.61 | 1.61 | +0.0367 ± 0.0109 | 18.9 d | 1.67 |
| 28 d | +0.0326 ± 0.0071 | 21.3 d | 1.58 | 1.58 | +0.0345 ± 0.0074 | 20.1 d | 1.62 |
| 35 d | +0.0265 ± 0.0049 | 26.2 d | 1.46 | 1.45 | +0.0366 ± 0.0049 | 18.9 d | 1.66 |

*(For contrast, the unadjusted 21-day fit gives r = +0.0472 → R = 1.90 for cases — inflated by the artifact.)*

Cori-style instantaneous Rt (7-day sliding window, discretised gamma GI, mean 15.25 d), adjusted series:

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-06-19 | 1.09 | 1.79 |
| 2026-07-04 | 1.17 | 1.72 |
| 2026-07-13 | 1.07 | 1.41 |
| 2026-07-19 | 1.49 | 1.64 |
| 2026-07-22 | 1.53 | 1.61 |
| **2026-07-25** | **1.64** | **1.65** |

**Read — cases: accelerating.** Weekly growth ≈ ×1.25 (r ≈ +0.032/day, doubling ≈ 21 days, Rt ≈ 1.5–1.6). The log-ratio series itself has a positive trend of **+0.031 per week** over eight weeks, i.e. the epidemic has been getting faster, not slower; Rt rose from ~1.1 in mid-July to ~1.6 at the anchor. This is above WHO's own log-linear estimate of **2.3 %/day (95 % CI 2.0–2.5 %) as of 12 July** — consistent with acceleration since that estimate was made. WHO's 19 July conclusion is that *the outbreak continues to intensify despite the ongoing scale-up of response operations*.

**Read — deaths: steady-to-accelerating, growing slightly faster than cases.** Weekly growth ≈ ×1.24–1.29 (r ≈ +0.035–0.037/day, doubling ≈ 19–20 days); the log-ratio trend is essentially flat (−0.012/week, not significant). Deaths grow marginally faster than cases because the crude CFR among confirmed cases is climbing — **32.1 % (5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul)** — which WHO attributes to delayed detection, late presentation and the high community-death share, not to increased severity. The death series is also noisier (week-to-week log-ratio SD 0.267 vs 0.114 for cases).

### Balance of forces

**Pushing towards a plateau / peak (downward)**

* Treatment capacity: 750 → 841 beds nationally (WHO 12 → 19 July); Ituri 709 → **800 beds** on 25 July as Rwampara's 100 beds became operational; 22 operational ETCs.
* Laboratory decentralisation 60 % complete, 14 → 16 labs, North Kivu backlog fully cleared, 2 496 PCR kits + 14 000 RadiOne tests, 54 lab experts.
* IPC intensification in Ituri: rings opened around confirmed cases rose from 8 (21 Jul) to **53 (25 Jul)**; 48-hour household decontamination improved 43 % → 20 % → 16 % → 41 % → 74 % → **97 %** across 20–25 July; 82–182 providers trained in IPC daily.
* Burial capacity multiplied: harmonised SOPs, 4 new teams to Lita and Nizi, 6 vehicles to Mongbwalu, teams trained at Tchomia, Kasenyi, Nia-Nia, PK 51; 80–91 % of Ituri death alerts converted to burials.
* Leadership and financing surge: new national Incident Manager (Prof. Steve Ahuka, arrived Bunia 22 July), Prime Minister in Tshopo/Ituri 23 July with 10 vehicles, 38 vehicles + 12 ambulances to Ituri pillars from 20 July, presidential-level DRC–Uganda engagement 22 July, cross-border laboratory launched at Kasenyi 23–24 July.
* Early sign of behavioural improvement: the risk-communication pillar reports 23–24 July that Ituri communities *"are beginning to apply handwashing without problem"*.
* Susceptible depletion / saturation in the oldest foci (Mongbwalu, Bunia, Rwampara) after ~16 weeks of transmission.

**Pushing towards continued growth or re-acceleration (upward)**

* **No licensed vaccine or therapeutic for Bundibugyo virus.** rVSV-ZEBOV ring vaccination — the tool that bent the 2018–20 Nord Kivu curve — does not cover BDBV. The only pharmaceutical levers are *trials*: the WHO PARTNERS trial (MBP134 + remdesivir, launched 2 July, the first therapeutic trial for BDBV), the ALIMA EBO-PEP trial (obeldesivir post-exposure prophylaxis, launched 13 July) and preparatory vaccine-strategy work. This removes the mechanism most capable of producing a *rapid* turn and is the strongest single argument against a near-term peak.
* Contact tracing is deteriorating and far below target: national follow-up 82.0 % (20 Jul) → 77.2 % → 74.5 % → 73.9 % → 76.4 % → **77.8 %** (25 Jul) against a 95 % threshold, Ituri only 75.6 %; contacts under follow-up ballooned 11 739 → **15 440** in six days; >1 400 Ituri contacts unreached in WHO's 19 July week; Haut-Uele at 64.8 %.
* Alert investigation in Ituri fell to 53.8 % of 550 alerts on 23 July before recovering to 81.9 % on 25 July, with up to 161 alerts carried over.
* Geographic expansion is ongoing: Haut-Uele (Isiro with 5 new confirmations and 2 community deaths in 24 h on 21 July; Rungu became a fifth affected zone on 23 July; cases revised 16 → 38), and Tshopo including Makiso-Kisangani — a large urban river-and-road hub. WHO judges the outbreak *"entering a new phase characterised by progressive geographic expansion beyond its original epicentre."*
* Nizi is a fast-growing new focus (24 of Ituri's 73 confirmations on 22 July, 20 of 115 on 25 July) with CFR 44–48 %.
* Absconding from care continues (6, 3, 3, 3, 7, 2 escapes/day in Ituri 20–25 July, plus one/day in North Kivu) and has already exported the outbreak to Tshopo.
* The **provider strike in Bunia and Rwampara over non-payment is still INSP's second-ranked challenge on 26 July**, more than a week after it began; insecurity targeting burial teams (Muchanga bridge attack, Nyankunde paralysis, CODECO/ADF) remains first-ranked; community resistance to swabbing/burials persists across Mandima, Aru, Bambu, Rwampara, Nyankunde, Nizi.
* Nosocomial amplification continues: 123 infected frontline providers with 37 deaths in Ituri on 25 July; only **175 of 1 170 Ituri facilities (15 %) have a functional triage unit**; only 12 Ituri facilities scored >80 % on IPC/WASH; North Kivu treatment occupancy **129.1 %**.
* Traveller volumes remain ~155 000–180 000/day with Ituri screening compliance only 92–95 %.
* Historical base rate: the 2018–20 Kivu epidemic ran ~22 months with **three waves** and took ~235 days to exceed 1 000 cases; this outbreak reached ~2 900 adjusted confirmed cases in ~10 weeks of confirmed transmission and is still expanding geographically. Large, spatially spreading EVD epidemics rarely turn over inside a month.

---

## 5. Uganda — growth read

Zero new confirmed cases since **2026-06-21** (the truck driver on the DRC–Uganda route; symptom onset 15 June, entered Uganda 19 June, isolated 20 June). Cumulative held at **20 confirmed cases / 2 deaths / 18 recoveries** for every one of the 31 daily rows from 2026-06-21 to 2026-07-21. All **831** listed contacts completed 21-day follow-up (none under active follow-up from 13 July); 2 482 persons tested (0.89 % positivity); cases confined to a single district (Kampala; Wakiso's single case dates to 25 May). The 42-day countdown began 2026-07-16.

So the current regime is **quiescent / transmission interrupted**, and the only salient change is **`reacceleration` = renewed sustained transmission** (a single detected imported case that is immediately isolated would net to `plateau`, not `reacceleration`). `peak_decline` is close to vacuous from a zero baseline and gets a small floor probability only for the case where a brief flare peaks and falls back inside the window.

**Hazard reasoning.** Uganda absorbed at least three separate importations between 11 May and 19 June, all care-seeking or trucking movements out of Ituri, when DRC cumulative cases were ~100–1 000. Since 21 June there have been **five consecutive weeks with zero importations** while DRC incidence roughly tripled — evidence that hardened controls (two mobile laboratories at Bwera and Arua, 75–80 DRC-side PoE/PoC sites screening 155 000–180 000 travellers/day at 95–96 %, the new Kasenyi cross-border laboratory, presidential-level coordination on 22 July) are absorbing most of the increased pressure. Against that, Africa CDC states on 21 July that *sustained mobility keeps cross-border risk high* and names **Mahagi, Aru and Ariwara** — DRC health zones adjacent to Uganda — as having active transmission (Mahagi's last confirmed case 25 July, Ariwara's 20 July), and WHO flags the Ariwara confirmation as a northward expansion towards the Ugandan and South Sudanese borders. I take a weekly hazard of a new confirmed Ugandan case of ~5–8 %, of which roughly half would develop into a regime visible as sustained transmission at a horizon snapshot → ~3–4 %/week, accumulating (a flare begun early would still be an active regime later) to ~8 % at +4.

---

## 6. Method for turning the read into probabilities

Monte-Carlo regime classification (200 000 draws per scenario), on the weekly log-growth `g` of the harmonisation-adjusted series:

```
g_{t+1} = g_t + mu + eps_t ,   eps_t ~ N(0, sigma^2),  mu ~ N(mu0, tau^2)
```

* `g0` = mean of the last four weekly log-ratios: **cases +0.203** (×1.225/wk), **deaths +0.252** (×1.286/wk).
* `sigma` = 0.13/wk for cases (observed random-walk step SD 0.114 plus model error), 0.20 for deaths (observed 0.267, damped because deaths are driven by lagged cases).
* `mu` = trajectory-level drift, `tau = 0.06`. Three scenarios: **central** `mu0 = −0.020` (modest deceleration from response scale-up and saturation), **no-decel** `mu0 = +0.010` (the empirically observed trend in `g` is *+0.031/wk*), **strong-control** `mu0 = −0.055`. Blended **0.45 / 0.30 / 0.25**, leaning slightly to the upside because both WHO (19 July) and INSP (21–26 July) describe an intensifying, expanding epidemic and the harmonisation-adjusted Rt is still rising.
* Deaths are generated as cases' `g` lagged **1–3 weeks** (uniform) plus a decaying CFR-drift offset (currently +0.049, ×0.85/week) and independent reporting noise — this structurally enforces the case-to-death lag.
* A **6 %/week** (5 % for deaths) hazard of a reporting backlog dump adds `+|N(0.45, 0.25)|` to `g`, loading `reacceleration` in the reported series.

Blended simulator output for cases: `any_substantial_change` 0.38 / 0.55 / 0.64 / 0.70 at +1…+4; for deaths 0.27 / 0.33 / 0.44 / 0.56.

**Judgement adjustments applied to the simulator output**

1. `peak_decline` at every horizon shaded **down** (cases +2 0.12→0.10, +3 0.20→0.17, +4 0.26→0.22). A clear peak-and-sustained-decline requires Rt to cross 1 from ~1.6 with no vaccine, contact tracing at 76 %, an unresolved provider strike and two provinces still opening new foci — the simulator's Gaussian tail overstates this.
2. `plateau` at +1 shaded **down** from 0.24 to 0.21: much of that mass is one-week reporting noise (2 of the last 8 weeks fell in the plateau band by noise alone) rather than a genuine levelling — but it is *not* removed, because the 22 July dump makes an artifact-driven low ratio at +1 genuinely likely in the reported series.
3. `peak_decline` for deaths floored at 0.02 at +1 (simulator gave ~0.00; interior probabilities required, and the lag makes a death peak at 8 days near-impossible but not impossible given burial-team throughput swings).
4. Deaths' `reacceleration` set just below cases' at each horizon, even though the death series is intrinsically noisier, to keep the metric ordering intuitive.

---

## 7. Final probabilities

### DRC (anchor 3 200 cases / 1 405 deaths, 2026-07-25)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-02 | cases | 0.62 | **0.38** | 0.21 | 0.04 | 0.13 |
| +2 | 2026-08-09 | cases | 0.47 | **0.53** | 0.24 | 0.10 | 0.19 |
| +3 | 2026-08-16 | cases | 0.39 | **0.61** | 0.23 | 0.17 | 0.21 |
| +4 | 2026-08-23 | cases | 0.34 | **0.66** | 0.20 | 0.22 | 0.24 |
| +1 | 2026-08-02 | deaths | 0.75 | **0.25** | 0.11 | 0.02 | 0.12 |
| +2 | 2026-08-09 | deaths | 0.67 | **0.33** | 0.15 | 0.04 | 0.14 |
| +3 | 2026-08-16 | deaths | 0.57 | **0.43** | 0.19 | 0.08 | 0.16 |
| +4 | 2026-08-23 | deaths | 0.47 | **0.53** | 0.21 | 0.14 | 0.18 |

### Uganda (anchor 20 cases / 2 deaths, 2026-07-21)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-02 | cases | 0.94 | **0.06** | 0.02 | 0.01 | 0.03 |
| +2 | 2026-08-09 | cases | 0.92 | **0.08** | 0.02 | 0.01 | 0.05 |
| +3 | 2026-08-16 | cases | 0.90 | **0.10** | 0.03 | 0.01 | 0.06 |
| +4 | 2026-08-23 | cases | 0.88 | **0.12** | 0.03 | 0.01 | 0.08 |
| +1 | 2026-08-02 | deaths | 0.96 | **0.04** | 0.01 | 0.01 | 0.02 |
| +2 | 2026-08-09 | deaths | 0.95 | **0.05** | 0.01 | 0.01 | 0.03 |
| +3 | 2026-08-16 | deaths | 0.93 | **0.07** | 0.02 | 0.01 | 0.04 |
| +4 | 2026-08-23 | deaths | 0.92 | **0.08** | 0.02 | 0.01 | 0.05 |

Note that for Uganda `continued_trend` means *continued quiescence*, so a high value there is the "good news" reading; for DRC `continued_trend` means *continued growth at ~×1.25/week*.

---

## 8. Leading indicators to watch

1. **Ituri test positivity.** 33.0 % (22 Jul) → 36.3 % → **51.3 %** (25 Jul). Two consecutive weeks below ~30 % with stable or rising sample volume would be the earliest credible signal of a true turn; a stay above 45 % confirms `continued_trend` or `reacceleration`.
2. **Ituri new confirmations per day** (73 on 22 Jul, 115 on 25 Jul) and the Ituri share of national confirmations (73–92 %).
3. **Contacts under follow-up and follow-up rate** (15 440 at 77.8 %). A rate crossing back above 90 % with a stable denominator is the strongest control-side leading indicator; a further fall below 70 % argues for `reacceleration`.
4. **Ituri 24-hour alert-investigation rate** (53.8 % on 23 Jul → 81.9 % on 25 Jul) and the carry-over of uninvestigated alerts.
5. **Community share of confirmed deaths** (59–66 % over 24 Jun–19 Jul; 65.4 % in the week 13–19 Jul). A durable fall below ~45 % means detection is getting ahead of transmission.
6. **Haut-Uele and Tshopo trajectories.** Tshopo was at 11 days without a confirmed case on 25 July; Haut-Uele added Rungu on 23 July and Isiro is generating new confirmations. A Kisangani urban chain would force `reacceleration` upward.
7. **Bed occupancy** (86.9 % national, 129.1 % North Kivu on 21 Jul) — sustained occupancy below ~70 % is a lagging confirmation of a real turn.
8. **Resolution of the Bunia/Rwampara provider strike** and burial-team security.
9. **Uganda:** any new confirmed case, any contact re-listed after the 831 completed follow-up, and completion of the 42-day countdown on 2026-08-27.
10. **INSP footnotes on database consolidation** — a second harmonisation would again break the reported series.

## 9. Key uncertainties

* **Artifact vs. transmission at +1.** The largest single risk to this forecast is that the reported week ending 2026-08-02 falls sharply relative to the dump-inflated week ending 2026-07-26 and is misread as a peak. My probabilities are built on the *adjusted* series; readers comparing raw reported weeks will see an apparently much larger turn. Any apparent turn at +1 should be presumed a harmonisation rebound.
* **Size of the 22 July adjustment.** The death decomposition is exact (236 vs 62 notified). The case decomposition rests on inferring national notifications from Ituri's 73 and the 73–92 % share; the plausible range 79–100 shifts the adjusted anchor week by only ±3 %, so the growth read is robust.
* **Reporting completeness.** 8–10 Ituri/North Kivu health zones did not report contact data on 24–25 July, and Haut-Uele/Tshopo report intermittently. Under-reporting today mechanically produces "growth" tomorrow when those zones return.
* **Whether the July response surge has bitten.** Beds, labs, IPC rings and burial teams all stepped up sharply in the week 20–25 July, but epidemiological effect lags implementation by roughly one generation interval (~15 days) — i.e. it would first be visible around +2/+3. If it works, `plateau` at +3/+4 is under-weighted here; if the provider strike and insecurity blunt it, `reacceleration` is under-weighted.
* **No BDBV countermeasure.** Absent ring vaccination, the turn must come entirely from case finding, isolation and safe burial. This is the main reason `peak_decline` stays below 0.25 even at +4.
* **Deaths are partly a detection process.** With ~60 % of confirmed deaths found by post-mortem swabbing, the death curve can turn for burial-team-capacity reasons independent of transmission — which is why the death probabilities are lower and lag the case probabilities rather than mirroring them.
* **Uganda importation hazard is non-stationary.** Five clean weeks argue the border is holding; a tripled DRC epidemic with active transmission in Mahagi, Aru and Ariwara argues the hazard is rising. The 3–8 % range reflects that tension, and a single detected importation would not by itself constitute `reacceleration`.

---

## 10. Self-check

* At every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✔ and `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) ✔ — verified programmatically in `write_csv.py` (SELF-CHECK PASS).
* All probabilities strictly interior to (0, 1) — no 0.00 or 1.00 anywhere ✔.
* Death `any_substantial_change` ≤ case `any_substantial_change` at every horizon (DRC 0.25/0.33/0.43/0.53 vs 0.38/0.53/0.61/0.66; Uganda 0.04/0.05/0.07/0.08 vs 0.06/0.08/0.10/0.12) ✔; death `peak_decline` also ≤ case `peak_decline` at each horizon ✔.
* Each regime is an endpoint comparison vs the anchor trajectory; no monotonicity imposed across +1…+4 (the DRC `plateau` series 0.21 / 0.24 / 0.23 / 0.20 is deliberately non-monotone) ✔.
* 40 rows per country, 80 rows total, header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability` ✔.
* Every outbreak figure quoted above traces to `data/processed/*` or `data/*-summaries/*` in this repository; every method parameter cites a web source with URL ✔.
