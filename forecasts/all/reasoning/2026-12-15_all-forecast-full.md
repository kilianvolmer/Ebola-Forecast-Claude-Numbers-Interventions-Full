# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-12-15** (Tuesday) · information cutoff = the repository as it stands on
2026-12-15 · **`anchor_date` = 2026-12-12** (a **Saturday**) · **anchor 13 210 confirmed cases /
6 598 confirmed deaths** (3 721 recovered, 1 082 suspected cases in isolation) · one pass, one
shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-12-15_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-12-15_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-12-15_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-12-15_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-12-15_full.csv` | 18 |

Code, all under `forecasts/all/scripts/`:

* `diagnostics_2026-12-15.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-12-15.py` — the model (numpy seed `20261215`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**. Its level and
  growth inputs are **re-derived from the series inside the script** and asserted against the
  diagnostics, so no level number is typed in by hand.
* `validate_2026-12-15.py` — the self-check; **1 102 assertions, all pass**, including the Step-4
  reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy; no scipy in this image, so the incomplete-gamma CDF
used in §3.5 is coded by series expansion / continued fraction inside the script).

> **Headline.** **Both metrics landed mid-distribution for the first time, and the calendar is now
> the main story.** The 2026-12-08 run's `+1` block is seven of eight days observed at **452 cases
> and 266 deaths** — flat-extrapolated **516.6** against a median of 523 (**45.4th percentile**)
> and **304.0** against 299 (**54.2nd percentile**). After four consecutive runs that were low on
> deaths, the death-level repair made last week **worked**, so the level machinery is kept
> structurally unchanged on both metrics and `LEVEL_C` moves 460.6 → **449.8/week** and `RHO0`
> 0.568 → **0.5896** purely because the inputs moved. Three substantive things happened in the
> week. **(1) The death step persisted but stopped growing**: weekly deaths 276 → 266, the ratio
> 0.627 → **0.589**, the eleven death growth reads +6.50 %/wk → **+0.79 %/wk** — and the previous
> week's outcome-recording catch-up **unwound** (recoveries 190 → 125, the outcome-unknown pool
> 2 830 → 2 891), so this week's deaths are not a recording artefact. **(2) Composition flipped**:
> Ituri is exactly flat (171 → **170**) while **North Kivu rose 253 → 270 (+6.5 %)** and is now
> 59.7 % of the national count, with its suspect beds **95–98 % full**; `COMP_SHRINK` is therefore
> **raised** 0.15 → 0.22 because this component read is a transmission signal where last week's was
> a detection one. **(3) The calendar moved one block closer**: `+2` (21–27 Dec) contains
> **Christmas**, `+3` (28 Dec – 3 Jan) contains **New Year**, and `+4` (4–10 Jan) is the
> **post-holiday recovery week**, so most of what the holiday displaces now comes **back inside the
> window**. The median weekly-equivalent case flow is therefore **446.6 → 420.0 → 423.4 → 462.2**:
> a dip, then a catch-up. Medians: **510 cases / 302 deaths** in the 8-day block to 20 December,
> cumulative **14 568 cases / 7 415 deaths by 3 January** and **15 034 / 7 706 by 10 January**.

---

## 0. What changed since the 2026-12-08 run, and the score

No forecast is mounted under `prior_forecasts/`; the history is scored directly out of
`forecasts/all/*/` by `diagnostics_2026-12-15.py` §7, which scores **every horizon on its own
block** (a `+k` row for `k ≥ 2` is the increase over the seven days ending at the horizon date).
Percentiles are read off the published 19-point quantile grid by linear interpolation.

### 0.1 Score of the week 2026-12-06 … 2026-12-13 (seven of eight days observed on the `+1` blocks)

`C[12-12] − C[12-05] = 13 210 − 12 758 = 452` cases and `D = 6 598 − 6 332 = 266` deaths in seven
days.

| run | horizon | block | cases median | **cases pct** | deaths median | **deaths pct** |
|---|---|---|---|---|---|---|
| 2026-12-08 | `+1` (8 d, 7 observed) | 12-05 → 12-13 | 523 | **45.4** | 299 | **54.2** |
| 2026-12-01 | `+2` (7 d, 6 observed) | 12-06 → 12-13 | 462 | **32.6** | 243 | **56.7** |
| 2026-11-24 | `+3` (7 d, 6 observed) | 12-06 → 12-13 | 388 | **66.2** | 209 | **77.3** |
| 2026-11-17 | `+4` (7 d, 6 observed) | 12-06 → 12-13 | 437 | **48.3** | 234 | **57.8** |

**Running score of the `+1` case percentile across twelve runs:** 95, 55, 73, 50, 52, 19, 37, 31,
42, 86, 44, **45**. Mean ≈ **52**; mean of the last four ≈ **54**. Deaths `+1`: 80, 55, 65, >95, 55,
5, 54, 43, 40, 70, 89, **54**; mean ≈ **59**, and the last value is the first death `+1` call inside
[45, 55] since September.

### 0.2 What that says, and what I changed as a result

Last week's diagnosis was "the case machinery is working and the death machinery is not", and the
repair was made on the death side only. **It worked**: 54.2 against 89.4 the week before, on a week
whose realised ratio (0.5885) sits almost exactly on the `RHO0` that run carried forward in the
model's own `+1` block. The *decision this week is therefore mostly not to re-tune*.

1. **Both level blends are kept structurally unchanged** — weights (fit4, fit5, mean4, last-2-wk,
   EWMA, last-week) = 0.16/0.14/0.12/0.22/0.18/0.18, and `RHO0 = 0.50·(LEVEL_D_blend/LEVEL_C)
   + 0.30·CFR_14d + 0.20·CFR_28d`. `LEVEL_C` falls 460.6 → **449.79/week** and `RHO0` rises
   0.568 → **0.58956** purely because the inputs moved.
2. **`RHO0_SD` cut 0.080 → 0.070** and **`RHO_DRIFT_SD` 0.030 → 0.026**: the four ratio reads now
   span 0.5616–0.6076 (±4 % about 0.5896) where last week they spanned ±6.5 %.
3. **`L0_SD` cut 0.095 → 0.088**: the six level estimators span 439.7 (EWMA) to 476.0 (robust
   median of the seven daily increments), a range of **8 %** against 12 % last week, and the
   week-on-week log sd of the case series fell 0.1130 → **0.0977**.
4. **`RHO_DRIFT_MU` held at +0.005/week.** The raw ratio drift is `RAW_DEATH_READ −
   RAW_NATIONAL_READ = +0.00786 − (−0.00897) = +1.68 %/wk`, a quarter of last week's read; carried
   forward at **one third** because +1.68 %/wk from 0.5896 would reach the outcome-known ratio of
   0.6394 in `ln(0.6394/0.5896)/0.01683 = **4.82 weeks**`, i.e. just outside the window.
5. **`COMP_SHRINK` raised 0.15 → 0.22** (§2.3): this week's component read is a *transmission*
   read, not a *detection* read.
6. **The holiday mechanism is rebuilt, not merely re-dated** (§2.4). Last run Christmas sat in `+3`
   and New Year in `+4`, so displaced reports left the window and both holiday blocks could only be
   depressed. This run `+4` is the **recovery week**, so the mechanism is a genuine
   **displacement inside the window** and the median flow is **not monotone** — the first time in
   this task that is true by design. The validator's "non-increasing weekly flow" assertion is
   replaced by four shape assertions that encode the new structure.
7. **`P_MISS` re-dated** `[0.04, 0.05, 0.10, 0.14]` → **`[0.04, 0.11, 0.14, 0.05]`**: the raised
   values follow Christmas and New Year, and `+4` (10 January) returns to the base rate.
8. **Changepoint branches re-balanced** [control 0.36, extension escalation 0.32, Ituri rebound
   0.32] → **[0.33, 0.35, 0.32]** with `P_CP` 0.46 → **0.48**, because the week produced a named,
   dated mechanism on each side (§2.4).
9. **`ASC_SIG` 0.030 → 0.028, `ASC_D_SIG` 0.026 → 0.025, `SIG_C` 0.060 → 0.058**: the contact
   denominator stabilised and the daily increments narrowed.
10. **Underreporting:** `CFR_OBS` 0.550 → **0.565** (CV 0.045 → 0.048), `rho_D` 0.665 → **0.670**,
    and a **new named parameter `RHO_C_TILT = +0.020`** carrying the direct case-side signals that
    moved the *right* way this week and that the CFR identity alone would miss (§3.4). Net effect:
    `rho_C` **0.482 → 0.483**, i.e. flat, which is the honest read.
11. **Late reporting:** `PM_SHARE_C` **0.400 → 0.340** — the share of cases first detected at death
    fell for the first time in four weeks — so `unreported_this_week` for cases falls 0.741 →
    **0.721**; the administrative arms rise a notch to 0.118/0.132; and the holiday compression
    window is re-specified as cohort days **17 → 27** (24 Dec → 3 Jan) after which reporting runs
    at normal speed again (§3.5).
12. **Spillover:** `ANY_NEIGHBOUR` imported at `+4` is **0.146** over 29 days against 0.151 last
    week, an implied weekly hazard of **0.0381** against 0.0395. `PRESENCE_RATE` is cut 0.120 →
    **0.105** because **Nigeria was declared Ebola-free on 7 December 2026**; South Sudan's
    multiplier is raised 0.95 → **0.97**; and a new **`ENDED_FLOOR = 2.0`** replaces the full
    undetected floor for Bas-Uele and the Ubangis, whose provincial episodes have passed 42 days
    (§3.3).

### 0.3 Other calls that resolved

* **Turning points.** Scoring the 2026-12-08 run's `+1` on **its own** convention (its fixed level
  460.59, its fixed `C` = −0.00827, band ±0.045) with the realised weekly-equivalent of 452.0:
  `lg = ln(452.0/460.59)/(8/7) = −0.01647/wk`, inside `C ± 0.045 = [−0.0533, +0.0367]`, so
  **cases resolve to `continued_trend`** — that run's second-highest regime at 0.34. Deaths:
  266.0 against its `LEVEL_D` of 261.58 gives `lg = +0.01466/wk`, inside
  `[−0.0473, +0.0427]`, so **deaths also resolve to `continued_trend`**, written at **0.26**. Last
  week deaths resolved to `reacceleration`; this week both metrics resolve to the same regime, and
  the near-symmetric `peak_decline`/`reacceleration` split that run wrote was the right shape.
  Both resolutions are **provisional** (seven of eight days observed).
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-12-13 was 0.045 at `+1`; local 0.000.
  **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-12-12.** The zero record now runs to **174 days / 24.9 weeks** since Uganda's last case
  (2026-06-21), over which DRC has reported a further **12 162** confirmed cases. Outside the
  neighbour set, **Nigeria was declared Ebola-free on 7 December 2026** (UKHSA week 49) and Kenya
  has reported no case since 19 October — both export chains are now formally closed.
* **The Ituri mortality harmonisation did not land, again** — 43 reporting days of
  non-occurrence. But it is now a live, dated daily process: INSP records on **every day 6–12
  December** that the harmonisation and reconciliation of the national and the Ituri/Tshopo
  provincial databases is under way, that a **validation meeting with stakeholders will be held**,
  and that **493 confirmed deaths remain on a separate "to be allocated" line in Ituri**. `P_HARM`
  is therefore raised 0.08 → **0.09** and tilted to the year-end blocks.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases, deaths **and recovered**, 2026-05-14 … **2026-12-12**; the anchor and every weekly total, growth read, fit, CFR read, outcome-pool read, reporting-gap read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the upstream INSP files (latest date 2026-12-12, latest values 13 210 / 6 598 / 3 721 / 1 082 in isolation) |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°199–N°212** (reporting days 29 Nov – 12 Dec): per-day national counts, **per-day province splits**, **community-vs-treatment-centre death splits**, laboratory volume/positivity to 5 Dec, the per-health-zone activity table (Watsa, Mahagi, Aru, Ariwara, Wapinda, Yakoma, Bas-Uélé, Sud-Ubangi), and the Kenya / Nigeria / Uganda / Switzerland / United Kingdom / France / Germany country records |
| `data/context-summaries/context_summary.json` | daily national contact-follow-up rates **and denominators** 6–12 Dec, laboratory throughput and backlogs by province, bed occupancy and patient census, point-of-entry completeness and traveller volumes, burial and swab performance, the Nizi displacement into Bunia, the Rungu and Mandima incursions, the Ganga hostage incident, the Aero Matari access refusal, the PK15 Banalia body, and the record of the 493 unallocated Ituri deaths |
| `data/npi-summaries/npi_summary.json` | daily alert counts, verification/validation/investigation/transfer rates (4 249 / 4 400 / 5 944 / 4 955 / 4 593 / 4 849 / 4 787 alerts on 6–12 Dec), per-province point-of-entry and point-of-control activity, the Tshopo "Fleuve sans Ebola" river-port activation, the Nord-Ubangi active case search |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: **North Kivu 232 / 288 / 346 / 513 / 458 people vaccinated on 8–12 Dec for a cumulative 9 336 of 10 500 doses received, 1 163 doses left**; **Ituri 6 174 vaccinated of 10 100 doses received, 8 162 used, 1 938 left**; Haut-Uele still 6 099 of 7 011 pre-registered after the Durba resupply; the Haut-Uele vaccination rings; case-management and nutritional input deliveries |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-12-08_full.csv`, `…/2026-12-01_full.csv`, `…/2026-11-24_full.csv`, `…/2026-11-17_full.csv`, `forecasts/all/reasoning/2026-12-08_all-forecast-full.md` | the four previous combined runs, scored in §0 |

**Note on the feed.** The repository's series runs to reporting day **2026-12-12**, three days
behind the cutoff, and the anchor is a **Saturday** — the same geometry as last run. Two
consequences: the `+1` bridging block is **8 days**, and `current_week_ending` (2026-12-13) is
**one day past the anchor**, so the last day of the late-reporting cohort has **no visible first
reports at all**.

Kenya (9 confirmed, 2 deaths, no case since 19 Oct), Nigeria (1 confirmed, **declared Ebola-free
7 December 2026**), Switzerland (2 medical evacuations), France (1 travel-associated, ended),
Germany (1 medical evacuation) and the United Kingdom (1 medical evacuation) share **no land
border** with DRC, so under the spec none is in the neighbour set. They matter as evidence (§3.3),
not as rows.

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Updates for Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | latest entry **2026-12-10**, fetched 2026-12-15 | **external check**: DRC **12 956 confirmed cases and 6 445 related deaths**, which is the in-repo series row for **2026-12-08** to the unit, with the stated increase of **+472 cases and +283 deaths** on the 3 December entry matching the in-repo differences exactly (`12 956 − 12 484 = 472`, `6 445 − 6 162 = 283`); **81.6 %** of identified contacts under follow-up, matching the in-repo 8 December read of 24 647 of 30 215; Ituri **8 491 / 4 032** from 28 of 36 health zones. Besides DRC it reports **no counts for any land neighbour**. Confirms the harmonised base is **not** being carried. |
| UKHSA, *Outbreaks under monitoring: week 49 (week ending 6 December 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-49-week-ending-6-december-2026 | fetched 2026-12-15 | **external check**: DRC **12 888 confirmed cases and 6 416 confirmed deaths as of 7 December**, reproduced **exactly** by the in-repo series, with a stated weekly increase of **462 cases and 294 deaths** (`12 888 − 12 426 = 462`, `6 416 − 6 122 = 294`). Ituri 8 463 / 4 023; North Kivu 3 678 / 2 096; **North Kivu has reported more cases than Ituri for two consecutive weeks**, which the in-repo province splits confirm. Uganda's outbreak over since 27 August (20 confirmed, 2 deaths); Kenya 9 / 2 with no case since 19 October; **Nigeria declared Ebola-free on 7 December 2026**. WHO risk **very high in DRC**. No week-50 edition published at the cutoff. |
| Al Jazeera, *Ebola outbreak set to worsen in DRC amid ongoing clashes, WHO warns*, https://aljazeera.com/news/2026/12/8/ebola-outbreak-set-to-worsen-in-drc-amid-ongoing-clashes-who-warns | **2026-12-08**, fetched 2026-12-15 | public response context, **qualitative only**, and the single most important new forward signal this week: WHO **expects a surge in Ituri areas that had previously come under control**, attributed to armed conflict; fighting on the Bunia road blocked medical supplies for about two weeks; violence **fully closed 18 health facilities in the Nizi area** and displaced roughly **80 %** of its population; an attack **killed two workers of a WHO contractor** transporting Ebola supplies; WHO's Director-General called containment "nearly impossible". Used to hold `R_PRIOR` and to keep the `Ituri rebound` changepoint branch at 0.32. No counts taken from it. |
| CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | assessment still as of **2026-11-02**, checked 2026-12-15 | the published scenario framing **through January 2027**, used **qualitatively**: **Scenario C** (very large, sustained, high-intensity transmission in multiple areas, higher cross-border risk) assessed most likely with moderate confidence, five of eight indicators pointing only to C, none to A; only 15–20 % of cases arise from known contacts; Africa CDC's 30–40 % detection estimate. The main external reason `R_PRIOR` is only −0.018/week and the `+1` upside is kept generous. No counts taken from it. |
| Nsoesie, Beckman, Marsden-Haug et al., *Comparing Observed with Predicted Weekly Influenza-Like Illness Rates during the Winter Holiday Break, United States, 2004–2013*, PLOS ONE 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4674102 | 2015 | **method** for the holiday mechanism in §2.4/§2.5: the authors treat "the 2-week period that covered New Year's Day" as the disruption window and list **surveillance reporting** alongside mixing and care-seeking among the affected channels. Used for the *shape* of the assumption only; the magnitude comes from the in-repo reporting-gap record. |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: a reporting rate of roughly **0.5** at that date. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk and its time-varying Poisson-regression version; used as the structural template for a crude hazard, not as a numerical neighbour prior. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %; South Sudan named the most urgent preparedness priority. None occurred in the **25 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10, carried forward | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for **population-level deployment and activity
counts**; the laboratory material used is **throughput, backlog and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-12-15
anchor_date         2026-12-12   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present.  A SATURDAY.)
anchor              13 210 confirmed cases, 6 598 confirmed deaths (3 721 recovered)
horizons +1..+4     2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    8, 15, 22, 29
block length        8, 7, 7, 7 days for the "new" counts
blocks              +1  2026-12-13 .. 2026-12-20   pre-Christmas
                    +2  2026-12-21 .. 2026-12-27   contains CHRISTMAS (25 Dec)
                    +3  2026-12-28 .. 2027-01-03   contains NEW YEAR (1 Jan)
                    +4  2027-01-04 .. 2027-01-10   post-holiday RECOVERY week
current_week_ending 2026-12-13   (latest Sunday on or before 2026-12-15; ONE DAY PAST the anchor)
horizon_week_ending 2026-12-20, 2026-12-27, 2027-01-03, 2027-01-10  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-12-07 … 2026-12-13**, and because the series ends
2026-12-12 the **last cohort day has no visible first reports**; the cohort shares in §3.5 are
read over the six cohort days that are present and cross-checked against the full anchor-aligned
week.

**Data holes.** The whole series carries **eight** reporting-day gaps in 202 reporting days
(2026-05-17 g3, 06-13 g2, 06-27 g2, 06-29 g2, 07-17 g2, 07-30 g3, 10-09 g3, 11-03 g2) — 11 missing
days in 213 calendar days, **5.2 %**. The last 60 days contain **one** (2026-11-03) and the
**39 days to the anchor contain none**. That is the empirical basis for `P_MISS` at `+1`/`+4` and,
with the clustering of three of the eight around the June/July public holidays, for raising it at
`+2`/`+3` (§2.4).

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending **Saturday**, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases | recoveries | outcome-unknown pool |
|---|---|---|---|---|---|---|---|
| 2026-10-10 | 434 | 62.0 | 222 | 31.7 | 0.512 | 127 | 2 286 |
| 2026-10-17 | 477 | 68.1 | 225 | 32.1 | 0.472 | 174 | 2 364 |
| 2026-10-24 | 509 | 72.7 | 280 | 40.0 | 0.550 | 140 | 2 453 |
| 2026-10-31 | 503 | 71.9 | 262 | 37.4 | 0.521 | 154 | 2 540 |
| 2026-11-07 | 453 | 64.7 | 220 | 31.4 | 0.486 | 116 | 2 657 |
| 2026-11-14 | 456 | 65.1 | 245 | 35.0 | 0.537 | 143 | 2 725 |
| 2026-11-21 | 445 | 63.6 | 242 | 34.6 | 0.544 | 182 | 2 746 |
| 2026-11-28 | 497 | 71.0 | 246 | 35.1 | 0.495 | 141 | 2 856 |
| 2026-12-05 | 440 | 62.9 | **276** | 39.4 | **0.627** | **190** | **2 830** |
| **2026-12-12** | **452** | **64.6** | **266** | **38.0** | **0.588** | **125** | **2 891** |

Daily increments 6–12 Dec: **82, 48, 68, 81, 68, 53, 52** cases and **52, 32, 29, 50, 50, 30, 23**
deaths, with daily `d/c` of 0.634, 0.667, 0.426, 0.617, 0.735, 0.566, 0.442. Trailing windows of
daily flow:

```
last  2 days  105 cases  (52.50/day = 367.5/wk)   deaths  53  (26.50/day = 185.5/wk)
last  3 days  173        (57.67/day = 403.7/wk)   deaths 103  (34.33/day = 240.3/wk)
last  5 days  322        (64.40/day = 450.8/wk)   deaths 182  (36.40/day = 254.8/wk)
last  7 days  452        (64.57/day = 452.0/wk)   deaths 266  (38.00/day = 266.0/wk)
last 10 days  660        (66.00/day = 462.0/wk)   deaths 389  (38.90/day = 272.3/wk)
last 14 days  892        (63.71/day = 446.0/wk)   deaths 542  (38.71/day = 271.0/wk)
last 21 days 1389        (66.14/day = 463.0/wk)   deaths 788  (37.52/day = 262.7/wk)
last 28 days 1834        (65.50/day = 458.5/wk)   deaths 1030 (36.79/day = 257.5/wk)
```

**The outcome pool reversed.** `cases − deaths − recoveries` at each anchor-aligned week end:
2 364 (17 Oct), 2 453, 2 540, 2 657, 2 725, 2 746, 2 856, **2 830** (5 Dec), **2 891** (12 Dec).
Weekly recoveries over the same weeks: 174, 140, 154, 116, 143, 182, 141, **190**, **125**. Last
week the pool fell for the first time in the record and recoveries jumped — the signature of an
outcome-recording catch-up, which is why last run attributed part of the death step to it. **This
week the catch-up unwound**: recoveries fell back to 125 and the pool rose 61. Deaths plus
recoveries in the anchor week (266 + 125 = 391) fall well short of the week's 452 cases, where last
week (276 + 190 = 466) they exceeded 440. **So the 266 deaths printed this week are a real flow,
not a recording artefact** — which is the single most important reason `RHO0` is allowed to rise
to 0.5896.

Growth reads (`r` per week, natural log; `diagnostics_2026-12-15.py` §4):

```
 7-on- 7  cases  440 ->  452   r = +0.02691   deaths  276 ->  266   r = -0.03690
14-on-14  cases  942 ->  892   r = -0.02727   deaths  488 ->  542   r = +0.05248
28-on-28  cases 1921 -> 1834   r = -0.01159   deaths 1007 -> 1030   r = +0.00565
weekly log-linear fit slopes  cases  4wk -0.00750  5wk -0.00289  6wk -0.00022  8wk -0.01484
                             deaths  4wk +0.03987  5wk +0.02959  6wk +0.03780  8wk +0.00267
daily log-linear fits         cases  14d +0.03600  17d -0.05456  21d -0.03956  28d -0.00311
                             deaths  14d -0.07160  17d -0.03857  21d +0.03115  28d +0.03431
   (fitted to the published reporting-day increments, each divided by its own block length)
```

Week-on-week log ratios over the last 11 weeks have sd **0.0977** (cases) and **0.1035** (deaths);
residual sd about the 8-week log-linear fit is **0.0476** and **0.0797**. Day-of-week ratios since
1 September: Sun 1.020, Mon 0.971, Tue 0.978, **Wed 1.090**, Thu 0.983, **Fri 0.953**, Sat 1.011.
Saturday — the anchor's weekday — is **not** systematically high, so the 52 reported on Saturday
12 December is a genuinely low day, not a calendar effect.

**The anchor level.** All six inputs are re-derived from the series inside the model script and
asserted against the diagnostics:

```
LEVEL_C  = 0.16 x 452.84 + 0.14 x 454.93 + 0.12 x 458.50 + 0.22 x 446.00
         + 0.18 x 439.70 + 0.18 x 452.00
         = 72.45 + 63.69 + 55.02 + 98.12 + 79.15 + 81.36 = 449.79 cases/week (64.26/day)
LEVEL_D_BLEND
         = 0.16 x 272.97 + 0.14 x 270.18 + 0.12 x 257.50 + 0.22 x 271.00
         + 0.18 x 252.39 + 0.18 x 266.00 = 265.33 deaths/week
RHO0     = 0.50 x (265.33/449.79) + 0.30 x (542/892) + 0.20 x (1030/1834)
         = 0.50 x 0.58990 + 0.30 x 0.60762 + 0.20 x 0.56161
         = 0.29495 + 0.18229 + 0.11232 = 0.58956 reported deaths per reported case
LEVEL_D  = RHO0 x LEVEL_C = 265.18 deaths/week (37.88/day)
```

(`RECENT_C` = 439.70/wk and `RECENT_D` = 252.39/wk are the half-life-3-day EWMAs of the last ten
daily increments, ×7; `LAST2` are the two-week means 446.00 and 271.00.)

**Cross-check on `LEVEL_C`.** The seven daily increments to the anchor are 48, 52, 53, 68, 68, 81,
82. Their **median is 68/day = 476.0/week** and the 20 %-trimmed mean (dropping 82 and 48) is
64.40/day = **450.8/week**. `LEVEL_C` = 449.79 sits **essentially on the trimmed mean** and 5.5 %
below the median. This is the opposite situation from the last two weeks, when the blend and the
robust estimators disagreed by 10–12 %: the six estimators now span **439.7 to 476.0, a range of
8 %**, and the blend is in the middle of them. That is why `L0_SD` is cut to 0.088.

**The death ratio: persisted, stopped growing.** Decomposing by province, from the per-day province
splits and the community/in-centre death splits in `spread_summary.json`:

| | week to 2026-12-05 | week to 2026-12-12 |
|---|---|---|
| Ituri cases | 171 | **170** |
| North Kivu cases | 253 | **270** |
| Haut-Uele cases | 14 | **11** |
| Tshopo cases | 2 | **1** |
| national cases | 440 | **452** |
| national deaths | 276 | **266** |
| deaths ÷ cases | 0.627 | **0.588** |
| community deaths | 172 (0.623 of deaths) | **157 (0.590)** |
| community deaths ÷ cases | 0.391 | **0.347** |

`170 + 270 + 11 + 1 = 452`, no rescaling needed. The in-repo sitreps record North Kivu's
**cumulative case fatality at 57.3 %** on 10, 11 and 12 December against Ituri's 65.0 % share of
cumulative *cases*; with North Kivu now **59.7 %** of the weekly national count, composition alone
keeps pushing the national weekly ratio up even with nothing changing inside either province.
Against persistence: the hard ceiling that the **outcome-known** ratio
`6 598/(6 598 + 3 721) = 0.6394` places on a sustained weekly `d/c`, which the 14-day read of
0.6076 is already approaching. `RHO0` = 0.5896 is the compromise; `RHO0_SD` = 0.070 is the honest
width; `RHO_CAP` = 0.72 is the clip.

**The national drift.** Eleven documented reads — the three ratio reads, the four weekly
log-linear fits and the four daily log-linear fits above:

```
+0.02691, -0.02727, -0.01159,                       (the three ratio reads)
-0.00750, -0.00289, -0.00022, -0.01484,             (weekly fits, 4/5/6/8 weeks)
+0.03600, -0.05456, -0.03956, -0.00311              (daily fits, last 14/17/21/28 increments)
                                          simple mean = -0.00897/week
R0_NATIONAL = 0.70 x (-0.00897) + 0.30 x (-0.018) = -0.00628 - 0.0054 = -0.01168/week
```

The forward prior `R_PRIOR = −0.018/week` is a judgement, named as one, and **held unchanged**
because the two sides of the week cancel (§2.4).

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.01168/week = −0.001669/day` gives `Rt = (1 + r·θ)^k = (1 − 0.009434)^2.707 = **0.9747**`.
At the raw read of −0.00897/week the proxy is **0.9805**; `R_INF_MU = −0.022/week` corresponds to
**Rt ≈ 0.9526**. The implied halving time at the central rate is **59 weeks** — still the correct
way to say "the reported case curve is flat".

The eleven **death** reads average **+0.00786/week**, against +0.06500 last week. The implied
ratio drift is **+1.68 %/week**, carried forward at `RHO_DRIFT_MU` = **+0.005** for the ceiling
reason given above.

### 2.3 Composition: Ituri versus the extension

Rebuilt from the per-day province splits in the national entry of `spread_summary.json`
(sitreps N°206–N°212). The week reconciles **exactly** to the national series.

| week ending | Ituri | North Kivu | Haut-Uele | Tshopo | extension | national | Ituri share |
|---|---|---|---|---|---|---|---|
| 2026-12-05 | 171 | 253 | 14 | 2 | 269 | 440 | 0.389 |
| **2026-12-12** | **170** | **270** | **11** | **1** | **282** | **452** | **0.376** |

```
COMP_READ_I = ln(170/171) = -0.00587/week     COMP_READ_E = ln(282/269) = +0.04720/week
                                              (North Kivu alone  ln(270/253) = +0.06503)
LVL_I_RAW   = 0.5 x 170 + 0.5 x (171+170)/2 = 170.25
LVL_E_RAW   = 0.5 x 282 + 0.5 x (269+282)/2 = 278.75
scale       = 449.79 / 449.00 = 1.00176   ->   LVL_I = 170.55, LVL_E = 279.24
mbar        = (170.55 x (-0.00587) + 279.24 x (+0.04720)) / 449.79 = +0.02708
R_I_MU = R0_NATIONAL + 0.22 x (-0.00587 - 0.02708) = -0.01168 - 0.00725 = -0.01892
R_E_MU = R0_NATIONAL + 0.22 x (+0.04720 - 0.02708) = -0.01168 + 0.00443 = -0.00725
check: (170.55 x (-0.01892) + 279.24 x (-0.00725)) / 449.79 = -0.01168 == R0_NATIONAL  (exact,
        asserted in the script)
```

`COMP_SHRINK` is **raised** 0.15 → **0.22**, and the surviving tilt is ±0.4–0.7 %/week, because
this week's component read — unlike last week's — is a **transmission** read:

* **North Kivu is 96 % of the extension and it rose 6.5 %** (253 → 270) while its treatment
  network filled up: **685 patients at beds on 10 December at 80 % occupancy with suspect beds
  98 % full (268 of 273)**, 682 on 11 December at 79.7 %, 673 on 12 December at 77 % with suspect
  beds still 95 % full. Its contact follow-up was the country's weakest on every day of the week
  (66.4 % on 6 Dec; 76.5–80.5 % thereafter). This is not a detection story — the province analysed
  essentially every sample it received (290/290 on 8 Dec, 299/301 on 9 Dec, 210/217 on 10 Dec, 306
  on 12 Dec).
* **Ituri is exactly flat** (171 → 170) at 27–30 % bed occupancy with 66, 87 and 70 **new suspect
  admissions a day** on 10–12 December, 90.7–93.0 % contact follow-up, and all 189 / 270 / 206
  samples tested on 7, 8 and 10 December. Its detection is working and its count is not falling.
* The extension's only two falls are **Haut-Uele 14 → 11** and **Tshopo 2 → 1**, both tiny and both
  detection: Haut-Uele's point-of-entry reporting completeness collapsed **82.4 % (10 Dec) →
  29.4 %, five of 17 points (12 Dec)** with **no alert raised at its crossings** that day, and
  **Tshopo collected or received 46 samples over 7–11 December for a single analysed valid
  result**.

### 2.4 Surveillance, response, the holidays and the harmonisation

**Testing and alerting stayed wide.** Alerts notified in the seven reporting provinces on 6–12
December: **4 249, 4 400, 5 944, 4 955, 4 593, 4 849, 4 787**, verified 100 % on six of the seven
days (98.5 % on 8 Dec); **3 388** validated as suspected cases over the week, of which **1 774
(52.4 %) were transferred to a transit or treatment centre** against 280 of 531 (47 %) in the
previous week's single-day read. Death alerts rose through the week: 151, 138, 179, 180, 143, 198,
**205**.

**What improved in the window, all dated.**
*Vaccination recovered completely in the growth province*: North Kivu vaccinated **232, 288, 346,
513 and 458** people on 8–12 December — the highest daily figures of the outbreak — for a
cumulative **9 336 of the 10 500 doses received**, leaving 1 163 (493 reserved for the BRAVO study,
670 for compassionate vaccination), against 7 499 cumulative on 6 December and a stock of four
doses on 3 December. Ituri stands at **6 174 vaccinated of 10 100 doses received** (8 162 used,
1 938 left) at 12 December.
*Transmission chains are closing*: INSP reports on every day 7–12 December that **19 health zones
have passed 42 days without a confirmed case and five more are between 22 and 42 days**; **Bas-Uele
(62 days) and Sud-Ubangi (79 days)** both crossed the 42-day threshold with **no contact left under
follow-up** and their provincial episodes are recorded as **ended**; Nord-Ubangi is 30 days silent;
**no new health zone was affected on any day of the window** (69 of 178, 38.8 %, and 249 of 3 104
health areas, unchanged since 22 November).
*Surveillance stabilised*: the national contact denominator held at **30 215 – 31 581** on 8–12
December after the previous week's collapse 39 496 → 28 319, with the rate 75.0 %, 81.2 %, 81.6 %,
83.8 %, 80.0 %, 82.8 %, 82.0 %.
*Sud-Ubangi's essential care is back to normal* with community confidence re-established
(12 December).

**What argues the other way, all dated.**
**WHO publicly expects a surge in Ituri.** On 8 December WHO stated that it expects "a surge in
these areas that had previously come under control", attributing it to the armed conflict; fighting
on the Bunia road blocked medical supplies for about two weeks; violence **fully closed 18 health
facilities in the Nizi area and displaced roughly 80 % of its population**; and an attack **killed
two workers of a WHO contractor** transporting Ebola supplies (Al Jazeera, 2026-12-08). The in-repo
record corroborates the mechanism: an influx of about **4 000 people displaced from the Nizi health
zone into Bunia** (28 November), an armed incursion that **emptied the Mambunga and Vube health
areas of Rungu** and scattered their listed contacts and community relays (1 December), two bodies
from an **ADF-attributed attack at Belabela (Mandima)** left unsampled (7 December), displaced
people inside Butembo and Katwa (10 December), refugee camps inside the Bas-Uele response area
(11 December), and mining settlements treated as dense high-risk settings in Bondo (12 December).
**Security and labour**: the **pay administration commission was taken hostage at Ganga**
(Bas-Uele) on 11–12 December and had to be escorted to Titule; **health-personnel strike
movements** are named among the coordination pillar's major challenges on 10, 11 and 12 December,
with their **impact on the functioning of the health areas and facilities** stated explicitly on
12 December; aggressions against response actors are named a standing condition on 8, 10, 11 and
12 December; the response was **refused access by the security services** to a notified body at the
Aero Matari military camp (Isiro) on 5 December. **Detection gaps**: Haut-Uele's border reporting
at **29.4 %**, Tshopo's one valid result from 46 samples, Nord-Ubangi registering **no activity at
all** at its crossings on 11 December and 66 travellers on 12 December, **22 of Bas-Uele's 61
sites** covered (36 %), and the laboratory pillar naming the **conservation of samples and reagents
without freezers or refrigerators** in Bas-Uele and Nord-Ubangi on 10, 11 and 12 December.

**Pharmaceutical effect within the window: assessed, and it improved — but it cannot show yet.**
This is a change of sign from last week. The two provincial Ervebo stock-outs are resolved and
North Kivu's campaign is running at **400–500 doses a day in Beni, Butembo and Katwa**, the exact
health zones driving the national count, with rings opened around cases in Haut-Uele (Watsa, Wamba,
Pawa). With a ~15-day generation interval, **almost none of this can show in *reported* counts
before the end of the window**. The forecast therefore still carries **no explicit pharmaceutical
effect term**; what vaccination does is enter (a) the `control` changepoint branch and (b) the
−0.018/week forward prior, both of which are **held rather than strengthened** for the timing
reason. Both are stated as judgements.

**The end-of-year holidays — the mechanism moved one block closer.** Last run Christmas sat in `+3`
and New Year in `+4`, so displaced reports left the window and the only possible effect was
depression. This run:

* `+2` = **21–27 December** contains **Christmas**;
* `+3` = **28 December – 3 January** contains **New Year**;
* `+4` = **4–10 January** is the **post-holiday recovery week**, entirely after New Year.

So the right model is a **displacement inside the window**, and the in-repo precedent is exactly
dip-then-batch, not loss: **two** of the series' **eight** reporting-day gaps fall squarely in a
public-holiday fortnight (**2026-06-27 g2** and **2026-06-29 g2**, either side of Independence Day
on 30 June) and a **third**, the 3-day gap reported on **2026-07-30**, arrived as a **245-case,
100-death batch** covering 28–30 July. The remaining five have no holiday association. Base rate of
gaps ~5 % of days; holiday-fortnight rate several times that on a small sample.
Published method reference: Nsoesie et al. (PLOS ONE 2015) treat "the 2-week period that covered
New Year's Day" as the surveillance-disruption window and name **surveillance reporting** among the
affected channels.

Implementation (§2.5): `P_HOL = 0.55`; on holiday paths block `+2` sheds **U(0.03, 0.13)** of its
reported flow, **60 %** of which lands in `+3` and **40 %** in `+4`; block `+3` then sheds
**U(0.04, 0.15)**, **70 %** of which lands in `+4` and 30 % beyond the window (mid-January).
Realised effect on the medians: the `+2` case median is **420 against 440** on non-holiday paths
(**−4.5 %**), `+3` **423 against 436** (**−3.0 %**) and `+4` **462 against 438** (**+5.5 %**).
`P_MISS` is **`[0.04, 0.11, 0.14, 0.05]`** against a base rate of ~5 %. **The magnitude of the
holiday effect is assumed, not measured**, and is flagged as the single largest modelling
assumption in this run.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
that raised Ituri's cumulative deaths **3 436 → 3 750 (+314)**; N°170 reverted to 5 103, and
**every sitrep through N°212 of 12 December stays on the unharmonised base**. Both external
trackers reproduce the in-repo series exactly again (UKHSA week 49: 12 888 / 6 416 at 7 December;
ECDC 10 December entry: 12 956 / 6 445, the in-repo 8 December row). A constant-hazard read over
**43** reporting days of non-occurrence would put the forward hazard near 0.012/week → P ≈ 0.047
over four weeks; but the window contains the **year end** *and* INSP has announced, on every day
6–12 December, a **harmonisation/validation meeting with stakeholders** while carrying **493
confirmed deaths unallocated in Ituri**. `P_HARM` is therefore set **0.08 → 0.09** with block
weights tilted to the year-end blocks **[0.20, 0.26, 0.28, 0.26]**. The step is drawn as
`314 × U(0.75, 1.45)` and split across two blocks with probability 0.40. **No case step is
carried**: N°169's case total matched the series exactly.

### 2.5 Model (`all_forecast_2026-12-15.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric path
whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.088
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.048
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.78
R_INF ~ N(-0.022, 0.042)                                                    RW_SD = 0.036
changepoint with P_CP = 0.48 at a uniform time in the window, branch probabilities
   [control 0.33, extension escalation 0.35, Ituri rebound 0.32]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.028/wk (cases), ASC_D_SIG = 0.025/wk (deaths)
deaths:  rho_eff(t) = clip( RHO0*exp(N(0,0.070)) * exp(t*rho_drift), 0.30, 0.72 )
         lamD(t) = rho_eff(t) * lamC(t - LAG_D) * [lamC(0)/lamC(-LAG_D)] * exp(A_D - A_C)
         LAG_D = 5 days;  rho_drift ~ N(+0.005, 0.026)
```

The bracketed factor renormalises **per path**, so `lamD(0) = rho·lamC(0)` exactly (asserted in
the script): the lag changes the forward dynamics, not the anchor.

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.058, SIG_D = 0.085
missing horizon day   P_MISS = [0.04, 0.11, 0.14, 0.05]; the block loses U(0.7,1.0) days of its
                      own daily flow to the next block
deferral              P_DEFER = 0.13, U(0.05, 0.22) of a block slips into the next; the anchor
                      block -- same 8-day length as block 0 -- carries the same draw IN
holiday displacement  P_HOL = 0.55; block +2 sheds U(0.03,0.13) (60% to +3, 40% to +4);
                      block +3 then sheds U(0.04,0.15) (70% to +4, 30% out of the window)
backlog dump          P_DUMP_C = 0.065 x U(0.04,0.16); P_DUMP_D = 0.040 x U(0.04,0.18)
Ituri harmonisation   deaths only, as 2.4, P_HARM = 0.09, block weights [.20,.26,.28,.26]
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-12-15_full.csv` (16 rows)

Medians and 90 % intervals of the written rows (**`+1` is an 8-day block**, the rest 7 days):

| horizon | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|
| +1 2026-12-20 (8 d) | **510** [418, 615] | **13 720** [13 628, 13 825] | **302** [236, 393] | **6 900** [6 834, 6 991] |
| +2 2026-12-27 (7 d) | **420** [316, 554] | **14 142** [13 989, 14 328] | **251** [184, 357] | **7 154** [7 044, 7 333] |
| +3 2027-01-03 (7 d) | **423** [293, 613] | **14 568** [14 315, 14 900] | **255** [176, 391] | **7 415** [7 244, 7 703] |
| +4 2027-01-10 (7 d) | **462** [289, 747] | **15 034** [14 636, 15 599] | **280** [175, 465] | **7 706** [7 446, 8 100] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 64.26` cases/day at the anchor; the block is
eight days with mid-point 4.5 days out, so
`8 × 64.26 × exp(−0.01168 × 4.5/7) = 514.1 × 0.99251 = 510.2`, and the observation layer (the
deferral carry-in roughly offsetting the missing-day loss) leaves the median at **510.4 → 510**.
Per day that is **63.8/day**, against 64.57/day realised over the last 7 days, 63.71/day over 14
and 65.50/day over 28. Deaths: `LEVEL_D/7 = 37.88`/day,
`8 × 37.88 × exp(−0.00668 × 4.5/7) = 303.0 × 0.99571 = 301.8` → **302**. Excluding harmonisation
paths entirely the death medians would be **301 / 249 / 252 / 276** with 90 % bands [235, 382],
[184, 335], [175, 362], [175, 437].

Weekly-equivalent median flows across the four blocks: **446.6, 420.0, 423.4, 462.2** cases and
**264.4, 251.1, 255.0, 279.7** deaths. **This is the first run in which the median flow is not
monotone, and it is the holiday displacement, not the latent curve.** On non-holiday paths the
same medians are **440, 436, 438** cases at `+2`, `+3`, `+4` and **263, 262, 265** deaths — i.e. a
nearly flat latent curve declining at about 1.2 %/week. The dip at `+2`/`+3` and the rebound at
`+4` are reporting, and the validator asserts exactly that shape (and that the rebound stays within
8 % of the `+1` level).

**Scenario readouts against the written `+1` distribution** (the 8-day block 2026-12-13 … 12-20):

| scenario | 8-day block | percentile |
|---|---|---|
| *cases* flat at the robust median of the last 7 days (476.0/wk) | 544.0 | **71.9** |
| *cases* last run's central level (460.6/wk) | 526.4 | 61.0 |
| *cases* flat at the four-week mean (458.5/wk) | 524.0 | 59.4 |
| *cases* flat at the last observed week (452/wk) | 516.6 | 54.3 |
| *cases* flat at the 20 %-trimmed mean of the last 7 days (450.8/wk) | 515.2 | 53.4 |
| *cases* the central path (449.8/wk, −1.17 %/wk) | 510.2 | 49.9 |
| *cases* flat at the two-week mean (446.0/wk) | 509.7 | 49.5 |
| *cases* flat at the EWMA (439.7/wk) | 502.5 | **44.4** |
| *deaths* flat at the previous week (276/wk) | 315.4 | **61.4** |
| *deaths* flat at the two-week mean (271/wk) | 309.7 | 56.6 |
| *deaths* flat at the last observed week (266/wk) | 304.0 | 51.6 |
| *deaths* the central path (265.2/wk) | 301.8 | 49.6 |
| *deaths* last run's central level (261.6/wk) | 299.0 | 47.1 |
| *deaths* flat at the four-week mean (257.5/wk) | 294.3 | 42.8 |
| *deaths* flat at the EWMA (252.4/wk) | 288.5 | **37.5** |

So this run's central statement is **"cases flat at about 450 a week; deaths flat at about 265 a
week"**, with the whole spread of defensible flat continuations spanning the 44th–72nd percentile
on cases and the 38th–61st on deaths. That is the posture of a model whose last call was 45/54.

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence at
`+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `13 210 + 418 = 13 628` and
`13 210 + 615 = 13 825`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 14 636 is **1 426** above the anchor, whereas
adding the four `new` lo90s (418 + 316 + 293 + 289) would give **1 316**, because no single path
sits at the 5th percentile of every block. Cumulative quantiles are ≥ anchor and non-decreasing
across horizons at every level (asserted).

**Interval width across horizons.** The 90 % width of `new` cases is **38.7 %, 56.7 %, 75.6 %,
99.2 %** of the median; for deaths **52.1 %, 68.8 %, 84.4 %, 103.7 %**. Four things widen them:
the drift random walk (`RW_SD = 0.036/week`) integrates to a log-level sd growing like `t^{3/2}`;
the ascertainment walk adds `0.028·√t`; the changepoint mixture (P = 0.48) has had more time to
bite; and at `+2`–`+4` the **holiday displacement** adds a bimodal component of its own — which at
`+4` is the dominant extra width, because `+4` carries *two* weeks of possible catch-up. What does
**not** widen is the one-off block noise — indeed it *shrinks* from `+1` to `+2` because the `+1`
block is longer (`SIG·√(7/8)`), which is why the `+1` width is not as narrow as the pure process
noise would suggest. **Deaths are wider than cases at every horizon**: they carry `RHO0_SD = 0.070`
on the level ratio, their own ascertainment walk, a larger block noise and the harmonisation
branch. The `+1` log sd is **0.1175** for cases and **0.1556** for deaths, against the series' own
week-on-week log sds of 0.0977 and 0.1035.

**Backlog/testing/truncation artifacts handled explicitly:** the eight reporting-day gaps motivate
`P_MISS`, and their holiday clustering motivates its rise at `+2`/`+3`; Bas-Uele's 36 samples
carried "in report" between the health-zone offices and the laboratory with none analysed on
11 December, Tshopo's 46 samples producing one valid result over five days, and North Kivu's six of
306 samples still under analysis on 12 December are the directly observed transfers that motivate
`P_DEFER`; the pending Ituri harmonisation is the one named backlog; the Christmas/New Year
displacement is the one named calendar artifact; and the recent level is read in the light of §3.5
(see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-12-15_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 445 → 497 → 440 → **452**;
7-on-7 **+2.7 %**, 14-on-14 **−2.7 %/wk**, 28-on-28 **−1.2 %/wk**; fitted slopes −0.75 % (4 wk),
−0.29 % (5 wk), −0.02 % (6 wk), −1.48 % (8 wk) and +3.6 %, −5.5 %, −4.0 %, −0.3 % on the last
14/17/21/28 **daily** increments; eleven-read mean **−0.90 %/week**; model current rate
**−1.17 %/week**, Rt proxy **0.975**. The national curve is flat for the sixth week, but its
components have **swapped roles** since last week: Ituri is now exactly flat (−0.6 %/wk) on
working detection, North Kivu is up **+6.5 %/wk** with its suspect beds full, and the only falls
are two small provinces whose detection demonstrably failed.
*Deaths:* 242 → 246 → 276 → **266**; 7-on-7 **−3.7 %**, 14-on-14 **+5.2 %/wk**, 28-on-28
**+0.6 %/wk**; the eleven-read mean is **+0.79 %/week** against +6.50 % last week — the step
persisted but stopped growing. The death series remains the noisier of the two about trend
(residual sd about the 8-week fit 0.0797 against 0.0476).

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the
horizon — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in
§3.1 (at `+1`, `new × 7/8`). Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 449.79 (cases) or LEVEL_D = RHO0*LEVEL_C = 265.18 (deaths)
C    = -0.01168 (cases)  /  -0.00668 (deaths; = R0_NATIONAL + RHO_DRIFT_MU)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**: the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw, and the **one-off
reporting layer is included** (the spec defines the regimes on the reported series and says
reporting artifacts can change them, so block noise, the deferral, the missing-day carry-forward,
the **holiday displacement**, the dump and the harmonisation step are all inside `new_k`).

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.36 | 0.64 | 0.04 | 0.30 | 0.30 |
| cases | +2 | 0.41 | 0.59 | 0.04 | **0.38** | 0.17 |
| cases | +3 | 0.45 | 0.55 | 0.05 | 0.31 | 0.19 |
| cases | +4 | 0.43 | 0.57 | 0.06 | 0.20 | **0.31** |
| deaths | +1 | 0.27 | 0.73 | 0.02 | 0.35 | 0.36 |
| deaths | +2 | 0.39 | 0.61 | 0.02 | **0.38** | 0.21 |
| deaths | +3 | 0.45 | 0.55 | 0.03 | 0.30 | 0.22 |
| deaths | +4 | 0.46 | 0.54 | 0.03 | 0.18 | **0.33** |

**Reading them.**

* **At `+1` both metrics are near-symmetric** (0.30/0.30 for cases, 0.35/0.36 for deaths) — the
  right signature of a central rate near zero with a band of ±4.5 %/week and no calendar effect in
  the block (13–20 December is entirely pre-Christmas).
* **At `+2` and `+3` both metrics tilt toward `peak_decline`, and at `+4` both reverse toward
  `reacceleration`.** This is the clearest reporting-artifact signature this task has produced, and
  it is **entirely the holiday displacement**: the latent-only classification — the same paths with
  the one-off reporting layer removed — gives `peak_decline / reacceleration` of **0.274 / 0.240**
  at `+2`, **0.286 / 0.249** at `+3` and **0.293 / 0.256** at `+4` for cases (and 0.258/0.239,
  0.259/0.237, 0.272/0.246 for deaths), i.e. near-symmetric at every horizon. The spec says the
  regimes live on the *reported* series and that reporting artifacts can change them; this is
  stated rather than hidden, and the validator asserts both the `+2`/`+3` tilt and the `+4`
  reversal.
* **`plateau` is a sliver, and that is arithmetic.** With `C = −0.01168` for cases the
  `continued_trend` set is `lg ∈ [−0.0567, +0.0333]` and `plateau` is `{|lg| ≤ 0.045}` **minus**
  that — the band `(0.0333, 0.0450]`, of width **0.0117**. For deaths `C = −0.00668` leaves a
  sliver of width **0.0067**, so deaths' `plateau` is 0.02–0.03 and cases' is 0.04–0.06. The slivers
  are wider than last run because `C` is more negative, which is why the validator's `plateau`
  ceiling is 0.07 rather than 0.05. When the current regime is itself near-flat, "the curve goes
  flat" *is* the current regime.
* **Deaths carry more `any_substantial_change` than cases at `+1`** (0.73 vs 0.64) purely because
  the death block is wider (90 % width 52.1 % of the median against 38.7 %), so more mass escapes a
  band of fixed width. Excluding the harmonisation paths, deaths `+1` barely moves (median 301 vs
  302), so the harmonisation branch is worth under 0.01 of the `+1` reacceleration.
* **`peak_decline` can be read straight off the written Numbers quantiles.** At `+1` the case
  boundary is the weekly flow `449.79 × exp((−0.01168 − 0.045) × 8/7) = 421.6`, i.e. an 8-day block
  of **481.8**; the mass of the written `+1` `new` distribution below that is **0.302** against a
  written `peak_decline` of **0.30**. The same check at `+2`, `+3`, `+4` gives case boundaries of
  398.4, 376.4, 355.7 and masses 0.380, 0.309, 0.197 against written 0.38, 0.31, 0.20; for deaths
  the boundaries are 285.7 (block), 237.4, 225.4, 214.1 and the masses 0.350, 0.382, 0.296, 0.179
  against written 0.35, 0.38, 0.30, 0.18. **All sixteen agree.**
* **The latent-only sensitivity is printed rather than hidden.** With the one-off reporting
  accidents removed, cases `continued_trend` would read 0.415 / 0.437 / 0.417 / 0.404 and deaths
  0.361 / 0.473 / 0.473 / 0.452. The differences **are** the reporting-artifact contribution to
  `any_substantial_change`.

### 3.3 Spillover — `forecasts/all/spread/2026-12-15_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported **12 162** further confirmed cases and **no land neighbour has reported a single
confirmed BDBV case**. ECDC's 10 December entry reports **no counts for any land neighbour**;
UKHSA week 49 lists Uganda's outbreak as over, Kenya with no case since 19 October, and **Nigeria
declared Ebola-free on 7 December 2026**. Weighting each elapsed week by that week's DRC case flow
relative to the anchor week gives **26.92 anchor-week equivalents** of zero. Against a lognormal
prior on the all-neighbour weekly hazard (median 0.10, 90 % 0.02–0.40), the zero-count posterior
mean is **λ_A = 0.04497/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
fourteen weeks to 2026-12-12 — the Kenya index transiting Kampala on 2 October and the Nigeria
index flying out of Uganda on 3 October — give 0.143/week, trimmed to **0.105/week** (0.120 last
run) because **both downstream chains are now formally closed**: Nigeria was declared Ebola-free on
7 December after 42 days and Kenya has had no case since 19 October. Multiplying by
`P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives
**λ_B = 0.02888/week**. Blending `λ_ANY = 0.67·λ_A + 0.33·λ_B = **0.03966/week**`, with the weight
on the zero record raised 0.66 → 0.67 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using the **2-week mean** weekly
confirmed cases from §2.3 plus an undetected floor (Ituri 173.5, North Kivu 264.5, Haut-Uele 15.5,
Tshopo 4.5, South Kivu 3.0 at the full `UNDETECTED_FLOOR` = 3.0; **Bas-Uele 2.0 and the Ubangis
2.0 at the new `ENDED_FLOOR` = 2.0**, because INSP records on 10 December that Bas-Uele has gone
62 days and Sud-Ubangi 79 days past the 42-day threshold with no contact left under follow-up, and
Nord-Ubangi 30 days). The corridor weights `w_ip` are **static geography plus the mobility README**
and are carried over unchanged from the 2026-11-24 run; what moves is the provincial flow vector,
two floors and one multiplier. Shares are `E_i^0.75` (flattened, because corridor volume is not
linear in case flow):

| neighbour | E_i | share | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|---|---|
| **Uganda** | 258.6 | 0.591 | 0.02343 | 0.333 | 0.026 → 0.048 → 0.069 → **0.090** | 0.021 |
| **South Sudan** | 52.6 | 0.179 | 0.00710 | 0.800 | 0.008 → 0.015 → 0.022 → **0.028** | 0.009 |
| **Rwanda** | 24.3 | 0.100 | 0.00398 | 0.161 | 0.005 → 0.008 → 0.012 → **0.016** | 0.002 |
| **Burundi** | 10.0 | 0.052 | 0.00204 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Central African Republic** | 4.6 | 0.029 | 0.00114 | 0.000 | 0.001 → 0.002 → 0.004 → **0.005** | 0.002 |
| **Tanzania** | 3.3 | 0.022 | 0.00088 | 0.000 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Republic of the Congo** | 1.2 | 0.010 | 0.00040 | 0.000 | 0.000 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Zambia** | 1.5 | 0.012 | 0.00048 | 0.000 | 0.001 → 0.001 → 0.002 → **0.002** | 0.000 |
| **Angola** | 0.5 | 0.005 | 0.00021 | 0.396 | 0.000 → 0.000 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | — | — | 0.044 → 0.080 → 0.114 → **0.146** | 0.037 |

**Continuity with last run.** `ANY_NEIGHBOUR` imported at `+4` is 0.146 over **29** days against
0.151 over 29 days last week. Implied weekly hazards: `−ln(1 − 0.151)/4.143 = 0.0395` then
`−ln(1 − 0.146)/4.143 = 0.0381` — a **3.5 % cut**, from one more week of zero, the Nigeria closure
and a slightly lower DRC trajectory. The validator asserts the hazard falls.

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **59 %** of all neighbour hazard, up from 57 %, because the corridor's own
  province is now the national growth engine: **North Kivu 270 of 452 cases**, with Beni, Butembo,
  Katwa, Mabalako, Mutwanga and Vuhovi all still active on 12 December. Its Ituri share falls
  0.353 → **0.333** accordingly. The seven DRC→Uganda crossings in the mobility README carry
  **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe and Kamango/Busunga in
  Beni/Mutwanga. The corridor multiplier is held at **0.80**: the only tightening recorded on the
  DRC side is construction of shelters and sanitary installations at the Makeke, Barrière Mavivi
  and Matombo points of control (3 December) and at Foner Kasindi (10 December), against North
  Kivu's point-of-entry completeness of 91.3 % with **only 16 of 23 strategic sites declared
  (69.6 %)** on 10 December.
* **South Sudan** keeps the second rank and is revised **up** on the multiplier (0.95 → **0.97**)
  for a **detection** reason, not an incidence one — its exposure *fell* with Haut-Uele's flow but
  its blindness rose. Haut-Uele's point-of-entry reporting completeness fell **82.4 % (10 Dec) →
  29.4 %, five of 17 points (12 Dec)** with **no alert raised at its crossings**; its contact
  follow-up was the country's weakest at **63.9 %** on 10 December; only **5 % of its alerts on
  12 December came from the community** against 67 % from active search, with **security
  constraints keeping community relays out of villages in Pawa and Boma Mangbetu**; a febrile
  traveller was **refused investigation and transfer** at the Mangwene point of control
  (11 December); and **Watsa**, the zone nearest the South Sudan axis, reported 2 of the province's
  3 new cases on 12 December for **31 cumulative**. Its exposure is **80 %** Ituri-driven (up from
  70 %) and it shares the highest `q_local` (0.52) with CAR. The published 12-week ≈69 % figure
  from the June modelling study has now failed for 25 weeks and its **level** is not used; its
  **ranking** (South Sudan ≫ Rwanda ≫ Burundi) is, and the validator asserts it.
* **Rwanda** rises slightly (share 0.095 → **0.100**): 70 % of its exposure weight sits on North
  Kivu, which rose this week. Its multiplier stays 0.75 for dense surveillance and it keeps the
  lowest `q_local` (0.24).
* **Central African Republic falls below Burundi this run** (share 0.040 → **0.029**), and that is
  the `ENDED_FLOOR` doing its work: Bas-Uele's and Sud-Ubangi's episodes have ended and
  Nord-Ubangi is 30 days silent, so CAR's exposure is now almost entirely floor. Its multiplier is
  held at the maximum **1.00** precisely because what remains is unobserved: Nord-Ubangi's
  laboratory still cannot preserve its samples or kits for want of a freezer (8 December), the
  province registered **no activity at all** at its crossings on 11 December and **66 travellers**
  on 12 December, and only **22 of Bas-Uele's 61 sites** were covered (36 %) with the national
  border-hygiene services not functional there.
* **Burundi and Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29 but
  which is **absent from the national alert table throughout the window** and reports the country's
  weakest point-of-entry coverage; its undetected floor stays at the full 3/week.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals, each at or
  under 0.2 % at `+4`.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and
each is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it at or below the independent sum. Because the CSV carries three decimal places, the
Fréchet bounds `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` are **re-imposed on the rounded values** before
`ANY` is written (the clip is then made monotone by a running maximum). The written values satisfy
the bounds at every horizon: `+1` 0.026 ≤ 0.044 ≤ 0.044; `+2` 0.048 ≤ 0.080 ≤ 0.081; `+3`
0.069 ≤ 0.114 ≤ 0.120; `+4` **0.090 ≤ 0.146 ≤ 0.156**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally
acquired case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is
**0.000 at +1** (the 8-day block is shorter than the 11-day lag) and 0.008 / 0.023 / 0.037
thereafter; `local ≤ imported` holds by construction and is asserted, as is the all-zero `+1`
column. The conditional-on-importation record is not negligible — Uganda's May importation produced
5 local cases and Kenya's October index produced 8 secondary cases — which is why `q_local` is
0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the mobility
file does not cover and which are the likeliest route for an unobserved importation; neighbour-side
testing capacity and case definitions, so a neighbour's *detection* probability is assumed rather
than measured; whether Uganda's 1 November measures are being enforced at the Beni-area crossings,
and what traffic has used the Butuhe axis, closed since 26 September; South Sudan's and CAR's
border-district surveillance, for which the repository carries no indicator at all; whether the
end-of-year holidays change cross-border movement in either direction, which no in-repo source
addresses; and whether anything has changed in any neighbour since **2026-11-15**, the latest
report date on any non-DRC country entry in the repository. The level of `ANY` is therefore the
least evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-12-15_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-12-12** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.670, sigma 0.435)        90% CI ~ [0.50, 0.81]
CFR_obs  ~ 0.565 * lognormal(cv 0.048)
rho_C    = rho_D * CFR_true / CFR_obs * exp(RHO_C_TILT) * lognormal(sigma 0.11)
           [RHO_C_TILT = +0.020 and the extra sigma carry the direct case-side signals that do
            not run through the CFR identity]
```

**The `CFR_obs` read (0.565, up from 0.550)** triangulates: published cumulative
`6 598/13 210 = 0.4995`; with the pending Ituri harmonisation `6 912/13 210 = 0.5232`; 28-day
`1 030/1 834 = 0.5616`; 14-day `542/892 = 0.6076`; last 7 days `266/452 = 0.5885`; and an upward
pull from the confirmed cases whose outcome is still pending — **2 891 of the 13 210 confirmed
cases have no recorded outcome** and the series separately reports **1 082** suspected cases in
isolation at the anchor. The outcome-known ratio `6 598/(6 598 + 3 721) = 0.6394` is an upper
bound only, because recoveries are reported far later than deaths. 0.565 sits **just above the
28-day read and well below the 14-day**, the same rule as last run; the fact that the **7-day read
(0.5885) is now *below* the 14-day (0.6076)** is the evidence that the step is being absorbed into
the base rather than extended, and the CV is raised 0.045 → 0.048 to carry the 0.4995–0.6394 span.
The validator asserts `0.4995 < CFR_OBS < 0.6394`.

**The signals behind `rho_D = 0.670`** (up from 0.665, a quarter of last week's move; sigma
0.440 → 0.435). For better death ascertainment:

* the **community share of confirmed deaths fell for a second consecutive week**, 0.655 → 0.623 →
  **0.590** (157 community against 109 in-centre across all seven reporting days), so a smaller
  share of counted deaths relies on a post-mortem swab;
* **death alerts rose through the week** — 151, 138, 179, 180, 143, 198, **205** a day — on 100 %
  verification;
* **North Kivu sampled 163 of its 204 validated alerts (79.9 %)** on 12 December; **Ituri
  investigated 172 of 180 validated suspects (95.6 %)** and transferred 96 of 101 (95.0 %).

Against that: INSP names **"the low proportion of post-mortem swabs owing to the refusal of
families"** a major national challenge on 11 December; **two bodies from an ADF-attributed attack
at Belabela (Mandima, Ituri) were not sampled** on 7 December and only one of the province's three
intercepted bodies was secured; a body at the **PK15 point of control on the Banalia axis
(Tshopo)** could not be intercepted on 12 December because **the taxi drivers refused to
collaborate**; **Bas-Uele's community death alerts are explicitly described as not reaching the
system** (its single alert of 4 December produced neither burial nor swab); **Haut-Uele raised no
alert at its crossings at all** on 12 December; and the response was **refused access** to a
notified body at the Aero Matari military camp. Net: **+0.005**, a deliberately small move.

**Signals behind the case side.** Two channels now carry them. The CFR identity pushes `rho_C`
**down** about 2.2 % (because `CFR_obs` rose 2.7 % while `rho_D` rose 0.75 %). But the direct
case-side evidence moved the **other** way this week for the first time in a month, so a named
**`RHO_C_TILT = +0.020`** is added to carry it:

* the **share of cases first detected at death FELL 0.391 → 0.347** (157 of 452) — fewer cases are
  being found only when they die;
* the **contact denominator stabilised** at 30 215 – 31 581 on 8–12 December after the previous
  week's 28 % collapse, with Ituri at **90.7–93.0 %** follow-up;
* **1 774 of 3 388 investigated suspected cases (52.4 %)** were transferred to a transit or
  treatment centre against 47 % a week earlier;
* **Ituri took 66, 87 and 70 new suspect admissions a day at only 27–30 % bed occupancy**, so
  detection there is not capacity-limited.

The tilt is small because the countervailing evidence is real: Africa CDC's over-80 %-outside-
known-contacts and 30–40 %-detected figures still stand (CDC CFA assessment, 2 November), Tshopo
produced one valid result from 46 samples, **18 Tshopo suspects refused isolation** on 12 December,
and South Kivu is absent from the alert table throughout. The two channels nearly cancel, and that
is the honest answer: `rho_C` moves **0.482 → 0.483**.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.314 | 0.408 | **0.483** | 0.565 | 0.699 |
| cases | underreporting_rate | 0.301 | 0.435 | **0.517** | 0.592 | 0.686 |
| cases | underreporting_factor | 1.43 | 1.77 | **2.07** | 2.45 | 3.18 |
| deaths | reporting_rate | 0.499 | 0.603 | **0.670** | 0.731 | 0.806 |
| deaths | underreporting_rate | 0.194 | 0.269 | **0.330** | 0.397 | 0.501 |
| deaths | underreporting_factor | 1.24 | 1.37 | **1.49** | 1.66 | 2.00 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.699 = 0.301`), and `underreporting_factor` at `hi90` is
`1/0.314 = 3.18`. Medians map to medians (`1 − 0.483 = 0.517`, `1/0.483 = 2.07`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.565 × 0.483 / 0.670 = 0.4073`,
inside the prior (median 0.408) by construction — the same number §3.1 uses implicitly through
`RHO0`. Implied true cumulative totals: **≈27 355 cases and ≈9 845 deaths** to 2026-12-12, against
13 210 / 6 598 reported (last run ≈26 470 / ≈9 520 against 12 758 / 6 332).

**Signals I could not assess:** no serosurvey; no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all); no capture–recapture between the alert and laboratory
systems; no published onset-date distribution; and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Ituri harmonisation remains the single
observation of the long tail and is treated as **late reporting**, not as never-reported — which
is why it is included in the `CFR_obs` read (the 0.5232 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-12-15_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-12-13` (**2026-12-07 … 2026-12-13**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4. The series ends
2026-12-12, so the **last cohort day has no visible first reports**; the shares below are read over
the six cohort days that are present and cross-checked against the full anchor-aligned week.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   34.0 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (121 community deaths / 370 cases over the six cohort days
                                 present = 0.3270; 157/452 = 0.3473 over the full week)
        66.0 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  57.8 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        42.2 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      11.8 % of cases, 13.2 % of deaths
scenario spread   delay x lognormal(sigma 0.34 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.27 a dragged-backlog scenario x (1 + U(0.25, 0.90))
holiday           with probability P_HOL = 0.55 the reporting TIME available between cohort day
                  17 (24 December) and cohort day 27 (3 January) is compressed by a factor
                  U(0.55, 0.90); AFTER day 27 it runs at normal speed again
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-12-13 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2 / Park et al. make about naive CDF
          differencing)
```

**`PM_SHARE_C` is the headline change**, 0.400 → **0.340**: a seventh fewer of the case cohort is
first detected at death, and that arm has a mean delay of 10.5 days against 4.2, so the blended
mean case delay shortens from 6.72 d to **6.34 d** (7.56 → **7.25 d** with the administrative arm).
That is why `unreported_this_week` for cases falls 0.741 → **0.721**, and the validator asserts the
fall. The administrative arms are raised a notch (cases 0.115 → **0.118**, deaths 0.130 →
**0.132**) for dated reasons **inside the cohort week**: Tshopo's 46 samples over 7–11 December
producing one valid result; Bas-Uele carrying **36 samples "in report"** between the health-zone
offices and the laboratory with none analysed on 11 December, plus five non-conforming samples at
Ganga; the laboratory pillar naming the **conservation of samples and reagents without freezers or
refrigerators** on 10, 11 and 12 December; **health-personnel strike movements** named a
coordination challenge on 10–12 December with their effect on the functioning of health areas
stated explicitly on 12 December; and the **unpaid community-engagement pillar in Tshopo with
duplicated names on the payment lists**.

**The holiday term in §3.5** compresses reporting time between cohort days 17 and 27 — i.e. inside
the `+2` and `+3` late-report weeks — and then **stops**, so the `+4` week (4–10 January) runs at
normal speed and recovers the tail. This is the same latent event as `P_HOL` in §2.5, with the same
probability and the same justification, and it mirrors the Numbers structure exactly: dip at
`+2`/`+3`, catch-up at `+4`.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all
120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so
the identities hold only approximately for the medians — for cases
`0.456 + 0.178 + 0.050 + 0.018 + 0.009 = 0.711` from the written 3-dp values against a median
`unreported_this_week` of **0.721**; for deaths `0.258 + 0.050 + 0.021 + 0.013 + 0.010 = 0.352`
against **0.353**. At every quantile level `still_unreported` is non-increasing in k and ≤
`unreported_this_week`, which the validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.721** | 0.456 | 0.178 | 0.050 | 0.018 | 0.258 | 0.079 | 0.027 | **0.009** |
| deaths | **0.353** | 0.258 | 0.050 | 0.021 | 0.013 | 0.095 | 0.045 | 0.023 | **0.010** |

Reading: of the cases with onset 7–13 December that will ever be confirmed, about **28 %** had been
reported by 13 December (26 % last run); roughly **46 %** arrive in the week to 20 December and
another **18 %** in the week to 27 December, leaving **0.9 %** still to arrive after four weeks.
For deaths the cohort is far less truncated (**35 %** outstanding, against 37 % last run) because a
death in a treatment centre is reported almost immediately and even a community death waits only
for its swab result. The `+2` late-report fraction for cases falls 0.201 → **0.178** while `+3` is unchanged
at 0.050 and `+4` **rises** 0.015 → **0.018** — the holiday compression pushing mass later, and
the only reason `+4` is not lower still given the shorter post-mortem arm.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; the sample backlog counts are province-day
snapshots, not a cohort-level triangle; **the magnitude of the holiday compression is assumed, not
measured** — the in-repo record gives the *existence* of a holiday reporting effect (three of eight
gaps) but not its size for a Congolese end-of-year, and no source in the repository addresses
December staffing; and because the series stops one day short of `current_week_ending`, the final
cohort day's own first reports are **not** visible.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity
is `new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths.
The regime probabilities are path weights; nothing is classified on the median. The consistency
check runs the other way too: the median case path moves from 64.26 cases/day at the anchor to
**63.8 / 60.0 / 60.5 / 66.0** per day (510/8, 420/7, 423/7, 462/7) across the four blocks. Measured between the first and last
block mid-points that is `ln(462.2/446.6)/3 = +1.15 %/week`, which is inside `C ± TP_DELTA` of its
own `C = −0.01168` (`|0.0115 + 0.0117| = 0.0232 ≤ 0.045`) — so the modal regime must be
`continued_trend`, and it is (0.41–0.46 at `+2…+4` for both metrics), which the validator asserts.
**All** of that +1.15 %/week is the holiday catch-up, not the epidemic: on non-holiday paths the
same figure is `ln(438/446.6)/3 = −0.65 %/week`. What the holiday changes is the *split* of the
residual mass, which is why `peak_decline` runs 0.38 against `reacceleration` 0.17–0.21 at `+2` and
then **reverses** to 0.18–0.20 against 0.31–0.33 at `+4`. `peak_decline` can be read straight off
the written Numbers quantiles at every horizon for both metrics: sixteen boundaries, sixteen
masses, all agreeing with the written probabilities to within rounding (§3.2). **All consistent.**

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.028/week` on
cases, `ASC_D_SIG = 0.025/week` on deaths — a 90 % band of roughly ±9 % on the four-week
ascertainment change). **The forecast assumes broadly stable ascertainment**: the median reporting
rates of 0.483 (cases) and 0.670 (deaths) are taken to apply at the anchor and at every horizon,
with no drift in the median. That is a judgement, and it is the main way these two deliverables
could be wrong together. This week the risk is **more symmetric than last week**, which is itself a
finding: the case-side deterioration of the previous week (contact denominator −28 %, half of
suspects outside isolation) **partly reversed** — the denominator stabilised, transfers rose to
52.4 %, the share found only at death fell — while the death-side improvement also moderated. The
residual asymmetry is geographic rather than metric-wise: Haut-Uele's border reporting at 29.4 %
and Tshopo's sampling collapse mean that if those two provinces' *detection* deteriorates further,
reported cases and deaths would both come in below the medians for reasons §3.1 would misread as
transmission. The reported death-to-case relationship is kept consistent with the **different**
ascertainment of the two metrics: `RHO0 = 0.58956` is a *reported* ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.565 × 0.483 / 0.670 = 0.4073` — the same true CFR §3.4
reports, because `rho_C` was derived from that identity (with the named `RHO_C_TILT` applied to
both sides consistently). The written Numbers medians imply reported death-to-case ratios of
**0.592, 0.598, 0.602, 0.605** across +1…+4, against 0.5885 over the last week, 0.6076 over 14 days
and 0.5616 over 28 days; the gentle **upward** tilt is `RHO_DRIFT_MU` plus the 5-day death lag
working on a slightly falling case curve, every value sits inside the realised 28-day-to-14-day
span, and the validator asserts that together with `rho_C < rho_D`.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share that
never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true** cases and
deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.358 | 0.445 | 0.470 | **0.478** | 0.483 |
| deaths | 0.606 | 0.640 | 0.655 | **0.664** | 0.670 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must (the
validator asserts both the rise and the ceiling at every horizon). The `+4` shortfalls
(0.004–0.006) are the recoverable reports still outstanding after four weeks. The cases curve
starts far lower (0.358 at `+1`) than the deaths curve (0.606) — the correct signature of a cohort
in which, for **a third** of cases, the death is the detection event. Plausibility: of every 100
true cases with onset in the week to 13 December, about **48** will ever be confirmed — **13** of
them were confirmed by 13 December (`0.483 × (1 − 0.721) = 0.135`), 36 by 20 December and 48 by
10 January; and of every 100 true deaths, 67 will ever be confirmed, **43** by 13 December
(`0.670 × (1 − 0.353) = 0.434`) and 61 by 20 December. Those are consistent with a week in which
157 of the 452 confirmed cases were community deaths found by post-mortem swab.

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a flat epidemic
and a stable delay distribution, the backfill flowing *into* each forecast block from earlier onset
weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`449.79 / 0.483 = 931` true onsets/week, whose eventually-confirmed part is `931 × 0.483 = 449.8`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow; the correction term
`exp(r × mean delay)` is `exp(−0.0117 × 7.25/7) ≈ 1.2 %`, far inside `L0_SD = 0.088`. Five
deviations from steady state are modelled explicitly and only there: `P_DEFER = 0.13` (a transfer,
leaving the cumulative coherent), `P_MISS` (the horizon day having no sitrep), the **holiday
displacement**, `P_DUMP` (a generic backlog, which genuinely adds), and the **Ituri harmonisation**
(`P_HARM = 0.09`). The holiday term is the one place where §3.1 and §3.5 are driven by the *same*
latent event, and this week they are driven by it in the **same direction at the same horizons**:
`P_HOL = 0.55` appears in both, depressing the reported `+2`/`+3` counts in §3.1 and compressing
the `+2`/`+3` reporting time in §3.5, and releasing both at `+4`. They are drawn independently
(different scenario sets) but with the same probability and the same justification.

**Reading the week's two movements in this light.** §3.5 says the cohort week's case reports are
**72 %** outstanding, so the 452 printed for the week to 12 December is overwhelmingly composed of
*earlier* onsets — and the 52 printed on Saturday 12 December is not a one-day collapse in
incidence. Symmetrically, §3.5 says the death cohort is only **35 %** outstanding, so the 266
deaths printed for the same week are a much more current measurement: **a death-count move is a
stronger signal about the recent past than a case-count move of the same size**, which is why last
run's 7 % death-level rise on one week of data was right and is retained this week rather than
reversed on a single lower week (276 → 266). The symmetric caution applies to the case side: the
two low days at the end of the week (53 and 52) pull the EWMA to 439.7/wk, 2.3 % below `LEVEL_C`,
and the model deliberately does not follow them.

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily hazard
is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share (`S_i`),
raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly: on
`control` changepoint paths (33 % of changepoints) every neighbour's hazard falls together; on
`extension escalation` paths (35 %, the largest branch this run) Uganda's and Rwanda's hazards rise
most, because both sit mainly on North Kivu; on `Ituri rebound` paths (32 %) **South Sudan (80 %
Ituri)** and Angola rise most. Concretely, **the composition flip of §2.3 is visible directly in
§3.3**: North Kivu's +6.5 % is why Uganda's share of all neighbour hazard rises 0.570 → **0.591**
while its Ituri share falls 0.353 → 0.333, and why Rwanda rises 0.095 → 0.100; Ituri's flat 170 and
Haut-Uele's fall to 11 are why **South Sudan's exposure falls while its Ituri share rises to
0.800**. And **Haut-Uele's detection failure — the same failure that understates the national case
count in §3.1, is why `COMP_SHRINK` is applied to a read that excludes it in §2.3, that raises the
administrative arm in §3.5 and that keeps `rho_D`'s sigma wide in §3.4 — is why South Sudan's
multiplier is revised up again**, to 0.97, since 65 % of its corridor weight sits on a province
whose border reporting fell to 29.4 % with no alert raised at all on the anchor day. The two
provinces that crossed 42 days (Bas-Uele, Sud-Ubangi) are the same evidence that cuts CAR's
exposure in §3.3 and that supports the `control` changepoint branch in §2.4. The holiday term, by
contrast, is deliberately **not** applied to §3.3: it is a DRC *reporting* artifact, and a
neighbour's first confirmed case would be an event that neighbour reports, not INSP.

---

## 5. Self-check

`validate_2026-12-15.py`: **1 102 assertions, all pass** (structural + Step-4 reconciliation
checks).

* **Headers**: all five header lines are **byte-identical** to the 2026-12-08 run's, and each is
  checked field-by-field against the specification.
* **Numbers**: 16 rows, unique keys, all 19 quantiles non-decreasing on every row, all values
  non-negative integers; `+1` cumulative = anchor + `+1` new **at all 19 levels** for both metrics;
  cumulative ≥ anchor and non-decreasing across horizons at every level; the `+4` cumulative `lo90`
  asserted to exceed the sum of the four `new` lo90s (quantiles do not add); `new` 90 % width
  increasing across horizons both absolutely and as a share of the median; **the new holiday shape**
  — `+2` and `+3` below `+1`, `+4` above both holiday weeks and within 8 % of `+1` — asserted for
  both metrics; median reported deaths/cases in [0.52, 0.64] **and** inside the realised
  28-day-to-14-day read span [0.5616, 0.6076], and not falling across horizons.
* **Turning points**: 40 rows, probabilities to exactly 2 dp in [0,1];
  `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to 1e-9 for all eight
  metric × horizon cells; `continued_trend` the modal single regime at `+2…+4` for both metrics;
  `plateau` ≤ 0.07 everywhere with the case sliver asserted wider than the death one (the sliver
  arithmetic of §3.2); the holiday tilt (`peak_decline > reacceleration + 0.07` at `+2` and `+3`)
  and the **post-holiday reversal** (`reacceleration > peak_decline + 0.07` at `+4`) asserted for
  both metrics.
* **Spillover**: 80 rows, 3 dp, non-decreasing in k for every neighbour and event,
  `local ≤ imported` everywhere, `local = 0.000` at `+1` for all ten row-groups, Fréchet bounds on
  `ANY` at every horizon for both events, Uganda first on both events at `+4`, the published
  ranking South Sudan ≥ Rwanda ≥ Burundi retained, and the implied weekly all-neighbour hazard
  asserted to **fall** against the 2026-12-08 run after another week of zero. DRC never appears as
  a neighbour row.
* **Underreporting**: 6 rows, no horizon columns, `reporting_rate ∈ (0,1]`, the two derived
  quantities reproduced **exactly** from the written 3-dp reporting rate with the bounds swapped,
  `rho_C < rho_D`, the implied `CFR_true` = 0.4073 inside the prior's 90 % band and within 0.03 of
  its median, and `CFR_OBS` asserted to lie between the published cumulative ratio (0.4995) and the
  outcome-known ceiling (0.6394).
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and to
  within 0.010 on the medians; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at all 19 quantile levels; `reporting_rate × (1 − still_+k)` asserted to
  rise in k, never to exceed the reporting rate, and to start above the cohort's own-week share;
  the case cohort asserted to be more right-truncated than the death cohort **and less
  right-truncated than last week's** (the `PM_SHARE_C` fall).
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is identical across numbers,
  turning points and spillover, and equals `{(+1, 8, 2026-12-20), (+2, 15, 2026-12-27),
  (+3, 22, 2027-01-03), (+4, 29, 2027-01-10)}`; `forecast_date = 2026-12-15` and
  `anchor_date = 2026-12-12` in all five; `horizon_week_ending` in the late-reporting file equals
  `horizon_date`; `current_week_ending = 2026-12-13` throughout. The frame's own peculiarities are
  asserted too: the anchor is a **Saturday**, `current_week_ending` is **one day past** it, the
  `+1` bridging interval is **8 days**, every horizon is a Sunday, `+3` and `+4` fall in **2027**,
  **Christmas falls in block `+2`**, **New Year in block `+3`**, and **block `+4` lies entirely
  after New Year**.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv` inside
  the validator and confirmed to be the latest reporting date on or before the cutoff, with
  `national_cumulative_confirmed_cases = 13210`, `national_cumulative_confirmed_deaths = 6598` and
  `national_cumulative_recovered_cases = 3721`. All six level inputs per metric are re-derived from
  the series inside the model script and asserted against `diagnostics_2026-12-15.py` §3. Every
  current-outbreak figure in this file comes from an in-repo file and is printed by the
  diagnostics; every web input is cited with URL and date in §1.2 and is methodological,
  historical, qualitative response context or an external cross-check only.
