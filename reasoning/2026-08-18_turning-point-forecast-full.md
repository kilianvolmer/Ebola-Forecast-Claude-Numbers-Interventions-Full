# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak

**forecast_date:** 2026-08-18 (Tuesday, from the run context)
**Output CSV:** `forecasts/turning_points/2026-08-18_full.csv` — 40 rows = **1 country** × 2 metrics × 5 events × 4 horizons
**Analysis script:** `forecasts/turning_points/2026-08-18_turning_point_model.py` (data reconciliation, weekly / growth-rate / Rt / change-point analysis, four-component Monte-Carlo regime classifier, CSV emission + programmatic self-check)
**Prior rounds used as priors, not copied:** `forecasts/turning_points/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv` and `reasoning/2026-08-11_turning-point-forecast-full.md`. §9 records how they are tracking, §10 what changed.
**What is forecast:** the probability that the *shape* of the reported epidemic curve changes — a regime classification — **not** case/death counts, spillover risk, or under-ascertainment.

> **Headline.** The high plateau that the 2026-08-11 round identified has **broken upward**. The 7-day trailing sum of confirmed cases has gone 519 (6 Aug) → 550 (8 Aug) → 593 (11 Aug) → **650 (15 Aug)**, above the previous all-time peak of 634 on 28 July; 11 August produced **118 confirmations, the highest single day of the outbreak**; a sixth province (Bas-Uélé) became affected on 12 August. The reference regime for `continued_trend` is therefore **renewed growth at ≈ +19 %/week**, and the salient change to forecast is a plateau or a peak, not a further acceleration.

---

## 1. Sources

### 1.1 In-repo (every outbreak figure below traces here — no web figures for the current outbreak, no remembered numbers)

| File | Content used | Coverage |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / deaths / recoveries / suspected, daily | 2026-05-14 → 2026-08-15 as shipped; **six defective or mis-dated tail rows repaired** (§1.2) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every fallback row | `github.files[*].latest_date = 2026-08-11` (mirror `https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, cases 4 566 / deaths 2 128); `insp_fallback` for **2026-08-15** → `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_093_15_08_2026.pdf`, report number 93, values `{cases 4945, deaths 2325, recovered 1040}`; `insp_gap_fallbacks` for 2026-08-12 (N°090, `https://insp.cd/sitrep-n090-mvebdb-12-08-2026/`), 2026-08-13 (N°091, `https://insp.cd/sitrep-n091-mvebdb-13-08-2026/`), 2026-08-14 (N°092), 2026-08-06 (N°084), 2026-08-05 (N°083) |
| `data/spread-summaries/spread_summary.json` | 71 entries; national and **provincial** records quoting **each INSP SitRep by number and reporting day** with its 24-h notified counts and cumulative totals; health-zone status and last-confirmed-case dates | to **2026-08-16** (INSP N°093 for reporting day 15 Aug; Africa CDC brief No. 85 for 10 Aug) |
| `data/context-summaries/context_summary.json` | 193 entries; surveillance / data quality, laboratory positivity and volume, alert management, contact tracing, points of entry, security, funding | to 2026-08-15 (reporting day) |
| `data/npi-summaries/npi_summary.json` | 142 entries; laboratory, IPC / ring decontamination, safe burial, points of entry, risk communication, logistics | to 2026-08-16 (publication) |
| `data/pharma-summaries/pharma_summary.json` | 64 entries; bed capacity and occupancy, CTE saturation, PARTNERS and EBO-PEP trials, BDBV vaccine status | to 2026-08-16 (publication) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | daily new + cumulative confirmed cases (0 new on every day since 2026-06-21); snapshot 20 confirmed cases, 2 deaths, 18 recoveries, 0 contacts under follow-up, 821/831 contacts completed 21-day follow-up | dashboard as-of **2026-07-28**, "Updated 21 days ago" — **stale** |
| `data/*/screened_reports.json` | source inventory and screening dates | newest INSP `2026-08-15_INSP_report.pdf` (screened 2026-08-17); newest AfroWHO `2026-08-02_afro_who_reports.pdf` (screened 2026-08-07); newest AfricaCDC `2026-08-09_bundibugyo_sitrep.pdf` (screened 2026-08-14) |

**Reporting week-ending = Sunday**, verified against **every** AfroWHO weekly-bulletin date in `screened_reports.json` (2026-05-24, 05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19, 07-26, **08-02** — all Sundays). The anchor 2026-08-15 is a **Saturday**, one day short of the week ending Sunday 2026-08-16, so all headline arithmetic is done on **7-day trailing sums**, which are day-of-week free and complete at every date (§3.1).

### 1.2 Reconciliation of the tail of the numeric CSV — a data defect, resolved before any analysis

The shipped `DRC_numerical_data_daily.csv` is **wrong or missing on six of its last eleven rows**. Every repair is taken from the INSP situation report quoted by number and reporting day in `spread_summary.json`. INSP is the national MoH institute and outranks the GitHub mirror on both value and date, so the SitRep reporting day is what is retained.

| CSV row as shipped | Defect | Repaired value and source |
|---|---|---|
| `2026-08-05` — cases/deaths blank, only `under_investigation = 14673` | extraction failed (`insp_gap_fallbacks` shows only one indicator found) | **4 053 / 1 851** — INSP **N°083**, reporting day 5 Aug (80 new confirmations, 49 confirmed deaths) |
| `2026-08-06` — `5, 53, 3, 4, 2` | **parser artifact**: cumulative cannot fall from 3 973 to 5; the fallback grabbed five wrong grid cells | **4 120 / 1 887** — INSP **N°084**, reporting day 6 Aug (67 new confirmations) |
| `2026-08-07` — **row absent** | — | **4 209 / 1 916** — INSP **N°085**, reporting day 7 Aug (89 new: Ituri 73, North Kivu 12, Haut-Uélé 4) |
| `2026-08-08` — holds `4 209 / 1 916` | **mis-dated**: these are N°085's figures for reporting day **7** August, stamped with the publication date | row re-dated to 2026-08-07; the true 08-08 value **4 294 / 1 960** inserted from INSP **N°086** / Africa CDC No. 83 (85 new: Ituri 68, NK 10, HU 7) |
| `2026-08-12`, `2026-08-13`, `2026-08-14` — deaths column holds `634`, `749`, `777` | **column mis-assignment**: cumulative confirmed deaths cannot fall from 2 128 (11 Aug) to 634. The values 2 184 / 2 214 / 2 272 sit in the *recovered* column of the same rows and are the true death series | deaths **2 184 / 2 214 / 2 272** — INSP **N°090 / N°091 / N°092**, which `spread_summary.json` quotes explicitly ("4 665 cumulative confirmed cases and 2 184 confirmed deaths, case fatality 46.8 %", etc.) |
| `2026-08-15` — `4 945 / 2 325 / 1 040` | correct as shipped | confirmed against INSP **N°093** (101 new confirmations + 1 case of 14 Aug omitted from N°092, hence a cumulative rise of 102; 33 confirmed community deaths of 53 total) |

**Consequence, and why it matters this round.** Taken at face value the CSV shows deaths *collapsing* from 2 128 to 634 between 11 and 12 August and no case data at all for 5–7 August. Anyone reading it naively would report an implausible death crash in the exact week in which deaths in fact rose 20 %. Flagged.

### 1.3 Web sources — **methods and parameters only**, no current-outbreak figures. All accessed 2026-08-18.

* **Cori et al., *Am J Epidemiol* 2013 — instantaneous-Rt framework / EpiEstim**: [academic.oup.com/aje/article/178/9/1505/89262](https://academic.oup.com/aje/article/178/9/1505/89262), package docs [mrc-ide.github.io/EpiEstim](http://mrc-ide.github.io/EpiEstim/), refinement [Thompson et al., *Epidemics* 2019](https://www.sciencedirect.com/science/article/pii/S1755436519300350). Used for the sliding-window instantaneous Rt in §4.4.
* **Ebola generation interval, gamma, mean 15.3 d, SD 9.3 d** — WHO Ebola Response Team, *NEJM* 2014;371:1481–1495, [nejm.org/doi/full/10.1056/NEJMoa1411100](https://www.nejm.org/doi/full/10.1056/NEJMoa1411100): "the estimated mean (± SD) serial interval was 15.3 ± 9.3 days", taken there as the mean generation time. The task's ~14-day generation-time instruction is honoured by also reporting `R = exp(r·14)`-equivalents; the gamma form is used for the primary numbers.
* **Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604 — r → R for a gamma generation interval**, `R = (1 + r/b)^a` with `a = (15.3/9.3)² = 2.707`, `b = a/15.3 = 0.1770`: [royalsocietypublishing.org/doi/10.1098/rspb.2006.3754](https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754).
* **Change-point detection lag** — growth-rate change points are detected **3–5 weeks after they occurred** under both iterative sequential regression and GAM second-derivative methods: [PMC7616874](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/). This is why the 2–3 August upward break is treated as real-but-provisional and why the Chow scan's answer depends on the window length (§4.5).
* **Forecast base rate for EVD resurgence** — Roosa, Tariq, Yan, Hyman & Chowell, *J R Soc Interface* 2020, 29 week-to-week 1-to-4-week-ahead forecasts of the 2018–20 DRC epidemic with seven models: "**each model failed to predict the case resurgence observed in February 2019, resulting in forecasts that drastically underestimated the true cumulative case count**", and "none of the models employed here would have anticipated the 2019 disease resurgence": [PMC7482568](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/). Used as a prior that forecast errors in this setting are **asymmetric to the upside**.
* **EVD wave base rate** — the 2018–20 Kivu epidemic ran in **three successively larger waves**: wave 1 Aug 2018 – 27 Feb 2019, **907 cases**; wave 2 to 27 May 2019, **1 104**; wave 3 to 12 Sep 2019, **1 477**; containment came only when the onset-to-removal interval fell from ~6.0 to ~4.6 days: [PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/) / [Sci Rep 2022](https://www.nature.com/articles/s41598-022-09564-4). Used as a prior on how often an EVD curve that has flattened resumes growth, and on how large the resumption can be.

**Validation before use.** The discretised gamma GI pmf built by the script reproduces mean **15.25 d / SD 9.15 d** against the target 15.3 / 9.3 (discretisation bias only).

---

## 2. Framing

### 2.1 Countries included

* **DR Congo** — status `active`; last confirmed case **2026-08-15**; **55 of 151 health zones** and 246 of 3 104 health areas affected across **six** provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 1/11). Two new units were added inside the anchor week: **Bas-Uélé province** (Buta health zone, one confirmed case, a man in his twenties with onset 1 August, counted as a community death confirmed post-mortem; INSP N°090, 12 Aug) and **Tshopo health zone** (N°091, 13 Aug).

### 2.2 Countries excluded (and why)

* **Uganda — EXCLUDED, outbreak formally closed.** `spread_summary.json` carries Uganda at `status = ended`, last confirmed case 2026-06-21. Uganda's Ministry of Health declared the outbreak over on **2026-07-28**; WHO's external situation report 12 (data as of 2 August) records the **full 42 days elapsed**, the last confirmed patient discharged on 16 July and all identified contacts having completed 21-day follow-up with none under active monitoring; Africa CDC briefs No. 79–83 (to reporting day 8 August) repeat that Uganda's 20 confirmed cases / 2 deaths / 18 recoveries are retained *only* as historical continental totals and are **not included in DRC operational indicators**. The inclusion rule requires active/ongoing transmission (not formally closed), so Uganda does not qualify. WHO nonetheless assesses Uganda at **high risk of re-introduction** from the DRC — but a re-introduction is a spillover event, which this forecast explicitly does not cover. The repo's Uganda dashboard is in any case stale at 2026-07-28 and shows 0 new cases on every day since 2026-06-21. *(Consistent with the 2026-08-04 and 2026-08-11 rounds.)*
* **France** — one imported case (ALIMA intensive-care physician returning from Bunia, notified 2026-06-24, isolated on arrival at Charles de Gaulle), no local transmission; `status = silent`. **Excluded as a single imported case.**
* **Germany** — one medevac case (a US humanitarian logistics worker infected in Bunia, evacuated to the high-level isolation unit at Frankfurt University Hospital), no local transmission, no onset/confirmation date given, and Germany does not appear in WHO's country summary table. Carried as `active` in `spread_summary.json` only because the case was reported in the week preceding the 12 July report. **Excluded as a single imported/medevac case with no local transmission.**
* **Inside the DRC**, South Kivu is `ended` (Miti-Murhesa, last case 2026-05-29; 66 days without a new confirmed case on 15 August, no active contacts left) and Bas-Uélé is newly affected — neither changes country inclusion.

### 2.3 Anchor

| Country | anchor_date | cumulative confirmed cases | cumulative confirmed deaths | crude CFR | source |
|---|---|---|---|---|---|
| DRC | **2026-08-15** | **4 945** | **2 325** | **47.0 %** | INSP SitRep **N°093**, reporting day 15 Aug 2026, via `spread_summary.json` and `DRC_numerical_data_daily_metadata.json.insp_fallback`; see §1.2 |

### 2.4 Horizons

Next four Sunday week-endings on/after 2026-08-18 (all verified Sundays):

| horizon | horizon_date | days_from_anchor |
|---|---|---|
| +1 | 2026-08-23 | 8 |
| +2 | 2026-08-30 | 15 |
| +3 | 2026-09-06 | 22 |
| +4 | 2026-09-13 | 29 |

Each horizon is a **point-in-time snapshot** — the regime at `horizon_date` versus the current (anchor) trajectory — **not** a cumulative "emerged by +k". Probabilities are therefore *not* forced monotone across +1…+4.

### 2.5 The reference regime, and the operational bands

**This is the judgement call that drives the whole forecast, so it is stated explicitly.**

The 2026-08-11 round set the reference regime to *the high plateau* (weekly incidence flat within ±2 %/week). That plateau lasted ten days and has ended. Three independent things say so:

1. the 7-day trailing sum of confirmed cases rose from **519 (6 Aug)** through 539, 550, 579, 575, 593, 612, 607, 634 to **650 (15 Aug)** — +25 % in nine days with only two one-day dips, and above the previous all-time peak of **634 (28 July)**;
2. **11 August produced 118 confirmations, which INSP itself calls the highest daily number since the beginning of the outbreak**; 14 August produced 116 and 15 August 101–102;
3. the Chow scan on an 18-day window puts a break at **2026-08-05 with F = 62.5, r −0.0331 → +0.0216/day** — a clean sign reversal.

The reference regime for `continued_trend` is therefore **renewed growth at ≈ +19 %/week** (`g0_cases = ln(650/546) = +0.174`/week; `g0_deaths = ln(362/303) = +0.178`/week). This inverts the reading direction from last round: for a **re-accelerating** epidemic the salient changes are a plateau and a peak, and `reacceleration` now means *growth rising markedly above an already-fast +19 %/week*, which is a high bar.

Operational bands, applied to each simulated path at the horizon **endpoint**, with `N_h = log(L_h / L_anchor-week)` the net level change versus now, `target = h·g0` the counterfactual "current regime persists", `g_h` the local weekly log-growth in the horizon week, and `d(h) = 0.16·√h`:

| regime | criterion at the endpoint |
|---|---|
| `reacceleration` | `N_h > target + d(h)` — the level is substantially **above** the current growth path |
| `continued_trend` | `|N_h − target| ≤ d(h)` — the current growth regime persists within noise |
| `peak_decline` | `N_h < target − d(h)` **and** `g_h ≤ −0.05` **and** `L_h ≤ 0.95 × max(path)` — a peak has been passed and a decline is in place at the endpoint |
| `plateau` | `N_h < target − d(h)` otherwise — growth stopped or the path rose and fell back, but no sustained decline at the endpoint |

`d(h) = 0.16·√h` gives ±17 %, ±25 %, ±32 %, ±38 % on the level at +1…+4. The tolerance widens with the horizon because "the regime is unchanged" must absorb continued drift *plus* reporting noise, whose endpoint standard deviation grows as √h; a fixed ±16 % band mechanically drains `continued_trend` at +4. At h = 1 the band `[target − d, target + d] = [+1.4 %, +38.9 %]` on the week's level — i.e. any week that is flat or down classifies as a change, and any week above +39 % classifies as re-acceleration.

**Convention dependence, stated plainly.** Under last round's convention (flat plateau as the reference) the anchor week itself would classify as `reacceleration`, and `any_substantial_change` would read ≈0.9 at every horizon. Under this round's convention it reads 0.40–0.61. The *ranking* of the regimes is convention-free; the headline aggregate is not. Readers comparing rounds must compare rankings.

---

## 3. Confounder assessment — is the re-acceleration real, or a reporting artifact?

This is the central question of the round, because the prior round explicitly predicted this scenario as the dominant artifact risk: *"Under-reporting today mechanically produces 'growth' tomorrow … treat the resulting step as an artifact."* The evidence says the step is **mostly real, with a material ascertainment-recovery component**.

### 3.1 Right-truncation

The anchor (Saturday 15 August) is one day short of the current reporting week, so all headline arithmetic uses **7-day trailing sums**. As a like-for-like cross-check, the two adjacent non-overlapping 7-day windows are **546 (2–8 Aug) → 651 (9–15 Aug), ×1.192** for cases and **303 → 365, ×1.205** for deaths — the same conclusion. WHO shades its most recent epidemiological week as incomplete and INSP repeats that curve fluctuations "must be interpreted with caution because of notification delays and the progressive consolidation of the data", which if anything means the current week is **under**-stated.

### 3.2 The test that separates transmission from testing: positivity **against** volume

If the rise were pure testing scale-up, positivity would fall as volume rose. It did not.

| reporting day | national samples / confirmations | national positivity | Ituri samples / positives | Ituri positivity |
|---|---|---|---|---|
| 2026-08-06 | 360 / 67 | 18.6 % | 202 / 42 | 20.8 % |
| 2026-08-07 | 326 / 89 | **27.3 %** | — | — |
| 2026-08-08 | 400 / 85 | 21.3 % | — | 26.0 % |
| 2026-08-09 | 405 / 87 | 21.5 % | — | — |
| 2026-08-10 | 376 / 78 | 20.7 % | — (63 positives incl. 10 re-samples) | — |
| 2026-08-11 | 516 / 118 | 22.9 % | — (119 positives incl. 21 re-samples) | — |
| 2026-08-12 | — | — | 249 / 80 | **32.1 %** |
| 2026-08-13 | — | — | 284 / 57 | 20.1 % |
| 2026-08-14 | — | — | 336 / 93 | **27.7 %** |
| 2026-08-15 | — | — | 288 / 89 | **30.9 %** (INSP's own figure) |

Ituri's sample volume rose from ~200–300/day to 249–336/day **and** its positivity averaged **27.7 %** over 12–15 August against **26.1 %** over 3–6 August (23.3, 36.8, 23.6, 20.8 %). **Volume up and positivity up together is a genuine incidence increase.** This is the strongest, lowest-artifact indicator available and it points up.

### 3.3 What *is* artifact: an ascertainment-recovery component

Part of the step is the reporting system catching up from the anchor-minus-one-week trough:

* **Alert investigation recovered sharply.** Ituri/national investigated only 49.0 % of validated suspects on 4 August and 68.8 % on 7 August (INSP's own challenge box cited 27.8 % on 6 August). It then ran **100 % on 8 and 9 August**, 100 % on 10 August, 99.7 % on 11 August, 87.2 % on 12 August, 94.5 % on 13 August, 82.9 % on 14 August and 80.5 % on 15 August. Recovering from ~50–69 % to ~80–100 % mechanically lifts confirmations without any change in transmission.
* **Alert volume itself rose**: 1 141 (6 Aug) → 1 318 (7 Aug) → 1 282, 1 426, 1 605, 1 542, 1 531, 1 679, 1 699, **1 730 (15 Aug)**.
* **The contact denominator churned violently**: contacts to be followed 16 183 (9 Aug) → 16 862 → **20 728 (11 Aug)** → 20 740 → 21 926 → 16 802 (14 Aug) → **24 383 (15 Aug)**. A denominator that moves ±25 % in a day is not measuring a stable population.
* **A small harmonisation did land**: INSP notes on 12 August that "the cumulative figures of Haut-Uélé have been harmonised with the provincial management team" (Haut-Uélé deaths 51 → 55 on one reported community death, i.e. ≈ +3 backfill), and on 15 August that a Makiso-Kisangani case of 14 August had been omitted from N°092's cumulative (+1 case). Both are applied as harmonisation adjustments in the script. **There was no dump remotely comparable to the +272 cases / +174 deaths of 22 July.**

Net: perhaps a fifth to a third of the +19 %/week is ascertainment recovery that will not compound. That is precisely why `plateau` at +1 is raised above what the simulator produces (§5, adjustment 1) — **and it is the flag this round: a headline "DRC Ebola cases hit a record" is real, but the *step size* is inflated by the reporting system coming back online.**

### 3.4 What is still suppressing the count (so the true rise may be larger)

* **Tshopo transmitted no alert data at all for 13, 14 and 15 August** (INSP states explicitly that the province "remains non-reporting"), and no point-of-entry data for 14 August; its point-of-control network sits at 7 of 20 sites (35 %) with 51–57 % completeness.
* **Bas-Uélé, affected since 12 August, has never transmitted surveillance data** — every alert indicator is carried as "not available" on 12, 13 and 14 August, so a whole new province's epidemiology is invisible from the outset.
* **Haut-Uélé transmitted nothing at all on 10 August** and on 15 August "transmitted no consolidated contact data because four of its health zones did not report"; only 10 of its 38 priority points of entry are activated (26.3 %); a **strike deprived six of its points of control of reporting on 15 August**.
* **North Kivu transmitted no point-of-entry data at all on 12 August**; its IPC reporting covers 6 of 12 health zones.
* **Contact *identification*, not follow-up, is the binding gap.** Africa CDC cautions on 10 August that the reported 82.7 % follow-up rate is only the share of the 16 862 *listed* contacts being followed, that **78 000–118 000 contacts should be expected for the 1 958 cases of the previous three weeks**, that each confirmed case has only **about eight contacts listed against a target of 40–60**, and that "the actual contact-tracing rate is in the range of **12 to 18 %** of the expected". A reservoir that large can surface at any time.
* **IPC ring coverage collapsed in the epicentre**: Ituri opened **19 of 143 rings (13 %) on 12 August, 19 of 163 on 13 August, 23 of 115 on 14 August and 21 of 171 (12 %) on 15 August**, INSP attributing the shortfall to a **strike of the decontamination workers** (Nizi), insecurity (Komanda), refusals (Kilo), insufficient teams (Bambu-mine, Mangala), insufficient inputs (Mandima) and addresses that could not be found. On 15 August 13 sites remained undecontaminated beyond 48 hours.

### 3.5 Deaths remain partly a detection process

Confirmed deaths continue to be dominated by post-mortem swabbing of community deaths — **66.7 % (9 Aug), 62.0 % (10 Aug), 74.6 % (11 Aug), 52.8 % (12 Aug), 46.7 % (13 Aug), 65.5 % (14 Aug), 62.3 % (15 Aug)**. Swab and burial-team throughput therefore moves the confirmed-death curve independently of transmission, and it is being obstructed: two burials failed on 15 August through community resistance at Beni and Kalunguta; a body was carried off by the community at Tuluba (Isiro) and **remains unswabbed**; a burial could not be carried out at the Epulu/Zunguluka point of control for security reasons; Haut-Uélé performed only 4 of 7 burials on 14 August with two bodies left in the community for want of sampling. Against this, INSP carries **130 confirmed Ituri treatment-centre deaths still "to be allocated" by health zone on 15 August** (84 on 12 Aug, 98 on 13 Aug) — an allocation backlog, not a total backlog, but a standing revision risk. The crude CFR is still creeping up: **45.5 % (7 Aug) → 46.8 % (12 Aug) → 47.0 % (15 Aug)**, with North Kivu at **70.0 %** and in-hospital lethality of 82.4 % at Pawa and 51 % at Isiro.

### 3.6 Countermeasures remain epidemiologically negligible

There is still **no licensed vaccine or therapeutic for Bundibugyo virus**; rVSV-ZEBOV does not cover it. The two trials remain tiny — PARTNERS (MBP134 + remdesivir, began 2 July) at **60 participants** and EBO-PEP (obeldesivir post-exposure prophylaxis, began 14 July) at **41 participants** as of the last reported count (5 August) — against ~650 confirmed cases a week; Tshopo reports 20 high-risk contacts taken in charge with 11 under experimental treatment. Community expectation of a vaccine is itself listed by INSP as a persistent community challenge. Any turn must therefore come entirely from case finding, isolation, IPC and safe burial — the levers that historically bend EVD curves more slowly and more reversibly than ring vaccination did in 2018–20, and the ones that are visibly degraded (§3.4).

---

## 4. DRC — growth read (harmonisation-adjusted)

Harmonisations subtracted from the week in which they landed: 2026-07-22 −272 cases / −174 deaths (Ituri + North Kivu database integration; WHO report 11: "272 cases and 174 deaths … identified through retrospective data reconciliation"); 2026-07-27 −11 deaths; 2026-08-02 +4 cases / −13 deaths; 2026-08-12 −3 deaths; 2026-08-15 −1 case.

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
| *(7 d to 08-15)* | **650** | **1.123** | **362** | **1.191** |

The 8-day-lagged, non-overlapping comparison is cleaner: cases **546 → 651 (×1.192)**, deaths **303 → 365 (×1.205)**.

### 4.2 7-day trailing sums — the decisive series

| date | cases R7 | deaths R7 |
|---|---|---|
| 2026-07-26 | 567 | 296 |
| **2026-07-28** | **634 (old case peak)** | 302 |
| 2026-08-02 | 544 | **246 (death trough)** |
| 2026-08-05 | 534 | 284 |
| 2026-08-07 (last round's anchor) | 539 | 282 |
| 2026-08-08 | 550 | 290 |
| 2026-08-11 | 593 | 327 |
| 2026-08-13 | 607 | 324 |
| **2026-08-15 (anchor)** | **650 (new all-time peak)** | **362 (new all-time peak)** |

**Cases: +20.6 % in eight days, and a new outbreak record.** **Deaths: +28.4 % in eight days, also a record.** Both series broke out of the 518–550 / 246–290 bands they had occupied since 2 August.

### 4.3 Growth rate, doubling time, R

Log-linear fits on the 7-day trailing sum (day-of-week free), windows ending 2026-08-15; `R` from Wallinga & Lipsitch with gamma GI(15.3, 9.3):

| window | r_cases /day | se | doubling | R | r_deaths /day | se | R |
|---|---|---|---|---|---|---|---|
| 7 d | **+0.0202** | 0.0026 | 34.3 d | **1.34** | **+0.0277** | 0.0044 | **1.48** |
| 10 d | **+0.0233** | 0.0015 | **29.7 d** | **1.40** | +0.0274 | 0.0025 | 1.48 |
| 14 d | +0.0166 | 0.0019 | 41.8 d | 1.27 | +0.0275 | 0.0016 | 1.48 |
| 21 d | +0.0012 | 0.0027 | 568 d | 1.02 | +0.0119 | 0.0032 | 1.19 |
| 28 d | +0.0070 | 0.0019 | 99 d | 1.11 | +0.0094 | 0.0020 | 1.15 |

*(Standard errors ignore the autocorrelation induced by the trailing sum and are indicative only.)* The pattern — short windows strongly positive, the 21-day window near zero — is the signature of a **V**: the 21-day window straddles the late-July deceleration and the August re-acceleration and averages them away. The deaths series is positive on **every** window.

### 4.4 Cori-style instantaneous Rt (7-day sliding window, discretised gamma GI mean 15.3 d / SD 9.3 d)

| date | Rt cases | Rt deaths |
|---|---|---|
| 2026-07-26 | 1.55 | 1.58 |
| **2026-07-29** | **1.60 (peak)** | 1.53 |
| 2026-08-02 | 1.46 | 1.26 |
| 2026-08-07 | 1.13 | **1.11 (trough)** |
| **2026-08-11** | **1.10 (trough)** | 1.19 |
| **2026-08-15** | **1.16** | **1.26** |

Rt **bottomed at 1.10 on 11 August and has turned back up**. Because the 15.3-day GI heavily smooths, Cori Rt lags the r-based estimate (1.34–1.40) — but the sign of the turn is unambiguous, and **Rt never went below 1**.

### 4.5 Chow-type change-point scan — and why the window length matters

| scan window | series | break | F | r before → after (per day) |
|---|---|---|---|---|
| 35 d | cases | 2026-07-31 | 84.3 | +0.0434 → +0.0107 |
| 35 d | deaths | 2026-07-29 | 48.9 | +0.0339 → +0.0208 |
| 24 d | cases | 2026-08-01 | 27.9 | +0.0233 → +0.0144 |
| 24 d | deaths | 2026-07-31 | 51.4 | −0.0047 → +0.0260 |
| **18 d** | **cases** | **2026-08-05** | **62.5** | **−0.0331 → +0.0216** |
| 18 d | deaths | 2026-08-05 | 10.5 | −0.0082 → +0.0254 |

The 35-day scan still finds the **late-July deceleration** as the strongest single break; only when the window is shortened to 18 days does the **2–5 August upward break** dominate. That is exactly what the detection-lag literature predicts — formal methods need **3–5 weeks** ([PMC7616874](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/)) — and it means the re-acceleration is established enough to be the reference regime but **not** established enough to be extrapolated with confidence. It also means the prior round's "plateau" reading was not wrong on the data it had; the plateau was real and it lasted ten days.

### 4.6 Provincial decomposition — the re-acceleration is broad-based

Cumulative confirmed cases (deaths) per province on 1 / 8 / 15 August, from the INSP SitRep figures quoted in `spread_summary.json` (N°079, N°086, N°093):

| province | wk to 08-08 cases | wk to 08-15 cases | ratio | weekly log-growth | wk deaths 08-08 → 08-15 |
|---|---|---|---|---|---|
| **Ituri** (84.8 % of cumulative) | 426 | **490** | ×1.15 | +0.140 | 225 → 254 (×1.13) |
| **North Kivu** | 80 | **116** | **×1.45** | **+0.372** | 64 → 91 (×1.42) |
| **Haut-Uélé** | 38 | **40** | ×1.05 | +0.051 | 14 → 18 (×1.29) |
| Tshopo + Bas-Uélé | 2 | 5 | ×2.50 | +0.916 | 1 → 2 |
| **national** | **546** | **651** | **×1.192** | **+0.176** | 303 → 365 (×1.205) |

*(Ituri 3 278 → 3 704 → 4 194 cases and 1 359 → 1 584 → 1 838 deaths; North Kivu 400 → 480 → 596 and 262 → 326 → 417; Haut-Uélé 60 → 98 → 138 and 30 → 44 → 62; Tshopo 7 → 9 → 13; Bas-Uélé 0 → 0 → 1.)*

**Every component is growing, and the two largest are growing at +15 % and +45 %/week.** That is the single most important structural fact of the round: a national rise driven by one province could be dismissed as that province's reporting; a rise in which Ituri, North Kivu and the extension provinces all move the same way cannot.

**The signs have flipped again.** Last round Haut-Uélé was the accelerating component (+55 %/week) and North Kivu had "rolled over". Now **North Kivu is the accelerating component** — 80 → 116/week, concentrated in **Katwa (13 of 25 cases on 12 Aug, 12 of 16 on 13 Aug)** — while Haut-Uélé has decelerated to +5 %/week. Haut-Uélé's deceleration is, however, only partly real: the province reported nothing on 10 August, saw its alert detection fall from 26 alerts (12 Aug) to 5 (13 Aug) to 7 (15 Aug), and had four of five health zones fail to report on 15 August.

**Ituri's own indicators corroborate its +15 %.** Positivity 27.7 % average over 12–15 August on rising volume (§3.2); 41 of the 89 confirmations of 15 August in **Bunia alone**, i.e. the Bunia–Nizi–Mongbwalu–Rwampara corridor is still the engine; 11–12 health zones notifying confirmations per day. **The one counter-signal is the isolation load**: Ituri held 595 patients on 7 August, then 528 (13 Aug), 545 (14 Aug) and 548 (15 Aug), on installed capacity raised from 860 to **991 beds** by the Rwankole (120 beds, 4 Aug), Kasenyi (80 beds, 9 Aug) and Mongbwalu (14 Aug) openings — so occupancy fell from 69.2 % to 55.3 % while confirmations rose 15 %. Part of that is genuine capacity relief; part is that a rising share of cases is ascertained **at death** rather than admitted alive (30 of Ituri's 89 confirmations on 15 August and 31 of 85 on 14 August were deceased). Bambu, Fataki and Nizi were nonetheless still **saturated** on 15 August (Bambu 186 % and Nizi 200 % for confirmed cases on 13 Aug), and North Kivu's suspected-case beds hit **100 %**.

### 4.7 Reads

**Cases: re-accelerating.** The plateau of 26 July – 8 August has broken upward. R7 650, an outbreak record, +20.6 % in eight days; r = +0.020 to +0.023/day on the 7–10-day windows (doubling ~30–34 days); R ≈ 1.34–1.40; Cori Rt turned up from 1.10 to 1.16; the 18-day Chow break at 5 August reverses the sign of r; every province is growing; the geographic footprint expanded to a sixth province. A fifth to a third of the step is ascertainment recovery, so the *rate* is over-stated — but the *direction* is not.

**Deaths: re-accelerating, and slightly faster than cases.** R7 362, also a record, +28.4 % in eight days; r positive on all five windows (+0.0094 to +0.0277/day); Rt 1.11 → 1.26; CFR up 45.5 % → 47.0 %. Mechanically this is what should happen: cases grew through the whole of the first half of August and the case-to-death lag is 1–3 weeks (WHO puts the median onset-to-death interval at **eight days**, with almost half of deaths in the first week of illness). Deaths are therefore **committed to keep rising for one to three more weeks even if cases turn tomorrow** — the single most important asymmetry in the death forecast.

### 4.8 Balance of forces

**Pushing toward a plateau or a peak (downward)**

* **Treatment and isolation capacity genuinely scaled**: Ituri 833 → 860 → **991 beds** (Rwankole 120, Kasenyi 80, Mongbwalu inaugurated 14 Aug); Ituri occupancy 69.2 % → 55.3 %; Simisimi standard CTE under construction in Tshopo; MSF rehabilitating Musienene; 250 blood units received in Ituri on 14 August; a 2 650 kg IOM/WFP airlift into Haut-Uélé on 15 August.
* **Contact follow-up crossed back above the 85 % threshold** on 15 August: **85.3 % (20 791 of 24 383)**, with Ituri at 89.8 % and Tshopo at 100 %, after 82.4–84.2 % on 11–14 August.
* **Alert verification is high and stable** (90–97 % on every day 10–15 August) and investigation of validated suspects ran 80–100 %.
* **A large share of the current step is ascertainment recovery** (§3.3), which cannot compound.
* **North Kivu's own most recent day contradicts its weekly trend**: 8 confirmations from 133 samples on 15 August, a positivity of **6.0 %**, after 19 the day before.
* **Ituri's oldest foci have been burning ~15 weeks** (Mongbwalu since April, Bunia/Rwampara since May) — susceptible depletion and response saturation.
* **Haut-Uélé decelerated hard**, 34 → 40/week after +55 %/week last round, its laboratory now solar-powered and commissioned, 36 security agents assigned to its CTEs and laboratories.
* **South Kivu closed** (66 days, no active contacts).
* **The historical shape**: EVD waves do peak. The Kivu 2018–20 waves peaked at ~14, ~26 and ~19 weeks.

**Pushing toward continued growth or further re-acceleration (upward)**

* **Rt never fell below 1** and has turned back up (1.10 → 1.16); r positive on every window for deaths.
* **Contact identification at 12–18 % of expected** — ~8 contacts listed per case against a 40–60 target, an expected 78 000–118 000 contacts against 24 383 listed (Africa CDC, 10 Aug). The largest single upside force this round.
* **IPC ring coverage at 12–13 %** in the epicentre (21 of 171 rings on 15 Aug), driven by a **decontamination workers' strike**, insecurity, refusals and untraceable addresses.
* **Industrial action is widening**, not narrowing: the Kasenyi CTE did not report on 12 August because of a strike; decontamination workers struck at Nizi on 13–15 August; non-payment of point-of-entry providers in **Ituri, North Kivu *and* Haut-Uélé** caused a strike that deprived six Haut-Uélé points of control of reporting on 15 August; police assigned to the Katwa and Kitatumba CTEs are unpaid.
* **North Kivu is the new accelerating component** (+45 %/week, Katwa hotspot) with the worst fundamentals: **CFR 70.0 %**, IPC scorecards averaging 30–40 % (12.9 % at the Makiso-Kisangani military pavilion, 11.6 % at the William clinic in Tshopo), suspected-case beds at 100 %, suspects in Butembo/Masereka/Vuhovi/Kalunguta isolated in facilities that are **not** transit centres, no ambulance in seven health zones, no transit or treatment centre in four, **14–16 unresolved community incidents at Musienene**, 2 000–2 200 screening refusals a day, 22 cumulative escapes.
* **Geographic expansion has resumed** after two weeks of stability: Bas-Uélé (12 Aug) and Tshopo health zone (13 Aug), 53 → **55 of 151** health zones across **six** provinces.
* **Structural under-reporting in exactly the growing places** (§3.4) — Tshopo non-reporting three days running, Bas-Uélé never reporting, Haut-Uélé four of five zones silent. Their return is a pure upward step.
* **Nosocomial transmission continues**: a newly confirmed health-care provider admitted at Isiro (14 Aug), a Lita hospital physician among Ituri's admissions (15 Aug), 141+ frontline personnel infected in Ituri with 43 deaths.
* **Community obstruction is not resolving**: 8 patients absconded from Ituri's care structures on 15 August; refusal of household decontamination at Rwampara ("chlorinated water brings Ebola"); families carrying off bodies; the head nurse of Apodo (Gombari) assaulted on 15 August; growing insecurity at Baego (Bafwasende, Tshopo); 17 North Kivu health areas classed as problem zones.
* **No BDBV countermeasure** (§3.6) — removes the mechanism most capable of producing a *rapid* peak-and-decline.
* **The forecast base rate is asymmetric to the upside**: all seven models in [PMC7482568](https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/) failed to predict the February-2019 DRC resurgence and "drastically underestimated" the outcome; the Kivu epidemic's three waves grew successively **larger** (907 → 1 104 → 1 477 cases, [PMC8972744](https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/)).

---

## 5. Method: from the read to probabilities

Four-component Monte-Carlo (`simulate()` in `forecasts/turning_points/2026-08-18_turning_point_model.py`, 500 000 draws), because the national curve is a sum of components moving at different speeds and with different reporting quality.

```
                      L0    g0(/wk)   AR(1) target mu     kappa  innov sd  g cap
Ituri                 490   +0.140    N(+0.050, 0.100)    0.45   0.130     0.45
North Kivu            116   +0.372    N(+0.060, 0.150)    0.55   0.270     0.60
Haut-Uele              40   +0.051    N(+0.070, 0.180)    0.50   0.340     0.70
Tshopo + Bas-Uele       5   +0.916    N(+0.120, 0.300)    0.60   0.550     0.90
L_h = sum of components ;  L_0 = 651 ;  g0_national = ln(650/546) = +0.174/wk
```

* Starting levels and starting weekly log-growths are **exactly** the §4.6 decomposition; nothing is invented.
* Each component's log-growth follows an AR(1) toward a path-specific target `mu`, so paths differ in whether the response is gaining or losing. The targets are centred low-positive (+0.05 to +0.12/week) because both the response scale-up (§4.8 down-forces) and mean reversion after a burst argue for deceleration, but their spread (SD 0.10–0.30) keeps a substantial fraction of paths growing faster.
* North Kivu's `kappa` is high and its `g` capped at +0.60/week: a +45 %/week burst off 116 cases/week rarely holds, and the province has already reversed direction twice (week-31 peak of 101, fall to 80, now 116).
* **Reporting artifacts applied to the reported series**: a **10 %/week** backlog/harmonisation-dump hazard (`×exp(+|N(0.25,0.15)|)`) and a **12 %/week** non-reporting hazard (`×exp(−|N(0.16,0.10)|)`) — both calibrated on what actually happened in the last four weeks (one large dump on 22 July, two small ones on 12 and 15 August; Tshopo dark on 2, 4, 7, 13, 14 and 15 August; Haut-Uélé dark on 10 August and four-fifths dark on 15 August; Bas-Uélé never reporting).
* **Deaths** follow an AR(1) (persistence 0.55, innovation SD 0.135) pulled toward the case log-growth lagged **1–3 weeks (uniform)**, starting from `g_d = N(+0.178, 0.08)`/week, with a decaying CFR-drift offset (+0.018, ×0.80/week — the crude CFR is still climbing, 45.5 % → 47.0 %), a **7 %/week** death-backfill hazard and a **7 %/week** swab/burial-throughput shortfall hazard.

Median simulated reported weekly confirmed cases **740 (+1), 830 (+2), 926 (+3), 1 037 (+4)**, 10–90 % band 619–891 at +1 widening to 599–1 771 at +4. Median deaths 435, 522, 618, 719.

Raw simulator output (continued / plateau / peak_decline / reacceleration):

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | .717 / .101 / .099 / .083 | .613 / .163 / .142 / .082 | .540 / .217 / .156 / .087 | .490 / .259 / .158 / .093 |
| deaths | .705 / .075 / .062 / .159 | .588 / .118 / .077 / .218 | .524 / .146 / .091 / .240 | .480 / .166 / .110 / .243 |

### Judgement adjustments applied, and why

1. **`plateau` for cases raised at every horizon (.101/.163/.217/.259 → 0.17/0.24/0.27/0.28).** Two reasons. (a) A weekly-resolution model structurally under-produces `plateau` at short horizons, because at h = 1 the net change and the endpoint direction are the same quantity, so "a substantial change that nets out" cannot exist inside the week — yet the daily series shows exactly such excursions (the 13 August dip to 62 confirmations between 118 on 11 August and 116 on 14 August; North Kivu at 6.0 % positivity on 15 August after 19 cases the day before). (b) §3.3: a fifth to a third of the current step is ascertainment recovery from an unusually suppressed anchor-minus-one week, and recovery steps do not compound, so the very next week is the most likely place for the curve to flatten. Mass drawn from `continued_trend`.
2. **`peak_decline` for cases held down at +1 and +2 (.099 → 0.08; .142 → 0.13).** A clear peak followed by sustained decline, one week after the outbreak's record daily count, with Rt still above 1 and rising, three Ituri CTEs saturated, IPC ring coverage at 12 %, contact identification at 12–18 % of expected and no vaccine, is materially less likely than the simulator's symmetric noise implies. At +3/+4 it is nudged **up** (.156 → 0.17; .158 → 0.20) because four weeks is long enough for the 991-bed Ituri capacity, the recovered 85.3 % contact follow-up and susceptible depletion in the 15-week-old foci to bite.
3. **`reacceleration` for cases raised (.083/.082/.087/.093 → 0.15/0.15/0.14/0.13).** The simulator's hard mean reversion and low component targets understate five documented upside channels: the contact-identification reservoir (§3.4); the pure reporting step available when Tshopo, Bas-Uélé and Haut-Uélé resume; North Kivu's demonstrated capacity to reverse direction; renewed geographic expansion into two provinces with essentially no containment; and the literature base rate that EVD forecast errors in this setting are asymmetric to the upside (all seven models missing the Feb-2019 resurgence; three successively larger Kivu waves). It is shaded **down** with horizon because sustaining growth *above* +19 %/week for a full month is a genuinely high bar.
4. **Deaths' `reacceleration` capped at the case value (.159/.218/.240/.243 → 0.13/0.14/0.14/0.13).** The simulator wants a high death re-acceleration because the death series is intrinsically noisier (62–75 % of confirmed deaths are post-mortem community swabs, and burial throughput is being obstructed) and because the CFR is drifting up. But that extra variance is **noise and detection, not a transmission-regime change**, and the task's coherence rule — a death regime change no more probable than the corresponding case change at the same horizon — binds. `peak_decline` for deaths is additionally held strictly below its case counterpart at every horizon on the lag argument. **This is a genuine suppression of a real risk and is flagged: a death-only step from further retrospective reconciliation is more likely than the 0.13–0.14 `reacceleration` figures imply, with 130 Ituri treatment-centre deaths still awaiting health-zone allocation on 15 August.**
5. **Deaths' `continued_trend` set above cases' at +1/+2 (0.66/0.55 vs 0.60/0.48).** Deaths are *committed* to keep rising: cases grew through the whole first half of August, the median onset-to-death interval is eight days and the case-to-death lag is 1–3 weeks, so the death curve cannot level off before roughly the end of August even if cases turn immediately. By +3/+4 the two converge (0.47/0.43 vs 0.42/0.39) as the lag runs out.
6. **Deaths' `plateau` set close to but below cases' (0.15/0.22/0.26/0.28 vs 0.17/0.24/0.27/0.28).** Deaths are the metric that should level off *next*, once the lagged echo of the August case rise is spent — hence the near-convergence by +4 — but not before cases do.

---

## 6. Final probabilities — DRC (anchor 4 945 cases / 2 325 deaths, 2026-08-15)

| horizon | date | metric | continued_trend | any_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-23 | cases | **0.60** | 0.40 | 0.17 | 0.08 | 0.15 |
| +2 | 2026-08-30 | cases | **0.48** | 0.52 | 0.24 | 0.13 | 0.15 |
| +3 | 2026-09-06 | cases | 0.42 | **0.58** | 0.27 | 0.17 | 0.14 |
| +4 | 2026-09-13 | cases | 0.39 | **0.61** | 0.28 | 0.20 | 0.13 |
| +1 | 2026-08-23 | deaths | **0.66** | 0.34 | 0.15 | 0.06 | 0.13 |
| +2 | 2026-08-30 | deaths | **0.55** | 0.45 | 0.22 | 0.09 | 0.14 |
| +3 | 2026-09-06 | deaths | 0.47 | **0.53** | 0.26 | 0.13 | 0.14 |
| +4 | 2026-09-13 | deaths | 0.43 | **0.57** | 0.28 | 0.16 | 0.13 |

`continued_trend` here means **the renewed ≈ +19 %/week growth persists** — it is the single most likely outcome at +1 and +2 for both metrics. Beyond two weeks a substantial change becomes more likely than not, and among the three change regimes **`plateau` is the most likely at every horizon** (0.17 → 0.28 for cases): the modal way this curve changes shape in the next month is by flattening, not by peaking and not by exploding. `peak_decline` overtakes `reacceleration` only from +3 (0.17 vs 0.14), and even at +4 stands at just 0.20, because Rt is above 1 and rising, IPC ring coverage is at 12 %, contact identification reaches 12–18 % of expected, strikes are widening, and there is no BDBV vaccine.

---

## 7. Leading indicators to watch

1. **Ituri apparent positivity on stable or larger sample volumes** — 32.1 %, 20.1 %, 27.7 %, **30.9 %** on 12–15 August against 20.8–36.8 % on 3–6 August, on volumes of 249–336/day. Two consecutive weeks below ~20 % on ≥250 samples/day would be the first real evidence for `peak_decline`; a sustained move above ~35 % forces `reacceleration` up. Still the highest-signal, lowest-artifact indicator available.
2. **The 7-day trailing sum of confirmed cases** — new record 650 on 15 August. A fall back below ~590 (the 11 August level) is the plateau signal; two consecutive falling weeks would make the turn detectable by formal methods; a move above ~800 is `reacceleration`.
3. **North Kivu's weekly count and Katwa's share** — 80 → 116/week, with Katwa contributing 13 of 25 (12 Aug) and 12 of 16 (13 Aug). Above ~150/week is `reacceleration`; a fall back below ~85/week, confirming the 6.0 %-positivity day of 15 August, is the largest single downside contributor.
4. **Whether Tshopo, Bas-Uélé and Haut-Uélé resume complete reporting** — Tshopo transmitted no alert data on 13, 14 and 15 August; Bas-Uélé never has; four of Haut-Uélé's five health zones did not report on 15 August. Their return will look like growth. **Treat the resulting step as an artifact.**
5. **IPC ring opening in Ituri** — 19/143, 19/163, 23/115, **21/171 (12 %)** on 12–15 August, with the decontamination workers on strike. A return above ~60 % would be the strongest control-side signal available; continuation at 12 % essentially guarantees that transmission chains around confirmed cases stay open.
6. **Contacts listed per confirmed case** — ~8 against a 40–60 target, i.e. 12–18 % of expected (Africa CDC, 10 Aug). Any move above ~20 contacts/case changes the outlook more than any other single number; it also mechanically raises reported cases first.
7. **National contact follow-up and its denominator** — 85.3 % of 24 383 on 15 August, back above the 85 % threshold for the first time in a week but far below INSP's 95 % target, with Haut-Uélé at 61.8 %. Watch the denominator as much as the rate: it moved 16 802 → 24 383 in one day.
8. **The provider-payment dispute** — decontamination workers striking at Nizi (13–15 Aug), the Kasenyi CTE not reporting on 12 Aug, six Haut-Uélé points of control silenced on 15 Aug, unpaid police at Katwa and Kitatumba. This single mechanism degrades transmission control and ascertainment simultaneously and is the most plausible route to a genuine second acceleration.
9. **Ituri isolation load in absolute patients, not occupancy** — 595 (7 Aug) → 548 (15 Aug) on capacity raised from 860 to 991 beds. If patients rise back above ~620 while confirmations rise, the epidemic is genuinely bigger; if patients keep falling while confirmations rise, an increasing share of cases is being found only at death, which is worse news, not better.
10. **Share of confirmations that are already deceased** — 30 of Ituri's 89 (15 Aug), 31 of 85 (14 Aug). A rising share means detection is losing ground to transmission regardless of what the case curve does.
11. **Community-death share of confirmed deaths** — 46.7–74.6 % over 9–15 August. Holding below ~50 % means detection is getting ahead; a rebound above ~70 % means it is not.
12. **New INSP harmonisation footnotes** — the Haut-Uélé cumulative harmonisation (12 Aug), the omitted Makiso-Kisangani case (15 Aug) and the **130 Ituri treatment-centre deaths still awaiting health-zone allocation**. Any of these can break the reported series again.
13. **Security against the response** — the Apodo head nurse assaulted (15 Aug), growing insecurity at Baego (Bafwasende), 17 North Kivu problem health areas, a burial blocked at Epulu. The 2018–20 precedent is that conflict-driven degradation of contact tracing produced the epidemic's second wave.

---

## 8. Key uncertainties

* **How much of the +19 %/week is ascertainment recovery?** Alert investigation went from 49–69 % (4–7 Aug) to 80–100 % (8–15 Aug) and alert volume from 1 141 to 1 730/day. If the recovery accounts for most of the step, the underlying regime is closer to the +6 %/week of the week to 9 August and `plateau` at +1 should be higher than 0.17. Against that, Ituri's positivity *rose* on rising volume, which no pure ascertainment story explains. **This is the largest single uncertainty and it is why `continued_trend` rather than `reacceleration` carries the modal weight.**
* **The deaths read is again the weakest part of the analysis.** The R7 has gone 246 (2 Aug) → 282 (7 Aug) → 362 (15 Aug), a 47 % rise in thirteen days, with 62–75 % of confirmed deaths coming from post-mortem community swabs and 130 Ituri treatment-centre deaths unallocated. Some mixture of the genuine lagged echo of the August case rise, a rising CFR (45.5 % → 47.0 %), swab throughput and reconciliation is at work, and the coherence rule forces the death regime-change probabilities below the case ones (§5, adjustment 4). That is the right rule but it understates a real death-only backfill risk.
* **North Kivu could dominate the national sign either way.** At +45 %/week off 116 cases/week it reaches ~300/week within a month; but its 15 August day was 8 cases at 6.0 % positivity. A province with 70 % CFR, IPC scorecards near 30 %, suspects held in non-transit facilities and 14–16 unresolved community incidents is capable of both.
* **Two provinces are epidemiologically invisible.** Bas-Uélé has transmitted no surveillance data since becoming affected, and Tshopo none for three consecutive days. Growth there would be undetectable until it was large.
* **Detection lag on the turn itself.** The 5 August upward break is ten days old and appears as the dominant break only in an 18-day scan window; the 35-day scan still prefers the late-July deceleration. Formal methods need 3–5 weeks ([PMC7616874](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7616874/)). I am deliberately forecasting inside the window where the statistics cannot yet adjudicate — and last round's plateau reading, made in the same window, was correct for ten days and then wrong.
* **Whether the strikes spread.** Unpaid decontamination workers, point-of-entry providers, treatment-centre hygienists and police now span Ituri, North Kivu and Haut-Uélé. A general stoppage would degrade control and ascertainment simultaneously, and the reported curve would move in a direction that has nothing to do with transmission.
* **No BDBV countermeasure.** With PARTNERS at 60 and EBO-PEP at 41 participants and no vaccine, the decline must come from case finding, isolation, IPC and safe burial alone — slower and more reversal-prone than the vaccine-assisted 2019–20 decline. This is the main reason `peak_decline` is capped near 0.20 rather than pushed higher even at +4.
* **The 28–29 July gap.** Two days remain absent from the daily CSV and are reconstructed from the three-day cumulative increment. This affects the intra-week shape of the late-July comparison weeks, not their totals or any of the August arithmetic.
* **Convention dependence.** §2.5 changes the reference regime from "the current plateau" to "renewed +19 %/week growth". Under last round's convention `any_substantial_change` would read ≈0.9 at every horizon.

---

## 9. How the previous rounds are tracking

| round | what it said | outcome |
|---|---|---|
| **2026-07-28** (anchor 3 200 @ 07-25) | cases `any_substantial_change` 0.38/0.53/0.61/0.66; `peak_decline` capped ≤ 0.22; flagged that an apparent decline for the week to 2026-08-02 should be presumed a harmonisation rebound | **Well calibrated.** The week to 2 August did report an apparent collapse that was ~50 % harmonisation artifact, and its refusal to push `peak_decline` above 0.22 now looks right: the curve has made a new record instead. |
| **2026-08-04** (anchor 3 802 @ 08-02) | modal call `plateau` at +1 (0.39) shifting to `peak_decline` 0.37–0.38 at +2…+4 | **The +1 call was right, the +2…+4 lean was wrong.** Its +2 horizon (week ending 16 August) is resolving as growth, not decline: the R7 is 650 and rising. Its `peak_decline` lean has now been contradicted twice. |
| **2026-08-11** (anchor 4 209 @ 08-07) | reference regime = the high plateau; `continued_trend` modal at +1/+2 (0.57/0.45); `peak_decline` 0.17–0.29 narrowly ahead of `reacceleration` 0.16–0.23; **flagged the dominant artifact risk as "under-reporting deflating the current week … a backlog/recovery step is a live upside risk"** | **The confounder call is vindicated; the direction call is not.** Its +1 horizon (week ending 16 August) resolves at ≈650–665 against an anchor week of 539 — a rise of ~21 %, well outside its ±17 % `continued_trend` band and squarely in its `reacceleration` bucket, to which it gave 0.16. The plateau it took as the reference lasted ten days. Its own §3.3 named the mechanism (alert investigation at 49–69 %, Tshopo dark, provincial blackouts) and its own §7 indicator 9 said "their return will look like growth" — so the round diagnosed the risk correctly and then under-weighted it. **Lesson carried into this round: when the reference regime is set from a two-week-old flattening whose statistical break is not yet confirmable, the tail that reverses it deserves more mass than a mean-reverting simulator gives it.** Its ranking of `peak_decline` slightly ahead of `reacceleration` at +3/+4 was also wrong-signed; this round reverses that ordering at +1/+2 and keeps the two close at +3/+4. Its attribution was again mis-aimed: it named Haut-Uélé as the upside risk, and Haut-Uélé decelerated to +5 %/week while North Kivu — which it had written off as rolled over — accelerated to +45 %. |

---

## 10. What changed since the 2026-08-11 round, and why

| | 2026-08-11 round | 2026-08-18 round | reason |
|---|---|---|---|
| countries assessed | DRC only (40 rows) | **DRC only (40 rows)** | Uganda closed 28 July, `status = ended`; France/Germany single imported cases |
| anchor | 4 209 / 1 916 @ 2026-08-07 (Fri) | **4 945 / 2 325 @ 2026-08-15 (Sat)** | eight further reporting days; six defective CSV tail rows reconciled against INSP N°083–N°093 (§1.2) |
| data defect | four bad tail rows | **six**: 08-05 blank, 08-06 a parser artifact, 08-07 missing, 08-08 mis-dated, **08-12/13/14 deaths column mis-assigned (634/749/777 for 2 184/2 214/2 272)** | new defect class; the naive series shows deaths crashing 2 128 → 634 |
| reference regime | the current **plateau** | **renewed growth at ≈ +19 %/week** | the plateau broke upward: R7 519 → 650, a new record; 118 confirmations on 11 Aug; 18-day Chow break at 5 Aug, r −0.033 → +0.022 |
| case read | peaked ~25–28 July, plateaued, decline not set in | **re-accelerating**: R7 650 (record), r +0.020 to +0.023/day, R 1.34–1.40, Rt 1.10 → 1.16 | §4.2–4.5 |
| death read | plateaued with a V-shaped rebound | **re-accelerating faster than cases**: R7 362 (record), r positive on all five windows, Rt 1.11 → 1.26, CFR 45.5 % → 47.0 % | §4.3, §4.7 |
| decomposition | Ituri −3.4 %/wk, NK −13.1 %/wk, Haut-Uélé **+62.7 %/wk** | **Ituri +14 %/wk, NK +45 %/wk, Haut-Uélé +5 %/wk** — every component growing | signs flipped again; NK (Katwa) took over from Haut-Uélé |
| geography | 53/140 zones, five provinces, stable | **55/151 zones, six provinces** — Bas-Uélé (12 Aug), Tshopo HZ (13 Aug) | expansion resumed |
| dominant artifact risk | under-reporting **deflating** the current week | **ascertainment recovery inflating the step size** (alerts 49–69 % → 80–100 %, volume 1 141 → 1 730/day, contact denominator 16 802 → 24 383) — while Tshopo/Bas-Uélé/Haut-Uélé blackouts still deflate it | the risk the prior round named has materialised, in the direction it named |
| model | three components + flat reference | **four components, AR(1) growth targets, growth reference** | the accelerating component changed identity and the reference regime changed sign |
| cases `any_substantial_change` | 0.43 / 0.55 / 0.62 / 0.66 | **0.40 / 0.52 / 0.58 / 0.61** | similar aggregate, different composition — see next row |
| composition of the change | `peak_decline` (0.17–0.29) ahead of `reacceleration` (0.16–0.23), `plateau` smallest (0.10–0.14) | **`plateau` largest at every horizon (0.17–0.28)**; `reacceleration` (0.13–0.15) ahead of `peak_decline` (0.08) at +1/+2, `peak_decline` (0.17–0.20) narrowly ahead at +3/+4 | the modal way a re-accelerating curve changes shape is by flattening |
| flagged artifact | "a headline 'the DRC outbreak is declining' is premature" | **"the record is real, but the step size is inflated by the reporting system coming back online — and a further apparent jump when Tshopo, Bas-Uélé and Haut-Uélé resume reporting will be an artifact, not transmission"** | §3.3–3.4 |

---

## 11. Self-check

* At every (country, metric, horizon): `continued_trend + any_substantial_change = 1` ✔ and `any_substantial_change = plateau + peak_decline + reacceleration` (±0.01) ✔ — verified programmatically in `self_check()` (**SELF-CHECK PASS**).
* All probabilities strictly interior to (0, 1) ✔ — minimum 0.06, maximum 0.66. No 0.00 and no 1.00 anywhere.
* Death `any_substantial_change` ≤ case value at the same horizon ✔ (0.34/0.45/0.53/0.57 vs 0.40/0.52/0.58/0.61), and additionally `peak_decline` and `reacceleration` for deaths ≤ their case counterparts at every horizon ✔ — all three inequalities enforced in the script's self-check.
* Each regime is an **endpoint** comparison against the current growth trajectory; **no monotonicity imposed** across +1…+4 ✔. `reacceleration` for both metrics is deliberately non-monotone (cases 0.15/0.15/0.14/0.13; deaths 0.13/0.14/0.14/0.13), reflecting that beating +19 %/week gets harder the longer it must be sustained.
* 40 rows for the one assessed country ✔; header exactly `forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability`, identical to `2026-08-11_full.csv` ✔.
* Horizon dates verified to be Sundays (2026-08-23, 08-30, 09-06, 09-13) ✔; `days_from_anchor` = 8/15/22/29 from anchor 2026-08-15 ✔; reporting week-ending = Sunday verified against all eleven AfroWHO weekly bulletin dates in `screened_reports.json` ✔.
* Every outbreak figure quoted traces to `data/processed/*` or `data/*-summaries/*` in this repository ✔; every method parameter cites a web source with a URL and the access date 2026-08-18 ✔; the discretised GI pmf validates at 15.25 d / 9.15 d against the 15.3 / 9.3 target ✔.
* Nothing committed to git ✔ — only `forecasts/turning_points/2026-08-18_full.csv`, `forecasts/turning_points/2026-08-18_turning_point_model.py` and this file were written.
