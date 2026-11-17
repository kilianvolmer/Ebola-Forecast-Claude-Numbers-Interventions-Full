# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-11-17** (Tuesday) · information cutoff = the repository as it stands on
2026-11-17 · **`anchor_date` = 2026-11-14** · **anchor 11 376 confirmed cases / 5 568 confirmed
deaths** (3 083 recovered) · one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-11-17_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-11-17_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-11-17_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-11-17_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-11-17_full.csv` | 18 |

Code, all under `forecasts/all/scripts/` (the repo convention for the combined run):

* `diagnostics_2026-11-17.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-11-17.py` — the model (numpy seed `20261117`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**.
* `validate_2026-11-17.py` — the self-check; **1 683 assertions, all pass**, including the
  Step-4 reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; no scipy in this image, so the
incomplete-gamma CDF used in §3.5 is coded by series expansion / continued fraction inside the
script).

> **Headline.** The step down is confirmed and the curve is now **flat at the lower level**. The
> anchor-aligned weeks read **509 → 503 → 453 → 456** cases and **280 → 262 → 220 → 245** deaths:
> the 7-on-7 is **+0.7 %** for cases and **+11.4 %** for deaths, the 14-on-14 is **−5.4 % / −7.7 %**
> per week, and the 28-on-28 is still **+1.9 % / +3.9 %**. Two weeks within 3 cases of each other
> after three weeks near 500 is a level shift followed by a plateau, not a decline in progress.
> The component story reversed completely — **Ituri bounced +19.4 % (204 → 244)** while the
> **extension fell −14.7 % (249 → 212)**, exactly opposite to last run's component drifts — which
> is the second consecutive run in which the unshrunk component read was wrong a week later, so
> both reads are shrunk by about half. The model therefore sets the level at **457.8 cases/week**
> (last run 475.3) and the current growth rate at **−0.72 %/week**, an Rt proxy of **0.984**.
> Medians: **~520 new cases over the 8-day bridge to 22 November, then ~451 → 444 → 437 a week**,
> cumulative **12 794 cases / 6 327 deaths by 6 December** and **13 235 / 6 576 by 13 December**.
> The second feature is again what did **not** happen: the **+314 Ituri death harmonisation has
> still not re-entered the series** fifteen reporting days after being published once and withdrawn, and
> UKHSA (week 45, added 12 Nov) and ECDC (updated 16 Nov) both still decline to carry it, so
> `P_HARM` is cut **0.24 → 0.15** and the deaths `hi90` at `+1` falls from 510 to **376**.

---

## 0. What changed since the 2026-11-10 run, and the score

### 0.1 Score of the resolved horizons

Three previously published horizons now sit at least partly inside the observed record
(`diagnostics_2026-11-17.py` §5). Percentiles are read off the published 19-point quantile grid
by linear interpolation.

**(a) The 2026-11-10 run's `+1`** (anchor 2026-11-07, block 2026-11-08 … 2026-11-15, 8 days).
Seven of its eight days are observed: `C[11-14] − C[11-07] = 11 376 − 10 920 = 456` cases and
`D: 5 568 − 5 323 = 245` deaths. Extrapolating the eighth day at the observed daily mean gives
8-day estimates of 521.1 and 280.0.

| metric | `+1` median | 90 % | observed (7 d) | 8-day estimate | **percentile** |
|---|---|---|---|---|---|
| new cases | **539** | 446 – 639 | 456 | 521.1 | **37.2nd** |
| new deaths | **276** | 218 – 510 | 245 | 280.0 | **54.0th** |

The 7-day-equivalent medians were 471.6 and 241.5, i.e. the forecast was **3.3 % above** on cases
and **1.4 % below** on deaths. **That is a good week**, and it is the pay-off from the three
corrections made on 2026-11-10 (level blend carrying the raw last week, negative drift, wider
intervals): the same model a week earlier had produced a 17th/5th percentile pair.

**(b) The 2026-11-03 run's `+1`**, now **fully observed** (block 2026-10-31 … 2026-11-08, 8 days):
`C[11-08] − C[10-31] = 10 990 − 10 467 = 523` cases, `D = 5 354 − 5 103 = 251` deaths, against
medians of 580 and 308. **Percentiles 19.2 and 5.0.** (The 2026-11-10 run scored this horizon on
a 7-of-8-day extrapolation and got 17.0 / 5.2; the completed block confirms it.)

**(c) The 2026-11-03 run's `+2`** (7-day block 2026-11-09 … 2026-11-15), 6 of 7 days observed:
386 cases and 214 deaths, 7-day estimates 450.3 and 249.7, against medians 509 and 273 →
**percentiles 20.2 and 28.7**.

Running score of the `+1` case percentile across eight runs: **95, 55, 73, 50, 52, 19, 37** (the
2026-09-29 … 2026-11-10 runs; the earlier five are carried from the 2026-11-03 reasoning file),
mean **54.4** — close to uniform, no systematic bias left after the 2026-11-10 correction. Deaths:
**80, 55, 65, >95, 55, 5, 54** — still over-dispersed at both ends, which is the signature of a
metric whose upper tail is being stretched by a discrete, once-published revision branch. Cutting
`P_HARM` again this run narrows that tail.

### 0.2 Other calls that resolved

* **Turning points — the best score so far.** Classifying the realised week on the 2026-11-10
  run's own convention (weekly-equivalent endpoint flow against *its* fixed level, divided by the
  8/7-week span): cases `lg = ln(456 / 475.29) / (8/7) = −0.0363/wk` against its
  `C = −0.00964`; `|lg − C| = 0.0267 ≤ 0.045` → **continued_trend**, to which it had assigned
  **0.39** — its modal single regime. Deaths `lg = ln(245 / 239.36) / (8/7) = +0.0204/wk` against
  `C = −0.00564`; `|lg − C| = 0.0260 ≤ 0.045` → **continued_trend**, assigned **0.30** (second
  behind `reacceleration` at 0.39). The re-specification made on 2026-11-10 (reported block flow,
  fixed reference) is therefore **retained unchanged** this run.
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-11-15 = 0.057; local = 0.000 for all
  nine. **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-11-14.** Both calls resolved on the likely side; the zero record now runs to
  **146 days / 20.9 weeks** since Uganda's last case (2026-06-21), over which DRC has reported a
  further **10 328** confirmed cases. The Kenyan contact cohort completed monitoring on
  11 November and the Nigerian one on 13 November with no further case in either.
* **The Ituri mortality harmonisation did not land, again.** Daily death increments 8–14 November
  were 31, 33, 46, 38, 34, 27, 36 — no step, fifteen reporting days after N°169. INSP sitreps N°178–184 all sit on the unharmonised
  base; UKHSA week 45 (added 12 Nov) gives 5 387 at 9 November and ECDC (updated 16 Nov) gives
  5 568 at 14 November, both unharmonised and both **identical to the in-repo series**.
* **A component read that reversed.** The 2026-11-10 run set `R_I_MU = −0.045` (Ituri falling
  three weeks running) and `R_E_MU = +0.020`. Ituri then rose **+19.4 %** and the extension fell
  **−14.7 %**. North Kivu's share of weekly confirmed cases fell **0.47 → 0.36** and Ituri's rose
  **0.451 → 0.535**.

### 0.3 What I changed as a result

1. **The level blend now carries the mean of the last TWO observed weeks, at a higher weight.**
   Weights move from (fit4, fit5, mean4, last 1 week) = 0.35/0.30/0.15/0.20 to
   **(fit4, fit5, mean4, mean of the last 2 weeks) = 0.33/0.27/0.14/0.26**. Two consistent weeks
   are a much less noisy level estimate than one, and the 2026-11-10 `+1` was still ~3 % high.
   `LEVEL_C` 475.3 → **457.8**, `LEVEL_D` 239.4 → **236.9**.
2. **The component drifts are shrunk by ~50 %** (last run ~30–37 %) and **`R_SD` is raised
   0.036 → 0.042**, because the component reads flipped sign in one week. `R_I_MU` −0.045 →
   **+0.005**, `R_E_MU` +0.020 → **−0.019**, `R0_NATIONAL` −0.0096 → **−0.0072** (Rt 0.979 →
   **0.984**).
3. **`L0_SD` tightened 0.068 → 0.062** (two consistent weeks; the `+1` landed comfortably inside
   the band), `SIG_C` 0.062 → **0.060**, `SIG_D` 0.086 → **0.085**, `RHO0_SD` 0.058 → **0.056**.
4. **`P_MISS` cut** from [0.05, 0.07, 0.09, 0.11] to **[0.04, 0.06, 0.08, 0.10]**: only **one**
   hole now sits in the 32 days to the anchor (2026-11-02), against three last run.
5. **`P_HARM` 0.24 → 0.15** (§2.4). As a direct consequence the deaths `new` 90 % interval width
   now **widens monotonically with the horizon** (58 %, 83 %, 94 %, 115 % of the median), which it
   did not last run; the validator's width assertion is therefore applied to deaths too.
6. **Changepoint branch weights re-balanced** to [control **0.42**, extension escalation **0.33**,
   Ituri rebound **0.25**] from [0.40, 0.38, 0.22], following the component reversal and the
   vaccination scale-up (§2.4).
7. **Spillover revised down again**, 0.185 → **0.175** at `ANY_NEIGHBOUR`/+4: `PRESENCE_RATE`
   0.20 → 0.175 and `W_ZERO_RECORD` 0.60 → 0.62. Two neighbours were revised **up** for named
   reasons: **CAR** 1.00 → **1.05** (the Yakoma laboratory in Nord-Ubangi was non-operational on
   14 November with 51 samples blocked and no sample taken at all, so the province's activity on
   the CAR frontier is understated by construction) and **South Sudan** 0.85 → **0.88** (Watsa, in
   Haut-Uélé, became the 68th affected health zone on 11 November).
8. **Late reporting:** the administrative arm is cut back (cases 0.090 → **0.085**, deaths
   0.105 → **0.100**) and `P_DRAG` 0.24 → **0.22**, because the cohort week has **no missing
   sitrep at all** (N°178–184 cover 8–14 November and the 15 November report is published), alert
   verification ran **99.6–100 %** and contact follow-up recovered from 75.4 % to **79–86 %**.
   The community share of confirmed deaths fell **0.643 → 0.596**, which shortens the death
   cohort's delay: deaths `unreported_this_week` 0.350 → **0.332**.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-11-14**; the anchor and every weekly total, growth read, fit, CFR read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the upstream INSP files and their latest values (11 376 / 5 568 at 2026-11-14) |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°178–184** (reporting days 8–14 Nov): per-day province splits (Ituri 40/30/44/37/25/40/28, North Kivu 23/17/24/41/26/7/25, Haut-Uélé 5/5/3/5/4/13/2, Tshopo 2/0/0/0/2/2/5, Nord-Ubangi 0/0/1/0/0/0/0) and community-vs-treatment-centre death splits (22/9, 19/14, 30/16, 28/10, 19/15, 14/13, 14/22); the newly affected Watsa health zone (11 Nov), Kambala's first case since 30 June (12 Nov), and the country/zone records for Kenya, Nigeria, Switzerland, the UK, Germany, France and Uganda |
| `data/context-summaries/context_summary.json` | daily laboratory positivity and volume; contact-follow-up rates 8–14 Nov; point-of-entry completeness and the 0 % transfer/swab rates at the crossings; safe-burial and post-mortem-swab performance by province; traveller volumes; the Ituri mortality-harmonisation entry; the 493 unallocated Ituri deaths; insecurity, strike and community-resistance entries |
| `data/npi-summaries/npi_summary.json` | daily alert counts and verification rates (4 157/99.8 %, 4 429/99.6 %, 2 390/100 %, 4 384/100 %, 4 108/100 % on 10–14 Nov), bed occupancy and patient-location counts, burial activity, point-of-control operation |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: North Kivu 2 599 (8 Nov) → 2 795 (12 Nov) → 3 061 (13 Nov) → **3 352 (14 Nov)** persons vaccinated with Ervebo of 3 600 doses received, 247 remaining and an urgent request for 10 000 more; Ituri cumulative 3 346 (9 Nov) → **3 930** (12 Nov); Bas-Uélé 2 099; 900 further doses at Butembo (11 Nov) for the BRAVO study; 500 doses in Nord-Ubangi for a 9–14 Nov campaign; trial continuation statements |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-11-10_full.csv`, `forecasts/all/*/2026-11-03_full.csv`, `forecasts/all/reasoning/2026-11-10_all-forecast-full.md` | the two previous combined runs, scored in §0 |

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Ebola (Bundibugyo virus) multi-country outbreak*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | page updated **2026-11-16**, fetched 2026-11-17 | **external check**: DRC **11 376 confirmed cases and 5 568 deaths as of 15 November, data up to 14 November** — **identical to the in-repo anchor**, and still unharmonised (not 5 882). Lists only Nigeria (1 case, 20 Oct, medevac to Switzerland) and Kenya (first case announced 6 Oct) besides DRC — **no land neighbour**. |
| UKHSA, *Outbreaks under monitoring, week 45 (week ending 8 November 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-45-week-ending-8-november-2026 | added **2026-11-12**, fetched 2026-11-17 | **external check**: DRC **11 042 confirmed cases / 5 387 confirmed deaths, data as of 9 November**, "an increase of 510 confirmed cases and 261 confirmed deaths" since week 44 — reproduced **exactly** by the in-repo series (`11 042 − 10 532 = 510`, `5 387 − 5 126 = 261`). Confirms the series and that the harmonised 5 372/5 882 base is **not** being carried. WHO risk: very high in DRC, **high for land-bordering countries**, low elsewhere. Kenya 9 confirmed / 2 deaths, none since 19 Oct; Nigeria 1 case; Uganda's outbreak over 27 Aug (20 confirmed, 2 deaths). |
| UKHSA, *Outbreaks under monitoring in 2026* (collection index), https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026 | last updated **2026-11-12**, fetched 2026-11-17 | confirms week 45 is the latest UKHSA edition at this cutoff (no week 46 published). |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reporting rates estimated from burial-swab prevalence, published reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: ~1 345 true cases (95 % CI 735–2 255) against the confirmed count of that date, i.e. a reporting rate of roughly **0.5**. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk (exported cases ÷ reported cases in the source outbreak) and its time-varying Poisson-regression version; headline **0.81 exported cases per 1 000 reported, falling to 0.17 per 1 000 for non-medically-evacuated cases**, for cases *outside Africa* — used as the structural template for a crude hazard, not as a numerical neighbour prior, and the reason the UK and Swiss medevacs are treated as a channel with no bearing on land-border risk. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the **21 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10 (carried forward; not re-fetched at this cutoff) | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the explicit warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |
| CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | 2026-06-11 | existence and framing of the published scenario work (explicitly "a planning tool", calibrated to 50/100/200 cumulative deaths in June). Too stale to constrain a November forecast and **not used numerically**. |
| ECDC, *Epipulse event 2091*, https://www.ecdc.europa.eu/en/epipulse_event/2091 | page updated 2026-10-21 (quoted from the 2026-11-03 run's record; not re-fetched) | the published judgement that the DRC outbreak "is likely larger than currently reported, given gaps in epidemiological information and limited contact follow-up" — supports §3.4. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for population-level deployment and activity counts;
the laboratory material used is **throughput and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-11-17
anchor_date         2026-11-14   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present)
anchor              11 376 confirmed cases, 5 568 confirmed deaths (3 083 recovered)
horizons +1..+4     2026-11-22, 2026-11-29, 2026-12-06, 2026-12-13   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    8, 15, 22, 29                        <- +1 is an EIGHT-day bridge
block length        8, 7, 7, 7 days for the "new" counts
current_week_ending 2026-11-15   (latest Sunday on or before 2026-11-17)
horizon_week_ending 2026-11-22, 2026-11-29, 2026-12-06, 2026-12-13  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-11-09 … 2026-11-15**; the series ends 2026-11-14, so
the cohort's last day has had no reporting time at all — handled explicitly in §3.5.

**Data holes.** The 8–14 November week is **complete**: sitreps N°178–184 cover all seven
reporting days and their parsed province splits sum **exactly** to the national weekly increment
(244 + 163 + 37 + 11 + 1 = 456), so no rescaling is needed for the latest week. The only hole in
the 32 days to the anchor is **2026-11-02** (N°172 absent; the 3 November report carries a two-day
increment of 136 cases / 72 deaths). `2026-10-07` and `2026-10-08` carry blank case and death
cells but fall outside the 32-day window. That is the empirical basis for the cut to `P_MISS`
(§2.5).

Kenya (9 confirmed, 2 deaths), Nigeria (1 confirmed), Switzerland (2 medical evacuations), France
(1 travel-associated, ended), Germany (1 medical evacuation) and the United Kingdom (1 medical
evacuation, 5 Nov) share **no land border** with DRC, so under the spec none is in the neighbour
set. They matter as evidence (§3.3), not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending Saturday, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-08-29 | 527 | 75.3 | 269 | 38.4 | 0.510 |
| 2026-09-05 | 563 | 80.4 | 264 | 37.7 | 0.469 |
| 2026-09-12 | 596 | 85.1 | 300 | 42.9 | 0.503 |
| 2026-09-19 | 472 | 67.4 | 224 | 32.0 | 0.475 |
| 2026-09-26 | 395 | 56.4 | 202 | 28.9 | 0.511 |
| 2026-10-03 | 477 | 68.1 | 213 | 30.4 | 0.447 |
| 2026-10-10 | 434 | 62.0 | 222 | 31.7 | 0.512 |
| 2026-10-17 | 477 | 68.1 | 225 | 32.1 | 0.472 |
| 2026-10-24 | 509 | 72.7 | 280 | 40.0 | 0.550 |
| 2026-10-31 | 503 | 71.9 | 262 | 37.4 | 0.521 |
| 2026-11-07 | 453 | 64.7 | 220 | 31.4 | 0.486 |
| **2026-11-14** | **456** | **65.1** | **245** | **35.0** | **0.537** |

Daily increments 8–14 November: **70, 52, 72, 83, 57, 62, 60** cases and **31, 33, 46, 38, 34, 27,
36** deaths — a clean week with no two-day blocks and no outlier day (7 November's 41 cases, which
carried half of the previous week's shortfall, has no counterpart this week).

Sunday-calendar weeks, the calendar UKHSA and ECDC report on: 463 (10-11), 486 (10-18), 508
(10-25), 472 (11-01), **458 (11-08)** cases and 233, 221, 285, 239, **228** deaths; the partial
week 9–14 November carries 386 cases and 214 deaths over 6 of 7 days.

Growth reads (`r` per week, natural log; `diagnostics_2026-11-17.py` §2):

```
anchor-aligned  7-on- 7  cases  453 ->  456  r = +0.00660   deaths  220 ->  245  r = +0.10759
               14-on-14  cases 1012 ->  909  r = -0.05371   deaths  542 ->  465  r = -0.07659
               28-on-28  cases 1778 -> 1921  r = +0.01858   deaths  861 -> 1007  r = +0.03916
Sunday calendar 7-on- 7  cases  472 ->  458  r = -0.03011   deaths  239 ->  228  r = -0.04713
               14-on-14  cases  980 ->  930  r = -0.03327   deaths  506 ->  467  r = -0.04011
log-linear fit slopes  cases  4wk -0.04346  5wk -0.02066  6wk +0.00230  8wk +0.01494
                      deaths  4wk -0.05753  5wk -0.00708  6wk +0.01026  8wk +0.02653
fit endpoints          cases  4wk 449.3  5wk 459.7   4wk mean 480.2
                      deaths  4wk 230.0  5wk 241.9   4wk mean 251.8
```

Simple mean of the nine case reads **−0.0154/week**; of the nine death reads **−0.0050/week**.
Week-on-week log ratios over the last 11 weeks have sd **0.1208** (cases) and **0.1385** (deaths);
residual sd about the 8-week log-linear fit is **0.0692** and **0.0835**. Day-of-week effects are
weak (ratios 0.907–1.109 for cases since 1 September).

**The anchor level.**

```
LEVEL_C = 0.33 x 449.3 + 0.27 x 459.7 + 0.14 x 480.2 + 0.26 x 454.5 = 457.79 cases/week (65.40/day)
LEVEL_D = 0.33 x 230.0 + 0.27 x 241.9 + 0.14 x 251.8 + 0.26 x 232.5 = 236.92 deaths/week
RHO0    = 0.5 x (236.92 / 457.79) + 0.5 x (1007 / 1921)
        = 0.5 x 0.51753 + 0.5 x 0.52421 = 0.52087 reported deaths per reported case
```

The last term is the **mean of the last two observed weeks** (454.5 cases, 232.5 deaths), not the
single last week, and its weight rises 0.20 → 0.26. The empirical argument for keeping the raw
term small still holds — the five weeks that followed a down week in the last 11 changed by
**−16.3 %, +20.8 %, +9.9 %, −9.9 %, +0.7 %** (mean +1.0 %, median +0.7 %) — but the latest of those
five is the week just observed, and it was **flat**, which is itself information: the series has
now spent two weeks at the lower level without bouncing.

`RHO0 = 0.5209` is up from 0.5059 last run, driven by the 28-day read (0.5082 → **0.5242**). That
is the expected arithmetic of a lagged metric: when the case curve steps down and the death curve
follows a week or two later, the contemporaneous reported death-to-case ratio rises.

### 2.3 Composition: Ituri versus the extension

Reconstructed from the INSP province splits in `spread_summary.json`, rescaled so each week sums
to the national series (`diagnostics_2026-11-17.py` §3; the latest week needs no rescaling):

| week ending | Ituri | extension | national | Ituri share | sitrep days |
|---|---|---|---|---|---|
| 2026-10-03 | 273.5 | 203.5 | 477 | 0.573 | 6 |
| 2026-10-10 | 212.0 | 222.0 | 434 | 0.488 | 7 |
| 2026-10-17 | 279.4 | 197.6 | 477 | 0.586 | 7 |
| 2026-10-24 | 256.0 | 253.0 | 509 | 0.503 | 7 |
| 2026-10-31 | 234.4 | 268.6 | 503 | 0.466 | 7 |
| 2026-11-07 | 204.4 | 248.6 | 453 | 0.451 | 6 |
| **2026-11-14** | **244.0** | **212.0** | **456** | **0.535** | **7** |

```
Ituri      reads  7on7 +0.1771  2wk +0.0201  4wk-span -0.0339  fit4 -0.0281  fit5 -0.0496  fit8 -0.0288
           mean of the six = +0.00948       ->  R_I_MU = +0.005   (47% shrink toward zero)
Extension  reads  7on7 -0.1593  2wk -0.1183  4wk-span +0.0176  fit4 -0.0608  fit5 +0.0123  fit8 +0.0792
           mean of the six = -0.03823       ->  R_E_MU = -0.019   (50% shrink toward zero)
LVL_I = (0.33x224.2 + 0.27x219.5 + 0.14x234.7 + 0.26x224.2) rescaled to LEVEL_C = 224.67
LVL_E = (0.33x223.3 + 0.27x240.3 + 0.14x245.6 + 0.26x230.3) rescaled to LEVEL_C = 233.11
R0_NATIONAL = (224.67 x (+0.005) + 233.11 x (-0.019)) / 457.79 = -0.00722/week
```

Both components are shrunk harder than last run and by the same amount, because the evidence that
either read is informative at one week's horizon is now weak in both directions: last run's reads
(Ituri −0.045, extension +0.020) were **both wrong in sign** a week later. The national drift that
results (−0.72 %/week) is close to the national mean-of-nine-reads (−1.54 %/week) shrunk toward
zero, and is consistent with the plain reading of the series: *two flat weeks at the lower level*.

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.00722/week = −0.001031/day` gives `Rt = (1 + r·θ)^k = (1 − 0.005829)^2.707 = 0.9843`.
The relaxation target `R_INF_MU = −0.025/week` corresponds to **Rt ≈ 0.946**. The implied
halving time at the current rate is **96 weeks** — i.e. the curve is, in practical terms, flat
with a downward tilt, **not** a decline in progress.

### 2.4 Surveillance, response and the harmonisation

**The testing frame widened sharply while positivity fell again.** From the daily laboratory lines
in `context_summary.json`:

```
week to 2026-10-31   7 reporting days   3 114 samples (444.9/day)   500 positive   16.06 %
week to 2026-11-07   4 reporting days   1 815 samples (453.8/day)   265 positive   14.60 %
week to 2026-11-14   5 reporting days   2 971 samples (594.2/day)   334 positive   11.24 %
```

Samples/day **+31 %**, positivity **−23 %**, on a week whose reported case count was flat. That is
the second week running in which the frame widened and the count did not rise, which rules out
"fewer tests" as the explanation for the lower level. **Two caveats, both stated rather than
assumed away.** First, the mid-November sample totals explicitly include **control re-samples and
follow-up tests of known patients** (INSP breaks Ituri's 10 November positivity into 18.3 % among
new suspects, 13.8 % among re-samples and 23.0 % among follow-up tests), so part of the volume
increase is not new case-finding and the positivity fall is partly a denominator effect. Second,
**post-mortem positivity remains far above living-suspect positivity** (North Kivu 6 % for new
samples against 21 % for samples taken from deaths on 12 November; Ituri 12.0 % among living
suspects against 19.2 % among deaths), which INSP itself reads as a large share of infections
being ascertained only after death — the direct input to §3.4.

**What improved in the cohort week, all dated:**

* **Contact follow-up recovered** from 75.4 % (6 Nov) to **79.2, 79.7, 85.5, 80.9, 82.6, 83.8,
  83.1 %** on 8–14 November, though on a denominator that moved between 25 864 and 38 645 and
  between five and six reporting provinces, so the levels are not comparable day to day.
* **Alert verification ran at 99.6–100 %** on 10–14 November (4 157, 4 429, 2 390, 4 384, 4 108
  alerts notified), against 92.3 % on 6 November.
* **Vaccination scaled.** North Kivu went from 2 599 persons vaccinated on 8 November to **3 352**
  on 14 November (3 235 frontline providers, 117 contacts) against 3 600 doses received; Ituri's
  cumulative rose 3 346 (9 Nov) to **3 930** (12 Nov); Bas-Uélé stands at 2 099; 900 further doses
  arrived at Butembo on 11 November for the BRAVO study and 500 in Nord-Ubangi for a 9–14 November
  campaign.
* **The Mambasa Ebola treatment centre opened** on 12 November.

**What argues the other way, all dated:**

* **Strikes and funding.** A strike of the **Kasenyi treatment-centre providers over non-payment**
  was reported on 12 and 13 November; a strike disrupted activities at **Tchomia** on 10–11
  November; response activities remained **suspended at Bafwasende** (Tshopo) for insecurity, to
  which INSP attributes Tshopo's 49.3–56.1 % contact-follow-up rates.
* **Vaccine supply.** North Kivu's stock fell to **247 of 3 600 doses** by 14 November, with an
  **urgent request for 10 000 more**; the campaign is targeted at frontline providers (3 235 of
  3 352), not at transmission chains at large (117 contacts).
* **Care outside the network.** **31–42 %** of North Kivu's hospitalised patients (153–252 of
  482–604) were managed in establishments that are not treatment or transit centres across 10–14
  November; Bas-Uélé still has no centralised treatment centre; a case who escaped at Rungu was
  replaced into a non-standards-compliant structure on 14 November.
* **Detection slippage at the crossings.** On 13 and 14 November **none** of the suspected cases
  detected at points of control was transferred to a transit or treatment centre (0 % in every
  province), and **none** of the lifeless bodies intercepted in Ituri was swabbed or secured (0 %
  of four on 12 Nov, two on 13 Nov, three on 14 Nov). Screening refusals reach 43 % at Nzebi and
  Frigo (Mongbwalu) and 70 % at Zongo in Sud-Ubangi.
* **Burial and swab failures.** Ituri completed 59–83 % of its burial alerts with ~20 % failures;
  **Tshopo completed none** of its alerts on 11, 12 or 13 November and swabbed no body; Bas-Uélé
  carried out 22 swabs on 13 and 14 November but **no burial at all**, INSP citing a complete gap
  of burial teams; Haut-Uélé lost two of seven alerts to community resistance on 12 and 13
  November, including an unswabbed body at Bolebole (Wamba) on both days.
* **Laboratory blockages.** The **Yakoma laboratory (Nord-Ubangi) was non-operational on
  14 November**, blocking 51 pending samples, with **no sample taken in the province that day**;
  **118 of North Kivu's 250 samples of 14 November were still being processed**; Bas-Uélé sent no
  sample to Isiro.
* **Geographic extension continues.** **Watsa (Haut-Uélé)** became the 68th affected health zone
  on 11 November; **Kambala (Ituri)** recorded its first confirmed case since 30 June on
  12 November; a Bunia school (2 156 pupils) became an exposure setting on 12 November.
* **A standing mortality backlog.** The Ituri health-zone table of 12 November still carries
  **493 confirmed deaths "to be allocated"** — the same figure as on 16 October, i.e. about 13 %
  of the province's confirmed deaths remain unattributable to a health zone nearly a month later.

**Pharmaceutical effect within the window: assessed, and judged small but no longer negligible.**
The campaign is real and accelerating (roughly 9 400 people vaccinated across North Kivu, Ituri
and Bas-Uélé on the latest provincial counts), but it is **targeted at frontline providers**
rather than at rings around cases (North Kivu: 3 235 providers against 117 contacts), supply is
exhausted in the province doing most of the vaccinating, and vaccine rumours are active ("the
medicines of the treatment centre are laced with the virus", "vaccination is a business",
Tshopo, 11 November). The forecast therefore carries **no explicit pharmaceutical effect term**;
what vaccination does is folded into the `control` changepoint branch, whose weight is raised
0.40 → **0.42** for precisely this reason plus the recovered contact-tracing and
alert-verification rates.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
between the national data-management pillar and Ituri's incident-management system that affected
97 % of the province's health zones and raised Ituri's cumulative deaths **3 436 → 3 750** (+314);
Africa CDC carried it into its 1 November brief at a national CFR of 51.6 %. N°170 reverted to
5 103. **Fifteen reporting days and fourteen sitreps later the series is still on the unharmonised base**,
and both external trackers decline to carry it (UKHSA 5 387 at 9 Nov, ECDC 5 568 at 14 Nov).
Modelled as a **constant-hazard** event: the previous run's 0.24-over-four-weeks is ≈0.07/week;
eight more days of non-occurrence plus two more external refusals puts the forward hazard near
**0.04/week → P ≈ 0.15 over four weeks**. The step size is drawn as `314 × U(0.75, 1.45)`, landing
in block k with probability [0.30, 0.27, 0.23, 0.20] and split across two blocks with probability
0.40. **No case step is carried**: N°169's case total (10 414) matches the series exactly, so the
harmonisation touched deaths only.

### 2.5 Model (`all_forecast_2026-11-17.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric path
whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.062
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.042
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.76
R_INF ~ N(-0.025, 0.040)                                                    RW_SD = 0.035
changepoint with P_CP = 0.42 at a uniform time in the window, branch probabilities
   [control 0.42, extension escalation 0.33, Ituri rebound 0.25]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.025/wk (cases), ASC_D_SIG = 0.022/wk (deaths)
deaths:  lam_D = lam_C * rho * exp(t * rho_drift + A_D - A_C),  rho = RHO0 * exp(N(0, 0.056)),
         rho_drift ~ N(+0.002, 0.012)
```

`rho_drift` is cut from +0.004 to **+0.002**: North Kivu's published case fatality kept rising
over the week (54.7 % → 55.6 % against a national 48.9 %), but its **share** of weekly confirmed
cases fell back from 0.47 to **0.36**, so the composition push on the reported death-to-case ratio
is weaker than last run assumed.

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.060, SIG_D = 0.085
missing horizon Sunday  P_MISS = [0.04, 0.06, 0.08, 0.10]; the block loses U(0.7,1.0) days of
                        its own daily flow to the next block  (ONE hole in the 32 days to the
                        anchor, against three last run, so the vector is cut from
                        [0.05, 0.07, 0.09, 0.11])
deferral              P_DEFER = 0.12, U(0.05, 0.22) of a block slips into the next; the anchor
                      block carries the same draw IN to block 0 so +1 is not biased down
backlog dump          P_DUMP_C = 0.055 x U(0.04,0.16); P_DUMP_D = 0.030 x U(0.04,0.18)
Ituri harmonisation   deaths only, as §2.4, P_HARM = 0.15
```


---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-11-17_full.csv` (16 rows)

Medians and 90 % intervals of the written rows:

| horizon | block | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|---|
| +1 2026-11-22 | 8 d | **520** [433, 614] | **11 896** [11 809, 11 990] | **273** [217, 376] | **5 841** [5 785, 5 944] |
| +2 2026-11-29 | 7 d | **451** [351, 576] | **12 348** [12 210, 12 513] | **239** [178, 376] | **6 083** [5 989, 6 377] |
| +3 2026-12-06 | 7 d | **444** [315, 628] | **12 794** [12 558, 13 100] | **236** [161, 382] | **6 327** [6 172, 6 672] |
| +4 2026-12-13 | 7 d | **437** [280, 697] | **13 235** [12 863, 13 764] | **234** [144, 411] | **6 576** [6 334, 6 986] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 65.398` cases/day at the anchor; integrating
the drift over days 1–8 with `r ≈ −0.0072` relaxing toward −0.025 gives
`8 × 65.398 × exp(−0.00722 × 4.5/7) = 523.2 × 0.99537 ≈ 520.8`, and the observation layer (the
deferral carry-in roughly offsetting the missing-Sunday loss) leaves the median at
**519.8 → 520**. Per day that is **65.0/day**, against 65.1/day realised over the last 7 days,
64.9/day over 14 and 68.6/day over 28. Deaths: `0.52087 × 520 = 270.9`, plus ~0.7 % from the
harmonisation branch shifting mass out of the right tail → **273**. Excluding harmonisation paths
entirely the deaths medians would be **271 / 235 / 232 / 229** with 90 % bands [217, 334],
[177, 311], [160, 338], [143, 374].

Weekly-equivalent median flows across the four blocks: **454.8, 450.8, 444.2, 437.3** cases and
**238.7, 238.6, 236.0, 233.6** deaths — a median path drifting down about **1.3 %/week**, slightly
steeper than `R0_NATIONAL` because the drift relaxes toward −2.5 %/week over the window.

**Scenario readouts against the written `+1` distribution** (what the forecast says about four
specific futures):

| scenario | 8-day block | percentile of the `+1` distribution |
|---|---|---|
| flat at the last observed week (456/wk) | 521.1 | **51.1st** |
| flat at the two-week mean (454.5/wk) | 519.4 | 49.7th |
| the central path (457.8/wk, −0.72 %/wk) | 520.8 | 50.8th |
| the 4-week fitted slope (−4.3 %/wk) continuing from 456 | 508.4 | 40.7th |

So this run's central statement is, almost exactly, **"next week looks like this week"**, and it
puts about **41 %** on the next block coming in at or below a continuation of the 4-week fitted
decline. That is a deliberate retreat from last run's implied +4 % bounce, which the data did not
deliver.

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence at
`+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `11 376 + 433 = 11 809` and
`11 376 + 614 = 11 990`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 12 863 is 1 487 above the anchor, whereas adding
the four `new` lo90s would give 1 379, because no single path sits at the 5th percentile of every
block. Cumulative quantiles are ≥ anchor and non-decreasing across horizons at every level.

**Interval width across horizons.** The 90 % width of `new` cases is **34.9 %, 49.8 %, 70.4 %,
95.5 %** of the median; for deaths **58.0 %, 82.9 %, 93.7 %, 114.6 %**. Three things widen them:
the drift random walk (`RW_SD = 0.035/week`) integrates to a log-level sd growing like `t^{3/2}`;
the ascertainment walk adds `0.025·√t`; and the changepoint mixture (P = 0.42) has had more time
to bite. What does **not** widen is the one-off block noise, which is largest at `+1` relative to
the block (`0.060·√(7/8)`) and constant thereafter — which is why the `+1` interval is not as
narrow as the pure process noise would suggest. Deaths are wider than cases at every horizon
because they carry `RHO0_SD = 0.056` on the level ratio, `rho_drift` uncertainty, a separate
ascertainment walk and a larger block noise; **this run they also widen monotonically**, which
they did not last run, because cutting `P_HARM` 0.24 → 0.15 removed the discrete branch that had
been dominating the near-horizon upper tail (`hi90` at `+1` falls 510 → 376).

**Backlog/testing/truncation artifacts handled explicitly:** the missing 2 November reporting day
motivates `P_MISS` (now cut, because the latest four weeks contain only that one hole); the
pending harmonisation is the one named backlog; `P_DEFER` with an anchor-block carry-in keeps the
8-day bridge unbiased; and the recent level is read in the light of §3.5 (see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-11-17_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 509 → 503 → 453 → **456**;
7-on-7 **+0.7 %**, 14-on-14 **−5.4 %/wk**, 28-on-28 **+1.9 %/wk**; fitted slopes −4.3 % (4 wk),
−2.1 % (5 wk), +0.2 % (6 wk), +1.5 % (8 wk); model current rate **−0.72 %/week**, Rt proxy
**0.984**; implied halving time `ln2 / 0.00722 = 96 weeks` — i.e. the curve is flat with a
downward tilt. *Deaths:* 280 → 262 → 220 → **245**; 7-on-7 **+11.4 %**, 14-on-14 **−7.7 %/wk**,
28-on-28 **+3.9 %/wk**; model current rate **−0.52 %/week** (= cases rate + the `rho_drift` of
+0.2 %/week). The death curve remains the noisier of the two (week-on-week log sd 0.1385 against
0.1208) and its last week was a 25-death rebound on a 220-death base, which is a 0.8 sd move.

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the
horizon — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in
§3.1. Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 457.8 (cases) or LEVEL_D = 236.9 (deaths)
C    = -0.00722 (cases)  /  -0.00522 (deaths)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**, because the realised week resolved to
`continued_trend` on them for both metrics (§0.2): the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw (a reader scoring this call
sees only the published weekly flow against the published level), and the **one-off reporting
layer is included** (the spec defines the regimes on the reported series and says reporting
artifacts can change them, so block noise, the deferral, the missing-Sunday carry-forward, the
dump and the harmonisation step are all inside `new_k`).

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.41 | 0.59 | 0.03 | 0.29 | 0.27 |
| cases | +2 | 0.48 | 0.52 | 0.03 | 0.26 | 0.23 |
| cases | +3 | 0.48 | 0.52 | 0.03 | 0.27 | 0.22 |
| cases | +4 | 0.46 | 0.54 | 0.03 | 0.29 | 0.22 |
| deaths | +1 | 0.30 | 0.70 | 0.02 | 0.31 | 0.37 |
| deaths | +2 | 0.40 | 0.60 | 0.02 | 0.26 | 0.32 |
| deaths | +3 | 0.44 | 0.56 | 0.02 | 0.26 | 0.28 |
| deaths | +4 | 0.44 | 0.56 | 0.02 | 0.27 | 0.27 |

**Reading them.**

* **The shape is non-monotone, rising then flattening**, which the spec allows (these are
  point-in-time, not cumulative). The reason is arithmetic: the band is a *rate* band of
  ±4.5 %/week, so at `+1` it allows the weekly flow only ±5.1 % around `REF·exp(C·8/7)` — for
  cases, **[431, 478]** — whereas at `+4` it allows ±18.6 %, **[369, 535]**. A single week's
  reported count lands in a ±5 % window less often than a four-week average rate lands in a
  ±19 % window.
* **`plateau` is small everywhere (0.02–0.03) and that is not a bug.** With `C = −0.00722`, the
  `continued_trend` set is `lg ∈ [−0.0522, +0.0378]` and the `plateau` set is only the sliver
  `lg ∈ (0.0378, 0.045]` — a width of 0.0072. Because the current regime is *already* flat,
  "plateau" and "continued_trend" very nearly coincide and almost all of the plateau mass is
  absorbed into `continued_trend`. In plain terms: the model's modal statement **is** that the
  curve stays roughly flat; the spec books that under `continued_trend`.
* **Deaths carry more `reacceleration` than cases at the near horizons** (0.37 vs 0.27 at `+1`),
  for two reasons that decompose cleanly. Excluding the harmonisation paths, deaths `+1` reads
  `continued 0.313 / plateau 0.018 / peak 0.327 / reac 0.342`, so **about 0.03 of the 0.37 is the
  harmonisation branch** landing in that block. The rest is the genuinely higher volatility of the
  death series, plus the fact that its last observed week (245) sits **above** `LEVEL_D` (236.9)
  while the last case week (456) sits **below** `LEVEL_C` (457.8).
* **The latent-only sensitivity is printed by the script and reported here rather than hidden.**
  With the one-off reporting accidents removed, cases `continued_trend` would read
  0.493 / 0.476 / 0.446 / 0.428 and deaths 0.410 / 0.449 / 0.436 / 0.422. The difference at `+1`
  (+0.08 for cases, +0.11 for deaths) **is** the reporting-artifact contribution to
  `any_substantial_change`.
* **`peak_decline` (0.26–0.29) slightly outranks `reacceleration` (0.22–0.27) for cases at every
  horizon**, which is the model saying the downside risk to the reported curve is marginally the
  larger one — consistent with §3.1's relaxation target of −2.5 %/week and with the 4- and 5-week
  fitted slopes both being negative.

### 3.3 Spillover — `forecasts/all/spread/2026-11-17_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported **10 328** further confirmed cases and **no land neighbour has reported a single
confirmed BDBV case** (ECDC's 16 November page lists only Nigeria and Kenya besides DRC). Weighting
each elapsed week by that week's DRC case flow relative to the anchor week gives **22.66
anchor-week equivalents** of zero. Against a lognormal prior on the all-neighbour weekly hazard
(median 0.10, 90 % 0.02–0.40), the zero-count posterior mean is **λ_A = 0.0491/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the ten
weeks to 2026-11-14 — the Kenya index transiting Kampala on 2 October and the Nigeria index flying
out of Uganda on 3 October — give 0.20/week, trimmed to **0.175/week** because Uganda's 1 November
measures have now been in force a fortnight and both downstream contact cohorts (Kenya, 11 Nov;
Nigeria, 13 Nov) completed monitoring with no further case. Multiplying by
`P_PRESENCE_TO_CONFIRMED = 0.25` (a transit traveller usually leaves before confirmation; both of
these were confirmed elsewhere) and an `OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives
**λ_B = 0.0481/week**. Blending `λ_ANY = 0.62·λ_A + 0.38·λ_B = 0.0487/week`, with the weight on
the zero record raised 0.60 → 0.62 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using 4-week mean weekly confirmed
cases plus an undetected floor of 3/week per affected province (Ituri 234.7, North Kivu 206.7,
Haut-Uélé 29.9, Tshopo 8.1, Ubangis 0.8, Bas-Uélé 0.0, South Kivu closed → half floor). Shares are
`E_i^0.75` (flattened, because corridor volume is not linear in case flow). The resulting weekly
hazards and probabilities:

| neighbour | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|
| **Uganda** | 0.02741 | 0.455 | 0.030 → 0.056 → 0.080 → **0.104** | 0.025 |
| **South Sudan** | 0.01051 | 0.724 | 0.012 → 0.022 → 0.032 → **0.042** | 0.014 |
| **Rwanda** | 0.00422 | 0.250 | 0.005 → 0.009 → 0.013 → **0.017** | 0.003 |
| **Central African Republic** | 0.00222 | 0.000 | 0.003 → 0.005 → 0.007 → **0.009** | 0.003 |
| **Burundi** | 0.00196 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Tanzania** | 0.00086 | 0.000 | 0.001 → 0.002 → 0.003 → **0.003** | 0.001 |
| **Republic of the Congo** | 0.00082 | 0.000 | 0.001 → 0.002 → 0.003 → **0.003** | 0.001 |
| **Zambia** | 0.00047 | 0.000 | 0.001 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Angola** | 0.00025 | 0.531 | 0.000 → 0.001 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | 0.053 → 0.096 → 0.137 → **0.175** | 0.047 |

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **56 %** of all neighbour hazard. The seven DRC→Uganda crossings in the
  mobility README carry **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe (1 047) and
  Kamango/Busunga (1 308) in Beni/Mutwanga, plus 593/day through **Mahagi/Goli**; INSP records
  **147 000–157 000 travellers/day** screened in Ituri alone over 9–14 November, with the two
  largest single flows at **Uguro (Mahagi)** and Mudzibala (Bunia), about 21 000 each. Against
  that, Uganda's 1 November measures (non-essential DRC nationals returned at their own cost,
  21-day quarantine for returning Ugandans, no transit by any means, a no-fly list for contacts)
  keep the corridor multiplier at **0.80** and `q_local` at **0.36** — those measures quarantine
  precisely the people who would seed onward chains. Mahagi health zone's last confirmed case is
  4 November, so the Ituri-side pressure on that corridor has not increased.
* **South Sudan** keeps the second rank and is revised **up** (multiplier 0.85 → **0.88**):
  **Watsa (Haut-Uélé) became the 68th affected health zone on 11 November**, Haut-Uélé's 4-week
  mean flow rose to 29.9/week, and Wamba, Pawa, Isiro, Rungu and Boma Mangbetu are all active. Its
  exposure is 72 % Ituri-driven and it shares the highest `q_local` (0.52) with CAR, reflecting
  thin surveillance. The published 12-week ≈69 % figure from the June modelling study has now
  failed for 21 weeks and its **level** is not used; its **ranking** (South Sudan ≫ Rwanda ≫
  Burundi) is.
* **Central African Republic** is revised **up** (1.00 → **1.05**): the **Yakoma laboratory was
  non-operational on 14 November**, blocking 51 pending samples, with **no sample taken in
  Nord-Ubangi that day**, and the province's alert indicators were carried as zero or "not
  applicable" on 13–14 November. Yakoma sits on the Ubangi, the CAR frontier, so the province's
  true activity there is understated by construction.
* **Rwanda, Burundi, Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29
  (half floor only), and on the margins of North Kivu; Rwanda keeps a low `q_local` (0.24) because
  of its dense surveillance.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and
each is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it strictly below the independent sum. The written values satisfy the required bounds
at every horizon: `+1` 0.030 ≤ 0.053 ≤ 0.055; `+2` 0.056 ≤ 0.096 ≤ 0.101; `+3` 0.080 ≤ 0.137 ≤
0.145; `+4` **0.104 ≤ 0.175 ≤ 0.189**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally
acquired case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is
**0.000 at +1** (8 days < 11) and 0.011 / 0.029 / 0.047 thereafter; `local ≤ imported` holds by
construction and is asserted. The conditional-on-importation record is not negligible — Uganda's
May importation produced 5 local cases and Kenya's October index produced 8 secondary cases (4
relatives and 4 hospital staff, all inside quarantine, 5.9 % of 135 listed contacts) — which is
why `q_local` is 0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the mobility
file does not cover and which are the likeliest route for an unobserved importation;
neighbour-side testing capacity and case definitions, so a neighbour's *detection* probability is
assumed rather than measured; whether Uganda's 1 November measures are being enforced at the
Beni-area crossings; and South Sudan's and CAR's border-district surveillance, for which the
repository carries no indicator at all. The level of `ANY` is therefore the least
evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-11-17_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-11-14** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.655, sigma 0.455)        90% CI ~ [0.47, 0.80]
CFR_obs  ~ 0.525 * lognormal(cv 0.030)
rho_C    = rho_D * CFR_true / CFR_obs * lognormal(sigma 0.10)   [the extra sigma carries the
           direct case-side signals that do not run through the CFR identity]
```

**The CFR_obs read (0.525, up from 0.520)** triangulates: published cumulative
`5 568/11 376 = 0.4895`; with the pending Ituri harmonisation `5 882/11 376 = 0.5171`; 28-day
`1 007/1 921 = 0.5242`; 28-day with a 3-day case lag `0.5218`; 14-day `465/909 = 0.5116`; and an
upward pull from the confirmed cases whose outcome is still pending: **2 725 of the 11 376
confirmed cases have no recorded outcome** (11 376 − 5 568 deaths − 3 083 recoveries), and the
series separately reports **1 681** suspected cases in isolation at the anchor. (The outcome-known
ratio `5 568/(5 568 + 3 083) = 0.6436` is an upper bound only, because recoveries are reported far
later than deaths.)

**The signals behind `rho_D = 0.655`** (up from 0.650, and with `sigma` tightened 0.465 → 0.455):
about **59.6 %** of confirmed deaths in the cohort week are community deaths found by post-mortem
swab (146 community vs 99 in-centre across **all seven** reporting days 8–14 November, published
without scaling), down from 64.3 % — more deaths now occur inside treatment centres, where
ascertainment is near-complete. **76–167 death alerts a day** are notified nationally out of
**2 390–4 429** total alerts (10–14 November), and alert verification ran at **99.6–100 %**. Against that, swabbing
still fails visibly and repeatedly: Ituri records **23 burial failures (20 %) on each of 13 and 14 November**; **Tshopo completed none of its burial alerts and swabbed no body on 11, 12 or
13 November**; Bas-Uélé carried out 22 swabs on each of 13 and 14 November but **no safe burial at
all**, INSP citing a complete gap of burial teams and weak upward reporting of community-death
alerts; Haut-Uélé lost two of seven alerts to community resistance on 12 and 13 November; and
**0 %** of the lifeless bodies intercepted at Ituri's crossings on 12–14 November was swabbed or
secured.

**Signals behind the case side** (carried through the extra σ rather than the CFR identity):
**0 % of suspected cases detected at points of control were transferred to a transit or treatment
centre in any province on 13 and 14 November**; only 2 of Ituri's 5 validated living alerts (40 %)
on 12 November; contact follow-up at 79–86 % on a denominator that moved between 25 864 and 38 645
and between five and six provinces; screening refusals of 43 % at Nzebi and Frigo, 70 % at Zongo,
40 % at Dongo; the **493 Ituri deaths still "to be allocated"** since 16 October; 31–42 % of North
Kivu's patients managed outside the treatment network; and the external anchors — BlueDot's ≈0.5
reporting rate in June and Dalziel et al.'s 0.33–0.83 range for West Africa.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.322 | 0.420 | **0.498** | 0.583 | 0.719 |
| cases | underreporting_rate | 0.281 | 0.417 | **0.502** | 0.580 | 0.678 |
| cases | underreporting_factor | 1.39 | 1.72 | **2.01** | 2.38 | 3.11 |
| deaths | reporting_rate | 0.473 | 0.583 | **0.655** | 0.721 | 0.800 |
| deaths | underreporting_rate | 0.200 | 0.279 | **0.345** | 0.417 | 0.527 |
| deaths | underreporting_factor | 1.25 | 1.39 | **1.53** | 1.72 | 2.11 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.719 = 0.281`), and `underreporting_factor` at `hi90` is
`1 / 0.322 = 3.11`. Medians map to medians (`1 − 0.498 = 0.502`, `1/0.498 = 2.01`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.525 × 0.498 / 0.655 = 0.3989`,
inside the prior (median 0.408) by construction — the same number §3.1 uses implicitly through
`RHO0`. Implied true cumulative totals: **≈22 850 cases and ≈8 500 deaths** to 2026-11-14, against
11 376 / 5 568 reported.

**Why the case reporting rate barely moved (0.499 → 0.498) although death ascertainment improved.**
This is the CFR identity working as designed and is worth stating plainly: `rho_D` rose
0.650 → 0.655, which pushes `rho_C` **up**, but `CFR_obs` rose 0.520 → 0.525, which pushes it
**down** by almost exactly as much. In words: if the reported death-to-case ratio rises while the
true CFR is unchanged, case ascertainment must have fallen *relative to* death ascertainment.
The two effects cancel, and the honest conclusion is that this week's evidence improved the death
side and left the case side where it was. The cumulative estimate should in any case move slowly:
one week adds 4.2 % to the denominator.

**Signals I could not assess:** no serosurvey, no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all), no capture–recapture between the alert and laboratory
systems, no published onset-date distribution, and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Ituri harmonisation is the single
observation of the long tail and it is treated as **late reporting**, not as never-reported —
which is why it is included in the `CFR_obs` read (the 0.5171 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-11-17_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-11-15` (**2026-11-09 … 2026-11-15**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   32.0 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (= 146 post-mortem-confirmed deaths / 456 cases, 8-14 Nov,
                                   all seven days published)
        68.0 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  59.6 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        40.4 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      8.5 % of cases, 10.0 % of deaths
scenario spread   delay x lognormal(sigma 0.33 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.22 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-11-15 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2 / Park et al. make about naive CDF
          differencing)
```

The administrative arm is cut (cases 0.090 → **0.085**, deaths 0.105 → **0.100**) and `P_DRAG`
0.24 → **0.22** for dated, specific reasons **inside the cohort week**: there is a sitrep for
**every** reporting day 8–14 November (N°178–184) and the 15 November report is published, against
a missing 2 November last run; alert verification ran 99.6–100 %; contact follow-up recovered to
79–86 %; and Bas-Uélé's Viadana points of control officially resumed on 13 November. They are not
cut further because the **Yakoma laboratory was non-operational on 14 November** with 51 samples
blocked and no sample taken in Nord-Ubangi at all, **Bas-Uélé sent no sample to Isiro** that day,
Haut-Uélé transmitted no alert data on 12 November, and Sud-Ubangi reported intermittently all
week. The single most direct right-truncation observation in the cohort week is that **118 of
North Kivu's 250 samples of 14 November were still being processed** (47 %), against 3 of 309 on
12 November.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all
120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so the
identities hold only approximately for the medians — for cases
`0.462 + 0.172 + 0.042 + 0.010 + 0.005 = 0.691` against a median `unreported_this_week` of
**0.701**; for deaths `0.258 + 0.043 + 0.018 + 0.008 + 0.006 = 0.333` against **0.332**. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the
validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.701** | 0.462 | 0.172 | 0.042 | 0.010 | 0.230 | 0.058 | 0.015 | **0.005** |
| deaths | **0.332** | 0.258 | 0.043 | 0.018 | 0.008 | 0.074 | 0.031 | 0.014 | **0.006** |

Reading: of the cases with onset 9–15 November that will ever be confirmed, only about **30 %**
had been reported by 15 November; roughly **46 %** arrive in the week to 22 November and another
**17 %** in the week to 29 November, leaving **0.5 %** still to arrive after four weeks. For deaths
the cohort is far less truncated (**33 %** outstanding) because a death in a treatment centre is
reported almost immediately and even a community death waits only for its swab result.

**Why the case figure is unchanged (0.701) while the death figure fell (0.350 → 0.332).** Two
offsetting moves on the case side: the post-mortem arm rose **0.312 → 0.320** (lengthening the
mixture) while the administrative arm fell 0.090 → 0.085 and `P_DRAG` 0.24 → 0.22 (shortening it).
On the death side both move the same way: the community arm fell **0.643 → 0.596** and the
administrative arm 0.105 → 0.100, so the blended mean death delay falls from ~2.1 d to **1.97 d**
(3.17 d with the administrative arm). A back-of-envelope check agrees with the case value: the
mean cohort member has ~3.5 days of reporting time, against a blended mean case delay of
`0.320×10.5 + 0.680×4.2 = 6.22` days (**6.88** with the administrative arm), so roughly 30 %
reported is the right order.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; and the pending-sample counts (118 of 250 in
North Kivu) are a province-day snapshot, not a cohort-level triangle.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity
is `new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths.
The regime probabilities are path weights; nothing is classified on the median. The consistency
check runs the other way too: the median case path moves from 65.40 cases/day at the anchor to
**65.0 / 64.4 / 63.4 / 62.4** per day across the four blocks (520/8, 451/7, 444/7, 437/7). Measured
between the first and last block mid-points that is `ln(437.3/454.8)/3 = −1.31 %/week`, inside
±`TP_DELTA` of its own `C = −0.0072` (`|−0.0131 + 0.0072| = 0.0059`) — so the modal regime must be
`continued_trend`, and it is (0.41–0.48), which the validator asserts at `+2…+4`. And
`peak_decline` for cases (0.26–0.29) is roughly the mass below `lo40` at each horizon translated
into a *rate* statement: at `+4`, `lo40 = 373` is −18.5 % on the level of 457.8, i.e. −4.9 %/week,
just past the −4.5 % threshold — so `peak_decline` at `+4` should sit a little under 0.40 minus the
share of that mass that comes from one-off reporting noise with the rate unchanged. **0.29 is
consistent.**

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.025/week` on
cases, `ASC_D_SIG = 0.022/week` on deaths — a 90 % band of roughly ±8 % on the four-week
ascertainment change). **The forecast assumes broadly stable ascertainment**: the median reporting
rates of 0.498 (cases) and 0.655 (deaths) are taken to apply at the anchor and at every horizon,
with no drift in the median. That is a judgement, and it is the main way these two deliverables
could be wrong together — if the Kasenyi strike, the Bafwasende suspension and the Yakoma
laboratory blockage degrade detection, the reported counts come in below the medians *and* the
true reporting rate falls, so both deliverables mislead in the same direction. The reported
death-to-case relationship is kept consistent with the **different** ascertainment of the two
metrics: `RHO0 = 0.5209` is a *reported* ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.525 × 0.498 / 0.655 = 0.399` — the same true CFR §3.4
reports, because `rho_C` was derived from that identity. The written Numbers medians imply reported
death-to-case ratios of **0.525, 0.529, 0.531, 0.534** across +1…+4, against 0.537 last week,
0.5242 over four weeks and `RHO0 = 0.5209`; the gentle upward tilt is the harmonisation branch
(~+0.7 %) plus the documented `rho_drift` of +0.2 %/week. The validator asserts each of these four
ratios lies in [0.47, 0.58] and that `rho_C < rho_D`.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share that
never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true** cases and
deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.384 | 0.469 | 0.490 | **0.495** | 0.498 |
| deaths | 0.606 | 0.635 | 0.646 | **0.652** | 0.655 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must (the
validator asserts both the rise and the ceiling at every horizon). The `+4` shortfalls (0.003) are
the recoverable reports still outstanding after four weeks. The cases curve starts far lower
(0.384 at +1) than the deaths curve (0.606) — the correct signature of a cohort in which, for
almost a third of cases, **the death is the detection event**. Plausibility: of every 100 true
cases with onset in the week to 15 November, about **50** will ever be confirmed — **15** of them
were confirmed by 15 November (`0.498 × (1 − 0.701) = 0.149`), 38 by 22 November and 50 by
13 December; and of every 100 true deaths, 65 will ever be confirmed, **44** by 15 November
(`0.655 × (1 − 0.332) = 0.438`) and 61 by 22 November. Those are consistent with an outbreak in
which post-mortem swabbing is the main detection channel for a large minority of chains and in
which the published post-mortem positivity (19–27 %) runs far above living-suspect positivity
(4–12 %).

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a near-flat
epidemic and a stable delay distribution, the backfill flowing *into* each forecast block from
earlier onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`457.8 / 0.498 = 919` true onsets/week, whose eventually-confirmed part is `919 × 0.498 = 457.8`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow. Four deviations from
steady state are modelled explicitly and only there: `P_DEFER = 0.12` (a block's reports slipping
forward — a transfer, leaving the cumulative coherent), `P_MISS` (the horizon Sunday having no
sitrep, so the block loses ~1 day to the next), `P_DUMP_C = 0.055` / `P_DUMP_D = 0.030` (a generic
backlog, which genuinely adds), and the **Ituri harmonisation** (`P_HARM = 0.15`), the one
deviation that is named, quantified and dated. **Reading the recent level in this light:** §3.5
says the cohort week's reports are 70 % outstanding, so the 456 printed for the week to 14 November
is overwhelmingly composed of *earlier* onsets — it is not a truncation artifact of that week, and
treating the two-week plateau as real is correct. What §3.5 warns is that a reporting slowdown
would produce the same flat line with rising incidence underneath; that possibility is carried in
the `+1` upside, where `hi90 = 614` is 18 % above the 8-day equivalent of the last observed week
(521.1), and in the `plateau + reacceleration` mass of §3.2 (0.30 at `+1` for cases). The
corresponding downside — that the 31 % wider testing frame has pulled *forward* reports that would
otherwise have landed in the forecast blocks — is carried in `lo90 = 433`, 17 % below that same
reference.

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily hazard
is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share (`S_i`),
raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly: on
`control` changepoint paths (42 % of changepoints) every neighbour's hazard falls together; on
`extension escalation` paths the CAR, Republic of the Congo, Burundi, Tanzania and Zambia hazards
rise most and Uganda's rises about half as much (its exposure is 46 % Ituri); on `Ituri rebound`
paths **South Sudan (72 % Ituri)** and Angola rise most. Concretely, the flat-to-slightly-falling
trajectory now written into §3.1 is what lets §3.3 fall from 0.185 to **0.175** at `ANY`/+4 despite
the epidemic being at a record cumulative size: the 29-day median trajectory multiplier is below 1
on most paths. The same province-level read drives both: **Ituri's bounce to 244/week is why South
Sudan is revised up** (72 % of its exposure is Ituri-driven) **and why Uganda's Mahagi/Goli and
Aru/Vurra corridors do not fall further**, while **North Kivu's fall to 163/week is why Uganda's
Mpondwe and Busunga crossings — 54 % of its passenger volume — contribute less than they did**,
leaving Uganda's absolute hazard down from 0.0295 to 0.0274/week even though it still carries 56 %
of all neighbour risk.

---

## 5. Self-check

`validate_2026-11-17.py`: **1 683 assertions, all pass** (1 654 structural + 29 Step-4
reconciliation checks).

* **Headers** match the contract exactly, column for column, in all five files, and are
  byte-identical to their `2026-11-10_full.csv` predecessors.
* **Row counts**: numbers 16 (2 metrics × 2 types × 4 horizons), turning points 40
  (2 × 5 events × 4), spillover 80 (10 × 2 events × 4), underreporting 6 (3 × 2), late reporting
  18 (9 per metric). Key uniqueness asserted in each.
* **Interval ordering** `lo90 ≤ … ≤ median ≤ … ≤ hi90` at all 19 levels in numbers,
  underreporting and late reporting; non-negative integers in numbers; fractions in [0, 1] in late
  reporting; probabilities in [0, 1] with the required 2-dp / 3-dp formatting.
* **Numbers**: `+1` cumulative = anchor + `+1` new at every quantile; cumulative ≥ anchor;
  cumulative non-decreasing across horizons at every quantile and on the medians; `new` 90 % width
  widens with the horizon **for both metrics** (the deaths exemption needed last run is gone).
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to the written 2 dp, for all
  eight metric × horizon cells; probabilities derived from the Numbers paths; non-monotone across
  horizons, which the spec permits; and the modal single regime for cases at `+2…+4` is asserted
  to be `continued_trend`, matching the median path of §3.1.
* **Spillover**: non-decreasing in k; `local ≤ imported`; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all four horizons for both events; `ANY` imported strictly increasing; Uganda asserted first on
  both events at `+4`.
* **Underreporting**: `underreporting_rate` and `underreporting_factor` are exact monotone
  transforms of the written `reporting_rate` with bounds swapped; `rho_C < rho_D` asserted.
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and to
  within 0.01 on the medians; `still_unreported` non-increasing in k and ≤ `unreported_this_week`
  at all 19 quantile levels; `reporting_rate × (1 − still_+k)` asserted to rise in k and never to
  exceed the reporting rate.
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is identical across numbers,
  turning points and spillover, and equals `{(+1, 8, 2026-11-22), (+2, 15, 2026-11-29),
  (+3, 22, 2026-12-06), (+4, 29, 2026-12-13)}`; `forecast_date = 2026-11-17` and
  `anchor_date = 2026-11-14` in all five; `horizon_week_ending` in the late-reporting file equals
  `horizon_date`; `current_week_ending = 2026-11-15` throughout.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv` inside
  the validator and confirmed to be the latest reporting date on or before the cutoff, with
  `national_cumulative_confirmed_cases = 11376` and `national_cumulative_confirmed_deaths = 5568`.
  Every current-outbreak figure in this file comes from an in-repo file; every web input is cited
  with URL and date in §1.2 and is methodological, historical or an external cross-check only.
