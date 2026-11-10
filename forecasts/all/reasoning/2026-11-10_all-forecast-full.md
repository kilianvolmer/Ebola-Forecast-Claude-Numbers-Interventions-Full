# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-11-10** (Tuesday) · information cutoff = the repository as it stands
on 2026-11-10 · **`anchor_date` = 2026-11-07** · **anchor 10 920 confirmed cases / 5 323
confirmed deaths** (2 940 recovered) · one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-11-10_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-11-10_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-11-10_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-11-10_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-11-10_full.csv` | 18 |

Code, all under `forecasts/all/scripts/` (repo convention for the combined run; the
single-target agents use `reasoning/code/`):

* `diagnostics_2026-11-10.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-11-10.py` — the model (numpy seed `20261110`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**.
* `validate_2026-11-10.py` — the self-check; **1 650 assertions, all pass**.

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; no scipy in this image, so the
incomplete-gamma CDF used in §3.5 is coded by series expansion / continued fraction inside the
script and is verified against closed-form exponential and Erlang cases).

> **Headline.** The epidemic has turned down for the first time in eight weeks, and this run
> acts on it — cautiously. The anchor-aligned weeks now read **477 → 509 → 503 → 453** cases and
> **225 → 280 → 262 → 220** deaths; the 7-on-7 is **−10.5 %** for cases and **−17.5 %** for
> deaths, while the 14-on-14 is −1.5 % / −2.3 % and the 28-on-28 is still **+2.2 % / +3.4 %**.
> Two things make the latest week more than noise. **Ituri, 45 % of the epidemic, has now fallen
> three weeks running** (256 → 234 → 204) on an 8-week fitted slope of −4.3 %/week. And
> **laboratory positivity fell from 16.06 % to 13.71 % while the testing frame widened** (444.9
> → 460.7 samples/day), which rules out "fewer tests" as the explanation. Against that, a single
> week is worth little in a series whose week-on-week log sd is 0.122, and 7 November alone — 41
> cases at 9.7 % positivity against 62–76 on the five preceding reporting days — carries about
> half of the week's shortfall. The model therefore sets the level at **475 cases/week** (above
> the raw 453, below last run's 505) and the current growth rate at **−0.96 %/week**, an Rt proxy
> of **0.98**. Medians: **~539 new cases over the 8-day bridge to 15 November, then ~467 → 460 →
> 453 a week**, cumulative **12 846 cases / 6 370 deaths by 6 December**. The second feature is
> what did **not** happen: the **+314 Ituri death harmonisation has still not re-entered the
> series** eight days after being published once and withdrawn, and UKHSA (5 Nov) and ECDC
> (9 Nov) both decline to carry it, so `P_HARM` is cut **0.40 → 0.24**.

---

## 0. What changed since the 2026-11-03 run, and the score

### 0.1 Score of the previous `+1`

The previous run (forecast_date 2026-11-03, anchor 2026-10-31 = **10 467 cases / 5 103 deaths**)
had one horizon inside the now-observed record: **+1 = 2026-11-08**, an 8-day block. The series
ends 2026-11-07, so **7 of its 8 days are observed**:
`C[2026-11-07] − C[2026-10-31] = 10 920 − 10 467 = 453` cases and
`D: 5 323 − 5 103 = 220` deaths. Extrapolating the eighth day at the observed daily mean gives
8-day estimates of `453 × 8/7 = 517.7` and `220 × 8/7 = 251.4`.

| metric | prev `+1` median | prev 90 % | observed (7 d) | 8-day estimate | **percentile** |
|---|---|---|---|---|---|
| new cases | 580 | 474 – 710 | 453 | 517.7 | **17.0th** |
| new deaths | 308 | 251 – 581 | 220 | 251.4 | **5.2nd** |

**Both metrics came in low, deaths badly so.** The 7-day-equivalent medians were 507.5 and
269.5, i.e. the forecast was **10.7 %** and **18.4 %** above what the series delivered. The
deaths miss sat essentially *on* the previous `lo90` (251).

Scored across the last six runs (the earlier five are quoted from the 2026-11-03 reasoning file):

| run | +1 cases percentile | +1 deaths percentile |
|---|---|---|
| 2026-09-29 | ≈ 95th | ≈ 80th |
| 2026-10-06 | ≈ 55th | ≈ 55th |
| 2026-10-13 | ≈ 73rd | ≈ 65th |
| 2026-10-20 | ≈ 50th | **> 95th** |
| 2026-10-27 | ≈ 52nd | ≈ 55th |
| **2026-11-03** | **17th** | **5th** |

Over six runs the cases percentiles are 95, 55, 73, 50, 52, 17 — mean 57, i.e. **mildly
over-predicting on average but not systematically**; the deaths percentiles 80, 55, 65, >95, 55,
5 are **over-dispersed at both ends**, which is what you expect from a metric whose intervals are
being stretched by a discrete, once-published revision branch.

### 0.2 Other calls that resolved

* **Turning points — the worst score of the set.** Classifying the realised week on the previous
  run's own convention (weekly-equivalent endpoint flow against *its* model level, divided by the
  8/7-week span):
  cases `lg = ln(453 / 505.4) / (8/7) = −0.0958/wk` against its `C = +0.01805`;
  `|lg − C| = 0.1138 > 0.045` and `|lg| > 0.045` and `lg < C` → **peak_decline**, to which it had
  assigned **0.08**. Deaths `lg = ln(220 / 267.8) / (8/7) = −0.1720/wk` → **peak_decline**, to
  which it had assigned **0.05**. Its `continued_trend` was 0.73 / 0.83.
  *Caveat, stated and then acted on:* a −10 % week in a series with a week-on-week log sd of
  0.122 is a ~0.9 sd move, so classifying it as a regime change is partly an artifact of
  measuring a per-week rate on a single week. But that is exactly how the published series will
  be read, so the method must own it (§3.2).
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-11-08 = 0.066; local = 0.000 for all
  nine. **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-11-07.** Both calls resolved on the likely side; the zero record now runs to **139 days /
  19.9 weeks** since Uganda's last case (2026-06-21). One more export did occur, but to a
  **non-neighbour by air ambulance**: a confirmed frontline provider from Butembo was medically
  evacuated from Bunia to the **United Kingdom** on 5 November.
* **The Ituri mortality harmonisation did not land.** Daily death increments 1–7 November were
  23, 72 (two days), 32, 37, 35, 21 — no step. INSP sitreps N°171 and N°173–177 all sit on the
  unharmonised base; UKHSA week 44 (published 5 Nov) gives 5 126 at 1 November and ECDC
  (updated 9 Nov) gives 5 323 at 7 November, both unharmonised. The previous run put **P = 0.40**
  on the step entering by 29 November.

### 0.3 What I changed as a result

1. **The level blend now carries the last observed week.** Weights move from
   (fit4, fit5, mean4) = 0.40/0.40/0.20 to **(fit4, fit5, mean4, last week) = 0.35/0.30/0.15/0.20**.
   `LEVEL_C` 505.4 → **475.3**, `LEVEL_D` 267.8 → **239.4**. The raw-week weight is deliberately
   small (0.20), because the previous two runs showed that over-reacting to one week is the
   other failure mode: the 2026-10-10 dip to 434 was followed by 477, 509, 503.
2. **The drift goes negative.** `R0_NATIONAL` +0.0181 → **−0.0096/week** (Rt proxy 1.040 →
   **0.979**), from component drifts `R_I_MU −0.015 → −0.045` and `R_E_MU +0.050 → +0.020`.
3. **Intervals widened** where the miss happened: `L0_SD` 0.052 → **0.068**, `R_SD` 0.030 →
   **0.036**, `SIG_C` 0.058 → **0.062**, `SIG_D` 0.075 → **0.086**, `RHO0_SD` 0.050 → **0.058**.
4. **`P_HARM` 0.40 → 0.24** (§2.4), and its block weights flattened to [0.30, 0.27, 0.23, 0.20].
5. **Turning points are re-specified.** Two changes, both forced by §0.2: the classified object
   is now the **reported** block flow (the `new` column of §3.1, not the latent intensity), and
   the reference is **fixed** at the model's central level and central rate rather than each
   path's own anchor draw. On the new specification the previous week's outcome would have had
   `peak_decline` ≈ 0.30 / 0.31 rather than 0.08 / 0.05.
6. **Spillover revised down again**, 0.213 → **0.185** at `ANY_NEIGHBOUR`/+4, with Uganda's
   corridor multiplier cut 1.00 → 0.80 and its `q_local` 0.42 → 0.36 for the border measures
   Uganda instituted on 1 November, and CAR's multiplier raised 0.95 → 1.00 for Nord-Ubangi.
7. **Late reporting is re-derived from first principles** and comes out materially lower than
   last week (cases `unreported_this_week` 0.765 → **0.701**, deaths 0.440 → **0.350**). Part is
   evidence (the post-mortem arm of the case cohort fell 0.348 → 0.312, the community arm of the
   death cohort 0.668 → 0.643); part is that the previous run's published medians sit about 0.06
   and 0.09 above what its own documented mixture yields — this run's values are reproducible
   from the construction in §3.5 and I state that discrepancy rather than inheriting it.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-11-07**; the anchor and every weekly total, growth read, fit, CFR read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the conflicting 2026-10-30 / 2026-10-31 INSP death values, the direct evidence for the harmonisation branch |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°171, N°173–177** (reporting days 1, 3, 4, 5, 6, 7 Nov) and WHO external sitrep 24 (data to 1 Nov): per-day province splits, community-vs-treatment-centre death splits, samples analysed and positivity; the Nord-Ubangi/Yakoma, Mahagi, Kenya, Nigeria, Switzerland, UK and Uganda country/zone records |
| `data/context-summaries/context_summary.json` | daily laboratory positivity and volume by province; the alert → verification → validation → investigation → transfer cascade; contact-follow-up rates and the instability of their denominator; pillar-reporting completeness by province; safe-burial and post-mortem-swab performance; the Ituri mortality-harmonisation entry; insecurity, strike and community-resistance entries for 1–6 Nov |
| `data/npi-summaries/npi_summary.json` | active case search coverage, decontamination and safe-burial activity under security escort, and **Uganda's 1 November border measures** |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: Ervebo doses received (3 000 at Isiro 5 Nov; 500 in Nord-Ubangi for 9–14 Nov), the TUMAINI trial preparation status, case-management input deliveries, the UK medical evacuation |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case 2026-06-21, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-11-03_full.csv`, `forecasts/all/reasoning/2026-11-03_all-forecast-full.md` | the previous combined run, scored in §0 |

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| UKHSA, *Outbreaks under monitoring, week 44 (week ending 1 November 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026 | updated **2026-11-05** | **external check**: DRC **10 532 confirmed cases / 5 126 confirmed deaths as of 1 Nov**, "an increase of 472 cases and 239 deaths since the week 43 report" — **identical to the in-repo series at 2026-11-01 and to my Sunday-calendar weekly increments (472 / 239)**. Confirms the harmonised 5 372 is **not** being carried. WHO risk: very high in DRC, **high for land-bordering countries**, low elsewhere; contact-tracing rate 84.0 %; Kenya 9 confirmed / 2 deaths, last case 19 Oct; Nigeria 1 case, 62 contacts; Uganda's outbreak over 27 Aug. |
| ECDC, *Ebola (Bundibugyo virus) multi-country outbreak*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | update **2026-11-09** | **external check**: DRC **10 920 confirmed cases and 5 323 deaths as of 8 Nov, data up to 7 Nov** — **identical to the in-repo anchor**, and again unharmonised. Eight provinces affected, community transmission ongoing. |
| ECDC, *Epipulse event 2091*, https://www.ecdc.europa.eu/en/epipulse_event/2091 | page updated 2026-10-21 (not re-fetchable at this cutoff — HTTP 429; quoted from the 2026-11-03 run's record) | the published judgement that the DRC outbreak "is likely larger than currently reported, given gaps in epidemiological information and limited contact follow-up" — supports §3.4. |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reporting rates estimated from burial-swab prevalence, with published estimates of the reported proportion spanning **0.33–0.83** and non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: ~1 345 true cases (95 % CI 735–2 255) against the confirmed count of that date, i.e. a reporting rate of roughly **0.5**. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: the crude per-case exportation risk (exported cases ÷ reported cases in the source outbreak) and its time-varying Poisson-regression version. Their headline — **0.81 exported cases per 1 000 reported cases, falling to 0.17 per 1 000 for non-medically-evacuated cases** — is for cases *outside Africa*, so it is used as the structural template for a crude hazard, not as a numerical neighbour prior. It is also the reason this run treats the UK medevac as a channel with no bearing on land-border risk. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the 20 weeks since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10 | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the explicit warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — which is why §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point, cited by EpiNow2: real-time delay estimates are biased downward by right truncation and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d), used **only** to convert growth rates into the Rt proxies quoted here. |
| CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | 2026-06-11 | existence and framing of the published scenario work (explicitly "a planning tool", calibrated to 50/100/200 cumulative deaths in June). Too stale to constrain a November forecast and **not used numerically**. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for population-level deployment and activity counts;
the laboratory material used is **throughput and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-11-10
anchor_date         2026-11-07   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present)
anchor              10 920 confirmed cases, 5 323 confirmed deaths (2 940 recovered)
horizons +1..+4     2026-11-15, 2026-11-22, 2026-11-29, 2026-12-06   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    8, 15, 22, 29                        <- +1 is an EIGHT-day bridge
block length        8, 7, 7, 7 days for the "new" counts
current_week_ending 2026-11-08   (latest Sunday on or before 2026-11-10)
horizon_week_ending 2026-11-15, 2026-11-22, 2026-11-29, 2026-12-06  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

`current_week_ending = 2026-11-08` is forced by the definition and is the week after the previous
run's 2026-11-01, as the runtime contract anticipated. The late-reporting cohort is therefore
**2026-11-02 … 2026-11-08**; the series ends 2026-11-07, so the cohort's last day has had no
reporting time at all — handled explicitly in §3.5.

**Data holes.** `2026-11-02` has **no row at all** (INSP sitrep N°172 is absent from the
summaries; the 3 November report carries a two-day increment of 136 cases / 72 deaths), and
`2026-10-07`/`2026-10-08` carry blank case and death cells. Three holes in the 32 days to the
anchor. That is the empirical basis for `P_MISS` (§2.5) and part of the basis for the
administrative arm in §3.5. One minor inconsistency: sitrep N°176 states a cumulative
10 879 for 6 November while the series carries **10 878**; a one-case difference, noted and
ignored. The series is the reference throughout.

Kenya (9 confirmed, 2 deaths), Nigeria (1 confirmed), Switzerland (2 medical evacuations),
France (1 travel-associated, ended), Germany (1 medical evacuation) and now the **United Kingdom**
(1 medical evacuation, 5 Nov) share **no land border** with DRC, so under the spec none is in the
neighbour set. They matter as evidence (§3.3), not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending Saturday, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-08-22 | 569 | 81.3 | 317 | 45.3 | 0.557 |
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
| **2026-11-07** | **453** | **64.7** | **220** | **31.4** | **0.486** |

Sunday-calendar weeks, which is the calendar UKHSA reports on:
487 (10-04), 463 (10-11), 486 (10-18), 508 (10-25), **472 (11-01)** cases and
224, 233, 221, 285, **239** deaths. UKHSA's "+472 cases and +239 deaths since week 43"
reproduces the last of those exactly — an independent confirmation of the series and of the
weekly arithmetic.

Growth reads (`r` per week, natural log; `diagnostics_2026-11-10.py` §2):

```
anchor-aligned  7-on- 7  cases  503 ->  453  r = -0.10470   deaths  262 ->  220  r = -0.17472
               14-on-14  cases  986 ->  956  r = -0.01545   deaths  505 ->  482  r = -0.02331
               28-on-28  cases 1778 -> 1942  r = +0.02206   deaths  861 ->  987  r = +0.03414
Sunday calendar 7-on- 7  cases  508 ->  472  r = -0.07348   deaths  285 ->  239  r = -0.17601
               14-on-14  cases  994 ->  980  r = -0.00709   deaths  506 ->  524  r = +0.01748
log-linear fit slopes  cases  4wk -0.01667  5wk +0.01388  6wk +0.00713  8wk +0.01441
                      deaths  4wk -0.01339  5wk +0.01341  6wk +0.02507  8wk +0.02391
fit endpoints          cases  4wk 473.0  5wk 487.7   4wk mean 485.5
                      deaths  4wk 240.6  5wk 247.1   4wk mean 246.8
```

Simple mean of the nine case reads **−0.0152/week**; of the nine death reads **−0.0244/week**.
Week-on-week log ratios over the last 11 weeks have sd **0.122** (cases) and **0.140** (deaths);
residual sd about the 8-week log-linear fit is **0.0699** and **0.0857**. Day-of-week effects are
weak (ratios 0.887–1.092 for cases since 1 September), so 7 November's 41 cases is not a Saturday
artifact — Saturdays average 0.991 of a normal day.

**The anchor level.**

```
LEVEL_C = 0.35 x 473.0 + 0.30 x 487.7 + 0.15 x 485.5 + 0.20 x 453.0 = 475.29 cases/week (67.90/day)
LEVEL_D = 0.35 x 240.6 + 0.30 x 247.1 + 0.15 x 246.8 + 0.20 x 220.0 = 239.36 deaths/week
RHO0    = 0.5 x (239.36 / 475.29) + 0.5 x (987 / 1942)
        = 0.5 x 0.50361 + 0.5 x 0.50824 = 0.50592 reported deaths per reported case
```

The new 0.20 weight on the raw last week is the correction for §0.1. It is small on purpose: the
empirical record says a down week is usually followed by a **bounce** — in the last 11 weeks,
the five weeks that followed a down week changed by **+6.8 %, −16.3 %, +20.8 %, +9.9 %, −9.9 %
(mean +2.2 %, median +6.8 %)**. The model's `+1` median implies a **+4.1 %** bounce in weekly rate
(539 over 8 days = 471.6/week against 453), i.e. well *below* the historical median bounce.

### 2.3 Composition: Ituri versus the extension

Reconstructed from the INSP province splits in `spread_summary.json`, rescaled so each week sums
to the national series (`diagnostics_2026-11-10.py` §3):

| week ending | Ituri | extension | national | Ituri share |
|---|---|---|---|---|
| 2026-09-19 | 298.0 | 174.0 | 472 | 0.631 |
| 2026-09-26* | 288.7 | 106.3 | 395 | 0.731 |
| 2026-10-03 | 273.5 | 203.5 | 477 | 0.573 |
| 2026-10-10 | 212.0 | 222.0 | 434 | 0.488 |
| 2026-10-17 | 279.4 | 197.6 | 477 | 0.586 |
| 2026-10-24 | 256.0 | 253.0 | 509 | 0.503 |
| 2026-10-31 | 234.4 | 268.6 | 503 | 0.466 |
| **2026-11-07** | **204.4** | **248.6** | **453** | **0.451** |

\* rests on a single covered sitrep day and enters only the 8-week fits.

```
Ituri      reads  7on7 -0.1370  2wk -0.1125  4wk-span -0.0091  fit4 -0.1026  fit5 -0.0249  fit8 -0.0429
           mean of the six = -0.07151       ->  R_I_MU = -0.045   (37% shrink toward zero)
Extension  reads  7on7 -0.0773  2wk -0.0088  4wk-span +0.0283  fit4 +0.0749  fit5 +0.0533  fit8 +0.0913
           mean of the six = +0.02695       ->  R_E_MU = +0.020   (26% shrink toward zero)
LVL_I = (0.35x207.4 + 0.30x224.2 + 0.15x243.5 + 0.20x204.4) rescaled to LEVEL_C = 216.75
LVL_E = (0.35x269.0 + 0.30x263.2 + 0.15x242.0 + 0.20x248.6) rescaled to LEVEL_C = 258.53
R0_NATIONAL = (216.75 x (-0.045) + 258.53 x (+0.020)) / 475.29 = -0.00964/week
```

Ituri keeps more of its read than the extension because its last three weeks fall monotonically
and its 8-week fitted slope (−0.0429) agrees with the short reads; the extension's long-run
growth (+5 % to +9 %/week on the fits) is real but its last week turned down, so its read is
shrunk harder. Both runs that preceded this one found the *unshrunk* component read wrong a week
later, which is why neither is taken at face value.

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.653 d),
`r = −0.00964/week = −0.001377/day` gives
`Rt = (1 + r·θ)^k = (1 − 0.007783)^2.707 = 0.979`. The relaxation target `R_INF_MU = −0.025/week`
corresponds to **Rt ≈ 0.946**. So the central story is an epidemic sitting a hair under the
replacement threshold and drifting slowly further below it — **not** a collapse.

### 2.4 Surveillance, response and the harmonisation

**The testing frame widened while positivity fell.** From the daily laboratory lines:

```
week to 2026-10-31   7 reporting days   3 114 samples (444.9/day)   500 positive   16.06 %
week to 2026-11-07   6 reporting days   2 764 samples (460.7/day)   379 positive   13.71 %
```

Samples/day **+3.5 %**, positivity **−14.6 %**. This is the single most important corroborating
signal this week: last run had to argue against a *narrowing* frame propping up a flat count;
this week the frame widened and the count fell anyway. It rules out "fewer tests" as the
explanation for the −10.5 % week. It does not rule out chance.

**What argues the other way, all dated:**

* **Insecurity.** An **ADF attack during the night of 5–6 November** in the Baswagha-Madiwe
  grouping (Beni territory) caused the flight of several patients from an observation site,
  "among them high-risk Ebola contacts" — in the extension's main transmission focus. Gunfire
  stopped all health control at the Iga Barriere point of control (Nizi, Ituri) on 1 November;
  WHO lists insecurity in Beni and Nizi among the factors increasing the risk of undetected
  transmission.
* **A providers' strike in Haut-Uélé**, which halted the Magambe point of control from
  1 November (still halted on 5 November), left only 9 of 12 points of control reporting, and by
  3 November was threatening the province's treatment centres.
* **Community resistance.** No ring could be opened at Isiro on 4 or 5 November; a family at
  Bolebole (Wamba) opposed the transfer of a confirmed frontline worker; young people invaded the
  Meteo treatment centre in Kabondo on 4 November to seize a body, and tried again at Bafwasende
  on 5 November, where a community relay's house was burned and response activities remain
  suspended.
* **Detection slippage.** Contact follow-up fell from 82.6 % (38 054 contacts, six provinces) to
  **75.4 %** (33 053, five provinces) on 6 November, though the denominator is not comparable
  between days. On 6 November 3 855 of 4 176 alerts (92.3 %) were verified against 99.9 % the
  day before, and the alert table records **262 validated suspected cases not investigated**
  (149 North Kivu, 99 Ituri, 13 Haut-Uélé, 1 Sud-Ubangi) while the narrative of the same report
  claims 100 % investigated.
* **Geographic extension continues.** Nord-Ubangi reached 9 confirmed cases in two health zones
  (Wapinda 5, Yakoma 4) with a dated confirmation in **Yakoma on 6 November**; Mahagi (Ituri, on
  the Ugandan border) re-notified cases on 21 October and 4 November.

**Pharmaceutical effect within the window: assessed and judged negligible.** Ervebo is deployed
under research and compassionate protocols; as of 19 October WHO reports **8 497 people
vaccinated across 15 health zones in five provinces**, with coverage against the defined targets
at **1 972/13 202 (14.9 %)** in Bas-Uélé and **1 191/7 105 (16.8 %)** of frontline workers at
Beni. New deliveries in the cohort week — 3 000 doses at Isiro (5 Nov), 500 in Nord-Ubangi for a
9–14 November campaign — are real but small, target frontline and second-line providers rather
than transmission chains at large, and in Boma Mangbetu vaccine rumours have driven routine
immunisation "almost nil". The forecast therefore carries **no explicit pharmaceutical effect**;
what vaccination does is folded into the `control` changepoint branch (§2.5) rather than assumed.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
between the national data-management pillar and Ituri's incident-management system that affected
97 % of the province's health zones and raised Ituri's cumulative deaths **3 436 → 3 750**
(+314); Africa CDC carried it into its 1 November brief at a national CFR of 51.6 %. N°170
reverted to 5 103. Eight days and six sitreps later the series is still on the unharmonised base,
and both external trackers decline to carry it. Modelled as a **constant-hazard** event: if the
previous run's 0.40-over-four-weeks is read as ≈0.12/week, eight days of non-occurrence plus two
external refusals puts the forward hazard near **0.07/week → P ≈ 0.24 over four weeks**. The step
size is drawn as `314 × U(0.75, 1.45)` (it may be re-cut on validation, or widened to other
provinces), landing in block k with probability [0.30, 0.27, 0.23, 0.20] and split across two
blocks with probability 0.40. **No case step is carried**: N°169's case total (10 414) matches
the series exactly, so the harmonisation touched deaths only.

### 2.5 Model (`all_forecast_2026-11-10.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric
path whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.068
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.036
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.76
R_INF ~ N(-0.025, 0.040)                                                    RW_SD = 0.035
changepoint with P_CP = 0.42 at a uniform time in the window, branch probabilities
   [control 0.40, extension escalation 0.38, Ituri rebound 0.22]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.025/wk (cases), ASC_D_SIG = 0.022/wk (deaths)
deaths:  lam_D = lam_C * rho * exp(t * rho_drift + A_D - A_C),  rho = RHO0 * exp(N(0, 0.058)),
         rho_drift ~ N(+0.004, 0.012)
```

`rho_drift` is positive and tiny for a documented structural reason: North Kivu's share of weekly
confirmed cases rose from 0.32 (week to 10-17) to **0.47** (week to 11-07) and its published case
fatality is **54.8 %** against a national 48.7 %, so the reported death-to-case ratio should
drift up by a few tenths of a percent a week on composition alone.

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.062, SIG_D = 0.086
missing horizon Sunday  P_MISS = [0.05, 0.07, 0.09, 0.11]; the block loses U(0.7,1.0) days of its
                        own daily flow to the next block (3 holes in the 32 days to the anchor)
deferral              P_DEFER = 0.12, U(0.05, 0.22) of a block slips into the next; the anchor
                      block carries the same draw IN to block 0 so +1 is not biased down
backlog dump          P_DUMP_C = 0.055 x U(0.04,0.16); P_DUMP_D = 0.030 x U(0.04,0.18)
Ituri harmonisation   deaths only, as §2.4
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-11-10_full.csv` (16 rows)

Medians and 90 % intervals of the written rows:

| horizon | block | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|---|
| +1 2026-11-15 | 8 d | **539** [446, 639] | **11 459** [11 366, 11 559] | **276** [218, 510] | **5 599** [5 541, 5 833] |
| +2 2026-11-22 | 7 d | **467** [363, 598] | **11 928** [11 781, 12 100] | **243** [180, 458] | **5 848** [5 747, 6 196] |
| +3 2026-11-29 | 7 d | **460** [327, 650] | **12 390** [12 143, 12 707] | **241** [163, 439] | **6 103** [5 934, 6 490] |
| +4 2026-12-06 | 7 d | **453** [289, 721] | **12 846** [12 459, 13 388] | **239** [146, 446] | **6 370** [6 102, 6 810] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 67.90` cases/day at the anchor; integrating
the drift over days 1–8 with `r ≈ −0.0096` relaxing toward −0.025 gives
`8 × 67.90 × exp(−0.0096 × 4.5/7) ≈ 540`, and the observation layer (deferral carry-in minus the
missing-Sunday loss) leaves the median at **538.6 → 539**. Per day that is **67.3/day**, against
64.7/day realised over the last 7 days, 68.3/day over 14 and 69.4/day over 28. Deaths:
`0.5059 × 539 = 273`, plus ~1.3 % from the harmonisation branch shifting mass out of the right
tail → **276**. Excluding harmonisation paths entirely the deaths medians would be
**273 / 238 / 235 / 232**.

**Scenario readouts against the written `+1` distribution** (what the forecast says about three
specific futures):

| scenario | 8-day block | percentile of the `+1` distribution |
|---|---|---|
| flat at the last observed week (453/wk) | 517.7 | 34.6th |
| the central path (475.3/wk, −0.96 %/wk) | 539.8 | 50.9th |
| last week's −10.5 %/wk continues from 453 | 483.9 | 15.4th |

So the forecast puts roughly **one chance in three** on the next block coming in at or below a
flat continuation of last week, and about **one in six** on the steep decline continuing at its
observed pace.

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence
at `+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `10 920 + 446 = 11 366` and
`10 920 + 639 = 11 559`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 12 459 is 1 539 above the anchor, whereas adding
the four `new` lo90s would give 1 425, because no single path sits at the 5th percentile of every
block. Cumulative quantiles are ≥ anchor and non-decreasing across horizons at every level.

**Interval width across horizons.** The 90 % width of `new` cases is **35.8 %, 50.2 %, 70.2 %,
95.2 %** of the median. Three things widen it: the drift random walk (`RW_SD = 0.035/week`)
integrates to a log-level sd growing like `t^{3/2}`; the ascertainment walk adds
`0.025·√t`; and the changepoint mixture (P = 0.42) has had more time to bite. What does **not**
widen is the one-off block noise, which is largest at `+1` relative to the block (0.062·√(7/8))
and constant thereafter — which is why the `+1` interval is not as narrow as the pure process
noise would suggest. For deaths, the width is dominated at every horizon by the **discrete
harmonisation branch**: `hi90` sits at 510 / 458 / 439 / 446 against medians of 276 / 243 / 241 /
239, and excluding harmonisation paths the 90 % bands are [217, 338], [178, 315], [162, 341],
[145, 378] — widening normally. The deaths intervals are therefore wide at the top for a named,
dated, quantified reason rather than from generic uncertainty.

**Backlog/testing/truncation artifacts handled explicitly:** the missing 2 November reporting day
and the two blank October days motivate `P_MISS`; the pending harmonisation is the one named
backlog; `P_DEFER` with an anchor-block carry-in keeps the 8-day bridge unbiased; and the recent
dip is read in the light of §3.5 (see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-11-10_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 477 → 509 → 503 → **453**;
7-on-7 −10.5 %, 14-on-14 −1.5 %, 28-on-28 +2.2 %; fitted slopes −1.7 % (4 wk) to +1.4 % (8 wk);
model current rate **−0.96 %/week**, Rt proxy **0.979**; implied doubling/halving time
`ln2 / 0.00964 = 72 weeks` — i.e. the curve is, in practical terms, flat with a downward tilt.
*Deaths:* 225 → 280 → 262 → **220**; 7-on-7 −17.5 %, 14-on-14 −2.3 %, 28-on-28 +3.4 %; model
current rate **−0.56 %/week** (= cases rate + the `rho_drift` of +0.4 %/week). The death curve is
the noisier of the two (week-on-week log sd 0.140 against 0.122) and its composition is shifting
toward the higher-CFR province.

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000
paths the classified object is the **weekly-equivalent reported flow** in the block ending at the
horizon — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in
§3.1. Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 475.3 (cases) or LEVEL_D = 239.4 (deaths)
C    = -0.00964 (cases)  /  -0.00564 (deaths)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Two deliberate choices, both consequences of §0.2:

* **The reference is fixed, not per path.** The previous run used each path's own anchor draw,
  which cancels level uncertainty and produced `continued_trend` 0.73 / 0.83 at `+1`; the
  published series then delivered `peak_decline`. A reader scoring this call has only the
  published weekly flow and the published level, so the model must be uncertain about both.
* **The one-off reporting layer is included.** The spec defines the regimes on the reported
  series and says reporting artifacts can change them, so block noise, the deferral, the
  missing-Sunday carry-forward, the dump and the harmonisation step are all inside `new_k`. The
  script also prints a **latent-only sensitivity** (one-off accidents removed): cases
  `continued_trend` would be 0.49 / 0.48 / 0.45 / 0.43 and deaths 0.40 / 0.45 / 0.44 / 0.43, i.e.
  the near-horizon figures rise by ~0.10 for cases and ~0.12 for deaths and the far ones barely
  move. That difference *is* the reporting-artifact contribution, and it is reported rather than
  hidden.

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.39 | 0.61 | 0.04 | 0.30 | 0.27 |
| cases | +2 | 0.47 | 0.53 | 0.04 | 0.26 | 0.23 |
| cases | +3 | 0.49 | 0.51 | 0.04 | 0.26 | 0.21 |
| cases | +4 | 0.46 | 0.54 | 0.04 | 0.28 | 0.22 |
| deaths | +1 | 0.28 | 0.72 | 0.02 | 0.31 | 0.39 |
| deaths | +2 | 0.39 | 0.61 | 0.02 | 0.25 | 0.34 |
| deaths | +3 | 0.42 | 0.58 | 0.02 | 0.25 | 0.31 |
| deaths | +4 | 0.43 | 0.57 | 0.02 | 0.26 | 0.29 |

**Reading them.**

* **The shape is non-monotone and rises then flattens**, which the spec allows (these are
  point-in-time, not cumulative). The reason is arithmetic: the band is a *rate* band of
  ±4.5 %/week, so at `+1` it allows the weekly flow only ±5.1 % around
  `REF·exp(C·8/7)` — for cases, [451, 501] — whereas at `+4` it allows ±18.6 %. A single week's
  reported count lands in a ±5 % window less often than a four-week average rate lands in a
  ±19 % window. This is the honest consequence of the definition, and it is the opposite of the
  previous run's monotone decline, which was wrong in the direction that mattered.
* **`plateau` is small everywhere (0.02–0.04) and that is not a bug.** With `C = −0.0096`, the
  `continued_trend` set is `lg ∈ [−0.0546, +0.0354]` and the `plateau` set is only the sliver
  `lg ∈ (0.0354, 0.045]` — a width of 0.0096. Because the current regime is *already* nearly
  flat, "plateau" and "continued_trend" very nearly coincide and almost all of the plateau mass
  is absorbed into `continued_trend`. In plain terms: the model's modal statement **is** that the
  curve stays roughly flat; the spec just books that under `continued_trend` this week.
* **Deaths carry more `reacceleration` than cases** (0.39 vs 0.27 at `+1`) for two reasons that
  decompose cleanly. Excluding the harmonisation paths, deaths `+1` would read
  `continued 0.31 / plateau 0.02 / peak 0.34 / reac 0.34`, so **about 0.05 of the 0.39 is the
  harmonisation branch** landing in that block (and it costs `continued_trend` 0.02). The rest is
  the genuinely higher volatility of the death series.
* **`peak_decline` (0.25–0.31) outranks `reacceleration` for cases at every horizon**, which is
  the model saying the downside risk to the reported curve is the larger one — consistent with
  §3.1's left-skewed `+4` interval (median 453, `lo90` 289, `hi90` 721 — skewed right in level
  terms but the *rate* distribution is left-heavy because the relaxation target is negative).

### 3.3 Spillover — `forecasts/all/spread/2026-11-10_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported roughly 9 870 further confirmed cases and **no land neighbour has reported a
single confirmed BDBV case**. Weighting each elapsed week by that week's DRC case flow relative
to the anchor week gives **21.81 anchor-week equivalents** of zero. Against a lognormal prior on
the all-neighbour weekly hazard (median 0.10, 90 % 0.02–0.40), the zero-count posterior mean is
**λ_A = 0.0501/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
nine weeks to 2026-11-07 — the Kenya index transiting Kampala on 2 October and the Nigeria index
flying out of Uganda on 3 October — give 0.222/week, trimmed to **0.20/week** for Uganda's
1 November transit ban. Multiplying by `P_PRESENCE_TO_CONFIRMED = 0.25` (a transit traveller
usually leaves before confirmation; both of these were confirmed elsewhere) and an
`OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives **λ_B = 0.0550/week**. Blending
`λ_ANY = 0.60·λ_A + 0.40·λ_B = 0.0520/week`, with the weight on the zero record raised 0.58 →
0.60 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using 4-week mean weekly confirmed
cases plus an undetected floor of 3/week per affected province
(Ituri 243.5, North Kivu 204.2, Haut-Uélé 27.9, Tshopo 8.8, Ubangis 1.0, Bas-Uélé 0.0, South Kivu
closed). Shares are `E_i^0.75` (flattened, because corridor volume is not linear in case flow).
The resulting weekly hazards and `+4` probabilities:

| neighbour | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|
| **Uganda** | 0.0295 | 0.47 | 0.033 → 0.060 → 0.086 → **0.111** | 0.026 |
| **South Sudan** | 0.0111 | 0.74 | 0.013 → 0.024 → 0.034 → **0.043** | 0.014 |
| **Rwanda** | 0.0045 | 0.26 | 0.006 → 0.011 → 0.015 → **0.019** | 0.003 |
| **Central African Republic** | 0.0023 | 0.00 | 0.003 → 0.006 → 0.008 → **0.010** | 0.003 |
| **Burundi** | 0.0021 | 0.00 | 0.003 → 0.005 → 0.007 → **0.009** | 0.002 |
| **Republic of the Congo** | 0.0009 | 0.00 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Tanzania** | 0.0009 | 0.00 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Zambia** | 0.0005 | 0.00 | 0.001 → 0.001 → 0.002 → **0.002** | 0.000 |
| **Angola** | 0.0003 | 0.54 | 0.000 → 0.001 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | 0.057 → 0.102 → 0.145 → **0.185** | 0.050 |

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** stays far ahead: the seven DRC→Uganda crossings in the mobility README carry
  **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe (1 047) and Kamango/Busunga
  (1 308) in Beni/Mutwanga — the extension's main focus, and the territory of the 5–6 November
  ADF attack that dispersed high-risk contacts — plus 593/day through **Mahagi/Goli**, and Mahagi
  re-notified confirmed cases on 21 October and 4 November. Against that, Africa CDC records that
  on **1 November** Uganda began returning non-essential DRC nationals at their own cost,
  quarantining returning Ugandans for 21 days, barring transit by any means including chartered
  flights, and running a no-fly list for contacts of active cases, alongside strengthened
  community and facility surveillance. The corridor multiplier falls **1.00 → 0.80**; `q_local`
  falls **0.42 → 0.36**, because those same measures quarantine precisely the people who would
  seed onward chains. Note the two effects pull opposite ways on *detection*: fewer arrivals, but
  a higher chance that an arrival who does come is found.
* **South Sudan** keeps the second rank on the Haut-Uélé/Aru/Ariwara corridors (Isiro, Wamba,
  Pawa, Dungu all active) and the highest `q_local` with CAR (0.52), reflecting thin surveillance.
  The published 12-week ≈69 % figure from the June modelling study has now failed for 20 weeks and
  its **level** is not used; its **ranking** (South Sudan ≫ Rwanda ≫ Burundi) is.
* **Central African Republic** is the one neighbour revised **up** (multiplier 0.95 → 1.00):
  Nord-Ubangi is now at 9 confirmed cases across Wapinda and **Yakoma**, the latter on the Ubangi
  with a dated confirmation on 6 November, and the province's alert data are repeatedly "not
  available", so its true activity is probably understated.
* **Rwanda, Burundi, Tanzania** rest on South Kivu, whose provincial episode closed on
  2026-05-29 (half floor only), and on the margins of North Kivu; Rwanda keeps a low `q_local`
  (0.24) because of its dense surveillance.
* **Republic of the Congo and Zambia/Angola** are the fluvial and far-south residuals.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and
each is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. positive dependence,
which keeps it strictly below the independent sum. The written values satisfy the required
bounds at every horizon, e.g. at `+4`: `max_i = 0.111 ≤ ANY = 0.185 ≤ min(1, Σ_i) = 0.201`.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally
acquired case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is
**0.000 at +1** (8 days < 11) and 0.012 / 0.031 / 0.050 thereafter; `local ≤ imported` holds by
construction and is asserted. The conditional-on-importation record is not negligible — Uganda's
May importation produced 5 local cases and Kenya's October index produced 8 secondary cases, all
inside quarantine — which is why `q_local` is 0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the
mobility file does not cover and which are the likeliest route for an unobserved importation;
neighbour-side testing capacity and case definitions, so a neighbour's *detection* probability is
assumed rather than measured; whether Uganda's 1 November measures are being enforced at the
Beni-area crossings; and South Sudan's and CAR's border-district surveillance, for which the
repository carries no indicator at all. The level of `ANY` is therefore the least
evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-11-10_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-11-07** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.650, sigma 0.465)        90% CI ~ [0.46, 0.80]
CFR_obs  ~ 0.520 * lognormal(cv 0.030)
rho_C    = rho_D * CFR_true / CFR_obs * lognormal(sigma 0.10)   [the extra sigma carries the
           direct case-side signals that do not run through the CFR identity]
```

**The CFR_obs read (0.520)** triangulates: published cumulative `5 323/10 920 = 0.4875`; with the
pending Ituri harmonisation `5 637/10 920 = 0.5162`; 28-day `987/1 942 = 0.5082`; 28-day with a
3-day case lag `0.5104`; and an upward pull from the confirmed cases whose outcome is still
pending: **2 657 of the 10 920 confirmed cases have no recorded outcome** (10 920 − 5 323 deaths
− 2 940 recoveries), and the series separately reports 1 010 suspected cases in isolation at the
anchor. (The outcome-known ratio `5 323/(5 323 + 2 940) = 0.644` is an upper bound only, because
recoveries are reported far later than deaths.)

**The signals behind `rho_D = 0.650`:** about **64.3 %** of confirmed deaths in the cohort week
are community deaths found by post-mortem swab (117 community vs 65 in-centre across the six
reporting days 1–7 November, scaled to the week's 220 deaths → 141 vs 79), so death ascertainment
rests on burial alerting and swab coverage; **133–164 death alerts a day** are notified
nationally out of ~4 100 total alerts, of which ~20–23 become confirmed community deaths;
swabbing fails visibly and repeatedly in Tshopo (none of six bodies swabbed on 28 October, none
of eleven burial alerts on 29 October, seven not swabbed on 3 November "for want of application
of the provincial decree", one swab on 5 November), and bodies are being seized before swabbing
(Kabondo 4 November, Bafwasende 5 November).

**Signals behind the case side** (carried through the extra σ rather than the CFR identity):
**262 validated suspected cases not investigated on 6 November**; alert verification falling to
92.3 % that day; only 33–51 % of validated suspects transferred to a transit or treatment centre
on the days the cascade is published; contact follow-up at 75.4 % on an unstable denominator;
screening refusals of 15 % in Sud-Ubangi, 3.9 % in Haut-Uélé (36 % at Bangwene), ~2–3 % at North
Kivu crossings; the Magambe point of control halted by the strike; and the external anchors —
BlueDot's ≈0.5 reporting rate in June and Dalziel et al.'s 0.33–0.83 range for West Africa.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.320 | 0.420 | **0.499** | 0.585 | 0.724 |
| cases | underreporting_rate | 0.276 | 0.415 | **0.501** | 0.580 | 0.680 |
| cases | underreporting_factor | 1.38 | 1.71 | **2.00** | 2.38 | 3.12 |
| deaths | reporting_rate | 0.464 | 0.576 | **0.651** | 0.718 | 0.800 |
| deaths | underreporting_rate | 0.200 | 0.282 | **0.349** | 0.424 | 0.536 |
| deaths | underreporting_factor | 1.25 | 1.39 | **1.54** | 1.74 | 2.16 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.724 = 0.276`), and `underreporting_factor` at `hi90` is
`1 / 0.320 = 3.12`. Medians map to medians (`1 − 0.499 = 0.501`, `1/0.499 = 2.00`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.520 × 0.499 / 0.651 = 0.399`,
inside the prior (median 0.408) by construction — this is the same number §3.1 uses implicitly
through `RHO0`. Implied true cumulative totals: **≈21 900 cases and ≈8 180 deaths** to
2026-11-07, against 10 920 / 5 323 reported. Essentially unchanged from the previous run
(0.502 / 0.648), which is right for a cumulative-to-date quantity: one week adds ~4 % to the
denominator, so the estimate should move slowly. The small net change reflects two offsetting
reads — a wider testing frame at lower positivity (better) against a falling contact-follow-up
rate and 262 uninvestigated suspects (worse).

**Signals I could not assess:** no serosurvey, no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all), no capture–recapture between the alert and laboratory
systems, no published onset-date distribution, and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Ituri harmonisation is the single
observation of the long tail and it is treated as **late reporting**, not as never-reported —
which is why it is included in the `CFR_obs` read rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-11-10_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-11-08` (**2026-11-02 … 2026-11-08**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   31.2 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (= 141.4 post-mortem-confirmed deaths / 453 cases, 1-7 Nov)
        68.8 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  64.3 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        35.7 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      9.0 % of cases, 10.5 % of deaths
scenario spread   delay x lognormal(sigma 0.33 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.24 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-11-08 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2/Park et al. make about naive CDF differencing)
```

The administrative arm is raised (cases 0.085 → **0.090**, deaths 0.100 → **0.105**) for dated,
specific reasons **inside the cohort week**: there is **no sitrep at all for 2 November** (N°172
absent; the 3 November report carries a two-day increment), the Haut-Uélé providers' strike
halted the Magambe point of control from 1 November and left 3 of 7 health zones transmitting
infection-prevention data on 1 November, Sud-Ubangi and Nord-Ubangi transmitted no alert or
laboratory data on 3–6 November, North Kivu's case-management completeness ran 71–79 %, Tshopo's
data entry "suffers from the multiplicity of collection templates", and response activities
remain suspended at Bafwasende. `P_DRAG` rises 0.22 → **0.24** for the same reasons.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all
120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so
the identities hold only approximately for the medians — for cases
`0.461 + 0.172 + 0.043 + 0.011 + 0.006 = 0.693` against a median `unreported_this_week` of
**0.701**; for deaths `0.271 + 0.046 + 0.019 + 0.009 + 0.006 = 0.351` against **0.350**. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the
validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.701** | 0.461 | 0.172 | 0.043 | 0.011 | 0.232 | 0.060 | 0.016 | **0.006** |
| deaths | **0.350** | 0.271 | 0.046 | 0.019 | 0.009 | 0.079 | 0.033 | 0.015 | **0.006** |

Reading: of the cases with onset 2–8 November that will ever be confirmed, only about **30 %**
had been reported by 8 November; roughly **46 %** arrive in the week to 15 November and another
**17 %** in the week to 22 November, leaving **0.6 %** still to arrive after four weeks. For
deaths the cohort is far less truncated (**35 %** outstanding) because a death in a treatment
centre is reported almost immediately and even a community death waits only for its swab result.

**Why these are lower than last week's 0.765 / 0.440.** Two parts, separated honestly.
*Evidence:* the post-mortem arm of the case cohort fell 0.348 → 0.312 and the community arm of
the death cohort 0.668 → 0.643, both of which shorten the mixture. *Method:* running the
previous run's **own** stated parameters through this construction yields
`unreported_this_week` = **0.702** (cases) and **0.347** (deaths), i.e. the previously published
0.765 / 0.440 sit about 0.06 and 0.09 above what that run's documented mixture produces. I have
not reproduced the published figures from the stated parameters, so this run reports what the
construction gives and flags the discrepancy rather than inheriting it. A back-of-envelope check
agrees with the new values: the mean cohort member has ~3.5 days of reporting time, against a
blended mean case delay of `0.312×10.5 + 0.688×4.2 = 6.17` days (6.87 with the administrative
arm), so roughly 30 % reported is the right order.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; and the 2 November reporting hole is a
report-date gap, not a cohort delay, so it enters the administrative arm and `P_DRAG` rather than
the main mixture.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity
is `new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths.
The regime probabilities are path weights; nothing is classified on the median. The consistency
check runs the other way too: the median case path moves from 67.90 cases/day at the anchor to
67.3 / 66.7 / 65.7 / 64.7 per day across the four blocks (539/8, 467/7, 460/7, 453/7), **−0.9 %/week**, comfortably inside
±`TP_DELTA` of its own `C = −0.0096` — so the modal regime must be `continued_trend`, and it is
(0.39–0.49). And `peak_decline` for cases (0.26–0.30) is roughly the mass below `lo40` at each
horizon translated into a *rate* statement: at `+4`, `lo40 = 387` is −18.5 % on the level of
475.3, i.e. −4.9 %/week, just past the −4.5 % threshold — so `peak_decline` at `+4` should sit a
little under 0.40 minus the share of that mass that comes from one-off reporting noise with the
rate unchanged. 0.28 is consistent.

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.025/week`
on cases, `ASC_D_SIG = 0.022/week` on deaths — a 90 % band of roughly ±8 % on the four-week
ascertainment change). **The forecast assumes broadly stable ascertainment**: the median
reporting rates of 0.499 (cases) and 0.651 (deaths) are taken to apply at the anchor and at every
horizon, with no drift in the median. That is a judgement, and it is the main way these two
deliverables could be wrong together — if the Beni insecurity and the Haut-Uélé strike degrade
detection, the reported counts come in below the medians *and* the true reporting rate falls, so
both deliverables mislead in the same direction. The reported death-to-case relationship is kept
consistent with the **different** ascertainment of the two metrics: `RHO0 = 0.5059` is a
*reported* ratio, and `CFR_true = CFR_obs × rho_C / rho_D = 0.520 × 0.499 / 0.651 = 0.399` — the
same true CFR §3.4 reports, because `rho_C` was derived from that identity. The written Numbers
medians imply reported death-to-case ratios of **0.513, 0.520, 0.525, 0.528** across +1…+4,
against 0.486 last week, 0.508 over four weeks and `RHO0 = 0.506`; the upward tilt is the
harmonisation branch (~+1 to +2 %) plus the documented `rho_drift` from North Kivu's rising,
higher-CFR share.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share
that never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true**
cases and deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.383 | 0.469 | 0.491 | **0.496** | 0.499 |
| deaths | 0.599 | 0.629 | 0.641 | **0.647** | 0.651 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must. The
`+4` shortfalls (0.003 and 0.004) are the recoverable reports still outstanding after four weeks.
The cases curve starts far lower (0.383 at +1) than the deaths curve (0.599) — the correct
signature of a cohort in which, for almost a third of cases, **the death is the detection event**.
Plausibility: it says that of every 100 true cases with onset in the week to 8 November, about
50 will ever be confirmed — **15** of them were confirmed by 8 November
(`0.499 × (1 − 0.701)`), 38 by 15 November and 50 by 6 December; and of every 100 true deaths,
65 will ever be confirmed, **42** by 8 November (`0.651 × (1 − 0.350)`) and 60 by 15 November. Those are consistent with an outbreak in which post-mortem swabbing is the main
detection channel for a large minority of chains.

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a near-flat
epidemic and a stable delay distribution, the backfill flowing *into* each forecast block from
earlier onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`475.3 / 0.499 = 953` true onsets/week, whose eventually-confirmed part is `953 × 0.499 = 475.3`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow. Four deviations from
steady state are modelled explicitly and only there: `P_DEFER = 0.12` (a block's reports slipping
forward — a transfer, leaving the cumulative coherent), `P_MISS` (the horizon Sunday having no
sitrep, so the block loses ~1 day to the next), `P_DUMP_C = 0.055` / `P_DUMP_D = 0.030` (a generic
backlog, which genuinely adds), and the **Ituri harmonisation** (`P_HARM = 0.24`), the one
deviation that is named, quantified and dated. **Reading the recent dip in this light:** §3.5
says the cohort week's reports are 70 % outstanding, so the 453 printed for the week to
7 November is overwhelmingly composed of *earlier* onsets — it is not a truncation artifact of
that week, and treating it as real is correct. What §3.5 does warn is that a reporting slowdown
(strike, missing 2 November sitrep, Ubangi blackouts) would produce exactly the same dip with no
change in incidence; that possibility is carried in the `+1` upside, where `hi90 = 639` is 23 %
above the 8-day equivalent of the raw last week (517.7), and in the elevated `plateau`+`reacceleration` mass of §3.2 (0.31 at
`+1` for cases).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily
hazard is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share
(`S_i`), raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly:
on `control` changepoint paths (40 % of changepoints) every neighbour's hazard falls together; on
`extension escalation` paths the CAR, Republic of the Congo, Burundi, Tanzania and Zambia
hazards rise most and Uganda's rises about half as much (its exposure is 47 % Ituri); on
`Ituri rebound` paths South Sudan (74 % Ituri) and Angola rise most. Concretely, the decline now
written into §3.1 is what lets §3.3 fall from 0.213 to 0.185 at `ANY`/+4 despite the epidemic
being at a record size: the 29-day median trajectory multiplier is below 1 on most paths. The
same province-level read drives both: Ituri's fall to 204/week is why the Mahagi/Goli and
Aru/Vurra corridors do not push Uganda higher, and North Kivu's 204/week with the Mpondwe and
Busunga crossings is why Uganda still carries 60 % of all neighbour risk.

---

## 5. Self-check

`validate_2026-11-10.py`: **1 650 assertions, all pass.**

* **Headers** match the contract exactly, column for column, in all five files.
* **Row counts**: numbers 16 (2 metrics × 2 types × 4 horizons), turning points 40
  (2 × 5 events × 4), spillover 80 (10 × 2 events × 4), underreporting 6 (3 × 2), late reporting
  18 (9 per metric). Key uniqueness asserted in each.
* **Interval ordering** `lo90 ≤ … ≤ median ≤ … ≤ hi90` at all 19 levels in numbers,
  underreporting and late reporting; non-negative integers in numbers; fractions in [0, 1] in
  late reporting; probabilities in [0, 1] with the required 2-dp / 3-dp formatting.
* **Numbers**: `+1` cumulative = anchor + `+1` new at every quantile; cumulative ≥ anchor;
  cumulative non-decreasing across horizons at every quantile; `new` 90 % width widens with the
  horizon for cases (for deaths it is dominated by the discrete harmonisation branch, which is
  why that assertion is relaxed for deaths and explained in §3.1).
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to the written 2 dp, for all
  eight metric × horizon cells; probabilities derived from the Numbers paths; non-monotone across
  horizons, which the spec permits.
* **Spillover**: non-decreasing in k; `local ≤ imported`; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all four horizons for both events.
* **Underreporting**: `underreporting_rate` and `underreporting_factor` are exact monotone
  transforms of the written `reporting_rate` with bounds swapped.
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and
  to within 0.01 on the medians; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at all 19 quantile levels.
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is byte-identical across numbers,
  turning points and spillover, and equals `{(+1, 8, 2026-11-15), (+2, 15, 2026-11-22),
  (+3, 22, 2026-11-29), (+4, 29, 2026-12-06)}`; `forecast_date = 2026-11-10` and
  `anchor_date = 2026-11-07` in all five; `horizon_week_ending` in the late-reporting file equals
  `horizon_date`.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv`
  inside the validator and confirmed to be the latest reporting date on or before the cutoff,
  with `national_cumulative_confirmed_cases = 10920` and
  `national_cumulative_confirmed_deaths = 5323`. Every current-outbreak figure in this file comes
  from an in-repo file; every web input is cited with URL and date in §1.2 and is methodological,
  historical or an external cross-check only.
